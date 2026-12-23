#!/usr/bin/env python3
"""B4 addition: two wing-pack NTC inputs read through an I2C ADC (DECISIONS.md D-018 item 3). Output: state/calcs/wing_ntc.md

Every constant cites a file in state/datasheets/ (which carries the datasheet page), another calc, DECISIONS.md, or is
marked ASSUMED. [calc] = arithmetic here. Everything is a PROPOSAL for Gate 1; nothing is measured.
Requirements touched: SNS-007 (which pack temperature gates charging), PRT-013 (B-port sense lines), PWR-006, PWR-010, MCU-011.
"""
import math
import pathlib

out = []
P = out.append


def table(head, rows):
    P("| " + " | ".join(head) + " |")
    P("|" + "---|" * len(head))
    for r in rows:
        P("| " + " | ".join(str(c) for c in r) + " |")
    P("")


par = lambda a, b: a * b / (a + b)

# ---------------------------------------------------------------- inputs
# NTC: "a 10 k NTC taped to each wing pack" (DECISIONS.md D-018). Part number, tolerance and beta: NOT FOUND (the enclosure side's choice).
NTC_R25 = 10e3
NTC_B = 3380.0            # ASSUMED, FLAGGED: the same figure calcs/charger_bq25756.md section 5 assumes for the pack A NTC ("10 k B3380 NTC on a lead", old BOM)
NTC_B_ALT = 3950.0        # ASSUMED alternative, the other common 10 k family; shown to size the error of not knowing
NTC_TOL_R, NTC_TOL_B = 0.01, 0.01     # ASSUMED 1 % / 1 % part
T_RANGE = (-20, -10, 0, 10, 25, 35, 45, 50, 60, 70)
T_CHG = (0.0, 45.0)       # state/SPEC.md 1.5: no charge below 0 C or above 45 C (45 C is an assumption for these packs, D-018 item 8)
VBAT_MAX = 14.6           # state/SPEC.md 1.1
# 3.3 V rail: calcs/always_on.md section 4: 3.24 to 3.39 V DC with 0.1 % resistors; block files use 3.47 V as the maximum
VDD = (3.24, 3.30, 3.47)
# ADS1115 (state/datasheets/ads1115.md; datasheet page)
ADC_ABS = (-0.3, 0.3)     # section 3 (p.4): analog input GND - 0.3 V to VDD + 0.3 V
ADC_IIN_MAX = 10e-3       # section 3 (p.4): continuous input current, any pin
ADC_LSB = {4.096: 125e-6, 2.048: 62.5e-6, 1.024: 31.25e-6}   # section 5 (p.11): FSR / 2^15
ADC_ZCM = {4.096: 6e6, 2.048: 6e6, 1.024: 3e6}               # section 5 (p.5), typ
ADC_ZDIFF = {4.096: 15e6, 2.048: 4.9e6, 1.024: 2.4e6}        # section 5 (p.5), typ
ADC_OFFS_LSB = 3.0        # section 5 (p.5): single-ended offset +/-3 LSB TYP (no maximum)
ADC_GAIN_MATCH = 0.001    # section 5 (p.5): gain match between any two gains 0.1 % max (rail read at +/-4.096 V, NTC at +/-2.048 V)
ADC_CH_MATCH = 0.001      # section 5 (p.5): gain match between any two inputs 0.1 % max
ADC_IQ_PD, ADC_IQ_ON = (0.5e-6, 5e-6), (150e-6, 300e-6)      # section 5 (p.6): power-down typ / max over temperature; operating
ADC_ADDR = 0x48           # section 7 (p.20): ADDR to GND = 1001000b
# BAS21 (state/datasheets/bas21.md)
D_VF_MAX = 1.0            # section 5 (p.4): 1 V max at 100 mA; used as the bound at 3 mA
D_VR, D_IF = 200.0, 0.2   # section 3 (p.3)
D_IR_200V = {25: 0.1e-6, 150: 100e-6}   # section 5 (p.4): maximum at VR = 200 V


# Maximum line of Fig. 2 (p.4) at VR = 200 V, read from the curve paths of the rendered page (bas21.md section 5, corrected 2026-11-30):
# the line bows upward on the log scale, so the straight line between the two table maxima was 40 % low at 70 C (1.2 uA against 1.7 uA).
D_IR_CURVE = {25: 0.1e-6, 30: 0.13e-6, 45: 0.34e-6, 60: 0.89e-6, 70: 1.7e-6, 85: 4.2e-6, 100: 9.9e-6, 125: 36e-6, 150: 100e-6}


def d_leak_bound(t):
    """Upper bound: the 200 V maximum line of Fig. 2 (bas21.md section 5), log interpolation between the points read on the rendered page.
    Below 25 C the first segment's slope is carried on. No low-voltage figure exists."""
    import math
    pts = sorted(D_IR_CURVE.items())
    for (t0, i0), (t1, i1) in zip(pts, pts[1:]):
        if t <= t1 or t1 == pts[-1][0]:
            return i0 * 10 ** ((t - t0) / (t1 - t0) * math.log10(i1 / i0))


# Chosen values (PROPOSAL; references as in state/intent/B04_ports.yaml: port 1 / port 2)
RPU = 47e3                # R416 / R446   +3V3_AON to the NTC node
R1 = 4.7e3                # R417 / R447   series resistor, connector node to the clamp node
R2 = 150e3                # R418 / R448   divider top, clamp node to the ADC pin
R3 = 33e3                 # R419 / R449   divider bottom, ADC pin to GND
RR = 2.2e3                # R420 / R450   NTC return to GND (1206)
C_F = 100e-9              # C409 / C439   at the ADC pin
RTOL = 0.01
P_0603, P_1206 = 0.1, 0.25    # ASSUMED generic thick-film ratings (no datasheet file; battery_input_stage.md uses the same 0.25 W for a 1206)
CHAIN = R1 + R2 + R3
K = R3 / CHAIN
FSR_NTC, FSR_RAIL = 2.048, 4.096


def r_ntc(t, b=NTC_B, r25=NTC_R25):
    return r25 * math.exp(b * (1 / (t + 273.15) - 1 / 298.15))


def solve(rn, vdd=3.3, rpu=RPU, r1=R1, r2=R2, r3=R3, rr=RR, zadc=None, ileak=0.0):
    """Node voltages. rn = NTC resistance (None = open, 0 = wires shorted). Returns (V at the connector node, V at the clamp node, V at the pin, current from the rail)."""
    r3e = r3 if zadc is None else par(r3, zadc)
    g_branch = 0.0 if rn is None else 1.0 / (rn + rr)
    # unknowns Vn (connector node), Vm (clamp node); pin = Vm x r3e / (r2 + r3e)
    # node N: (vdd - Vn)/rpu = Vn x g_branch + (Vn - Vm)/r1 ; node M: (Vn - Vm)/r1 = Vm/(r2 + r3e) + ileak
    a11, a12, b1 = 1 / rpu + g_branch + 1 / r1, -1 / r1, vdd / rpu
    a21, a22, b2 = -1 / r1, 1 / r1 + 1 / (r2 + r3e), -ileak
    det = a11 * a22 - a12 * a21
    vn = (b1 * a22 - a12 * b2) / det
    vm = (a11 * b2 - a21 * b1) / det
    return vn, vm, vm * r3e / (r2 + r3e), (vdd - vn) / rpu


def temp_from_ratio(ratio, b=NTC_B):
    """Firmware's calculation with NOMINAL values: ratio = V(pin) / V(rail) -> NTC resistance -> temperature."""
    vn_over_vdd = ratio / K * (1 + 0.0)          # pin -> clamp node = connector node x (R2 + R3)/CHAIN ; so Vn = pin / K (nominal, no ADC load)
    # Vn/Vdd = Rp / (Rp + RPU), Rp = (NTC + RR) || CHAIN
    rp = RPU * vn_over_vdd / (1 - vn_over_vdd)
    branch = 1 / (1 / rp - 1 / CHAIN)
    rn = branch - RR
    if rn <= 0:
        return float("nan")
    return 1 / (math.log(rn / NTC_R25) / b + 1 / 298.15) - 273.15


def reading(t, **kw):
    b = kw.pop("b", NTC_B)
    r25 = kw.pop("r25", NTC_R25)
    vdd = kw.get("vdd", 3.3)
    return solve(r_ntc(t, b, r25), **kw)[2] / vdd


Z_ADC = par(ADC_ZCM[FSR_NTC], ADC_ZDIFF[FSR_NTC])       # ads1115.md section 5, "Derived": my reading of Figure 7-5, typ only
K_ADC_TYP = (solve(r_ntc(25), zadc=Z_ADC)[2]) / (solve(r_ntc(25))[2])   # typical loading factor that firmware applies

P("# Wing-pack NTC inputs: two more temperature readings without a free MCU pin (B4, D-018 item 3)\n")
P("Generated by `state/calcs/wing_ntc.py`. New file (2026-11-30). Constants come from the files named in the script comments and in each section. "
  "ASSUMED = not from a datasheet or decision. [calc] = arithmetic here. Everything is a PROPOSAL for Gate 1; nothing is measured.\n")
P("## Changes in this revision\n")
P("1. First issue. Reason: DECISIONS.md D-018 item 3 (\"two more temperature inputs are needed and the MCU has no free analogue input. OPEN\").")
P("2. Circuit added to `state/intent/B04_ports.yaml` (J402, J432, R416 to R420, R446 to R450, D402, D432, C409, C439, U465, C469); `calcs/i2c_map.md` gains address 0x48; `calcs/gpio_map.md` is unchanged in pins (still PASS).\n")

# ================================================================ 1. options
P("## 1. Options compared\n")
P("The eight ADC inputs (`calcs/gpio_map.md`): port 1 and port 2 voltage and current (GPIO40 to 43), Starlink input current and 30 V sense (GPIO44, 45), spare output 1 and 2 current (GPIO46, 47). All 48 GPIOs are assigned; "
  "the same file says the two debug UART pins are the only ones that could be given up.\n")
table(["Option", "Parts", "MCU pins needed", "What it costs", "Verdict"], [
    ["A. Analogue multiplexer in front of an existing ADC input", "1 dual SPDT or 4:1 multiplexer, 2 dividers",
     "**at least 1 select line; none is free**",
     "The only inputs that could be shared are SP1_IMON / SP2_IMON (spare-output currents, meaningless while the spare is off). Port voltage and current feed the port's arming rule and its firmware overcurrent watch, "
     "the Starlink pair proves 0 V when off (PWR-021). Sharing a spare-current input needs a select pin (give up a debug UART pin), or the select tied to SPn_EN, which blinds the wing temperature whenever that spare output is on. "
     "The multiplexer's on-resistance and leakage also sit in a 100 k-class node", "rejected: costs a pin or a function"],
    ["B. I2C ADC on bus A", "1 ADS1115 (4 inputs), 1 capacitor, the dividers", "**none** (bus A already goes to five devices)",
     f"One more address on bus A (0x{ADC_ADDR:02X}, free in `calcs/i2c_map.md`); {ADC_IQ_PD[0] * 1e6:.1f} uA typical in power-down; firmware polls it. Two inputs to spare (one is used to read the 3.3 V rail, so the readings are ratiometric)", "**chosen**"],
    ["B'. I2C remote-temperature converter", "a thermistor-to-I2C or remote-diode sensor IC", "none",
     "Parts of this kind expect a diode-connected transistor or their own bias network at the sensor; the sensor here is fixed as a 10 k NTC on a dock pin pair. No such part has a datasheet in the repo, and it would do nothing the ADC does not", "not pursued"],
    ["C. Share through the existing op-amp buffers (U464, U1303)", "analogue switches or summing resistors ahead of a TLV8802 half", "none if summed, 1 if switched",
     "Both TLV8802 halves in B4 and in B13 are in use. Summing an NTC voltage onto a port-voltage or spare-current channel makes two unknowns on one reading: each could only be read when the other is known to be zero. "
     "The port voltage is never zero with a pack docked, which is exactly when the temperature is wanted", "rejected"],
])
P("B is the smallest addition that needs no MCU pin and does not take anything away from an existing measurement.\n")

# ================================================================ 2. circuit
P("## 2. Circuit (per dock; port 1 references, port 2 = +30)\n")
P("```")
P(" +3V3_AON --[R416 47k]--+-- P1_NTC ------------------ J402.1 ---- NTC (10 k, taped to the wing pack) ---- J402.2 -- P1_NTC_RTN --[R420 2.2k 1206]-- GND")
P("                        |")
P("                        +--[R417 4.7k]--+-- P1_NTC_M --[R418 150k]--+-- P1_NTC_ADC -- U465 AIN0 (pin 4)      (port 2: AIN1, pin 5)")
P("                                        |                           |")
P("                              D402 BAS21 (K here, A to GND)   [R419 33k]   [C409 100 nF]")
P("                                        |                           |            |")
P("                                       GND                         GND          GND")
P(" U465 ADS1115IDGSR: VDD (8) = +3V3_AON with C469 0.1 uF; GND (3); ADDR (1) = GND -> 0x48; SDA (9), SCL (10) = bus A; AIN2 (6) = GND; AIN3 (7) = +3V3_AON; ALERT/RDY (2) open")
P("```")
P("J402 / J432: JST GH 2 circuits, top entry (BM02B-GHS-TBT, the J101 pattern in `B01_charger.yaml`), one per dock, taking the two NTC pins of the six-pin dock connector. "
  "Pin numbers of U465 from `state/datasheets/ads1115.md` section 2 (datasheet Table 4-1, p.3).\n")
table(["Part", "Value", "Job", "Why this value"], [
    ["R416 / R446", "47 k 1 % 0603", "pull-up from +3V3_AON", "section 3: compromise between standing current and signal at the hot end"],
    ["R417 / R447", "4.7 k 1 % 0603", "series resistor between the connector and everything else", "limits the current in D402 when the lead is driven negative (3 mA); small enough that the diode's leakage across it does not matter (section 6)"],
    ["D402 / D432", "BAS21 (C8661)", "holds the clamp node at one diode drop below ground on a negative lead", "silicon, not Schottky: leakage on this node is an error term (section 6). `bas21.md`"],
    ["R418 / R448 + R419 / R449", "150 k + 33 k 1 % 0603", f"divider, x {K:.4f} from the connector node to the pin", "sets what the pin sees in both faults: section 5. No diode is needed for the positive fault"],
    ["R420 / R450", "2.2 k 1 % 1206", "NTC return to ground through a resistor, not directly", "if the RETURN wire touches pack + the current is 6.6 mA, not the pack's short-circuit current through a thin wire (section 5)"],
    ["C409 / C439", "100 nF", "at the ADC pin", f"RC with the divider's {par(R3, R1 + R2) / 1e3:.0f} k: {par(R3, R1 + R2) * C_F * 1e3:.1f} ms; the datasheet asks for a first-order RC near the data rate (`ads1115.md` section 8, p.30)"],
    ["U465, C469", "ADS1115IDGSR (C37593), 0.1 uF", "ADC on bus A", "`ads1115.md`; 0.1 uF at VDD is the datasheet requirement (p.3)"],
])

# ================================================================ 3. pull-up choice
P("## 3. Pull-up value: standing current against signal\n")
P(f"NTC: 10 k at 25 C, **B = {NTC_B:.0f} ASSUMED and FLAGGED** (the figure `charger_bq25756.md` section 5 assumes for the pack A NTC; the part the enclosure side tapes on is NOT FOUND). "
  "R(T) = R25 x exp(B x (1/T - 1/298.15 K)). The divider chain, the return resistor and the 3.3 V rail are as in section 2.\n")
rows = []
for rpu in (10e3, 22e3, 47e3, 100e3):
    i_open = 3.3 / (rpu + CHAIN)
    i25 = solve(r_ntc(25), rpu=rpu)[3]
    i70 = solve(r_ntc(70), vdd=VDD[2], rpu=rpu * 0.99)[3]
    sens = []
    for t in (0, 45, 70):
        dv = (solve(r_ntc(t + 0.5), rpu=rpu)[2] - solve(r_ntc(t - 0.5), rpu=rpu)[2])
        sens.append(abs(dv))
    rows.append([f"{rpu / 1e3:g} k" + (" **(chosen)**" if rpu == RPU else ""), f"{i_open * 1e6:.0f} uA", f"{i25 * 1e6:.0f} uA", f"{i70 * 1e6:.0f} uA",
                 " / ".join(f"{s * 1e6:.0f}" for s in sens), " / ".join(f"{ADC_LSB[FSR_NTC] / s:.3f}" for s in sens),
                 f"{2 * 14.6 / rpu * 1e3:.2f} mA"])
table(["Pull-up", "Rail current per channel, no wing docked", "With the NTC at 25 C", "Maximum (NTC at 70 C, 3.47 V, resistor 1 % low)", "Signal at the pin at 0 / 45 / 70 C (uV per C)",
       f"C per LSB at 0 / 45 / 70 C ({ADC_LSB[FSR_NTC] * 1e6:.1f} uV LSB)", "Pushed into the 3.3 V rail if BOTH leads sit on pack + (section 5)"], rows)
i_open, i25 = 3.3 / (RPU + CHAIN), solve(r_ntc(25))[3]
P(f"- **47 k:** {i_open * 1e6:.0f} uA per channel always (the divider chain is there with or without a wing), {i25 * 1e6:.0f} uA with a wing docked at 25 C. Both figures are in `idle_budget.md` (PWR-010). "
  "Resolution is far better than needed at any value; the choice is about current and about how much a microamp of leakage moves the reading (section 6).")
P("- 10 k gives about three times the signal at the hot end and costs about three times the current; 100 k saves about 25 uA per docked wing and halves the hot-end signal, so leakage and offset count double. "
  "Nothing here forces 47 k; it is the middle.\n")

# ================================================================ 4. range and resolution
P("## 4. Voltage range and resolution, -20 to 70 C\n")
P(f"3.30 V rail, nominal resistors, ADC loading not included (it is a {(1 - K_ADC_TYP) * 100:.1f} % scale factor, section 6). Range +/-{FSR_NTC} V, 1 LSB = {ADC_LSB[FSR_NTC] * 1e6:.1f} uV (`ads1115.md` section 5). "
  f"Ratio = V(pin) / V(rail); the rail is read on AIN3 at +/-{FSR_RAIL} V, so firmware works with the ratio and the rail's tolerance drops out.\n")
rows = []
for t in T_RANGE:
    rn = r_ntc(t)
    vn, vm, vp, i = solve(rn)
    dv = abs(solve(r_ntc(t + 0.5))[2] - solve(r_ntc(t - 0.5))[2])
    rows.append([f"{t} C", f"{rn / 1e3:.2f} k", f"{r_ntc(t, NTC_B_ALT) / 1e3:.2f} k", f"{vn:.3f} V", f"{vp * 1e3:.1f} mV", f"{vp / ADC_LSB[FSR_NTC]:.0f}", f"{vp / 3.3:.5f}",
                 f"{dv * 1e6:.0f} uV/C", f"{ADC_LSB[FSR_NTC] / dv:.3f} C", f"{i * 1e6:.0f} uA"])
table(["Temperature", f"NTC, B {NTC_B:.0f}", f"NTC, B {NTC_B_ALT:.0f} (for comparison)", "Connector node P1_NTC", "ADC pin", "Counts", "Ratio to the rail", "Slope at the pin", "**Resolution, C per LSB**", "Current from the rail"], rows)
vo = solve(None)
vs = solve(0.0)
P(f"- **Range at the pin: {solve(r_ntc(70))[2] * 1e3:.0f} mV (70 C) to {solve(r_ntc(-20))[2] * 1e3:.0f} mV (-20 C)**, inside the +/-{FSR_NTC} V range and never near a rail. "
  f"Connector node: {solve(r_ntc(70))[0]:.2f} to {solve(r_ntc(-20))[0]:.2f} V.")
P(f"- **Resolution: {ADC_LSB[FSR_NTC] / abs(solve(r_ntc(0.5))[2] - solve(r_ntc(-0.5))[2]):.3f} C per LSB at 0 C, {ADC_LSB[FSR_NTC] / abs(solve(r_ntc(45.5))[2] - solve(r_ntc(44.5))[2]):.3f} C at 45 C, "
  f"{ADC_LSB[FSR_NTC] / abs(solve(r_ntc(70.5))[2] - solve(r_ntc(69.5))[2]):.3f} C at 70 C.** Not the limit; accuracy is (section 6).")
P(f"- No wing docked (NTC open): pin {vo[2] * 1e3:.0f} mV, ratio {vo[2] / 3.3:.4f}: above the -20 C value ({solve(r_ntc(-20))[2] * 1e3:.0f} mV) and above the -40 C value ({solve(r_ntc(-40))[2] * 1e3:.0f} mV), so \"no NTC\" can be told from a cold pack. "
  f"NTC wires shorted together: pin {vs[2] * 1e3:.1f} mV, below the 100 C value ({solve(r_ntc(100))[2] * 1e3:.1f} mV).")
P(f"- The beta matters: at 0 C a B {NTC_B_ALT:.0f} part is {r_ntc(0, NTC_B_ALT) / 1e3:.1f} k where a B {NTC_B:.0f} part is {r_ntc(0) / 1e3:.1f} k; read with the wrong beta that is "
  f"{abs(temp_from_ratio(reading(0, b=NTC_B_ALT)) - 0):.1f} C of error at 0 C and {abs(temp_from_ratio(reading(45, b=NTC_B_ALT)) - 45):.1f} C at 45 C [calc]. **The part number must be known before firmware is written.**\n")

# ================================================================ 5. faults
P("## 5. Fault cases: what the ADC pin sees\n")
P(f"Pin limits: GND - 0.3 V to VDD + 0.3 V, 10 mA continuous (`ads1115.md` section 3, p.4); \"an overdriven input can affect conversions taking place on other inputs\" (p.13), so the aim is to stay inside the voltage limits, "
  "not merely inside the current limit. Lead voltage: pack + at 14.6 V (SPEC 1.1) or the same reversed.\n")
# positive fault on the signal wire: connector node forced to +14.6 V
v_pin_pos = VBAT_MAX * R3 * (1 - RTOL) / (R1 * (1 + RTOL) + R2 * (1 + RTOL) + R3 * (1 - RTOL))
v_pin_pos_w = VBAT_MAX * R3 * (1 + RTOL) / (R1 * (1 - RTOL) + R2 * (1 - RTOL) + R3 * (1 + RTOL))
i_rail_pos = (VBAT_MAX - VDD[0]) / (RPU * (1 - RTOL))
# negative fault: connector node forced to -14.6 V, clamp node at -VF
i_d_neg = (VBAT_MAX - 0.6) / (R1 * (1 - RTOL))
v_pin_neg = -D_VF_MAX * R3 * (1 + RTOL) / (R2 * (1 - RTOL) + R3 * (1 + RTOL))
p_r1_neg = (VBAT_MAX) ** 2 / (R1 * (1 - RTOL))
p_rpu_neg = (VBAT_MAX + VDD[2]) ** 2 / (RPU * (1 - RTOL))
# return wire on pack +/-
i_rr, p_rr = VBAT_MAX / (RR * (1 - RTOL)), VBAT_MAX ** 2 / (RR * (1 - RTOL))
rn_hot = r_ntc(70)
# return wire at +14.6 V with the NTC connected: connector node rises through the NTC
vn_ret = solve(rn_hot)[0]


def solve_ret(vret, rn, vdd=3.3):
    """Return node forced to vret: connector node sees vdd via RPU, vret via the NTC, GND via CHAIN."""
    g = 1 / RPU + 1 / rn + 1 / CHAIN
    return (vdd / RPU + vret / rn) / g


vn_ret_pos, vn_ret_neg = solve_ret(VBAT_MAX, rn_hot, VDD[0]), solve_ret(-VBAT_MAX, rn_hot, VDD[0])
rows = [
    ["Signal wire (J402.1) on pack +, 14.6 V", f"connector node 14.6 V; pin = 14.6 x 33 / 187.7 = **{VBAT_MAX * K:.2f} V** ({v_pin_pos_w:.2f} V with 1 % resistors the wrong way)",
     f"VDD + 0.3 = {VDD[0] + 0.3:.2f} V at the lowest rail", f"**inside, {v_pin_pos_w / (VDD[0] + 0.3) * 100:.0f} %**",
     f"R416 pushes {i_rail_pos * 1e3:.2f} mA into the 3.3 V rail (the rail's own load is larger, `idle_budget.md`); D402 sees {VBAT_MAX:.1f} V reverse of {D_VR:.0f} V; reading is far above the open-circuit level: firmware flags it"],
    ["Signal wire at -14.6 V (reversed pack)", f"D402 conducts {i_d_neg * 1e3:.1f} mA; clamp node >= -{D_VF_MAX:.1f} V (BAS21 maximum at 100 mA, `bas21.md`); pin >= -{D_VF_MAX:.1f} x 33 / 183 = **{v_pin_neg:.2f} V**",
     f"{ADC_ABS[0]} V", f"**inside, {v_pin_neg / ADC_ABS[0] * 100:.0f} %**",
     f"R417 {p_r1_neg * 1e3:.0f} mW ({p_r1_neg / P_0603 * 100:.0f} % of an ASSUMED 0.1 W 0603); R416 {p_rpu_neg * 1e3:.1f} mW; D402 {i_d_neg / D_IF * 100:.1f} % of its 200 mA"],
    ["Return wire (J402.2) on pack +", f"R420 carries {i_rr * 1e3:.1f} mA; through the NTC the connector node rises to at most {vn_ret_pos:.1f} V (NTC at 70 C); pin {vn_ret_pos * K:.2f} V",
     f"{VDD[0] + 0.3:.2f} V", "inside", f"**R420 {p_rr * 1e3:.0f} mW = {p_rr / P_1206 * 100:.0f} % of an ASSUMED 0.25 W 1206** (that is why it is a 1206); the NTC carries {(VBAT_MAX - vn_ret_pos) / rn_hot * 1e3:.1f} mA (under 1 mW) and reads wrong while it lasts. Without R420 this would be the pack's short-circuit current in the NTC wire"],
    ["Return wire at -14.6 V", f"same currents reversed; connector node down to {vn_ret_neg:.1f} V (NTC at 70 C); D402 clamps as in the row above", f"{ADC_ABS[0]} V", f"inside ({v_pin_neg:.2f} V bound)", "as above"],
    ["Both wires shorted together", f"pin {vs[2] * 1e3:.1f} mV", "-", "inside", "reads hotter than 100 C: firmware treats it as a fault"],
    ["NTC or wing absent", f"pin {vo[2] * 1e3:.0f} mV", "-", "inside", "reads colder than -40 C: \"no sensor\""],
    ["Signal wire on pack + **with the 3.3 V rail off**", f"pin would sit at {VBAT_MAX * K:.2f} V against a 0.3 V limit; the pin's own diode conducts {(VBAT_MAX - 0.5) / (R1 + R2) * 1e6:.0f} uA into the dead rail, R416 another {VBAT_MAX / RPU * 1e3:.2f} mA",
     "0.3 V", "**outside the voltage row; 1 % of the 10 mA current row**", "a fault on top of a fault (lead on pack + while the always-on rail is down). Stated, not designed out"],
]
table(["Case", "What happens [calc]", "Pin limit", "Verdict", "Other parts"], rows)
P(f"- **Positive fault is handled by division alone:** the pin cannot exceed {v_pin_pos_w:.2f} V whatever the diode does, {VDD[0] + 0.3 - v_pin_pos_w:.2f} V under the limit at the lowest rail. "
  "No current flows in the ADC's own protection diodes, so the other channel's reading is not disturbed.")
P(f"- **Negative fault is handled by D402 ahead of the divider:** the divider then shrinks the diode drop to {abs(v_pin_neg):.2f} V at the pin, on the diode's 1 V bound (its drop at 3 mA is lower, but only a graph shows it).")
P(f"- Both leads of both docks on pack + at once would push {2 * i_rail_pos * 1e3:.2f} mA into the 3.3 V rail; the rail's sleeping load is about 0.4 mA with the INA228 duty-cycled and about 1.0 mA with it converting (`idle_budget.md`, 3.3 V rail typ column), so in that double fault the rail could be lifted while the board sleeps (the buck cannot sink current); with one lead it is {i_rail_pos * 1e3:.2f} mA, under the load. Noted, not designed out.")
P("- **ESD (PRT-013, \"ESD protection on B-port sense lines\"): NOT closed by this circuit.** The dock pins are bare when a wing is off. A strike on J402.1 meets R416 / R417 first and D402 only for the negative polarity; nothing clamps a positive strike at the connector. "
  "The ESD diode used elsewhere (PESD5V0S1BL, 5 V stand-off, breakdown 5.5 to 9.5 V, `pesd5v0s1bl.md`) cannot sit on this pin: it would conduct from a 14.6 V lead with nothing to limit the current. A part with a stand-off above 14.6 V at the connector pins is needed; none has a datasheet in the repo. QUESTION left in `B04_ports.yaml`.\n")

# ================================================================ 6. accuracy
P("## 6. Accuracy (a few degrees is asked for)\n")
P("Each term is the temperature error it causes when firmware computes with nominal values and the assumed beta [calc: the reading is recomputed with the term applied and converted back with nominal values].\n")


def err(t, **kw):
    scale = kw.pop("scale", 1.0)
    add = kw.pop("add", 0.0)
    r = reading(t, **kw) * scale + add / 3.3
    return temp_from_ratio(r) - t


terms = [
    ("R416 pull-up 1 % low", lambda t: err(t, rpu=RPU * (1 - RTOL))),
    ("Divider ratio, R418 1 % high and R419 1 % low", lambda t: err(t, r2=R2 * (1 + RTOL), r3=R3 * (1 - RTOL))),
    ("R420 return resistor 1 % high", lambda t: err(t, rr=RR * (1 + RTOL))),
    (f"ADC offset, {ADC_OFFS_LSB:.0f} LSB (typ; no maximum given)", lambda t: err(t, add=ADC_OFFS_LSB * ADC_LSB[FSR_NTC])),
    ("ADC gain match between the two ranges and the two inputs, 0.1 % + 0.1 % (max)", lambda t: err(t, scale=1 + ADC_GAIN_MATCH + ADC_CH_MATCH)),
    (f"ADC input loading left uncorrected ({(1 - K_ADC_TYP) * 100:.2f} %, typ impedance)", lambda t: err(t, zadc=Z_ADC)),
    ("ADC input loading after the typical correction, impedance 30 % off (ASSUMED spread)", lambda t: temp_from_ratio(reading(t, zadc=Z_ADC * 0.7) / K_ADC_TYP) - t),
    ("D402 leakage at the 200 V maximum line (upper bound; real bias is under 3 V)", lambda t: err(t, ileak=d_leak_bound(t))),
    (f"NTC R25 1 % high (ASSUMED tolerance)", lambda t: err(t, r25=NTC_R25 * (1 + NTC_TOL_R))),
    (f"NTC beta 1 % high (ASSUMED tolerance)", lambda t: err(t, b=NTC_B * (1 + NTC_TOL_B))),
]
TS = (0, 25, 45, 70)
rows, tot_abs, tot_rss = [], [0.0] * len(TS), [0.0] * len(TS)
for name, fn in terms:
    vals = [fn(t) for t in TS]
    rows.append([name] + [f"{v:+.2f}" for v in vals])
    if "left uncorrected" in name:
        continue
    for k, v in enumerate(vals):
        tot_abs[k] += abs(v)
        tot_rss[k] += v * v
rows.append(["**Sum of magnitudes** (loading corrected; leakage at its bound)"] + [f"**{v:.1f}**" for v in tot_abs])
rows.append(["Root-sum-square of the same terms"] + [f"{math.sqrt(v):.1f}" for v in tot_rss])
table(["Error term"] + [f"at {t} C (C)" for t in TS], rows)
P(f"- **About {max(tot_abs[0], tot_abs[2]):.1f} C worst-case stack at the two charge limits (0 and 45 C), about {math.sqrt(max(tot_rss[0], tot_rss[2])):.1f} C root-sum-square: inside \"a few degrees\".** "
  f"At 70 C the stack is {tot_abs[3]:.1f} C, most of it the leakage bound.")
P(f"- The leakage row uses the BAS21's maximum at 200 V ({d_leak_bound(45) * 1e6:.2f} uA at 45 C, {d_leak_bound(70) * 1e6:.1f} uA at 70 C from the maximum line of Fig. 2, `bas21.md` section 5, read on the rendered page; the previous issue used a straight line and had 1.2 uA at 70 C) because the sheet has no low-voltage figure. "
  "At 0.1 to 2.4 V of reverse bias the real leakage should be a small fraction of that (expectation, not a datasheet fact). Bench: measure the reading with a fixed 4.99 k in place of the NTC at 25 and 70 C. "
  "Fallback if it disappoints: a low-leakage diode (BAS116 / BAV199 class, in JLC stock, datasheet to be read) in the same footprint.")
P("- Why not the Schottky clamp TI suggests (`ads1115.md` section 8): a Schottky to each rail at the pin would need a series resistor of about 100 k to keep its forward drop under 0.3 V in the fault, and its reverse leakage "
  "(microamps when warm) across that resistance would be an error of tens of millivolts on a signal of 30 to 300 mV. The divider needs no diode at the pin at all.")
P("- **Not in the table: the difference between the taped sensor and the cells inside the pack** (thermal contact, self-heating of the pack, where on the pack it is taped). That is likely the largest term and is the enclosure side's; NOT FOUND.")
P(f"- Self-heating of the NTC: at most {max(solve(r_ntc(t))[3] ** 2 * r_ntc(t) for t in T_RANGE) * 1e6:.0f} uW [calc]; negligible for any bead (dissipation constant NOT FOUND).\n")

# ================================================================ 7. firmware
P("## 7. What firmware does with it\n")
P(f"1. Single-shot conversions (`ads1115.md` section 6, 7): AIN3 to GND at +/-{FSR_RAIL} V (the rail), AIN0 to GND and AIN1 to GND at +/-{FSR_NTC} V. At the default 128 SPS each takes about 8 ms; the part is in power-down in between "
  f"({ADC_IQ_PD[0] * 1e6:.1f} uA typ, {ADC_IQ_PD[1] * 1e6:.0f} uA max; {ADC_IQ_ON[0] * 1e6:.0f} uA while converting).")
P(f"2. Ratio = AINx / AIN3 (same reference, so only the gain match between ranges matters), divided by the typical loading factor {K_ADC_TYP:.4f}, then the divider and pull-up arithmetic of this file with nominal values, then the NTC's own table (not the B equation, once the part is known).")
P(f"3. Limits: ratio above the -40 C value = no sensor; below the 100 C value = shorted; pin above about {1.2 * vo[2]:.2f} V = lead on a pack terminal. Any of these: treat that wing's temperature as unknown.")
P(f"4. Gating (SPEC 1.5: no charge below {T_CHG[0]:.0f} C or above {T_CHG[1]:.0f} C): while the bank is charging, open the port of a wing whose reading is outside the window or unknown; close it again with hysteresis. "
  "This is firmware only: **with no firmware the ports are open (PORTn_EN pulled down), so a wing pack is never charged without its temperature being read.** Pack A keeps the charger's own TS cut-off (section 9).")
P("5. The readings do not come through the MCU's ADC, so they are still available if GPIO40 to 47 are busy; they share bus A with the INA228 and the charger (`i2c_map.md`): a stalled bus A loses them together with the battery monitor.\n")

# ================================================================ 8. cost
P("## 8. Cost\n")
P(f"- Parts: 1 ADC, 1 bypass capacitor, and per dock 1 two-pin header, 5 resistors, 1 diode, 1 capacitor: 18 parts. No MCU pin. One I2C address (0x{ADC_ADDR:02X}).")
i_dock_max = solve(r_ntc(70), vdd=VDD[2], rpu=RPU * (1 - RTOL))[3]
P(f"- Standing current on the 3.3 V rail: 2 x {i_open * 1e6:.0f} uA with no wing, 2 x {i25 * 1e6:.0f} uA with both wings at 25 C (2 x {i_dock_max * 1e6:.0f} uA at 70 C and a 3.47 V rail), plus {ADC_IQ_PD[0] * 1e6:.1f} uA. `idle_budget.md` carries these rows.")
P("- A pull-up that is switched off when no reading is wanted would remove that current; it needs a pin, and there is none.\n")

# ================================================================ 9. pack A NTC on J101
P("## 9. Pack A's NTC on J101 (charger TS pin): the same question, not changed here\n")
P("Since D-018 pack A has no NTC lead of its own: a 10 k NTC is taped to the pack and comes to J101 on a 2-wire lead. In `B01_charger.yaml` J101.1 is the CHG_TS net (U101 pin 8, with RT1 9.09 k to REGN and RT2 226 k to ground) and J101.2 is GND, both direct.\n")
table(["Case", "What happens", "Limit", "Protected?"], [
    ["TS-side wire touches pack + (14.6 V)", "14.6 V straight onto U101 pin 8, from a source that can deliver amps", "TS absolute maximum 6 V (`bq25756.md` section 3, p.6)", "**No.** Nothing is between J101.1 and the pin"],
    ["TS-side wire at -14.6 V (reversed pack)", "-14.6 V on the pin", "-0.3 V (same table)", "**No**"],
    ["Return wire touches pack +", "pack + to board ground through the NTC wire and J101.2; the loop closes through J301's negative pin and does NOT pass through F301 (the fuse is in the positive lead)",
     "wire and the GH contact (1 A, `connectors.md`)", "**No.** Only the pack's own 7 A protection and polyswitch limit it"],
    ["Reversed J301 plug (the question in the previous issue)", "no longer reaches the NTC: the NTC is not connected inside the pack", "-", "not a case any more"],
])
P("What it would take, in the same way as section 2: a resistor in each leg of the lead (TS side and return) and a clamp on the TS node (to REGN / ground, or a 5.1 V zener). But here the series resistors are inside the threshold arithmetic: "
  "the BQ25756 compares TS as a fraction of REGN (`charger_bq25756.md` section 5), so every ohm added in series with the NTC moves the 0 C and 45 C points and RT1 / RT2 have to be re-solved; with 2 x 2.2 k the NTC's 4.9 k at 45 C would be barely half of the branch and the thresholds get less sharp. "
  "The alternative is to read pack A's NTC on the spare ADS1115 input (AIN2) through a third copy of section 2 and give the TS pin the fixed 10 k (R140): fully protected, but pack A then loses the charger's hardware 0 / 45 C cut-off, which is what makes charging safe with no firmware (PWR-006).\n")
P("**This needs a decision, so `B01_charger.yaml` is not changed: the QUESTION there is rewritten for the D-018 arrangement.** Recommendation: keep the hardware cut-off (resistors in both legs, clamp, RT1 / RT2 re-solved in `charger_bq25756.py` section 5 once the NTC part is known).\n")

# ================================================================ 10. open / not found
P("## 10. QUESTIONS and NOT FOUND\n")
for n, q in enumerate([
    "**NTC part number, tolerance and beta** for the three taped sensors (NOT FOUND; B 3380 assumed here and in the charger calc). Decides the firmware table and the TS divider.",
    "**ESD part for the two dock NTC pins (PRT-013)**: stand-off above 14.6 V, at J402 / J432. Not chosen; no datasheet in the repo.",
    "**J101 / TS protection** (section 9): for Adi, with the NTC part.",
    "Which dock pins carry the NTC and whether the dock's NTC pins can touch its power pins when a wing is offered up skew (the fault of section 5 would then be an everyday event, not a damaged lead): enclosure side.",
    "BAS21 leakage at low reverse voltage, 45 to 70 C (NOT FOUND in its sheet): bench item in section 6.",
    "ADS1115 single-ended offset maximum and input-impedance spread (NOT FOUND, `ads1115.md` section 12).",
    "Power rating of the generic 0603 and 1206 resistors (ASSUMED 0.1 W and 0.25 W; no datasheet file for generic resistors in this repo).",
    "GH top-entry pin 1 position on the footprint (same open point as J101, `connectors.md`).",
], 1):
    P(f"{n}. {q}")

pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("wrote", pathlib.Path(__file__).with_suffix(".md"))
print(f"pin +fault {v_pin_pos_w:.3f} V, -fault {v_pin_neg:.3f} V, open {vo[2]*1e3:.0f} mV, short {vs[2]*1e3:.1f} mV, i_open {i_open*1e6:.1f} uA, i25 {i25*1e6:.1f} uA, i70max {i_dock_max*1e6:.1f} uA, "
      f"stack {['%.2f' % v for v in tot_abs]}, R70 {r_ntc(70):.0f}")
