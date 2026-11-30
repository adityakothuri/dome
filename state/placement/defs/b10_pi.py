"""B10 Pi 5 V: TPS56837 buck + LM74700 ideal diode + Pi-link isolator + HAT EEPROM. Two variants.
tps56837.md section 9 (p.23, Figure 7-18 p.24); lm74700-q1.md section 9 (p.23, Figures 12-1 / 12-2 p.24)."""
from modlib import Module, pad_at

WA, WB = 29.5, 10.5
SIG = ["R1009", "R1010", "R1011", "R1012", "R1013", "R1014", "R1015", "R1019", "Q1002", "R1021", "R1016", "R1017", "R1018",
       "R1101", "R1102", "R1103", "TP1003", "TP1101", "TP1002"]


def build(variant):
    A = variant == "a"
    m = Module("b10_pi_" + variant, "B10", "B10 Pi 5 V buck + ideal diode, " + ("compact (output chain folded under the buck, 5 V out in the middle of the long S side)" if A else "long (one line, 5 V out on the S side at the output end)"),
               variant_group="b10_pi", variant=variant)
    # Third round (CRITIC H8): drawn from the pads of the footprint file VQFN-10_L3.0-W3.0-P0.50-TPS56838RPAR. At rot 0: pins 1-4 on the W edge,
    # SS (5) on the S edge at the W end, SW (6) a bar from the centre to the S edge, BOOT (7) on the S edge E of it, VIN (8) the E edge and NE corner,
    # PGND (9) a bar reaching the N edge at mid width, MODE (10) on the N edge at the W end.
    m.at("U1001", 0, 0, 0, "buck controller. VIN / PGND leave N, SW / BOOT leave S, analogue pins W (footprint pads; tps56837.md Figure 7-18)")
    u = m.rect("U1001")
    vin, pgnd, sw, boot = pad_at(m, "U1001", 8), pad_at(m, "U1001", 9), pad_at(m, "U1001", 6), pad_at(m, "U1001", 7)
    m.pad_to("C1010", 1, (vin[0] - 0.25, u[3] + 0.47), 180, "0.1 uF directly across VIN (pin 8, NE) and PGND (pin 9, N middle): closes the input loop at the pins (Figure 7-18 CHF; layout item 4)")
    m.flow(["C1007", "C1008", "C1009", "C1015", "C1016"], u[0] - 3.9, m.rect("C1010")[3], 11.6, "10 uF input capacitors in a row straight beyond the 0.1 uF, VIN / PGND side (layout item 4)", 90, False)
    m.pad_to("R1006", 1, (boot[0] + 0.55, u[1] - 0.48), 0, "bootstrap series resistor AT the BOOT pin (S edge), between the pin and the capacitor (TI EVM R4)")
    m.next("C1011", "R1006", "E", 0, 0, 0, "bootstrap capacitor straight after its resistor, SW pad toward the inductor's SW pad (Figure 7-18 CBST at pin 7)")
    m.pad_to("L1001", 1, (sw[0] + 1.2, m.rect("R1006")[1] - 0.05 - 5.4), 0, "inductor S of the IC with pad 1 (SW) under the SW pin and its body to the E: SW copper short and wide, outside the analogue side (layout items 6, 7)")
    lr = m.rect("L1001")
    m.flow(["C1002", "C1003", "C1004"], lr[2] - 13.8, lr[1] - 0.1, 14.0, "output capacitors at the inductor's output pad, return wide to PGND (layout items 4, 12)")
    m.decouple("C1010", "U1001", "8/9 VIN-PGND", "N", 2.0)
    m.boot("U1001", 7, "R1006", "C1011", 3.0)
    u = m.rect("U1001")
    an = ["C1012", "R1001", "R1003", "R1002", "R1020", "R1005", "C1001", "R1004", "R1007", "R1022", "R1008"]
    m.flow(an, u[0] - 6.05, u[3], 6.0, "analogue side over the AGND island: soft-start capacitor far from SW (item 8), MODE resistor, FB divider and feed-forward at the FB pin (item 11), EN pull-down, PG pull-up")
    cout = m.box(["L1001", "C1002", "C1003", "C1004"])
    top = m.box(list(m.parts))[3]
    if A:
        m.next("JP1002", cout, "S", 0.3, 0, 0, "isolation link in the buck output, directly under the output capacitors (16.4)", align="hi")
        m.next("Q1001", "JP1002", "W", 0.3, 180, 0, "ideal-diode FET in line after the link: source (buck side) E, drain (+5V_PI) W", align="hi")
        m.next("C1005", "Q1001", "W", 0.2, 90, -2.0, "Pi-side bulk at the FET drain, on the way to the harness header (Figure 12-1 COUT on the VOUT plane)", align="lo")
        m.next("U1002", "Q1001", "S", 0.2, 90, 0, "ideal-diode controller against the FET: ANODE / GATE / CATHODE short to source / gate / drain (lm74700 layout items 1, 4, 5)")
        m.next("TP1001", "JP1002", "S", 0.2, 0, 0, "dummy-load pads on the buck side of the link", align="lo")
    else:
        m.next("JP1002", cout, "E", 0.3, 0, 0, "isolation link in the buck output, in line (16.4)", align="hi")
        m.next("Q1001", "JP1002", "E", 0.3, 0, 0, "ideal-diode FET in line after the link: source (buck side) W, drain (+5V_PI) E", align="hi")
        m.next("C1005", "Q1001", "E", 0.2, 90, 0, "Pi-side bulk at the FET drain (Figure 12-1 COUT on the VOUT plane)", align="hi")
        m.next("U1002", "Q1001", "S", 0.2, 90, 0, "ideal-diode controller against the FET (lm74700 layout items 1, 4, 5)")
    # SOT-23-6 footprint turned 90: pins 1 (VCAP), 2, 3 (EN = ANODE) along the S edge from the W, pins 4 (CATHODE), 5 (GATE), 6 (ANODE) along the N edge from the E
    m.next("C1013", "U1002", "W", 0, 90, 0, "charge-pump capacitor VCAP to ANODE at pin 1 (lm74700 layout item 3)", align="lo")
    m.next("C1017", "U1002", "E", 0, 90, 0, "ANODE capacitor at pin 3", align="lo")
    m.next("C1006", "C1017", "E", 0, 270, 0, "CATHODE capacitor beside pin 4")
    m.decouple("C1013", "U1002", "1 VCAP", "W", 2.0)
    m.decouple("C1017", "U1002", "3 ANODE", "E", 2.0)
    if not A:
        j = m.rect("JP1002")
        m.fill(["TP1001"], (cout[2] + 0.1, cout[1], j[2] + 12.0, cout[3]), "dummy-load pads on the buck side of the link", 0, (j[0] + 4.1, j[1] - 1.8))
    bx = m.box(list(m.parts))
    c5 = m.rect("C1005")
    # quiet cluster (Pi-link isolator, EEPROM, harness signal conditioning, force-on jumper): away from SW
    if A:
        area = (bx[2] - WA, bx[1], c5[0] - 0.1, m.box(an)[1] - 0.1)
        m.fill(["JP1001"], area, "force-on jumper for the Pi rail (REL-009), reachable from above", 0, (m.box(an)[0] + 3, area[3]))
    else:
        area = (bx[0] - WB, bx[1], m.box(an)[0] - 0.1, top)
        m.fill(["JP1001"], (m.box(an)[0], bx[1], u[2], m.box(an)[1]), "force-on jumper for the Pi rail (REL-009), reachable from above, under the analogue block", 0, (m.box(an)[0] + 3, m.box(an)[1]))
    ic_area = (area[0], area[1], area[2] - 1.6, area[3])
    m.fill(["U1003"], ic_area, "Pi-link I2C isolating switch, on the harness side (pca9306: pins 1-4 W = Pi side, 5-8 E = MCU side)", 0, corner="bl")
    m.next("C1014", "U1003", "E", 0, 90, 0, "VREF2 filter capacitor at pin 7 (pca9306.md p.18, p.22: as close to the pin as possible)", align="hi")
    m.fill(["U1101"], ic_area, "HAT ID EEPROM on the Pi's 3.3 V, with the harness signals", 0, corner="bl")
    m.next("C1101", "U1101", "E", 0, 90, 0, "EEPROM VCC decoupling at pin 8", align="hi")
    m.decouple("C1014", "U1003", "7 VREF2", "E", 2.0)
    m.decouple("C1101", "U1101", "8 VCC", "E", 2.0)
    m.fill(SIG, area, "harness signal conditioning in the quiet block away from SW: pull-ups, series resistors, the open-drain shutdown stage, test pads", None, corner="bl")
    bx = m.box(list(m.parts))
    m.port("VLOAD", m.parts["C1009"]["x"], bx[3], "N", 2.7, 0.8, "load bus to the Pi buck 2.7 A: 0.8 mm on 1 oz outer")
    m.port("+5V_PI", (c5[0] + c5[2]) / 2 + (0.0 if A else 0.5), bx[1], "S", 5, 1.8, "Pi 5.1 V rail 5 A: 1.8 mm; straight down from C1005 / the FET drain to J1001")
    m.port("GND", m.parts["C1016"]["x"], bx[3], "N", 5, 1.8, "PGND at the input capacitors' ground pads; the return of the 5 V rail runs in the plane to the harness header's ground pins")
    m.port("Pi harness signals (I2C, ID, heartbeat, shutdown, PI_3V3) to J1001", m.parts["U1003"]["x"], bx[1], "S")
    m.port("PI_5V_EN / PI_5V_PG / I2C_PI / +3V3_AON to the MCU", m.parts["U1101"]["x"], bx[1], "S")
    m.loop("buck input loop", ["C1010", "U1001", "C1008"], "tps56837.md Figure 7-18 (p.24): CIN and CHF across pins 8 / 9")
    ab = m.box(an)
    m.keepout("AGND island under the analogue side W of the IC (pins 1-5, 10): no switching current here (layout item 7)", ab[0], ab[1], m.parts["U1001"]["x"] - 0.5, ab[3])
    m.far("C1012", ["PI_SW", "PI_BOOT", "PI_BOOT_C"], 1.5, "tps56837.md layout item 8: SS as far as possible from SW (distance is my figure)")
    m.far("R1003", ["PI_SW", "PI_BOOT", "PI_BOOT_C"], 2.0, "layout item 10: feedback away from the switching trace (distance is my figure)")
    m.note("tps56837.md section 9 (p.23) items 1 to 14 and Figure 7-18 (p.24). TI's example board is 76 x 76 mm, four layers.")
    m.note("lm74700-q1.md section 9 (p.23) and Figures 12-1 / 12-2 (p.24): controller against the FET, CVCAP at the IC, COUT on the VOUT plane at the drain.")
    m.note("U1002 is LM74700QDBVRQ1 in the intent (6-pin DBV); lm74700-q1.md recommends the 8-pin DDF. The courtyard used is the DBV one; both are 2.9 x 1.6 mm bodies.")
    m.note("J1001 is in conn_pi.")
    m.need("N side: VLOAD from the load disconnect (2.7 A, 0.8 mm), entering at the input capacitor row.")
    m.need("S side: +5V_PI to the Pi harness header (5 A, 1.8 mm) at " + ("the middle of the long side" if A else "the output (E) end of the long side") + "; this side must face conn_pi, as close as possible (drop budget in calcs/pi_rail.md).")
    m.need("S side: harness signals to conn_pi and MCU signals; JP1001 (2-pin header, height NOT FOUND) needs access from above.")
    m.note("HANDEDNESS (CRITIC C1, H8): one form only. VLOAD enters N, +5V_PI leaves S, the analogue side is W. Turned 180 degrees the input is S; a mirrored form does not exist.")
    return m


def modules():
    return [build("a")]   # the line variant b is withdrawn (third round): no arrangement used it
