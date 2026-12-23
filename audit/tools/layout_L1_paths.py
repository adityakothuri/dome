#!/usr/bin/env python3
"""L1_layout_power, section G: DC current paths on the routed copper.
Run from the repo root:  timeout 600 .venv/bin/python audit/tools/layout_L1_paths.py > audit/tools/layout_L1_paths_out.txt
Needs audit/tools/_L1_cache/geom.json (made by layout_L1_export.py with kipython).
Design currents: the `i` field of each net in state/intent_netlist.yaml (printed per path).
Capacity: IPC-2221B closed form I = k dT^0.44 A^0.725 (A in mil^2; k 0.048 outer, 0.024 inner). The IPC-2152 charts are
not on file: the column "cons" applies the inner-layer k to every layer as the conservative stand-in (ASSUMED).
dT = 20 K (45 C sealed-box air + 20 K = 65 C copper, under the CSS2H 70 C terminal rating, css2h-2512.pdf p.1).
"""
import sys, time
sys.path.insert(0, "audit/tools")
import yaml
from l1_geom import full_net, short
from l1_solve import solve, capacity, CU, RHO, T_COPPER

NL = yaml.safe_load(open("state/intent_netlist.yaml"))["nets"]
def I(n):
    return float(NL[n]["i"])

D = lambda r: [(r, [5, 6, 7, 8])]       # TDSON / DFN drain pins + tab (pad 8 duplicates are the tab)
S = lambda r: [(r, [1, 2, 3])]
P = lambda r, *n: [(r, list(n))]

PATHS = []
def path(name, net, terms, h=0.1):
    PATHS.append((name, full_net(net), terms, h))

# PV entry and charger input
path("PV_CONN_P J201.3 -> F201.1", "PV_CONN_P", [("J201.3", P("J201", 3), I("PV_CONN_P")), ("F201.1", P("F201", 1), -I("PV_CONN_P"))])
path("PV_POS F201.2 -> R101.1", "PV_POS", [("F201.2", P("F201", 2), I("PV_POS")), ("R101.1", P("R101", 1), -I("PV_POS"))])
path("CHG_VIN R101.2 -> Q101 drain", "CHG_VIN", [("R101.2", P("R101", 2), I("CHG_VIN")), ("Q101.D", D("Q101"), -I("CHG_VIN"))])
path("PV_NEG J201.1 -> Q201 drain", "PV_NEG", [("J201.1", P("J201", 1), I("PV_NEG")), ("Q201.D", D("Q201"), -I("PV_NEG"))])
# power stage DC (RMS envelope, each FET alone carrying the inductor current)
path("CHG_SW1 Q101 source -> L101.1", "CHG_SW1", [("Q101.S", S("Q101"), I("CHG_SW1")), ("L101.1", P("L101", 1), -I("CHG_SW1"))])
path("CHG_SW1 Q102 drain -> L101.1", "CHG_SW1", [("Q102.D", D("Q102"), I("CHG_SW1")), ("L101.1", P("L101", 1), -I("CHG_SW1"))])
path("CHG_SW2 L101.2 -> Q104 source", "CHG_SW2", [("L101.2", P("L101", 2), I("CHG_SW2")), ("Q104.S", S("Q104"), -I("CHG_SW2"))])
path("CHG_SW2 L101.2 -> Q103 drain", "CHG_SW2", [("L101.2", P("L101", 2), I("CHG_SW2")), ("Q103.D", D("Q103"), -I("CHG_SW2"))])
path("CHG_OUT Q104 drain -> R102.1", "CHG_OUT", [("Q104.D", D("Q104"), I("CHG_OUT")), ("R102.1", P("R102", 1), -I("CHG_OUT"))])
path("CHG_BAT R102.2 -> JP101.1", "CHG_BAT", [("R102.2", P("R102", 2), I("CHG_BAT")), ("JP101.1", P("JP101", 1), -I("CHG_BAT"))])
path("CHG_LINK JP101.2 -> Q108 source", "CHG_LINK", [("JP101.2", P("JP101", 2), I("CHG_LINK")), ("Q108.S", S("Q108"), -I("CHG_LINK"))])
path("CHG_OVP_MID Q108 drain -> Q109 drain", "CHG_OVP_MID", [("Q108.D", D("Q108"), I("CHG_OVP_MID")), ("Q109.D", D("Q109"), -I("CHG_OVP_MID"))])
for sh in ("R317", "R337", "R423", "R453"):
    path(f"CHG_BUS Q109 source -> {sh}.1 (all charge to one pack)", "CHG_BUS", [("Q109.S", S("Q109"), I("CHG_BUS")), (f"{sh}.1", P(sh, 1), -I("CHG_BUS"))])
# packs and docks: connector -> fuse -> pack node -> Dd FET pair; charge leg
for J, F, Q1, Q2, Qc, Qh, shn, cin, pnet, knet in (
        ("J301", "F301", "Q305", "Q306", "Q307", "Q308", "R317", "A1_CHG_IN", "BATA1_P", "PK_A1"),
        ("J321", "F321", "Q325", "Q326", "Q327", "Q328", "R337", "A2_CHG_IN", "BATA2_P", "PK_A2"),
        ("J401", "F401", "Q403", "Q404", "Q405", "Q408", "R423", "P1_CHG_IN", "P1_PORT", "P1_PK"),
        ("J431", "F431", "Q433", "Q434", "Q435", "Q438", "R453", "P2_CHG_IN", "P2_PORT", "P2_PK")):
    pin = 3 if J in ("J301", "J321") else 2
    ip = I(pnet); ik = I(knet)
    path(f"{pnet} {J}.{pin} -> {F}.1", full_net(pnet), [(f"{J}.{pin}", P(J, pin), ip), (f"{F}.1", P(F, 1), -ip)])
    path(f"{knet} {F}.2 -> {Q1}+{Q2} sources (discharge)", full_net(knet), [(f"{F}.2", P(F, 2), ik), (f"{Q1}.S", S(Q1), -ik / 2), (f"{Q2}.S", S(Q2), -ik / 2)])
    path(f"{knet} {Qh} source -> {F}.2 (charge)", full_net(knet), [(f"{Qh}.S", S(Qh), I(cin)), (f"{F}.2", P(F, 2), -I(cin))])
    path(f"{cin} {shn}.2 -> {Qc} source", full_net(cin), [(f"{shn}.2", P(shn, 2), I(cin)), (f"{Qc}.S", S(Qc), -I(cin))])
    path(f"BAT_BANK {Q1}+{Q2} drains -> R501.1 (this pack alone)", "BAT_BANK", [(f"{Q1}.D", [(Q1, [5])], ik / 2), (f"{Q2}.D", [(Q2, [5])], ik / 2), ("R501.1", P("R501", 1), -ik)], h=0.1)
# bank to loads
path("VBAT_SYS R501.2 -> U1201 EP (6.7 A) + U1001.8 (5.9 A)", "VBAT_SYS",
     [("R501.2", P("R501", 2), I("VBAT_SYS")), ("U1201.15", P("U1201", 15), -I("SL_VIN")), ("U1001.8", P("U1001", 8), -(I("VBAT_SYS") - I("SL_VIN")))])
# Pi 5 V
path("PI_SW U1001.6 -> L1001.1", "PI_SW", [("U1001.6", P("U1001", 6), I("PI_SW")), ("L1001.1", P("L1001", 1), -I("PI_SW"))], h=0.05)
path("PI_5V_BUCK L1001.2 -> JP1002.1", "PI_5V_BUCK", [("L1001.2", P("L1001", 2), I("PI_5V_BUCK")), ("JP1002.1", P("JP1002", 1), -I("PI_5V_BUCK"))])
path("PI_5V_ANODE JP1002.2 -> Q1001 source", "PI_5V_ANODE", [("JP1002.2", P("JP1002", 2), I("PI_5V_ANODE")), ("Q1001.S", S("Q1001"), -I("PI_5V_ANODE"))])
path("+5V_PI Q1001 drain -> J1001.10 + J1001.20", "+5V_PI", [("Q1001.D", D("Q1001"), I("+5V_PI")), ("J1001.10", P("J1001", 10), -I("+5V_PI") / 2), ("J1001.20", P("J1001", 20), -I("+5V_PI") / 2)])
# Starlink
path("SL_VIN U1201 OUT pins -> JP1201.1", full_net("SL_VIN"), [("U1201.OUT", P("U1201", 8, 9, 10, 12, 13, 14), I("SL_VIN")), ("JP1201.1", P("JP1201", 1), -I("SL_VIN"))])
path("SL_OUT JP1201.2 -> J1201.2", full_net("SL_OUT"), [("JP1201.2", P("JP1201", 2), I("SL_OUT")), ("J1201.2", P("J1201", 2), -I("SL_OUT"))])

# ground returns (whole GND net, all six layers, coarser grid)
PI_GND = [("J1001", [4, 5, 8, 9, 18, 19])]
BUCK_GND = [("U1001", [9, 3]), ("C1002", [2]), ("C1003", [2]), ("C1004", [2]), ("C1007", [2]), ("C1008", [2]), ("C1009", [2]), ("C1015", [2])]
for J in ("J301", "J401"):
    path(f"GND discharge: Pi 9.8 A in at J1001, buck input 5.9 A, Starlink 6.7 A in at J1201.1, all out at {J}.1", "GND",
         [("J1001.GND", PI_GND, I("+5V_PI")), ("J1201.1", P("J1201", 1), I("SL_OUT")), ("U1001 GND", BUCK_GND, -(I("+5V_PI") - (I("VBAT_SYS") - I("SL_VIN")))),
          (f"{J}.1", P(J, 1), -(I("SL_OUT") + I("VBAT_SYS") - I("SL_VIN")))], h=0.25)
path("GND charging: pack return 8.5 A J301.1 -> charger output side (Q103 S), PV return 7.4 A charger input side (Q102 S) -> Q201 S", "GND",
     [("J301.1", P("J301", 1), I("CHG_OUT")), ("Q103.S", S("Q103"), -I("CHG_OUT")), ("Q102.S", S("Q102"), I("PV_NEG")), ("Q201.S", S("Q201"), -I("PV_NEG"))], h=0.25)

def report(name, net, terms, h, dT=20.0):
    t0 = time.time()
    r = solve(net, terms, h=h)
    print(f"\n### {name}   [net {short(net)}, grid {h} mm, {r['nodes']} nodes, {time.time()-t0:.1f} s]")
    print("  terminals: " + ", ".join(f"{lab} {cur:+.2f} A" for lab, _, cur in terms))
    vt = r["Vterm"]
    vmax = max(vt.values())
    print("  terminal voltages (mV, ref = last): " + ", ".join(f"{k} {v*1e3:.2f}" for k, v in vt.items()))
    print(f"  copper loss {r['loss_W']*1e3:.1f} mW at {T_COPPER:.0f} C copper (rho {RHO:.3e} ohm m)")
    lays = r["layers"]
    Itot = sum(r["curr"][l] for l in lays)
    # narrowest effective width per layer among cuts where that layer carries >= 10 % of the cut current
    print("  per layer: min effective width where the layer carries >=10% of the cut current, cuts within 0.5 mm of a terminal pad skipped; worst IPC margin on that layer")
    worst = (9e9, None)
    for l in lays:
        best = None
        for k in range(len(r["levels"])):
            Il = r["curr"][l][k]
            if Itot[k] < 0.5 * Itot.max() or Il < 0.1 * Itot[k] or Il < 0.05 or r["near"][k]:
                continue
            w = r["weff"][l][k]
            cap_std = capacity(w, l, dT, "2221")
            cap_con = capacity(w, l, dT, "2221int")
            m = cap_std / Il
            if best is None or m < best[0]:
                best = (m, w, r["width"][l][k], Il, cap_std, cap_con)
        if best:
            m, w, wg, Il, cs, cc = best
            tag = "FAIL" if m < 1 else ("UNPROVEN(cons)" if cc < Il else "PASS")
            print(f"    {l:6s} t={CU[l][0]*1000:.1f} um: w_eff {w:5.2f} mm (contour {wg:5.2f} mm) carries {Il:5.2f} A; IPC-2221B cap {cs:5.2f} A (margin {m:4.2f}); cons {cc:5.2f} A -> {tag}")
            worst = min(worst, (m, l))
    hs = r["hotspot"]
    print("  peak sheet current density away from terminal pads (A per mm of width): " + ", ".join(f"{l} {v[0]:.2f} at ({v[1]:.1f},{v[2]:.1f})" for l, v in hs.items() if v[0] > 0.05))
    dT, loc = r["dT_local"]
    print(f"  local copper rise above the nearest GND plane (plane isothermal, FR-4 k 0.3 W/mK, no convection): max {dT:.1f} K at {loc[0]} ({loc[1]:.1f},{loc[2]:.1f})")
    vias = r["vias"]
    nv1 = sum(1 for v in vias if v[0] > 1.0)
    if vias:
        print(f"  vias of this net: {len(vias)}; max current in one via segment {vias[0][0]:.2f} A at ({vias[0][1]:.2f},{vias[0][2]:.2f}) drill {vias[0][3]}; segments > 1 A: {nv1}")
    else:
        print("  vias of this net: 0 (all current on one layer)")
    return r, worst

if __name__ == "__main__":
    only = sys.argv[1:]
    print(__doc__)
    print(f"copper thickness from the board stack-up: " + ", ".join(f"{l} {v[0]*1000:.1f} um" for l, v in CU.items()))
    summary = []
    for name, net, terms, h in PATHS:
        if only and not any(o in name for o in only):
            continue
        r, worst = report(name, net, terms, h)
        summary.append((name, worst))
    print("\n## SUMMARY (worst IPC-2221B margin per path, dT 20 K)")
    for name, (m, l) in summary:
        print(f"  {m:6.2f}  {l}  {name}")
