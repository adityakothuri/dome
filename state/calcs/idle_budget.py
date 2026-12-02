#!/usr/bin/env python3
"""Whole-board idle current at the battery, per power state (PWR-010: < 1 mA with the Pi off). Writes idle_budget.md.

Every line names the file its number comes from. 'max' is a datasheet maximum where one exists; where the
datasheet gives no maximum the typical value is doubled and the line is marked (2x typ, ASSUMED); where it gives
a maximum and no typical, the maximum is used in both columns and the line says so.
3.3 V current is referred to the battery with the fit from calcs/always_on.md section on battery current
(typical: 23 uA + 0.333 x I; pessimistic: 43 uA + 0.417 x I), which is itself an estimate, not a measurement.

Revised 2026-11-29 against the intent blocks as they stand after D-015 / D-016 / F-35 / F-36 (state/intent/B*.yaml, read-only).
Revised again the same day for D-017 (battery A input stage redesigned, calcs/battery_input_stage.md) and F-39.

Revised 2026-12-01 for D-022 item 1 (the 30 V Starlink boost is removed; CRITIC 2026-12-01 whole design, M3): the SL_BOOST_EN pull-down
R1220 leaves the enable table, the "parts chosen" table follows state/intent/B12_starlink.yaml as it now stands (read-only), and one line
OUTSIDE the totals says what a second battery A stage and the pack-isolation parts would add. Neither of those is decided; neither is counted.
"""
import pathlib

LIMIT = 1000.0      # uA, PWR-010 (state/requirements.json: "whole board idle with Pi off < 1 mA")


def bat(i33, pess=False):
    return (43 + 0.417 * i33) if pess else (23 + 0.333 * i33)


# name, typ uA, max uA, source
RAIL_ALWAYS = [
    ("RP2350B in P1.0 (core off, RAM kept, wake on GPIO or timer)", 166, 332, "datasheets/rp2350a.md power table (DS p.1344): typical only (2x typ, ASSUMED)"),
    ("Flash standby", 10, 60, "datasheets/w25q128jv.md (1 / 20 uA if firmware sends power-down)"),
    ("RTC, SHT40 idle, reset supervisor", 1, 3, "rv-3028-c7.md, sht40.md, tps3840.md: all under 1 uA typ"),
    ("Pi buck power-good pull-up R1008, 100 k (PG is low while the buck is off and its VIN is live)", 33, 35,
     "calcs/pi_rail.md section 8 (concern 15); intent B10_pi.yaml R1008. See note (a)"),
    ("Port sense parts, both ports OFF + shared references", 153, 262, "calcs/port_switch.md section 9"),
    ("Spare-current buffer U1303 TLV8802, both channels (new, F-36)", 0.64, 1.3,
     "datasheets/tlv8802.md section 5 (p.5): 320 nA typ / 650 nA max per channel at 3.3 V; intent B13_spares.yaml U1303"),
    ("NX138BK Q1701 (button LED switch) off-state leakage", 1, 1,
     "datasheets/nx138bk.md section 5 (p.7): IDSS 1 uA max at 60 V, 25 C. No typical and no figure above 25 C (NOT FOUND): the 25 C maximum is used in both columns"),
    ("Env port switch U1601 TPS2553, off", 0.1, 1, "datasheets/tps2553.md section 5 (p.6, p.7): supply current, switch off; intent B16_env.yaml U1601 (on +3V3_AON, not listed before)"),
]
INA_CONT = ("INA228 converting continuously", 640, 1100, "datasheets/ina228.md (p.5): 750 uA max at 25 C, 1.1 mA over temperature")
INA_SHDN = ("INA228 in shutdown between one-shot readings (about 1 % duty)", 9, 16, "datasheets/ina228.md: 2.8 / 5 uA shutdown + 1 % of active")
PORTS_ON_EXTRA = ("extra on the 3.3 V rail with both ports ON", 19, 22, "calcs/port_switch.md section 9 (80.7 - 71.0 per port)")
# Wing-pack NTC inputs (new, D-018 item 3; calcs/wing_ntc.md section 3, intent B04_ports.yaml R416..R419 / R446..R449, U465).
# Each channel: +3V3_AON - 47 k pull-up - node - (NTC + 2.2 k return resistor to GND, only with a wing docked) in parallel with the 4.7 k + 150 k + 33 k chain to GND.
NTC_RPU, NTC_CHAIN = 47e3, 4.7e3 + 150e3 + 33e3
NTC_R25, NTC_R70, NTC_RR = 10e3, 2.26e3, 2.2e3   # 10 k NTC at 25 C; 2.26 k at 70 C with B = 3380 ASSUMED (calcs/wing_ntc.md section 4); return resistor R420 / R450
par = lambda a, b: a * b / (a + b)
ntc_open = (3.3 / (NTC_RPU + NTC_CHAIN) * 1e6, 3.47 / ((NTC_RPU + NTC_CHAIN) * 0.99) * 1e6)                       # uA per channel, no wing
ntc_dock = (3.3 / (NTC_RPU + par(NTC_R25 + NTC_RR, NTC_CHAIN)) * 1e6, 3.47 / (NTC_RPU * 0.99 + par(NTC_R70 + NTC_RR, NTC_CHAIN)) * 1e6)  # uA per channel, wing docked: 25 C typ / 70 C max
NTC_OPEN = ("Wing NTC dividers, both channels, no wing docked (new, D-018)", 2 * ntc_open[0], 2 * ntc_open[1],
            "calcs/wing_ntc.md section 3: 3.3 V / (47 k + 187.7 k) per channel; max at 3.47 V and resistors 1 % low [calc]")
NTC_DOCK_EXTRA = ("extra on the 3.3 V rail with a wing pack's NTC on each dock (counted with 'both ports on')", 2 * (ntc_dock[0] - ntc_open[0]), 2 * (ntc_dock[1] - ntc_open[1]),
                  "calcs/wing_ntc.md section 3: typ with both NTCs at 25 C (10 k), max at 70 C (2.26 k, B3380 ASSUMED) and 3.47 V [calc]")
ADS_PD = ("ADS1115 U465 in power-down between single-shot readings (new, D-018)", 0.5, 5.0,
          "datasheets/ads1115.md section 5 (p.6): power-down 0.5 uA typ, 2 uA max at 25 C, 5 uA max over temperature; 150 uA while converting (about 8 ms per reading at 128 SPS) is not counted")
RAIL_ALWAYS += [NTC_OPEN, ADS_PD]
# ADC pad clamps D1202 (SL_IMON) and D1203 (SL_VOUT_SENSE) = BAT54HT1G, cathode on +3V3_AON (intent B12_starlink.yaml, PROPOSED 2026-11-30).
# Both STAY after D-022 (B12_starlink.yaml as revised 2026-12-01; starlink_direct.md 7.2).
# With the Starlink off both lines sit at 0 V (R1205 + R1206 and R1227 to ground), so each diode is reverse biased by the full rail, always.
# datasheets/bat54ht1g.md section 5: the only guaranteed leakage is 2 uA max at VR 25 V, 25 C (p.2). At 3.3 V, Figure 3 (p.3) [curve, typical]:
# about 2 nA at 25 C, 0.25 uA at 85 C, 25 uA at 125 C. No maximum above 25 C or below 25 V.
BAT54_TYP = {25: 0.002, 85: 0.25, 125: 25.0}     # uA each, typical, at 3.3 V
BAT54_MAX25 = 2.0                                # uA each, the 25 C / 25 V maximum
CLAMPS = ("ADC clamp diodes D1202 + D1203, BAT54HT1G, 2 parts, reverse biased by the rail (new, parts chosen 2026-11-30)", 2 * BAT54_TYP[25], 2 * BAT54_MAX25,
          "datasheets/bat54ht1g.md section 5: typ column = 2 nA each at 3.3 V, 25 C (Fig. 3, p.3) [curve]; max column = the only guaranteed row, 2 uA each at 25 V, 25 C (p.2). "
          "Hot: 0.25 uA each typical at 85 C [curve], no maximum (NOT FOUND). Both stay after D-022: intent B12_starlink.yaml D1202, D1203; calcs/starlink_direct.md 7.2")
RAIL_ALWAYS += [CLAMPS]
# Issue of 2026-11-30 (parts chosen that day, boost still present), for the before / after lines of the D-022 revision:
# state/calcs/idle_budget.md as committed before this revision (git: the file at 9f6831b), rounded as printed there.
PREV_1130 = {"typ": (262, 646), "worst": (532, 1226), "worst_poly": (1624, 2318),
             "A": (472, 984, 2076), "B": (646, 1226, 2318), "C": (262, 532, 1624), "D": (436, 774, 1866)}   # typ, worst, worst + polymers
N_PD_1130 = 17      # enable pull-downs in that issue (with R1220)
# Issue before that, for the before / after lines of the 2026-11-30 revision: state/calcs/idle_budget.md as generated for D-018
PREV = {"typ": (262, 646), "worst": (531, 1224), "worst_poly": (1623, 2316), "A": (472, 983), "B": (646, 1224), "C": (262, 531), "D": (436, 772)}

# D302 (PMEG10010ELR, anode GND, cathode BAT_BANK) STILL EXISTS in B03_hub.yaml after D-017 (checked 2026-11-29: components D302, nets
# BAT_BANK and GND). Its role changed from clamp to leakage return; it is reverse biased by the bus all the time, as before.
# D303 (same part, anode GND, cathode HUB_RB_CLK) is new with D-017 and is reverse biased by the common-source node (bus voltage) through
# R310 + R311 whenever the stage is on (battery_input_stage.md 4.4): same bias, same leakage figure.
# The stage's own total (battery_input_stage.md 4.8: 68.6 / 91.4 uA) is the sum of its first three rows only (45 + 21.2 + 2.4 and
# 65 + 23.8 + 2.7); its fourth row, the diode and small-FET leakage, is NOT in that total. So D302 keeps its line and D303 gets one.
# datasheets/pmeg10010elr.md section 5: IR typ 4 nA at 10 V, 25 C (Table 7, p.5); about 0.1 uA at 60 C (log interpolation in that
# file, not a datasheet value); about 1 uA at 85 C, 10 to 15 V (Fig. 5, p.6) [curve]. NO maximum is given at 10 to 15 V or at 60 / 85 C.
D302_TYP = {25: 0.004, 60: 0.1, 85: 1.0}
Q304_ICEX = 0.05    # uA, MMBT3904L collector cutoff maximum (datasheets/mmbt3904l.md section 5, p.2; calcs/battery_input_stage.md 4.4)
D302_X = 7.0        # ASSUMED: max / typ ratio of the only hot maximum in the sheet (500 uA / 70 uA at 100 V, 125 C, p.5), as calcs/battery_side.md section 4.2

BAT_ALWAYS = [
    ("Battery A input stage, on (D-017): U301 45 / 65 + enable network R305 / R308 / R309 with the EN pin sink 21.2 / 23.8 + Q303 gate divider 2.4 / 2.7", 68.6, 91.4,
     "calcs/battery_input_stage.md section 4.8 (typ at 13.3 V, max at 14.6 V). Was 45 / 65 uA, controller only (datasheets/lm74502.md p.5)"),
    ("Load disconnect controller, off", 0.9, 1.5, "datasheets/lm74502.md (p.5)"),
    ("Two port controllers, off, + FET leakage", 1.8, 5.0, "calcs/port_switch.md section 9"),
    ("BQ25756 battery pins, no PV", 17, 34, "datasheets/bq25756.md 5.8 (p.8): typical only (2x typ, ASSUMED)"),
    ("INA228 VBUS input, 1 Mohm", 12.8, 14.6, "datasheets/ina228.md (p.5), at 12.8 / 14.6 V"),
    ("Battery TVS leakage", 1, 2, "datasheets/tvs_bat_smdj16a.md"),
    ("Diode-OR and FET leakages", 0.5, 5, "calcs/always_on.md, bsc070n10ls5.md (25 C limits)"),
    ("Leakage-return diode D302 PMEG10010ELR at 14.6 V (kept by D-017; not in the stage total)", D302_TYP[25], D302_TYP[85] * D302_X,
     "datasheets/pmeg10010elr.md section 5 (p.5, Fig. 5 p.6): typ column = 25 C typical; max column = 85 C typical [curve] x 7 (ASSUMED, the sheet gives NO maximum). See section 'Diodes D302, D303, D305'"),
    ("Gate-clamp feed diode D303 PMEG10010ELR at 14.6 V (new, D-017; not in the stage total) + Q304 collector cutoff", D302_TYP[25] + Q304_ICEX, D302_TYP[85] * D302_X + Q304_ICEX,
     "same part and bias as D302 (calcs/battery_input_stage.md 4.4, 4.8 fourth row); Q304 MMBT3904L 50 nA max (datasheets/mmbt3904l.md section 5, p.2), no typical: maximum in both columns"),
    ("Enable clamp diode D305 PMEG10010ELR at about 4.9 V (added after the battery-stage critic; not in the stage total)", D302_TYP[25], D302_TYP[85] * D302_X,
     "intent B03_hub.yaml D305 (anode GND, cathode on the enable delay node HUB_RB_ENF, one third of the pack voltage); same leakage figures as D302, which are for 10 to 15 V, so an upper estimate at 4.9 V. "
     "Its leakage is drawn through the 440 k enable feed and adds to the battery current by at most its own value"),
    ("NX138BK Q105 (FB leg) and Q106 (ICHG leg) off-state leakage, 2 parts", 2, 2,
     "datasheets/nx138bk.md section 5 (p.7): IDSS 1 uA max each at 60 V, 25 C; no typical, nothing above 25 C (NOT FOUND): 25 C maximum in both columns. "
     "Q105 is bounded at 18.9 uA by R110 + R112 whatever the FET does. Whether the ICHG pin is biased with no PV is NOT FOUND"),
]
PORTS_ON_BAT = ("two port controllers ON + dividers, instead of off", 141.6 - 1.8, 192.8 - 5.0, "calcs/port_switch.md section 9")

# Charger output polymers. Intent B01_charger.yaml after D-016 F3: C127, C137 (CHG_OUT) and C128, C138 (CHG_BAT), all 35SVPF39M;
# the 25 V polymers (2 x 25SVPF100M) are gone. All four sit on the battery through the 5 mohm RBAT_SNS and the fitted link JP101.
# datasheets/bulk_caps.md section B1 (svpf p.2, note 4): leakage 273 uA MAX each, "after 2 minutes", at rated voltage. No typical value,
# no value at reduced voltage (bulk_caps.md NOT FOUND list).
N_POLY, POLY_MAX_EACH = 4, 273.0
OSCON = (f"Charger output polymer capacitors, {N_POLY} x 35SVPF39M (C127, C137, C128, C138)", None, N_POLY * POLY_MAX_EACH,
         "datasheets/bulk_caps.md section B1 and concern 5 (svpf p.2, note 4): 273 uA max each at rated voltage (35 V) after 2 minutes; no typical value, no value at 14.6 V")

# Switched FB leg (D-016 F12): R112 523 k returns to GND through Q105, not to FBG. With no PV, FBG is high-impedance
# (datasheets/bq25756.md 5.1, p.4), so the only path is battery -> R110 249 k -> R112 523 k -> Q105 -> GND while CHG_VABS is high.
R110, R112 = 249e3, 523e3       # intent B01_charger.yaml R110, R112
FB_LEG = ("switched FB leg ON (CHG_VABS high) with no PV: only if firmware leaves it on", 12.8 / (R110 + R112) * 1e6, 14.6 / (R110 + R112) * 1e6,
          "DECISIONS.md D-016 F12; intent B01_charger.yaml Q105 note; [calc] V / (249 k + 523 k) at 12.8 / 14.6 V")

# CE pull-down R122 is 4.7 k since F-40 (intent B01_charger.yaml R122; 10 k, then 8.2 k in F-39). It carries current only while the MCU drives
# CHG_CE_N high (charger disabled). 3.3 V rail taken as 3.3 V typ / 3.47 V max (the figure the block files use).
R122, R122_F39 = 4.7e3, 8.2e3
CE_HI = (f"CHG_CE_N held high by the MCU (charger disabled) with no PV, through R122 {R122/1e3:g} k: only if firmware holds that state at night",
         0.333 * 3.3 / R122 * 1e6, 0.417 * 3.47 / R122 * 1e6,
         f"intent B01_charger.yaml R122 (F-40: {R122/1e3:g} k; was {R122_F39/1e3:g} k, 10 k before); [calc] V / {R122/1e3:g} k on the 3.3 V rail, referred to the battery at 0.333 / 0.417")
CE_HI_F39 = (0.333 * 3.3 / R122_F39 * 1e6, 0.417 * 3.47 / R122_F39 * 1e6)

# Every enable pull-down that the block files give as 4.7 k since F-40 (PHASE1_FINDINGS F-39 / F-40; the same 17 nets calcs/gpio_map.py reads).
# (net, resistor, block file, level in the idle state of this file, when the MCU drives it high)
PD_VAL = 4.7e3
PULLDOWNS = [
    ("CHG_CE_N", "R122", "B01_charger.yaml", "low (charger enabled; nothing to charge from at night)", "only if firmware disables the charger: CONDITIONAL line above"),
    ("CHG_VABS", "R113", "B01_charger.yaml", "low (13.5 V hold level)", "while the absorb level is selected; with no PV only if firmware leaves it on (it then also costs the FB leg line above)"),
    ("CHG_ICHG_HI", "R116", "B01_charger.yaml", "low (low charge ceiling)", "while the high charge ceiling is selected (daytime)"),
    ("LOAD_EN", "R601", "B03_hub.yaml", "low (load disconnect open, the state of this file)", "**whenever the load disconnect is closed**: every state in which a load runs, including the night state of note (a)"),
    ("PORT1_EN", "R409", "B04_ports.yaml", "low", "for microseconds, during the arm sequence (calcs/port_switch.md 4.4)"),
    ("PORT1_ARM", "R410", "B04_ports.yaml", "low", "arm pulse only"),
    ("PORT2_EN", "R439", "B04_ports.yaml", "low", "as port 1"),
    ("PORT2_ARM", "R440", "B04_ports.yaml", "low", "arm pulse only"),
    ("PI_5V_EN", "R1007", "B10_pi.yaml", "low (Pi off)", "while the Pi is on"),
    ("PI_SHDN_REQ", "R1019", "B10_pi.yaml", "low", "during a shutdown request"),
    ("SL_SW_EN", "R1211", "B12_starlink.yaml", "low (Starlink off)", "while the Starlink is on"),
    ("SP1_EN", "R1304", "B13_spares.yaml", "low", "while spare output 1 is on"),
    ("SP2_EN", "R1314", "B13_spares.yaml", "low", "while spare output 2 is on"),
    ("AM_EN", "R1402", "B14_audiomoth.yaml", "low", "while the AudioMoth port is on"),
    ("ENV_EN", "R1602", "B16_env.yaml", "low", "while the env port is on"),
    ("BTN_LED", "R1703", "B17_ui.yaml", "low", "while the button LED is lit (PWM: times the duty)"),
]
PD_33 = (3.3 / PD_VAL * 1e6, 3.47 / PD_VAL * 1e6)                    # uA on the 3.3 V rail, typ / max rail
PD_BAT = (0.333 * PD_33[0], 0.417 * PD_33[1])                        # uA at the battery, marginal

# NOT IN THE NETLIST, NOT IN THE TOTALS (D-021 item 4, D-024, D-026 item 2): a second battery A input stage and the pack-isolation parts.
# D-026 item 2 (1 Dec 2026, about 23:00) decides the CLASS of pack isolation (two-rail ideal diodes, "A1"); the circuit is still a proposal
# (calcs/pack_isolation_a1.md, under review) and no block file has it. D-026 item 1: the boost may return if it fits; it would not change
# the totals here (it sits behind the open Starlink switch in the idle state), only bring R1220 back into the enable table.
# Second stage: the D-017 stage figure again (BAT_ALWAYS row 0: 68.6 / 91.4 uA, calcs/two_pack_a.md section 0 quoting battery_input_stage.md 4.8)
# plus two more reverse-biased PMEG10010ELR at the ASSUMED hot maximum (two_pack_a.md 5.4: "two more reverse-biased diodes at the ASSUMED 7 uA
# hot maximum each. The bus diode D302 is shared and not doubled").
STAGE2 = (BAT_ALWAYS[0][1] + 2 * D302_TYP[25], BAT_ALWAYS[0][2] + 2 * D302_TYP[85] * D302_X)
# Pack isolation, variant A1: results QUOTED from calcs/pack_isolation_a1.md section 7 (its table; it already contains the second stage). Not recomputed here.
# case -> (today with the second stage: typ, worst, worst + polymers; A1 gated by VLOAD: typ, worst; A1 always enabled: typ, worst), uA
ISO_A1 = {"A": ((541, 1089, 2181), (537, 1094), (701, 1361)), "B": ((715, 1331, 2423), (716, 1362), (1044, 1896))}

# Battery A: PR-CU-R567, 84 Wh, 12.8 V 6.6 Ah (DECISIONS.md D-018; vendor page, not measured). Wing packs: LF-H1P6S4R2WRH-V1, 57.6 Wh each
# (D-018); their capacity in Ah is 57.6 / 12.8 = 4.5 Ah [calc]. Kit = A + two wings = 199.2 Wh, 15.6 Ah.
PACK_WH, PACK_AH = 84.0, 6.6
WING_WH, WING_AH = 57.6, 57.6 / 12.8
KIT_WH, KIT_AH = PACK_WH + 2 * WING_WH, PACK_AH + 2 * WING_AH
OLD_PACK_AH = 4.5      # CU-JAS351 (D-015), previous issue


def total(ina, ports_on):
    r_t = sum(x[1] for x in RAIL_ALWAYS) + ina[1] + ((PORTS_ON_EXTRA[1] + NTC_DOCK_EXTRA[1]) if ports_on else 0)
    r_m = sum(x[2] for x in RAIL_ALWAYS) + ina[2] + ((PORTS_ON_EXTRA[2] + NTC_DOCK_EXTRA[2]) if ports_on else 0)
    b_t = sum(x[1] for x in BAT_ALWAYS) + (PORTS_ON_BAT[1] if ports_on else 0)
    b_m = sum(x[2] for x in BAT_ALWAYS) + (PORTS_ON_BAT[2] if ports_on else 0)
    return r_t, r_m, b_t + bat(r_t), b_m + bat(r_m, True)


def days(ua, ah=None):
    return (PACK_AH if ah is None else ah) * 1e6 / ua / 24.0


CASES = [("A. INA228 continuous, ports off", INA_CONT, False), ("B. INA228 continuous, both ports on", INA_CONT, True),
         ("C. INA228 duty-cycled, ports off", INA_SHDN, False), ("D. INA228 duty-cycled, both ports on", INA_SHDN, True)]
res = {}
for label, ina, on in CASES:
    res[label[0]] = total(ina, on)
typ_lo, typ_hi = min(v[2] for v in res.values()), max(v[2] for v in res.values())
w_lo, w_hi = min(v[3] for v in res.values()), max(v[3] for v in res.values())
poly = OSCON[2]

L = ["# Idle budget: battery current with the Pi off (PWR-010)\n",
     "Generated by `state/calcs/idle_budget.py`. **Every number here is from datasheets and estimates; none is measured.** "
     "The conversion from 3.3 V current to battery current uses the estimate in `calcs/always_on.md` (no datasheet efficiency data exists at this operating point). "
     "State: night, no PV, Pi off, Starlink off, spare outputs off, AudioMoth and env port off, load disconnect open, MCU asleep.\n",
     "## Changes in this revision (2026-12-01, D-022 item 1: the 30 V Starlink boost is removed)\n",
     "Asked for by the whole-design review (`state/CRITIC/2026-12-01_whole_design.md`, M3: \"one battery stage, boost present\"). Block file read: `state/intent/B12_starlink.yaml` as revised on 2026-12-01 (read-only).\n",
     "1. **What the boost had in this budget: nothing in the totals.** The idle state has the Starlink switch open, so SL_VIN and everything behind it sat at 0 V: the LM5123, its capacitors (ceramics and the polymers C1213, C1234, C1235) "
     "and its dividers never had a row, and none is removed (`starlink_direct.md` 7.2: \"LM5123 behind the open switch: 0\"). The LM74910 has no row either: its supply is VLOAD, which is dead with the load disconnect open.",
     f"2. **Removed: R1220, the SL_BOOST_EN pull-down**, from the enable table ({len(PULLDOWNS)} pull-downs now, {N_PD_1130} before). It drew nothing in the idle state (net low); while the dish is on, the board draws {PD_BAT[0]:.0f} / {PD_BAT[1]:.0f} uA less at the battery.",
     "3. **Kept: the two ADC clamps D1202, D1203** (both stay in B12). **Re-pointed in the \"parts chosen\" table, still 0 V across them in idle and still not counted:** D1201 (SS54) is now on SL_OUT at J1201; "
     "D1204 is now an SMDJ16A (was 5.0SMDJ36A); the boost sense resistor R1212 is gone from the series-element row; C1209 (4.7 uF, SL_OUT) added to the list.",
     f"4. **Totals, before -> after (uA at the battery):** " + "; ".join(
         f"case {c_} typical {PREV_1130[c_][0]} -> {res[c_][2]:.0f}, worst {PREV_1130[c_][1]} -> {res[c_][3]:.0f}, worst with the polymers {PREV_1130[c_][2]} -> {res[c_][3] + poly:.0f}" for c_ in "ABCD")
     + f". **Change: {max(abs(res[c_][2] - PREV_1130[c_][0]) for c_ in 'ABCD'):.0f} uA typical, {max(abs(res[c_][3] - PREV_1130[c_][1]) for c_ in 'ABCD'):.0f} uA worst (rounding of the printed figures only).** "
     f"Against the 1 mA of PWR-010: typical {typ_lo:.0f} to {typ_hi:.0f} uA, inside; worst without the polymers {w_lo:.0f} to {w_hi:.0f} uA, case B over; worst with the polymers {w_lo + poly:.0f} to {w_hi + poly:.0f} uA, every case over. "
     "**The PWR-010 verdict is unchanged: not shown to pass; not marked.**",
     f"5. **NOT in the totals, because not in the netlist (D-021 item 4; D-024; D-026 item 2 decides the isolation class, the circuit is still a proposal):** a second battery A input stage would add {STAGE2[0]:.1f} uA typical / {STAGE2[1]:.1f} uA maximum "
     f"(case A {res['A'][2] + STAGE2[0]:.0f} / {res['A'][3] + STAGE2[1]:.0f} uA, over the line on the worst column); the pack-isolation parts move case A to {ISO_A1['A'][1][0]} / {ISO_A1['A'][1][1]} uA if gated, "
     f"{ISO_A1['A'][2][0]} / {ISO_A1['A'][2][1]} uA if always enabled. New section \"Not in the netlist, not counted\" below, from `two_pack_a.md` section 0 and `pack_isolation_a1.md` section 7.",
     "5a. **D-026 item 1 (1 Dec 2026, about 23:00): the boost may come back if a passing floorplan has room.** If it does, R1220 returns to the enable table and the totals stay as they are: in the idle state the boost sits behind the open Starlink switch at 0 V.",
     "6. **Not updated here (outside this revision's scope, flagged):** item 8 and item 9 of \"What this says\" still use battery A = PR-CU-R567, 84 Wh (D-018). D-021 item 1 and D-022 item 5 make battery A two LF-H packs; "
     "the autonomy table for that is in `two_pack_a.md` 5.4, not here.\n",
     "## Changes in the revision of 2026-11-30 (parts chosen the same day: `state/OPEN_PARTS.md`)\n",
     f"1. **Added on the 3.3 V rail: the two ADC clamp diodes D1202, D1203 (BAT54HT1G)**, {CLAMPS[1]:.3f} uA typ / {CLAMPS[2]:.0f} uA max on the rail, {0.333 * CLAMPS[1]:.3f} / {0.417 * CLAMPS[2]:.1f} uA at the battery. "
     "They were in the NOT FOUND list as \"no part, no datasheet\". The maximum is the sheet's only guaranteed row (25 V, 25 C); hot there is a typical curve only.",
     "2. **Checked and not added (0 V across them in the idle state):** SS54 at D1201 (SL_VIN, behind the LM74910 switch) and at D1301 / D1302 (spare outputs, behind the TPS16630s); "
     "5.0SMDJ36A at D1204 (SL_OUT); 10TPB150ML at C1403 (AM_VBUS, behind U1401, whose input is the Pi's 5 V rail). New section \"Parts chosen on 2026-11-30\" gives each one's net, why it is unbiased, and its on-state figure.",
     "3. **Port FETs are BSC014N06NS:** the row \"Two port controllers, off, + FET leakage\" does not move (1 uA maximum at 25 C for the new part as for the old; `port_switch.md` section 9 re-run). "
     "Hot, the new part's limit is 100 uA at 125 C and 60 V (the old one 50 uA at 40 V); nothing at 60 C for either.",
     "4. ADS1115: already in the budget, unchanged.",
     f"5. **Headline:** typical {typ_lo:.0f} to {typ_hi:.0f} uA (was {PREV['typ'][0]} to {PREV['typ'][1]}); worst case {w_lo:.0f} to {w_hi:.0f} uA before the polymers (was {PREV['worst'][0]} to {PREV['worst'][1]}); "
     f"with the polymers at their datasheet limit {w_lo+poly:.0f} to {w_hi+poly:.0f} uA (was {PREV['worst_poly'][0]} to {PREV['worst_poly'][1]}). "
     f"Case A worst {res['A'][3]:.0f} uA (was {PREV['A'][1]}): still inside 1 mA by {LIMIT - res['A'][3]:.0f} uA. **The PWR-010 verdict is unchanged** (section \"Is the 1 mA line met?\").\n",
     "## Changes in the revision before (2026-11-30, D-018: battery A = PR-CU-R567 84 Wh, kit 199 Wh, wing NTC inputs)\n",
     f"1. **Battery A is {PACK_WH:.0f} Wh / {PACK_AH} Ah (was 57.6 Wh / {OLD_PACK_AH} Ah); the kit with both wing packs is {KIT_WH:.0f} Wh / {KIT_AH:.1f} Ah.** Section \"What this says\" item 8 is now a table of self-drain and idle autonomy for both.",
     f"2. **New on the 3.3 V rail: the two wing NTC dividers and the ADS1115 (`wing_ntc.md`).** With no wing docked {NTC_OPEN[1]:.0f} / {NTC_OPEN[2]:.0f} uA on the rail "
     f"({0.333 * NTC_OPEN[1]:.0f} / {0.417 * NTC_OPEN[2]:.0f} uA at the battery) plus {ADS_PD[1]} / {ADS_PD[2]:.0f} uA for the converter in power-down; with a wing NTC on each dock a further {NTC_DOCK_EXTRA[1]:.0f} / {NTC_DOCK_EXTRA[2]:.0f} uA "
     f"({0.333 * NTC_DOCK_EXTRA[1]:.0f} / {0.417 * NTC_DOCK_EXTRA[2]:.0f} uA at the battery), counted in the \"both ports on\" cases.",
     "3. Everything else is as in the previous revision, whose list follows.\n",
     "## Changes in the revision of 2026-11-29 (after D-017, F-39 and F-40)\n",
     "1. **Battery A input stage (U301) is 68.6 uA typical / 91.4 uA maximum** (`battery_input_stage.md` section 4.8), replacing the 45 / 65 uA of the controller alone. "
     "The figure contains the controller, the enable network through the plug loop (with the EN pin sink) and the Q303 gate divider.",
     "2. **D302 stays.** It still exists in `B03_hub.yaml` after D-017 (anode GND, cathode BAT_BANK), now as the leakage return, not as a clamp; its row is kept and renamed. "
     "The stage's 68.6 / 91.4 uA does not contain it (that total leaves out its own leakage row).",
     f"3. **Added: D303 (gate-clamp feed diode, same PMEG10010ELR) with Q304's collector cutoff**, {D302_TYP[25] + Q304_ICEX:.3f} uA typ / {D302_TYP[85] * D302_X + Q304_ICEX:.2f} uA max. "
     "It is the only always-biased part of the new stage that the stage figure leaves out and that carries bias in normal use. Checked and not added: D304 (in parallel with the conducting Q301, no reverse voltage), "
     "Q303 (on, no off-state leakage path), R303 (no voltage across it with the pack on the bus), C304 and C305 (ceramic, no leakage figure in any file).",
     f"3a. **Added: D305 (enable clamp diode, PMEG10010ELR), new in `B03_hub.yaml` after the battery-stage critic** (DECISIONS D-017 as amended): {D302_TYP[25]:.3f} uA typ / {D302_TYP[85] * D302_X:.0f} uA ASSUMED hot maximum. "
     f"`battery_input_stage.md` 4.8 does not know this part yet. For the budget it is nothing; for the enable threshold it is not: {D302_TYP[85] * D302_X:.0f} uA through the divider's 147 k source would lower EN by "
     f"{D302_TYP[85] * D302_X * 1e-6 * 146.7e3:.1f} V (about {D302_TYP[85] * 1e-6 * 146.7e3:.2f} V at the 1 uA typical figure): the block file already asks for that recheck, in that calc, not here.",
     f"4. **F-40: every enable pull-down is {PD_VAL/1e3:g} k (17 resistors); the conditional CE line is recomputed for R122 {R122/1e3:g} k:** {CE_HI[1]:.0f} / {CE_HI[2]:.0f} uA at the battery if firmware holds the charger disabled (CE high) with no PV "
     f"(it was {CE_HI_F39[0]:.0f} / {CE_HI_F39[1]:.0f} uA with {R122_F39/1e3:g} k). Not in the totals.",
     f"4a. **New section \"Enable pull-downs\":** all 17 listed with the current each takes when its net is driven high ({PD_33[0]:.0f} / {PD_33[1]:.0f} uA on the 3.3 V rail, {PD_BAT[0]:.0f} / {PD_BAT[1]:.0f} uA at the battery). "
     "In the state this file budgets none is high. **LOAD_EN is high whenever the load disconnect is closed: R601 alone then costs "
     f"{PD_BAT[0]:.0f} / {PD_BAT[1]:.0f} uA at the battery**, which the totals below do not contain (they are for the load disconnect open).",
     "5. Earlier the same day (kept): four 35SVPF39M polymers at 273 uA max each; TLV8802 buffer; conditional switched FB leg; NX138BK rows; env port switch; PG pull-up 100 k.",
     f"6. **Headline (as it stood after D-018):** typical {PREV['typ'][0]} to {PREV['typ'][1]} uA and worst case {PREV['worst'][0]} to {PREV['worst'][1]} uA before the polymers (the issue before the wing NTC inputs: 252 to 608 and 516 to 1165); "
     f"with the polymers at their datasheet limit the worst case was {PREV['worst_poly'][0]} to {PREV['worst_poly'][1]} uA (before that: 1608 to 2257).\n",
     "## On the 3.3 V rail\n", "| Item | Typ (uA) | Max (uA) | Source |", "|---|---|---|---|"]
for n, t, m, s in RAIL_ALWAYS + [INA_CONT, INA_SHDN, PORTS_ON_EXTRA, NTC_DOCK_EXTRA]:
    L.append(f"| {n} | {t:g} | {m:g} | {s} |")
L += ["",
      "Note (a): PG is high-impedance when the buck's VIN is below 2 V (`pi_rail.md` section 8, TPS56837 Table 6-2, p.16). In the state of this file the load disconnect is open, "
      "VLOAD is dead and this row is then 0; it is kept in the sums because it flows whenever the Pi is off with the load disconnect closed (the usual night state while the Starlink schedule runs).",
      "",
      "## Straight from the battery\n", "| Item | Typ (uA) | Max (uA) | Source |", "|---|---|---|---|"]
for n, t, m, s in BAT_ALWAYS + [PORTS_ON_BAT]:
    L.append(f"| {n} | {t:g} | {m:g} | {s} |")
L.append(f"| {OSCON[0]} | not stated | {OSCON[2]:g} | {OSCON[3]} |")
L.append(f"| CONDITIONAL, not in the totals: {FB_LEG[0]} | {FB_LEG[1]:.1f} | {FB_LEG[2]:.1f} | {FB_LEG[3]} |")
L.append(f"| CONDITIONAL, not in the totals: {CE_HI[0]} | {CE_HI[1]:.0f} | {CE_HI[2]:.0f} | {CE_HI[3]} |")
L += ["",
      "### Diodes D302, D303, D305 against temperature (`pmeg10010elr.md` section 5; reverse voltage 10 to 15 V; figures per diode)\n",
      "| Junction temperature | Typical leakage (uA) | Basis | Maximum |",
      "|---|---|---|---|",
      f"| 25 C | {D302_TYP[25]:.3f} | Table 7 (p.5), typ at 10 V | not given (the only 25 C maximum is 150 nA at 100 V) |",
      f"| 60 C | {D302_TYP[60]:.1f} | log interpolation between the 25 C and 85 C curves, made in `pmeg10010elr.md`: an estimate, not a datasheet figure | not given |",
      f"| 85 C | {D302_TYP[85]:.1f} | Fig. 5 (p.6) [curve] | not given; {D302_TYP[85]*D302_X:.0f} uA if the 125 C max / typ ratio of {D302_X:.0f} applied (ASSUMED) |",
      "",
      f"The three diodes (D302, D303, D305) do not move the result: at most {3*D302_TYP[85]*D302_X:.0f} uA ASSUMED hot together, {100*3*D302_TYP[85]*D302_X/LIMIT:.1f} % of the 1 mA line. "
      "D702 (same part, the solar leg of the diode-OR) is reverse biased by the battery at night as well; it is inside the \"Diode-OR and FET leakages\" row.",
      "",
      "## Parts chosen on 2026-11-30: which are biased in the idle state\n",
      "State of this file: night, no PV, Pi off, Starlink off, spare outputs off, AudioMoth off, load disconnect open. Nets and positions are from the block files (read-only).\n",
      "| Part | Position and net | Voltage across it in the idle state | In the budget? | Figure when its net is live |",
      "|---|---|---|---|---|",
      f"| BAT54HT1G, D1202 / D1203 | anode SL_IMON / SL_VOUT_SENSE, cathode +3V3_AON (`B12_starlink.yaml`) | the whole rail, reverse, always (lines at 0 V with the Starlink off) | **yes, new row:** {CLAMPS[1]:.3f} / {CLAMPS[2]:.0f} uA on the rail | "
      f"{BAT54_TYP[25]*1e3:.0f} nA typ at 25 C, {BAT54_TYP[85]} uA typ at 85 C each [curve]; {BAT54_MAX25:.0f} uA max at 25 V, 25 C (`bat54ht1g.md`) |",
      "| SS54, D1201 | anode GND, cathode SL_OUT at J1201 since D-022 (`B12_starlink.yaml`; it was on SL_VIN). SL_OUT is behind Q1202 and the link JP1201; SL_VIN is \"0 V with SL_SW_EN low\" | 0 V | no | not given at 14.6 V; 1 mA (25 C) / 50 mA (100 C) at 40 V (`ss54.md`): an on-state loss, `starlink_direct.md` 7.1 |",
      "| SS54, D1301 / D1302 | anode GND, cathode SP1_OUT / SP2_OUT (`B13_spares.yaml`), behind U1301 / U1302 | 0 V with the outputs off (and VLOAD dead in this state) | no | same figures; `spares.md` section 6.1 |",
      "| SMDJ16A, D1204 (since D-022; was 5.0SMDJ36A) | cathode SL_OUT at J1201 (`B12_starlink.yaml`) | 0 V | no | 2 uA max at its 16 V stand-off (`tvs_bat_smdj16a.md` section 5, p.2), only while the output is on |",
      "| HMK325C7475KN-TE, C1209 (4.7 uF ceramic kept on SL_OUT, D-022) | SL_OUT to GND (`B12_starlink.yaml`) | 0 V | no | ceramic: no leakage figure in any file (NOT FOUND) |",
      "| 10TPB150ML, C1403 | AM_VBUS to GND (`B14_audiomoth.yaml`), output side of U1401 (TPS2553), whose input is +5V_PI | 0 V: the Pi rail is off, and U1401 is off | **no: not powered in idle** | 150 uA max after 5 min at rated voltage (`10tpb150ml.md`), only while the AudioMoth port is on |",
      "| BSC014N06NS, Q401 / Q402 / Q431 / Q432 | port switches, bus side drain on the bus through the shunt (`B04_ports.yaml`) | bus voltage across Q401 / Q431 with the port off | already in \"Two port controllers, off, + FET leakage\": unchanged | 1 uA max at 25 C, 10 uA typ / 100 uA max at 125 C, at 60 V (`bsc014n06ns.md`); nothing at 60 C |",
      "| CSS2H-2512 links and sense resistors (JP101, JP1002, JP1201, R1201) | series elements; the boost sense resistor R1212 (WSLP2512) is gone with D-022 | - | no leakage path | - |",
      "| KT-0603R, D1802 | status LED from LED_STATUS through R1805 (`B08_mcu.yaml`) | 0 V with the MCU asleep and the pin low | no | 0.9 to 1.5 mA while lit (`OPEN_PARTS.md` section 6) |",
      "| ADS1115, U465 | wing NTC converter on +3V3_AON | powered | already present (power-down row), unchanged | - |",
      "| PESD24VL1BA (four, dock NTC lines) | PROPOSED but NOT in the netlist (`OPEN_PARTS.md` section 7) | would sit on lines fed from +3V3_AON through 47 k | not counted | 1 nA typ / 50 nA max each at 24 V, 25 C (`OPEN_PARTS.md` section 7, from `pesd24vl1ba.md`): at most 0.2 uA for four if they are added |",
      "",
      f"The clamp diodes against temperature, per diode at 3.3 V (`bat54ht1g.md` Fig. 3, typical): {BAT54_TYP[25]*1e3:.0f} nA at 25 C, {BAT54_TYP[85]} uA at 85 C, {BAT54_TYP[125]:.0f} uA at 125 C. "
      f"Two diodes at the 85 C typical are {2*BAT54_TYP[85]:.1f} uA on the rail, under the {CLAMPS[2]:.0f} uA carried in the maximum column; a hot maximum does not exist in the sheet.",
      "",
      "## Totals at the battery (polymer capacitor leakage NOT included in the first two columns, see below)\n",
      "| Case | 3.3 V rail typ / max (uA) | Battery typ (uA) | Battery, every maximum and pessimistic conversion (uA) | Under 1 mA without the polymers? | Worst case + polymers at their datasheet limit (uA) | Under 1 mA with them? |",
      "|---|---|---|---|---|---|---|"]
for label, ina, on in CASES:
    rt, rm, bt, bm = res[label[0]]
    L.append(f"| {label} | {rt:.0f} / {rm:.0f} | **{bt:.0f}** | **{bm:.0f}** | typ {'yes' if bt < LIMIT else 'NO'}, worst {'yes' if bm < LIMIT else 'NO'} | "
             f"**{bm+poly:.0f}** | {'yes' if bm + poly < LIMIT else 'NO'} |")
L.append("")
L.append(f"With the switched FB leg left on, add {FB_LEG[1]:.0f} uA (typ) / {FB_LEG[2]:.0f} uA (max) to any row. "
         f"With CHG_CE_N held high at night, add {CE_HI[1]:.0f} / {CE_HI[2]:.0f} uA (the {R122/1e3:g} k pull-down R122; {CE_HI_F39[0]:.0f} / {CE_HI_F39[1]:.0f} uA with {R122_F39/1e3:g} k, {0.333*3.3/10e3*1e6:.0f} / {0.417*3.47/10e3*1e6:.0f} uA with 10 k): "
         f"that alone is {CE_HI[2]/LIMIT*100:.0f} % of the 1 mA line at worst. Firmware rule needed, CE low (or the pin released) whenever there is no PV. "
         "Every other enable pull-down is on a net that rests low in this state and draws nothing (section \"Enable pull-downs\" below).")
L += ["",
      f"## Enable pull-downs ({PD_VAL/1e3:g} k since F-40): which carry current, and when\n",
      f"All {len(PULLDOWNS)} are {PD_VAL/1e3:g} k in the block files ({N_PD_1130} before D-022: R1220 on SL_BOOST_EN went with the boost) (`PHASE1_FINDINGS.md` F-40; values as read by `calcs/gpio_map.py`). A pull-down takes current only while the MCU drives its net high: "
      f"3.3 V / {PD_VAL/1e3:g} k = {PD_33[0]:.0f} uA on the 3.3 V rail ({PD_33[1]:.0f} uA at 3.47 V), which is {PD_BAT[0]:.0f} uA typ / {PD_BAT[1]:.0f} uA pessimistic at the battery "
      f"(conversion 0.333 / 0.417, `calcs/always_on.md`) [calc]. With 8.2 k it was {0.333*3.3/8.2e3*1e6:.0f} / {0.417*3.47/8.2e3*1e6:.0f} uA, with 10 k {0.333*3.3/10e3*1e6:.0f} / {0.417*3.47/10e3*1e6:.0f} uA.\n",
      "| Net | Pull-down | Block file | Level in the idle state of this file | Driven high by the MCU | Battery current while high, typ / max (uA) |",
      "|---|---|---|---|---|---|"]
for net, ref, fn, idle, when in PULLDOWNS:
    L.append(f"| {net} | {ref} | `{fn}` | {idle} | {when} | {PD_BAT[0]:.0f} / {PD_BAT[1]:.0f} |")
L += ["",
      f"- **In the idle state of this file (night, no PV, Pi off, loads off, load disconnect open, MCU asleep) no MCU pin drives an enable net high: the {len(PULLDOWNS)} pull-downs add 0 uA.** "
      "This rests on firmware (and on the MCU's sleep state keeping its outputs low), not on hardware.",
      f"- **Nets that can be high in a night state, each {PD_BAT[0]:.0f} / {PD_BAT[1]:.0f} uA at the battery:** "
      "(1) CHG_CE_N if firmware holds the charger disabled (conditional line above); "
      "(2) CHG_VABS if firmware leaves the absorb level selected in the dark: the pull-down R113 then adds to the "
      f"{FB_LEG[1]:.0f} / {FB_LEG[2]:.0f} uA of the switched FB leg itself, {FB_LEG[1] + PD_BAT[0]:.0f} / {FB_LEG[2] + PD_BAT[1]:.0f} uA together (the FB-leg line above did not count R113 before); "
      "(3) CHG_ICHG_HI if left high in the dark; "
      "(4) **LOAD_EN in every state with the load disconnect closed**, for example the night state of note (a) while the Starlink schedule runs with the Pi off.",
      f"- **LOAD_EN is the one that matters for PWR-010 as written (\"whole board idle with Pi off\"):** if \"idle with the Pi off\" is read with the load disconnect closed, R601 adds {PD_BAT[0]:.0f} / {PD_BAT[1]:.0f} uA "
      f"and U601 runs (45 / 65 uA instead of 0.9 / 1.5 uA, `lm74502.md` p.5), together {PD_BAT[0] + 45 - 0.9:.0f} / {PD_BAT[1] + 65 - 1.5:.0f} uA on top of the totals above "
      f"(case A typical {res['A'][2]:.0f} -> {res['A'][2] + PD_BAT[0] + 45 - 0.9:.0f} uA; worst {res['A'][3]:.0f} -> {res['A'][3] + PD_BAT[1] + 65 - 1.5:.0f} uA, polymers not included; the off-state currents of the loads behind VLOAD come on top and are not summed here). "
      f"With the 10 k of the first issue the resistor part was {0.333*3.3/10e3*1e6:.0f} / {0.417*3.47/10e3*1e6:.0f} uA. Decision needed on which state PWR-010 means; a way out in hardware would be a latch or a higher pull-down on this one net, which reopens the erratum question.",
      "- Both ports on (cases B, D): PORTn_EN and PORTn_ARM still rest low, the port state is held by the flip-flop (`calcs/port_switch.md` 4.4): no pull-down current.",
      "- Not pull-downs but the same mechanism: the force-on jumpers JP601 (R602 1 k against R601) and JP1001 (R1022 2.2 k against R1007) draw "
      f"{3.47/(1e3+PD_VAL)*1e3:.2f} mA and {3.47/(2.2e3+PD_VAL)*1e3:.2f} mA from the 3.3 V rail while fitted (bench or emergency use only; `B03_hub.yaml`, `calcs/pi_rail.md` section 7)."]

# contributors, referred to the battery (marginal: 0.333 / 0.417 x the 3.3 V current)
contrib = [(n, 0.333 * t, 0.417 * m, "3.3 V rail") for n, t, m, s in RAIL_ALWAYS + [INA_CONT]]
contrib += [(n, t, m, "battery") for n, t, m, s in BAT_ALWAYS]
contrib.append(("3.3 V converter's own no-load input current (the fit's constant term)", 23, 43, "battery"))
contrib.sort(key=lambda x: -x[2])
L += ["",
      "## Not in the netlist, not counted: second battery A stage and pack isolation\n",
      "**None of this is in the totals above or in the verdict below.** Neither circuit is in a block file. D-021 item 4 (two battery A inputs) is not applied; D-024 with D-026 item 2 decides that packs must not be able to charge each other and names the class (two-rail ideal diodes, A1), "
      "but the circuit is still a proposal under review (`pack_isolation_a1.md`). The line is here so that the totals are not read as final.\n",
      "| What | Adds or gives (uA at the battery) | Case A typ / worst (line: 1000) | Case B typ / worst | Source |",
      "|---|---|---|---|---|",
      f"| Second battery A input stage, same circuit as the first (D-017) | +{BAT_ALWAYS[0][1]} typ / +{BAT_ALWAYS[0][2]} max for the stage, + two reverse-biased diodes at {2 * D302_TYP[25]:.3f} typ / {2 * D302_TYP[85] * D302_X:.0f} (ASSUMED hot maximum) = +{STAGE2[0]:.1f} / +{STAGE2[1]:.1f} | "
      f"{res['A'][2] + STAGE2[0]:.0f} / **{res['A'][3] + STAGE2[1]:.0f}** ({'OVER' if res['A'][3] + STAGE2[1] > LIMIT else 'inside'}); with the polymers {res['A'][3] + STAGE2[1] + poly:.0f} | "
      f"{res['B'][2] + STAGE2[0]:.0f} / **{res['B'][3] + STAGE2[1]:.0f}** ({'OVER' if res['B'][3] + STAGE2[1] > LIMIT else 'inside'}); with the polymers {res['B'][3] + STAGE2[1] + poly:.0f} | "
      "`two_pack_a.md` section 0 (stage figure, from `battery_input_stage.md` 4.8) and 5.4 (the diodes; its table has 541 / 1089 / 2181 and 715 / 1331 / 2423; a difference of 1 uA is rounding) [calc here from the same inputs] |",
      f"| Pack isolation, variant A1, on top of the second stage, diode controllers **gated by VLOAD** | as quoted | {ISO_A1['A'][1][0]} / **{ISO_A1['A'][1][1]}** ({'OVER' if ISO_A1['A'][1][1] > LIMIT else 'inside'}); polymers no longer on the battery at night | "
      f"{ISO_A1['B'][1][0]} / **{ISO_A1['B'][1][1]}** ({'OVER' if ISO_A1['B'][1][1] > LIMIT else 'inside'}) | `pack_isolation_a1.md` section 7, QUOTED, not recomputed |",
      f"| the same, diode controllers **always enabled** | as quoted | {ISO_A1['A'][2][0]} / **{ISO_A1['A'][2][1]}** ({'OVER' if ISO_A1['A'][2][1] > LIMIT else 'inside'}) | "
      f"{ISO_A1['B'][2][0]} / **{ISO_A1['B'][2][1]}** ({'OVER' if ISO_A1['B'][2][1] > LIMIT else 'inside'}) | `pack_isolation_a1.md` section 7, QUOTED |",
      "",
      "- `pack_isolation_a1.md` section 7 takes the charger's battery pins (17 / 34 uA) and the four polymers (up to 1092 uA) off the battery at night and adds, per connected pack, a diode controller in shutdown or enabled, two CATHODE pin currents and the blocking FET's leakage: its own list, not repeated here.",
      "- A second-pack temperature input on the ADS1115 would add about 19 uA typical at the battery (`two_pack_a.md` 5.4): also not counted.",
      "- With either addition the worst column of case A is over the 1 mA line; typical figures stay under it except case B with the isolation parts always enabled.",
      "",
      "## Is the 1 mA line (PWR-010) met?\n",
      f"- **Typical: yes for everything that has a typical figure** ({typ_lo:.0f} to {typ_hi:.0f} uA, {100*typ_lo/LIMIT:.0f} to {100*typ_hi/LIMIT:.0f} % of the line). "
      "**But the four polymer capacitors have no typical leakage figure at all** (`bulk_caps.md` NOT FOUND list), so a typical total for the board as drawn cannot be stated from datasheets.",
      f"- **Worst case: NO.** The polymers' datasheet limit alone is {poly:.0f} uA, {100*poly/LIMIT:.0f} % of the line; with them every case is {w_lo+poly:.0f} to {w_hi+poly:.0f} uA. "
      f"Without them, the worst case is {w_lo:.0f} to {w_hi:.0f} uA: " + ", ".join(f"case {k} {'inside' if v[3] < LIMIT else 'OVER'} ({v[3]:.0f})" for k, v in res.items()) + ".",
      "- PWR-010 cannot be marked passing from this file: it needs the bench figures listed at the end.",
      f"- **Verdict re-stated after the parts chosen on 2026-11-30: unchanged.** The only new always-biased parts are the two BAT54HT1G clamps: +{0.333 * CLAMPS[1]:.3f} uA typical, +{0.417 * CLAMPS[2]:.1f} uA worst at the battery. "
      f"Typical: under 1 mA in every case. Worst case without the polymers: A {res['A'][3]:.0f} (was {PREV['A'][1]}), B {res['B'][3]:.0f} (was {PREV['B'][1]}), C {res['C'][3]:.0f} (was {PREV['C'][1]}), D {res['D'][3]:.0f} uA (was {PREV['D'][1]}): "
      f"case B over, case A inside by {LIMIT - res['A'][3]:.0f} uA. With the four charger polymers at their datasheet limit every case is over. **PWR-010: not shown to pass; not marked.**",
      "",
      "### Biggest contributors, at the battery (case A; 3.3 V items converted at 0.333 typ / 0.417 pessimistic)\n",
      "| Item | Typ (uA) | Worst (uA) | Where |", "|---|---|---|---|",
      f"| {OSCON[0]} | not stated | {poly:.0f} | battery |"]
for n, t, m, w in contrib[:6]:
    L.append(f"| {n} | {t:.0f} | {m:.0f} | {w} |")
n_cer_typ = -(-80 // 3.8)
n_cer_tol = -(-80 // (3.8 * 0.9))
L += ["",
      "### Options to reduce them\n",
      f"1. **Polymer leakage ({poly:.0f} uA limit).**",
      "   - *What the datasheet says about leakage after voltage has been applied for a time:* only the test condition, \"After 2 minutes\" at rated voltage "
      "(svpf p.2, note 4; `refs/datasheets/txt/oscon_svpf_35svpf39m.txt` line 104). The endurance row says leakage stays \"within the initial limit\" after 5000 h, and the damp-heat row "
      "\"within the initial limit (after voltage processing)\" (svpf p.1; same text file, lines 29 and 33). **A leakage-against-time curve, a typical value and a value at reduced voltage (14.6 V on a 35 V part) are NOT FOUND.** "
      "So the sheet neither supports nor rules out a lower settled figure: it has to be measured (bench list).",
      f"   - *Ceramic-only alternative:* `bulk_caps.md` cannot give a count: the DC-bias value of its 22 uF 25 V X7R candidate at 14.6 V is NOT FOUND (section B2, concern 6), and 25 V parts were dropped from this bus in D-016 F3. "
      f"With the 50 V part now in the intent, CL31B106KBHNNNE, 3.8 uF typical at 14.6 V (`cl31b106kbhnnne.md`, DCBias table), the 80 uF the charger asks for after derating (`bq25756.md` section 4, p.7: CIN and COUT 80 uF, minimum value after derating) "
      f"needs **{n_cer_typ:.0f} pieces typical, {n_cer_tol:.0f} with the -10 % tolerance** [calc], on each side that must reach 80 uF; C122 to C125 already supply 4 of them on CHG_OUT. Ceramic leakage is not in that file (NOT FOUND) but is not a polymer-class term.",
      f"   - *Fewer polymers:* three 35SVPF39M still meet 80 uF at -20 % (93.6 uF, `bulk_caps.md` B1 table): {3*POLY_MAX_EACH:.0f} uA limit. Two plus ceramics: {2*POLY_MAX_EACH:.0f} uA. Neither is under 1 mA with the rest of the board in the worst case.",
      "   - *Accept on a measurement:* leakage at 14.6 V after 1 hour and after 24 hours, at 25 C and 60 C, on the parts actually bought; PWR-010 then rests on a bench record, not on the datasheet.",
      f"2. **INA228 converting continuously ({0.333*INA_CONT[1]:.0f} / {0.417*INA_CONT[2]:.0f} uA at the battery).** Duty-cycling it (cases C, D) saves about {res['A'][2]-res['C'][2]:.0f} uA typical, {res['A'][3]-res['C'][3]:.0f} uA worst, "
      "at the price of continuous coulomb counting (item 2 below).",
      "3. **RP2350 sleep state (P1.0, typical-only figure doubled for the worst column).** P1.3 (RAM off) saves about 100 uA at 3.3 V, about 33 uA at the battery (item 4 below).",
      "4. **Port sense parts, ports off.** The INA186 ENABLE option in `calcs/port_switch.md` section 9 would save 48 uA per off port at 3.3 V; it waits for bench test 9 there.",
      "5. **Battery A input stage (68.6 / 91.4 uA):** the price of the reverse-battery stage as redesigned (D-017). 23.6 / 26.4 uA of it is the enable network and the gate divider, "
      "which `battery_input_stage.md` 4.8 says cannot be made lighter without losing the plug-mating delay; no option short of removing the stage.",
      "6. **PG pull-up (33 uA at 3.3 V):** 1 M, or the MCU's internal pull-up enabled only while reading (`pi_rail.md` section 8).",
      "",
      "## What this says",
      f"1. **Typical figures are under 1 mA in every case** ({typ_lo:.0f} to {typ_hi:.0f} uA), polymers excluded because they have no typical figure. **With every maximum taken at once and still without the polymers, one case goes over:** INA228 continuous with both ports on, {res['B'][3]:.0f} uA; the same with ports off is {res['A'][3]:.0f} uA, just inside. The INA228 alone is 640 uA typical, 1.1 mA maximum, on the 3.3 V rail.",
      f"2. With the INA228 duty-cycled the worst case is {res['C'][3]:.0f} uA (ports off) and {res['D'][3]:.0f} uA (ports on). But duty-cycling breaks continuous coulomb counting, which is the INA228's job in the SPEC (B5). Choice for Gate 1: accept about {res['A'][2]:.0f} uA typical with continuous counting and a worst case at or just over 1 mA, or count only while current is flowing (Pi on, charging) and estimate the idle drain in firmware.",
      f"3. **The charger's output polymer capacitors by themselves exceed the budget on paper:** up to {poly:.0f} uA for the four by their datasheet limit (was 1000 uA for the two 25 V parts), with no typical figure and nothing about leakage at 14.6 V or after hours under voltage. Moving to 35 V parts (D-016 F3) fixed the voltage rating and made this line slightly worse. Until a leakage figure at 14.6 V is measured, PWR-010 cannot be shown on paper.",
      "4. The MCU must sleep in a P1 state. Awake it draws about 15.5 mA at 3.3 V (about 5 mA at the battery). The typical-only P1.0 figure (166 uA) is the second-largest line on the 3.3 V rail; P1.3 (RAM off) would save about 100 uA.",
      "5. The Pi buck's power-good pull-up (100 k, R1008) costs 33 uA whenever the Pi is off with the load disconnect closed; a 1 M pull-up would cut it to 3 uA (check the MCU pin's leakage first). `gpio_map.md` now says 100 k as well.",
      f"6. With both ports on, the port sense and controllers add about 150 uA at the battery, and the two docked wing NTCs about {0.333 * NTC_DOCK_EXTRA[1]:.0f} uA more. Two wing packs add {2 * WING_AH:.0f} Ah, so this is immaterial in energy terms, but it counts against the 1 mA line as written.",
      f"7. The new small parts do not matter: D302, D303 and D305 at most {D302_TYP[85]*D302_X:.0f} uA each (ASSUMED hot maximum), the TLV8802 buffer 1.3 uA, three NX138BK 1 uA each at 25 C (hot: NOT FOUND). "
      "The redesigned battery input stage adds 23.6 uA typical / 26.4 uA maximum over the old one. "
      f"The switched FB leg is {FB_LEG[2]:.0f} uA if firmware leaves CHG_VABS high in the dark: small, but it is a firmware rule, not a hardware guarantee.",
      f"8. **Self-drain and idle autonomy for battery A alone ({PACK_WH:.0f} Wh, {PACK_AH} Ah) and for the kit ({KIT_WH:.0f} Wh, {KIT_AH:.1f} Ah)** (D-018; vendor capacities, all of it taken as usable; the packs' own self-discharge "
      f"and protection-board drain are NOT FOUND and not included). 1 mA for a day is 24 mAh: {100*24/(PACK_AH*1e3):.2f} % of battery A (was {100*24/(OLD_PACK_AH*1e3):.2f} % of the {OLD_PACK_AH} Ah pack), {100*24/(KIT_AH*1e3):.2f} % of the kit. "
      "Battery A alone uses the ports-off cases; the kit needs both ports on (cases B, D), which also carries the wing NTC current. Days = capacity / current [calc]:",
      "",
      "| Board idle current | Battery A alone: % per day | Battery A alone: days from full to empty | Kit: % per day | Kit: days from full to empty |",
      "|---|---|---|---|---|",
    ] + [f"| {lab} | {100*a*24/(PACK_AH*1e6):.2f} | {days(a):.0f} | {100*k*24/(KIT_AH*1e6):.2f} | {days(k, KIT_AH):.0f} |" for lab, a, k in (
        ("INA228 duty-cycled, typical (A: case C; kit: case D)", res['C'][2], res['D'][2]),
        ("INA228 continuous, typical (A: case A; kit: case B)", res['A'][2], res['B'][2]),
        ("INA228 continuous, every maximum (A: case A; kit: case B)", res['A'][3], res['B'][3]),
        ("the same with the polymers at their datasheet limit", res['A'][3] + poly, res['B'][3] + poly),
        ("at the 1 mA line (PWR-010)", LIMIT, LIMIT),
        ("at 1.5 mA", 1500.0, 1500.0))] + [
      "",
      f"   The previous issue ({OLD_PACK_AH} Ah pack) had {days(462, OLD_PACK_AH):.0f} days at its case A typical of 462 uA and {days(1000, OLD_PACK_AH):.0f} days at 1 mA. "
      f"With the load disconnect open the board alone therefore takes {days(res['A'][3] + poly):.0f} days (worst on paper) to {days(res['C'][2]):.0f} days (typical, duty-cycled) to empty a full battery A, "
      f"and {days(res['B'][3] + poly, KIT_AH):.0f} to {days(res['D'][2], KIT_AH):.0f} days for the kit. From the firmware's 11.0 V cut to the pack's 8 V cut-off only the bottom few per cent of that is left: how much is NOT FOUND (no discharge curve; `low_voltage.md` section 4).",
      f"9. **Running autonomy, for scale only** (nominal Wh / load, no conversion loss, no derating for temperature or age, loads are the SPEC 1.1 figures and the 5 W Pi bound ASSUMED in `thermal.md`): "
      f"Pi at 5 W: {PACK_WH/5:.0f} h on A, {KIT_WH/5:.0f} h on the kit; Pi at 25 W: {PACK_WH/25:.1f} h / {KIT_WH/25:.1f} h; Pi 25 W + Starlink 60 W: {PACK_WH/85:.1f} h / {KIT_WH/85:.1f} h "
      "(and battery A alone cannot supply that last case at all: 7 A limit, `low_voltage.md` section 3.1). The energy budget itself is not this file's subject.",
      "",
      "## Bench measurements this depends on (ACCEPTANCE_TEST.md)",
      "- Standing current of the battery A input stage alone (`battery_input_stage.md` bench test B5: 91.4 uA or less).",
      "- Battery current in each case above with a microammeter, at 12.8 V and 14.6 V, at room temperature and at 45 C.",
      "- LM5163 input current at 0.1, 0.3 and 1 mA of 3.3 V load.",
      "- Polymer capacitor leakage (35SVPF39M, all four fitted) at 14.6 V after 2 minutes, 1 hour and 24 hours, at room temperature and at 60 C.",
      "- Hold voltage and battery current with Q105 off at 85 C (NX138BK hot leakage, F-36).",
      "",
      "## NOT FOUND",
      "- Typical leakage of the 35SVPF39M, its leakage at 14.6 V, and its leakage against time under voltage (`bulk_caps.md`; svpf p.1, p.2).",
      "- Maximum leakage of the PMEG10010ELR at 10 to 15 V, at any temperature; any maximum at 60 or 85 C (`pmeg10010elr.md` section 12).",
      "- NX138BK drain leakage above 25 C or at low drain voltage; a typical value (`nx138bk.md` section 12).",
      "- TLV8802 supply current maximum over temperature beyond the 650 nA row; bias current maximum (`tlv8802.md` section 12).",
      "- Whether the BQ25756 ICHG pin is biased with no PV (decides if Q106's leakage flows at night).",
      "- A ceramic-only capacitor count from `bulk_caps.md` (no DC-bias curve for its 22 uF 25 V part); leakage or insulation resistance of the CL31B106KBHNNNE.",
      "- BAT54HT1G (D1202, D1203): a maximum leakage at 3.3 V, or at any temperature above 25 C (`bat54ht1g.md` section 12). The part and a 25 C figure are now in the budget.",
      "- SS54 leakage at 14.6 V at any temperature (`ss54.md` section 12): not an idle item, but it is the on-state figure for the Starlink output (D1201 on SL_OUT since D-022) and the spare outputs.",
      "- The packs' own self-discharge and protection-board drain (PR-CU-R567, LF-H1P6S4R2WRH-V1); usable capacity between the firmware's 11.0 V cut and the 8 V cut-off.",
      "- The wing NTC part and its beta (the 70 C resistance used for the maximum column is from B = 3380, ASSUMED in `wing_ntc.md`).",
      ]
# The quoted "today with the second stage" figures of pack_isolation_a1.md section 7 must agree with this file's own sums, or the quote is stale.
for c_ in "AB":
    q = ISO_A1[c_][0]
    assert abs(res[c_][2] + STAGE2[0] - q[0]) <= 1 and abs(res[c_][3] + STAGE2[1] - q[1]) <= 1 and abs(res[c_][3] + STAGE2[1] + poly - q[2]) <= 1, \
        f"case {c_}: this file gives {res[c_][2] + STAGE2[0]:.1f} / {res[c_][3] + STAGE2[1]:.1f} / {res[c_][3] + STAGE2[1] + poly:.1f}, pack_isolation_a1.md section 7 quotes {q}"
# No pull-down may be listed whose resistor is not in its block file (read-only check; R1220 left B12 with D-022).
import re as _re
for net_, ref_, fn_, *_ in PULLDOWNS:
    txt_ = (pathlib.Path(__file__).resolve().parent.parent / "intent" / fn_).read_text()
    assert _re.search(r"^\s*" + ref_ + r": \{", txt_, _re.M), f"{ref_} ({net_}) is not in {fn_}"
(pathlib.Path(__file__).parent / "idle_budget.md").write_text("\n".join(L) + "\n")
i0 = L.index("## Is the 1 mA line (PWR-010) met?\n")
print("\n".join(L[i0:i0 + 4]))
for k, v in res.items():
    print(k, f"rail {v[0]:.0f}/{v[1]:.0f}  bat typ {v[2]:.0f}  worst {v[3]:.0f}  worst+poly {v[3]+poly:.0f}")
