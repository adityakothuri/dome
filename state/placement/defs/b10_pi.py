"""B10 Pi 5 V: TPS56837 buck + LM74700 ideal diode + Pi-link isolator + HAT EEPROM. Two variants.
tps56837.md section 9 (p.23, Figure 7-18 p.24); lm74700-q1.md section 9 (p.23, Figures 12-1 / 12-2 p.24)."""
from modlib import Module, pad_at

WA, WB = 29.5, 10.5
SIG = ["R1009", "R1010", "R1011", "R1012",      # round 21 (V6): heartbeat / shutdown / 3.3 V-present parts R1013 to R1019, Q1002, R1021 removed
       "R1101", "R1102", "R1103", "TP1003", "TP1101", "TP1002"]


def build(variant="a"):
    """Fourth round: 29 x 27 mm (was 29.5 x 34.9). What gives: the harness signal cluster (I2C isolator, HAT EEPROM, pull-ups, force-on jumper) is its own
    module b11_pi_sig; the output chain is folded W under the inductor (output capacitors under its output end, link, ideal-diode FET, Pi-side bulk),
    so that +5V_PI leaves on the S side straight into the harness header behind which the module stands (CRITIC H3)."""
    m = Module("b10_pi_a", "B10", "B10 Pi 5 V buck + ideal diode, shallow: VLOAD in N, output chain folded W under the inductor, 5 V out S at the header", variant_group="b10_pi", variant="a")
    # Drawn from the pads of the footprint file VQFN-10_L3.0-W3.0-P0.50-TPS56838RPAR (CRITIC H8). At rot 0: pins 1-4 on the W edge,
    # SS (5) on the S edge at the W end, SW (6) a bar from the centre to the S edge, BOOT (7) on the S edge E of it, VIN (8) the E edge and NE corner,
    # PGND (9) a bar reaching the N edge at mid width, MODE (10) on the N edge at the W end.
    m.at("U1001", 0, 0, 0, "buck controller. VIN / PGND leave N, SW / BOOT leave S, analogue pins W (footprint pads; tps56837.md Figure 7-18)")
    u = m.rect("U1001")
    vin, pgnd, sw, boot = pad_at(m, "U1001", 8), pad_at(m, "U1001", 9), pad_at(m, "U1001", 6), pad_at(m, "U1001", 7)
    m.pad_to("C1010", 1, (vin[0] - 0.25, u[3] + 0.47), 180, "0.1 uF directly across VIN (pin 8, NE) and PGND (pin 9, N middle): closes the input loop at the pins (Figure 7-18 CHF; layout item 4)")
    m.flow(["C1007", "C1008", "C1009", "C1015", "C1016"], u[0] - 3.9, m.rect("C1010")[3], 11.6, "10 uF input capacitors in a row straight beyond the 0.1 uF; turned 270: PGND pads toward the IC's PGND bar, VLOAD pads on the N edge where the load bus enters (layout item 4)", 270, False)
    m.pad_to("R1006", 1, (boot[0] + 0.55, u[1] - 0.48), 0, "bootstrap series resistor AT the BOOT pin (S edge), between the pin and the capacitor (TI EVM R4)")
    m.next("C1011", "R1006", "E", 0, 0, 0, "bootstrap capacitor straight after its resistor, SW pad toward the inductor's SW pad (Figure 7-18 CBST at pin 7)")
    m.pad_to("L1001", 1, (sw[0] + 1.2, m.rect("R1006")[1] - 0.05 - 5.4), 0, "inductor S of the IC with pad 1 (SW) under the SW pin and its body to the E: SW copper short and wide, outside the analogue side (layout items 6, 7)")
    lr = m.rect("L1001")
    cw_, cl_ = m._dims(m.parts["C1007"]["kind"], 0)
    for i, c in enumerate(["C1004", "C1003", "C1002"]):
        m.at(c, lr[2] - 1.6 - i * 3.2, lr[1] - 0.1 - 2.3, 270, "output capacitor under the inductor's output end, + pad N against the output pad, return wide to PGND (layout items 4, 12)")
    co = m.box(["C1002", "C1003", "C1004"])
    m.next("JP1002", co, "W", 0.3, 90, 0, "isolation link in the buck output, upright W of the output capacitors (round 21: upright so that the module fits beside the 20-circuit header in the leg) (16.4)", align="hi")
    m.next("Q1001", "JP1002", "W", 0.3, 180, 0, "ideal-diode FET in line after the link: source (buck side) E, drain (+5V_PI) W", align="hi")
    m.next("U1002", "Q1001", "N", 0.2, 90, 0, "ideal-diode controller against the FET: ANODE / GATE / CATHODE short to source / gate / drain (lm74700 layout items 1, 4, 5)")
    m.next("C1013", "U1002", "W", 0, 90, 0, "charge-pump capacitor VCAP to ANODE at pin 1 (lm74700 layout item 3)", align="lo")
    m.next("C1017", "U1002", "E", 0, 90, 0, "ANODE capacitor at pin 3", align="lo")
    m.next("C1006", "C1017", "E", 0, 270, 0, "CATHODE capacitor beside pin 4")
    # round 13 (CRITIC 2026-11-30_layout_G1 H3, box 1.85 x the courtyards): the Pi-side bulk stands N of the controller group over the FET's drain end
    # (was W of the FET, a 3.2 mm column of its own down the whole module); the dummy-load pads stand in the free corner over the inductor's output end
    m.next("C1005", m.box(["U1002", "C1013"]), "N", 0.2, 90, 0, "Pi-side bulk on the VOUT plane over the FET's drain end, + pad toward the drain and the exit (Figure 12-1 COUT)", align="lo")
    m.decouple("C1010", "U1001", "8/9 VIN-PGND", "N", 2.0)
    m.boot("U1001", 7, "R1006", "C1011", 3.0)
    m.decouple("C1013", "U1002", "1 VCAP", "W", 2.0)
    m.decouple("C1017", "U1002", "3 ANODE", "E", 2.0)
    from modlib import intent as _int
    an = ["C1012", "R1001", "R1003", "R1002", "R1020", "R1005", "C1001", "R1004", "R1007", "R1023", "R1008", "TP1004"] + [r_ for r_ in ("C1018",) if r_ in _int()]      # round 22: R1022 (PI_FORCE) placed apart, below. V6: EN under-voltage divider R1023 / R1007, PG test pad; V6b (in the working tree, 2 Dec): EN filter C1018
    m.flow(an, u[0] - 6.05, u[3], 6.0, "analogue side over the AGND island: soft-start capacitor far from SW (item 8), MODE resistor, FB divider and feed-forward at the FB pin (item 11), EN pull-down, PG pull-up")
    ab = m.box(an)
    m.fill(["TP1001"], (m.rect("C1016")[2] + 0.2, lr[3] + 0.2, max(lr[2], m.rect("C1016")[2] + 8.0), m.rect("C1016")[3]), "dummy-load pads on the buck side of the link (not populated), over the inductor's output end (PI_5V_BUCK pad)", None, (lr[2], lr[3] + 1.5))
    tmr = [r_ for r_ in ("R1025", "U1004", "C1019", "R1024", "R1026", "R1027", "U1005", "C1021", "C1020") if r_ in _int()]      # V6c: R1026 / R1027 pet-line series + pull-down
    if tmr:     # round 22: V6b Pi recovery timer (TPL5010 + TPS70933 LDO from VLOAD; B10_pi.yaml, working tree): RSTn -> R1025 -> EN, so it stands at the analogue side's EN end
        b0 = m.box(list(m.parts))
        en = pad_at(m, "U1001", 1)
        for grow in (0.0, 2.0, 4.0, 6.0, 8.0):
            keep = dict(m.parts)
            try:
                m.fill(tmr, (b0[0] - grow, b0[1], b0[2], b0[3]), "Pi recovery timer (V6b): TPL5010 RSTn through R1025 to the buck EN, REXT R1024 and VDD bypass C1019 at its pins, 3.3 V LDO U1005 with C1020 / C1021 (tpl5010.md p.18, tps709.md p.14)", None, (en[0] - 3.0, en[1]))
                break
            except ValueError:
                m.parts = keep
        else:
            raise ValueError("b10_pi_a: no room for the recovery timer")
    # round 22: R1022 (the force-on line from JP1001 in the signal cluster) at the module's S / E corner, so that PI_FORCE reaches it on the top from the
    # cluster below (inside the 15 mm Pi-buck copper square the line cannot come on inner 2 or the bottom)
    bq = m.box(list(m.parts))
    m.fill(["R1022"], bq, "PI_FORCE resistor at the S / E corner, toward the force-on jumper (the S / W corner is the +5V_PI exit)", None, (bq[2], bq[1]))
    from modlib import tp_near
    tp_near(m, [("TP1005", "R1023")])      # round 22: V6d PI_5V_EN test pad by the EN divider
    bx = m.box(list(m.parts))
    dq = pad_at(m, "Q1001", "D")
    m.keepout("LANE name=p5 net=+5V_PI amps=5 layer=top dir=y node=Q1001 :: +5V_PI exit: 4.0 mm of top copper from the ideal-diode FET's drain tab to the S edge (pi_rail.md line 45: 2 mohm each way)", m.rect("Q1001")[0] + 0.3, bx[1], m.rect("Q1001")[0] + 4.3, m.rect("Q1001")[1] + 2.5)
    m.port("VLOAD", m.parts["C1009"]["x"], bx[3], "N", 2.7, 0.8, "load bus to the Pi buck 2.7 A: 0.8 mm on 1 oz outer")
    m.port("+5V_PI", pad_at(m, "Q1001", "D")[0], bx[1], "S", 5, 1.8, "Pi 5.1 V rail 5 A: 1.8 mm; straight down from the FET drain / C1005 to J1001")
    m.port("GND", m.parts["C1016"]["x"], bx[3], "N", 5, 1.8, "PGND at the input capacitors; the return of the 5 V rail runs in the plane to the harness header's ground pins")
    m.port("PI_FORCE / PI_5V_PG test pad (V6: no MCU)", ab[0], ab[1], "W")
    m.loop("buck input loop", ["C1010", "U1001", "C1008"], "tps56837.md Figure 7-18 (p.24): CIN and CHF across pins 8 / 9")
    m.keepout("AGND island under the analogue side W of the IC (pins 1-5, 10): no switching current here (layout item 7)", ab[0], ab[1], m.parts["U1001"]["x"] - 0.5, ab[3])
    m.far("C1012", ["PI_SW", "PI_BOOT", "PI_BOOT_C"], 1.5, "tps56837.md layout item 8: SS as far as possible from SW (distance is my figure)")
    m.far("R1003", ["PI_SW", "PI_BOOT", "PI_BOOT_C"], 2.0, "layout item 10: feedback away from the switching trace (distance is my figure)")
    m.note("tps56837.md section 9 (p.23) items 1 to 14 and Figure 7-18 (p.24). TI's example board is 76 x 76 mm, four layers.")
    m.note("lm74700-q1.md section 9 (p.23) and Figures 12-1 / 12-2 (p.24): controller against the FET, CVCAP at the IC, COUT on the VOUT plane at the drain.")
    m.note("U1002 is LM74700QDBVRQ1 in the intent (6-pin DBV); lm74700-q1.md recommends the 8-pin DDF. The courtyard used is the DBV one; both are 2.9 x 1.6 mm bodies.")
    m.note("J1001 is in conn_pi; the harness signal cluster is in b11_pi_sig.")
    m.need("N side: VLOAD from the load disconnect (2.7 A, 0.8 mm), entering at the input capacitor row.")
    m.need("S side: +5V_PI to the Pi harness header (5 A, 1.8 mm) at the W end; the module stands directly behind conn_pi (drop budget in calcs/pi_rail.md).")
    m.note("HANDEDNESS (CRITIC C1, H8): one form only. VLOAD enters N, +5V_PI leaves S, the analogue side is W. A mirrored form does not exist.")
    return m


SIG_W, SIG_H = 24.0, 11.3


def sig():
    m = Module("b11_pi_sig", "B11", "B10 / B11 Pi harness signal cluster: I2C isolating switch, HAT ID EEPROM, pull-ups, shutdown stage, force-on jumper")
    m.at("U1003", 0, 0, 0, "Pi-link I2C isolating switch (pca9306: pins 1-4 W = Pi side, 5-8 E = MCU side)")
    m.next("C1014", "U1003", "E", 0, 90, 0, "VREF2 filter capacitor at pin 7 (pca9306.md p.18, p.22: as close to the pin as possible)", align="hi")
    from modlib import intent as _int
    if "U1101" in _int():      # round 22: the HAT ID EEPROM group (U1101, C1101, R1101 to R1103, TP1101) is removed in V6c (DECISIONS D-030, working tree)
        m.next("U1101", "C1014", "E", 0.3, 0, 0, "HAT ID EEPROM on the Pi's 3.3 V, with the harness signals", align="lo")
        m.next("C1101", "U1101", "E", 0, 90, 0, "EEPROM VCC decoupling at pin 8", align="hi")
        m.decouple("C1101", "U1101", "8 VCC", "E", 2.0)
    m.decouple("C1014", "U1003", "7 VREF2", "E", 2.0)
    b = m.box(list(m.parts))
    area = (b[0], b[1], b[0] + SIG_W, b[1] + SIG_H)
    m.fill([r_ for r_ in ["JP1001"] if r_ in _int()], area, "force-on jumper for the Pi rail (REL-009), reachable from above", 0, corner="br")
    m.fill([r_ for r_ in SIG if r_ in _int()], area, "harness signal conditioning: pull-ups, series resistors, the open-drain shutdown stage, test pads", None, (b[2] + 1.0, b[1] + 3.0))
    from modlib import tp_near
    tp_near(m, [("TP1006", "U1003")])      # round 22: V6d PI_ISO_EN test pad
    bx = m.box(list(m.parts))
    m.port("Pi harness signals (I2C, ID, heartbeat, shutdown, PI_3V3) to J1001", bx[0], m.parts["U1003"]["y"], "W")
    m.port("I2C_A (board side of the isolator) / PI_FORCE / PI_3V3", bx[2], m.parts["U1003"]["y"], "E")
    m.note("Split from b10_pi_a in the fourth round so that the buck can stand, shallow, directly behind the harness header. No power port: signals only (the largest current is the EEPROM supply).")
    m.need("Beside conn_pi (the harness signals are slow: I2C, ID, heartbeat); JP1001 is a 8.6 mm header and needs access from above.")
    return m


def modules():
    return [build("a"), sig()]
