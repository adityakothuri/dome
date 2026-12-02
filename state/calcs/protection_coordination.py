#!/usr/bin/env python3
"""Protection coordination for the Dome A core board (requirement PRT-020).

Calculation and PROPOSAL only. Writes state/calcs/protection_coordination.md and nothing else.
No intent file, netlist, SPEC, requirement or decision is changed.
Every constant names the repo file (and the datasheet page) it comes from. ASSUMED = not on file,
carried with a range. NOT ON FILE = searched for in the repo, not found. [calc] = arithmetic here.
[curve] = read from a rendered datasheet figure.

The script reads the block files and the calcs that own its inputs (read-only) and stops if a value this calc
is built on has moved. It asserts its own arithmetic (section 9 of the output) and stops, writing nothing, if a
check fails. The coordination rows themselves (section 10) are results, not stops. Every row ends as one of
PASS, FAIL, UNVERIFIED (inside the limit, but an input or the limit has no datasheet on file) or
NO RATING ON FILE (there is no limit to compare with).

Run: .venv/bin/python state/calcs/protection_coordination.py [--rev REV] [--out FILE]
     --rev REV   read every input (state/intent/*.yaml, port_switch.md, trace_widths.md, thermal.md) from that git
                 revision instead of the working tree. Use it while the netlist is being edited: the calc describes
                 ONE netlist, and it stops if the files it reads are not that netlist.
     --out FILE  write the report there instead of beside the script (seeded-fault runs in a scratch copy).
(needs PyYAML, as scripts/intent_lib.py)
"""
import argparse
import math
import pathlib
import re
import subprocess
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
_AP = argparse.ArgumentParser(description="Protection coordination calc (PRT-020)")
_AP.add_argument("--rev", help="git revision to read every input file from (default: the working tree)")
_AP.add_argument("--out", help="output file (default: protection_coordination.md beside the script)")
ARGS = _AP.parse_args()
OUT = pathlib.Path(ARGS.out) if ARGS.out else pathlib.Path(__file__).with_suffix(".md")
sys.path.insert(0, str(ROOT / "scripts"))
import eseries  # noqa: E402  (scripts/eseries.py, the E96 helper every calc uses)

INPUT_FILES = []     # every repo file read through src(), for the header of the report


def _git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)


def src(rel):
    """Text of a repo file, from the working tree or from --rev. Read-only."""
    if rel not in INPUT_FILES:
        INPUT_FILES.append(rel)
    if ARGS.rev:
        r = _git("show", f"{ARGS.rev}:{rel}")
        if r.returncode:
            raise SystemExit(f"STOPPED: cannot read {rel} at revision {ARGS.rev}: {r.stderr.strip()}")
        return r.stdout
    f = ROOT / rel
    if not f.is_file():
        raise SystemExit(f"STOPPED: {rel} is not in the working tree. This calc describes the netlist it was written for; the netlist has moved and the calc must be re-derived "
                         "(or run it with --rev on the revision it describes). Nothing written.")
    return f.read_text()


def stop(msg):
    print("STOPPED: " + msg + " Nothing written.")
    sys.exit(1)

L = []
P = L.append
CHECKS = []      # (id, text, ok): arithmetic and input checks; any False stops the script
FINDINGS = []    # coordination rows for PRT-020: results, written to the table and the YAML block


def table(head, rows):
    P("| " + " | ".join(head) + " |")
    P("|" + "---|" * len(head))
    for r in rows:
        P("| " + " | ".join(str(c) for c in r) + " |")
    P("")


def check(cid, text, ok):
    CHECKS.append((cid, text, bool(ok)))


def near(a, b, tol):
    return abs(a - b) <= tol


# =====================================================================================================
# 1. INPUTS ON FILE
# =====================================================================================================
# ---- box air temperatures: state/calcs/thermal.md section 3.3 (table "Results at 45 C and 35 C outside")
T_BENCH = 25.0          # C, room; the fuse sheet's 100 % point (LPM p.2 curve: 100.25 % at 25 C)
T_TYP35 = 55.0          # C, (iii) typical day, nominal, 35 C outside
T_TYP = 64.0            # C, (iii) typical day, nominal coefficients, 45 C outside  -> "typical day"
T_DESIGN = 70.0         # C, design-to inside air (thermal.md 3.3 last bullets; PROPOSAL there)
T_BOARD = 85.0          # C, design-to board temperature at board-cooled parts (same place)
T_WORST = 88.0          # C, (iii) typical day, worst column, 45 C outside                -> "worst column"
T_FULL_WORST = 120.0    # C, (i) midday with the Pi at 5 W, worst column (the hottest row thermal.md does not call unreal)
T_GT = 45.0            # C, "at 45 C ambient inside the box": ground truth 16.1 (design/DOME_A_PCB_MEGA_PROMPT.md line 632), 1.3, INT-003
TEMPS = [T_BENCH, T_GT, T_TYP35, T_TYP, T_DESIGN, T_BOARD, T_WORST, T_FULL_WORST]
# Ambient bases a coordination row can stand on (review 2026-12-02 M1). key -> (air C, what it is, where it comes from)
AMBIENT = {
    "45": (T_GT, "45 C inside the box", "ground truth 16.1 / 1.3 and INT-003 wording; `thermal.md` section 3.3 says the box does not stay there (CONCERN 1)"),
    "64": (T_TYP, "64 C inside air", "`thermal.md` section 3.3 row (iii): typical day, nominal coefficients, 45 C outside"),
    "70": (T_DESIGN, "70 C inside air", "`thermal.md` section 3.3 design-to figure (PROPOSAL); covers the 64 C typical day; holds only while firmware sheds load as `thermal.md` section 7 proposes (Starlink off, Pi shut down at 68 C air)"),
    "88": (T_WORST, "88 C inside air (hot box)", "`thermal.md` section 3.3 row (iii), worst column, 45 C outside; with the section 7 shedding in force the dish is off before this air is reached, so it applies only with a blank MCU or if that shedding is never implemented"),
    "room": (T_BENCH, "room ambient", "the fuse sheet's and the connector makers' own test condition"),
    "any": (None, "not temperature dependent", "-"),
}

# ---- F301: Littelfuse Low Profile MINI 0891 (refs/datasheets/littelfuse_lpmini_0891.pdf, REV07272021; "LPM")
# Opening-time table, LPM p.1 "Time-Current Characteristics": % of rating -> (min s, max s)
LPM_ROWS = [(110, 360000.0, math.inf), (135, 0.75, 120.0), (200, 0.15, 5.0), (350, 0.08, 0.25), (600, 0.03, 0.1)]
LPM_I2T = {10: 102.0, 15: 198.0}       # A2s typical, LPM p.1 "Ratings" table
LPM_RCOLD = {10: 7.59, 15: 4.70}       # mohm typical cold, LPM p.1
LPM_T_MAX = 125.0                      # C, "Recommended Environmental Temperature -40 to +125 C", LPM p.1
LPM_SERIES = [2, 5, 7.5, 10, 15, 20, 25, 30]   # A, LPM p.1 "Ratings" table


def rerate_lpm(t):
    """LPM p.2 'Temperature Rerating Curve' [curve]: a straight line, 110 % at -40 C, 95 % at 60 C, about 85.5 % at 123 C
    (state/datasheets/fuses_lowprofile.md section 2 read the same three points; re-read on the rendered page 2 Dec 2026)."""
    return 1.10 - 0.0015 * (t + 40.0)


# LPM p.1 "Time-Current Characteristic Curves" [curve]: the drawn line of the 10 A and the 15 A fuse, traced on the page
# rendered at 500 dpi (frame 1 A to 1000 A over 954 px, 1000 s to 0.01 s over 1628 px; centre of the coloured line; the
# line is 1.8 % of current wide). The sheet does not say whether the line is an average, a minimum or a maximum, nor at
# what temperature it was taken: taken here as TYPICAL at room temperature (ASSUMED). The chart stops at 1000 s.
# (seconds, % of rating)
LPM_CURVE = {
    10: [(900, 116.8), (300, 117.3), (120, 118.1), (60, 119.4), (30, 121.2), (10, 127.5), (5, 136.5), (2, 154.4), (1, 175.3),
         (0.5, 208.5), (0.2, 294.1), (0.1, 388.7), (0.05, 519.3), (0.02, 762.2)],
    15: [(900, 116.0), (300, 120.3), (120, 124.7), (60, 127.5), (30, 131.2), (10, 136.1), (5, 141.1), (2, 155.0), (1, 172.7),
         (0.5, 205.5), (0.2, 280.6), (0.1, 374.9), (0.05, 521.2), (0.02, 819.5)],
}
# Holder: Keystone 3557-2, UL 30 A, -50 to +145 C (fuses_lowprofile.md section 2, Keystone catalog p.42); no temperature-rise figure.
HOLDER_A = 30.0

# ---- F201: Littelfuse NANO2 0451010.MRL (refs/datasheets/littelfuse_451_453.pdf, revised 06/15/17; "F451")
F451_ROWS = "100 %: 4 hours minimum; 200 %: 5 s maximum (ratings up to 10 A)"   # F451 p.1 "Electrical Characteristics for Series"
F451_CONT = 0.75    # F451 p.3 note 1: "Rerating depicted in this curve is in addition to the standard derating of 25% for continuous operation"


def rerate_451(t):
    """F451 p.3 'Temperature Re-rating Curve' [curve]: about 108 % at -60 C, 100 % at 25 C, about 91 % at 125 C
    (fuses_lowprofile.md section 4; re-read on the rendered page 2 Dec 2026)."""
    return 1.00 - 0.0009 * (t - 25.0)


# ---- LM74910-Q1 Starlink switch (state/datasheets/lm74910-q1.md sections 5 and 8; constants as state/calcs/starlink_direct.py)
OCP = (1.08, 1.22, 1.32)                 # V, breaker comparator, p.7; eq. 3 (p.19) / eq. 11 (p.32) use 1.2 V
OFFSET = 2.1e-3                          # V, sense offset, p.7
ISCP_BIAS = (9.5e-6, 10.5e-6, 12e-6)     # A, p.7
SCP_BASE = (17.86e-3, 20e-3, 22.77e-3)   # V, p.8
TMR_I = (65e-6, 82.3e-6, 97e-6)          # A, p.8 (82.3 uA is the figure inside eq. 4, p.20)
TMR_V = (1.1, 1.2, 1.4)                  # V, p.8
RSENSE_TOL = 0.013                       # 1 % + 0.3 % TCR (boost_lm5123.md section 12, as starlink_direct.py)
T_HARD_SHORT_US = (3.0, 5.5)             # us typ / max, p.10 (starlink_direct.md 3.3)
RETRY_S = 1.54                           # s, B12 C1205 role line and starlink_direct.md 3.2
IMON_MV_PER_A = 184.0                    # B12 R1205 role line (5.11 k)
LADDER_OPEN = (8.77, 9.23, 9.79)         # V falling, R1208 6.34 k, starlink_direct.md 3.4
LADDER_DROP = 0.15                       # V, starlink_direct.md 3.4 table header ("less 0.15 V of drop")


# Current-scaling spread (review 2026-12-02 H1). SNOSDE6C p.7, "CURRENT SENSE AMPLIFIER" rows: V(GE_SET) "VSNS to VIMON scaling",
# RSET = 50 ohm, RIMON = 5 kohm (VSNS 6 to 30 mV): 82 / 90 / 97. The row is NAMED for the IMON output. The breaker compares the ILIM
# pin with V(SNS_TH) (p.7); eq. 3 (p.19) is R(ILIM) = 12 x RSET / (RSENSE x ILIM), which with the 1.2 V threshold means the ILIM pin
# sources VSNS / (10 x RSET) [calc], a different ratio from IMON's 0.9 x VSNS / RSET (eq. 7, p.23). Figure 8-8 (p.23) draws ILIM and IMON
# as two outputs of the one sense stage fed from RSET. The datasheet gives NO tolerance for the ILIM ratio and no trip tolerance in amps
# (lm74910-q1.md "NOT FOUND" list: "A tolerance for the ILIM trip current in amps"). So the datasheet does not settle whether the
# 82 / 90 / 97 spread is in the breaker path: BOTH windows are computed, both are printed, and the WORSE one decides every row.
GE_SET = (82.0, 90.0, 97.0)


def breaker_terms(rilim, rs, rset=49.9, scaling=False):
    """R(ILIM) = 12 x RSET / (RSENSE x ILIM), lm74910-q1.md section 8 (p.19 eq. 3, p.32 eq. 11).
    scaling=False: threshold, offset and resistor tolerances only (as starlink_direct.py).
    scaling=True: the same with the p.7 scaling spread applied to the ILIM path (low gain = more current before the trip)."""
    vt = 12.0 * rset / rilim
    g_lo = GE_SET[1] / GE_SET[2] if scaling else 1.0
    g_hi = GE_SET[1] / GE_SET[0] if scaling else 1.0
    lo = (vt * OCP[0] / 1.2 * 0.99 / 1.01 * g_lo - OFFSET) / (rs * (1 + RSENSE_TOL))
    hi = (vt * OCP[2] / 1.2 * 1.01 / 0.99 * g_hi + OFFSET) / (rs * (1 - RSENSE_TOL))
    return lo, vt / rs, hi


def breaker(rilim, rs, rset=49.9):
    """The deciding window: the lower minimum and the higher maximum of the two readings above."""
    a, b = breaker_terms(rilim, rs, rset, False), breaker_terms(rilim, rs, rset, True)
    return min(a[0], b[0]), a[1], max(a[2], b[2])


def fast_trip(riscp, rs):
    """(I(ISCP) x RISCP) + 20 mV over RSENSE, p.22 eq. 6; spread as starlink_direct.py."""
    lo = (SCP_BASE[0] + ISCP_BIAS[0] * riscp * 0.99) / (rs * (1 + RSENSE_TOL))
    ty = (SCP_BASE[1] + ISCP_BIAS[1] * riscp) / rs
    hi = (SCP_BASE[2] + ISCP_BIAS[2] * riscp * 1.01) / (rs * (1 - RSENSE_TOL))
    return lo, ty, hi


# ---- Pi rail, TPS56837 (state/datasheets/tps56837.md; state/calcs/pi_rail.md)
PI_VOUT = 5.16                    # V set point, pi_rail.md section 3 (B10 status line)
PI_I = 5.0                        # A, SPEC; _shared.yaml +5V_PI i = 5
PI_EFF = 0.96                     # Figure 7-2 (p.21) at 12 V in, 5 A: pi_rail.md section 11
PI_VALLEY = (6.0, 7.2, 8.5)       # A, ILIM-1, tps56837 p.5 (R1001 10 k, Table 6-1 p.13)
PI_RIPPLE = 2.53                  # A p-p in the limit, pi_rail.md section 4 ("valley limit maximum 8.5 A + ripple 2.53 A")
PI_ONSET = (6.6, 9.8)             # A of load at which the valley limit starts to act, pi_rail.md section 10
PI_EFF_EDGE = (0.85, 0.90, 0.96)  # ASSUMED: no efficiency figure on file at 9.8 A out; pi_rail.md section 10 uses 0.9
PI_HICCUP = "below 65 % of the set point for 256 us: off 49 ms, retry for ever, about 2.9 A rms into a dead short (pi_rail.md section 10; tps56837 p.6, p.15)"
PI_IDLE_W = 5.0                   # W, the "Pi 5 W" of thermal.md section 2 cases

# ---- AudioMoth switch, TPS2553 (state/datasheets/tps2553.md section 8; equations datasheet p.16, p.17; B14 header comment)
R1401_K = 52.3

# ---- Spare outputs, TPS16630 (state/datasheets/tps1663.md; state/calcs/spares.md sections 1 and 5)
SP_ACC = 0.08                     # +/-8 % ASSUMED between the 2 A and 4.5 A rows (spares.md section 1; datasheet p.8)
SP_HOLD_MS = (129.0, 162.0, 202.0)   # ms in limit before latch-off, p.10 (spares.md section 5)
SP_LOAD_ASSUMED = 3.0             # A: the SPEC gives no spare-output current (B13 R1301 note); 3.0 A is what 5.36 k always carries

# ---- Pack ports (state/calcs/port_switch.md section 3 and section 5). The trip levels are READ from that file in section 2 below.
PORT_OFF_US = (3.0, 6.2)                # us, gate off after the fault starts (section 5 table, rows 0.25 to 1.5 uH)

# ---- Charger BQ25756 (state/datasheets/bq25756.md 5.2: ICHG_MAX = KICHG / RICHG, p.8, p.24; state/calcs/charger_bq25756.md)
KICHG = (48.0, 50.0, 52.0)        # A x kohm
CHG_IN_LIMIT = (6.62, 6.97, 7.32)  # A, input current limit with RILIM 2.87 k, charger_bq25756.md section 3

# ---- Always-on supply input: B07 net AON_VIN i (state/intent/B07_always_on.yaml), READ in section 2 below.
# D701 / D302 / D304: PMEG10010ELR, state/datasheets/pmeg10010elr.md section 3 (Table 5 "Limiting values", p.2)
PMEG_IFAV, PMEG_IFSM, PMEG_IFSM_MS = 1.0, 50.0, 8.3    # A average (square wave, 50 %); A non-repetitive peak, 8.3 ms half sine, Tj(init) 25 C

# ---- Dish (state/calcs/starlink_direct.md section 0: Starlink Mini specification sheet as recorded in
#      ~/dome/dome_cad/v2/refs/connectors/PARTS.md section 11)
P_DISH_MAX, P_DISH_TYPDAY = 60.0, 30.0   # W; 30 W is thermal.md case (iii)
V_DISH_MIN = 12.0                         # V, sheet minimum and the firmware dish-off level of SPEC 1.5
DISH_LEAD = ("18 AWG", 0.25)              # ~/dome/dome_cad/bom/bom.json:93-94 as cited by starlink_direct.md section 0

# ---- Bank and packs (state/calcs/two_pack_a.md section 0: vendor-page record, no pack datasheet file)
V_FULL, V_NOM = 14.6, 12.8
PACK_LIMIT = 7.0                          # A, "7 A protection + 7 A polyswitch" (DECISIONS D-018; CAD_SYNC exchange 13). Vendor-page record, no pack datasheet
PACK_LEAD_M = 0.152                       # m, CAD_SYNC exchange 13. The gauge is READ from `B03_hub.yaml` J301 in section 2 below
A_PATH = (16.2, 41.5)                     # mohm, pack terminals to BAT_BANK, two_pack_a.md section 0
W_PATH = (28.7, 108.7)                    # mohm, wing pack to BAT_BANK, two_pack_a.md section 0
R_PACK = 50.0                             # mohm ASSUMED (thermal.md line 39); NOT ON FILE
TWO_A_SHARE = {"equal": 0.50, "no contact spread": 0.57, "full spread, 0 ohm packs": 0.72, "full spread, 50 mohm packs": 0.58}  # two_pack_a.md 2.1
PV_ISC = 6.0                              # A, "about 6 A" (pv_input.md section 0, DECISIONS D-004); no panel datasheet on file

# ---- Connector figures (state/datasheets/connectors.md; pages are the maker documents')
# HCS-PS = refs/datasheets/molex_ps-45750-001-001_minifit_plus_hcs.pdf rev D2, p.9 "4.3 MAXIMUM CURRENT RATING", wire-to-board, dual row
HCS_WTB = {("16 AWG", 2): 12.5, ("16 AWG", 4): 11.5, ("16 AWG", 6): 10.0,
           ("18 AWG", 2): 10.5, ("18 AWG", 4): 9.5, ("18 AWG", 6): 8.5,
           ("20 AWG", 2): 9.0, ("20 AWG", 4): 8.0, ("20 AWG", 6): 7.0}
HCS_TLIM = 105.0      # C including the 30 C rise, HCS tin, HCS-PS p.12 (connectors.md 1.3)
MF_FORMED_TLIM = 80.0  # C including the rise, Mini-Fit Jr "formed brass" terminals, MF-PS p.9; whether the 39-30-10xx header pins
#                        are formed or solid is NOT stated on the drawing (connectors.md concern 3)
# UF3-PS = refs/datasheets/molex_ps-43045-001_microfit.pdf rev R, p.8 (wire-to-board, tin), temperature p.11
UF3_2CKT_20AWG, UF3_24CKT_20AWG, UF3_TLIM = 7.0, 4.5, 105.0
# GH = refs/datasheets/jst_gh.pdf p.1
GH_A, GH_TLIM = 1.0, 105.0
# MEGA-PS = refs/datasheets/molex_ps-76823-100-001_megafit.pdf p.7 (wire-to-board, 2 circuits, tinned wire), wire range p.6
MEGA_2CKT = {"12 AWG": 23.0, "14 AWG": 21.0, "16 AWG": 17.0}
# Dock: Mill-Max Maxnetic, per pin, DECISIONS D-018 record (no datasheet in this repo); 80 C maximum per thermal.md concern 12
DOCK_PIN_A, DOCK_PIN_DERATED, DOCK_TLIM = 9.0, 7.2, 80.0
DOCK_PIN_R = (10.0, 25.0)   # mohm: 10 ASSUMED minimum, 25 maximum (port_switch.md 3a)
RISE_C = 30.0               # C, the temperature rise every Molex / JST figure above is given for (HCS-PS p.9, UF3-PS p.8, GH p.1)
RULE = 0.80                 # ground truth 16.1 and 1.3; INT-003

# ---- Wire (physical constants, FLAGGED as computed, as battery_side.md 1.3 and starlink_direct.md section 0)
RHO20, ALPHA = 1.724e-8, 0.00393


def awg_area(n):
    d = 0.127e-3 * 92 ** ((36 - n) / 39.0)     # AWG definition
    return math.pi * d * d / 4


def wire_mohm_per_m(awg, t=20.0):
    return RHO20 * (1 + ALPHA * (t - 20.0)) / awg_area(int(awg.split()[0])) * 1e3


# ---- Copper widths: state/calcs/trace_widths.py (IPC-2221B, 20 C rise, outer 1 oz 0.035 mm); the formula is copied and checked
def width_mm(i, t_mm=0.035, outer=True, dt=20.0):
    k = 0.048 if outer else 0.024
    a_mil2 = (i / (k * dt ** 0.44)) ** (1 / 0.725)
    return a_mil2 / (t_mm / 0.0254) * 0.0254


def wfmt(x):
    return f"{x:.2f} mm" if x < 1 else f"{x:.1f} mm"


# =====================================================================================================
# 2. READ THE BLOCK FILES (read-only) AND STOP IF THE BASIS HAS MOVED
# =====================================================================================================
def blk(name):
    return yaml.safe_load(src(f"state/intent/{name}"))


BLOCKS = ("B01_charger", "B02_pv_input", "B03_hub", "B04_ports", "B07_always_on", "B10_pi", "B12_starlink", "B13_spares", "B14_audiomoth")
B = {n: blk(f"{n}.yaml") for n in BLOCKS}
SHARED = blk("_shared.yaml")["shared"]

if ARGS.rev:
    _r = _git("rev-parse", "--short", ARGS.rev)
    SRC_REV = _r.stdout.strip() or ARGS.rev
    SRC_NOTE = f"git revision `{SRC_REV}` (`--rev {ARGS.rev}`)"
else:
    SRC_REV, SRC_NOTE = None, "the working tree"
# files that differ between the revision read and the working tree (later commits and uncommitted edits alike)
_d = _git("diff", "--name-only", ARGS.rev, "--", "state/intent", "state/calcs/port_switch.md", "state/calcs/trace_widths.md", "state/calcs/thermal.md") if ARGS.rev else None
DIRTY = [ln for ln in _d.stdout.splitlines() if ln.strip()] if _d else []
HEAD_REV = _git("rev-parse", "--short", "HEAD").stdout.strip()


def comp(block, ref):
    try:
        return B[block]["components"][ref]
    except KeyError:
        stop(f"`{block}.yaml` (read from {SRC_NOTE}) has no component {ref}. This calc describes the netlist it was written for; the netlist has moved and the calc must be re-derived.")


def net(block, name):
    nets = SHARED if block == "_shared" else B[block]["nets"]
    if name not in nets:
        stop(f"`{block}.yaml` (read from {SRC_NOTE}) has no net {name}. This calc describes the netlist it was written for; the netlist has moved and the calc must be re-derived.")
    return nets[name]


def net_i(block, name):
    v = net(block, name).get("i")
    if v is None:
        stop(f"`{block}.yaml` net {name} has no `i` field.")
    return float(v)


def lead_num(s, unit):
    m = re.match(r"\s*([0-9.]+)\s*" + unit, str(s))
    return float(m.group(1)) if m else None


def gauges(text):
    """Every wire gauge named in a block-file text, as 'NN AWG'."""
    return [f"{g} AWG" for g in re.findall(r"(\d+) AWG", str(text))]


EXPECT = [  # (block, ref, field, text that must be in it, what the calc uses it for)
    ("B03_hub", "F301", "part", "0891010.NXS", "main battery fuse 10 A, LP MINI"),
    ("B03_hub", "F301", "part", "3557-2", "fuse holder"),
    ("B03_hub", "J301", "part", "39-30-1040", "battery header, Mini-Fit 4 circuits"),
    ("B04_ports", "J401", "part", "39-30-1020", "dock port 1 header"),
    ("B04_ports", "R401", "part", "WSL25122L000FEA", "port 1 shunt, the part `port_switch.md` section 0 derives its trip from"),
    ("B04_ports", "R431", "part", "WSL25122L000FEA", "port 2 shunt"),
    ("B04_ports", "R401", "value", "2 mohm", "port 1 shunt value"),
    ("B04_ports", "R431", "value", "2 mohm", "port 2 shunt value"),
    ("B03_hub", "R501", "value", "1 mohm", "bank shunt (INA228), named in section 1"),
    ("B07_always_on", "D701", "part", "PMEG10010ELR", "battery leg of the always-on diode-OR (bus tap, section 3.4)"),
    ("B04_ports", "J431", "part", "39-30-1020", "dock port 2 header"),
    ("B02_pv_input", "F201", "part", "0451010.MRL", "PV fuse 10 A NANO2"),
    ("B02_pv_input", "J201", "part", "39-30-1060", "PV header, Mini-Fit 2x3"),
    ("B12_starlink", "J1201", "part", "39-30-1020", "Starlink header"),
    ("B12_starlink", "R1201", "value", "2 mohm", "RSENSE"),
    ("B12_starlink", "R1202", "value", "49.9R", "RSET"),
    ("B12_starlink", "R1203", "value", "499R", "RISCP"),
    ("B12_starlink", "R1204", "value", "36.5k", "RILIM"),
    ("B12_starlink", "C1205", "value", "68 nF", "CTMR"),
    ("B12_starlink", "R1208", "value", "6.34k", "undervoltage ladder"),
    ("B10_pi", "R1001", "value", "10k", "MODE resistor: ILIM-1"),
    ("B10_pi", "J1001", "part", "43045-1401", "Pi harness header"),
    ("B13_spares", "R1301", "value", "5.36k", "spare 1 limit"),
    ("B13_spares", "R1311", "value", "5.36k", "spare 2 limit"),
    ("B13_spares", "J1301", "part", "43045-0200", "spare header"),
    ("B14_audiomoth", "R1401", "value", "52.3k", "AudioMoth limit"),
    ("B14_audiomoth", "J1401", "part", "BM05B-GHS", "AudioMoth header"),
    ("B01_charger", "R114", "value", "16.5k", "charge ceiling, default"),
    ("B01_charger", "R115", "value", "10k", "charge ceiling, second resistor"),
]
for block, ref, field, want, why in EXPECT:
    got = str(comp(block, ref).get(field, ""))
    check("A5", f"`{block}.yaml` {ref} {field} still contains '{want}' ({why}); read: '{got[:48]}'", want in got)

FUSE_A = 10.0                                   # F301 as netlisted (the EXPECT line above pins 0891010)
RSENSE = lead_num(comp("B12_starlink", "R1201")["value"], "mohm") * 1e-3
RSET = lead_num(comp("B12_starlink", "R1202")["value"], "R")
RISCP = lead_num(comp("B12_starlink", "R1203")["value"], "R")
RILIM = lead_num(comp("B12_starlink", "R1204")["value"], "k") * 1e3
CTMR = lead_num(comp("B12_starlink", "C1205")["value"], "nF") * 1e-9
R1301_K = lead_num(comp("B13_spares", "R1301")["value"], "k")
R114_K = lead_num(comp("B01_charger", "R114")["value"], "k")
R115_K = lead_num(comp("B01_charger", "R115")["value"], "k")
PORT_RSH = (lead_num(comp("B04_ports", "R401")["value"], "mohm"), lead_num(comp("B04_ports", "R431")["value"], "mohm"))
NET_I = {"VLOAD": net_i("_shared", "VLOAD"), "BAT_BANK": net_i("_shared", "BAT_BANK"), "VBAT_SYS": net_i("_shared", "VBAT_SYS"), "+5V_PI": net_i("_shared", "+5V_PI"),
         "BATA_P": net_i("B03_hub", "BATA_P"), "BATA_F": net_i("B03_hub", "BATA_F"), "HUB_RB_SRC": net_i("B03_hub", "HUB_RB_SRC"),
         "HUB_LD_SRC": net_i("B03_hub", "HUB_LD_SRC"), "SL_OUT": net_i("B12_starlink", "SL_OUT"),
         "P1_PORT": net_i("B04_ports", "P1_PORT"), "P2_PORT": net_i("B04_ports", "P2_PORT"),
         "SP1_OUT": net_i("B13_spares", "SP1_OUT"), "SP2_OUT": net_i("B13_spares", "SP2_OUT"),
         "AM_VBUS": net_i("B14_audiomoth", "AM_VBUS"), "PV_CONN_P": net_i("B02_pv_input", "PV_CONN_P"),
         "CHG_BAT": net_i("B01_charger", "CHG_BAT"), "CHG_OUT": net_i("B01_charger", "CHG_OUT"),
         "AON_VIN": net_i("B07_always_on", "AON_VIN")}
I_AON = NET_I["AON_VIN"]                        # A, always-on supply input, B07 net AON_VIN i
check("A6", f"`_shared.yaml` +5V_PI i = {NET_I['+5V_PI']:g} A is the Pi rail current this calc uses ({PI_I:g} A, SPEC)", NET_I["+5V_PI"] == PI_I)
check("A6", f"both port nets carry the same `i`: P1_PORT {NET_I['P1_PORT']:g} A, P2_PORT {NET_I['P2_PORT']:g} A; both spare nets: {NET_I['SP1_OUT']:g} / {NET_I['SP2_OUT']:g} A",
      NET_I["P1_PORT"] == NET_I["P2_PORT"] and NET_I["SP1_OUT"] == NET_I["SP2_OUT"])

# ---- J301: the lead gauge and the number of contacts per pole are read from the block file (review M3, L7, H2)
J301_ROLE = str(comp("B03_hub", "J301").get("role", ""))
BATA_P_NOTE = str(net("B03_hub", "BATA_P").get("note", ""))
_g_role, _g_net = gauges(J301_ROLE), gauges(BATA_P_NOTE)
if len(set(_g_role)) != 1:
    stop(f"`B03_hub.yaml` J301 role names {_g_role or 'no'} lead gauge; exactly one is needed to pick the contact figure.")
PACK_GAUGE = _g_role[0]                          # the J301 line's gauge is the one used for the contact figure
PACK_LEAD = (PACK_GAUGE, PACK_LEAD_M)
GAUGE_OTHER = sorted(set(_g_net) - {PACK_GAUGE})  # any other gauge the same file gives for the same lead
_m = re.search(r"pack limit ([0-9.]+) A", BATA_P_NOTE)
BATA_P_NOTE_LIMIT = float(_m.group(1)) if _m else None
J301_POS = [p for p in net("B03_hub", "BATA_P")["pins"] if str(p).startswith("J301.")]
check("A5", f"`B03_hub.yaml` J301 names its lead gauge as {PACK_GAUGE}; sections 0, 1 and 6 of this file are written for 18 AWG (HCS-PS p.9: 9.5 A in 4 circuits)", PACK_GAUGE == "18 AWG")
J301_RECORD_DISAGREES = bool(GAUGE_OTHER) or (BATA_P_NOTE_LIMIT is not None and BATA_P_NOTE_LIMIT != PACK_LIMIT) or ("LF-H" not in J301_ROLE)

# ---- port trip levels: read from the calc that owns them (review M3); the shunt it used is checked against the block file
PORT_MD = src("state/calcs/port_switch.md")


def _port_row(label):
    m = re.search(r"\| " + re.escape(label) + r" \| ([0-9.]+) A \| ([0-9.]+) A \| ([0-9.]+) A \|", PORT_MD)
    if not m:
        stop(f"`port_switch.md` has no trip row '{label}' (typ | min | max).")
    typ, lo, hi = (float(x) for x in m.groups())
    return lo, typ, hi


PORT_TRIP_CHG = _port_row("Bus to pack (charge)")       # A min / typ / max, port_switch.md section 3
PORT_TRIP_DIS = _port_row("Pack to bus (discharge)")
_m = re.search(r"\| Shunt \| ([0-9.]+) mohm", PORT_MD)
PORT_MD_RSH = float(_m.group(1)) if _m else None
check("A6", f"`port_switch.md` derives the port trip from a {PORT_MD_RSH} mohm shunt; `B04_ports.yaml` R401 / R431 are {PORT_RSH[0]:g} / {PORT_RSH[1]:g} mohm",
      PORT_MD_RSH is not None and PORT_RSH[0] == PORT_MD_RSH and PORT_RSH[1] == PORT_MD_RSH)
check("A6", f"port trip rows read from `port_switch.md` are ordered min < typ < max: charge {PORT_TRIP_CHG}, discharge {PORT_TRIP_DIS}",
      PORT_TRIP_CHG[0] < PORT_TRIP_CHG[1] < PORT_TRIP_CHG[2] and PORT_TRIP_DIS[0] < PORT_TRIP_DIS[1] < PORT_TRIP_DIS[2])

# ---- box air: the figures typed in section 1 are checked against the thermal calc's own table (review M1)
THERMAL_MD = src("state/calcs/thermal.md")
_row = next((ln for ln in THERMAL_MD.splitlines() if ln.startswith("| (iii) typical day") and ln.count("|") == 9), "")
check("A18", f"`thermal.md` section 3.3 row (iii) still gives inside air {T_TYP:.0f} / {T_WORST:.0f} C at 45 C outside and {T_TYP35:.0f} C at 35 C outside",
      f"**{T_TYP:.0f} / {T_WORST:.0f}**" in _row and f"**{T_TYP35:.0f} / " in _row)
check("A18", f"`thermal.md` still proposes to design to inside air {T_DESIGN:.0f} C, board {T_BOARD:.0f} C, and to switch the Starlink off at 68 C air (section 7, level 3)",
      f"inside air {T_DESIGN:.0f} C, board {T_BOARD:.0f} C" in THERMAL_MD and re.search(r"\| 3 \| air >= 68 C.*Starlink off", THERMAL_MD) is not None)

# =====================================================================================================
# 3. DERIVED LEVELS
# =====================================================================================================
BRK_Q = breaker_terms(RILIM, RSENSE, RSET, scaling=False)   # quantified terms only: threshold, offset, resistors (as starlink_direct.md 3.2)
BRK_S = breaker_terms(RILIM, RSENSE, RSET, scaling=True)    # the same with the p.7 scaling spread 82 / 90 / 97 in the ILIM path
BRK = breaker(RILIM, RSENSE, RSET)                          # the deciding window: the worse end of each
FAST = fast_trip(RISCP, RSENSE)
BRK_T_MS = (CTMR * 0.9 * TMR_V[0] / TMR_I[2] * 1e3, CTMR * TMR_V[1] / TMR_I[1] * 1e3, CTMR * 1.1 * TMR_V[2] / TMR_I[0] * 1e3)
check("A3", f"breaker window WITHOUT the scaling spread, recomputed from `B12_starlink.yaml` values = {BRK_Q[0]:.2f} / {BRK_Q[1]:.2f} / {BRK_Q[2]:.2f} A; `starlink_direct.md` 3.2 row 36.5 k says 6.11 / 8.20 / 10.39",
      near(BRK_Q[0], 6.11, 0.01) and near(BRK_Q[1], 8.20, 0.01) and near(BRK_Q[2], 10.39, 0.01))
check("A3", f"breaker window WITH the scaling spread = {BRK_S[0]:.2f} / {BRK_S[1]:.2f} / {BRK_S[2]:.2f} A; the maximum agrees with the review's own figure 11.30 A (CRITIC 2026-12-02 H1) and is the no-spread maximum less the offset term times 90 / 82, plus the offset term",
      near(BRK_S[2], 11.30, 0.01) and near(BRK_S[2], (BRK_Q[2] - OFFSET / (RSENSE * (1 - RSENSE_TOL))) * GE_SET[1] / GE_SET[0] + OFFSET / (RSENSE * (1 - RSENSE_TOL)), 1e-9))
check("A3", f"the deciding window {BRK[0]:.2f} / {BRK[1]:.2f} / {BRK[2]:.2f} A is the wider of the two at both ends", BRK[0] == min(BRK_Q[0], BRK_S[0]) and BRK[2] == max(BRK_Q[2], BRK_S[2]) and BRK[0] < BRK[1] < BRK[2])
check("A3", f"fast trip recomputed = {FAST[0]:.2f} / {FAST[1]:.2f} / {FAST[2]:.2f} A; `starlink_direct.md` 3.2 row 499R says 11.13 / 12.62 / 14.60",
      near(FAST[0], 11.13, 0.01) and near(FAST[1], 12.62, 0.01) and near(FAST[2], 14.60, 0.01))
check("A4", f"breaker time recomputed = {BRK_T_MS[0]:.2f} / {BRK_T_MS[1]:.2f} / {BRK_T_MS[2]:.2f} ms; B12 C1205 says 0.69 / 0.99 / 1.61",
      near(BRK_T_MS[0], 0.69, 0.01) and near(BRK_T_MS[1], 0.99, 0.01) and near(BRK_T_MS[2], 1.61, 0.01))
check("A8", f"fast-trip minimum {FAST[0]:.2f} A is above the breaker maximum WITHOUT the scaling spread, {BRK_Q[2]:.2f} A (the basis `starlink_direct.md` 3.2 chose R1203 on). With the spread the order is a coordination row, C-U1201-ORDER, not a stop",
      FAST[0] > BRK_Q[2])

SP_TYP = 18.0 / R1301_K                                  # I(OL) = 18 / R(ILIM), tps1663 p.20 eq. 6
SP = (SP_TYP * (1 - SP_ACC) / 1.01, SP_TYP, SP_TYP * (1 + SP_ACC) / 0.99)
check("A11", f"spare limit recomputed = {SP[0]:.2f} / {SP[1]:.2f} / {SP[2]:.2f} A; `spares.md` section 1 says 3.06 / 3.36 / 3.66",
      near(SP[0], 3.06, 0.01) and near(SP[1], 3.36, 0.01) and near(SP[2], 3.66, 0.01))

AM = (25230 / (R1401_K * 1.01) ** 1.016, 23950 / R1401_K ** 0.977, 22980 / (R1401_K * 0.99) ** 0.94)   # mA
check("A12", f"AudioMoth limit recomputed = {AM[0]:.1f} / {AM[1]:.1f} / {AM[2]:.1f} mA; B14 header says 448.3 / 501.6 / 562.4",
      near(AM[0], 448.3, 0.3) and near(AM[1], 501.6, 0.3) and near(AM[2], 562.4, 0.3))

R_PAR = R114_K * R115_K / (R114_K + R115_K)
ICHG_DEF = (KICHG[0] / (R114_K * 1.01), KICHG[1] / R114_K, KICHG[2] / (R114_K * 0.99))
ICHG_HI = (KICHG[0] / (R_PAR * 1.01), KICHG[1] / R_PAR, KICHG[2] / (R_PAR * 0.99))
check("A13", f"charge ceiling recomputed: default {ICHG_DEF[0]:.2f} / {ICHG_DEF[1]:.2f} / {ICHG_DEF[2]:.2f} A, with CHG_ICHG_HI {ICHG_HI[2]:.2f} A max; B01 says 3.03 A default, 8.44 A worst case",
      near(ICHG_DEF[1], 3.03, 0.01) and near(ICHG_HI[2], 8.44, 0.01))

P_PI_IN = PI_VOUT * PI_I / PI_EFF                       # W at the bus at 5 A (starlink_direct.py P_PI_IN; pi_rail.md section 11)
P_AM_IN = PI_VOUT * AM[2] / 1e3 / PI_EFF                # W at the bus for the AudioMoth switch at its IOS maximum
P_PI_IDLE = PI_IDLE_W / PI_EFF                          # W at the bus; light-load efficiency NOT ON FILE, 0.96 kept (indication)
P_PI_EDGE = tuple(PI_VOUT * PI_ONSET[1] / e for e in PI_EFF_EDGE)   # W at the bus, output still in regulation at the limit's onset
check("A14", f"Pi input at 5 A = {P_PI_IN:.1f} W (`starlink_direct.md` 7.4 says 26.9 W); limit onset {PI_VALLEY[2] + PI_RIPPLE / 2:.2f} A (`pi_rail.md` section 10 says 9.8 A)",
      near(P_PI_IN, 26.9, 0.05) and near(PI_VALLEY[2] + PI_RIPPLE / 2, PI_ONSET[1], 0.05))

check("A1", f"fuse re-rating line gives {rerate_lpm(-40) * 100:.1f} % at -40 C, {rerate_lpm(60) * 100:.1f} % at 60 C, {rerate_lpm(123) * 100:.1f} % at 123 C (LPM p.2 curve: 110, 95, about 85.5)",
      near(rerate_lpm(-40), 1.10, 1e-9) and near(rerate_lpm(60), 0.95, 1e-9) and near(rerate_lpm(123), 0.855, 0.001))
check("A2", f"same line gives {rerate_lpm(70) * 100:.1f} % at 70 C and {rerate_lpm(85) * 100:.1f} % at 85 C (`fuses_lowprofile.md` section 2: about 93.5 and about 91; `battery_side.md` 1.1: 93.5, 91.2)",
      near(rerate_lpm(70), 0.935, 0.001) and near(rerate_lpm(85), 0.912, 0.002))
check("A2", f"PV fuse line gives {rerate_451(70) * 100:.1f} % at 70 C and {rerate_451(125) * 100:.1f} % at 125 C (`fuses_lowprofile.md` section 4: about 96 and about 91)",
      near(rerate_451(70), 0.96, 0.002) and near(rerate_451(125), 0.91, 0.002))


def curve_time(rating, pct):
    """Opening time on the drawn line [curve], log-log between traced points. None = left of the line (longer than the chart's 1000 s)."""
    pts = sorted(LPM_CURVE[rating], key=lambda p: p[1])
    if pct < pts[0][1]:
        return None
    if pct >= pts[-1][1]:
        return pts[-1][0]
    for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
        if p0 <= pct <= p1:
            f = (math.log(pct) - math.log(p0)) / (math.log(p1) - math.log(p0))
            return math.exp(math.log(t0) + f * (math.log(t1) - math.log(t0)))
    return None


for rating in (10, 15):
    ok = all(lo <= curve_time(rating, pct) <= hi for pct, lo, hi in LPM_ROWS[1:])
    ts = ", ".join(f"{pct} %: {curve_time(rating, pct):.3g} s" for pct, _, _ in LPM_ROWS[1:])
    check("A10", f"traced {rating} A line lies inside the sheet's own min / max rows at 135, 200, 350 and 600 % ({ts})", ok)
    pts = sorted(LPM_CURVE[rating], key=lambda p: p[1])
    check("A10", f"traced {rating} A line is monotonic (more current, less time)", all(a[0] > b[0] for a, b in zip(pts, pts[1:])))


def tfmt(t):
    if t is None:
        return "over 1000 s (left of the drawn line)"
    if t >= 100:
        return f"about {t:.0f} s"
    if t >= 10:
        return f"about {t:.0f} s"
    return f"about {t:.1f} s"


def fuse_eval(i, rating, t):
    """% of the re-rated rating, the sheet's guaranteed band, and the drawn-line time."""
    pct = i / (rating * rerate_lpm(t)) * 100
    ct = curve_time(int(rating), pct)
    if pct <= RULE * 100:
        band, word = "holds; inside the 80 % rule", "ok"
    elif pct <= 100:
        band, word = "holds; over the 80 % rule", "rule"
    elif pct <= 110:
        band, word = "over the re-rated rating; must still hold 360,000 s (100 h), no longer is promised", "hold"
    elif pct < 135:
        band, word = "MAY OPEN: no hold time and no opening time is promised between the 110 % and 135 % rows", "may"
    elif pct < 200:
        band, word = "OPENS in 0.75 to 120 s", "opens"
    elif pct < 350:
        band, word = "OPENS in 0.15 to 5 s", "opens"
    elif pct < 600:
        band, word = "OPENS in 0.08 to 0.25 s", "opens"
    else:
        band, word = "OPENS in 0.03 to 0.1 s", "opens"
    return pct, band, word, ct


def pfmt(pct):
    """One decimal when the figure is within 1 of a boundary of the sheet or of the rule, so a rounded number never contradicts its verdict."""
    return f"{pct:.1f} %" if any(abs(pct - b) < 1.0 for b in (80, 100, 110, 135, 200, 350)) else f"{pct:.0f} %"


def opens_word(i, rating):
    """Does the fuse open before the breaker acts, over the 64 C to 88 C range: the sheet's bands, in words."""
    w = {fuse_eval(i, rating, t)[2] for t in (T_TYP, T_WORST)}
    if w == {"opens"}:
        return "yes"
    if "opens" in w:
        return "may at 64 C, yes at 88 C"
    if "may" in w:
        return "may"
    return "no, but over the re-rated rating: only 100 h is promised" if "hold" in w else "no"


def fuse_cell(i, rating, t):
    pct, band, word, ct = fuse_eval(i, rating, t)
    short = {"ok": "holds", "rule": "holds, over 80 % rule", "hold": "holds 100 h", "may": "**MAY OPEN**", "opens": "**OPENS**"}[word]
    if word in ("may", "opens"):
        rng = " " + band.split("OPENS in ")[1] + ";" if word == "opens" else ""
        return f"{pfmt(pct)}: {short};{rng} drawn line {tfmt(ct)}"
    return f"{pfmt(pct)}: {short}"


# ---- bus currents
def i_dish(v, p=P_DISH_MAX):
    return p / v


def i_w(p, v):
    return p / v


def others_n1(v):
    """Pi at 5 A + AudioMoth at its limit + always-on input: everything on the fuse except the dish, in normal full use."""
    return i_w(P_PI_IN, v) + i_w(P_AM_IN, v) + I_AON


CASES = []


def case(cid, text, v, parts, credible):
    tot = sum(x for _, x in parts)
    CASES.append({"id": cid, "text": text, "v": v, "parts": parts, "total": tot, "credible": credible})
    check("A9", f"case {cid}: total {tot:.2f} A equals the sum of its {len(parts)} parts", near(tot, sum(p[1] for p in parts), 1e-9))
    return tot


V12 = V_DISH_MIN
V_LAD = LADDER_OPEN[0]
I_DISH_LAD = P_DISH_MAX / (V_LAD - LADDER_DROP)
case("N0", "typical day of `thermal.md` (iii): dish 30 W, Pi 5 W", V_NOM,
     [("dish 30 W", i_dish(V_NOM, P_DISH_TYPDAY)), ("Pi 5 W", i_w(P_PI_IDLE, V_NOM)), ("always-on", I_AON)], "normal")
case("N1", "design maximum: dish 60 W at its 12.0 V minimum, Pi at 5 A, AudioMoth at its limit", V12,
     [("dish 60 W", i_dish(V12)), ("Pi 5 A", i_w(P_PI_IN, V12)), ("AudioMoth", i_w(P_AM_IN, V12)), ("always-on", I_AON)], "normal (R-009: more than one 7 A pack can give)")
case("N1f", "same loads, bank full", V_FULL,
     [("dish 60 W", i_dish(V_FULL)), ("Pi 5 A", i_w(P_PI_IN, V_FULL)), ("AudioMoth", i_w(P_AM_IN, V_FULL)), ("always-on", I_AON)], "normal")
case("N2", "N1 plus both spare outputs at 3.0 A (ASSUMED load)", V12,
     [("N1", CASES[1]["total"]), ("two spares", 2 * SP_LOAD_ASSUMED)], "normal if the spares are kept and used (D-025 proposes to cut them)")
case("N3", "blank MCU, force-on jumpers JP601 + JP1203 + JP1001 fitted, bank at the ladder's lowest opening voltage: dish 60 W, Pi at 5 A", V_LAD,
     [("dish 60 W", I_DISH_LAD), ("Pi 5 A", i_w(P_PI_IN, V_LAD)), ("always-on", I_AON)], "normal for the fallback state (ports, spares and AudioMoth are off with a blank MCU)")
F1 = case("F1", "dish branch held just under the breaker MAXIMUM (resistive fault at the plug, high-window part); Pi at 5 A, AudioMoth, always-on", V12,
          [("dish branch", BRK[2]), ("Pi 5 A", i_w(P_PI_IN, V12)), ("AudioMoth", i_w(P_AM_IN, V12)), ("always-on", I_AON)], "credible: one fault, loads as designed")
case("F1t", "same on a TYPICAL part", V12,
     [("dish branch", BRK[1]), ("Pi 5 A", i_w(P_PI_IN, V12)), ("AudioMoth", i_w(P_AM_IN, V12)), ("always-on", I_AON)], "credible")
case("F1m", "same on a MINIMUM part", V12,
     [("dish branch", BRK[0]), ("Pi 5 A", i_w(P_PI_IN, V12)), ("AudioMoth", i_w(P_AM_IN, V12)), ("always-on", I_AON)], "credible")
case("F2", "dish branch just under the breaker maximum, Pi idle at 5 W (the interlock of section 6.3 in force)", V12,
     [("dish branch", BRK[2]), ("Pi 5 W", i_w(P_PI_IDLE, V12)), ("AudioMoth", i_w(P_AM_IN, V12)), ("always-on", I_AON)], "credible")
case("F2b", "dish branch just under the breaker maximum, Pi off", V12,
     [("dish branch", BRK[2]), ("always-on", I_AON)], "credible")
case("F3", "Pi rail held at the onset of its limit (9.8 A out, efficiency 0.90 ASSUMED), dish 60 W", V12,
     [("Pi rail at the limit", i_w(P_PI_EDGE[1], V12)), ("dish 60 W", i_dish(V12)), ("always-on", I_AON)], "credible: one fault (overload on the Pi harness or a hung peripheral)")
case("F4", "one spare output held just under its limit maximum, N1 loads", V12,
     [("spare", SP[2]), ("N1", CASES[1]["total"])], "credible only if the spares are kept")
case("F5", "blank MCU and force-on jumpers, dish branch just under the breaker maximum, Pi at 5 A, bank at 12.0 V", V12,
     [("dish branch", BRK[2]), ("Pi 5 A", i_w(P_PI_IN, V12)), ("always-on", I_AON)], "credible: one fault in the fallback state")
case("F5l", "same with the bank at the ladder's lowest opening voltage", V_LAD,
     [("dish branch", BRK[2]), ("Pi 5 A", i_w(P_PI_IN, V_LAD)), ("always-on", I_AON)], "credible, bound")
case("F6", "dish branch at the breaker maximum AND the Pi rail at its limit", V12,
     [("dish branch", BRK[2]), ("Pi rail at the limit", i_w(P_PI_EDGE[1], V12)), ("always-on", I_AON)], "NOT credible as a design case: two independent faults")
case("F7", "every load-side limiter at its maximum at once (dish, Pi rail, both spares)", V12,
     [("dish branch", BRK[2]), ("Pi rail at the limit", i_w(P_PI_EDGE[1], V12)), ("two spares", 2 * SP[2]), ("always-on", I_AON)], "NOT credible: four faults; a bound for the VLOAD copper only")
case("F8", "as netlisted only: pack A pushing current into a wing pack through a closed port, held just under the port's trip maximum; no other load", V12,
     [("port, bus to pack", PORT_TRIP_CHG[2]), ("always-on", I_AON)], "needs a port closed onto a low wing pack (firmware against PWR-028) or a wing cell failing while docked; the ideal-diode class of D-026 removes the path")
CASE = {c["id"]: c for c in CASES}


# ---- how much of the bank current passes F301
def share_a(n_wings, r_pack, worst=True):
    ra = (A_PATH[0] if worst else A_PATH[1]) + r_pack
    rw = (W_PATH[1] if worst else W_PATH[0]) + r_pack
    return (1 / ra) / (1 / ra + n_wings / rw)


SHARES = [
    ("pack A alone on the bus (no wing docked, or ports open: every port is open with a blank MCU)", 1.0, "as netlisted"),
    ("A + one wing, worst split, 0 ohm packs (bound)", share_a(1, 0.0), "as netlisted"),
    ("A + two wings, worst split, 0 ohm packs (bound)", share_a(2, 0.0), "as netlisted"),
    ("A + two wings, worst split, 50 mohm packs (ASSUMED)", share_a(2, R_PACK), "as netlisted"),
    ("A + two wings, best split for A, 0 ohm packs", share_a(2, 0.0, worst=False), "as netlisted"),
    ("two A packs, one fuse each, worst split, 0 ohm packs (`two_pack_a.md` 2.1)", TWO_A_SHARE["full spread, 0 ohm packs"], "second input, NOT netlisted"),
    ("two A packs, one fuse each, equal split", TWO_A_SHARE["equal"], "second input, NOT netlisted"),
]
check("A16", "every share of the bank current through F301 is between 0 and 1, and 'A alone' is the largest", all(0 < s <= 1 for _, s, _ in SHARES) and max(s for _, s, _ in SHARES) == 1.0)
for c in CASES:
    p = [fuse_eval(c["total"], FUSE_A, t)[0] for t in (T_BENCH, T_TYP, T_WORST)]
    check("A9", f"case {c['id']}: per cent of the re-rated fuse rises with air temperature ({p[0]:.0f} / {p[1]:.0f} / {p[2]:.0f} %)", p[0] < p[1] < p[2])


# ---- contacts
def derate(t, tlim):
    """Share of the maker's 30 C-rise figure that keeps air + rise at or under the terminal's limit, rise taken as proportional to I^2
    [calc; the model is ASSUMED: no maker curve of current against ambient is on file]."""
    return min(1.0, math.sqrt(max(0.0, tlim - t) / RISE_C))


def contact_temp(i, full, t):
    return t + RISE_C * (i / full) ** 2


def ct_phrase(i, full, tlim=105.0):
    """Contact temperature at current i in the typical-day and worst-column air, with the verdict against the terminal's limit."""
    a, b = contact_temp(i, full, T_TYP), contact_temp(i, full, T_WORST)
    va = "inside" if a <= tlim else f"**{a - tlim:.0f} C over**"
    vb = "inside" if b <= tlim else f"**{b - tlim:.0f} C over**"
    return f"{a:.0f} C in {T_TYP:.0f} C air ({va} the {tlim:.0f} C limit), {b:.0f} C in {T_WORST:.0f} C air ({vb})"


check("A17", "a 105 C terminal needs no temperature derating at the ground truth's 45 C (so 0.8 x the maker figure is the INT-003 limit there)",
      derate(45.0, HCS_TLIM) == 1.0 and derate(45.0, UF3_TLIM) == 1.0)

# ---- copper rows: read state/calcs/trace_widths.md and check the copied formula against it
TW = {}
for line in src("state/calcs/trace_widths.md").splitlines():
    m = re.match(r"\| (.+?) \| ([0-9.]+) A \| .*? \| ([0-9.]+ mm) \| ([0-9.]+ mm) \| ([0-9.]+ mm) \|", line)
    if m:
        TW[m.group(1)] = (float(m.group(2)), m.group(3))
for amps in (5.0, 7.3, 10.0, 10.4, 12.0, 15.0):
    rows = [w for (a, w) in TW.values() if a == amps]
    check("A7", f"copied IPC-2221B formula gives {wfmt(width_mm(amps))} at {amps:g} A; `trace_widths.md` says {rows[0] if rows else 'NO ROW'}", bool(rows) and rows[0] == wfmt(width_mm(amps)))


def tw_row(prefix):
    for k, v in TW.items():
        if k.startswith(prefix):
            return v
    raise SystemExit(f"trace_widths.md has no row starting '{prefix}'")


ROW_BATA_P = tw_row("Battery A lead, pack + to the fuse")
ROW_BATA_F = tw_row("Battery A after the fuse")
ROW_BUS = tw_row("VBAT bus, hub to ports")
ROW_VLOAD = tw_row("Load bus after the load disconnect")
ROW_SL_C = tw_row("Starlink path, continuous")
ROW_SL_B = tw_row("Starlink path, breaker maximum")
ROW_PI_IN = tw_row("Load bus to Pi buck")
ROW_PI_5V = tw_row("Pi 5.1 V rail")
ROW_SP = tw_row("Spare output, each")
ROW_PORT = tw_row("B port, each: P1")
ROW_PORT_HI = tw_row("B port, each (earlier upper bound)")
ROW_PV = tw_row("PV input")
ROW_CHG = tw_row("Charger output: CHG_OUT")
ROW_AM = tw_row("AudioMoth USB supply")
ROW_SMALL = tw_row("Small supplies: CHG_REGN")
NET_ROW = {"BATA_P": ROW_BATA_P, "BATA_F": ROW_BATA_F, "HUB_RB_SRC": ROW_BATA_F, "BAT_BANK": ROW_BUS, "VBAT_SYS": ROW_BUS, "VLOAD": ROW_VLOAD, "HUB_LD_SRC": ROW_VLOAD,
           "SL_OUT": ROW_SL_B, "+5V_PI": ROW_PI_5V, "P1_PORT": ROW_PORT, "P2_PORT": ROW_PORT, "SP1_OUT": ROW_SP, "SP2_OUT": ROW_SP, "AM_VBUS": ROW_AM,
           "PV_CONN_P": ROW_PV, "CHG_BAT": ROW_CHG, "CHG_OUT": ROW_CHG, "AON_VIN": ROW_SMALL}
check("A6", f"every net `i` field this calc reads ({len(NET_I)} nets) has a copper row", set(NET_I) == set(NET_ROW))
for _n in sorted(NET_I):
    check("A6", f"net {_n} `i` = {NET_I[_n]:g} A in the block file equals the `trace_widths.md` row it was sized on ({NET_ROW[_n][0]:g} A, {NET_ROW[_n][1]})", NET_I[_n] == NET_ROW[_n][0])
check("A6", f"B12 SL_OUT i = {NET_I['SL_OUT']} A covers the breaker maximum WITHOUT the scaling spread, {BRK_Q[2]:.2f} A, to the first decimal (with the spread: row C-SLOUT-COPPER)", NET_I["SL_OUT"] >= round(BRK_Q[2], 1))
check("A6", f"B03 BATA_F i = {NET_I['BATA_F']} A is the fuse rating {FUSE_A:g} A", NET_I["BATA_F"] == FUSE_A)


# ---- coordination rows
# group = the kind of rule (review M1 asked for the split)
G_PRT = "PRT-020 proper"                 # limiter maximum (+ other loads) against the fuse's rating and the contact's full figure
G_110 = "fuse 110 % point"               # the same sum against the fuse's 110 % (100 h) row: the closing condition of the earlier review's H1
G_RULE = "80 % rule"                     # normal load against 80 % of the figure (ground truth 16.1, 1.3; INT-003)
G_ONE = "single open contact"            # one of two parallel contacts open
G_FALL = "fallback state (blank MCU)"    # force-on jumpers, no firmware
G_BRK = "breaker window"                 # the breaker against its own fast trip
G_CU = "copper (trace-width limit)"      # limit is a net `i` field / trace_widths.md row: a project choice, NOT a maker figure (review M2)
G_WIRE = "wire"                          # lead ampacity
G_TAP = "unprotected bus tap"            # branch off a battery bus with no limiter of its own (review M6)
GROUPS = [G_PRT, G_110, G_RULE, G_ONE, G_FALL, G_BRK, G_CU, G_WIRE, G_TAP]
B_MAKER = "maker figure on file"
B_FUSE = "fuse sheet on file (opening table p.1, re-rating curve p.2 [curve])"
B_CU = "trace-width limit: the net's `i` field = its `trace_widths.md` row (project choice, IPC-2221B, 20 C rise, outer 1 oz); not a maker figure"
B_MODEL = "maker figure x ASSUMED hot-air derating model (I^2 rise to the terminal's limit; the maker gives no curve)"
# reasons a row that is inside its limit is still UNVERIFIED (hard rule 1: no rating without a datasheet file and page)
UV_PACK = "the pack's 7 A is a vendor-page record (`two_pack_a.md` section 0); no pack datasheet on file"
UV_DOCK = "dock pin figures are a DECISIONS D-018 record; no datasheet in this repo"
UV_PV = "string short-circuit current 'about 6 A' is a D-004 record (`pv_input.md` section 0); no panel datasheet, no irradiance or temperature allowance on file"
UV_EFF = "Pi buck efficiency at 9.8 A out is ASSUMED (0.85 to 0.90); no figure on file"
UV_SPARE_LOAD = "spare load 3.0 A is ASSUMED (the SPEC gives none)"
UV_SPARE_ACC = "spare limit accuracy +/-8 % between the datasheet's 2 A and 4.5 A rows is ASSUMED (`spares.md` section 1)"
UV_DISH = "dish 60 W maximum is a record of the maker's specification sheet kept in the enclosure repo (PARTS.md section 11); no file in `refs/datasheets/`, and SPEC 1.1 marks it '*verify*'"
UV_MODEL = "hot-air figure rests on the ASSUMED I^2 derating model"
UV_GAUGE = "`B03_hub.yaml` gives two records for this lead (see section 0); on the other gauge the contact figure is lower"
UV_F451 = "F201 re-rating read from a figure [curve]; the row is the string record against it"


def uv_join(*reasons):
    r = [x for x in reasons if x]
    return "; ".join(r) if r else None


def finding(fid, item, lhs, rhs, text, source, basis, group, amb, unverified=None, split=None, note=None):
    """One coordination row: is (lhs) <= limit (rhs).
    rhs None or <= 0: there is no limit to compare with            -> NO RATING ON FILE
    lhs > rhs:                                                      -> FAIL
    split = other documented values of the same input; if their verdicts differ from lhs's -> UNVERIFIED (the verdict hangs on an input not on file)
    lhs <= rhs but `unverified` names an input or limit with no datasheet -> UNVERIFIED
    else                                                            -> PASS
    Returns True when lhs is inside the limit (for the 'inside / OVER' cells)."""
    assert group in GROUPS and amb in AMBIENT, (fid, group, amb)
    if rhs is None or rhs <= 0:
        status, inside = "NO RATING ON FILE", False
    else:
        inside = lhs <= rhs
        verdicts = {inside} | {x <= rhs for x in (split or [])}
        if len(verdicts) > 1:
            status = "UNVERIFIED"
            unverified = uv_join(unverified, "verdict differs across the documented range of an input (" + ", ".join(f"{x:.2f} A" for x in [lhs] + list(split)) + ")")
        elif not inside:
            status = "FAIL"
        elif unverified:
            status = "UNVERIFIED"
        else:
            status = "PASS"
    FINDINGS.append({"id": fid, "item": item, "lhs_A": round(lhs, 2), "rhs_A": None if rhs is None else round(rhs, 2), "status": status, "pass": status == "PASS",
                     "rule": text, "source": source, "basis": basis, "group": group, "ambient": amb, "why_unverified": unverified if status == "UNVERIFIED" else None, "note": note})
    return inside


def lim_fmt(x):
    return "none" if x is None else f"{x:.2f}"


RESULT = {"PASS": "PASS", "FAIL": "**FAIL**", "UNVERIFIED": "UNVERIFIED", "NO RATING ON FILE": "NO RATING ON FILE"}


# =====================================================================================================
# 4. OUTPUT
# =====================================================================================================
P("# Protection coordination: fuses, breakers, current limits, contacts, wire and copper on every power path (PRT-020)")
P("")
P("Generated by `state/calcs/protection_coordination.py`. Do not edit by hand. New file, 2 Dec 2026 (branch `overnight/2026-12-01`). **Calculation and proposal only: no intent file, netlist, SPEC, "
  "requirement or decision is changed, and PRT-020 is not marked passing.** [calc] = arithmetic in the script. [curve] = read from a rendered datasheet figure. ASSUMED = not on file, carried with a range. "
  "NOT ON FILE = searched for in the repo, not found. Nothing is measured. The script reads the block files and stops if a value it is built on has moved (section 9).")
P("")
P(f"**Netlist this file describes:** every input file was read from {SRC_NOTE}: " + ", ".join(f"`{x}`" for x in INPUT_FILES if not x.startswith("state/intent/")) + f", and {sum(1 for x in INPUT_FILES if x.startswith('state/intent/'))} files under `state/intent/`."
  + ((f" **That is the netlist the review looked at, not today's.** At the time of this run the working tree (HEAD `{HEAD_REV}` plus uncommitted edits) differed from it in " + ", ".join(f"`{x}`" for x in DIRTY) + ". **Those changes are NOT described here.** "
      "They apply pack isolation V4 to the battery input (D-026, D-028: net BATA_P is gone, the packs reach the bus through ideal diodes) and move the spare outputs out, so this file has to be re-derived for that netlist, not just re-run: "
      "run on the working tree, the script stops at the first net it no longer finds.") if (ARGS.rev and DIRTY) else ""))
P("")
P("**Revised 2 Dec 2026 after `state/CRITIC/2026-12-02_b08_values_and_coordination.md`** (H1, H2, M1, M2, M3, M6, M7, L7): the breaker window now carries the LM74910-Q1 scaling spread as a second, labelled reading and the worse one decides; "
  "every row states its ambient basis and ends as PASS, FAIL, UNVERIFIED or NO RATING ON FILE; copper rows are labelled as trace-width limits; port trip levels, lead gauge, shunt values and net `i` fields are read from the files that own them; "
  "unprotected bus taps and the leads' missing ampacity are rows. No limit, fuse value or requirement was changed.")
P("")
P("Why this file exists: `state/CRITIC/2026-12-02_b12_direct_and_pv_surge.md` C1 and `state/CRITIC/2026-12-02_fallbacks_b12r2_checks.md` H1 found that the Starlink breaker's maximum plus the Pi can exceed "
  "the hot 10 A main fuse, and requirement PRT-020 (`state/requirements.json`) asks for the table. Open decision it feeds: `state/DECISIONS.md` D-012 item 2 (10 A or 15 A).")
P("")
f_typ, f_wst = rerate_lpm(T_TYP), rerate_lpm(T_WORST)
e_typ, e_wst = fuse_eval(F1, FUSE_A, T_TYP), fuse_eval(F1, FUSE_A, T_WORST)
P("## The short answer")
P("")
_f1q = BRK_Q[2] + others_n1(V12)
P(f"- **The breaker maximum is one of two numbers, and the datasheet does not say which.** Threshold, offset and resistor tolerances alone give {BRK_Q[0]:.2f} / {BRK_Q[1]:.2f} / **{BRK_Q[2]:.2f} A** (the figure every earlier file used). "
  f"If the sense amplifier's scaling spread (82 / 90 / 97, SNOSDE6C p.7, a row named for the IMON output) is also in the ILIM path, it is {BRK_S[0]:.2f} / {BRK_S[1]:.2f} / **{BRK_S[2]:.2f} A**. "
  "The breaker is set by eq. 3 (p.19) and drawn as a second output of the same sense stage (Figure 8-8, p.23); no tolerance for it is given anywhere. "
  f"Both are carried; **the worse one ({BRK[0]:.2f} / {BRK[1]:.2f} / {BRK[2]:.2f} A) decides every row and every case below** (review 2026-12-02 H1).")
P(f"- **The review's finding is confirmed and is wider than stated.** With one pack carrying the bus, a dish-side fault held just under the breaker maximum with the Pi at 5 A puts "
  f"**{F1:.2f} A** through F301 ({_f1q:.2f} A without the scaling spread): **{e_typ[0]:.0f} %** ({fuse_eval(_f1q, FUSE_A, T_TYP)[0]:.0f} %) of the 10 A fuse at {T_TYP:.0f} C air and **{e_wst[0]:.0f} %** ({fuse_eval(_f1q, FUSE_A, T_WORST)[0]:.0f} %) at {T_WORST:.0f} C; "
  f"at the ground truth's 45 C it is still {fuse_eval(F1, FUSE_A, T_GT)[0]:.0f} % ({fuse_eval(_f1q, FUSE_A, T_GT)[0]:.0f} %). From {T_TYP:.0f} C up both figures are at or above the sheet's 135 % row: the fuse opens in 0.75 to 120 s "
  f"(drawn line: {tfmt(e_typ[3])}), while the breaker never acts. The station is then dead until a person changes a fuse.")
P(f"- **J1201 is no longer shown as covered.** The breaker maximum against the header's {HCS_WTB[('18 AWG', 2)]:g} A: {BRK_Q[2]:.2f} A without the spread (inside by {HCS_WTB[('18 AWG', 2)] - BRK_Q[2]:.2f} A, 1 %), {BRK_S[2]:.2f} A with it (over by {BRK_S[2] - HCS_WTB[('18 AWG', 2)]:.2f} A). "
  f"With the spread the breaker maximum is also above the fast-trip minimum ({FAST[0]:.2f} A) and above the SL_OUT copper's {NET_I['SL_OUT']:g} A.")
P("- **Which box temperature.** The earlier issue judged everything at 88 C, the worst column of `thermal.md`. That air is only reached if nothing sheds load. Rows now state their basis: 45 C (ground truth), 70 C (`thermal.md` design-to, covers its 64 C typical day) and 88 C (hot box, blank MCU). "
  "The dish fault fails at all of them. Section 4 has the counts and groups the failing rows into distinct problems.")
e2 = fuse_eval(CASE["F2b"]["total"], FUSE_A, T_TYP)
e2w = fuse_eval(CASE["F2b"]["total"], FUSE_A, T_WORST)
P(f"- **The dish branch alone, with the Pi off, is already at {e2[0]:.0f} % of the hot fuse ({T_TYP:.0f} C) and {e2w[0]:.0f} % at {T_WORST:.0f} C** on a high-window part: at the edge of, and in the worst column inside, "
  "the band where the sheet promises neither holding nor opening. An interlock on the Pi does not by itself close the finding.")
e3 = fuse_eval(CASE["N3"]["total"], FUSE_A, T_TYP)
P(f"- **The fallback state has no fault margin at all.** Blank MCU, three force-on jumpers, bank low: the normal load is {CASE['N3']['total']:.2f} A = {e3[0]:.0f} % of the hot fuse ({fuse_eval(CASE['N3']['total'], FUSE_A, T_WORST)[0]:.0f} % in the worst column) and "
  f"{CASE['N3']['total'] / PACK_LIMIT * 100:.0f} % of the one pack that is then on the bus (the ports stay open with a blank MCU).")
P(f"- **The fuse does not protect its own header by rating, at either value.** J301 is {HCS_WTB[('18 AWG', 4)]:g} A (18 AWG, 4 circuits). A 10 A fuse may pass up to {1.35 * 10 * rerate_lpm(T_BENCH):.1f} A at room temperature without "
  f"being obliged to open; a 15 A fuse up to {1.35 * 15 * rerate_lpm(T_BENCH):.1f} A. J301 has ONE contact per pole (SPEC 1.3 asks for two where one is not enough): open finding, section 4.5.")
P(f"- **Three more limiters sit above what they feed:** the Pi buck's limit ({PI_ONSET[1]:g} A out) against the two +5 V circuits of J1001 ({PI_ONSET[1] / 2:.1f} A each on {UF3_24CKT_20AWG:g} A contacts); a pack port's trip "
  f"({PORT_TRIP_CHG[2]:.2f} A) against a single dock pin if its twin is open ({DOCK_PIN_A:g} A); and the Starlink breaker against J1201 (above; even at {BRK_Q[2]:.2f} A the contact passes its {HCS_TLIM:.0f} C limit once the air is above about "
  f"{HCS_TLIM - RISE_C * (BRK_Q[2] / HCS_WTB[('18 AWG', 2)]) ** 2:.0f} C).")
P(f"- **A fourth thing hangs on the bus with no limiter at all:** the always-on supply's battery leg, D701 (a {PMEG_IFAV:g} A diode) and {I_AON:g} A copper, straight off VBAT_SYS behind the 10 A fuse (section 3, bus taps).")
P("- **No single change on file coordinates everything.** Section 6 gives the options with numbers; section 7 says which one I would take and what the owner has to rule on.")
P("")

# ----------------------------------------------------------------------------------------------------- inputs
P("## 0. Inputs and where they come from")
P("")
table(["Input", "Value", "Source"], [
    ["Box air, typical day", f"{T_TYP:.0f} C nominal, **{T_WORST:.0f} C worst column** (45 C outside); {T_TYP35:.0f} C at 35 C outside", "`thermal.md` section 3.3, row (iii)"],
    ["Box air, design-to", f"{T_DESIGN:.0f} C air, {T_BOARD:.0f} C board (a proposal there)", "`thermal.md` section 3.3, last bullets"],
    ["Box air, full board load with the Pi at 5 W", f"78 C nominal, {T_FULL_WORST:.0f} C worst column", "`thermal.md` section 3.3, row '(i) with the Pi at 5 W'. The rows with the Pi at 25 W (121 to 224 C) are called not real there and are not used"],
    ["F301 fuse", "Littelfuse 0891010, 10 A, 58 V DC, 1000 A; 7.59 mohm cold; I2t 102 A2s typ. 15 A part 0891015: 4.70 mohm, 198 A2s. Series: 2, 5, 7.5, 10, 15, 20, 25, 30 A", "`B03_hub.yaml` F301; `littelfuse_lpmini_0891.pdf` p.1 (Ratings table)"],
    ["F301 opening times", "110 %: 360,000 s minimum, no maximum; 135 %: 0.75 to 120 s; 200 %: 0.15 to 5 s; 350 %: 0.08 to 0.25 s; 600 %: 0.03 to 0.1 s", "same sheet p.1, 'Time-Current Characteristics' table"],
    ["F301 re-rating", "straight line, 110 % at -40 C, 95 % at 60 C, about 85.5 % at 123 C; recommended -40 to +125 C", "same sheet p.2 'Temperature Rerating Curve' [curve]; p.1"],
    ["F301 drawn time-current line", "10 A: 117 % at 900 s, 121 % at 30 s, 128 % at 10 s, 137 % at 5 s, 175 % at 1 s. 15 A: 116 % at 900 s, 125 % at 120 s, 131 % at 30 s, 136 % at 10 s, 173 % at 1 s", "same sheet p.1 'Time-Current Characteristic Curves' [curve], traced at 500 dpi; line width 1.8 % of current; taken as typical at room temperature (ASSUMED: the sheet does not say)"],
    ["F301 holder", f"Keystone 3557-2, UL {HOLDER_A:g} A, -50 to +145 C; no temperature-rise figure", "`fuses_lowprofile.md` section 2 (Keystone catalog p.42)"],
    ["F201 fuse", f"Littelfuse 0451010.MRL, 10 A, 125 V; {F451_ROWS}; re-rating 100 % at 25 C to about 91 % at 125 C, 'in addition to the standard derating of 25% for continuous operation'", "`B02_pv_input.yaml` F201; `littelfuse_451_453.pdf` p.1, p.3 [curve]"],
    ["Starlink switch", f"R1201 {RSENSE * 1e3:g} mohm, R1202 {RSET:g} R, R1204 {RILIM / 1e3:g} k, R1203 {RISCP:g} R, C1205 {CTMR * 1e9:g} nF. Breaker WITHOUT the scaling spread {BRK_Q[0]:.2f} / {BRK_Q[1]:.2f} / {BRK_Q[2]:.2f} A; WITH it {BRK_S[0]:.2f} / {BRK_S[1]:.2f} / {BRK_S[2]:.2f} A; "
     f"deciding window (the worse end of each) **{BRK[0]:.2f} / {BRK[1]:.2f} / {BRK[2]:.2f} A** for {BRK_T_MS[0]:.2f} / {BRK_T_MS[1]:.2f} / {BRK_T_MS[2]:.2f} ms, retry {RETRY_S} s; fast trip {FAST[0]:.2f} / {FAST[1]:.2f} / {FAST[2]:.2f} A in {T_HARD_SHORT_US[0]:g} us typ / {T_HARD_SHORT_US[1]:g} us max. A breaker, not a limiter",
     "`B12_starlink.yaml`; `lm74910-q1.md` sections 5, 8 (datasheet p.7, p.8, p.10, p.19 eq. 3, p.20 eq. 4, p.22 eq. 6); `starlink_direct.md` 3.2"],
    ["Starlink switch: is the scaling spread in the breaker path?", f"**Not settled by the datasheet.** p.7 gives V(GE_SET) 'VSNS to VIMON scaling' {GE_SET[0]:g} / {GE_SET[1]:g} / {GE_SET[2]:g} (RSET 50 ohm, RIMON 5 kohm): named and tested for IMON. "
     "The breaker compares the ILIM pin with V(SNS_TH) 1.08 / 1.22 / 1.32 V (p.7); eq. 3 (p.19) fixes the ILIM pin current at VSNS / (10 x RSET) [calc from the 12 and the 1.2 V], a different ratio from IMON's 0.9 x VSNS / RSET (eq. 7, p.23); "
     "Figure 8-8 (p.23) draws both from one sense stage. No tolerance is given for the ILIM ratio, and none for the trip in amps. Both windows are therefore computed; the worse decides",
     "`refs/datasheets/lm74910-q1.pdf` (text copy `refs/datasheets/txt/lm74910-q1.txt`) p.7, p.19, p.23; `lm74910-q1.md` section 5 and its NOT FOUND list"],
    ["Pi buck", f"TPS56837, MODE 10 k: valley limit {PI_VALLEY[0]:g} / {PI_VALLEY[1]:g} / {PI_VALLEY[2]:g} A; acts at {PI_ONSET[0]:g} to {PI_ONSET[1]:g} A of load; peak limit 12.75 / 15 / 17.25 A. {PI_HICCUP}", "`B10_pi.yaml` R1001; `tps56837.md` (datasheet p.5, p.6, p.13, p.15); `pi_rail.md` sections 4, 10"],
    ["Pi rail power at the bus", f"{P_PI_IN:.1f} W at 5 A ({PI_VOUT} V, 96 %); at the limit's onset {P_PI_EDGE[1]:.1f} W with 0.90 ASSUMED ({P_PI_EDGE[2]:.1f} to {P_PI_EDGE[0]:.1f} W for 0.96 to 0.85)", "`pi_rail.md` section 11 (Figure 7-2, p.21); efficiency at 9.8 A NOT ON FILE"],
    ["Spare outputs", f"TPS16630, R(ILIM) {R1301_K:g} k: limit {SP[0]:.2f} / {SP[1]:.2f} / {SP[2]:.2f} A held {SP_HOLD_MS[0]:g} / {SP_HOLD_MS[1]:g} / {SP_HOLD_MS[2]:g} ms, then latched off; fast trip at twice the limit", "`B13_spares.yaml`; `spares.md` sections 1, 5 (tps1663 p.8, p.10, p.20 eq. 6)"],
    ["AudioMoth switch", f"TPS2553, R1401 {R1401_K:g} k: {AM[0]:.0f} / {AM[1]:.0f} / {AM[2]:.0f} mA, constant current; fed from +5V_PI", "`B14_audiomoth.yaml` header (tps2553 p.16, p.17, p.20)"],
    ["Always-on battery leg", f"D701 PMEG10010ELR from VBAT_SYS to the OR node: IF(AV) {PMEG_IFAV:g} A, IFSM {PMEG_IFSM:g} A ({PMEG_IFSM_MS:g} ms half sine); net AON_VIN `i` = {I_AON:g} A", "`B07_always_on.yaml`; `pmeg10010elr.md` section 3 (Table 5, p.2)"],
    ["Pack ports", f"hardware trip, latched: bus to pack {PORT_TRIP_CHG[0]} / {PORT_TRIP_CHG[1]} / {PORT_TRIP_CHG[2]} A, pack to bus {PORT_TRIP_DIS[0]} / {PORT_TRIP_DIS[1]} / {PORT_TRIP_DIS[2]} A; gate off {PORT_OFF_US[0]:g} to {PORT_OFF_US[1]:g} us after the fault starts (loop ASSUMED there)", f"`port_switch.md` sections 3, 5 (READ from that file; its {PORT_MD_RSH:g} mohm shunt is checked against `B04_ports.yaml` R401 / R431)"],
    ["Reverse-battery stage U301 and load disconnect U601", "LM74502: **no current limit, no current sense, no short-circuit protection**", "`lm74502.md` concern 1 (datasheet p.19)"],
    ["Charger", f"charge ceiling {ICHG_DEF[0]:.2f} / {ICHG_DEF[1]:.2f} / {ICHG_DEF[2]:.2f} A by default, {ICHG_HI[1]:.2f} typ / {ICHG_HI[2]:.2f} A max with CHG_ICHG_HI; input limit {CHG_IN_LIMIT[0]} / {CHG_IN_LIMIT[1]} / {CHG_IN_LIMIT[2]} A", "`B01_charger.yaml` R114, R115; `bq25756.md` 5.2 (p.8, p.24); `charger_bq25756.md` sections 2, 3"],
    ["Packs", f"LF-H1P6S4R2WRH-V1: {PACK_LIMIT:g} A protection + 7 A polyswitch, {PACK_GAUGE} leads (gauge READ from `B03_hub.yaml` J301) 152 mm, cut-off 'set at >= 8 V'. Thresholds, delays, reset behaviour, short-circuit current: NOT ON FILE", "`two_pack_a.md` section 0 (DECISIONS D-018, D-021, D-022 item 5; CAD_SYNC exchange 13); no pack datasheet"],
    ["Dish", f"12 to 48 V, {P_DISH_MAX:g} W maximum, 25 to 40 W average; design current {P_DISH_MAX / V_DISH_MIN:.2f} A. Start-up current, behaviour under 12 V, plug and cable rating: NOT ON FILE", "`starlink_direct.md` sections 0, 2, 9"],
    ["Path resistances", f"pack A to BAT_BANK {A_PATH[0]} to {A_PATH[1]} mohm; wing pack to BAT_BANK {W_PATH[0]} to {W_PATH[1]} mohm; pack internal resistance {R_PACK:g} mohm ASSUMED", "`two_pack_a.md` section 0; `thermal.md` line 39"],
    ["Connector figures", "per contact, 30 C rise over room ambient, all circuits powered; 'PCB trace design may greatly affect temperature rise'; 'appropriate de-rating is required' for higher ambient, with no curve given", "Molex PS-45750-001 rev D2 p.9; PS-43045-001 p.8; JST GH p.1 (through `connectors.md`)"],
    ["Derating rule", "connectors, fuses, inductors and FETs at or under 80 % of rated current at 45 C inside the box; terminals at or under 80 % of the maker's derated figure for the wire gauge", "ground truth 16.1, 1.3; INT-003"],
    ["Copper limits", f"each net's `i` field, read from the block files ({len(NET_I)} nets), = the `trace_widths.md` row the copper is sized on (IPC-2221B, 20 C rise, outer 1 oz). A project choice, not a maker figure", "`state/intent/*.yaml` nets; `trace_widths.md` (formula copied here and checked against its rows; check A6 per net)"],
    ["Ground truth ambient", "45 C inside the box", "`design/DOME_A_PCB_MEGA_PROMPT.md` 16.1 (line 632), 1.3; INT-003"],
])
P("Inputs that disagree with each other, found while reading (reported, not fixed here):")
P("")
P(f"- **J301 record (review L7, OPEN):** `B03_hub.yaml` net BATA_P says '{BATA_P_NOTE[:60]}' and carries `i` = {NET_I['BATA_P']:g} A; the J301 line of the same file says '{PACK_GAUGE}' leads and names the pack PR-CU-R567 (D-018); `two_pack_a.md` section 0 has the present LF-H pack at 7 A on 18 AWG. "
  f"This file uses 7 A and the J301 line's {PACK_GAUGE}. On 20 AWG the J301 figure would be {HCS_WTB[('20 AWG', 4)]:g} A, not {HCS_WTB[('18 AWG', 4)]:g} A. Not resolved here: it needs one record in the block file (the other session's file).")
P(f"- `pi_rail.md` section 10 puts the most the buck can take from the bus at 36 W (3.4 V x 9.8 A / 0.9). At the onset of the limit the output is still in regulation at {PI_VOUT} V, so the figure is "
  f"{PI_VOUT} x {PI_ONSET[1]} / 0.9 = **{P_PI_EDGE[1]:.1f} W** [calc]. This file uses the higher figure.")
P(f"- `B12_starlink.yaml` R1204 note compares the breaker with the fuse's 135 % point as 13.5 A. That is the cold figure; hot it is {1.35 * FUSE_A * f_typ:.1f} A ({T_TYP:.0f} C) to {1.35 * FUSE_A * f_wst:.1f} A ({T_WORST:.0f} C).")
P("- `battery_side.md` 1.1 and 1.2 are for the PR-CU-R567 pack and the removed boost (66 W, 17.6 A fast trip). Its fuse rows are superseded by section 2 here for the Starlink path; its bus-side fault table still stands.")
P(f"- `_shared.yaml` VLOAD i = {NET_I['VLOAD']} A is below case F1 ({F1 - I_AON:.1f} A on VLOAD), as the net's own note and review M3 say.")
P("")

# ----------------------------------------------------------------------------------------------------- 1. tree
P("## 1. Power paths as netlisted today")
P("")
P("One battery input (J301 / F301). The wing packs come in through the two ports. The loads hang on VLOAD behind the load disconnect. Width = outer 1 oz row of `trace_widths.md`.")
P("")
P("```")
P(f"PACK A  LF-H, {PACK_LIMIT:g} A protection + 7 A polyswitch (thresholds NOT ON FILE)")
P(f" |  leads {PACK_LEAD[0]}, {PACK_LEAD[1] * 1e3:.0f} mm each")
P(f" J301  Mini-Fit 39-30-1040, circuits 3 (+) and 1 (-): {HCS_WTB[('18 AWG', 4)]:g} A per contact (HCS, 18 AWG, 4 circuits)")
P(f" |  BATA_P                          copper row {ROW_BATA_P[0]:g} A, {ROW_BATA_P[1]}")
P(f" F301  0891010 10 A in Keystone 3557-2 ({HOLDER_A:g} A)        <-- the only fuse on the battery side of the board")
P(f" |  BATA_F, HUB_RB_SRC              copper row {ROW_BATA_F[0]:g} A, {ROW_BATA_F[1]}")
P(" U301 + Q301 / Q302  reverse-battery stage: NO current limit")
P(f" |  BAT_BANK ======================= copper row {ROW_BUS[0]:g} A, {ROW_BUS[1]}")
P(f" |    |-- PORT 1: R401, Q401/Q402, trip +/-{PORT_TRIP_CHG[1]} A ({PORT_TRIP_DIS[0]} to {PORT_TRIP_CHG[2]}), latched, microseconds; copper row {ROW_PORT[0]:g} A, {ROW_PORT[1]}")
P(f" |    |      J401 Mini-Fit 39-30-1020: {HCS_WTB[('16 AWG', 2)]:g} A (HCS, 16 AWG) -- harness 16 AWG 0.3 m -- dock, 2 pins per pole, {DOCK_PIN_A:g} A per pin")
P(f" |    |      -- WING PACK 1 ({PACK_LIMIT:g} A + polyswitch; an inline fuse inside the wing is the enclosure side's plan, rating not decided on file)")
P(" |    |-- PORT 2: the same (R431, Q431/Q432, J431) -- WING PACK 2")
P(" |  R501 1 mohm (INA228)")
P(f" VBAT_SYS ========================== copper row {ROW_BUS[0]:g} A, {ROW_BUS[1]}")
P(f" |    |-- CHARGER OUTPUT (a source): ceiling {ICHG_DEF[1]:.2f} A default, {ICHG_HI[2]:.2f} A max; copper row {ROW_CHG[0]:g} A, {ROW_CHG[1]}")
P(f" |    |      fed by PV: J201 Mini-Fit 39-30-1060 ({HCS_WTB[('16 AWG', 6)]:g} A, HCS 16 AWG) -- F201 0451010 10 A -- PV_POS; string about {PV_ISC:g} A; copper row {ROW_PV[0]:g} A, {ROW_PV[1]}")
P(f" |    |-- ALWAYS-ON SUPPLY input, {I_AON} A (also fed from PV)")
P(" U601 + Q601 / Q602  load disconnect: NO current limit")
P(f" |  VLOAD ========================== copper row {ROW_VLOAD[0]:g} A, {ROW_VLOAD[1]}     <-- no fuse and no limit of its own")
P(f" |    |-- STARLINK: U1201 breaker {BRK[0]:.2f} / {BRK[1]:.2f} / {BRK[2]:.2f} A for {BRK_T_MS[0]:.2f} to {BRK_T_MS[2]:.2f} ms, fast trip {FAST[0]:.1f} to {FAST[2]:.1f} A; copper rows {ROW_SL_C[0]:g} A {ROW_SL_C[1]} / {ROW_SL_B[0]:g} A {ROW_SL_B[1]}")
P(f" |    |      JP1201 link -- J1201 Mini-Fit 39-30-1020: {HCS_WTB[('18 AWG', 2)]:g} A (HCS, 18 AWG) -- lead {DISH_LEAD[0]} -- barrel plug (rating NOT ON FILE) -- dish, {P_DISH_MAX / V_DISH_MIN:.2f} A design")
P(f" |    |-- PI BUCK U1001: valley limit {PI_VALLEY[0]:g} / {PI_VALLEY[1]:g} / {PI_VALLEY[2]:g} A, acts at {PI_ONSET[0]:g} to {PI_ONSET[1]:g} A out, hiccup on a short; input copper row {ROW_PI_IN[0]:g} A, {ROW_PI_IN[1]}")
P(f" |    |      JP1002 link -- ideal diode -- +5V_PI (row {ROW_PI_5V[0]:g} A, {ROW_PI_5V[1]}) -- J1001 Micro-Fit 14 circuits: 2 x +5 V, 3 x GND, {UF3_24CKT_20AWG:g} A per contact (20 AWG) -- Pi")
P(f" |    |      |-- AUDIOMOTH U1401: {AM[0]:.0f} / {AM[1]:.0f} / {AM[2]:.0f} mA -- J1401 JST GH, {GH_A:g} A (AWG 26); copper row {ROW_AM[0]:g} A, {ROW_AM[1]}")
P(f" |    |-- SPARE 1 U1301: limit {SP[0]:.2f} / {SP[1]:.2f} / {SP[2]:.2f} A for up to {SP_HOLD_MS[2]:g} ms, then latched off -- J1301 Micro-Fit 2 circuits, {UF3_2CKT_20AWG:g} A (20 AWG); copper row {ROW_SP[0]:g} A, {ROW_SP[1]}")
P(" |    |-- SPARE 2 U1302: the same -- J1302")
P("```")
P("")
rows = [
    ["Pack A", "pack protection + polyswitch (off the board)", f"{PACK_LIMIT:g} A / NOT ON FILE / NOT ON FILE", "NOT ON FILE", "its own 18 AWG leads; J301", "see J301", "-"],
    ["F301", "blade fuse 10 A", f"holds {1.10 * FUSE_A * f_wst:.1f} A hot ({T_WORST:.0f} C) to {1.10 * FUSE_A * rerate_lpm(T_BENCH):.1f} A cold for 100 h; must open from {1.35 * FUSE_A * f_wst:.1f} A hot to {1.35 * FUSE_A * rerate_lpm(T_BENCH):.1f} A cold",
     "0.75 to 120 s at 135 %; 0.15 to 5 s at 200 %", f"J301 contacts, pack leads, BATA_P, BATA_F", f"J301 {HCS_WTB[('18 AWG', 4)]:g} A full, {RULE * HCS_WTB[('18 AWG', 4)]:.1f} A rule", f"{ROW_BATA_P[0]:g} A {ROW_BATA_P[1]}; {ROW_BATA_F[0]:g} A {ROW_BATA_F[1]}"],
    ["Port 1 / 2", "comparator + latch on a 2 mohm shunt", f"{PORT_TRIP_DIS[0]} / {PORT_TRIP_CHG[1]} / {PORT_TRIP_CHG[2]} A", f"{PORT_OFF_US[0]:g} to {PORT_OFF_US[1]:g} us, latched",
     "J401 / J431, harness 16 AWG, dock pins, wing pack leads", f"J401 {HCS_WTB[('16 AWG', 2)]:g} A full, {RULE * HCS_WTB[('16 AWG', 2)]:.1f} A rule; dock pin {DOCK_PIN_A:g} A, {DOCK_PIN_DERATED:g} A derated", f"{ROW_PORT[0]:g} A {ROW_PORT[1]} (trip level needs the {ROW_PORT_HI[0]:g} A row, {ROW_PORT_HI[1]})"],
    ["F201", "SMD fuse 10 A (PV)", "holds 10 A x re-rating for 4 h; continuous allowance 75 % of that", "5 s maximum at 200 %", "J201, PV copper; the string is the source", f"J201 {HCS_WTB[('16 AWG', 6)]:g} A full, {RULE * HCS_WTB[('16 AWG', 6)]:.1f} A rule", f"{ROW_PV[0]:g} A {ROW_PV[1]}"],
    ["Charger U101", "regulated source", f"{ICHG_DEF[0]:.2f} / {ICHG_DEF[1]:.2f} / {ICHG_DEF[2]:.2f} A default; {ICHG_HI[2]:.2f} A max ceiling", "continuous", "CHG_OUT, VBAT_SYS, the pack leads in charge", "-", f"{ROW_CHG[0]:g} A {ROW_CHG[1]}"],
    ["U301, U601", "none", "no limit", "-", "nothing", "-", f"{ROW_BUS[0]:g} A {ROW_BUS[1]}; {ROW_VLOAD[0]:g} A {ROW_VLOAD[1]}"],
    ["U1201 Starlink", "timed breaker + fast trip, auto retry", f"{BRK[0]:.2f} / {BRK[1]:.2f} / {BRK[2]:.2f} A; fast {FAST[0]:.2f} / {FAST[1]:.2f} / {FAST[2]:.2f} A", f"{BRK_T_MS[0]:.2f} / {BRK_T_MS[1]:.2f} / {BRK_T_MS[2]:.2f} ms; fast {T_HARD_SHORT_US[0]:g} us typ, {T_HARD_SHORT_US[1]:g} us max; retry {RETRY_S} s",
     "J1201, 18 AWG lead, barrel plug, dish", f"J1201 {HCS_WTB[('18 AWG', 2)]:g} A full, {RULE * HCS_WTB[('18 AWG', 2)]:.1f} A rule", f"{ROW_SL_C[0]:g} A {ROW_SL_C[1]}; {ROW_SL_B[0]:g} A {ROW_SL_B[1]}"],
    ["U1001 Pi buck", "cycle-by-cycle valley limit, hiccup under 65 %", f"{PI_ONSET[0]:g} A (min part) to {PI_ONSET[1]:g} A (max part) of load", "256 us to hiccup, 49 ms off, retries for ever",
     "J1001 +5 V and GND circuits, harness, Pi", f"J1001 {UF3_24CKT_20AWG:g} A per contact, {RULE * UF3_24CKT_20AWG:.1f} A rule", f"{ROW_PI_5V[0]:g} A {ROW_PI_5V[1]}"],
    ["U1401 AudioMoth", "constant-current switch", f"{AM[0]:.0f} / {AM[1]:.0f} / {AM[2]:.0f} mA", "2 us typ; thermal shutdown in limit", "J1401, AWG 26 lead", f"{GH_A:g} A full, {RULE * GH_A:.1f} A rule", f"{ROW_AM[0]:g} A {ROW_AM[1]}"],
    ["U1301 / U1302 spares", "current limit, then latch-off", f"{SP[0]:.2f} / {SP[1]:.2f} / {SP[2]:.2f} A", f"{SP_HOLD_MS[0]:g} / {SP_HOLD_MS[1]:g} / {SP_HOLD_MS[2]:g} ms in limit; fast trip 2.2 to 4.5 us", "J1301 / J1302, 20 AWG lead", f"{UF3_2CKT_20AWG:g} A full, {RULE * UF3_2CKT_20AWG:.1f} A rule", f"{ROW_SP[0]:g} A {ROW_SP[1]}"],
]
table(["Protector", "Kind", "Level min / typ / max", "Time", "What it protects", "Contact figure: full, 80 % rule at 45 C", "Copper row"], rows)
P("Where the undecided changes would alter this tree:")
P("")
P(f"- **Second battery A input** (`two_pack_a.md` option (i); D-021 item 4, D-022 item 5): a second J3xx header, a second 10 A fuse and a second stage. Each fuse then sees its pack's share of the bank current "
  f"({TWO_A_SHARE['equal'] * 100:.0f} % equal, up to {TWO_A_SHARE['full spread, 0 ohm packs'] * 100:.0f} % on the worst split) instead of all of it. With one A pack absent, cut out or tripped it is this file again.")
P("- **Pack isolation, class A1** (D-026 item 2; `pack_isolation_a2.md` section 1): every pack reaches the load bus through its own ideal diode and is charged through another. Current can then no longer flow from the bus "
  "back into a pack lead except from the charger, so case F8 and the bus-side fault rows of `battery_side.md` 1.1 go away. The discharge direction is the same picture with the same fuses (F301, F321 = 0891010 in that proposal): "
  "sections 2 to 4 stand, except that the split of 2.3 gets the diode FETs' resistance added to every path (not re-run here).")
P("- **The boost, if it returns** (D-026 item 1): the Starlink branch current and its breaker have to be derived again; this file is then void for B12.")
P("- **Spares cut** (D-025 cut 1): the two spare rows and cases N2 and F4 disappear.")
P("")

# ----------------------------------------------------------------------------------------------------- 2. fuses
P("## 2. F301 against what its downstream limiters let through")
P("")
P("### 2.1 The fuse, re-rated for the box air")
P("")
P("Method [calc]: every row of the sheet's opening table is applied to the re-rated current (rating x curve), as `battery_side.md` 1.1 did. The sheet does not say this in words; it is the usual reading of a re-rating curve.")
P("")
rows = []
for t in TEMPS:
    f = rerate_lpm(t)
    note = {T_BENCH: "bench", T_GT: "**ground truth 16.1: 45 C inside the box**", T_TYP35: "typical day, 35 C outside", T_TYP: "**typical day, nominal**", T_DESIGN: "design-to air", T_BOARD: "design-to board", T_WORST: "**typical day, worst column**",
            T_FULL_WORST: "full board load, Pi 5 W, worst column"}[t]
    rows.append([f"{t:.0f} C ({note})", f"{f * 100:.1f} %"] + [f"{r * f * k:.2f}" for r in (10, 15) for k in (RULE, 1.0, 1.10, 1.35)])
table(["Air at the fuse", "Re-rating", "10 A: 80 % rule (A)", "10 A: 100 % (A)", "10 A: 110 %, holds 100 h (A)", "10 A: 135 %, opens in 0.75 to 120 s (A)",
       "15 A: 80 % rule (A)", "15 A: 100 % (A)", "15 A: 110 % (A)", "15 A: 135 % (A)"], rows)
P(f"- The fuse sits on the board, in its own heat ({LPM_RCOLD[10]} mohm cold: {7.0 ** 2 * LPM_RCOLD[10] / 1e3:.2f} W at 7 A, more hot). The air at the fuse is at least the box air; how much warmer is NOT ON FILE (no layout). "
  f"The {T_BOARD:.0f} C row is the board figure `fuses_lowprofile.md` designs to.")
P("- Between the 110 % and 135 % rows the sheet promises nothing in either direction. Below 110 % it promises 100 hours, not for ever. 'Hot holding current' in this file means the 110 % column; the continuous design limit is the 80 % column (ground truth 16.1).")
P(f"- The drawn 10 A line runs out to the left at about 115 to 117 % (it is vertical there at 1000 s, the end of the chart): a typical 10 A fuse carries about {1.16 * FUSE_A * f_typ:.1f} A at {T_TYP:.0f} C for more than a quarter of an hour, and not much more.")
P("")
P("### 2.2 What the limiters let through, case by case, with pack A alone on the bus")
P("")
P("Why 'A alone': it is the worst case for F301, it is every case in which the wings are away, empty or tripped, and it is always the case with a blank MCU, because a port closes only on a firmware arm pulse (`port_switch.md` section 4). "
  "Loads are constant power; the dish below 12 V is ASSUMED to stay at 60 W (`starlink_direct.md` section 2). A branch 'held just under' its breaker is a resistive or partial fault that the breaker carries for ever; nothing else in hardware ends it.")
P("")
rows = []
for c in CASES:
    parts = " + ".join(f"{x:.2f}" for _, x in c["parts"])
    rows.append([c["id"], c["text"], f"{c['v']:.2f}", parts, f"**{c['total']:.2f}**", f"{c['total'] / PACK_LIMIT * 100:.0f} %",
                 fuse_cell(c["total"], FUSE_A, T_BENCH), fuse_cell(c["total"], FUSE_A, T_TYP), fuse_cell(c["total"], FUSE_A, T_WORST), c["credible"]])
table(["Case", "What", "Bank (V)", "Parts (A)", "Total through F301 (A)", f"Of one pack's {PACK_LIMIT:g} A", f"10 A fuse at {T_BENCH:.0f} C", f"at {T_TYP:.0f} C", f"at {T_WORST:.0f} C", "Credible?"], rows)
P("Reading it:")
P("")
n1 = CASE["N1"]["total"]
P(f"- **Normal use (N1), one pack: {n1:.2f} A is {fuse_eval(n1, FUSE_A, T_TYP)[0]:.0f} % of the hot fuse at {T_TYP:.0f} C and {fuse_eval(n1, FUSE_A, T_WORST)[0]:.0f} % at {T_WORST:.0f} C: at and over the 80 % rule**, and "
  f"{n1 / PACK_LIMIT * 100:.0f} % of the pack's {PACK_LIMIT:g} A. This is RISK R-009 seen from the fuse. With the bank full (N1f) it is {CASE['N1f']['total']:.2f} A.")
P(f"- **F1 is the review's case and it is worse hot than cold:** {F1:.2f} A. A typical part (F1t, {CASE['F1t']['total']:.2f} A) is in the band where nothing is promised; only a minimum part (F1m, {CASE['F1m']['total']:.2f} A) is inside the re-rated rating.")
P(f"- **F2 and F2b: holding the Pi down does not rescue a high-window part.** {CASE['F2']['total']:.2f} A with an idle Pi, {CASE['F2b']['total']:.2f} A with the Pi off.")
P(f"- **F3: the Pi branch is the second limiter above the fuse's rule**, {CASE['F3']['total']:.2f} A with the dish at 60 W. With the efficiency range of section 0 it is "
  f"{i_w(P_PI_EDGE[2], V12) + i_dish(V12) + I_AON:.2f} to {i_w(P_PI_EDGE[0], V12) + i_dish(V12) + I_AON:.2f} A.")
P(f"- **N3 / F5 / F5l, the fallback state:** the normal load at the bottom of the ladder is already {CASE['N3']['total']:.2f} A (the dish alone, {I_DISH_LAD:.2f} A, is above the breaker minimum {BRK[0]:.2f} A, so a low-window part cycles first). "
  f"With a fault on top, a maximum part is at {fuse_eval(CASE['F5']['total'], FUSE_A, T_TYP)[0]:.1f} to {fuse_eval(CASE['F5l']['total'], FUSE_A, T_WORST)[0]:.0f} % of the hot fuse; a typical part "
  f"({BRK[1] + i_w(P_PI_IN, V12) + I_AON:.2f} A at 12.0 V, {BRK[1] + i_w(P_PI_IN, V_LAD) + I_AON:.2f} A at {V_LAD} V) is at {fuse_eval(BRK[1] + i_w(P_PI_IN, V12) + I_AON, FUSE_A, T_TYP)[0]:.0f} to "
  f"{fuse_eval(BRK[1] + i_w(P_PI_IN, V_LAD) + I_AON, FUSE_A, T_WORST)[0]:.0f} %, in the band where nothing is promised.")
P(f"- Whether the fuse really sees these currents from ONE pack depends on that pack: every row above {PACK_LIMIT:g} A is above its protection figure. Its trip threshold, delay and reset behaviour are NOT ON FILE, and so is the polyswitch's trip time. "
  "Three devices can end F1: the pack's protection (may or may not come back by itself), the polyswitch (resets when it cools), the fuse (needs a person). Nothing on file says which is first. The fuse must be assumed.")
P(f"- Millisecond let-through is not the problem: the fast-trip maximum for the longest breaker time is {FAST[2] ** 2 * BRK_T_MS[2] / 1e3:.2f} A2s, {FAST[2] ** 2 * BRK_T_MS[2] / 1e3 / LPM_I2T[10] * 100:.1f} % of the 10 A fuse's {LPM_I2T[10]:g} A2s (typical), as `starlink_direct.md` 3.3 found.")
P("")
P("### 2.3 The same fault with more than one pack on the bus")
P("")
P(f"Case F1 ({F1:.2f} A at the bank) and N1 ({n1:.2f} A), split by path resistance (`two_pack_a.md` section 0 and 2.1). The split decides what each fuse and each pack sees.")
P("")
rows = []
for name, s, basis in SHARES:
    i1, i0 = F1 * s, n1 * s
    rows.append([name, basis, f"{s * 100:.0f} %", f"{i0:.2f}", f"{i1:.2f}", f"{i1 / PACK_LIMIT * 100:.0f} %", fuse_cell(i1, FUSE_A, T_TYP), fuse_cell(i1, FUSE_A, T_WORST)])
table(["Bank", "Basis", "Share through one A fuse", "N1 through it (A)", "F1 through it (A)", f"F1 against that pack's {PACK_LIMIT:g} A", f"10 A fuse, F1, {T_TYP:.0f} C", f"F1, {T_WORST:.0f} C"], rows)
s2 = share_a(2, 0.0)
P(f"- With both wings docked the fuse holds on the bound ({F1 * s2:.2f} A, {fuse_eval(F1 * s2, FUSE_A, T_WORST)[0]:.0f} % at {T_WORST:.0f} C), but pack A is then asked for {F1 * s2 / PACK_LIMIT * 100:.0f} % of its figure. "
  "If a pack's protection drops it out, the others take its share, and the last one left is 'A alone' again. A held fault of this size is therefore not survivable on pack ratings unless the bank can give "
  f"{F1:.1f} A inside {PACK_LIMIT:g} A per pack: two packs sharing within {PACK_LIMIT / F1 * 100:.0f} % / {100 - PACK_LIMIT / F1 * 100:.0f} %, or three or more.")
P("- The wing packs are not behind F301: a fault current they feed passes the port (trip 9.4 to 10.7 A) and their own protection, not this fuse.")
P("")
P("### 2.4 Each limiter's maximum plus the other loads (the PRT-020 sentence, row by row)")
P("")
P(f"'Other loads' = case N1 without the branch in question, at {V12:g} V, pack A alone. PRT-020 asks for the sum to stay inside the fuse's hot rating. 'Hot' is stated per row (review 2026-12-02 M1), on three bases:")
P("")
for _k in ("45", "70", "88"):
    _t, _what, _src = AMBIENT[_k]
    P(f"- **{_what}**: {_src}. 10 A fuse there: 80 % rule {RULE * FUSE_A * rerate_lpm(_t):.2f} A, 100 % = {FUSE_A * rerate_lpm(_t):.2f} A, 110 % = {1.10 * FUSE_A * rerate_lpm(_t):.2f} A.")
P(f"- The re-rating falls with temperature (check A9), so a row that fails at 45 C fails at every basis, and the 70 C rows cover `thermal.md`'s own 64 C typical day (100 % = {FUSE_A * rerate_lpm(T_TYP):.2f} A there).")
P("")
oth = others_n1(V12)
F1_Q = BRK_Q[2] + oth       # the dish-fault sum on the breaker maximum WITHOUT the scaling spread (the figure of the earlier issue of this file)
F3_085 = i_w(P_PI_EDGE[0], V12) + i_dish(V12) + I_AON      # case F3 with the Pi buck at 0.85 (the low end of the ASSUMED range)
F3_090 = i_w(P_PI_EDGE[1], V12) + i_dish(V12) + I_AON
# (id, name, the limiter's maximum at the bus, other loads, total that decides, other documented totals, unverified reason, note)
lim_rows = [
    ("F1", "U1201 Starlink breaker", BRK[2], oth, BRK[2] + oth, None, None,
     f"deciding maximum {BRK[2]:.2f} A is WITH the p.7 scaling spread; without it {BRK_Q[2]:.2f} A, sum {F1_Q:.2f} A: the verdict is the same"),
    ("F3", "U1001 Pi buck limit (bus current at its onset; efficiency 0.85, the low end of the ASSUMED range)", i_w(P_PI_EDGE[0], V12), i_dish(V12) + I_AON, F3_085, [F3_090], uv_join(UV_EFF, UV_DISH),
     f"at 0.90 (case F3 as defined in 2.2): {F3_090:.2f} A; at 0.85: {F3_085:.2f} A"),
    ("F4", "U1301 or U1302 spare limit", SP[2], n1, SP[2] + n1, None, uv_join(UV_SPARE_ACC, UV_DISH), None),
    ("N1", "U1401 AudioMoth limit (inside the Pi rail: 5 A + 0.56 A is under the buck's 6.6 A minimum onset)", i_w(P_AM_IN, V12), i_dish(V12) + i_w(P_PI_IN, V12) + I_AON, n1, None, UV_DISH, None),
    ("F8", "Port 1 or 2 trip, bus to pack (as netlisted): case F8 of 2.2, no other load", PORT_TRIP_CHG[2], I_AON, PORT_TRIP_CHG[2] + I_AON, None, None, None),
    ("F8N1", "the same port fault with the N1 loads running. NOT a case of 2.2: a bound, more than one 7 A pack can give", PORT_TRIP_CHG[2], n1, PORT_TRIP_CHG[2] + n1, None, None,
     f"{(PORT_TRIP_CHG[2] + n1) / PACK_LIMIT * 100:.0f} % of the one pack on the bus; the earlier issue printed this sum under the id F8 (review M1)"),
]
for cid, name, lim, other, tot, alts, uv, note in lim_rows:
    check("A9", f"section 2.4 row {cid}: limiter {lim:.2f} A + other loads {other:.2f} A = {tot:.2f} A", near(lim + other, tot, 1e-9))
    if cid in CASE:
        ref_tot = F3_090 if cid == "F3" else tot
        check("A9", f"section 2.4 row {cid} carries the total of case {cid} in section 2.2 ({CASE[cid]['total']:.2f} A){' at the case efficiency 0.90' if cid == 'F3' else ''}: the id and the number belong together",
              near(ref_tot, CASE[cid]["total"], 1e-9))
rows = []
for cid, name, lim, other, tot, alts, uv, note in lim_rows:
    cells = []
    for key in ("45", "70", "88"):
        t = AMBIENT[key][0]
        if cid not in CASE:       # a bound that is not a case of 2.2 is shown in the table but is not a coordination row
            cells.append(("inside" if tot <= FUSE_A * rerate_lpm(t) else "**OVER**") + " / " + ("inside" if tot <= 1.10 * FUSE_A * rerate_lpm(t) else "**OVER**") + " (bound, not a row)")
            continue
        ok100 = finding(f"C-F301-{cid}-100-{key}", f"F301 10 A at {t:.0f} C, 100 %", tot, FUSE_A * rerate_lpm(t), f"{name}: maximum + other loads inside the fuse's re-rated rating", "PRT-020; section 2.4",
                        B_FUSE, G_PRT, key, unverified=uv, split=alts, note=note)
        ok110 = finding(f"C-F301-{cid}-110-{key}", f"F301 10 A at {t:.0f} C, 110 %", tot, 1.10 * FUSE_A * rerate_lpm(t), f"{name}: maximum + other loads inside the fuse's 110 % (100 h) point", "CRITIC 2026-12-02 (fallbacks) H1 closing condition; section 2.4",
                        B_FUSE, G_110, key, unverified=uv, split=alts, note=note)
        cells.append(("inside" if ok100 else "**OVER**") + " / " + ("inside" if ok110 else "**OVER**"))
    rows.append([cid, name, f"{lim:.2f}", f"{other:.2f}", f"**{tot:.2f}**" + (f" ({alts[0]:.2f} at 0.90)" if alts else "")] + cells + [fuse_cell(tot, FUSE_A, T_TYP), fuse_cell(tot, 15.0, T_DESIGN)])
table(["Row", "Limiter", "Its maximum at the bus (A)", "Other loads (A)", "Sum (A)", "10 A fuse at 45 C: 100 % / 110 %", "at 70 C: 100 % / 110 %", "at 88 C: 100 % / 110 %", f"10 A fuse at {T_TYP:.0f} C", f"15 A fuse at {T_DESIGN:.0f} C"], rows)
P(f"- **Dish fault plus loads against the 10 A fuse (row F1).** Breaker maximum without the scaling spread {BRK_Q[2]:.2f} A: sum {F1_Q:.2f} A = {fuse_eval(F1_Q, FUSE_A, T_GT)[0]:.0f} % of the fuse at 45 C, {fuse_eval(F1_Q, FUSE_A, T_TYP)[0]:.0f} % at 64 C, "
  f"{fuse_eval(F1_Q, FUSE_A, T_DESIGN)[0]:.0f} % at 70 C, {fuse_eval(F1_Q, FUSE_A, T_WORST)[0]:.0f} % at 88 C. With the spread {BRK_S[2]:.2f} A: sum **{BRK_S[2] + oth:.2f} A** = {fuse_eval(BRK_S[2] + oth, FUSE_A, T_GT)[0]:.0f} % / {fuse_eval(BRK_S[2] + oth, FUSE_A, T_TYP)[0]:.0f} % / "
  f"{fuse_eval(BRK_S[2] + oth, FUSE_A, T_DESIGN)[0]:.0f} % / {fuse_eval(BRK_S[2] + oth, FUSE_A, T_WORST)[0]:.0f} %. Either way it is over the 110 % point at every basis and at or near the 135 % row (opens in 0.75 to 120 s) from 64 C up.")
P("- Three limiters can each, alone, with the other loads normal, take the 10 A fuse past its 110 % point at every ambient basis: the Starlink breaker, a spare output and (as netlisted) a port. "
  f"The Pi buck's limit is over the rating at every basis; against the 110 % point its verdict hangs on the ASSUMED efficiency ({F3_090:.2f} A at 0.90, {F3_085:.2f} A at 0.85), so those rows are UNVERIFIED where the two disagree.")
P(f"- Row F8 is case F8 ({CASE['F8']['total']:.2f} A). The earlier issue of this file printed {PORT_TRIP_CHG[2] + n1:.2f} A under that id: that was the port trip plus the whole N1 load, which is not case F8 ('no other load') and is {(PORT_TRIP_CHG[2] + n1) / PACK_LIMIT * 100:.0f} % of the one pack "
  "that would have to deliver it. It is kept in the table as F8N1, a bound, and is not counted as a coordination row. The verdict against the fuse is the same for both.")
P(f"- The charge direction passes the same fuse: the default ceiling ({ICHG_DEF[2]:.2f} A max) is {ICHG_DEF[2] / (FUSE_A * f_wst) * 100:.0f} % of the fuse at {T_WORST:.0f} C; the high ceiling ({ICHG_HI[2]:.2f} A max) into pack A alone would be "
  f"{ICHG_HI[2] / (FUSE_A * rerate_lpm(T_GT)) * 100:.0f} % at 45 C and {ICHG_HI[2] / (FUSE_A * f_wst) * 100:.0f} % at {T_WORST:.0f} C (over the 80 % rule at every basis, and {ICHG_HI[2] / 3.45 * 100:.0f} % of the pack's 3.45 A maximum charge current: `two_pack_a.md` section 0). Firmware sets that ceiling; hardware does not stop it.")
for key in ("45", "70", "88"):
    t = AMBIENT[key][0]
    finding(f"C-F301-CHG-80-{key}", f"F301 10 A at {t:.0f} C, 80 % rule", ICHG_HI[2], RULE * FUSE_A * rerate_lpm(t), "charger's high ceiling into pack A alone inside the fuse's 80 % rule", "ground truth 16.1; section 2.4", B_FUSE, G_RULE, key)
    finding(f"C-F301-N1-80-{key}", f"F301 10 A at {t:.0f} C, 80 % rule", n1, RULE * FUSE_A * rerate_lpm(t), "normal design maximum N1 from pack A alone inside the fuse's 80 % rule", "ground truth 16.1; section 2.2", B_FUSE, G_RULE, key, unverified=UV_DISH)
n3 = CASE["N3"]["total"]
for key in ("64", "88"):
    t = AMBIENT[key][0]
    finding(f"C-F301-N3-100-{key}", f"F301 10 A at {t:.0f} C, 100 %", n3, FUSE_A * rerate_lpm(t), "fallback state, NO fault: dish 60 W + Pi 5 A at the ladder's lowest opening voltage inside the fuse's re-rated rating", "section 2.2 case N3; CRITIC 2026-12-02 H1",
            B_FUSE, G_FALL, key, note="no firmware, so no load shedding: the box air is whatever the day gives, 64 C nominal to 88 C worst column")
finding("C-U1201-ORDER", f"U1201 fast-trip minimum {FAST[0]:.2f} A", BRK[2], FAST[0], "Starlink breaker maximum below the fast-trip minimum, so that the timed breaker and not the fast trip acts first on an overload", "lm74910-q1.md section 8 (p.19 eq. 3, p.22 eq. 6); starlink_direct.md 3.2",
        "datasheet thresholds on file (SNOSDE6C p.7, p.8); the scaling spread's place in the ILIM path is NOT settled by the datasheet", G_BRK, "any",
        note=f"WITH the p.7 scaling spread {BRK_S[2]:.2f} A (decides); WITHOUT it {BRK_Q[2]:.2f} A, which is below {FAST[0]:.2f} A (check A8)")
P(f"- **Fallback state with no fault (case N3, {n3:.2f} A):** {fuse_eval(n3, FUSE_A, T_TYP)[0]:.0f} % of the fuse at 64 C, {fuse_eval(n3, FUSE_A, T_WORST)[0]:.0f} % at 88 C. With a blank MCU nothing sheds load, so both air figures are open to it.")
P("")
P("### 2.5 F201, the PV fuse")
P("")
f451t, f451w = rerate_451(T_TYP), rerate_451(T_WORST)
P(f"- 0451010.MRL, 10 A. Re-rated: {10 * f451t:.2f} A at {T_TYP:.0f} C, {10 * f451w:.2f} A at {T_WORST:.0f} C. Littelfuse asks for a further 25 % for continuous operation (p.3 note 1): **{10 * f451t * F451_CONT:.2f} A and {10 * f451w * F451_CONT:.2f} A**.")
P(f"- Downstream limiter: the charger's input current limit, {CHG_IN_LIMIT[0]} / {CHG_IN_LIMIT[1]} / {CHG_IN_LIMIT[2]} A. Its maximum is {CHG_IN_LIMIT[2] / (10 * f451w * F451_CONT) * 100:.0f} % of the fuse's hot continuous allowance: "
  f"a limiter above its fuse on paper. The string cannot deliver it: about {PV_ISC:g} A short-circuit (a record; no panel datasheet on file), which is {PV_ISC / (10 * f451w * F451_CONT) * 100:.0f} % of the maker's hot continuous allowance and "
  f"{PV_ISC / (10 * f451w) * 100:.0f} % of the re-rated rating (inside the project's 80 % rule). The fuse never opens on string current (200 % = 20 A).")
P("- What F201 is for is a battery fed fault on the PV side; `B02_pv_input.yaml` F201 notes that its 50 A interrupting rating at 125 V DC does not cover that. Not a coordination matter; left with that note.")
for key in ("45", "70", "88"):
    t = AMBIENT[key][0]
    cont = 10 * rerate_451(t) * F451_CONT
    finding(f"C-F201-ISC-CONT-{key}", f"F201 continuous allowance at {t:.0f} C", PV_ISC, cont, "string short-circuit current (record, about 6 A) inside the maker's continuous allowance", "F451 p.3 note 1",
            "fuse sheet on file (F451 p.1, p.3 [curve])", G_RULE, key, unverified=UV_PV)
    finding(f"C-F201-ILIM-CONT-{key}", f"F201 continuous allowance at {t:.0f} C", CHG_IN_LIMIT[2], cont, "charger input limit maximum inside the maker's continuous allowance (the string cannot deliver it)", "F451 p.3 note 1; charger_bq25756.md section 3",
            "fuse sheet on file (F451 p.1, p.3 [curve])", G_PRT, key)
P(f"- The 6 A is a record, not a datasheet figure, and carries no allowance for irradiance above the rating condition or for temperature (review 2026-12-02 H2): the string rows are UNVERIFIED, not PASS. "
  f"The margin is {10 * rerate_451(T_GT) * F451_CONT - PV_ISC:.2f} A at 45 C and {10 * f451w * F451_CONT - PV_ISC:.2f} A at {T_WORST:.0f} C; a string that can give more than {10 * f451w * F451_CONT / PV_ISC:.2f} x its recorded 6 A uses it up. No allowance factor is on file, so none is applied.")
P("")

# ----------------------------------------------------------------------------------------------------- 3. contacts
P("## 3. Contacts and wire: normal load against the rule, let-through against the full figure")
P("")
P("Full figure = the maker's table (30 C rise over room ambient). Rule at 45 C = 0.8 x full (the ground truth's wording; a 105 C terminal needs no temperature derating at 45 C). "
  f"The box is not at 45 C, so two more columns derate the figure for the typical-day air ({T_TYP:.0f} C) and the worst column ({T_WORST:.0f} C) [calc: air + 30 C x (I / full)^2 kept at or under the terminal's limit; the I^2 model is ASSUMED, "
  "the maker gives no curve]. Let-through = the most the upstream protector carries without acting.")
P("")
P(f"Ambient basis of the rows (review 2026-12-02 M1): a 105 C terminal with a 30 C rise needs no derating up to {HCS_TLIM - RISE_C:.0f} C air, so for Mini-Fit, Micro-Fit and GH the full-figure row holds at 45 C, at `thermal.md`'s 64 C typical day and at its 70 C design-to air alike, "
  f"and no separate 64 C or 70 C row is made. The ASSUMED model only bites above {HCS_TLIM - RISE_C:.0f} C: those are the 88 C hot-box rows, which apply only without the load shedding of `thermal.md` section 7. "
  f"The dock pin's limit is {DOCK_TLIM:.0f} C (a record), so its full figure holds only to {DOCK_TLIM - RISE_C:.0f} C air; it gets a 70 C row from the model, and at 88 C it has NO RATING ON FILE (the air is above the pin's limit; that is a thermal statement, not a coordination failure). "
  "'Normal' is every documented normal current, not only the nominal one (review H2): for J301 the pack's 7 A figure, case N1, the charge ceiling and the fallback case N3.")
P("")
CONTACTS = []


def contact(ref, what, full, tlim, normals, let, protector, wire, src_, single=False, record=False, uv_let=None, let_note=None):
    """normals = [(id tag, amps, what it is, reason it is unverified or None)]: every documented 'normal' current, not only the nominal one (review H2).
    Rows: each normal against the 80 % rule at 45 C; the let-through against the full figure (good up to the air at which air + rise reaches the
    terminal's limit); then, only where the ASSUMED derating model actually bites (factor < 1), the 70 C and the 88 C (hot box) rows."""
    air_ok = tlim - RISE_C
    grp_n, grp_l = (G_ONE, G_ONE) if single else (G_RULE, G_PRT)
    firm = "DECISIONS D-018 record, no datasheet" if record else B_MAKER
    uv_lim = UV_DOCK if record else None
    worst = max(normals, key=lambda x: x[1])
    d_t, d_w = derate(T_TYP, tlim), derate(T_WORST, tlim)
    CONTACTS.append(dict(ref=ref, what=what, full=full, tlim=tlim, normal=worst[1], normal_label=worst[2], normals=normals, let=let, protector=protector, wire=wire, src=src_,
                         d_typ=d_t, d_wst=d_w, air_ok=air_ok))
    for tag, amps, label, uv in normals:
        finding(f"C-{ref}-NORMAL{'-' + tag if tag else ''}-45", f"{ref} rule at 45 C", amps, RULE * full, f"{what}: {label} inside 80 % of the maker figure (INT-003)", src_, firm, grp_n, "45",
                unverified=uv_join(uv, uv_lim))
    finding(f"C-{ref}-LET-FULL", f"{ref} full figure", let, full,
            f"{what}: let-through of {protector} inside the full figure (PRT-020). No derating is needed while air + {RISE_C:.0f} C rise <= {tlim:.0f} C, that is up to {air_ok:.0f} C air", src_, firm, grp_l,
            "70" if air_ok >= T_DESIGN else "45", unverified=uv_join(uv_let, uv_lim), note=let_note)
    for key in ("70", "88"):
        t = AMBIENT[key][0]
        d = derate(t, tlim)
        if d >= 1.0:
            continue
        hot = B_MODEL + ("; the figure itself is a record, no datasheet" if record else "")
        finding(f"C-{ref}-NORMAL-{key}", f"{ref} rule at {t:.0f} C", worst[1], RULE * full * d, f"{what}: {worst[2]} inside 80 % of the figure derated to {t:.0f} C air", src_, hot, grp_n, key,
                unverified=uv_join(UV_MODEL, worst[3], uv_lim))
        finding(f"C-{ref}-LET-{key}", f"{ref} figure at {t:.0f} C", let, full * d, f"{what}: let-through of {protector} inside the figure derated to {t:.0f} C air", src_, hot, grp_l, key,
                unverified=uv_join(UV_MODEL, uv_let, uv_lim), note=let_note)


def hcs(gauge, circuits, who):
    if (gauge, circuits) not in HCS_WTB:
        stop(f"no Mini-Fit HCS figure on file for {gauge}, {circuits} circuits ({who}); HCS-PS p.9 has 16, 18 and 20 AWG only.")
    return HCS_WTB[(gauge, circuits)]


F301_LET_10 = 1.35 * 10 * rerate_lpm(T_BENCH)     # just under this a cool 10 A fuse need not open
J301_FULL = hcs(PACK_GAUGE, 4, "J301, gauge read from `B03_hub.yaml` J301")
UV_J301 = UV_GAUGE if J301_RECORD_DISAGREES else None
contact("J301", f"battery A header, + and - ({PACK_GAUGE}, 4 circuits, ONE contact per pole)", J301_FULL, HCS_TLIM,
        [("", PACK_LIMIT, "the pack's own 7 A protection figure", uv_join(UV_PACK, UV_J301)),
         ("N1", n1, f"design maximum N1 ({n1:.2f} A: dish 60 W, Pi 5 A, AudioMoth) from pack A alone", uv_join(UV_DISH, UV_J301)),
         ("CHG", ICHG_HI[2], f"the charger's high ceiling ({ICHG_HI[2]:.2f} A max) into pack A alone", UV_J301),
         ("N3", n3, f"fallback state with no fault, case N3 ({n3:.2f} A, blank MCU)", UV_J301)],
        F301_LET_10, "F301 10 A: its 135 % point, cool, below which it need not open", f"pack leads {PACK_LEAD[0]}, {PACK_LEAD[1] * 1e3:.0f} mm", "HCS-PS p.9, p.12", uv_let=UV_J301)
contact("J401", "dock port header, each (16 AWG, 2 circuits)", HCS_WTB[("16 AWG", 2)], HCS_TLIM, [("", PACK_LIMIT, "the wing pack's 7 A protection figure", UV_PACK)],
        PORT_TRIP_CHG[2], "the port trip maximum", "harness 16 AWG, 0.3 m", "HCS-PS p.9, p.12")
split = DOCK_PIN_R[1] / (DOCK_PIN_R[0] + DOCK_PIN_R[1])
contact("DOCK-PIN", "dock pin, worst split of two (10 / 25 mohm ASSUMED)", DOCK_PIN_A, DOCK_TLIM, [("", PACK_LIMIT * split, "the wing pack's 7 A on the worst split", UV_PACK)],
        PORT_TRIP_CHG[2] * split, "the port trip maximum", "-", "DECISIONS D-018 record (no datasheet); port_switch.md 3a", record=True)
contact("DOCK-PIN-1", "dock pin with its twin open (single fault)", DOCK_PIN_A, DOCK_TLIM, [("", PACK_LIMIT, "the wing pack's 7 A through one pin", UV_PACK)],
        PORT_TRIP_CHG[2], "the port trip maximum", "-", "DECISIONS D-018 record (no datasheet); port_switch.md 3a", single=True, record=True)
contact("J201", "PV header, + and - (16 AWG, 2x3)", HCS_WTB[("16 AWG", 6)], HCS_TLIM, [("", PV_ISC, "the string's short-circuit current (record, about 6 A)", UV_PV)],
        CHG_IN_LIMIT[2], "the charger's input limit maximum (the string gives about 6 A)", "16 AWG (D-014)", "HCS-PS p.9, p.12")
contact("J1201", "Starlink header (18 AWG, 2 circuits)", HCS_WTB[("18 AWG", 2)], HCS_TLIM, [("", P_DISH_MAX / V_DISH_MIN, "dish design load 60 W at 12.0 V", UV_DISH)],
        BRK[2], "the Starlink breaker maximum", f"lead {DISH_LEAD[0]}, {DISH_LEAD[1]:g} m in the old parts list", "HCS-PS p.9, p.12",
        let_note=f"breaker maximum WITH the p.7 scaling spread {BRK_S[2]:.2f} A (decides); WITHOUT it {BRK_Q[2]:.2f} A, which is inside the {HCS_WTB[('18 AWG', 2)]:g} A figure by {HCS_WTB[('18 AWG', 2)] - BRK_Q[2]:.2f} A. The datasheet does not say which holds (section 0)")
contact("J1001-5V", "Pi header, each of two +5 V circuits (20 AWG, 14 circuits)", UF3_24CKT_20AWG, UF3_TLIM, [("", PI_I / 2, "Pi at 5 A shared by two circuits", None)],
        PI_ONSET[1] / 2, "the Pi buck's limit onset, maximum part", "20 AWG harness", "UF3-PS p.8 (24-circuit column), p.11")
contact("J1001-5V-1", "Pi header, one +5 V circuit with its twin open (single fault)", UF3_24CKT_20AWG, UF3_TLIM, [("", PI_I, "Pi at 5 A through one circuit", None)],
        PI_ONSET[1], "the Pi buck's limit onset, maximum part", "20 AWG harness", "UF3-PS p.8, p.11", single=True)
contact("J1001-GND", "Pi header, each of three GND circuits", UF3_24CKT_20AWG, UF3_TLIM, [("", PI_I / 3, "Pi at 5 A shared by three circuits", None)],
        PI_ONSET[1] / 3, "the Pi buck's limit onset, maximum part", "20 AWG harness", "UF3-PS p.8, p.11")
contact("J1301", "spare output header, each (20 AWG, 2 circuits)", UF3_2CKT_20AWG, UF3_TLIM, [("", SP_LOAD_ASSUMED, "spare load 3.0 A (ASSUMED)", UV_SPARE_LOAD)],
        SP[2], "the spare limit maximum", "20 AWG", "UF3-PS p.8, p.11", uv_let=UV_SPARE_ACC)
contact("J1401", "AudioMoth header, VBUS (AWG 26)", GH_A, GH_TLIM, [("", AM[1] / 1e3, "the TPS2553 typical limit", None)],
        AM[2] / 1e3, "the TPS2553 limit maximum", "AWG 26", "JST GH p.1")
rows = []
for c in CONTACTS:
    full, n, lt = c["full"], c["normal"], c["let"]
    hot_full = full * c["d_wst"]
    pc_hot = lambda x, lim: (f"{x / lim * 100:.0f} %" if lim > 0 else "no figure: the air is above the contact's limit") + (" **OVER**" if x > lim else "")
    rows.append([c["ref"], c["what"], f"{full:g}", f"{c['tlim']:.0f}", f"{RULE * full:.2f}", f"{RULE * full * c['d_typ']:.2f}", f"{RULE * hot_full:.2f}",
                 f"{n:.2f} ({c['normal_label']}) = {pfmt(n / (RULE * full) * 100)}" + (" **OVER**" if n > RULE * full else "") + " / " + pc_hot(n, RULE * hot_full),
                 f"{lt:.2f} ({c['protector']})",
                 f"{lt / full * 100:.0f} %" + (" **OVER**" if lt > full else ""),
                 pc_hot(lt, hot_full),
                 f"{contact_temp(lt, full, T_TYP):.0f} / {contact_temp(lt, full, T_WORST):.0f} C",
                 c["src"]])
table(["Contact", "What", "Full (A)", "Limit incl. rise (C)", "Rule at 45 C (A)", f"Rule at {T_TYP:.0f} C (A)", f"Rule at {T_WORST:.0f} C (A)", f"Worst documented normal load (A): of the rule at 45 C / at {T_WORST:.0f} C",
       "Let-through (A)", "Of full", f"Of the figure at {T_WORST:.0f} C", f"Contact at the let-through, {T_TYP:.0f} / {T_WORST:.0f} C air", "Source"], rows)
P("Reading it:")
P("")
j12 = HCS_WTB[("18 AWG", 2)]
P(f"- **J1201 (review H1):** the dish design load is inside the rule ({P_DISH_MAX / V_DISH_MIN:.2f} A against {RULE * j12:.1f} A; UNVERIFIED only because the 60 W is a record). The breaker maximum decides the let-through row. "
  f"WITHOUT the p.7 scaling spread it is {BRK_Q[2]:.2f} A = {BRK_Q[2] / j12 * 100:.1f} % of the {j12:g} A full figure: inside by {j12 - BRK_Q[2]:.2f} A. WITH the spread it is **{BRK_S[2]:.2f} A = {BRK_S[2] / j12 * 100:.0f} %: over by {BRK_S[2] - j12:.2f} A**. "
  f"The datasheet does not say which holds, so the worse one decides and the row FAILS. Held at {BRK[2]:.2f} A the contact is at {contact_temp(BRK[2], j12, T_TYP):.0f} C in {T_TYP:.0f} C air and {contact_temp(BRK[2], j12, T_WORST):.0f} C in {T_WORST:.0f} C air against the {HCS_TLIM:.0f} C limit "
  f"({contact_temp(BRK_Q[2], j12, T_TYP):.0f} and {contact_temp(BRK_Q[2], j12, T_WORST):.0f} C at {BRK_Q[2]:.2f} A). On 16 AWG ({HCS_WTB[('16 AWG', 2)]:g} A) the same fault is {BRK[2] / HCS_WTB[('16 AWG', 2)] * 100:.0f} % and "
  f"{contact_temp(BRK[2], HCS_WTB[('16 AWG', 2)], T_WORST):.0f} C in {T_WORST:.0f} C air.")
P(f"- **J301 (review H2):** the pack's own {PACK_LIMIT:g} A figure is {PACK_LIMIT / (RULE * J301_FULL) * 100:.0f} % of the rule at 45 C, but that is the nominal, not the load. The calc's own cases: N1 {n1:.2f} A = {n1 / (RULE * J301_FULL) * 100:.1f} % of the rule "
  f"(inside by {RULE * J301_FULL - n1:.2f} A); the charger's high ceiling {ICHG_HI[2]:.2f} A = {ICHG_HI[2] / (RULE * J301_FULL) * 100:.0f} % (**over**); the fallback case N3 {n3:.2f} A = {n3 / (RULE * J301_FULL) * 100:.0f} % of the rule and {n3 / J301_FULL * 100:.0f} % of the full figure (**over both**). "
  f"The fuse above it is rated higher than the contact ({FUSE_A:g} A against {J301_FULL:g} A) and need not open below {F301_LET_10:.1f} A: between {J301_FULL:g} A and that, only the pack's own protection stands in front of the contact (discharge), "
  f"or the port trips and the charger ceiling (current fed back from the bus, as netlisted: `battery_side.md` 1.1).")
P(f"- **J301 has ONE contact per pole** (`B03_hub.yaml` net BATA_P pins on J301: {', '.join(str(x) for x in J301_POS)}; circuits 2 and 4 are the plug loop). SPEC 1.3 asks for two terminals per polarity 'wherever one is not enough (e.g. the main battery bus at up to 15 A)'. "
  f"So the {J301_FULL:g} A above is the whole battery path, and the rows above show one is not enough for the charge ceiling or the fallback load. **OPEN FINDING, not decided here:** the block file's own J301 note says the 4-circuit header 'needs a DECISIONS entry'; none is on file. The SPEC is not edited.")
P(f"- **J1001:** normal passes. The buck's limit lets {PI_ONSET[1] / 2:.1f} A through each +5 V contact for ever ({PI_ONSET[1] / 2 / UF3_24CKT_20AWG * 100:.0f} % of full), {PI_ONSET[1]:.1f} A through one if its twin is open, as `pi_rail.md` section 10 says. "
  "The Pi end of the harness (2.54 mm sockets on the header pins) has no rating on file.")
P(f"- **Dock pins:** inside on an even or the assumed worst split; with one pin open the port trip maximum is {PORT_TRIP_CHG[2] / DOCK_PIN_A * 100:.0f} % of a pin and the pin's limit is {DOCK_TLIM:.0f} C, below the worst-column air. "
  "Figures are a record, not a datasheet.")
P(f"- **If the Mini-Fit header pins are the 'formed brass' type** (limit {MF_FORMED_TLIM:.0f} C including the rise, MF-PS p.9; the drawing does not say, `connectors.md` concern 3) the figure at {T_TYP:.0f} C air falls to "
  f"{derate(T_TYP, MF_FORMED_TLIM) * 100:.0f} % of full ({j12 * derate(T_TYP, MF_FORMED_TLIM):.1f} A for J1201, {HCS_WTB[('18 AWG', 4)] * derate(T_TYP, MF_FORMED_TLIM):.1f} A for J301) and to nothing at {T_WORST:.0f} C. "
  "The table uses the HCS specification's 105 C. This needs the maker's answer.")
P("")
P("Wire. An ampacity for any of these leads is NOT ON FILE (no wire datasheet, no insulation temperature); the maker's contact figure is given per gauge 'with tinned copper stranded wire' and is the only gauge-related limit in the repo. "
  "Resistance and loss are from copper constants [calc].")
P("")
rows = []
WIRES = [
    ("PACKA", "pack A leads (2)", PACK_LEAD[0], PACK_LEAD[1], PACK_LIMIT, F301_LET_10, "F301 135 % point, cool", "`B03_hub.yaml` J301 (gauge); CAD_SYNC exchange 13 (length)"),
    ("DOCK", "dock harness (2)", "16 AWG", 0.3, PACK_LIMIT, PORT_TRIP_CHG[2], "port trip maximum", "`port_switch.md` section 0"),
    ("DISH", "Starlink lead (2)", DISH_LEAD[0], DISH_LEAD[1], P_DISH_MAX / V_DISH_MIN, BRK[2], "breaker maximum", "`~/dome/dome_cad/bom/bom.json` as cited by `starlink_direct.md` section 0 (typed here; not in a block file)"),
    ("PI", "Pi harness, one +5 V wire of two", "20 AWG", 0.1, PI_I / 2, PI_ONSET[1] / 2, "buck limit onset", "length ASSUMED"),
    ("SPARE", "spare lead (2)", "20 AWG", 0.3, SP_LOAD_ASSUMED, SP[2], "spare limit maximum", "length ASSUMED"),
    ("AM", "AudioMoth lead, VBUS", "26 AWG", 0.3, AM[1] / 1e3, AM[2] / 1e3, "TPS2553 maximum", "length ASSUMED"),
]
for wid, name, awg, length, normal, let, prot, wsrc in WIRES:
    r70 = wire_mohm_per_m(awg, 70.0)
    rows.append([name, awg, f"{length * 1e3:.0f} mm" + (" (ASSUMED)" if name.startswith(("Pi", "spare", "Audio")) else ""), f"{r70:.1f}", f"{normal:.2f}", f"{normal ** 2 * r70 / 1e3:.2f}", f"{let:.2f} ({prot})", f"{let ** 2 * r70 / 1e3:.2f}", "**NO RATING ON FILE**"])
    finding(f"C-WIRE-{wid}-LET", f"{name}, {awg}: ampacity", let, None, f"{name} ({awg}): let-through of the {prot} inside the lead's ampacity (PRT-020: 'every ... wire it feeds')", wsrc,
            "none: no wire datasheet, insulation type or temperature rating on file for this lead", G_WIRE, "any")
finding("C-WIRE-DISHPLUG-LET", "dish barrel plug, socket and cable: current rating", BRK[2], None, "dish's own barrel plug, socket and cable: let-through of the Starlink breaker maximum inside their rating", "`starlink_direct.md` section 0 and section 9 Q3",
        "none: PARTS.md section 11 gives the plug's size and 'no current rating for socket or cable'", G_WIRE, "any")
table(["Wire", "Gauge", "Length each", "mohm per m at 70 C", "Normal (A)", "Loss, W per m of conductor", "Let-through (A)", "Loss at the let-through, W per m", "Ampacity"], rows)
P(f"- The dish's own barrel plug, socket and cable carry the same {BRK[2]:.1f} A in the held fault ({BRK_Q[2]:.1f} A without the scaling spread). **Their rating is NOT ON FILE** (`starlink_direct.md` section 9, Q3). That is the weakest known unknown on this path.")
P(f"- **The wire half of PRT-020 cannot be closed from the repo (review 2026-12-02 M7).** Each lead is a row with the result NO RATING ON FILE, {len(WIRES) + 1} rows: they are neither passes nor failures. What is needed for each: conductor gauge as bought, insulation type and its temperature rating, "
  "and one ampacity table saved under `refs/` with page numbers (open inputs, section 8).")
P("")
P("Copper. Rows of `trace_widths.md` against the let-through (same formula for the widths that have no row):")
P("")
vload_f1 = F1 - I_AON
rows = [
    ["BATA_F, HUB_RB_SRC", f"{ROW_BATA_F[0]:g} A, {ROW_BATA_F[1]}", f"{1.10 * 10 * rerate_lpm(T_BENCH):.1f} A (10 A fuse, 110 % cool) / {F301_LET_10:.1f} A (135 %)", f"{wfmt(width_mm(1.10 * 10 * rerate_lpm(T_BENCH)))} / {wfmt(width_mm(F301_LET_10))}", "row is the fuse rating, not what the fuse holds"],
    ["VLOAD, HUB_LD_SRC", f"{ROW_VLOAD[0]:g} A, {ROW_VLOAD[1]}", f"{vload_f1:.1f} A (F1) / {CASE['F6']['total'] - I_AON:.1f} A (F6) / {CASE['F7']['total'] - I_AON:.1f} A (F7, bound)", f"{wfmt(width_mm(vload_f1))} / {wfmt(width_mm(CASE['F6']['total'] - I_AON))} / {wfmt(width_mm(CASE['F7']['total'] - I_AON))}", "**row below the single-fault case F1** (review M3)"],
    ["Starlink path", f"{ROW_SL_B[0]:g} A, {ROW_SL_B[1]}", f"{BRK_Q[2]:.2f} A without the scaling spread / {BRK_S[2]:.2f} A with it", f"{wfmt(width_mm(BRK_Q[2]))} / {wfmt(width_mm(BRK_S[2]))}", "row covers the first, **not the second**"],
    ["Port, each", f"{ROW_PORT[0]:g} A, {ROW_PORT[1]}", f"{PORT_TRIP_CHG[2]:.2f} A", wfmt(width_mm(PORT_TRIP_CHG[2])), f"the {ROW_PORT_HI[0]:g} A row ({ROW_PORT_HI[1]}) covers it; the {ROW_PORT[0]:g} A row does not"],
    ["+5V_PI", f"{ROW_PI_5V[0]:g} A, {ROW_PI_5V[1]}", f"{PI_ONSET[1]:g} A", wfmt(width_mm(PI_ONSET[1])), "row is the load, not the limit"],
    ["Load bus to the Pi buck", f"{ROW_PI_IN[0]:g} A, {ROW_PI_IN[1]}", f"{i_w(P_PI_EDGE[1], V12):.1f} A at 12 V, {i_w(P_PI_EDGE[1], V_LAD):.1f} A at {V_LAD} V", f"{wfmt(width_mm(i_w(P_PI_EDGE[1], V12)))} / {wfmt(width_mm(i_w(P_PI_EDGE[1], V_LAD)))}", "row is the load, not the limit"],
    ["Spare output", f"{ROW_SP[0]:g} A, {ROW_SP[1]}", f"{SP[2]:.2f} A", wfmt(width_mm(SP[2])), "row covers it"],
    ["BAT_BANK, VBAT_SYS", f"{ROW_BUS[0]:g} A, {ROW_BUS[1]}", f"{F1:.1f} A (F1); two ports at their trip + charger ceiling {2 * PORT_TRIP_DIS[2] + ICHG_HI[2]:.1f} A (bound, `battery_side.md` 1.1)", f"{wfmt(width_mm(F1))} / {wfmt(width_mm(2 * PORT_TRIP_DIS[2] + ICHG_HI[2]))}", "row covers the single-fault case"],
]
table(["Net", "Row today", "Let-through", "Width for it, outer 1 oz", "Verdict"], rows)
P("These limits are trace-width limits, not maker figures (review 2026-12-02 M2): each is the net's `i` field in the block file, which is the `trace_widths.md` row the copper is sized on (check A6 holds the two equal). "
  "A failing row here means the net's `i` field is below what its protector lets through, so the copper would be drawn too narrow; it is not a part being over its rating.")
P("")
hold110 = 1.10 * 10 * rerate_lpm(T_BENCH)
for fid, netname, lhs, what in [
    ("C-VLOAD-COPPER", "VLOAD", vload_f1, f"single-fault case F1 on VLOAD ({vload_f1:.2f} A with the scaling spread, {F1_Q - I_AON:.2f} A without)"),
    ("C-BATAP-COPPER", "BATA_P", hold110, "what the 10 A fuse holds for 100 h (110 %, cool): BATA_P is in series with the fuse"),
    ("C-BATAF-COPPER", "BATA_F", hold110, "what the 10 A fuse holds for 100 h (110 %, cool)"),
    ("C-SLOUT-COPPER", "SL_OUT", BRK[2], f"Starlink breaker maximum ({BRK_S[2]:.2f} A with the scaling spread; {BRK_Q[2]:.2f} A without, which the {NET_I['SL_OUT']:g} A field covers)"),
    ("C-5VPI-COPPER", "+5V_PI", PI_ONSET[1], "Pi buck limit onset"),
    ("C-PORT-COPPER", "P1_PORT", PORT_TRIP_CHG[2], "port trip maximum (P2_PORT the same)"),
    ("C-SPARE-COPPER", "SP1_OUT", SP[2], "spare limit maximum (SP2_OUT the same)"),
]:
    finding(fid, f"{netname} `i` = {NET_I[netname]:g} A ({NET_ROW[netname][1]} outer 1 oz)", lhs, NET_I[netname], f"{what} inside the design current of net {netname}", f"block file net `i`; `trace_widths.md` row {NET_ROW[netname][0]:g} A", B_CU, G_CU, "any",
            unverified=UV_SPARE_ACC if netname == "SP1_OUT" else None)

# ----------------------------------------------------------------------------------------------------- 3.4 taps
P("")
P("Bus taps with no limiter of their own (review 2026-12-02 M6). Every pin on a battery bus net, read from the block files, that is not the main current path, a limiter's input or a test point:")
P("")
V_TAP = V_FULL
BUS_NETS = ["BATA_F", "HUB_RB_SRC", "BAT_BANK", "VBAT_SYS", "HUB_LD_SRC", "VLOAD"]
MAIN_PATH = {"F301", "Q301", "Q302", "R501", "Q601", "Q602", "R401", "R431"}                  # the series path itself
LIMITER_IN = {"U1001": "Pi buck", "Q1201": "Starlink switch", "U1201": "Starlink switch", "U1301": "spare switch 1", "U1302": "spare switch 2"}
OPENS = (f"F301 for pack A's share, but only from {F301_LET_10:.1f} A (135 %, cool); it holds {hold110:.1f} A for 100 h. The wing ports trip only above {PORT_TRIP_DIS[0]:g} to {PORT_TRIP_DIS[2]:g} A each. The charger is a source of up to {ICHG_HI[2]:.2f} A")
TAP_TYPED = {   # judgement, typed: (kind, fault current if the branch behind the part shorts, what burns first)
    "D701": ("series diode to the always-on supply's OR node (AON_VIN: D703 TVS, C701 to C703, U701)",
             f"whatever the bank gives through a {PMEG_IFAV:g} A diode: nothing but the diode and the copper limits it. Pack A alone can hold {hold110:.1f} A for 100 h and up to {F301_LET_10:.1f} A without the fuse being obliged to open",
             f"**D701** (IF(AV) {PMEG_IFAV:g} A; IFSM {PMEG_IFSM:g} A for {PMEG_IFSM_MS:g} ms, I2t about {PMEG_IFSM ** 2 * PMEG_IFSM_MS / 2e3:.1f} A2s [calc, half sine] against the fuse's {LPM_I2T[10]:g} A2s typical: the diode goes before the fuse) "
             f"or the AON_VIN copper (`i` = {NET_I['AON_VIN']:g} A). The PV leg of the same OR node has R701 47 ohm in series; the battery leg has nothing"),
    "D301": ("bus TVS, cathode on the bus, straight to GND", "a TVS that fails short is a bus short: hundreds of amps (`battery_side.md` 1.3: 717 to 835 A from pack A)", "the TVS; F301 then clears (interrupt rating 1000 A)"),
    "D302": ("Schottky, anode GND, cathode on the bus (reverse biased in normal use)", "if it fails short: a bus short through a SOD-123W part", f"the diode ({PMEG_IFAV:g} A part) and its copper; then F301"),
    "D304": ("Schottky across Q301 (anode on the source node)", "none in normal use: the FET channel is in parallel (block file note)", "-"),
    "Q303": ("small-signal P-FET, source on the bus, drain to R303 4.7 k", "limited by R303 behind it", "-"),
    "Q304": ("small-signal NPN clamp, emitter on the source node", "collector is on the FET gates: not a path to GND", "-"),
    "JP101": ("charger output link, 1 mohm metal strip (a source enters here)", f"a short on the charger side (CHG_BAT: C128, C138) is fed from the bus through the link: up to {F301_LET_10:.1f} A from pack A alone without the fuse opening",
              f"the CHG_BAT / CHG_OUT copper (`i` = {NET_I['CHG_BAT']:g} A); the link itself is a 5 W part"),
}


def ohms(value):
    m = re.match(r"\s*([0-9.]+)\s*(mohm|M|k|ohm|R)", str(value))
    if not m:
        return None
    return float(m.group(1)) * {"mohm": 1e-3, "M": 1e6, "k": 1e3, "ohm": 1.0, "R": 1.0}[m.group(2)]


def intent_names():
    if ARGS.rev:
        out = _git("ls-tree", "--name-only", ARGS.rev, "state/intent/").stdout.split()
        return sorted(pathlib.PurePosixPath(x).name for x in out if re.search(r"/B\d+_.*\.yaml$", x))
    return sorted(q.name for q in (ROOT / "state" / "intent").glob("B*_*.yaml"))


TAPS, SERIES_R = [], []
n_main = n_lim = n_tp = 0
for fname in intent_names():
    d = B.get(fname[:-5]) or blk(fname)
    for netname in BUS_NETS:
        for pin in ((d.get("nets") or {}).get(netname) or {}).get("pins", []):
            ref = str(pin).split(".")[0]
            c = (d.get("components") or {}).get(ref) or {}
            role = str(c.get("role", ""))[:90]
            if ref in MAIN_PATH:
                n_main += 1
            elif ref in LIMITER_IN:
                n_lim += 1
            elif ref.startswith("TP"):
                n_tp += 1
            elif ref in TAP_TYPED:
                TAPS.append([netname, f"{pin} (`{fname}`)", role] + list(TAP_TYPED[ref]))
            elif ref.startswith("R"):
                r = ohms(c.get("value"))
                if r is None:
                    stop(f"bus tap {pin} in `{fname}`: resistor value '{c.get('value')}' not understood.")
                i = V_TAP / r
                if i < 0.1:
                    TAPS.append([netname, f"{pin} (`{fname}`)", role, f"resistor {c.get('value')}", f"self-limiting: {i * 1e3:.2g} mA at {V_TAP} V [calc]", "nothing"])
                else:
                    TAPS.append([netname, f"{pin} (`{fname}`)", role, f"series resistor {c.get('value')} into an IC input",
                                 f"**{i:.2f} A, {V_TAP ** 2 / r:.0f} W** in the resistor at {V_TAP} V if the node behind it shorts to GND [calc]; no protector acts",
                                 "**the resistor** (its power rating is NOT ON FILE: no part, no datasheet in the block file); it opens like a fuse of unknown rating"])
                    SERIES_R.append((ref, fname, c.get("value"), i))
            elif ref.startswith("C"):
                TAPS.append([netname, f"{pin} (`{fname}`)", role, f"capacitor {c.get('value', '')}", "if it fails short and its other end is at GND: a bus short", "the capacitor; then F301 / the port trips"])
            elif ref.startswith("U"):
                TAPS.append([netname, f"{pin} (`{fname}`)", role or str(c.get("part", "")), "IC pin straight on the bus", "a short inside the IC is fed through whatever track reaches the pin; its width is NOT ON FILE (no layout)", "the track or the IC; F301 only if the track survives"])
            else:
                stop(f"bus tap {pin} on {netname} in `{fname}` is not classified in this calc (review M6): add it to TAP_TYPED with what limits it.")
check("A19", f"every pin on {', '.join(BUS_NETS)} is classified: {n_main} main path, {n_lim} limiter inputs, {n_tp} test points, {len(TAPS)} taps listed below", len(TAPS) > 0 and n_main >= len(MAIN_PATH))
check("A19", "D701's anode is still on VBAT_SYS (the battery leg of the always-on diode-OR, behind F301 only)", "D701.A" in [str(x) for x in net("B07_always_on", "VBAT_SYS")["pins"]])
table(["Bus net", "Tap (block file)", "Role in the block file", "Kind", "Fault current", "What burns first"], TAPS)
P(f"What opens, for every row: {OPENS}. Nothing else stands between a battery bus and these taps.")
P("")
finding("C-TAP-D701-IFAV", f"D701 PMEG10010ELR IF(AV) {PMEG_IFAV:g} A", F301_LET_10, PMEG_IFAV, "always-on battery leg: what F301 lets through without opening, inside the diode's average forward current (a short at the OR node: D703, C701 to C703, U701)",
        "pmeg10010elr.md section 3 (Table 5, p.2); B07_always_on.yaml D701", B_MAKER, G_TAP, "room", note=f"with the wings docked and the charger running the bound is higher: + {PORT_TRIP_DIS[2]:g} A per port + {ICHG_HI[2]:.2f} A")
finding("C-TAP-AONVIN-COPPER", f"AON_VIN `i` = {NET_I['AON_VIN']:g} A", F301_LET_10, NET_I["AON_VIN"], "always-on battery leg: what F301 lets through without opening, inside the design current of net AON_VIN", "B07_always_on.yaml net AON_VIN; trace_widths.md 'Small supplies' row", B_CU, G_TAP, "any")
finding("C-TAP-CHGBAT-COPPER", f"CHG_BAT `i` = {NET_I['CHG_BAT']:g} A", F301_LET_10, NET_I["CHG_BAT"], "charger output side of JP101: what F301 lets through without opening (bus feeding a fault on CHG_BAT), inside the design current of net CHG_BAT", "B01_charger.yaml net CHG_BAT, JP101", B_CU, G_TAP, "any")
for ref, fname, val, i in SERIES_R:
    finding(f"C-TAP-{ref}-POWER", f"{ref} {val}: power rating", i, None, f"{ref} ({val}) from a battery bus into an IC input: fault current at {V_TAP} V inside what the resistor can carry", f"`{fname}`", "none: no part number and no power rating for this resistor in the block file or in `state/datasheets/`", G_TAP, "any")
P(f"- **D701 is the one that matters:** a TVS (D703) or an input capacitor failing short on the always-on OR node puts the bank across a {PMEG_IFAV:g} A diode and {NET_I['AON_VIN']:g} A copper behind a 10 A fuse. The fuse does not protect either. "
  "What would: a series resistor or a small fuse in the battery leg, as the PV leg already has (R701). No part is proposed here; it needs a look at the LM5163's start-up drop first.")
P(f"- The {len(SERIES_R)} filter resistors of 10 ohm ({', '.join(r for r, _, _, _ in SERIES_R)}) act as their own fuses at {V_TAP / 10:.2f} A; whether they open cleanly is not on file (rows: NO RATING ON FILE).")
P("")

# ----------------------------------------------------------------------------------------------------- 4. list of non-coordination
P("## 4. Every place where a limiter does not coordinate with its fuse, contact, wire or copper")
P("")
bad = [f for f in FINDINGS if f["status"] == "FAIL"]
unv = [f for f in FINDINGS if f["status"] == "UNVERIFIED"]
nor = [f for f in FINDINGS if f["status"] == "NO RATING ON FILE"]
okr = [f for f in FINDINGS if f["status"] == "PASS"]
COUNTS = {"rows": len(FINDINGS), "pass": len(okr), "fail": len(bad), "unverified": len(unv), "no_rating": len(nor)}
check("A15", f"every row has exactly one result: {COUNTS['pass']} PASS + {COUNTS['fail']} FAIL + {COUNTS['unverified']} UNVERIFIED + {COUNTS['no_rating']} NO RATING ON FILE = {COUNTS['rows']} rows", sum(COUNTS[k] for k in ("pass", "fail", "unverified", "no_rating")) == COUNTS["rows"])
P(f"**{COUNTS['rows']} rows: {COUNTS['pass']} PASS, {COUNTS['fail']} FAIL, {COUNTS['unverified']} UNVERIFIED, {COUNTS['no_rating']} NO RATING ON FILE.** The row count is not the number of problems: one problem shows up at several ambient bases and against several limits. "
  "Section 4.1 groups the failing rows into the distinct problems. UNVERIFIED = the number is inside the limit, but an input or the limit itself has no datasheet on file (hard rule 1), or the verdict changes across the documented range of an ASSUMED input; "
  "such a row is not evidence for PRT-020. NO RATING ON FILE = there is no limit to compare with.")
P("")
amb_keys = [k for k in AMBIENT if any(f["ambient"] == k for f in FINDINGS)]
table(["Kind of row"] + [f"{AMBIENT[k][1]}: PASS / FAIL / UNVERIFIED / NO RATING" for k in amb_keys] + ["All: PASS / FAIL / UNVERIFIED / NO RATING"],
      [[g] + ["-" if not any(f["group"] == g and f["ambient"] == k for f in FINDINGS) else
              " / ".join(str(sum(1 for f in FINDINGS if f["group"] == g and f["ambient"] == k and f["status"] == st)) for st in ("PASS", "FAIL", "UNVERIFIED", "NO RATING ON FILE")) for k in amb_keys]
       + [" / ".join(str(sum(1 for f in FINDINGS if f["group"] == g and f["status"] == st)) for st in ("PASS", "FAIL", "UNVERIFIED", "NO RATING ON FILE"))]
       for g in GROUPS if any(f["group"] == g for f in FINDINGS)])
P("Ambient bases:")
P("")
for k in amb_keys:
    if AMBIENT[k][0] is not None:
        P(f"- **{AMBIENT[k][1]}**: {AMBIENT[k][2]}.")
P("")

# ---- 4.1 distinct problems: every FAIL row belongs to exactly one
P("### 4.1 The failing rows as distinct problems")
P("")
PROBLEMS = [  # (key, headline built from the numbers, id patterns in priority order)
    ("P1", "Starlink breaker maximum + loads above F301 (a held dish fault opens the main fuse; the breaker never acts)",
     f"{F1_Q:.2f} A without the scaling spread, {BRK_S[2] + oth:.2f} A with it, against the 10 A fuse: 100 % = {FUSE_A * rerate_lpm(T_GT):.2f} A at 45 C, {FUSE_A * rerate_lpm(T_DESIGN):.2f} A at 70 C; "
     f"135 % (opens in 0.75 to 120 s) = {1.35 * FUSE_A * rerate_lpm(T_GT):.2f} / {1.35 * FUSE_A * rerate_lpm(T_DESIGN):.2f} A. Not an artefact of the 88 C column: it fails at 45 C",
     [r"^C-F301-F1-"]),
    ("P2", "Starlink breaker maximum above J1201, above its own fast trip and above the SL_OUT copper, IF the p.7 scaling spread is in the ILIM path (datasheet does not settle it)",
     f"breaker maximum {BRK_Q[2]:.2f} A without / {BRK_S[2]:.2f} A with, against J1201 {HCS_WTB[('18 AWG', 2)]:g} A, fast-trip minimum {FAST[0]:.2f} A, SL_OUT `i` {NET_I['SL_OUT']:g} A. Without the spread all three hold, J1201 by {HCS_WTB[('18 AWG', 2)] - BRK_Q[2]:.2f} A",
     [r"^C-J1201-LET-", r"^C-U1201-ORDER", r"^C-SLOUT-COPPER"]),
    ("P3", "F301 (10 A) above the contact and lead it feeds: J301 has one 9.5 A contact per pole on 18 AWG",
     f"fuse need not open below {F301_LET_10:.1f} A (cool) and holds {1.10 * FUSE_A * rerate_lpm(T_BENCH):.1f} A for 100 h, against J301 {J301_FULL:g} A; charge ceiling {ICHG_HI[2]:.2f} A against the J301 rule {RULE * J301_FULL:.2f} A and the fuse's 80 % rule",
     [r"^C-J301-LET-", r"^C-J301-NORMAL-CHG", r"^C-F301-CHG-80"]),
    ("P4", "Pi buck limit above the J1001 +5 V contacts, and with the dish above F301's rating",
     f"limit onset {PI_ONSET[1]:g} A: {PI_ONSET[1] / 2:.1f} A per +5 V contact against {UF3_24CKT_20AWG:g} A ({PI_ONSET[1]:g} A through one if its twin is open); bus sum {F3_090:.2f} to {F3_085:.2f} A (efficiency 0.90 to 0.85 ASSUMED) against {FUSE_A * rerate_lpm(T_GT):.2f} A at 45 C",
     [r"^C-J1001-5V", r"^C-F301-F3-"]),
    ("P5", "Spare output limit + loads above F301, if the spares stay (D-025 proposes to cut them)",
     f"{SP[2]:.2f} A + N1 {n1:.2f} A = {SP[2] + n1:.2f} A against {FUSE_A * rerate_lpm(T_GT):.2f} A at 45 C",
     [r"^C-F301-F4-"]),
    ("P6", "Port trip (bus to pack) above F301 and above one dock pin; as netlisted only (the ideal-diode class of D-026 / D-028 removes the path)",
     f"port trip maximum {PORT_TRIP_CHG[2]:g} A: case F8 {CASE['F8']['total']:.2f} A against the fuse's {FUSE_A * rerate_lpm(T_GT):.2f} A at 45 C; {PORT_TRIP_CHG[2]:g} A through one dock pin ({DOCK_PIN_A:g} A record) if its twin is open; "
     f"dock pins derated to 70 C air by the ASSUMED model: {DOCK_PIN_A * derate(T_DESIGN, DOCK_TLIM):.2f} A",
     [r"^C-F301-F8-", r"^C-DOCK-PIN"]),
    ("P7", "Net `i` fields (trace-width limits) below what the protector lets through: the copper would be drawn too narrow",
     f"VLOAD {NET_I['VLOAD']:g} A against {vload_f1:.2f} A (F1); BATA_P {NET_I['BATA_P']:g} A and BATA_F {NET_I['BATA_F']:g} A against {1.10 * FUSE_A * rerate_lpm(T_BENCH):.1f} A (fuse 110 %); +5V_PI {NET_I['+5V_PI']:g} A against {PI_ONSET[1]:g} A; port nets {NET_I['P1_PORT']:g} A against {PORT_TRIP_CHG[2]:g} A",
     [r"^C-(VLOAD|BATAP|BATAF|5VPI|PORT|SPARE)-COPPER$"]),
    ("P8", "Unprotected bus tap: the always-on battery leg (D701, 1 A diode, 0.07 A copper) hangs on VBAT_SYS behind the 10 A fuse only; so does the charger output copper",
     f"F301 lets {F301_LET_10:.1f} A through without opening, against D701 IF(AV) {PMEG_IFAV:g} A, AON_VIN `i` {NET_I['AON_VIN']:g} A, CHG_BAT `i` {NET_I['CHG_BAT']:g} A",
     [r"^C-TAP-"]),
    ("P9", "Fallback state (blank MCU, force-on jumpers) with NO fault: the normal load is above the hot fuse and above J301",
     f"case N3 {n3:.2f} A against the fuse's {FUSE_A * rerate_lpm(T_TYP):.2f} A at 64 C and {FUSE_A * rerate_lpm(T_WORST):.2f} A at 88 C, and against J301's rule {RULE * J301_FULL:.2f} A",
     [r"^C-F301-N3-", r"^C-J301-NORMAL-N3", r"^C-J301-NORMAL-88"]),
    ("P10", "Charger input limit above the PV fuse's continuous allowance in a warm box (paper only: the string cannot deliver it)",
     f"{CHG_IN_LIMIT[2]:g} A against {10 * rerate_451(T_DESIGN) * F451_CONT:.2f} A at 70 C; string record {PV_ISC:g} A",
     [r"^C-F201-ILIM-"]),
    ("P11", "Normal load N1 from one pack over the fuse's 80 % rule once the box is warmer than the ground truth's 45 C (RISK R-009 seen from the fuse)",
     f"{n1:.2f} A against {RULE * FUSE_A * rerate_lpm(T_GT):.2f} A at 45 C (inside), {RULE * FUSE_A * rerate_lpm(T_DESIGN):.2f} A at 70 C, {RULE * FUSE_A * rerate_lpm(T_WORST):.2f} A at 88 C",
     [r"^C-F301-N1-80-"]),
    ("P12", "Hot box only (88 C, no load shedding): contacts over the ASSUMED derated figure whose rows hold at 45 to 70 C",
     f"derating factor at 88 C for a 105 C terminal: {derate(T_WORST, HCS_TLIM):.2f} (ASSUMED I^2 model)",
     [r"-(NORMAL|LET)-88$"]),
    ("P0", "Failing rows not grouped above (an input moved since section 4.1 was written: read each one)", "see the rows", [r"."]),
]
assigned = {}
for f in bad:
    for key, _, _, pats in PROBLEMS:
        if any(re.search(pt, f["id"]) for pt in pats):
            assigned[f["id"]] = key
            break
check("A20", f"every FAIL row is assigned to one problem of section 4.1 ({len(bad)} rows; {sum(1 for v in assigned.values() if v == 'P0')} fell into the catch-all P0)", all(f["id"] in assigned for f in bad))
prow = []
for key, title, numbers, _ in PROBLEMS:
    mine = [f for f in bad if assigned.get(f["id"]) == key]
    if not mine:
        continue
    by_amb = ", ".join(f"{sum(1 for f in mine if f['ambient'] == k)} at {AMBIENT[k][1]}" for k in amb_keys if any(f["ambient"] == k for f in mine))
    cool = [f for f in mine if f["ambient"] != "88"]
    prow.append([key, f"**{title}**", numbers, f"{len(mine)} ({by_amb})", "yes" if cool else "**no: 88 C rows only**", ", ".join(f["id"] for f in mine)])
table(["#", "Problem", "Numbers", "Failing rows", "Fails without the 88 C hot box?", "Rows"], prow)
N_PROBLEMS = len(prow)
P(f"{len(bad)} failing rows are {N_PROBLEMS} distinct problems. P1 is the one PRT-020 was written for. P2 exists only if the scaling spread applies to the breaker; it needs TI's answer or a bench sweep. P10 is a paper failure. P12 goes away with the load shedding of `thermal.md` section 7.")
P("")
P("### 4.2 Failing rows")
P("")
table(["Check", "Kind", "Ambient basis", "Rule", "Is (A)", "Limit (A)", "Against", "Limit rests on", "Problem"],
      [[f["id"], f["group"], AMBIENT[f["ambient"]][1], f["rule"] + (f". Note: {f['note']}" if f["note"] else ""), f"{f['lhs_A']:.2f}", lim_fmt(f["rhs_A"]), f["item"], f["basis"], assigned.get(f["id"], "-")] for f in bad])
P("### 4.3 Rows that are inside the limit but UNVERIFIED (not evidence for PRT-020)")
P("")
table(["Check", "Kind", "Ambient basis", "Rule", "Is (A)", "Limit (A)", "Why it is not a PASS"],
      [[f["id"], f["group"], AMBIENT[f["ambient"]][1], f["rule"], f"{f['lhs_A']:.2f}", lim_fmt(f["rhs_A"]), f["why_unverified"]] for f in unv])
P("### 4.4 Rows with NO RATING ON FILE")
P("")
table(["Check", "Kind", "Rule", "Is (A)", "Against", "Why there is no limit"],
      [[f["id"], f["group"], f["rule"], f"{f['lhs_A']:.2f}", f["item"], f["basis"] if f["rhs_A"] is None else f"the air ({AMBIENT[f['ambient']][0]:.0f} C) is at or above the contact's own limit: no current figure exists there. A thermal statement, not a coordination failure. {f['basis']}"] for f in nor])
P("### 4.5 Open findings and open inputs that are not rows")
P("")
for line in (
    f"**J301: one contact per pole against SPEC 1.3** (two terminals per polarity where one is not enough). `B03_hub.yaml` puts pack + on {', '.join(str(x) for x in J301_POS)} only. No DECISIONS entry accepts it. Owner's ruling needed; the SPEC is not edited here (review H2).",
    f"**J301 record disagrees inside `B03_hub.yaml`** (review L7): the J301 line says '{PACK_GAUGE}' and names the pack PR-CU-R567 (D-018); net BATA_P's note says '{', '.join(_g_net) or 'no gauge'}' and 'pack limit {BATA_P_NOTE_LIMIT} A' (D-015) and its `i` is {NET_I['BATA_P']:g} A; "
    f"`two_pack_a.md` section 0 has the present pack as LF-H, {PACK_LIMIT:g} A, 18 AWG. This file takes the gauge from the J301 line ({PACK_GAUGE}: {J301_FULL:g} A per contact). On 20 AWG the figure is {HCS_WTB[('20 AWG', 4)]:g} A and case N1 ({n1:.2f} A) is over the rule ({RULE * HCS_WTB[('20 AWG', 4)]:.1f} A). "
    "Every J301 row that is inside its limit is UNVERIFIED until one record is left.",
    f"**Lead ampacity** (review M7): none on file for the pack leads, dock harness, Starlink lead, Pi harness, spare leads or AudioMoth lead, nor a current rating for the dish's barrel plug and cable. {sum(1 for f in nor if f['group'] == G_WIRE)} rows wait on it.",
    f"**LM74910-Q1 breaker tolerance in amps** (review H1): not in the datasheet. Both readings are carried; the difference decides P2 and moves P1 from {F1_Q:.2f} to {BRK_S[2] + oth:.2f} A.",
    "**Whether the HCS current table and its 105 C limit hold with the standard 39-30-10xx header pins** (`connectors.md` concern 3): every Mini-Fit row uses them. Not on file; the maker's answer is needed.",
    "**Panel datasheet** (Isc, its temperature coefficient): not on file; the F201 and J201 string rows are UNVERIFIED.",
    "**Pack datasheet** (protection threshold, delay, reset; polyswitch): not on file; every row that leans on the pack's 7 A is UNVERIFIED.",
    "Also not checkable from the files: the Pi end of the harness; the fuse holder's temperature rise; the wing packs' inline fuse (rating not decided on file).",
):
    P(f"- {line}")
P("")

# ----------------------------------------------------------------------------------------------------- 5/6. options
P("## 5. What would have to be true for the 10 A fuse to coordinate")
P("")
tgt_typ, tgt_wst = 1.10 * FUSE_A * f_typ - oth, 1.10 * FUSE_A * f_wst - oth
P(f"For the breaker to act before the fuse may, on any part, with the Pi at 5 A from one pack: breaker maximum <= 110 % of the hot fuse less the other loads ({oth:.2f} A at 12 V) = "
  f"**{tgt_typ:.2f} A at {T_TYP:.0f} C, {tgt_wst:.2f} A at {T_WORST:.0f} C**. With the Pi off: {1.10 * FUSE_A * f_typ - I_AON:.2f} and {1.10 * FUSE_A * f_wst - I_AON:.2f} A. Today: {BRK[2]:.2f} A.")
P("")

P("## 6. Options, with numbers")
P("")
P("### 6.1 Main fuse: 10 A against 15 A (D-012 item 2)")
P("")
rows = []
for cid in ("N1", "N3", "F1t", "F1", "F2b", "F3", "F4", "F5", "F5l"):
    c = CASE[cid]
    rows.append([cid, f"{c['total']:.2f}", fuse_cell(c["total"], 10.0, T_TYP), fuse_cell(c["total"], 10.0, T_WORST), fuse_cell(c["total"], 15.0, T_TYP), fuse_cell(c["total"], 15.0, T_WORST)])
table(["Case (pack A alone)", "A", f"10 A at {T_TYP:.0f} C", f"10 A at {T_WORST:.0f} C", f"15 A at {T_TYP:.0f} C", f"15 A at {T_WORST:.0f} C"], rows)
j3 = HCS_WTB[("18 AWG", 4)]
rows = []
for r in (10.0, 15.0):
    cool = rerate_lpm(T_BENCH)
    rows.append([f"{r:g} A (0891{int(r):03d})", f"{LPM_I2T[int(r)]:g}", f"{1.10 * r * cool:.1f}", f"{1.35 * r * cool:.1f}",
                 f"{j3:g} A: fuse rating is {r / j3 * 100:.0f} % of it; not obliged to open between {j3:g} and {1.35 * r * cool:.1f} A",
                 f"{r / RULE:.2f} A",
                 f"{1.35 * r * cool:.1f} A"])
table(["Fuse", "I2t typ (A2s)", "Holds 100 h up to (A), cool", "Must open from (A), cool", "Against J301 as netlisted (18 AWG, 4 circuits)", "Contact figure needed for the fuse to be at 80 % of it", "Contact figure needed to cover everything the fuse may hold"], rows)
P("What each then protects, from the files:")
P("")
P(f"- **10 A.** Carries the pack's {PACK_LIMIT:g} A at {PACK_LIMIT / (FUSE_A * f_typ) * 100:.0f} % ({T_TYP:.0f} C) and {PACK_LIMIT / (FUSE_A * f_wst) * 100:.0f} % ({T_WORST:.0f} C): inside the 80 % rule. Leaves J301 uncovered between {j3:g} and {1.35 * 10 * rerate_lpm(T_BENCH):.1f} A. "
  f"To be at 80 % of its contact it needs a {10 / RULE:.1f} A contact: the HCS 2-circuit header on 16 AWG ({HCS_WTB[('16 AWG', 2)]:g} A) is the only Mini-Fit row on file that reaches it, and J301 needs 4 circuits for the plug loop (D-017: {HCS_WTB[('16 AWG', 4)]:g} A on 16 AWG) "
  "and the pack's leads are 18 AWG as bought. So even 10 A is an exception to 'fuse at or under what it feeds', by 0.5 A.")
P(f"- **15 A.** Does not open on any single-fault case above: F1, {CASE['F1']['total']:.2f} A, is {fuse_cell(CASE['F1']['total'], 15.0, T_TYP)} at {T_TYP:.0f} C and {fuse_cell(CASE['F1']['total'], 15.0, T_WORST)} at {T_WORST:.0f} C; "
  f"the fallback fault F5l, {CASE['F5l']['total']:.2f} A, is {fuse_cell(CASE['F5l']['total'], 15.0, T_TYP)} and {fuse_cell(CASE['F5l']['total'], 15.0, T_WORST)}. All are over the 80 % rule, and with the scaling spread in the breaker the hot ones are over the re-rated rating too "
  f"(without it F1 is {F1_Q:.2f} A: {fuse_cell(F1_Q, 15.0, T_WORST)} at {T_WORST:.0f} C). It leaves J301 and the 18 AWG pack leads uncovered between {j3:g} and {1.35 * 15 * rerate_lpm(T_BENCH):.1f} A. To be at 80 % of its contact it needs {15 / RULE:.2f} A; to cover everything it may hold, "
  f"{1.35 * 15 * rerate_lpm(T_BENCH):.1f} A. On file only Mega-Fit reaches that: 2 circuits, wire-to-board, 14 AWG {MEGA_2CKT['14 AWG']:g} A, 12 AWG {MEGA_2CKT['12 AWG']:g} A (16 AWG {MEGA_2CKT['16 AWG']:g} A is short of {15 / RULE:.2f} A). "
  "Mega-Fit takes 16, 14 and 12 AWG only (MEGA-PS p.6), so the pack's own 18 AWG leads cannot be crimped into it: **no contact and gauge on file lets a 15 A fuse protect this pack's leads by rating.** "
  f"What stands in front of them instead is the pack's own {PACK_LIMIT:g} A protection and polyswitch (from the pack side) and, from the bus side, the port trips and the charger "
  f"(as netlisted: one port + charger = {PORT_TRIP_DIS[2] + ICHG_HI[2]:.1f} A, which a 15 A fuse is not obliged to open; with the ideal-diode class of D-026 only the charger, {ICHG_HI[2]:.2f} A, under the contact's {j3:g} A).")
P(f"- **7.5 A** exists in the series and would cover J301 (must open from {1.35 * 7.5 * rerate_lpm(T_BENCH):.1f} A cool), but the pack's {PACK_LIMIT:g} A is {PACK_LIMIT / (7.5 * f_typ) * 100:.0f} % of it hot: it would open in normal use. Not an option.")
P(f"- Either fuse clears a hard short on the lead: `battery_side.md` 1.3 bounds it at 717 to 835 A against 1000 A.")
P("")
P("### 6.2 A lower Starlink breaker")
P("")
P(f"RILIM alone, sense resistor as netlisted ({RSENSE * 1e3:g} mohm). Other loads {oth:.2f} A (Pi at 5 A, AudioMoth, always-on, 12 V). Dish design load {P_DISH_MAX / V_DISH_MIN:.2f} A; 60 W at 10 V is 6.00 A.")
P("")
rows = []
for rk in (24.9, 30.1, 33.2, 36.5, 40.2, 44.2, 48.7, 53.6, 59.0):
    b = breaker(rk * 1e3, RSENSE, RSET)
    tot = b[2] + oth
    tag = " (as netlisted)" if near(rk * 1e3, RILIM, 1) else ""
    rows.append([f"{rk:g} k{tag}", f"{b[0]:.2f} / {b[1]:.2f} / {b[2]:.2f}", f"{b[0] / (P_DISH_MAX / V_DISH_MIN):.2f} x" + (" **trips on the design load**" if b[0] < P_DISH_MAX / V_DISH_MIN else ""),
                 f"{tot:.2f}", fuse_cell(tot, 10.0, T_TYP), fuse_cell(tot, 10.0, T_WORST), fuse_cell(b[2] + I_AON, 10.0, T_WORST), f"{b[2] / j12 * 100:.0f} %"])
table(["RILIM", "Breaker min / typ / max (A)", "Min over 5.00 A", "Max + other loads (A)", f"10 A fuse at {T_TYP:.0f} C", f"10 A fuse at {T_WORST:.0f} C", f"Dish alone (Pi off), {T_WORST:.0f} C", "Max of J1201 full"], rows)
P(f"- **RILIM alone cannot do it.** The window is wide because the sense offset (+/-{OFFSET * 1e3:g} mV, p.7) is +/-{OFFSET / RSENSE:.2f} A on {RSENSE * 1e3:g} mohm. By the time the maximum is under {tgt_typ:.1f} A the minimum is under the dish's {P_DISH_MAX / V_DISH_MIN:.2f} A.")
P("- The dish's start-up current is NOT ON FILE (bench test B3 of `starlink_direct.md`). Every row below 36.5 k is a guess until it is measured: a start-up peak above the breaker minimum for longer than "
  f"{BRK_T_MS[0]:.2f} ms trips and retries every {RETRY_S} s. A breaker trip is recoverable (it retries by itself); a fuse is not. That asymmetry favours erring low once B3 is in.")
P("")
P("Narrowing the window with a larger sense resistor [calc with the same equations; the parts' fit to the LM74910's ranges, the current-monitor scale and the fast-trip resistor are NOT re-derived here, and the 1.3 % resistor tolerance is carried over]. "
  f"For each value: the E96 RILIM with the lowest maximum whose minimum is still at least 1.10 x {P_DISH_MAX / V_DISH_MIN:.2f} A = {1.10 * P_DISH_MAX / V_DISH_MIN:.2f} A (the 1.10 is ASSUMED: start-up unknown).")
P("")
E96 = [v * d for d in (1e3, 1e4) for v in eseries.series(96)]
rows = []
NARROW = {}
for rs_m in (2.0, 3.0, 4.0, 5.0, 10.0):
    rs = rs_m * 1e-3
    cands = [(breaker(r, rs, RSET), r) for r in E96]
    cands = [(b, r) for b, r in cands if b[0] >= 1.10 * P_DISH_MAX / V_DISH_MIN]
    b, r = min(cands, key=lambda x: x[0][2])
    NARROW[rs_m] = (b, r)
    tot = b[2] + oth
    rows.append([f"{rs_m:g} mohm", f"{r / 1e3:.3g} k", f"{b[0]:.2f} / {b[1]:.2f} / {b[2]:.2f}", f"{12.0 * RSET / r * 1e3:.1f} mV", f"{(P_DISH_MAX / V_DISH_MIN) ** 2 * rs * 1e3:.0f} mW / {(P_DISH_MAX / V_DISH_MIN) * rs * 1e3:.0f} mV",
                 f"{tot:.2f}", fuse_cell(tot, 10.0, T_TYP), fuse_cell(tot, 10.0, T_WORST), fuse_cell(b[2] + I_AON, 10.0, T_WORST), f"{b[2] / j12 * 100:.0f} %"])
table(["RSENSE", "RILIM", "Breaker min / typ / max (A)", "Sense voltage at typ", "Loss / drop at 5 A", "Max + other loads (A)", f"10 A fuse at {T_TYP:.0f} C", f"10 A fuse at {T_WORST:.0f} C", f"Dish alone, {T_WORST:.0f} C", "Max of J1201 full"], rows)
b5 = NARROW[5.0][0]
b10 = NARROW[10.0][0]
P(f"- 5 mohm (a 3 W 2512 part of that value is on file: `wslp25125l000fea.md`) brings the window to {b5[0]:.2f} / {b5[1]:.2f} / {b5[2]:.2f} A: the maximum falls by {BRK[2] - b5[2]:.1f} A, J1201 is then at {b5[2] / j12 * 100:.0f} % of full in a held fault "
  f"({ct_phrase(b5[2], j12)}; on 16 AWG, {HCS_WTB[('16 AWG', 2)]:g} A: {ct_phrase(b5[2], HCS_WTB[('16 AWG', 2)])}), and the dish branch alone (Pi off) is at {fuse_cell(b5[2] + I_AON, 10.0, T_TYP)} of the fuse at {T_TYP:.0f} C and {fuse_cell(b5[2] + I_AON, 10.0, T_WORST)} at {T_WORST:.0f} C. With the Pi at 5 A from one pack the sum is still above the 110 % point.")
P(f"- 10 mohm reaches {b10[0]:.2f} / {b10[1]:.2f} / {b10[2]:.2f} A, which with the Pi at 5 A is {fuse_eval(b10[2] + oth, 10.0, T_TYP)[0]:.0f} % of the hot fuse at {T_TYP:.0f} C and {fuse_eval(b10[2] + oth, 10.0, T_WORST)[0]:.0f} % at {T_WORST:.0f} C, "
  f"at a cost of {(P_DISH_MAX / V_DISH_MIN) ** 2 * 10:.0f} mW and {(P_DISH_MAX / V_DISH_MIN) * 10:.0f} mV at 5 A and a breaker only 10 % above a load whose start-up is unknown.")
P(f"- **No breaker setting on file coordinates a 10 A fuse with the dish at 60 W and the Pi at 5 A from one pack in the worst-column air**: the loads themselves ({n1:.2f} A) are {fuse_eval(n1, FUSE_A, T_WORST)[0]:.0f} % of the hot fuse before any tolerance is added.")
P("")
P("### 6.3 Firmware interlock and soft trip")
P("")
i_room = PACK_LIMIT - i_dish(V12) - I_AON
P(f"- **Interlock:** never the dish at full power with a busy Pi from one pack. From one {PACK_LIMIT:g} A pack at 12.0 V the dish at 60 W leaves {i_room:.2f} A = {i_room * V12:.0f} W at the bus for everything else, "
  f"about {i_room * V12 * PI_EFF / PI_VOUT:.1f} A of Pi current. Firmware can tell whether a wing is docked (port sense) but not how many A packs are present (`two_pack_a.md` 3.3).")
P(f"- **What the interlock does to the fault case:** F2, {CASE['F2']['total']:.2f} A = {fuse_eval(CASE['F2']['total'], FUSE_A, T_TYP)[0]:.0f} % of the hot fuse at {T_TYP:.0f} C: still in the band where nothing is promised "
  f"(drawn line: {tfmt(fuse_eval(CASE['F2']['total'], FUSE_A, T_TYP)[3])}). The interlock alone does not coordinate a high-window part.")
P(f"- **Soft trip:** firmware opens SL_SW_EN when the dish current stays above a level below the hardware breaker. Two readings exist: SL_IMON ({IMON_MV_PER_A:g} mV per amp, the same amplifier and the same +/-{OFFSET / RSENSE:.2f} A offset as the breaker, "
  "so it is no tighter unless its zero is calibrated with the dish unplugged) and the bank current on the INA228 (1 mohm, 1 %: accurate, but it is the sum of every load and of every pack). "
  f"To beat the fuse in every case it has to act inside the 135 % row's minimum, 0.75 s, once the bank current passes {1.35 * FUSE_A * f_wst:.1f} A; on the drawn line there are {tfmt(e_typ[3])} at F1. "
  "A threshold of about 6.5 A on the dish for 1 s (above 60 W at 10 V, 6.00 A) would do; the number waits for bench tests B1 and B3.")
P("- **What holds with a blank MCU and the force-on jumpers fitted (JP601, JP1203, JP1001):** none of the above. The ports are open, so the bank is pack A alone. The dish and the Pi are both forced on with no low-battery cut except the ladder "
  f"({LADDER_OPEN[0]} to {LADDER_OPEN[2]} V). In hardware there are: the breaker ({BRK[0]:.2f} to {BRK[2]:.2f} A), the Pi buck's limit, the pack's protection and polyswitch, and F301. "
  f"Normal load {CASE['F5']['total'] - BRK[2] + i_dish(V12):.2f} A at 12.0 V rising to {CASE['N3']['total']:.2f} A at {V_LAD} V; fault F5 {CASE['F5']['total']:.2f} A to F5l {CASE['F5l']['total']:.2f} A. "
  f"At {T_TYP:.0f} C, 10 A fuse: F5 {fuse_cell(CASE['F5']['total'], 10.0, T_TYP)}; F5l {fuse_cell(CASE['F5l']['total'], 10.0, T_TYP)}. 15 A fuse: F5 {fuse_cell(CASE['F5']['total'], 15.0, T_TYP)}; F5l {fuse_cell(CASE['F5l']['total'], 15.0, T_TYP)}.")
P("")
P("### 6.4 The options side by side")
P("")
table(["Option", "Fuse opens before the breaker? (F1, one pack, hot)", "Holds with a blank MCU?", "J1201 in a held fault", "J301 and pack leads", "Needs", "Costs"], [
    ["As netlisted: 10 A, 36.5 k, 2 mohm", f"{opens_word(F1, 10.0)}: {e_typ[0]:.0f} to {e_wst[0]:.0f} %", "no", f"{BRK[2] / j12 * 100:.0f} % of full; {ct_phrase(BRK[2], j12)}", f"uncovered {j3:g} to {1.35 * 10 * rerate_lpm(T_BENCH):.1f} A", "-", "-"],
    ["A. 15 A fuse", f"{opens_word(F1, 15.0)}: {fuse_eval(F1, 15.0, T_TYP)[0]:.0f} to {fuse_eval(F1, 15.0, T_WORST)[0]:.0f} %", "yes for the fuse; the fault is still carried for ever", "unchanged", f"uncovered {j3:g} to {1.35 * 15 * rerate_lpm(T_BENCH):.1f} A; no contact or gauge on file closes it",
     "owner's ruling (D-012); a pack protection test; sensible only with the ideal-diode class of D-026", "the lead and header rest on the pack's own protection"],
    [f"B. Lower breaker, RILIM only (40.2 k: {breaker(40.2e3, RSENSE, RSET)[0]:.2f} / {breaker(40.2e3, RSENSE, RSET)[1]:.2f} / {breaker(40.2e3, RSENSE, RSET)[2]:.2f} A)", f"{opens_word(breaker(40.2e3, RSENSE, RSET)[2] + oth, 10.0)}: {fuse_eval(breaker(40.2e3, RSENSE, RSET)[2] + oth, 10.0, T_TYP)[0]:.0f} to {fuse_eval(breaker(40.2e3, RSENSE, RSET)[2] + oth, 10.0, T_WORST)[0]:.0f} %, and no lower setting still carries 5 A", "partly",
     f"{breaker(40.2e3, RSENSE, RSET)[2] / j12 * 100:.0f} % of full", "as netlisted", "bench test B3", f"minimum only {breaker(40.2e3, RSENSE, RSET)[0] / (P_DISH_MAX / V_DISH_MIN):.2f} x the design load: nuisance trips likely"],
    [f"C. Narrower and lower breaker: RSENSE 5 mohm, RILIM {NARROW[5.0][1] / 1e3:.3g} k ({b5[0]:.1f} / {b5[1]:.1f} / {b5[2]:.1f} A)", f"with the Pi at 5 A: {fuse_eval(b5[2] + oth, 10.0, T_TYP)[0]:.0f} to {fuse_eval(b5[2] + oth, 10.0, T_WORST)[0]:.0f} % ({opens_word(b5[2] + oth, 10.0)}); dish alone {fuse_eval(b5[2] + I_AON, 10.0, T_TYP)[0]:.0f} to {fuse_eval(b5[2] + I_AON, 10.0, T_WORST)[0]:.0f} % ({opens_word(b5[2] + I_AON, 10.0)})",
     "yes, as far as it goes: it is hardware", f"{b5[2] / j12 * 100:.0f} % of full; {ct_phrase(b5[2], j12)}", "as netlisted", "bench tests B1, B3; re-derive RISCP and RIMON; datasheet check of the ranges", f"{(P_DISH_MAX / V_DISH_MIN) ** 2 * 5:.0f} mW and {(P_DISH_MAX / V_DISH_MIN) * 5:.0f} mV at 5 A; a 2512 part change"],
    ["D. Firmware interlock + soft trip", "no while firmware runs and acts within 0.75 s", "**no**", "ended by firmware in about a second", "as netlisted", "firmware; a requirement to hold it; test on the bench", "nothing on the board"],
    ["C + D, 10 A kept", "no while firmware runs; with a blank MCU only if the Pi is light or a second pack shares", "partly", f"{b5[2] / j12 * 100:.0f} % of full, ended by firmware while it runs", "as netlisted", "all of the above", "as C"],
])

# ----------------------------------------------------------------------------------------------------- 7. recommendation
P("## 7. What I would choose, and why")
P("")
P("**Keep the 10 A fuse; bring the Starlink breaker down and narrow it (option C) once bench test B3 gives the dish's start-up current; add the firmware interlock and soft trip (option D); and state plainly, as an accepted limit, that "
  "one pack with a blank MCU and all force-on jumpers fitted is a service state that a held dish fault can end at the fuse.** PROPOSAL: nothing is applied.")
P("")
P("Why this and not the 15 A fuse:")
P("")
P(f"1. The thing that is wrong is the breaker, not the fuse. A branch whose protection passes {BRK[2]:.1f} A for ever sits on a bank of {PACK_LIMIT:g} A packs and feeds a {j12:g} A contact and a plug of unknown rating. A 15 A fuse stops the fuse opening and leaves that fault running: "
  f"J1201 at {BRK[2] / j12 * 100:.0f} % of its figure and above its temperature limit in the worst-column air, the pack or packs above their {PACK_LIMIT:g} A.")
P(f"2. A fuse belongs at or under what it feeds. 10 A is already 0.5 A above J301's {j3:g} A; 15 A is {15 - j3:.1f} A above it, and nothing on file (no pack datasheet, no test) shows that the pack's own protection covers the gap up to {1.35 * 15 * rerate_lpm(T_BENCH):.0f} A.")
P(f"3. The fuse-first event needs one pack to deliver {F1:.1f} A, {F1 / PACK_LIMIT * 100:.0f} % of its protection figure, for seconds. With the breaker at {b5[2]:.1f} A maximum the same event is {b5[2] + oth:.1f} A; with a second pack sharing even at the worst split on file "
  f"({TWO_A_SHARE['full spread, 0 ohm packs'] * 100:.0f} %) each fuse sees {(b5[2] + oth) * TWO_A_SHARE['full spread, 0 ohm packs']:.1f} A = {fuse_eval((b5[2] + oth) * TWO_A_SHARE['full spread, 0 ohm packs'], 10.0, T_WORST)[0]:.0f} % at {T_WORST:.0f} C.")
P("4. A breaker that trips too early recovers by itself every 1.54 s and tells the MCU; a fuse that opens too early needs a visit. Erring low on the breaker is the cheap direction.")
P("")
P("Where this recommendation is weak, so the owner can overrule it with open eyes:")
P("")
P(f"- It does not make PRT-020 pass as worded. With the Pi at 5 A from one pack, option C still leaves {b5[2] + oth:.1f} A = {fuse_eval(b5[2] + oth, 10.0, T_TYP)[0]:.0f} to {fuse_eval(b5[2] + oth, 10.0, T_WORST)[0]:.0f} % of the hot fuse; only firmware closes that. "
  "If the rule is 'hardware alone, any MCU state, one pack', the only answer on file is the 15 A fuse with its uncovered lead, or a rule that one pack never carries both loads (which a blank MCU cannot keep).")
P(f"- It rests on bench test B3. If the dish needs more than about {b5[0]:.1f} A (option C's breaker minimum) for longer than {BRK_T_MS[0]:.1f} ms at start-up, option C does not exist and the choice is between 15 A and living with firmware as the only line.")
P("- Every breaker window in sections 6 and 7 is the worse of the two readings of section 0 (with and without the scaling spread). If the spread turns out not to apply, the maxima fall by about 8 % and the minima rise by about 7 %, and option C gets easier; the recommendation does not change.")
P("- If the ideal-diode class of D-026 goes into the netlist, the bus can no longer feed a pack lead, the 10 A fuse loses its main job (`battery_side.md` 1.1) and the case for 15 A gets stronger. A pack test (below) would then decide it.")
P("")
P("What the owner has to rule on:")
P("")
for s in (
    "**D-012 item 2: 10 A or 15 A.** With 15 A: accept in writing that the pack leads and J301 are protected by the pack's own protection only, between 9.5 and about 20 A.",
    "**Must the station survive a held dish fault with one pack on the bus and no firmware, without a visit?** Yes means 15 A (or no dish in the fallback state). No means this recommendation.",
    "**Starlink breaker window:** approve changing R1201 (2 mohm to 5 mohm) and R1204, R1203, R1205 with it, after bench tests B1 and B3 on the real dish; until then 36.5 k stays.",
    "**Firmware requirements to add** (the agent may not write them into `requirements.json` as passing or reword existing ones): dish soft trip; no dish at full power with a busy Pi unless a second pack is seen; load shed on bank current.",
    "**Force-on jumpers:** is 'dish and Pi forced on from one pack' an allowed state? If yes it needs a label and a line in the bring-up notes; the review's M7 (shunt against solder link) is still open.",
    "**Spare outputs:** keep or cut (D-025 cut 1). Kept, each adds up to 3.66 A of let-through on the same fuse (case F4).",
    f"**J1201 lead gauge:** 16 AWG made-up lead (12.5 A contact) instead of the dish's own 18 AWG (10.5 A) takes the held fault from {BRK_Q[2] / 10.5 * 100:.0f} % to {BRK_Q[2] / 12.5 * 100:.0f} % of the contact figure without the scaling spread, and from {BRK_S[2] / 10.5 * 100:.0f} % to {BRK_S[2] / 12.5 * 100:.0f} % with it. Costs a made lead.",
    f"**Pi harness:** accept that the buck's limit passes {PI_ONSET[1] / 2:.1f} A per +5 V contact ({PI_ONSET[1] / 2 / UF3_24CKT_20AWG * 100:.0f} %) for ever, or ask for a limit near 5.5 A (the removed eFuse did that).",
    f"**LM74910-Q1 breaker tolerance:** ask TI whether the 82 / 90 / 97 scaling spread (p.7) is in the ILIM path, or sweep five parts on the bench. It decides whether the maximum is {BRK_Q[2]:.2f} or {BRK_S[2]:.2f} A (J1201, the fast-trip order, SL_OUT copper).",
    "**J301: one contact per pole** against SPEC 1.3's two terminals per polarity: accept in DECISIONS with the numbers of section 3, or change the header.",
    "**Always-on battery leg (D701):** accept a 1 A diode and 0.07 A copper behind the 10 A fuse, or ask for a series resistor or small fuse in that leg.",
    f"**Header pin type:** ask Molex whether 39-30-10xx header pins are the 80 C or the 105 C class. At 80 C the figures in {T_TYP:.0f} C air fall to {derate(T_TYP, MF_FORMED_TLIM) * 100:.0f} % (J301: {HCS_WTB[('18 AWG', 4)] * derate(T_TYP, MF_FORMED_TLIM):.1f} A, under the pack's {PACK_LIMIT:g} A) and there is no figure at all in air above 80 C.",
):
    P(f"- {s}")
P("")
P("Two tests that need no board and decide this: (1) bench test B3 of `starlink_direct.md` (dish start-up current on a scope); (2) one LF-H pack into an electronic load at 8, 10 and 13 A: which of protection, polyswitch acts, after how long, and whether the pack comes back by itself.")
P("")

# ----------------------------------------------------------------------------------------------------- 8. assumed / not on file
P("## 8. ASSUMED and NOT ON FILE inputs, in one list")
P("")
table(["#", "Input", "Status", "Value or range used", "What it decides"], [
    [1, "Dish start-up current and its length; current below 12 V", "NOT ON FILE", "constant 60 W ASSUMED", "how low the breaker can go (6.2); option C"],
    [2, "Dish barrel plug, socket and cable current rating", "NOT ON FILE", "-", "whether any breaker level above 5 A protects the dish's own lead"],
    [3, "Pack protection: trip threshold, delay, reset; polyswitch trip time; short-circuit current", "NOT ON FILE", f"{PACK_LIMIT:g} A as the vendor's one-line figure", "whether the pack or the fuse ends F1; the whole case for 15 A"],
    [4, "Pack internal resistance", "ASSUMED", f"0 (bound) and {R_PACK:g} mohm", "current split in 2.3"],
    [5, "Temperature and meaning (average, minimum, maximum) of the fuse's drawn time-current line", "ASSUMED", "typical, room temperature; applied to the re-rated current", "the 'drawn line' times; the min / max rows do not depend on it"],
    [6, "That the opening-time rows apply to the re-rated current", "ASSUMED (usual reading)", "-", "every hot percentage in section 2"],
    [7, "Air at the fuse above the box air (self-heating, neighbours)", "NOT ON FILE", f"box air {T_TYP:.0f} / {T_WORST:.0f} C used; {T_BOARD:.0f} C row shown", "a few per cent of fuse rating"],
    [8, "Connector current against ambient", "NOT ON FILE (maker: 'appropriate de-rating is required')", "I^2 model to the 105 C limit, ASSUMED", f"the '{T_WORST:.0f} C' columns of section 3"],
    [9, "Mini-Fit header pin type (80 C or 105 C)", "NOT ON FILE", "105 C used; 80 C shown", "whether J301, J401, J201, J1201 meet any figure in a hot box"],
    [10, "Wire ampacity and insulation rating, every lead", "NOT ON FILE", "-", "the wire half of PRT-020 cannot be closed"],
    [11, "Pi buck efficiency at 9.8 A out", "ASSUMED", "0.90 (0.85 to 0.96)", "case F3: 9.5 to 10.0 A"],
    [12, "Pi light-load input power", "ASSUMED", "5 W / 0.96", "cases N0, F2 (small)"],
    [13, "Spare output load", "NOT ON FILE (SPEC gives none)", f"{SP_LOAD_ASSUMED:g} A ASSUMED", "case N2"],
    [14, "Spare limit accuracy between the 2 A and 4.5 A rows", "ASSUMED (`spares.md`)", "+/-8 %", "3.66 A maximum"],
    [15, "Dock pin figures and minimum contact resistance", "record, no datasheet; minimum ASSUMED", "9 A, 7.2 A, 25 mohm; 10 mohm", "dock rows of section 3"],
    [16, "String short-circuit current", "record ('about 6 A'), no panel datasheet", f"{PV_ISC:g} A", "section 2.5"],
    [17, "LM74910 breaker tolerance in amps; whether the p.7 scaling spread (82 / 90 / 97) is in the ILIM path", "NOT ON FILE (datasheet gives neither)", f"both: {BRK_Q[0]:.2f} / {BRK_Q[1]:.2f} / {BRK_Q[2]:.2f} A without, {BRK_S[0]:.2f} / {BRK_S[1]:.2f} / {BRK_S[2]:.2f} A with; the worse end decides", "the breaker window everywhere; J1201, C-U1201-ORDER, SL_OUT copper"],
    [18, "Sense resistor tolerance for the 3 to 10 mohm rows; LM74910 limits on RILIM and sense voltage", "ASSUMED / not checked", "1.3 % carried over", "option C's exact numbers"],
    [19, "Margin of the breaker minimum over the dish load", "ASSUMED", "1.10 x", "option C's RILIM"],
    [20, "Wing pack inline fuse rating", "NOT ON FILE as a decision (7.5 A or 10 A discussed in the enclosure repo)", "-", "wing path, off this board"],
    [21, "Lengths of the Pi, spare and AudioMoth leads", "ASSUMED", "0.1 / 0.3 / 0.3 m", "loss per metre only"],
    [22, "IPC-2152 widths", "OWED (`trace_widths.md`)", "IPC-2221B used", "copper rows"],
    [23, "Per lead (pack A, dock harness, Starlink, Pi harness, spares, AudioMoth): gauge as bought, insulation type, insulation temperature rating; one ampacity table with page numbers under `refs/`", "NOT ON FILE (review M7)", "-", f"{sum(1 for f in FINDINGS if f['group'] == G_WIRE)} wire rows: NO RATING ON FILE"],
    [24, "J301 lead record: 18 AWG / PR-CU-R567 (J301 line) against 20 AWG / 7.3 A (net BATA_P) against LF-H / 7 A / 18 AWG (`two_pack_a.md`)", "DISAGREES inside `B03_hub.yaml` (review L7)", f"J301 line's {PACK_GAUGE}: {J301_FULL:g} A; 20 AWG would be {HCS_WTB[('20 AWG', 4)]:g} A", "every J301 row"],
    [25, "J301 contacts per pole against SPEC 1.3 (two terminals per polarity)", "OPEN FINDING, no DECISIONS entry (review H2)", f"one contact per pole as netlisted: {J301_FULL:g} A is the whole path", "J301 rows; owner's ruling"],
    [26, "Dish maximum power", "record of the maker's sheet in the enclosure repo; no file in `refs/datasheets/`; SPEC 1.1 '*verify*'", f"{P_DISH_MAX:g} W", "every case with the dish at 60 W; rows that pass on it are UNVERIFIED"],
    [27, "Power rating of the 10 ohm filter resistors on the bus (R502, R503, R402, R432)", "NOT ON FILE (no part in the block files)", "-", "bus tap rows"],
    [28, "PV string: allowance over the recorded Isc for irradiance and temperature", "NOT ON FILE (review H2 names x1.25 as usual practice, not checked at source)", "none applied", "F201 and J201 string rows: UNVERIFIED"],
    [29, "Box air the rows should be judged at", "three bases carried: 45 C (ground truth), 70 C (`thermal.md` design-to, a PROPOSAL that needs firmware shedding), 88 C (worst column)", "per row", "which rows count for PRT-020; owner's ruling with `thermal.md` CONCERN 1"],
])

# ----------------------------------------------------------------------------------------------------- 9. checks
P("## 9. Checks the script enforces (it exits with an error and writes nothing if one fails)")
P("")
table(["Check", "What", "Result"], [[cid, text, "ok" if ok else "**BROKEN**"] for cid, text, ok in CHECKS])

# ----------------------------------------------------------------------------------------------------- 10. machine table
P("## 10. Coordination table for machines (PRT-020)")
P("")
P("Every row: `is <= limit`, with the kind of rule and the ambient basis it stands on. Result: PASS, FAIL, UNVERIFIED (inside the limit, but an input or the limit has no datasheet on file, or the verdict changes across an ASSUMED range) or NO RATING ON FILE (no limit exists). "
  "Only PASS rows are evidence. The YAML block below carries the same rows and the limits, between two marker lines, so that `scripts/intent_rules.py` can read the limits from this calc "
  "(a rule there would load the block with `yaml.safe_load`, compare `basis` with the block files, and fail on any row whose `status` is not PASS and is not accepted by the owner). Nothing reads it yet (review 2026-12-02 M3): that rule is not written.")
P("")
table(["Check", "Kind", "Ambient basis", "Rule", "Is (A)", "Limit (A)", "Result"], [[f["id"], f["group"], AMBIENT[f["ambient"]][1], f["rule"], f"{f['lhs_A']:.2f}", lim_fmt(f["rhs_A"]), RESULT[f["status"]]] for f in FINDINGS])


def r3(x):
    return round(float(x), 3)


DATA = {
    "protection_coordination": {
        "schema": 2,
        "requirement": "PRT-020",
        "status": "FAIL" if bad else ("UNVERIFIED" if (unv or nor) else "PASS"),
        "inputs_read_from": SRC_REV or "working tree",
        "counts": COUNTS,
        "failed": len(bad),
        "checked": len(FINDINGS),
        "distinct_problems": N_PROBLEMS,
        "air_C": {"ground_truth": T_GT, "typical": T_TYP, "design_to": T_DESIGN, "worst": T_WORST, "source": "ground truth 16.1; state/calcs/thermal.md section 3.3 row (iii) and design-to bullet"},
        "ambient_bases": {k: {"air_C": v[0], "what": v[1]} for k, v in AMBIENT.items()},
        "basis": [{"block": b, "ref": r, "field": f, "contains": w} for b, r, f, w, _ in EXPECT],
        "fuses": {
            "F301": {"part": "Littelfuse 0891010.NXS", "rating_A": FUSE_A, "rerating": {"typical": r3(f_typ), "worst": r3(f_wst)},
                     "rule_80_A": {"typical": r3(RULE * FUSE_A * f_typ), "worst": r3(RULE * FUSE_A * f_wst)},
                     "rated_100_A": {"typical": r3(FUSE_A * f_typ), "worst": r3(FUSE_A * f_wst)},
                     "hold_110_A": {"typical": r3(1.10 * FUSE_A * f_typ), "worst": r3(1.10 * FUSE_A * f_wst)},
                     "open_135_A": {"typical": r3(1.35 * FUSE_A * f_typ), "worst": r3(1.35 * FUSE_A * f_wst), "cool_25C": r3(F301_LET_10)},
                     "open_135_s": [0.75, 120.0], "source": "refs/datasheets/littelfuse_lpmini_0891.pdf p.1, p.2"},
            "F201": {"part": "Littelfuse 0451010.MRL", "rating_A": 10.0, "continuous_A": {"typical": r3(10 * f451t * F451_CONT), "worst": r3(10 * f451w * F451_CONT)},
                     "source": "refs/datasheets/littelfuse_451_453.pdf p.1, p.3"},
        },
        "limiters": {
            "U1201": {"net": "SL_OUT", "kind": "breaker", "min_A": r3(BRK[0]), "typ_A": r3(BRK[1]), "max_A": r3(BRK[2]),
                      "without_scaling_spread_A": [r3(x) for x in BRK_Q], "with_scaling_spread_A": [r3(x) for x in BRK_S], "deciding": "worse end of each; datasheet does not settle it (SNOSDE6C p.7, p.19, p.23)",
                      "time_ms": [r3(x) for x in BRK_T_MS],
                      "fast_trip_A": [r3(x) for x in FAST], "upstream": "F301", "feeds": ["J1201"]},
            "U1001": {"net": "+5V_PI", "kind": "valley limit", "min_A": PI_ONSET[0], "max_A": PI_ONSET[1], "bus_A_at_12V_max": r3(i_w(P_PI_EDGE[1], V12)), "upstream": "F301", "feeds": ["J1001"]},
            "U1301": {"net": "SP1_OUT", "kind": "limit then latch", "min_A": r3(SP[0]), "typ_A": r3(SP[1]), "max_A": r3(SP[2]), "time_ms": list(SP_HOLD_MS), "upstream": "F301", "feeds": ["J1301"]},
            "U1302": {"net": "SP2_OUT", "kind": "limit then latch", "min_A": r3(SP[0]), "typ_A": r3(SP[1]), "max_A": r3(SP[2]), "time_ms": list(SP_HOLD_MS), "upstream": "F301", "feeds": ["J1302"]},
            "U1401": {"net": "AM_VBUS", "kind": "constant current", "min_A": r3(AM[0] / 1e3), "typ_A": r3(AM[1] / 1e3), "max_A": r3(AM[2] / 1e3), "upstream": "U1001", "feeds": ["J1401"]},
            "PORT1": {"net": "P1_PORT", "kind": "latched trip", "min_A": PORT_TRIP_DIS[0], "typ_A": PORT_TRIP_CHG[1], "max_A": PORT_TRIP_CHG[2], "feeds": ["J401"]},
            "PORT2": {"net": "P2_PORT", "kind": "latched trip", "min_A": PORT_TRIP_DIS[0], "typ_A": PORT_TRIP_CHG[1], "max_A": PORT_TRIP_CHG[2], "feeds": ["J431"]},
            "U101": {"net": "CHG_BAT", "kind": "charge ceiling", "default_max_A": r3(ICHG_DEF[2]), "max_A": r3(ICHG_HI[2])},
        },
        "contacts": {c["ref"]: {"full_A": c["full"], "limit_C": c["tlim"], "rule_45C_A": r3(RULE * c["full"]), "rule_worst_A": r3(RULE * c["full"] * c["d_wst"]),
                                "normal_A": r3(c["normal"]), "let_through_A": r3(c["let"]), "source": c["src"]} for c in CONTACTS},
        "cases_A": {c["id"]: r3(c["total"]) for c in CASES},
        "other_loads_A_at_12V": r3(oth),
        "problems": {k: sorted(i for i, kk in assigned.items() if kk == k) for k in sorted(set(assigned.values()), key=lambda x: int(x[1:]))},
        "checks": [{"id": f["id"], "group": f["group"], "ambient": f["ambient"], "is_A": f["lhs_A"], "limit_A": f["rhs_A"], "status": f["status"], "pass": f["pass"]} for f in FINDINGS],
    }
}
BLOCK = yaml.safe_dump(DATA, sort_keys=False, width=220, allow_unicode=False, default_flow_style=None)
back = yaml.safe_load(BLOCK)
check("A15", "the YAML block parses back to the same data", back == DATA)
check("A15", f"every coordination row carries a unique id ({len(FINDINGS)} rows)", len({f['id'] for f in FINDINGS}) == len(FINDINGS))
check("A15", "status is FAIL exactly when a row fails, and PASS only when every row is PASS; PRT-020 is not marked passing by this file",
      (DATA["protection_coordination"]["status"] == "FAIL") == bool(bad) and (DATA["protection_coordination"]["status"] == "PASS") == all(f["status"] == "PASS" for f in FINDINGS))
P("<!-- protection_coordination:begin -->")
P("```yaml")
P(BLOCK.rstrip())
P("```")
P("<!-- protection_coordination:end -->")
P("")
P("Checks A15 (the block parses back, unique ids, status) run after this table is built; a failure there also stops the script before anything is written.")

broken = [c for c in CHECKS if not c[2]]
if broken:
    print("STOPPED: a check failed; nothing written.")
    for cid, text, _ in broken:
        print(f"  {cid}: {text}")
    sys.exit(1)

OUT.write_text("\n".join(L) + "\n")
print(f"wrote {OUT} ({len(L)} lines); inputs from {SRC_NOTE}; arithmetic checks {len(CHECKS)} ok; coordination rows {COUNTS['rows']}: "
      f"{COUNTS['pass']} PASS, {COUNTS['fail']} FAIL, {COUNTS['unverified']} UNVERIFIED, {COUNTS['no_rating']} NO RATING ON FILE; {N_PROBLEMS} distinct problems")
