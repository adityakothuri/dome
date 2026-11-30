"""B03 battery hub, seventh round (30 Nov 2026): SPLIT into two modules for the two-pack battery A (state/calcs/two_pack_a.md sections 1 and 6).

  b03_in   battery-A INPUT STAGE, header side: fuse, LM74502 reverse-block stage (two FETs back to back), bypass switch, plug-present enable loop,
           gate network and clamp, the pack's NTC header. Used TWICE: instance 1 = today's references (F301, U301, Q301 ..., J101); instance 2 =
           every reference + 20 (F321, U321, Q321 ...; the NTC header is J102), PROVISIONAL: not in the intent, from the calc's proposal.
  b03_bar  bank bar, shunt + battery monitor, bus TVS, load disconnect. Once. The two stages join on its bank bar.
The folded one-piece hub of round 5 is kept as out/tmp/r7/b03_hub_R5.py (its module file in out/tmp/r7/modules_R6).

Frame of this file: x = distance E from the module's W edge, yr = distance from the module's N edge; a part is entered at (x, -yr).
Both modules are used turned 180 on the board: Xb = xb + x, Yb = yb + yr, so N here is DOWN the board (toward the battery header).

b03_in    yr 0.. 7  fuse F301 across, battery pad W: directly above the header's + pin
          yr 7..22  the two reverse-block FETs upright in one column under the fuse's E pad: Q301 (drain at the fuse), Q302 (drain = this stage's
                    BANK NODE at the column's far end). Controller at the common-source junction W of the column; small parts W of it, under the fuse
b03_bar   yr 0..3.4 BANK BAR: a free lane across the module (top copper + its copy on the bottom). The stages' bank nodes land on it from N.
                    W end: the shunt, upright: bank pad N on the bar, system pad S; the monitor beside it (Kelvin pair straight, 0.3 mm)
          below     bus TVS with its bank pad on the bar; load-disconnect FET row, VBAT_SYS in at the W end from the shunt, VLOAD out at the E end
lm74502.md section 9 (p.19, Figure 11-1 p.20); ina228.md section 9 (p.39, Figure 10-1)."""
from modlib import Module, pad_at, STAGE2

DEPTH, ESTRIP = 26.0, 3.5   # input stage: depth of the module and width of the part strip E of the FET column
BARH = 3.4        # bank bar lane depth (layer_count.md: top + bottom copy, 3.4 mm each per 12 A port feed)


def put(m, ref, x, yr, net, toward, why):
    """Place ref centred at (x, -yr), turned so that its pads of `net` lie toward N / E / S / W of its centre (no mirroring: 90 degree steps only)."""
    for rot in (0, 90, 180, 270):
        m.at(ref, x, -yr, rot, why)
        px, py = pad_at(m, ref, net)
        dx, dy = px - x, py + yr
        ok = {"N": dy > 0.3 and abs(dx) < abs(dy), "S": dy < -0.3 and abs(dx) < abs(dy), "E": dx > 0.3 and abs(dy) < abs(dx), "W": dx < -0.3 and abs(dy) < abs(dx)}[toward]
        if ok:
            return rot
        del m.parts[ref]
    raise ValueError("%s: no rotation puts %s toward %s" % (ref, net, toward))


def pour(m, refs, boxes, why, near=None):
    for ref in refs:
        for bx_ in boxes:
            try:
                m.fill([ref], bx_, why, None, near or ((bx_[0] + bx_[2]) / 2, (bx_[1] + bx_[3]) / 2))
                break
            except ValueError:
                continue
        else:
            raise ValueError("%s: no place for %s" % (m.name, ref))


def stage():
    m = Module("b03_in", "B03", "B3 battery-A input stage (one per pack): fuse over the battery header, LM74502 reverse-block FET pair up to the stage's bank node, bypass, enable loop")
    B = lambda x0, yr0, x1, yr1: (x0, -yr1, x1, -yr0)
    put(m, "F301", 10.15, 3.65, "BATA_P", "W", "fuse holder across the battery header: battery pad W, directly above the header's + pin; 15.0 mm bound with the fuse")
    f = m.rect("F301")
    fx = pad_at(m, "F301", "BATA_F")[0]
    put(m, "Q301", fx, -f[1] + 0.25 + 3.62, "BATA_F", "N", "reverse-block FET, battery side, UPRIGHT: drain (BATA_F) N at the fuse's bus pad, source S")
    q1 = m.rect("Q301")
    put(m, "Q302", fx, -q1[1] + 0.3 + 3.455, "BAT_BANK", "S", "reverse-block FET, bus side, upright under Q301: source N against Q301's source, drain S = this stage's BANK NODE at the module's far edge")
    q2 = m.rect("Q302")
    depth = max(-q2[1], DEPTH)
    WX = max(f[2], q1[2], q2[2]) + ESTRIP       # module E edge: a strip E of the FET column for small parts
    if depth > -q2[1] + 0.1:                    # the bank node's way out to the far edge stays free
        m.lane("bankout", q2[0], -depth, q2[2], q2[1])
    jy = (q1[1] + q2[3]) / 2
    m.next("U301", (q1[0], jy - 0.1, q1[0], jy + 0.1), "W", 0.3, 270, 0, "reverse-block controller beside the common-source junction of the FET column (layout items 2, 5: GATE and SRC short to both FETs)")
    m.decouple("C302", "U301", "5 VS", "W", 2.0)
    m.next("C301", "U301", "W", 0, 270, 0, "charge-pump capacitor VCAP to VS at pins 4 / 5, across the IC's W end, off the FET copper (layout item 4)")
    m.next("C302", "U301", "S", 0, 270, 0, "VS bypass at pin 5 (layout item 1)", align="lo")
    m.decouple("C301", "U301", "4/5 VCAP-VS", "N", 2.0)
    for tp_, pin_ in (("TP304", 4), ("TP306", 1)):
        m.hug(tp_, "Q301", pin_, "test pad at the Q301 %s pad" % ("gate" if pin_ == 4 else "source"))
    u3 = m.rect("U301")
    wz = B(0.0, -f[1] + 0.05, q1[0] - 0.05, depth)            # W zone under the fuse, W of the FET column
    ez = B(max(q1[2], q2[2]) + 0.05, 0.0, WX, depth)           # strip E of the column
    pour(m, ["R304", "C303", "Q304", "R310", "R311", "R312", "C305", "D303", "D304"], [wz, ez], "gate network of the reverse block beside the IC: RG / Cdvdt, gate clamp transistor with its base feeds, source-node Schottky", (u3[0] - 2.0, (u3[1] + u3[3]) / 2))
    pour(m, ["Q303", "R306", "R307", "R303"], [wz, ez], "bypass switch Q303 / R303 with its gate divider, toward the bank node", (q2[0] - 3.0, q2[1] + 2.0))
    pour(m, ["TP301", "D305", "R313", "C304", "R305", "R308", "R309", "JP301", "TP303"], [wz, ez], "enable loop (plug-present), enable delay and clamp, loop bridge, test pads", (2.0, f[1] - 3.0))
    m.unblock()
    bx = m.box(list(m.parts))
    fa = pad_at(m, "F301", "BATA_P")
    m.port("BATA_P / battery + from this pack's header, from below onto the fuse's battery pad", fa[0], bx[3], "N", 7, 2.9, "battery lead to stage 7 A: 2.9 mm on 1 oz outer")
    nb = pad_at(m, "Q302", "BAT_BANK")
    m.port("BAT_BANK (this stage's bank node, Q302 drain) to the bank bar", nb[0], bx[1], "S", 7, 2.9, "one pack 7 A (two_pack_a.md: 7 A per pack): 2.9 mm on 1 oz outer")
    m.keepout("fuse and holder up to 15.0 mm (seated height to be measured); finger / puller access from above", *m.rect("F301"))
    m.instances = [{"name": "battery A1 input stage", "ref_offset": 0}, dict(STAGE2)]
    m.note("lm74502.md section 9 (p.19) and Figure 11-1 (p.20): CIN at VS, GATE / SRC close to the FETs, thick source / drain copper, charge-pump capacitor away from the MOSFET, short gate trace.")
    m.note("Seventh round: one stage per pack (two_pack_a.md section 1 option (i)). Instance 2 is PROVISIONAL: references + 20 (the NTC header is J102), nets BATA2_ / HUB2_ and CHG_TS2_IN; none of it is in the intent yet.")
    m.need("N side: battery + from this pack's header straight below the fuse's W pad, 7 A.")
    m.need("S side: the stage's bank node onto the bank bar of b03_bar, 7 A, short.")
    m.need("The fuse (up to 15.0 mm) must be outside the lid pedestal and reachable with the lid off.")
    return m


def bar():
    m = Module("b03_bar", "B03", "B3 / B5 / B6 bank bar: shunt + battery monitor, bus TVS, load disconnect. The battery-A input stages join on the bar")
    B = lambda x0, yr0, x1, yr1: (x0, -yr1, x1, -yr0)
    put(m, "R501", 2.0, 4.0, "BAT_BANK", "N", "bank shunt UPRIGHT at the W end of the bank bar: N pad BAT_BANK = the bar's W end, S pad VBAT_SYS where the charger output lands from the W edge")
    r5 = m.rect("R501")
    m.parts["R501"]["x"] = round(m.parts["R501"]["x"] - r5[0], 3)      # against the W edge
    r5 = m.rect("R501")
    WB = 31.0
    m.lane("bar", r5[2], -BARH, WB, 0.0)
    m.extra["bank_bar"] = dict(note="free lane for the bank bus, top copper with a copy on the bottom (layer_count.md): module frame of this file (x, yr)", x0=round(r5[2], 2), x1=WB, yr0=0.0, yr1=BARH)
    ky = (pad_at(m, "R501", "BAT_BANK")[1] + pad_at(m, "R501", "VBAT_SYS")[1]) / 2
    m.next("U501", (r5[2], ky - 0.1, r5[2], ky + 0.1), "E", 0.3, 0, 0, "battery monitor directly beside the shunt, sense pins facing the shunt: Kelvin pair straight, 0.3 mm, not crossing the bank bar")
    u5 = m.rect("U501")
    if u5[3] > -BARH - 0.05:      # keep the monitor under the bar lane
        m.parts["U501"]["y"] = round(m.parts["U501"]["y"] - (u5[3] + BARH + 0.05), 3)
        u5 = m.rect("U501")
    rowy = max(-u5[1], -r5[1]) + 0.3 + 2.9
    put(m, "Q601", 3.62, rowy, "VBAT_SYS", "W", "load-disconnect FET, bus side: drain (VBAT_SYS) W at the system node under the shunt's S pad, source E")
    q6 = m.rect("Q601")
    if q6[0] < 0:
        m.parts["Q601"]["x"] = round(m.parts["Q601"]["x"] - q6[0], 3)
        q6 = m.rect("Q601")
    put(m, "Q602", q6[2] + 0.3 + 3.62, rowy, "VLOAD", "E", "load-disconnect FET, load side: source W against Q601's source, drain (VLOAD) E = the load exit")
    q62 = m.rect("Q602")
    put(m, "D301", max(u5[2], q62[2]) + 0.4 + 3.35, BARH + 0.05 + 4.9, "BAT_BANK", "N", "battery bus TVS upright E of the load FET row: bank pad N on the bank bar, ground pad S")
    d3 = m.rect("D301")
    jx = (q6[2] + q62[0]) / 2
    m.next("U601", (jx - 0.1, q6[1], jx + 0.1, q6[1]), "S", 0.1, 0, 0, "load-disconnect controller directly under the common-source junction (Figure 11-1)")
    m.next("C602", "U601", "E", 0, 90, 0, "VS bypass at pin 5 (layout item 1)", align="lo")
    m.next("C601", "U601", "S", 0, 0, 0, "charge-pump capacitor at pins 4 / 5")
    m.decouple("C602", "U601", "5 VS", "W", 2.0)
    m.decouple("C601", "U601", "4/5 VCAP-VS", "N", 2.0)
    u6 = m.rect("U601")
    depth = max(-m.rect(r)[1] for r in m.parts if not r.startswith("_")) + 0.0
    allz = B(0.0, BARH + 0.05, WB, depth)
    m.fill(["C502"], allz, "VS bypass AT pin 6 (ina228 layout item 2)", None, pad_at(m, "U501", 6))
    m.decouple("C502", "U501", "6 VS", "W", 2.0)
    pour(m, ["C501", "R502", "R503"], [allz], "INA228 input filter at the IC end of the Kelvin pair", ((u5[0] + u5[2]) / 2, u5[1] - 0.8))
    pour(m, ["R603", "C603", "R601", "R602", "TP601"], [allz], "gate slew parts RG / Cdvdt, LOAD_EN pull-down, force-on series resistor, VLOAD test pad", (q62[2] + 2.5, q62[1]))
    pour(m, ["TP302", "D302"], [allz], "BAT_BANK test pad, leakage-return Schottky: at the bar", (d3[2] + 2.0, -BARH - 1.5))
    pour(m, ["R504", "TP501", "TP305"], [allz], "ALERT pull-up, VBAT_SYS and ground test pads by the monitor", (u5[2] + 1.0, u5[1] - 2.0))
    pour(m, ["JP601"], [allz], "force-on jumper (MCU-008)", (WB - 3.0, -depth + 2.0))
    m.unblock()
    bx = m.box(list(m.parts))
    nb = pad_at(m, "R501", "BAT_BANK")
    m.port("BAT_BANK (bank bar; the input stages land on it from N, the port feeds leave from it)", nb[0], nb[1], "N", 15, 8.3, "VBAT bus 15 A: 8.3 mm on one layer, 4.1 mm on each of two (trace_widths.md); the bar is 3.4 mm on top + bottom per 12 A port feed")
    ns = pad_at(m, "R501", "VBAT_SYS")
    m.port("VBAT_SYS from the charger", bx[0], ns[1], "W", 8, 3.5, "charger output to hub 8 A: 3.5 mm; lands on the shunt's system pad at the W edge")
    vl = pad_at(m, "Q602", "VLOAD")
    m.port("VLOAD", vl[0], bx[1], "S", 12, 6.1, "VLOAD 12 A (_shared.yaml); 12 A row of trace_widths.md: 6.1 mm; leaves at the E end of the load FET row")
    gd = pad_at(m, "D301", "GND")
    m.port("GND (star point at the hub)", gd[0], gd[1], "S", 15, 8.3)
    m.port("I2C_A / INA_ALERT_N / LOAD_EN, +3V3_AON", m.parts["U501"]["x"], bx[1], "S")
    m.note("lm74502.md section 9 (p.19) and Figure 11-1 (p.20); ina228.md section 9 (p.39), Figure 10-1: Kelvin connection, bypass at VS / GND, sense traces straight from the shunt pads to pins 10 / 9.")
    m.note("Seventh round: bank bar module. BAT_BANK gains the second stage's Q322 drain, Q323 source and R326 pad 1 (two_pack_a.md section 6); up to 14 A at the bank node from the two packs.")
    m.need("N side: the bank nodes of both battery-A input stages onto the bank bar, 7 A each.")
    m.need("W edge: VBAT_SYS from the charger (8 A, 3.5 mm) onto the shunt's S pad; the port feeds (12 A each) leave from the bar.")
    m.need("E / S: VLOAD to the Starlink switch and the Pi buck.")
    return m


def ntc():
    """The pack's NTC header as its own one-part module (round 7): inside the stage it stood 43 mm from the plug face, the lead rule allows 40.
    Instance 2 = J102 (PROVISIONAL, two_pack_a.md section 6 row 'add NTC header': 1 = CHG_TS2_IN, 2 = GND)."""
    m = Module("b03_ntc", "B01", "Pack-A NTC header (JST GH 2, top entry), one per pack, beside the battery headers")
    m.at("J101", 0, 0, 0, "pack NTC header, top entry: the NTC pair arrives with this pack's leads")
    r = m.rect("J101")
    m.port("CHG_TS (pack NTC line) to the charger / the A2 comparator", 0, r[3], "N", None, None, "top-entry header: lead rises from the board")
    m.keepout("J101: plug from above, 7.3 mm mated (connectors.md slot 7); coating keep-out", *r)
    m.instances = [{"name": "pack A1 NTC header J101", "ref_offset": 0},
                   dict(name="pack A2 NTC header J102 (PROVISIONAL)", ref_offset=1, provisional=STAGE2["provisional"].split(":")[0] + ": row 'add NTC header' J102", net_map=[["^CHG_TS$", "CHG_TS2_IN"]])]
    m.need("Within 40 mm of its pack's plug (lead rule of scripts/pack_checks5.py); a quiet lane to the charger's TS pin (J101) or to the A2 comparator (J102).")
    return m


def modules():
    return [stage(), bar(), ntc()]
