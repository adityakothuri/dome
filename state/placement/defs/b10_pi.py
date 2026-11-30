"""B10 Pi 5 V: TPS56837 buck + LM74700 ideal diode + Pi-link isolator + HAT EEPROM. Two variants.
tps56837.md section 9 (p.23, Figure 7-18 p.24); lm74700-q1.md section 9 (p.23, Figures 12-1 / 12-2 p.24)."""
from modlib import Module

SIG = ["R1009", "R1010", "R1011", "R1012", "R1013", "R1014", "R1015", "R1019", "Q1002", "R1021", "R1016", "R1017", "R1018",
       "R1101", "R1102", "R1103", "TP1003", "TP1101", "TP1002"]


def build(variant):
    A = variant == "a"
    m = Module("b10_pi_" + variant, "B10", "B10 Pi 5 V buck + ideal diode, " + ("compact (output chain folded under the buck)" if A else "long (one line)"),
               variant_group="b10_pi", variant=variant)
    m.at("U1001", 0, 0, 0, "buck controller; CIN on its N edge, inductor on its E edge, analogue parts on W / S (Figure 7-18: CIN and CHF across pins 8 / 9, CBST at pin 7, inductor off pin 6, AGND island under pins 1-5 and 10)")
    m.next("C1010", "U1001", "N", 0, 0, 0, "0.1 uF directly across VIN / PGND (pins 8 / 9): closes the input loop at the pins (Figure 7-18 CHF; layout item 4)")
    m.flow(["C1007", "C1008", "C1009", "C1015", "C1016"], m.rect("U1001")[0] - 3.9, m.rect("C1010")[3], 11.6, "10 uF input capacitors in a row straight beyond the 0.1 uF, as close to the device as possible (layout item 4)", 90, False)
    m.next("L1001", "U1001", "E", 2.1, 0, 0, "inductor off the SW pin, SW copper short and wide (layout item 6)", align="hi")
    m.next("C1011", "U1001", "E", 0, 0, 0, "bootstrap capacitor at BOOT / SW (Figure 7-18 CBST at pin 7)", align="hi")
    m.next("R1006", "C1011", "S", 0, 0, 0, "bootstrap series resistor (TI EVM R4)")
    m.flow(["C1002", "C1003", "C1004"], m.rect("L1001")[2] + 0.1, m.rect("L1001")[3], 4.2, "output capacitors at the inductor's output terminal, return wide to PGND (layout items 4, 12)")
    m.decouple("C1010", "U1001", "8/9 VIN-PGND", "N", 2.0)
    m.decouple("C1011", "U1001", "7 BOOT", "E", 2.0)
    u = m.rect("U1001")
    an = ["C1012", "R1001", "R1003", "R1002", "R1020", "R1005", "C1001", "R1004", "R1007", "R1022", "R1008"]
    m.flow(an, u[0] - 6.05, u[3], 6.0, "analogue side over the AGND island: soft-start capacitor far from SW (item 8), MODE resistor, FB divider and feed-forward at the FB pin (item 11), EN pull-down, PG pull-up")
    m.next("JP1001", m.box(an), "S", 0.1, 0, 0, "force-on jumper for the Pi rail (REL-009), reachable from above", align="lo")
    cout = m.box(["L1001", "C1002", "C1003", "C1004"])
    if A:
        m.next("JP1002", cout, "S", 0.3, 0, 0, "isolation link in the buck output, directly under the output capacitors (16.4)", align="hi")
        m.next("Q1001", "JP1002", "W", 0.3, 180, 0, "ideal-diode FET in line after the link: source (buck side) E, drain (+5V_PI) W", align="hi")
        m.next("C1005", "Q1001", "W", 0.2, 90, 0, "Pi-side bulk at the FET drain, on the way to the harness header (Figure 12-1 COUT on the VOUT plane)", align="hi")
        m.next("U1002", "Q1001", "S", 0.2, 90, 0, "ideal-diode controller against the FET: ANODE / GATE / CATHODE short to source / gate / drain (lm74700 layout items 1, 4, 5)")
        m.next("TP1001", "JP1002", "S", 0.2, 0, 0, "dummy-load pads on the buck side of the link")
    else:
        m.next("JP1002", cout, "E", 0.3, 90, 0, "isolation link in the buck output, in line (16.4)", align="hi")
        m.next("Q1001", "JP1002", "E", 0.3, 0, 0, "ideal-diode FET in line after the link: source (buck side) W, drain (+5V_PI) E", align="hi")
        m.next("C1005", "Q1001", "E", 0.2, 90, 0, "Pi-side bulk at the FET drain (Figure 12-1 COUT on the VOUT plane)", align="hi")
        m.next("U1002", "Q1001", "S", 0.2, 90, 0, "ideal-diode controller against the FET (lm74700 layout items 1, 4, 5)")
        m.next("TP1001", "JP1002", "S", 0.2, 90, 0, "dummy-load pads on the buck side of the link", align="hi")
    m.next("C1013", "U1002", "W", 0, 90, 0, "charge-pump capacitor VCAP to ANODE at the IC, off the FET copper (lm74700 layout item 3)")
    m.next("C1017", "U1002", "E", 0, 90, 0, "ANODE capacitor at the pin", align="hi")
    m.next("C1006", "C1017", "E", 0, 90, 0, "CATHODE capacitor at the pin")
    m.decouple("C1013", "U1002", "VCAP", "W", 2.0)
    m.decouple("C1017", "U1002", "ANODE", "E", 2.0)
    bx = m.box(list(m.parts))
    # Pi-link isolator, EEPROM and harness signal conditioning: quiet cluster on the side away from SW
    if A:
        x0, y0, wd = bx[0], bx[1] - 0.2, max(bx[2] - bx[0], 24.0)
        x0 = bx[0]
        y0 = min(m.rect("JP1001")[1], m.rect("C1005")[1] if m.rect("C1005")[0] < m.rect("JP1001")[2] else 99) - 0.2
        y0 = m.box(["JP1001", "U1002", "C1013", "TP1001", "C1005"])[1] - 0.2
        wd = bx[2] - bx[0]
    else:
        x0, y0, wd = bx[0] - 14.5, bx[3], 14.2
    m.at("U1003", x0 + 2.5, y0 - 1.85, 0, "Pi-link I2C isolating switch, beside the harness side (pca9306: pins 1-4 W = Pi side, 5-8 E = MCU side)")
    m.next("C1014", "U1003", "E", 0, 0, 0, "VREF2 filter capacitor at pin 7 (pca9306.md p.18, p.22: as close to the pin as possible)", align="hi")
    m.at("U1101", x0 + 2.5 + 2.5 + 2.1 + 3.6, y0 - 2.85, 0, "HAT ID EEPROM on the Pi's 3.3 V, with the harness signals")
    m.next("C1101", "U1101", "E", 0, 0, 0, "EEPROM VCC decoupling at pin 8", align="hi")
    m.decouple("C1014", "U1003", "7 VREF2", "E", 2.0)
    m.decouple("C1101", "U1101", "8 VCC", "E", 2.0)
    xs = m.rect("C1101")[2] + 0.1
    if A:
        m.flow(SIG, xs, y0, max(wd - (xs - x0), 12.0), "harness signal conditioning in one quiet strip: pull-ups, series resistors, the open-drain shutdown stage, test pads")
    else:
        m.flow(SIG, x0, m.box(["U1003", "U1101"])[1] - 0.1, wd, "harness signal conditioning in one quiet block at the input end, away from SW: pull-ups, series resistors, the open-drain shutdown stage, test pads")
    bx = m.box(list(m.parts))
    m.port("VLOAD", m.parts["C1008"]["x"], bx[3], "N", 2.7, 0.8, "load bus to the Pi buck 2.7 A: 0.8 mm on 1 oz outer")
    if A:
        m.port("+5V_PI", m.rect("C1005")[0], m.parts["C1005"]["y"], "W", 5, 1.8, "Pi 5.1 V rail 5 A: 1.8 mm; to J1001")
    else:
        m.port("+5V_PI", bx[2], m.parts["C1005"]["y"], "E", 5, 1.8, "Pi 5.1 V rail 5 A: 1.8 mm; to J1001")
    m.port("GND", m.parts["L1001"]["x"], bx[1], "S", 5, 1.8)
    m.port("Pi harness signals (I2C, ID, heartbeat, shutdown, PI_3V3) to J1001", m.parts["U1003"]["x"], bx[1], "S")
    m.port("PI_5V_EN / PI_5V_PG / I2C_PI / +3V3_AON to the MCU", m.parts["U1101"]["x"], bx[1], "S")
    m.loop("buck input loop", ["C1010", "U1001", "C1008"], "tps56837.md Figure 7-18 (p.24): CIN and CHF across pins 8 / 9")
    m.keepout("no switching current under the IC (layout item 7); AGND island under the analogue side", *m.box(an + ["U1001"]))
    m.note("tps56837.md section 9 (p.23) items 1 to 14 and Figure 7-18 (p.24). TI's example board is 76 x 76 mm, four layers.")
    m.note("lm74700-q1.md section 9 (p.23) and Figures 12-1 / 12-2 (p.24): controller against the FET, CVCAP at the IC, COUT on the VOUT plane at the drain.")
    m.note("U1002 is LM74700QDBVRQ1 in the intent (6-pin DBV); lm74700-q1.md recommends the 8-pin DDF. The courtyard used is the DBV one; both are 2.9 x 1.6 mm bodies.")
    m.note("J1001 is in conn_pi.")
    m.need("N side: VLOAD from the load disconnect (2.7 A, 0.8 mm), entering at the input capacitor row.")
    m.need(("W" if A else "E") + " side: +5V_PI to the Pi harness header (5 A, 1.8 mm); this side must face conn_pi, as close as possible (drop budget in calcs/pi_rail.md).")
    m.need("S side: harness signals to conn_pi and MCU signals; JP1001 (2-pin header, height NOT FOUND) needs access from above.")
    m.problem("Which package edge carries pins 6 to 9 of the TPS56837 (RPA) is not in tps56837.md: C1010 / the inductor are placed on the N / E edges by assumption. Read the pin drawing (p.3) before placement and rotate the IC if needed; the cluster shape does not change.")
    return m


def modules():
    return [build("a"), build("b")]
