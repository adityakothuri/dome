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
BARH = 8.3        # bank lane depth, round 13: 15 A on ONE outer 1 oz layer (trace_widths.md line 7: 8.3 mm). Was 3.4 with an undrawn bottom copy (CRITIC 2026-11-30_layout_G1 C1)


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
    put(m, "F301", 10.15, 3.65, "BATA1_P", "W", "fuse holder across the battery header: battery pad W, directly above the header's + pin; 15.0 mm bound with the fuse")
    f = m.rect("F301")
    fx = pad_at(m, "F301", "BATA1_F")[0]
    put(m, "Q301", fx, -f[1] + 0.25 + 3.62, "BATA1_F", "N", "reverse-block FET, battery side, UPRIGHT: drain (BATA_F) N at the fuse's bus pad, source S")
    q1 = m.rect("Q301")
    put(m, "Q302", fx, -q1[1] + 0.3 + 3.455, "PK_A1", "S", "reverse-block FET, bus side, upright under Q301: source N against Q301's source, drain S = this stage's BANK NODE at the module's far edge")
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
    fa = pad_at(m, "F301", "BATA1_P")
    m.port("BATA_P / battery + from this pack's header, from below onto the fuse's battery pad", fa[0], bx[3], "N", 7, 2.9, "battery lead to stage 7 A: 2.9 mm on 1 oz outer")
    nb = pad_at(m, "Q302", "PK_A1")
    m.port("PK_A1 (this stage's PACK NODE, Q302 drain; V4: no longer the bank) to its isolation cell b03_iso", nb[0], bx[1], "S", 7, 2.9, "one pack 7 A (two_pack_a.md: 7 A per pack): 2.9 mm on 1 oz outer")
    m.keepout("fuse and holder up to 15.0 mm (seated height to be measured); finger / puller access from above", *m.rect("F301"))
    m.instances = [{"name": "battery A1 input stage", "ref_offset": 0}, dict(STAGE2)]
    m.note("lm74502.md section 9 (p.19) and Figure 11-1 (p.20): CIN at VS, GATE / SRC close to the FETs, thick source / drain copper, charge-pump capacitor away from the MOSFET, short gate trace.")
    m.note("Seventh round: one stage per pack (two_pack_a.md section 1 option (i)). Instance 2 is PROVISIONAL: references + 20 (the NTC header is J102), nets BATA2_ / HUB2_ and CHG_TS2_IN; none of it is in the intent yet.")
    m.need("N side: battery + from this pack's header straight below the fuse's W pad, 7 A.")
    m.need("S side: the stage's bank node onto the bank bar of b03_bar, 7 A, short.")
    m.need("The fuse (up to 15.0 mm) must be outside the lid pedestal and reachable with the lid off.")
    return m


def bar():
    """Round 13 (CRITIC 2026-11-30_layout_G1 C1): the bank bar is a DECLARED power lane, 8.3 mm of top copper for 15 A on one layer (trace_widths.md
    line 7), across the whole N side of the module. The shunt hangs under it with its bank pad IN the lane (the bank node), the TVS likewise at the far
    end; the load exit is a declared 6.1 mm lane (12 A row) from the load FET's drain to the S edge. Width 28.0: stage 1's bank node lands on the lane
    directly over the shunt's bank pad, stage 2's at the lane's far end (23 mm of 8.3 mm copper between the two packs' landings)."""
    m = Module("b03_bar", "B03", "B3 / B5 / B6 bank bar: 15 A bank lane, shunt + battery monitor, bus TVS, load disconnect. The battery-A input stages join on the lane")
    B = lambda x0, yr0, x1, yr1: (x0, -yr1, x1, -yr0)
    WB = 33.0
    m.lane("bar", 0.0, -BARH, WB, 0.0)
    put(m, "R501", 1.95, BARH - 0.2 - 0.9 + 2.6, "BAT_BANK", "N", "bank shunt UPRIGHT under the W end of the bank lane: N pad BAT_BANK inside the lane = the bank node, S pad VBAT_SYS where the charger output lands from the W edge")
    r5 = m.rect("R501")
    m.parts["R501"]["x"] = round(m.parts["R501"]["x"] - r5[0], 3)      # against the W edge
    r5 = m.rect("R501")
    sy = pad_at(m, "R501", "VBAT_SYS")[1]
    put(m, "Q601", r5[2] + 0.3 + 3.62, -sy, "VBAT_SYS", "W", "load-disconnect FET, bus side: drain (VBAT_SYS) W directly beside the shunt's system pad, source E")
    q6 = m.rect("Q601")
    if q6[3] > -BARH - 0.3:      # under the lane
        m.parts["Q601"]["y"] = round(m.parts["Q601"]["y"] - (q6[3] + BARH + 0.3), 3)
        q6 = m.rect("Q601")
    put(m, "Q602", q6[2] + 0.3 + 3.62, -m.parts["Q601"]["y"], "VLOAD", "E", "load-disconnect FET, load side: source W against Q601's source, drain (VLOAD) E = the load exit")
    q62 = m.rect("Q602")
    vl = pad_at(m, "Q602", "VLOAD")
    put(m, "D301", WB - 3.35, BARH - 0.2 - 1.25 + 3.4, "BAT_BANK", "N", "battery bus TVS upright under the E end of the bank lane: bank pad N inside the lane, ground pad S")
    d3 = m.rect("D301")
    jx = (q6[2] + q62[0]) / 2
    DEPTH = 23.0
    m.next("U601", (jx - 0.1, q6[1], jx + 0.1, q6[1]), "S", 0.1, 0, 0, "load-disconnect controller directly under the common-source junction (Figure 11-1)")
    m.next("C602", "U601", "E", 0, 90, 0, "VS bypass at pin 5 (layout item 1)", align="lo")
    m.next("C601", "U601", "S", 0, 0, 0, "charge-pump capacitor at pins 4 / 5")
    # load exit lane: 6.1 mm (12 A row of trace_widths.md) from the load FET's drain tab straight to the S edge, E of the controller's bypass capacitor
    LX0 = round(max(vl[0] - 2.1, m.rect("C602")[2] + 0.1), 2)
    LY1 = round(vl[1] + 2.69, 2)      # N edge of the drain tab (pad 4.25 x 5.39)
    m.lane("vload", LX0, -DEPTH, LX0 + 6.1, LY1)
    m.decouple("C602", "U601", "5 VS", "W", 2.0)
    m.decouple("C601", "U601", "4/5 VCAP-VS", "N", 2.0)
    ky = (pad_at(m, "R501", "BAT_BANK")[1] + pad_at(m, "R501", "VBAT_SYS")[1]) / 2
    m.next("U501", "R501", "S", 0.3, 90, 0, "battery monitor directly under the shunt, sense pins facing it: Kelvin pair from the shunt's inner pad edges straight down, not crossing the bank lane", align="lo")
    u5 = m.rect("U501")
    allz = B(0.0, BARH + 0.3, WB, DEPTH)
    pour(m, ["JP601"], [allz], "force-on jumper (MCU-008)", (WB - 3.0, -DEPTH + 2.0))
    m.fill(["C502"], allz, "VS bypass AT pin 6 (ina228 layout item 2)", None, pad_at(m, "U501", 6))
    m.decouple("C502", "U501", "6 VS", "W", 2.0)
    pour(m, ["C501", "R502", "R503"], [allz], "INA228 input filter at the IC end of the Kelvin pair", ((u5[0] + u5[2]) / 2, u5[3] + 0.8))
    pour(m, ["R603", "C603", "R601", "R602", "TP601"], [allz], "gate slew parts RG / Cdvdt, LOAD_EN pull-down, force-on series resistor, VLOAD test pad: W of the load lane by the controller (the charge-pump node 3 mm or more from the jumper header's pads)", (LX0 - 1.0, q62[1] - 3.0))
    pour(m, ["TP302"], [allz], "BAT_BANK test pad at the lane (round 19: D302 is on PK_A1 since V4 and stands in b03_iso)", (d3[0] - 2.0, -BARH - 1.5))
    pour(m, ["C503", "C504", "C505", "C506"], [allz], "round 19 (V4): BAT_BANK bulk ceramics 4 x 10 uF under the lane (the polymers stay on the charger rail)", (d3[0] - 6.0, -BARH - 1.5))
    pour(m, ["R504", "TP501", "TP305"], [allz], "ALERT pull-up, VBAT_SYS and ground test pads by the monitor", (u5[2] + 1.0, u5[1] - 1.0))
    m.unblock()
    m.box_extra = [(0.0, -BARH, WB, 0.0)]
    bx = m.box(list(m.parts))
    bx = (min(bx[0], 0.0), bx[1], max(bx[2], WB), 0.0)
    m.keepout("LANE name=bank net=BAT_BANK amps=15 layer=top dir=x node=R501 :: bank bar: 8.3 mm of top copper for 15 A on one layer (trace_widths.md line 7); the stages' bank nodes land on it from N, the port feeds leave from it", 0.0, -BARH, WB, 0.0)
    m.keepout("LANE name=vload net=VLOAD amps=12 layer=top dir=y node=Q602 :: load exit: 6.1 mm of top copper (12 A row of trace_widths.md) from the load FET's drain tab to the S edge", LX0, bx[1], LX0 + 6.1, LY1)
    nb = pad_at(m, "R501", "BAT_BANK")
    m.port("BAT_BANK (bank lane; the input stages land on it from N, the port feeds leave from it)", nb[0], 0.0, "N", 15, 8.3, "VBAT bus 15 A: 8.3 mm on one layer (trace_widths.md line 7): the declared lane 'bank'")
    ns = pad_at(m, "R501", "VBAT_SYS")
    m.port("VBAT_SYS from the fallback link JP104 (b01_rail; NOT FITTED: V4 fallback level B)", bx[0], ns[1], "W", 8, 3.5, "fallback path charger rail to hub 8 A: 3.5 mm; lands on the shunt's system pad at the W edge")
    m.port("VLOAD", LX0 + 3.05, bx[1], "S", 12, 6.1, "VLOAD 12 A (_shared.yaml); 12 A row of trace_widths.md: 6.1 mm: the declared lane 'vload'")
    gd = pad_at(m, "D301", "GND")
    m.port("GND (star point at the hub)", gd[0], gd[1], "S", 15, 8.3)
    m.port("I2C_A / INA_ALERT_N / LOAD_EN, +3V3_AON", m.parts["U501"]["x"], bx[1], "S")
    m.note("lm74502.md section 9 (p.19) and Figure 11-1 (p.20); ina228.md section 9 (p.39), Figure 10-1: Kelvin connection, bypass at VS / GND, sense traces straight from the shunt pads to pins 10 / 9.")
    m.note("Seventh round: bank bar module. BAT_BANK gains the second stage's Q322 drain, Q323 source and R326 pad 1 (two_pack_a.md section 6); up to 14 A at the bank node from the two packs.")
    m.note("Round 13: lane 8.3 mm (was 3.4 mm with a bottom copy that was never drawn); the lanes are declared as keep-outs 'LANE ...' and tested by scripts/pack_checks6.py.")
    m.need("N side: the bank nodes of both battery-A input stages onto the bank lane, 7 A each: stage 1 over the shunt's bank pad (W end), stage 2 at the E end.")
    m.need("W edge: VBAT_SYS from the charger (8 A, 3.5 mm) onto the shunt's S pad; the port feeds (12 A each) leave from the lane's two ends.")
    m.need("S: VLOAD (lane 'vload') to the Starlink switch and the Pi buck.")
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
                   dict(name="pack A2 NTC header J102 (PROVISIONAL)", ref_offset=1, provisional="state/calcs/two_pack_a.md section 6: row 'add NTC header' J102 (NOT in the netlist: B03_hub.yaml status 'SECOND A PACK NTC INPUT NOT DESIGNED')", net_map=[["^CHG_TS_LEAD$", "CHG_TS2_IN"]])]
    m.need("Within 40 mm of its pack's plug (lead rule of scripts/pack_checks5.py); a quiet lane to the charger's TS pin (J101) or to the A2 comparator (J102).")
    return m


def tvs():
    """Round 19 (V4): the pack-side clamp of each A stage as its own one-part module: it does not fit in the stage (22.7 x 25.5, 71 % full) and belongs AT the
    battery header (B03_hub.yaml D306: 'at J301'). Instance 2 = D326."""
    m = Module("b03_tvs", "B03", "Pack-side clamp of one A stage (SMDJ15CA, SMC), BATAn_F to GND at the battery header")
    m.at("D306", 0, 0, 0, "pack-side bidirectional clamp between the fuse's stage pad and the header's minus pin (battery_input_stage.md 4.9 option 1)")
    r = m.rect("D306")
    a = pad_at(m, "D306", "BATA1_F")
    m.port("BATA1_F from the fuse's stage-side pad", a[0], r[3], "N", None, None, "surge path only: short and wide, to the fuse pad and to the header's minus pin")
    m.instances = [{"name": "A1 pack-side clamp D306", "ref_offset": 0}, {"name": "A2 pack-side clamp D326", "ref_offset": 20}]
    m.need("Within a few mm of F301's stage-side pad and of the header's ground pin.")
    return m


def modules():
    return [stage(), bar(), ntc(), tvs()]
