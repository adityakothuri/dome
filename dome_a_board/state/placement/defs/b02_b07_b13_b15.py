"""B02 PV protection, B07 always-on 3.3 V (LM5163), B13 spare outputs (2 x TPS16630), B15 SHT40.
lm5163.md section 9 (p.24, p.25, Figures 7-18 / 7-19 p.25, p.26); tps1663.md section 9 (p.31, p.32, Figure 9-12 p.34);
sht40.md section 1 / layout (p.16, Figure 17)."""
from modlib import Module


def pv():
    m = Module("b02_pv", "B02", "B2 PV input protection: fuse, TVS, reverse-polarity FET in the return")
    m.at("F201", 0, 0, 0, "PV fuse first after the header: W end from J201 circuit 3, E end = PV_POS")
    m.next("D201", "F201", "E", 1.2, 90, 0, "5 kW TVS across PV_POS / PV_NEG right after the fuse, before anything else sees the surge; needs copper at both pads (5.0smdj54ca.md note: rating assumes 8 x 8 mm copper)", align="hi")
    m.next("Q201", "F201", "S", 1.4, 180, 0, "reverse-polarity FET in the PV return: drain (PV_NEG) W toward the header, source (GND) E", align="lo")
    m.next("D202", "Q201", "S", 0.6, 0, 0, "12 V gate clamp at the FET gate / source", align="lo")
    m.next("R202", "D202", "E", 0.3, 0, 0, "gate discharge at the FET")
    m.next("R201", "D202", "S", 0.5, 0, 0, "gate feed from PV+, 100 V class: kept 0.5 mm from other copper (5.6: clearance on PV nets)", align="lo")
    m.next("TP202", "R201", "E", 0.2, 0, 0, "test pad PV return (not ground)")
    m.next("TP201", "D201", "S", 0.2, 0, 0, "test pad PV+ after the fuse", align="hi")
    # round 19: parts added to B02 on 1 / 2 Dec: fast gate turn-off diode across R201, fallback-charger landing pad pair on PV_POS / GND (NOT populated)
    bx = m.box(list(m.parts))
    m.fill(["D203"], (bx[0], bx[1] - 3.6, bx[2], bx[3]), "gate turn-off diode across R201 (anode gate net, cathode PV_POS)", None, (m.parts["R201"]["x"], m.rect("R201")[1] - 1.0))
    bx = m.box(list(m.parts))
    m.fill(["TP203"], (bx[0], bx[1] - 3.3, bx[2], bx[3]), "landing pad pair PV_POS / GND (plated holes, NOT populated; STOP note in the netlist)", None, (bx[2] - 4.0, bx[1] - 1.5))
    bx = m.box(list(m.parts))
    m.port("PV_CONN_P from J201 circuit 3", bx[0], m.parts["F201"]["y"], "W", 7.3, 3.1, "PV input 7.3 A: 3.1 mm on 1 oz outer")
    m.port("PV_NEG from J201 circuit 1", bx[0], m.parts["Q201"]["y"], "W", 7.3, 3.1)
    m.port("PV_POS to the charger (and the always-on solar leg)", bx[2], m.parts["D201"]["y"], "E", 7.3, 3.1)
    m.port("GND", bx[2], m.parts["Q201"]["y"], "E", 7.3, 3.1)
    m.keepout("PV nets up to 87 V clamp: 0.5 mm or more to any other net (mega prompt 5.6), no low-voltage part inside this box", bx[0], bx[1], bx[2], bx[3])
    m.note("No TI layout example applies; arrangement follows the power flow (19.1: PV connector -> PV protection -> charger) and mega prompt 5.6 / 16.2 (clearance on PV nets 0.5 mm or more, creepage for 60 V).")
    m.note("F201 (0451010.MRL) dimensions are NOT FOUND in the repo (connectors.md slot 10.3: 'dimensions page not read'); D201 has no land pattern in its sheet (F-34). J201 is in conn_pv.")
    m.need("W side: both PV wires from conn_pv (7.3 A, 3.1 mm each). E side: PV_POS and GND to the charger's W side.")
    m.need("Nothing at battery voltage or 3.3 V may sit inside or cross this box (52 V next to low-voltage nets, CRITIC 5b).")
    return m


def aon():
    m = Module("b07_aon", "B07", "B7 always-on 3.3 V: diode-OR, LM5163 buck")
    m.at("U701", 0, 0, 0, "buck. rot 0: pins 1-4 (GND, VIN, EN/UVLO, RON) on W, 5-8 (FB, PGOOD, BST, SW) on E")
    m.next("C701", "U701", "W", 0, 90, 0.15, "input capacitor as close as possible to VIN / GND (pins 2 / 1): the critical high di/dt loop (layout items 1, 2; Figure 7-18)", align="hi")
    m.next("R702", "U701", "W", 0, 0, 0, "RRON against pin 4, minimal trace: RON is noise sensitive, under 20 pF to ground (layout item 9)", align="lo")
    m.next("C702", "C701", "N", 0, 0, 0, "second input capacitor, directly beyond the first", align="hi")
    m.next("C703", "C702", "E", 0, 0, 0, "third input capacitor, beside the second")
    m.next("C704", "U701", "E", 0, 90, 0, "bootstrap capacitor beside pins 7 / 8 (Figure 7-19: BST capacitor beside pins 7 and 8)", align="hi")
    m.next("R703", "U701", "E", 0, 90, 0, "RFB1 at the FB pin (pin 5), shortest FB trace (layout item 8)", align="lo")
    m.next("L701", "U701", "E", 2.1, 0, 1.5, "inductor close to SW (pin 8), SW copper minimal (layout item 3)", align="hi")
    m.next("C707", "L701", "S", 0.1, 0, 0, "output capacitor at the inductor's output side, return to the GND pin and pad", align="hi")
    m.next("C708", "C707", "S", 0, 0, 0, "not fitted second output capacitor footprint")
    m.decouple("C701", "U701", "2 VIN", "W", 2.0)
    m.decouple("C704", "U701", "7 BST", "E", 2.0)
    u = m.rect("U701")
    bx = m.box(list(m.parts))
    area = (bx[2] - 25.3, bx[3] - 16.8, bx[2], bx[3])
    m.fill(["D703", "D701", "D702", "R701", "TP701"], area, "input end: OR-node TVS, the two OR diodes and the solar-leg series resistor, before the input capacitors", None, corner="bl")
    m.fill(["R704", "R705", "C705", "C706", "R709", "TP702"], area, "RFB2 at the FB pin, ripple-injection network RA / CA / CB at FB, PGOOD pull-up, output test pad", None, (u[2] + 1.5, u[1] - 1.5))
    m.fill(["R708", "R707", "R706"], area, "UVLO divider from the OR node to EN/UVLO (pin 3)", None, (u[0] - 1.0, u[1] - 1.5))
    # round 19: output isolation link and its pad group of three (REL-006), at the output end
    bx = m.box(list(m.parts))
    m.at("JP701", bx[2] - 3.75, bx[1] - 0.1 - 1.95, 0, "regulator output isolation link AON_3V3_REG to +3V3_AON (fitted by default), under the output capacitors")
    m.at("TP703", bx[0] + 3.8, bx[1] - 0.1 - 1.25, 0, "pad group of three (load and feed terminals of the link) at the W end of the same strip, clear of the two input legs' way out")
    bx = m.box(list(m.parts))
    m.port("VBAT_SYS (battery leg)", bx[0], m.parts["D701"]["y"], "W", 0.15, 0.3, "always-on 0.15 A: 0.3 mm track or wider")
    m.port("PV_POS (solar leg, up to 87 V)", bx[0], m.parts["D702"]["y"], "W", 0.15, 0.3)
    m.port("+3V3_AON", bx[2], m.parts["C707"]["y"], "E", 0.15, 0.3)
    m.port("GND", m.parts["U701"]["x"], bx[1], "S", 0.15, 0.3)
    m.loop("input loop CIN - VIN - GND", ["C701", "U701"], "lm5163.md Figure 7-18 (p.25)")
    m.note("lm5163.md section 9 (p.24, p.25) items 1 to 10; layout example Figure 7-19 (p.26): single-sided, BST capacitor beside pins 7 and 8, thermal vias under the pad.")
    m.note("FB resistors are above 100 kohm: the VOUT sense trace must stay away from SW, the inductor and VIN, on another layer with ground between (lm5163.md p.25, p.26).")
    m.need("W side: VBAT_SYS and PV_POS (both small currents; PV_POS is the 87 V net: 0.5 mm clearance). E side: +3V3_AON to the MCU.")
    m.need("Small switch node, but still: 10 mm or more from the crystal, the RTC and the SHT40.")
    return m


def spares():
    m = Module("b13_spares", "B13", "B13 two spare 12 V outputs (TPS16630 each) side by side, with the IMON buffer")
    x = 0.0
    for n, (u, cin, cout, rilim, rimon, cdv, rsh, d) in enumerate((("U1301", "C1301", "C1302", "R1301", "R1302", "C1304", "R1304", "D1301"),
                                                                    ("U1302", "C1311", "C1312", "R1311", "R1312", "C1314", "R1314", "D1302"))):
        m.at(u, x, 0, 0, "eFuse %d. rot 0: IN (pins 1-3) upper W, OUT (pins 18-20) upper E: power straight through W to E (Figure 9-12); PowerPAD on the ground plane directly under the device (layout item 6)" % (n + 1))
        m.next(cin, u, "W", 0, 90, 0, "input capacitor IN to GND at the pins (layout item 1)", align="hi")
        m.next(cdv, u, "W", 0, 0, 0, "C(dVdT) at pin 10, other end to GND by the shortest trace (layout item 3)", align="lo")
        m.next(cout, u, "E", 0, 90, 0, "output capacitor OUT to GND at the pins", align="hi")
        m.next(rilim, u, "E", 0, 90, 0, "R(ILIM) at pin 11, shortest trace, no coupling to switching signals (layout items 3, 4)", align="lo")
        m.next(rimon, rilim, "E", 0, 90, 0, "R(IMON) at pin 14 (layout item 3)")
        m.next(rsh, cdv, "N", 0, 0, 0, "SHDN pull-down at the pin (pin 13 side reached under the part): output OFF with a blank MCU")
        m.next(d, cout, "N", 0.2, 0, 0, "freewheel / clamp Schottky close to OUT and GND, on the way out (layout item 5)", align="lo")
        m.decouple(cin, u, "1-3 IN", "W", 2.0)
        m.decouple(cout, u, "18-20 OUT", "E", 2.0)
        x += 17.0
    bx = m.box(list(m.parts))
    area = (bx[0], bx[3] - 12.9, bx[0] + 33.8, bx[3])
    m.fill(["U1303"], area, "dual follower buffering both IMON signals to the ADC pads", 0, corner="bl")
    m.next("C1321", "U1303", "E", 0, 90, 0, "V+ decoupling at pin 8", align="hi")
    m.decouple("C1321", "U1303", "8 V+", "E", 2.0)
    m.fill(["R1303", "C1303", "R1305", "C1305", "R1313", "C1313", "R1315", "C1315", "R1320", "TP1301", "TP1302"], area,
           "IMON filters at the follower inputs, output series resistors and ADC reservoir capacitors, shared fault pull-up, output test pads", None, corner="bl")
    bx = m.box(list(m.parts))
    m.port("VLOAD", bx[0], m.parts["U1301"]["y"] + 2.0, "W", 6.8, 1.1, "2 x 3.4 A spare outputs: 1.1 mm each on 1 oz outer (trace_widths.md), sized for twice full load (tps1663 layout item 2); the feed runs along the N edge to the second eFuse")
    m.port("VLOAD second entry at the U1302 IN pins (channel 2)", m.parts["U1302"]["x"] - 3.0, m.parts["U1302"]["y"] + 2.0, "N", 3.4, 1.1, "CRITIC M14: channel 2's IN pins are 17 mm inside the box from the W port; the feed must reach them along the N edge or from above")
    m.port("SP1_OUT to J1301", m.parts["D1301"]["x"], bx[3], "N", 3.4, 1.1)
    m.port("SP2_OUT to J1302", m.parts["D1302"]["x"], bx[3], "N", 3.4, 1.1)
    m.port("SP1_EN / SP2_EN / SP_FLT_N / SPn_IMON, +3V3_AON", m.parts["U1303"]["x"], bx[1], "S")
    m.note("tps1663.md section 9 (p.31, p.32) items 1 to 6; layout example for the HTSSOP: Figure 9-12 (p.34).")
    m.note("Pin sides: HTSSOP-20 pins 1-10 on one side, 11-20 on the other (tps1663.md pin table). D1301 / D1302 = SS54, SMA (proposed 30 Nov). J1301 / J1302 are in conn_spare. Reshaped 30 Nov (second packing round) from two stacked channels (17.5 x 21.0) to two channels side by side.")
    m.need("W side: VLOAD (6.8 A total). N side: the two outputs to the conn_spare headers (3.4 A each).")
    return m


def sht():
    m = Module("b15_sht40", "B15", "B15 SHT40 enclosure humidity sensor")
    m.at("U1501", 0, 0, 0, "sensor at a board edge behind isolation slots; no copper under it other than the pin pads (sht40.md p.16, Figure 17 caption)")
    m.next("C1501", "U1501", "E", 0.3, 90, 0, "VDD decoupling at the pin (sht40.md Figure 1, p.3)")
    m.decouple("C1501", "U1501", "VDD", "E", 2.0)
    r = m.rect("U1501")
    m.keepout("no copper, no coating: sensor opening (16.2); slots on three sides when placed", r[0] - 1.0, r[1] - 1.0, r[2], r[3] + 1.0)
    m.port("I2C_A / PI_3V3 / GND (thin traces only, minimal copper)", m.rect("C1501")[2], 0, "E")
    m.note("sht40.md section 1 (p.15, p.16): no solder on the die pad, no copper under the sensor; mega prompt 1.4: SHT40 thermally isolated (slots, keep-away from hot parts, minimal copper).")
    m.need("A board edge, as far as possible from the charger, boost and buck (BOARD_SHAPE_REQUIREMENTS section 4); the W / N / S sides of the box become slots.")
    return m


def modules():
    return [pv(), sht()]      # round 21: b07_aon removed with block B07 (D-029)      # round 19: b13_spares removed with block B13 (D-028)
