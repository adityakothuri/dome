"""B01 charger power stage (BQ25756), two variants. Mirrors bq25756evm.md Figure 3-2 (EVM guide p.19) and
bq25756.md section 9 (datasheet p.71 to p.73, Table 9-1 and Figures 9-1 / 9-2)."""
from modlib import Module, pad_at

EVM = ("bq25756evm.md Figure 3-2 (p.19): inductor on the centre line, buck pair on its input side with the "
       "ceramic row directly beyond the FETs, boost pair mirrored, IC below the inductor with the gate-drive "
       "pins facing the half-bridges, sense resistors outside the hot loops on the DC side, polymers outboard")


DEPTH = {"a": 47.0, "b": 46.0}   # N-S size of the box
WIDTH = {"a": 67.5, "b": 77.2}   # W-E size: with DEPTH about courtyard sum x 1.5 = 3550 mm2 (mega prompt 19.1)


def build(variant):
    A = variant == "a"
    m = Module("b01_charger_" + variant, "B01",
               "B1 charger power stage, " + ("47 mm deep: PV in at the N / W corner, battery out at the N / E corner (panel-side polymers in an L on two outer edges, battery-side polymers in a column on the E edge)" if A else "same side: PV in and battery out both on the S side, at its two corners"),
               variant_group="b01_charger", variant=variant)
    # ---- inductor and the two half-bridges. Third round: every position below is set from PAD positions read from the footprint files.
    # FET footprint (dome-a-local Infineon_PG-TDSON-8_BSC070N10LS5): source pads 1-3 and the gate pad 4 on one side, drain on the other;
    # turned 90 the drain faces N, the sources S and the gate is the S pad at the E end; turned 270 the sources face N with the gate at the W end.
    m.at("L101", 0, 0, 0, "centre of the stage, pad 1 (SW1) W, pad 2 (SW2) E (EVM Fig 3-2: L1 on the centre line)")
    m.next("Q102", "L101", "W", 0.3, 270, 1.0, "buck low side against the inductor's SW1 pad (EVM Q2); drain (SW1) faces S, source (PGND) faces N")
    m.next("Q101", "Q102", "W", 1.5, 90, 0, "buck high side beside Q102 (EVM Q1); drain (CHG_VIN) faces N, source (SW1) and gate face S. 1.5 mm between the pair for the low-side gate resistor")
    m.next("Q103", "L101", "E", 1.5, 270, 1.0, "boost low side next to the inductor's SW2 pad (EVM Q4); drain (SW2) S, source (PGND) N, gate at its N / W corner; 1.5 mm to the inductor for its gate resistor")
    m.next("Q104", "Q103", "E", 0.2, 90, 0, "boost high side beside Q103 (EVM Q3); drain (CHG_OUT) N, source (SW2) and gate S")
    fb, fo = m.box(["Q101", "Q102"]), m.box(["Q103", "Q104"])
    fy = m.parts["Q101"]["y"]
    # gate resistors AT the gate pads, on the line from the IC pin (CRITIC H7)
    g1, g2, g3, g4 = pad_at(m, "Q101", "G"), pad_at(m, "Q102", "G"), pad_at(m, "Q103", "G"), pad_at(m, "Q104", "G")
    m.pad_to("R131", 2, (g1[0], g1[1] - 1.45), 90, "HIDRV1 gate resistor directly below the Q101 gate pad, on the line from pin 27")
    m.pad_to("R132", 2, ((m.rect("Q101")[2] + m.rect("Q102")[0]) / 2, g2[1] - 0.6), 90, "LODRV1 gate resistor in the 1.5 mm gap between the pair, 1.9 mm from the Q102 gate pad; the trace to it runs on the signal layer as on TI's board (bq25756.md Figure 9-2)")
    m.pad_to("R133", 2, ((m.rect("L101")[2] + m.rect("Q103")[0]) / 2, g3[1] - 0.6), 90, "LODRV2 gate resistor in the gap between the inductor and Q103, 1.9 mm from the Q103 gate pad")
    m.pad_to("R134", 2, (g4[0], g4[1] - 1.45), 90, "HIDRV2 gate resistor directly below the Q104 gate pad, on the line from pin 19")
    m.next("C112", fb, "N", 0, 0, 0, "100 nF closest to the buck pair, across the VIN / PGND edge (EVM C80 tucked beside the FETs; datasheet priority 1)")
    m.next("C126", fo, "N", 0, 0, 0, "100 nF closest to the boost pair (EVM C17; datasheet priority 2)")
    yc = m.rect("C112")[3]
    m.flow(["C108", "C109", "C110", "C111"], fb[0] + 0.3, yc, 12.9, "buck input loop ceramics in one row directly beyond Q101 / Q102 (EVM C150, C42, C8, C5)", 90, False)
    m.flow(["C122", "C123", "C124", "C125"], fo[0] + 1.35, yc, 9.3, "boost output loop ceramics in one row directly beyond Q103 / Q104 (EVM C28, C40, C29, C56)", 90, False)
    # S of each pair: Schottky footprint, snubber and the switch-node test pad, all at the FETs and away from the sense parts (CRITIC H7)
    ys = fb[1] - 0.2
    m.at("D103", m.parts["Q102"]["x"] - 0.5, ys - 2.65, 0, "not fitted: Schottky footprint across Q102, cathode tab under the Q102 drain (EVM D7)")
    r131 = m.rect("R131")
    m.at("C132", r131[0] - 0.75, ys - 1.48, 90, "not fitted SW1 snubber capacitor at the buck pair (EVM C14)")
    m.at("R135", r131[0] - 1.48 - 1.15, ys - 2.28, 90, "not fitted SW1 snubber resistor at the buck pair (EVM R14)")
    m.at("TP102", r131[0] - 1.48 - 2.3 - 1.3, ys - 1.25, 0, "SW1 test pad at the FETs, on the far side from the ACP / ACN / ACUV parts (CRITIC H7)")
    m.at("D104", m.parts["Q103"]["x"] - 0.2, ys - 2.65, 0, "not fitted: Schottky footprint across Q103 / Q104 (EVM D8)")
    d4 = m.rect("D104")
    m.at("R136", d4[2] + 1.15, ys - 2.28, 90, "not fitted SW2 snubber resistor at the boost pair (EVM R15)")
    r134 = m.rect("R134")
    m.at("C133", d4[2] + 2.3 + 0.75, ys - 1.48, 90, "not fitted SW2 snubber capacitor (EVM C15)")
    m.at("TP103", r134[2] + 1.3, ys - 1.25, 0, "SW2 test pad at the FETs, away from the SRP / SRN and ICHG parts (CRITIC H7)")
    # ---- controller below the inductor, gate-drive side up. Footprint TQFN-36 read as text: turned 90 the pins 28..19 run W to E along the N edge,
    #      29..36 down the W edge (ACN, ACP, nc, VAC, VAC, ACUV, ACOV, FSW), 11..18 up the E edge (FBG, FB, SRN, SRP, nc, nc, PGND, SW2), 1..10 W to E along the S edge
    m.next("U101", "L101", "S", 6.0, 90, 0, "below the inductor on the centre line (EVM U1), turned 90: gate-drive pins 19-28 face N with the buck pins 25-28 on the W half, so the buck pair can only be on the W (this is the module's handedness)")
    u = m.rect("U101")
    cx, cy = m.parts["U101"]["x"], m.parts["U101"]["y"]
    P = lambda n: pad_at(m, "U101", n)
    m.pad_to("C120", 1, (P(24)[0] - 0.73, u[3] + 0.75), 90, "REGN capacitor at pin 24 (priority 5)")
    m.pad_to("C121", 1, (P(23)[0] + 0.73, u[3] + 0.75), 90, "DRV_SUP capacitor at pin 23 (priority 5)")
    m.at("R129", m.rect("C120")[0] - 0.73, u[3] + 1.48, 90, "BTST1 series resistor AT pin 26, between the pin and the capacitor (CRITIC H7; EVM R13)")
    m.at("R130", m.rect("C121")[2] + 0.73, u[3] + 1.48, 90, "BTST2 series resistor AT pin 20, between the pin and the capacitor (EVM R23)")
    t1 = m.rect("C120")[3]
    m.pad_to("C118", 1, (m.parts["R129"]["x"], t1 + 0.75), 180, "BTST1 capacitor directly beyond its series resistor, SW1 pad toward the buck pair")
    m.pad_to("C119", 1, (m.parts["R130"]["x"], t1 + 0.75), 0, "BTST2 capacitor directly beyond its series resistor, SW2 pad toward the boost pair")
    # W edge: VAC capacitors at pins 32 / 33 (100 nF nearer than the 1 uF), ACP-ACN filter at pins 29 / 30
    m.pad_to("C114", 1, (u[0] - 0.72, (P(32)[1] + P(33)[1]) / 2 + 0.3), 180, "VAC 100 nF at pins 32 / 33: the smallest value closest (priority 11)")
    m.next("C113", "C114", "S", 0, 180, 0.0, "VAC 1 uF at pins 32 / 33, next after the 100 nF (bq25756.md p.5)", align="hi")
    c4 = m.rect("C114")
    m.at("C115", u[0] - 0.75, c4[3] + 1.56, 90, "ACP-ACN differential filter at pins 29 / 30; the Kelvin pair from R101 ends at R103 / R104 beside it (priority 9)")
    m.pad_to("R103", 2, (m.rect("C115")[0] - 0.68, pad_at(m, "C115", 1)[1]), 0, "ACP filter resistor: Kelvin trace from R101 lands on its W pad")
    m.pad_to("R104", 2, (m.rect("C115")[0] - 0.68, pad_at(m, "C115", 2)[1]), 0, "ACN filter resistor: Kelvin trace from R101 lands on its W pad")
    m.at("D101", m.rect("R129")[0] - 2.25 - 1.7, max(m.rect("C115")[3], u[3]) + 1.15, 180, "bootstrap diode for BTST1, cathode toward C118 (EVM D3)")
    # E edge: SRP-SRN filter at pins 13 / 14
    m.at("C129", u[2] + 0.73, (P(13)[1] + P(14)[1]) / 2, 270, "SRP-SRN differential filter at pins 13 / 14; the Kelvin pair from R102 ends at R105 / R106 beside it (priority 9)")
    m.pad_to("R105", 2, (m.rect("C129")[2] + 0.68, pad_at(m, "C129", 1)[1]), 180, "SRP filter resistor: Kelvin trace from R102 lands on its E pad")
    m.pad_to("R106", 2, (m.rect("C129")[2] + 0.68, pad_at(m, "C129", 2)[1]), 180, "SRN filter resistor: Kelvin trace from R102 lands on its E pad")
    m.at("D102", m.rect("R130")[2] + 2.25 + 0.05, u[3] + 1.15, 0, "bootstrap diode for BTST2, cathode toward C119 (EVM D2)")
    m.decouple("C120", "U101", "24 REGN", "N", 2.0)
    m.decouple("C121", "U101", "23 DRV_SUP", "N", 2.0)
    m.decouple("C114", "U101", "32/33 VAC", "W", 2.0)
    m.decouple("C113", "U101", "32/33 VAC", "W", 2.0)
    m.decouple("C115", "U101", "29/30 ACN-ACP", "W", 2.0)
    m.decouple("C129", "U101", "13/14 SRP-SRN", "E", 2.0)
    m.boot("U101", 26, "R129", "C118", 3.0)
    m.boot("U101", 20, "R130", "C119", 3.0)
    m.gate("U101", 27, "R131", "Q101", 4.0)
    m.gate("U101", 25, "R132", "Q102", 4.0)
    m.gate("U101", 21, "R133", "Q103", 4.0)
    m.gate("U101", 19, "R134", "Q104", 4.0)
    for name, a_, b_ in (("charger buck leg Q101 + Q102", "Q101", "Q102"), ("charger boost leg Q103 + Q104", "Q103", "Q104")):
        bx_ = [m.parts[a_]["x"] - 2.675, m.parts[a_]["y"] - 3.05, m.parts[b_]["x"] + 2.675, m.parts[b_]["y"] + 3.05]
        m.lid(name, bx_[0], bx_[1], bx_[2], bx_[3], [a_, b_])
    m.far("TP102", ["CHG_ACP", "CHG_ACN", "CHG_ACUV", "CHG_ACOV", "CHG_FSW"], 5.0, "CRITIC H7; B01 intent note on CHG_ACUV: keep away from SW1")
    m.far("TP103", ["CHG_SRP", "CHG_SRN", "CHG_ICHG", "CHG_ILIM", "CHG_FB"], 5.0, "CRITIC H7")
    top = m.rect("C108")[3]
    # ---- sense resistors and polymers
    m.next("R101", "Q101", "W", 1.1, 90, 2.5, "panel-side end S, converter-side end N: joins the ceramic row and the polymer strip; Kelvin pair from the pad centres to C115 (priority 9; EVM R2 on the DC side of the bank)")
    m.next("R102", "Q104", "E", 1.1, 90, 2.5, "converter-side end N (ceramic row, C127 / C137), battery-side end S (C128 / C138); Kelvin pair to C129 (EVM R24)")
    # Kelvin lanes (CRITIC H7): from the middle of each sense resistor round the OUTSIDE of its half-bridge to the filter resistors at the IC.
    kw = 0.8
    xw, xe = m.rect("R101")[0] - 0.9, m.rect("R102")[2] + 0.9
    ya = (pad_at(m, "R103", 1)[1] + pad_at(m, "R104", 1)[1]) / 2
    ys_ = (pad_at(m, "R105", 1)[1] + pad_at(m, "R106", 1)[1]) / 2
    ra = [(m.parts["R101"]["x"], m.parts["R101"]["y"] - 0.6), (xw, m.parts["R101"]["y"] - 0.6), (xw, ya), (pad_at(m, "R103", 1)[0] - 1.2, ya)]
    yk = m.rect("D102")[1] + 0.2   # the lane passes above the battery-side polymers, then drops to the filter resistors
    rs = [(m.parts["R102"]["x"], m.parts["R102"]["y"] - 0.6), (xe, m.parts["R102"]["y"] - 0.6), (xe, yk), (pad_at(m, "R105", 1)[0] + 1.2, yk), (pad_at(m, "R105", 1)[0] + 1.2, ys_)]
    m.kelvin("ACP / ACN pair R101 to R103 / R104", "R101", ra, ["CHG_SW1", "CHG_SW2", "CHG_HIDRV1", "CHG_Q101_G", "CHG_BTST1", "CHG_BTST1_C"], kw, 2.0)
    m.kelvin("SRP / SRN pair R102 to R105 / R106", "R102", rs, ["CHG_SW1", "CHG_SW2", "CHG_HIDRV2", "CHG_Q104_G", "CHG_BTST2", "CHG_BTST2_C"], kw, 2.0)
    for i, (a_, b_) in enumerate(list(zip(ra[1:], ra[2:])) + list(zip(rs[1:], rs[2:]))):
        m.lane("kelvin%d" % i, min(a_[0], b_[0]) - kw / 2 - 0.2, min(a_[1], b_[1]) - kw / 2 - 0.2, max(a_[0], b_[0]) + kw / 2 + 0.2, max(a_[1], b_[1]) + kw / 2 + 0.2)
    x0 = xw - kw / 2 - 0.3
    strip = m.flow(["C104", "C105", "C106", "C107", "C127", "C137"], x0, top + 0.2, 60,
                   "converter-side polymers in one strip directly beyond the ceramic rows: C104-C107 over the buck pair (they carry most of the input ripple, CRITIC H7), C127 / C137 over the boost pair", 90, False)
    # ---- fourth round: 47 mm deep (was 52.5). What gives: (1) the three panel-side polymers stand upright (turned 270, + pad N) in the W column, 3.6 mm narrower;
    # (2) the battery-side polymers C128 / C138 and the exit link stand in a column BESIDE R102 on the E edge instead of below the boost pair, so the
    # SRP / SRN Kelvin lane keeps its free run under them; (3) the output leaves at the N / E corner (toward the hub when the module is turned 180);
    # (4) the controller's small parts spread W and E of the IC in the 5 mm strip below it; (5) the pack-A NTC header J101 has moved to the hub module;
    # (6) the S / W corner is kept free for the enclosure screw (6.5 mm circle, 3.5 mm from both board edges when the module stands in a board corner).
    pw, pl = m._dims(m.parts["C104"]["kind"], 90)
    xc = x0 - 0.2 - pw / 2
    ytop = strip[3]
    ybot = ytop - DEPTH[variant]
    for i, c in enumerate(["C101", "C102", "C103"]):
        m.at(c, xc, ytop - pl / 2 - i * pl, 270, "panel-side polymer, upright in a column on the outer (PV) edge beside R101, + pad N; with the strip above it forms one L-shaped 12 mm zone on two outer edges")
    col = m.box(["C101", "C102", "C103"])
    xl = col[0]
    m.lane("screw", xl, ybot, xl + 6.1, ybot + 6.1)   # enclosure screw keep-out in the corner (removed again by unblock; nothing is poured into it)
    m.lane("screw2", xl + 59.2 - 3.3, ybot, xl + 59.2 + 3.3, ybot + 6.1)   # second place kept free on the S edge: the enclosure's top-edge screw at Xb 60 when the module stands at Xb 0.8, turned 180
    m.extra["screw_s_edge"] = dict(note="6.6 x 6.1 mm kept free of parts on the S edge, centre 59.2 mm from the W edge: enclosure screw (60, 88.5)", x=59.2)
    cw, cl = m._dims(m.parts["C127"]["kind"], 90)
    xr_edge = xe + kw / 2 + 0.3 + cw
    xce = xr_edge - cw / 2
    r2 = m.rect("R102")
    m.at("JP101", xr_edge - 1.95, ytop - 3.75, 90, "isolation link in the output path at the exit (REL-009): the N / E corner, the exit toward the hub")
    m.at("C138", xce, m.rect("JP101")[1] - 0.1 - cl / 2, 270, "battery-side polymer in the E column, next before the exit link")
    m.next("C128", "C138", "S", 0, 270, 0, "battery-side polymer directly beside R102's battery end (fourth round: beside, not below)")
    # ---- quiet side: W of the IC = input sensing, E = output sensing, S = programming, logic
    wparts = ["C116", "C117", "R107", "R108", "R109", "R118"]
    eparts = ["C130", "C131", "R127", "R128"]
    s_parts = ["Q105", "Q106", "R110", "TP105", "TP107", "TP108", "TP109", "TP110", "TP106",
               "R111", "R112", "R113", "R119", "R120", "R140", "R114", "R115", "R116", "R137", "C134", "R117", "R138", "C135",
               "R159", "R122", "R123", "R124", "R125", "R126", "TP104",      # round 21 (V6): R121 removed, R159 = CE pull-up lower leg
               "R141", "D105", "D106", "JP102", "R142"]      # round 19: TS lead series position and its two clamps (not fitted), CE link and CE pull-up (netlist since 1 / 2 Dec)
    ymid = m.rect("D103")[1] - 0.1
    quiet = (col[2] + 0.2, ybot, xr_edge, ymid)
    m.fill(wparts, quiet, "input-side small parts at the IC's W pins: ACP / ACN filter capacitors, ACUV / ACOV divider, FSW resistor (priority 8 to 10)", None, (m.rect("C113")[0] - 1.0, m.parts["U101"]["y"] - 2.5))
    m.fill(eparts, quiet, "output-side small parts at the IC's E pins: SRP / SRN filter capacitors, REGN to DRV_SUP feed (EVM R120)", None, (m.rect("C129")[2] + 3.0, m.parts["U101"]["y"] + 2.5))
    m.fill(s_parts, quiet, "quiet side below and beside the IC's logic pins: FB divider and its switch (priority 10), ICHG / ILIM programming with their RC (priority 8), TS divider, pull-ups, test pads", None, (0.0, u[1] - 2.0))
    jr = m.rect("JP101")
    m.fill(["U103"], quiet, "charge monitor INA228 on the Kelvin taps of JP101", None, (jr[0] - 3.0, jr[1] - 2.0))
    m.hug("C141", "U103", 6, "VS bypass at pin 6 (ina228 layout item 2)")
    from modlib import intent as _int
    m.fill(["R152", "R153", "C140", "TP113"] + (["R160"] if "R160" in _int() else []), quiet, "round 21 (V6, revision a3): charge monitor INA228 on the Kelvin taps of JP101 with its input filter and VS bypass, CHG_BUS test pad; as close to the link as the quiet side allows (ina228.md section 9)", None, (jr[0] - 3.0, jr[1] - 2.0))
    m.decouple("C141", "U103", "6 VS", "W", 2.0)
    m.fill(["TP111"], quiet, "dummy-load pads on the charger side of the link (not populated): plated holes, kept on the S edge away from the exit corner so that the buses under the N edge stay clear of them", 0, (xr_edge - 5.0, ybot))
    m.fill(["R139", "C136", "TP101"], (xl, ybot, quiet[2], col[1] - 0.1), "not fitted input damping R + C (EVM R10, C13) under the panel-side polymers; CHG_VIN test pad", None, (col[2] - 1.0, col[1] - 1.5))
    m.unblock()
    from modlib import tp_near
    tp_near(m, [("TP114", "JP102")])      # round 22: V6d CE test pad by the disable link
    bx = m.box(list(m.parts))
    m.port("PV_POS", m.parts["C101"]["x"], bx[3], "N", 7.3, 3.1, "PV input 7.3 A: 3.1 mm on 1 oz outer (trace_widths.md); enters N at the + pad of C101, the head of the panel-side column")
    m.port("CHG_BUS", m.parts["JP101"]["x"], bx[3], "N", 8, 3.5, "charger rail (V4, D-028: JP101 pad 2 is CHG_BUS, not VBAT_SYS) to the charge diodes 8 A: 3.5 mm; leaves N at the link in the N / E corner")
    m.extra["screw_corner"] = dict(note="S / W corner kept free of parts for an enclosure screw: 6.1 x 6.1 mm from the box corner", size=6.1)
    m.keepout("12.0 mm tall zone (C101 to C103)", *col)
    m.keepout("12.0 mm tall zone (C104 to C107)", *m.box(["C104", "C105", "C106", "C107"]))
    bx = m.box(list(m.parts))
    m.port("GND", m.parts["C105"]["x"], bx[3], "N", 13.2, 6.9, "power ground at the ground pads of the converter-side polymers and ceramics; returns through the plane under the stage; the IC pad star point is under U101")
    m.port("I2C_A / CHG_INT_N / STAT / PG / CE / ICHG_HI / VABS, +3V3_AON", m.parts["R123"]["x"], bx[1], "S", None, None, "all signal nets leave on the quiet side")
    m.port("CHG_TS to J101 (pack-A NTC header, in the hub module since the fourth round)", m.parts["R111"]["x"], bx[1], "S", None, None, "small-signal lane to the hub; keep it off the switch nodes")
    m.loop("buck input loop", ["C112", "Q101", "Q102"], "EVM Fig 3-2: C80 / Q1 / Q2; datasheet Table 9-1 priority 1")
    m.loop("buck input loop through one 4.7 uF", ["C109", "Q101", "Q102"], "EVM row C150 / C42 / C8 / C5 above Q1 / Q2")
    m.loop("boost output loop", ["C126", "Q104", "Q103"], "EVM C17 / Q4 / Q3; priority 2")
    m.loop("boost output loop through one 10 uF", ["C123", "Q104", "Q103"], "EVM row C28 / C40 / C29 / C56")
    m.keepout("pedestal contact zone (FETs under their lid blocks, inductor L101 under the pedestal); no part over 2.8 mm here", fb[0], m.rect("D103")[1], fo[2], top)
    m.note(EVM)
    m.note("HANDEDNESS (CRITIC C1): the BQ25756 footprint, turned so that the gate-drive pins 19-28 face the inductor, has the buck pins 25-28 on the W half and ACP / ACN on the W edge. The buck (PV) half is therefore W of the inductor when the IC is S of it. There is no second handedness: the same module turned 180 degrees puts the PV half E with the IC N of the inductor. On the board (Xb grows to the left seen from the part side) rot 180 gives PV toward Xb 0, output toward the hub, polymers toward the lower edge and the IC side toward the top edge.")
    m.note("Gate-drive traces: the two low-side gates are on the far side of their FETs (the FET footprint has the gate beside the sources); their resistors sit 1.9 mm from the gate pads and the traces from the IC run on the signal layer under the switch-node copper, as on TI's board (bq25756.md section 9, Figure 9-2). Pins 34 to 36 (ACUV, ACOV, FSW) escape under C113.")
    m.note("bq25756.md section 9 Table 9-1 (p.71, p.72): priorities 1 and 2 = the two loops above, same side of the board, ceramics close to the FETs; 5 = gate-drive capacitors at the IC (N row); 6 / 7 = gate drive from the N pins straight up to each pair, HIDRV with its SW return, kept apart from LODRV; 8 = ILIM / ICHG / FSW resistors with short ground returns to the IC pad; 9 = Kelvin pairs from R101 (W) and R102 (E) round the outside, away from SW1 / SW2; 10 = FB top resistor fed from CHG_BAT at R102; 11 = smallest capacitor closest.")
    m.note("Pin sides of U101 follow the pin split in bq25756.md section 1 (p.3, p.80: 1-10 and 19-28 on the 6 mm sides, 11-18 and 29-36 on the 5 mm sides); pin-1 corner and counter-clockwise order to be confirmed on the footprint.")
    m.note("EVM hot-loop area: NOT FOUND (bq25756evm.md: the figures carry no scale), so the 1.2 x EVM limit of mega prompt 19.3 cannot be evaluated; the loop areas above are absolute estimates.")
    m.note("Coordinator note 1 / CRITIC H7: the seven 12.0 mm input polymers are inside this module, the four converter-side ones directly beside the buck pair.")
    m.need("N side, W corner: PV_POS from PV protection (7.3 A, 3.1 mm). The 12 mm polymer zone is on the W / N outer edges: it must lie outside the lid pedestal (9.0 mm).")
    m.need("N side, E corner: VBAT_SYS to the hub shunt (8 A, 3.5 mm), through JP101.")
    m.need("S side is the quiet side: signals to the MCU, NTC header; keep switching blocks away from it.")
    m.need("Centre band (FETs, inductor) needs the lid pedestal / gap pad above and unbroken ground below (EVM Fig 3-3).")
    if not A:
        m.problem("Variant b has input and output on the same SIDE (S), 55 to 60 mm apart, not on the same end: the stage keeps the EVM line (buck pair - inductor - boost pair), so the two ends of the line are that far apart. A same-END exit needs a 3.5 mm VBAT_SYS strip along the S edge of the board outside the module.")
        m.note("Variant b replaces the 97 x 34 'long' variant of the first round (30 Nov): no arrangement used it.")
    return m


def ts2():
    """Round 21 (V6, netlist revision a3 + D-029): the A2 NTC input as drawn in B01_charger.yaml: TLV7022 window comparator U102 on REGN with its bypass, the A2
    divider (R144, R145, R154), threshold string (R146 to R148, C144, C145), input filters (R150, R155, C142, C143), hysteresis (R156, R157, R158), lead series
    position R149, bench stand-in R151 (DNP) and the two NOT FITTED clamps D108 / D109. Same strip shape as the round-7 provisional module; every reference real."""
    m = Module("b01_ts2", "B01", "Pack A2 temperature window comparator (TLV7022) with divider, threshold string, filters and hysteresis (B01_charger.yaml, revision a3)")
    m.at("U102", 0, 0, 0, "window comparator: open-drain outputs (pins 1, 7) wire-ORed onto CHG_TS")
    m.hug("C139", "U102", 8, "supply bypass at pin 8 (tlv7022.md section 9 item 1)")
    m.decouple("C139", "U102", "8 VCC", "N", 2.0)
    u = m.rect("U102")
    box = (u[0] - 10.5, u[1] - 3.2, u[2] + 10.5, u[3] + 3.2)
    m.fill(["R150", "C142", "R155", "C143", "R158"], box, "input filters and the cold-tap feed at the comparator inputs (pins 2, 3, 5)", None, (u[0] - 1.0, (u[1] + u[3]) / 2))
    m.fill(["R146", "R147", "R148", "C144", "C145", "R156", "R157"], box, "threshold string with its tap capacitors, hysteresis feedback from CHG_TS", None, (u[2] + 1.0, (u[1] + u[3]) / 2))
    m.fill(["R144", "R145", "R154", "R149", "R151", "D108", "D109"], box, "A2 divider, lead series position, bench stand-in and the two NOT FITTED clamps toward the J102 end", None, (u[0] - 6.0, (u[1] + u[3]) / 2))
    bx = m.box(list(m.parts))
    m.port("CHG_TS / CHG_REGN to the charger (U101 pins 8 / 24), CHG_TS2_LEAD from J102", m.parts["U102"]["x"], bx[1], "S")
    m.need("Beside the charger, as near U101 pin 8 (TS) and pin 24 (REGN) as the packing allows; a quiet lane for CHG_TS, CHG_REGN and CHG_TS2_LEAD.")
    return m


def modules():
    return [build("a"), ts2()]   # variant b (same-side exits, second round) is withdrawn: with the real pin order the IC side cannot face the hub, see the module note
