"""B01 charger power stage (BQ25756), two variants. Mirrors bq25756evm.md Figure 3-2 (EVM guide p.19) and
bq25756.md section 9 (datasheet p.71 to p.73, Table 9-1 and Figures 9-1 / 9-2)."""
from modlib import Module

EVM = ("bq25756evm.md Figure 3-2 (p.19): inductor on the centre line, buck pair on its input side with the "
       "ceramic row directly beyond the FETs, boost pair mirrored, IC below the inductor with the gate-drive "
       "pins facing the half-bridges, sense resistors outside the hot loops on the DC side, polymers outboard")


DEPTH = {"a": 52.5, "b": 46.0}   # N-S size of the box
WIDTH = {"a": 67.5, "b": 77.2}   # W-E size: with DEPTH about courtyard sum x 1.5 = 3550 mm2 (mega prompt 19.1)


def build(variant):
    A = variant == "a"
    m = Module("b01_charger_" + variant, "B01",
               "B1 charger power stage, " + ("through-flow: PV in on the W end, battery out on the E end (polymers in an L on two outer edges)" if A else "same side: PV in and battery out both on the S side, at its two corners"),
               variant_group="b01_charger", variant=variant)
    # ---- inductor and the two half-bridges (same in both variants)
    m.at("L101", 0, 0, 0, "centre of the stage, terminals W = SW1, E = SW2 (EVM Fig 3-2: L1 on the centre line)")
    m.next("Q102", "L101", "W", 0.3, 270, 1.0, "buck low side against the inductor's SW1 pad (EVM Q2); drain (SW1) faces S, source (PGND) faces N")
    m.next("Q101", "Q102", "W", 0.2, 90, 0, "buck high side beside Q102 (EVM Q1); drain (CHG_VIN) faces N, source (SW1) faces S: VIN and PGND leave on the same edge, into the ceramic row")
    m.next("Q103", "L101", "E", 0.3, 270, 1.0, "boost low side against the inductor's SW2 pad (EVM Q4); drain (SW2) S, source (PGND) N")
    m.next("Q104", "Q103", "E", 0.2, 90, 0, "boost high side beside Q103 (EVM Q3); drain (CHG_OUT) N, source (SW2) S")
    fb, fo = m.box(["Q101", "Q102"]), m.box(["Q103", "Q104"])
    m.next("C112", fb, "N", 0, 0, 0, "100 nF closest to the buck pair, across the VIN / PGND edge (EVM C80 tucked beside the FETs; datasheet priority 1)")
    m.next("C126", fo, "N", 0, 0, 0, "100 nF closest to the boost pair (EVM C17; datasheet priority 2)")
    yc = m.rect("C112")[3]
    m.flow(["C108", "C109", "C110", "C111"], fb[0] - 0.8, yc, 12.9, "buck input loop ceramics in one row directly beyond Q101 / Q102 (EVM C150, C42, C8, C5)", 90, False)
    m.flow(["C122", "C123", "C124", "C125"], fo[0] + 1.35, yc, 9.3, "boost output loop ceramics in one row directly beyond Q103 / Q104 (EVM C28, C40, C29, C56)", 90, False)
    m.next("D103", fb, "S", 0.2, 0, 0, "not fitted: Schottky footprint across Q102, on the SW1 side of the pair (EVM D7)")
    m.next("D104", fo, "S", 0.2, 0, 0, "not fitted: Schottky footprint across Q104 (EVM D8)")
    m.next("R135", "D103", "W", 0, 90, 0, "not fitted SW1 snubber resistor at the buck pair (EVM R14)", align="hi")
    m.next("C132", "D103", "E", 0, 90, 0, "not fitted SW1 snubber capacitor (EVM C14)", align="hi")
    m.next("R136", "D104", "E", 0, 90, 0, "not fitted SW2 snubber resistor at the boost pair (EVM R15)", align="hi")
    m.next("C133", "D104", "W", 0, 90, 0, "not fitted SW2 snubber capacitor (EVM C15)", align="hi")
    # ---- controller below the inductor, gate-drive side up
    m.next("U101", "L101", "S", 3.5, 90, 0, "below the inductor on the centre line, equidistant from both half-bridges (EVM U1). rot 90: pins 19-28 (gate drive) face N, 29-36 (ACP / ACN / VAC) face W = input side, 11-18 (SRP / SRN / FB) face E = output side, 1-10 (logic) face S")
    m.next("C118", "U101", "N", 0, 90, 0, "BTST1 capacitor at pin 26 (priority 5)", align="lo")
    m.next("C120", "U101", "N", 0, 90, -0.99, "REGN capacitor at pin 24 (priority 5)")
    m.next("C121", "U101", "N", 0, 90, 0.99, "DRV_SUP capacitor at pin 23 (priority 5)")
    m.next("C119", "U101", "N", 0, 90, 0, "BTST2 capacitor at pin 20 (priority 5)", align="hi")
    m.next("D101", "C118", "W", 0, 0, 0, "bootstrap diode for BTST1, upper left of the IC (EVM D3)", align="lo")
    m.next("R129", "D101", "W", 0, 0, 0, "BTST1 series resistor beside its diode (EVM R13)", align="lo")
    m.next("D102", "C119", "E", 0, 0, 0, "bootstrap diode for BTST2, upper right of the IC (EVM D2)", align="lo")
    m.next("R130", "D102", "E", 0, 0, 0, "BTST2 series resistor beside its diode (EVM R23)", align="lo")
    m.next("C113", "U101", "W", 0, 90, 0, "VAC 1 uF at pins 32 / 33 (bq25756.md p.5: 1 uF from pin to PGND)", align="hi")
    m.next("C114", "U101", "W", 0, 0, 0, "VAC 100 nF at pins 32 / 33, smallest value closest (priority 11)", align="lo")
    m.next("C129", "U101", "E", 0, 90, 0, "SRP-SRN differential filter at pins 13 / 14, Kelvin pair from R102 ends here (priority 9)", align="hi")
    m.next("C115", "C113", "W", 0, 90, 0, "ACP-ACN differential filter at pins 29 / 30, Kelvin pair from R101 ends here (priority 9)", align="hi")
    for c, ic_side, pin in (("C118", "N", "26 BTST1"), ("C119", "N", "20 BTST2"), ("C120", "N", "24 REGN"), ("C121", "N", "23 DRV_SUP"),
                            ("C113", "W", "32/33 VAC"), ("C114", "W", "32/33 VAC"), ("C129", "E", "13/14 SRP-SRN")):
        m.decouple(c, "U101", pin, ic_side, 2.0)
    u = m.rect("U101")
    top = m.rect("C108")[3]
    # ---- sense resistors and polymers
    m.next("R101", "Q101", "W", 1.1, 90, 2.5, "panel-side end S, converter-side end N: joins the ceramic row and the polymer strip; Kelvin pair from the pad centres to C115 (priority 9; EVM R2 on the DC side of the bank)")
    m.next("R102", "Q104", "E", 1.1, 90, 2.5, "converter-side end N (ceramic row, C127 / C137), battery-side end S (C128 / C138); Kelvin pair to C129 (EVM R24)")
    x0 = m.rect("R101")[0] - 0.3
    strip = m.flow(["C104", "C105", "C106", "C107", "C127", "C137"], x0, top + 0.2, 60,
                   "converter-side polymers in one strip directly beyond the ceramic rows: C104-C107 over the buck pair (they carry most of the input ripple, CRITIC H7), C127 / C137 over the boost pair", 90, False)
    pw, pl = m._dims(m.parts["C101"]["kind"] if "C101" in m.parts else m.parts["C104"]["kind"], 0)
    xc = x0 - 0.2 - pw / 2
    ytop = strip[3]
    ybot = ytop - DEPTH[variant]
    if A:
        for i, c in enumerate(["C101", "C102", "C103"]):
            m.at(c, xc, ytop - pl / 2 - i * pl, 0, "panel-side polymer, in a column on the outer (PV) edge beside R101; with the strip above it forms one L-shaped 12 mm zone on two outer edges")
        col = m.box(["C101", "C102", "C103"])
        m.fill(["R139", "C136", "TP101"], (col[0], ybot, col[2], col[1] - 0.1), "not fitted input damping R + C (EVM R10, C13) under the panel-side polymers; CHG_VIN test pad", None, corner="tl")
    else:
        for i, c in enumerate(["C103", "C102", "C101"]):
            m.at(c, xc, ybot + pl / 2 + i * pl, 0, "panel-side polymer, in a column on the outer (PV) edge below R101's panel end: PV_POS enters from the S edge under C103")
        col = m.box(["C101", "C102", "C103"])
        m.fill(["R139", "C136", "TP101"], (col[0], col[3] + 0.1, col[2], ytop), "not fitted input damping R + C (EVM R10, C13) above the panel-side polymers; CHG_VIN test pad", None, corner="bl")
    xl = col[0]
    xr_edge = max(m.box(list(m.parts))[2], xl + WIDTH[variant])
    # battery-side polymers and the exit link in the SE corner
    m.at("JP101", xr_edge - 3.75, ybot + 1.95, 0, "isolation link in the output path at the exit (REL-009): the S / E corner")
    m.next("TP111", "JP101", "W", 0.1, 0, 0, "dummy-load pads on the charger side of the link", align="lo")
    jr = m.box(["JP101", "TP111"])
    cw, cl = m._dims(m.parts["C127"]["kind"], 90)
    m.at("C138", xr_edge - cw / 2, jr[3] + 0.1 + cl / 2, 90, "battery-side polymer at the VBAT_SYS exit, after R102")
    m.next("C128", "C138", "W", 0, 90, 0, "battery-side polymer below the boost pair, after R102")
    # ---- quiet side: W of the IC = input sensing, E = output sensing, S = programming, logic, NTC
    wparts = ["R103", "R104", "C116", "C117", "R107", "R108", "R109", "R118", "R131", "R132", "TP102"]
    eparts = ["C130", "C131", "R105", "R106", "R133", "R134", "R127", "R128", "TP103"]
    s_parts = ["J101", "Q105", "Q106", "R110", "TP105", "TP107", "TP108", "TP109", "TP110", "TP106",
               "R111", "R112", "R113", "R119", "R120", "R140", "R114", "R115", "R116", "R137", "C134", "R117", "R138", "C135",
               "R121", "R122", "R123", "R124", "R125", "R126", "TP104"]
    ymid = m.rect("D103")[1] - 0.1
    quiet = (col[2] + 0.2, ybot, m.rect("C128")[0] - 0.2, ymid)
    m.fill(wparts, quiet, "input-side small parts between the IC's W pins and the buck pair: ACP / ACN filter, ACUV / ACOV divider, FSW resistor (priority 8 to 10), buck gate resistors on the way to Q101 / Q102 (EVM R8, R20)", None, (m.rect("C115")[0] - 4.0, u[3]))
    m.fill(eparts, (quiet[0], ybot, xr_edge, ymid), "output-side small parts at the IC's E pins: SRP / SRN filter, boost gate resistors (EVM R17, R3), REGN to DRV_SUP feed (EVM R120)", None, (m.rect("C129")[2] + 4.0, u[3]))
    sbox = (xl if A else col[2] + 0.2, ybot, m.rect("TP111")[0] - 0.2, ymid)
    m.fill(["J101"], sbox, "pack-A NTC header on the S edge of the quiet side (top entry), at the output end: the NTC pair arrives with the battery leads", 0, (m.rect("TP111")[0] - 4.0, ybot))
    m.fill(s_parts[1:], sbox, "quiet side below the IC's logic pins: FB divider and its switch (priority 10), ICHG / ILIM programming with their RC (priority 8), TS divider, pull-ups, test pads", None, (0.0, u[1] - 2.0))
    bx = m.box(list(m.parts))
    if A:
        m.port("PV_POS", bx[0], m.parts["C102"]["y"], "W", 7.3, 3.1, "PV input 7.3 A: 3.1 mm on 1 oz outer (trace_widths.md)")
        m.port("VBAT_SYS", bx[2], m.parts["JP101"]["y"], "E", 8, 3.5, "charger output to hub 8 A: 3.5 mm")
    else:
        m.port("PV_POS", m.parts["C103"]["x"], bx[1], "S", 7.3, 3.1, "PV input 7.3 A: 3.1 mm on 1 oz outer (trace_widths.md); enters under C103 at the S / W corner")
        m.port("VBAT_SYS", m.parts["JP101"]["x"], bx[1], "S", 8, 3.5, "charger output to hub 8 A: 3.5 mm; leaves at the S / E corner")
        m.port("charger output, alternative exit E at the link", bx[2], m.parts["JP101"]["y"], "E", 8, 3.5, "same net (VBAT_SYS): JP101 sits in the corner and touches both edges")
    m.keepout("12.0 mm tall zone (C101 to C103)", *col)
    m.keepout("12.0 mm tall zone (C104 to C107)", *m.box(["C104", "C105", "C106", "C107"]))
    bx = m.box(list(m.parts))
    m.port("GND", 0, bx[1], "S", 13.2, 6.9, "power ground returns through the plane under the stage; the IC pad star point is under U101")
    m.port("I2C_A / CHG_INT_N / STAT / PG / CE / ICHG_HI / VABS, +3V3_AON", m.parts["R123"]["x"], bx[1], "S", None, None, "all signal nets leave on the quiet side")
    m.port("CHG_TS (J101, NTC lead)", m.parts["J101"]["x"], bx[1], "S", None, None, "top-entry header: lead rises from the board")
    m.loop("buck input loop", ["C112", "Q101", "Q102"], "EVM Fig 3-2: C80 / Q1 / Q2; datasheet Table 9-1 priority 1")
    m.loop("buck input loop incl. 4.7 uF row", ["C109", "Q101", "Q102", "C110"], "EVM row C150 / C42 / C8 / C5 above Q1 / Q2")
    m.loop("boost output loop", ["C126", "Q103", "Q104"], "EVM C17 / Q4 / Q3; priority 2")
    m.loop("boost output loop incl. 10 uF row", ["C123", "Q103", "Q104", "C124"], "EVM row C28 / C40 / C29 / C56")
    m.keepout("pedestal contact zone: FETs 1.2 mm, inductor 6.5 mm; no part over 2.8 mm here", fb[0], m.rect("D103")[1], fo[2], top)
    m.note(EVM)
    m.note("bq25756.md section 9 Table 9-1 (p.71, p.72): priorities 1 and 2 = the two loops above, same side of the board, ceramics close to the FETs; 5 = gate-drive capacitors at the IC (N row); 6 / 7 = gate drive from the N pins straight up to each pair, HIDRV with its SW return, kept apart from LODRV; 8 = ILIM / ICHG / FSW resistors with short ground returns to the IC pad; 9 = Kelvin pairs from R101 (W) and R102 (E) round the outside, away from SW1 / SW2; 10 = FB top resistor fed from CHG_BAT at R102; 11 = smallest capacitor closest.")
    m.note("Pin sides of U101 follow the pin split in bq25756.md section 1 (p.3, p.80: 1-10 and 19-28 on the 6 mm sides, 11-18 and 29-36 on the 5 mm sides); pin-1 corner and counter-clockwise order to be confirmed on the footprint.")
    m.note("EVM hot-loop area: NOT FOUND (bq25756evm.md: the figures carry no scale), so the 1.2 x EVM limit of mega prompt 19.3 cannot be evaluated; the loop areas above are absolute estimates.")
    m.note("Coordinator note 1 / CRITIC H7: the seven 12.0 mm input polymers are inside this module, the four converter-side ones directly beside the buck pair.")
    m.need(("W side" if A else "S side, W corner") + ": PV_POS from PV protection (7.3 A, 3.1 mm). The 12 mm polymer zone is on the W / N outer edges: it must lie outside the lid pedestal (9.0 mm).")
    m.need(("E side, S corner" if A else "S side, E corner") + ": VBAT_SYS to the hub shunt (8 A, 3.5 mm), through JP101.")
    m.need("S side is the quiet side: signals to the MCU, NTC header; keep switching blocks away from it.")
    m.need("Centre band (FETs, inductor) needs the lid pedestal / gap pad above and unbroken ground below (EVM Fig 3-3).")
    if not A:
        m.problem("Variant b has input and output on the same SIDE (S), 55 to 60 mm apart, not on the same end: the stage keeps the EVM line (buck pair - inductor - boost pair), so the two ends of the line are that far apart. A same-END exit needs a 3.5 mm VBAT_SYS strip along the S edge of the board outside the module.")
        m.note("Variant b replaces the 97 x 34 'long' variant of the first round (30 Nov): no arrangement used it.")
    return m


def modules():
    return [build("a"), build("b")]
