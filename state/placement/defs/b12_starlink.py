"""B12 Starlink: input switch (LM74910-Q1) and 30 V boost (LM5123-Q1, two variants).
Boost mirrors lm5123evm.md section 7.3 Figure 5-1 (EVM guide p.14) and lm5123-q1.md section 9 (datasheet p.37, Figure 10-1 p.38).
Switch follows lm74910-q1.md section 9 (p.39, p.40, Figure 9-28)."""
from modlib import Module

EVMB = ("lm5123evm.md 7.3 Figure 5-1 (p.14): input ceramics in a row, sense resistor between that row and the inductor, "
        "FETs directly after the inductor (low side, then high side), 100 nF capacitors against the high-side FET, "
        "then the 4.7 uF group, polymers furthest out; U1 directly beside the FET block with BIAS / VCC / HB capacitors between it and the FETs; "
        "current-sense filter at the IC, compensation / VREF / RT packed on the far side")


DEPTH = {"a": 29.4, "b": 19.6}   # with the built lengths: about courtyard sum x 1.5 = 1633 mm2 (mega prompt 19.1)
LENGTH = {"a": 55.6, "b": 83.4}


def boost(variant):
    A = variant == "a"
    m = Module("b12_boost_" + variant, "B12", "B12 30 V boost, " + ("folded (input capacitors tucked under the sense resistor and inductor)" if A else "narrow strip (one line, input to output)"),
               variant_group="b12_boost", variant=variant)
    m.at("R1212", 0, 0, 90, "RS between the input ceramics and the inductor (EVM R3 / R2); Kelvin pair from the inner pad edges (EVM Fig 5-2 Kelvin vias)")
    m.next("L1201", "R1212", "E", 0.2, 0, 0, "terminal 1 W (sense resistor), terminal 2 E (switch node)")
    lt = m.rect("L1201")
    if A:
        cin = m.flow(["C1209", "C1210", "C1211", "C1212"], m.rect("R1212")[0], lt[1] - 0.1, 13.0, "CIN ceramics in a row directly under RS and the inductor's input terminal: loop CIN - RS - L as small as possible (layout item 3)", 90)
        m.next("C1213", cin, "S", 0.1, 0, 0, "CIN polymer under the ceramic row at the input corner (EVM C2), damps the input tank", align="lo")
    else:
        cin = m.flow(["C1209", "C1210", "C1211", "C1212"], m.rect("R1212")[0] - 0.1 - 4.6, lt[3], 4.6, "CIN ceramics in a column beyond RS: loop CIN - RS - L as small as possible (layout item 3)")
        m.next("C1213", cin, "W", 0.2, 90, 0, "CIN polymer on the input end (EVM C2)", align="hi")
    m.next("Q1203", "L1201", "E", 0.3, 180, 0, "QL against the inductor's SW terminal: drain (SW) W, source (PGND) E", align="hi")
    m.next("Q1204", "Q1203", "S", 0.1, 0, 0, "QH under QL: source (SW) W on the same SW strip, drain (SL_30V) E")
    fb = m.box(["Q1203", "Q1204"])
    m.at("C1224", fb[2] + 0.73 + 0.05, m.rect("Q1203")[1] + 0.2, 90, "100 nF bridging QL source (PGND, N pad) and QH drain (SL_30V, S pad) at the FET edge: the smallest switching loop (layout item 2; EVM 100 nF column against the high-side FET)")
    m.next("C1225", "C1224", "S", 0.2, 90, 0, "second 100 nF against the QH drain")
    x4 = m.rect("C1224")[2] + 0.1
    yt = lt[3]
    m.flow(["C1226", "C1227", "C1228", "C1229", "C1230", "C1231", "C1232", "C1233"], x4, yt, 9.3, "4.7 uF COUT group in the next columns after the 100 nF pair (EVM C25, C26, C24, C33)")
    cb = m.box(["C1226", "C1233"])
    pw, pl = m._dims(m.parts["C1213"]["kind"], 90)
    m.at("C1234", cb[2] + 0.1 + 4.48, yt - 6.28, 90, "COUT polymer, furthest from the FETs (EVM C3 / C4); 12.0 mm tall: on the output end")
    m.next("C1235", "C1234", "E", 0, 90, 0, "second COUT polymer, 12.0 mm tall")
    m.next("U1202", "Q1204", "S", 3.5, 180, 0, "directly below the FET block (EVM U1). rot 180: pins 6-10 (SW, HB, BIAS, VCC, PGND) face N to the FETs; 1-5 (CSP, CSN, VOUT, PGOOD, HO) face E; 11-15 (LO .. RT) face W; 16-20 (VREF .. COMP) face S")
    m.next("C1217", "U1202", "N", 0, 90, 1.97, "CHB bootstrap at pin 7, between the IC and the FETs (EVM C36; layout item 1)")
    m.next("C1214", "U1202", "N", 0, 90, 0, "CBIAS at pin 8 (EVM C35; layout item 1)")
    m.next("C1216", "U1202", "N", 0, 90, -1.97, "CVCC at pin 9, as close as possible (EVM C44; layout item 1)")
    m.next("C1223", "U1202", "E", 0, 0, 0, "CVOUT at pin 3 (layout item 1)", align="lo")
    m.next("C1215", "U1202", "E", 0, 0, 0, "CCS across CSP / CSN at pins 1 / 2: the Kelvin pair from RS ends here (EVM C27; layout item 4)", align="hi")
    for c, s, p in (("C1217", "N", "7 HB"), ("C1214", "N", "8 BIAS"), ("C1216", "N", "9 VCC"), ("C1223", "E", "3 VOUT/SENSE"), ("C1215", "E", "1/2 CSP-CSN")):
        m.decouple(c, "U1202", p, s, 2.0)
    u = m.rect("U1202")
    bx = m.box(list(m.parts))
    x0, y1 = bx[0], bx[3]
    x1 = max(bx[2], x0 + LENGTH[variant])
    area = (x0, y1 - DEPTH[variant], x1, y1)
    m.at("JP1201", x1 - 6.35, area[1] + 1.95, 0, "output end: source selector link at the exit (REL-009 / 16.4)")
    m.next("TP1202", "JP1201", "W", 0.1, 0, 0, "dummy-load pads at the output", align="lo")
    uc = ((u[0] + u[2]) / 2, (u[1] + u[3]) / 2)
    m.fill(["R1213", "R1214", "R1224", "R1221", "R1222", "TP1204", "R1225", "C1236"], area, "right of the IC: current-sense filter resistors (EVM R5, R6), QH gate resistor, PGOOD divider, VCC test pad; not fitted snubber R + C across QH (EVM R1, C1)", None, (uc[0] + 6.5, uc[1]))
    m.fill(["R1223", "R1219", "C1218", "R1220", "TP1203"], area, "left of the IC: QL gate resistor on the LO pin side, UVLO / EN parts (EVM R15, R21, C37 left of U1), SW test pad", None, (uc[0] - 5.5, uc[1]))
    m.fill(["R1215", "R1216", "R1217", "C1220", "R1218", "C1221", "C1222", "C1219"], area, "analogue parts on the IC's S pins over a common analogue ground: RT, VREF / TRK divider, compensation, soft start (layout item 7; EVM bottom and left of U1)", None, (uc[0], u[1] - 2.0))
    m.fill(["R1226", "R1227", "D1203", "TP1201"], area, "output end: bleed and sense divider with its clamp; SL_VIN test pad", None, (m.rect("TP1202")[0] - 3, area[1] + 2))
    # third round (CRITIC M2): CSP / CSN capacitor and the two gate resistors re-seated from pad positions
    for c_ in ("C1215", "C1223", "R1223", "R1224"):
        del m.parts[c_]
    m.hug("C1215", "U1202", 1, "CCS across CSP / CSN AT pins 1 / 2, pad to pin: the Kelvin pair from RS ends here (EVM C27; layout item 4)")
    m.hug("C1223", "U1202", 3, "CVOUT at pin 3, next after CCS (layout item 1)")
    m.hug("R1223", "Q1203", 4, "QL gate resistor AT the gate pad, on the line from the LO pin (lm5123-q1.md layout items 5, 6)")
    # fourth round: the hug found no free place at the gate and left R1224 W of the IC (detour 4.4 mm). It now stands upright in the slot between the SW test pad
    # and the CVCC capacitor, directly under the Q1204 gate pad: HO pin -> pad 1 (S) -> pad 2 (N) -> gate, 2 mm from the gate pad.
    m.at("R1224", m.rect("C1216")[0] - 0.74, m.rect("L1201")[1] - 1.50, 90, "QH gate resistor upright under the Q1204 gate pad, between the HO pin and the gate (lm5123-q1.md layout item 5)")
    _why = m.parts["R1219"]["why"]
    _at = (m.parts["R1219"]["x"], m.parts["R1219"]["y"])
    del m.parts["R1219"]      # poured before R1224 took its place: poured again next to where it was
    m.fill(["R1219"], area, _why, None, _at)
    m.gate("U1202", 11, "R1223", "Q1203", 4.0)
    m.gate("U1202", 5, "R1224", "Q1204", 4.0)
    q3, q4 = m.parts["Q1203"], m.parts["Q1204"]
    m.lid("boost pair Q1203 + Q1204", min(q3["x"], q4["x"]) - 3.075, min(q3["y"], q4["y"]) - 2.575, max(q3["x"], q4["x"]) + 3.075, max(q3["y"], q4["y"]) + 2.575, ["Q1203", "Q1204"])
    m.far("TP1203", ["SL_CSP", "SL_CSN", "SL_COMP", "SL_VREF", "SL_RT"], 4.0, "CRITIC M2: SW test pad away from the sense pair and the compensation parts (distance is my figure)")
    bx = m.box(list(m.parts))
    m.port("SL_VIN", bx[0], m.parts["C1213"]["y"], "W", 7.5, 3.2, "boost input 7.5 A: 3.2 mm on 1 oz outer")
    m.port("SL_30V / SL_OUT", bx[2], m.parts["JP1201"]["y"], "E", 2.2, 0.6, "30 V rail 2.2 A: 0.6 mm; to D1204 and J1201")
    m.port("SL_OUT alternative exit S at the selector", m.parts["JP1201"]["x"], bx[1], "S", 2.2, 0.6)
    m.port("VLOAD (JP1201 bypass position)", bx[2], m.parts["JP1201"]["y"] - 1.5, "E", 2.2, 0.6, "boost bypass option of the selector link")
    m.port("GND", m.parts["U1202"]["x"], bx[1], "S", 7.5, 3.2)
    m.port("SL_BOOST_EN / SL_PG / SL_VOUT_SENSE, +3V3_AON", m.parts["R1215"]["x"], bx[1], "S")
    m.loop("switching loop COUT - QH - QL", ["C1224", "Q1204", "Q1203"], "EVM Fig 5-1 / 7.4 item 1: 100 nF against the high-side FETs")
    m.loop("switching loop incl. first 4.7 uF", ["C1226", "Q1204", "Q1203"], "EVM 4.7 uF column")
    m.loop("input loop CIN - RS - L - QL", ["C1210", "R1212", "L1201", "Q1203"], "layout item 3")
    m.keepout("12.0 mm tall zone (2 x 100SXV15M)", *m.box(["C1234", "C1235"]))
    m.keepout("pedestal contact zone (FETs under their lid block, inductor L1201 under the pedestal)", *m.box(["L1201", "Q1203", "Q1204"]))
    m.note(EVMB)
    m.note("lm5123-q1.md section 9 (p.37): 1 CVCC / CBIAS / CHB / CVOUT at the pins; 2 switching loop COUT - QH - QL smallest, copper at the QH drain for heat; 3 loop CIN - RS - LM small; 4 CSP / CSN pair parallel, ground around it; 5 VOUT, HO, SW in parallel, short; 6 LO and PGND in parallel to the QL source; 7 small analogue parts close, common analogue ground; 8 / 9 PGND and AGND joined under the device, vias under EP; 10 COUT and CIN grounds not joined under the device.")
    m.note("Pin sides of U1202: counter-clockwise numbering assumed for the RGR package (5 pins per side, lm5123-q1.md pin table); confirm the pin-1 corner on the footprint.")
    m.note("EVM hot-loop area NOT FOUND (lm5123evm.md 7.1: no scale on the figures): the 1.2 x rule cannot be evaluated.")
    m.note("J1201 and the output TVS D1204 are in conn_starlink (the TVS belongs at the header, REL-005).")
    m.need("W side: SL_VIN from the Starlink input switch (7.5 A, 3.2 mm).")
    m.need("E side: 30 V to the Starlink header through JP1201 (2.2 A); the selector's bypass position needs VLOAD brought to it.")
    m.need("The two 12.0 mm output polymers sit at the E end: outside the 9.0 mm lid pedestal (CRITIC C1).")
    m.need("S side quiet: analogue ground island under the IC's S pins; no switching copper there.")
    if A:
        m.problem("The 40 x 30 mm asked for in the first packing round is not reachable with the KiCad courtyards: the courtyard sum is now 1088 mm2 (936 with the estimated courtyards), so 40 x 30 would be 91 % full. The folded form at the 19.1 budget (67 %) is 55.6 x 29.4; the same arrangement closes up to about 54 x 27 (75 %) if a 3 mm routing corridor is left free along its S and E sides.")
    return m


def switch():
    m = Module("b12_switch", "B12", "B12 Starlink input switch (LM74910-Q1 ideal diode + breaker)")
    m.at("R1201", 0, 0, 0, "RSENSE between the two FETs on the VOUT side of Q1 (Figure 9-28): Kelvin pair to CS+ / CS- straight down to the IC (layout item 4)")
    m.next("Q1201", "R1201", "W", 0.3, 0, 0, "Q1 ideal-diode FET on the VIN plane to the left: source (VLOAD) W, drain E (Figure 9-28)")
    m.next("Q1202", "R1201", "E", 0.3, 180, 0, "Q2 disconnect FET to the right: drain W at RSENSE, source (SL_VIN) E (Figure 9-28)")
    m.next("U1201", "R1201", "S", 3.5, 0, 0, "below RSENSE, between the FETs. rot 0: pins 19-24 (CS-, CS+, VS, CAP, C) face N to RSENSE; 1-6 (DGATE, A ..) face W to Q1; 13-18 (HGATE, OUT, ISCP) face E to Q2; 7-12 (TMR, IMON, ILIM, FLT) face S (layout items 1, 2, 5)")
    m.next("C1202", "U1201", "N", 0, 90, 0.0, "CVS at pin 22, close to VS and chip ground (layout item 7; Figure 9-28: CVCAP and CVS at pins 22 to 23)")
    m.next("C1203", "U1201", "N", 0, 90, -1.75, "CCAP at pins 23 / 22; on the IC, not on the FET copper (layout item 8)")
    m.next("R1202", "U1201", "N", 0, 90, 1.75, "RSET at CS+ (pin 20), IC end of the Kelvin pair")
    m.next("C1201", "U1201", "W", 0, 90, 0, "CA at pin 2", align="hi")
    m.next("C1204", "U1201", "E", 0, 90, 0, "COUT pin capacitor at pin 15")
    for c, s, p in (("C1202", "N", "22 VS"), ("C1203", "N", "23 CAP"), ("C1201", "W", "2 A"), ("C1204", "E", "15 OUT")):
        m.decouple(c, "U1201", p, s, 2.0)
    u = m.rect("U1201")
    m.next("D1201", "Q1202", "E", 0.2, 90, 0, "SL_VIN negative clamp Schottky at the switch output (transient parts close, layout item 6)")
    # round 20: second negative clamp Q1203 (SQJA36EP as a body diode: drain SL_VIN, source + gate GND) and its ceramic C1210 beside D1201 at the output (B12_starlink.yaml roles)
    m.next("Q1203", "D1201", "E", 0.2, 180, 0, "second negative clamp at the OUT pin, beside D1201: drain (SL_VIN) W toward the switch output, source and gate (GND) E")
    bx = m.box(list(m.parts))
    area = (bx[0], bx[3] - 14.5, bx[2], bx[3])
    q3 = m.rect("Q1203")
    m.next("C1210", "Q1203", "S", 0.1, 0, 0, "1 uF ceramic at the SL_VIN clamp, beside D1201 and Q1203 (starlink_kick.md change 3)", align="lo")
    uy = (u[1] + u[3]) / 2
    m.fill(["R1207", "R1208", "C1207", "R1211"], area, "left of the IC: UVLO ladder from pin 3 / 4, SL_SW_EN pull-down at pin 6", None, (m.rect("C1201")[0] - 3, uy))
    m.fill(["R1203", "R1209", "C1206"], area, "right of the IC: RISCP at pin 18, HGATE slew parts RG / Cdvdt at pin 14 (short gate trace, layout item 5)", None, (m.rect("C1204")[2] + 3, uy))
    m.fill(["R1204", "R1205", "R1206", "C1208", "D1202", "C1205", "R1210"], area, "beside the IC's S pins: RILIM, RIMON with its ADC filter and clamp, CTMR, fault pull-up", None, ((u[0] + u[2]) / 2, u[1]))
    # round 20 (R19.3 `zones`): the force-on jumper JP1203 (low-voltage connector) stood 1.2 mm from R1209 (SL_DVDT, a pad at the switched battery voltage); it now stands at the
    # module's far E end under Q1203, its nearest pad 3 mm or more from every SL_ pad of the gate network; its series resistor R1228 beside it
    r9 = m.rect("R1209")
    jx = max(r9[2] + 3.0 + 1.77, q3[0] + 1.77)
    m.at("JP1203", jx + 1.0, area[1] + 3.05, 90, "Starlink force-on jumper (2-pin header, REL-009) at the E end under the second clamp, 3 mm or more from the gate network's pads")
    m.next("R1228", "JP1203", "E", 0.2, 90, 0, "force-on series resistor beside the jumper")
    bx = m.box(list(m.parts))
    m.port("VLOAD", bx[0], m.parts["Q1201"]["y"], "W", 7.5, 3.2, "Starlink input 7.5 A: 3.2 mm on 1 oz outer")
    m.port("SL_VIN", bx[2], m.parts["Q1202"]["y"], "E", 7.5, 3.2)
    m.port("GND", m.parts["U1201"]["x"], bx[1], "S", 7.5, 3.2)
    m.port("SL_SW_EN / SL_FLT_N / SL_IMON, +3V3_AON", m.parts["R1204"]["x"], bx[1], "S")
    m.keepout("exposed pad of U1201 is RTN: isolated copper island, not the ground plane (lm74910-q1.md p.4)", *m.rect("U1201"))
    m.note("lm74910-q1.md section 9 (p.39, p.40) items 1 to 9 and Figure 9-28: Q1 on the VIN plane left, RSENSE and Q2 to the right on the VOUT plane, CVCAP and CVS at pins 22 to 23. Item 8 (charge-pump capacitor away from the MOSFET): C1203 is on the IC's N edge, 3 mm from the FET copper, not on it.")
    m.note("Pin sides: counter-clockwise numbering assumed for RGE24 (6 per side, lm74910-q1.md pin table); confirm on the footprint.")
    m.need("W side: VLOAD from the load disconnect (7.5 A, 3.2 mm). E side: SL_VIN to the boost (7.5 A). In line with the power flow; put it directly on the boost's W side.")
    m.need("FET tabs carry about 7.5 A: thermal vias and copper N of the FET row.")
    return m


def header():
    """Round 20: the Starlink header GROUP built from the netlist (B12_starlink.yaml since D-022: J1201 Mini-Fit Jr 2, one two-pad link JP1201, C1209, R1226 / R1227 / D1203,
    TP1201, TP1202, the NOT FITTED damping pair R1229 / C1211). Replaces the script-made round-13 file with its seven provisional references (scripts/make_conn_starlink_dir.py,
    kept, no longer run). Arrangement as that file: TVS upright beside the pin rows, link upright behind the header over the + pin, small parts in the column beside the body."""
    from conn_ui import conn, MFN
    from modlib import pad_at

    def extra(m):
        j = m.rect("J1201")
        plus = pad_at(m, "J1201", "SL_OUT")
        for r in (90, 270):
            m.at("JP1201", plus[0], j[3] + 0.1 + 3.75, r, "isolation link in the Starlink output (REL-006), one two-pad CSS2H-2512R-1L00F upright behind the header: pad 2 (SL_OUT) over the + pin, pad 1 (SL_VIN) at the back where the switch output arrives")
            if pad_at(m, "JP1201", "SL_OUT")[1] < m.parts["JP1201"]["y"]:
                break
            del m.parts["JP1201"]
        for r in (90, 270):
            m.at("D1204", j[2] + 0.1 + 3.35, plus[1] - 1.5, r, "output TVS upright directly beside the header's pin rows, cathode at the + row (REL-005; SMDJ16A)")
            if pad_at(m, "D1204", "SL_OUT")[1] > m.parts["D1204"]["y"]:
                break
            del m.parts["D1204"]
        col = (j[2] + 0.1, j[1] + 0.1, j[2] + 0.1 + 8.3, m.rect("JP1201")[3])
        d = m.rect("D1204")
        m.fill(["TP1202"], col, "dummy-load pad pair on SL_VIN / GND (bench load with the link out), not populated", None, (d[0] + 4.1, j[1] + 1.7))
        m.fill(["C1209"], col, "4.7 uF 100 V ceramic on SL_OUT at the header, against the TVS", None, (d[0] + 2.3, d[1] - 1.6))
        m.fill(["R1226", "R1227", "D1203"], col, "sense divider SL_OUT to SL_VOUT_SENSE with its clamp, under the ceramic", None, (d[0] + 4.0, d[1] - 5.0))
        m.fill(["R1229", "C1211"], col, "NOT FITTED damping pair SL_OUT - SL_DAMP - GND at J1201 (starlink_kick.md, bench test B4)", None, (d[0] + 4.0, d[3] + 2.5))
        m.fill(["TP1201"], col, "test point SL_VIN (switch side of the link)", None, (d[0] + 1.3, d[3] + 6.5))
        lp = pad_at(m, "JP1201", "SL_OUT")
        m.keepout("LANE name=slout net=SL_OUT amps=6 layer=top dir=y node=J1201 :: SL_OUT from the link's header-side pad down onto the header's + pin: 2.5 mm of top copper for 6 A (2.4 mm by the formula of trace_widths.py)",
                  plus[0] - 1.25, plus[1] - 0.9, plus[0] + 1.25, lp[1] + 0.9)
    m = conn("conn_starlink_dir", "B12", "J1201", "Starlink header GROUP, direct from the battery (D-022): Mini-Fit Jr 2 circuit right-angle, output TVS, isolation link, 4.7 uF, sense divider + clamp, damping footprints, test pads", 3.5, 23.4,
             [("SL_VIN (switch output onto the link's pad 1)", 0.0, 6.0, 2.4), ("GND", -1.5, 6.0, 2.4)],
             "Starlink header on its edge: Mini-Fit Jr 2 circuit (the dock header's part); circuit 1 = GND, circuit 2 = SL_OUT", extra=extra, notes=MFN)
    m.variant_group, m.variant = "conn_starlink", "dir"
    return m


def modules():
    return [switch(), header()]      # round 19: the 30 V boost is out of the netlist (D-022 applied in B12_starlink.yaml); b12_boost_a.json is the round-18 file, kept only as the dropped scope marker
