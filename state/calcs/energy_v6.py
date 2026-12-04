#!/usr/bin/env python3
"""Daily energy budget, v6: the Raspberry Pi 5 is the only computer (D-029).

Writes state/calcs/energy_v6.md. Run: .venv/bin/python state/calcs/energy_v6.py
Every input carries its source. ASSUMED = not on file, carried with a range.
[calc] = arithmetic here. Nothing is measured.
"""
import math
from pathlib import Path

OUT = Path(__file__).with_suffix(".md")
L = []          # output lines
def p(s=""):
    L.append(s)

# ---------------------------------------------------------------- inputs
V_NOM = 12.8          # V, 4S LiFePO4 nominal: two_pack_a.md section 0 (vendor-page record)
V_CHG = 13.5          # V, charger hold level 13.476 V: charger_bq25756.md lines 25-29 (via mixed_bank.md section 0)

PACK_LFH = 57.6       # Wh, LF-H1P6S4R2WRH-V1: D-018, mixed_bank.md section 0, CAD_SYNC exchange 34 (vendor page)
PACK_266 = 84.48      # Wh, BatterySpace PR-CU-R567 (product 266), 12.8 V 6.6 Ah: owner 3 Dec 2026 (D-044): the dock packs; D-018 line 183; CAD_SYNC exchange 59 line 285
# D-044 (owner, 3 Dec 2026, supersedes every file that says otherwise): A1 / A2 inside A are LF-H, the two docks are PR-CU-R567. The 4 x LF-H kit is history.
KITS = [
    ("A pair only (2 x LF-H)", 2 * PACK_LFH),
    ("kit, 2 x LF-H + 2 x PR-CU-R567 (owner 3 Dec 2026)", 2 * PACK_LFH + 2 * PACK_266),
]
USABLE = (0.70, 0.80, 0.90)  # ASSUMED: firmware cut 11.0 V (SPEC 1.5); discharge curve NOT ON FILE (low_voltage.md section 4)

# Pi side (5 V at the header)
P_PI_BARE = 0.800 * 5.1   # W: "Typical bare-board active current consumption 800mA" (refs/web/rpi/docs_raspberry-pi_power-supplies.txt line 83) x 5.1 V
P_NVME = 0.06             # W idle: ~/dome/dome_cad/reports/rev10/calc_tables.md line 64 (datasheet idle; ESTIMATE there)
P_AMOTH = 0.10            # W: same file line 66 (ESTIMATE there)
P_PI = P_PI_BARE + P_NVME + P_AMOTH
P_PI_RANGE = (3.2, P_PI, 8.0)  # W: low = rev10 line 63 (third-party measurement, history only); high ASSUMED (busy CPU + SSD writes)
ETA_PI = (0.85, 0.90, 0.94)    # battery -> header at ~1 A: NOT ON FILE; 0.94 is the 5 A figure (pi_rail.md section 11). ASSUMED range

# Pi halted for an RTC wake alarm (state/datasheets/raspberry_pi_5_power.md section 2)
I_PI_OFF_5V = 0.003       # A at 5.1 V: "approximately 3 mA" (refs/web/rpi/docs_raspberry-pi_rtc.txt line 10)
P_PI_OFF = I_PI_OFF_5V * 5.1
ETA_OFF = (0.40, 0.60, 0.80)  # TPS56837 Eco-mode efficiency at 15 mW out: NOT ON FILE (no light-load curve read). ASSUMED range
IQ_BUCK = 45e-6           # A at VIN, non-switching quiescent, TPS56837 (tps56837.md section 5, p.5)

# Board standing current at the battery with the Pi halted but its 5 V rail kept alive (rows kept from idle_budget.md
# and pack_isolation_a1.md section 7). (typ uA, max uA, source)
BOARD_ROWS = [
    ("INA228 VBUS input (1 Mohm)", 12.8, 14.6, "idle_budget.md 'Straight from the battery' (ina228.md p.5)"),
    ("Battery TVS leakage", 1.0, 2.0, "idle_budget.md (tvs_bat_smdj16a.md)"),
    ("NX138BK Q105 / Q106 off-state leakage", 2.0, 2.0, "idle_budget.md (nx138bk.md p.7, 25 C max both columns)"),
    ("Diode-OR and FET leakages", 0.5, 5.0, "idle_budget.md (always_on.md, bsc070n10ls5.md); the diode-OR part goes with the always-on rail, kept as an upper bound"),
    ("Load disconnect LM74502 ON (it must stay closed to feed the Pi buck through the night)", 45.0, 65.0, "idle_budget.md enable section (lm74502.md p.5); CONDITIONAL: B6 not yet redrawn for D-029"),
    ("Pack isolation: 8 discharge-diode controllers (Dd-a, Dd-b per pack x 4 packs) ENABLED, because VLOAD stays live", 8 * 83.0, 8 * 135.0, "pack_isolation_a1.md section 7 (83 / 135 uA each, enabled, with the EN pin); V4 count from pack_isolation_a2.md section 1"),
    ("Pack isolation: CATHODE pins, 3 per pack x 4", 12 * 1.7, 12 * 2.2, "pack_isolation_a1.md section 7"),
    ("Pack isolation: blocking Dc FET leakage into the dead charger rail, 4 FETs", 4 * 0.1, 4 * 10.0, "pack_isolation_a1.md section 7 (0.1 uA typ [curve, ASSUMED], 10 uA 25 C max)"),
    ("V6b Pi EN divider R1023 + R1007 (108.3 k) and CE divider R142 + R159 (1.28 M): bus current", 12.8 / 108.3e3 * 1e6 + 12.8 / 1.28e6 * 1e6, 14.6 / 108.3e3 * 1e6 + 14.6 / 1.28e6 * 1e6, "B10 R1023 / R1007, B01 R142 / R159 values [calc at 12.8 / 14.6 V]; were not in the V6 table"),
]
REMOVED_ROWS = [
    "every row on '+3V3_AON' in idle_budget.md (the rail and its LM5163 go, D-029 item 1): RP2350B 166 / 332 uA, flash 10 / 60, RTC + SHT40 + reset supervisor 1 / 3, Pi PG pull-up 33 / 35, port sense parts 153 / 262, TLV8802 0.64 / 1.3, NX138BK Q1701 1 / 1, env switch 0.1 / 1, wing NTC dividers 28.1 / 29.9, ADS1115 0.5 / 5, BAT54 clamps 0.004 / 4, INA228 supply 640 / 1100 (continuous) or 9 / 16 (duty-cycled), and the 'both ports on' extras",
    "the always-on converter's own no-load input current: 23 / 43 uA at the battery (idle_budget.md 'Biggest contributors')",
    "battery A input stage(s), LM74502 reverse block (D-029 item 3): 68.6 / 91.4 uA per stage, and diodes D302 / D303 / D305 (0.06 / 21 uA)",
    "dock port controllers off + FET leakage (D-029 item 2): 1.8 / 5 uA; 'two port controllers ON' 139.8 / 187.8 uA",
    "BQ25756 battery pins 17 / 34 uA and the four charger polymers (up to 1092 uA): off the battery at night under pack isolation A1 (pack_isolation_a1.md section 7)",
    "the 16 enable pull-downs: 0 uA with the Pi halted (its pads are unpowered, every enable rests low)",
    "V6d (D-030 V6d line): the V6b recovery wake timer, TPS70933 ground current + TPL5010 supply current 1.3 / 2.1 uA (tps709.md p.5, tpl5010.md p.6); the timer and its forced wakes are gone with U1004 / U1005",
]
INA_AON = (640.0, 1100.0)   # uA on 3.3 V if an always-on rail is kept for coulomb counting (ina228.md p.5)
AON_CONV = (0.333, 0.417)   # 3.3 V -> battery conversion, always_on.md (via idle_budget.md)

# Starlink Mini
P_DISH = (25.0, 32.5, 40.0)  # W average: 25 to 40 W (starlink_direct.md section 0, PARTS.md section 11); mid = rev10 calc_tables.md line 69
ETA_SW = 0.99                # switch path loss 0.15 to 0.19 W at 5 A (starlink_direct.md 3.1) -> about 1 % [calc]
DAY_H = 12.0                 # h of daylight at Salonga (about 2 S): NOT IN REPO. ASSUMED 12 h
SCHED = {
    "SPEC 1.5 (>20 % SoC): on all day + 15 min every 2 h at night + 1 h nightly": DAY_H + (24 - DAY_H) / 2 * 0.25 + 1.0,
    "rev10 schedule: 4 h + 0.65 h boot (~/dome/dome_cad/reports/rev10/calc_tables.md line 71)": 4.65,
    "one 1 h upload window a day (illustration, ASSUMED)": 1.0,
    "dish never on": 0.0,
}

# Solar
P_ARRAY = 200.0              # W STC, 2 x 100 W: SPEC 1.1 'assumed', OPEN (no panel datasheet on file)
DERATE = 0.85                # heat, dirt, mismatch: ~/dome/dome_cad/reports/rev10/calc_tables.md line 96 (ESTIMATE there)
ETA_CHG = (0.925, 0.95)      # PV connector -> bus, thermal.md section 1 table (lowest worst / typical of the four cases)
PSH_OPEN = 4.0               # peak-sun hours, "Salonga, open sky, ESTIMATE": ~/dome/dome_cad/reports/rev10/calc_tables.md line 96
PSH_LIST = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0]
I_CAP_FW = 7.50              # A, ICHG ceiling with the Pi's per-pack loop running (D-044, calcs/charge_sense.md section 4): total 7.50 A (top 7.80 A), each pack held at its own limit by measurement. Was 3.00 A (D-039, superseded)
I_CAP_APAIR = 6.00           # A, what the loop allows when only the A pair takes charge (docks off or empty): 2 x 3.00 A thresholds (charge_sense.md section 4)
# V6b (critic 2026-12-02_v6_netlist M6): the no-host ceiling is READ FROM THE NETLIST (R114, the ICHG pin resistor), not typed here.
# ICHG_MAX = KICHG / RICHG, KICHG 48 / 50 / 52 A x kohm with RBAT_SNS 5 mohm (bq25756.md 5.2, p.8; eq. 4 p.24; calcs/charger_bq25756.md section 2).
# NOT VERIFIED at this resistor: KICHG is specified at 10 k, 5 k and 3.33 k only (B01_charger.yaml R114 role).
import re as _re, yaml as _yaml
_NL = _yaml.safe_load(open(Path(__file__).resolve().parents[1] / "intent_netlist.yaml"))
_comps = _NL.get("components") or {}
_r114 = str(_comps["R114"]["value"])
_m = _re.match(r"\s*([0-9.]+)\s*k", _r114)
R_ICHG_K = float(_m.group(1))
# D-065 (4 Dec 2026, critic 2026-12-04_solar_audit H2): the pin ceiling per state, read from the netlist (R114, R162, R179; KICHG 50 typ)
def _k(ref):
    return float(_re.match(r"\s*([0-9.]+)\s*k", str(_comps[ref]["value"])).group(1))
# D-068: R181 at the pin; R114 behind it. No line: R181 + R114; any dock line: R181 alone; A pair: R181 + (R114 || R179)
PIN_DOCK = 50.0 / _k("R181")
PIN_APAIR = 50.0 / (_k("R181") + 1 / (1 / R_ICHG_K + 1 / _k("R179")))
LOOP_DOCKS = 2 * 2.85                     # A: the per-path loop holds each dock at 2.85 A (D-044): two docks alone take at most 5.70 A (critic L3)
I_CAP_FW = min(I_CAP_FW, PIN_DOCK)        # the lower of the loop's 7.50 A and the pin (bq25756.txt p.24)
I_CAP_APAIR = min(I_CAP_APAIR, PIN_APAIR)
# L3 (critic 2026-12-04_solar_audit): cable loss. pv_cable.md section 1: loop 0.144 ohm (20 m) to 0.576 ohm (80 m), 10 AWG at 45 C; the string works
# near its 36 V Vmp (ASSUMED), so the cable takes (P / 36)^2 x R of the panel power. Default 80 m (worst); 20 m shown beside it.
V_MP_STRING = 36.0
R_CABLE = {"20 m": 0.144, "80 m": 0.576}
R_CABLE_DEFAULT = R_CABLE["80 m"]
R_ICHG_K = R_ICHG_K + _k("R181")   # D-068: the pin sees R181 + R114 with no line high
I_CAP_DEF = 50.0 / R_ICHG_K  # A typ; what the charger runs at with no host, and after its I2C watchdog expires (bq25756.md lines 151-153, 334)
I_CAP_DEF_RANGE = (48.0 / R_ICHG_K, 52.0 / R_ICHG_K)

# V6b: the dock charge diodes are Pi lines (B04 R429 / R459, default OFF): the docks charge ONLY while the Pi is awake (critic H5).
# The A packs charge whenever the charger runs (no host needed). Where the Pi's awake hours fall in the day is the firmware's choice:
# two placements are carried, 'noon' (awake hours centred on solar noon, the best for the docks) and 'night' (none in daylight, the worst).
# V6d (2 Dec 2026, DECISIONS D-030 V6d line): the recovery wake timer (U1004 TPL5010, U1005 TPS70933) is REMOVED. No forced wakes,
# no timer current: the Pi's awake hours are only the ones each case schedules. A Pi that halts without a valid RTC alarm stays off
# until the panel button is pressed (owner exception).

# ---------------------------------------------------------------- model
def _box(pin_panel, r_cable):
    """Panel power -> power at the box after the cable (L3). [calc]"""
    return pin_panel - (pin_panel / V_MP_STRING) ** 2 * r_cable


def harvest(psh, i_cap, eta=ETA_CHG[1], r_cable=None):
    """Wh/day into the bank. Half-sine irradiance over DAY_H hours scaled to psh; charger output clipped at i_cap x V_CHG. [calc]"""
    if psh <= 0:
        return 0.0
    gpk = psh * 1000.0 * math.pi / (2 * DAY_H)       # W/m2 peak, so that integral = psh kWh/m2
    n = 600
    e = 0.0
    for k in range(n):
        t = (k + 0.5) / n * DAY_H
        pin = _box(P_ARRAY * DERATE * (gpk / 1000.0) * math.sin(math.pi * t / DAY_H), R_CABLE_DEFAULT if r_cable is None else r_cable) * eta
        e += min(pin, i_cap * V_CHG) * DAY_H / n
    return e

def harvest_split(psh, h_awake, place, eta=ETA_CHG[1]):
    """V6b. Wh/day into the bank with the ceiling I_CAP_FW (D-044: 7.50 A) while the Pi is awake (it writes the charger) and the no-host pin ceiling
    I_CAP_DEF while it is halted; returns (total, part harvested while the Pi is awake = the only energy the docks can take). [calc]"""
    if psh <= 0:
        return 0.0, 0.0
    gpk = psh * 1000.0 * math.pi / (2 * DAY_H)
    n = 600
    tot = aw = 0.0
    for k in range(n):
        t = (k + 0.5) / n * DAY_H
        if h_awake >= 24:
            awake = True
        elif place == "noon":
            awake = abs(t - DAY_H / 2) < min(h_awake, DAY_H) / 2
        else:
            awake = False
        pin = _box(P_ARRAY * DERATE * (gpk / 1000.0) * math.sin(math.pi * t / DAY_H), R_CABLE_DEFAULT) * eta
        e = min(pin, (I_CAP_FW if awake else I_CAP_DEF) * V_CHG) * DAY_H / n
        tot += e
        if awake:
            aw += e
    return tot, aw

def board_ua(col):  # col 0 typ, 1 max
    return sum(r[1 + col] for r in BOARD_ROWS)

def pi_off_w(eta_off):
    return P_PI_OFF / eta_off + IQ_BUCK * V_NOM

def day_load(h_pi, h_dish, p_pi=P_PI, eta_pi=ETA_PI[1], p_dish=P_DISH[1], eta_off=ETA_OFF[1], board_col=0, ina_aon=False):
    board_w = board_ua(board_col) * 1e-6 * V_NOM
    if ina_aon:
        board_w += INA_AON[board_col] * 1e-6 * AON_CONV[board_col] * V_NOM
    e = {
        "board standing (24 h)": board_w * 24,
        "Pi awake": p_pi / eta_pi * h_pi,
        "Pi halted (RTC alarm state)": pi_off_w(eta_off) * (24 - h_pi),
        "Starlink": p_dish / ETA_SW * h_dish,
    }
    e["total"] = sum(e.values())
    return e

def psh_needed(load, i_cap):
    lo, hi = 0.0, 20.0
    if harvest(hi, i_cap) < load:
        return float("inf")
    for _ in range(60):
        mid = (lo + hi) / 2
        if harvest(mid, i_cap) >= load:
            hi = mid
        else:
            lo = mid
    return hi

# ---------------------------------------------------------------- cases
CASES = []
sched_keys = list(SCHED)
for sk in sched_keys:
    CASES.append(("a", f"Pi always on; dish: {sk}", 24.0, SCHED[sk], 0))
# case (b): Pi awake only around the dish windows, halted between them
CASES.append(("b", "Pi scheduled: awake 5 h (dish rev10 schedule 4.65 h + 0.35 h boots / shutdowns), halted 19 h", 5.0, SCHED[sched_keys[1]], 4))
CASES.append(("b", "Pi scheduled: awake 2 h (four 30 min wakes; dish 1 h of it), halted 22 h", 2.0, 1.0, 4))
CASES.append(("b", "Pi scheduled: awake 1 h (two 30 min wakes, no dish): data kept for later", 1.0, 0.0, 2))
CASES.append(("b", "dormant: Pi halted all day, waking only to check the battery (0.1 h)", 0.1, 0.0, 1))

# ---------------------------------------------------------------- report
p("# Energy budget v6: the Pi 5 is the only computer (D-029 item 7)")
p()
p("Generated by `state/calcs/energy_v6.py`. Do not edit by hand. 2 Dec 2026; re-run 3 Dec 2026 for netlist V6d/V6e (recovery wake timer removed: no forced wakes, no timer current); re-run 3 Dec 2026 (final fixes, D-039) with the firmware charge ceiling 3.00 A (was 8.03 A); **re-run 3 Dec 2026 for D-044: per-pack charge sense, firmware total ceiling 7.50 A (6.00 A with the A pair alone), kit 2 x LF-H + 2 x PR-CU-R567 (owner).** [calc] = arithmetic in the script; ASSUMED = not on file, carried with a range. **Nothing here is measured, and the solar input is an estimate from the old repo, not a site figure.**")
p()

# headline first (computed below, inserted after)
HEAD_IDX = len(L)
p()

p("## 0. Inputs and where they come from")
p()
p("| Input | Value | Source |")
p("|---|---|---|")
p(f"| Bank voltage | {V_NOM} V nominal, charge hold {V_CHG} V | `two_pack_a.md` section 0; `charger_bq25756.md` lines 25 to 29 |")
for name, wh in KITS:
    p(f"| {name} | {wh:.1f} Wh nameplate | LF-H 57.6 Wh: D-018, `mixed_bank.md` section 0; product 266 84.48 Wh: `CAD_SYNC.md` exchange 59 (vendor pages, relayed; no pack datasheet on file) |")
p(f"| Usable fraction of nameplate | {USABLE[1]:.0%} (range {USABLE[0]:.0%} to {USABLE[2]:.0%}) | ASSUMED: firmware cut 11.0 V (SPEC 1.5); discharge curve NOT ON FILE (`low_voltage.md` section 4) |")
p(f"| Pi awake, at the 5 V header | {P_PI:.2f} W = bare board {P_PI_BARE:.2f} W + NVMe {P_NVME} W + AudioMoth {P_AMOTH} W; range {P_PI_RANGE[0]} to {P_PI_RANGE[2]} W | bare board: 800 mA typical (`refs/web/rpi/docs_raspberry-pi_power-supplies.txt` line 83) x 5.1 V [calc]; NVMe, AudioMoth: `~/dome/dome_cad/reports/rev10/calc_tables.md` lines 64, 66 (ESTIMATE there); 3.2 W low end: same file line 63 (third-party measurement, history only); 8 W high end ASSUMED |")
p(f"| Pi chain efficiency at about 1 A | {ETA_PI[1]:.0%} (range {ETA_PI[0]:.0%} to {ETA_PI[2]:.0%}) | ASSUMED; the only figure on file is 94 % at 5 A (`pi_rail.md` section 11) |")
p(f"| Pi halted for its RTC alarm | 3 mA at 5.1 V = {P_PI_OFF*1000:.1f} mW | `state/datasheets/raspberry_pi_5_power.md` section 2 ([RTC] line 10, 'approximately 3 mA'; the PSU page says 'around 0.01 W') |")
p(f"| Pi buck at that load | Eco-mode efficiency {ETA_OFF[1]:.0%} (range {ETA_OFF[0]:.0%} to {ETA_OFF[2]:.0%}) + quiescent {IQ_BUCK*1e6:.0f} uA at VIN | efficiency NOT ON FILE (ASSUMED range); quiescent: `tps56837.md` section 5 (p.5) |")
p(f"| Starlink Mini average | {P_DISH[1]} W (range {P_DISH[0]} to {P_DISH[2]} W); switch path {1-ETA_SW:.0%} | `starlink_direct.md` section 0 (PARTS.md section 11: 25 to 40 W average); switch loss `starlink_direct.md` 3.1 |")
p(f"| Day length | {DAY_H} h | ASSUMED (Salonga is near the equator; no figure in the repo) |")
p(f"| Array | {P_ARRAY:.0f} W STC x {DERATE} derate | SPEC 1.1 ('assumed', OPEN); derate: `~/dome/dome_cad/reports/rev10/calc_tables.md` line 96 (ESTIMATE) |")
p(f"| Charger efficiency, PV to bus | {ETA_CHG[1]:.1%} (worst {ETA_CHG[0]:.1%}) | `thermal.md` section 1 table |")
p(f"| Sun | {PSH_OPEN} peak-sun hours a day, 'Salonga, open sky, ESTIMATE' | `~/dome/dome_cad/reports/rev10/calc_tables.md` line 96. **No irradiance, canopy-shade or seasonal figure is in this repo** (`charger_bq25756.md` 7.3, `pv_config.md` section 9) |")
p(f"| Charge ceiling | {I_CAP_FW} A with the Pi's register writes and its per-pack loop running (D-044; {I_CAP_APAIR} A with the A pair alone); {I_CAP_DEF:.2f} A ({I_CAP_DEF_RANGE[0]:.2f} to {I_CAP_DEF_RANGE[1]:.2f}) with no host or when the charger's I2C watchdog has expired (ICHG_REG and EN_ICHG_PIN are reset by it; EN_MPPT is not): READ FROM THE NETLIST, R181 + R114 = {R_ICHG_K:.2f} k, KICHG 48 / 50 / 52 A x kohm (NOT VERIFIED at this resistor) | `charger_bq25756.md` section 2; `bq25756.md` lines 151 to 153, 196, 334 (p.8, p.24, p.37, p.44, p.45); `state/intent_netlist.yaml` R114 |")
p()
p("Harvest model [calc]: half-sine irradiance over the day scaled to the peak-sun hours, array x derate x charger efficiency, clipped at ceiling x 13.5 V. Harvest per day at the ceilings:")
p()
p(f"| Peak-sun hours | Harvest, {I_CAP_FW:.2f} A ceiling, all four packs taking charge (Wh/day) | {I_CAP_APAIR:.2f} A, A pair alone (Wh/day) | Old D-039 3.00 A ceiling, for comparison (Wh/day) | Harvest, {I_CAP_DEF:.2f} A no-host ceiling (Wh/day) |")
p("|---|---|---|---|---|")
for psh in PSH_LIST:
    p(f"| {psh} | {harvest(psh, I_CAP_FW):.0f} | {harvest(psh, I_CAP_APAIR):.0f} | {harvest(psh, 3.00):.0f} | {harvest(psh, I_CAP_DEF):.0f} |")
p()

p("## 0b. Harvest per charge state (D-065, critic 2026-12-04_solar_audit H2, L3)")
p()
p(f"Pin ceilings from the netlist (KICHG 50 A kohm typ, `ichg_hw_ceiling.md`): any dock line {PIN_DOCK:.2f} A; A pair alone (both A paths open + ICHG_A_EN) {PIN_APAIR:.2f} A; no line / one A path only {I_CAP_DEF:.2f} A. The ceiling in force is the lower of the pin and the loop's ICHG_REG (7.50 A, or 2 x 3.00 A for the A pair). Cable: {list(R_CABLE)} loop resistance (`pv_cable.md` 1), loss = (P / {V_MP_STRING:.0f} V)^2 x R. Load budget for the station as specified: 589 Wh/day (case (a) SPEC, section 2).")
p()
p("| State (Pi awake unless said) | Ceiling (A) | 3.0 PSH, 20 m | 3.0 PSH, 80 m | 4.0 PSH, 20 m | 4.0 PSH, 80 m |")
p("|---|---|---|---|---|---|")
STATES_065 = [("docks and A pair all charging (loop total 7.50 A, pin any dock line)", I_CAP_FW),
              ("docks only (A packs out of their 0 to 45 C window: the hot box): loop limit 2 x 2.85 A", min(I_CAP_FW, LOOP_DOCKS)),
              ("A pair alone (docks absent, out of window or full), D-065 leg on", I_CAP_APAIR),
              ("one A pack alone (other A out of window, or the pair after one A pack is full), no dock", I_CAP_DEF),
              ("Pi halted, reset or hung-and-reset (pin only)", I_CAP_DEF),
              ("for comparison: before D-065, A pair alone with no dock line (D-047)", I_CAP_DEF)]
for name, ic in STATES_065:
    p(f"| {name} | {ic:.2f} | " + " | ".join(f"{harvest(ps, ic, r_cable=R_CABLE[c]):.0f}" for ps in (3.0, 4.0) for c in ("20 m", "80 m")) + " |")
p()
p(f"- Before D-065 the 'A pair alone' state ran on the {I_CAP_DEF:.2f} A pin ceiling (the audit's 317 Wh at 4.0 PSH); it now runs at {I_CAP_APAIR:.2f} A. One A pack alone stays at {I_CAP_DEF:.2f} A in hardware (its own safety, D-065 item 3): about the LF-H standard rate (2.25 A).")
p(f"- Cable (L3): at 80 m the cable costs {harvest(4.0, I_CAP_FW, r_cable=0.0) - harvest(4.0, I_CAP_FW, r_cable=0.576):.0f} Wh/day at 4.0 PSH with the full ceiling; at 20 m {harvest(4.0, I_CAP_FW, r_cable=0.0) - harvest(4.0, I_CAP_FW, r_cable=0.144):.0f} Wh/day. Every other table in this file uses 80 m (worst).")
p()

p("## 1. Board standing current with the Pi halted (5 V rail kept alive for the alarm)")
p()
p("D-029 removes the supervisor and its always-on rail, so the Pi's own 5 V must stay on through every halt (the RTC alarm wakes from a powered state, `raspberry_pi_5_power.md` section 3 and CONCERNS 2). That keeps the load path, the Pi buck and the pack-isolation discharge controllers awake 24 h.")
p()
p("| Row kept | Typ (uA) | Max (uA) | Source |")
p("|---|---|---|---|")
for r in BOARD_ROWS:
    p(f"| {r[0]} | {r[1]:.1f} | {r[2]:.1f} | {r[3]} |")
bt, bm = board_ua(0), board_ua(1)
p(f"| **Board total** | **{bt:.0f}** | **{bm:.0f}** | [calc] |")
pit = pi_off_w(ETA_OFF[1]) / V_NOM * 1e6
pim = pi_off_w(ETA_OFF[0]) / V_NOM * 1e6
p(f"| Pi halted (3 mA at 5.1 V through the buck at {ETA_OFF[1]:.0%} / {ETA_OFF[0]:.0%}) + buck quiescent | {pit:.0f} | {pim:.0f} | section 0 |")
p(f"| **Station total, Pi halted** | **{bt+pit:.0f}** | **{bm+pim:.0f}** | [calc]: {(bt+pit)*1e-6*V_NOM*24:.2f} / {(bm+pim)*1e-6*V_NOM*24:.2f} Wh/day |")
p()
p("Rows **removed** from `idle_budget.md` (D-029), with what they were:")
for r in REMOVED_ROWS:
    p(f"- {r}.")
p()
p(f"- **The largest row is new: the 8 discharge-diode controllers stay enabled** because their EN comes from VLOAD (`pack_isolation_a2.md` section 1.2), and VLOAD no longer goes dead at night. {8*83:.0f} / {8*135:.0f} uA. With the supervisor gone there is nothing to gate them; a hardware gate is a netlist question for the worker rewriting `state/intent/`.")
p(f"- If an always-on 3.3 V is kept for the INA228 (coulomb counting while the Pi sleeps): + {INA_AON[0]*AON_CONV[0]:.0f} / {INA_AON[1]*AON_CONV[1]:.0f} uA at the battery (continuous conversion), plus that regulator's own current. Not in the totals.")
p("- `idle_budget.md` itself is STALE (banner of 2 Dec) and is not edited here.")
p()

p("## 2. Daily energy per case (typical inputs)")
p()
p(f"Loads in Wh/day at the battery [calc]. V6b model (critic 2026-12-02_v6_netlist M6, H5): while the Pi is awake it writes the charger ({I_CAP_FW:.2f} A ceiling, D-044 per-pack loop; the docks taking charge) and may switch the dock charge diodes on; while it is halted the charger runs on its pins, ceiling **{I_CAP_DEF:.2f} A** (read from the netlist: R181 + R114 = {R_ICHG_K:.2f} k, KICHG 50 A x kohm, range {I_CAP_DEF_RANGE[0]:.2f} to {I_CAP_DEF_RANGE[1]:.2f} A), and the docks are NOT charged. Harvest is shown for the Pi's awake hours centred on solar noon ('noon', the best for the docks) and all at night ('night'). 'Dock window' = energy harvested while the Pi is awake in daylight: the most the dock packs can receive that day. V6d: no recovery timer, so no forced wakes and no timer current; the Pi is awake only for the hours each case states. 'Sun needed' uses the night placement (conservative).")
p()
p("| Case | Board | Pi awake | Pi halted | Starlink | **Total** | Harvest @ 4.0 PSH noon / night | **Balance** noon / night | Dock window @ 4.0 PSH | Sun needed (PSH) |")
p("|---|---|---|---|---|---|---|---|---|---|")
RESULTS = []
H4 = harvest(PSH_OPEN, I_CAP_FW)
def psh_needed2(load, hpi, place):
    lo, hi = 0.0, 20.0
    if harvest_split(hi, hpi, place)[0] < load:
        return float("inf")
    for _ in range(60):
        mid = (lo + hi) / 2
        if harvest_split(mid, hpi, place)[0] >= load:
            hi = mid
        else:
            lo = mid
    return hi
for tag, name, hpi, hd, nw in CASES:
    e = day_load(hpi, hd)
    fp = 0
    hn, dn = harvest_split(PSH_OPEN, hpi, "noon")
    hz, dz = harvest_split(PSH_OPEN, hpi, "night")
    need = psh_needed2(e["total"], hpi, "night")
    RESULTS.append((tag, name, hpi, hd, e, need, hn, hz, dn, fp))
    nd = f"{need:.1f}" if need != float("inf") else "never (ceiling)"
    p(f"| ({tag}) {name} | {e['board standing (24 h)']:.1f} | {e['Pi awake']:.1f} | {e['Pi halted (RTC alarm state)']:.2f} | {e['Starlink']:.1f} | **{e['total']:.1f}** | {hn:.0f} / {hz:.0f} | **{hn-e['total']:+.0f} / {hz-e['total']:+.0f}** | {dn:.0f} | {nd} |")
p()
p(f"- Harvest at 4.0 PSH: {H4:.0f} Wh/day with the firmware ceiling all day; {harvest(PSH_OPEN, I_CAP_DEF):.0f} Wh/day on the no-host ceiling {I_CAP_DEF:.2f} A all day (was {harvest(PSH_OPEN, 3.03):.0f} with the 3.03 A of the 16.5 k resistor, the error the critic found). At 2.0 PSH: {harvest(2.0, I_CAP_FW):.0f} / {harvest(2.0, I_CAP_DEF):.0f} Wh/day.")
p("- With the Pi halted the A packs alone take the charge: the 2.21 A pin ceiling into the A pair is the halted-hours limit in this table (conservative). D-044 firmware rule: before a halt the Pi may write ICHG_REG = 2.80 A (the safe total, `charge_sense.md` 4) and only then WATCHDOG = 00; that holds until the charger loses power at dusk. The per-pack loop cannot run while the Pi is halted, so the 7.50 A ceiling is an awake-hours figure only; the docks are not charged while the Pi is halted.")
p()
p("## 3. Autonomy with no sun (days)")
p()
p(f"Usable energy = nameplate x {USABLE[1]:.0%} (ASSUMED; {USABLE[0]:.0%} / {USABLE[2]:.0%} in brackets) / daily load. Bank assumed full at the start.")
p()
hdr = "| Case | " + " | ".join(k[0] for k in KITS) + " |"
p(hdr)
p("|---|" + "---|" * len(KITS))
for tag, name, hpi, hd, e, need, hn, hz, dn, fp in RESULTS:
    cells = []
    for kn, wh in KITS:
        d = [wh * u / e["total"] for u in USABLE]
        cells.append(f"{d[1]:.1f} ({d[0]:.1f} / {d[2]:.1f})")
    p(f"| ({tag}) {name} | " + " | ".join(cells) + " |")
p()
p("- **The kit columns hold only if the dock packs were full when the sun stopped, and they are refilled only in the Pi's awake daylight hours** (V6b, critic H5). 'Dock window' in section 2 is the most they can take per day. A deficit of N days on the kit needs about that many Wh back in dock windows before the kit figure is true again:")
p()
p("| Case | Dock window per day @ 4.0 PSH, noon placement (Wh) | Days of dock windows to refill the two PR-CU-R567 docks from empty (168.96 Wh x 80 %) | Night placement |")
p("|---|---|---|---|")
for tag, name, hpi, hd, e, need, hn, hz, dn, fp in RESULTS:
    wings = 2 * PACK_266 * USABLE[1]
    p(f"| ({tag}) {name} | {dn:.0f} | {'n/a' if dn <= 0 else f'{wings/dn:.1f}'} | {'as noon (Pi always on)' if hpi >= 24 else 'never (docks not charged)'} |")
p("- Upper bound: the A packs share the same window and the split is set by the pack voltages, not on file. With the Pi's wakes placed at night (or the Pi dormant) **the docks are never recharged: the bank is the A pair alone** (first kit column).")
p()

p("## 4. Sensitivity")
p()
p("### 4.1 Pi awake power and chain efficiency, case (a) with no dish and case (b) 5 h")
p()
p("| Pi at header (W) | eta | (a) Pi always on, no dish: Wh/day | sun needed (PSH) | (b) 5 h awake + rev10 dish: Wh/day | sun needed (PSH) |")
p("|---|---|---|---|---|---|")
for pp in P_PI_RANGE:
    for eta in (ETA_PI[0], ETA_PI[2]):
        ea = day_load(24, 0, p_pi=pp, eta_pi=eta)["total"]
        eb = day_load(5, SCHED[sched_keys[1]], p_pi=pp, eta_pi=eta)["total"]
        p(f"| {pp:.2f} | {eta:.0%} | {ea:.1f} | {psh_needed(ea, I_CAP_FW):.2f} | {eb:.1f} | {psh_needed(eb, I_CAP_FW):.2f} |")
p()
p("### 4.2 Dish average power, Pi always on, dish on the SPEC 1.5 schedule")
p()
p(f"| Dish average (W) | Wh/day | sun needed (PSH) at the {I_CAP_FW:.2f} A ceiling |")
p("|---|---|---|")
for pd in P_DISH:
    e = day_load(24, SCHED[sched_keys[0]], p_dish=pd)["total"]
    nd = psh_needed(e, I_CAP_FW)
    p(f"| {pd} | {e:.0f} | {'never: above what 200 W can give under the 8 A ceiling' if nd == float('inf') else f'{nd:.1f}'} |")
p(f"- Most the charger can put in per day at the {I_CAP_FW:.2f} A ceiling (sun all day at full strength): about {I_CAP_FW*V_CHG*DAY_H:.0f} Wh [calc]; at 200 W x {DERATE} x {ETA_CHG[1]} with no ceiling and a 12 h half-sine at 1000 W/m2 peak: {harvest(1000*2*DAY_H/math.pi/1000, 99):.0f} Wh [calc].")
p()
p("### 4.3 What the Pi's off-state current must be (case (b), what must be true)")
p()
p("Largest Pi-halted current (mA at 5.1 V, through the buck at 60 %) for which the case still balances at the stated sun [calc]. Board standing current at its typical total; the official figure is 3 mA.")
p()
p("| Case | at 4.0 PSH | at 2.0 PSH | at 1.0 PSH |")
p("|---|---|---|---|")
for tag, name, hpi, hd, e, need, hn, hz, dn, fp in RESULTS:
    if tag != "b":
        continue
    cells = []
    for psh in (4.0, 2.0, 1.0):
        rest = e["total"] - e["Pi halted (RTC alarm state)"]
        room = harvest_split(psh, hpi, "night")[0] - rest
        hoff = 24 - hpi
        if room <= 0:
            cells.append("fails at any off current")
        else:
            w = room / hoff - IQ_BUCK * V_NOM
            ma = w * ETA_OFF[1] / 5.1 * 1000
            cells.append(f"{ma:.0f} mA" if ma < 1000 else "> 1 A")
    p(f"| ({tag}) {name} | " + " | ".join(cells) + " |")
p()
dormant = [r for r in RESULTS if r[1].startswith("dormant")][0]
wh_d = dormant[4]["total"]
p(f"- Dormant state (Pi halted except a 6 min check a day): {wh_d:.2f} Wh/day. Of that the Pi's 6 min awake is {dormant[4]['Pi awake']:.2f} Wh, the board's standing current {dormant[4]['board standing (24 h)']:.2f} Wh and the halted Pi {dormant[4]['Pi halted (RTC alarm state)']:.2f} Wh.")
p(f"- With WARM_STANDBY instead (POWER_OFF_ON_HALT left at 0: 1 to 1.4 W, `raspberry_pi_5_power.md` section 2) the halted Pi alone would cost {1.0/ETA_PI[1]*24:.0f} to {1.4/ETA_PI[1]*24:.0f} Wh/day: **`POWER_OFF_ON_HALT=1` is mandatory.**")
p()

p("## 5. Worst week of solar (case (c))")
p()
p("- **Not computable: no seasonal, monthly or worst-week irradiance figure for Salonga, and no canopy-shade figure, is in this repo or in `~/dome`** (searched for 'peak sun', 'irradiance', 'insolation', 'Wh/day' in `state/`, `design/`, `refs/`, `~/dome`; the only figure is the open-sky 4.0 PSH ESTIMATE above). Salonga is near the equator, so the bad weeks are cloud and rain, not winter; how bad is not on file.")
p("- What the table in section 2 gives instead: the peak-sun hours each case needs ('sun needed'). Read it against a site figure when one is found (for example a NASA POWER or PVGIS monthly minimum for the coordinates, scaled for canopy). Until then a week with less sun than 'sun needed' is a week of drawdown at (load - harvest) a day:")
p()
p("| Case | Drawdown per day at 1.0 PSH (Wh) | days the kit (2 x LF-H + 2 x PR-CU-R567) lasts at that rate (80 % usable) |")
p("|---|---|---|")
for tag, name, hpi, hd, e, need, hn, hz, dn, fp in RESULTS:
    dd = e["total"] - harvest_split(1.0, hpi, "night")[0]
    kit = KITS[1][1] * USABLE[1]
    days = "no drawdown" if dd <= 0 else f"{kit/dd:.1f}"
    p(f"| ({tag}) {name} | {max(dd,0):.1f} | {days} |")
p()

p("## 6. What must be true for the owner's design to survive")
p()
must = [
    f"`POWER_OFF_ON_HALT=1` and `WAKE_ON_GPIO=0` in every Pi's EEPROM (a halted Pi otherwise costs 27 to 37 Wh/day, about the whole of a 1 PSH day's harvest).",
    "The Pi halts only after it has set and read back a valid RTC alarm; `kernel_watchdog_timeout` and `BOOT_WATCHDOG_TIMEOUT` set. V6d: there is no recovery timer: a Pi that halts without a valid alarm stays off until someone presses the panel button (owner exception, DECISIONS D-030 V6d line).",
    "The Pi's 5 V stays on through every halt (nothing on the board cuts it but the buck's own EN under-voltage cut, `pi_uv_cut.md`), and the Pi buck's EN defaults ON in hardware so that a bank that recovers from its BMS cut-off restarts the Pi by itself ('5 V reapplied' boots it, `raspberry_pi_5_power.md` section 4 item 3). This reverses the old 'Pi 5 V default OFF' rule (FWH-003) for this one rail: an owner decision.",
    f"The dish schedule, not the Pi, sets survival. Pi always on with the dish on the SPEC 1.5 schedule needs {RESULTS[0][5]:.2f} PSH every day ({RESULTS[0][4]['total']:.0f} Wh/day) and the kit (2 x LF-H + 2 x PR-CU-R567) carries it for only {KITS[1][1]*USABLE[1]/RESULTS[0][4]['total']:.1f} days with no sun: it does not survive a dull day. The dish's SPEC schedule needs a battery-state rule that cuts it back as soon as the day's harvest falls short.",
    f"Pi always on with the dish on the rev10 schedule needs about {RESULTS[1][5]:.1f} PSH every day on average; at the 4.0 open-sky estimate the margin is {H4-RESULTS[1][4]['total']:+.0f} Wh/day, and any shade or cloud makes it negative.",
    f"D-044: the 7.50 A ceiling needs the Pi's per-pack loop running (awake). Before a halt the Pi may set ICHG_REG = 2.80 A and only then WATCHDOG = 00; otherwise the charge ceiling falls to the pin's {I_CAP_DEF:.2f} A (R114) while it sleeps.",
    "The docks are charged only while the Pi is awake (V6b; D-029 item 2): firmware must place awake windows in daylight, with both dock charge diodes on (wing present and inside 0 to 45 C), or the kit autonomy figures are not reachable and the bank is the A pair alone (section 3).",
    "V6d: no forced wakes. A 'dormant' day is the one 0.1 h check the case states; a halt may last as long as the RTC alarm the Pi set.",
    f"Pi halted current: the official 3 mA at 5.1 V is far below every limit in section 4.3; it is not the constraint. At the battery it is {pit:.0f} uA (through the buck at {ETA_OFF[1]:.0%}) against the board's own {bt:.0f} uA typical ({bm:.0f} max; the largest row is the 8 enabled discharge-diode controllers): together {(bt+pit)*1e-6*V_NOM*24:.2f} Wh/day.",
]
for i, m in enumerate(must, 1):
    p(f"{i}. {m}")
p()
p("## 7. Bench tests this rests on")
p("- Pi 5 + NVMe base + harness: battery current in the RTC-alarm state at 12.8 V through the real buck, at 25 C and 60 C.")
p("- TPS56837 input current at 0, 3 and 20 mA out (Eco-mode).")
p("- Pi awake average power over a day of the real workload (AudioMoth recording, detection, uploads).")
p("- Dish average power over a real upload window at 12 to 14 V.")
p("- Site irradiance: one week of the charger's ADC log (PV power) on site, or a published monthly minimum for the coordinates.")
p()
p("## NOT ON FILE")
p("- Site irradiance, seasonal minimum, canopy shade; panel datasheet; day length (ASSUMED 12 h).")
p("- Pack discharge curve and usable fraction above the 11.0 V cut; pack self-discharge and BMS drain.")
p("- TPS56837 light-load efficiency; Pi chain efficiency at 1 A.")
p("- Pi 5 current in STANDBY with an NVMe base fitted; any maximum for the 3 mA figure.")

# ---------------------------------------------------------------- headline (inserted at the top)
ra = [r for r in RESULTS if r[0] == "a"]
rb = [r for r in RESULTS if r[0] == "b"]
head = []
spec_a = ra[0]
kit_u = KITS[1][1]*USABLE[1]
apair_u = KITS[0][1]*USABLE[1]
head.append(f"**D-065 (4 Dec 2026, solar audit H2 / L3): the A pair raises the pin ceiling itself ({I_CAP_APAIR:.2f} A, was {I_CAP_DEF:.2f} A with no dock line), any dock line gives {PIN_DOCK:.2f} A, and the 80 m cable loss is now in every figure. Per-state harvest: section 0b.**")
head.append("")
head.append(f"**D-044 (3 Dec 2026): with per-pack charge sense the awake ceiling is {I_CAP_FW:.2f} A: harvest at 4.0 PSH is {H4:.0f} Wh/day (D-039's 3.00 A gave {harvest(PSH_OPEN, 3.00):.0f}; unclipped array {harvest(PSH_OPEN, 99):.0f}); {harvest(PSH_OPEN, I_CAP_APAIR):.0f} with the A pair alone.**")
head.append("")
head.append(f"**Verdict (V6d: no recovery timer, so no forced wakes; no-host ceiling {I_CAP_DEF:.2f} A from the netlist, docks charged only while the Pi is awake): as specified (Pi always on, dish on the SPEC 1.5 schedule) the station does NOT survive dull weather: {spec_a[4]['total']:.0f} Wh/day, {spec_a[5]:.2f} PSH every day, {kit_u/spec_a[4]['total']:.1f} days on the kit (2 x LF-H + 2 x PR-CU-R567). With the Pi halted between wakes (case b) harvest at the open-sky 4.0 PSH ESTIMATE is {rb[0][7]:.0f} Wh/day if the Pi's awake hours fall at night (A packs only, {I_CAP_DEF:.2f} A ceiling) and {rb[0][6]:.0f} Wh/day if they are centred on noon; every case (b) load ({rb[-1][4]['total']:.0f} to {rb[0][4]['total']:.0f} Wh/day) still balances at 4.0 PSH, and needs {rb[-1][5]:.2f} to {rb[0][5]:.2f} PSH. But the docks are charged only in awake daylight hours: with wakes at night or a dormant Pi the bank is the A pair alone ({apair_u:.0f} Wh usable: {apair_u/rb[0][4]['total']:.1f} to {apair_u/rb[-1][4]['total']:.1f} days with no sun), not the kit ({kit_u:.0f} Wh). The Pi's halted current is not the constraint; the dish hours and where the Pi's wakes fall are.**")
head.append("")
head.append("| Case | Load (Wh/day) | Balance @ 4.0 PSH, wakes at noon / at night | Sun needed (PSH, night) | No-sun days: A pair only / kit 2 x LF-H + 2 x PR-CU-R567 (80 % usable) | Dock window @ 4.0 PSH (Wh) |")
head.append("|---|---|---|---|---|---|")
for tag, name, hpi, hd, e, need, hn, hz, dn, fp in RESULTS:
    nd = f"{need:.1f}" if need != float("inf") else "never"
    head.append(f"| ({tag}) {name} | {e['total']:.1f} | {hn-e['total']:+.0f} / {hz-e['total']:+.0f} | {nd} | {apair_u/e['total']:.1f} / {kit_u/e['total']:.1f} | {dn:.0f} |")
head.append("| (c) worst week of solar | - | **not computable: no seasonal or canopy irradiance in the repo** (section 5) | - | - | - |")
L[HEAD_IDX:HEAD_IDX] = head

OUT.write_text("\n".join(L) + "\n")
print(f"wrote {OUT}")
for tag, name, hpi, hd, e, need, hn, hz, dn, fp in RESULTS:
    print(f"({tag}) {e['total']:7.1f} Wh/day  need {need:5.2f} PSH  harvest noon {hn:.0f} night {hz:.0f} dock {dn:.0f}  {name}")
print(f"harvest @4 PSH: {H4:.0f} (fw) {harvest(PSH_OPEN, I_CAP_DEF):.0f} (default)  board {bt:.0f}/{bm:.0f} uA  pi-off {pit:.0f}/{pim:.0f} uA")
