"""Connector groups (one module per header group, with the real footprint depths) and the small connectors / UI parts.
connectors.md slots 1 to 9; CRITIC 2026-11-29_floorplan C2 (Micro-Fit set-back) and H1 (Mini-Fit pin rows); BOARD_SHAPE_REQUIREMENTS section 2."""
from modlib import Module, K, CONN_FACE, STAGE2


def conn(name, block, ref, title, setback, front, ports, why, extra=None, instances=None, notes=()):
    m = Module(name, block, title, origin="lower-left corner of the header courtyard; the board edge is the line %.1f mm below the mating face (see keep-outs); x right, y up; mm" % setback)
    m.at(ref, 0, 0, 0, why)
    r = m.rect(ref)
    face = r[1] + CONN_FACE   # mating face 0.5 mm inside the courtyard front line (KiCad Molex footprints)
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


def _gh_keep(g):
    for j in list(g.parts):
        if j.startswith("J") and g.parts[j]["kind"].startswith("GH_"):
            g.keepout("%s: plug from above, 7.3 mm mated (connectors.md slot 7); coating keep-out" % j, *g.rect(j))


def ui():
    """Five independent groups (split out of the former `ui_small` in the first packing round, CRITIC H6): each lead
    header sits where its lead arrives; inside a group the ESD part is at its header (mega prompt 16.2)."""
    out = []
    # ---- coin cell
    g = Module("ui_coin", "B08", "Coin cell retainer clip (RTC backup)")
    g.at("BT901", 0, 0, 0, "CR2032 retainer clip, tabs W and E; the cell slides in / out on the S side over the bare 17 mm pad (bat-hld-001.md section 9). Conformal-coat keep-out (16.2)")
    b = g.rect("BT901")
    g.keepout("coin cell slide path, 20 mm (the cell is 20 mm across: bat-hld-001.md section 9): bare board or pads only, nothing taller than 0 mm; coating keep-out", b[0] + 1.7, b[1] - 20.0, b[2] - 1.7, b[1])
    g.port("VBACKUP to the RTC", b[2], 0, "E")
    g.need("20 mm of bare board on the S side (the open side) for the cell to slide along the board; the enclosure wall is 1.4 mm past the top edge, so the path must lie on the board, along the edge. Nothing conductive within reach above the clip (bat-hld-001.md concern 4).")
    g.note("BT901 = BAT-HLD-001 (proposed 30 Nov): 22.9 x 15.3 x 4.2 mm clip, two tab pads at 21.0 mm centres and a 17 mm bare pad. Which side of the clip is open is taken as the side across the tab axis; confirm on the drawing.")
    out.append(g)
    # ---- service USB-C, buttons, LED
    g = Module("ui_usb", "B08", "Service USB-C with ESD, BOOTSEL / RUN buttons, status LED")
    g.at("J1801", 0, 0, 180, "service USB-C, VERTICAL (plug from above, lid off): geometry of connectors.md slot 8.2; a PART CHANGE against the netlist, not decided (DECISIONS D-019 item 4 / D-020 item 9)")
    g.parts["J1801"]["part_override"] = "PROVISIONAL vertical USB-C: SHOU HAN TYPE-C 16P LTH6.8 (LCSC C5187468, connectors.md 8.2). The netlist still names the right-angle HRO TYPE-C-31-M-12; pad table of the vertical part NOT FOUND"
    j = g.rect("J1801")
    g.next("D1801", "J1801", "S", 0.6, 0, 0, "USB ESD array at the receptacle, before the pair runs to the MCU (16.2; usblc6-2sc6)")
    area = (j[0] - 1.0, j[3] - 24.4, j[2] + 1.0, j[3])   # fourth round: 12.6 x 24.4 (was 19.2 x 17.6) so that it stands beside the coin cell's path on the lower edge, over the MCU
    g.fill(["R1801", "R1802", "TP1801"], area, "CC pull-downs at the receptacle, VBUS test pad", None, (j[0] - 1.5, j[1] + 2))
    g.fill(["SW1801", "SW1802", "R1803", "D1802", "R1805"], area, "BOOTSEL and RUN buttons, status LED: together, reachable with the lid off", 90, corner="bl", gap=0.4)
    bx = g.box(list(g.parts))
    # round 10 (CRITIC 2026-11-30_layout_U2b M9): the old keep-out was the HORIZONTAL plug's (20 mm past the module's N edge, off the board). The vertical plug stands
    # ABOVE the socket: the keep-out is the socket's own courtyard, upward (no lid feature, no taller neighbour leaning over it); nothing is asked of the board edge
    g.keepout("USB-C plug from above (vertical socket): the space over the socket's courtyard up to the lid stays free, lid off for use; plug length is not in any repo file", j[0], j[1], j[2], j[3])
    g.port("USB D+ / D- to the MCU (90 ohm pair)", g.parts["D1801"]["x"], bx[1], "S")
    g.port("BOOTSEL / RUN / LED_STATUS, +3V3_AON", bx[0], (bx[1] + bx[3]) / 2, "W")
    g.need("Reachable from above with the lid off (socket 6.8 mm tall, 15.5 mm clear); the pair to the MCU short and over unbroken ground. No board edge needed.")
    g.note("J1801: the module is drawn on the VERTICAL socket's geometry (kind USBC_V, pads a stand-in for area: connectors.md 8.2 gives no pad table). The netlist part is the right-angle HRO TYPE-C-31-M-12; the change is asked of Adi and unsigned, so this module is PROVISIONAL (hard rule 6).")
    g.note("SW1801 / SW1802 = PTS526SK15 (proposed 30 Nov), D1802 = KT-0603R.")
    out.append(g)
    # ---- AudioMoth port
    g = Module("ui_audiomoth", "B14", "AudioMoth port: lead header, Pi USB data header, VBUS switch")
    g.at("J1401", 0, 0, 0, "AudioMoth lead header (to the M8 bulkhead), top entry, at the module's W end")
    g.next("D1401", "J1401", "E", 0.1, 90, 0, "USB ESD array directly at the header (16.2)", align="hi")
    g.next("J1402", "D1401", "E", 0.1, 0, 0, "USB data from the Pi, top entry; pair passes straight through the ESD array to J1401", align="hi")
    top = g.box(list(g.parts))
    area = (top[0], top[3] - 12.9, top[0] + 30.5, top[3])
    g.at("C1403", top[0] + 4.41, area[1] + 2.4, 0, "VBUS bulk at the output connector (tps2553.md p.23): 10TPB150ML under J1401")
    g.next("U1401", "C1403", "E", 3.2, 0, 0, "VBUS switch beside its output capacitor. rot 0: pins 1-3 (IN, GND, EN) on W, 4-6 on E", align="lo")
    g.next("C1401", "U1401", "W", 0, 90, 0, "IN bypass at pin 1 (tps2553.md p.4)", align="hi")
    g.decouple("C1401", "U1401", "1 IN", "W", 2.0)
    u = g.rect("U1401")
    g.fill(["C1402", "C1404", "R1401", "R1402", "R1403", "R1404"], area, "local bulk, VBUS ceramic, ILIM resistor at pin 5, pull-down / pull-up, bleed", None, (u[2] + 3, u[1] + 1.5))
    g.fill(["TP1401", "TP1402"], area, "test pads at the module's E end", 0, corner="br")
    bx = g.box(list(g.parts))
    _gh_keep(g)
    g.port("+5V_PI (AudioMoth VBUS source)", bx[2], g.parts["U1401"]["y"], "E", 0.5, 0.3, "0.5 A limit (B14); track 0.3 mm or wider")
    g.port("AM_EN / AUX_FLT_N, +3V3_AON", (bx[0] + bx[2]) / 2, bx[1], "S")
    g.need("J1401 at the end where the AudioMoth lead arrives; J1402 takes the USB data cable from a Pi USB socket; 7.3 mm mated height, finger room above.")
    g.note("C1403 = 10TPB150ML (proposed 30 Nov), 7343 case 2.8 mm high.")
    out.append(g)
    # ---- env sensor port
    g = Module("ui_env", "B16", "Env sensor port: lead header, ESD, I2C isolator, 3.3 V switch")
    g.at("J1601", 0, 0, 0, "env sensor lead header, top entry, at the module's N end")
    j = g.rect("J1601")
    area = (j[0], j[3] - 23.2, j[0] + 9.9, j[3])
    g.next("D1601", "J1601", "S", 0.1, 0, 0, "ESD array on SDA / SCL / 3.3 V directly at the header (16.2)", align="lo")
    g.next("U1602", "D1601", "S", 2.0, 90, 0, "I2C isolating switch after the series resistors. rot 90: pins 1-4 S, 5-8 N", align="lo")
    g.hug("C1604", "U1602", 7, "VREF2 filter AT pin 7, pad to pin (pca9306.md p.18, p.22)")
    g.decouple("C1604", "U1602", "7 VREF2", "E", 2.0)
    g.at("U1601", area[0] + 1.5 + 2.15, area[1] + 1.81, 0, "env port 3.3 V switch. pins 1-3 W, 4-6 E")
    g.next("C1601", "U1601", "W", 0, 90, 0, "IN bypass at pin 1", align="hi")
    g.decouple("C1601", "U1601", "1 IN", "W", 2.0)
    g.fill(["R1607", "R1608", "R1606", "R1609", "R1604", "R1605", "C1602", "C1603", "R1601", "R1602", "R1603", "TP1601"], area,
           "series resistors between ESD array and isolator, cable-side pull-ups, VREF2 / EN resistors, switch bulk and output capacitor, ILIM resistor, bleed, test pad", None, (area[0] + 5, area[1] + 9))
    bx = g.box(list(g.parts))
    _gh_keep(g)
    g.port("I2C_A, ENV_EN, +3V3_AON", (bx[0] + bx[2]) / 2, bx[1], "S")
    g.need("J1601 at the end where the env sensor lead arrives; 7.3 mm mated height.")
    g.note("The enclosure has no env sensor socket any more (enclosure answer 4, 30 Nov): this header has no lead in the enclosure and the whole block (B16) may be dropped; that is a netlist decision, not made here.")
    out.append(g)
    # ---- panel button
    g = Module("ui_button", "B17", "Panel button + LED ring header with ESD and LED switch")
    g.at("J1701", 0, 0, 0, "panel button + LED ring header, top entry")
    j = g.rect("J1701")
    area = (j[0], j[3] - 14.3, j[2], j[3])
    g.next("D1701", "J1701", "S", 0.1, 0, -3.5, "ESD diode on the button line at the header (16.2)")
    g.next("D1702", "D1701", "E", 0.3, 0, 0, "ESD diode on the LED cathode line at the header")
    g.next("D1703", "D1702", "E", 0.3, 0, 0, "ESD diode on the LED anode line at the header")
    g.fill(["R1701", "R1702", "Q1701", "R1703", "R1704", "R1705", "C1701"], area, "LED feed and series resistors, LED low-side switch, button series resistor, pull-up and debounce capacitor", None, corner="bl", gap=0.2)
    bx = g.box(list(g.parts))
    _gh_keep(g)
    g.port("BTN_N / BTN_LED, +3V3_AON", (bx[0] + bx[2]) / 2, bx[1], "S")
    g.need("J1701 at the end where the panel button lead arrives; 7.3 mm mated height.")
    out.append(g)
    return out


def modules():
    return [
        conn("conn_pv", "B02", "J201", "PV header group: Mini-Fit Jr 2x3 right-angle (2 of 6 circuits used)", 3.5, 23.4,
             [("PV_CONN_P (circuit 3)", 4.2, 7.3, 3.1), ("PV_NEG (circuit 1)", -4.2, 7.3, 3.1)],
             "PV header on its edge; circuits 1 and 3 in the board-side row at opposite ends (D-014)", notes=MFN),
        conn("conn_battery", "B03", "J301", "Battery A header group: Mini-Fit Jr 2x2 right-angle", 3.5, 23.4,
             [("battery + to F301", 2.1, 7, 2.9), ("battery - / GND", -2.1, 7, 2.9)],
             "battery header on its edge, directly beside the hub's fuse (BOARD_SHAPE_REQUIREMENTS: battery header beside the hub and charger)", notes=MFN,
             # round 7: battery A is two packs (two_pack_a.md). The second header J321 is PROVISIONAL (not in the intent): reference + 20, nets BATA2_ / HUB2_PRES_
             instances=[{"name": "battery A1 header", "ref_offset": 0}, dict(STAGE2, name="battery A2 header J321 (PROVISIONAL)", ref_map={})]),
        conn("conn_dock", "B04", "J401", "Dock (B-pack port) header group: Mini-Fit Jr 2 circuit right-angle, used twice", 3.5, 23.4,
             [("PORT+ (circuit 2, back row)", 0.0, 12, 6.1), ("PORT- / GND (circuit 1)", -1.5, 12, 6.1)],
             "dock header on the edge nearest its dock; J401 is TBD in the intent, Molex 39-30-1020 per connectors.md slot 2",
             instances=[{"name": "dock R (port 1)", "ref_offset": 0}, {"name": "dock L (port 2)", "ref_offset": 30}], notes=MFN),
        conn("conn_pi", "B10", "J1001", "Pi harness header group: Micro-Fit 3.0 14 circuit right-angle", 5.0, 26.75,
             [("+5V_PI", -6.0, 5, 1.8), ("GND", 6.0, 5, 1.8), ("harness signals", 0.0, None, None)],
             "Pi harness header on the edge nearest the Pi's 40-pin header (1.4: harness 100 mm or less); set-back 5.0 mm, not 7.0 (CRITIC C2)", notes=UFN),
        conn("conn_starlink", "B12", "J1201", "Starlink header group: Micro-Fit 3.0 2x2 right-angle + output TVS", 0.5, 20.35,
             [("SL_OUT", 1.5, 2.2, 0.6), ("GND", -1.5, 2.2, 0.6)],
             "Starlink header on its edge, wired by column", extra=starlink_extra, notes=UFN + ("D1204 = 5.0SMDJ36A (proposed 30 Nov), SMC: courtyard of the D201 footprint.",)),
        conn("conn_spare", "B13", "J1301", "Spare output header group: Micro-Fit 3.0 2 circuit right-angle, used twice", 0.5, 20.35,
             [("SPn_OUT (circuit 2)", 1.0, 3.4, 1.1), ("GND (circuit 1)", -1.0, 3.4, 1.1)],
             "spare output header on its edge, directly in front of its eFuse",
             instances=[{"name": "spare 1", "ref_offset": 0}, {"name": "spare 2", "ref_offset": 1}], notes=UFN),
    ] + ui()
