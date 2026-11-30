"""B02 PV protection, B07 always-on 3.3 V (LM5163), B13 spare outputs (2 x TPS16630), B15 SHT40.
lm5163.md section 9 (p.24, p.25, Figures 7-18 / 7-19 p.25, p.26); tps1663.md section 9 (p.31, p.32, Figure 9-12 p.34);
sht40.md section 1 / layout (p.16, Figure 17)."""
from modlib import Module


def pv():
    m = Module("b02_pv", "B02", "B2 PV input protection: fuse, TVS, reverse-polarity FET in the return")
    m.at("F201", 0, 0, 0, "PV fuse first after the header: W end from J201 circuit 3, E end = PV_POS")
    m.next("D201", "F201", "E", 0.5, 90, 0, "5 kW TVS across PV_POS / PV_NEG right after the fuse, before anything else sees the surge; needs copper at both pads (5.0smdj54ca.md note: rating assumes 8 x 8 mm copper)", align="hi")
    m.next("Q201", "F201", "S", 0.6, 180, 0, "reverse-polarity FET in the PV return: drain (PV_NEG) W toward the header, source (GND) E", align="lo")
    m.next("D202", "Q201", "S", 0, 0, 0, "12 V gate clamp at the FET gate / source", align="lo")
    m.next("R202", "D202", "E", 0, 0, 0, "gate discharge at the FET")
    m.next("R201", "D202", "S", 0.5, 0, 0, "gate feed from PV+, 100 V class: kept 0.5 mm from other copper (5.6: clearance on PV nets)", align="lo")
    m.next("TP202", "R201", "E", 0.2, 0, 0, "test pad PV return (not ground)")
    m.next("TP201", "D201", "S", 0.2, 0, 0, "test pad PV+ after the fuse", align="hi")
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
    m.next("C701", "U701", "W", 0, 90, 0, "input capacitor as close as possible to VIN / GND (pins 2 / 1): the critical high di/dt loop (layout items 1, 2; Figure 7-18)", align="hi")
    m.next("R702", "U701", "W", 0, 0, 0, "RRON against pin 4, minimal trace: RON is noise sensitive, under 20 pF to ground (layout item 9)", align="lo")
    m.next("C702", "C701", "W", 0, 90, 0, "second input capacitor")
    m.next("C703", "C702", "W", 0, 90, 0, "third input capacitor")
    m.next("C704", "U701", "E", 0, 0, 0, "bootstrap capacitor beside pins 7 / 8 (Figure 7-19: BST capacitor beside pins 7 and 8)", align="hi")
    m.next("R703", "U701", "E", 0, 0, 0, "RFB1 at the FB pin (pin 5), shortest FB trace (layout item 8)", align="lo")
    m.next("R704", "R703", "E", 0, 0, 0, "RFB2 at the FB pin")
    m.next("L701", "U701", "E", 2.1, 0, 2.1, "inductor close to SW (pin 8), SW copper minimal (layout item 3)")
    m.next("C707", "L701", "E", 0.1, 90, 0, "output capacitor at the inductor's output side, return to the GND pin and pad", align="hi")
    m.next("C708", "C707", "S", 0, 90, 0, "not fitted second output capacitor footprint")
    m.decouple("C701", "U701", "2 VIN", "W", 2.0)
    m.decouple("C704", "U701", "7 BST", "E", 2.0)
    u = m.rect("U701")
    m.flow(["R705", "C705", "C706", "R709", "TP702"], m.rect("R704")[2] - 2.6 - 2.6, m.rect("R703")[1] - 0.05, 9.0, "ripple-injection network RA / CA / CB at FB, PGOOD pull-up, output test pad")
    m.flow(["R708", "R707", "R706"], m.rect("R702")[0] - 0.05 - 9.3, u[1] + 1.3, 9.3, "UVLO divider from the OR node to EN/UVLO (pin 3)")
    bx = m.box(list(m.parts))
    m.flow(["D703", "D701", "D702", "R701", "TP701"], bx[0] - 7.4, bx[3], 7.4, "input end: OR-node TVS, the two OR diodes and the solar-leg series resistor, before the input capacitors")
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
    m = Module("b13_spares", "B13", "B13 two spare 12 V outputs (TPS16630 each) with the IMON buffer")
    y = 0.0
    for n, (u, cin, cout, rilim, rimon, cdv, rsh, d) in enumerate((("U1301", "C1301", "C1302", "R1301", "R1302", "C1304", "R1304", "D1301"),
                                                                    ("U1302", "C1311", "C1312", "R1311", "R1312", "C1314", "R1314", "D1302"))):
        m.at(u, 0, y, 0, "eFuse %d. rot 0: IN (pins 1-3) upper W, OUT (pins 18-20) upper E: power straight through W to E (Figure 9-12); PowerPAD on the ground plane directly under the device (layout item 6)" % (n + 1))
        m.next(cin, u, "W", 0, 90, 0, "input capacitor IN to GND at the pins (layout item 1)", align="hi")
        m.next(cdv, u, "W", 0, 0, 0, "C(dVdT) at pin 10, other end to GND by the shortest trace (layout item 3)", align="lo")
        m.next(cout, u, "E", 0, 90, 0, "output capacitor OUT to GND at the pins", align="hi")
        m.next(rilim, u, "E", 0, 0, 0, "R(ILIM) at pin 11, shortest trace, no coupling to switching signals (layout items 3, 4)", align="lo")
        m.next(rimon, rilim, "N", 0, 0, 0, "R(IMON) at pin 14 (layout item 3)")
        m.next(rsh, cdv, "N", 0, 0, 0, "SHDN pull-down at the pin (pin 13 side reached under the part): output OFF with a blank MCU")
        m.next(d, u, "E", 2.7, 90, 0, "freewheel / clamp Schottky close to OUT and GND, on the way to the header (layout item 5)", align="hi")
        m.decouple(cin, u, "1-3 IN", "W", 2.0)
        m.decouple(cout, u, "18-20 OUT", "E", 2.0)
        y -= 7.6
    bx = m.box(list(m.parts))
    m.at("U1303", bx[0] + 3.2, bx[1] - 0.2 - 1.75, 0, "dual follower buffering both IMON signals to the ADC pads")
    m.next("C1321", "U1303", "E", 0, 0, 0, "V+ decoupling at pin 8", align="hi")
    m.decouple("C1321", "U1303", "8 V+", "E", 2.0)
    m.flow(["R1303", "C1303", "R1305", "C1305", "R1313", "C1313", "R1315", "C1315", "R1320", "TP1301", "TP1302"], m.rect("C1321")[2] + 0.1, bx[1] - 0.2, bx[2] - m.rect("C1321")[2] - 0.1,
           "IMON filters at the follower inputs, output series resistors and ADC reservoir capacitors, shared fault pull-up, output test pads")
    bx = m.box(list(m.parts))
    m.port("VLOAD", bx[0], m.parts["U1301"]["y"] - 3.8, "W", 6.8, 1.1, "2 x 3.4 A spare outputs: 1.1 mm each on 1 oz outer (trace_widths.md), sized for twice full load (tps1663 layout item 2)")
    m.port("SP1_OUT to J1301", bx[2], m.parts["D1301"]["y"], "E", 3.4, 1.1)
    m.port("SP2_OUT to J1302", bx[2], m.parts["D1302"]["y"], "E", 3.4, 1.1)
    m.port("SP1_EN / SP2_EN / SP_FLT_N / SPn_IMON, +3V3_AON", m.parts["U1303"]["x"], bx[1], "S")
    m.note("tps1663.md section 9 (p.31, p.32) items 1 to 6; layout example for the HTSSOP: Figure 9-12 (p.34).")
    m.note("Pin sides: HTSSOP-20 pins 1-10 on one side, 11-20 on the other (tps1663.md pin table). D1301 / D1302 are TBD in the intent: SMB assumed. J1301 / J1302 are in conn_spare.")
    m.need("W side: VLOAD (6.8 A total). E side: the two outputs; put the two conn_spare headers on this side.")
    return m


def sht():
    m = Module("b15_sht40", "B15", "B15 SHT40 enclosure humidity sensor")
    m.at("U1501", 0, 0, 0, "sensor at a board edge behind isolation slots; no copper under it other than the pin pads (sht40.md p.16, Figure 17 caption)")
    m.next("C1501", "U1501", "E", 0.3, 90, 0, "VDD decoupling at the pin (sht40.md Figure 1, p.3)")
    m.decouple("C1501", "U1501", "VDD", "E", 2.0)
    r = m.rect("U1501")
    m.keepout("no copper, no coating: sensor opening (16.2); slots on three sides when placed", r[0] - 1.0, r[1] - 1.0, r[2], r[3] + 1.0)
    m.port("I2C_A / +3V3_AON / GND (thin traces only, minimal copper)", m.rect("C1501")[2], 0, "E")
    m.note("sht40.md section 1 (p.15, p.16): no solder on the die pad, no copper under the sensor; mega prompt 1.4: SHT40 thermally isolated (slots, keep-away from hot parts, minimal copper).")
    m.need("A board edge, as far as possible from the charger, boost and buck (BOARD_SHAPE_REQUIREMENTS section 4); the W / N / S sides of the box become slots.")
    return m


def modules():
    return [pv(), aon(), spares(), sht()]
