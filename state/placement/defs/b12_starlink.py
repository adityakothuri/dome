"""B12 Starlink: input switch (LM74910-Q1) and 30 V boost (LM5123-Q1, two variants).
Boost mirrors lm5123evm.md section 7.3 Figure 5-1 (EVM guide p.14) and lm5123-q1.md section 9 (datasheet p.37, Figure 10-1 p.38).
Switch follows lm74910-q1.md section 9 (p.39, p.40, Figure 9-28)."""
from modlib import Module

EVMB = ("lm5123evm.md 7.3 Figure 5-1 (p.14): input ceramics in a row, sense resistor between that row and the inductor, "
        "FETs directly after the inductor (low side, then high side), 100 nF capacitors against the high-side FET, "
        "then the 4.7 uF group, polymers furthest out; U1 directly beside the FET block with BIAS / VCC / HB capacitors between it and the FETs; "
        "current-sense filter at the IC, compensation / VREF / RT packed on the far side")


def boost(variant):
    A = variant == "a"
    m = Module("b12_boost_" + variant, "B12", "B12 30 V boost, " + ("compact (inductor above the FETs, as the EVM)" if A else "long (one line, input to output)"),
               variant_group="b12_boost", variant=variant)
    if A:
        m.at("L1201", 0, 0, 90, "terminal 1 N (sense resistor), terminal 2 S (switch node): the EVM's inductor above the FET block")
        m.next("R1212", "L1201", "N", 0.2, 0, 0, "RS between the input ceramics and the inductor (EVM R3 / R2 under the ceramic row); Kelvin pair from the inner pad edges (EVM Fig 5-2 Kelvin vias)")
        b = m.rect("R1212")
        m.flow(["C1209", "C1210", "C1211", "C1212"], m.rect("L1201")[0], b[3] + 0.1, 13.3, "CIN ceramics in a row beyond RS: loop CIN - RS - L as small as possible (layout item 3)", 90, False)
        m.next("C1213", "L1201", "W", 0.3, 0, 0, "CIN polymer between the input side and the inductor (EVM C2), damps the input tank", align="hi")
        m.next("Q1203", "L1201", "S", 0.3, 90, 0, "QL directly under the inductor's SW terminal: drain (SW) N, source (PGND) S (EVM Q3 / Q4)", align="lo")
        m.next("Q1204", "Q1203", "E", 0.2, 0, 0, "QH beside QL: source (SW) W, drain (SL_30V) E toward the output capacitors (EVM Q2 / Q1)", align="hi")
        m.next("C1224", "Q1204", "E", 0, 0, 0, "100 nF against the QH drain: closes the switching loop COUT - QH - QL on the top layer (EVM C21..C19 column; layout item 2)", align="hi")
        m.next("C1225", "C1224", "S", 0, 0, 0, "second 100 nF against the QH drain")
        m.next("R1225", "C1225", "S", 0, 0, 0, "not fitted snubber resistor across QH (EVM R1)", align="lo")
        x4 = max(m.rect("C1224")[2], m.rect("R1225")[2]) + 0.1
        yt = m.rect("Q1204")[3]
        m.flow(["C1226", "C1227", "C1228", "C1229", "C1230", "C1231", "C1232", "C1233"], x4, yt, 8.5, "4.7 uF COUT group in the next columns after the 100 nF pair (EVM C25, C26, C24, C33)")
        cb = m.box(["C1226", "C1233"])
        m.at("C1234", cb[2] - 4.9, yt + 0.3 + 4.5, 0, "COUT polymer, furthest from the FETs, 'further right and up' as EVM C3 / C4; 12.0 mm tall: at the outer corner")
        m.next("C1235", "C1234", "N", 0, 0, 0, "second COUT polymer, 12.0 mm tall, stacked on the same outer edge")
        m.next("U1202", "Q1203", "S", 3.2, 180, 2.0, "directly below the FET block (EVM U1). rot 180: pins 6-10 (SW, HB, BIAS, VCC, PGND) face N to the FETs; 1-5 (CSP, CSN, VOUT, PGOOD, HO) face E; 11-15 (LO, MODE, UVLO, SYNC, RT) face W; 16-20 (VREF, SS, TRK, AGND, COMP) face S")
    else:
        m.at("L1201", 0, 0, 0, "terminal 1 W (sense resistor), terminal 2 E (switch node)")
        m.next("R1212", "L1201", "W", 0.2, 90, 0, "RS between the input ceramics and the inductor (EVM R3 / R2); Kelvin pair from the inner pad edges")
        m.flow(["C1209", "C1210", "C1211", "C1212"], m.rect("R1212")[0] - 0.1 - 4.2, m.rect("L1201")[3], 4.2, "CIN ceramics in a column beyond RS: loop CIN - RS - L as small as possible (layout item 3)")
        m.next("C1213", "C1210", "W", 0.2, 0, 0, "CIN polymer on the input end (EVM C2)", align="hi")
        m.next("Q1203", "L1201", "E", 0.3, 180, 0, "QL against the inductor's SW terminal: drain (SW) W, source (PGND) E", align="hi")
        m.next("Q1204", "Q1203", "S", 0.1, 0, 0, "QH under QL: source (SW) W on the same SW strip, drain (SL_30V) E")
        fb = m.box(["Q1203", "Q1204"])
        m.at("C1224", fb[2] + 0.65, m.rect("Q1203")[1] + 0.2, 90, "100 nF bridging QL source (PGND, N pad) and QH drain (SL_30V, S pad) at the FET edge: the smallest switching loop (layout item 2; EVM 100 nF column against the high-side FET)")
        m.next("C1225", "C1224", "S", 0.2, 90, 0, "second 100 nF against the QH drain")
        x4 = m.rect("C1224")[2] + 0.1
        yt = m.rect("L1201")[3]
        m.flow(["C1226", "C1227", "C1228", "C1229", "C1230", "C1231", "C1232", "C1233"], x4, yt, 8.5, "4.7 uF COUT group in the next columns after the 100 nF pair (EVM C25, C26, C24, C33)")
        cb = m.box(["C1226", "C1233"])
        m.at("C1234", cb[2] + 0.1 + 4.5, yt - 4.9, 90, "COUT polymer, furthest from the FETs (EVM C3 / C4); 12.0 mm tall: on the output end")
        m.next("C1235", "C1234", "E", 0, 90, 0, "second COUT polymer, 12.0 mm tall")
        m.next("U1202", "Q1204", "S", 3.2, 180, 0, "directly below the FET block (EVM U1). rot 180: pins 6-10 (SW, HB, BIAS, VCC, PGND) face N to the FETs; 1-5 (CSP, CSN, VOUT, PGOOD, HO) face E; 11-15 (LO .. RT) face W; 16-20 (VREF .. COMP) face S")
    if A:
        m.next("C1236", "R1225", "S", 0, 0, 0, "not fitted snubber capacitor (EVM C1)", align="lo")
    m.next("C1217", "U1202", "N", 0, 90, 0, "CHB bootstrap at pin 7, between the IC and the FETs (EVM C36; layout item 1)", align="hi")
    m.next("C1214", "U1202", "N", 0, 90, 0, "CBIAS at pin 8 (EVM C35; layout item 1)")
    m.next("C1216", "U1202", "N", 0, 90, 0, "CVCC at pin 9, as close as possible (EVM C44; layout item 1)", align="lo")
    m.next("C1223", "U1202", "E", 0, 0, 0, "CVOUT at pin 3 (layout item 1)", align="lo")
    m.next("C1215", "U1202", "E", 0, 0, 0, "CCS across CSP / CSN at pins 1 / 2: the Kelvin pair from RS ends here (EVM C27; layout item 4)", align="hi")
    for c, s, p in (("C1217", "N", "7 HB"), ("C1214", "N", "8 BIAS"), ("C1216", "N", "9 VCC"), ("C1223", "E", "3 VOUT/SENSE"), ("C1215", "E", "1/2 CSP-CSN")):
        m.decouple(c, "U1202", p, s, 2.0)
    u = m.rect("U1202")
    e = ["R1213", "R1214", "R1224", "R1221", "R1222", "TP1204"] + ([] if A else ["R1225", "C1236"])
    m.flow(e, m.rect("C1215")[2] + 0.05, u[3] + 0.5, 6.0, "right of the IC: current-sense filter resistors (EVM R5, R6), QH gate resistor, PGOOD divider, VCC test pad")
    w = ["R1223", "R1219", "C1218", "R1220", "TP1203"]
    m.flow(w, u[0] - 0.05 - 5.3, u[3] + 0.5, 5.3, "left of the IC: QL gate resistor on the LO pin side, UVLO / EN parts (EVM R15, R21, C37 left of U1), SW test pad")
    s = ["R1215", "R1216", "R1217", "C1220", "R1218", "C1221", "C1222", "C1219"]
    ys = min(u[1], m.box(e)[1], m.box(w)[1]) - 0.05
    m.flow(s, m.box(w)[0], ys, 14.0, "analogue parts on the IC's S pins over a common analogue ground: RT, VREF / TRK divider, compensation, soft start (layout item 7; EVM bottom and left of U1)")
    bx = m.box(list(m.parts))
    if A:
        xo = cb[0]
        m.flow(["JP1201", "R1226", "R1227", "D1203", "TP1202", "TP1201"], xo, cb[1] - 0.1, bx[2] - xo, "output end: source selector link at the exit (REL-009 / 16.4), bleed and sense divider with its clamp, dummy-load pads, SL_VIN test pad")
    else:
        m.flow(["JP1201", "R1226", "R1227", "D1203", "TP1202", "TP1201"], max(cb[0], m.box(e)[2] + 0.2), cb[1] - 0.1, bx[2] - max(cb[0], m.box(e)[2] + 0.2), "output end: source selector link at the exit (REL-009 / 16.4), bleed and sense divider with its clamp, dummy-load pads, SL_VIN test pad")
    bx = m.box(list(m.parts))
    m.port("SL_VIN", bx[0], m.parts["C1213"]["y"], "W", 7.5, 3.2, "boost input 7.5 A: 3.2 mm on 1 oz outer")
    m.port("SL_30V / SL_OUT", bx[2], m.parts["JP1201"]["y"], "E", 2.2, 0.6, "30 V rail 2.2 A: 0.6 mm; to D1204 and J1201")
    m.port("VLOAD (JP1201 bypass position)", bx[2], m.parts["JP1201"]["y"] - 1.5, "E", 2.2, 0.6, "boost bypass option of the selector link")
    m.port("GND", m.parts["U1202"]["x"], bx[1], "S", 7.5, 3.2)
    m.port("SL_BOOST_EN / SL_PG / SL_VOUT_SENSE, +3V3_AON", m.parts["R1215"]["x"], bx[1], "S")
    m.loop("switching loop COUT - QH - QL", ["C1224", "Q1204", "Q1203"], "EVM Fig 5-1 / 7.4 item 1: 100 nF against the high-side FETs")
    m.loop("switching loop incl. first 4.7 uF", ["C1226", "Q1204", "Q1203"], "EVM 4.7 uF column")
    m.loop("input loop CIN - RS - L", ["C1210", "R1212", "L1201"], "layout item 3")
    m.keepout("12.0 mm tall zone (2 x 100SXV15M)", *m.box(["C1234", "C1235"]))
    m.keepout("pedestal contact zone: FETs 1.1 mm, inductor 6.5 mm", *m.box(["L1201", "Q1203", "Q1204"]))
    m.note(EVMB)
    m.note("lm5123-q1.md section 9 (p.37): 1 CVCC / CBIAS / CHB / CVOUT at the pins; 2 switching loop COUT - QH - QL smallest, copper at the QH drain for heat; 3 loop CIN - RS - LM small; 4 CSP / CSN pair parallel, ground around it; 5 VOUT, HO, SW in parallel, short; 6 LO and PGND in parallel to the QL source; 7 small analogue parts close, common analogue ground; 8 / 9 PGND and AGND joined under the device, vias under EP; 10 COUT and CIN grounds not joined under the device.")
    m.note("Pin sides of U1202: counter-clockwise numbering assumed for the RGR package (5 pins per side, lm5123-q1.md pin table); confirm the pin-1 corner on the footprint.")
    m.note("EVM hot-loop area NOT FOUND (lm5123evm.md 7.1: no scale on the figures): the 1.2 x rule cannot be evaluated.")
    m.note("J1201 and the output TVS D1204 are in conn_starlink (the TVS belongs at the header, REL-005).")
    m.need("W side: SL_VIN from the Starlink input switch (7.5 A, 3.2 mm).")
    m.need("E side: 30 V to the Starlink header through JP1201 (2.2 A); the selector's bypass position needs VLOAD brought to it.")
    m.need("The two 12.0 mm output polymers sit at the " + ("NE corner" if A else "E end") + ": outside the 9.0 mm lid pedestal (CRITIC C1).")
    m.need("S side quiet: analogue ground island under the IC's S pins; no switching copper there.")
    if A:
        m.problem("Variant a keeps the EVM positions (QH drain faces the capacitors; PGND returns to the QL source under QH through the plane). Its three loop parts are nearly in one line, so the centre-polygon estimate (a few mm2) understates the real loop, which is about the QH footprint (roughly 35 mm2, my estimate from the 6.15 x 5.15 body). Variant b, where the 100 nF pair bridges QL source and QH drain directly, is the tighter arrangement; its box is also smaller. The compact variant also leaves about 45 % of its box empty (lower-left corner under the input polymer).")
    return m


def switch():
    m = Module("b12_switch", "B12", "B12 Starlink input switch (LM74910-Q1 ideal diode + breaker)")
    m.at("R1201", 0, 0, 0, "RSENSE between the two FETs on the VOUT side of Q1 (Figure 9-28): Kelvin pair to CS+ / CS- straight down to the IC (layout item 4)")
    m.next("Q1201", "R1201", "W", 0.3, 0, 0, "Q1 ideal-diode FET on the VIN plane to the left: source (VLOAD) W, drain E (Figure 9-28)")
    m.next("Q1202", "R1201", "E", 0.3, 180, 0, "Q2 disconnect FET to the right: drain W at RSENSE, source (SL_VIN) E (Figure 9-28)")
    m.next("U1201", "R1201", "S", 3.2, 0, 0, "below RSENSE, between the FETs. rot 0: pins 19-24 (CS-, CS+, VS, CAP, C) face N to RSENSE; 1-6 (DGATE, A ..) face W to Q1; 13-18 (HGATE, OUT, ISCP) face E to Q2; 7-12 (TMR, IMON, ILIM, FLT) face S (layout items 1, 2, 5)")
    m.next("C1202", "U1201", "N", 0, 90, 0.3, "CVS at pin 22, close to VS and chip ground (layout item 7; Figure 9-28: CVCAP and CVS at pins 22 to 23)")
    m.next("C1203", "U1201", "N", 0, 90, 0, "CCAP at pins 23 / 22; on the IC, not on the FET copper (layout item 8)", align="lo")
    m.next("R1202", "U1201", "N", 0, 90, 0, "RSET at CS+ (pin 20), IC end of the Kelvin pair", align="hi")
    m.next("C1201", "U1201", "W", 0, 90, 0, "CA at pin 2", align="hi")
    m.next("C1204", "U1201", "E", 0, 90, 0, "COUT pin capacitor at pin 15")
    for c, s, p in (("C1202", "N", "22 VS"), ("C1203", "N", "23 CAP"), ("C1201", "W", "2 A"), ("C1204", "E", "15 OUT")):
        m.decouple(c, "U1201", p, s, 2.0)
    u = m.rect("U1201")
    m.flow(["R1207", "R1208", "C1207", "R1211"], m.rect("C1201")[0] - 5.25, u[3] + 0.6, 5.2, "left of the IC: UVLO ladder from pin 3 / 4, SL_SW_EN pull-down at pin 6")
    m.flow(["R1203", "R1209", "C1206"], m.rect("C1204")[2] + 0.05, u[3] + 0.6, 5.2, "right of the IC: RISCP at pin 18, HGATE slew parts RG / Cdvdt at pin 14 (short gate trace, layout item 5)")
    m.flow(["R1204", "R1205", "R1206", "C1208", "D1202", "C1205", "R1210"], m.rect("R1207")[0], min(u[1], m.box(["R1207", "R1208", "C1207", "R1211"])[1]) - 0.05, 15.0, "below the IC's S pins: RILIM, RIMON with its ADC filter and clamp, CTMR, fault pull-up")
    m.next("D1201", "Q1202", "E", 0.2, 90, 0, "SL_VIN negative clamp Schottky at the switch output (transient parts close, layout item 6)")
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


def modules():
    return [boost("a"), boost("b"), switch()]
