"""B08 MCU core: RP2350B, flash, crystal, core regulator, RTC, reset supervisor, debug pads.
rp2350_minimal_design.md (hardware design guide p.5 to p.21), rp2350b.md (datasheet p.401, p.412, p.413, p.1327 to p.1332)."""
from modlib import Module

P = 0.4  # lead pitch, rp2350b.md (DS p.1327)


def pin_xy(n):
    """Offset of pin n along its side from the side centre; 20 pins per side, counter-clockwise from pin 1 at the top of the W side (DS p.1332)."""
    k = (n - 1) % 20
    return (9.5 - k) * P if n <= 20 or n > 60 else (k - 9.5) * P


def modules():
    return []      # round 21: block B08 removed (D-029); b08_mcu.json is no longer built


def _modules_r20():
    m = Module("b08_mcu", "B08", "B8 MCU core: RP2350B with flash, crystal, core regulator, RTC, supervisor, debug pads")
    m.at("U801", 0, 0, 0, "RP2350B. pins 1-20 W (top to bottom), 21-40 S, 41-60 E, 61-80 N (rp2350b.md, DS p.1332); exposed pad = the only ground")
    ring = [("C807", 5, "IOVDD"), ("C804", 10, "DVDD"), ("C808", 15, "IOVDD"), ("C809", 24, "IOVDD"), ("C810", 29, "IOVDD"),
            ("C806", 32, "DVDD"), ("C811", 41, "IOVDD"), ("C812", 50, "IOVDD"), ("C805", 51, "DVDD"), ("C817", 59, "ADC_AVDD"),
            ("C813", 60, "IOVDD"), ("C801", 64, "VREG_VIN"), ("C816", 68, "USB_OTP_VDD"), ("C815", 69, "QSPI_IOVDD"), ("C814", 76, "IOVDD")]
    nudge = {"C812": -0.35, "C805": 0.35, "C817": -0.45, "C813": 0.3, "C816": 0.35, "C815": -0.35, "C810": -0.2, "C806": 0.2}
    for c, pin, name in ring:
        side = "W" if pin <= 20 else "S" if pin <= 40 else "E" if pin <= 60 else "N"
        m.next(c, "U801", side, 0, 0 if side in "WE" else 90, pin_xy(pin) + nudge.get(c, 0),
               "decoupling for pin %d (%s), in the first ring against the package edge, at the pin's position along the side (guide p.9: decoupling close to the power pins)" % (pin, name))
        m.decouple(c, "U801", "%d %s" % (pin, name), side, 2.0)
    # core regulator: guide p.5 to p.8; datasheet p.412, p.413
    # Third round (CRITIC M3): the arrangement of Figure 4 of the hardware guide (rp2350_minimal_design.md section 4 item 1): going out from the chip edge
    # C6 (here C801, VREG_VIN), then C7 (C802, +1V1), then L1 (L801) lying along the edge with pad 1 (+1V1, dot) on the left and pad 2 (VREG_LX) on the right,
    # VREG_LX dropping straight to its pin past the capacitors' ground ends; R3 / C9 (R801 / C803) in a column to the right.
    del m.parts["C801"]
    m.dec = [d for d in m.dec if d["cap"] != "C801"]
    from modlib import pad_at
    vx, vy = pad_at(m, "U801", 64)
    m.pad_to("C801", 1, (vx - 0.3, m.rect("U801")[3] + 0.47), 0, "C6: regulator input capacitor against the chip edge at VREG_VIN (pin 64), ground pad toward VREG_PGND (pin 62)")
    m.next("C802", "C801", "N", 0, 0, 0, "C7: regulator output capacitor between the inductor and the chip, +1V1 pad on the left (Figure 4)")
    m.next("L801", "C802", "N", 0.05, 0, 0.35, "L1 above C7, lying along the chip edge: pad 1 (+1V1, dot) left, pad 2 (VREG_LX) right, straight above pin 63 (Figure 4; guide p.7, p.8)")
    m.next("R801", "C801", "E", 0.35, 90, 0, "R3: VREG_AVDD filter resistor in the column to the right (pin 61)", align="lo")
    m.next("C803", "R801", "E", 0, 90, 0, "C9: VREG_AVDD filter capacitor, its ground on its own via (Figure 4)", align="lo")
    m.decouple("C801", "U801", "64 VREG_VIN", "N", 2.0)
    m.next("R807", "C815", "N", 0, 90, 0.5, "USB D+ series resistor close to the chip (guide p.21: 'Make sure R7 and R8 are close to RP2350')", align="c")
    m.next("R808", "R807", "W", 0, 90, 0, "USB D- series resistor close to the chip")
    # flash over the QSPI pins 70 to 75 (N side, left of centre)
    m.at("U802", -8.5, m.rect("C814")[3] + 0.3 + 2.9, 0, "QSPI flash directly beyond the QSPI pins 70 to 75: short, direct QSPI traces (guide p.11, p.12)")
    m.next("C821", "U802", "E", 0, 0, 0, "flash VCC decoupling at pin 8", align="hi")
    m.decouple("C821", "U802", "8 VCC", "E", 2.0)
    m.next("R804", "U802", "E", 0, 0, 0, "QSPI_SS link close to the flash (guide p.12: R1, R6, R9, R10 close to the flash)", align="lo")
    m.next("R805", "R804", "N", 0, 0, 0, "not fitted /CS pull-up footprint close to the flash")
    m.next("R806", "R805", "N", 0, 0, 0, "BOOTSEL resistor close to the flash")
    # crystal on XIN / XOUT (pins 30, 31, S side)
    m.at("Y801", pin_xy(30) + 0.2, min(m.rect(c)[1] for c in ("C809", "C810", "C806")) - 0.2 - 2.05, 0, "12 MHz crystal straight below XIN / XOUT (pins 30 / 31): short traces, small parasitic capacitance (guide p.14)")
    m.next("C819", "Y801", "W", 0, 90, 0, "load capacitor on XIN")
    m.next("R803", "Y801", "E", 0, 90, 0, "XOUT series resistor", align="hi")
    m.next("C820", "R803", "E", 0, 90, 0, "load capacitor on the crystal side of R803")
    # Round 13 (CRITIC 2026-11-30_layout_G1 H3: box 2.33 x the courtyards): the RTC / supervisor block no longer stands in a column of its own W of the chip
    # (7 mm of empty fan-out strip beside it). It lies in the free corner under the flash, W of the crystal: the W side of the chip keeps its fan-out
    # strip (need below: about 3 mm), nothing is nearer the core regulator or the crystal than before.
    ring = m.box(list(m.parts))
    yb_, c19 = m.rect("Y801")[1], m.rect("C819")
    GW = 2.62 + 1.82 + 0.2 + 0.92 + 4.22 + 0.92
    X0 = c19[0] - 0.3 - GW
    m.at("U901", X0 + 1.31, yb_ + 2.03, 0, "RTC in the corner under the flash, W of the crystal: away from the core regulator (NE corner) and every switch node")
    m.next("C901", "U901", "E", 0, 0, 0, "RTC VDD decoupling at pin 7", align="hi")
    m.next("C902", "U901", "E", 0, 0, 0, "RTC VBACKUP decoupling at pin 6", align="lo")
    m.decouple("C901", "U901", "7 VDD", "E", 2.0)
    m.decouple("C902", "U901", "6 VBACKUP", "E", 2.0)
    rb = m.box(["U901", "C901", "C902"])
    m.next("U1801", (rb[0], rb[1], rb[2] + 0.2 + 0.92, rb[3]), "E", 0, 0, 0, "reset supervisor on RUN (pin 35 is on the S side), beside the RTC", align="lo")
    m.next("C1801", "U1801", "W", 0, 90, 0, "supervisor VDD bypass at pin 2")
    m.decouple("C1801", "U1801", "2 VDD", "W", 2.0)
    m.next("C1802", "U1801", "E", 0, 90, 0, "CT delay capacitor at pin 5", align="hi")
    r = m.box(["U901", "C901", "C902", "U1801", "C1801", "C1802"])
    m.fill(["R901", "R902", "R903"], (r[0], r[1], r[2], r[1] + 5.6), "RTC resistors against the RTC group", 0, (r[0] + 6.0, r[3]))
    m.flow(["C818", "R802", "C822", "TP802", "TP803", "TP804", "TP1803", "TP1804", "TP1805"], ring[2] + 0.1, 5.0, 5.3, "E side: 3.3 V bulk, ADC_AVDD series resistor near pin 59, DVDD and spare-GPIO pads, UART pads with their ground pad")
    bx = m.box(list(m.parts))
    m.at("J1802", m.rect("C820")[2] + 0.3 + 5.58, bx[1] + 1.77, 0, "SWD pads below SWCLK / SWDIO (pins 33 / 34, S side), reachable with the board installed (16.3)")
    j = m.rect("J1802")
    ec = m.box(["C818", "TP1805"])
    m.fill(["R1804", "R809", "R810", "TP1802", "TP801"], (ec[0], j[3] + 0.1, j[2], ec[3] + 6.0), "I2C bus A pull-ups, RUN pull-up footprint, RUN and 3.3 V test pads: in the strip E of the test-pad column", None, (j[2] - 1.3, j[3] + 3.0))
    bx = m.box(list(m.parts))
    m.fill(["TP805", "TP806", "TP807", "TP808", "TP809", "TP810", "TP811", "TP812"], bx, "round 19: test pads of the eight spare GPIO (netlist of 2 Dec), in free places inside the module box", None, (bx[2] - 2.0, bx[3] - 2.0))
    bx = m.box(list(m.parts))
    m.port("+3V3_AON", bx[0], m.parts["U901"]["y"], "W", 0.15, 0.3, "always-on 3.3 V 0.15 A: 0.3 mm track or wider")
    m.port("ADC inputs (pins 52-58, E side): port / spare / Starlink sense lines", bx[2], 1.0, "E")
    m.port("GPIO fan-out W (pins 1-20)", bx[0], -2.0, "W")
    m.port("GPIO fan-out S (pins 21-40), SWD, RUN", m.parts["J1802"]["x"], bx[1], "S")
    m.port("USB D+ / D- to the service USB-C (90 ohm pair)", m.parts["R807"]["x"], bx[3], "N")
    m.port("GND", 0, bx[1], "S")
    m.loop("core regulator loop VREG_VIN - LX - L - COUT", ["C801", "U801", "L801", "C802"], "rp2350_minimal_design.md (guide p.6, p.7): C6 close to VREG_VIN, switching current back to VREG_PGND")
    lx = m.rect("L801")
    m.keepout("cut the layer-2 copper under the VREG_LX node (rp2350b.md, DS p.412, p.413)", lx[0], lx[1], lx[2], lx[3])
    y = m.rect("Y801")
    m.keepout("crystal: no other traces under or beside it", y[0] - 2.1, y[1] - 0.3, y[2] + 4.1, y[3])
    m.note("rp2350_minimal_design.md: regulator 'requires some very specific circuitry, and no little care taken with the layout' (guide p.5); C6 close to VREG_VIN (p.6); inductor polarity dot to +1V1 (p.7, p.8); decoupling close to the power pins, 100 nF each (p.9); flash resistors close to the flash (p.12); crystal traces short (p.14); 27 ohm USB resistors close to the chip, 90 ohm pair over unbroken ground (p.16, p.21).")
    m.note("The guide is a 2-layer reference; 'Take the capacitor-to-pin placement from the published KiCad board' (rp2350_minimal_design.md concern 8). The Raspberry Pi KiCad board is not in the repo, so the regulator part positions here are my arrangement of the guide's rules, to be compared with that board before placement.")
    m.note("Decoupling positions use the pin order and 0.4 mm pitch of rp2350b.md (DS p.1327, p.1332); where two supply pins are one pitch apart (50 / 51, 59 / 60, 68 / 69) the two capacitors sit side by side, each 0.3 to 0.45 mm off its pin's centre line.")
    m.note("BT901, the USB-C receptacle with its ESD array and CC resistors, the two buttons and the status LED are in ui_coin and ui_usb.")
    m.need("Quiet region: away from every switch node (19.1). N side: USB pair to the service USB-C. E side faces the analogue sense sources.")
    m.need("0.4 mm pitch QFN-80: fan-out needs about 3 mm free on every side beyond the capacitor ring; check JLCPCB 2 oz rules before choosing outer copper weight (trace_widths.md).")
    return [m]
