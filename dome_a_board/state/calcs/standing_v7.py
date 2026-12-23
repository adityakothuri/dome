#!/usr/bin/env python3
"""Board standing current at the battery on netlist V7 (6 Dec 2026, audit E-7: idle_budget.py is V4-era and stops on the V7 topology).

Writes state/calcs/standing_v7.md. Run: .venv/bin/python state/calcs/standing_v7.py
Replaces idle_budget.md as the source of the board's standing current. idle_budget.py / .md are history (V4: battery input stages, port
switches, load disconnect, INA228, Q106, all cut in D-029 / D-033 / D-060).

Method:
1. Parts: every fitted part with a pin on an always-live net (the pack leads, the pack nodes, BAT_BANK, VBAT_SYS) is found from the
   netlist. Each IC's current is taken from its datasheet file for the state it is in when the Pi is down (its enable lines at their
   pull-downs) and the PV is dark (the charger side, CHG_BUS / CHG_REGN, dead). The script stops if a part on a live net is not classified.
2. Resistors: nodal solve of the netlist's resistor network with the live nets held at the bus voltage and GND at 0. Every other net
   floats; IC pins are taken as open. A resistor from a live net into a net with no resistive path to GND, but with a transistor or IC pin
   on it, is reported as state-dependent with its V / R upper bound.
3. Two states: (S1) Pi down, buck enabled by its divider (the Pi rail kept alive; the buck and the Pi are the Pi's load, not counted
   here); (S2) the buck held off (UV cut): its shutdown current is added. Nothing is measured.
"""
import pathlib
import re
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
NL = yaml.safe_load((HERE.parent / "intent_netlist.yaml").read_text())
C, N = NL["components"], NL["nets"]
PIN2NET = {str(p): n for n, d in N.items() for p in (d.get("pins") or [])}
OUT = HERE / "standing_v7.md"

LIVE = {"BATA1_P", "BATA2_P", "P1_PORT", "P2_PORT", "PK_A1", "PK_A2", "P1_PK", "P2_PK", "BAT_BANK", "VBAT_SYS"}
V_TYP, V_MAX = 13.3, 14.6   # V, LFP resting / full (charge_sense.md, D-044 absorb band); the bound uses 14.6 V


def stop(msg):
    print("STOP:", msg)
    sys.exit(1)


def nets_of(ref):
    return {PIN2NET[q] for q in PIN2NET if q.split(".")[0] == ref}


def part(ref):
    return str(C[ref].get("part", ""))


fitted = {r for r, c in C.items() if not c.get("dnp")}
on_live = sorted(r for r in fitted if nets_of(r) & LIVE)

# ---------------------------------------------------------------- 1. ICs and semiconductors on live nets
ROWS = []   # (item, typ uA, max uA, source)
seen = set()


def row(item, typ, mx, src, refs):
    ROWS.append((item, typ, mx, src))
    seen.update(refs)


dd = [r for r in on_live if part(r).startswith("LM74700")]
# EN of each Dd: pulled to its own pack node through 10 k (netlist), so the controller is ON whenever its pack is there
for r in dd:
    en = PIN2NET[f"{r}.3"]
    pull = [p.split(".")[0] for p in N[en]["pins"] if p.startswith("R")]
    ok = any(nets_of(x) & LIVE for x in pull)
    if not ok:
        stop(f"{r}: EN net {en} is not pulled to a live net; this script assumes the V7 always-on discharge diode")
row(f"Discharge ideal-diode controllers LM74700, {len(dd)}, ON (EN pulled to the pack node): I(Q) from ANODE", len(dd) * 80.0, len(dd) * 130.0,
    "lm74700-q1.md: I(Q) 80 typ / 130 max uA (SNOSD17G p.6); netlist " + ", ".join(dd), dd)
row(f"Their EN pins through the 10 k pull-ups, {len(dd)} x I(EN) at V(EN) = 12 V", len(dd) * 3.0, len(dd) * 5.0,
    "lm74700-q1.md: I(EN) 3 typ / 5 max uA (p.6)", [p.split(".")[0] for r in dd for p in N[PIN2NET[f'{r}.3']]["pins"] if p.startswith("R")])
row(f"Their CATHODE pins on BAT_BANK, {len(dd)} (critic round 2 M3)", len(dd) * 1.2, len(dd) * 2.2,
    "lm74700-q1.md: CATHODE sink 1.2 typ / 2.2 max uA at VAK = -100 mV (p.7; the largest of the three rows, as the V4 idle_budget)", [])
dc = [r for r in on_live if part(r).startswith("LM74800")]
row(f"Charge-path controllers LM74800, {len(dc)}, in shutdown (EN at its pull-down with the Pi down)", len(dc) * 2.87, len(dc) * 5.0,
    "lm7480.md: shutdown 2.87 typ / 5 max uA (p.5, p.16); EN default-off (lm7480.md 'Default off with the Pi off')", dc)
row("Starlink switch BTG7016A U1201 in sleep (IN and DEN low), TJ 85 C or below", 0.03, 0.2, "btg7016a-1epw.md: sleep 0.03 / 0.2 uA (p.28)", ["U1201"])
row("INA237 U501 VBUS input on BAT_BANK, ZVBUS 0.8 / 1 / 1.2 Mohm (active-mode figure; the part's supply PI_3V3 is the Pi's)", V_TYP / 1.0, V_MAX / 0.8,
    "ina237.md (SBOSA20A p.5): typ V / 1 Mohm, max V / 0.8 Mohm", ["U501"])
tvs = [r for r in on_live if part(r).startswith("SMDJ16A")]
row(f"Battery-side TVS SMDJ16A, {len(tvs)}, leakage below VRWM 16 V", len(tvs) * 1.0, len(tvs) * 2.0,
    "tvs_bat_smdj16a.md: 2 uA max at VRWM; typical 'less than 1 uA above 10 V' (p.1)", tvs)
cp = [r for r in on_live if part(r).startswith("NTMFS5C670NL") and PIN2NET.get(f"{r}.D", "").endswith("_DC_MID") or
      (part(r).startswith("NTMFS5C670NL") and "_DC_" in "".join(nets_of(r)))]
row(f"Charge-pair FETs on the pack nodes, {len(cp)}, off (pack node to the dead charger side)", len(cp) * 0.1, len(cp) * 10.0,
    "ntmfs5c670nl.md: IDSS 10 uA max at 60 V, 25 C; 0.1 uA typ one curve point (pack_isolation_a2.md 6.1). Hot: NOT ON FILE", cp)
dd_fet = [r for r in on_live if part(r).startswith("NTMFS5C670NL") and r not in cp]
row(f"Discharge FETs, {len(dd_fet)}, ON (conducting the load): no standing current of their own", 0.0, 0.0, "they carry the load, not a leakage", dd_fet)
row("Pi buck TPS56837 U1001, running (S1): its 45 uA non-switching I(Q) (tps56837.md p.5, typ; no max) and the Pi's draw are carried in energy_v6.md (IQ_BUCK, P_PI_OFF), not here", 0.0, 0.0, "energy_v6.py IQ_BUCK; S2 below for the buck held off", ["U1001"])
# passive or no-current parts on live nets
for r in on_live:
    if r in seen:
        continue
    p = part(r)
    if r.startswith(("C", "TP", "F", "J", "JP")) or p.startswith(("CSS2H", "0891010", "Littelfuse")):
        seen.add(r)
missing = [r for r in on_live if r not in seen and not r.startswith("R")]
if missing:
    stop(f"parts on live nets not classified: {missing}")

# ---------------------------------------------------------------- 2. resistor network, nodal solve
res = []
for r in fitted:
    if not r.startswith("R"):
        continue
    v = str(C[r].get("value", ""))
    m = re.match(r"\s*([0-9.]+)\s*(m(?:ohm)?|k|M|ohm|R)?", v.replace("Ω", "ohm"))
    if not m:
        continue
    x = float(m.group(1))
    unit = (m.group(2) or "")
    mult = {"k": 1e3, "M": 1e6, "m": 1e-3, "mohm": 1e-3, "ohm": 1.0, "R": 1.0, "": 1.0}[unit]
    a, b = PIN2NET.get(f"{r}.1"), PIN2NET.get(f"{r}.2")
    if a and b and a != b:
        res.append((r, a, b, max(x * mult, 1e-3)))   # 0 ohm links as 1 mohm
# live nets are one node (the bus voltage; the drops between them are mohm)
def node(n):
    return "LIVE" if n in LIVE else n
edges = [(r, node(a), node(b), R) for r, a, b, R in res if not (node(a) == "LIVE" and node(b) == "LIVE")]
# only nets reachable from LIVE through resistors (not through GND) can carry a live current
adj = {}
for _, a, b, _ in edges:
    adj.setdefault(a, set()).add(b)
    adj.setdefault(b, set()).add(a)
reach, todo = set(), ["LIVE"]
while todo:
    x = todo.pop()
    for y in adj.get(x, ()):
        if y not in reach and y not in ("GND", "LIVE"):
            reach.add(y)
            todo.append(y)
edges = [e for e in edges if (e[1] in reach or e[1] in ("LIVE", "GND")) and (e[2] in reach or e[2] in ("LIVE", "GND"))]
nodes = sorted(reach)
idx = {n: i for i, n in enumerate(nodes)}
G = [[0.0] * len(nodes) for _ in nodes]
I = [0.0] * len(nodes)
for _, a, b, R in edges:
    g = 1.0 / R
    for x, y in ((a, b), (b, a)):
        if x in idx:
            G[idx[x]][idx[x]] += g
            if y in idx:
                G[idx[x]][idx[y]] -= g
            elif y == "LIVE":
                I[idx[x]] += g * 1.0   # unit source: currents scale with V
# floating islands: give each node a tiny leak to GND so the solve is defined; a node with no real path sits at the LIVE level
for k in range(len(nodes)):
    G[k][k] += 1e-12   # 1 Tohm to GND per floating node so the solve is defined


def solve(A, b):
    """Gaussian elimination with partial pivoting (pure Python; the project venv has no numpy)."""
    n = len(b)
    M = [row_[:] + [b[i]] for i, row_ in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r_: abs(M[r_][c]))
        M[c], M[piv] = M[piv], M[c]
        for r_ in range(c + 1, n):
            f = M[r_][c] / M[c][c]
            if f:
                for k in range(c, n + 1):
                    M[r_][k] -= f * M[c][k]
    x = [0.0] * n
    for c in range(n - 1, -1, -1):
        x[c] = (M[c][n] - sum(M[c][k] * x[k] for k in range(c + 1, n))) / M[c][c]
    return x


Vn = solve(G, I) if nodes else []
volt = {n: Vn[idx[n]] for n in nodes}
volt["LIVE"], volt["GND"] = 1.0, 0.0
live_edges = [(r, a, b, R) for r, a, b, R in edges if "LIVE" in (a, b)]
I_RES = 0.0
RES_ROWS, STATE_DEP = [], []
for r, a, b, R in sorted(live_edges):
    other = b if a == "LIVE" else a
    i_unit = (1.0 - volt[other]) / R          # A per volt of bus
    far = other
    real = [p for p in N.get(far, {}).get("pins", []) if not str(p).startswith(("R", "C", "TP"))] if far != "GND" else []
    # IC inputs whose current section 1 already counts or bounds: LM74700 EN (pin 3, I(EN) row), INA237 IN+ / IN- (pins 10 / 9, IB 2.5 nA max, ina237.md p.5)
    known_inputs = all((str(q_).split(".")[0] in dd and str(q_).endswith(".3")) or (part(str(q_).split(".")[0]).startswith("INA237") and str(q_).split(".")[1] in ("9", "10"))
                       for q_ in real)
    if i_unit * 1e6 * V_MAX < 0.001 and real and not known_inputs:
        STATE_DEP.append((r, far, R, V_MAX / R * 1e6, ", ".join(real)))
    I_RES += i_unit
    RES_ROWS.append((r, far, R, i_unit * V_TYP * 1e6, i_unit * V_MAX * 1e6))
res_typ, res_max = I_RES * V_TYP * 1e6, I_RES * V_MAX * 1e6

# ---------------------------------------------------------------- 3. totals
tot_typ = sum(t for _, t, _, _ in ROWS) + res_typ
tot_max = sum(m for _, _, m, _ in ROWS) + res_max
BUCK_SD = 3.0   # uA typ, TPS56837 shutdown supply current, VEN = 0 V, 25 C (tps56837.md p.5); no max given
L = []
p = L.append
p("# Board standing current at the battery, netlist V7 (6 Dec 2026)\n")
p("Generated by `state/calcs/standing_v7.py`. Do not edit by hand. Replaces `idle_budget.md` (V4-era: battery input stages, port switches, load disconnect, INA228, Q106, all cut). "
  "State: PV dark (charger side dead), Pi down with its enable lines at their pull-downs. Parts found from the netlist; IC figures from their datasheet files; resistor currents by a nodal solve of the netlist's resistor network. Nothing measured.\n")
p(f"**Result: {tot_typ:.0f} uA typical, {tot_max:.0f} uA maximum** at {V_TYP} / {V_MAX} V, the Pi buck running (S1). "
  f"With the buck held off (S2, UV cut): + {BUCK_SD:g} uA typical (no maximum on file). That is {tot_typ * V_TYP * 24 / 1e6:.2f} Wh/day typical, {tot_max * V_MAX * 24 / 1e6:.2f} Wh/day at the maximum figures [calc].\n")
p("## 1. Parts\n")
p("| Item | typ (uA) | max (uA) | Source |")
p("|---|---|---|---|")
for it, t, m, s in ROWS:
    p(f"| {it} | {t:.2f} | {m:.2f} | {s} |")
p(f"| Resistor network (section 2) | {res_typ:.2f} | {res_max:.2f} | nodal solve |")
p(f"| **Total** | **{tot_typ:.1f}** | **{tot_max:.1f}** | |")
p("\n## 2. Resistors from the live nets\n")
p(f"Nodal solve: live nets held at the bus, GND at 0, other nets floating, IC pins open. {len(res)} resistors in the network. typ at {V_TYP} V, max at {V_MAX} V.\n")
p("| Resistor | Far net | R (ohm) | typ (uA) | max (uA) |")
p("|---|---|---|---|---|")
for r, far, R, t, m in RES_ROWS:
    p(f"| {r} | {far} | {R:g} | {t:.3f} | {m:.3f} |")
if STATE_DEP:
    p("\nState-dependent (no resistive return; a transistor or IC pin on the far net decides). Upper bound V / R each:\n")
    for r, far, R, ub, pins in STATE_DEP:
        p(f"- {r} into {far} ({R:g} ohm): at most {ub:.1f} uA if the far net is pulled to GND ({pins}).")
p("\n## 3. Not on file / assumptions\n")
p(f"- **Hot bound (critic round 2 M3):** NTMFS5C670NL IDSS is 10 uA max at TJ 25 C and **250 uA max at TJ 125 C** (VDS 60 V; refs/datasheets/txt NTMFS5C670NL electrical table, the text layer prints the unit as mA, the datasheet file reads uA). The {len(cp)} charge-pair FETs off on the pack nodes could then take up to {len(cp) * 250} uA at a 125 C junction; the box design air is 70 C and no figure between 25 and 125 C is given. Not in the total; a bound.")
p("- The pack's own PCM drain (product 266: PCM 5175 'Current consumption for single cell <= 20uA'; LF-H NOT ON FILE) is the pack's, not the board's.")
p("- The 8 always-on discharge controllers are the largest item. They are on by design (V7, D-050): the bus is fed from whichever pack is highest.")
OUT.write_text("\n".join(L) + "\n")
print(f"standing {tot_typ:.1f} / {tot_max:.1f} uA; parts {len(on_live)} on live nets; resistors {res_typ:.2f} / {res_max:.2f} uA; state-dependent {len(STATE_DEP)}")
