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
BARH = 6.5        # round 23 (V6f): BAT_BANK i = 12.6 A (_shared.yaml) -> 6.5 mm (trace_widths.md formula, 1 oz outer, 20 C). Was 8.3 for 15 A.
# bank lane depth, round 13: 15 A on ONE outer 1 oz layer (trace_widths.md line 7: 8.3 mm). Was 3.4 with an undrawn bottom copy (CRITIC 2026-11-30_layout_G1 C1)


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
    """Round 21 (V6, D-029 item 3): the LM74502 reverse-block stage is gone. One A pack front end = fuse F301 + crowbar TVS D306 (unidirectional SMDJ16A,
    cathode on the fused pack node PK_A1). Instance 2 = references + 20 (F321, D326). The fuse lies across the module; the pack node leaves S from the fuse's
    PK pad through a declared 4.7 mm lane (PK_A1 10 A, trace_widths.md / pack_checks7 I2); the crowbar stands W of that lane with its cathode against it."""
    m = Module("b03_in", "B03", "B3 battery-A front end (one per pack, V6): fuse over the battery header, crowbar TVS on the fused pack node")
    PKW = 6.5      # round 23 (V6f): PK_A1 i = 12.6 A (_shared.yaml) -> 6.5 mm (trace_widths.md formula, 1 oz outer, 20 C); was 4.7 for 10 A
    put(m, "F301", 0.0, 3.65, "BATA1_P", "W", "fuse holder across the module: battery pad W over the header's + pin, pack-node pad E; 15.0 mm bound with the fuse")
    f = m.rect("F301")
    m.parts["F301"]["x"] = round(m.parts["F301"]["x"] - f[0], 3)
    f = m.rect("F301")
    pk = pad_at(m, "F301", "PK_A1")
    lx0, lx1 = round(pk[0] - PKW / 2, 2), round(pk[0] + PKW / 2, 2)
    if lx1 > f[2]:
        lx0, lx1 = round(f[2] - PKW, 2), f[2]
    for rot in (0, 90, 180, 270):
        m.at("D306", 0, 0, rot, "crowbar TVS beside the pack-node lane, cathode (PK_A1) E against it, anode (GND) W (battery_side.md; reversed_pack_v6.md)")
        k = pad_at(m, "D306", "PK_A1")
        if k[0] > m.parts["D306"]["x"] + 0.3 and abs(k[1] - m.parts["D306"]["y"]) < 1.0:
            break
        del m.parts["D306"]
    d = m.rect("D306")
    m.parts["D306"]["x"] = round(m.parts["D306"]["x"] + (lx0 - 0.1 - d[2]), 3)
    m.parts["D306"]["y"] = round(m.parts["D306"]["y"] + (f[1] - 0.2 - d[3]), 3)
    d = m.rect("D306")
    depth = -d[1]
    m.lane("pkout", lx0, -depth, lx1, f[1])
    m.box_extra = [(lx0, -depth, lx1, f[1])]
    m.keepout("LANE name=pkout net=PK_A1 amps=12.6 layer=top dir=y node=F301 :: pack node from the fuse's PK pad to the module's S edge: %.1f mm of top copper (PK_A1 12.6 A V6f, pack_checks7 I2)" % PKW + "; the crowbar's cathode touches it", lx0, -depth, lx1, f[1])
    m.unblock()
    bx = m.box(list(m.parts))
    fa = pad_at(m, "F301", "BATA1_P")
    m.port("BATA_P / battery + from this pack's header, from below onto the fuse's battery pad", fa[0], bx[3], "N", 7.3, 3.1, "battery lead to the fuse 7.3 A (BATA1_P i): 2.9 mm checker width, 3.1 by the netlist current")
    m.port("PK_A1 (fused PACK NODE) to its isolation cell b03_iso", (lx0 + lx1) / 2, bx[1], "S", 12.6, PKW, "pack node 12.6 A (_shared.yaml PK_A1, V6f): 6.5 mm")
    m.keepout("fuse and holder up to 15.0 mm (seated height to be measured); finger / puller access from above", *m.rect("F301"))
    m.instances = [{"name": "battery A1 front end", "ref_offset": 0}, dict(STAGE2, name="battery A2 front end")]
    m.note("V6 (D-029 item 3): a reversed pack forward-biases the crowbar and opens the fuse or trips the pack protection (reversed_pack_v6.md). No layout figure applies; the crowbar sits on the fused node, short to the fuse pad and to ground.")
    m.need("N side: battery + from this pack's header straight below the fuse's W pad, 7.3 A. S side: the pack node to its isolation cell, 10 A.")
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
    DEPTH = 23.0 - (8.3 - BARH)      # round 23: the module keeps its depth below the lane
    VLW = 6.5      # round 23 (V6f): VLOAD i = 12.6 A -> 6.5 mm (was 6.1 for 12 A)
    m.next("U601", (jx - 0.1, q6[1], jx + 0.1, q6[1]), "S", 0.1, 0, 0, "load-disconnect controller directly under the common-source junction (Figure 11-1)")
    m.next("C602", "U601", "E", 0, 90, 0, "VS bypass at pin 5 (layout item 1)", align="lo")
    m.next("C601", "U601", "S", 0, 0, 0, "charge-pump capacitor at pins 4 / 5")
    # load exit lane: 6.1 mm (12 A row of trace_widths.md) from the load FET's drain tab straight to the S edge, E of the controller's bypass capacitor
    LX0 = round(max(vl[0] - 2.1, m.rect("C602")[2] + 0.1), 2)
    LY1 = round(vl[1] + 2.69, 2)      # N edge of the drain tab (pad 4.25 x 5.39)
    m.lane("vload", LX0, -DEPTH, LX0 + VLW, LY1)
    m.decouple("C602", "U601", "5 VS", "W", 2.0)
    m.decouple("C601", "U601", "4/5 VCAP-VS", "N", 2.0)
    ky = (pad_at(m, "R501", "BAT_BANK")[1] + pad_at(m, "R501", "VBAT_SYS")[1]) / 2
    m.next("U501", "R501", "S", 0.3, 90, 0, "battery monitor directly under the shunt, sense pins facing it: Kelvin pair from the shunt's inner pad edges straight down, not crossing the bank lane", align="lo")
    u5 = m.rect("U501")
    allz = B(0.0, BARH + 0.3, WB, DEPTH)
    m.fill(["C502"], allz, "VS bypass AT pin 6 (ina228 layout item 2)", None, pad_at(m, "U501", 6))
    m.decouple("C502", "U501", "6 VS", "W", 2.0)
    pour(m, ["C501", "R502", "R503"], [allz], "INA228 input filter at the IC end of the Kelvin pair", ((u5[0] + u5[2]) / 2, u5[3] + 0.8))
    pour(m, ["R603", "C603", "TP601"], [allz], "gate slew parts RG / Cdvdt, VLOAD test pad: W of the load lane by the controller (V6: the disconnect is always on, LOAD_EN pull-down, force-on jumper and its resistor are gone)", (LX0 - 1.0, q62[1] - 3.0))
    pour(m, ["TP302"], [allz], "BAT_BANK test pad at the lane (round 19: D302 is on PK_A1 since V4 and stands in b03_iso)", (d3[0] - 2.0, -BARH - 1.5))
    pour(m, ["C503", "C504", "C505", "C506"], [allz], "round 19 (V4): BAT_BANK bulk ceramics 4 x 10 uF under the lane (the polymers stay on the charger rail)", (d3[0] - 6.0, -BARH - 1.5))
    pour(m, ["TP501", "TP305"], [allz], "VBAT_SYS and ground test pads by the monitor (V6: ALERT pull-up R504 removed, ALERT open)", (u5[2] + 1.0, u5[1] - 1.0))
    m.unblock()
    m.box_extra = [(0.0, -BARH, WB, 0.0)]
    bx = m.box(list(m.parts))
    bx = (min(bx[0], 0.0), bx[1], max(bx[2], WB), 0.0)
    m.keepout("LANE name=bank net=BAT_BANK amps=12.6 layer=top dir=x node=R501 :: bank bar: %.1f mm of top copper for 12.6 A (V6f) on one layer (trace_widths.md formula);" % BARH + " the stages' bank nodes land on it from N, the port feeds leave from it", 0.0, -BARH, WB, 0.0)
    m.keepout("LANE name=vload net=VLOAD amps=12.6 layer=top dir=y node=Q602 :: load exit: %.1f mm of top copper (VLOAD 12.6 A V6f) from the load FET's drain tab to the S edge" % VLW, LX0, bx[1], LX0 + VLW, LY1)
    nb = pad_at(m, "R501", "BAT_BANK")
    m.port("BAT_BANK (bank lane; the input stages land on it from N, the port feeds leave from it)", nb[0], 0.0, "N", 12.6, BARH, "BAT_BANK 12.6 A (V6f): 6.5 mm on one layer: the declared lane 'bank'")
    ns = pad_at(m, "R501", "VBAT_SYS")
    m.port("VBAT_SYS from the fallback link JP104 (b01_rail; NOT FITTED: V4 fallback level B)", bx[0], ns[1], "W", 8, 3.5, "fallback path charger rail to hub 8 A: 3.5 mm; lands on the shunt's system pad at the W edge")
    m.port("VLOAD", LX0 + VLW / 2, bx[1], "S", 12.6, VLW, "VLOAD 12.6 A (_shared.yaml V6f): 6.5 mm: the declared lane 'vload'")
    gd = pad_at(m, "D301", "GND")
    m.port("GND (star point at the hub)", gd[0], gd[1], "S", 15, 8.3)
    m.port("I2C_A, PI_3V3 (V6)", m.parts["U501"]["x"], bx[1], "S")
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
                   dict(name="pack A2 NTC header J102 (B01_charger.yaml, revision a3)", ref_offset=1, net_map=[["^CHG_TS_LEAD$", "CHG_TS2_LEAD"]])]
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
    return [stage(), bar(), ntc()]      # round 21: the clamp D306 / D326 is in b03_in (b03_tvs no longer built)
