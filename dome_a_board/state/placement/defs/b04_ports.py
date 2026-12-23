"""B04 dock packs, round 21 (V6, D-029 item 2): the port switches, their sense, trip latch, shared references, supervisor and buffer are REMOVED.
One dock = header J401 (conn_dock) -> fuse F401 -> pack node P1_PK with a crowbar TVS D401 -> its isolation cell (b04_iso, in b03_iso.py). Port 2 = + 30.
Modules here:
  b04_in   fuse across the module (port pad W over the header's + pin, pack-node pad E), crowbar beside the 6.1 mm pack-node lane, P1_PORT test pad.
  b04_ntc  the wing-pack NTC input: GH header J402 with its clamp, series / return resistors, pull-up and divider (port 2 = + 30).
  b04_adc  ADS1115 U465 on bus A with its bypass and the two AIN filter capacitors (C409, C439) at its pins.
The round-20 file (port switch module b04_port, b04_shared) is in git history (41eed8c)."""
from modlib import Module, pad_at
from b03_hub import put, pour


def front(name, block, title, fuse, tvs, tp, port_net, pk_net, pkw, amps, inst):
    m = Module(name, block, title)
    put(m, fuse, 0.0, 3.65, port_net, "W", "fuse holder across the module: port pad W over the header's + pin, pack-node pad E (D-029 item 2)")
    f = m.rect(fuse)
    m.parts[fuse]["x"] = round(m.parts[fuse]["x"] - f[0], 3)
    f = m.rect(fuse)
    pk = pad_at(m, fuse, pk_net)
    lx0, lx1 = round(pk[0] - pkw / 2, 2), round(pk[0] + pkw / 2, 2)
    if lx1 > f[2]:
        lx0, lx1 = round(f[2] - pkw, 2), f[2]
    for rot in (0, 90, 180, 270):
        m.at(tvs, 0, 0, rot, "crowbar TVS beside the pack-node lane, cathode (%s) E against it, anode (GND) W (reversed_pack_v6.md)" % pk_net)
        k = pad_at(m, tvs, pk_net)
        if k[0] > m.parts[tvs]["x"] + 0.3 and abs(k[1] - m.parts[tvs]["y"]) < 1.0:
            break
        del m.parts[tvs]
    d = m.rect(tvs)
    m.parts[tvs]["x"] = round(m.parts[tvs]["x"] + (lx0 - 0.1 - d[2]), 3)
    m.parts[tvs]["y"] = round(m.parts[tvs]["y"] + (f[1] - 0.2 - d[3]), 3)
    d = m.rect(tvs)
    depth = -d[1]
    m.lane("pkout", lx0, -depth, lx1, f[1])
    if tp:
        fa = pad_at(m, fuse, port_net)
        m.fill([tp], (f[0], -depth, d[0] - 0.05, f[1] - 0.05), "test point on the port side of the fuse", None, (fa[0], f[1] - 1.0))
    m.box_extra = [(lx0, -depth, lx1, f[1])]
    m.keepout("LANE name=pkout net=%s amps=%g layer=top dir=y node=%s :: pack node from the fuse's pad to the module's S edge: %.1f mm of top copper (pack_checks7 I2 / I3); the crowbar's cathode touches it" % (pk_net, amps, fuse, pkw), lx0, -depth, lx1, f[1])
    m.unblock()
    bx = m.box(list(m.parts))
    fa = pad_at(m, fuse, port_net)
    m.port("%s from this pack's header, from below onto the fuse's port pad" % port_net, fa[0], bx[3], "N", amps, pkw, "header to fuse")
    m.port("%s (fused PACK NODE) to its isolation cell" % pk_net, (lx0 + lx1) / 2, bx[1], "S", amps, pkw, "pack node: %.1f mm" % pkw)
    m.keepout("fuse and holder up to 15.0 mm (seated height to be measured); finger / puller access from above", *m.rect(fuse))
    m.instances = inst
    m.note("V6 (D-029): fuse + crowbar in front of the isolation cell; a reversed pack forward-biases the crowbar and opens the fuse or trips the pack protection (reversed_pack_v6.md).")
    m.need("N side: pack + from the header straight below the fuse's W pad. S side: the pack node to its isolation cell.")
    return m


def ntc():
    m = Module("b04_ntc", "B04", "B4 wing-pack NTC input of one dock: GH header, clamp, series / return resistors, pull-up, divider (port 2 = + 30)")
    m.at("J402", 0, 0, 0, "wing-pack NTC header, top entry")
    j = m.rect("J402")
    m.next("D402", "J402", "E", 0.1, 0, 0, "negative clamp at the header, before the signal runs to the ADC (16.2)", align="lo")
    area = (j[0], j[1] - 5.2, j[2] + 9.0, j[3])
    m.fill(["R417", "R420", "R416", "R418", "R419"], area, "series resistor at the header, return resistor, pull-up from PI_3V3, divider to the ADC pin", None, (j[2] + 2.0, j[1]))
    bx = m.box(list(m.parts))
    _gh = m.rect("J402")
    m.keepout("J402: plug from above, 7.3 mm mated (connectors.md slot 7); coating keep-out", *_gh)
    m.port("P1_NTC_ADC to the ADC (U465 AIN0 / AIN1), PI_3V3", bx[2], (bx[1] + bx[3]) / 2, "E")
    m.instances = [{"name": "dock R wing NTC", "ref_offset": 0}, {"name": "dock L wing NTC", "ref_offset": 30}]
    m.need("Within the lead rule of its dock's plug; a quiet lane to the ADC.")
    return m


def adc():
    m = Module("b04_adc", "B04", "B4 ADS1115 for the two wing NTCs and the Starlink sense, with its bypass and the AIN filter capacitors")
    m.at("U465", 0, 0, 0, "I2C ADC on bus A (ads1115.md: VSSOP-10, pins 1-5 W, 6-10 E)")
    m.next("C469", "U465", "E", 0, 90, 0, "VDD bypass at pin 8 (ads1115.md pin table, p.3)", align="hi")
    m.next("C409", "U465", "W", 0, 90, 0, "filter capacitor at AIN0 (pin 4)", align="lo")
    m.next("C439", "C409", "W", 0, 90, 0, "filter capacitor at AIN1 (pin 5 is on the same side: short trace)")
    m.decouple("C469", "U465", "8 VDD", "E", 2.0)
    m.decouple("C409", "U465", "4 AIN0", "W", 2.0)
    bx = m.box(list(m.parts))
    m.port("I2C_A, PI_3V3, P1_NTC_ADC / P2_NTC_ADC / SL_IMON", (bx[0] + bx[2]) / 2, bx[1], "S")
    m.need("Quiet: away from the switch nodes; on the I2C_A lane.")
    return m


def modules():
    return [front("b04_in", "B04", "B4 dock front end (one per dock, V6): fuse over the dock header, crowbar TVS on the fused pack node, port test pad",
                  "F401", "D401", "TP401", "P1_PORT", "P1_PK", 6.5, 12.6,      # round 23 (V6f): P1_PK i = 12.6 A -> 6.5 mm (was 6.1 for 12 A)
                  [{"name": "dock R front end", "ref_offset": 0}, {"name": "dock L front end", "ref_offset": 30}]),
            ntc(), adc()]
