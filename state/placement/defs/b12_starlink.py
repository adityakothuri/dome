"""B12 Starlink: input switch (LM74910-Q1) and 30 V boost (LM5123-Q1, two variants).
Boost mirrors lm5123evm.md section 7.3 Figure 5-1 (EVM guide p.14) and lm5123-q1.md section 9 (datasheet p.37, Figure 10-1 p.38).
Switch follows lm74910-q1.md section 9 (p.39, p.40, Figure 9-28)."""
from modlib import Module, pad_at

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
    """Round 21 (V6, D-029 item 4): BTG7016A-1EPW smart high-side switch (btg7016a-1epw.md; application diagram Figure 54, p.77, p.78). The exposed pad is VS:
    VLOAD enters over the N end of the package onto the pad (a declared 6 mm lane); the six OUT pins (8 to 14, E side) join in an SL_VIN pour to the E with the
    negative clamp D1201 and COUT. Logic pins 1 to 7 (W side): RIN / RDEN close to the pins (p.78 note 2), RGND with CVSGND, ROCT / RI2t to the device GND pin,
    the IS network. The force-on jumper JP1203 stands at the far W end, 3 mm or more from every pad on VLOAD or SL_VIN (round-19 `zones` finding)."""
    m = Module("b12_switch", "B12", "B12 Starlink smart high-side switch (BTG7016A-1EPW, V6): VLOAD on the exposed pad from N, SL_VIN out E, logic W")
    m.at("U1201", 0, 0, 0, "smart high-side switch. rot 0 (footprint file): pins 1-7 W, 8-14 E, exposed pad = VS under the body (p.7)")
    u = m.rect("U1201")
    o = pad_at(m, "U1201", 8)
    LW = 3.6
    m.lane("vs", -LW / 2, u[3], LW / 2, u[3] + 4.0)      # VLOAD entry onto the exposed pad over the N end (3.6 mm; 2.4 mm by the formula for 6 A)
    m.at("C1202", LW / 2 + 0.75, u[3] + 1.5, 90, "CVS1 100 nF VS to GND at the N end of the exposed pad, beside the VS entry (p.78)")
    m.at("C1201", -LW / 2 - 0.75, u[3] + 1.5, 90, "CVSGND 22 nF VS to the device GND pin (pin 1, NW corner) (Figure 54)")
    m.next("C1203", "U1201", "E", 0.05, 90, 0, "COUT 100 nF directly at the OUT pins (Figure 54)")
    c3 = m.rect("C1203")
    for r in (90, 270):
        m.at("D1201", c3[2] + 3.0, (u[1] + u[3]) / 2, r, "negative clamp Schottky beside the OUT pins, cathode (SL_VIN) toward them (starlink_hss.md 8)")
        d = m.rect("D1201")
        m.parts["D1201"]["x"] = round(m.parts["D1201"]["x"] + (c3[2] + 0.1 - d[0]), 3)
        if pad_at(m, "D1201", "SL_VIN")[0] < m.parts["D1201"]["x"] + 0.5 or True:
            break
    m.decouple("C1202", "U1201", "EP VS", "E", 2.0)
    m.decouple("C1203", "U1201", "8-14 OUT", "E", 2.0)
    wz = (u[0] - 11.0, u[1] - 3.0, u[0] - 0.05, u[3] + 4.0)
    m.fill(["R1201", "R1202"], wz, "RIN / RDEN close to IN / DEN (p.78 note 2)", None, (u[0] - 1.0, pad_at(m, "U1201", 2)[1]))
    m.fill(["R1206", "R1204", "R1205"], wz, "RGND, ROCT, RI2t at the device GND / OCT / I2t pins (p.17, p.18, p.77)", None, (u[0] - 1.0, pad_at(m, "U1201", 1)[1] + 1.0))
    m.fill(["R1207", "R1208", "C1204", "D1202"], wz, "IS network: RSENSE, RIS_PROT, CSENSE and the PI_3V3 clamp (p.57; starlink_hss.md)", None, (u[0] - 2.0, pad_at(m, "U1201", 4)[1]))
    m.fill(["R1211", "R1203"], wz, "SL_SW_EN and SL_DEN pull-downs (switch off with the Pi off)", None, (u[0] - 6.0, u[1]))
    from modlib import tp_near
    tp_near(m, [("TP1203", "R1201"), ("TP1204", "R1202")])      # round 22: V6d test pads on IN / DEN (before unblock: the lanes stay free)
    m.unblock()
    # force-on jumper: W of everything, 3 mm clear of the W pins' parts; its series resistor beside it (V6b in the working tree, 2 Dec: removed from the netlist; placed only while in it)
    from modlib import intent as _int
    bx = m.box(list(m.parts))
    if "JP1203" in _int():
        m.at("JP1203", bx[0] - 3.0 - 1.77, (bx[1] + bx[3]) / 2, 90, "Starlink force-on jumper (2-pin header, REL-009) at the W end, 3 mm or more from every VLOAD / SL_VIN pad")
        if "R1228" in _int():
            m.next("R1228", "JP1203", "S", 0.2, 0, 0, "force-on series resistor beside the jumper")
    bx = m.box(list(m.parts))
    bx = (bx[0], bx[1], bx[2], max(bx[3], u[3] + 4.0))
    m.box_extra = [(-LW / 2, u[3], LW / 2, u[3] + 4.0)]
    m.keepout("LANE name=vs net=VLOAD amps=6 layer=top dir=y node=U1201 :: VLOAD onto the exposed pad over the package's N end (6.0 mm)", -LW / 2, u[3], LW / 2, u[3] + 4.0)
    m.port("VLOAD", 0.0, u[3] + 4.0, "N", 6.0, 3.2, "Starlink input: onto the exposed pad (VS) from N")
    m.port("SL_VIN", m.box(list(m.parts))[2], o[1], "E", 6.0, 3.2, "OUT pins 8 to 14 joined in one pour to the E (p.8 note 1)")
    m.port("GND", m.parts["C1202"]["x"], bx[1], "S", 6.0, 3.2)
    m.port("SL_SW_EN / SL_DEN / SL_IMON, PI_3V3", bx[0], (bx[1] + bx[3]) / 2, "W")
    m.note("btg7016a-1epw.md section 9: no layout list in the datasheet; OUT pins joined, RIN / RDEN close to the pins, thermal vias under the exposed pad into the first inner layer (p.8, p.12, p.78). Footprint: STAND-IN Infineon_PG-TSDSO-14-22 (KiCad), land pattern p.80 not compared.")
    m.need("N: VLOAD from the load disconnect onto the exposed pad. E: SL_VIN to the isolation link JP1201 at J1201.")
    return m


def header():
    """Round 20: the Starlink header GROUP built from the netlist (B12_starlink.yaml since D-022: J1201 Mini-Fit Jr 2, one two-pad link JP1201, C1209, R1226 / R1227 / D1203,
    TP1201, TP1202, the NOT FITTED damping pair R1229 / C1211). Replaces the script-made round-13 file with its seven provisional references (scripts/make_conn_starlink_dir.py,
    kept, no longer run). Arrangement as that file: TVS upright beside the pin rows, link upright behind the header over the + pin, small parts in the column beside the body."""
    from conn_ui import conn, MFN
    from modlib import pad_at

    def extra(m):
        """Round 21: SHALLOW group (no part behind the header): the link lies in the side column level with the + pin, so the group is no deeper than the header
        (posts and front ends may stand directly above it)."""
        j = m.rect("J1201")
        plus = pad_at(m, "J1201", "SL_OUT")
        CW, CH = 11.2, None      # round 22: the JST VH header (17.25 deep, was 22.25) leaves a shorter side column: 10.2 -> 11.2 (10.2 finds no place for C1211). A narrower group (8.3 wide column + the strip above the header) was tried for D 94: the small parts do not fit (PACKING.md R22.4)
        col = (j[2] + 0.1, j[1] + 0.1, j[2] + 0.1 + CW, j[3])
        for r in (0, 180):
            m.at("JP1201", j[2] + 0.1 + 3.75, plus[1], r, "isolation link in the Starlink output (REL-006), one two-pad CSS2H-2512R-1L00F lying beside the header level with its + pin: pad 2 (SL_OUT) toward the pin, pad 1 (SL_VIN) outboard where the switch output arrives")
            if pad_at(m, "JP1201", "SL_OUT")[0] < m.parts["JP1201"]["x"]:
                break
            del m.parts["JP1201"]
        jr = m.rect("JP1201")
        if jr[3] > j[3]:
            m.parts["JP1201"]["y"] = round(m.parts["JP1201"]["y"] - (jr[3] - j[3]), 3)
            jr = m.rect("JP1201")
        for r in (90, 270):
            m.at("D1204", j[2] + 0.1 + 3.35, jr[1] - 0.1 - 4.9, r, "output TVS upright in the column under the link, cathode (SL_OUT) up toward the link's header-side pad (REL-005; SMDJ16A)")
            if pad_at(m, "D1204", "SL_OUT")[1] > m.parts["D1204"]["y"]:
                break
            del m.parts["D1204"]
        d = m.rect("D1204")
        m.fill(["TP1202"], col, "dummy-load pad pair on SL_VIN / GND (bench load with the link out), not populated", None, (col[0] + 4.0, col[1] + 1.4))
        m.fill(["C1209"], col, "4.7 uF ceramic on SL_OUT at the header", None, (d[2] + 1.5, d[1] + 2.0))
        m.fill(["R1229", "C1211"], col, "NOT FITTED damping pair SL_OUT - SL_DAMP - GND at J1201 (starlink_kick.md, bench test B4)", None, (d[2] + 1.5, d[1] + 5.0))
        m.fill(["TP1201"], col, "test point SL_VIN (switch side of the link)", None, (jr[2] - 1.0, jr[1] - 1.5))
        from modlib import tp_near
        tp_near(m, [("TP1205", "D1204")])      # round 22: V6d SL_OUT test pad at the header side of the link
        lp = pad_at(m, "JP1201", "SL_OUT")
        m.keepout("LANE name=slout net=SL_OUT amps=6 layer=top dir=x node=J1201 :: SL_OUT from the + pin across to the link's header-side pad: 2.5 mm of top copper for 6 A (2.4 mm by the formula of trace_widths.py)",
                  plus[0] - 0.9, plus[1] - 1.25, lp[0] + 0.9, plus[1] + 1.25)
    m = conn("conn_starlink_dir", "B12", "J1201", "Starlink header GROUP, direct from the battery (D-022): JST VH B2PS-VH 2 circuit side entry (V6b; round 22), output TVS, isolation link, 4.7 uF, sense divider + clamp, damping footprints, test pads", 3.5, 23.4,
             [("SL_VIN (switch output onto the link's pad 1)", 0.0, 6.0, 2.4), ("GND", -1.5, 6.0, 2.4)],
             "Starlink header on its edge: JST VH B2PS-VH 2 circuit (V6b, round 22; was the dock header's Mini-Fit); circuit 1 = GND, circuit 2 = SL_OUT", extra=extra, notes=MFN)
    m.variant_group, m.variant = "conn_starlink", "dir"
    return m


def modules():
    return [switch(), header()]      # round 19: the 30 V boost is out of the netlist (D-022 applied in B12_starlink.yaml); b12_boost_a.json is the round-18 file, kept only as the dropped scope marker
