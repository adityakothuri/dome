#!/usr/bin/env python3
"""Electrical rule checks on a netlist (ground truth section 6 item 4 and 20.4; critics 2026-12-02_intent_rule_checks.md
and 2026-12-02_fallbacks_b12r2_checks.md).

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
                 RP2350 E9 bound: an enable net that the typical pad leak lifts over the off level of the part it
                 drives is a FAIL of class design, one line per net, with the bench check that clears it named
                 (it was one WARN line until critic 2026-12-02 fallbacks: 'a WARN will be read as green')
  R3  i2c        every bus: pull-up count per line, pull-up rail, pull-up value, every part on the bus listed, SDA and
                 SCL pins on the right lines, address resolved from the strap pins, no collision
  R4  setpt      every listed set-point and threshold: the named resistors really sit between the named nodes
                 (topology), then nominal and worst case (datasheet spread x resistor tolerance) against the window
                 of the requirement or calc, and the nominal against the figure the calc states.
                 The fallback levels are set-points here too: CE pin with the disable link in and out, and each
                 force-on divider against the rising enable threshold of the part it forces
  R5  conn       every connector is listed and every circuit is on its expected net
  R6  caps       three readings of the voltage rule, each counted by itself and named in the output header:
                 R6a steady-state voltage <= 50 % (ceramic) / 80 % (other) of rating (ground truth 16.1);
                 R6b surge clamp level <= 100 % of rating (every capacitor);
                 R6f surge clamp level <= 80 % of rating for NON-ceramic capacitors (16.1: 'all other parts <= 80 %
                     of their voltage rating at worst case'; critic 2026-12-02 fallbacks M5);
                 not failed, counted in the header: ceramics whose clamp level is over 50 % (16.1 words the ceramic
                 limit 'used at', read as the working voltage);
                 R6c polarity of P / N parts; R6d rated voltage present; R6e dielectric present
  R7  logic      no 3.3 V-only pin on a higher rail, directly or through fitted resistors (DC solve), and no net
                 holding such a pin typed above its rail
  R8  tbd        no fitted part with a TBD or placeholder value, an open part decision, or no LCSC number
  R9  decouple   the net of every IC supply pin has a fitted capacitor to GND in the same block (presence only);
                 where an entry names the capacitor of a pin (`caps`) that part must be the one, and where it gives a
                 datasheet minimum (`min_uF`) the nominal value must reach it (the ideal-diode controllers)
  R10 rails      no 0 ohm part, link, shunt, fuse or jumper between two power rails unless listed as intended
  R11 diode      A / K parts: cathode on the higher net (anode on GND for a clamp), exceptions listed
  R12 pins       pin relations of the reference circuits (FET drain / gate / source, switch nodes, bootstrap);
                 a `between` capacitor may carry a minimum value, a `via_r` pair a maximum resistance
  R13 levels     the voltage typed on a net agrees with the sourced rail table
  R14 baseline   accepted-open-findings mechanism (the list is empty until the owner accepts something)
  R15 source     every rail of the rules.yaml rail table has a named source, and a fitted path from it in the default
                 build: through fitted links, 0 ohm parts, shunts, fuses, inductors and the pass parts the entry lists
                 (FET drain-source, diode); a link left out or an open jumper on the way is a FAIL
  R16 build      default build state: every link, jumper, option and protection part listed is fitted / not fitted /
                 open as the block notes say; every JP part and every not-fitted part of the netlist must be listed;
                 'exactly one of' groups (strap pairs)
  R17 fallback   wiring of the fallback, bring-up and force-on parts: each landing pad, disable link, force-on jumper
                 and its series resistor, and each clamp sits on the exact net of the pin it is named for
  R18 connrate   connectors: the part number is the listed one, and the current of each circuit (the net's `i` field
                 divided by the circuits of that connector on the net) is <= 80 % of the terminal rating (16.1, INT-003)
  R19 fuse       every fuse is listed, with the ampere value and part number of its calc
  R20 timing     listed timing capacitors: position, value, and the time the datasheet equation gives against the calc
  R21 clampret   a diode with one end on a net that holds a logic-domain pin (RP2350 pad, ADC input, Pi GPIO) has its
                 other end on that domain's rail or on GND, nowhere else
  R22 zener      every zener is listed: part number, zener voltage, cathode on the pin it protects, anode on its
                 return, and the maximum zener voltage under the absolute maximum of that pin
  R23 packiso    pack isolation (DECISIONS D-026 item 2, 'packs must not be ABLE to charge each other'): in the
                 default build no pack terminal can be reached from another pack terminal along conducting parts.
                 CLOSED WORLD (critic 2026-12-02 v4 H9): every fitted part with two or more pins conducts between
                 its pins, whatever its reference and pin names, unless it is
                   - a FET (D to S both ways, taken as on; the gate does not conduct), a transistor (all three pins),
                     a diode with A / K pins (anode to cathode; a zener or TVS both ways);
                   - a listed ideal-diode FET: source to drain only, and only while ALL SIX controller pins are where
                     the row puts them: ANODE = source, CATHODE = drain, GATE = gate with nothing else on the gate
                     net, VCAP + its capacitor alone on the pump net with the capacitor to ANODE, GND on GND, EN +
                     its resistor + its test pad alone on the EN net with the resistor to the listed feed;
                   - exempted in rules.yaml non_conducting (empty today: capacitors are walked as conductors);
                   - a part with three or more pins and a row in rules.yaml classified, which says which pins
                     conduct inside it (with the datasheet line). Such a part WITHOUT a row, on a pack node, a
                     bus or any net that can feed a pack, is a FAIL and is walked as conducting between all pins.
                 So every pack-to-pack path that exists on the board must cross at least one ideal diode against
                 its direction, in each direction (two opposing ideal diodes).
                 Not read from the table (a table edit cannot switch them off): the walk stops at GND only; the
                 packs are the power circuits of every connector whose role starts with battery / pack / B-pack,
                 and the table must name exactly those; every other connector power circuit in reach of a pack
                 must be listed as another source. Table self-test on every run: each pack deleted, each pack
                 node and bus added to stop_nets, each row deleted in turn; an edit that gives no FAIL is a FAIL.
                 Also: every FET on a pack node or a listed bus that is an ideal diode must be listed

  R24 isolated   a net found from its anchor pin holds exactly its listed members (plus listed footprints while not fitted)
  R25 testpad    (V6d) a fitted TP pin on every rail (rails table and rail_sources) and on the net of every listed IC enable
                 pin (test_pads en_pins); a net NAMED like an enable (_EN, _ENP, _CE_PIN, _DEN, _DENP) needs a pad on itself or
                 across one fitted resistor on a required enable net; exemptions carry a reason and FAIL when stale.
                 Not covered: 16.3's 'every I2C bus and every analog sense line'
  R26 flexcap    (V6g, critic 2026-12-03_plan_freeze H2) every ceramic capacitor with a pin on a battery-connected net (flex_caps.nets) is a listed
                 soft-termination part (flex_caps.soft_parts: maker statement, LCSC number, same capacitance / voltage / size as its value text) or is
                 listed OPEN (one FAIL line per OPEN value group, kept visible); a placement note on each (intent block files only)
  R27 offpath    (V7) the dock charge paths the Pi switches off are walked with every gate off (rules.yaml off_paths)
  R28 chgsense   (D-044, 3 Dec 2026) every pack's charge path (the charge FET of its rules.yaml pack_isolation row, source net
                 read from the netlist) is joined to the charger rail by exactly one fitted shunt of max_shunt_ohm or less,
                 nothing fitted beside it, and that shunt is a sense_pairs entry (rules.yaml charge_sense)
  R29 pvtvs     (D-067, 4 Dec 2026, critic 2026-12-04_solar_audit H4) every fitted 2-pin part across a listed PV position (rules.yaml pv_tvs:
                 PV_POS-PV_NEG line to line, PV_NEG-GND across Q201) has a rating row for its part number (a part with no row FAILs); its
                 stand-off VRWM >= the cold Voc; its breakdown minimum at the cold temperature (VBR min x (1 - k x (25 - T cold)), k ASSUMED)
                 above the ACOV worst-case maximum (read from the R4 ACOV row) on the line-to-line position and above the cold Voc on every
                 position; its clamp VC at IPP under the position's limit (D-072: rows matched by part AND lcsc; every fitted D-part on a
                 net of declared v >= 40 V is checked, rectifiers by VRRM) (85 V VAC abs max / 100 V Q201) unless an accepted_vc row with that
                 VC exists (then a NOTE naming the exception); unidirectional parts with the cathode on the listed net; at least min_count parts

KNOWN LIMITS (also printed at the end of every run):
  - No placement: 'decoupling within 2 mm' is not checked, only presence (R9).
  - R6 does not apply DC-bias derating (16.1 'after DC-bias derating'), and covers capacitors only. Ratings covered
    elsewhere: connector current (R18, listed connectors), fuse value (R19), zener voltage against a pin limit (R22).
    Still not covered: FET, diode, TVS, resistor and inductor ratings, fuse voltage and interrupting rating, connector
    voltage, temperature (ground truth 20.4 derating script is a separate tool: state/calcs/derating.py).
  - R15 is a connectivity walk, not a simulation: a FET or diode named in `via` counts as a path when it is fitted,
    whatever its gate does. Power nets outside the rail table are not required to have a source (counted in a NOTE).
  - R16 / R17 expectations come from the block notes (same author as the netlist): they guard drift from the stated
    default build, not a wrong first choice. Whether a fallback WORKS is not shown by them (critic C1: the external
    charger landing is under a STOP note; R17 only holds the pads where the note says they are).
  - R18 uses the `i` typed on the net; a net with no `i` is not checked. R20 nominal only. R21 sees diodes only
    (A / K parts): a level that an IC output or a 2-pin TVS puts on a logic net is not modelled.
  - One author wrote rules.yaml and the block files: entries sourced from a block note or from the author's own
    DECISIONS entry guard drift only (critic 2026-12-02 fallbacks, 'structural limit').
  - R6 on a capacitor between two non-ground nets uses the difference of the two declared levels.
  - R2 / R7 DC solve: resistors, 0 ohm parts, links and fuses only. Diodes, FETs and IC outputs are open. A level an
    IC drives onto a net is not modelled; only the typed `v` of the net itself is compared (R7).
  - R2 does not evaluate sequential logic: the port latches' power-up state rests on the supervisor (not checked).
  - R4 corners assume each quantity is monotonic between its limits; 'nominal_only' entries have no spread at all.
  - R11 uses declared net levels; a bidirectional TVS (pins 1, 2) has no orientation to check.
  - R12 covers the relations written in rules.yaml, not every pin of every IC (that is the 20.1 pin audit).
  - R23 is a static walk of the default build: it does not model a failed part (one shorted diode FET or one gate
    stuck high breaks the guarantee: critic 2026-12-02 pack_isolation_a2 H1) or leakage (the uA figures of an IC
    pin). The inside of an IC is what its row in rules.yaml classified says, no more: a wrong row is not caught,
    and the BQ25756 row rests on pin types (printed as a NOTE). A part with three or more pins that touches no net
    able to feed a pack needs no row and is not walked. Packs are recognised by the connector's role text: on a
    KiCad netlist without the Description field every pack fails as 'not a battery connector'. A path through
    resistors of any value is a FAIL (its total resistance is printed): no leakage figure is on file to accept
    one against (D-026 has no requirement id, critic M10).
  - On a KiCad netlist: voltage, class and block come from the intent by name; text checks on role / note are skipped.
  - Entries marked 'block file only: NOT independently sourced' in rules.yaml guard against drift only.
"""
import argparse
import copy
import heapq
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
        self.sp_results = {}
        self.comps, self.nets, self.nc, self.seen, self.R, self.kicad = comps, nets, nc, seen, R, kicad
        self.fails, self.notes, self.warns = [], [], []
        self.mcu = R.get("mcu", "U801")
        self.rails = {k: float(v["v"]) for k, v in (R.get("rails") or {}).items()}
        self._graph = None
        self._pins = None

    # ---- results
    sp_results = None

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
        if self._pins is None:   # index once: `seen` does not change during a run
            self._pins = {}
            for p in self.seen:
                self._pins.setdefault(p.split(".")[0], []).append(p)
            for v in self._pins.values():
                v.sort()
        return list(self._pins.get(ref, ()))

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

    def build_state(self, ref):
        """'not_fitted' (dnp), 'open' (a JP part with no value: a header or solder jumper left open), else 'fitted'."""
        if ref not in self.comps:
            return None
        if self.comps[ref].get("dnp"):
            return "not_fitted"
        if ref.startswith("JP") and not self.value(ref).strip():
            return "open"
        return "fitted"

    def is_short(self, ref):
        """Fitted 2-pin part that conducts DC like a wire: 0.1 ohm or less (0R, link, shunt) or a fuse."""
        if not self.fitted(ref) or len(self.pins(ref)) != 2:
            return False
        o = self.ohms(ref)
        return (o is not None and o <= 0.1 and ref[0] in "RJ") or ref.startswith("F") or ref.startswith("NT")   # D-089a: a net tie is copper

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
            if end is None:   # D-089a: a Kelvin tap may reach its shunt pad through one net tie (NT part: copper, 0 ohm)
                for p in c.nets.get(n, {}).get("pins", []):
                    t = p.split(".")[0]
                    if t.startswith("NT") and c.other_net(t, n) in ends:
                        end = c.other_net(t, n)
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
            c.fail("R2", "design", f"enable net {n}: {v:.2f} V with the {R.get('pad_leak_label', 'RP2350 E9 pad leak')} ({R.get('e9_leak_uA')} uA) through its pull-down, "
                                   f"over the {e['off_below']} V off level of the part it drives ({e['source']}). OPEN FINDING ({R.get('e9_source')}). "
                                   f"Cleared only by: {R.get('e9_clear', 'NOT STATED in rules.yaml e9_clear')}")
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

        walk_ohm = None
        if s.get("walk"):
            # D-068 (critic 2026-12-04_D062_D067 M2): resistance from the node to GND through every fitted resistor, link and fuse,
            # with every FET, diode and IC pin open (the DC network of R2 / R7). A 0 ohm bridge to GND gives 0.
            wn = c.node(s["walk"]["from"])
            if wn is None:
                c.fail("R4", "design", f"{sp}: walk start {s['walk']['from']} is not on a net"); continue
            v_open, reached = c.solve(wn, inject=0.0)
            v_inj, _ = c.solve(wn, inject=1e-3)
            gnd = c.root("GND")
            if v_inj is None or set(reached) != {gnd} or v_open is None or abs(v_open) > 1e-9:
                c.fail("R4", "design", f"{sp}: from {s['walk']['from']} the DC network reaches {sorted(str(x) for x in reached) or 'nothing'}, not GND alone: the walk cannot give a resistance to GND. {s['source']}"); continue
            walk_ohm = v_inj / 1e-3
            if s["walk"].get("single_faults") and s.get("window") and s["window"][1] is not None:
                # D-073 / D-074: one component failure at a time on the walked network: each capacitor shorted; each FET with a pin on it
                # shorted drain-source and drain-gate. Each case is solved with the same DC network; the ceiling expr must stay in the window.
                comp_nets = set()
                todo = [wn]
                seen_n = set()
                while todo:   # nets reachable from the start through resistors (any value) and the FET / capacitor pins on them
                    n = todo.pop()
                    if n in seen_n:
                        continue
                    seen_n.add(n)
                    for ref in c.comps:
                        ps = c.pins(ref)
                        nets_r = [c.net_of(x) for x in ps]
                        if n in nets_r and (ref.startswith("R") or ref.startswith("Q")) and c.fitted(ref):
                            for m in nets_r:
                                if m and m != "GND" and m not in seen_n and not c.is_power(m):
                                    todo.append(m)
                cases = []
                for ref in sorted(c.comps):
                    if not c.fitted(ref):
                        continue
                    pn = {x.split(".")[1]: c.net_of(x) for x in c.pins(ref)}
                    if ref.startswith("C") and len(pn) == 2 and set(pn.values()) & seen_n:
                        cases.append((f"{ref} shorted", [tuple(pn.values())]))
                    if ref.startswith("Q") and "D" in pn and "S" in pn and "G" in pn and (set(pn.values()) & seen_n):
                        cases.append((f"{ref} drain-source short", [(pn["D"], pn["S"])]))
                        cases.append((f"{ref} drain-gate short", [(pn["D"], pn["G"])]))
                k_hi = (s.get("const") or {}).get("k", [None, None, None])
                k_hi = k_hi[2] if isinstance(k_hi, list) else k_hi
                worst = None
                for label, pairs in cases:
                    saved = c.is_short
                    # D-076: FETs whose gates are driven by hardware with no Pi (rules.yaml walk.on_fets) are taken as ON in every case
                    for fon in s["walk"].get("on_fets") or []:
                        if fon in c.comps and c.fitted(fon):
                            pairs = pairs + [(c.net_of(f"{fon}.D"), c.net_of(f"{fon}.S"))]
                    extra = {frozenset(p) for p in pairs if p[0] and p[1] and p[0] != p[1]}
                    if not extra:
                        continue
                    c._graph = None
                    c._build()
                    find, fixed, edges = c._graph
                    roots = {}
                    for a_, b_ in (tuple(e) for e in extra):
                        ra, rb = find(a_), find(b_)
                        if ra != rb:
                            # add a near-zero resistor edge between the two roots
                            edges.setdefault(ra, []).append((rb, 1e-6, label))
                            edges.setdefault(rb, []).append((ra, 1e-6, label))
                    vi, reach = c.solve(wn, inject=1e-3)
                    c._graph = None
                    c.is_short = saved
                    if vi is None:
                        continue
                    rw_f = vi / 1e-3
                    val = (k_hi * 1000 / rw_f) if k_hi else None
                    if val is not None and (worst is None or val > worst[0]):
                        worst = (val, label, rw_f)
                    if val is not None and val > s["window"][1]:
                        c.fail("R4", "design", f"{sp}: single fault '{label}': the pin sees {rw_f:.0f} ohm, ceiling up to {val:.2f} {unit} with KICHG max, over the {s['window'][1]} {unit} window. {s['window_source']}")
                if worst:
                    c.note(f"R4 {sp}: single-fault scan of {len(cases)} cases, worst '{worst[1]}' {worst[0]:.2f} {unit} ({worst[2]:.0f} ohm)")
            if walk_ohm < 1.0:
                c.fail("R4", "design", f"{sp}: {s['walk']['from']} reaches GND through {walk_ohm:.3g} ohm with every switch off: a short to GND on the pin network (with RICHG pulled to GND the hardware limit is disabled, bq25756.txt p.7 note 2). {s['source']}"); continue

        def ev(leg_scale, const_pick):
            env = dict(fn)
            for name, parts in legs.items():
                env[name] = sum(o * leg_scale.get(ref, 1.0) for ref, o, _ in parts)
            if walk_ohm is not None:
                # the walked resistance takes the listed leg's tolerance (worst corner of the leg sum)
                lsum = sum(o for parts in legs.values() for _, o, _ in parts) or 1.0
                env[s["walk"]["var"]] = walk_ohm * sum(o * leg_scale.get(ref, 1.0) for parts in legs.values() for ref, o, _ in parts) / lsum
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
            if s.get("tcr"):
                # D-072 (critic 2026-12-04_D062_D067 L1): resistor TCR over a temperature swing on top of the tolerance (stricter)
                extra = s["tcr"]["ppm"] * 1e-6 * s["tcr"]["dT"]
                rs = [(ref, (t + extra) if t else t) for ref, t in rs]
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
        c.sp_results[sp] = (nom, lo, hi)   # R29 (D-067) reads the ACOV worst case from here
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
    c.r6_counts = {"R6a": 0, "R6a_dnp": 0, "R6b": 0, "R6f": 0}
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
        if vsteady > lim * rated + 1e-9:        # reading (a)
            c.fail("R6a", "design", f"{ref}{tag} ({val}) on {where}: steady state {vsteady:g} V = {vsteady / rated * 100:.0f} % of {rated:g} V, "
                                    f"limit {lim * 100:.0f} % ({'ceramic' if ceramic else 'non-ceramic'}, ground truth 16.1)")
            c.r6_counts["R6a"] += 1
            c.r6_counts["R6a_dnp"] += bool(comp.get("dnp"))
        if vclamp > rated + 1e-9:               # reading (b)
            c.fail("R6b", "design", f"{ref}{tag} ({val}) on {where}: clamp level {vclamp:g} V is above 100 % of the {rated:g} V rating")
            c.r6_counts["R6b"] += 1
        if not ceramic and vclamp > 0.8 * rated + 1e-9:     # reading (c)
            c.fail("R6f", "design", f"{ref}{tag} ({val}) on {where}: clamp level {vclamp:g} V = {vclamp / rated * 100:.0f} % of {rated:g} V, limit 80 % "
                                    f"(non-ceramic at worst case, ground truth 16.1; 7 item 3 asks rating >= 1.25 x worst case = {vclamp * 1.25:.0f} V). "
                                    f"The owner may accept it through rules.yaml accepted_open")
            c.r6_counts["R6f"] += 1
        elif ceramic and vclamp > 0.5 * rated + 1e-9 and vsteady <= lim * rated + 1e-9:
            strict.append(f"{ref} {vclamp / rated * 100:.0f} %")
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
                continue
            named = (e.get("caps") or {}).get(pin)
            if named:                 # the capacitor(s) the change list names for THIS pin of THIS part must be the ones found
                lost = [x for x in named if x not in good]
                if lost:
                    c.fail("R9", "design", f"{ref}.{pin} (supply pin on {n}): its own capacitor {', '.join(lost)} is missing, not fitted, or not between {n} and GND in block {blk} "
                                           f"(other capacitors on the net do not count for this pin) ({e['source']})")
                    continue
                good = list(named)
            need = (e.get("min_uF") or {}).get(pin)
            if need is not None:      # nominal capacitance from the net to GND in the block (no DC-bias derating)
                have = [parse_farads(c.value(x)) for x in good]
                if None in have:
                    c.fail("R9", "data", f"{ref}.{pin} (supply pin on {n}): the value of {good[have.index(None)]} does not start with a capacitance; minimum {need:g} uF cannot be checked ({e['source']})")
                elif sum(have) * 1e6 < need - 1e-12:
                    c.fail("R9", "design", f"{ref}.{pin} (supply pin on {n}): {sum(have) * 1e6:g} uF nominal from {n} to GND in block {blk} ({', '.join(good)}); the datasheet minimum is {need:g} uF ({e['source']})")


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
            elif r.get("min_uF") is not None:
                f = parse_farads(c.value(part))
                if not c.fitted(part):
                    c.fail("R12", "design", f"{part} between {r['a']} and {r['b']} is not fitted. {r['source']}")
                elif f is None:
                    c.fail("R12", "data", f"{part}: the value '{c.value(part)[:30]}' does not start with a capacitance; minimum {r['min_uF']:g} uF cannot be checked. {r['source']}")
                elif f * 1e6 < r["min_uF"] - 1e-12:
                    c.fail("R12", "design", f"{part} between {r['a']} and {r['b']} is {f * 1e6:g} uF; the minimum is {r['min_uF']:g} uF. {r['source']}")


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


# ------------------------------------------------------------------------------------------------------------ R15
def r15_sources(c):
    table = c.R.get("rail_sources") or []
    have = {e["rail"] for e in table}
    for rail in c.rails:
        if rail != "GND" and rail not in have:
            c.fail("R15", "entry", f"rail {rail} of the rules.yaml rail table has no entry in rail_sources: no named source to walk from")
    # every 2-pin part that can carry a rail: [(ref, net a, net b, passes?, state text)]
    links = []
    for ref in c.comps:
        ps = c.pins(ref)
        if len(ps) != 2:
            continue
        o = c.ohms(ref)
        kind = ref.startswith(("JP", "F", "L")) or (ref.startswith("R") and o is not None and o <= 0.1)
        if kind:
            a, b = c.two_nets(ref)
            st = c.build_state(ref)
            links.append((ref, a, b, st == "fitted", {"not_fitted": "not fitted", "open": "open jumper", "fitted": "fitted"}[st]))
    reached_all = set()
    for e in table:
        rail, src = e["rail"], c.node(e["source"])
        if rail not in c.nets:
            c.fail("R15", "entry", f"{e['name']}: rail {rail} is not in the netlist ({e['source_text']})")
            continue
        if src is None:
            c.fail("R15", "entry" if str(e["source"]).split(".")[0] not in c.comps and e["source"] not in c.nets else "design",
                   f"{e['name']}: the source node {e['source']} of rail {rail} is on no net ({e['source_text']})")
            continue
        edges = list(links)
        for v in e.get("via") or []:
            if v not in c.comps:
                c.fail("R15", "entry", f"{e['name']}: pass part {v} is not in the netlist")
                continue
            names = {p.split(".")[1] for p in c.pins(v)}
            pair = ("D", "S") if {"D", "S"} <= names else ("A", "K") if names == {"A", "K"} else None
            a, b = (c.net_of(f"{v}.{pair[0]}"), c.net_of(f"{v}.{pair[1]}")) if pair else c.two_nets(v)
            st = c.build_state(v)
            edges.append((v, a, b, st == "fitted", "fitted" if st == "fitted" else "not fitted"))
        seen, todo = {src}, [src]
        while todo:
            u = todo.pop()
            for ref, a, b, ok, _ in edges:
                if ok and a and b and u in (a, b):
                    o = b if u == a else a
                    if o not in seen and o != "GND":
                        seen.add(o)
                        todo.append(o)
        reached_all |= seen
        if rail not in seen:
            stops = sorted({f"{ref} ({st})" for ref, a, b, ok, st in edges if not ok and ((a in seen) != (b in seen))})
            c.fail("R15", "design", f"{e['name']}: rail {rail} has no fitted path from its source {e['source']} ({src}) in the default build. "
                                    f"Reached: {', '.join(sorted(seen))}. Parts on the way that do not pass: {', '.join(stops) if stops else 'none found (no link, fuse, inductor or listed pass part leads on)'}. {e['source_text']}")
        else:
            c.note(f"R15 {e['name']}: {rail} reached from {e['source']} ({src})")
    rest = sorted(n for n, d in c.nets.items() if str(d.get("class", "")).startswith("power") and n != "GND" and n not in reached_all)
    c.note(f"R15 power-class nets not reached from any listed source (not required to have one; not checked): {len(rest)} {rest}")


# ------------------------------------------------------------------------------------------------------------ R16
def r16_build(c):
    table = c.R.get("default_build") or []
    listed = {}
    words = {"fitted": "fitted", "not_fitted": "NOT fitted", "open": "an OPEN jumper (no shunt, no solder bridge)"}
    for e in table:
        ref, want = e["ref"], e["state"]
        listed[ref] = want
        got = c.build_state(ref)
        if got is None:
            c.fail("R16", "entry", f"{ref} is in rules.yaml default_build ({want}) but not in the netlist")
        elif got != want:
            c.fail("R16", "design", f"{ref} ({str(c.comps[ref].get('role', ''))[:60]}) is {words[got]} in the netlist; the default build has it {words[want]}. {e['source']}")
    for ref in sorted(c.comps):
        if ref in listed:
            continue
        if ref.startswith("JP"):
            c.fail("R16", "entry", f"jumper / link {ref} ({c.build_state(ref)}) is not in rules.yaml default_build: its shipped state is not checked")
        elif c.comps[ref].get("dnp"):
            c.fail("R16", "entry", f"{ref} is not fitted in the netlist and is not in rules.yaml default_build: nothing says it is meant to be left out "
                                   f"({str(c.comps[ref].get('role', ''))[:60]})")
    for g in c.R.get("exactly_one_fitted") or []:
        on = [r for r in g["refs"] if c.build_state(r) == "fitted"]
        if len(on) != 1:
            c.fail("R16", "design", f"exactly one of {', '.join(g['refs'])} must be fitted; fitted now: {', '.join(on) if on else 'none'}. {g['source']}")


# ------------------------------------------------------------------------------------------------------------ R17
def r17_fallback(c):
    for r in c.R.get("fallback_wiring") or []:
        got = {x: c.node(x) for x in r["same"]}
        missing = [x for x in r["same"] if "." in str(x) and str(x).split(".")[0] not in c.comps]
        if missing:
            c.fail("R17", "entry", f"{r['name']}: {', '.join(missing)} is not in the netlist. {r['source']}")
        elif None in got.values() or len(set(got.values())) != 1:
            c.fail("R17", "design", f"{r['name']}: {' = '.join(str(x) for x in r['same'])} must be on one net; they are on "
                                    f"{', '.join(f'{k}: {v}' for k, v in got.items())}. {r['source']}")


# ------------------------------------------------------------------------------------------------------------ R18
def r18_connector_rating(c):
    table = c.R.get("connector_ratings") or {}
    derate = c.R.get("current_derating", 0.8)
    skipped = []
    for j in sorted(c.comps):
        if not re.match(r"J\d+$", j):
            continue
        loads = {}
        for p in c.pins(j):
            n = c.net_of(p)
            i = c.nets.get(n, {}).get("i") if n and n != "GND" else None
            if isinstance(i, (int, float)) and i > 0:
                loads.setdefault(n, []).append(p)
        e = table.get(j)
        if e is None:
            if loads:
                skipped.append(f"{j} ({', '.join(f'{n} {c.nets[n]['i']:g} A' for n in sorted(loads))})")
            continue
        part = str(c.comps[j].get("part", "") or "")
        if not part:
            c.fail("R18", "data", f"{j}: no part number in the netlist; expected {e['part']} ({e['source']})")
        elif e["part"] not in part:
            c.fail("R18", "design", f"{j}: part is '{part}'; the rating in rules.yaml is for {e['part']} ({e['amps']:g} A per circuit). "
                                    f"A changed connector needs its own sourced rating. {e['source']}")
        for n, ps in sorted(loads.items()):
            per = c.nets[n]["i"] / len(ps)
            lim = e["amps"] * derate
            if per > lim + 1e-9:
                c.fail("R18", "design", f"{j} on {n}: {c.nets[n]['i']:g} A typed on the net over {len(ps)} circuit(s) = {per:.2f} A per circuit = "
                                        f"{per / lim * 100:.0f} % of the derated figure {lim:.2f} A ({e['amps']:g} A x {derate:g}; ground truth 16.1, INT-003). {e['source']}")
    for j in table:
        if j not in c.comps:
            c.fail("R18", "entry", f"{j} is in rules.yaml connector_ratings but not in the netlist")
    c.note(f"R18 connectors with a current typed on a net and NO sourced rating in rules.yaml (not checked): {len(skipped)} {skipped}")


# ------------------------------------------------------------------------------------------------------------ R19
def r19_fuses(c):
    table = c.R.get("fuses") or {}
    for ref in sorted(c.comps):
        if re.match(r"F\d+$", ref) and ref not in table:
            c.fail("R19", "entry", f"fuse {ref} ('{c.value(ref)[:40]}') is not in rules.yaml fuses: its value is not checked against a calc")
    for ref, e in table.items():
        if ref not in c.comps:
            c.fail("R19", "entry", f"{ref} is in rules.yaml fuses but not in the netlist")
            continue
        m = re.match(r"\s*(\d+(?:\.\d+)?)\s*A\b", c.value(ref))
        if not m:
            c.fail("R19", "data", f"{ref}: the value '{c.value(ref)[:40]}' does not start with a current rating; expected {e['amps']:g} A ({e['source']})")
        elif abs(float(m.group(1)) - e["amps"]) > 1e-9:
            c.fail("R19", "design", f"{ref}: fuse is {float(m.group(1)):g} A; the calc has {e['amps']:g} A. {e['source']}")
        part = (str(c.comps[ref].get("part", "") or "") + " " + str(c.comps[ref].get("fuse", "") or "")).strip()   # D-089i: holder part + fuse line
        if e.get("part") and e["part"] not in part:
            c.fail("R19", "design" if part else "data", f"{ref}: part is '{part}'; expected {e['part']}. {e['source']}")


# ------------------------------------------------------------------------------------------------------------ R20
def parse_farads(value):
    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*(pF|nF|uF)\b", str(value))
    return float(m.group(1)) * {"pF": 1e-12, "nF": 1e-9, "uF": 1e-6}[m.group(2)] if m else None


def r20_timing(c):
    for e in c.R.get("timing_caps") or []:
        ref = e["ref"]
        if ref not in c.comps:
            c.fail("R20", "entry", f"{e['name']}: {ref} is not in the netlist")
            continue
        ends, want = set(c.two_nets(ref)), {c.node(e["from"]), c.node(e["to"])}
        if ends != want or None in want:
            c.fail("R20", "design", f"{e['name']}: {ref} must sit between {e['from']} ({c.node(e['from'])}) and {e['to']} ({c.node(e['to'])}); it is on {sorted(str(x) for x in ends)}. {e['source']}")
            continue
        if not c.fitted(ref):
            c.fail("R20", "design", f"{e['name']}: {ref} is not fitted. {e['source']}")
            continue
        f = parse_farads(c.value(ref))
        if f is None:
            c.fail("R20", "data", f"{e['name']}: no capacitance at the start of the value of {ref} ('{c.value(ref)}')")
            continue
        got = eval(e["expr"], {"__builtins__": {}}, {"c": f})   # expr comes from rules.yaml, a reviewed repo file
        tol = e.get("expect_tol_abs", abs(e["expect"]) * e.get("expect_tol", 0.02))
        if abs(got - e["expect"]) > tol:
            c.fail("R20", "design", f"{e['name']}: {ref} = {c.value(ref).split(',')[0]} gives {got:.4g} {e['unit']}; the calc states {e['expect']} {e['unit']} (+/-{tol:.2g}). {e['source']}")
        else:
            c.note(f"R20 {e['name']}: {got:.4g} {e['unit']}, calc {e['expect']} ok (nominal only)")


# ------------------------------------------------------------------------------------------------------------ R21
def r21_clamp_return(c):
    diodes = [r for r in c.comps if {p.split(".")[1] for p in c.pins(r)} == {"A", "K"}]
    exc = c.R.get("clamp_return_exceptions") or {}
    done = set()
    for dom in c.R.get("logic_domains") or []:
        rail = dom["rail"]
        pins = list(dom.get("pins") or [])
        for part in dom.get("parts") or []:
            pins += c.pins(part)
        dnets = {}
        for p in pins:
            n = c.net_of(p)
            if n and n != "GND" and not c.is_power(n):
                dnets.setdefault(n, p)
        for d in sorted(diodes):
            na, nk = c.net_of(f"{d}.A"), c.net_of(f"{d}.K")
            for here, other, end in ((na, nk, "cathode"), (nk, na, "anode")):
                if here in dnets and (d, here) not in done:
                    done.add((d, here))
                    if other in (rail, "GND"):
                        continue
                    msg = (f"{d} ({str(c.comps[d].get('part') or c.value(d))[:24]}) has one end on {here}, which holds {dnets[here]} ({dom['name']}), "
                           f"and its {end} on {other} ({c.level(other) if other else 'no'} V): a diode on a logic pin must return to {rail} or GND")
                    if d in exc:
                        c.note(f"R21 {msg}; listed exception: {exc[d]}")
                    else:
                        c.fail("R21", "design", f"{msg}. {dom['source']}")


# ------------------------------------------------------------------------------------------------------------ R22
def r22_zener(c):
    table = c.R.get("zener_clamps") or {}
    for ref in sorted(c.comps):
        comp = c.comps[ref]
        if {p.split(".")[1] for p in c.pins(ref)} != {"A", "K"} or ref in table:
            continue
        if re.search(r"zener|BZT52", f"{c.value(ref)} {comp.get('part', '')} {comp.get('role', '')}", re.I):
            c.fail("R22", "entry", f"{ref} looks like a zener ('{str(comp.get('part') or c.value(ref))[:30]}') and is not in rules.yaml zener_clamps: its voltage is not checked against the pin it protects")
    for ref, e in table.items():
        if ref not in c.comps:
            c.fail("R22", "entry", f"{ref} is in rules.yaml zener_clamps but not in the netlist")
            continue
        comp = c.comps[ref]
        tag = " (DNP footprint)" if comp.get("dnp") else ""
        k, a = c.net_of(f"{ref}.K"), c.net_of(f"{ref}.A")
        if k is None or k != c.node(e["protects"]):
            c.fail("R22", "design", f"{ref}{tag}: cathode is on {k}; it protects {e['protects']} ({c.node(e['protects'])}) and must be on that net. {e['source']}")
        if a is None or a != c.node(e.get("returns", "GND")):
            c.fail("R22", "design", f"{ref}{tag}: anode is on {a}; expected {e.get('returns', 'GND')}. {e['source']}")
        part = str(comp.get("part", "") or "")
        m = re.search(r"(\d+(?:\.\d+)?)\s*V zener", c.value(ref))
        said = float(m.group(1)) if m else None
        vmin, vnom, vmax = e["vz"]
        if part and not part.startswith(e["part"]):
            c.fail("R22", "design", f"{ref}{tag}: part is '{part}'; the clamp is calculated for {e['part']} ({vnom:g} V, {vmin:g} to {vmax:g} V) against the "
                                    f"{e['abs_max']:g} V absolute maximum of {e['protects']}. {e['source']}")
        if said is not None and abs(said - vnom) > 1e-9:
            c.fail("R22", "design", f"{ref}{tag}: the value says a {said:g} V zener; the clamp needs {vnom:g} V ({vmin:g} to {vmax:g} V) to stay under the "
                                    f"{e['abs_max']:g} V absolute maximum of {e['protects']}. {e['source']}")
        if not part and said is None:
            c.fail("R22", "data", f"{ref}{tag}: neither a part number nor an 'x V zener' value: the zener voltage cannot be read. {e['source']}")
        if vmax >= e["abs_max"]:
            c.fail("R22", "design", f"{ref}{tag}: maximum zener voltage {vmax:g} V is not under the {e['abs_max']:g} V absolute maximum of {e['protects']}. {e['source']}")


# ------------------------------------------------------------------------------------------------------------ R23
# Closed world (critic 2026-12-02_v4_netlist_and_rules.md H9). Three things are fixed HERE and not in rules.yaml, so that
# no table edit can switch them off: the one net the walk stops at, the way a pack connector is recognised in the
# netlist, and the default that a part nobody classified conducts.
R23_RETURN = "GND"
R23_PACK_ROLE = re.compile(r"^\s*(battery|[A-Z]-pack|pack)\b", re.I)
R23_ZENER = re.compile(r"zener|TVS", re.I)


def _r23_core(c, T):
    """One run of the pack-isolation rule on table T. Reads c, writes nothing to it. Returns ([(class, message)], [note])."""
    fails, notes = [], []

    def fail(cls, msg):
        fails.append((cls, msg))

    src = T.get("source", "")
    packs = T.get("packs") or {}
    pin_names = lambda ref: {p.split(".")[1] for p in c.pins(ref)}
    pins_on = lambda net: set(c.nets.get(net, {}).get("pins", [])) if net else set()

    # ---- 1. the return net is fixed in code; the table may only repeat it
    listed_stop = [str(n) for n in (T.get("stop_nets") or [])]
    if listed_stop != [R23_RETURN]:
        fail("entry", f"stop_nets of rules.yaml pack_isolation is {listed_stop}: the walk stops at {R23_RETURN} only (fixed in intent_rules.py) and the table "
                      f"must say exactly [{R23_RETURN}]. Nothing else is taken as a stop")
    stop = {R23_RETURN}

    # ---- 2. the packs, derived from the netlist: the power circuits (not the return) of every connector whose role names a battery or a pack
    derived, conn_power = {}, {}
    for ref in sorted(c.comps):
        if not re.match(r"J\d+$", ref):
            continue
        pw = [p for p in c.pins(ref) if c.net_of(p) and c.net_of(p) != R23_RETURN and c.is_power(c.net_of(p))]
        for p in pw:
            conn_power[p] = ref
        if R23_PACK_ROLE.match(str(c.comps[ref].get("role", "") or "")):
            if not any(c.net_of(p) == R23_RETURN for p in c.pins(ref)):
                fail("design", f"battery connector {ref} has no circuit on {R23_RETURN}: the pack return is not where the walk stops")
            for p in pw:
                derived[p] = ref
    table_term = {str(e["terminal"]): name for name, e in packs.items()}
    for pin in sorted(set(derived) - set(table_term)):
        fail("entry", f"{pin} is the + circuit of battery connector {derived[pin]} (role: '{str(c.comps[derived[pin]].get('role', ''))[:60]}') and no pack of rules.yaml "
                      f"pack_isolation packs has it as its terminal: the pack table does not cover every battery connector of the netlist. It is walked as a pack all the same")
    for pin in sorted(set(table_term) - set(derived)):
        fail("entry", f"pack {table_term[pin]}: its terminal {pin} is not a power circuit of a connector whose role names a battery or a pack "
                      f"(the netlist gives {', '.join(sorted(derived)) or 'none'}). {packs[table_term[pin]].get('source', '')}")
    walk = dict(packs)
    for pin in sorted(set(derived) - set(table_term)):
        walk[f"not in the table, {derived[pin]}"] = {"terminal": pin, "source": "derived from the netlist"}
    term = {}
    for name, e in walk.items():
        n = c.node(e["terminal"])
        if n is None:
            fail("entry" if str(e["terminal"]).split(".")[0] not in c.comps else "design", f"pack {name}: its terminal {e['terminal']} is on no net ({e['source']})")
        elif n in term.values():
            fail("design", f"pack {name}: its terminal {e['terminal']} is on net {n}, the terminal net of pack {next(k for k, v in term.items() if v == n)}: two packs on one net ({e['source']})")
        else:
            term[name] = n

    # ---- 3. ideal diodes: listed, and every pin of the controller where the pin table puts it
    rows = T.get("ideal_diodes") or []
    cm = T.get("controller") or {}
    if not cm.get("joined"):
        fail("entry", "rules.yaml pack_isolation has no controller model (controller: part, pins, joined): the inside of the ideal-diode controllers is not classified")
    ideal, ctl_of = {}, {}
    seen_fet, seen_ctl = set(), set()
    for d in rows:
        fet, ctl = d["fet"], d["ctrl"]
        if fet in seen_fet or ctl in seen_ctl:
            fail("entry", f"ideal diode {fet} / {ctl} is listed twice in rules.yaml pack_isolation ideal_diodes: one controller drives one FET")
        seen_fet.add(fet)
        seen_ctl.add(ctl)
        if fet not in c.comps or ctl not in c.comps:
            fail("entry", f"ideal diode {fet} / {ctl} of rules.yaml pack_isolation is not in the netlist")
            continue
        ctl_of[ctl] = d
        s, dr, g = c.net_of(f"{fet}.S"), c.net_of(f"{fet}.D"), c.net_of(f"{fet}.G")
        a, k, gp = c.net_of(f"{ctl}.{d['anode']}"), c.net_of(f"{ctl}.{d['cathode']}"), c.net_of(f"{ctl}.{d['gate']}")
        why = []
        if not c.fitted(ctl):
            why.append(f"controller {ctl} is not fitted")
        if not c.fitted(fet):
            why.append(f"{fet} is not fitted")
        if s is None or s != a:
            why.append(f"{fet}.S is on {s}, {ctl}.{d['anode']} (ANODE) on {a}")
        if dr is None or dr != k:
            why.append(f"{fet}.D is on {dr}, {ctl}.{d['cathode']} (CATHODE) on {k}")
        if g is None or g != gp:
            why.append(f"{fet}.G is on {g}, {ctl}.{d['gate']} (GATE) on {gp}")
        want_a, want_k = c.node(d["from"]), c.node(d["to"])
        if s != want_a or dr != want_k:
            why.append(f"it must conduct from {d['from']} to {d['to']}; its source is on {s} and its drain on {dr}")
        missing = [f for f in ("gnd", "vcap", "en", "cvcap", "ren", "en_from", "en_tp") if f not in d]
        if missing:
            fail("entry", f"ideal diode {fet} / {ctl}: the row of rules.yaml pack_isolation ideal_diodes lacks {', '.join(missing)}: the controller's other pins are not checked")
            why.append("its table row is incomplete")
        else:
            six = {str(d[f]) for f in ("anode", "cathode", "gate", "gnd", "vcap", "en")}
            if pin_names(ctl) != six or pin_names(fet) != {"D", "G", "S"}:
                why.append(f"{ctl} has pins {sorted(pin_names(ctl))} (the table names {sorted(six)}) and {fet} has {sorted(pin_names(fet))}: a pin that no row checks")
            gnd = c.net_of(f"{ctl}.{d['gnd']}")
            if gnd != R23_RETURN:
                why.append(f"{ctl}.{d['gnd']} (GND) is on {gnd}, not on {R23_RETURN}")
            if gp and pins_on(gp) != {f"{fet}.G", f"{ctl}.{d['gate']}"}:
                why.append(f"gate net {gp} must hold {fet}.G and {ctl}.{d['gate']} only (no second driver, no resistor to a rail, the pump or a bus); it also holds "
                           f"{', '.join(sorted(pins_on(gp) - {f'{fet}.G', f'{ctl}.' + str(d['gate'])})) or 'nothing'}")
            vc, cap = c.net_of(f"{ctl}.{d['vcap']}"), d["cvcap"]
            cap_on = [p for p in c.pins(cap) if c.net_of(p) == vc] if vc else []
            if not vc or len(cap_on) != 1 or pins_on(vc) != {f"{ctl}.{d['vcap']}", cap_on[0]}:
                why.append(f"charge-pump net {vc} must hold {ctl}.{d['vcap']} (VCAP) and one pin of {cap} only; it holds {', '.join(sorted(pins_on(vc))) or 'nothing'}")
            elif not c.fitted(cap) or parse_farads(c.value(cap)) is None or c.other_net(cap, vc) != a:
                why.append(f"charge-pump capacitor {cap} must be a fitted capacitor from VCAP to ANODE ({a}); it is '{c.value(cap).split(',')[0]}' to {c.other_net(cap, vc)}"
                           f"{'' if c.fitted(cap) else ', not fitted'}")
            en, ren, tp = c.net_of(f"{ctl}.{d['en']}"), d["ren"], d["en_tp"]
            r_on = [p for p in c.pins(ren) if c.net_of(p) == en] if en else []
            extra = {str(x) for x in d.get("en_extra") or []}   # V6: named driver pins allowed on EN (a Pi GPIO on the harness), exactly these
            want_en = {f"{ctl}.{d['en']}", f"{tp}.1"} | set(r_on[:1]) | extra
            if not en or len(r_on) != 1 or pins_on(en) != want_en:
                why.append(f"EN net {en} must hold {ctl}.{d['en']} (EN), one pin of {ren}, {tp}.1{' and ' + ', '.join(sorted(extra)) if extra else ''} only; it holds {', '.join(sorted(pins_on(en))) or 'nothing'}")
            elif not c.fitted(ren) or c.ohms(ren) is None or c.other_net(ren, en) != c.node(d["en_from"]):
                why.append(f"EN resistor {ren} must be a fitted resistor from EN to {d['en_from']}; it is '{c.value(ren).split(',')[0]}' to {c.other_net(ren, en)}"
                           f"{'' if c.fitted(ren) else ', not fitted'}")
        if why:
            fail("design", f"ideal diode {fet} with controller {ctl} is not wired as an ideal diode in its listed direction: {'; '.join(why)}. "
                           f"It is walked as a part that conducts both ways. {d.get('source', src)}")
        else:
            ideal[fet] = (s, dr)
    listed = {d["fet"] for d in rows}

    # ---- 3b. V7 (critic 2026-12-03 C1): ideal diode + load switch with a back-to-back pair (LM74800). q1 = the DGATE FET (ideal diode,
    # source on A = from, drain on the common-drain node), q2 = the HGATE FET (drain on the common-drain node, source on OUT = to). Confirmed rows
    # walk q1 one way (from -> middle) and q2 both ways (a switch when on), so the pair conducts from -> to only. Pins are the row's `pins` map.
    sw_rows = T.get("ideal_diode_switches") or []
    sw_ctl = {}
    for d in sw_rows:
        q1, q2, ctl = d.get("q1"), d.get("q2"), d.get("ctrl")
        pm = {k: str(v) for k, v in (d.get("pins") or {}).items()}
        need = ("dgate", "a", "vsns", "sw", "ov", "en", "gnd", "hgate", "out", "vs", "cap", "c")
        missing = [f for f in ("q1", "q2", "ctrl", "from", "to", "pins", "ccap", "cvs", "ren", "en_from", "en_tp", "model") if f not in d] + [f"pins.{k}" for k in need if k not in pm]
        if q1 in seen_fet or q2 in seen_fet or ctl in seen_ctl:
            fail("entry", f"switch {ctl} ({q1} / {q2}) of rules.yaml pack_isolation ideal_diode_switches repeats a FET or controller of another row")
        seen_fet |= {q1, q2}
        seen_ctl.add(ctl)
        listed |= {q1, q2}
        if missing:
            fail("entry", f"switch {ctl}: its row of rules.yaml pack_isolation ideal_diode_switches lacks {', '.join(missing)}: it is walked as two FETs that conduct both ways")
            continue
        if any(x not in c.comps for x in (q1, q2, ctl)):
            fail("entry", f"switch {ctl} ({q1} / {q2}) of rules.yaml pack_isolation ideal_diode_switches is not in the netlist")
            continue
        sw_ctl[ctl] = d
        P = lambda k: c.net_of(f"{ctl}.{pm[k]}")
        mid = c.net_of(f"{q1}.D")
        why = []
        for x in (ctl, q1, q2):
            if not c.fitted(x):
                why.append(f"{x} is not fitted")
        if c.net_of(f"{q1}.S") != c.node(d["from"]) or P("a") != c.node(d["from"]):
            why.append(f"{q1}.S ({c.net_of(f'{q1}.S')}) and {ctl}.{pm['a']} A ({P('a')}) must both be on {d['from']}")
        if c.net_of(f"{q2}.S") != c.node(d["to"]) or P("out") != c.node(d["to"]):
            why.append(f"{q2}.S ({c.net_of(f'{q2}.S')}) and {ctl}.{pm['out']} OUT ({P('out')}) must both be on {d['to']}")
        if not mid or c.net_of(f"{q2}.D") != mid or any(P(k) != mid for k in ("c", "vs", "vsns", "sw")):
            why.append(f"the common-drain node must hold {q1}.D, {q2}.D and C, VS, VSNS, SW of {ctl}; they are on "
                       f"{c.net_of(f'{q1}.D')}, {c.net_of(f'{q2}.D')}, {P('c')}, {P('vs')}, {P('vsns')}, {P('sw')}")
        for g, k in ((q1, "dgate"), (q2, "hgate")):
            gn = c.net_of(f"{g}.G")
            if not gn or gn != P(k) or pins_on(gn) != {f"{g}.G", f"{ctl}.{pm[k]}"}:
                why.append(f"gate net of {g} must hold {g}.G and {ctl}.{pm[k]} ({k.upper()}) only; it is {gn} with {', '.join(sorted(pins_on(gn))) or 'nothing'}")
        if P("gnd") != R23_RETURN:
            why.append(f"{ctl}.{pm['gnd']} (GND) is on {P('gnd')}, not on {R23_RETURN}")
        if P("ov") != R23_RETURN:
            why.append(f"{ctl}.{pm['ov']} (OV) is on {P('ov')}: the row expects it tied to {R23_RETURN} (HGATE never forced off by OV)")
        cp = P("cap")
        if not cp or pins_on(cp) != {f"{ctl}.{pm['cap']}"} | {p for p in c.pins(d["ccap"]) if c.net_of(p) == cp} or c.other_net(d["ccap"], cp) != mid or not c.fitted(d["ccap"]):
            why.append(f"charge-pump net {cp} must hold {ctl}.{pm['cap']} (CAP) and one pin of {d['ccap']}, whose other pin is on the common-drain node {mid}")
        if not c.fitted(d["cvs"]) or sorted(x for x in c.two_nets(d["cvs"]) if x) != sorted([mid, R23_RETURN]):
            why.append(f"VS capacitor {d['cvs']} must be fitted from the common-drain node {mid} to {R23_RETURN}")
        en, ren, tp = P("en"), d["ren"], d["en_tp"]
        r_on = [p for p in c.pins(ren) if c.net_of(p) == en] if en else []
        # D-050 (4 Dec 2026, logged in overnight/STATE.md): en_extra = the driver pins allowed on EN, exactly these (as the ideal_diodes rows):
        # the A-pack enables carry the two open-drain outputs of their temperature window comparator and its two feedback resistors
        extra = {str(x) for x in d.get("en_extra") or []}
        if not en or len(r_on) != 1 or pins_on(en) != {f"{ctl}.{pm['en']}", f"{tp}.1", r_on[0]} | extra:
            why.append(f"EN net {en} must hold {ctl}.{pm['en']} (EN), one pin of {ren} and {tp}.1{' and ' + ', '.join(sorted(extra)) if extra else ''} only; it holds {', '.join(sorted(pins_on(en))) or 'nothing'}")
        elif not c.fitted(ren) or c.other_net(ren, en) != c.node(d["en_from"]):
            why.append(f"EN resistor {ren} must be fitted from EN to {d['en_from']}; it goes to {c.other_net(ren, en)}")
        extra = pin_names(ctl) - set(pm.values())
        if extra - {str(x) for x in d.get("nc_pins") or []}:
            why.append(f"{ctl} has pins {sorted(extra)} that the row does not name")
        if why:
            fail("design", f"switch {ctl} with {q1} / {q2} is not wired as a back-to-back ideal diode + load switch from {d['from']} to {d['to']}: {'; '.join(why)}. "
                           f"Both FETs are walked as conducting both ways. {d.get('source', src)}")
        else:
            ideal[q1] = (c.net_of(f"{q1}.S"), mid)
    rows_nodes = [(d["from"], d["to"]) for d in sw_rows if "from" in d and "to" in d]

    # ---- 4. every fitted part with two or more pins is classified; what nobody classified conducts
    edges, unknown, used_rows = [], [], set()
    classified = T.get("classified") or {}
    nonc = T.get("non_conducting") or {}
    cap_rows = [r for r in nonc.get("classes") or [] if r.get("value") == "capacitance" and r.get("ref_prefix")]
    nonc_parts = nonc.get("parts") or {}

    def one(a, b, ref, ohm, kind):
        if a and b and a != b:
            edges.append((a, b, ref, ohm, kind))

    def both(a, b, ref, ohm, kind):
        one(a, b, ref, ohm, kind)
        one(b, a, ref, ohm, kind)

    def clique(ref, pins, kind):
        ns = sorted({c.net_of(p) for p in pins} - {None})
        for a, b in itertools.combinations(ns, 2):
            both(a, b, ref, 0.0, kind)

    def model(ref, row, kind):
        """Edges of a multi-pin part from its row: joined = groups of pins that conduct both ways ('all' = every pin, the worst
        case), oneway = [from pin, to pin]."""
        have = pin_names(ref)
        groups = [sorted(have)] if row.get("joined") == "all" else row.get("joined") or []
        bad = sorted(({str(p) for g in groups for p in g} | {str(p) for pr in row.get("oneway") or [] for p in pr}) - have)
        if bad:
            return f"names pin {', '.join(bad)}, which {ref} does not have"
        if "pins" in row and int(row["pins"]) != len(have):
            return f"is written for {row['pins']} pins and {ref} has {len(have)}"
        part = str(c.comps[ref].get("part", "") or "")
        if part and row.get("part") and not part.startswith(str(row["part"])):
            return f"is written for {row['part']} and {ref} is '{part}'"
        for g in groups:
            clique(ref, [f"{ref}.{p}" for p in g], kind)
        for a, b in row.get("oneway") or []:
            one(c.net_of(f"{ref}.{a}"), c.net_of(f"{ref}.{b}"), ref, 0.0, kind + ", one way")
        return None

    for ref in sorted(c.comps):
        if c.build_state(ref) != "fitted":
            continue
        pins = c.pins(ref)
        names = pin_names(ref)
        if len(pins) < 2:
            continue
        comp = c.comps[ref]
        if {"D", "S"} <= names:
            if ref in ideal:
                one(ideal[ref][0], ideal[ref][1], ref, 0.0, "ideal diode, forward")
            else:
                both(c.net_of(f"{ref}.D"), c.net_of(f"{ref}.S"), ref, 0.0, "FET, taken as on")
        elif names == {"A", "K"}:
            a, k = c.net_of(f"{ref}.A"), c.net_of(f"{ref}.K")
            one(a, k, ref, 0.0, "diode, forward")
            if R23_ZENER.search(f"{comp.get('value', '')} {comp.get('part', '')} {comp.get('role', '')}") or ref in (c.R.get("zener_clamps") or {}):
                one(k, a, ref, 0.0, "zener / TVS, taken as conducting in breakdown")
        elif {"C", "E"} <= names:
            clique(ref, pins, "transistor, taken as on")
        elif ref in sw_ctl:
            err = model(ref, sw_ctl[ref]["model"], "inside of the ideal-diode switch controller")
            if err:
                fail("entry", f"switch controller {ref}: the model of its row in rules.yaml pack_isolation ideal_diode_switches {err}")
                unknown.append(ref)
        elif ref in ctl_of:
            err = model(ref, cm, "inside of the ideal-diode controller") if cm.get("joined") else "has no model"
            if err:
                fail("entry", f"controller {ref}: the controller model of rules.yaml pack_isolation {err}")
                unknown.append(ref)
        elif ref in classified:
            used_rows.add(ref)
            err = model(ref, classified[ref], "inside of the part, as its row says")
            if err:
                fail("entry", f"{ref}: its row in rules.yaml pack_isolation classified {err}: the row does not describe this part")
                unknown.append(ref)
        elif len(pins) == 2:
            a, b = c.two_nets(ref)
            if any(ref.startswith(r["ref_prefix"]) and re.match(rf"{re.escape(r['ref_prefix'])}\d+$", ref) for r in cap_rows) and parse_farads(c.value(ref)) is not None:
                continue
            if ref in nonc_parts:
                used_rows.add(ref)
                if sorted(x for x in (a, b) if x) == sorted(str(c.node(n)) for n in nonc_parts[ref].get("nets") or []):
                    continue
                fail("entry", f"{ref}: its row in rules.yaml pack_isolation non_conducting is written for the nets {nonc_parts[ref].get('nets')} and the part is on {a} / {b}: walked as conducting")
            o = c.ohms(ref) if ref.startswith("R") else 0.0
            is_r = bool(re.match(r"R\d+$", ref)) and o is not None and o > 0.1
            kind = "resistor" if is_r else "link / fuse / inductor / shunt" if re.match(r"(R|JP|F|L)\d+$", ref) else "2-pin part with no row, taken as conducting"
            both(a, b, ref, o if is_r else 0.0, kind)
        else:
            unknown.append(ref)
    for ref in sorted((set(classified) | set(nonc_parts)) - used_rows):
        fail("entry", f"{ref} has a row in rules.yaml pack_isolation classified / non_conducting that is not used: the part is "
                      f"{'not in the netlist' if ref not in c.comps else 'not fitted' if c.build_state(ref) != 'fitted' else 'classified by its pins (FET, diode, transistor, controller) or has fewer than 2 pins'}")
    for ref, row in sorted(classified.items()):
        if row.get("inferred") and ref in used_rows:
            notes.append(f"R23 row {ref} rests on pin types, not on a datasheet sentence about its inside: {row['inferred']}")

    nodes = {c.node(e["node"]) for e in packs.values() if e.get("node")} | {c.node(b) for b in T.get("buses") or []} | set(term.values())
    nodes |= {c.node(d[k]) for d in rows for k in ("from", "to")}
    nodes |= {c.node(x) for pr in rows_nodes for x in pr}
    nodes -= {None}

    def reach(starts, adj):
        got, todo = set(starts), list(starts)
        while todo:
            u = todo.pop()
            for v in adj.get(u, ()):
                if v not in stop and v not in got:
                    got.add(v)
                    todo.append(v)
        return got

    flagged = []
    while True:
        fwd, rev = {}, {}
        for a, b, *_ in edges:
            fwd.setdefault(a, set()).add(b)
            rev.setdefault(b, set()).add(a)
        F, B = reach(term.values(), fwd), reach(term.values(), rev)
        scope = B | nodes
        new = [r for r in unknown if r not in flagged and any(c.net_of(p) in scope for p in c.pins(r))]
        if not new:
            break
        for ref in new:
            flagged.append(ref)
            on = sorted({c.net_of(p) for p in c.pins(ref)} & scope)
            comp = c.comps[ref]
            fail("entry", f"{ref} ({str(comp.get('part') or comp.get('value') or '')[:40]}, {len(c.pins(ref))} pins) has a pin on {', '.join(on)} (a pack node, a bus, or a net "
                          f"that can feed a pack) and is not classified in rules.yaml pack_isolation (ideal_diodes, classified): nothing is known about its inside, "
                          f"so it is walked as conducting between all its pins")
            clique(ref, c.pins(ref), "part with no row, taken as conducting between all its pins")

    # ---- 5. the walk: lowest-resistance path from each pack terminal to every other
    out = {}
    for a, b, ref, o, kind in edges:
        out.setdefault(a, []).append((b, ref, o, kind))
    n_pairs = 0
    for x in sorted(term):
        best, prev, heap, done = {term[x]: 0.0}, {}, [(0.0, term[x])], set()
        while heap:
            du, u = heapq.heappop(heap)
            if u in done:
                continue
            done.add(u)
            for v, ref, o, kind in out.get(u, []):
                if v in stop:
                    continue
                if v not in best or du + o < best[v] - 1e-12:
                    best[v] = du + o
                    prev[v] = (u, ref, kind)
                    heapq.heappush(heap, (best[v], v))
        for y in sorted(term):
            if y == x:
                continue
            n_pairs += 1
            if term[y] not in best:
                continue
            path, n = [], term[y]
            while n != term[x]:
                u, ref, kind = prev[n]
                path.append(f"{ref} ({kind}) -> {n}")
                n = u
            text = f"{term[x]} -> " + " -> ".join(reversed(path))
            ohm = best[term[y]]
            fail("design", f"pack {x} ({walk[x]['terminal']}) can charge pack {y} ({walk[y]['terminal']}): a conducting path exists in the default build"
                           f"{f', {ohm:g} ohm of resistors in it' if ohm > 0.1 else ', no resistor in it'}: {text}. {src}")

    # ---- 6. table guards that need the walk
    for n in listed_stop:
        if n != R23_RETURN and c.node(n) in (F | B):
            fail("entry", f"stop net {n} of rules.yaml pack_isolation can be reached from a pack terminal or can feed one: a net of the pack circuit cannot be a stop")
    other = {str(k): v for k, v in (T.get("other_sources") or {}).items()}
    for pin in sorted(conn_power):
        if pin in derived:
            if pin in other:
                fail("entry", f"{pin} is listed in rules.yaml pack_isolation other_sources and its connector {derived[pin]} has the role of a battery connector: it is a pack")
        elif c.net_of(pin) in (F | B) and pin not in other:
            fail("entry", f"connector circuit {pin} is on power net {c.net_of(pin)}, which a pack can reach or which can feed a pack, and is neither a pack terminal "
                          f"nor listed in rules.yaml pack_isolation other_sources with what is plugged there")
    for pin in sorted(set(other) - set(conn_power)):
        fail("entry", f"{pin} of rules.yaml pack_isolation other_sources is not a power circuit of a connector in the netlist")
    # V6b (critic 2026-12-02_v6_netlist H2): a non-pack connector that a pack can reach must not be the part of a pack connector,
    # or a pack plug mates with it fully. Derived from the netlist (part numbers of every battery / pack connector), no table.
    norm = lambda s: re.sub(r"\s+", " ", str(s or "")).strip().upper()
    series = lambda s: re.sub(r"[-\s]?\d+$", "", norm(s))
    pack_parts = {norm(c.comps[r].get("part")): r for r in sorted(set(derived.values())) if c.comps[r].get("part")}
    pack_series = {series(p): r for p, r in pack_parts.items()}
    for pin in sorted(set(other) & set(conn_power)):
        ref = conn_power[pin]
        if pin not in derived and c.net_of(pin) not in (F | B):
            fail("entry", f"{pin} is listed in rules.yaml pack_isolation other_sources and no pack can reach its net {c.net_of(pin)} and it cannot feed one: "
                          f"the row describes a path the walk does not see (a part on the way lost its row, or the row is stale)")
        part = norm(c.comps[ref].get("part"))
        if not part:
            fail("entry", f"{pin} is listed in rules.yaml pack_isolation other_sources and {ref} has no part number: whether a pack plug mates with it cannot be checked")
        elif part in pack_parts:
            fail("design", f"{pin} ({ref}, '{c.comps[ref].get('part')}') can be reached by a pack and is the SAME PART as pack connector {pack_parts[part]}: "
                           f"a pack plug mates with it fully (INT-004; critic 2026-12-02_v6_netlist H2). {other[pin][:120]}")
        elif series(part) in pack_series and series(part) != part:
            notes.append(f"R23 {pin} ({ref}, '{c.comps[ref].get('part')}') is in the same connector series as pack connector {pack_series[series(part)]} with another "
                         f"circuit count: full mating is excluded, partial insertion is not (connectors.md section 14 note A)")
    # a FET on a pack node or bus that the table does not list is not checked for direction
    for ref in sorted(c.comps):
        if ref in listed or not ({"D", "S"} <= pin_names(ref)):
            continue
        s, dr = c.net_of(f"{ref}.S"), c.net_of(f"{ref}.D")
        if s in nodes and dr in nodes:
            fail("entry", f"FET {ref} joins {s} and {dr} (a pack node and a pack node or bus) and is not in rules.yaml pack_isolation ideal_diodes: it is walked as conducting both ways")
    notes.append(f"R23 pack isolation: {len(term)} packs ({len(derived)} battery connector circuits found in the netlist), {len(ideal) - len(sw_ctl and [1 for d in sw_rows if d.get('q1') in ideal])} of {len(rows)} listed ideal diodes "
                 f"confirmed with all six controller pins, {len([1 for d in sw_rows if d.get('q1') in ideal])} of {len(sw_rows)} back-to-back ideal-diode switches confirmed with all twelve pins, {n_pairs} ordered pack pairs walked (a FAIL line for each pair that conducts); {len(B)} nets can feed a pack, "
                 f"{len(flagged)} unclassified parts on them")
    return fails, notes


def _r23_mutations(T):
    """Single edits of the table that must each give a new FAIL line (critic H9: 'two table edits switch it off')."""
    muts = []

    def add(name, fn):
        muts.append((name, fn))

    for p in T.get("packs") or {}:
        add(f"pack {p} deleted from packs", lambda t, p=p: t["packs"].pop(p))
    for n in sorted({str(e.get("node")) for e in (T.get("packs") or {}).values() if e.get("node")} | {str(b) for b in T.get("buses") or []}):
        add(f"{n} added to stop_nets", lambda t, n=n: t.setdefault("stop_nets", []).append(n))
    add("stop_nets emptied", lambda t: t.update(stop_nets=[]))
    for i, d in enumerate(T.get("ideal_diodes") or []):
        add(f"ideal diode row {d.get('fet')} deleted", lambda t, i=i: t["ideal_diodes"].pop(i))
        for f in ("gnd", "cvcap", "ren", "en_extra"):
            if f in d:
                add(f"field {f} deleted from the row of {d.get('fet')}", lambda t, i=i, f=f: t["ideal_diodes"][i].pop(f))
    for i, d in enumerate(T.get("ideal_diode_switches") or []):
        add(f"switch row {d.get('ctrl')} deleted", lambda t, i=i: t["ideal_diode_switches"].pop(i))
        for f in ("ccap", "cvs", "ren", "model", "en_extra"):
            if f in d:
                add(f"field {f} deleted from the switch row of {d.get('ctrl')}", lambda t, i=i, f=f: t["ideal_diode_switches"][i].pop(f))
    add("controller model deleted", lambda t: t.pop("controller", None))
    for r in T.get("classified") or {}:
        add(f"classified row {r} deleted", lambda t, r=r: t["classified"].pop(r))
    for i, r in enumerate((T.get("non_conducting") or {}).get("classes") or []):
        add(f"non_conducting class {r.get('name')} deleted", lambda t, i=i: t["non_conducting"]["classes"].pop(i))
    for p in T.get("other_sources") or {}:
        add(f"{p} deleted from other_sources", lambda t, p=p: t["other_sources"].pop(p))
    return muts


def r23_pack_isolation(c):
    T = c.R.get("pack_isolation")
    if not T:
        c.fail("R23", "entry", "rules.yaml has no pack_isolation table: DECISIONS D-026 item 2 is not checked")
        return
    fails, notes = _r23_core(c, T)
    for cls, m in fails:
        c.fail("R23", cls, m)
    for n in notes:
        c.note(n)
    base = {m for _, m in fails}
    muts = _r23_mutations(T)
    silent = []
    for name, fn in muts:
        t2 = copy.deepcopy(T)
        try:
            fn(t2)
            f2, _ = _r23_core(c, t2)
        except Exception as e:  # a table the rule cannot read is not silent: the run reports the crash as a FAIL
            f2 = [("crash", f"{type(e).__name__}: {e}")]
        if not ({m for _, m in f2} - base):
            silent.append(name)
    for s in silent:
        c.fail("R23", "entry", f"table self-test: '{s}' in rules.yaml pack_isolation gives no new FAIL line: that edit would silence the rule")
    c.note(f"R23 table self-test: {len(muts)} single edits of rules.yaml pack_isolation tried on this netlist (each pack deleted, each pack node and bus made a stop net, "
           f"each ideal-diode row and three of its fields deleted, each classified row, class and other source deleted); {len(muts) - len(silent)} give a new FAIL line")


# ------------------------------------------------------------------------------------------------------------ R24
def r24_isolated(c):
    """V6c: a net found from its anchor pin holds exactly its members, plus listed footprints while they are not fitted."""
    for e in c.R.get("isolated_nets") or []:
        name, src = e["name"], e["source"]
        refs = {str(x).split(".")[0] for x in list(e["members"]) + list(e.get("dnp_ok") or [])}
        missing = sorted(r for r in refs if r not in c.comps)
        if missing:
            c.fail("R24", "entry", f"{name}: {', '.join(missing)} not in the netlist. {src}")
            continue
        n = c.node(e["anchor"])
        if n is None:
            c.fail("R24", "design", f"{name}: anchor {e['anchor']} is on no net. {src}")
            continue
        if n in c.rails or n == "GND":
            c.fail("R24", "design", f"{name}: {e['anchor']} is on the rail {n}. {src}")
        pins = set(c.nets[n]["pins"]) if n in c.nets else {p for p, v in c.seen.items() if v == n}
        for m in e["members"]:
            if c.net_of(m) != n:
                c.fail("R24", "design", f"{name}: {m} is on {c.net_of(m)}, not on {n} with {e['anchor']}. {src}")
        dnp_ok = set(e.get("dnp_ok") or [])
        for p in sorted(pins - set(e["members"])):
            ref = p.split(".")[0]
            if p in dnp_ok and not c.fitted(ref):
                continue
            c.fail("R24", "design", f"{name}: {p} ({'fitted' if c.fitted(ref) else 'not fitted, not listed'}: "
                                    f"{str(c.comps.get(ref, {}).get('role', ''))[:50]}) is on {n}; only {', '.join(e['members'])} may be. {src}")


# ------------------------------------------------------------------------------------------------------------ R25
EN_NAME = re.compile(r"(_EN|_ENP|_CE_PIN|_DEN|_DENP)$")


def r25_test_pads(c):
    """V6d: a fitted test pad (TP part) on every rail and every enable line (ground truth 16.3; critic 2026-12-02_v6b_netlist M9)."""
    T = c.R.get("test_pads")
    if not T:
        c.fail("R25", "entry", "rules.yaml has no test_pads table (ground truth 16.3)")
        return

    def pads(net):
        return sorted({p.split(".")[0] for p in c.nets.get(net, {}).get("pins", []) if p.startswith("TP") and c.fitted(p.split(".")[0])})

    need, en_need = {}, set()
    for n in (c.R.get("rails") or {}):
        need.setdefault(n, "rail of the rules.yaml rail table")
    for e in c.R.get("rail_sources") or []:
        need.setdefault(e["rail"], f"rail of rail_sources ({e['name']})")
    for e in T.get("en_pins") or []:
        ref = e["pin"].split(".")[0]
        if ref not in c.comps:
            c.fail("R25", "entry", f"{e['pin']} ({e['name']}) is in rules.yaml test_pads en_pins but {ref} is not in the netlist. {e['source']}")
            continue
        n = c.net_of(e["pin"])
        if n is None:
            c.fail("R25", "design", f"{e['pin']} ({e['name']}) is on no net. {e['source']}")
            continue
        need.setdefault(n, f"enable line of {e['pin']} ({e['name']}; {e['source']})")
        en_need.add(n)
    exempt = {x["net"]: x["why"] for x in T.get("exempt") or []}
    for n, why in sorted(need.items()):
        if n not in c.nets:
            c.fail("R25", "entry", f"required net {n} is not in the netlist ({why})")
            continue
        if pads(n):
            continue
        if n in exempt:
            c.note(f"R25 {n}: no test pad, exempt in rules.yaml: {exempt[n]}")
            continue
        c.fail("R25", "design", f"{n} has no test pad (a fitted TP pin on the net): {why}. Ground truth 16.3 'a labelled test point on every rail, every EN line'")
    for n, why in sorted(exempt.items()):
        if n not in need:
            c.fail("R25", "entry", f"exemption for {n} is stale: {n} is not a required net (not a rail, not on a listed en_pins pin)")
        elif pads(n):
            c.fail("R25", "entry", f"exemption for {n} is stale: the net has a test pad ({', '.join(pads(n))})")
    for n in sorted(c.nets):
        if not EN_NAME.search(n) or n in need or pads(n):
            continue
        # relief only across ONE fitted resistor onto a listed ENABLE net with a pad (never onto a rail: seed V6d4, PI_5V_EN reaches VLOAD through R1023)
        ok = [o for o in sorted(en_need) if o != n and o in c.nets and pads(o) and c.reaches(n, o)[0]]
        if not ok:
            c.fail("R25", "design", f"{n} looks like an enable line (name) and has no test pad, on the net or across one fitted resistor on a required enable net "
                                    f"(list its IC pin in rules.yaml test_pads en_pins, or add a pad). Ground truth 16.3")



# ------------------------------------------------------------------------------------------------------------ R26
def _cap_key(value):
    """(capacitance in pF rounded, voltage in V, size code) from a value text, or None. '0.1 uF' and '100 nF' give the same key."""
    v = str(value)
    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*(pF|nF|uF)\b", v)
    vm = re.search(r"\b(\d+(?:\.\d+)?)\s*V\b", v)
    sm = re.search(r"\b(0402|0603|0805|1206|1210|1812|2220)\b", v)
    if not (m and vm and sm):
        return None
    pf = float(m.group(1)) * {"pF": 1.0, "nF": 1e3, "uF": 1e6}[m.group(2)]
    return (round(pf, 3), float(vm.group(1)), sm.group(1))


def r26_flex_caps(c):
    """V6g (critic 2026-12-03_plan_freeze H2, fix 2): every ceramic capacitor with a pin on a battery-connected net (rules.yaml flex_caps.nets) is a listed
    soft-termination part whose capacitance, voltage and size equal its value text and whose LCSC number is the listed one, or it is listed OPEN (a FAIL that
    stays visible until a part exists or the owner rules). A placement note is required on each (block-file field `placement`; not checked on a KiCad netlist)."""
    T = c.R.get("flex_caps")
    if not T:
        c.fail("R26", "entry", "rules.yaml has no flex_caps table (critic 2026-12-03_plan_freeze H2)")
        return
    nets = set(T.get("nets") or [])
    for n in sorted(nets):
        if n not in c.nets:
            c.fail("R26", "entry", f"flex_caps net {n} is not in the netlist")
    soft = T.get("soft_parts") or {}
    open_of = {}
    for g in T.get("open") or []:
        for r in g["refs"]:
            open_of[r] = g
    scope = {}
    for n in sorted(nets & set(c.nets)):
        for p in c.nets[n]["pins"]:
            ref = p.split(".")[0]
            if re.match(r"C\d+$", ref) and re.search(CERAMIC, c.value(ref)):
                scope.setdefault(ref, set()).add(n)
    used, open_hits = set(), {}
    for ref in sorted(scope, key=lambda r: int(r[1:])):
        on = ", ".join(sorted(scope[ref]))
        part = str(c.comps[ref].get("part", "") or "")
        if not c.kicad and not str(c.comps[ref].get("placement", "")).strip():
            c.fail("R26", "data", f"{ref} on {on} has no placement note (keep away from screw posts, board edges, connector and fuse-holder bodies; mlcc_soft_termination.md 5)")
        if part in soft:
            e = soft[part]
            used.add(part)
            if ref in open_of:
                c.fail("R26", "entry", f"{ref} is a listed soft-termination part ({part}) and is also listed OPEN: remove it from flex_caps.open")
            if str(c.comps[ref].get("lcsc", "") or "") != str(e["lcsc"]):
                c.fail("R26", "design", f"{ref}: LCSC '{c.comps[ref].get('lcsc')}' is not {e['lcsc']}, the listed number of {part}. {e['source']}")
            if _cap_key(c.value(ref)) != _cap_key(e["value"]):
                c.fail("R26", "design", f"{ref}: value '{c.value(ref)[:40]}' does not match {part} ({e['value']}): same capacitance, voltage and size required. {e['source']}")
        elif ref in open_of:
            open_hits.setdefault(id(open_of[ref]), (open_of[ref], []))[1].append(ref)
        else:
            c.fail("R26", "design", f"{ref} on {on} ('{c.value(ref)[:30]}', part '{part or 'none'}') is not a listed soft-termination part and not listed OPEN (critic 2026-12-03_plan_freeze H2)")
    for g, refs in open_hits.values():
        c.fail("R26", "design", f"soft termination OPEN for {g['value']}: {', '.join(refs)} keep a standard-termination part: {g['why']}")
    for r in sorted(open_of):
        if r not in scope:
            c.fail("R26", "entry", f"{r} is listed OPEN in flex_caps but is not a ceramic capacitor on a flex_caps net")
    for part in sorted(set(soft) - used):
        c.note(f"R26 flex_caps soft part {part} is used by no capacitor in scope")

# ------------------------------------------------------------------------------------------------------------ R27
R27_OHM = 100.0
R27_PCH = re.compile(r"P-ch|P-channel|PMOS|BSS84", re.I)


def r27_off_paths(c):
    """V7 (critic 2026-12-03 C1): 'off' must mean off. Every charge path that the Pi switches off (default off with the Pi off) is walked with
    EVERY FET gate off: a FET conducts through its body diode only (N-channel source -> drain, P-channel drain -> source), a diode forward
    (and a zener / TVS backward), a resistor, link, fuse or inductor both ways, a capacitor not at all, a multi-pin part as its row in
    rules.yaml pack_isolation (controller, switch model, classified) or, with no row, between all its pins. A path from `from` to `to` with
    under R27_OHM of resistance is a FAIL: with EN low that charge path still conducts (a single FET's body diode, the LM74700 case).
    Coverage: every IC that a Pi enable line reaches (directly or through one resistor) and that has a pin on a pack node must have a row."""
    T = c.R.get("off_paths")
    PI = c.R.get("pack_isolation") or {}
    if not T:
        c.fail("R27", "entry", "rules.yaml has no off_paths table: the dock charge paths that the Pi switches off are not walked with their gates off (critic 2026-12-03 C1)")
        return
    rows = T.get("paths") or []
    pin_names = lambda ref: {p.split(".")[1] for p in c.pins(ref)}
    classified = PI.get("classified") or {}
    cm = PI.get("controller") or {}
    ctl_refs = {d["ctrl"] for d in PI.get("ideal_diodes") or []}
    sw_models = {d["ctrl"]: d.get("model") or {} for d in PI.get("ideal_diode_switches") or [] if "ctrl" in d}
    out = {}

    def one(a, b, ref, o, kind):
        if a and b and a != b:
            out.setdefault(a, []).append((b, ref, o, kind))

    def groups(ref, row):
        have = sorted(pin_names(ref))
        g = [have] if row.get("joined") == "all" else row.get("joined") or []
        for grp in g:
            ns = sorted({c.net_of(f"{ref}.{p}") for p in grp} - {None})
            for a, b in itertools.combinations(ns, 2):
                one(a, b, ref, 0.0, "inside of the part, as its row says")
                one(b, a, ref, 0.0, "inside of the part, as its row says")
        for a, b in row.get("oneway") or []:
            one(c.net_of(f"{ref}.{a}"), c.net_of(f"{ref}.{b}"), ref, 0.0, "inside of the part, one way")

    unknown = []
    for ref in sorted(c.comps):
        if c.build_state(ref) != "fitted" or len(c.pins(ref)) < 2:
            continue
        names, comp = pin_names(ref), c.comps[ref]
        text = f"{comp.get('value', '')} {comp.get('part', '')} {comp.get('role', '')}"
        if {"D", "S"} <= names:
            s, d = c.net_of(f"{ref}.S"), c.net_of(f"{ref}.D")
            if R27_PCH.search(text):
                one(d, s, ref, 0.0, "P-FET off: body diode")
            else:
                one(s, d, ref, 0.0, "N-FET off: body diode")
        elif names == {"A", "K"}:
            a, k = c.net_of(f"{ref}.A"), c.net_of(f"{ref}.K")
            one(a, k, ref, 0.0, "diode, forward")
            if R23_ZENER.search(text) or ref in (c.R.get("zener_clamps") or {}):
                one(k, a, ref, 0.0, "zener / TVS in breakdown")
        elif {"C", "E"} <= names:
            continue   # a transistor with its base off: not walked (stated in LIMITS)
        elif ref in sw_models:
            groups(ref, sw_models[ref])
        elif ref in ctl_refs and cm.get("joined"):
            groups(ref, cm)
        elif ref in classified:
            groups(ref, classified[ref])
        elif len(c.pins(ref)) == 2:
            a, b = c.two_nets(ref)
            if re.match(r"C\d+$", ref) and parse_farads(c.value(ref)) is not None:
                continue
            o = c.ohms(ref) if ref.startswith("R") else 0.0
            o = o if (o is not None and re.match(r"R\d+$", ref)) else 0.0
            one(a, b, ref, o, "resistor" if o > 0.1 else "link / fuse / inductor / pad pair")
            one(b, a, ref, o, "resistor" if o > 0.1 else "link / fuse / inductor / pad pair")
        else:
            unknown.append(ref)
            groups(ref, {"joined": "all"})
    if unknown:
        c.note(f"R27 parts with no row, walked as conducting between all their pins (worst case): {', '.join(unknown)}")

    for e in rows:
        name, a, b = e.get("name", "?"), c.node(e.get("from")), c.node(e.get("to"))
        if a is None or b is None or e.get("ctrl") not in c.comps:
            c.fail("R27", "entry", f"off path '{name}': from {e.get('from')} / to {e.get('to')} / controller {e.get('ctrl')} not all in the netlist ({e.get('source', '')})")
            continue
        best, prev, heap, done = {a: 0.0}, {}, [(0.0, a)], set()
        while heap:
            du, u = heapq.heappop(heap)
            if u in done:
                continue
            done.add(u)
            for v, ref, o, kind in out.get(u, []):
                if v == R23_RETURN:
                    continue
                if v not in best or du + o < best[v] - 1e-12:
                    best[v], prev[v] = du + o, (u, ref, kind)
                    heapq.heappush(heap, (best[v], v))
        if b not in best:
            c.note(f"R27 off path '{name}': no conducting path from {a} to {b} with every gate off ({e.get('source', '')})")
            continue
        path, n = [], b
        while n != a:
            u, ref, kind = prev[n]
            path.append(f"{ref} ({kind}) -> {n}")
            n = u
        txt = f"{a} -> " + " -> ".join(reversed(path))
        if best[b] < R27_OHM:
            c.fail("R27", "design", f"off path '{name}' still conducts with every gate off (EN low does not stop it): {txt}. {e.get('source', '')}")
        else:
            c.note(f"R27 off path '{name}': only a {best[b]:g} ohm path with every gate off (leakage, not a charge path): {txt}")

    # coverage: an IC reached by a Pi enable line that sits on a pack node must have a row
    pack_nodes = {c.node(p.get("node")) for p in (PI.get("packs") or {}).values() if p.get("node")} - {None}
    have = {e.get("ctrl") for e in rows}
    for en in c.R.get("mcu_enable_nets") or []:
        n = en["net"]
        if n not in c.nets:
            continue
        reach = {n} | {c.other_net(ref, n) for ref, _ in c.resistors_on(n)}
        for net in reach - {None, R23_RETURN}:
            for p in c.nets.get(net, {}).get("pins", []):
                ref = p.split(".")[0]
                if re.match(r"U\d+$", ref) and c.fitted(ref) and any(c.net_of(q) in pack_nodes for q in c.pins(ref)) and ref not in have:
                    c.fail("R27", "entry", f"{ref} is switched by the Pi line {n} and has a pin on a pack node, and no row of rules.yaml off_paths walks its path with the gates off")
    # D-050 (4 Dec 2026, logged in overnight/STATE.md): every pack charge switch of pack_isolation.ideal_diode_switches (the A packs' are switched by their
    # temperature comparators, not by a Pi line) must have an off_paths row too
    for d in PI.get("ideal_diode_switches") or []:
        if d.get("ctrl") and d["ctrl"] not in have:
            c.fail("R27", "entry", f"switch {d['ctrl']} ({d.get('from')} -> {d.get('to')}) is a pack charge switch in rules.yaml pack_isolation and no row of off_paths walks it with the gates off")


# ------------------------------------------------------------------------------------------------------------ R28
def r28_charge_sense(c):
    """D-044 (3 Dec 2026): every pack's charge path carries its own current shunt between the charger rail and the charge
    FET, and that shunt is a listed sense pair (so R1 checks its monitor pins). Reads the pack and charge-path rows of
    rules.yaml pack_isolation (packs, ideal_diodes, ideal_diode_switches) and the bus named in rules.yaml charge_sense.
    The charge FET's source net is read from the NETLIST, not from the row, so a row that drifts cannot hide a bypass."""
    S, T = c.R.get("charge_sense"), c.R.get("pack_isolation") or {}
    if not S:
        c.fail("R28", "entry", "rules.yaml has no charge_sense table: D-044 (per-pack charge sense) is not checked")
        return
    bus, lim, src = S["bus"], float(S["max_shunt_ohm"]), S["source"]
    listed = {e.get("shunt") for e in c.R.get("sense_pairs") or []}
    rows = [(d["to"], d["fet"]) for d in T.get("ideal_diodes") or [] if "to" in d and "fet" in d] + \
           [(d["to"], d["q1"]) for d in T.get("ideal_diode_switches") or [] if "to" in d and "q1" in d]
    for name, pk in (T.get("packs") or {}).items():
        node = pk.get("node")
        mine = [fet for to, fet in rows if to == node]
        if not mine:
            c.fail("R28", "entry", f"pack {name} ({node}): no charge-path row in rules.yaml pack_isolation (ideal_diodes / ideal_diode_switches with to = {node}). {src}")
            continue
        for fet in mine:
            n = c.net_of(f"{fet}.S")
            if n is None:
                c.fail("R28", "design", f"pack {name}: charge FET {fet} source is on no net. {src}")
                continue
            if n == bus:
                c.fail("R28", "design", f"pack {name}: charge FET {fet} source sits straight on {bus}: no current shunt in this charge path. {src}")
                continue
            shunts, bypass = [], []
            for p in c.nets.get(n, {}).get("pins", []):
                ref = p.split(".")[0]
                if ref in shunts or ref in bypass or len(c.pins(ref)) != 2 or set(c.two_nets(ref)) != {n, bus}:
                    continue
                o = c.ohms(ref)
                if ref.startswith("R") and c.fitted(ref) and o is not None and 0 < o <= lim:
                    shunts.append(ref)
                elif c.build_state(ref) == "fitted":
                    bypass.append(ref)
            if not shunts:
                c.fail("R28", "design", f"pack {name}: charge FET {fet} source net {n} is not joined to {bus} by a fitted shunt of {lim:g} ohm or less (none, not fitted, or 0 ohm): the charge current of this pack is not measured. {src}")
            elif len(shunts) > 1:
                c.fail("R28", "design", f"pack {name}: {n} is joined to {bus} by {len(shunts)} shunts in parallel ({', '.join(shunts)}): one path, one shunt. {src}")
            for b in bypass:
                c.fail("R28", "design", f"pack {name}: fitted part {b} ('{c.value(b)[:30]}') joins {n} to {bus} beside the shunt: the shunt is bypassed. {src}")
            for sh in shunts:
                if sh not in listed:
                    c.fail("R28", "entry", f"pack {name}: shunt {sh} is not a rules.yaml sense_pairs entry, so nothing checks that a monitor reads it. {src}")


# ------------------------------------------------------------------------------------------------------------ R29
def r29_pv_tvs(c):
    """D-067 / D-072: the diodes on the PV-voltage nets against the string, ACOV and the pins behind them (critic 2026-12-04_D062_D067 H2:
    rows matched by part AND lcsc; every fitted D-part with a pin on a net of declared v >= min_net_v is checked, not only listed positions)."""
    T = c.R.get("pv_tvs")
    if not T:
        c.fail("R29", "entry", "rules.yaml has no pv_tvs table: the PV TVS stand-off / breakdown / clamp are not checked (critic 2026-12-04_solar_audit H4)")
        return
    voc, k, tc = T["cold_voc"], T["br_tempco_per_c"], T["t_cold_c"]
    acov = c.sp_results.get(T["acov_setpoint"])
    if acov is None:
        c.fail("R29", "entry", f"pv_tvs: the R4 set-point row '{T['acov_setpoint']}' gave no worst case (missing or failed to evaluate): ACOV is not checked against the TVS breakdown")
    rows = T.get("parts") or {}
    pv_nets = set(T.get("pv_nets") or [])
    minv = T.get("min_net_v", 40)
    posmap = {}
    for pos in T["positions"]:
        posmap[frozenset((pos["a"], pos["b"]))] = pos

    def netv(n):
        try:
            return float(c.nets.get(n, {}).get("v") or 0)
        except (TypeError, ValueError):
            return 0.0

    found = {pos["name"]: [] for pos in T["positions"]}
    for ref in sorted(c.comps):
        if not c.fitted(ref) or not ref.startswith("D"):
            continue
        ns = [c.net_of(p) for p in c.pins(ref)]
        if not any(netv(n) >= minv for n in ns if n):
            continue
        a, b = (ns + [None, None])[:2]
        pos = posmap.get(frozenset((a, b)))
        pname = pos["name"] if pos else f"{a} to {b}"
        if pos:
            found[pos["name"]].append(ref)
        part = str(c.comps[ref].get("part", "")).strip()
        lcsc = str(c.comps[ref].get("lcsc", "")).strip()
        row = rows.get(part)
        if row is None:
            c.fail("R29", "design", f"{pname}: {ref} part '{part or '(none)'}' (on a net of {max(netv(n) for n in ns if n):g} V) has no rating row in rules.yaml pv_tvs.parts: its voltage ratings are unchecked against the {voc} V cold Voc. {T['source']}")
            continue
        if lcsc not in (row.get("lcsc") or []):
            c.fail("R29", "design", f"{pname}: {ref} part '{part}' carries LCSC '{lcsc or '(none)'}', not one the rating row was read for ({', '.join(row.get('lcsc') or []) or 'none listed'}): JLC places by LCSC number, so the row proves nothing for this part (critic 2026-12-04_D062_D067 H2). {row['source']}")
            continue
        vmax = max(netv(n) for n in ns if n)
        if row.get("kind") == "rectifier":
            if row["vrrm"] < vmax:
                c.fail("R29", "design", f"{pname}: {ref} ({part}) VRRM {row['vrrm']} V is under the {vmax:g} V declared on its nets. {row['source']}")
            else:
                c.note(f"R29 {pname}: {ref} ({part}) VRRM {row['vrrm']} V >= {vmax:g} V on its nets ok")
            continue
        if not row.get("bidir", False):
            kpin = c.net_of(f"{ref}.K")
            want = pos.get("cathode") if pos else None
            if want is None or kpin != want:
                c.fail("R29", "design", f"{pname}: {ref} ({part}) is unidirectional with its cathode on {kpin}; the position needs a bidirectional part or the cathode on {want}. {row['source']}")
        if row["vrwm"] < voc:
            c.fail("R29", "design", f"{pname}: {ref} ({part}) stand-off {row['vrwm']} V is under the cold Voc {voc} V: it conducts the string (up to its Isc) every cold day and no fuse opens. {row['source']}; {T['voc_source']}")
        vbr_cold = row["vbr_min"] * (1 - k * (25 - tc))
        need = [(voc, "the cold Voc")]
        on_pv = bool(pv_nets & {n for n in ns if n})
        if ((pos and pos.get("acov")) or (not pos and on_pv)) and acov is not None:
            need.append((acov[2], "the ACOV worst-case maximum"))
        for v, what in need:
            if not vbr_cold > v:
                c.fail("R29", "design", f"{pname}: {ref} ({part}) breakdown minimum at {tc} C is {vbr_cold:.2f} V, not above {what} {v:.2f} V. {row['source']}; tempco {k * 100:g} %/C ASSUMED ({T['tempco_source']})")
        limit = pos["limit"] if pos else T.get("default_limit", 85.0)
        lname = pos["limit_name"] if pos else "BQ25756 85 V absolute maximum (default for a TVS on a PV-voltage net not listed as a position)"
        if row["vc"] > limit:
            acc = next((x for x in T.get("accepted_vc") or [] if pos and x["position"] == pos["name"] and abs(x["vc"] - row["vc"]) < 1e-6), None)
            if acc is None:
                c.fail("R29", "design", f"{pname}: {ref} ({part}) clamps at {row['vc']} V at {row['ipp']} A, over the {limit} V {lname}, and no accepted_vc row names this clamp at this position. {row['source']}")
            else:
                c.note(f"R29 {pname}: {ref} ({part}) VC {row['vc']} V > {limit} V {lname} at full IPP: accepted exception ({acc['why']})")
        else:
            c.note(f"R29 {pname}: {ref} ({part}) VC {row['vc']} V <= {limit} V {lname} ok")
        if row["vrwm"] >= voc and vbr_cold > max(v for v, _ in need):
            c.note(f"R29 {pname}: {ref} ({part}) VRWM {row['vrwm']} V >= cold Voc {voc} V; VBR min at {tc} C {vbr_cold:.2f} V > " + ", ".join(f"{w} {v:.2f} V" for v, w in need) + " ok")
    for pos in T["positions"]:
        if len(found[pos["name"]]) < pos.get("min_count", 1):
            c.fail("R29", "design", f"{pos['name']}: {len(found[pos['name']])} fitted diodes between {pos['a']} and {pos['b']} ({', '.join(found[pos['name']]) or 'none'}); {pos.get('min_count', 1)} required. {pos['source']}")


RULES = [("R1", r1_sense), ("R2", r2_enable), ("R3", r3_i2c), ("R4", r4_setpoints), ("R5", r5_connectors), ("R6", r6_caps),
         ("R7", r7_logic), ("R8", r8_tbd), ("R9", r9_decoupling), ("R10", r10_rails), ("R11", r11_diodes),
         ("R12", r12_relations), ("R13", r13_levels), ("R15", r15_sources), ("R16", r16_build),
         ("R17", r17_fallback), ("R18", r18_connector_rating), ("R19", r19_fuses), ("R20", r20_timing), ("R21", r21_clamp_return),
         ("R22", r22_zener), ("R23", r23_pack_isolation), ("R24", r24_isolated), ("R25", r25_test_pads), ("R26", r26_flex_caps), ("R27", r27_off_paths), ("R28", r28_charge_sense), ("R29", r29_pv_tvs)]

LIMITS = [
    "no placement: decoupling is checked for presence in the block, not for the 2 mm distance (R9)",
    "no DC-bias derating of ceramics; no rating check on FETs, diodes, TVS, resistors, inductors; no fuse voltage or interrupting rating; no connector voltage; no temperature. "
    "Covered: capacitor voltage (R6), connector current for the LISTED connectors (R18), fuse value (R19), zener voltage against a pin limit (R22)",
    "DC solve (R2, R7) sees resistors, 0 ohm parts, links and fuses; diodes, FETs and IC outputs are open; a level driven by an IC is not modelled",
    "sequential logic is not evaluated: the power-up state of the port latches rests on the supervisor (R2)",
    "R4 'nominal only' entries have no spread; the TS entries rest on an ASSUMED NTC (B3380)",
    "R11 uses declared net levels; bidirectional TVS parts have no orientation",
    "R12 checks the listed relations, not every pin of every IC (that is the 20.1 pin audit)",
    "entries marked 'block file only: NOT independently sourced' guard against drift only",
    "R15 is a connectivity walk: a FET or diode listed as a pass part counts when fitted, whatever its gate does; power nets outside the rail table need no source",
    "R16 / R17 hold the default build and the fallback wiring where the block notes put them: they do not show that a fallback works (the external-charger landing is under a STOP note, critic C1)",
    "R18 uses the current typed on the net (`i`); R20 is nominal only; R21 sees A / K diodes only, not what an IC output or a 2-pin TVS puts on a logic net",
    "rules.yaml and the block files have one author: an expectation taken from a block note or from that author's DECISIONS entry cannot catch a wrong first choice",
    "R23 walks the default build only: one shorted diode FET or one gate stuck high breaks the pack-isolation guarantee and is not modelled (critic 2026-12-02 pack_isolation_a2 H1); "
    "leakage (uA pin currents) is not walked; the inside of an IC is what its row in rules.yaml pack_isolation classified says (a wrong row is not caught; the BQ25756 row rests on pin types); "
    "a part with three or more pins on no net that can feed a pack has no row and is not walked; packs are recognised by the connector's role text",
    "R27 walks the dock charge paths with every gate off (body diodes only); transistors with their base off are not walked; a path through 100 ohm or more is leakage, a NOTE",
    "R28 checks that a shunt is in each pack charge path and listed as a sense pair (R1 then checks the monitor pins); it does not check the monitor's address, range or that firmware reads it",
    "pad order of diodes and FETs is not a netlist property: netlist_diff.py compares it where the block note gives the datasheet pads, the 20.2 footprint audit owns the rest",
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
    c.r6_strict, c.r6_counts = [], {"R6a": 0, "R6a_dnp": 0, "R6b": 0, "R6f": 0}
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
    k = c.r6_counts
    print("R6 reads every capacitor's voltage three ways; each reading has its own id and its own count of FAIL lines:")
    print(f"   (a) R6a  steady-state voltage against 50 % (ceramic) / 80 % (other) of rating, ground truth 16.1: {k['R6a']} FAIL"
          + (f" ({k['R6a_dnp']} of them on not-fitted footprints, tagged '(DNP footprint)')" if k["R6a_dnp"] else ""))
    print(f"   (b) R6b  surge clamp level against 100 % of rating, every capacitor: {k['R6b']} FAIL")
    print(f"   (c) R6f  surge clamp level against 80 % of rating, NON-ceramic capacitors (16.1 'all other parts <= 80 % ... at worst case'): {k['R6f']} FAIL")
    print(f"   not a FAIL, counted: ceramics that pass (a) and whose CLAMP level is over 50 % of rating: {len(c.r6_strict)}"
          + (f" ({', '.join(c.r6_strict)})" if c.r6_strict else "") + ". 16.1 words the ceramic limit 'used at'; the owner may ask for the stricter reading.")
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
    proposed = R.get("proposed_exceptions") or []   # D-076 (critic 2026-12-04_D068_D072 L6): tags only; never changes the result
    n_prop = 0
    for f in c.fails:
        acc = next((e for e in accepted if f.startswith(e["line"])), None)
        pe = next((e for e in proposed if re.match(e["line"], f)), None)
        n_prop += bool(pe)
        tag = f"  [ACCEPTED OPEN: {acc.get('id')}, {acc.get('owner')}]" if acc else (f"  [PROPOSED: {pe['exception']}, NOT SIGNED]" if pe else "  [NOT ON THE EXCEPTION LIST]")
        print("FAIL", f + tag)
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
    print(f"on the proposed exception list (PLAN, not signed by the owner): {n_prop} of {len(c.fails)}; not on it: {len(c.fails) - n_prop}")
    bad = bool(open_fails or errs0)
    print("RESULT:", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
