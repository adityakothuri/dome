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
    # round 21: ui_coin and ui_usb removed with block B08 (D-029)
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
    from modlib import intent as _int
    g.fill([r_ for r_ in ("TP1401", "TP1402", "TP1403") if r_ in _int()], area, "test pads at the module's E end (round 22: TP1403 = AM_EN, V6d)", 0, corner="br")
    bx = g.box(list(g.parts))
    _gh_keep(g)
    g.port("+5V_PI (AudioMoth VBUS source)", bx[2], g.parts["U1401"]["y"], "E", 0.5, 0.3, "0.5 A limit (B14); track 0.3 mm or wider")
    g.port("AM_EN, PI_3V3", (bx[0] + bx[2]) / 2, bx[1], "S")
    g.need("J1401 at the end where the AudioMoth lead arrives; J1402 takes the USB data cable from a Pi USB socket; 7.3 mm mated height, finger room above.")
    g.note("C1403 = 10TPB150ML (proposed 30 Nov), 7343 case 2.8 mm high.")
    out.append(g)
    # round 19: ui_env removed with block B16 (D-028: the outside sensor port is off the board)
    # ---- panel button
    g = Module("ui_button", "B17", "Panel button + LED ring header with ESD and LED switch")
    g.at("J1701", 0, 0, 0, "panel button + LED ring header, top entry")
    j = g.rect("J1701")
    area = (j[0], j[3] - 14.3, j[2], j[3])
    g.next("D1701", "J1701", "S", 0.1, 0, -3.5, "ESD diode on the button line at the header (16.2)")
    g.next("D1702", "D1701", "E", 0.3, 0, 0, "ESD diode on the LED cathode line at the header")
    g.next("D1703", "D1702", "E", 0.3, 0, 0, "ESD diode on the LED anode line at the header")
    from modlib import intent as _int      # round 22: netlist V6c (working tree): button contacts go to the Pi's J2 through J1001; R1704 / R1705 / C1701 removed, D1704 added
    if "D1704" in _int():
        g.next("D1704", "D1703", "E", 0.3, 0, 0, "ESD diode footprint on the second button contact (PWRBTN_B) at the header, NOT FITTED (V6c)")
    g.fill([r_ for r_ in ("R1701", "R1702", "Q1701", "R1703", "R1704", "R1705", "C1701") if r_ in _int()], area, "LED feed and series resistors, LED low-side switch (V6: button series resistor, pull-up and debounce capacitor when in the netlist)", None, corner="bl", gap=0.2)
    bx = g.box(list(g.parts))
    _gh_keep(g)
    g.port("BTN_N / BTN_LED, PI_3V3", (bx[0] + bx[2]) / 2, bx[1], "S")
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
             instances=[{"name": "battery A1 header", "ref_offset": 0}, dict(STAGE2, name="battery A2 header J321")]),
        conn("conn_dock", "B04", "J401", "Dock (B-pack port) header group: Mini-Fit Jr 2 circuit right-angle, used twice", 3.5, 23.4,
             [("PORT+ (circuit 2, back row)", 0.0, 12, 6.1), ("PORT- / GND (circuit 1)", -1.5, 12, 6.1)],
             "dock header on the edge nearest its dock; J401 is TBD in the intent, Molex 39-30-1020 per connectors.md slot 2",
             instances=[{"name": "dock R (port 1)", "ref_offset": 0}, {"name": "dock L (port 2)", "ref_offset": 30}], notes=MFN),
        conn("conn_pi", "B10", "J1001", "Pi harness header group: Micro-Fit 3.0 20 circuit right-angle (V6: 43045-2001)", 5.0, 33.05,
             [("+5V_PI", -6.0, 5, 1.8), ("GND", 6.0, 5, 1.8), ("harness signals", 0.0, None, None)],
             "Pi harness header on the edge nearest the Pi's 40-pin header (1.4: harness 100 mm or less); set-back 5.0 mm, not 7.0 (CRITIC C2). Round 21: front = receptacle 7.65 + free wire T 25.40 mm for 18 to 24 circuits (UF3-PS p.21, refs/datasheets/txt/molex_ps-43045-001_microfit.txt line 1037) = 33.05", notes=UFN),
        # round 19: conn_starlink (Micro-Fit, superseded: J1201 is a Mini-Fit 2 since D-022) and conn_spare (B13 removed, D-028) are no longer built
    ] + ui()
