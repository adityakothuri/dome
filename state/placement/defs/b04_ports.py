"""B04 B-pack port switch (one module, used twice) and the shared references / supervisor / buffer.
lm74502.md section 9 (p.19, Figure 11-1); ina186.md section 9 (p.25, Figure 10-2)."""
from modlib import Module


W_BOX, DEPTH = 32.65, 18.4   # courtyard sum x 1.5 = 588 mm2 (mega prompt 19.1): 32.65 x 18.4 = 601; the power row is 32.6 long


def modules():
    m = Module("b04_port", "B04", "B4 one B-pack port, power row over one logic row: shunt, back-to-back switch, sense, latched trip (port 1 references; port 2 = +30)")
    m.instances = [{"name": "port 1 (dock R)", "ref_offset": 0}, {"name": "port 2 (dock L)", "ref_offset": 30}]
    m.at("R401", 0, 0, 0, "port shunt on the bus side of the FETs: W end = BAT_BANK, E end = FETs; Kelvin pair from the inner pad edges to the INA186 below (ina186 layout items 1, 3)")
    m.next("Q401", "R401", "E", 0.4, 180, 0, "switch FET, bus side: drain W at the shunt, source (common node) E")
    m.next("Q402", "Q401", "E", 0.3, 0, 0, "switch FET, port side: source W against Q401's source, drain (port) E")
    m.next("D401", "Q402", "E", 0.4, 0, 0, "port TVS at the port side, in line on the way to the dock header (16.2)", align="hi")
    row = m.box(list(m.parts))
    x0, y1 = row[0], row[3]
    area = (x0, y1 - DEPTH, x0 + W_BOX, y1)
    fb = m.box(["Q401", "Q402"])
    m.next("U401", fb, "S", 0.3, 0, 0, "switch controller directly under the common-source junction: GATE / SRC short to both FETs (lm74502 layout items 2, 5; Figure 11-1)")
    m.next("C402", "U401", "E", 0, 0, 0, "VS bypass at pin 5 (layout item 1)", align="lo")
    m.next("C401", "U401", "S", 0, 0, 0, "charge-pump capacitor at pins 4 / 5, off the FET copper (layout item 4)")
    m.next("U402", "R401", "S", 2.7, 90, 0, "current-sense amplifier under the shunt. rot 90: pins 5-8 (OUT, NC, IN+, IN-) face N to the shunt, 1-4 (VS, ENABLE, REF, GND) face S")
    m.next("C403", "U402", "N", 0, 0, 0, "differential input filter at pins 7 / 8, as close as possible (ina186 layout item 3)")
    m.next("R402", "U402", "W", 0, 90, 0, "IN+ filter resistor at the IC end of the Kelvin pair", align="hi")
    m.next("R403", "U402", "E", 0, 90, 0, "IN- filter resistor at the IC end of the Kelvin pair", align="hi")
    m.next("C404", "U402", "S", 0, 0, 0, "VS bypass at pin 1 (ina186 layout item 2)")
    for c, ic, s, p in (("C402", "U401", "E", "5 VS"), ("C401", "U401", "S", "4/5 VCAP-VS"), ("C404", "U402", "S", "1 VS")):
        m.decouple(c, ic, p, s, 2.0)
    m.at("J402", area[2] - 3.48, area[1] + 3.3, 0, "wing-pack NTC header (top entry) at the dock end of the module, in the logic row so the power row runs out E unobstructed")
    m.next("D402", "J402", "W", 0.1, 0, 0, "negative clamp at the header, before the signal runs to the ADC (16.2)", align="lo")
    u1 = m.parts["U401"]
    ica = (area[0], area[1], m.rect("D402")[0] - 1.7, area[3])
    m.fill(["U403"], ica, "overcurrent window comparator, next to the amplifier output", 0, (m.parts["U402"]["x"] + 7.5, area[1] + 1.7))
    m.next("C406", "U403", "E", 0, 90, 0, "VCC bypass at pin 8", align="hi")
    m.fill(["U404"], ica, "trip latch beside the comparator (wire-OR node is short)", 0, (u1["x"] + 9.0, area[1] + 1.4))
    m.next("C407", "U404", "E", 0, 90, 0, "VCC bypass at pin 8", align="hi")
    m.decouple("C406", "U403", "8 VCC", "E", 2.0)
    m.decouple("C407", "U404", "8 VCC", "E", 2.0)
    m.fill(["R417", "R416", "R418", "R419", "R420"], area, "NTC series resistor at the header, pull-up, divider to the ADC pin, return resistor", None, (m.parts["D402"]["x"] - 4, m.parts["D402"]["y"]))
    m.fill(["D403"], area, "round 19 (V4): Schottky across the body diode of Q402 (anode P1_SRC, cathode P1_PORT), at the FET", None, (m.parts["Q402"]["x"], m.rect("Q402")[1] - 1.2))
    m.fill(["R412", "R413", "R414", "C408", "R415"], area, "port voltage divider, fed from the port side by the TVS, with its filter", None, (m.parts["D401"]["x"], m.rect("D401")[1] - 1.5))
    m.fill(["R404", "C405", "R405", "R406", "R407", "R408", "R409", "R410", "R411", "TP401", "TP402", "TP403"], area,
           "logic row: ADC filters, EN divider at the controller, pull-downs, test pads", None, (u1["x"] + 2, area[1] + 2))
    bx = m.box(list(m.parts))
    m.port("wing NTC lead (J402, top entry)", m.parts["J402"]["x"], bx[1], "S")
    m.port("P1_PK (pack node of this dock; V4: was BAT_BANK) from its isolation cell b04_iso", bx[0], m.parts["R401"]["y"], "W", 12, 6.1, "B port 12 A: 6.1 mm on 1 oz outer (poured, doubled on the bottom)")
    m.port("PORT+ to the dock header", bx[2], m.parts["D401"]["y"], "E", 12, 6.1, "leaves E from the TVS end of the power row, the TVS is the last part of the power row")
    m.port("PORT+ alternative exit N at the TVS", m.parts["D401"]["x"], bx[3], "N", 12, 6.1)
    m.port("GND (port return)", m.parts["D401"]["x"], bx[1], "S", 12, 6.1)
    m.port("PORTn_EN / ARM / OC_N / VSENSE / ISENSE, references, +3V3_AON", m.parts["U403"]["x"], bx[1], "S")
    m.note("lm74502.md section 9 (p.19), Figure 11-1 (p.20); ina186.md section 9 (p.25), Figure 10-2 (p.26): Kelvin connection, bypass at VS, CF at the input pins.")
    m.note("Port 2 is the same module with every reference + 30 (R431, Q431 ...). `scripts/cluster_check.py` counts both copies.")
    m.note("Q401 / Q402 = BSC014N06NS (intent, proposed 30 Nov), courtyard of the Q302 footprint in state/footprints.json. J401 is in conn_dock.")
    m.note("Reshaped 30 Nov (second packing round) from 29.4 x 22.6 to a power row over the logic parts. The 37 x 15 asked for is not reachable with the KiCad courtyards at the 19.1 budget (courtyard sum 392 mm2): the power row alone is 32.6 x 6.7 and the Kelvin gap + amplifier under the shunt need 6.6 below it, so the shallowest box is about 40 x 15.2; 32.65 x 18.4 is used because both ports then stand in a 19 mm band or an 18.4 mm column.")
    m.need("W side: BAT_BANK from the hub (12 A, 6.1 mm). E end (or N at the TVS): port + to the dock header (12 A); put conn_dock at this end.")
    m.need("S side: signals to the MCU and the shared references (b04_shared).")
    return [m, shared()]


def shared():
    m = Module("b04_shared", "B04", "B4 shared parts for both ports: 1.25 V / 2.5 V references, threshold string, rail supervisor, voltage buffer, NTC ADC")
    m.at("U461", 0, 0, 0, "1.25 V reference")
    m.next("C461", "U461", "W", 0, 90, 0, "input bypass at pin 1", align="hi")
    m.next("C462", "U461", "E", 0, 90, 0, "output capacitor at pin 2")
    m.next("U462", "C462", "E", 1.6, 0, 0, "2.5 V reference", align="lo")
    m.next("C463", "U462", "W", 0, 90, 0, "input bypass at pin 1", align="hi")
    m.next("C464", "U462", "E", 0, 90, 0, "output capacitor at pin 2")
    m.next("U463", "C464", "E", 1.6, 0, 0, "3.3 V rail supervisor: source of both CLR pull-ups", align="lo")
    m.next("C467", "U463", "W", 0, 90, 0, "VDD bypass at pin 2 (tps3840.md: 0.1 uF minimum)")
    row = m.box(list(m.parts))
    area = (row[0], row[3] - 8.6, row[0] + 26.4, row[3])
    m.at("U464", area[0] + 1.46 + 3.22, area[1] + 1.83, 0, "dual follower between the port dividers and the ADC pads")
    m.next("C468", "U464", "W", 0, 90, 0, "V+ bypass at pin 8", align="hi")
    m.next("U465", "U464", "E", 3.1, 0, 0, "I2C ADC for the two wing-pack NTCs (ads1115.md: VSSOP-10, pins 1-5 W, 6-10 E)", align="lo")
    m.next("C469", "U465", "E", 0, 90, 0, "VDD bypass at pin 8 (ads1115.md pin table, p.3)", align="hi")
    m.next("C409", "U465", "W", 0, 90, 0, "filter capacitor at AIN0 (pin 4)", align="lo")
    m.next("C439", "C409", "W", 0, 90, 0, "filter capacitor at AIN1 (pin 5 is on the other side: short trace under the part)")
    for c_, ic_, pin_ in (("C464", "U462", 2), ("C468", "U464", 8)):   # third round: re-seated pad to pin once everything else stands
        del m.parts[c_]
        m.hug(c_, ic_, pin_, "re-seated against pin %d of %s, capacitor pad to pin pad (CRITIC 2026-11-30 section 5)" % (pin_, ic_))
    for c, ic, s, p in (("C461", "U461", "W", "1 IN"), ("C462", "U461", "E", "2 OUT"), ("C463", "U462", "W", "1 IN"), ("C464", "U462", "E", "2 OUT"),
                        ("C467", "U463", "W", "2 VDD"), ("C468", "U464", "W", "8 V+"), ("C469", "U465", "E", "8 VDD"), ("C409", "U465", "W", "4 AIN0")):
        m.decouple(c, ic, p, s, 2.0)
    m.fill(["R461", "R462", "R463", "C465", "C466", "TP461", "TP462"], area, "threshold string with its tap capacitors, reference test pads", None, corner="tr")
    bx = m.box(list(m.parts))
    m.port("references and CLR to both port modules; buffered port voltages to the MCU ADC", (bx[0] + bx[2]) / 2, bx[1], "S")
    m.note("Quiet analogue: place with the MCU, away from every switch node; equal distance to the two port modules is not needed (DC levels).")
    m.note("Two rows since the second packing round (30 Nov): 26.4 x 8.6, so that it stands beside the MCU between the rail bands under the board.")
    m.need("No power port. Keep 10 mm or more from the charger, boost and buck switch nodes.")
    return m
