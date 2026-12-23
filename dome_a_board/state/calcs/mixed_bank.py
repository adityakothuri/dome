#!/usr/bin/env python3
"""Mixed bank: battery A = two LF-H1P6S4R2WRH-V1 (4.5 Ah, 7 A), wings = two BatterySpace product 266 (6.6 Ah, 16 A PCM).
Change relayed from the enclosure session (CAD_SYNC.md exchange 59, line 285); vendor page read by that session; no
datasheet file for either pack in this repo. Calculation and proposal only: nothing in state/intent, SPEC.md,
requirements.json or the netlist is changed. Every constant names the file and line it came from.
Output: state/calcs/mixed_bank.md
"""
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
out = []
P = out.append


def table(head, rows):
    P("| " + " | ".join(head) + " |")
    P("|" + "---|" * len(head))
    for r in rows:
        P("| " + " | ".join(str(c) for c in r) + " |")
    P("")


def m(x):           # ohm -> "12.3" mohm text
    return f"{x * 1e3:.1f}"


# ================================================================ INPUTS (each with its source)
# LF-H (battery A, two packs): DECISIONS.md D-018 line 184; two_pack_a.md section 0 lines 11 to 17
LFH = dict(name="LF-H", ah=4.5, wh=57.6, i_dis=7.0, i_std=2.25, i_max=3.45, v_cut=8.0, v_chg=14.6)
# Product 266 (wings): CAD_SYNC.md exchange 59 line 285; ~/dome/dome_cad/bom/bom.json lines 8 to 9; v2/state/PROGRESS.md line 115
W266 = dict(name="266", ah=6.6, wh=84.48, i_dis=16.0, i_std=None, i_max=6.6, v_cut=9.2, v_ovc=15.6,
            t_chg=(0.0, 45.0), t_dis=(-20.0, 60.0))
V_NOM = 12.8
# Pack internal resistance: NOT on file for either pack (two_pack_a.md line 18; batteries.json has none; thermal.md line 39 ASSUMES 50 mohm)
SCEN = [  # name, LF-H r, 266 r (ohm)
    ("Z: zero-ohm packs (bound)", 0.0, 0.0),
    ("E: 50 mohm each (thermal.md line 39 indication)", 0.050, 0.050),
    ("WS: wing stiffer (LF-H 100, 266 20 mohm) ASSUMED", 0.100, 0.020),
    ("AS: A stiffer (LF-H 30, 266 60 mohm) ASSUMED", 0.030, 0.060),
]
R_LFH_RANGE, R_266_RANGE = (0.030, 0.100), (0.020, 0.060)   # ASSUMED ranges, bracket the 50 mohm indication

# copper (two_pack_a.py lines 42 to 52; battery_side.py lines 41 to 45)
RHO_CU, ALPHA_CU = 1.7241e-8, 0.00393
T_AIR = 70.0


def r_per_m(awg):
    d = 0.127e-3 * 92 ** ((36 - awg) / 39)
    return RHO_CU / (math.pi * d * d / 4)


def loop_wire(awg, one_way, t, n_par=1):
    """+ and - conductors, each one_way long, n_par conductors per pole."""
    return 2 * one_way * r_per_m(awg) * (1 + ALPHA_CU * (t - 20.0)) / n_par


# A path, per pack: two_pack_a.md section 0 lines 34 to 40 (recomputed from the same elements)
R_CONTACT = 10e-3          # Molex PS-5556 p.10, 10 mohm initial maximum (two_pack_a.py line 62)
FUSE_R10 = (7.59e-3, 9.70e-3)  # fuses_lowprofile.md section 2 (two_pack_a.py line 55)
PAIR_A = (2.23e-3, 4.17e-3)    # battery_input_stage.md 4.5 (two_pack_a.py line 65)
LEAD_LEN = 0.152               # LF-H leads 18 AWG 152 mm (CAD_SYNC exchange 13, line 100); 266 leads 6 in 18 AWG (bom.json line 9)
A_EL = [("LF-H leads, 2 x 152 mm 18 AWG", loop_wire(18, LEAD_LEN, 20), loop_wire(18, LEAD_LEN, T_AIR), "20 C / 70 C copper [calc]"),
        ("Header contacts, + and -", 0.0, 2 * R_CONTACT, "0 / 10 mohm each (PS-5556 p.10)"),
        ("Fuse 0891010", FUSE_R10[0], FUSE_R10[1], "fuses_lowprofile.md section 2"),
        ("Stage FET pair", PAIR_A[0], PAIR_A[1], "battery_input_stage.md 4.5")]
# wing path: port_switch.md sections 2, 3a, 5a; CAD_SYNC exchange 56 line 273 (dock cable lengths)
PAIR_P = (2.40e-3, 4.54e-3)    # port_switch.md 5a line 252
RSH_P = 2e-3                   # port_switch.md line 62
SH_P = (RSH_P * 0.99, RSH_P * 1.01 * (1 + 275e-6 * 60))   # two_pack_a.py line 133
PIN_RMAX, PIN_RMIN = 25e-3, 10e-3   # PARTS.md line 44 (25 mohm max); 10 mohm minimum ASSUMED (port_switch.md line 101)
DOCK_LEN = (0.110, 0.160)      # CAD_SYNC exchange 56 line 273: dock R 110 to 120 mm, dock L 150 to 160 mm
N_CONT_W = (2, 6)              # Mini-Fit-class contacts in the wing path: J401 only (2) to J401 + carriers (6); count ASSUMED
W_EL = [("266 leads, 2 x 152 mm 18 AWG", loop_wire(18, LEAD_LEN, 20), loop_wire(18, LEAD_LEN, T_AIR), "bom.json line 9 (6 in, 18 AWG) [calc]"),
        ("Mini-Fit contacts, 2 to 6 (count ASSUMED)", 0.0, N_CONT_W[1] * R_CONTACT, "0 / 10 mohm each"),
        ("Dock pins, 2 per pole, 2 poles", 2 * PIN_RMIN / 2, 2 * PIN_RMAX / 2, "10 mohm ASSUMED / 25 mohm max per pin"),
        ("Dock cable 18 AWG", loop_wire(18, DOCK_LEN[0], 20, 2), loop_wire(18, DOCK_LEN[1], T_AIR, 1),
         "low: 110 mm, two wires per pole, 20 C; high: 160 mm, one wire per pole, 70 C"),
        ("Port shunt 2 mohm", SH_P[0], SH_P[1], "port_switch.md line 62, two_pack_a.py line 133"),
        ("Port FET pair", PAIR_P[0], PAIR_P[1], "port_switch.md 5a")]
RA = (sum(e[1] for e in A_EL), sum(e[2] for e in A_EL))
RW = (sum(e[1] for e in W_EL), sum(e[2] for e in W_EL))
RW_OLD = (28.7e-3, 108.7e-3)   # two_pack_a.md line 50 (LF-H wing, 0.3 m 16 AWG harness)

# port trip and dock ratings
TRIP_CHG, TRIP_DIS = (9.35, 10.72), (9.42, 10.65)   # port_switch.md lines 89, 90
RULE = 0.80                                          # project 80 % rule (port_switch.md line 99)
PIN_DER, PIN_30C = 7.2, 9.0                          # PARTS.md line 42
HCS18_2, HCS16_2 = 10.5, 12.5                        # connectors.md lines 171, 170 (HCS-PS p.9)
PIN_BEST = PIN_RMAX / (PIN_RMIN + PIN_RMAX)          # share of the better pin at the assumed spread (port_switch.md 3a)
I_FW_WING = 7.0                                      # firmware port continuous limit (port_switch.md line 18)

# loads
DISH_W, PI_W = 60.0, 26.9      # starlink_direct.md line 13 (60 W) and line 394 (Pi input 26.9 W)
LOADS = [("5.0 A: dish design current (starlink_direct.md line 18)", 5.0),
         ("7.7 A: from the brief; on file it lies between dish 60 W + Pi at 12.0 V (7.24 A) and 11.0 V (7.90 A), starlink_direct.md lines 390, 391", 7.7),
         ("8.27 A: dish 60 W + Pi 5 A at 10.5 V, highest continuous with the dish on the bus (starlink_direct.md line 392)", 8.27),
         ("10.9 A: old Starlink boost 66 W + Pi at 9.2 V, highest continuous figure on file (battery_side.md line 81; boost removed by D-022)", 10.89),
         ("18.2 A for 202 ms: both spares in limit on top of the 10.9 A (battery_side.md line 79)", 18.2)]

# charger: charger_bq25756.md lines 25 to 29 (voltage), 160 to 161 (current)
ICHG_DEF = {"22.6 k (recommended, two_pack_a.md 3.1)": (2.10, 2.21, 2.32), "16.5 k (as drawn)": (2.88, 3.03, 3.18)}
ICHG_HI = {"8 A state, R115 8.66 k": 8.39, "8 A state, R115 10 k (as drawn)": 8.44}
V_ABS = (14.109, 14.205, 14.316)
V_ABS_MAXREG = (14.385, 14.483, 14.596)
V_HOLD = (13.385, 13.476, 13.579)
TS_WIN = (0.2, 45.2)           # charger_bq25756.md lines 117, 120
NTC_ERR = {0: 2.8, 45: 2.8, 70: 8.2}   # wing_ntc.md line 121 (worst-case stack, C)

# idle currents with two A stages, uA typ / worst: two_pack_a.md lines 357 to 360
IDLE = {"C. INA228 duty-cycled, ports off": (331, 637), "D. INA228 duty-cycled, both ports on": (505, 879),
        "A. INA228 continuous, ports off": (541, 1089), "B. INA228 continuous, both ports on": (715, 1331)}
POLY_B, POLY_A = 2423, 2181    # two_pack_a.md lines 357, 358 (worst + polymers at their limit)
CAL_RES = 0.053                # port_switch.md line 360: calibrated residual of the 0.2 V check
WINDOW = 0.2                   # port_switch.md line 367
RAMP = (0.08e6, 0.89e6)        # A/s: slowest / fastest current ramp at turn-on (port_switch.md lines 268, 273)
SOA_DER = [(10e-6, 215.0), (100e-6, 61.0), (1e-3, 5.8)]   # derated Diagram 3 line at 14.6 V (port_switch.md line 276)


# ================================================================ MODEL
def path(kind, corner):
    if kind == "A":
        return RA[corner]
    return RW[corner]


def rpack(kind, sc):
    return sc[1] if kind == "A" else sc[2]


def shares(cfg, target, sc, worst=True):
    """Current share of member `target` in config cfg (list of 'A'/'W'). worst: target path low, others high."""
    g = []
    for k, kind in enumerate(cfg):
        corner = 0 if (k == target or not worst) else 1
        if not worst:
            rp = (RA[0] + RA[1]) / 2 if kind == "A" else (RW[0] + RW[1]) / 2
        else:
            rp = path(kind, corner)
        g.append(1 / (rp + rpack(kind, sc)))
    return g[target] / sum(g)


def cap_share(cfg, target):
    caps = [LFH["ah"] if k == "A" else W266["ah"] for k in cfg]
    return caps[target] / sum(caps)


CFGS = [("A1 + A2 (no wing)", ["A", "A"]),
        ("A1 + A2 + one wing", ["A", "A", "W"]),
        ("A1 + A2 + two wings", ["A", "A", "W", "W"]),
        ("A1 + two wings (A2 absent or cut off)", ["A", "W", "W"]),
        ("A1 + one wing (A2 absent or cut off)", ["A", "W"])]


def worst_A(cfg, sc):
    return max(shares(cfg, k, sc) for k, x in enumerate(cfg) if x == "A")


def worst_W(cfg, sc):
    ws = [shares(cfg, k, sc) for k, x in enumerate(cfg) if x == "W"]
    return max(ws) if ws else 0.0


def flag_A(i):
    return f"{i:.2f} **OVER 7 A**" if i > LFH["i_dis"] else f"{i:.2f}"


def flag_W(i):
    tags = []
    if i >= TRIP_DIS[0]:
        tags.append("**trip band**")
    elif i > RULE * HCS18_2:
        tags.append("**> header 80 %**")
    if i * PIN_BEST > RULE * PIN_DER:
        tags.append("pin > 80 %")
    return f"{i:.2f}" + (" " + ", ".join(tags) if tags else "")


# ================================================================ REPORT
P("# Mixed bank: two LF-H packs in A, two product 266 packs in the wings (calculation and proposal only)\n")
P("Generated by `state/calcs/mixed_bank.py`. Do not edit by hand. New file, 30 Nov 2026. **The change is relayed from the "
  "enclosure session (`state/CAD_SYNC.md` exchange 59, line 285); Adi has not said it to this session.** Nothing in "
  "`state/intent/`, `SPEC.md`, `requirements.json` or the netlist is changed. [calc] = arithmetic here. ASSUMED = not on "
  "file, carried with a range. NOT ON FILE = searched in this repo and in `~/dome`, not found. Nothing is measured.\n")

P("## 0. Inputs\n")
table(["Input", "Value", "Source"], [
    ["Wing pack (product 266)", "12.8 V, 6.6 Ah, 84.48 Wh, 4S2P 26650 LiFePO4; PCM 16 A; maximum charge 6.6 A; charge 0 to 45 C; discharge -20 to 60 C; cut-off 9.2 V; overcharge 15.6 V; 18 AWG 6 in leads (14 AWG option); no NTC stated",
     "`CAD_SYNC.md` line 285 (vendor page read by the enclosure session; no datasheet file)"],
    ["Product 266, earlier record", "brick 140 x 56 x 65 mm, 816 g, PCM inside (no separate BMS), UN38.3 passed; lead option LFP-4S2P-14A = 6 in 18 AWG; 16 A PCM; charge path = same pair as discharge; polyswitch: none stated",
     "`~/dome/dome_cad/CLAUDE.md` line 133; `dome_cad/bom/bom.json` lines 8, 9; `dome_cad/tests/battery_fit/batteries.json` lines 17 to 49; `dome_cad/v2/state/PROGRESS.md` line 115 (charge max 6.6 A, page read 29 Nov)"],
    ["Product 266, what the earlier records do NOT have", "internal resistance, cell type and capacity per cell, PCM thresholds and delays, PCM release behaviour, standard charge rate, charge voltage, discharge curve, self-discharge",
     "searched `~/dome/dome_cad/*.md`, `bom/`, `tests/battery_fit/`, `v2/`; `batteries.json` line 31 has max_charge null. Only charge voltage used on file: rev13 charged it with a 14.6 V LiFePO4 charger (`bom.json` line 25; `batteries.json` line 32)"],
    ["LF-H pack (battery A, two packs)", "4.5 Ah, 57.6 Wh, 7 A protection + 7 A polyswitch, charge 2.25 A standard / 3.45 A maximum, cut-off \"set at >= 8 V\", 14.6 V charge, 4S3P 18650 1500 mAh",
     "`DECISIONS.md` D-018 line 184; `two_pack_a.md` lines 11 to 17; cells `~/dome/dome_cad/v2/refs/connectors/PARTS.md` line 304"],
    ["Pack internal resistance, both types", f"NOT ON FILE. Bound 0 ohm; indication 50 mohm; ASSUMED ranges LF-H {m(R_LFH_RANGE[0])} to {m(R_LFH_RANGE[1])}, 266 {m(R_266_RANGE[0])} to {m(R_266_RANGE[1])} mohm (which type is stiffer is unknown, so both orders are run)",
     "`two_pack_a.md` line 18; `thermal.md` line 39"],
    ["Dock connector, per pin", f"{PIN_30C} A at 30 C rise; {PIN_DER} A de-rated single pin in free air; 25 mohm maximum; -55 to +80 C; solder cup 16 AWG maximum",
     "`~/dome/dome_cad/v2/refs/connectors/PARTS.md` lines 42, 44, 53, 23"],
    ["Dock pin minimum resistance", "10 mohm ASSUMED", "`port_switch.md` line 101"],
    ["Board dock header J401 / J431", f"Mini-Fit Jr 2 circuit, HCS terminals: {HCS18_2} A at 18 AWG, {HCS16_2} A at 16 AWG; HCS takes 16 to 24 AWG only",
     "`state/datasheets/connectors.md` lines 170, 171, 189 (HCS-PS p.9, p.6, p.8)"],
    ["Dock cable", "dock R 110 to 120 mm, dock L 150 to 160 mm; \"four 18 AWG and the NTC pair each\"", "`CAD_SYNC.md` exchange 56, line 273"],
    ["Port trip", f"charge {TRIP_CHG[0]} to {TRIP_CHG[1]} A; discharge {TRIP_DIS[0]} to {TRIP_DIS[1]} A", "`port_switch.md` lines 89, 90"],
    ["Port voltage check", f"arm within {WINDOW} V of the bus; calibrated residual +/-{CAL_RES * 1e3:.0f} mV", "`port_switch.md` lines 360, 367"],
    ["Loads", "see section 1", "`starlink_direct.md` 7.4; `battery_side.md` 1.2"],
    ["Charger", "absorb 14.205 V (14.109 to 14.316); highest register 14.483 (to 14.596); hold 13.476 (13.385 to 13.579); ICHG default and 8 A state", "`charger_bq25756.md` lines 25 to 29, 160, 161"],
])

P("Path resistance, pack terminals to the bank node. Board copper is not in it (no layout).\n")
table(["Battery A path, per pack", "Low (mohm)", "High (mohm)", "Basis"],
      [[e[0], m(e[1]), m(e[2]), e[3]] for e in A_EL] + [["**Total**", f"**{m(RA[0])}**", f"**{m(RA[1])}**", "same as `two_pack_a.md` line 40"]])
table(["Wing path, per pack (new)", "Low (mohm)", "High (mohm)", "Basis"],
      [[e[0], m(e[1]), m(e[2]), e[3]] for e in W_EL] + [["**Total**", f"**{m(RW[0])}**", f"**{m(RW[1])}**", f"was {m(RW_OLD[0])} to {m(RW_OLD[1])} with the 0.3 m 16 AWG harness (`two_pack_a.md` line 50)"]])
P(f"- The wing path is now {m(RW[0])} to {m(RW[1])} mohm; the A path {m(RA[0])} to {m(RA[1])} mohm. The shorter dock cable makes the wing path a little shorter than before at its low end.")
P("- The dock cable is stated two ways on file: \"four 18 AWG\" (two per pole, exchange 56) and a 2-circuit header on 18 AWG (the brief). Both are in the range: low end two wires per pole, high end one. A 2-circuit Mini-Fit takes one wire per circuit; four wires need a 4-circuit header or a splice (open question 1).\n")

# ---------------------------------------------------------------- 1. sharing
P("## 1. Current sharing in discharge\n")
P("Model: all packs at the same open-circuit voltage; current divides by 1 / (path + pack resistance) [calc]. Worst case for one pack: its own path at the low corner, every other path at the high corner. A second model is shown for scale: split by capacity (equal C-rate), the way the packs tend to settle over a long discharge (`charger_bq25756.md` line 169 uses it). The real split moves between the two as the packs' charge states drift apart; without discharge curves (NOT ON FILE) it cannot be bounded further.\n")

rows = []
for cname, cfg in CFGS:
    for sc in SCEN:
        a = worst_A(cfg, sc)
        w = worst_W(cfg, sc)
        rows.append([cname, sc[0], f"{a * 100:.0f} %", f"{w * 100:.0f} %" if w else "-",
                     f"{LFH['i_dis'] / a:.1f} A", f"{TRIP_DIS[0] / w:.1f} A" if w else "-",
                     f"{RULE * HCS18_2 / w:.1f} A" if w else "-"])
    ca = max(cap_share(cfg, k) for k, x in enumerate(cfg) if x == "A")
    cw = max([cap_share(cfg, k) for k, x in enumerate(cfg) if x == "W"] or [0])
    rows.append([cname, "by capacity (equal C-rate)", f"{ca * 100:.0f} %", f"{cw * 100:.0f} %" if cw else "-",
                 f"{LFH['i_dis'] / ca:.1f} A", f"{TRIP_DIS[0] / cw:.1f} A" if cw else "-", f"{RULE * HCS18_2 / cw:.1f} A" if cw else "-"])
table(["Packs on the bus", "Pack resistance", "Worst LF-H share", "Worst wing share", "Bank current at which an LF-H reaches 7 A",
       f"Bank current at which a wing reaches the trip minimum {TRIP_DIS[0]} A", f"Bank current at which a wing reaches the header's 80 % ({RULE * HCS18_2:.1f} A, 18 AWG)"], rows)

P("### 1.1 Worst current per pack at each load (amps)\n")
for lname, il in LOADS:
    P(f"**{lname}**\n")
    rows = []
    for cname, cfg in CFGS:
        cells_a, cells_w = [], []
        for sc in SCEN:
            cells_a.append(flag_A(il * worst_A(cfg, sc)))
            w = worst_W(cfg, sc)
            cells_w.append(flag_W(il * w) if w else "-")
        ca = max(cap_share(cfg, k) for k, x in enumerate(cfg) if x == "A")
        cw = max([cap_share(cfg, k) for k, x in enumerate(cfg) if x == "W"] or [0])
        rows.append([cname, "LF-H"] + cells_a + [flag_A(il * ca)])
        if cw:
            rows.append([cname, "wing"] + cells_w + [flag_W(il * cw)])
    table(["Packs", "Pack"] + [s[0].split(":")[0] for s in SCEN] + ["by capacity"], rows)

P(f"Columns: Z zero-ohm packs, E 50 mohm each, WS LF-H 100 / 266 20 mohm, AS LF-H 30 / 266 60 mohm. Flags: LF-H over its 7 A; wing in the port trip band (from {TRIP_DIS[0]} A); wing over the 2-circuit 18 AWG header's 80 % ({RULE * HCS18_2:.1f} A); one dock pin over 80 % of its de-rated {PIN_DER} A at the assumed spread (better pin carries {PIN_BEST * 100:.0f} % of the pole).\n")

# headline numbers
def worst_over(il, kind):
    best = (0, None, None)
    for cname, cfg in CFGS:
        for sc in SCEN:
            v = il * (worst_A(cfg, sc) if kind == "A" else worst_W(cfg, sc))
            if v > best[0]:
                best = (v, cname, sc[0])
    return best


hl = {il: (worst_over(il, "A"), worst_over(il, "W")) for _, il in LOADS}
both_A = [c for c in CFGS if c[1].count("A") == 2]
P("**What this says**\n")
for _, il in LOADS[:4]:
    a2 = max(il * worst_A(cfg, sc) for _, cfg in both_A for sc in SCEN)
    P(f"- At {il:g} A: worst LF-H {hl[il][0][0]:.2f} A ({hl[il][0][1]}, {hl[il][0][2].split(':')[0]}); with both A packs present {a2:.2f} A. Worst wing {hl[il][1][0]:.2f} A ({hl[il][1][1]}, {hl[il][1][2].split(':')[0]}).")
DIRECT = LOADS[2][1]      # 8.27 A, highest continuous load with the dish on the bus
a_dir_both = max(DIRECT * worst_A(cfg, sc) for _, cfg in both_A for sc in SCEN)
a_dir_one = max(DIRECT * worst_A(cfg, sc) for _, cfg in CFGS[3:] for sc in SCEN)
a_old_w = max(LOADS[3][1] * worst_A(cfg, sc) for _, cfg in CFGS[1:3] for sc in SCEN)
a_old_2w = max(LOADS[3][1] * worst_A(CFGS[2][1], sc) for sc in SCEN)
P(f"- **Loads as they now are (dish on the bus, up to {DIRECT} A): with both A packs present no LF-H passes 7 A in any case** (worst {a_dir_both:.2f} A, {a_dir_both / LFH['i_dis'] * 100:.0f} %). With A2 absent the worst LF-H is {a_dir_one:.2f} A: over only with one wing and zero-ohm packs.")
P(f"- At the old 10.9 A figure (boost, removed by D-022): A1 + A2 + one wing reaches {a_old_w:.2f} A on the zero-ohm bound (over); A1 + A2 + two wings {a_old_2w:.2f} A (inside). A1 + A2 alone is the `two_pack_a.md` case (7.83 A, over).")
w_dir = max(DIRECT * worst_W(cfg, sc) for _, cfg in CFGS for sc in SCEN)
wmax = max(il * worst_W(cfg, sc) for _, il in LOADS[:4] for _, cfg in CFGS for sc in SCEN)
P(f"- **No wing reaches the port trip or the header's 80 % at any continuous load on file.** With the dish on the bus the worst wing is {w_dir:.2f} A ({w_dir / TRIP_DIS[0] * 100:.0f} % of the trip minimum, under the 7 A firmware limit). At the old 10.9 A it is {wmax:.2f} A ({wmax / TRIP_DIS[0] * 100:.0f} % of the trip minimum, {wmax / (RULE * HCS18_2) * 100:.0f} % of the 18 AWG header's 80 % line, over the 7 A firmware limit and one dock pin over 80 %): only with A2 absent, one wing and the wing the stiffer pack.")
w18 = max(LOADS[4][1] * worst_W(cfg, sc) for _, cfg in CFGS for sc in SCEN)
a18 = max(LOADS[4][1] * worst_A(cfg, sc) for _, cfg in CFGS for sc in SCEN)
P(f"- **The 18.2 A, 202 ms overload is different.** A wing can take up to {w18:.2f} A of it: in the trip band, so that port can trip and latch off, which leaves the rest on the other packs. An LF-H can take up to {a18:.2f} A. Before, a 7 A LF-H wing's own protection acted first; with a 16 A PCM the port trip is the first thing to act. The trip is the intended behaviour for a fault; for this event it is a nuisance trip. Whether the spare outputs stay in scope is open (D-020 item 2).")

# bottom of discharge: wings drop out at 9.2 V
i92 = (DISH_W + PI_W) / W266["v_cut"]
P(f"- **Bottom of discharge with no firmware:** the wings' 9.2 V cut-off comes before the LF-H's 8.0 V. Below it the A packs carry the whole load. Dish 60 W + Pi at 9.2 V is {i92:.2f} A [calc]: equal split {i92 / 2:.2f} A per LF-H; worst split (zero-ohm, A1 + A2) {i92 * worst_A(['A', 'A'], SCEN[0]):.2f} A; one LF-H alone {i92:.2f} A, **over 7 A**. The dish's undervoltage ladder may or may not have opened by then (opens 8.77 / 9.23 / 9.82 V falling with today's R1208, whose value is open: `starlink_direct.md` line 54). With firmware the loads are cut at 11.0 V (`SPEC.md` line 137), above both cut-offs, so this needs a hung MCU or a forced-on jumper.\n")

# ---------------------------------------------------------------- 1.2 charging
P("### 1.2 Charging: current per pack\n")
P("Loads off (the worst case: all of the charger's output goes into the packs). With no firmware the ports are open (`port_switch.md` line 160), so only the A packs charge. Same sharing model; capacity split shown for scale.\n")
rows = []
for lab, ic in list(ICHG_DEF.items()) + list(ICHG_HI.items()):
    top = ic[2] if isinstance(ic, tuple) else ic
    for cname, cfg in CFGS:
        if isinstance(ic, tuple) and "W" in cfg:
            continue            # default state: ports open, wings not charged
        if not isinstance(ic, tuple) and "W" not in cfg and cfg.count("A") == 2:
            pass
        aw = max(top * worst_A(cfg, sc) for sc in SCEN)
        ww = max([top * worst_W(cfg, sc) for sc in SCEN] or [0])
        ca = top * max(cap_share(cfg, k) for k, x in enumerate(cfg) if x == "A")
        cw = top * max([cap_share(cfg, k) for k, x in enumerate(cfg) if x == "W"] or [0])
        a_tag = "**OVER 3.45**" if aw > LFH["i_max"] else ("over 80 %" if aw > RULE * LFH["i_max"] else "inside")
        w_tag = "-" if not ww else ("**OVER 6.6**" if ww > W266["i_max"] else ("over 80 %" if ww > RULE * W266["i_max"] else "inside"))
        rows.append([lab, f"{top:.2f}", cname, f"{aw:.2f} ({aw / LFH['i_max'] * 100:.0f} % of 3.45) {a_tag}",
                     f"{ww:.2f} ({ww / W266['i_max'] * 100:.0f} % of 6.6) {w_tag}" if ww else "-", f"{ca:.2f} / {cw:.2f}" if cw else f"{ca:.2f} / -"])
    if isinstance(ic, tuple):
        rows.append([lab, f"{top:.2f}", "A1 alone (A2 absent)", f"{top:.2f} ({top / LFH['i_max'] * 100:.0f} % of 3.45)", "-", "-"])
table(["Charger setting", "Top of tolerance (A)", "Packs", "Worst LF-H, any of the four resistance cases", "Worst wing, any case", "By capacity: LF-H / wing"], rows)
P(f"- **No-firmware default (22.6 k): no pack is over its maximum**; one LF-H alone takes {ICHG_DEF['22.6 k (recommended, two_pack_a.md 3.1)'][2]:.2f} A = {ICHG_DEF['22.6 k (recommended, two_pack_a.md 3.1)'][2] / LFH['i_max'] * 100:.0f} % of 3.45 A. Unchanged by the wing change: wings are never charged with no firmware.")
w8 = max(ICHG_HI["8 A state, R115 10 k (as drawn)"] * worst_W(cfg, sc) for _, cfg in CFGS for sc in SCEN)
P(f"- **The 8 A state puts an LF-H over 3.45 A in every configuration on the resistance split**, as it did with LF-H wings (`two_pack_a.md` 3.2). A 266 wing takes at most {w8:.2f} A of it ({w8 / W266['i_max'] * 100:.0f} % of 6.6 A, over 80 % only with A2 absent and one wing). **So the A packs, not the wings, set the firmware ceiling.**\n")

# ---------------------------------------------------------------- 2. cut-offs, mismatch, window
P("## 2. Different cut-offs and capacities in parallel\n")
P("### 2.1 Top and bottom of charge\n")
table(["Point", "LF-H (A)", "266 (wing)", "What happens in the mixed bank"], [
    ["Charge voltage", f"{LFH['v_chg']} V (D-018 via `two_pack_a.md` line 11)", f"not stated; overcharge cut {W266['v_ovc']} V; charged at 14.6 V in rev13 (`bom.json` line 25)",
     f"Absorb {V_ABS[1]} V (worst {V_ABS[2]} V) and the highest register {V_ABS_MAXREG[2]} V are under 14.6 V and {W266['v_ovc'] - V_ABS_MAXREG[2]:.2f} V under the 266's overcharge cut. The LF-H's 14.6 V binds."],
    ["Float / hold", "not stated", "not stated", f"Hold {V_HOLD[1]} V ({V_HOLD[0]} to {V_HOLD[2]}). No float figure on file for either pack."],
    ["Full", "smaller pack; takes the larger share on the resistance split", "larger pack", "All packs sit at one bus voltage, so all end the CV phase together. The LF-H fill first in time; nothing is overcharged because the voltage, not the time, is the limit. Termination is on the bank total (10 % of the pin ceiling, `charger_bq25756.md` line 38)."],
    ["Cut-off", f"{LFH['v_cut']} V", f"{W266['v_cut']} V", "Firmware cuts loads at 11.0 V (`SPEC.md` line 137), above both: in normal running neither cut-off is reached. With no firmware the wings drop out first at 9.2 V and the A packs carry everything down to 8 V (section 1, last item)."],
    ["Usable energy between 11.0 V and the cut-off", "NOT ON FILE", "NOT ON FILE", "no discharge curve for either pack (`starlink_direct.md` line 20)"],
])
P("- **A wing that has cut off stays on a latched-ON port.** The port opens only on a trip, a firmware command or a 3.3 V brown-out (`port_switch.md` lines 164 to 167). When the bus later rises (sun, or a charger), the wing's PCM may release (behaviour NOT ON FILE) with its cells near 9.2 V and the bus at up to 14.3 V, through a closed port with no voltage-match check. The current is then set by resistance alone (section 2.2 table): it trips the port above 9.35 A, and **between 6.6 A and 9.35 A it over-charges the wing without tripping**. Firmware rule proposed: open a wing's port when its current falls to zero or its port voltage falls below 9.4 V while the port is on, and re-arm only through the normal match check.")
P("- The A packs have the same issue through their own stages (`two_pack_a.md` 1.2, `battery_input_stage.md` section 5 case 4); not changed here.\n")

P("### 2.2 Circulating current when a wing is joined to the bank\n")
P("Loop = wing path + wing pack + the rest of the bank in parallel. Loads off (all of the circulating current goes into packs). The 'current into one LF-H' column takes the loop at its lowest resistance and the receiving LF-H at its worst share of the rest [calc, a bound].\n")


def rest_par(cfg_rest, sc, corner):
    g = sum(1 / (path(k, corner) + rpack(k, sc)) for k in cfg_rest)
    return 1 / g


def worst_A_in_rest(cfg_rest, sc):
    best = 0
    for t, k in enumerate(cfg_rest):
        if k == "A":
            best = max(best, shares(cfg_rest, t, sc))
    return best


REST = [("rest = A1 + A2 + other wing", ["A", "A", "W"]), ("rest = A1 + A2", ["A", "A"]), ("rest = A1 only", ["A"])]
rows = []
dv_lim = {}
for rname, rest in REST:
    for sc in SCEN:
        rl = RW[0] + sc[2] + rest_par(rest, sc, 0)
        fa = worst_A_in_rest(rest, sc)
        lims = {"LF-H charge 3.45 A (wing higher)": LFH["i_max"] / fa * rl,
                "LF-H 7 A (bank higher, feeding the wing)": LFH["i_dis"] / fa * rl,
                "wing charge 6.6 A (bank higher)": W266["i_max"] * rl,
                f"80 % of the trip minimum ({RULE * TRIP_CHG[0]:.2f} A)": RULE * TRIP_CHG[0] * rl,
                "one dock pin 80 %, assumed spread": RULE * PIN_DER / PIN_BEST * rl}
        dv_lim[(rname, sc[0])] = lims
        i_edge = (WINDOW + CAL_RES) / rl
        rows.append([rname, sc[0].split(":")[0], m(rl), f"{i_edge:.2f}", f"{i_edge * fa:.2f}",
                     f"{min(lims.values()):.3f} V ({min(lims, key=lims.get)})"])
table(["Bank the wing joins", "Packs", "Lowest loop (mohm)", f"Port current at the window edge, {WINDOW} V + {CAL_RES * 1e3:.0f} mV (A)",
       "Into one LF-H (A)", "Largest difference allowed, and the limit that sets it"], rows)

full = W266["i_max"]
P("| Difference | Port current, lowest loop, zero-ohm packs, rest = A1 + A2 (A) | Same, 50 mohm packs (A) | Result |")
P("|---|---|---|---|")
for dv in (0.1, 0.2, 0.253, 0.5, 1.0, 2.0, 14.3 - W266["v_cut"], 14.6 - LFH["v_cut"]):
    i0 = dv / (RW[0] + rest_par(["A", "A"], SCEN[0], 0))
    i1 = dv / (RW[0] + 0.05 + rest_par(["A", "A"], SCEN[1], 0))
    res = "trips during the gate ramp (port_switch.md section 6)" if i0 >= TRIP_CHG[0] else "no trip"
    P(f"| {dv:.3f} V | {i0:.1f} | {i1:.1f} | {res} |")
P("")
z_all = min(min(v.values()) for k, v in dv_lim.items() if k[1].startswith("Z"))
e_all = min(min(v.values()) for k, v in dv_lim.items() if k[1].startswith("E"))
P(f"- **Is the 0.2 V window still right? Not on the zero-ohm bound, and it was not with LF-H wings either.** The receiving LF-H sets the limit: on the bound the largest safe difference is {z_all * 1e3:.0f} mV; with 50 mohm packs {e_all * 1e3:.0f} mV. After the {CAL_RES * 1e3:.0f} mV calibration residual, a window of {max(z_all - CAL_RES, 0) * 1e3:.0f} mV (bound) to {(e_all - CAL_RES) * 1e3:.0f} mV (indication) keeps every pack inside its limit.")
P("- **What the 16 A PCM changes:** with an LF-H wing, a circulating current over 7 A out of the wing was also stopped by that wing's own protection. With the 266 nothing below 16 A is stopped by the pack: the port trip (9.35 A minimum) and the resistance are all there is. The trip protects the port, not the receiving LF-H (3.45 A charge limit).")
a1z = min(dv_lim[("rest = A1 only", SCEN[0][0])].values())
P(f"- A 0.1 V window reaches {(0.1 + CAL_RES) * 1e3:.0f} mV with the calibration residual: inside every case above except A1 alone on the zero-ohm bound ({a1z * 1e3:.0f} mV). The present 0.2 V ({(WINDOW + CAL_RES) * 1e3:.0f} mV) is outside all three zero-ohm rows.")
P("- **Proposal:** window 0.1 V (calibrated), plus a check after arming: read the port current at the 20 ms read-back (`port_switch.md` line 171 step 7); if it is above what the receiving packs may take (wing over 6.6 A charge; bank-minus-wings over 3.45 A into A), open the port and wait. That bounds any over-rate to tens of milliseconds. A tighter window alone is below what the uncalibrated reading can prove (`port_switch.md` line 359).")
P("- Pack voltage against state of charge is NOT ON FILE for either pack, so how much charge a 0.1 V difference stands for, and how long the equalising current lasts, cannot be given. LiFePO4 is flat in the middle, so a small voltage difference can mean a large charge difference: bench item.\n")

P("### 2.3 Inrush at the window edge against the FET SOA and the trip\n")
rows = []
for dv in (0.1 + CAL_RES, WINDOW + CAL_RES):
    rl = RW[0] + rest_par(["A", "A"], SCEN[0], 0)
    i_f = dv / rl
    for ramp in RAMP:
        t = i_f / ramp
        e = dv ** 2 * t / (6 * rl)
        p_pk = dv ** 2 / (4 * rl)
        # derated SOA line at t (log-log between the points)
        lo = max([p for p in SOA_DER if p[0] <= t] or [SOA_DER[0]], key=lambda p: p[0])
        hi = min([p for p in SOA_DER if p[0] >= t] or [SOA_DER[-1]], key=lambda p: p[0])
        if lo == hi:
            i_soa = lo[1]
        else:
            k = math.log(hi[1] / lo[1]) / math.log(hi[0] / lo[0])
            i_soa = lo[1] * (t / lo[0]) ** k
        rows.append([f"{dv:.3f} V", f"{ramp / 1e6:.2f} A/us", f"{i_f:.2f}", f"{t * 1e6:.0f} us", f"{p_pk:.2f} W", f"{e * 1e3:.3f} mJ",
                     f"{i_soa:.0f} A ({i_f / i_soa * 100:.0f} %)", f"{i_f / TRIP_CHG[0] * 100:.0f} % of {TRIP_CHG[0]} A"])
table(["Difference", "Current ramp (port_switch.md section 6)", "Final current, lowest loop, zero-ohm packs (A)", "Time in linear mode", "Peak FET power (dV^2 / 4R)",
       "Energy (dV^2 t / 6R)", "Derated SOA line at that time, 14.6 V (port_switch.md line 276)", "Against the trip"], rows)
P("- The FET sees at most the difference across it (well under 1 V), so the 14.6 V line is a safe reference: on file the line falls as VDS rises (16.2 A at 14.6 V against 3.84 A at 30 V for 1 ms, `port_switch.md` lines 276, 326). Lines below 14.6 V are NOT ON FILE.")
P(f"- **Inside the SOA by a wide margin, and below the trip, at both windows.** At the 0.2 V window on the zero-ohm bound the final current is {(WINDOW + CAL_RES) / (RW[0] + rest_par(['A', 'A'], SCEN[0], 0)):.1f} A, {(WINDOW + CAL_RES) / (RW[0] + rest_par(['A', 'A'], SCEN[0], 0)) / TRIP_CHG[0] * 100:.0f} % of the trip minimum: close. At 0.1 V it is about half that.")
P("- Outside the window (firmware fault, or a wing that recovers on a closed port) the current passes the trip during the gate ramp or at once; the turn-on-into-a-short analysis of `port_switch.md` section 6 (at 14.6 V across the FET) is the bound and passes there.\n")

# ---------------------------------------------------------------- 3. dock path
P("## 3. Dock path: trip, sense, FETs, header, leads, pins\n")
w_cont = max(il * worst_W(cfg, sc) for _, il in LOADS[:4] for _, cfg in CFGS for sc in SCEN)
cases = [("worst wing, dish on the bus (8.27 A load)", w_dir), ("worst wing, old 10.9 A load (A2 absent, one wing, WS)", w_cont),
         ("firmware continuous limit (as for the LF-H)", I_FW_WING),
         ("266 maximum charge", W266["i_max"]), ("trip minimum, discharge", TRIP_DIS[0]), ("trip maximum, charge", TRIP_CHG[1])]
rows = []
for lab, i in cases:
    p_sh = i ** 2 * SH_P[1]
    p_fet = i ** 2 * PAIR_P[1] / 2
    tj = 85 + p_fet * 50
    pin = i * PIN_BEST
    rows.append([lab, f"{i:.2f}", f"{p_sh * 1e3:.0f} mW ({p_sh * 100:.0f} % of 1 W)", f"{p_fet * 1e3:.0f} mW, Tj {tj:.0f} C",
                 f"{i / HCS18_2 * 100:.0f} %", f"{i / HCS16_2 * 100:.0f} %", f"{pin:.2f} A ({pin / PIN_DER * 100:.0f} %)", f"{i:.2f} A ({i / PIN_DER * 100:.0f} %)"])
table(["Case", "Port current (A)", "Shunt 2 mohm, hot (rating 1 W at 70 C)", "Per FET, 125 C resistance; Tj from an 85 C board at 50 K/W (port_switch.md 5a)",
       "Header, 18 AWG HCS (10.5 A)", "Header, 16 AWG HCS (12.5 A)", "Better dock pin, assumed spread (of 7.2 A)", "One pin open (of 7.2 A)"], rows)
P(f"- **Keep the trip at about 10 A.** (1) With the dish on the bus the worst wing is {w_dir:.2f} A, {w_dir / TRIP_DIS[0] * 100:.0f} % of the trip minimum; even the old 10.9 A case stays under it (section 1). (2) It is below the 266's 16 A PCM, so the board, not the pack, ends a wing fault, as before. (3) Every fault table in `two_pack_a.md` 1.4 and 5.1 and `battery_side.md` 1.1 takes the wing at the trip maximum (10.7 A), not at the pack's limit, so all of them stay valid. Raising it would undo that and pass the dock pins and the header. (4) Lowering it is not needed and would close in on the 6.6 A charge limit.")
P(f"- **Shunt and FETs: no change.** At the trip maximum the shunt is at {TRIP_CHG[1] ** 2 * SH_P[1] * 100:.0f} % of 1 W and each FET at {TRIP_CHG[1] ** 2 * PAIR_P[1] / 2 * 1e3:.0f} mW (port_switch.md 5a: 261 mW, 98 C). The INA186 discharge linear range (-12.4 A, `port_switch.md` line 67) still covers the trip.")
P(f"- **Header J401 / J431 (39-30-1020): no part change, but the dock cable should be 16 AWG.** With 18 AWG the header's 80 % line is {RULE * HCS18_2:.1f} A and the trip minimum {TRIP_DIS[0]} A: a slow overload between them is stopped by firmware only, and with a 16 A PCM nothing else. With 16 AWG HCS terminals (45750-3111, `connectors.md` line 156) the 80 % line is {RULE * HCS16_2:.1f} A, above the trip minimum, which closes the gap; the trip maximum is {TRIP_CHG[1] / HCS16_2 * 100:.0f} % of the rating for microseconds, as `port_switch.md` line 117 already accepts. 16 AWG is also the largest the Maxnetic solder cup takes (PARTS.md line 23). 14 AWG fits neither the cup nor HCS (16 to 24 AWG).")
P(f"- **Dock pins: no more pins needed if firmware keeps a wing at 7 A or less**, the figure `port_switch.md` 3a already assessed: better pin {I_FW_WING * PIN_BEST:.2f} A ({I_FW_WING * PIN_BEST / PIN_DER * 100:.0f} % of 7.2 A) on the assumed spread; one pin open {I_FW_WING / PIN_DER * 100:.0f} % (over the 80 % rule; the exception for Adi in D-018 item 7 stands unchanged). Charging a wing at its 6.6 A maximum is inside the same envelope. A third pin per pole would need an 8-way connector (the six-way is 2 + 2 + 2 NTC). So the answer to the enclosure side's question: **limit the wing in the port (trip 10 A, firmware 7 A); no more pins, no bigger header.**")
P("- **266 pack leads (18 AWG, 6 in):** ampacity NOT ON FILE (as for the LF-H, `two_pack_a.md` line 134). At 7 A they carry what the LF-H leads carried. The 14 AWG option has no place to land (cup and HCS both stop at 16 AWG) unless it is spliced down: not proposed.\n")

# ---------------------------------------------------------------- 4. charge settings
P("## 4. Charge settings for 2 x 4.5 Ah + 2 x 6.6 Ah\n")
P("Firmware can measure each wing's current (port shunts) and the bank total (INA228), so the A pair's total = bank minus wings; it cannot see the split between A1 and A2 (`two_pack_a.md` lines 202, 247). The rule therefore holds the A pair to ONE LF-H's limit and each wing to its own.\n")
rows = []
for cname, cfg in CFGS:
    nA, nW = cfg.count("A"), cfg.count("W")
    rule_ceiling = min(LFH["i_max"] + nW * W266["i_max"], ICHG_HI["8 A state, R115 8.66 k"])
    std_ceiling = min(LFH["i_std"] + nW * RULE * W266["i_max"], ICHG_HI["8 A state, R115 8.66 k"])
    # calc ceiling on the resistance split (worst corner over the four cases)
    calc = []
    for sc in SCEN:
        # A pair's share: both A paths at the low corner, wings at the high corner (worst for the pair)
        gA = sum(1 / (RA[0] + sc[1]) for x in cfg if x == "A")
        gW = sum(1 / (RW[1] + sc[2]) for x in cfg if x == "W")
        aA = gA / (gA + gW) if nA == 2 else worst_A(cfg, sc)
        lim = LFH["i_max"] / aA
        if nW:
            lim = min(lim, W266["i_max"] / worst_W(cfg, sc))
        calc.append(lim)
    rows.append([cname, f"{rule_ceiling:.2f}", f"{std_ceiling:.2f}", f"{min(calc):.2f} to {max(calc):.2f}",
                 "allowed only while measured A total <= 3.45 A" if nW else ("not allowed (over 3.45 A)" if True else "")])
table(["Packs present", "Ceiling by the rule (A pair <= 3.45 A, each wing <= 6.6 A, capped at the 8 A state 8.39 A)",
       "Same at the standard rate (A pair 2.25 A; wing 80 % of 6.6 A, standard rate NOT ON FILE)",
       "Bank current at which the A pair or a wing first reaches its maximum, resistance split, four cases", "8 A state"], rows)
P(f"- **No-firmware default: 22.6 k (2.10 / 2.21 / 2.32 A), R115 8.66 k: unchanged from `two_pack_a.md` 3.1.** The smallest bank that can be charged with no firmware is one LF-H (ports open, A2 possibly absent); 2.32 A is {2.32 / LFH['i_max'] * 100:.0f} % of its maximum. The 266 does not enter: it is never charged with no firmware.")
ceil_rows = [r for r in rows if r[0].startswith("A1 + A2 +")]
lo_c = min(float(r[3].split(" to ")[0]) for r in ceil_rows)
hi_c = max(float(r[3].split(" to ")[1]) for r in ceil_rows)
P(f"- **Firmware ceiling by packs present:** set ICHG_REG from the second column, then trim down until the measured A total is <= 3.45 A (<= 2.25 A for the standard rate) and each wing <= 6.6 A (<= 5.28 A, 80 %). In practice the A share decides it: on the resistance split the A pair (or A1) reaches 3.45 A at the bank current in the fourth column. **So with both A packs and wings in, the bank takes about {lo_c:.1f} to {hi_c:.1f} A of charge, not the 8 A state, until the A packs are near full and their share falls.** The larger wings are charged more slowly than their 6.6 A would allow. Trusting the two A packs to share (2 x 3.45 A) would raise it, but the board cannot see the split or whether A2 is there (`two_pack_a.md` 3.3).")
P(f"- **Absorb and hold:** no change. Absorb {V_ABS[1]} V (up to {V_ABS[2]} V) and hold {V_HOLD[1]} V suit both packs; the LF-H's 14.6 V is the binding limit; firmware must still cap VFB_REG under 14.6 V (`charger_bq25756.md` line 32). The 266's charge voltage is not stated on its page record; 14.6 V is what rev13 used.")
P(f"- **Temperature:** charge window stays 0 to 45 C on TS (fitted {TS_WIN[0]} to {TS_WIN[1]} C). For the wings this window is now a vendor figure (0 to 45 C), not an assumption; for the LF-H it is still assumed (D-018 item 8). New: the 266's discharge limit -20 to 60 C (section 5).\n")

# ---------------------------------------------------------------- 5. wing NTC
P("## 5. Wing temperature inputs (`wing_ntc.md`)\n")
err60 = NTC_ERR[45] + (NTC_ERR[70] - NTC_ERR[45]) * (60 - 45) / (70 - 45)
table(["Item", "Before (LF-H wing)", "Now (266 wing)", "Change"], [
    ["NTC on the pack", "none; 10 k taped on (D-018 item 3)", "none stated (CAD_SYNC line 285)", "none: keep the taped NTC and the AIN0 / AIN1 network"],
    ["Charge window", "0 to 45 C ASSUMED", "0 to 45 C vendor", "same numbers; the source improves"],
    ["Discharge window", "none published", "-20 to 60 C vendor", f"**new firmware rule:** open the wing's port when its reading passes 60 C less the error stack. Error at 60 C about {err60:.1f} C [calc, straight line between {NTC_ERR[45]} C at 45 C and {NTC_ERR[70]} C at 70 C, `wing_ntc.md` line 121]: threshold about {60 - err60:.0f} C. Cold end -20 C is outside the deployment range"],
    ["Fault rows (lead on pack +)", "14.6 V", "the bus cannot exceed the charger's 14.596 V; the 266's 15.6 V is its protection level, not a working voltage", "none"],
    ["Pack size", "LF-H", "140 x 56 x 65 mm brick, 816 g (`~/dome/dome_cad/CLAUDE.md` line 133)", "where to tape it and the lag between tape and cells: NOT ON FILE, enclosure side"],
    ["Port stays on through an MCU reset (port_switch.md line 165)", "wing charged unread", "same", "unchanged gap; the ICHG_HI pull-down drops the charger to its default when the MCU resets (`two_pack_a.md` line 234), so a wing then sees at most its share of 2.32 A"],
])

# ---------------------------------------------------------------- 6. energy
P("## 6. Energy and autonomy\n")
A_WH, A_AH = 2 * LFH["wh"], 2 * LFH["ah"]
K_WH, K_AH = A_WH + 2 * W266["wh"], A_AH + 2 * W266["ah"]
table(["", "Before (four LF-H, `two_pack_a.md` 5.4)", "Now", "Change"], [
    ["Battery A", "115.2 Wh, 9.0 Ah", f"{A_WH:.1f} Wh, {A_AH:.1f} Ah", "none"],
    ["Each wing", "57.6 Wh, 4.5 Ah", f"{W266['wh']} Wh, {W266['ah']} Ah", f"+{(W266['wh'] / 57.6 - 1) * 100:.0f} %"],
    ["Kit", "230.4 Wh, 18.0 Ah", f"**{K_WH:.2f} Wh, {K_AH:.1f} Ah**", f"+{(K_WH / 230.4 - 1) * 100:.0f} %"],
])
rows = []
for lab, kA, kK in [("INA228 duty-cycled, typical (A: C; kit: D)", IDLE["C. INA228 duty-cycled, ports off"][0], IDLE["D. INA228 duty-cycled, both ports on"][0]),
                    ("INA228 continuous, typical (A: A; kit: B)", IDLE["A. INA228 continuous, ports off"][0], IDLE["B. INA228 continuous, both ports on"][0]),
                    ("INA228 continuous, every maximum", IDLE["A. INA228 continuous, ports off"][1], IDLE["B. INA228 continuous, both ports on"][1]),
                    ("same with the polymers at their limit", POLY_A, POLY_B), ("at the 1 mA line (PWR-010)", 1000, 1000)]:
    dA = A_AH / (kA * 1e-6 * 24)
    dK = K_AH / (kK * 1e-6 * 24)
    rows.append([lab, f"{kA} / {kK}", f"{dA:.0f}", f"{dK:.0f}", f"{kK * 24e-6 / K_AH * 100:.2f} %"])
table(["Board idle current", "uA: A alone / kit", "Battery A alone: days full to empty", "Kit: days full to empty", "Kit: % per day"], rows)
P("- Same method as `idle_budget.md` item 8 and `two_pack_a.md` 5.4: all capacity usable; the packs' self-discharge and protection drain NOT ON FILE. The kit rows use both ports on (cases B, D).")
P("- `idle_budget.md` item 8 still quotes battery A as 84 Wh and the kit as 199 Wh (the bar-pack revision) and `two_pack_a.md` 5.4 quotes 230.4 Wh: both are superseded by the figures above if the change is confirmed.\n")
run = [("Pi at 5 W", 5.0), ("Pi at 25 W", 25.0), ("Pi 25 W + Starlink 60 W", 85.0)]
table(["Running, for scale only (nominal Wh / load, no losses; loads as `idle_budget.md` item 9)", "Battery A alone (h)", "Kit (h)"],
      [[l, f"{A_WH / w:.1f}", f"{K_WH / w:.1f}"] for l, w in run])
P("- From the firmware's 11.0 V cut to either cut-off only the bottom of the curve is left; how much is NOT ON FILE (no discharge curve). The wings' higher cut-off (9.2 V) does not cost usable energy while firmware cuts at 11.0 V.")
P("- `low_voltage.md`: the lowest board input is set by the LF-H (8.0 V cut-off, 7.70 to 7.87 V at the board, `two_pack_a.md` line 348). The wings cut off higher, so nothing there gets lower.\n")

# ---------------------------------------------------------------- 7. requirements, risks, proposal, questions
P("## 7. Requirements, risks, proposal, open questions, bench tests\n")
P("### 7.1 Requirement IDs touched (`state/requirements.json`; none edited, none marked)\n")
table(["ID", "How"], [
    ["PRT-004", "the port trip is now the wing's only over-current limit below 16 A; current-limited and reverse-protected as before"],
    ["PRT-015", "unchanged: the trip still caps a wing at 10.7 A, below the main fuse"],
    ["PWR-028", "the 0.2 V match is not enough to protect the receiving LF-H on the bound; proposal 0.1 V plus a post-arm current check (2.2)"],
    ["PWR-029", "port higher than bus: the circulating current from a 266 is no longer limited by the pack below 16 A (2.2)"],
    ["PWR-003, FWH-002", "charge ceiling per packs present now also per pack type: A pair <= 3.45 A, each wing <= 6.6 A (section 4)"],
    ["PWR-002, PWR-017", "absorb and hold fit both packs; LF-H's 14.6 V binds"],
    ["PWR-006, SNS-007", "wing window is now a vendor figure; new firmware discharge limit 60 C (section 5)"],
    ["CON-002, REL-002", "dock header and pins: 16 AWG dock cable proposed; pin exception unchanged at 7 A"],
    ["PWR-010", "idle currents unchanged; autonomy figures change (section 6)"],
])
P("### 7.2 Risks\n")
table(["Risk", "Level", "Note"], [
    ["R-009 (one A pack cannot carry the load)", "HIGH, reduced", "with both A packs present no LF-H passes 7 A at the loads with the dish on the bus (up to 8.27 A); with A2 absent and one wing it can, on the zero-ohm bound; with no firmware below 9.2 V the wings drop out and R-009 returns in full"],
    ["New: wing PCM (16 A) above the port trip and the header", "MEDIUM", "the board is the wing's only protection below 16 A; a slow overload between 8.4 A and 9.35 A on 18 AWG is stopped by firmware only (closed by 16 AWG)"],
    ["New: a cut-off wing recovers on a latched-ON port", "MEDIUM", "over-rate charge of the wing between 6.6 and 9.35 A with no match check; firmware rule in 2.1; PCM release behaviour NOT ON FILE"],
    ["Mismatched packs joined (A side and docks)", "MEDIUM", "receiving LF-H can exceed 3.45 A on the bound at the present window"],
    ["Nuisance trip on the 18.2 A spare-output overload", "LOW", "a wing port may latch off; depends on keeping the spares"],
    ["Pack data", "HIGH", "no datasheet file for either pack; internal resistance, PCM figures, curves all NOT ON FILE"],
])
P("### 7.3 Proposed value changes (NOT applied)\n")
table(["Where", "Item", "Today", "Proposed", "Why"], [
    ["Firmware (port_switch.md 4.4, 8)", "match window", "0.2 V", "0.1 V calibrated + open the port if the 20 ms read-back current exceeds the receiving packs' limit", "2.2"],
    ["Firmware", "wing continuous limit", "7 A (LF-H)", "7 A (unchanged)", "keeps port_switch.md 3a valid; no more dock pins"],
    ["Firmware", "wing charge limit", "3.45 A (LF-H)", "6.6 A maximum, 5.28 A at 80 %", "266 page"],
    ["Firmware", "A pair charge limit (measured, bank minus wings)", "3.45 A", "3.45 A (2.25 A standard): unchanged", "two_pack_a.md 3.2"],
    ["Firmware", "wing temperature", "charge 0 to 45 C", f"also open the port above about {60 - err60:.0f} C in discharge", "266 discharge -20 to 60 C"],
    ["Firmware", "cut-off wing on a closed port", "none", "open the port when its current is zero or its voltage < 9.4 V while on", "2.1"],
    ["Harness (not the board)", "dock cable and J401 / J431 terminals", "18 AWG (brief) / 16 AWG (connectors.md slot 2)", "16 AWG, HCS 45750-3111", "header 80 % line above the trip minimum"],
    ["Board", "trip, shunt, FETs, J401 / J431 part", "10 A, 2 mohm, BSC014N06NS, 39-30-1020", "no change", "section 3"],
    ["Board", "R114 / R115", "16.5 k / 10 k", "22.6 k / 8.66 k (as two_pack_a.md 6)", "section 4; unchanged by this file"],
    ["Text", "port_switch.md, wing_ntc.md, idle_budget.md, charger_bq25756.md 7", "LF-H wing; kit 199 / 230 Wh", "266 wing; kit 284.16 Wh", "consistency, after Adi confirms"],
])
P("### 7.4 Open questions\n")
P("1. Dock cable: four 18 AWG (two per pole, CAD_SYNC exchange 56) or two conductors on a 2-circuit header (brief)? Four wires do not crimp into a 2-circuit Mini-Fit; a 4-circuit header with two circuits per pole is current sharing, which Molex does not support (`connectors.md` line 121). Proposal: one 16 AWG per pole on the 2-circuit header.")
P("2. Product 266 datasheet: internal resistance; PCM over-current threshold and delay; does the PCM limit charge current; PCM release after a cut-off (automatic, or only on charger connection); charge voltage and standard charge rate; voltage against state of charge; self-discharge.")
P("3. Same for the LF-H (unchanged list in `two_pack_a.md` section 7).")
P("4. Is the change confirmed by Adi to this session (it is relayed, CAD_SYNC line 286)?")
P("5. Spare outputs in or out (D-020 item 2): decides whether the 18.2 A overload case exists.\n")
P("### 7.5 Bench tests\n")
P("1. Split of a known load between two LF-H and two 266 through the real harnesses and docks, at 5, 8 and 11 A, new and after mating cycles: settles section 1.")
P("2. Dock a full 266 onto a bank at 0.05, 0.1, 0.2 V below it and the reverse: port current against time, current in each A pack (clamp meter on the leads), FET temperature.")
P("3. Run a 266 to its cut-off on a closed port, then raise the bus: does the PCM release, and what current flows.")
P("4. 18.2 A, 202 ms load step with both wings docked: does a port trip.")
P("5. Internal resistance of each pack type at 50 % charge (1 s current step): replaces the ASSUMED ranges.")
P("6. Wing NTC taped on the 266 brick against a cell-side reading during a 6.6 A charge.")

(HERE / "mixed_bank.md").write_text("\n".join(out) + "\n")
print("wrote", HERE / "mixed_bank.md", len(out), "lines")
print("RA", RA, "RW", RW)
