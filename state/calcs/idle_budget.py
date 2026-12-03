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

Revised 2026-12-02 (V5 re-run) for the netlist at 9fdb0a2 = pack isolation V4 (D-026, D-028) + revision 2 of pack_isolation_a3.md,
and the removal of B13 (spares) and B16 (env port) (D-028 items 2, 3d). Read from state/intent_netlist.yaml at run time: the twelve
LM74700 ideal-diode controllers and what drives each EN pin (VLOAD = discharge Dd, CHG_BUS = charge Dc), every new part named below,
and the absence of every removed part. What moved: second A stage; per-pack-node housekeeping (Dd in shutdown, CATHODE pins, blocking
Dc FET, leak-return Schottky, pack-node dividers, test FETs, dock bypass); the charger's battery pins and the four polymers are now behind
the charge diodes and off the battery at night (bounded by the Dc FET leakage); U351, U103 added on the 3.3 V rail; U1303, U1601,
R1304, R1314, R1602 removed; four new 2.2 k pull-downs (A1_OFF, A2_OFF, P1_WAKE, P2_WAKE); new states E (an A pack held offline),
F (load disconnect closed, Pi off: every Dd enabled) and G (blank MCU). Battery A is two LF-H packs (D-021 item 1, D-022 item 5, D-028).
The revision notes of 29 Nov to 1 Dec are in git history (this file at 369e7c0).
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
    ("Pack-node buffer U351 TLV8802, both channels (a3 change 3; replaces U1303 of the removed B13)", 0.64, 1.3,
     "datasheets/tlv8802.md section 5 (p.5): 320 nA typ / 650 nA max per channel at 3.3 V; netlist U351 (B03)"),
    ("Charge monitor U103 INA228 in shutdown at night (a3 change 7; firmware puts it there)", 2.8, 5.0,
     "datasheets/ina228.md (p.6): shutdown 2.8 uA typ / 5 uA max; netlist U103 (B01). Awake with a blank MCU: state G"),
    ("NX138BK Q1701 (button LED switch) off-state leakage", 1, 1,
     "datasheets/nx138bk.md section 5 (p.7): IDSS 1 uA max at 60 V, 25 C. No typical and no figure above 25 C (NOT FOUND): the 25 C maximum is used in both columns"),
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

# ---- V4 / a3 netlist (read at run time): the twelve LM74700 and their EN feeds
import re as _re0
import yaml as _yaml
_NL = _yaml.safe_load((pathlib.Path(__file__).resolve().parent.parent / "intent_netlist.yaml").read_text())
_PN = {str(p_): n_ for n_, v_ in _NL["nets"].items() for p_ in v_["pins"]}
_C = _NL["components"]
DD, DC = [], []
for _r, _x in _C.items():
    if not str(_x.get("part", "")).startswith("LM74700") or _x.get("dnp"):
        continue
    _anode = _PN.get(f"{_r}.6")
    if _anode in ("PI_5V_ANODE",):
        continue                                   # U1002 on the Pi rail: not a pack diode (dead with the Pi off)
    _en = _PN[f"{_r}.3"]
    _feed = {_PN.get(p_.split(".")[0] + (".2" if p_.endswith(".1") else ".1")) for p_ in _NL["nets"][_en]["pins"] if p_.startswith("R")}
    if _feed == {"VLOAD"}:
        DD.append((_r, _anode))
    elif _feed == {"CHG_BUS"}:
        DC.append((_r, _PN.get(f"{_r}.4")))
    else:
        raise SystemExit(f"{_r}: EN fed from {_feed}, not VLOAD or CHG_BUS")
PACK_NODES = sorted({a for _, a in DD})
A_NODES = [n for n in PACK_NODES if n.startswith("PK_A")]
DOCK_NODES = [n for n in PACK_NODES if n.startswith("P") and not n.startswith("PK_A")]
assert len(DD) == 8 and len(DC) == 4 and len(A_NODES) == 2 and len(DOCK_NODES) == 2, (DD, DC)
for _gone in ("U1303", "U1601", "R1304", "R1314", "R1602", "U1301", "U1302"):
    assert _gone not in _C, f"{_gone} (removed block) is back in the netlist"
for _new in ("U351", "U103", "U102", "Q351", "Q361", "Q406", "Q436", "Q407", "Q437", "U321", "D322", "D323", "D325", "D306", "D326", "D404", "D434", "R143"):
    assert _new in _C and not _C[_new].get("dnp"), f"{_new} expected fitted in the netlist"
assert _C["Q106"].get("dnp") is True, "Q106 expected not fitted (a3 change 4)"

# LM74700-Q1 (datasheets/lm74700-q1.md section 5, SNOSD17G p.6, p.7)
LM_SHDN = (0.9, 1.5)        # uA, I(SHDN) at V(EN) = 0 V, from ANODE
LM_IQ = (80.0, 130.0)       # uA, I(Q) operating, from ANODE (V(ANODE) = 12 V)
LM_CATH = (1.2, 2.2)        # uA, CATHODE sink current, VAK = -100 mV (the larger of the three rows' maxima)
# NTMFS5C670NL off-state: IDSS 10 uA max at 60 V, 25 C (datasheets/ntmfs5c670nl.md, p.2); typical 0.1 uA is one curve point
# (pack_isolation_a2.md 6.1). Nothing between 25 and 125 C (250 uA at 125 C).
FET_OFF = (0.1, 10.0)
NX_OFF = 1.0                # uA, NX138BK IDSS max at 60 V, 25 C (datasheets/nx138bk.md section 5, p.7); no typical: 0 / 1
TVS15 = (1.0, 2.0)          # uA, SMDJ15CA: 2 uA max at VR 15 V (tvs_port_smdj15ca.md section 5, p.2); typical ASSUMED 1.0 ("less than 2 uA", p.1)
# Pack-node divider, 1.00 M + 1.00 M + 309 k (B03 R351 / R352 / R353 and R361 to R363; pack_isolation_a3.md 3.1): at 13.3 / 14.6 V, 1 % low
DIV_R = 2.309e6
DIV = (13.3 / DIV_R * 1e6, 14.6 / (DIV_R * 0.99) * 1e6)

BAT_ALWAYS = [
    ("Battery A input stages, on (D-017), TWO since V4 (U301, U321): each U3x1 45 / 65 + enable network 21.2 / 23.8 + bypass gate divider 2.4 / 2.7", 2 * 68.6, 2 * 91.4,
     "calcs/battery_input_stage.md section 4.8 (typ at 13.3 V, max at 14.6 V) per stage; stage 2 is a +20 copy of stage 1 (CRITIC 2026-12-02 v4 section 4)"),
    ("Load disconnect controller, off", 0.9, 1.5, "datasheets/lm74502.md (p.5)"),
    ("Two port controllers, off, + FET leakage (VS now on the port side: drawn from the wing)", 1.8, 5.0, "calcs/port_switch.md section 9 (STALE banner: not re-run for VS on the port)"),
    (f"Discharge ideal diodes Dd in shutdown (EN from VLOAD, 0 V with the loads off): {len(DD)} x I(SHDN), from their pack nodes", len(DD) * LM_SHDN[0], len(DD) * LM_SHDN[1],
     "datasheets/lm74700-q1.md section 5 (p.6): 0.9 / 1.5 uA; netlist: " + ", ".join(r for r, _ in DD)),
    (f"CATHODE pins: {len(DD)} Dd on BAT_BANK + {len(DC)} Dc on the pack nodes", (len(DD) + len(DC)) * LM_CATH[0], (len(DD) + len(DC)) * LM_CATH[1],
     "datasheets/lm74700-q1.md section 5 (p.7): CATHODE sink 1.2 typ / 2.2 max at VAK = -100 mV (no shutdown-mode row)"),
    (f"Blocking charge-diode FETs, {len(DC)} (pack node to the dead CHG_BUS; R143 22 k returns it to GND). Bounds everything on the charger side at night", len(DC) * FET_OFF[0], len(DC) * FET_OFF[1],
     "datasheets/ntmfs5c670nl.md (p.2): IDSS 10 uA max at 60 V, 25 C; 0.1 uA typical from one curve point (pack_isolation_a2.md 6.1). Hot: NOT ON FILE between 25 and 125 C"),
    ("Charger battery pins (SRN, FB) and the four output polymers: behind the charge diodes since V4, CHG_BUS dead at night", 0.0, 0.0,
     "bounded by the row above (they can take no more than the Dc FETs leak); was 17 / 34 uA + up to 1092 uA (bq25756.md 5.8, bulk_caps.md B1)"),
    ("INA228 U501 VBUS input, 1 Mohm, on BAT_BANK", 12.8, 14.6, "datasheets/ina228.md (p.5), at 12.8 / 14.6 V"),
    ("Bank TVS D301 leakage", 1, 2, "datasheets/tvs_bat_smdj16a.md"),
    ("Pack-side TVS D306 / D326 (SMDJ15CA, on BATA1_F / BATA2_F; new with V4)", 2 * TVS15[0], 2 * TVS15[1], "datasheets/tvs_port_smdj15ca.md section 5 (p.2): 2 uA max at 15 V; typical ASSUMED 1.0"),
    ("Pack-node dividers on PK_A1 / PK_A2, 2 x (1.00 M + 1.00 M + 309 k) (a3 change 3)", 2 * DIV[0], 2 * DIV[1], "[calc] at 13.3 V / 14.6 V with the resistors 1 % low; pack_isolation_a3.md 3.1"),
    ("Test-load FETs Q351 / Q361 off (drain on the pack node through 2.2 k)", 0.0, 2 * NX_OFF, "datasheets/nx138bk.md section 5 (p.7): 1 uA max at 60 V, 25 C; no typical (NOT ON FILE)"),
    ("Dock bypass gate switches Q407 / Q437 off (drain on the dock node through R425 + R426, 8 k) (a3 change 1)", 0.0, 2 * NX_OFF, "same; drawn from the wing"),
    ("Dock pack nodes P1_PK / P2_PK with the port OFF: fed by the wing through R424 and the body diode of Q406 (a3 1.4 residual path 1); the node housekeeping above then comes from the wing", 0.0, 0.0,
     "no current of its own: the rows above already count the controllers on these nodes. With the port ON the same rows are fed through the port"),
    ("Diode-OR and FET leakages", 0.5, 5, "calcs/always_on.md, bsc070n10ls5.md (25 C limits)"),
    ("Leak-return Schottkys on the four pack nodes: D302, D322 (A), D404, D434 (docks), PMEG10010ELR at up to 14.6 V", 4 * D302_TYP[25], 4 * D302_TYP[85] * D302_X,
     "datasheets/pmeg10010elr.md section 5 (p.5, Fig. 5 p.6): typ column = 25 C typical; max column = 85 C typical [curve] x 7 (ASSUMED, the sheet gives NO maximum). D302 moved from BAT_BANK to PK_A1 with V4"),
    ("Gate-clamp feed diodes D303 / D323 + Q304 / Q324 collector cutoff (one per stage)", 2 * (D302_TYP[25] + Q304_ICEX), 2 * (D302_TYP[85] * D302_X + Q304_ICEX),
     "same part and bias as D302 (calcs/battery_input_stage.md 4.4, 4.8 fourth row); Q304 MMBT3904L 50 nA max (datasheets/mmbt3904l.md section 5, p.2)"),
    ("Enable clamp diodes D305 / D325 at about 4.9 V (one per stage)", 2 * D302_TYP[25], 2 * D302_TYP[85] * D302_X,
     "intent B03_hub.yaml D305, D325; same leakage figures as D302 (upper estimate at 4.9 V)"),
    ("NX138BK Q105 (FB leg) off: its drain network is on CHG_BAT, dead at night since V4. Q106 (ICHG leg) NOT FITTED (a3 change 4)", 0.0, 0.0,
     "netlist Q105 / Q106; was 2 / 2 uA (datasheets/nx138bk.md p.7)"),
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
    ("CHG_ICHG_HI", "R116", "B01_charger.yaml", "low (no job since a3 change 4: Q106 / R115 not fitted)", "never: firmware holds GPIO14 low"),
    ("LOAD_EN", "R601", "B03_hub.yaml", "low (load disconnect open, the state of this file)", "**whenever the load disconnect is closed**: every state in which a load runs, including the night state of note (a)"),
    ("PORT1_EN", "R409", "B04_ports.yaml", "low", "for microseconds, during the arm sequence (calcs/port_switch.md 4.4)"),
    ("PORT1_ARM", "R410", "B04_ports.yaml", "low", "arm pulse only"),
    ("PORT2_EN", "R439", "B04_ports.yaml", "low", "as port 1"),
    ("PORT2_ARM", "R440", "B04_ports.yaml", "low", "arm pulse only"),
    ("PI_5V_EN", "R1007", "B10_pi.yaml", "low (Pi off)", "while the Pi is on"),
    ("PI_SHDN_REQ", "R1019", "B10_pi.yaml", "low", "during a shutdown request"),
    ("SL_SW_EN", "R1211", "B12_starlink.yaml", "low (Starlink off)", "while the Starlink is on"),
    ("AM_EN", "R1402", "B14_audiomoth.yaml", "low", "while the AudioMoth port is on"),
    ("BTN_LED", "R1703", "B17_ui.yaml", "low", "while the button LED is lit (PWM: times the duty)"),
]
