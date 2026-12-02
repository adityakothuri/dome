#!/usr/bin/env python3
"""Electrical rule checks on a netlist (ground truth section 6 item 4 and 20.4; critic 2026-12-02_intent_rule_checks.md).

Run: .venv/bin/python scripts/intent_rules.py [--dir DIR] [--rules FILE] [--kicad-netlist FILE] [-q]
  --dir DIR             intent block files to read (default state/intent)
  --kicad-netlist FILE  run the same rules on a netlist exported with
                        `kicad-cli sch export netlist --format kicadxml`; net voltage / class / block are then taken
                        by name from the intent block files (a KiCad netlist has none)
  --rules FILE          expectations (default state/intent/rules.yaml); every entry there carries its source
  -q                    print FAIL / WARN lines and the summary only
Never writes. Exit 1 on any structural error, on any FAIL that is not in rules.yaml `accepted_open`, and on any
accepted entry that no longer fires (R14).

Output lines: `FAIL <rule> [<class>] <text>`. Classes: design (the netlist disagrees with a sourced expectation),
data (a value, rating, tolerance or part choice is missing in the block file), entry (rules.yaml names something
that is not in the netlist, or a part is not listed where every part must be), crash (a rule could not run; it is
reported as a failure, never as a traceback).

Rules (one function each; ids are stable):
  R1  sense      each current-sense pair is the right way round on its shunt, through at most one series filter
                 resistor no larger than the datasheet allows
  R2  enable     a MCU-driven enable net has a fitted pull-down of 8.2 k or less directly to GND; every listed enable
                 PIN has a DC path to its OFF level, is not pulled toward ON by any fitted resistor (open JP parts
                 excepted), and stays on the OFF side of its threshold with the IC's own pin current flowing.
                 The RP2350 E9 leak bound is printed as WARN (the calc gpio_map.md owns that finding)
  R3  i2c        every bus: pull-up count per line, pull-up rail, pull-up value, every part on the bus listed, SDA and
                 SCL pins on the right lines, address resolved from the strap pins, no collision
  R4  setpt      every listed set-point and threshold: the named resistors really sit between the named nodes
                 (topology), then nominal and worst case (datasheet spread x resistor tolerance) against the window
                 of the requirement or calc, and the nominal against the figure the calc states
  R5  conn       every connector is listed and every circuit is on its expected net
  R6  caps       R6a steady-state voltage <= 50 % (ceramic) / 80 % (other) of rating (ground truth 16.1);
                 R6b clamp level <= 100 % of rating; R6c polarity of P / N parts; R6d rated voltage present;
                 R6e dielectric present
  R7  logic      no 3.3 V-only pin on a higher rail, directly or through fitted resistors (DC solve), and no net
                 holding such a pin typed above its rail
  R8  tbd        no fitted part with a TBD or placeholder value, an open part decision, or no LCSC number
  R9  decouple   the net of every IC supply pin has a fitted capacitor to GND in the same block (presence only)
  R10 rails      no 0 ohm part, link, shunt, fuse or jumper between two power rails unless listed as intended
  R11 diode      A / K parts: cathode on the higher net (anode on GND for a clamp), exceptions listed
  R12 pins       pin relations of the reference circuits (FET drain / gate / source, switch nodes, bootstrap)
  R13 levels     the voltage typed on a net agrees with the sourced rail table
  R14 baseline   accepted-open-findings mechanism (the list is empty until the owner accepts something)

KNOWN LIMITS (also printed at the end of every run):
  - No placement: 'decoupling within 2 mm' is not checked, only presence (R9).
  - R6 does not apply DC-bias derating (16.1 'after DC-bias derating'), and covers capacitors only: no FET, diode,
    TVS, resistor, inductor, fuse or connector rating, no current, no temperature (ground truth 20.4 derating script
    is a separate tool: state/calcs/derating.py).
  - R6 on a capacitor between two non-ground nets uses the difference of the two declared levels.
  - R2 / R7 DC solve: resistors, 0 ohm parts, links and fuses only. Diodes, FETs and IC outputs are open. A level an
    IC drives onto a net is not modelled; only the typed `v` of the net itself is compared (R7).
  - R2 does not evaluate sequential logic: the port latches' power-up state rests on the supervisor (not checked).
  - R4 corners assume each quantity is monotonic between its limits; 'nominal_only' entries have no spread at all.
  - R11 uses declared net levels; a bidirectional TVS (pins 1, 2) has no orientation to check.
  - R12 covers the relations written in rules.yaml, not every pin of every IC (that is the 20.1 pin audit).
  - On a KiCad netlist: voltage, class and block come from the intent by name; text checks on role / note are skipped.
  - Entries marked 'block file only: NOT independently sourced' in rules.yaml guard against drift only.
"""
import argparse
import itertools
import math
import re
import sys

from intent_lib import ROOT, load, load_kicad, load_yaml

CERAMIC = r"X7R|X5R|X7S|X6S|X7T|X8R|C0G|NP0"
OTHER_DIELECTRIC = r"polymer|tantalum"


def par(*vals):
    """Parallel resistance; a 0 ohm branch gives 0."""
    return 0.0 if any(v == 0 for v in vals) else 1 / sum(1 / v for v in vals)


def parse_ohms(value):
    """'4.7k 1% 0603' -> 4700.0; '5 mohm 1%' -> 0.005; '0R' -> 0.0; None if the value does not start with a resistance."""
    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*(mohm|ohm|R|k|M)(?![A-Za-z])", str(value))
    if not m:
        return None
    return float(m.group(1)) * {"mohm": 1e-3, "ohm": 1, "R": 1, "k": 1e3, "M": 1e6}[m.group(2)]


def parse_tol(value):
    m = re.search(r"(\d+(?:\.\d+)?)\s*%", str(value))
    return float(m.group(1)) / 100 if m else None


class Ctx:
    """The netlist, the expectations and the result lists, with the helpers every rule uses."""

    def __init__(self, comps, nets, nc, seen, R, kicad=False):
        self.comps, self.nets, self.nc, self.seen, self.R, self.kicad = comps, nets, nc, seen, R, kicad
        self.fails, self.notes, self.warns = [], [], []
        self.mcu = R.get("mcu", "U801")
        self.rails = {k: float(v["v"]) for k, v in (R.get("rails") or {}).items()}
        self._graph = None

    # ---- results
    def fail(self, rule, cls, msg):
        self.fails.append(f"{rule} [{cls}] {msg}")

    def note(self, msg):
        self.notes.append(msg)

    def warn(self, msg):
        self.warns.append(msg)

    # ---- parts and pins
    def fitted(self, ref):
        return ref in self.comps and not self.comps[ref].get("dnp")

    def value(self, ref):
        return str(self.comps.get(ref, {}).get("value", "") or "")

    def ohms(self, ref):
        return parse_ohms(self.value(ref))

    def pins(self, ref):
        return sorted(p for p in self.seen if p.startswith(ref + "."))

    def net_of(self, pin):
        n = self.seen.get(pin)
        return None if n == "NC" else n

    def node(self, n):
        """A node is a pin ('U101.12') or a net name ('GND'). Returns the net name or None."""
        n = str(n)
        if n in self.nets:
            return n
        return self.net_of(n) if "." in n else None

    def two_nets(self, ref):
        ps = self.pins(ref)
        return (self.net_of(ps[0]), self.net_of(ps[1])) if len(ps) == 2 else (None, None)

    def other_net(self, ref, net):
        a, b = self.two_nets(ref)
        return b if a == net else a if b == net else None

    def resistors_on(self, net):
        """Fitted R parts with a pin on `net`: [(ref, net at the other pin)]."""
        out = []
        for p in self.nets.get(net, {}).get("pins", []):
            ref = p.split(".")[0]
            if ref.startswith("R") and self.fitted(ref):
                out.append((ref, self.other_net(ref, net)))
        return out

    def is_short(self, ref):
        """Fitted 2-pin part that conducts DC like a wire: 0.1 ohm or less (0R, link, shunt) or a fuse."""
        if not self.fitted(ref) or len(self.pins(ref)) != 2:
            return False
        o = self.ohms(ref)
        return (o is not None and o <= 0.1 and ref[0] in "RJ") or ref.startswith("F")

    def reaches(self, a, b, max_ohm=None):
        """True if nets a and b are the same, joined by shorts, or joined by ONE fitted resistor (<= max_ohm)."""
        if a is None or b is None:
            return False, None
        ra, rb = self.root(a), self.root(b)
        if ra == rb:
            return True, None
        for net in [n for n in self.nets if self.root(n) == ra]:
            for ref, o in self.resistors_on(net):
                if o is not None and self.root(o) == rb:
                    ohm = self.ohms(ref)
                    if max_ohm is not None and (ohm is None or ohm > max_ohm):
                        return False, f"{ref} is {self.value(ref).split(',')[0]!r}, more than {max_ohm:g} ohm"
                    return True, ref
        return False, None

    # ---- levels
    def is_power(self, net):
        return net in self.rails or str(self.nets.get(net, {}).get("class", "")).startswith("power")

    def level(self, net):
        """Highest declared level of a net: the sourced rail table first, else the typed `v`."""
        if net in self.rails:
            return self.rails[net]
        v = self.nets.get(net, {}).get("v")
        return float(v) if isinstance(v, (int, float)) else None

    def steady(self, net):
        """(steady-state level, True if it comes from rules.yaml operating_points)."""
        lv = self.level(net)
        for op in self.R.get("operating_points") or []:
            if net in (op.get("nets") or []) or (lv is not None and op.get("level") is not None and abs(lv - op["level"]) < 1e-9):
                return float(op["steady"]), True
        return lv, False

    # ---- DC network: nets merged through shorts, resistors as edges, power nets as fixed sources
    def _build(self):
        parent = {n: n for n in self.nets}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for ref in self.comps:
            if self.is_short(ref):
                a, b = self.two_nets(ref)
                if a and b:
                    parent[find(a)] = find(b)
        fixed, edges = {}, {}
        for n in self.nets:
            if self.is_power(n) and self.level(n) is not None:
                r = find(n)
                fixed[r] = max(fixed.get(r, 0.0), self.level(n))
        for ref in self.comps:
            if ref.startswith("R") and self.fitted(ref) and not self.is_short(ref):
                a, b = self.two_nets(ref)
                o = self.ohms(ref)
                if a and b and o:
                    ra, rb = find(a), find(b)
                    if ra != rb:
                        edges.setdefault(ra, []).append((rb, o, ref))
                        edges.setdefault(rb, []).append((ra, o, ref))
        self._graph = (find, fixed, edges)

    def root(self, net):
        if self._graph is None:
            self._build()
        return self._graph[0](net) if net in self.nets else net

    def solve(self, net, inject=0.0):
        """DC level of `net` with every IC pin open. Returns (volts or None if no resistive path to a source,
        {source net root: volts} reached). `inject` = current in A flowing INTO the net (a pin that sources current)."""
        if self._graph is None:
            self._build()
        find, fixed, edges = self._graph
        start = find(net)
        if start in fixed:
            return fixed[start], {start: fixed[start]}
        unknown, reached, todo = [start], {}, [start]
        while todo:
            u = todo.pop()
            for v, _, _ in edges.get(u, []):
                if v in fixed:
                    reached[v] = fixed[v]
                elif v not in unknown:
                    unknown.append(v)
                    todo.append(v)
        if not reached:
            return None, {}
        idx = {u: i for i, u in enumerate(unknown)}
        n = len(unknown)
        A = [[0.0] * (n + 1) for _ in range(n)]
        for u in unknown:
            i = idx[u]
            for v, o, _ in edges.get(u, []):
                g = 1.0 / o
                A[i][i] += g
                if v in fixed:
                    A[i][n] += g * fixed[v]
                else:
                    A[i][idx[v]] -= g
        A[0][n] += inject
        for c in range(n):          # Gauss-Jordan; islands with no path to a source were never added
            p = max(range(c, n), key=lambda r: abs(A[r][c]))
            if abs(A[p][c]) < 1e-18:
                return None, reached
            A[c], A[p] = A[p], A[c]
            for r in range(n):
                if r != c and A[r][c]:
                    f = A[r][c] / A[c][c]
                    A[r] = [x - f * y for x, y in zip(A[r], A[c])]
        return A[0][n] / A[0][0], reached


# ------------------------------------------------------------------------------------------------------------- R1
def r1_sense(c):
    for s in c.R.get("sense_pairs") or []:
        sh = s["shunt"]
        if sh not in c.comps:
            c.fail("R1", "entry", f"{s['name']}: shunt {sh} is not in the netlist")
            continue
        ends = set(c.two_nets(sh))
        got = {}
        if c.net_of(s["pos"]) is not None and c.net_of(s["pos"]) == c.net_of(s["neg"]):
            c.fail("R1", "design", f"{s['name']}: {s['pos']} and {s['neg']} are on the same net {c.net_of(s['pos'])}: the two sense nets are shorted")
            continue
        for side in ("pos", "neg"):
            n = c.net_of(s[side])
            if n is None:
                c.fail("R1", "design", f"{s['name']}: {s[side]} is on no net")
                continue
            end = n if n in ends else None
            if end is None:
                for ref, o in c.resistors_on(n):
                    if ref != sh and o in ends:
                        end = o
                        lim, ohm = s.get("max_series_ohm"), c.ohms(ref)
                        if lim is not None and (ohm is None or ohm > lim):
                            c.fail("R1", "design", f"{s['name']}: filter resistor {ref} is '{c.value(ref)}', limit {lim} ohm. {s['source']}")
            if end is None:
                c.fail("R1", "design", f"{s['name']}: {s[side]} does not reach shunt {sh} through at most one resistor")
            got[side] = end
        want = {side: c.net_of(s[f"{side}_end_has"]) if s.get(f"{side}_end_has") else None for side in ("pos", "neg")}
        for side, oth in (("pos", "neg"), ("neg", "pos")):
            if want[side] is None and want[oth] in ends:
                want[side] = next(iter(ends - {want[oth]}), None)
        for side in ("pos", "neg"):
            if got.get(side) and want[side] and got[side] != want[side]:
                c.fail("R1", "design", f"{s['name']}: {s[side]} reaches the {got[side]} end of {sh}; expected the {want[side]} end. {s['source']}")
            elif got.get(side) and not want[side]:
                c.fail("R1", "entry", f"{s['name']}: the anchor pins of this entry are not on shunt {sh} any more; cannot tell the ends apart")


# ------------------------------------------------------------------------------------------------------------- R2
def r2_enable(c):
    R = c.R
    maxpd, leak = R.get("max_pulldown_ohm"), (R.get("e9_leak_uA") or 0) * 1e-6
    listed = {e["net"] for e in R.get("mcu_enable_nets") or []}
    for n, d in c.nets.items():
        if re.search(r"(_EN|_ARM)$", n) and any(p.startswith(c.mcu + ".") for p in d["pins"]) and n not in listed:
            c.fail("R2", "entry", f"net {n} looks like a MCU-driven enable and is not in rules.yaml mcu_enable_nets")
    over = []
    for e in R.get("mcu_enable_nets") or []:
        n = e["net"]
        if n not in c.nets:
            c.fail("R2", "entry", f"enable net {n} is not in the netlist ({e['source']})")
            continue
        if not any(p.startswith(c.mcu + ".") for p in c.nets[n]["pins"]):
            c.fail("R2", "design", f"enable net {n} holds no {c.mcu} pin ({e['source']})")
        direct = [(ref, c.ohms(ref)) for ref, o in c.resistors_on(n) if o == "GND"]
        good = [ref for ref, o in direct if o is not None and o <= maxpd]
        if not direct:
            c.fail("R2", "design", f"enable net {n}: no fitted resistor directly from the net to GND (required 'on its net', {maxpd:g} ohm or less; {R.get('max_pulldown_source')})")
        elif not good:
            c.fail("R2", "design", f"enable net {n}: pull-down {', '.join(f'{r} {c.value(r).split(chr(32))[0]}' for r, _ in direct)} is above {maxpd:g} ohm ({R.get('max_pulldown_source')})")
        v, _ = c.solve(n, inject=leak + e.get("pin_source_uA", 0) * 1e-6)
        if v is not None and v > e["off_below"]:
            over.append(f"{n} {v:.2f} V > {e['off_below']} V")
    if over:
        c.warn(f"R2 E9 bound ({R.get('e9_leak_uA')} uA typical through the pull-down; {R.get('e9_source')}): {len(over)} enable net(s) over the off level "
               f"of the part they drive: {'; '.join(over)}. Same finding as calcs/gpio_map.md; not counted as a FAIL here")
    for e in R.get("enable_pins") or []:
        pin, name = e["pin"], e["name"]
        n = c.net_of(pin)
        if n is None:
            c.fail("R2", "entry" if pin.split(".")[0] not in c.comps else "design", f"{pin} ({name}) is on no net ({e['source']})")
            continue
        v0, reached = c.solve(n)
        if e["mode"] == "defined":
            if v0 is None:
                c.fail("R2", "design", f"{pin} ({name}) floats: no fitted resistor path to any rail. {e['source']}")
            elif e["vil"] < v0 < e["vih"]:
                c.fail("R2", "design", f"{pin} ({name}) sits at {v0:.2f} V, between VIL {e['vil']} V and VIH {e['vih']} V: undefined. {e['source']}")
            else:
                c.note(f"R2 {pin} ({name}): {v0:.2f} V with the MCU high-impedance = {'low' if v0 <= e['vil'] else 'high'} (defined)")
            continue
        if v0 is None or c.root("GND") not in reached:
            c.fail("R2", "design", f"{pin} ({name}) has no fitted DC path to GND: the enable floats with the driver high-impedance. {e['source']}")
            continue
        if v0 > 0.001:
            ups = ", ".join(f"{k} {v:g} V" for k, v in sorted(reached.items()) if v > 0)
            c.fail("R2", "design", f"{pin} ({name}) is pulled toward ON by fitted resistors: {v0:.2f} V with every driver high-impedance (from {ups}); "
                                   f"OFF needs less than {e['off_below']} V. {e['source']}")
            continue
        v1, _ = c.solve(n, inject=e.get("pin_source_uA", 0) * 1e-6)
        if v1 > e["off_below"]:
            c.fail("R2", "design", f"{pin} ({name}): {v1:.2f} V with the pin's own {e.get('pin_source_uA')} uA, not under the {e['off_below']} V off level. {e['source']}")


# ------------------------------------------------------------------------------------------------------------- R3
def r3_i2c(c):
    for bus, b in (c.R.get("i2c") or {}).items():
        lines = {"SDA": b["sda"], "SCL": b["scl"]}
        missing = [n for ns in lines.values() for n in ns if n not in c.nets]
        if missing:
            c.fail("R3", "entry", f"{bus}: net(s) {missing} not in the netlist")
            continue
        devs, others = b.get("devices") or {}, set(b.get("others") or [])
        for lname, ns in lines.items():
            pu = []
            for n in ns:
                for ref, o in c.resistors_on(n):
                    if o is None or o in ns:
                        continue
                    if o == "GND":
                        c.fail("R3", "design", f"{bus} {lname}: {ref} pulls the bus line {n} to GND")
                    elif c.is_power(o):
                        pu.append((ref, o))
                for p in c.nets[n]["pins"]:
                    ref = p.split(".")[0]
                    if not ref.startswith(("R", "TP")) and ref not in devs and ref not in others:
                        c.fail("R3", "entry", f"{bus}: {ref} has pin {p} on {n} but is not in the bus table ({b['source']})")
            want = b.get("pullups", 1)
            if len(pu) != want:
                c.fail("R3", "design", f"{bus} {lname}: {len(pu)} fitted pull-up(s) {[f'{r} to {o}' for r, o in pu]}; expected {want}")
            for ref, o in pu:
                if b.get("pullup_rail") and o != b["pullup_rail"]:
                    c.fail("R3", "design", f"{bus} {lname}: pull-up {ref} goes to {o} ({c.level(o)} V); the bus rail is {b['pullup_rail']}")
                rng, ohm = b.get("pullup_ohm"), c.ohms(ref)
                if rng and (ohm is None or not rng[0] <= ohm <= rng[1]):
                    c.fail("R3", "design", f"{bus} {lname}: pull-up {ref} is '{c.value(ref)}'; allowed {rng[0]:g} to {rng[1]:g} ohm ({b.get('pullup_source')})")
        addr = {}
        for d, e in devs.items():
            if d not in c.comps:
                c.fail("R3", "entry", f"{bus}: device {d} in the bus table is not in the netlist")
                continue
            for lname, key in (("SDA", "sda"), ("SCL", "scl")):
                got = c.net_of(f"{d}.{e[key]}")
                if got not in lines[lname]:
                    c.fail("R3", "design", f"{bus}: {d} pin {e[key]} is its {lname} pin and sits on {got}; expected {' / '.join(lines[lname])} ({e['source']})")
            a = e.get("addr")
            if "strap" in e:
                st = e["strap"]
                tok = []
                for sp in st["pins"]:
                    n = c.net_of(f"{d}.{sp}")
                    tok.append("GND" if n == "GND" else "VS" if n is not None and n == c.net_of(f"{d}.{st['vs']}")
                               else "SDA" if n in lines["SDA"] else "SCL" if n in lines["SCL"] else f"?{n}")
                a = st["table"].get(",".join(tok))
                if a is None:
                    c.fail("R3", "design", f"{bus}: {d} address pins {st['pins']} are on {tok}: not a row of the datasheet table ({e['source']})")
                    continue
                if e.get("expect") is not None and a != e["expect"]:
                    c.fail("R3", "design", f"{bus}: {d} address pins {st['pins']} = {','.join(tok)} give 0x{a:02X}; the I2C map says 0x{e['expect']:02X} ({e['source']})")
            if isinstance(a, int):
                if a in addr:
                    c.fail("R3", "design", f"{bus}: address 0x{a:02X} used by {addr[a]} and {d}")
                addr.setdefault(a, d)
                if not c.kicad:       # the address written in the part's role / note must agree
                    txt = str(c.comps[d].get("role", "")) + " " + str(c.comps[d].get("note", ""))
                    said = {int(x, 16) for x in re.findall(r"\b0x([0-9A-Fa-f]{2})\b", txt)}
                    if said and a not in said:
                        c.fail("R3", "design", f"{bus}: {d} text gives {sorted(hex(x) for x in said)}, the pins / table give 0x{a:02X}")


# ------------------------------------------------------------------------------------------------------------- R4
def _leg(c, name, leg, sp):
    """Check the chain of a leg and return [(ref, ohms, tol)] or None after reporting why."""
    a, b = c.node(leg["from"]), c.node(leg["to"])
    if a is None or b is None:
        c.fail("R4", "design", f"{sp}: leg '{name}': node {leg['from'] if a is None else leg['to']} is not on a net")
        return None
    if leg.get("optional") and (a == b or c.root(a) == c.root(b)):
        return []
    cur, out = a, []
    for ref in leg["r"]:
        if ref not in c.comps:
            c.fail("R4", "design", f"{sp}: leg '{name}': {ref} is not in the netlist")
            return None
        if not c.fitted(ref):
            c.fail("R4", "design", f"{sp}: leg '{name}': {ref} is not fitted")
            return None
        nxt = c.other_net(ref, cur)
        if nxt is None:
            c.fail("R4", "design", f"{sp}: leg '{name}': {ref} sits between {' and '.join(str(x) for x in c.two_nets(ref))}; "
                                   f"expected one end on {cur} (chain {leg['from']} -> {' -> '.join(leg['r'])} -> {leg['to']})")
            return None
        o = c.ohms(ref)
        if o is None:
            c.fail("R4", "data", f"{sp}: leg '{name}': no usable resistance in the value of {ref} ('{c.value(ref)}')")
            return None
        if o == 0:
            c.fail("R4", "design", f"{sp}: leg '{name}': {ref} is 0 ohm in a set-point leg")
        out.append((ref, o, parse_tol(c.value(ref))))
        cur = nxt
    if cur != b:
        c.fail("R4", "design", f"{sp}: leg '{name}': chain {' -> '.join(leg['r'])} ends on {cur}; expected {b} ({leg['to']})")
        return None
    return out


def r4_setpoints(c):
    fn = {"par": par, "log": math.log, "exp": math.exp, "sqrt": math.sqrt, "min": min, "max": max}
    for s in c.R.get("setpoints") or []:
        sp, unit = s["name"], s.get("unit", "")
        legs, ok = {}, True
        for name, leg in s["legs"].items():
            legs[name] = _leg(c, name, leg, sp)
            ok &= legs[name] is not None
        for grp in s.get("same_net") or []:
            ns = {c.node(x) for x in grp}
            if len(ns) != 1 or None in ns:
                c.fail("R4", "design", f"{sp}: {grp} must share one net; they are on {sorted(str(x) for x in ns)}")
        for q in s.get("requires") or []:
            o = c.ohms(q["ref"]) if q["ref"] in c.comps else None
            if o is None or abs(o - q["ohm"]) > 1e-9 + 1e-6 * q["ohm"]:
                c.fail("R4", "design", f"{sp}: needs {q['ref']} = {q['ohm']:g} ohm; the netlist has '{c.value(q['ref'])}'. {q['source']}")
        if not ok:
            continue
        const = {k: (v if isinstance(v, list) else [v, v, v]) for k, v in (s.get("const") or {}).items()}

        def ev(leg_scale, const_pick):
            env = dict(fn)
            for name, parts in legs.items():
                env[name] = sum(o * leg_scale.get(ref, 1.0) for ref, o, _ in parts)
            for k, v in const.items():
                env[k] = v[const_pick.get(k, 1)]
            return eval(s["expr"], {"__builtins__": {}}, env)   # expr comes from rules.yaml, a reviewed repo file

        try:
            nom = ev({}, {})
        except (ZeroDivisionError, ValueError, OverflowError) as e:
            c.fail("R4", "design", f"{sp}: cannot be evaluated from the netlist values ({type(e).__name__}: a 0 ohm or impossible value in {s['expr']!r}). {s['source']}")
            continue
        lo = hi = nom
        notol = []
        if not s.get("nominal_only"):
            rs = [(ref, t) for parts in legs.values() for ref, _, t in parts]
            notol = sorted({ref for ref, t in rs if t is None})
            rvars = sorted({(ref, t) for ref, t in rs if t})
            cvars = [k for k, v in const.items() if v[0] != v[2]]
            for combo in itertools.product((0, 1), repeat=len(rvars) + len(cvars)):
                scale = {ref: 1 + (t if bit else -t) for (ref, t), bit in zip(rvars, combo)}
                pick = {k: (2 if bit else 0) for k, bit in zip(cvars, combo[len(rvars):])}
                try:
                    x = ev(scale, pick)
                except (ZeroDivisionError, ValueError, OverflowError):
                    continue
                lo, hi = min(lo, x), max(hi, x)
        txt = f"{sp}: nominal {nom:.4g} {unit}" + ("" if s.get("nominal_only") else f", worst case {lo:.4g} to {hi:.4g} {unit}")
        bad = False
        for ref in notol:
            c.fail("R4", "data", f"{sp}: no tolerance in the value of {ref} ('{c.value(ref)}'): its spread is not in the worst case")
        w = s.get("window")
        if w:
            wmin = -math.inf if w[0] is None else w[0]
            wmax = math.inf if w[1] is None else w[1]
            wtxt = f"window {'-' if w[0] is None else w[0]} to {'-' if w[1] is None else w[1]} {unit}"
            if not wmin <= nom <= wmax:
                c.fail("R4", "design", f"{txt}: NOMINAL outside the {wtxt} ({s['window_source']}). {s['source']}")
                bad = True
            elif not (wmin <= lo and hi <= wmax):
                c.fail("R4", "design", f"{txt}: nominal inside, WORST CASE outside the {wtxt} ({s['window_source']}). {s['source']}")
                bad = True
        if s.get("expect") is not None:
            tol = s.get("expect_tol_abs", abs(s["expect"]) * s.get("expect_tol", 0.01))
            if abs(nom - s["expect"]) > tol:
                c.fail("R4", "design", f"{txt}: the calc states {s['expect']} {unit} (+/-{tol:.3g}); the netlist values do not reproduce it. {s['source']}")
                bad = True
        if not bad:
            c.note(f"R4 {txt}" + (f", window {w[0]} to {w[1]}" if w else "") + (f", calc {s['expect']}" if s.get("expect") is not None else "") + " ok")


# ------------------------------------------------------------------------------------------------------------- R5
def r5_connectors(c):
    table = c.R.get("connectors") or {}
    for ref in sorted(c.comps):
        if re.match(r"J\d+$", ref) and ref not in table:
            c.fail("R5", "entry", f"connector {ref} is not in rules.yaml: no expected net per circuit ({str(c.comps[ref].get('role', ''))[:60]})")
    for j, e in table.items():
        if j not in c.comps:
            c.fail("R5", "entry", f"{j} is in rules.yaml but not in the netlist")
            continue
        want = {str(k): v for k, v in e["pins"].items()}
        have = {p.split(".", 1)[1] for p in c.pins(j)}
        for pin in sorted(have - set(want)):
            c.fail("R5", "entry", f"{j}.{pin} has no expected net in rules.yaml (it is on {c.seen.get(j + '.' + pin)})")
        for pin, w in want.items():
            key = f"{j}.{pin}"
            got = c.seen.get(key)
            if got is None:
                c.fail("R5", "design", f"{key} does not exist in the netlist; expected {w} ({e['source']})")
            elif isinstance(w, dict):
                ok, _ = c.reaches(c.net_of(key), c.node(w["reaches"]))
                if not ok:
                    c.fail("R5", "design", f"{key} is on {got}; expected to reach {w['reaches']} ({c.node(w['reaches'])}) directly or through one resistor ({e['source']})")
            elif got != w:
                c.fail("R5", "design", f"{key} is on {got}; expected {w} ({e['source']})")
        if not c.kicad:      # the pin plan written in the part's own text must not contradict its nets
            txt = str(c.comps[j].get("role", "")) + " " + str(c.comps[j].get("note", ""))
            for pin, word in sorted(set(re.findall(r"(?:pin|circuit) (\d+) = ([^,;.:)]+)", txt))):
                got, wd = c.seen.get(f"{j}.{pin}"), word.strip().lower()
                if (wd.startswith("gnd") and got != "GND") or (wd.startswith(("port +", "pv+", "pack +")) and got == "GND"):
                    c.fail("R5", "design", f"{j}: text says '{pin} = {word.strip()}' but the net is {got}")


# ------------------------------------------------------------------------------------------------------------- R6
def r6_caps(c):
    unchecked, strict, n = [], [], 0
    for ref in sorted(c.comps):
        comp = c.comps[ref]
        ps = c.pins(ref)
        if not re.match(r"C\d+$", ref) or len(ps) != 2:
            continue
        n += 1
        val, tag = c.value(ref), " (DNP footprint)" if comp.get("dnp") else ""
        names = {p.split(".")[1] for p in ps}
        if names == {"P", "N"}:
            lp, ln = c.level(c.net_of(f"{ref}.P")), c.level(c.net_of(f"{ref}.N"))
            if lp is not None and ln is not None and ln > lp:
                c.fail("R6c", "design", f"{ref}{tag} ({val}) is polarised and reversed: N on {c.net_of(ref + '.N')} ({ln:g} V), P on {c.net_of(ref + '.P')} ({lp:g} V)")
        m = re.search(r"(\d+(?:\.\d+)?)\s*V\b", val)
        ceramic = bool(re.search(CERAMIC, val))
        if not ceramic and not re.search(OTHER_DIELECTRIC, val, re.I):
            c.fail("R6e", "data", f"{ref}{tag}: no dielectric in the value '{val}' (ground truth 16.1, 18.2); judged at the ceramic 50 % limit")
            ceramic = True
        if not m:
            c.fail("R6d", "data", f"{ref}{tag}: no rated voltage in the value '{val}'")
            continue
        rated, lim = float(m.group(1)), 0.5 if ceramic else 0.8
        n1, n2 = c.net_of(ps[0]), c.net_of(ps[1])
        l1, l2 = c.level(n1), c.level(n2)
        if l1 is None or l2 is None:
            unchecked.append(ref)
            continue
        (s1, m1), (s2, m2) = c.steady(n1), c.steady(n2)
        vclamp = abs(l1 - l2)
        # a node that rides on a clamp-level net (bootstrap, charge pump) keeps the declared difference
        vsteady = abs(s1 - s2) if (m1 or l1 == 0) and (m2 or l2 == 0) or not (m1 or m2) else vclamp
        where = n1 if n2 == "GND" else n2 if n1 == "GND" else f"{n1} / {n2}"
        if vsteady > lim * rated + 1e-9:
            c.fail("R6a", "design", f"{ref}{tag} ({val}) on {where}: steady state {vsteady:g} V = {vsteady / rated * 100:.0f} % of {rated:g} V, "
                                    f"limit {lim * 100:.0f} % ({'ceramic' if ceramic else 'non-ceramic'}, ground truth 16.1)")
        elif vclamp > lim * rated + 1e-9:
            strict.append(f"{ref} {vclamp / rated * 100:.0f} %")
        if vclamp > rated + 1e-9:
            c.fail("R6b", "design", f"{ref}{tag} ({val}) on {where}: clamp level {vclamp:g} V is above 100 % of the {rated:g} V rating")
    c.note(f"R6 capacitors examined: {n}; no level for one of the nets (not checked): {len(unchecked)} {unchecked[:12]}")
    c.r6_strict = strict


# ------------------------------------------------------------------------------------------------------------- R7
def r7_logic(c):
    for dom in c.R.get("logic_domains") or []:
        rail = dom["rail"]
        lim = c.level(rail)
        if lim is None:
            c.fail("R7", "entry", f"{dom['name']}: rail {rail} has no voltage")
            continue
        pins = list(dom.get("pins") or [])
        for part in dom.get("parts") or []:
            pins += c.pins(part)
        done = set()
        for p in pins:
            n = c.net_of(p)
            if n is None or n in done or n == "GND" or n == rail:
                continue
            done.add(n)
            if c.is_power(n) and c.level(n) is not None:
                if c.level(n) > lim + 1e-9:
                    c.fail("R7", "design", f"{p} ({dom['name']}, {lim:g} V) is directly on {n} ({c.level(n):g} V). {dom['source']}")
                continue
            typed = c.level(n)
            if typed is not None and typed > lim + 1e-9:
                c.fail("R7", "design", f"net {n} holds {p} ({dom['name']}) and is typed {typed:g} V, above the {rail} level {lim:g} V")
            v, reached = c.solve(n)
            if v is not None and v > lim + 0.005:
                ups = ", ".join(f"{k} {x:g} V" for k, x in sorted(reached.items()) if x > lim)
                c.fail("R7", "design", f"{p} ({dom['name']}) on {n}: fitted resistors tie it to {ups}; DC level {v:.2f} V with every driver "
                                       f"high-impedance, above {rail} {lim:g} V. {dom['source']}")


# ------------------------------------------------------------------------------------------------------------- R8
def r8_tbd(c):
    dnp_placeholders = []
    for ref in sorted(c.comps):
        comp = c.comps[ref]
        val = c.value(ref)
        if comp.get("dnp"):
            if re.search(r"TBD|placeholder", val, re.I):
                dnp_placeholders.append(ref)
            continue
        role = str(comp.get("role", ""))[:50]
        if "TBD" in val:
            c.fail("R8", "data", f"{ref}: value is TBD ({role})")
        elif re.search(r"placeholder", val, re.I):
            c.fail("R8", "data", f"{ref}: placeholder value '{val[:50]}' ({role})")
        elif not val.strip() and re.match(r"(R|C|L|F)\d+$", ref):
            c.fail("R8", "data", f"{ref}: no value ({role})")
        if comp.get("lcsc") == "TBD":
            c.fail("R8", "data", f"{ref}: no LCSC number (lcsc: TBD) ({comp.get('part', role)})")
        if "STILL OPEN FOR DECISION" in str(comp.get("note", "")):
            c.fail("R8", "data", f"{ref}: the part choice is marked 'STILL OPEN FOR DECISION' ({comp.get('part', role)})")
    if dnp_placeholders:
        c.note(f"R8 DNP footprints with a placeholder or TBD value (not failed): {dnp_placeholders}")


# ------------------------------------------------------------------------------------------------------------- R9
def r9_decoupling(c):
    table, none = c.R.get("supply_pins") or {}, c.R.get("no_supply_pin") or {}
    for ref in sorted(c.comps):
        if re.match(r"U\d+$", ref) and ref not in table and ref not in none:
            c.fail("R9", "entry", f"IC {ref} has no supply pins listed in rules.yaml: decoupling not checked")
    for ref, e in table.items():
        if ref not in c.comps:
            c.fail("R9", "entry", f"{ref} is in rules.yaml supply_pins but not in the netlist")
            continue
        blk, done = c.comps[ref].get("block"), set()
        for pin in e["pins"]:
            n = c.net_of(f"{ref}.{pin}")
            if n is None:
                c.fail("R9", "design", f"{ref}.{pin} is a supply pin and is on no net ({e['source']})")
                continue
            if n in done:
                continue
            done.add(n)
            caps = [p.split(".")[0] for p in c.nets[n]["pins"] if re.match(r"C\d+\.", p)]
            good = [x for x in caps if c.fitted(x) and c.comps[x].get("block") == blk and c.other_net(x, n) == "GND"]
            if not good:
                c.fail("R9", "design", f"{ref}.{pin} (supply pin on {n}): no fitted capacitor from {n} to GND in block {blk} ({e['source']})")


# ------------------------------------------------------------------------------------------------------------ R10
def r10_rails(c):
    ok = c.R.get("intended_links") or {}
    for ref in sorted(c.comps):
        if len(c.pins(ref)) != 2 or not re.match(r"(R|JP|F)\d+$", ref):
            continue
        o = c.ohms(ref)
        if not (ref.startswith(("JP", "F")) or (o is not None and o <= 0.1)):
            continue
        a, b = c.two_nets(ref)
        if a and b and a != b and c.is_power(a) and c.is_power(b) and ref not in ok:
            state = "not fitted" if c.comps[ref].get("dnp") else "fitted" if o is not None or ref.startswith("F") else "open jumper"
            c.fail("R10", "design", f"{ref} ('{c.value(ref)[:30]}', {state}) joins two power rails, {a} ({c.level(a)} V) and {b} ({c.level(b)} V), "
                                    f"and is not listed in rules.yaml intended_links")
    for ref in ok:
        if ref not in c.comps:
            c.note(f"R10 intended link {ref} is not in the netlist")


# ------------------------------------------------------------------------------------------------------------ R11
def r11_diodes(c):
    exc = c.R.get("diode_exceptions") or {}
    for ref in sorted(c.comps):
        if {p.split(".")[1] for p in c.pins(ref)} != {"A", "K"}:
            continue
        na, nk = c.net_of(f"{ref}.A"), c.net_of(f"{ref}.K")
        la, lk = c.level(na) if na else None, c.level(nk) if nk else None
        bad = None
        if nk == "GND" and na != "GND":
            bad = f"cathode on GND, anode on {na}"
        elif la is not None and lk is not None and la > lk + 1e-9:
            bad = f"anode on {na} ({la:g} V), cathode on {nk} ({lk:g} V): forward biased by the declared levels"
        if bad and ref in exc:
            c.note(f"R11 {ref}: {bad}; listed exception: {exc[ref]}")
        elif bad:
            c.fail("R11", "design", f"{ref} ({str(c.comps[ref].get('part') or c.value(ref))[:30]}): {bad}. A / K parts must have the cathode on the higher net "
                                    f"(list it in rules.yaml diode_exceptions if it conducts by design)")


# ------------------------------------------------------------------------------------------------------------ R12
def r12_relations(c):
    for r in c.R.get("relations") or []:
        if "same" in r:
            got = {x: c.node(x) for x in r["same"]}
            if None in got.values() or len(set(got.values())) != 1:
                c.fail("R12", "design", f"{' = '.join(r['same'])} must share one net; they are on {got}. {r['source']}")
        elif "via_r" in r:
            a, b = r["via_r"]
            ok, why = c.reaches(c.node(a), c.node(b), r.get("max_ohm"))
            if not ok:
                c.fail("R12", "design", f"{a} ({c.node(a)}) must reach {b} ({c.node(b)}) directly or through one resistor{'; ' + why if why else ''}. {r['source']}")
        elif "between" in r:
            part = r["between"]
            ends = {c.root(x) for x in c.two_nets(part) if x}
            want = {c.root(c.node(r["a"]) or "?a"), c.root(c.node(r["b"]) or "?b")}
            if part not in c.comps or ends != want:
                c.fail("R12", "design", f"{part} must sit between {r['a']} ({c.node(r['a'])}) and {r['b']} ({c.node(r['b'])}); it is on {c.two_nets(part)}. {r['source']}")


# ------------------------------------------------------------------------------------------------------------ R13
def r13_levels(c):
    untabled = []
    for n, d in c.nets.items():
        typed = d.get("v")
        if n in c.rails:
            if isinstance(typed, (int, float)) and abs(typed - c.rails[n]) > 1e-9:
                c.fail("R13", "design", f"net {n} is typed {typed} V; rules.yaml rails gives {c.rails[n]:g} V ({c.R['rails'][n]['source']}). "
                                        f"The capacitor and logic rules use the rules.yaml figure")
        elif str(d.get("class", "")).startswith("power"):
            untabled.append(n)
    for n in c.rails:
        if n not in c.nets:
            c.note(f"R13 rail {n} of rules.yaml is not in the netlist")
    c.note(f"R13 power nets taken at their typed v (not in the rules.yaml rail table): {len(untabled)}")


RULES = [("R1", r1_sense), ("R2", r2_enable), ("R3", r3_i2c), ("R4", r4_setpoints), ("R5", r5_connectors), ("R6", r6_caps),
         ("R7", r7_logic), ("R8", r8_tbd), ("R9", r9_decoupling), ("R10", r10_rails), ("R11", r11_diodes),
         ("R12", r12_relations), ("R13", r13_levels)]

LIMITS = [
    "no placement: decoupling is checked for presence in the block, not for the 2 mm distance (R9)",
    "no DC-bias derating of ceramics; no rating check on FETs, diodes, TVS, resistors, inductors, fuses, connectors; no current, no temperature (R6 is capacitors and voltage only)",
    "DC solve (R2, R7) sees resistors, 0 ohm parts, links and fuses; diodes, FETs and IC outputs are open; a level driven by an IC is not modelled",
    "sequential logic is not evaluated: the power-up state of the port latches rests on the supervisor (R2)",
    "R4 'nominal only' entries have no spread; the TS entries rest on an ASSUMED NTC (B3380)",
    "R11 uses declared net levels; bidirectional TVS parts have no orientation",
    "R12 checks the listed relations, not every pin of every IC (that is the 20.1 pin audit)",
    "entries marked 'block file only: NOT independently sourced' guard against drift only",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    ap.add_argument("--rules")
    ap.add_argument("--kicad-netlist")
    ap.add_argument("-q", action="store_true")
    a = ap.parse_args()
    comps, nets, nc, seen, errs0, warn0, nb = load(a.dir)
    src = f"intent block files ({a.dir or 'state/intent'})"
    if a.kicad_netlist:
        comps, nets, nc, seen, errs0, warn0, nb = load_kicad(a.kicad_netlist, (comps, nets))
        src = f"KiCad netlist {a.kicad_netlist} (net voltage / class / block from the intent by name)"
    try:
        R = load_yaml(a.rules or (ROOT / "state/intent/rules.yaml"))
    except ValueError as e:
        print("ERROR rules file:", e)
        print("RESULT: FAIL")
        return 1
    c = Ctx(comps, nets, nc, seen, R, kicad=bool(a.kicad_netlist))
    c.r6_strict = []
    for rid, fn in RULES:
        try:
            fn(c)
        except Exception as e:  # a rule that cannot run is a failure line, never a traceback
            c.fail(rid, "crash", f"rule could not run: {type(e).__name__}: {e}")

    # R14: accepted open findings
    accepted = R.get("accepted_open") or []
    used = set()
    open_fails = []
    for f in c.fails:
        hit = next((e for e in accepted if f.startswith(e["line"])), None)
        if hit:
            used.add(hit["line"])
        else:
            open_fails.append(f)
    stale_acc = [e for e in accepted if e["line"] not in used]
    for e in stale_acc:
        open_fails.append(f"R14 [entry] accepted finding no longer fires: '{e['line']}' ({e.get('id')}): remove it from rules.yaml accepted_open")

    print(f"source: {src}")
    print(f"components: {len(comps)}  nets: {len(nets)}  rules file: {a.rules or 'state/intent/rules.yaml'}")
    print("R6 reads every capacitor twice: steady-state voltage against 50 % (ceramic) / 80 % (other) of rating (R6a), and the")
    print("   surge clamp level against 100 % of rating (R6b). Holding the CLAMP level against 50 % / 80 % is the stricter reading")
    print(f"   of ground truth 16.1: {len(c.r6_strict)} more part(s) would fail under it" + (f": {', '.join(c.r6_strict)}" if c.r6_strict else "") + ". Owner's choice.")
    if not a.q:
        for w in warn0:
            if a.kicad_netlist:
                print("NOTE", w)
        for n in c.notes:
            print("NOTE", n)
    for w in c.warns:
        print("WARN", w)
    for e in errs0:
        print("ERROR", e)
    for f in c.fails:
        acc = next((e for e in accepted if f.startswith(e["line"])), None)
        print("FAIL", f + (f"  [ACCEPTED OPEN: {acc.get('id')}, {acc.get('owner')}]" if acc else ""))
    for e in stale_acc:
        print("FAIL", open_fails[-len(stale_acc):][stale_acc.index(e)])
    by, bc = {}, {}
    for f in c.fails:
        rid = re.match(r"R\d+", f).group(0)
        cls = re.search(r"\[(\w+)\]", f).group(1)
        by[rid] = by.get(rid, 0) + 1
        bc[cls] = bc.get(cls, 0) + 1
    print("NOT COVERED (no sourced expectation; see rules.yaml not_covered):")
    for x in R.get("not_covered") or []:
        print("   -", x)
    print("KNOWN LIMITS of this script:")
    for x in LIMITS:
        print("   -", x)
    print("structural errors:", len(errs0))
    print("rule failures:", len(c.fails), dict(sorted(by.items(), key=lambda kv: int(kv[0][1:]))))
    print("by class:", dict(sorted(bc.items())), f" accepted open: {len(c.fails) + len(stale_acc) - len(open_fails)}  not accepted: {len(open_fails)}")
    bad = bool(open_fails or errs0)
    print("RESULT:", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
