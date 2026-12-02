#!/usr/bin/env python3
"""Pack isolation, class A1: paper closure of the critic's findings (D-024).

Writes state/calcs/pack_isolation_a1.md. Standard library only.
A study and a proposal: nothing in state/intent, SPEC.md or the netlist is changed.

Every number in the markdown is computed here. The assertions at the end of each
part fail (non-zero exit, no file written) when a selection rule or a limit that a
conclusion rests on is broken. Limits that are ALREADY exceeded and are reported as
such (charger pins in a daylight reversed-pack event, worst-case idle current) are
computed verdicts, not assertions: they are printed as OVER / EXCEEDED.
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pack_isolation_a1.md")
CHECKS = []          # (name, passed, detail): every assertion is also listed in the file


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    assert ok, "CHECK FAILED: %s %s" % (name, detail)


def interp(table, x):
    ks = sorted(table)
    if x <= ks[0]:
        return table[ks[0]]
    if x >= ks[-1]:
        return table[ks[-1]]
    for a, b in zip(ks, ks[1:]):
        if a <= x <= b:
            return table[a] + (table[b] - table[a]) * (x - a) / (b - a)


def row(*cells):
    return "| " + " | ".join(str(c) for c in cells) + " |"


def table(head, rows):
    out = [row(*head), "|" + "---|" * len(head)]
    out += [row(*r) for r in rows]
    return out


# ---------------------------------------------------------------- inputs: LM74700-Q1
# refs/datasheets/lm74700-q1.pdf (SNOSD17G), text pages read for this file: 5, 6, 7, 13, 14, 15, 17
LM = dict(
    vreg=(13.0, 20.0, 29.0),        # mV, regulated forward V(AK), p.6
    vfull=(34.0, 50.0, 57.0),       # mV, full-conduction threshold, p.6
    vrev=(-17.0, -11.0, -2.0),      # mV, reverse comparator, p.6
    isrc=(3.0, 11.0),               # mA, peak gate source, min / typ, p.6
    isink=2370.0,                   # mA, peak gate sink, typ only, p.6
    ireg=(6.0, 26.0),               # uA, regulation max sink, min / typ, p.6
    ipump=(162.0, 300.0, 600.0),    # uA, charge pump source, p.7
    vcap_off=(11.6, 13.0, 13.9),    # V, pump turn-off = gate drive, p.7
    uvlor=(5.8, 6.6, 7.7),          # V, VCAP UVLO release, p.7
    entdly=(75.0, 110.0),           # us, typ / max, p.7
    trev=(0.45, 0.75),              # us, p.7
    tfwd=(1.4, 2.6),                # us, p.7
    iq=(80.0, 130.0),               # uA, p.6
    ishdn=(0.9, 1.5),               # uA, p.6
    ien=(3.0, 5.0),                 # uA at 12 V, p.6
    icath=(1.7, 2.2),               # uA, CATHODE sink, typ of the 12 V row / highest max of the three rows, p.7
    en_ih_max=2.6, en_il_min=0.5,   # V, p.6
    por_rise_max=3.9, por_fall=(2.2, 2.8, 3.1),   # V, p.6
    abs_anode=(-65.0, 65.0),        # V, p.5
    abs_gate=15.0, abs_vcap=15.0,   # V to ANODE, p.5
    abs_ca=(-5.0, 75.0),            # V, CATHODE to ANODE, p.5
    vcap_min_uF=0.1, ciss_ratio=10.0,   # p.5, p.17
    vth_max_rule=2.5,               # V, "2-V to 2.5-V maximum", p.17
    vgs_rating_min=15.0,            # V, p.5, p.17
    vds_rec_max=60.0,               # V, "up to 60-V maximum", p.17
    crt=4.10 * 3.40,                # mm2, SOT-23-6 courtyard as used for U1002, state/footprints.json
)

# ---------------------------------------------------------------- inputs: system
V_FULL = 14.6            # V, pack at full charge, DECISIONS D-018
V_CUT_LFH = 8.0          # V, LF-H cut-off, D-018
V_CLAMP = 26.0           # V, bank TVS clamp (SMDJ16A), tvs_bat_smdj16a.md
I_LFH = 7.0              # A, LF-H protection, D-018
I_DOCK = 10.0            # A, dock port figure set for this study (port trip 9.35 to 10.72 A, port_switch.md 3)
I_DOCK_WORK = 7.0        # A, firmware and dock-pin working limit, port_switch.md 3a
I_CHG_LFH = 3.45         # A, LF-H maximum charge, D-018
I_CHG_LFH_STD = 2.25
I_CHG_266 = 6.6          # A, product 266 maximum charge, mixed_bank.md 0
I_LOAD = 8.27            # A, highest continuous load since D-022, mixed_bank.md 1.1
T_AIR = 70.0             # C, design air, PHASE1_FINDINGS F-30 (quoted in fuses_lowprofile.md 1)
RTH_BOARD = 60.0         # K/W, ASSUMED for a 5 x 6 mm FET on this board (datasheets: 41 and 50 K/W on 6.5 / 6 cm2 of 2 oz copper)
ENVELOPE = 22010.0       # mm2, envelope v5, CAD_SYNC.md line 337
PLACE_FACTOR = 1.75      # two_pack_a.md 1.5: hub module bounding box / courtyard sum
PLACE_FACTOR_HI = 2.0    # ASSUMED upper figure when five power nets at 7 to 15 A need their own copper

# ---------------------------------------------------------------- inputs: FETs
# r10 / r45: RDS(on) typ, max at 25 C in mohm. factor: RDS(on) multiplier against Tj [curve].
FETS = {
    "BSC014N06NS": dict(
        role="placeholder of the options study", lcsc="C113391", stock="29,816 (OPEN_PARTS.md, 30 Nov)", price=None,
        pkg="PG-TDSON-8 FL", crt=5.59 * 6.91, vds=60.0, vgs=20.0, vth=(2.1, 2.8, 3.3),
        r10=(1.2, 1.45), rlow=(6.0, 1.6, 2.2), ciss=(6500.0, 8125.0), qg=(89.0, 104.0),
        idss25=(0.5, 1.0), idss125=(10.0, 100.0), is_cont=None, is_pulse=1028.0,
        vsd1a=None, rth=None, tjmax=175.0,
        factor={25: 1.0, 85: 1.90 / 1.45, 100: 2.03 / 1.45, 125: 2.27 / 1.45},
        src="`bsc014n06ns.md` (p.5, p.6, p.9)"),
    "NTMFS5C670NL": dict(
        role="CHOSEN: all four charge diodes, discharge diodes of A1 / A2", lcsc="C179626",
        stock="9,695 (JLC assembly, live lookup 1 Dec)", price=0.39,
        pkg="DFN5 5 x 6 (SO-8FL)", crt=6.06 * 7.02, vds=60.0, vgs=20.0, vth=(1.2, None, 2.0),
        r10=(5.1, 6.1), rlow=(4.5, 7.0, 8.8), ciss=(1400.0, 1800.0), qg=(20.0, 26.0),
        idss25=(None, 10.0), idss125=(None, 250.0), is_cont=68.0, is_pulse=440.0,
        vsd1a=0.70, vsd10a=0.79, rth=41.0, tjmax=175.0, id_ta=17.0,
        factor={-50: 0.70, 0: 0.87, 25: 1.00, 50: 1.13, 75: 1.28, 100: 1.45, 125: 1.63, 150: 1.83, 175: 2.05},
        src="`refs/datasheets/ntmfs5c670nl.pdf` p.1, p.2 (text), p.3, p.4 (rendered); `ntmfs5c670nl.md`"),
    "BSC027N06LS5": dict(
        role="CHOSEN: discharge diodes of the two dock ports", lcsc="C2802513",
        stock="1,519 (JLC assembly, live lookup 1 Dec)", price=1.25,
        pkg="PG-TDSON-8", crt=5.59 * 6.91, vds=60.0, vgs=20.0, vth=(1.1, 1.7, 2.3),
        r10=(2.3, 2.7), rlow=(4.5, 3.1, 3.9), ciss=(3300.0, 4400.0), qg=(43.0, 54.0),
        idss25=(0.5, 1.0), idss125=(10.0, 100.0), is_cont=69.0, is_pulse=536.0,
        vsd1a=0.70, vsd10a=0.75, rth=50.0, tjmax=150.0, id_ta=23.0,
        factor={25: 1.0, 60: 3.15 / 2.7, 100: 3.75 / 2.7, 140: 4.6 / 2.7},
        src="`refs/datasheets/bsc027n06ls5.pdf` p.3, p.4, p.5 (text), p.8, p.9 (rendered); `bsc027n06ls5.md` (new)"),
    "CSD18534Q5A": dict(
        role="looked at, not chosen", lcsc="C115943", stock="63,906 (`ntmfs5c670nl.md` line 90, 28 Nov)", price=None,
        pkg="SON 5 x 6", crt=6.06 * 7.02, vds=60.0, vgs=20.0, vth=(1.5, 1.9, 2.3),
        r10=(7.8, 9.8), rlow=(4.5, 9.9, 12.4), ciss=(1360.0, 1770.0), qg=(17.0, 22.0),
        idss25=(None, 1.0), idss125=(None, None), is_cont=None, is_pulse=229.0,
        vsd1a=None, rth=50.0, tjmax=150.0, factor=None,
        src="`refs/datasheets/csd18534q5a.pdf` p.1, p.3 (text); `ntmfs5c670nl.md` line 90"),
}
# Qg maxima: NTMFS5C670NL gives a typical only (20 nC at 10 V, p.2): 26 nC = 1.3 x typ, ASSUMED.
# BSC027N06LS5: 43 nC typ at 0..10 V (sync FET figure, p.4); 54 nC = 43 x 30 / 24 (the 4.5 V max / typ ratio), ASSUMED.
# NTMFS5C670NL Ciss second figure 1800 pF = value at VDS 0 V read from Figure 7 (p.4) [curve]; no maximum is printed.

POSITIONS = [   # (position, FET, nominal current A, basis)
    ("Dd on A1 / A2 (discharge)", "NTMFS5C670NL", I_LFH, "LF-H 7 A protection"),
    ("Dd on dock 1 / 2 (discharge)", "BSC027N06LS5", I_DOCK, "10 A dock port"),
    ("Dc, LF-H being charged", "NTMFS5C670NL", I_CHG_LFH, "LF-H maximum charge"),
    ("Dc, product 266 being charged", "NTMFS5C670NL", I_CHG_266, "266 maximum charge"),
]


def window(i_nom):
    """TI guideline p.17: 20 mV / I <= RDS(on) <= 50 mV / I, in mohm."""
    return LM["vreg"][1] / i_nom, LM["vfull"][1] / i_nom


def window_verdict(fet, i_nom):
    """Applied as TI applies it in its own example on p.17 (DMT6007LFG 6.5 typ / 8.5 max against 6.67 to 16.67):
    the typ..max span at 25 C must overlap the window and the 25 C maximum must not be above the upper edge."""
    lo, hi = window(i_nom)
    typ, mx = FETS[fet]["r10"]
    if mx < lo:
        return "below (always regulating)", False
    if typ > hi:
        return "above (full conduction)", False
    if mx > hi:
        return "max above the upper edge", False
    return "inside", True


def tj_solve(fet, i, vreg_mv, rmax=True):
    f = FETS[fet]
    r25 = f["r10"][1 if rmax else 0]
    tj = T_AIR
    for _ in range(60):
        r = r25 * interp(f["factor"], tj)
        drop = max(vreg_mv, i * r)
        p = i * drop / 1000.0
        tj = T_AIR + p * RTH_BOARD
    return tj, r, drop, p


def drop_typ(fet, i):
    r = FETS[fet]["r10"][0]
    d = max(LM["vreg"][1], i * r)
    return d, i * d / 1000.0, ("regulating at 20 mV" if i * r < LM["vreg"][1] else
                              ("gate full on, I x R" if i * r <= LM["vfull"][1] else "full conduction, I x R"))


def gate_model(fet):
    """R(VGS) = R0 + k / (VGS - Vt), fitted to the two typical datasheet points (4.5 V and 10 V).
    Vt = middle of the datasheet threshold range. A MODEL, ASSUMED: only used to show where the gate sits."""
    f = FETS[fet]
    vt = f["vth"][1] if f["vth"][1] else (f["vth"][0] + f["vth"][2]) / 2.0
    vlow, rlow_typ, _ = f["rlow"]
    r10 = f["r10"][0]
    k = (rlow_typ - r10) / (1.0 / (vlow - vt) - 1.0 / (10.0 - vt))
    r0 = r10 - k / (10.0 - vt)
    return vt, k, r0


def overdrive(fet, i):
    vt, k, r0 = gate_model(fet)
    rreq = LM["vreg"][1] / i
    if rreq <= r0:
        return None
    return k / (rreq - r0)


L = []
A = L.append

# =================================================================== 0. header
A("# Pack isolation, class A1: closing the critic's findings on paper (D-024) (calculation and proposal only)")
A("")
A("Generated by `state/calcs/pack_isolation_a1.py`. Do not edit by hand. New file, 1 Dec 2026. Answers `state/CRITIC/2026-12-01_pack_isolation.md` "
  "(H1 to H4, M1 to M9) for the class recommended in `pack_isolation.md` section 3.1. **Nothing in `state/intent/`, `SPEC.md`, `requirements.json`, "
  "the netlist or any other calc is changed by this file.** [calc] = arithmetic here. [curve] = read from a rendered datasheet figure. "
  "ASSUMED = not on file. NOT ON FILE = searched in the repo and the datasheet, not found. Nothing is measured. "
  "The script stops with an error if a rule it relies on is broken; the checks are listed in section 9.")
A("")
A("Datasheet pages read for this file (text unless marked): LM74700-Q1 SNOSD17G p.5, 6, 7, 13, 14, 15, 17. BQ25756 SLUSEN5A p.6, 20, 22, 23, 24, 33 and the lines of p.7, 25, 26, 45 "
  "quoted below; other BQ25756 figures are taken from `bq25756.md` with its page. BQ25756EVM guide SLUUCT7D p.9. NTMFS5C670NL p.1, 2 (text), 3, 4 (rendered). "
  "BSC027N06LS5 Rev. 2.2 p.1, 3, 4, 5 (text), 8, 9 (rendered). CSD18534Q5A p.1, 3. Fuse, TVS, Schottky, capacitor and LM74502 figures: the repo notes named in each table. "
  "TI E2E pages could not be opened (HTTP 403), as the critic found; one search summary is quoted in 1.5 and marked as such.")
A("")

# =================================================================== 1. H3 the FET
A("## 1. H3: the diode FET")
A("")
A("### 1.1 The rules (LM74700-Q1 datasheet p.5, p.17) and the windows they give [calc]")
A("")
rules = [
    ("R1", "VDS rating: withstand the highest differential voltage including faults; \"up to 60-V maximum\" recommended (p.17)",
     "reversed pack against a %.1f V bus: %.1f V; against the %.0f V clamp: %.1f V (`battery_input_stage.md` 4.6)" % (V_FULL, 2 * V_FULL, V_CLAMP, V_FULL + V_CLAMP)),
    ("R2", "VGS rating 15 V minimum (p.5, p.17); gate drive up to %.1f V (p.7)" % LM["vcap_off"][2], "+/-20 V parts only"),
    ("R3", "continuous drain current above the largest continuous load (p.17)", "%.0f A (LF-H), %.0f A (dock)" % (I_LFH, I_DOCK)),
    ("R4", "body-diode current above the inrush current (p.17)", "inrush is set by the stage in front (0.42 to 0.81 A, `battery_input_stage.md` 4.7); the reversed-pack pulse is section 2"),
    ("R5", "20 mV / I <= RDS(on) <= 50 mV / I at nominal load (p.17)", "table below"),
    ("R6", "gate threshold \"2-V to 2.5-V maximum\" (p.17)", "Vth max <= %.1f V" % LM["vth_max_rule"]),
    ("R7", "VCAP >= 0.1 uF and >= 10 x Ciss (p.5, p.17)", "section 1.6"),
    ("R8", "thermal resistance against the loss (p.17)", "section 1.4"),
]
L += table(["Rule", "Datasheet text (short)", "On this board"], rules)
A("")
cur_list = [(I_CHG_LFH_STD, "LF-H standard charge"), (I_CHG_LFH, "LF-H maximum charge"), (I_CHG_266, "266 maximum charge"),
            (I_LFH, "LF-H discharge protection; dock working limit"), (I_DOCK, "dock port")]
wr = []
for i, what in cur_list:
    lo, hi = window(i)
    cells = ["%.2f A: %s" % (i, what), "%.2f to %.2f mohm" % (lo, hi)]
    for fn in ("BSC014N06NS", "NTMFS5C670NL", "BSC027N06LS5", "CSD18534Q5A"):
        v, ok = window_verdict(fn, i)
        cells.append(("**inside**" if ok else v))
    wr.append(cells)
L += table(["Nominal current", "R5 window", "BSC014N06NS 1.2 / 1.45", "NTMFS5C670NL 5.1 / 6.1", "BSC027N06LS5 2.3 / 2.7", "CSD18534Q5A 7.8 / 9.8"], wr)
A("")
lo7, hi7 = window(I_LFH)
lo10, hi10 = window(I_DOCK)
lo3, hi3 = window(I_CHG_LFH)
A("- RDS(on) figures are typ / max at 25 C and VGS 10 V (the controller drives %.1f to %.1f V, p.7). \"Inside\" is judged the way TI judges its own example on p.17 "
  "(DMT6007LFG, 6.5 typ / 8.5 max against a 6.67 to 16.67 mohm window): the typ-to-max span must reach into the window and the 25 C maximum must not be above its upper edge."
  % (LM["vcap_off"][0], LM["vcap_off"][2]))
A("- **No single part can be inside at %.2f A, %.0f A and %.0f A together**: the %.2f A window starts at %.2f mohm and the %.0f A window ends at %.2f mohm [calc]. "
  "A part for both %.0f A and %.0f A would need %.2f to %.2f mohm maximum; the nearest real part, onsemi NTMFS5C646NL, is not stocked at JLC under onsemi's name "
  "(only second-source copies, 37 to 99 pieces, live lookup 1 Dec), and CSD18533Q5A (C130170, 1,203 in stock, listing 4.7 / 5.9 mohm, datasheet not read) is above %.2f mohm at its maximum."
  % (I_CHG_LFH, I_LFH, I_DOCK, I_CHG_LFH, lo3, I_DOCK, hi10, I_LFH, I_DOCK, lo7, hi10, hi10))
A("- Missing the window on the low side is the benign side (the diode always regulates at 20 mV; less loss; reversal is detected at a higher current). "
  "Missing it on the high side means full conduction mode (gate tied to VCAP, p.15) and I2R loss; it is a defined mode, not a fault.")
A("")

A("### 1.2 Candidates, every rule [calc]")
A("")
cand_rows = []
for fn in ("BSC014N06NS", "NTMFS5C670NL", "BSC027N06LS5", "CSD18534Q5A"):
    f = FETS[fn]
    vth_ok = f["vth"][2] <= LM["vth_max_rule"]
    ciss10 = LM["ciss_ratio"] * f["ciss"][1] / 1000.0
    st = 2 * V_FULL / f["vds"]
    cl = (V_FULL + V_CLAMP) / f["vds"]
    cand_rows.append([
        "**%s**" % fn if "CHOSEN" in f["role"] else fn, f["pkg"], "%s, %s" % (f["lcsc"], f["stock"]),
        "%.0f V: %.0f %% / %.0f %%" % (f["vds"], st * 100, cl * 100),
        "+/-%.0f V" % f["vgs"],
        "%.1f V: %s" % (f["vth"][2], "ok" if vth_ok else "**FAILS R6**"),
        "%.2f / %.2f" % f["r10"],
        "%.0f / %.0f pF: %.0f nF" % (f["ciss"][0], f["ciss"][1], ciss10),
        ("%s / %s uA" % ("%.1f" % f["idss25"][0] if f["idss25"][0] is not None else "not given", "%.0f" % f["idss25"][1])),
        ("%.0f A" % f["is_pulse"]),
        f["src"],
    ])
L += table(["Part", "Package", "LCSC, stock", "R1: rating, share at 29.2 / 40.6 V", "R2", "R6: Vth max", "RDS(on) 10 V typ / max, mohm",
            "Ciss typ / max: 10 x Ciss max (R7)", "IDSS 25 C typ / max at 60 V (48 V for the CSD)", "Pulse current", "Source"], cand_rows)
A("")
A("- NTMFS5C670NL: its footprint is already checked in the project (`copper-lcsc:DFN-5_L6.1-W5.1-P1.27-BL`, PASS in `state/footprints.md` line 57, drawn for the boost that D-022 removed), "
  "its datasheet and note are on file, it is the cheapest (%.2f USD) and the best stocked. Height 1.10 mm maximum (`ntmfs5c670nl.md` section 1)." % FETS["NTMFS5C670NL"]["price"])
A("- BSC027N06LS5: PG-TDSON-8, the package of Q302 and of the charger FETs; height 1.20 mm maximum (p.10). New note `state/datasheets/bsc027n06ls5.md`, PDF fetched to `refs/datasheets/bsc027n06ls5.pdf`. "
  "Whether it can share the adjusted BSC014N06NS footprint (that one is the fused-lead variant) is NOT checked.")
A("- BSC014N06NS, the options study's placeholder, breaks R5 at every current and R6 (3.3 V against 2.5 V), as the critic said. CSD18534Q5A meets R6 but is above the %.0f A window." % I_LFH)
A("")

A("### 1.3 Assignment (each row is asserted by the script)")
A("")
arow = []
for pos, fn, i, basis in POSITIONS:
    lo, hi = window(i)
    v, ok = window_verdict(fn, i)
    f = FETS[fn]
    check("R5 window: %s, %s at %.2f A" % (pos, fn, i), ok, "%.2f / %.2f mohm against %.2f to %.2f" % (f["r10"][0], f["r10"][1], lo, hi))
    check("R6 Vth max <= 2.5 V: %s" % fn, f["vth"][2] <= LM["vth_max_rule"], "%.1f V" % f["vth"][2])
    check("R2 VGS rating >= 15 V: %s" % fn, f["vgs"] >= LM["vgs_rating_min"])
    check("R1 VDS: %s at the 26 V clamp inside 80 %% of rating" % fn, (V_FULL + V_CLAMP) <= 0.8 * f["vds"] and f["vds"] <= LM["vds_rec_max"],
          "%.1f V of %.0f V" % (V_FULL + V_CLAMP, f["vds"]))
    check("R3 continuous current at TA 25 C above the load: %s" % fn, f["id_ta"] >= i, "%.0f A against %.2f A" % (f["id_ta"], i))
    arow.append([pos, fn, "%.2f A (%s)" % (i, basis), "%.2f to %.2f" % (lo, hi), "%.1f / %.1f" % f["r10"], "%.0f to %.0f mV" % (i * f["r10"][0], i * f["r10"][1]), v])
L += table(["Position", "FET", "Nominal current", "Window, mohm", "RDS(on) typ / max, mohm", "I x R at 25 C", "R5"], arow)
A("")
v670_10, ok670_10 = window_verdict("NTMFS5C670NL", I_DOCK)
v027_7, ok027_7 = window_verdict("BSC027N06LS5", I_DOCK_WORK)
A("- **Chosen: NTMFS5C670NLT1G (C179626) in six positions, BSC027N06LS5ATMA1 (C2802513) in the two dock discharge positions.**")
A("- One part number instead of two is possible if the dock's working limit stays %.0f A (`port_switch.md` 3a): the NTMFS5C670NL is inside at %.0f A; at the %.0f A trip level it is \"%s\" "
  "(%.0f to %.0f mV at 25 C), which only costs loss (1.4). The other way round, the BSC027N06LS5 at %.0f A is \"%s\" by %.0f %% of the lower edge. The assignment above is the one in which every position is inside."
  % (I_DOCK_WORK, I_DOCK_WORK, I_DOCK, v670_10, I_DOCK * 5.1, I_DOCK * 6.1, I_DOCK_WORK, v027_7, (lo7 - FETS["BSC027N06LS5"]["r10"][1]) / lo7 * 100))
A("- Controller package: **LM74700QDBVRQ1 (SOT-23-6, C2941042)**, the orderable already used for U1002: 6,295 in stock on 28 Nov (`state/stock/ic_stock_2026-11-28.md`), "
  "against 42 for the 8-pin LM74700QDDFRQ1 (C3236229, live lookup 1 Dec), which is too few to rely on for eight positions. At %.1f V the 0.95 mm pitch between VCAP / GND and GATE / CATHODE is the same exposure U1002 already has (answers L3)." % V_FULL)
A("")

A("### 1.4 Forward drop, loss and junction temperature [calc]")
A("")
A("Typical column: 20 mV regulation, typical RDS(on) at 25 C. Worst column: 29 mV regulation, maximum RDS(on) at the junction temperature it settles at in %.0f C air on %.0f K/W "
  "(ASSUMED for this board; the datasheets give 41 and 50 K/W on 6.5 and 6 cm2 of 70 um copper). RDS(on) against temperature: NTMFS5C670NL Figure 5 (p.3), BSC027N06LS5 Diagram 9 (p.8) [curve]." % (T_AIR, RTH_BOARD))
A("")
lrows = []
tj_store = {}
for fn in ("NTMFS5C670NL", "BSC027N06LS5"):
    for i in (0.05, 1.0, 7.0, 10.0):
        d, p, mode = drop_typ(fn, i)
        tj, r, dw, pw = tj_solve(fn, i, LM["vreg"][2])
        tj_store[(fn, i)] = (tj, pw)
        lrows.append([fn, "%.2f A" % i, "%.1f mV" % d, "%.0f mW" % (p * 1000) if p >= 0.001 else "%.2f mW" % (p * 1000), mode,
                      "%.1f mV" % dw, "%.0f mW" % (pw * 1000) if pw >= 0.001 else "%.2f mW" % (pw * 1000), "%.0f C" % tj])
L += table(["FET", "Current", "Drop, typ", "Loss, typ", "Mode (typ)", "Drop, worst", "Loss, worst", "Tj, worst"], lrows)
A("")
for fn in ("NTMFS5C670NL", "BSC027N06LS5"):
    for i in (7.0, 10.0):
        tj, pw = tj_store[(fn, i)]
        check("R8 junction 20 C under its maximum: %s at %.0f A in %.0f C air" % (fn, i, T_AIR), tj <= FETS[fn]["tjmax"] - 20.0, "%.0f C of %.0f C" % (tj, FETS[fn]["tjmax"]))
p670_7 = tj_store[("NTMFS5C670NL", 7.0)]
p670_10 = tj_store[("NTMFS5C670NL", 10.0)]
p027_10 = tj_store[("BSC027N06LS5", 10.0)]
p027_7 = tj_store[("BSC027N06LS5", 7.0)]
A("- At %.0f A the NTMFS5C670NL loses %.0f mW typical and %.0f mW worst (the options study assumed 140 / 203 mW with the placeholder). The dock part at %.0f A: %.0f mW worst. "
  "If the NTMFS5C670NL were also used on the docks it would lose %.0f mW at %.0f A worst and sit at %.0f C: allowed, hotter."
  % (I_LFH, drop_typ("NTMFS5C670NL", 7.0)[1] * 1000, p670_7[1] * 1000, I_DOCK, p027_10[1] * 1000, p670_10[1] * 1000, I_DOCK, p670_10[0]))
A("- Charge side at %.2f A: %.0f mV, %.0f mW typical. The pack ends its charge %.0f to %.0f mV under the charger's target (%.2f to %.2f %% of 14.205 V), as the options study said."
  % (I_CHG_LFH, drop_typ("NTMFS5C670NL", I_CHG_LFH)[0], drop_typ("NTMFS5C670NL", I_CHG_LFH)[1] * 1000, LM["vreg"][0], LM["vreg"][2], LM["vreg"][0] / 142.05, LM["vreg"][2] / 142.05))
A("")

A("### 1.5 Does it regulate or chatter at light load?")
A("")
grow = []
for fn in ("BSC014N06NS", "NTMFS5C670NL", "BSC027N06LS5"):
    f = FETS[fn]
    vlow, rl, _ = f["rlow"]
    i45 = LM["vreg"][1] / rl
    cells = [fn, "%.1f A (RDS(on) %.1f mohm at %.1f V)" % (i45, rl, vlow)]
    if fn == "BSC014N06NS":
        cells += ["no 4.5 V figure (not a logic-level part)", "-", "-"]
    else:
        vt, k, r0 = gate_model(fn)
        cells += ["%.2f V" % overdrive(fn, 1.0), "%.3f V" % overdrive(fn, 0.05), "%.4f V" % overdrive(fn, 0.0013)]
    irev = -LM["vrev"][0] / f["r10"][0]
    cells += ["%.1f A, %.1f uC" % (irev, irev * LM["trev"][1])]
    grow.append(cells)
L += table(["FET", "Regulation holds the gate at or above the low-VGS datasheet point down to", "Gate above threshold at 1 A [model]", "at 0.05 A [model]", "at 1.3 mA [model]",
            "Reverse current to trip the fast comparator (-17 mV), charge in 0.75 us"], grow)
A("")
i45_670 = LM["vreg"][1] / FETS["NTMFS5C670NL"]["rlow"][1]
A("- In regulation the controller sets the FET to 20 mV / I. At 0.05 A that is %.0f mohm and at 1.3 mA %.0f ohm: **no power FET offers that anywhere but at its threshold.** "
  "So the datasheet's advice (\"operate the MOSFET close to 4.5-V VGS\" at light load, p.17) cannot be met at idle currents by choosing a FET; the choice only moves the point: "
  "the NTMFS5C670NL keeps the gate at 4.5 V or more down to %.1f A, the placeholder only above %.1f A. [model] columns: R = R0 + k / (VGS - Vt) fitted to the two typical datasheet points, Vt = middle of the threshold range: ASSUMED, an indication."
  % (LM["vreg"][1] / 0.05, LM["vreg"][1] / 1.3, i45_670, LM["vreg"][1] / FETS["BSC014N06NS"]["rlow"][1]))
A("- **Dd at night: closed by design.** With EN low the controller is in shutdown (p.15): the regulation loop does not run, so it cannot chatter; the body diode carries the idle current and still blocks reverse (1.7, section 7).")
A("- **Dd with the loads on and Dc in taper: not provable on paper.** The gate sits a few tens of millivolts above threshold below about 1 A [model]. Whether the loop is stable there depends on the FET's gain and the capacitance on the cathode. "
  "A search summary of TI's E2E FAQ (\"gate voltage oscillates at light load or no load\", page not opened, HTTP 403, NOT VERIFIED) says about 100 uA of load on the cathode keeps the LM74700 gate steady and that capacitance with ESR helps. "
  "On this board the Dd cathode (BAT_BANK) always carries the board's own 0.3 to 1.3 mA, and the Dc cathode (PKn) carries the stage's 68.6 uA (`battery_input_stage.md` 4.8). **Bench T12 decides.**")
A("- Bound on the effect if it does hunt: the diode moves between \"on\" (under 20 mV) and \"body diode\" (%.2f V at 0.05 A, %.2f V at 1 A at 25 C, NTMFS5C670NL Figure 10 [curve, the 0.05 A point extrapolated at 60 to 90 mV per decade]). "
  "It cannot conduct backwards in either state. Provision in the netlist proposal: a 0 ohm position in each gate line and a test point on each gate (section 6)."
  % (0.70 - 0.075 * math.log10(1 / 0.05), 0.70))
A("")

A("### 1.6 Gate drive against the charge pump, and the VCAP capacitor [calc]")
A("")
C_VCAP = 0.47       # uF nominal, 50 V X7R 0603: the value already used for C301
TOL, TC = 0.90, 0.85
BIAS = 0.38         # the only DC-bias figure on file: CL31B106KBHNNNE keeps 3.8 of 10 uF at 14.6 V (B01_charger.yaml C122). Used as a pessimistic stand-in.
c_eff_min = C_VCAP * TOL * TC * BIAS
c_eff_022 = 0.22 * TOL * TC * BIAS
ciss_worst = max(FETS["NTMFS5C670NL"]["ciss"][1], FETS["BSC027N06LS5"]["ciss"][1]) / 1e6   # uF
check("R7 VCAP effective >= 0.1 uF after tolerance, temperature and bias", c_eff_min >= LM["vcap_min_uF"], "%.3f uF" % c_eff_min)
check("R7 VCAP effective >= 10 x Ciss (largest of the two FETs)", c_eff_min >= LM["ciss_ratio"] * ciss_worst, "%.3f uF against %.3f uF" % (c_eff_min, 10 * ciss_worst))
t_wake_typ = LM["entdly"][0] / 1000 + C_VCAP * LM["uvlor"][1] / LM["ipump"][1] * 1000        # ms
t_wake_max = LM["entdly"][1] / 1000 + C_VCAP * 1.1 * LM["uvlor"][2] / LM["ipump"][0] * 1000
grows = []
for fn in ("NTMFS5C670NL", "BSC027N06LS5"):
    f = FETS[fn]
    ton_t = LM["tfwd"][0] + f["qg"][0] / LM["isrc"][1]          # us: nC / mA = us
    ton_w = LM["tfwd"][1] + f["qg"][1] / LM["isrc"][0]
    droop = f["qg"][1] / (c_eff_min * 1000.0)                   # V: nC / nF
    grows.append([fn, "%.0f / %.0f nC" % f["qg"], "%.1f / %.1f us" % (ton_t, ton_w), "%.2f V" % droop,
                  "%.2f / %.2f us" % LM["trev"], "%.0f nA against %.0f uA" % (100, LM["ipump"][0])])
L += table(["FET", "Gate charge to 10 V, typ / worst (ASSUMED maxima, see script)", "Turn-on after a load step: comparator delay + Qg / (11 mA typ, 3 mA min)",
            "VCAP droop per turn-on, worst (Qg / smallest VCAP)", "Turn-off on reversal (p.7)", "Gate leakage (IGSS max) against the pump's minimum"], grows)
A("")
A("- **VCAP: %.2f uF 50 V X7R 0603** (the value of C301). Smallest effective value %.3f uF = %.2f x %.2f (tolerance) x %.2f (X7R over temperature) x %.2f (DC bias) [calc]. "
  "The bias factor is the only one on file, for a much denser part (10 uF 50 V 1206 keeps 3.8 uF at 14.6 V, `B01_charger.yaml` C122): used as a pessimistic stand-in, ASSUMED; the real 0603 curve is NOT ON FILE. "
  "Needed: 0.1 uF (p.5) and 10 x Ciss = %.3f uF. A 0.22 uF part would give %.3f uF on the same factors: under 0.1 uF, so not chosen; the options study's 0.1 uF would give %.3f uF."
  % (C_VCAP, c_eff_min, C_VCAP, TOL, TC, BIAS, 10 * ciss_worst, c_eff_022, 0.1 * TOL * TC * BIAS))
A("- Wake-up from shutdown (EN low to high, pump starting from empty): %.1f ms typical, %.1f ms worst [calc: 75 / 110 us + C x V(UVLO release) / I(pump), equation 1 p.13, with 6.6 V and 300 uA typical, 7.7 V and 162 uA worst, C +10 %%]. "
  "Until then the body diode carries the current: at %.2f A that is about %.1f W for %.0f ms. **Firmware rule: no load is switched on until 30 ms after LOAD_EN.** The load switch itself needs 4.84 ms before its gate moves (`lm74502.md` line 130)."
  % (t_wake_typ, t_wake_max, I_LOAD, I_LOAD * (0.70 + 0.09 * math.log10(I_LOAD)), math.ceil(t_wake_max)))
A("")

A("### 1.7 EN gating and the body diode [calc]")
A("")
A("Dd: EN to VLOAD through 10 k (VLOAD is 0 V with the loads off and at least 7.65 V with them on, `low_voltage.md` section 1; thresholds: low below %.1f V, high above %.1f V, p.6; EN sink 5 uA x 10 k = 50 mV). "
  "Dc: EN to its own ANODE (CHG_BUS), so it is on whenever the charger rail is up and unpowered at night." % (LM["en_il_min"], LM["en_ih_max"]))
A("")
brow = []
for i, where in ((0.0013, "night, worst idle"), (0.05, "MCU awake, radios"), (1.0, "not expected with EN low"), (7.0, "only if EN gating failed"), (10.0, "only if EN gating failed")):
    if i >= 1.0:
        v = 0.70 + 0.09 * math.log10(i)
        vtxt = "%.2f V [curve]" % v
        p = i * v
    else:
        lo_v = 0.70 - 0.09 * math.log10(1.0 / i)
        hi_v = 0.70 - 0.06 * math.log10(1.0 / i)
        vtxt = "%.2f to %.2f V [curve, extrapolated]" % (lo_v, hi_v)
        p = i * hi_v
    brow.append(["%.4g A" % i, where, vtxt, ("%.2f mW" % (p * 1000) if p < 0.1 else "%.2f W" % p)])
L += table(["Current in the body diode (EN low)", "When", "Drop at 25 C, NTMFS5C670NL Figure 10", "Loss"], brow)
A("")
vbd_idle = (0.70 - 0.09 * 3, 0.70 - 0.06 * 3)
A("- At idle the loss is under a milliwatt. The cost is the drop: the always-on supply sees %.2f to %.2f V less at 1 mA and 25 C (less when hot: the 125 C curve is about 0.18 V lower). "
  "`low_voltage.md` 3.3 puts that supply's turn-off anywhere up to 7.93 V and its restart up to 8.49 V at the bus: with the body diode in the way those become %.2f and %.2f V at the pack, against the pack's %.1f V cut-off. "
  "**The always-on rail can therefore drop out up to %.2f V before the pack does.** Firmware opens the loads at 11.0 V, so this is the deep-discharge corner only; it is the price of gating (section 7 for the alternative)."
  % (vbd_idle[0], vbd_idle[1], 7.93 + vbd_idle[1], 8.49 + vbd_idle[1], V_CUT_LFH, 7.93 + vbd_idle[1] - V_CUT_LFH))
A("")

# =================================================================== 2. H2 reversed pack
A("## 2. H2: a reversed A pack inside the D-017 windows, with the diodes behind the stage")
A("")
A("Recommended form: the D-017 stage unchanged, its bus-side node renamed PKn, then Dd (source PKn, drain BAT_BANK) and Dc (source CHG_BUS, drain PKn). "
  "Windows (`DECISIONS.md` D-017; `battery_input_stage.md` section 5): (a) up to 2.0 s after any plug has left a live bus (2.2 to 2.8 s from the clamp); (b) loop pins mating more than 0.14 to 0.19 s before the power pins; "
  "(c) a power terminal open while the loop stays closed, no time limit. In each, U301 is enabled and its supply VS (BATA_F) is positive when the reversed pack lands.")
A("")
A("### 2.1 What keeps the stage alive with no pack: only the charger [calc]")
A("")
U301_IQ = (45.0, 65.0)       # uA, lm74502.md p.5
EN_NET = 21.2                # uA, battery_input_stage.md 4.8
C_PK = 1.0                   # uF, proposed capacitor on PKn (Dd ANODE >= 22 nF, Dc CATHODE >= 0.1 uF)
C_BATAF = 0.1                # uF, C302
POR_FALL_MIN = 2.2           # V, LM74502 POR falling minimum (lm74502.md section 5, p.5; same figure as the LM74700)
t_decay = (C_PK * 1.1 + C_BATAF * 1.1) * (V_FULL - POR_FALL_MIN) / (U301_IQ[0] + EN_NET)     # uF*V/uA = s
leak_dd = FETS["NTMFS5C670NL"]["idss25"][1]
check("night: Dd leakage (25 C maximum) cannot run U301", leak_dd < U301_IQ[0], "%.0f uA against %.0f uA" % (leak_dd, U301_IQ[0]))
A("- Under A1 nothing but Dc can feed PKn from the board: Dd blocks BAT_BANK, and the bypass (Q303, R303) now takes its feed from PKn. So the three windows need the charger rail to be up.")
A("- **Charger rail dead (night, or the PV plug out): window (a) closes by itself in about %.2f s** instead of 2.0 s [calc: (%.1f + %.1f uF, +10 %%) x (%.1f - %.1f V) / (%.0f + %.1f uA); constant current ASSUMED], "
  "when BATA_F falls through U301's power-on-reset. **Windows (b) and (c) do not exist**: U301 needs %.0f uA to run and the only source is the leakage of the blocking Dd, %.0f uA maximum at 25 C and 60 V "
  "(typical about 0.1 to 0.2 uA at 85 C and 10 V, Figure 6 p.3 [curve]; the 125 C maximum is %.0f uA, so this is not guaranteed by maxima above 25 C). A reversed pack then meets the \"dead bus\" case of D-017, which bench test B1 covers."
  % (t_decay, C_PK, C_BATAF, V_FULL, POR_FALL_MIN, U301_IQ[0], EN_NET, U301_IQ[0], leak_dd, FETS["NTMFS5C670NL"]["idss125"][1]))
A("- Today the windows exist whenever any other pack is connected, day and night. **Gain: with the PV plug out, an A pack can be changed with no window at all.**")
A("- The other packs cannot feed the fault in any window (Dd). Dd on the reversed pack: table 2.4.")
A("")

A("### 2.2 Charger rail up (daylight): what the reversed pack does [calc on the assumptions named]")
A("")
V_CHG_MAX = 14.316           # V, absorb, top of tolerance, charger_bq25756.md section 1
C_CHG = 231e-6               # F, 196 uF nominal at +20 % / +10 % (critic H1; B01_charger.yaml C122..C138)
R_PATH = (16.2, 41.5)        # mohm, pack terminals to the bank node incl. leads, fuse, stage (two_pack_a.md lines 34 to 40)
R_Q302 = 1.45                # mohm, bsc014n06ns.md p.5
R_DC = FETS["NTMFS5C670NL"]["r10"][0]
R_JP101 = 1.0                # mohm, B01_charger.yaml JP101
R_SNS = 5.0                  # mohm, R102
ESR = 30.0                   # mohm max per 35SVPF39M, bulk_caps.md B1
esr_eff = 1.0 / (1.0 / (ESR / 2) + 1.0 / (ESR / 2 + R_SNS))      # two polymers on each side of R102
VBE_TRIP = 0.9               # V, Q304 acts when the source node is below about -0.9 V, battery_input_stage.md 4.4
QG_STAGE = 107.0 + 104.0     # nC max, SQJA36EP (sqja36ep.txt line 106) + BSC014N06NS (bsc014n06ns.md line 54)
IC_Q304 = 50.0               # mA, ASSUMED: 1.3 mA base pulse (battery_input_stage.md 4.4) x hFE 60 min at 50 mA (mmbt3904l.md line 38) = 78 mA, taken as 50
t_off = 0.035 + QG_STAGE / IC_Q304      # us
VSD_CHG = (0.9, 1.1)         # V, BSC070N10LS5 body diode at 40 A typ / max (bsc070n10ls5.md line 54)
I2T_FUSE = 102.0             # A2s, 0891010 typical melting I2t (fuses_lowprofile.md section 2)


def event(r_pack, r_path, esr):
    r_int = esr + R_JP101 + R_DC
    r_a = r_int + R_Q302
    r_b = r_path + r_pack - R_Q302
    r_tot = r_a + r_b
    i0 = (V_CHG_MAX + V_FULL) / (r_tot / 1000.0)
    tau = r_tot / 1000.0 * C_CHG * 1e6                       # us
    a = r_a / r_tot
    node0 = V_CHG_MAX - (V_CHG_MAX + V_FULL) * a
    vc_star = (V_FULL * a - VBE_TRIP) / (1.0 - a)
    t_star = 0.0 if vc_star >= V_CHG_MAX else tau * math.log((V_CHG_MAX + V_FULL) / (vc_star + V_FULL))
    vc_end = (V_CHG_MAX + V_FULL) * math.exp(-(t_star + t_off) / tau) - V_FULL
    i2t = i0 ** 2 * (t_star + t_off) * 1e-6                  # bound: peak current for the whole event
    return dict(r_tot=r_tot, i0=i0, tau=tau, node0=node0, vc_star=vc_star, t_star=t_star, vc_end=vc_end, i2t=i2t,
                t_total=t_star + t_off, i_r102=i0 * (ESR / 2) / (ESR + R_SNS) if esr else i0 * 0.5)


EV = [("bound: zero-ohm pack, shortest leads, capacitor ESR 0", event(0.0, R_PATH[0], 0.0)),
      ("30 mohm pack (ASSUMED low end for an LF-H), shortest leads, ESR at its maximum", event(30.0, R_PATH[0], esr_eff)),
      ("50 mohm pack (the repo's indication), longest leads, ESR at its maximum", event(50.0, R_PATH[1], esr_eff))]
erow = []
for name, e in EV:
    rail = max(e["vc_end"], -2 * VSD_CHG[1])
    erow.append([name, "%.0f mohm" % e["r_tot"], "%.0f A" % e["i0"], "%.0f us" % e["tau"], "%+.1f V" % e["node0"],
                 "%.1f us" % e["t_star"], "%.1f us" % e["t_total"], "%+.1f V" % rail, "%.2f A2s (%.1f %% of %.0f)" % (e["i2t"], e["i2t"] / I2T_FUSE * 100, I2T_FUSE)])
L += table(["Case", "Loop resistance", "Peak current", "Time constant with %.0f uF" % (C_CHG * 1e6), "Stage source node at the first instant",
            "Source node reaches -%.1f V after" % VBE_TRIP, "Stage open after (+ %.1f us turn-off)" % t_off, "CHG_BUS at that moment",
            "I2t of the event (bound) against the fuse"], erow)
A("")
for name, e in EV:
    check("reversed-pack event does not melt F301 (%s)" % name.split(":")[0].split(",")[0], e["i2t"] < 0.5 * I2T_FUSE, "%.2f A2s" % e["i2t"])
e_b, e_30, e_50 = EV[0][1], EV[1][1], EV[2][1]
r_need = (V_CHG_MAX + V_FULL) / FETS["NTMFS5C670NL"]["is_pulse"] * 1000
A("- Sequence: the reversed pack lands on closed FETs; the only stiff source behind them is the charger's %.0f uF, which discharges into the pack through Dc (forward) in tens of microseconds; "
  "the stage's source node then goes negative, the discrete gate clamp of D-017 (Q304, acts below about -%.1f V) shorts the gates and U301 loses its supply; the stage opens. "
  "After that the reversed pack sits behind an open stage (D-017 case 1 / 2, already analysed there)." % (C_CHG * 1e6, VBE_TRIP))
A("- **Calculated:** currents, time constants and the moment the source node passes -%.1f V, from the resistances on file. **ASSUMED:** the clamp's turn-off time (%.1f us = %.0f nC of gate charge at %.0f mA, plus 35 ns rise), "
  "that U301 does not hold the gate up once VS is negative (the reason Q304 exists, bench B2), pack resistance, no inductance (leads slow the edge and add ringing; `battery_input_stage.md` 4.9 has no inductance figure either)."
  % (VBE_TRIP, t_off, QG_STAGE, IC_Q304))
A("- The fuse does not open (the event is under %.0f %% of its melting I2t): **the fault clears by the stage, not by the fuse.**" % (max(e["i2t"] for _, e in EV) / I2T_FUSE * 100 + 1))
A("- Peak current against pulse ratings: Dc (NTMFS5C670NL) %.0f A for 10 us (p.1), Q301 600 A, Q302 1028 A, charger FETs 318 A (repo notes). The zero-ohm bound (%.0f A) is above all of them; "
  "the Dc rating is kept only if pack + leads + board come to %.0f mohm or more, i.e. with the repo's 50 mohm indication (%.0f A) but not with a 30 mohm pack on short leads (%.0f A). **LF-H internal resistance is NOT ON FILE.**"
  % (FETS["NTMFS5C670NL"]["is_pulse"], e_b["i0"], r_need, e_50["i0"], e_30["i0"]))
A("")
A("### 2.3 The same event on today's circuit, for comparison [calc]")
A("")
trow = []
for name, rg, rr in (("both paths at the bound (16.2 mohm, zero-ohm packs)", R_PATH[0], R_PATH[0]),
                     ("good pack on the long path, reversed on the short one", R_PATH[1], R_PATH[0]),
                     ("good pack on the short path, reversed on the long one", R_PATH[0], R_PATH[1]),
                     ("50 mohm packs, both on the short path", R_PATH[0] + 50, R_PATH[0] + 50)):
    i = 2 * V_FULL / ((rg + rr) / 1000)
    vbus = V_FULL * (rr - rg) / (rr + rg)
    t = I2T_FUSE / i ** 2 * 1000
    trow.append([name, "%.0f A" % i, "%+.1f V" % vbus, "%.2f ms" % t])
L += table(["Today: A1 good, A2 reversed inside a window", "Loop current", "Bank bus (charger, loads, MCU supply) during the fault", "Until a fuse melts (%.0f A2s)" % I2T_FUSE], trow)
A("")
A("- Today the bus is dragged to between about -6 and +6 V for 0.1 to 2 ms with the charger, the INA228 and every load on it, and only D302 (a 1 A Schottky, IFSM 50 A) to hold it. "
  "**So the charger is already exposed in a window event; A1 does not create that exposure, it shortens it from milliseconds to tens of microseconds and removes it altogether when the charger rail is down.** "
  "The critic's \"two fuses blow\" is right for today; \"the charger has been taken below its limits\" applies to both circuits.")
A("")

A("### 2.4 Pin by pin in the daylight event [calc]")
A("")
rail_min = -2 * VSD_CHG[1]                                   # floor: the charger's two FET body diodes
rails = [max(e["vc_end"], rail_min) for _, e in EV]          # CHG_BUS when the stage opens, per case
ca_dd = V_FULL + V_CLAMP
en_hi_lim = LM["abs_anode"][1] + (-V_FULL)
prow = []
p_ok = []


def pin(part, pinname, worst, limit, ok, note, verdict=None):
    prow.append([part, pinname, worst, limit, verdict or ("inside" if ok else "**EXCEEDED**"), note])
    return ok


p_ok.append(pin("Dd LM74700 (reversed pack)", "ANODE (PKn)", "%.1f V" % -V_FULL, "%.0f V" % LM["abs_anode"][0], -V_FULL >= LM["abs_anode"][0], "p.5; PKn is behind the stage, so the plug-edge ringing of `battery_input_stage.md` 4.9 does not reach it"))
p_ok.append(pin("Dd LM74700", "CATHODE to ANODE", "%.1f V (%.1f V with the bank at the clamp)" % (2 * V_FULL, ca_dd), "%.0f V" % LM["abs_ca"][1], ca_dd <= LM["abs_ca"][1], "p.5"))
p_ok.append(pin("Dd LM74700", "EN (VLOAD through 10 k)", "0 to %.0f V with ANODE at %.1f V" % (V_CLAMP, -V_FULL), "V(ANODE) to %.1f V" % en_hi_lim, V_CLAMP <= en_hi_lim, "p.5, row for V(ANODE) <= 0"))
p_ok.append(pin("Dd FET", "VDS", "%.1f V (%.1f V at the clamp)" % (2 * V_FULL, ca_dd), "60 V", ca_dd <= 0.8 * 60, "%.0f %% / %.0f %% of rating" % (2 * V_FULL / 0.6, ca_dd / 0.6)))
p_ok.append(pin("Dc LM74700", "ANODE (CHG_BUS)", "about %.1f V" % rail_min, "%.0f V" % LM["abs_anode"][0], rail_min >= LM["abs_anode"][0], "held by the charger FETs' body diodes"))
dc_ca = -FETS["NTMFS5C670NL"]["vsd10a"] - 1.2    # ASSUMED: 1.2 V more than the 10 A point at several hundred amps
p_ok.append(pin("Dc LM74700", "CATHODE to ANODE", "about %.1f V (body diode of Dc)" % dc_ca, "%.0f V" % LM["abs_ca"][0], dc_ca >= LM["abs_ca"][0], "Figure 10 ends near 30 A; the drop at 200 to 500 A is NOT ON FILE, %.1f V ASSUMED" % -dc_ca))
for ok_ in p_ok:
    pass
check("LM74700 pins and the Dd FET stay inside their ratings in the reversed-pack event", all(p_ok))
bq = []
bq.append(pin("BQ25756", "SRN, SRP (CHG_BAT / CHG_OUT behind 10 ohm)", "about %.1f to %.1f V for %.0f to %.0f us" % (max(rails), min(rails), e_b["t_total"], e_50["t_total"]),
              "-0.3 V", max(rails) >= -0.3, "`bq25756.md` section 3 (p.6, read). No time allowance is given for these pins"))
sr_diff = e_50["i_r102"] * R_SNS / 1000
bq.append(pin("BQ25756", "SRP to SRN", "%.2f V at the pins' source (%.0f A of the pulse comes from the two capacitors behind R102)" % (sr_diff, e_50["i_r102"]),
              "0.3 V", sr_diff <= 0.3, "50 mohm case; filtered by 2 x 10 ohm and 470 nF (9.4 us)"))
fb = rail_min * 32.0 / (249.0 + 32.0)
bq.append(pin("BQ25756", "FB (behind 249 k)", "%.2f V" % fb, "-0.3 V", fb >= -0.3, "divider 249 k / 32 k; 8 uA at most"))
bq.append(pin("BQ25756", "SW2", "about %.1f V" % -VSD_CHG[1], "-2 V", -VSD_CHG[1] >= -2.0, "one body diode above ground"))
bq.append(pin("C127, C137, C128, C138", "reverse voltage on the polymers", "about %.1f to %.1f V for microseconds" % (max(rails), min(rails)), "NOT ON FILE", False, "`bulk_caps.md` gives no reverse rating", verdict="not shown"))
L += table(["Part", "Pin", "Worst value", "Limit", "Verdict", "Note"], prow)
A("")
bq_exceeded = not all(bq[:2])
A("- **The LM74700 and the diode FETs stay inside their ratings. The BQ25756's SRN / SRP pins do not** (computed verdict: %s): %.1f to %.1f V below ground against -0.3 V, and up to %.2f V across the sense pins against 0.3 V, "
  "for the tens of microseconds the event lasts. Whether the part survives that is not a datasheet statement: **it cannot be shown on paper.**"
  % ("EXCEEDED" if bq_exceeded else "inside", -max(rails), -min(rails), sr_diff))
A("")
A("### 2.5 Clamp: what is needed and whether it survives [calc]")
A("")
crow = []
for part, ifsm, vf, crt, note in (("PMEG10010ELR (the options study's proposal)", 50.0, "0.5 V at 0.1 A; NOT ON FILE above 1 A", 4.5 * 2.2, "`pmeg10010elr.md` line 28"),
                                  ("SS54", 120.0, "0.70 V at 10 A, 1.00 V at 20 A", None, "`ss54.md` lines 26, 43"),
                                  ("FSV12100V (on the BOM as D103 / D104)", 220.0, "0.60 V at 12 A typ; NOT ON FILE above", 5.30 * 7.30, "`fsv12100v.md` lines 31, 44"),
                                  ("SMDJ16A used forwards", 300.0, "up to 3.5 V at 100 A (`smdj_littelfuse.txt` line 48)", 9.80 * 6.70, "`tvs_bat_smdj16a.md` line 25")):
    i2t = ifsm ** 2 * 8.3e-3 / 2
    crow.append([part, "%.0f A" % ifsm, "%.0f A2s" % i2t, "%.0f %%" % (I2T_FUSE / i2t * 100), "%.0f %%" % (2 * I2T_FUSE / i2t * 100), vf, note])
L += table(["Clamp from GND to CHG_BUS", "IFSM, 8.3 ms half sine", "I2t of that rating [calc]", "Fuse melting I2t (%.0f A2s) as a share" % I2T_FUSE,
            "With clearing taken as 2 x melting (ASSUMED)", "Forward drop", "Source"], crow)
A("")
i2t_fsv = 220.0 ** 2 * 8.3e-3 / 2
check("CHG_BUS clamp FSV12100V outlasts the self-clearing event by 10 x", max(e["i2t"] for _, e in EV) * 10 < i2t_fsv)
A("- **No diode clamp holds the rail inside -0.3 V**: at 100 A and more every part on file drops 0.6 V or more. A clamp cannot close H2 for the charger pins.")
A("- What a clamp does do: it takes the current that would otherwise come up through the charger's two FET body diodes and R102. **Proposed: one FSV12100V, anode GND, cathode CHG_BUS, on the battery side of JP101** "
  "(the 1 A PMEG10010ELR of the options study is too small: its I2t rating is %.0f %% of the fuse's melting figure). It outlasts the self-clearing event by a factor of %.0f. "
  "If the stage did NOT open and the fuse had to clear the fault, it is at %.0f %% of its rating on the melting figure and %.0f %% with clearing taken as twice melting: not shown to survive that second fault."
  % (50.0 ** 2 * 8.3e-3 / 2 / I2T_FUSE * 100, i2t_fsv / max(e["i2t"] for _, e in EV), I2T_FUSE / i2t_fsv * 100, 2 * I2T_FUSE / i2t_fsv * 100))
A("- Fuse clearing if the stage stays closed [calc, melting I2t / I2]: %.2f ms at %.0f A (zero-ohm pack, shortest leads), %.1f ms at %.0f A (50 mohm pack, longest leads), with CHG_BUS near -1 V throughout."
  % (I2T_FUSE / ((V_FULL - 1.0) / (R_PATH[0] / 1000)) ** 2 * 1000, (V_FULL - 1.0) / (R_PATH[0] / 1000),
     I2T_FUSE / ((V_FULL - 1.0) / ((R_PATH[1] + 50) / 1000)) ** 2 * 1000, (V_FULL - 1.0) / ((R_PATH[1] + 50) / 1000)))
A("- Dock ports: not a D-017 case. A port is armed by firmware only after it has read a positive pack voltage, and it has its own trip (`port_switch.md` section 7). Under A1 the source behind an armed port is the charger rail and the wing itself, no longer the bank.")
A("")
A("**H2 result.** Charger rail down: no window, by calculation. Charger rail up: the event ends in tens of microseconds by the stage's own clamp (calculated on assumed turn-off time), the fuse stays whole, "
  "the LM74700 parts are inside their ratings, and the BQ25756 sense pins are outside theirs for that time. Text for the PRT-009 exception: *\"with the solar input connected, a reversed A pack that meets one of the three windows can damage the charger (U101) "
  "and the charge diode of that pack; unplug the PV connector before changing an A pack, and there is no window.\"*")
A("")

# =================================================================== 3. H1 the charger
A("## 3. H1: the charger on a rail that has no battery on it part of the time")
A("")
A("### 3.1 What the datasheet and the EVM guide say (pages read)")
A("")
hrow = [
    ("Battery detection", "none described; BAT_OVP \"such as occurs when the load is removed or the battery is disconnected\": converter stops within one cycle, a 16 mA load (IBAT_LOAD) is switched onto SRN until FB falls under the release level", "p.33; `bq25756.md` 5.3 (p.11, p.12)"),
    ("Output capacitance", "80 uF minimum after derating; TI's own curves were taken with 160 uF", "p.7 (text line 396), `bq25756.md` section 4; curve headers p.15 to 17"),
    ("\"2000 uF\"", "EVM guide, equipment list, item 2c: \"When testing without a real battery, connect 2000 uF of capacitance across the input\" of load 1, i.e. beside an electronic load standing in for the battery. A bench recipe, not a rating", "`bq25756evm_ug.txt` p.9"),
    ("A load that is only a capacitor", "documented: \"For supercapacitor charging ... the charger outputs ICHG current as long as the feedback voltage is below VFB_REG\", with EN_PRECHG = 0, EN_TERM = 0, EN_CHG_TMR = 0", "p.23, p.24"),
    ("Termination", "current under ITERM and voltage above the recharge level, not in DPM; ITERM = lower of the register (2 A at POR) and 10 % of the ICHG pin; EN_TERM = 1 at POR; 220 ms deglitch", "p.23, p.26; `bq25756.md` 5.3, 6 (p.14, p.42)"),
    ("Recharge", "97.6 % of the target at POR (93.0 to 97.6 % by register), 200 ms deglitch, then a new cycle; about 40 ms of switch-node toggling at each start", "p.23; `bq25756.md` 5.3 (p.9, p.14), 5.10 (p.21)"),
    ("PFM", "\"recommended to disable PFM mode (EN_PFM = 0) when termination is enabled and set lower than 2A\"; EN_PFM = 1 at POR", "p.22, p.45"),
    ("Start from 0 V", "below 3.0 V at SRN (2.4 V falling): \"trickle charge\"; **the trickle current has no value in the datasheet**; then precharge at the lower of the register (4 A at POR) and 20 % of the pin, up to VBAT_LOWV", "p.23; `bq25756.md` 5.3 and NOT FOUND list"),
    ("Power-on reset", "\"A POR occurs when one of these supplies rises above its corresponding VOK level, while the other supply is below\": with CHG_BUS dead at night, every dawn", "p.20"),
]
L += table(["Subject", "What it says", "Where"], hrow)
A("")

A("### 3.2 What FB and SRN see through an ideal diode [calc]")
A("")
V_ABS, V_HOLD = 14.205, 13.476          # charger_bq25756.md section 1
drop_path = (I_CHG_LFH * R_PATH[0], I_CHG_LFH * R_PATH[1])
A("- While a pack takes current: CHG_BUS = the LOWEST conducting pack's node + %.0f to %.0f mV (Dc regulation, p.6). The pack terminals are a further %.0f to %.0f mV lower at %.2f A (path %.1f to %.1f mohm), as today. "
  "End of charge: the pack stops %.0f to %.0f mV under the target, %.2f to %.2f %% of %.3f V, inside the +/-0.5 %% of the FB reference."
  % (LM["vreg"][0], LM["vreg"][2], drop_path[0], drop_path[1], I_CHG_LFH, R_PATH[0], R_PATH[1], LM["vreg"][0], LM["vreg"][2], LM["vreg"][0] / V_ABS / 10, LM["vreg"][2] / V_ABS / 10, V_ABS))
check("Dc drop is inside the charger's own +/-0.5 % reference tolerance", LM["vreg"][2] / 1000 / V_ABS < 0.005)
A("- Upward excursions of the rail are clamped by the packs (any pack below the rail conducts: body diode at once, FET after %.1f to %.1f us). The rail can only run away from the packs downward." % LM["tfwd"])
A("- Downward, with no pack conducting, the rail is %.0f uF and its own small loads:" % (C_CHG * 1e6))
A("")
C_NOM = 4 * 39.0 + 4 * 10.0
C_EFF_MIN = 4 * 39.0 * 0.8 + 4 * 3.8 * 0.9          # uF: polymers -20 %, ceramics 3.8 uF at bias, -10 %
C_EFF_TYP = 4 * 39.0 + 4 * 3.8
check("charger output capacitance after derating >= 80 uF (BQ25756 p.7)", C_EFF_MIN >= 80.0, "%.0f uF" % C_EFF_MIN)
R_BLEED = 220.0      # kohm, proposed on CHG_BUS
i_fb = V_ABS / (249.0 + 1.0 / (1 / 32.0 + 1 / 523.0)) * 1000        # uA
loads = [("four Dc controllers, EN = ANODE", 4 * LM["iq"][0], 4 * LM["iq"][1], "p.6"),
         ("FB divider (249 k over 32 k // 523 k)", i_fb, i_fb, "`charger_bq25756.md` section 1"),
         ("four polymer capacitors, leakage", 0.0, 1092.0, "`idle_budget.md` line 68: maximum at 35 V, no typical"),
         ("proposed clamp D141 (FSV12100V), leakage at 25 C / 75 C typical", 8.4, 250.0, "`fsv12100v.md` line 87 [curve]"),
         ("proposed bleed, %.0f k (3.5)" % R_BLEED, V_ABS / R_BLEED * 1000, V_ABS / R_BLEED * 1000, "[calc]")]
i_lo = sum(x[1] for x in loads)
i_hi = sum(x[2] for x in loads)
L += table(["Load on CHG_BUS with no pack conducting", "Low, uA", "High, uA", "Source"], [[a_, "%.0f" % b_, "%.0f" % c_, d_] for a_, b_, c_, d_ in loads] + [["**Sum**", "**%.0f**" % i_lo, "**%.0f**" % i_hi, ""]])
A("")
dv_rech_hold = V_HOLD * 0.024
dv_rech_abs = V_ABS * 0.024
t_lo = dv_rech_hold * C_EFF_MIN / i_hi * 1000        # ms
t_hi = dv_rech_abs * (C_CHG * 1e6) / i_lo * 1000
per_lo = t_lo + 200 + 40 + 220
per_hi = t_hi + 200 + 40 + 220
A("- Capacitance: %.0f uF nominal; %.0f uF typical and %.0f uF minimum after tolerance and bias; %.0f uF at the top of tolerance. Rate of fall: %.1f to %.1f V/s [calc]."
  % (C_NOM, C_EFF_TYP, C_EFF_MIN, C_CHG * 1e6, i_lo / (C_CHG * 1e6), i_hi / C_EFF_MIN))
A("- **With no firmware (termination on, target the 13.476 V hold level):** after each termination the rail reaches the recharge level (2.4 %% = %.2f V lower) in %.0f to %.0f ms, "
  "then 200 ms of deglitch, about 40 ms of start, a burst into the packs, 220 ms of termination deglitch: **one restart every %.2f to %.2f s plus the burst, for as long as the sun is up.** Today the same cycle takes minutes because a pack holds the node. "
  "Each restart is an ordinary charge start with an INT pulse; nothing in the datasheet says it is harmful, and nothing says it is not."
  % (dv_rech_hold, t_lo, t_hi, per_lo / 1000, per_hi / 1000))
A("")

A("### 3.3 The options, with numbers [calc]")
A("")
c_60s = (i_lo * 60 / dv_rech_hold / 1000, i_hi * 60 / dv_rech_hold / 1000)      # mF
n_poly = math.ceil((2000.0 - C_EFF_TYP) / 80.0)
leak_poly = n_poly * 500.0
t_2000 = (dv_rech_hold * 2000.0 / i_hi * 1000, dv_rech_hold * 2000.0 / i_lo * 1000)
t_2000_leak = dv_rech_hold * 2000.0 / (i_hi + leak_poly) * 1000
area_poly = n_poly * 9.0 * 9.0
BAS_VF = 0.9          # V, ASSUMED sum of three junctions at microamps (Dd body, anchor diode, Dc body), lower end
R_ANCH = 22.0         # kohm
i_cross = (V_FULL - V_CUT_LFH - BAS_VF) / R_ANCH * 1000
i_anch_need = (17.0 + 4 * LM["iq"][0], 34.0 + 4 * LM["iq"][1] + 1092.0)
orow = [
    ("(a) more bulk on CHG_BUS",
     "To stretch the no-firmware cycle to one minute: %.0f to %.0f mF. To reach TI's bench figure of 2000 uF: %d more 25SVPF100M (100 uF, 80 uF at -20 %%, 8 x 6.9 mm, `bulk_caps.md` B1): about %.0f mm2 (%.1f %% of the envelope), height 6.9 mm (inside 15.5 mm); "
     "the cycle would then be %.2f to %.2f s, or %.0f ms if those parts leaked at their limit (500 uA each, %.1f mA in all)."
     % (c_60s[0], c_60s[1], n_poly, area_poly, area_poly / ENVELOPE * 100, t_2000[0] / 1000, t_2000[1] / 1000, t_2000_leak, leak_poly / 1000),
     "**Rejected.** Capacitance of a size that fits changes the cycle from a few tenths of a second to about a second; a cure would need tens of millifarads. No effect on the idle budget (the rail is dead at night)."),
    ("(b) no termination, hold setpoint",
     "Firmware writes EN_TERM = 0, EN_CHG_TMR = 0, EN_PFM = 0, VBAT_LOWV = 55 %% (%.1f V at the hold level: under the %.1f V cut-off, so an empty LF-H is not held in precharge), EN_MPPT = 1, watchdog off or fed. "
     "The converter then stays in voltage regulation; a pack takes whatever keeps it at the rail, the rest of the time the charger regulates its own capacitors, the mode p.23 / p.24 document for a capacitor load. "
     "Going from absorb to hold: the rail is at %.1f %% of the new target, above BAT_OVP (102.5 to 105.5 %%): the converter stops and the 16 mA load takes %.0f uF down %.2f V in about %.0f ms; today the same step leaves 16 mA on the battery until the pack itself has sagged."
     % (0.55 * V_HOLD, V_CUT_LFH, V_ABS / V_HOLD * 100, C_CHG * 1e6, V_ABS - 1.02 * V_HOLD, (V_ABS - 1.02 * V_HOLD) * C_CHG / 16e-3 * 1000),
     "**Recommended as the normal mode** (the SPEC already asks for EN_TERM = 0, `bq25756.md` concern 6). Firmware only: the registers return to defaults at every dawn (POR)."),
    ("(c) a small always-connected anchor",
     "Any anchor is a path from a pack (or BAT_BANK) to CHG_BUS, and CHG_BUS to every lower pack is always open through Dc. **So no anchor avoids pack-to-pack current in principle.** A diode and %.0f k from BAT_BANK would pass nothing while the packs are within about %.1f V (three junctions, ASSUMED) "
     "and up to %.0f uA at the largest difference (%.1f V). But it would have to carry the rail's night load, %.0f to %.0f uA (charger pins, four enabled Dc controllers, polymers), which %.0f k cannot (%.0f V of drop at the low figure), and that load would be back on the battery."
     % (R_ANCH, BAS_VF, i_cross, V_FULL - V_CUT_LFH, i_anch_need[0], i_anch_need[1], R_ANCH, i_anch_need[0] * R_ANCH / 1000),
     "**Rejected.** It breaks D-024 by design, breaks the idle budget, and buys only a charger that keeps its registers overnight."),
    ("(d) links back to one rail",
     "Section 3.4.", "**Recommended as the fallback** the ground truth (16.4) and the critic ask for."),
]
L += table(["Option", "Numbers", "Verdict"], orow)
A("")
check("option (a): bulk for TI's 2000 uF does not slow the no-firmware cycle beyond 2 s", t_2000[1] / 1000 < 2.5)
A("### 3.4 The fallback links: exactly which, and what the board then is")
A("")
frow = [
    ("JP101", "exists (1 mohm 2512 strip), FITTED", "CHG_BAT to **CHG_BUS** (today: to VBAT_SYS)", "charger output isolation, as now"),
    ("JP102", "new, same part, **NOT FITTED**", "CHG_BUS to VBAT_SYS", "**Level 1.** One rail again: every pack reaches it through Dd and is charged from it through Dc. Two ideal diodes back to back are a two-way path with a 13 to 29 mV step each way, so the packs are in parallel as today "
     "and can charge each other again above about %.0f to %.0f mV of difference. The charger always has a battery on its rail (the fullest pack, through Dd and R501). D-024 is NOT met. The INA228 then reads discharge only." % (2 * LM["vreg"][0], 2 * LM["vreg"][2])),
    ("JP302, JP322, JP401, JP431", "new, same part, **NOT FITTED**, one across each Dd (PKn to BAT_BANK)", "PK_A1, PK_A2, P1_PK, P2_PK to BAT_BANK", "**Level 2**, with JP102. Every Dd and Dc is shorted source to drain: the board is today's netlist electrically, the diode parts idle (their gates regulate to off). For the case that the bench shows the diodes themselves misbehave"),
]
L += table(["Link", "State", "Between", "What fitting it does"], frow)
A("")
A("- Level 1 is one soldered strip. Level 2 is five. Neither needs a cut track. Area: section 6.")
A("- **Bench test that decides (before the netlist is frozen, on a BQ25756EVM with two LM74700 + NTMFS5C670NL stages and two packs or supplies; T3 / T4 of `pack_isolation.md`):** "
  "(1) dead rail, no I2C: apply PV; record whether the rail leaves 0 V (trickle), time to the lowest pack's voltage, charge current reached. Pass: charging at the pin default within 5 s. "
  "(2) both packs full, no I2C: count restarts per second and look at INT, SW1 / SW2 and the pack currents for 10 minutes. Pass: no fault state, no current above the pin default, restarts as section 3.2 predicts. "
  "(3) with the settings of (b): rail ripple with both diodes blocked, and with one pack taking 10 mA, 100 mA, 1 A. Pass: under 100 mV peak to peak, no BAT_OVP flag. "
  "(4) remove PV for 10 s and restore, 20 times: registers after each restart, time to charging. "
  "(5) step from absorb to hold. If (1) or (2) fails and (3) passes, A1 needs firmware to charge at all: owner decision. If (3) fails: fit JP102.")
A("")
A("### 3.5 Power-on defaults at each dawn, and the bleed")
A("")
drow = [("EN_TERM", "1", "0", "p.42"), ("ITERM", "lower of 2 A and 10 % of the pin: 0.22 A at 22.6 k", "not used", "p.26, p.42"), ("EN_PFM", "1", "0", "p.22, p.45"),
        ("EN_CHG_TMR / CHG_TMR", "1 / 12 h", "0", "p.42, p.43"), ("VBAT_LOWV", "71.4 % (register table) or 66.7 % (Table 6-3)", "55 %", "`bq25756.md` concern 5 (p.23, p.42), p.25"),
        ("EN_MPPT", "0: the string is held at the ACUV-pin level", "1", "p.45"), ("WATCHDOG", "40 s, expired at POR", "00, or fed", "p.37, p.42"),
        ("ICHG_REG", "20 A: the ICHG pin alone limits", "by the rule of section 4", "p.39"), ("VFB_REG, FB leg", "1.536 V; Q105 off: 13.476 V hold", "absorb, then hold", "`charger_bq25756.md` section 1")]
L += table(["Setting", "At every dawn (POR)", "Firmware writes", "Where"], drow)
A("")
v_bleed = 3 * FETS["NTMFS5C670NL"]["idss25"][1] * R_BLEED / 1000
check("bleed holds CHG_BUS under the lowest pack against three leaking Dc FETs (25 C maxima)", v_bleed < V_CUT_LFH, "%.1f V against %.1f V" % (v_bleed, V_CUT_LFH))
A("- Firmware requirement (closes M7 as a requirement, not as a test): on every falling edge of PG and at every wake, write the third column, read it back, and repeat within the watchdog period or switch the watchdog off. Until it does, the charger runs on the second column: it charges, without MPPT, with the restart cycle of 3.2.")
A("- **Bleed R141, %.0f k from CHG_BUS to GND**: %.0f uA from the charger by day, nothing from the battery. At night it holds CHG_BUS at no more than %.1f V against the leakage of three blocking Dc FETs at their 25 C maximum (3 x %.0f uA), "
  "under the lowest pack (%.1f V), so no Dc body diode can conduct and the leakage path through the charger rail (critic M8, path 2) is shut. It also brings the rail to zero within about %.0f s of dusk. Its load on the trickle start is %.0f uA at 3 V."
  % (R_BLEED, V_ABS / R_BLEED * 1000, v_bleed, FETS["NTMFS5C670NL"]["idss25"][1], V_CUT_LFH, 3 * R_BLEED * 1e3 * C_CHG, 3.0 / R_BLEED * 1000))
A("")
A("**H1 result.** Closed on paper: what the charger sees while a pack takes current; the capacitance rule; that a capacitor-only load is a documented mode with the settings of (b); that more bulk is not a cure; the fallback. "
  "**Not closable on paper: the start from a dead rail (the trickle current has no datasheet value) and the no-firmware restart cycle.** Both are items (1) and (2) of the bench test above.")
A("")

# =================================================================== 4. M1 M2 sensing
A("## 4. M1, M2: load while charging, and current sensing")
A("")
A("### 4.1 Correction of the options study (M1) [calc]")
A("")
A("**The charger feeds the LOWEST pack node, not the highest.** Every pack node sits between CHG_BUS - 20 mV and BAT_BANK + 20 mV. Two regimes:")
A("")
mrow = []
for rname, r in (("zero-ohm packs, mid path", (R_PATH[0] + R_PATH[1]) / 2), ("50 mohm packs, mid path", (R_PATH[0] + R_PATH[1]) / 2 + 50.0)):
    for ichg, cname in ((2.21, "no-firmware default"), (I_CHG_LFH, "LF-H maximum"), (8.44, "8 A state, top of tolerance")):
        dv = (I_LOAD + ichg) * r / 1000
        mrow.append([rname, "%.1f mohm" % r, "%.2f A" % I_LOAD, "%.2f A (%s)" % (ichg, cname), "%.2f V" % dv])
L += table(["Packs", "R per branch", "Load", "Charger current", "Packs further apart than this: split regime"], mrow)
A("")
A("- Closer together than the last column: all conducting nodes meet, the result equals today's parallel bank, and the charger does carry the load.")
A("- Further apart: the fullest pack carries the whole load (%.2f A, over an LF-H's %.0f A if it is alone at the top) while the whole charger current goes into the emptiest (%.0f %% of an LF-H's maximum in the 8 A state). No pack gives to another in either regime."
  % (I_LOAD, I_LFH, 8.44 / I_CHG_LFH * 100))
A("")
A("### 4.2 What can be measured (M2)")
A("")
srow = [
    ("Bank shunt R501 + INA228 (BAT_BANK to VBAT_SYS)", "net bank current, both directions", "**discharge only**: the sum of the pack currents into the loads; never negative", "stays where it is"),
    ("Charger R102 + BQ25756 IBAT ADC (REG0x2F, 2 mA LSB)", "charger output", "**total charge current into all packs** (plus load current passing through a pack node)", "accuracy NOT ON FILE; \"only valid for DC states\" (`bq25756.md` 5.11, p.30); firmware samples it"),
    ("Port shunt + INA186, per dock (on PKn)", "wing current, both directions", "the same: wing charge and discharge, per wing", "zero error +/-40 mA, ADC step 64 mA (`port_switch.md` section 2)"),
    ("A1, A2", "nothing", "nothing: the pair's charge current = IBAT - wing 1 - wing 2; the split between A1 and A2 is not visible", "see below"),
]
L += table(["Instrument", "Reads today", "Reads under A1", "Note"], srow)
A("")
err = 2 * (0.040 + 0.064) + 0.05 * 8.44
A("- **Nothing has to move.** The rule of `mixed_bank.md` section 4 survives with one substitution: A-pair charge current = BQ25756 IBAT minus the two port readings (it was INA228 minus ports). "
  "Firmware lowers ICHG_REG until that figure is at or under ONE LF-H's limit (%.2f A) and each wing is under its own. Error allowance: %.2f A (two ports at 104 mA, 5 %% of %.2f A for the charger ADC, ASSUMED equal to the ICHG_REG accuracy at 2 A, p.8): regulate the A-pair figure to %.2f A."
  % (I_CHG_LFH, err, 8.44, I_CHG_LFH - err))
A("- Load current that passes charger - Dc - PKn - Dd - loads is counted as charge by this rule: the error is on the safe side.")
A("- With no wing taking charge: ICHG_REG at or under %.2f A (%.2f A less the 5 %% register accuracy at 2 A, in 50 mA steps): about %.0f W at the hold level, whatever the panels offer. That is the energy cost of not sensing each A pack."
  % (math.floor(I_CHG_LFH / 1.05 / 0.05) * 0.05, I_CHG_LFH, math.floor(I_CHG_LFH / 1.05 / 0.05) * 0.05 * V_HOLD))
A("- Per-A-pack sensing, if wanted later: a 2 mohm shunt and an INA186 on each PK_A node and a second ADS1115 (no ADC input is free, `two_pack_a.md` 3.3): about %.0f mm2 of courtyard. It would also make a shorted Dd or Dc on an A pack visible (M6). **Not in the recommended form.**"
  % (2 * (7.9 * 4.18 + 3.42 * 3.92 + 4 * 2.96 * 1.46) + 16.0))
A("- State of charge by coulomb counting needs both instruments (INA228 out, IBAT in). Stated, not solved.")
A("")
A("### 4.3 No firmware, one empty pack [calc]")
A("")
nrow = []
for rname, vals in (("R114 16.5 k (in `B01_charger.yaml` today)", (2.88, 3.03, 3.18)), ("R114 22.6 k (proposed, `charger_bq25756.md` 7.4)", (2.10, 2.21, 2.32))):
    check("no-firmware charge current into one LF-H <= its maximum (%s)" % rname.split(" (")[0], vals[2] <= I_CHG_LFH, "%.2f A" % vals[2])
    nrow.append([rname, "%.2f / %.2f / %.2f A" % vals, "%.0f %% of %.2f A" % (vals[2] / I_CHG_LFH * 100, I_CHG_LFH), "%.0f %% of %.2f A" % (vals[2] / I_CHG_LFH_STD * 100, I_CHG_LFH_STD),
                 "%.2f A" % (0.2 * vals[1])])
L += table(["Default", "Ceiling min / typ / max", "All of it into one LF-H: of its maximum", "Of its standard rate", "While that pack is under VBAT_LOWV (20 %)"], nrow)
A("")
A("- **No pack's maximum charge current is exceeded with no firmware, whichever pack is empty**: all of the default current can enter one LF-H and stays under %.2f A with either resistor. The standard rate (%.2f A) is exceeded by %.0f %% with 16.5 k and met within tolerance with 22.6 k. "
  "The docks are open with no firmware, so a 266 is not charged at all. The 8 A state exists only when firmware asserts it and is covered by the rule of 4.2."
  % (I_CHG_LFH, I_CHG_LFH_STD, (3.18 / I_CHG_LFH_STD - 1) * 100))
A("")

# =================================================================== 6 (computed before 5). parts and area
CRT = dict(c0603=2.96 * 1.46, r0402=1.86 * 0.94, c1206=4.60 * 2.30, link=7.50 * 3.90, tp=2.50 * 2.50, sot236=LM["crt"],
           to277=5.30 * 7.30, sod123w=4.50 * 2.20, so8l=5.90 * 7.24, dfn5=FETS["NTMFS5C670NL"]["crt"], tdson=FETS["BSC027N06LS5"]["crt"])


def conn_parts(dd_fet):
    """Parts added at one pack connection in the recommended form."""
    dd = CRT["tdson"] if dd_fet == "BSC027N06LS5" else CRT["dfn5"]
    return [
        ("Dd FET", "BSC027N06LS5ATMA1" if dd_fet == "BSC027N06LS5" else "NTMFS5C670NLT1G", 1, dd, True),
        ("Dc FET", "NTMFS5C670NLT1G", 1, CRT["dfn5"], True),
        ("Dd, Dc controllers", "LM74700QDBVRQ1", 2, CRT["sot236"], True),
        ("VCAP capacitors (VCAP to ANODE)", "0.47 uF 50 V X7R 0603", 2, CRT["c0603"], True),
        ("PKn capacitor (Dd ANODE >= 22 nF, Dc CATHODE >= 0.1 uF, p.5)", "1 uF 50 V 0603", 1, CRT["c0603"], True),
        ("BAT_BANK capacitor at the Dd cathode (>= 0.1 uF, p.5)", "0.1 uF 50 V X7R 0603", 1, CRT["c0603"], True),
        ("CHG_BUS capacitor at the Dc anode (>= 22 nF, p.5)", "0.1 uF 50 V X7R 0603", 1, CRT["c0603"], True),
        ("Dd EN resistor to VLOAD", "10 k 0402", 1, CRT["r0402"], True),
        ("gate-line positions (bench T12)", "0 ohm 0603", 2, CRT["c0603"], True),
        ("test points: PKn, Dd gate, Dc gate", "1.5 mm pad", 3, CRT["tp"], True),
        ("level-2 fallback link across Dd", "1 mohm 2512 strip, NOT FITTED", 1, CRT["link"], False),
    ]


SHARED = [
    ("CHG_BUS clamp D141", "FSV12100V, TO-277A", 1, CRT["to277"], True),
    ("BAT_BANK bulk (M3)", "CL31B106KBHNNNE, 10 uF 50 V 1206", 4, CRT["c1206"], True),
    ("level-1 fallback link JP102", "1 mohm 2512 strip, NOT FITTED", 1, CRT["link"], False),
    ("CHG_BUS bleed R141", "220 k 0402", 1, CRT["r0402"], True),
    ("test point CHG_BUS", "1.5 mm pad", 1, CRT["tp"], True),
]


def area(parts):
    return sum(n * c for _, _, n, c, _ in parts)


def count(parts, fitted_only=False):
    return sum(n for _, _, n, _, f in parts if (f or not fitted_only))


A_CONN = conn_parts("NTMFS5C670NL")
D_CONN = conn_parts("BSC027N06LS5")
a_conn, d_conn, a_sh = area(A_CONN), area(D_CONN), area(SHARED)
tot4 = 2 * a_conn + 2 * d_conn + a_sh
tot3 = a_conn + 2 * d_conn + a_sh
n4 = 2 * count(A_CONN) + 2 * count(D_CONN) + count(SHARED)
n4_fit = 2 * count(A_CONN, True) + 2 * count(D_CONN, True) + count(SHARED, True)
OLD_COURT, OLD_PLACED = 471.0, 824.0        # pack_isolation.md 3.1

# variant areas
save_q301 = CRT["so8l"] + CRT["sod123w"]                     # Q301 + D304 dropped per A connection
tot_3fet = tot4 - 2 * save_q301
# wings only, A pair as one logical pack on its own Dd + Dc (BSC027 for Dd: up to 14 A nameplate)
tot_iiia = 3 * d_conn + a_sh
# wings only, A pair on the charger rail: one Dd for the pair, no Dc, no clamp change
A_ONLY_DD = [p for p in conn_parts("BSC027N06LS5") if p[0] in ("Dd FET", "BAT_BANK capacitor at the Dd cathode (>= 0.1 uF, p.5)", "Dd EN resistor to VLOAD", "level-2 fallback link across Dd")]
A_ONLY_DD += [("Dd controller", "LM74700QDBVRQ1", 1, CRT["sot236"], True), ("VCAP capacitor", "0.47 uF", 1, CRT["c0603"], True),
              ("ANODE capacitor", "0.1 uF", 1, CRT["c0603"], True), ("gate-line position", "0 ohm", 1, CRT["c0603"], True), ("test points", "pad", 2, CRT["tp"], True)]
SHARED_B = [p for p in SHARED if not p[0].startswith("CHG_BUS")]
tot_iiib = area(A_ONLY_DD) + 2 * d_conn + area(SHARED_B)
n_iiib = count(A_ONLY_DD) + 2 * count(D_CONN) + count(SHARED_B)


def pl(x):
    return "%.0f mm2 (%.1f %%)" % (x * PLACE_FACTOR, x * PLACE_FACTOR / ENVELOPE * 100)


# =================================================================== 5. variants
A("## 5. Variants the critic says were not costed [calc; areas from section 6]")
A("")
p_stage = (132.0, 204.0)       # mW at 7 A, A stage pair, pack_isolation.md 3.1 table
vrow = [
    ("**Recommended: four-FET form** (stage or port unchanged, then Dd and Dc)", "per connection: 2 FET, 2 LM74700, 5 capacitors, 3 resistors", "%.0f mm2 courtyard, %s placed" % (tot4, pl(tot4)),
     "A pack: stage 68.6 / 91.4 uA + Dd 0.9 / 1.5 uA gated (80 / 130 enabled)", "nothing of D-017 or the port design; it is the smallest change to circuits that have been reviewed"),
    ("(i) three FETs, shared blocking FET: Q301 and D304 dropped, Q302 stays in series with both diodes", "per A pack: one FET and one Schottky fewer", "%.0f mm2, %s" % (tot_3fet, pl(tot_3fet)),
     "as recommended", "Q302 is then a second FET of the same direction as Dd in the discharge path: it adds %.0f to %.0f mW at %.0f A and blocks nothing there. Inrush limiting by C303 is lost (the Dd body diode conducts at once). D-017's gate clamp and its bench tests must be re-derived for one FET"
     % (I_LFH ** 2 * 1.45, I_LFH ** 2 * 2.27, I_LFH)),
    ("(ii) LM74700 as the reverse block on the discharge side: Dd from BATA_F straight to BAT_BANK; the D-017 switch (Q302 only) in the charge branch between Dc and BATA_F", "as (i)", "%.0f mm2, %s" % (tot_3fet, pl(tot_3fet)),
     "as recommended", "**Gains:** no D-017 window on the discharge side at all (the diode is the reverse block: ANODE -65 V, p.5); %.0f to %.0f mW less loss at %.0f A (the stage pair leaves the discharge path). "
     "**Gives up:** Dd then faces the plug edge: a reversed pack onto a live bus rings BATA_F to -43.8 V on the bound (`battery_input_stage.md` 4.9): %.1f V across the FET (%.0f %% of 60 V) and across CATHODE to ANODE (limit 75 V); with the bus at the clamp %.1f V, over both. "
     "It needs the BATA_F TVS that 4.9 evaluated (SMDJ15CA, one more SMC part per pack). No charger feed to the loads through an empty connector. The daylight event of section 2 is unchanged (same charge branch). The stage is redesigned, not re-used"
     % (p_stage[0], p_stage[1], I_LFH, V_FULL + 43.8, (V_FULL + 43.8) / 0.6, V_CLAMP + 55.2)),
    ("(iii-a) wings only, A1 + A2 as ONE pack: both A stages land on one node, one Dd + Dc for the pair", "three connections instead of four", "%.0f mm2, %s" % (tot_iiia, pl(tot_iiia)),
     "one Dd / Dc pair less", "A1 and A2 can charge each other (they are joined as today). The pair's Dd carries up to %.0f A, so it takes the BSC027N06LS5. Charger behaviour (H1) and the daylight event (H2) are unchanged" % (2 * I_LFH)),
    ("(iii-b) wings only, the A pair stays ON the charger rail: one Dd from the A node to the loads, Dd + Dc on each wing", "%d placements instead of %d; 5 FETs and 5 controllers instead of 8 and 8" % (n_iiib, n4), "%.0f mm2, %s" % (tot_iiib, pl(tot_iiib)),
     "the charger and its polymers stay on the A pair at night, as today (up to 1092 uA at the polymers' limit)",
     "**H1 disappears** (the charger always has the A pair on its rail) and the D-017 windows are today's. **D-024 is met one way only:** a wing can never push into A or into the other wing, but A can still flow into an emptier wing through that wing's Dc, limited by nothing but the port trip; the 0.1 V arm rule has to stay for that direction"),
    ("three connections (one A pack dropped, D-022), recommended form", "", "%.0f mm2, %s" % (tot3, pl(tot3)), "", ""),
]
L += table(["Form", "Parts against the recommended form", "Added area, all connections", "Standing current", "What it gives up"], vrow)
A("")
A("**(iii) and D-024 in plain words.** (iii-a): the two A packs become one battery; inside it they still even each other out, so they have to be fitted equally charged and replaced as a pair; nothing crosses between that battery and a wing, or between wings. "
  "(iii-b): the same, and in addition the A battery can still top up an emptier wing when it is docked; only the wings are stopped from giving. It is the cheapest form and the only one with no question over the charger.")
A("")

# =================================================================== 6. parts and area
A("## 6. H4: parts and area")
A("")
A("Courtyards from `state/footprints.json` and the project footprint files (DFN-5 6.06 x 7.02, TDSON-8 5.59 x 6.91, SOT-23-6 4.10 x 3.40, 0603 2.96 x 1.46, 0402 1.86 x 0.94, 1206 4.60 x 2.30, 2512 strip 7.50 x 3.90, TO-277A 5.30 x 7.30, test pad 2.50 x 2.50 mm).")
A("")
prow2 = []
for name, part, n, c, fit in A_CONN:
    prow2.append([name, part, n, "%.1f" % c, "%.1f" % (n * c), "" if fit else "not fitted"])
prow2.append(["**Sum, A connection**", "", count(A_CONN), "", "**%.0f**" % a_conn, "%d fitted" % count(A_CONN, True)])
prow2.append(["**Sum, dock connection** (Dd = BSC027N06LS5ATMA1)", "", count(D_CONN), "", "**%.0f**" % d_conn, "%d fitted" % count(D_CONN, True)])
L += table(["Per pack connection", "Part", "Qty", "Courtyard each, mm2", "mm2", ""], prow2)
A("")
shrow = [[name, part, n, "%.1f" % c, "%.1f" % (n * c), "" if fit else "not fitted"] for name, part, n, c, fit in SHARED]
shrow.append(["**Sum, shared**", "", count(SHARED), "", "**%.0f**" % a_sh, ""])
L += table(["Once per board", "Part", "Qty", "Courtyard each, mm2", "mm2", ""], shrow)
A("")
trow2 = [
    ("Recommended form, four connections", n4, "%d" % n4_fit, "%.0f" % tot4, "%.0f (%.1f %%)" % (tot4 * PLACE_FACTOR, tot4 * PLACE_FACTOR / ENVELOPE * 100), "%.0f (%.1f %%)" % (tot4 * PLACE_FACTOR_HI, tot4 * PLACE_FACTOR_HI / ENVELOPE * 100)),
    ("Recommended form, three connections", n4 - count(A_CONN), "", "%.0f" % tot3, "%.0f (%.1f %%)" % (tot3 * PLACE_FACTOR, tot3 * PLACE_FACTOR / ENVELOPE * 100), "%.0f (%.1f %%)" % (tot3 * PLACE_FACTOR_HI, tot3 * PLACE_FACTOR_HI / ENVELOPE * 100)),
    ("Wings only, (iii-b)", n_iiib, "", "%.0f" % tot_iiib, "%.0f (%.1f %%)" % (tot_iiib * PLACE_FACTOR, tot_iiib * PLACE_FACTOR / ENVELOPE * 100), "%.0f (%.1f %%)" % (tot_iiib * PLACE_FACTOR_HI, tot_iiib * PLACE_FACTOR_HI / ENVELOPE * 100)),
    ("Wings only, (iii-a)", 3 * count(D_CONN) + count(SHARED), "", "%.0f" % tot_iiia, "%.0f (%.1f %%)" % (tot_iiia * PLACE_FACTOR, tot_iiia * PLACE_FACTOR / ENVELOPE * 100), "%.0f (%.1f %%)" % (tot_iiia * PLACE_FACTOR_HI, tot_iiia * PLACE_FACTOR_HI / ENVELOPE * 100)),
    ("The options study's figure (8 parts per connection)", 32, "32", "%.0f" % OLD_COURT, "%.0f (%.1f %%)" % (OLD_PLACED, OLD_PLACED / ENVELOPE * 100), ""),
]
L += table(["Total", "Placements", "Fitted", "Courtyard, mm2", "Placed at x %.2f, mm2 (share of %.0f mm2)" % (PLACE_FACTOR, ENVELOPE), "Placed at x %.1f" % PLACE_FACTOR_HI], trow2)
A("")
check("placed area of the recommended form stays under 10 % of the envelope at the higher factor", tot4 * PLACE_FACTOR_HI / ENVELOPE < 0.10, "%.1f %%" % (tot4 * PLACE_FACTOR_HI / ENVELOPE * 100))
A("- **The honest figure is about %.0f mm2 placed (%.1f %% of envelope v5), not %.0f mm2**: the options study left out the capacitors the datasheet asks for on each side, the clamp, the bulk that BAT_BANK loses, the test points and the fallback links. Without the five unfitted links it is %.0f mm2 placed."
  % (tot4 * PLACE_FACTOR, tot4 * PLACE_FACTOR / ENVELOPE * 100, OLD_PLACED, (tot4 - 5 * CRT["link"]) * PLACE_FACTOR))
A("- Factor %.2f is the hub module's own ratio of bounding box to courtyard sum (`two_pack_a.md` 1.5). %.1f is ASSUMED for a module with five more power nets (PK_A1, PK_A2, P1_PK, P2_PK, CHG_BUS) at 7 to 15 A on one side of a four-layer board (D-022). **Neither is a layout.** "
  "No module was packed here: the layout files were not read or touched. H4 is narrowed to a number; it is closed only when the layout owner packs one connection." % (PLACE_FACTOR, PLACE_FACTOR_HI))
A("- Height: FETs 1.10 / 1.20 mm, controller 1.45 mm, FSV12100V 1.2 mm: nothing near the 15.5 mm limit. JLC class: every new part is Extended (set-up fee per part number): three new part numbers (NTMFS5C670NLT1G, BSC027N06LS5ATMA1, and FSV12100V if D103 / D104 stay unfitted).")
A("- Cost at the 1-piece prices of the lookups: 6 x %.2f + 2 x %.2f + 8 x 2.62 (LM74700, 28 Nov) = %.2f USD, before set-up fees."
  % (FETS["NTMFS5C670NL"]["price"], FETS["BSC027N06LS5"]["price"], 6 * FETS["NTMFS5C670NL"]["price"] + 2 * FETS["BSC027N06LS5"]["price"] + 8 * 2.62))
A("- BAT_BANK bulk (M3): four 10 uF 50 V parts already on the BOM give about %.0f uF at bus voltage (3.8 uF each at 14.6 V, `B01_charger.yaml` C122). They are ceramic, so the night budget does not get the polymers back. "
  "TI's examples use 47 uF behind the diode (p.18); the hand-over between packs needs no hold-up (the next pack's body diode conducts without waiting for its gate), and the 57.4 uF of the loads sits behind the load switch. **`battery_side.md` section 6 still has to be re-run for BAT_BANK**; not done here."
  % (4 * 3.8))
A("")

# =================================================================== 7. idle budget
A("## 7. M5: idle budget with the real FETs and EN gating [calc]")
A("")
BASE = {"A. INA228 continuous, ports off": (541.0, 1089.0, 2181.0), "B. INA228 continuous, both ports on": (715.0, 1331.0, 2423.0)}   # two_pack_a.md 5.4
BQ_PINS = (17.0, 34.0)       # idle_budget.md line 59
IDSS_T = 0.1                 # uA, NTMFS5C670NL typical at 85 C / 10 V read from Figure 6 [curve]; used as the typical figure, ASSUMED
MLCC = (0.0, 1.2)            # uA, four 10 uF X7R on BAT_BANK: insulation resistance NOT ON FILE, 500 Mohm x uF ASSUMED
f670, f027 = FETS["NTMFS5C670NL"], FETS["BSC027N06LS5"]


def a_pack(enabled):
    """Per connected A pack: Dd controller, Dd cathode pin, Dc cathode pin, Dc FET leakage into the dead charger rail."""
    dd = (LM["iq"][0] + LM["ien"][0], LM["iq"][1] + LM["ien"][1]) if enabled else LM["ishdn"]
    return (dd[0] + 2 * LM["icath"][0] + IDSS_T, dd[1] + 2 * LM["icath"][1] + f670["idss25"][1])


def wing_off():
    """Port off: the wing node is dead. Left on the bank: the Dd cathode pin and the Dd FET's leakage into the dead node."""
    return (LM["icath"][0] + f027["idss25"][0], LM["icath"][1] + f027["idss25"][1])


irow = []
RES = {}
for case, (bt, bw, bp) in BASE.items():
    on = case.startswith("B")
    for gated in (True, False):
        ap = a_pack(not gated)
        wg = a_pack(not gated) if on else wing_off()
        typ = bt - BQ_PINS[0] + 2 * ap[0] + 2 * wg[0] + MLCC[0]
        wst = bw - BQ_PINS[1] + 2 * ap[1] + 2 * wg[1] + MLCC[1]
        RES[(case[0], gated)] = (typ, wst)
        irow.append([case, "%.0f / %.0f / %.0f" % (bt, bw, bp), "gated by VLOAD" if gated else "always enabled",
                     "%.0f" % typ, "%.0f (%s)" % (wst, "inside" if wst <= 1000 else "**OVER**"), "%+.0f / %+.0f" % (typ - bt, wst - bw), "%.0f (was %.0f)" % (wst, bp)])
L += table(["Case (`idle_budget.md`, with the second A stage: `two_pack_a.md` 5.4)", "Today: typ / worst / worst + polymers, uA", "Dd", "A1 typ, uA", "A1 worst, uA, against the 1000 uA line",
            "Change against today, typ / worst", "Worst with the polymers"], irow)
A("")
for k in ("A", "B"):
    check("idle, case %s, Dd gated: typical under the 1 mA line" % k, RES[(k, True)][0] < 1000.0, "%.0f uA" % RES[(k, True)][0])
check("idle, case A, Dd gated: worst case not more than 5 % of the line above today's", RES[("A", True)][1] - BASE["A. INA228 continuous, ports off"][1] <= 50.0)
check("idle, case B, Dd gated: worst case not more than 5 % of the line above today's", RES[("B", True)][1] - BASE["B. INA228 continuous, both ports on"][1] <= 50.0)
A("- Removed from the battery at night: the charger's battery pins (%.0f / %.0f uA) and the four polymers (up to 1092 uA). Added per connected pack: Dd in shutdown %.1f / %.1f uA (or %.0f / %.0f uA enabled, with its EN pin, answering L6), "
  "two CATHODE pins at %.1f / %.1f uA, and the leakage of the blocking Dc FET into the dead charger rail (%.1f uA typical [curve, ASSUMED], %.0f uA at the 25 C maximum)."
  % (BQ_PINS[0], BQ_PINS[1], LM["ishdn"][0], LM["ishdn"][1], LM["iq"][0] + LM["ien"][0], LM["iq"][1] + LM["ien"][1], LM["icath"][0], LM["icath"][1], IDSS_T, f670["idss25"][1]))
A("- **Gated: case A is %.0f uA typical and %.0f uA worst; case B %.0f and %.0f.** The worst columns are over the 1 mA line, as they are today (1089 and 1331): A1 with gating moves them by %+.0f and %+.0f uA, and takes the polymers' 1092 uA off the battery. "
  "The options study had 1067 uA for case A gated: the difference is the NTMFS5C670NL's 10 uA leakage maximum (the placeholder's was 1 uA) and the EN and CATHODE pin currents now counted."
  % (RES[("A", True)][0], RES[("A", True)][1], RES[("B", True)][0], RES[("B", True)][1],
     RES[("A", True)][1] - 1089, RES[("B", True)][1] - 1331))
A("- **Always enabled: case A %.0f / %.0f uA, case B %.0f / %.0f uA**: over the line on the worst column by %.0f and %.0f uA. So gating is needed to stay where the budget is today; its price is the body-diode drop of 1.7."
  % (RES[("A", False)][0], RES[("A", False)][1], RES[("B", False)][0], RES[("B", False)][1], RES[("A", False)][1] - 1000, RES[("B", False)][1] - 1000))
A("- PWR-010 is not shown to pass by this file either: the verdict of `idle_budget.md` stands, and its bench measurements now include the diode parts (T11).")
A("")
A("### Residual pack-to-pack current (M8) [calc]")
A("")
rrow = [("into an A pack", "Dd FET NTMFS5C670NL", "%.0f uA" % f670["idss25"][1], "%.1f uA" % LM["icath"][1], "%.1f uA" % (f670["idss25"][1] + LM["icath"][1])),
        ("into a wing", "Dd FET BSC027N06LS5", "%.0f uA" % f027["idss25"][1], "%.1f uA" % LM["icath"][1], "%.1f uA" % (f027["idss25"][1] + LM["icath"][1]))]
L += table(["Path at night: BAT_BANK through the blocking Dd of a lower pack", "FET", "IDSS maximum, 25 C, 60 V", "CATHODE pin of that controller (where it flows is NOT ON FILE)", "Bound at 25 C"], rrow)
A("")
A("- The second path the critic names (higher packs leaking through their Dc into the charger rail, then forward through a lower pack's Dc) is shut by R141 (3.5) on 25 C maxima. Hot maxima at 60 V are %.0f uA (NTMFS5C670NL) and %.0f uA (BSC027N06LS5) at 125 C; nothing is given for 45 to 70 C or for 6.6 V: NOT ON FILE. Bench T1 at 70 C stands."
  % (f670["idss125"][1], f027["idss125"][1]))
A("- If the owner sets the acceptance figure the critic suggests (under 10 uA at 25 C), the A-pack Dd would have to be the BSC027N06LS5 as well (1 uA): it then sits %.0f %% under the low edge of the %.0f A window (1.3), the benign side."
  % ((lo7 - f027["r10"][1]) / lo7 * 100, I_LFH))
A("")

# =================================================================== 8. summary
A("## 8. Summary")
A("")
A("### 8.1 Status of each finding")
A("")
strow = [
    ("H1 charger on an isolated rail", "**NARROWED**", "Closed: rail voltage and capacitance (3.2), capacitor-only load is a documented mode with firmware settings (3.1, 3.3 b), more bulk is no cure (3.3 a), no anchor avoids cross-charging (3.3 c), fallback links defined (3.4). "
     "**Bench only:** start from a dead rail with no firmware (trickle current has no datasheet value) and the restart cycle every %.1f to %.1f s; test in 3.4" % (per_lo / 1000, per_hi / 1000)),
    ("H2 reversed pack, D-017 windows", "**NARROWED**", "Closed for the charger rail down (night, PV unplugged): no window (2.1). Charger rail up: event of %.0f to %.0f us that the stage ends itself, fuse intact, LM74700 inside its ratings (2.2, 2.4). "
     "**Not closable:** BQ25756 SRN / SRP are outside their absolute limits for that time; today's circuit does the same for 0.1 to 2 ms (2.3). Clamp FSV12100V (2.5). Needs the owner's exception text and the PV-unplug rule; bench T8" % (e_b["t_total"], e_50["t_total"])),
    ("H3 diode FET", "**CLOSED ON PAPER** except light-load stability", "Parts chosen against every rule of p.17 with assertions (1.2, 1.3); loss, temperature, gate timing, VCAP value (1.4, 1.6). Idle-current chatter of Dd removed by EN gating (1.5). **Bench only:** regulation of Dc in taper and of Dd at small load shares (T12)"),
    ("H4 area", "**NARROWED**", "Full parts list; %.0f mm2 of courtyard, %.0f to %.0f mm2 placed (%.1f to %.1f %% of envelope v5), three-connection and wings-only figures (6). Not a packed module: the layout owner has to pack one connection"
     % (tot4, tot4 * PLACE_FACTOR, tot4 * PLACE_FACTOR_HI, tot4 * PLACE_FACTOR / ENVELOPE * 100, tot4 * PLACE_FACTOR_HI / ENVELOPE * 100)),
    ("H5 schedule", "not addressed", "Outside this study. The bench test of 3.4 has to come before an A1 netlist is frozen"),
    ("M1 load while charging", "**CLOSED ON PAPER**", "Corrected, two regimes with the boundary voltages (4.1)"),
    ("M2 current sensing", "**CLOSED ON PAPER** as a rule", "IBAT minus the ports replaces INA228 minus the ports; nothing moves; cost in charge power stated; per-A-pack sense costed and not recommended (4.2). IBAT ADC accuracy NOT ON FILE"),
    ("M3 BAT_BANK bulk", "**NARROWED**", "Four 10 uF 50 V ceramics, no leakage penalty (6). `battery_side.md` section 6 not re-run"),
    ("M4 hand-over repeating", "**BENCH ONLY**", "Pack protection delay and release are NOT ON FILE; T7 with real packs; firmware load ceiling by packs seen"),
    ("M5 EN gating", "**NARROWED**", "Idle table with the real parts (7); wake-up %.1f ms worst and the 30 ms firmware rule (1.6); the always-on rail can drop out up to %.2f V before the pack cut-off (1.7). Bench T11" % (t_wake_max, 7.93 + vbd_idle[1] - V_CUT_LFH)),
    ("M6 silent shorted FET on A", "**BENCH / production only**", "Test points on PKn and both gates in the parts list; production test T13; visibility in service needs the per-A-pack sense of 4.2"),
    ("M7 dawn defaults", "**CLOSED ON PAPER** as a requirement", "Table and firmware rule (3.5)"),
    ("M8 residual current", "**NARROWED**", "Bounds per path at 25 C, charger-rail path shut by R141 (7, 3.5). Hot leakage NOT ON FILE: T1 at 70 C"),
    ("M9 requirement and packs", "owner", "Not a calculation. The leakage acceptance figure decides the A-pack Dd part (7)"),
]
L += table(["Finding", "Status", "Where, and what is left"], strow)
A("")
A("### 8.2 Netlist change list: PROPOSAL, NOT APPLIED")
A("")
A("Free references as read in the block files today (B1 highest R140, C138, D104, TP111; B3 R313, C305, Q304, TP306, JP301; B5 C502; B4 port 1 R420, C409, Q402, U404, TP403). Stage 2 = stage 1 + 20 (`two_pack_a.md` section 6); port 2 = port 1 + 30. The block owner numbers them.")
A("")
nl = [
    ("shared", "add nets", "-", "power-high, 26.0 V, 15 A", "CHG_BUS; PK_A1, PK_A2, P1_PK, P2_PK. BAT_BANK becomes the load rail: four Dd cathodes, D301, D302, R501, bulk"),
    ("B1", "move", "JP101.2", "unchanged", "VBAT_SYS -> CHG_BUS"),
    ("B1", "add, NOT FITTED", "JP102", "CSS2H-2512R-1L00F strip", "CHG_BUS to VBAT_SYS (level-1 fallback)"),
    ("B1", "add", "D141", "FSV12100V", "anode GND, cathode CHG_BUS, battery side of JP101"),
    ("B1", "add", "R141, TP112", "220 k 0402; pad", "CHG_BUS to GND; CHG_BUS"),
    ("B3 stage 1", "move", "Q302.D, Q303.S, R306.1", "unchanged", "BAT_BANK -> PK_A1"),
    ("B3 stage 1", "add discharge diode", "Q305, U302, C306, C307, R314, R315", "NTMFS5C670NLT1G; LM74700QDBVRQ1; 0.47 uF 50 V (VCAP to ANODE); 0.1 uF 50 V; 10 k; 0 ohm", "Q305 S = PK_A1, D = BAT_BANK; U302 ANODE = PK_A1, CATHODE = BAT_BANK, GATE through R315, EN through R314 to VLOAD; C307 at the cathode"),
    ("B3 stage 1", "add charge diode", "Q306, U303, C308, C309, R316", "NTMFS5C670NLT1G; LM74700QDBVRQ1; 0.47 uF 50 V; 0.1 uF 50 V; 0 ohm", "Q306 S = CHG_BUS, D = PK_A1; U303 ANODE = EN = CHG_BUS, CATHODE = PK_A1, GATE through R316; C309 at the anode"),
    ("B3 stage 1", "add", "C310, TP307, TP308, TP309", "1 uF 50 V 0603; pads", "PK_A1 to GND; PK_A1, Q305 gate, Q306 gate"),
    ("B3 stage 1", "add, NOT FITTED", "JP302", "CSS2H-2512R-1L00F strip", "PK_A1 to BAT_BANK (level-2 fallback)"),
    ("B3 stage 2", "as stage 1", "+20: Q322.D, Q323.S, R326.1; Q325, U322, C326, C327, R334, R335; Q326, U323, C328, C329, R336; C330, TP327..329; JP322", "same parts", "PK_A2"),
    ("B3 / B5", "add", "C503 to C506", "CL31B106KBHNNNE 10 uF 50 V 1206", "BAT_BANK to GND"),
    ("B4 port 1", "move", "R401.1, R402.1", "unchanged", "BAT_BANK -> P1_PK (shunt stays on the board side of the FET pair)"),
    ("B4 port 1", "move (needs `port_switch.md` 5.1, 6, 7, 9 re-run)", "U401.5 (VS), C401.2, C402.1", "unchanged", "to the port side: P1_PK is dead until the port is on"),
    ("B4 port 1", "add discharge diode", "Q403, U405, C410, C411, R421, R422", "**BSC027N06LS5ATMA1**; rest as B3", "Q403 S = P1_PK, D = BAT_BANK"),
    ("B4 port 1", "add charge diode", "Q404, U406, C412, C413, R423", "NTMFS5C670NLT1G; rest as B3", "Q404 S = CHG_BUS, D = P1_PK"),
    ("B4 port 1", "add", "C414, TP404..406; JP401 NOT FITTED", "as B3", "P1_PK"),
    ("B4 port 2", "as port 1", "+30", "same parts", "P2_PK"),
    ("firmware", "rules", "-", "-", "charger settings at every PG edge and wake (3.5); A-pair charge = IBAT - ports, held to %.2f A (4.2); no load until 30 ms after LOAD_EN (1.6); the 0.1 V port arm window is no longer a safety rule" % (I_CHG_LFH - err)),
    ("procedure", "rule", "-", "-", "unplug the PV connector before changing an A pack (2.1)"),
]
L += table(["Block", "Change", "Refs", "Part / value", "Nets"], nl)
A("")
A("Not in the list, each needs its owner: `battery_input_stage.md` 4.2 / 4.3 with the bypass on PKn; `port_switch.md` with the controller on the port side; `battery_side.md` section 6; `low_voltage.md` 3.3 with the body-diode drop; `derating.md` rows for the new parts.")
A("")
A("### 8.3 Questions for the owner")
A("")
A("1. **Space.** Doing this properly at all four battery connections takes about %.0f mm2 of board (%.0f %% of it), not the %.0f mm2 first quoted. Doing only the two wing docks takes about %.0f mm2 and leaves the charger exactly as it is today, but then the A battery could still top up an emptier wing (never the other way round). All four, or wings only?"
  % (tot4 * PLACE_FACTOR, tot4 * PLACE_FACTOR / ENVELOPE * 100, OLD_PLACED, tot_iiib * PLACE_FACTOR))
A("2. **Changing an A pack.** With this circuit a pack plugged in backwards can only do damage while the solar panel is connected (it can then kill the charger chip). Is the rule \"unplug the panel before changing an A pack\" acceptable as the written exception for the reversed-pack requirement?")
A("3. **Test before freezing.** Whether the charger starts and behaves on a rail with no battery tied to it cannot be read from its datasheet. May the A1 netlist wait for a bench run on the charger's evaluation board with two diode stages (the test in 3.4), with unfitted link positions on the board as the way back if it misbehaves later?")
A("")
A("### 8.4 Bench only")
A("")
A("- Charger from a dead rail with no firmware; restart cycle; ripple with all diodes blocked (3.4 items 1 to 5).")
A("- Diode gate stability at 1 mA, 10 mA, 100 mA, 1 A with the chosen FETs, with and without the gate-line resistor (T12).")
A("- Reversed supply in a D-017 window with the charger rail up, on a sacrificial charger: SRN / SRP, CHG_BUS, stage gate (T8). Destructive risk: do it on the EVM.")
A("- Hand-over when a lone LF-H trips (T7); leakage between packs at 70 C (T1); night current with gating and the wake-up under a load step (T11); body-diode drop at 1 mA.")
A("- Pack data still NOT ON FILE: LF-H internal resistance, protection delay and release.")
A("")

# =================================================================== 9. checks
A("## 9. Checks the script enforces (it exits with an error and writes nothing if one fails)")
A("")
L += table(["Check", "Result", "Figures"], [[n, "pass" if ok else "FAIL", d] for n, ok, d in CHECKS])
A("")
A("Computed verdicts that are NOT assertions because the limit is already exceeded and is reported as such: BQ25756 SRN / SRP in the daylight reversed-pack event (2.4); worst-case idle current against the 1 mA line (7). "
  "The R5 window function also reports the parts and currents that fall outside (1.1): changing a FET's figures in the script changes those cells and, for an assigned position, stops the script.")
A("")

# =================================================================== status at stop (spliced in at the top)
ST = []
ST.append("## Status at stop (session closed 1 Dec 2026; written by the script)")
ST.append("")
ST += table(["Finding", "State", "What is open"], [
    ("H1 charger on an isolated rail", "**OPEN (narrowed)**", "start from a dead rail with no firmware and the %.1f to %.1f s restart cycle are bench only; fallback links defined (3.4)" % (per_lo / 1000, per_hi / 1000)),
    ("H2 reversed pack", "**OPEN (narrowed)**", "no window with the charger rail down; with it up the BQ25756 SRN / SRP pins are outside their limits for %.0f to %.0f us: needs the owner's exception and bench T8" % (e_b["t_total"], e_50["t_total"])),
    ("H3 diode FET", "**CLOSED on paper**, one bench item", "light-load gate stability (T12)"),
    ("H4 area", "**OPEN (narrowed)**", "%.0f to %.0f mm2 placed is an estimate from courtyards; no module packed" % (tot4 * PLACE_FACTOR, tot4 * PLACE_FACTOR_HI)),
])
ST.append("")
ST.append("Figures NOT backed by a datasheet page (each is marked where it is used):")
ST.append("")
for x in [
    "Board thermal resistance %.0f K/W for both FETs (ASSUMED); every worst-case loss and junction temperature in 1.4 rests on it." % RTH_BOARD,
    "VCAP DC-bias factor %.2f (borrowed from a 10 uF 1206 part); the 0603 curve is not on file (1.6)." % BIAS,
    "Gate charge maxima at 10 V: %.0f nC (NTMFS5C670NL) and %.0f nC (BSC027N06LS5) are assumed from typicals (1.6)." % (FETS["NTMFS5C670NL"]["qg"][1], FETS["BSC027N06LS5"]["qg"][1]),
    "The gate model of 1.5 (fit to two typical points) and every [model] cell.",
    "Body-diode drop below 1 A (extrapolated from Figure 10) and above 30 A (%.1f V assumed for Dc in 2.4)." % -dc_ca,
    "NTMFS5C670NL typical leakage %.1f uA (read from a typical curve at 85 C); Ciss at 0 V %.0f pF [curve]." % (IDSS_T, FETS["NTMFS5C670NL"]["ciss"][1]),
    "Reversed-pack event (2.2): Q304 turn-off time %.1f us (collector current %.0f mA assumed), pack resistance 0 / 30 / 50 mohm, no lead inductance, U301 releasing the gate when VS goes negative." % (t_off, IC_Q304),
    "Fuse clearing I2t taken as 2 x the typical melting figure (2.5); the note has the typical melting value only.",
    "BQ25756: trickle current, IBAT ADC accuracy, SRN bias, behaviour with no battery: not in the datasheet. Polymer reverse-voltage rating and typical leakage: not on file.",
    "Ceramic insulation resistance for the BAT_BANK bulk (%.1f uA assumed, section 7); anchor junction drops (3.3 c); placement factors %.2f and %.1f." % (MLCC[1], PLACE_FACTOR, PLACE_FACTOR_HI),
    "CSD18533Q5A and NTMFS5C646NL figures in 1.1 are distributor listing text, datasheets not read. The TI E2E statement in 1.5 is a search summary, page not opened.",
    "LM74502 figures, fuse, TVS, Schottky, polymer, BSC014N06NS, SQJA36EP, MMBT3904 figures are taken from the repo notes (which carry pages), not re-read at the PDF here. BQ25756 p.8, 9, 11, 12, 14, 37, 39, 42 values likewise.",
]:
    ST.append("- " + x)
ST.append("")
ST.append("Not done: `battery_side.md` section 6, `port_switch.md` 5.1 / 6 / 7 / 9, `battery_input_stage.md` 4.2 / 4.3 and `low_voltage.md` 3.3 re-runs; BSC027N06LS5 footprint check; no independent critic has seen this file; `refs/datasheets/txt/` has no text copy of the new PDF.")
ST.append("")
ST.append("Next: (1) owner answers 8.3; (2) critic review of this file with artifacts only; (3) bench test of 3.4 on the BQ25756EVM before any netlist change; (4) layout owner packs one connection from the parts list of section 6.")
ST.append("")
idx = L.index("## 1. H3: the diode FET")
L[idx:idx] = ST

with open(OUT, "w") as fh:
    fh.write("\n".join(L) + "\n")
print("wrote %s: %d lines, %d checks passed" % (OUT, len(L), len(CHECKS)))
