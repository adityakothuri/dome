#!/usr/bin/env python3
"""Pack isolation study for D-024 ("I don't want battery packs charging each other", Adi, 1 Dec 2026).
What pack-to-pack current is on the present circuit, the classes of circuit that stop it, a recommendation.
Calculation and proposal only. Nothing in state/intent, SPEC.md, requirements.json or the netlist is changed.
Every constant names the repo file it came from (and the datasheet page where that file carries one).
Pack figures are vendor-page records in DECISIONS.md / CAD_SYNC.md: there is no pack datasheet file, so no page.
Pure standard library. Output: state/calcs/pack_isolation.md
Requirements touched (none marked): PRT-009, PRT-015, PWR-003, PWR-006, PWR-010, PWR-029, SNS-005, MCU-008.
"""
import pathlib

out = []
P = out.append


def table(head, rows):
    P("| " + " | ".join(head) + " |")
    P("|" + "---|" * len(head))
    for r in rows:
        P("| " + " | ".join(str(c) for c in r) + " |")
    P("")


def rng(lo, hi, unit="", nd=1):
    return f"{lo:.{nd}f} to {hi:.{nd}f}{unit}"


# ================================================================ INPUTS
# --- packs (vendor-page records, no datasheet file)
LFH = dict(ah=4.5, wh=57.6, i_dis=7.0, i_std=2.25, i_max=3.45, v_cut=8.0, v_chg=14.6)   # DECISIONS.md D-018; two_pack_a.md lines 11 to 17
P266 = dict(ah=6.6, wh=84.48, i_pcm=16.0, i_max=6.6, v_cut=9.2, v_ovp=15.6, t_lo=0, t_hi=45)  # mixed_bank.md section 0 (CAD_SYNC.md line 285)
R_PACK_E = 50.0                     # mohm, ASSUMED indication (thermal.md line 39, as two_pack_a.md line 19)
R_LFH_RANGE = (30.0, 100.0)         # mohm ASSUMED (mixed_bank.md section 0)
R_266_RANGE = (20.0, 60.0)          # mohm ASSUMED (mixed_bank.md section 0)

# --- path resistance, pack terminals to the bank node, mohm (low, high)
A_PATH_PARTS = [("pack leads 2 x 152 mm 18 AWG", 6.37, 7.62), ("header contacts", 0.0, 20.0),
                ("fuse 0891010", 7.59, 9.70), ("stage FET pair", 2.23, 4.17)]            # two_pack_a.md lines 36 to 40
W_PATH_PARTS = [("266 leads", 6.37, 7.62), ("Mini-Fit contacts", 0.0, 60.0), ("dock pins", 10.0, 25.0),
                ("dock cable", 2.3, 8.0), ("port shunt", 1.98, 2.05), ("port FET pair", 2.40, 4.54)]  # mixed_bank.md section 0; port_switch.md 5a
A_LO = sum(p[1] for p in A_PATH_PARTS)
A_HI = sum(p[2] for p in A_PATH_PARTS)
W_LO = sum(p[1] for p in W_PATH_PARTS)
W_HI = sum(p[2] for p in W_PATH_PARTS)

# --- charger (charger_bq25756.md lines 25 to 29; two_pack_a.md 3.1)
V_ABS = (14.109, 14.205, 14.316)
ICHG_DEF = (2.10, 2.21, 2.32)       # R114 22.6 k proposal
ICHG_8A_TOP = 8.44
TS_WINDOW = (0.2, 45.2)             # charger_bq25756.md section 5

# --- loads
I_LOAD_NOW = 8.27                   # dish 60 W + Pi 5 A at 10.5 V, highest continuous since D-022 (mixed_bank.md 1.1; starlink_direct.md line 392)
I_LOAD_OLD = 10.89                  # boost 66 W + Pi at 9.2 V (battery_side.md line 81; GATE1_SUMMARY.md line 98); boost removed by D-022

# --- ports (port_switch.md sections 2, 3, 8, 9)
PORT_TRIP_CHG = (9.35, 10.72)
PORT_TRIP_DIS = (9.42, 10.65)
PORT_WINDOW_NOW, PORT_WINDOW_PROP, PORT_CAL = 0.200, 0.100, 0.053     # port_switch.md section 8; mixed_bank.md 2.2
INA186_ZERO_A = 0.040               # +/-40 mA zero error (port_switch.md section 2; ina186.md p.5)
ADC_RES_A = 0.064                   # 64 mA effective at ENOB 9.0 (port_switch.md section 2; rp2350b.md)
SENSE_V_PER_A = 0.100               # INA186A2 x 2 mohm (port_switch.md section 2)
TLV7022_OFFS, TLV7022_HYST = 0.008, 0.015    # tlv7022.md p.8

# --- FETs (mohm): max at 25 C, max at 125 C
SQJA36EP = (1.24, 1.90)             # sqja36ep.md p.2 (battery_input_stage.md 4.5)
BSC014 = (1.45, 2.27)               # bsc014n06ns.md p.5, p.9 [curve]
BSC014_IDSS = (1.0, 100.0)          # uA at 60 V: 25 C limit, 125 C maximum (bsc014n06ns.md p.5 via port_switch.md section 8)
A_PAIR = (2.69, 4.17)               # battery_input_stage.md 4.5
PORT_PAIR = (2.90, 4.54)            # port_switch.md 5a
SHUNT = (2.0, 2.05)                 # port_switch.md section 2 / two_pack_a.md line 48

# --- controllers
LM74502 = dict(iq=(45.0, 65.0), shdn=(0.9, 1.5))                                   # lm74502.md p.5
LM74700 = dict(iq=(80.0, 130.0), shdn=(0.9, 1.5), vreg=(13.0, 20.0, 29.0),         # lm74700-q1.md p.6
               vrev=(-17.0, -11.0, -2.0), t_off=(0.45, 0.75), t_on=(1.4, 2.6),     # p.6, p.7
               cath=(1.7, 2.2), por=3.9, an_min=-65.0, ca_max=75.0)                # p.7, p.6, p.5
LM7480 = dict(iq=(397.0, 495.0), shdn=(2.87, 5.0), vreg=(6.8, 10.5, 13.4),         # lm7480-q1.md p.5, p.6 (495 uA is the 24 V max; no 12 V max)
              vrev01=(-6.4, -4.5, -1.3), vfwd=(150.0, 177.0, 200.0))               # LM74801 comparator, p.6
LM7490 = dict(iq=(630.0, 750.0), shdn=(2.5, 5.0), vrev=(-16.0, -10.5, -5.0))       # lm74910-q1.md p.7, p.8
INA186_IQ = (48.0, 90.0)            # uA on 3.3 V (ina186.md p.5)
TLV7022_IQ = (9.4, 18.0)            # two channels (port_switch.md section 9)
LATCH_IQ = (10.0, 10.0)             # SN74LVC1G74 (port_switch.md section 9)
DIV_IQ = (25.8, 29.4)               # port voltage divider from the bus (port_switch.md section 9)
K33 = (0.333, 0.417)                # 3.3 V current referred to the battery, typ / pessimistic (idle_budget.md line 149)

# --- idle budget, battery current typ / worst, uA, with the second A stage (two_pack_a.md 5.4)
IDLE = {"A. INA228 continuous, ports off": (541, 1089, 2181),
        "B. INA228 continuous, both ports on": (715, 1331, 2423),
        "C. INA228 duty-cycled, ports off": (331, 637, 1729),
        "D. INA228 duty-cycled, both ports on": (505, 879, 1971)}
BQ_BAT_PINS = (17.0, 34.0)          # idle_budget.md "BQ25756 battery pins, no PV"
POLYMERS_MAX = 1092.0               # idle_budget.md line 68: four 35SVPF39M on the charger output
C_BUS_UF = 231.0                    # battery_input_stage.md 4.7 (four 35SVPF39M + four 10 uF)
T_EN_LM74502_MS = 4.84              # lm74502.md section 5: 75 us + 0.22 uF x 6.5 V / 300 uA
A_STAGE_ON_S = (0.14, 0.77)         # battery_input_stage.md 4.8 / D-017
PACKED = 1.75                       # two_pack_a.md 1.5: hub module bounding box over courtyard sum
BOARD_MM2 = 22306.0                 # PROGRESS.md iteration 9: envelope v4

# --- rough courtyards, mm2 [calc from the package sizes in the notes + 0.25 mm each side; passives ASSUMED]
CY = {"TDSON-8 FET": (5.35 + 0.5) * (6.10 + 0.5),      # bsc014n06ns.md p.11 (D, E maxima)
      "SOT-23-THIN 8": 3.4 * 3.3,                       # SOT-23-6 (DBV) and SOT-23-THIN (DDF): body 2.90 x 1.60 (lm74700-q1.md p.1); 2.8 mm across the leads ASSUMED
      "WSON-12 3x3": 3.6 * 3.6,                         # lm7480-q1.md p.42 (3.1 mm max)
      "0603": 3.0 * 1.5, "0402": 1.9 * 1.0, "2512": 7.4 * 3.9, "small logic": 9.0}   # ASSUMED


def i_loop(dv, r_mohm):
    return dv / (r_mohm / 1000.0)


# loops, mohm (low, high), without and with pack resistance
def loop_AA(rp=0.0):
    return (2 * A_LO + 2 * rp, 2 * A_HI + 2 * rp)


def loop_WA(rp_w=0.0, rp_a=0.0):          # one wing against A1 || A2
    return (W_LO + rp_w + (A_LO + rp_a) / 2, W_HI + rp_w + (A_HI + rp_a) / 2)


def loop_WA1(rp_w=0.0, rp_a=0.0):         # one wing against A1 alone
    return (W_LO + rp_w + A_LO + rp_a, W_HI + rp_w + A_HI + rp_a)


# ================================================================ TEXT
P("# Pack isolation: stopping battery packs from charging each other (D-024) (calculation and proposal only)")
P("")
P("Generated by `state/calcs/pack_isolation.py`. Do not edit by hand. New file, 1 Dec 2026. Requirement: `DECISIONS.md` D-024 "
  "(Adi, direct: \"I don't want battery packs charging each other\"). **Nothing in `state/intent/`, `SPEC.md`, `requirements.json` "
  "or the netlist is changed by this file.** [calc] = arithmetic here. ASSUMED = not on file. NOT ON FILE = searched in this repo, "
  "not found. CANDIDATE = a part or circuit named but not designed; its datasheet figures are quoted only where a note in "
  "`state/datasheets/` carries them. Nothing is measured.")
P("")
P("**Short answer.** Today every pack is joined to the others by plain switches, so any voltage difference drives a current "
  "from pack to pack, limited only by a few tens of milliohms. The recommended cure is class A1 (section 3.1): each pack feeds the loads "
  "through its own ideal diode and is charged from a separate charger-only rail through a second ideal diode. No path from one "
  "pack to another is left, with or without firmware. Cost: two FETs and two LM74700 controllers per pack connection. "
  "Runner-up: keep the switches and police them (class C), which leaves up to about "
  f"{PORT_WINDOW_PROP + PORT_CAL:.2f} V of difference at closing and a few tenths of an amp that cannot be seen.")
P("")

# ---------------------------------------------------------------- 0
P("## 0. Inputs")
P("")
table(["Input", "Value", "Source"], [
    ["Requirement", "packs must not charge each other; the charger must still charge them", "`DECISIONS.md` D-024"],
    ["Bank", "A1, A2: LF-H, each own header, 10 A fuse and stage (PROPOSED). Wings: product 266 on two dock ports (relayed, not confirmed by Adi to this session)", "`two_pack_a.md` section 1.6; `mixed_bank.md` header; D-022 item 5"],
    ["LF-H pack", f"{LFH['ah']} Ah, {LFH['wh']} Wh, {LFH['i_dis']:.0f} A protection + polyswitch, charge {LFH['i_std']} A standard / {LFH['i_max']} A maximum, cut-off \"set at >= {LFH['v_cut']:.0f} V\", {LFH['v_chg']} V charge", "D-018; `two_pack_a.md` lines 11 to 17 (vendor page, no datasheet)"],
    ["Product 266 pack", f"{P266['ah']} Ah, {P266['wh']} Wh, PCM {P266['i_pcm']:.0f} A, maximum charge {P266['i_max']} A, charge {P266['t_lo']} to {P266['t_hi']} C, cut-off {P266['v_cut']} V, overcharge {P266['v_ovp']} V", "`mixed_bank.md` section 0 (vendor page, no datasheet)"],
    ["Pack internal resistance", f"NOT ON FILE. Bound 0; indication {R_PACK_E:.0f} mohm each; ASSUMED ranges LF-H {R_LFH_RANGE[0]:.0f} to {R_LFH_RANGE[1]:.0f}, 266 {R_266_RANGE[0]:.0f} to {R_266_RANGE[1]:.0f} mohm", "`two_pack_a.md` lines 18, 19; `mixed_bank.md` section 0"],
    ["Pack voltage against state of charge, PCM thresholds and delays, PCM release behaviour, charge over-current protection", "NOT ON FILE", "`two_pack_a.md` section 7; `mixed_bank.md` section 0"],
    ["A path, pack terminals to the bank node", f"{A_LO:.1f} to {A_HI:.1f} mohm", "`two_pack_a.md` lines 34 to 40"],
    ["Wing path", f"{W_LO:.1f} to {W_HI:.1f} mohm", "`mixed_bank.md` section 0"],
    ["A stage today", "LM74502 + SQJA36EP + BSC014N06NS, common source; closes by itself 0.14 to 0.77 s after the plug; no current sense, no voltage check, no MCU control", "`B03_hub.yaml`; `battery_input_stage.md` 4.8; `two_pack_a.md` 1.2, 3.3"],
    ["Port today", f"LM74502 + 2 x BSC014N06NS, 2 mohm shunt + INA186A2 (100 mV/A, both directions), window trip {PORT_TRIP_CHG[0]} to {PORT_TRIP_CHG[1]} A, latch, arm rule within {PORT_WINDOW_NOW} V (0.1 V proposed), residual +/-{PORT_CAL * 1000:.0f} mV", "`B04_ports.yaml`; `port_switch.md` sections 0, 2, 3, 8; `mixed_bank.md` 2.2"],
    ["LM74502", "\"does not have reverse current blocking\": a switch driver. On 45 / 65 uA, off 0.9 / 1.5 uA", "`lm74502.md` lines 93, 158 (p.1, p.5); `VENDOR_REFERENCE_DESIGNS.md` 2.7 and check 2 (SNOU192A p.3; SLVAE57B p.14)"],
    ["LM74700-Q1", f"ideal-diode controller, one FET. Forward drop regulated at {LM74700['vreg'][0]:.0f} / {LM74700['vreg'][1]:.0f} / {LM74700['vreg'][2]:.0f} mV, \"zero DC reverse current\"; reverse comparator {LM74700['vrev'][0]:.0f} / {LM74700['vrev'][1]:.0f} / {LM74700['vrev'][2]:.0f} mV, off in {LM74700['t_off'][0]} / {LM74700['t_off'][1]} us; on {LM74700['iq'][0]:.0f} / {LM74700['iq'][1]:.0f} uA, shutdown {LM74700['shdn'][0]} / {LM74700['shdn'][1]} uA, cathode sink {LM74700['cath'][0]} / {LM74700['cath'][1]} uA; ANODE to {LM74700['an_min']:.0f} V; with EN low the body diode still conducts forward", "`lm74700-q1.md` lines 62, 67, 101 to 127, 134, 145 (p.5, p.6, p.7, p.15). Already on the board as U1002 (B10)"],
    ["LM7480x-Q1", f"ideal diode + switch, two FETs, one way only when on. On {LM7480['iq'][0]:.0f} uA typ (no maximum at 12 V; {LM7480['iq'][1]:.0f} uA at 24 V), shutdown {LM7480['shdn'][0]} / {LM7480['shdn'][1]} uA. LM74800 with C floating: Q1 off. LM74801 with C floating: \"allows bi-directional current flow\" (one table row, Q1 datasheet only)", "`lm7480-q1.md` sections 1, 5, 11 (p.5, p.6, p.14, p.15)"],
    ["LM749x0-Q1", f"ideal diode + switch + one-way current sense. On {LM7490['iq'][0]:.0f} / {LM7490['iq'][1]:.0f} uA. No bidirectional mode in the datasheet", "`lm74910-q1.md` sections 5, 8, 11 (p.7, p.8, p.18, p.38)"],
    ["LM5050-1", "OR-ing controller; input pins -0.3 V minimum (no reversed-pack rating); about 3.5 mA drain if its output is held up while the input is dead; small standing reverse current possible", "`lm5050-1.md` lines 11, 12, 186 (p.4, p.11, p.15)"],
    ["Charger", f"absorb {V_ABS[1]} V ({V_ABS[0]} to {V_ABS[2]}); no-firmware current {ICHG_DEF[0]} / {ICHG_DEF[1]} / {ICHG_DEF[2]} A (R114 22.6 k, PROPOSED); 8 A state up to {ICHG_8A_TOP} A; TS window {TS_WINDOW[0]} to {TS_WINDOW[1]} C", "`charger_bq25756.md` lines 25 to 29, section 5; `two_pack_a.md` 3.1"],
    ["Loads", f"{I_LOAD_NOW} A highest continuous since D-022 (dish 60 W + Pi 5 A at 10.5 V); {I_LOAD_OLD} A the older boost figure", "`mixed_bank.md` 1.1; `GATE1_SUMMARY.md` line 98; `battery_side.md` line 81"],
    ["Idle budget", "1 mA line (PWR-010); with a second A stage: " + "; ".join(f"{k[:2]} {v[0]} / {v[1]} uA" for k, v in IDLE.items()) + " (typ / worst, polymers not included)", "`idle_budget.md` totals; `two_pack_a.md` 5.4"],
])

# ---------------------------------------------------------------- 1
P("## 1. What \"packs charging each other\" means, and when it happens today")
P("")
P("**Definition used here.** Pack X charges pack Y when current flows INTO pack Y's terminals and that current comes out of "
  "pack X, not out of the charger. On the present circuit all packs sit on one node (BAT_BANK) through closed switches, so this "
  "happens whenever two connected packs are not at the same terminal voltage. The current is the voltage difference divided by "
  "the loop resistance [calc]. Nothing else limits it: the LM74502 is a switch, not a diode (`lm74502.md` line 158, p.1).")
P("")
P("### 1.1 Loop resistance")
P("")
aa0, aaE = loop_AA(), loop_AA(R_PACK_E)
wa0, waE = loop_WA(), loop_WA(R_PACK_E, R_PACK_E)
w10, w1E = loop_WA1(), loop_WA1(R_PACK_E, R_PACK_E)
table(["Loop", "Zero-ohm packs (bound), mohm", f"{R_PACK_E:.0f} mohm packs (ASSUMED indication), mohm", "Basis"], [
    ["A1 to A2", rng(*aa0), rng(*aaE), "two A paths in series [calc]"],
    ["one wing to A1 and A2 together", rng(*wa0), rng(*waE), "wing path + half an A path [calc]; lowest matches `mixed_bank.md` 2.2 (31.1 / 106.1)"],
    ["one wing to A1 alone", rng(*w10), rng(*w1E), "wing path + A path [calc]; `mixed_bank.md` 2.2 (39.2 / 139.2)"],
])
P("### 1.2 Pack-to-pack current against voltage difference [calc]")
P("")
dvs = [(0.05, "well matched"), (PORT_WINDOW_PROP, "proposed port window"), (PORT_WINDOW_PROP + PORT_CAL, "proposed window + calibration residual"),
       (PORT_WINDOW_NOW + PORT_CAL, "present 0.2 V window + residual"), (0.5, ""), (1.0, ""), (2.0, ""),
       (V_ABS[2] - P266["v_cut"], "266 at cut-off against the bank at absorb"), (LFH["v_chg"] - LFH["v_cut"], "LF-H at cut-off against 14.6 V: the largest possible")]
rows = []
for dv, note in dvs:
    rows.append([f"{dv:.3f} V" + (f" ({note})" if note else ""),
                 rng(i_loop(dv, aa0[1]), i_loop(dv, aa0[0]), " A"), rng(i_loop(dv, aaE[1]), i_loop(dv, aaE[0]), " A"),
                 rng(i_loop(dv, wa0[1]), i_loop(dv, wa0[0]), " A"), rng(i_loop(dv, waE[1]), i_loop(dv, waE[0]), " A")])
table(["Difference", "A1 to A2, zero-ohm packs", "A1 to A2, 50 mohm packs", "wing to A pair, zero-ohm packs", "wing to A pair, 50 mohm packs"], rows)
lims = [(LFH["i_std"], "LF-H standard charge"), (LFH["i_max"], "LF-H maximum charge"), (P266["i_max"], "266 maximum charge"),
        (LFH["i_dis"], "LF-H discharge protection (the giving pack)"), (PORT_TRIP_CHG[0], "port trip, minimum"), (10.0, "A fuse rating")]
rows = []
for i, name in lims:
    rows.append([f"{i:g} A: {name}", rng(i * aa0[0], i * aa0[1], " mV", 0), rng(i * aaE[0], i * aaE[1], " mV", 0),
                 rng(i * wa0[0], i * wa0[1], " mV", 0), rng(i * waE[0], i * waE[1], " mV", 0)])
table(["Current reached at a difference of", "A1 to A2, zero-ohm", "A1 to A2, 50 mohm", "wing to A pair, zero-ohm", "wing to A pair, 50 mohm"], rows)
P(f"- On the bound, {LFH['i_max'] * aa0[0]:.0f} mV between A1 and A2 already puts the receiving LF-H at its {LFH['i_max']} A maximum charge current; "
  f"with 50 mohm packs it takes about {LFH['i_max'] * aaE[0] / 1000:.2f} V. Same finding as `two_pack_a.md` 1.2 (0.11 V / 0.46 V).")
P("- In the wing loop only part of the current enters each LF-H (`mixed_bank.md` 2.2: the largest safe difference is 135 to 154 mV on the bound, 0.45 to 0.67 V with ASSUMED pack resistances).")
P("- The pack's own range is 8 V to 14.6 V. LiFePO4 is flat in the middle, so a small voltage difference can stand for a large charge difference; the curve is NOT ON FILE, so how long an equalising current lasts cannot be given.")
P("")
P("### 1.3 When it happens on the present circuit")
P("")
dq_rate0 = (2 * 0.72 - 1) * I_LOAD_NOW
dq_rateE = (2 * 0.58 - 1) * I_LOAD_NOW
table(["Situation", "Voltage difference", "Current pack to pack", "What stops it today"], [
    ["An A pack is plugged in beside the other", "anything up to 6.6 V; the stage closes by itself 0.14 to 0.77 s after mating with no voltage check",
     f"{i_loop(0.5, aa0[1]):.0f} to {i_loop(0.5, aa0[0]):.0f} A at 0.5 V; {i_loop(6.6, aa0[1]):.0f} to {i_loop(6.6, aa0[0]):.0f} A at 6.6 V (bound); {i_loop(6.6, aaE[1]):.0f} to {i_loop(6.6, aaE[0]):.0f} A with 50 mohm packs",
     "resistance, the giving pack's 7 A protection (delay NOT ON FILE), then the 10 A fuses"],
    ["A wing is docked and its port armed", f"up to the window: {PORT_WINDOW_NOW + PORT_CAL:.3f} V today, {PORT_WINDOW_PROP + PORT_CAL:.3f} V proposed",
     f"{i_loop(PORT_WINDOW_NOW + PORT_CAL, wa0[0]):.1f} A today, {i_loop(PORT_WINDOW_PROP + PORT_CAL, wa0[0]):.1f} A proposed (bound); {i_loop(PORT_WINDOW_NOW + PORT_CAL, waE[0]):.1f} / {i_loop(PORT_WINDOW_PROP + PORT_CAL, waE[0]):.1f} A with 50 mohm packs",
     "firmware arm rule; the port trip only above 9.35 A"],
    ["Steady state after joining", "decays from the closing value toward zero as charge moves", "starts at the closing current; the charge moved is whatever the two packs differed by",
     "nothing: this is the intended behaviour of a paralleled bank"],
    ["Discharge with unequal packs or paths", "develops under load, shows when the load drops",
     f"one A pack can carry 72 % (bound) or 58 % (50 mohm) of the load (`two_pack_a.md` 2.1): at {I_LOAD_NOW} A the packs drift apart by {dq_rate0:.1f} / {dq_rateE:.1f} Ah per hour of load [calc]; that charge flows back from the fuller pack when the load stops",
     "nothing"],
    ["Charging", "all packs on one node; no exchange while every pack takes current",
     "as soon as the charger gives less than the emptier packs take (cloud, evening, taper), the fuller packs supply the rest: same table as 1.2",
     "nothing"],
    ["Charger stopped by temperature", f"charger off outside {TS_WINDOW[0]} to {TS_WINDOW[1]} C",
     "the packs go on exchanging: a pack below 0 C or above 45 C is still charged by its neighbours at the 1.2 currents",
     "nothing: the TS pin stops only the charger"],
    ["A pack's protection has opened and closes again", f"up to {V_ABS[2] - P266['v_cut']:.1f} V (266 at 9.2 V) or 6.6 V (LF-H at 8 V)",
     f"wing on a latched-on port: {i_loop(V_ABS[2] - P266['v_cut'], waE[1]):.0f} to {i_loop(V_ABS[2] - P266['v_cut'], wa0[0]):.0f} A available: trips the port above 9.35 A; between {P266['i_max']} and 9.35 A it over-charges the wing with no trip (`mixed_bank.md` 2.1). A pack: {i_loop(6.6, aaE[1]):.0f} to {i_loop(6.6, aa0[0]):.0f} A through a stage with no trip",
     "port trip (wings); fuse and pack protection only (A)"],
    ["Reversed pack beside a good one, inside a D-017 window", "29.2 V round the loop", "902 A bound, 221 A with 50 mohm packs (`two_pack_a.md` 1.1)", "two 10 A fuses"],
])
P("### 1.4 What harm it does")
P("")
e_rows = []
for dq in (0.5, 1.0, 2.0):
    e_rows.append([f"{dq} Ah moved"] + [f"{dq * dv:.2f} Wh ({100 * dq * dv / LFH['wh']:.2f} % of one LF-H)" for dv in (0.1, 0.2, 0.5)])
table(["Energy lost as heat in the loop [calc: charge x mean difference]", "at 0.1 V", "at 0.2 V", "at 0.5 V"], e_rows)
P("- **Energy:** small. Moving 1 Ah across 0.2 V wastes 0.2 Wh. Energy is not the reason to stop it.")
P(f"- **Charge rate exceeded:** the receiving LF-H is over {LFH['i_max']} A at {LFH['i_max'] * aa0[0]:.0f} to {LFH['i_max'] * aa0[1]:.0f} mV (bound) "
  f"or {LFH['i_max'] * aaE[0]:.0f} to {LFH['i_max'] * aaE[1]:.0f} mV (50 mohm packs) from its neighbour. A 266 is over {P266['i_max']} A at "
  f"{P266['i_max'] * wa0[0]:.0f} mV (bound) upward. The charger's ICHG limit does not act on this current, and neither fuse does (3.45 A and 6.6 A are under every fuse and trip).")
P(f"- **Charging outside the temperature window:** the charger stops at {TS_WINDOW[0]} and {TS_WINDOW[1]} C; pack-to-pack current does not. The 266 page gives charge 0 to 45 C; the LF-H figure is assumed the same (D-018 item 8). This is the case that cannot be fixed by settings.")
P(f"- **Protection trips:** the giving LF-H reaches its 7 A protection at {LFH['i_dis'] * aa0[0]:.0f} to {LFH['i_dis'] * aa0[1]:.0f} mV (bound). A trip drops that pack from the bus; when it releases it re-joins at a difference again. A port trip (9.35 A) latches the wing off until firmware re-arms.")
P("- **Uncontrolled recovery:** a pack coming out of cut-off is charged by its neighbours at tens of amps instead of by the charger's precharge current (`low_voltage.md` 3.5).")
P("- **No observability on A:** firmware cannot see the split between A1 and A2 (`two_pack_a.md` 3.3), so it can neither detect nor log an exchange between them.")
P("")

# ---------------------------------------------------------------- 2
P("## 2. Why it cannot be a plain ideal diode, and what follows")
P("")
P("- An ideal diode from each pack to the bank stops every pack-to-pack current, and it also stops the charger, which sits on the same node (D-024 says so itself).")
P("- So either (A) the charger reaches the packs by a second path that the packs cannot use to reach each other, or (B) each pack's diode is switched to a two-way switch while that pack is being charged, or (C) the switches stay and exchange is kept small by rule, or (D) only one pack is ever connected.")
P("- One fact from the FET orientation decides most of the part count: **the FET that blocks charge current into a pack is the same FET that blocks a reversed pack** (its source is on the pack side; `lm7480-q1.md` section 3, orientation X; `B03_hub.yaml` Q302). An ideal-diode controller turns that FET off whenever current tries to flow toward the pack, so it cannot also carry charge. Every class below is a way round that.")
P("")

# ---------------------------------------------------------------- 3
P("## 3. The classes")
P("")


def vdrop_diode(i, rds, vreg):
    """Drop across an ideal-diode FET: the larger of I x RDS(on) and the regulated forward voltage, mV."""
    return max(i * rds, vreg)


def mw(i, mv):
    return i * mv


# ---- 3.1 A1
P("### 3.1 Class A1 (RECOMMENDED): two rails, one ideal diode each way per pack, all hardware")
P("")
P("```")
P(" pack -- fuse -- [existing switch stage, unchanged] -- PKn --+--|>|-- Dd (LM74700 + FET) --> BAT_BANK (loads, always-on supply, INA228)")
P("                 (A: D-017 stage; wing: port pair + shunt)    |")
P("                                                              +--|<|-- Dc (LM74700 + FET) <-- CHG_BUS (charger output only)")
P("```")
P("- Dd: FET source and ANODE on PKn, drain and CATHODE on BAT_BANK. Dc: source and ANODE on CHG_BUS, drain and CATHODE on PKn. This is the LM74700's own OR-ing connection (`lm74700-q1.md` line 188, Figure 10-18, p.22).")
P("- **Paths.** Pack to loads: through Dd. Charger to pack: through Dc. Pack to another pack: it would have to go backwards through that pack's Dd or through its own Dc. Both are blocked. The charger output no longer touches BAT_BANK; it feeds the loads through a pack node (Dc then Dd).")
P("- The existing switch stage stays in front of PKn as it is (plug loop, reversed-pack block, port trip and latch), so PKn never goes negative in normal use and a diode FET never faces a reversed pack directly.")
P("")
rds = BSC014
rows = []
PORT_STAGE = (PORT_PAIR[0] + SHUNT[0], PORT_PAIR[1] + SHUNT[1])
for label, i, stage, sname in (("7 A discharge", 7.0, A_PAIR, "A pair"), ("10 A discharge", 10.0, A_PAIR, "A pair"),
                               (f"{LFH['i_max']} A charge (LF-H)", LFH["i_max"], A_PAIR, "A pair"),
                               ("7 A discharge (wing)", 7.0, PORT_STAGE, "port pair + shunt"),
                               (f"{P266['i_max']} A charge (266)", P266["i_max"], PORT_STAGE, "port pair + shunt")):
    typ = vdrop_diode(i, rds[0], LM74700["vreg"][1])
    mx = vdrop_diode(i, rds[1], LM74700["vreg"][2])
    lo, hi = i * i * stage[0], i * i * stage[1]
    rows.append([label, f"{sname}: {lo:.0f} / {hi:.0f} mW", f"{typ:.1f} / {mx:.1f} mV", f"{mw(i, typ):.0f} / {mw(i, mx):.0f} mW",
                 f"{lo + mw(i, typ):.0f} / {hi + mw(i, mx):.0f} mW"])
table(["Current", "Existing switch stage today (25 C max / 125 C max)", "Added diode FET drop (typ / max)", "Added loss", "Stage + diode"], rows)
r_rule = [(20.0 / i, 50.0 / i) for i in (7.0, LFH["i_max"], P266["i_max"])]
P(f"- Diode FET taken as BSC014N06NS ({rds[0]} / {rds[1]} mohm, on file). At 7 A, I x R is {7 * rds[0]:.1f} to {7 * rds[1]:.1f} mV, under the {LM74700['vreg'][1]:.0f} mV the controller regulates, so the drop is the regulated {LM74700['vreg'][0]:.0f} / {LM74700['vreg'][1]:.0f} / {LM74700['vreg'][2]:.0f} mV and the loss is I x 20 mV, not I2R [calc].")
P(f"- TI's rule for this controller is 20 mV / I <= RDS(on) <= 50 mV / I (`lm74700-q1.md` line 173, p.17): {r_rule[0][0]:.1f} to {r_rule[0][1]:.1f} mohm at 7 A, {r_rule[1][0]:.1f} to {r_rule[1][1]:.1f} mohm at {LFH['i_max']} A, {r_rule[2][0]:.1f} to {r_rule[2][1]:.1f} mohm at {P266['i_max']} A. "
  f"The BSC014N06NS is below that range: it works (always in regulation) but a 3 to 7 mohm FET detects reversal earlier. **FET for the diode positions: CANDIDATE to choose**; a 5 mohm part would lose {7 * 7 * 5:.0f} mW at 7 A and {10 * 10 * 5:.0f} mW at 10 A [calc].")
P(f"- Charge voltage at the pack is lower than at the charger by the Dc drop, {LM74700['vreg'][0]:.0f} to {LM74700['vreg'][2]:.0f} mV: {100 * LM74700['vreg'][2] / 1000 / V_ABS[1]:.2f} % of {V_ABS[1]} V. The FB divider stays on the charger side.")
P("")
q_tr = (abs(LM74700["vrev"][0]) / rds[0]) * LM74700["t_off"][1]
table(["Item", "Class A1", "Source / note"], [
    ["Parts added per pack connection", "2 FETs, 2 LM74700QDBVRQ1 (the orderable already used for U1002, LCSC C2941042), 2 charge-pump capacitors (VCAP to ANODE, 0.1 uF minimum), 2 bypass capacitors: 8 parts. Four connections: 32 parts", "`lm74700-q1.md` lines 20, 37 (p.5, p.17); `B10_pi.yaml` U1002"],
    ["Parts changed", "A stage: bus-side node becomes PKn; bypass Q303 / R303 and its divider follow it. Port: shunt and FET pair land on PKn; U401 / U431 VS moves to the port side as on the A stage (PKn is dead at night until the port is on). Charger: JP101 goes to CHG_BUS, not VBAT_SYS", "section 5"],
    ["Pack-to-pack current", f"**zero DC through the controllers** (\"ensures zero DC reverse current flow\"). What is left: FET leakage {BSC014_IDSS[0]:.0f} uA at 25 C, {BSC014_IDSS[1]:.0f} uA maximum at 125 C (60 V figures) per blocking FET; and a pulse when a diode that was conducting is reversed: up to {abs(LM74700['vrev'][0]) / rds[0]:.0f} A for {LM74700['t_off'][1]} us = {q_tr:.0f} uC = {q_tr / 3600:.4f} uAh [calc]", "`lm74700-q1.md` lines 109, 127, 134 (p.6, p.7, p.15); `bsc014n06ns.md` p.5"],
    ["With no firmware", "the same: the blocking is in the FETs and controllers. Loads and ports are off as today; the charger charges the A packs at the R114 default", "-"],
    ["Charging, 2 to 4 packs", f"the charger's current goes to the EMPTIEST pack first (lowest voltage), the others join as it rises. All of ICHG can enter one pack: the no-firmware default {ICHG_DEF[2]} A is {100 * ICHG_DEF[2] / LFH['i_max']:.0f} % of an LF-H's maximum and {100 * ICHG_DEF[2] / P266['i_max']:.0f} % of a 266's. Above that the firmware rule of `mixed_bank.md` section 4 applies unchanged (A pair held to one LF-H's limit). The 8 A state still needs it", "`two_pack_a.md` 3.1, 3.2"],
    ["Loads while charging", "taken from the highest pack node, which the charger is feeding. If the loads take more than the charger gives, the fullest pack makes up the rest while the charger goes on filling the emptiest: no pack gives to another", "[reasoning from the paths]"],
    ["Discharge sharing", "the FULLEST pack carries the load first; others join as its terminal voltage sags to theirs. Never worse for the fullest pack than today (today it carries its share plus what it pushes into the others)", "table below"],
    ["8 V to 14.6 V", f"LM74700 starts at ANODE {LM74700['por']} V maximum and drives 12 to 13 V of gate; below start-up the body diode conducts forward and still blocks reverse", "`lm74700-q1.md` lines 118, 146 (p.6, p.7, p.15)"],
    ["Hot-plug", "no pack-to-pack inrush at any voltage difference. The port arm rule is no longer needed for this (keep pack detection). New: the charger's output capacitors (231 uF) discharge into an emptier pack through Dc when its switch closes in daylight: bench item against the port trip", "`battery_input_stage.md` 4.7"],
    ["Reversed plug (D-017)", f"stage unchanged. Dd holds off BAT_BANK from a negative PKn: ANODE rating {LM74700['an_min']:.0f} V, FET at 29.2 V (49 % of 60 V), CATHODE to ANODE 29.2 V of {LM74700['ca_max']:.0f} V. **The other packs can no longer feed a reversed pack inside the D-017 windows** (the 902 A loop of `two_pack_a.md` 5.6 is gone). Dc's body diode still lets the charger rail follow a negative PKn inside those windows: the charger output needs the leakage-return diode and a re-run of `battery_input_stage.md` 4.3", "`lm74700-q1.md` p.5; `two_pack_a.md` 1.1, 5.6"],
    ["Fault: Dd FET shorted", "that pack is two-way to the load rail again: it can be charged by the others (today's behaviour, for that one pack). Not visible on A; visible on a wing as charge-direction current with the charger off", "production test on every board"],
    ["Fault: Dc FET shorted", "that pack holds CHG_BUS up and can feed the others through their Dc: exchange returns, and the charger stays powered at night. Visible: the charger answers on I2C at night", "production test"],
    ["Fault: controller gate stuck low", "body diode conducts: about 0.84 V typ at 50 A, so several watts at 7 A; no loss of blocking. Seen as a voltage step between pack and bus", "`bsc014n06ns.md` p.6"],
    ["Cut-off pack recovery", "only from the charger: the bypass now takes its feed from PKn, which with the stage off is reached only through Dc. A neighbour can no longer wake or fill a cut-off pack", "`battery_input_stage.md` 4.2"],
    ["Charger side effects", "CHG_BUS is dead at night: the BQ25756 loses its battery supply, so it starts from power-on defaults every morning and cannot be read at night; firmware must write its settings each dawn. It also starts with no battery on its output until Dc conducts (trickle and precharge states; the trickle current has no value in the datasheet). **Bench items; the largest unknown of this class**", "`bq25756.md` lines 157, 239, 507, 530 (p.9, p.20)"],
    ["Bank current measurement", "the INA228 on R501 now reads discharge only. Charge current comes from the charger's own ADC (IBAT, REG0x2F) and, per wing, from the port shunt (kept on PKn, both directions)", "`bq25756.md` line 283 (p.13, p.55)"],
    ["Clamps", "a positive spike on any PKn is steered into BAT_BANK by Dd's body diode, so the bank TVS D301 serves every pack node. CHG_BUS and each PKn need their own check for negative excursions (D302's job today)", "`VENDOR_REFERENCE_DESIGNS.md` section 10 (SLVAE57B p.17, p.18)"],
])

# sharing under diode OR
P("Discharge sharing through ideal diodes, two A packs, one fuller than the other [calc]. R = path (mid-point) + pack resistance per pack. Up to the difference in the last column both packs conduct and the split is the same as today; above it the fuller pack carries everything (today it would also charge the other).")
P("")
a_mid = (A_LO + A_HI) / 2
rows = []
for name, rp in (("zero-ohm packs", 0.0), (f"{R_PACK_E:.0f} mohm packs", R_PACK_E)):
    r = a_mid + rp
    for il in (I_LOAD_NOW, I_LOAD_OLD):
        dv7 = (LFH["i_dis"] * 2 * r - il * r)          # mV: difference at which the fuller pack reaches 7 A
        dvall = il * r                                    # mV: difference above which the emptier pack gives nothing
        rows.append([name, f"{il} A", f"{r:.1f} mohm", f"{dv7:.0f} mV" if dv7 > 0 else "already over at equal voltage", f"{dvall:.0f} mV"])
table(["Packs", "Load", "R per pack", "Fuller LF-H reaches 7 A at a difference of", "Fuller pack carries all of it above"], rows)
P(f"- With the loads as they now are ({I_LOAD_NOW} A) one LF-H alone is over its 7 A whenever it is the only pack conducting. That is R-009, not new; A1 neither cures nor worsens it. Firmware still has to hold the load to what the connected packs can give.")
P("")

# idle
P("Standing current at night, class A1 [calc]. Dd is powered from its pack (ANODE). Dc is unpowered at night (ANODE on the dead charger rail) and only its CATHODE pin sinks from the pack. The charger's battery pins and its four output polymers leave the battery at night.")
P("")
rows = []
for case, (typ, worst, worst_poly) in IDLE.items():
    n_on = 4 if "both ports on" in case else 2
    add_on = (n_on * LM74700["iq"][0] + 4 * LM74700["cath"][0] - BQ_BAT_PINS[0], n_on * LM74700["iq"][1] + 4 * LM74700["cath"][1] - BQ_BAT_PINS[1])
    add_gated = (n_on * LM74700["shdn"][0] + 4 * LM74700["cath"][0] - BQ_BAT_PINS[0], n_on * LM74700["shdn"][1] + 4 * LM74700["cath"][1] - BQ_BAT_PINS[1])
    rows.append([case, f"{typ} / {worst} / {worst_poly}",
                 f"{typ + add_on[0]:.0f} / {worst + add_on[1]:.0f}", f"{typ + add_gated[0]:.0f} / {worst + add_gated[1]:.0f}",
                 f"{worst + add_gated[1]:.0f} (was {worst_poly})"])
table(["Case (`idle_budget.md`, with the second A stage)", "Today: typ / worst / worst + polymers (uA)", "A1, Dd always enabled: typ / worst", "A1, Dd enabled only while the loads are on: typ / worst", "A1 gated, worst with the polymers"], rows)
P(f"- Dd always enabled costs {LM74700['iq'][0]:.0f} / {LM74700['iq'][1]:.0f} uA per connected pack: {2 * LM74700['iq'][0]:.0f} / {2 * LM74700['iq'][1]:.0f} uA with A alone, {4 * LM74700['iq'][0]:.0f} / {4 * LM74700['iq'][1]:.0f} uA with four packs. That takes case A over the 1 mA line on the worst column.")
P(f"- With EN low the LM74700 draws {LM74700['shdn'][0]} / {LM74700['shdn'][1]} uA and the FET's body diode still conducts forward and still blocks reverse (`lm74700-q1.md` line 145, p.15). So Dd's EN can be tied to the switched load rail (VLOAD): at idle the sub-milliamp board current passes through the body diode (drop at 1 mA NOT ON FILE, about 0.5 V ASSUMED), and the controller wakes with the loads. Cost: the always-on supply sees about 0.5 V less at idle, which matters only in the pack's last volt (`low_voltage.md` 3.3). **Proposed; needs a bench check of the wake-up under a load step.**")
P(f"- The four charger output polymers ({POLYMERS_MAX:.0f} uA at their datasheet limit, the item that sinks PWR-010 today) are on CHG_BUS and are no longer fed from the packs at night. That removes the largest single line of `idle_budget.md`.")
P("")

cy_a1 = 2 * CY["TDSON-8 FET"] + 2 * CY["SOT-23-THIN 8"] + 4 * CY["0603"]
P(f"Area [calc, rough]: 2 x {CY['TDSON-8 FET']:.1f} (FET) + 2 x {CY['SOT-23-THIN 8']:.1f} (controller) + 4 x {CY['0603']:.1f} (capacitors) = **{cy_a1:.0f} mm2 of courtyard per pack connection**, about {cy_a1 * PACKED:.0f} mm2 placed (x {PACKED}, the ratio `two_pack_a.md` 1.5 uses). "
  f"Four connections: {4 * cy_a1:.0f} mm2 of courtyard, about {4 * cy_a1 * PACKED:.0f} mm2 placed, {100 * 4 * cy_a1 * PACKED / BOARD_MM2:.1f} % of the {BOARD_MM2:.0f} mm2 envelope (`PROGRESS.md` iteration 9). Height: 1.2 mm (FET), 1.1 mm (controller). "
  "Cost class: low to medium. Per pack two controllers (LM74700QDBVRQ1, $2.62 at 1+ and 6295 in stock on 28 Nov, `state/stock/ic_stock_2026-11-28.md`: about $5 per pack, $21 for four) and two power FETs (price NOT ON FILE).")
P("")
P("**Meets D-024: fully, in hardware, to within FET leakage (microamps at 25 C; 0.1 mA is the 125 C datasheet maximum).**")
P("")

# ---- 3.2 A2
P("### 3.2 Class A2: ideal diode per pack for discharge, a firmware-switched charge path per pack")
P("")
cy_a2 = (CY["TDSON-8 FET"] + CY["SOT-23-THIN 8"] + 2 * CY["0603"]) + (2 * CY["TDSON-8 FET"] + CY["SOT-23-THIN 8"] + 2 * CY["0603"] + 2 * CY["0402"])
table(["Item", "Class A2", "Note"], [
    ["Circuit", "Dd as in A1. The charge path from CHG_BUS to each pack is a switch the MCU closes for one pack at a time (the charger is multiplexed)", "-"],
    ["Why the charge switch is two FETs", "open, it must block charger to pack (or every pack charges at once) AND pack to charger rail (or the packs meet on the charger rail). That is a back-to-back pair and a switch driver (LM74502), against A1's one FET and one LM74700", "section 2"],
    ["Parts added per pack", "3 FETs, 1 LM74700, 1 LM74502, 4 capacitors, pull-downs, one MCU output", f"about {cy_a2:.0f} mm2 of courtyard, {cy_a2 * PACKED:.0f} mm2 placed [calc]"],
    ["MCU must", "pick the pack, set ICHG for that pack, watch its current and temperature, rotate. No MCU pin is free today (`gpio_map.md`: spare 0), so it also needs an expander or a decoder", "`two_pack_a.md` 3.3"],
    ["With no firmware", "no pack is charged (all charge switches open), or one fixed pack by a default: the bank does not recover from empty on its own. Fails the reason R114 exists", "`charger_bq25756.md` section 7"],
    ["Pack-to-pack current", "discharge side: as A1. Charge side: zero while exactly one switch is closed; if firmware closes two, those two are paralleled on the charger rail as today", "by firmware on the charge side"],
    ["Gain over A1", "the charger can be set for the one pack it faces (full 3.45 A or 6.6 A per pack, exact termination per pack)", "-"],
])
P("**More parts than A1 and it needs firmware to charge at all. Not recommended.** Its one advantage (per-pack charge current) is available in A1 by firmware watching the port currents.")
P("")

# ---- 3.3 B
P("### 3.3 Class B: one ideal-diode-plus-switch controller per pack, with a charge-enable")
P("")
rev01 = [(abs(v) / r) for v, r in ((LM7480["vrev01"][2], SQJA36EP[1]), (LM7480["vrev01"][1], BSC014[0]), (LM7480["vrev01"][0], SQJA36EP[0]))]
rows_iq = []
for n in (2, 4):
    rows_iq.append(f"{n} packs on: +{n * (LM7480['iq'][0] - LM74502['iq'][0]):.0f} uA typ (LM7480x), +{n * (LM7490['iq'][0] - LM74502['iq'][0]):.0f} / {n * (LM7490['iq'][1] - LM74502['iq'][1]):.0f} uA (LM749x0)")
table(["Item", "Class B", "Source"], [
    ["Circuit", "the LM74502 of each stage and port is replaced by an LM7480x (or LM749x0), pack on pin A, common drain. Default: one-way, pack to bus. To charge a pack its diode FET must be forced on", "`lm7480-q1.md` section 3 (orientation X), Figure 10-1 p.19"],
    ["Can the diode FET be forced on?", "LM74800: no. With C floating Q1 is held OFF (p.15). LM749x0: no configuration in the datasheet (p.38). **LM74801 only**: C floating gives \"bi-directional current flow\": one row of Table 9-1 (p.15), no schematic, no figures, and the row is missing from the non-Q1 datasheet. It would need an analogue switch on the C pin (CANDIDATE, no part on file)", "`lm7480-q1.md` section 1, concerns 2, 3"],
    ["Pack-to-pack current, discharge-only mode", f"LM74801 blocks by comparator only: reverse current flows until the FET drop reaches {abs(LM7480['vrev01'][2])} to {abs(LM7480['vrev01'][0])} mV. With the FETs on file that is {rev01[0]:.1f} to {rev01[2]:.1f} A ({rev01[1]:.1f} A typical) before it opens; with a 5 mohm FET 0.26 to 1.28 A. It stays open until the pack is 150 to 200 mV above the bus (body diode meanwhile)", "`lm7480-q1.md` line 239 (p.6, p.14) [calc]"],
    ["Pack-to-pack current, charge-enabled", "every charge-enabled pack is a plain two-way switch: packs enabled together exchange as today. One at a time means the same multiplexing as A2", "-"],
    ["With no firmware", "discharge-only by default, so nothing is charged; or charge-enabled by default, which is today's circuit", "-"],
    ["Standing current", "; ".join(rows_iq) + ". Over the 1 mA line by itself with four packs", "`lm7480-q1.md` p.5; `lm74910-q1.md` p.7; `lm74502.md` p.5 [calc]"],
    ["Conduction loss", f"as today: Q1 regulated at {LM7480['vreg'][1]} mV ({7 * LM7480['vreg'][1]:.0f} mW at 7 A) + Q2 I2R ({49 * BSC014[0]:.0f} to {49 * BSC014[1]:.0f} mW at 7 A)", "`lm7480-q1.md` p.6 [calc]"],
    ["Reversed plug", "survives on pin A (-65 V), FET at 29.2 V; the thermal pad must float, not sit on the ground plane", "`lm7480-q1.md` section 3, concern 13 (p.3, p.4, p.32)"],
    ["Parts and area per pack", f"controller swap (+{CY['WSON-12 3x3'] - CY['SOT-23-THIN 8']:.0f} mm2), an analogue switch on C, one more control line per pack: about +15 mm2. The smallest of all classes", "[calc, rough]"],
    ["8 V to 14.6 V, hot-plug", "runs from 3 V, 10 V of gate drive above 5 V. Hot-plug in discharge-only mode: no inrush into the arriving pack; inrush out of it is limited by nothing", "`lm7480-q1.md` p.5, p.6, concern 10"],
])
P("**Meets D-024 only by firmware (charging), to within 1 to 5 A (discharge-only mode with these FETs), and breaks the idle budget. Rejected.** The ideal-diode-plus-switch controllers in the repo are one-way parts; the single documented two-way mode is too thinly specified to design on.")
P("")

# ---- 3.4 C
P("### 3.4 Class C (RUNNER-UP): keep the two-way switches, keep exchange small by rule")
P("")
close_z = i_loop(PORT_WINDOW_PROP + PORT_CAL, wa0[0])
close_e = i_loop(PORT_WINDOW_PROP + PORT_CAL, waE[0])
close_aa_z = i_loop(PORT_WINDOW_PROP + PORT_CAL, aa0[0])
close_aa_e = i_loop(PORT_WINDOW_PROP + PORT_CAL, aaE[0])
fw_floor = INA186_ZERO_A + ADC_RES_A
fw_thr = 0.2
hw_tol = TLV7022_OFFS / SENSE_V_PER_A + (TLV7022_HYST / 2) / SENSE_V_PER_A + INA186_ZERO_A
hw_nom = 0.3
c_a_ua = (INA186_IQ[0] * K33[0] + TLV7022_IQ[0] * K33[0] + LATCH_IQ[0] * K33[0] + DIV_IQ[0],
          INA186_IQ[1] * K33[1] + TLV7022_IQ[1] * K33[1] + LATCH_IQ[1] * K33[1] + DIV_IQ[1])
cy_c = CY["2512"] + 2 * CY["SOT-23-THIN 8"] + CY["small logic"] + 10 * CY["0402"] + 4 * CY["0603"]
table(["Item", "Class C", "Source"], [
    ["Rule 1: close only inside a voltage window", f"port: arm within {PORT_WINDOW_PROP} V (calibrated; residual {PORT_CAL * 1000:.0f} mV). Current at closing: up to {close_z:.1f} A (bound), {close_e:.1f} A (50 mohm packs), then it decays as the packs equalise. **That equalising current IS one pack charging another.** How much charge moves is NOT ON FILE (no voltage curve)", "`mixed_bank.md` 2.2, 2.3 [calc]"],
    ["Rule 2: open on reverse current, firmware", f"the port amplifier's zero error is +/-{INA186_ZERO_A * 1000:.0f} mA and the ADC resolves {ADC_RES_A * 1000:.0f} mA: floor about {fw_floor * 1000:.0f} mA. A usable threshold is about {fw_thr} A (ASSUMED, twice the floor). Below it an exchange is not seen: up to {fw_thr * 24:.1f} Ah a day in principle, more than one LF-H ({LFH['ah']} Ah)", "`port_switch.md` section 2 [calc]"],
    ["Rule 3: hardware comparator on reverse current", f"one more TLV7022 channel per pack on the amplifier output. Tolerance +/-{hw_tol * 1000:.0f} mA (comparator offset 8 mV and half its 15 mV hysteresis at 100 mV/A, amplifier zero). Set at {hw_nom} A it trips between {(hw_nom - hw_tol) * 1000:.0f} and {(hw_nom + hw_tol) * 1000:.0f} mA. It must be gated by \"charger not delivering\", or it would stop every charge", "`tlv7022.md` p.8; `ina186.md` p.5 [calc]"],
    ["The flaw in rules 2 and 3", "on one shared node, current into a pack is legitimate while the charger runs. During charging the rule can only compare signs (one pack giving while another takes), which needs every pack's current. With loads on and the charger weak, giving and taking at once is normal and cannot be told from exchange", "-"],
    ["A1 / A2 today", "no current sense, no voltage sense, no MCU control (`two_pack_a.md` 3.3). Class C needs, per A pack: a 2 mohm shunt, INA186, comparator, latch, a voltage divider and an ADC input, and a control line. No MCU pin or ADC input is free: a second ADS1115 (0x49) and an expander as well", "`two_pack_a.md` 3.3, 4.1; `gpio_map.md`"],
    ["Parts and area", f"ports: none (firmware, and one comparator channel if rule 3). Per A pack: about 25 parts, {cy_c:.0f} mm2 of courtyard, {cy_c * PACKED:.0f} mm2 placed [calc, rough]", "copy of `port_switch.md` section 11"],
    ["Standing current", f"per A pack +{c_a_ua[0]:.0f} / {c_a_ua[1]:.0f} uA at the battery (amplifier, comparator, latch at 0.333 / 0.417; divider direct); ports unchanged", "`port_switch.md` section 9 [calc]"],
    ["Conduction loss", f"ports unchanged. Each A path gains a 2 mohm shunt: {49 * SHUNT[1]:.0f} mW at 7 A, {100 * SHUNT[1]:.0f} mW at 10 A, and {7 * SHUNT[1]:.0f} mV more sag", "[calc]"],
    ["With no firmware", "ports are open: wings neither give nor take. A1 and A2 are joined by their stages exactly as today unless the new A hardware holds them off, in which case the board cannot start from A with a blank MCU", "`port_switch.md` 4.3"],
    ["Hot-plug, reversed plug", "as today (D-017 and its three windows; port arm rule)", "-"],
    ["Faults", "a wrong reading or a firmware fault closes a switch across any difference: limited by the port trip (9.35 A) on wings, by fuses on A. A tripped pack is fully disconnected and gives nothing until re-armed", "-"],
    ["Pack-to-pack current left", f"at every closing up to {close_z:.1f} A (wing) / {close_aa_z:.1f} A (A to A) on the bound, {close_e:.1f} / {close_aa_e:.1f} A with 50 mohm packs, decaying; then up to {fw_thr} A (firmware) or {hw_nom + hw_tol:.2f} A (comparator) unseen; unbounded during charging", "[calc]"],
])
P("**Meets D-024 only approximately and only by firmware: not zero. It is the cheapest for the ports and not cheap for the A packs.** It is the runner-up because it keeps the circuit that has already been reviewed, and because it can be the wing half of a mixed solution (question 3).")
P("")

# ---- 3.5 D
P("### 3.5 Class D: one pack connected at a time")
P("")
dvdt = I_LOAD_NOW / (C_BUS_UF * 1e-6) / 1000.0        # V per ms
t_1v_us = 1.0 / dvdt * 1000.0
c_need_mf = I_LOAD_NOW * (T_EN_LM74502_MS / 1000.0) / 1.0 * 1000.0
table(["Item", "Class D", "Source"], [
    ["Circuit", "today's switches; firmware (or a hardware interlock) lets one be closed at a time, break before make", "-"],
    ["Pack-to-pack current", "zero, as long as the interlock holds", "-"],
    ["Available current", f"one LF-H: 7 A against {I_LOAD_NOW} A (now) or {I_LOAD_OLD} A (old figure): **the dish and the Pi cannot run together from an A pack.** A 266 wing can give it (PCM 16 A) but the port is limited to 7 A by firmware and the dock pins, with the trip at 9.35 A", "`mixed_bank.md` 1.1, section 3; `GATE1_SUMMARY.md` line 98"],
    ["Charging", "one pack at a time; the charger setting can follow the pack. The bank is charged in turns", "-"],
    ["Switch-over", f"the bus has {C_BUS_UF:.0f} uF. At {I_LOAD_NOW} A it falls {dvdt:.0f} V per ms: 1 V in {t_1v_us:.0f} us. A port's LM74502 needs {T_EN_LM74502_MS} ms before its gate even moves, an A stage 0.14 to 0.77 s. Holding 1 V for {T_EN_LM74502_MS} ms would need {c_need_mf:.0f} mF. **Every switch-over under load is a brown-out** unless the two packs overlap, and an overlap is an exchange", "`battery_input_stage.md` 4.7, 4.8; `lm74502.md` line 130 [calc]"],
    ["With no firmware", "a default pack only", "-"],
    ["Parts", "none on the ports; A stages need MCU control (not there today)", "-"],
])
P("**Meets D-024 fully but fails the load and browns out at every change. Rejected.**")
P("")

# ---- 3.6 E
P("### 3.6 Class E: other classes looked at")
P("")
r_ser = 1.0 / LFH["i_max"] * 1000
table(["Class", "Finding", "Source"], [
    ["Integrated ideal diode or eFuse with reverse blocking, per pack", "the ones on file stop at 5.5 to 6 A and draw 0.4 to 1.4 mA: LM73100 (5.5 A, 426 / 509 uA), TPS25947 (5.5 A, 428 / 610 uA), TPS2663 (6 A, 1.38 mA). TPS1663 has no reverse blocking. None carries 7 to 10 A. They are also one-way, so the charge path question remains", "`lm7310.md` lines 9, 85; `tps25947.md` lines 22, 109; `tps2663.md` lines 12, 168; `tps1663.md` line 8"],
    ["LM5050-1 as the diode controller instead of the LM74700", "no reversed-pack rating, milliamp drain when its input is dead, and \"some small current\" may flow in reverse without tripping. Worse on all three", "`lm5050-1.md` lines 11, 12, 186"],
    ["Schottky diode instead of Dc (charge path)", "simplest, but its drop comes straight off the charge voltage and changes with current, and it dissipates watts. A part would be a CANDIDATE (FSV12100V is on file for another job); not pursued", "`fsv12100v.md`"],
    ["Series resistor or PTC per pack", f"to hold {LFH['i_max']} A at a 1 V difference needs {r_ser:.0f} mohm per loop: {7 * r_ser / 2 / 1000:.1f} V and {49 * r_ser / 2 / 1000:.1f} W lost per pack at 7 A [calc]. Rejected", "-"],
    ["A charger per pack, or a bidirectional converter per pack", "separates the packs completely and gives each its own charge limit and temperature stop. Four power stages instead of one: far outside the board. CANDIDATE only, no part on file", "-"],
    ["Three FETs per pack instead of four (common-drain switch + the two diodes)", "possible on paper for the A packs (no discharge disconnect per pack); the ports need the pair for their trip. Not designed; D-017 would have to be re-derived", "section 2"],
])

# ---------------------------------------------------------------- 4
P("## 4. Comparison")
P("")
table(["", "Today", "A1: two rails, diodes both ways", "A2: diode + switched charge", "B: LM7480x / LM749x0 with charge-enable", "C: rules on the present switches", "D: one pack at a time"], [
    ["Pack-to-pack current left", f"{i_loop(0.5, aa0[1]):.0f} to {i_loop(0.5, aa0[0]):.0f} A at 0.5 V; up to {i_loop(6.6, aa0[0]):.0f} A", f"zero DC; leakage {BSC014_IDSS[0]:.0f} uA (25 C) to {BSC014_IDSS[1]:.0f} uA (125 C max)", "as A1 while firmware closes one charge switch; as today between two closed ones", f"{rev01[0]:.1f} to {rev01[2]:.1f} A before the comparator opens; as today between charge-enabled packs", f"up to {close_z:.1f} A at closing, then up to {fw_thr} to {hw_nom + hw_tol:.2f} A unseen", "zero"],
    ["Meets D-024", "no", "**fully, hardware**", "by firmware on the charge side", "by firmware; to within amps", "to within tenths of an amp, by firmware", "fully, but fails the load"],
    ["With no firmware", "packs exchange", "no exchange; A packs charge", "no exchange; nothing charges", "nothing charges, or today's circuit", "A1 and A2 exchange", "one pack only"],
    ["Parts added per pack", "-", "2 FET + 2 LM74700 + 4 C", "3 FET + LM74700 + LM74502 + passives + control", "controller swap + analogue switch + control", "ports 0; A pack about 25 small parts", "0 (control for A)"],
    ["Area per pack, courtyard / placed", "-", f"{cy_a1:.0f} / {cy_a1 * PACKED:.0f} mm2", f"{cy_a2:.0f} / {cy_a2 * PACKED:.0f} mm2", "about 15 mm2", f"ports 0; A {cy_c:.0f} / {cy_c * PACKED:.0f} mm2", "0"],
    ["Standing current added per connected pack", "-", f"{LM74700['iq'][0]:.0f} / {LM74700['iq'][1]:.0f} uA, or {LM74700['shdn'][0]} / {LM74700['shdn'][1]} uA gated; charger and polymers leave the battery at night", "as A1 + 0.9 / 1.5 uA", f"+{LM7480['iq'][0] - LM74502['iq'][0]:.0f} uA typ or more", f"A pack +{c_a_ua[0]:.0f} / {c_a_ua[1]:.0f} uA", "0"],
    ["Loss added at 7 A / 10 A", "-", f"{mw(7, vdrop_diode(7, rds[0], LM74700['vreg'][1])):.0f} / {mw(10, vdrop_diode(10, rds[0], LM74700['vreg'][1])):.0f} mW typ ({mw(7, vdrop_diode(7, rds[1], LM74700['vreg'][2])):.0f} / {mw(10, vdrop_diode(10, rds[1], LM74700['vreg'][2])):.0f} max)", "as A1", "none", f"A: {49 * SHUNT[1]:.0f} / {100 * SHUNT[1]:.0f} mW (shunt)", "none"],
    ["Hot-plug at any voltage", "inrush", "safe", "safe", "safe into, not out of", "by rule", "safe"],
    ["Reversed plug (D-017)", "three windows; other packs feed the fault", "three windows; other packs cannot feed it", "as A1", "survives on pin A", "as today", "as today"],
    ["Biggest risk", "-", "charger with no battery at night and at start", "firmware must run to charge", "one-row datasheet mode; idle current", "not zero; A packs need new sensing", "brown-out"],
])

# ---------------------------------------------------------------- 5
P("## 5. Recommendation")
P("")
P("**Recommended: class A1.** It is the only class in which no path from pack to pack exists, so it holds with a blank or crashed MCU, at any temperature, at any voltage difference, on hot-plug and when a pack's protection re-closes. It uses a controller already on the board (LM74700-Q1, U1002) in the connection its datasheet draws for OR-ing. It also removes three open items: the mismatched-pack inrush of D-021 item 5, the port arm window as a safety rule, and the other packs feeding a reversed pack inside the D-017 windows; and it takes the charger's polymers off the night-time budget.")
P("")
P("**Runner-up: class C** (rules on the present switches). No power parts on the ports, but the A packs need the sense and control hardware they lack, the result is \"small\", not \"never\", and it depends on firmware.")
P("")
P("**What it costs:** two FETs and two SOT-23 controllers per pack connection (" + f"{cy_a1:.0f} mm2 of courtyard, about {cy_a1 * PACKED:.0f} mm2 placed; about {4 * cy_a1 * PACKED:.0f} mm2 for all four), "
  f"{mw(7, vdrop_diode(7, rds[0], LM74700['vreg'][1])):.0f} mW more loss per pack at 7 A, a re-plumbed charger output, and a charger that restarts every morning.")
P("")
P("**Questions for Adi (plain words):**")
P("")
P(f"1. **Hardware guarantee or rule?** A1 adds two switches and two small chips at each of the four battery connections (about {4 * cy_a1 * PACKED:.0f} mm2 of board in all, about {100 * 4 * cy_a1 * PACKED / BOARD_MM2:.0f} % of the outline). After that no pack can ever push current into another. The cheaper way (C) only keeps it small (a few tenths of an amp, more at the moment a pack is connected) and relies on the software. Which do you want?")
P(f"2. **Packs take turns instead of sharing.** With A1 the fullest pack runs the loads first and the emptiest pack is charged first, until they meet. That is how \"not charging each other\" looks in practice. One LF-H on its own still cannot run the dish and the Pi together ({I_LOAD_NOW} A against 7 A), as today. Is that acceptable?")
P(f"3. **All four connections, or only the two wing docks?** The wings are the packs that arrive at any state of charge and are a different size. Doing only the wings saves about {2 * cy_a1 * PACKED:.0f} mm2, but A1 and A2 would still be joined directly and could still charge each other (they would have to be fitted equally charged).")
P("")

# ---------------------------------------------------------------- 6
P("## 6. Netlist changes the recommendation implies: PROPOSAL, NOT APPLIED")
P("")
P("References are free in the block files as read today (B03: highest used U301, Q304, C305; the second stage of `two_pack_a.md` section 6 takes +20. B04 port 1: highest used U404, Q402, C409; port 2 = +30). The block owner numbers them. Diode FET shown as BSC014N06NS until a part is chosen (section 3.1).")
P("")
table(["Block", "Change", "Refs", "Part / value", "Nets"], [
    ["shared", "add net", "-", "class power-high, 26.0 V, 15 A", "**CHG_BUS**: charger output only. **PK_A1, PK_A2, P1_PK, P2_PK**: one protected node per pack"],
    ["shared", "note", "BAT_BANK", "-", "becomes the discharge rail: cathodes of the four discharge diodes, D301, D302, R501. No pack switch lands on it"],
    ["B1", "move", "JP101.2", "unchanged", "VBAT_SYS -> CHG_BUS. FB divider stays on CHG_BAT"],
    ["B1", "add (to design)", "leakage-return diode on CHG_BUS, as D302", "PMEG10010ELR class", "anode GND, cathode CHG_BUS"],
    ["B3 stage 1", "move", "Q302.D, Q303.S, R306.1", "unchanged", "BAT_BANK -> PK_A1 (the D-017 stage and its bypass now end on the pack node)"],
    ["B3 stage 1", "add discharge diode", "Q305, U302, C306, C307", "BSC014N06NS; LM74700QDBVRQ1 (C2941042, as U1002); 0.1 uF 50 V VCAP to ANODE; 0.1 uF 50 V", "Q305 S = PK_A1, D = BAT_BANK; U302 ANODE = PK_A1, CATHODE = BAT_BANK, GATE = Q305.G, EN = VLOAD (or ANODE: section 3.1)"],
    ["B3 stage 1", "add charge diode", "Q306, U303, C308, C309", "same parts", "Q306 S = CHG_BUS, D = PK_A1; U303 ANODE = CHG_BUS, CATHODE = PK_A1, GATE = Q306.G, EN = ANODE"],
    ["B3 stage 2 (`two_pack_a.md` section 6)", "as stage 1", "Q322.D, Q323.S, R326.1 -> PK_A2; add Q325, U322, C326, C327 (discharge); Q326, U323, C328, C329 (charge)", "same parts", "PK_A2, BAT_BANK, CHG_BUS"],
    ["B3", "add test points", "one per PKn, one on CHG_BUS", "-", "bench tests of section 7"],
    ["B4 port 1", "move", "R401.1, R402.1", "unchanged", "BAT_BANK -> P1_PK (the shunt stays on the board side of the FET pair, so the INA186 still reads both directions)"],
    ["B4 port 1", "move (needs `port_switch.md` re-run)", "U401.5 (VS), C401.2, C402.1", "unchanged", "P1_SH -> P1_PORT: supply from the pack side as on the A stage, because P1_PK is dead at night until the port is on"],
    ["B4 port 1", "add discharge diode", "Q403, U405, C410, C411", "as B3", "Q403 S = P1_PK, D = BAT_BANK; U405 ANODE = P1_PK, CATHODE = BAT_BANK"],
    ["B4 port 1", "add charge diode", "Q404, U406, C412, C413", "as B3", "Q404 S = CHG_BUS, D = P1_PK; U406 ANODE = CHG_BUS, CATHODE = P1_PK"],
    ["B4 port 2", "as port 1", "R431.1, R432.1 -> P2_PK; U431.5, C431.2, C432.1 -> P2_PORT; add Q433, U435, C440, C441; Q434, U436, C442, C443", "same parts", "P2_PK, BAT_BANK, CHG_BUS"],
    ["B4", "optional", "copy of Q303 / R303 / R306 / R307 per port", "as B3", "P1_PK -> P1_PORT: lets the charger wake a wing in cut-off"],
    ["B4 firmware", "rule change", "-", "-", "the 0.1 V arm window is no longer a safety rule; keep pack detection and the current limits"],
    ["B5 firmware", "rule change", "U501", "-", "INA228 reads discharge only; charge current from the BQ25756 ADC and the port shunts; charger settings re-written at every dawn"],
])

# ---------------------------------------------------------------- 7
P("## 7. Bench tests that must confirm it")
P("")
for s in [
    "**T1 Blocking, static.** Two supplies as packs on two connections, 0.1 V to 6.6 V apart, charger off: current into the lower one under 10 uA at 25 C, and again at 70 C. Repeat for every pair of connections (six pairs).",
    "**T2 Blocking, dynamic.** Lower pack carrying 7 A; step the other pack's switch closed 2 V higher: capture the reverse pulse in the lower pack's diode (expected under 1 us).",
    "**T3 Charger with no battery on its output.** BQ25756 starting into CHG_BUS with every Dc blocked (packs above the rail), and with one pack at 8 V: does it reach regulation, in which state, how long. No-firmware case first.",
    "**T4 Charger daily restart.** Remove and restore PV: registers after restart, time to charging, behaviour with firmware absent.",
    "**T5 Charge split.** Two and four packs at different voltages: all charger current enters the lowest pack first; no pack shows discharge current while another shows charge current with loads off. Charge voltage at the pack terminals against the charger setting.",
    "**T6 Loads above charger current.** Dish + Pi on with weak PV: fullest pack makes up the difference, emptiest still charges, no reverse current in any Dd.",
    "**T7 Discharge hand-over.** Fullest pack's protection or fuse opens under 8 A: bus dip and recovery time as the next pack takes over.",
    "**T8 Reversed pack.** Bench tests B1, B2, B7 of `battery_input_stage.md` on every stage with the diodes fitted; B2 with a second pack on the board: no current from the good pack. Charger rail voltage during B2 inside a D-017 window.",
    "**T9 Pack re-closing from cut-off.** A pack at 8 V (and a 266 at 9.2 V) on a board with full packs and no PV: no current into it. With PV: it is lifted by the charger only.",
    "**T10 Docking in daylight.** Wing at 12 V docked with the charger rail at 14.2 V: pulse from the 231 uF into the wing against the 9.35 A port trip.",
    "**T11 Standing current.** Night-time battery current with Dd enabled and with Dd gated by VLOAD; wake-up of a gated Dd under a 0 to 8 A load step (bus dip).",
    "**T12 Diode stability.** Dd and Dc gate voltage at 10 mA, 100 mA and 1 A with the chosen FET (regulation with a low-resistance FET at light load).",
    "**T13 Single faults.** Dd shorted, Dc shorted, gate held low: confirm the symptoms of section 3.1 and that firmware can flag them.",
    "**T14 Port trip.** Section 12 of `port_switch.md` repeated with the controller supplied from the port side.",
]:
    P(f"- {s}")
P("")

# ---------------------------------------------------------------- 8
P("## 8. Not settled here")
P("")
for s in [
    "**BQ25756 with its output isolated from the packs** (start with no battery, trickle current value, power-on defaults each dawn, termination and recharge against a rail that floats above the packs): the datasheet note has no battery-absent description (`bq25756.md` line 530). Bench T3, T4. If it fails, the fallback is a small keep-alive from one pack to CHG_BUS, which is itself a pack-to-rail path and would need a current limit.",
    "**FET for the diode positions.** TI's rule points to 3 to 7 mohm; none is chosen. Gate threshold against the LM74700's light-load regulation (`lm74700-q1.md` line 174) not checked for the BSC014N06NS.",
    "**D-017 with the diodes behind it:** the three windows, the leakage-return diode, and the charger rail going negative through Dc's body diode are argued here, not calculated. `battery_input_stage.md` 4.3, 4.9 and section 5 need a re-run and an independent critic.",
    "**Ports with the controller supplied from the port side:** `port_switch.md` sections 5.1, 6, 7 and 9 need a re-run (clamp voltages, turn-on stress, standing drain from the wing).",
    "**Capacitance on BAT_BANK** after the 231 uF moves to CHG_BUS (all four polymers and the 10 uF parts are on CHG_OUT / CHG_BAT, `B01_charger.yaml` lines 267, 272): what is left for load steps is not counted here (`battery_side.md` section 6).",
    "**Negative-going clamps** on CHG_BUS and each PKn.",
    "**Pack data** (internal resistance, voltage against charge, protection thresholds, delays and release): NOT ON FILE. Every current in section 1 is a bound or an indication. A1 does not depend on them; class C does.",
    "**Sharing among packs of different size through diodes** (4.5 Ah LF-H against 6.6 Ah 266): by voltage, so by state of charge; no curve on file to number it.",
    "**Price** of the FETs; stock on the day. Whether the 6-pin DBV package (VCAP beside GND, `lm74700-q1.md` line 26) or the 8-pin DDF is the better choice at 14.6 V is left to the block owner.",
    "**Placement:** 32 more parts on a board whose first strict packing pass was on a larger rectangle; not packed. The layout worker's modules were not read or changed.",
    "**Schedule:** this is a change to B1, B3, B4 and the firmware rules before Gate 1 (2 Dec). Gate 1 is at risk until Adi answers section 5.",
]:
    P(f"- {s}")
P("")

(pathlib.Path(__file__).with_suffix(".md")).write_text("\n".join(out) + "\n")
print("\n".join(out))
