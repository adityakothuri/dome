"""B03 battery hub in one straight line: fuse, reverse-battery block (LM74502), bank shunt + INA228, load disconnect (LM74502).
lm74502.md section 9 (p.19, Figure 11-1 p.20); ina228.md section 9 (p.39, Figure 10-1)."""
from modlib import Module, pad_at

DEPTH = 19.0   # module depth: courtyard sum x 1.5 over the 59 mm line (mega prompt 19.1)


def modules():
    m = Module("b03_hub", "B03", "B3 / B5 / B6 battery hub, straight line W to E: fuse, input stage, bank node, shunt + monitor, load disconnect")
    m.at("F301", 0, 0, 0, "fuse holder first in the path, at the battery end (W); hand access from above; 15.0 mm bound with the fuse: outside the lid pedestal")
    m.next("Q301", "F301", "E", 0.4, 180, 0, "reverse-block FET, battery side: drain (BATA_F) W at the fuse, source (common node) E")
    m.next("Q302", "Q301", "E", 0.3, 0, 0, "reverse-block FET, bus side: source (common node) W against Q301's source, drain (BAT_BANK) E")
    m.next("R501", "Q302", "E", 2.6, 0, 0, "bank shunt in line: W end BAT_BANK (Q302 drain; the bank bus leaves N from this node), E end VBAT_SYS; Kelvin pair from the inner pad edges straight down to the INA228 (ina228 layout item 1)")
    m.next("Q601", "R501", "E", 2.6, 180, 0, "load-disconnect FET, bus side: drain (VBAT_SYS) W at the shunt (the charger output lands on this node), source E")
    m.next("Q602", "Q601", "E", 0.3, 0, 0, "load-disconnect FET, load side: source W against Q601's source, drain (VLOAD) E = the load end of the line")
    row = m.box(list(m.parts))
    fb = m.box(["Q301", "Q302"])
    m.next("U301", fb, "S", 0.3, 0, 0, "controller directly under the common-source junction: GATE and SRC short to both FETs (layout items 2, 5; Figure 11-1: Q1 and Q2 either side of the IC)")
    m.next("C302", "U301", "E", 0, 0, 0, "VS bypass at pin 5 (layout item 1)", align="lo")
    m.next("C301", "U301", "S", 0, 0, 0, "charge-pump capacitor VCAP to VS at pins 4 / 5, on the IC, off the FET copper (layout item 4)")
    m.decouple("C302", "U301", "5 VS", "E", 2.0)
    m.decouple("C301", "U301", "4/5 VCAP-VS", "S", 2.0)
    m.next("U501", "R501", "S", 2.7, 90, 0, "battery monitor under the shunt. rot 90: pins 6-10 (VS, GND, VBUS, IN-, IN+) face N to the shunt, pins 1-5 (A1, A0, ALERT, SDA, SCL) face S")
    m.next("C501", "U501", "N", 0, 0, 0, "differential filter capacitor IN+ to IN- at the pins")
    m.next("R502", "U501", "E", 0, 90, 0, "IN+ filter resistor at the IC end of the Kelvin pair", align="hi")
    m.hug("C502", "U501", 6, "VS bypass AT pin 6, pad to pin (ina228 layout item 2; CRITIC section 5)")
    m.decouple("C502", "U501", "6 VS", "W", 2.0)
    m.next("R503", "U501", "W", 0, 90, 0, "IN- filter resistor at the IC end of the Kelvin pair", align="hi") if False else m.fill(["R503"], (m.rect("U501")[0] - 6, m.rect("U501")[1] - 3, m.rect("U501")[2] + 6, m.rect("U501")[3] + 6), "IN- filter resistor at the IC end of the Kelvin pair", None, pad_at(m, "U501", 9))
    f6 = m.box(["Q601", "Q602"])
    m.next("U601", f6, "S", 0.3, 0, 0, "load-disconnect controller directly under the common-source junction (Figure 11-1)")
    m.next("C602", "U601", "E", 0, 0, 0, "VS bypass at pin 5 (layout item 1)", align="lo")
    m.next("C601", "U601", "S", 0, 0, 0, "charge-pump capacitor at pins 4 / 5")
    m.decouple("C602", "U601", "5 VS", "E", 2.0)
    m.decouple("C601", "U601", "4/5 VCAP-VS", "S", 2.0)
    y1 = row[3]
    y0 = y1 - DEPTH
    area = (row[0], y0, row[2], y1)
    # fourth round: a 7.0 x 7.0 mm place under the fuse end, 2.9 mm in from the S edge, is kept free for the enclosure's NINTH post (window Xb 90..106, Yb 40..50
    # on the board when the hub is turned 180 over the battery header): 6.5 mm circle on top, 7 mm round underneath. Nothing is poured into it.
    m.lane("post9", row[0] + 4.2, y0 + 2.9, row[0] + 11.2, y0 + 9.9)
    m.extra["post9"] = dict(x=4.2 + 3.5, y=2.9 + 3.5, note="centre of the corner kept free for the ninth enclosure post, module frame")
    m.next("D301", "F301", "S", 0.2, 0, 1.0, "battery bus TVS at the fused battery node, directly under the fuse's bus-side end (1 mm past it: the place for the ninth post is beside it)", align="hi")
    m.fill(["J101"], area, "pack-A NTC header (top entry) at the battery end of the hub, on the module's S edge: the NTC pair arrives with the battery leads (fourth round: moved here from the charger module; CHG_TS runs to the charger as a small-signal lane)", 0, (m.rect("D301")[2] + 3.7, y0))
    u3, u6, u5 = m.parts["U301"], m.parts["U601"], m.parts["U501"]
    m.fill(["R304", "C303", "Q304", "R310", "R311", "R312", "C305", "D303", "D304"], area, "gate network of the reverse block beside the IC: RG / Cdvdt, gate clamp transistor with its base feeds, source-node Schottky", None, (u3["x"] + 3, u3["y"] - 2))
    m.fill(["R603", "C603", "R601", "R602", "TP601"], area, "gate slew parts RG / Cdvdt, LOAD_EN pull-down, force-on series resistor, VLOAD test pad", None, (u6["x"] - 3, u6["y"] - 2))
    m.fill(["JP601"], area, "force-on jumper (MCU-008), on the module's S edge for access; fourth round: beside the corner kept for the ninth post, at the fuse end, clear of the buses that pass under the hub and 3 mm or more from the Starlink switch's gate nodes", 0, (row[0] + 18.5, y0))
    m.fill(["R504", "TP501", "TP302"], area, "ALERT pull-up, test pads VBAT_SYS and BAT_BANK beside the shunt", None, (u5["x"] + 5, u5["y"]))
    m.fill(["D302", "TP301", "TP305"], area, "leakage-return Schottky on the bank bus, test pad battery + after the fuse, ground post", None, (m.parts["D301"]["x"] + 8, m.parts["D301"]["y"]))
    m.fill(["D305", "R313", "C304", "R305", "R308", "R309", "JP301", "Q303", "R303", "R306", "R307", "TP303", "TP304", "TP306"], (area[0] + 3.4, area[1], area[2], area[3]),
           "enable loop (plug-present), enable delay and clamp, bypass switch Q303 / R303 with its gate divider, test pads: under the fuse, between the battery end and the controller; the 3.4 mm strip at the W edge stays free for the battery + entry from below", None, (m.parts["F301"]["x"] + 4, y0 + 3))
    for tp_, pin_ in (("TP304", 4), ("TP306", 1)):   # third round (CRITIC M14): gate and common-source test pads AT Q301, not on 24 to 30 mm stubs
        del m.parts[tp_]
        m.hug(tp_, "Q301", pin_, "test pad re-seated at the Q301 %s pad (CRITIC M14: no long stub on the charge-pump gate node)" % ("gate" if pin_ == 4 else "source"))
    m.unblock()
    bx = m.box(list(m.parts))
    node_b = (m.rect("Q302")[2] + m.rect("R501")[0]) / 2
    node_s = (m.rect("R501")[2] + m.rect("Q601")[0]) / 2
    m.port("BATA_F / battery + from J301", bx[0], m.parts["F301"]["y"], "W", 7, 2.9, "battery A lead to hub 7 A: 2.9 mm on 1 oz outer")
    m.port("battery + alternative entry from below (header under the fuse)", bx[0] + 1.7, bx[1], "S", 7, 2.9, "same net, when conn_battery sits under the fuse end: a free 3.4 mm strip runs up the W edge to the fuse's battery pad")
    m.port("BAT_BANK to the ports", node_b, bx[3], "N", 15, 8.3, "VBAT bus 15 A: 8.3 mm (poured, doubled on the bottom); leaves N from the node between Q302 and the shunt")
    m.port("VBAT_SYS from the charger", node_s, bx[3], "N", 8, 3.5, "charger output to hub 8 A: 3.5 mm; lands between the shunt and Q601")
    m.port("VLOAD", bx[2], m.parts["Q602"]["y"], "E", 12, 6.1, "VLOAD 12 A (_shared.yaml); 12 A row of trace_widths.md: 6.1 mm")
    m.port("VLOAD alternative exit N at the Q602 drain", bx[2] - 2.0, bx[3], "N", 12, 6.1, "same net, when the loads lie N of the hub")
    m.port("GND (star point at the hub)", m.parts["D301"]["x"], bx[1], "S", 15, 8.3)
    m.port("I2C_A / INA_ALERT_N / LOAD_EN, +3V3_AON", m.parts["U501"]["x"], bx[1], "S")
    m.port("CHG_TS (J101, pack-A NTC lead) to the charger", m.parts["J101"]["x"], bx[1], "S", None, None, "top-entry header: lead rises from the board")
    m.keepout("fuse and holder up to 15.0 mm (seated height to be measured); finger / puller access from above", *m.rect("F301"))
    m.note("lm74502.md section 9 (p.19) and Figure 11-1 (p.20): CIN at VS, GATE / SRC close to the FETs, thick source / drain copper, charge-pump capacitor away from the MOSFET, short gate trace.")
    m.note("ina228.md section 9 (p.39), Figure 10-1: Kelvin connection, bypass at VS / GND, sense traces straight from the shunt pads to pins 10 / 9.")
    m.note("Pin sides: DDF8 pins 1-4 on one long side and 5-8 on the other; VSSOP-10 pins 1-5 / 6-10 (pin tables in lm74502.md, ina228.md); pin-1 corner to be confirmed on the footprints.")
    m.note("Straight line (second packing round, 30 Nov): battery in at the W end, VLOAD out at the E end. The bank node is electrically in the middle of the line (between Q302 and the shunt), so BAT_BANK leaves N there, 58 % along the module; taking it to the E end inside the module would add an 8.3 mm strip to the depth. J301 is in conn_battery.")
    m.need("W end (or S side under the fuse): battery + from the battery header, 7 A; put conn_battery at this end.")
    m.need("N side: BAT_BANK bus to both port switches (15 A, 8.3 mm) from the node at 58 % of the length; VBAT_SYS from the charger (8 A, 3.5 mm) at 74 %.")
    m.need("E end: VLOAD to the Pi buck, Starlink switch and spares (12 A, 6.1 mm).")
    m.need("The fuse (up to 15.0 mm) must be outside the lid pedestal and reachable with the lid off.")
    return [m]
