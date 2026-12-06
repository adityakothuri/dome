#!/usr/bin/env python3
"""Low-voltage corner after D-018 (battery A = PR-CU-R567, cut-off 8 V): what every block does between the minimum bus
voltage its own calc assumed and the new lowest board voltage. Output: state/calcs/low_voltage.md

Nothing here is a new design value. Every constant is quoted from another calc (.md in this folder), a file in
state/datasheets/ (which carries the datasheet page) or state/SPEC.md, and named where it is used. [calc] = arithmetic
done here. Requirements touched: PWR-009, PWR-033, PRT-003, PRT-009 (none is marked passing by this file).
"""
import pathlib
import re

HERE = pathlib.Path(__file__).parent
out = []
P = out.append


def table(head, rows):
    P("| " + " | ".join(head) + " |")
    P("|" + "---|" * len(head))
    for r in rows:
        P("| " + " | ".join(str(c) for c in r) + " |")
    P("")


# ---------------------------------------------------------------- inputs quoted from battery_side.md (re-read from the file, so a stale copy fails loudly)
bs = (HERE / "battery_side.md").read_text()
m = re.search(r"VBAT_SYS is ([\d.]+) to ([\d.]+) V\*\*", bs)
assert m, "battery_side.md: lowest board input line not found"
V_BOARD_LO, V_BOARD_HI = float(m.group(1)), float(m.group(2))          # battery_side.md section 5: pack at cut-off, 7 A flowing
m = re.search(r"\*\*Pack-to-bus drop at 7 A: \d+ to \d+ mV\*\* \(([\d.]+) to ([\d.]+) mohm", bs)
assert m, "battery_side.md: path resistance line not found"
R_PATH = (float(m.group(1)) * 1e-3, float(m.group(2)) * 1e-3)            # pack terminals to VBAT_SYS, without board copper
V_CUT = 8.0                 # the lowest pack cut-off on the bus: A1 / A2 LF-H "set at >= 8 V" (D-018 line 184, vendor page, no tolerance, no delay). 6 Dec 2026 (D-082): the docks (product 266) cut off at 8.88 to 9.52 V (PCM 5175 sheet, batteryspace_266.md), above it, so the A packs set this corner
I_PACK = 7.0                # D-018: 7 A protection + 7 A polyswitch
OLD_PACK_CUT, OLD_BOARD_MIN = 9.2, 8.8      # previous design input (D-015) and battery_input_stage.py VB_BOARD_MIN
FUSE_HOT = 10 * (110.0 - 0.15 * (85 + 40.0)) / 100.0   # battery_side.md 1.1: 10 A LP MINI re-rated at 85 C [curve]: 9.12 A
FUSE_110 = 1.10 * FUSE_HOT                              # the fuse must hold this for 100 h (0891 table, battery_side.md 1.1)

# ---------------------------------------------------------------- per-block figures (source after each)
# B12 Starlink boost: boost_lm5123.md
SL_P, SL_ETA = 66.0, 0.90                   # section 0: 66 W out, 90 % sizing efficiency (ASSUMED there)
SL_VMIN, SL_VSURV = 10.5, 9.2               # section 0: design minimum, survival case
SL_UV_OFF = (8.77, 9.23, 9.82)              # section 10 table: LM74910 UVLO ladder, switch opens (falling), at the switch, min / typ / max
SL_UV_ON = (9.63, 10.06, 10.79)             # same table: switch may close (rising)
SL_UV_HYS_TYP = 0.84                        # section 10: hysteresis fixed by the part at 0.6 / 0.55, typical
SL_BRK = (9.5, 12.0, 14.7)                  # section 12: timed circuit breaker min / typ / max (A)
SL_BRK_T = (0.69e-3, 0.99e-3, 1.61e-3)      # section 12: breaker time
SL_RETRY = 1.54                             # section 12: auto-retry after 1.54 s
SL_ILIM_MIN, SL_PK_92 = 10.69, 9.66         # section 5: LM5123 peak current limit minimum; worst-case needed peak at 9.2 V
SL_VSUP_MIN = 7.8                           # section 14: minimum supply for 30 V at DMAX 75 % (datasheet eq. 13)
SL_VOUT = 30.0
# B10 Pi buck: pi_rail.md, tps56837.md
PI_VSET, PI_I = 5.16, 5.0                   # pi_rail.md change list item 1: 5.160 V nominal set point; 5 A (SPEC 1.1)
PI_ETA = {12.0: 0.96, 8.0: 0.97}            # pi_rail.md section 11: Figure 7-2 (p.21) 96 % at 12 V in, 97 % on the 8 V curve (TI EVM, 5.0 V 5 A)
PI_DUTY_FOLD, PI_DUTY_MAX = 0.62, 0.98      # tps56837.md section 8 "Large duty" (p.16): frequency may drop above 62 % duty; up to 98 % supported
PI_UVLO_OFF = (3.5, 3.65, 3.8)              # tps56837.md section 5 (p.5): VIN UVLO shut-down
PI_UVLO_ON = (4.0, 4.2, 4.4)                # same table: wake-up
# B7 always-on: always_on.md
AON_OFF = (6.65, 7.01, 7.33)                # section 7 table: LM5163 EN/UVLO divider, turn-off (falling), at the OR node
AON_ON = (7.15, 7.51, 7.89)                 # same table: turn-on (rising)
AON_VF_USED = 0.60                          # section 7: "9.2 V - 0.60 V = 8.60 V": the diode drop that calc uses (PMEG10010ELR 0.60 V max at 150 mA, section 1)
AON_VIN_MIN = 6.0                           # lm5163.md (p.4) recommended minimum input, as always_on.py VIN_MIN_OP
AON_HYS_MIN = 0.05                          # section 7: hysteresis "could be as little as 50 mV" with the threshold limits as printed
# B4 ports and B6 / B3 controllers: lm74502.md section 5 (p.5)
LM502_VS_MIN, LM502_POR_F = 4.0, (2.2, 2.8, 3.1)
PORT_TRIP_MIN = 9.35                        # port_switch.md section 3: lowest hardware trip
# B13 spares: tps1663.md section 5 (p.8)
SP_VIN_MIN = 4.5
SP_LIM_MAX = 3.66                           # B13_spares.yaml SP1_OUT note, as battery_side.py SP_LIM
# B3 battery input stage: battery_input_stage.py constants (lm74502.md p.5; B03_hub.yaml)
EN_R_MAX, EN_F_MAX, EN_SINK_MAX = 1.32, 1.235, 5e-6
R305, R308, R309, R313, RTOL = 220e3, 220e3, 220e3, 10e3, 0.01
C304, C304_TOL = 4.7e-6, 0.10
R303_HI = 4.7e3 * 1.01 + 10.0               # battery_input_stage.py: R303 +1 % + Q303 on-resistance (10 ohm, bss84l.md as used there)
I_FIX = 65e-6 + 14.6 / (440e3 + 220e3)      # battery_input_stage.py I_FIX: controller IQ max + enable network
ICP = (162e-6, 300e-6, 600e-6)              # lm74502.md p.5 charge pump source current
POR_F_MAX = 3.1
D305_TYP_85 = 1.0e-6                        # idle_budget.py D302_TYP[85]: PMEG10010ELR about 1 uA typ at 85 C [curve]; no maximum in the sheet
BIS_LEADS_HOT, BIS_CONTACT, BIS_FUSE_HOT = 15.3e-3, 20e-3, 9.7e-3   # battery_side.md section 5 table, high column: leads, two contacts, fuse at rated current
# B1 charger: bq25756.md 5.3 (p.9, p.23, p.42), charger_bq25756.md
LOWV = {"code 1 (TI's LiFePO4 setting, p.25)": (0.52, 0.55, 0.58), "code 2 (default per Table 6-3, p.23)": (0.643, 0.667, 0.690),
        "code 3 (default per the register table, p.42)": (0.690, 0.717, 0.738)}
V_HOLD, V_ABS = 13.5, 14.2                  # charger_bq25756.md section 1 (rounded targets: hold, absorb)
K_ICHG, R_ICHG_NOW = (48.0, 50.0, 52.0), 16.5e3    # bq25756.md 5.2 (p.8); B01_charger.yaml R114
PRECHG_FRAC, PRECHG_TMR = 0.20, (1.7, 2.0, 2.3)    # bq25756.md 5.2 (p.24): 20 % of the ICHG pin ceiling; 5.3 (p.14, p.26): fixed 2 h precharge timer
# firmware thresholds: SPEC.md section 1.5 table (lines "< 10% or < 12.0 V on load" and "< 11.0 V")
FW_WARN, FW_CUT = 12.0, 11.0
SHUNT_HI = 1e-3 * (1 + 0.01 + 75e-6 * 60)   # battery_side.md section 5: shunt high value

P("# Low-voltage corner: every block between its assumed minimum and the new lowest board voltage (D-018)\n")
P("Generated by `state/calcs/low_voltage.py`. New file (2026-11-30). It does not change any block calc: it quotes their thresholds and re-does only the arithmetic that depends on the bus voltage. "
  "[calc] = arithmetic done here. Everything is on paper; nothing is measured.\n")
P("## Changes in this revision\n")
P("1. First issue. Reason: DECISIONS.md D-018 item 6. Battery A is now the PR-CU-R567 with an 8 V cut-off (was 9.2 V), so the board can see a lower input than any block calc assumed.")
P(f"2. Design input taken from `battery_side.md` section 5 (read from the file by this script): **lowest board input {V_BOARD_LO:.2f} to {V_BOARD_HI:.2f} V** with the pack at its {V_CUT:.0f} V cut-off and {I_PACK:.0f} A flowing "
  f"(was 8.77 to 8.97 V); {V_CUT:.1f} V with no current. Board copper is not in it (no layout).\n")

# ================================================================ 1. the new corner
P("## 1. The corner\n")
table(["Quantity", "Was (D-015 pack)", "Now (D-018 pack)", "Source"], [
    ["Pack cut-off (cell side)", f"{OLD_PACK_CUT} V", f"{V_CUT:.1f} V (A packs, LF-H vendor page; tolerance and delay NOT FOUND; docks 8.88 to 9.52 V, D-082)", "DECISIONS.md D-018, D-082"],
    ["Pack current limit", "7.3 A (12 A protection)", f"{I_PACK:.0f} A protection + {I_PACK:.0f} A polyswitch", "DECISIONS.md D-018"],
    ["Pack terminals to VBAT_SYS", "31.1 to 59.2 mohm", f"{R_PATH[0] * 1e3:.1f} to {R_PATH[1] * 1e3:.1f} mohm", "`battery_side.md` section 5"],
    ["VBAT_SYS at full pack current, pack at cut-off", "8.77 to 8.97 V", f"**{V_BOARD_LO:.2f} to {V_BOARD_HI:.2f} V**", "`battery_side.md` section 5"],
    ["Wing packs (docks)", "same pack as A, 9.2 V", "LF-H1P6S4R2WRH-V1, cut-off \"set at >= 8 V\"", "DECISIONS.md D-018"],
])
P(f"The bus can therefore sit anywhere down to about {V_BOARD_LO:.1f} V before a pack disconnects itself. Firmware is meant to open the loads at {FW_CUT:.1f} V (section 4); "
  "this file is about what the hardware does when firmware is not in charge (hung MCU, force-on jumpers JP601 / JP1001, a brown-out during a load step).\n")

# ================================================================ 2. block by block
P("## 2. Block by block\n")


def pi_in(v, eta):
    return PI_VSET * PI_I / eta / v


def sl_in(v):
    return SL_P / (SL_ETA * v)


# B3 input stage arithmetic (same model as battery_input_stage.py: Thevenin of R305 + R308 into R309, EN pin behind R313)
rs_w, r9_w = (R305 + R308) * (1 + RTOL), R309 * (1 - RTOL)          # the corner that needs the highest pack voltage


def bis_pmin(vth, ileak=0.0):
    node = vth + EN_SINK_MAX * R313
    return node * (rs_w + r9_w) / r9_w + rs_w * (EN_SINK_MAX + ileak)


def bis_leak_ok(vp, vth):
    return (vp - bis_pmin(vth)) / rs_w


def bis_ton(vp):
    import math
    rth = rs_w * r9_w / (rs_w + r9_w)
    vinf = vp * r9_w / (rs_w + r9_w) - EN_SINK_MAX * rth
    node = EN_R_MAX + EN_SINK_MAX * R313
    return rth * C304 * (1 + C304_TOL) * math.log(vinf / (vinf - node))


en_rise, en_rise_hot = bis_pmin(EN_R_MAX), bis_pmin(EN_R_MAX, D305_TYP_85)
en_fall, en_fall_hot = bis_pmin(EN_F_MAX), bis_pmin(EN_F_MAX, D305_TYP_85)
bata_f_lo = V_CUT - I_PACK * (BIS_LEADS_HOT + BIS_CONTACT + BIS_FUSE_HOT)
assert abs(en_rise - 6.39) < 0.02, en_rise          # battery_input_stage.md 4.1b prints 6.39 V for the same corner: model check
k_pump = lambda vb, icp: ((vb - POR_F_MAX) / R303_HI - I_FIX) / icp
assert abs(k_pump(9.2, ICP[2]) - 2.0) < 0.06 and abs(k_pump(9.2, ICP[1]) - 4.0) < 0.1   # battery_input_stage.md 4.2a prints 2.0 and 4.0 at 9.2 V

aon_off_bus = (AON_OFF[0], AON_OFF[2] + AON_VF_USED)
aon_on_bus = (AON_ON[0], AON_ON[2] + AON_VF_USED)
v_fold = PI_VSET / PI_DUTY_FOLD
lowv_rows = []
for nm, fr in LOWV.items():
    lowv_rows.append([nm, f"{fr[0] * 100:.1f} / {fr[1] * 100:.1f} / {fr[2] * 100:.1f} %", f"{fr[0] * V_HOLD:.2f} to {fr[2] * V_HOLD:.2f} V", f"{fr[0] * V_ABS:.2f} to {fr[2] * V_ABS:.2f} V",
                      "below the 8 V cut-off: never in precharge" if fr[2] * V_ABS < V_CUT else
                      ("overlaps the 8 V cut-off at its top" if fr[0] * V_HOLD < V_CUT else f"pack between {V_CUT:.0f} V and this level is precharged")])
iprech = [K_ICHG[k] / (R_ICHG_NOW * (1.01, 1, 0.99)[k]) * 1e3 * PRECHG_FRAC for k in range(3)]

rows = [
    ["B12 Starlink boost (`boost_lm5123.md`)", f"{SL_VMIN} V design, {SL_VSURV} V survival",
     f"**Yes, first of all blocks.** LM74910 UVLO ladder opens the input switch at {SL_UV_OFF[0]} / {SL_UV_OFF[1]} / {SL_UV_OFF[2]} V falling (section 10), closes again at {SL_UV_ON[0]} / {SL_UV_ON[1]} / {SL_UV_ON[2]} V. "
     f"The boost never sees less than {SL_UV_OFF[0]} V",
     f"Input current rises as the bus falls (constant power): {sl_in(SL_VSURV):.2f} A at {SL_VSURV} V, **{sl_in(SL_UV_OFF[0]):.2f} A at {SL_UV_OFF[0]} V** (the last point before the switch opens). "
     "Possible on / off cycling at the threshold (section 3.2)"],
    ["B10 Pi buck TPS56837 (`pi_rail.md`)", f"{SL_VSURV} V (duty 57 %, fixed 500 kHz)",
     f"**No.** VIN UVLO shut-down is {PI_UVLO_OFF[0]} / {PI_UVLO_OFF[1]} / {PI_UVLO_OFF[2]} V (`tps56837.md` p.5); EN is MCU-driven (or forced by JP1001). It runs until firmware or the pack stops it",
     f"Stays in regulation (duty {PI_VSET / V_BOARD_LO * 100:.0f} % at {V_BOARD_LO:.2f} V; up to {PI_DUTY_MAX * 100:.0f} % supported, p.16), but **below {v_fold:.2f} V the duty passes {PI_DUTY_FOLD * 100:.0f} % and the part may lower its switching frequency** (p.16): "
     f"ripple and inductor peak in that mode are not in `pi_rail.md` and the datasheet gives no frequency-against-duty figure (NOT FOUND). Input current {pi_in(V_BOARD_LO, PI_ETA[8.0]):.2f} A at {V_BOARD_LO:.2f} V and 5 A (was {pi_in(9.2, 0.96):.2f} A at 9.2 V)"],
    ["B7 always-on 3.3 V, LM5163 (`always_on.md`)", "9.2 V at the pack, 8.60 V at the regulator (0.60 V diode)",
     f"**Yes, and now inside the working range.** EN / UVLO divider at the OR node: off {AON_OFF[0]} / {AON_OFF[1]} / {AON_OFF[2]} V, on {AON_ON[0]} / {AON_ON[1]} / {AON_ON[2]} V (section 7). "
     f"Referred to the bus with the diode drop between 0 and the {AON_VF_USED:.2f} V that calc uses: **off anywhere from {aon_off_bus[0]:.2f} to {aon_off_bus[1]:.2f} V, on from {aon_on_bus[0]:.2f} to {aon_on_bus[1]:.2f} V**",
     f"The rail can drop out at up to {aon_off_bus[1]:.2f} V on the bus: above the {V_BOARD_LO:.2f} V full-current minimum and only {V_CUT - aon_off_bus[1]:.2f} V under the pack's {V_CUT:.0f} V cut-off. "
     f"Restart can need {aon_on_bus[1]:.2f} V: more than a pack resting just above its cut-off gives. Section 3.3"],
    ["B4 dock ports (`port_switch.md`)", "9.2 V (text and sense ranges)",
     f"**No.** LM74502 operates from {LM502_VS_MIN:.0f} V (POR falling {LM502_POR_F[0]} / {LM502_POR_F[1]} / {LM502_POR_F[2]} V, `lm74502.md` p.5); the sense parts run from the 3.3 V rail. "
     "A port opens only on a trip, a firmware command, or the 3.3 V supervisor (2.9 V) when the always-on rail goes",
     f"Nothing new: gate drive, sense ranges and the {PORT_TRIP_MIN} A minimum trip do not depend on the bus voltage. The port voltage divider reads {V_BOARD_LO / (215 + 215 + 66.5) * 66.5:.2f} V at {V_BOARD_LO:.2f} V (1.955 V at 14.6 V, section 8) [calc]"],
    ["B13 spare outputs TPS16630 (`spares.md`)", "9.2 V", f"**No.** Operating input from {SP_VIN_MIN} V (`tps1663.md` p.8); the UVLO pin is tied to IN, so there is no set undervoltage level",
     f"Output follows the bus: the load sees {V_BOARD_LO:.1f} V instead of 9.2 V. Current limit unchanged ({SP_LIM_MAX} A highest). What the spare loads do at {V_BOARD_LO:.1f} V depends on the loads (not defined)"],
    ["B3 battery A input stage (`battery_input_stage.md`)", f"{OLD_PACK_CUT} V pack, {OLD_BOARD_MIN} V at the board",
     f"**No on typical figures.** Enable through the plug loop needs BATA_F >= {en_rise:.2f} V to switch on and >= {en_fall:.2f} V to stay on (worst resistors, 5 uA sink, no diode leakage) [calc, same model as 4.1b]",
     f"Margins shrink: on at {V_CUT:.1f} V rest {V_CUT - en_rise:.2f} V (was {OLD_BOARD_MIN - en_rise:.2f} V at 8.8 V); stay-on at 7 A with BATA_F {bata_f_lo:.2f} V: {bata_f_lo - en_fall:.2f} V. "
     f"Tolerated D305 leakage: {bis_leak_ok(V_CUT, EN_R_MAX) * 1e6:.1f} uA to switch on at {V_CUT:.0f} V (was 5.4 uA at 8.8 V), {bis_leak_ok(bata_f_lo, EN_F_MAX) * 1e6:.1f} uA to stay on at 7 A; the 85 C typical is {D305_TYP_85 * 1e6:.0f} uA and no maximum exists. Section 3.4"],
    ["B6 load disconnect LM74502 U601", "9.2 V", f"**No.** VS operating minimum {LM502_VS_MIN:.0f} V", "None. It opens when LOAD_EN falls: firmware, or the MCU pin going high-impedance when the 3.3 V rail drops (pull-down R601)"],
    ["B1 charger BQ25756 (`charger_bq25756.md`)", "9.2 V (ripple table only)",
     "Not a drop-out: the charger changes mode. Below VBAT_LOWV it charges at the precharge current, not the fast-charge current (`bq25756.md` 5.3)",
     f"With the 8 V cut-off a recovering pack spends longer under VBAT_LOWV (table below): precharge is 20 % of the ICHG pin ceiling = {iprech[0]:.2f} / {iprech[1]:.2f} / {iprech[2]:.2f} A with the present {R_ICHG_NOW / 1e3:g} k, "
     f"and a fixed {PRECHG_TMR[1]:.0f} h timer ({PRECHG_TMR[0]} to {PRECHG_TMR[2]} h) runs. Section 3.5"],
]
table(["Block (calc)", "Minimum bus voltage its calc assumed", "Does it drop out by its own undervoltage threshold above the new minimum?", f"What happens between its assumed minimum and {V_BOARD_LO:.2f} V"], rows)

P("**Order of events as the bus falls with no firmware action** [calc from the rows above]:\n")
ev = [
    (f"{FW_WARN:.1f} V", "firmware: Pi warned, 5 V cut after 60 s (SPEC 1.5)", "firmware only"),
    (f"{FW_CUT:.1f} V", "firmware: load disconnect opened (SPEC 1.5)", "firmware only"),
    (f"{SL_UV_OFF[2]} to {SL_UV_OFF[0]} V", "Starlink input switch opens (LM74910 UVLO)", "hardware"),
    (f"{v_fold:.2f} V", f"Pi buck duty passes {PI_DUTY_FOLD * 100:.0f} %: frequency may fold back; still regulating", "hardware, not a drop-out"),
    (f"{V_CUT:.1f} V at the cells = {V_BOARD_LO:.2f} to {V_CUT:.2f} V on the bus", "pack A protection disconnects the pack (vendor figure)", "the pack"),
    (f"{aon_off_bus[1]:.2f} to {aon_off_bus[0]:.2f} V", "always-on 3.3 V rail turns off: MCU off, every enable falls through its pull-down, both port latches are cleared by the supervisor", "hardware; **overlaps the line above**"),
    (f"{PI_UVLO_OFF[2]} to {PI_UVLO_OFF[0]} V", "Pi buck UVLO; LM74502 controllers below 4 V", "hardware, never reached with a pack on the bus"),
]
table(["Bus voltage", "Event", "By"], ev)
P(f"The only hardware undervoltage cut between the firmware's {FW_CUT:.0f} V and the pack's own cut-off is the Starlink's. The Pi rail, the spare outputs and the dock ports stay on down to the pack's cut-off "
  "unless firmware (or the always-on rail dropping) stops them. That was already so with the 9.2 V pack; the range in which it applies is now 1.2 V longer.\n")

# ================================================================ 3. what misbehaves
P("## 3. Anything that misbehaves rather than dropping out cleanly\n")
P("### 3.1 Input current against voltage (constant-power loads)\n")
P(f"Boost: 66 W out at {SL_ETA * 100:.0f} % (the sizing efficiency of `boost_lm5123.md`, ASSUMED there). Pi buck: {PI_VSET} V x {PI_I:.0f} A at 96 % above 9 V and 97 % at 8.3 V and below "
  "(`pi_rail.md` section 11: TI's 12 V and 8 V curves; nothing in between). Limits: pack A "
  f"{I_PACK:.0f} A (D-018); F301 10 A re-rated at 85 C = {FUSE_HOT:.2f} A, must hold {FUSE_110:.1f} A (`battery_side.md` 1.1); Starlink breaker {SL_BRK[0]} / {SL_BRK[1]} / {SL_BRK[2]} A (`boost_lm5123.md` section 12).\n")
rows = []
for v, note in ((12.8, "nominal"), (FW_CUT, "firmware load cut"), (SL_VMIN, "boost design minimum"), (SL_VSURV, "old pack cut-off; boost survival case"),
                (SL_UV_OFF[0], "lowest voltage at which the Starlink switch can still be closed"), (v_fold, "Pi buck 62 % duty"),
                (V_BOARD_HI, "new minimum, best case"), (V_BOARD_LO, "new minimum, worst case")):
    eta = 0.96 if v > 9.0 else 0.97
    ip = pi_in(v, eta)
    boost_on = v >= SL_UV_OFF[0]
    ib = sl_in(v)
    tot = ip + (ib if boost_on else 0.0)
    rows.append([f"{v:.2f} V ({note})", f"{ib:.2f} A" + ("" if boost_on else " (hypothetical: the switch is open below 8.77 V)"), f"{ib / SL_BRK[0] * 100:.0f} %", f"{ip:.2f} A",
                 f"{tot:.2f} A", f"{tot / I_PACK * 100:.0f} %", f"{tot / FUSE_HOT * 100:.0f} %"])
table(["Bus voltage", "Boost input for 66 W", "Of the breaker minimum (9.5 A)", "Pi buck input at 5 A", "Sum actually drawn (boost counted only where its switch can be closed)",
       f"Of pack A's {I_PACK:.0f} A", f"Of the hot 10 A fuse ({FUSE_HOT:.2f} A)"], rows)
i_877 = sl_in(SL_UV_OFF[0])
pk_877 = i_877 + (SL_PK_92 - sl_in(SL_VSURV)) * (SL_UV_OFF[0] * (1 - SL_UV_OFF[0] / SL_VOUT)) / (SL_VSURV * (1 - SL_VSURV / SL_VOUT))
v_a_alone = SL_P / (SL_ETA * I_PACK)
r_neg = SL_UV_OFF[0] ** 2 / (SL_P / SL_ETA)
P(f"- **Boost at the lowest voltage it can run at ({SL_UV_OFF[0]} V): {i_877:.2f} A, {i_877 / SL_BRK[0] * 100:.0f} % of the breaker minimum ({SL_BRK[0] / i_877:.2f} x; was 1.19 x at 9.2 V).** "
  f"Peak inductor current there about {pk_877:.1f} A against the {SL_ILIM_MIN} A minimum limit ({SL_ILIM_MIN / pk_877:.2f} x; 1.11 x at 9.2 V) "
  f"[calc: average from 66 W / 90 %, ripple half of `boost_lm5123.md`'s 9.2 V worst case scaled by VIN x D; an estimate, not a re-run of that calc]. Both still pass, thinner.")
P(f"- **At the new minimum the boost is already off.** If it were not, it would ask for {sl_in(V_BOARD_LO):.2f} A at {V_BOARD_LO:.2f} V: {sl_in(V_BOARD_LO) / SL_BRK[0] * 100:.0f} % of the breaker minimum and "
  f"{sl_in(V_BOARD_LO) / FUSE_HOT * 100:.0f} % of the hot fuse, and {V_BOARD_LO:.2f} V is under the {SL_VSUP_MIN} V the LM5123 needs to hold 30 V (`boost_lm5123.md` section 14). "
  f"The UVLO ladder ({SL_UV_OFF[0]} V minimum) is what keeps the boost out of that region; it is the one hardware item this corner depends on.")
P(f"- **No runaway.** A constant-power load on a resistive source collapses only if the source resistance exceeds V^2 / P = {r_neg:.2f} ohm at {SL_UV_OFF[0]} V [calc]; the pack path is "
  f"{R_PATH[1] * 1e3:.0f} mohm plus the pack's internal resistance (NOT FOUND), a factor of about {r_neg / R_PATH[1]:.0f} away.")
P(f"- **Battery A alone cannot feed the Starlink below {v_a_alone:.1f} V** ({SL_P:.0f} W / {SL_ETA * 100:.0f} % / {I_PACK:.0f} A): under that the boost alone asks for more than the pack's {I_PACK:.0f} A. "
  f"With the Pi at 5 A as well the sum passes {I_PACK:.0f} A at any bus voltage below {(SL_P / SL_ETA + PI_VSET * PI_I / 0.96) / I_PACK:.1f} V, i.e. always. "
  "R-009 (firmware must not run both from A alone) stands; what acts if firmware does not is the pack's protection (delay NOT FOUND) and then F301.")
P(f"- Pi buck alone: {pi_in(V_BOARD_LO, 0.97):.2f} A at the new minimum, {pi_in(V_BOARD_LO, 0.97) / pi_in(9.2, 0.96) * 100 - 100:.0f} % more than at 9.2 V, {pi_in(V_BOARD_LO, 0.97) / I_PACK * 100:.0f} % of the pack limit. No limit is approached.\n")

P("### 3.2 Starlink switch: on / off cycling at the undervoltage threshold\n")
reb = [i_877 * r for r in R_PATH]
P(f"When the switch opens at its threshold the bus rebounds by the load current times the source resistance: {i_877:.2f} A x {R_PATH[0] * 1e3:.1f} to {R_PATH[1] * 1e3:.1f} mohm = "
  f"{reb[0]:.2f} to {reb[1]:.2f} V from the harness and board path alone [calc], plus the pack's internal resistance (NOT FOUND). The ladder's hysteresis is {SL_UV_HYS_TYP} V typical "
  f"(`boost_lm5123.md` section 10: \"a sag of that size at 8 A needs 105 mohm of source resistance\"). So with battery A alone the switch re-closes only if the pack contributes more than about "
  f"{(SL_UV_HYS_TYP / i_877 - R_PATH[1]) * 1e3:.0f} to {(SL_UV_HYS_TYP / i_877 - R_PATH[0]) * 1e3:.0f} mohm at typical hysteresis. A small 4S pack near empty can be in that range, so cycling is possible: "
  f"each cycle is a soft start into the Starlink, and SL_FLT_N pulses. Not destructive on paper. Firmware rule: treat SL_FLT_N with a low bus as final until the bus is back above {FW_CUT:.0f} V. "
  "Unchanged by D-018 except that the path resistance is lower (59.2 mohm before).\n")

P("### 3.3 Always-on 3.3 V rail: its undervoltage window now touches the pack's cut-off\n")
P(f"- `always_on.md` section 7 chose the divider \"below the lowest battery voltage seen at the regulator, 9.2 V - 0.60 V = 8.60 V (turn-on maximum 7.89 V: 0.71 V clear)\". "
  f"With an {V_CUT:.0f} V pack that sentence gives {V_CUT:.1f} - {AON_VF_USED:.2f} = {V_CUT - AON_VF_USED:.2f} V: **{AON_ON[2] - (V_CUT - AON_VF_USED):.2f} V under the turn-on maximum**, and "
  f"{V_BOARD_LO - AON_VF_USED:.2f} V at the full-current minimum is **{AON_OFF[2] - (V_BOARD_LO - AON_VF_USED):.2f} V under the turn-off maximum** ({AON_OFF[2]} V). "
  f"The 0.60 V is that calc's own figure (the diode's maximum at 150 mA); at the few milliamps the rail really draws the drop is lower, but the diode table has no row under 0.1 A (NOT FOUND), so the bound stands.")
P(f"- On typical thresholds there is still room: turn-off {AON_OFF[1]} V + diode against a {V_BOARD_LO:.2f} V bus; turn-on {AON_ON[1]} V + diode against {V_CUT:.1f} V at rest.")
P(f"- What happens if the rail does drop first: the MCU loses power; LOAD_EN, PI_5V_EN, SL_SW_EN, the spare enables fall through their 4.7 k pull-downs; the supervisor clears both port latches (`port_switch.md` section 4), "
  f"so the wing packs disconnect; the load current stops and the bus rebounds. The rail restarts once the OR node is back above {AON_ON[0]} to {AON_ON[2]} V. That is a clean shed, and for a hung MCU it is even a reset. "
  f"Two things to watch: (a) the hysteresis can be as little as {AON_HYS_MIN * 1e3:.0f} mV (`always_on.md` section 7), far less than the rebound, so the rail WILL come back after shedding, and firmware must read the bus before it re-enables anything "
  f"or the board cycles at its boot period; (b) a pack resting between {V_CUT:.1f} V and {aon_on_bus[1]:.2f} V may not restart the rail by itself in the worst stack; the solar leg does it at dawn (`always_on.md` section 11).")
P(f"- LM5163 minimum input {AON_VIN_MIN:.0f} V: the turn-off minimum {AON_OFF[0]} V stays above it, as before.")
P("- **`always_on.py` is not edited** (its numbers are right for the pack it names). Whether to lower the divider is a decision: finding 2 below.\n")

P("### 3.4 Battery A input stage (D-017 circuit) at the lower pack voltage\n")
P(f"`battery_input_stage.md` uses a {OLD_PACK_CUT} V pack floor and {OLD_BOARD_MIN} V at the board. Its rows re-done at {V_CUT:.1f} V with the same model (worst resistor corner; the script checks that this model reproduces that file's 6.39 V and its 9.2 V pump multiples):\n")
table(["Quantity", f"In that calc ({OLD_BOARD_MIN} / {OLD_PACK_CUT} V)", f"At the new figures", "Verdict"], [
    ["Lowest BATA_F that enables, no D305 leakage / 85 C typical leakage", "6.39 V / 6.83 V", f"{en_rise:.2f} V / {en_rise_hot:.2f} V (unchanged: it is a threshold)", "-"],
    [f"Margin to switch on with the pack resting at its cut-off", f"2.0 V at 8.8 V (typical leakage)", f"{V_CUT - en_rise_hot:.2f} V at {V_CUT:.1f} V (typical leakage), {V_CUT - en_rise:.2f} V without", "ok, smaller"],
    ["D305 leakage the divider tolerates and still switches on", "5.4 uA at 8.8 V, 6.3 uA at 9.2 V", f"**{bis_leak_ok(V_CUT, EN_R_MAX) * 1e6:.1f} uA at {V_CUT:.1f} V** ({bis_leak_ok(V_CUT, EN_R_MAX) / D305_TYP_85:.1f} x the 85 C typical)",
     "weaker: the sheet's own max / typ ratios are 3.75 (25 C) and 7 (125 C); no maximum at this bias (NOT FOUND)"],
    [f"Stays on with {I_PACK:.0f} A flowing and the pack at cut-off (falling threshold {EN_F_MAX} V max)", "not printed as a margin", f"BATA_F {bata_f_lo:.2f} V against {en_fall:.2f} V ({en_fall_hot:.2f} V at typical hot leakage): "
     f"{bata_f_lo - en_fall:.2f} V, tolerates {bis_leak_ok(bata_f_lo, EN_F_MAX) * 1e6:.1f} uA", "ok on typical figures"],
    ["Latest switch-on after mating (worst resistors, C304 +10 %, 5 uA sink)", f"{bis_ton(9.2):.2f} s at 9.2 V by this model (that file prints 0.77 s with its wider corner set)", f"{bis_ton(V_CUT):.2f} s at {V_CUT:.1f} V (+{(bis_ton(V_CUT) / bis_ton(9.2) - 1) * 100:.0f} %)", "only delays the pack joining the bus"],
    ["Cut-off pack recovered through R303: pump supply multiple k for which VS stays above the 3.1 V POR", "k up to 2.0 at the pump's maximum current, 4.0 at typical, at a 9.2 V bus",
     f"**k up to {k_pump(V_CUT, ICP[2]):.1f} / {k_pump(V_CUT, ICP[1]):.1f} at an {V_CUT:.1f} V bus**", "weaker; only when a nearly empty wing pack is the one holding the bus. Bench B4 should add an 8.0 V run"],
])
P(f"- Net: nothing fails on typical figures; the two margins that rest on an unspecified number (D305 hot leakage, the pump's supply current) are each about a third smaller. "
  "`battery_input_stage.py` still carries 9.2 / 8.8 V; it is not edited here because its owner section (4.1b, 4.2a) also needs the D305 / R313 parts the block file gained. Finding 4.\n")

P("### 3.5 Charger: a recovering pack sits in precharge for longer\n")
table(["VBAT_LOWV setting (`bq25756.md` 5.3)", "% of the charge target, min / typ / max", f"As battery voltage, hold target {V_HOLD} V", f"As battery voltage, absorb target {V_ABS} V", f"Against the {V_CUT:.0f} V cut-off"], lowv_rows)
P("- The datasheet contradicts itself on which code is the power-up default (`bq25756.md` 5.3 and CONCERNS 5: 66.7 % in Table 6-3, 71.4 % in the register table). Either way a pack that has just come out of its "
  f"{V_CUT:.0f} V cut-off is under the level, where the old 9.2 V pack was at or just under it.")
P(f"- In precharge the pin ceiling is 20 % of ICHG_MAX: {iprech[0]:.2f} / {iprech[1]:.2f} / {iprech[2]:.2f} A now; it would be {K_ICHG[1] / 38.3 * PRECHG_FRAC:.2f} A with a 1.3 A default and "
  f"{K_ICHG[1] / 22.6 * PRECHG_FRAC:.2f} A with 2.2 A (`charger_bq25756.md` section 7). The sense resistor carries the loads as well (R102 is between the converter and VBAT_SYS, `B01_charger.yaml`), "
  "so any load running during precharge comes out of that current. With the load disconnect open only the MCU draws from it.")
P(f"- A fixed {PRECHG_TMR[1]:.0f} h timer ({PRECHG_TMR[0]} to {PRECHG_TMR[2]} h, p.14) stops charging if the pack has not passed VBAT_LOWV. How much charge a PR-CU-R567 needs to climb from 8 V to 9 to 10 V is NOT FOUND "
  f"(no discharge curve); {iprech[1]:.2f} A for 2 h is {iprech[1] * 2:.2f} Ah, {iprech[1] * 2 / 6.6 * 100:.0f} % of 6.6 Ah, which should be far more than the bottom knee of a LiFePO4 pack holds (ASSUMED, to be seen on the bench).")
P(f"- TI's own LiFePO4 setting is code 1 (55 %, `bq25756.md` 5.3, p.25): {LOWV[list(LOWV)[0]][0] * V_HOLD:.1f} to {LOWV[list(LOWV)[0]][2] * V_ABS:.1f} V here, at or under the cut-off, which removes the precharge window. It is a register: firmware-only, and whether a watchdog reset restores the default is not in `bq25756.md` 5.3 (NOT FOUND there).\n")

# ================================================================ 4. firmware thresholds
P("## 4. Firmware low-battery thresholds against the pack cut-off\n")
r_bank = (R_PATH[0] - 0.99e-3, R_PATH[1] - SHUNT_HI)
table(["Threshold (SPEC 1.5)", "Level", f"Above the pack cut-off ({V_CUT:.0f} V)", "Was (9.2 V pack)", f"Pack voltage when it fires at {I_PACK:.0f} A (INA228 reads BAT_BANK, {r_bank[0] * 1e3:.1f} to {r_bank[1] * 1e3:.1f} mohm from the pack)"], [
    ["Warn the Pi, cut 5 V after 60 s (\"< 10 % or < 12.0 V on load\")", f"{FW_WARN:.1f} V", f"{FW_WARN - V_CUT:.1f} V", f"{FW_WARN - OLD_PACK_CUT:.1f} V", f"{FW_WARN + r_bank[0] * I_PACK:.2f} to {FW_WARN + r_bank[1] * I_PACK:.2f} V"],
    ["Open the load disconnect", f"{FW_CUT:.1f} V", f"{FW_CUT - V_CUT:.1f} V", f"{FW_CUT - OLD_PACK_CUT:.1f} V", f"{FW_CUT + r_bank[0] * I_PACK:.2f} to {FW_CUT + r_bank[1] * I_PACK:.2f} V"],
])
P(f"- **Yes: both sit above the cut-off, with {FW_CUT - V_CUT:.1f} V and {FW_WARN - V_CUT:.1f} V of margin (1.2 V more than before).** The I x R error makes them act early under load, never late.")
P(f"- They also sit above every hardware threshold in section 2: the Starlink switch may not re-close above {SL_UV_ON[2]} V at worst, which is under {FW_CUT:.0f} V (`boost_lm5123.md` chose it so).")
P(f"- The margin in energy is small and unknown: {FW_CUT:.0f} V is 2.75 V per cell and {V_CUT:.0f} V is 2.0 V per cell, both in the steep end of a LiFePO4 curve; the pack's discharge curve is NOT FOUND. "
  f"After the load disconnect opens the board still draws its idle current (`idle_budget.md`): at about 0.5 mA that is 12 mAh per day, so the margin is days, not months, if the pack is left at {FW_CUT:.0f} V with no sun.")
P(f"- SPEC 1.1 still says \"bus range ~9.2 to 14.6 V\" and names the old packs: a SPEC change for Adi (already listed in D-018), not edited here.\n")

# ================================================================ 5. findings
P("## 5. Findings (each needs a decision or a bench item)\n")
fd = [
    f"**The Starlink UVLO ladder is the only hardware undervoltage cut above the pack's cut-off, and it holds the boost inside its limits: {i_877:.2f} A at {SL_UV_OFF[0]} V is {SL_BRK[0] / i_877:.2f} x under the breaker minimum "
    f"and the peak is {SL_ILIM_MIN / pk_877:.2f} x under the current limit.** Below it the boost would exceed both ({sl_in(V_BOARD_LO):.2f} A at {V_BOARD_LO:.2f} V). No change proposed; the ladder (R1 100 k, R2 6.34 k) becomes a part whose value must not drift: note for the schematic.",
    f"**Always-on rail undervoltage window (off up to {aon_off_bus[1]:.2f} V, on up to {aon_on_bus[1]:.2f} V at the bus) now overlaps the pack's last volt.** Options: (a) leave it: a clean shed, and firmware reads the bus before enabling loads; "
    f"(b) lower the divider by {(1 - (V_CUT - AON_VF_USED) / AON_ON[2]) * 100:.0f} % so that turn-on maximum + {AON_VF_USED:.1f} V is at {V_CUT:.0f} V: the turn-off minimum then falls to about {(V_CUT - AON_VF_USED) / AON_ON[2] * AON_OFF[0]:.2f} V, "
    f"{(V_CUT - AON_VF_USED) / AON_ON[2] * AON_OFF[0] - AON_VIN_MIN:.2f} V above the LM5163's {AON_VIN_MIN:.0f} V minimum input (it is {AON_OFF[0] - AON_VIN_MIN:.2f} V now) [calc]; the highest turn-off point at the bus would become {(V_CUT - AON_VF_USED) / AON_ON[2] * AON_OFF[2] + AON_VF_USED:.2f} V, under the {V_BOARD_LO:.2f} V full-current minimum. "
    "So (b) removes the overlap and costs most of the margin to the regulator's minimum input. Decision for Adi; in either case a rule for the firmware port (read the bus before enabling loads). `always_on.py` is not edited.",
    f"**Pi buck below {v_fold:.2f} V runs with more than 62 % duty, where the TPS56837 may lower its frequency.** Not analysed in `pi_rail.md` (it assumed 57 % at 9.2 V). Regulation is kept on paper (98 % duty supported). "
    "Bench item: 5 A load, sweep the input from 9 V to 7.6 V, look at ripple and inductor current. Reached only if firmware has not cut the Pi at 12 V.",
    f"**`battery_input_stage.py` still assumes a 9.2 V pack and 8.8 V at the board.** Re-done here: switch-on leakage tolerance {bis_leak_ok(V_CUT, EN_R_MAX) * 1e6:.1f} uA (was 5.4), cut-off-pack recovery k {k_pump(V_CUT, ICP[2]):.1f} (was 2.0) at an 8 V bus. "
    "That calc should be re-run with 8.0 V when its 4.1b / 4.2a sections are next opened, and bench B4 should gain an 8.0 V run.",
    f"**Charger precharge window.** A pack just out of its {V_CUT:.0f} V cut-off is under VBAT_LOWV at either possible default; precharge is 20 % of the ICHG pin ceiling and has a 2 h timer. Firmware should write TI's LiFePO4 code (55 %). "
    "This couples to the ICHG default (`charger_bq25756.md` section 7): a lower default lowers the precharge current in the no-firmware case.",
    f"**From battery A alone the Starlink cannot run below {v_a_alone:.1f} V** (pack limit {I_PACK:.0f} A). Firmware's {FW_CUT:.0f} V cut covers it with {FW_CUT - v_a_alone:.1f} V; with a hung MCU the pack's protection and F301 are what act. No hardware change proposed.",
]
for n, c in enumerate(fd, 1):
    P(f"{n}. {c}")
P("")
P("## 6. NOT FOUND\n")
for n in [
    "PR-CU-R567: tolerance and delay of the 8 V cut-off, the real threshold and delay of the 7 A protection, internal resistance, discharge curve near empty (no pack datasheet in this repo; D-018 quotes the vendor page).",
    "LF-H1P6S4R2WRH-V1: the actual cut-off (\"set at >= 8 V\").",
    "PMEG10010ELR forward voltage below 0.1 A (the always-on diode drop at milliamps); its leakage maximum at 5 to 15 V hot (D305).",
    "TPS56837: switching frequency against duty cycle above 62 %; efficiency between the 8 V and 12 V curves.",
    "LM74502: supply current while the charge pump is filling (the k of `battery_input_stage.md` 4.2a).",
    "BQ25756: which VBAT_LOWV code is the real power-up default, and whether a watchdog reset restores it.",
    "Board copper resistance from J301 to VBAT_SYS (no layout): the minimum of section 1 is without it.",
]:
    P(f"- {n}")

(HERE / "low_voltage.md").write_text("\n".join(out) + "\n")
print("wrote", HERE / "low_voltage.md")
print(f"board min {V_BOARD_LO} to {V_BOARD_HI} V; boost at {SL_UV_OFF[0]} V {i_877:.2f} A; aon off bus up to {aon_off_bus[1]:.2f}, on up to {aon_on_bus[1]:.2f}; "
      f"bis leak {bis_leak_ok(V_CUT, EN_R_MAX) * 1e6:.2f} uA, k {k_pump(V_CUT, ICP[2]):.2f}/{k_pump(V_CUT, ICP[1]):.2f}, ton {bis_ton(9.2):.2f}->{bis_ton(V_CUT):.2f}")
