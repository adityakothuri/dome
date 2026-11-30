"""Connector groups (one module per header group, with the real footprint depths) and the small connectors / UI parts.
connectors.md slots 1 to 9; CRITIC 2026-11-29_floorplan C2 (Micro-Fit set-back) and H1 (Mini-Fit pin rows); BOARD_SHAPE_REQUIREMENTS section 2."""
from modlib import Module, K


def conn(name, block, ref, title, setback, front, ports, why, extra=None, instances=None, notes=()):
    m = Module(name, block, title, origin="lower-left corner of the header courtyard; the board edge is the line %.1f mm below the mating face (see keep-outs); x right, y up; mm" % setback)
    m.at(ref, 0, 0, 0, why)
    r = m.rect(ref)
    face = r[1] + 0.25
    edge = face - setback
    if extra:
        extra(m)
    m.keepout("set-back strip %.1f mm: board under the plug nose, no parts over 0 mm" % setback, r[0], edge, r[2], face)
    m.keepout("plug + minimum free wire: %.2f mm in front of the face = %.2f mm past the board edge, 3 to 12 mm above the board" % (front, front - setback), r[0], face - front, r[2], edge)
    m.instances = instances
    bx = m.box(list(m.parts))
    for net, dx, cur, cu in ports:
        m.port(net, m.parts[ref]["x"] + dx, bx[3], "N", cur, cu)
    kd = K[m.parts[ref]["kind"]]
    m.extra["board_edge_y"] = round(edge - r[1], 2)
    m.extra["on_board_area_mm2"] = round((bx[2] - bx[0]) * (bx[3] - edge), 1)
    m.note("Header at rot 0: mating face on the S side, plug arrives from -y. Mated height %s." % ("about 11.6 mm (connectors.md section 13)" if "MINIFIT" in m.parts[ref]["kind"] else "10.81 mm, 11.0 mm to work the latch (connectors.md section 13)"))
    for n in notes:
        m.note(n)
    m.need("S side must be a board edge with %.2f mm of free room past it (BOARD_SHAPE_REQUIREMENTS section 2); a rest under the board behind the plug group, but not under the pin rows." % (front - setback))
    return m


def starlink_extra(m):
    m.next("D1204", "J1201", "N", 0.3, 0, 0, "output TVS directly behind the header, between it and the boost output (REL-005; 16.2: protection at every external connector)")


MFN = ("Mini-Fit Jr right-angle: body 12.8 mm deep, but the two pin rows are 13.9 and 19.4 mm behind the mating face; with the pads the footprint reaches 20.9 mm behind the face, 24.4 mm from the board edge at 3.5 mm set-back (CRITIC H1, MF-RA p.1). "
       "No rest, screw or region may start before that line. A rest fits under the nose, about 2.5 mm behind the face (between the face and the peg hole).",
       "Width of the pad field is taken as the body width + 1.0 mm: the hole pattern drawing was not transcribed into connectors.md (estimate).")
UFN = ("Micro-Fit 3.0 right-angle: 12.3 mm deep including the pin rows (state/floorplan_data.json, checked in CRITIC table row 1b). Peg centre 4.60 mm behind the face; Molex allows the peg at most 10.16 mm from the board edge (UF3-RA note 7), so the face set-back is 5.56 mm at most (CRITIC C2).",)


def ui():
    m = Module("ui_small", "B08+B14+B16+B17", "Small connectors and UI: coin cell, service USB-C, buttons, LED, AudioMoth port, env sensor port, panel button")
    m.at("BT901", 0, 0, 0, "CR2032 holder; the cell slides out on the W side (connectors.md slot 9: about 20 mm clear on the open side). Conformal-coat keep-out (16.2)")
    b = m.rect("BT901")
    m.keepout("coin cell slide-out room, about 20 mm (connectors.md section 13)", b[0] - 20.0, b[1], b[0], b[3])
    # service USB-C + buttons + LED (B8 / B18)
    x = b[2] + 0.5
    m.at("J1801", x + 4.95, b[3] - 4.25, 180, "service USB-C, lid-off use: mating face N, toward the module edge")
    m.next("D1801", "J1801", "E", 0.1, 90, 0, "USB ESD array at the receptacle, before the pair runs to the MCU (16.2; usblc6-2sc6)", align="hi")
    m.flow(["R1801", "R1802", "TP1801"], m.rect("D1801")[0], m.rect("D1801")[1] - 0.05, 4.0, "CC pull-downs at the receptacle, VBUS test pad")
    m.flow(["SW1801", "SW1802", "R1803", "D1802", "R1805"], x, m.rect("J1801")[1] - 0.2, 15.5, "BOOTSEL and RUN buttons, status LED: together, reachable with the lid off")
    top = m.box(list(m.parts))
    # AudioMoth port (B14)
    y = top[1] - 0.4
    m.at("J1401", top[0] + 5.0, y - 2.78, 0, "AudioMoth lead header (to the IP67 USB bulkhead), top entry")
    m.next("D1401", "J1401", "E", 0.1, 90, 0, "USB ESD array directly at the header (16.2)", align="hi")
    m.next("J1402", "D1401", "E", 0.1, 0, 0, "USB data from the Pi, top entry; pair passes straight through the ESD array to J1401", align="hi")
    m.next("C1403", "J1402", "E", 0.3, 0, 0, "VBUS bulk at the output connector (tps2553.md p.23); part TBD", align="hi")
    m.next("U1401", "C1403", "E", 2.2, 0, 0, "VBUS switch beside its output capacitor. rot 0: pins 1-3 (IN, GND, EN) on W, 4-6 on E", align="hi")
    m.next("C1401", "U1401", "W", 0, 90, 0, "IN bypass at pin 1 (tps2553.md p.4)", align="hi")
    m.decouple("C1401", "U1401", "1 IN", "W", 2.0)
    am = m.box(["J1401", "J1402", "C1403", "U1401"])
    m.flow(["C1402", "C1404", "R1401", "R1402", "R1403", "R1404", "TP1401", "TP1402"], m.rect("C1403")[2] + 0.1, m.rect("U1401")[1] - 0.1, 6.5, "local bulk, VBUS ceramic, ILIM resistor at pin 5, pull-down / pull-up, bleed, test pads")
    mid = m.box(list(m.parts))
    # env sensor port (B16) and panel button (B17)
    y = min(mid[1], am[1]) - 0.4
    m.at("J1601", top[0] + 4.63, y - 2.78, 0, "env sensor lead header (to the M8 bulkhead), top entry")
    m.next("D1601", "J1601", "E", 0.1, 90, 0, "ESD array on SDA / SCL / 3.3 V directly at the header (16.2)", align="hi")
    m.next("U1602", "D1601", "E", 2.3, 0, 0, "I2C isolating switch after the series resistors. pins 1-4 W, 5-8 E", align="hi")
    m.next("C1604", "U1602", "E", 0, 0, 0, "VREF2 filter at pin 7, as close as possible (pca9306.md p.18, p.22)", align="hi")
    m.decouple("C1604", "U1602", "7 VREF2", "E", 2.0)
    m.next("U1601", "C1604", "E", 2.2, 0, 0, "env port 3.3 V switch. pins 1-3 W, 4-6 E", align="hi")
    m.next("C1601", "U1601", "W", 0, 90, 0, "IN bypass at pin 1", align="hi")
    m.decouple("C1601", "U1601", "1 IN", "W", 2.0)
    m.next("J1701", "U1601", "E", 0.6, 0, 0, "panel button + LED ring header, top entry", align="hi")
    m.next("D1701", "J1701", "S", 0.1, 0, -3.5, "ESD diode on the button line at the header (16.2)")
    m.next("D1702", "D1701", "E", 0.1, 0, 0, "ESD diode on the LED cathode line at the header")
    m.next("D1703", "D1702", "E", 0.1, 0, 0, "ESD diode on the LED anode line at the header")
    env = m.box(["J1601", "D1601", "U1602", "C1604", "U1601", "C1601"])
    m.flow(["R1607", "R1608", "R1606", "R1609", "R1604", "R1605", "C1602", "C1603", "R1601", "R1602", "R1603", "TP1601"], env[0], env[1] - 0.1, env[2] - env[0],
           "series resistors between ESD array and isolator, cable-side pull-ups, VREF2 / EN resistors, switch bulk and output capacitor, ILIM resistor, bleed, test pad")
    m.flow(["R1701", "R1702", "Q1701", "R1703", "R1704", "R1705", "C1701"], m.rect("J1701")[0], m.rect("D1701")[1] - 0.1, 11.7, "LED feed and series resistors, LED low-side switch, button series resistor, pull-up and debounce capacitor")
    bx = m.box(list(m.parts))
    m.port("USB D+ / D- to the MCU (90 ohm pair)", m.parts["D1801"]["x"], bx[3], "N")
    m.port("+5V_PI (AudioMoth VBUS source)", bx[2], m.parts["U1401"]["y"], "E", 0.5, 0.3, "0.5 A limit (B14); track 0.3 mm or wider")
    m.port("+3V3_AON, I2C_A, AM_EN / ENV_EN / AUX_FLT_N / BTN_N / BTN_LED / LED_STATUS, VBACKUP to the RTC", (bx[0] + bx[2]) / 2, bx[1], "S")
    for j in ("J1401", "J1402", "J1601", "J1701"):
        r = m.rect(j)
        m.keepout("%s: plug from above, 7.3 mm mated (connectors.md slot 7); coating keep-out" % j, r[0], r[1], r[2], r[3])
    m.note("One module for convenience; it is four independent groups (coin cell; USB-C + buttons + LED; AudioMoth port; env port + panel button) that may be separated when the outline is known. Inside each group the ESD part sits at its header (mega prompt 16.2).")
    m.note("NOT FOUND sizes in this module: SW1801 / SW1802 (TBD), D1802 (TBD), C1403 (TBD), GH land depth. The intent names top-entry BMxxB-GHS-TBT headers; connectors.md slot 7 documents the side-entry SM04B and gives the top-entry height (4.25) and depth (4.05) only.")
    m.note("BT901 operating range is -25 C (connectors.md slot 9 verdict) and the holder is 30.1 mm long over its pads: it did not fit the floorplan's MCU2 region in either direction (CRITIC C3).")
    m.need("Coin cell: 20 mm of free slide-out room on its W side at the height of the holder (5.3 mm), or a board edge there.")
    m.need("USB-C mating face (N side of its group) toward free space for a plug with the lid off; GH headers need 7.3 mm mated height and finger room above.")
    m.need("Quiet region near the MCU; the USB pair to the MCU should be short and over unbroken ground.")
    return m


def modules():
    return [
        conn("conn_pv", "B02", "J201", "PV header group: Mini-Fit Jr 2x3 right-angle (2 of 6 circuits used)", 3.5, 23.4,
             [("PV_CONN_P (circuit 3)", 4.2, 7.3, 3.1), ("PV_NEG (circuit 1)", -4.2, 7.3, 3.1)],
             "PV header on its edge; circuits 1 and 3 in the board-side row at opposite ends (D-014)", notes=MFN),
        conn("conn_battery", "B03", "J301", "Battery A header group: Mini-Fit Jr 2x2 right-angle", 3.5, 23.4,
             [("battery + to F301", 2.1, 7, 2.9), ("battery - / GND", -2.1, 7, 2.9)],
             "battery header on its edge, directly beside the hub's fuse (BOARD_SHAPE_REQUIREMENTS: battery header beside the hub and charger)", notes=MFN),
        conn("conn_dock", "B04", "J401", "Dock (B-pack port) header group: Mini-Fit Jr 2 circuit right-angle, used twice", 3.5, 23.4,
             [("PORT+ (circuit 2, back row)", 0.0, 12, 6.1), ("PORT- / GND (circuit 1)", -1.5, 12, 6.1)],
             "dock header on the edge nearest its dock; J401 is TBD in the intent, Molex 39-30-1020 per connectors.md slot 2",
             instances=[{"name": "dock R (port 1)", "ref_offset": 0}, {"name": "dock L (port 2)", "ref_offset": 30}], notes=MFN),
        conn("conn_pi", "B10", "J1001", "Pi harness header group: Micro-Fit 3.0 14 circuit right-angle", 5.0, 26.75,
             [("+5V_PI", -6.0, 5, 1.8), ("GND", 6.0, 5, 1.8), ("harness signals", 0.0, None, None)],
             "Pi harness header on the edge nearest the Pi's 40-pin header (1.4: harness 100 mm or less); set-back 5.0 mm, not 7.0 (CRITIC C2)", notes=UFN),
        conn("conn_starlink", "B12", "J1201", "Starlink header group: Micro-Fit 3.0 2x2 right-angle + output TVS", 0.5, 20.35,
             [("SL_OUT", 1.5, 2.2, 0.6), ("GND", -1.5, 2.2, 0.6)],
             "Starlink header on its edge, wired by column", extra=starlink_extra, notes=UFN + ("D1204 is TBD in the intent: SMC class assumed.",)),
        conn("conn_spare", "B13", "J1301", "Spare output header group: Micro-Fit 3.0 2 circuit right-angle, used twice", 0.5, 20.35,
             [("SPn_OUT (circuit 2)", 1.0, 3.4, 1.1), ("GND (circuit 1)", -1.0, 3.4, 1.1)],
             "spare output header on its edge, directly in front of its eFuse",
             instances=[{"name": "spare 1", "ref_offset": 0}, {"name": "spare 2", "ref_offset": 1}], notes=UFN),
        ui(),
    ]
