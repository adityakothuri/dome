"""B03 battery hub, fifth round (30 Nov 2026): FOLDED so that the bank node stands above the battery pin (CRITIC 2026-11-30_layout_R4 section 4, task E).
Round 4 was one straight line W to E (kept as out/tmp/b03_hub_R4.py); the bank node was then 30 mm from the battery pin.

Frame of this file: x = distance E from the module's W edge, yr = distance from the module's N edge (the edge at the battery header); a part is entered
at (x, -yr). The module is used turned 180 on the board over the battery header: Xb = xb + x, Yb = yb + yr. "Up the board" is therefore S here.

  yr  2.. 9  fuse F301 across the battery header (battery + pin directly under its W pad)
  yr 10..24  the two reverse-block FETs UPRIGHT in one column, Q301 (drain at the fuse) then Q302 (drain = BANK NODE at yr 24);
             beside them: a 7 x 7 mm place for the enclosure's ninth post, the TVS D301 with its bank pad on the bank bar, controller U301 at the junction
  yr 24..28  BANK BAR, a free lane 3.4 mm deep across the module (top copper + its copy on the bottom): W end = the shunt's bank pad,
             E end = a lane down the E edge to port 2. The port 1 feed leaves W under the bar on the bottom layer.
  yr 24..28  shunt R501 across the W end of the bar band: E pad = W end of the bar, W pad VBAT_SYS where the charger output lands from the W edge;
             INA228 directly N of it (Kelvin pair straight, 0.3 mm)
  yr 28..38  load-disconnect controller and the two load FETs in a row; VLOAD leaves at the row's E end
lm74502.md section 9 (p.19, Figure 11-1 p.20); ina228.md section 9 (p.39, Figure 10-1)."""
from modlib import Module, pad_at

W_BOX = 39.8      # module width (Xb 86.7 to 125.0 on the board)
BAR = (22.7, 26.1)  # bank bar lane, yr
DROP = 36.3       # x where the lane to port 2 starts (to the E edge)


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


def modules():
    m = Module("b03_hub", "B03", "B3 / B5 / B6 battery hub, folded: fuse over the battery header, reverse-block FETs up to the bank node above the battery pin, bank bar, shunt + monitor, load disconnect")
    B = lambda x0, yr0, x1, yr1: (x0, -yr1, x1, -yr0)      # box in this file's frame -> module frame
    put(m, "F301", 10.15, 4.3, "BATA_P", "W", "fuse holder across the battery header: battery pad W, directly above the header's + pin; 15.0 mm bound with the fuse: outside the lid pedestal")
    f = m.rect("F301")
    fx = pad_at(m, "F301", "BATA_F")[0]
    put(m, "Q301", fx, -f[1] + 0.25 + 3.62, "BATA_F", "N", "reverse-block FET, battery side, UPRIGHT: drain (BATA_F) N at the fuse's bus pad, source S")
    q1 = m.rect("Q301")
    put(m, "Q302", fx, -q1[1] + 0.3 + 3.455, "BAT_BANK", "S", "reverse-block FET, bus side, upright under Q301: source N against Q301's source, drain S = the BANK NODE on the bank bar")
    q2 = m.rect("Q302")
    bar0 = max(BAR[0], -q2[1] + 0.05)
    bar1 = bar0 + (BAR[1] - BAR[0])
    m.lane("bar", 8.4 - 3.55, -bar1, DROP, -bar0)
    m.lane("drop", DROP, -bar1, W_BOX, 0.0)
    m.extra["bank_bar"] = dict(note="free lane for the bank bus, top copper with a copy on the bottom (layer_count.md): module frame of this file (x, yr)", x0=4.85, x1=W_BOX, yr0=round(bar0, 2), yr1=round(bar1, 2), drop_x0=DROP)
    # ninth enclosure post: 7 x 7 mm kept free W of the FET column (6.5 mm circle on top, 7 mm round underneath)
    px1 = q1[0] - 0.2
    m.lane("post9", px1 - 7.0, -18.6, px1, -11.6)
    m.extra["post9"] = dict(x=round(px1 - 3.5, 2), yr=15.1, note="centre of the place kept free for the ninth enclosure post (x, yr of this file: Xb = xb + x, Yb = yb + yr)")
    # shunt ACROSS the W end of the bar band: system pad W (the charger output lands on it from the W edge), bank pad E on the bank bar
    put(m, "R501", 4.55, (bar0 + bar1) / 2, "BAT_BANK", "E", "bank shunt in the bar band at the W edge: E pad BAT_BANK = the W end of the bank bar, W pad VBAT_SYS where the charger output lands from the W edge")
    r5 = m.rect("R501")
    m.lane("vsys", 0.0, -(bar1 + 10.0), 4.3, r5[1])        # system node: from the shunt's W pad down the W edge to the load FET's drain
    # battery monitor directly N of the shunt (Kelvin pair straight up, 0.3 mm), its filter N of it
    put(m, "U501", 4.55, -(-r5[3]) - 0.3 - 3.13 if False else bar0 - 0.45 - 3.13, "HUB_INP", "S", "battery monitor directly above the shunt, sense pins facing the shunt: Kelvin pair straight, not crossing the bank bar")
    u5 = m.rect("U501")
    # TVS with its bank pad on the bank bar, E of the FET column
    u3x = q1[2] + 0.3 + 3.5 + 1.6
    put(m, "D301", u3x + 3.6 + 3.35, bar0 - 0.25 - 4.9, "BAT_BANK", "S", "battery bus TVS upright: bank pad S on the bank bar 8 mm E of the bank node (CRITIC M12: 20 mm before), ground pad N")
    d3 = m.rect("D301")
    # controller of the reverse block at the common-source junction, E of the FET column
    jy = (q1[1] + q2[3]) / 2
    m.next("U301", (q1[2], jy - 0.1, q1[2], jy + 0.1), "E", 0.3, 90, 0, "reverse-block controller beside the common-source junction of the FET column (layout items 2, 5: GATE and SRC short to both FETs)")
    m.next("C302", "U301", "N", 0, 90, 0, "VS bypass at pin 5 (layout item 1)", align="hi")
    m.decouple("C302", "U301", "5 VS", "E", 2.0)
    m.next("C301", "U301", "E", 0, 90, 0, "charge-pump capacitor VCAP to VS at pins 4 / 5, on the IC, off the FET copper (layout item 4)")
    m.decouple("C301", "U301", "4/5 VCAP-VS", "S", 2.0)
    # load disconnect row under the bar: controller between the bar and the FET row
    rowy = bar1 + 0.3 + 5.05 + 2.95
    put(m, "Q601", 4.5 + 4.0 + 3.62, rowy, "VBAT_SYS", "W", "load-disconnect FET, bus side: drain (VBAT_SYS) W at the system node, source E")
    q6 = m.rect("Q601")
    put(m, "Q602", q6[2] + 0.3 + 3.62, rowy, "VLOAD", "E", "load-disconnect FET, load side: source W against Q601's source, drain (VLOAD) E = the load exit")
    q62 = m.rect("Q602")
    jx = (q6[2] + q62[0]) / 2
    m.next("U601", (jx - 0.1, q6[3], jx + 0.1, q6[3]), "N", 0.1, 180, 0, "load-disconnect controller directly above the common-source junction (Figure 11-1), between the bank bar and the FET row")
    m.next("C602", "U601", "W", 0, 90, 0, "VS bypass at pin 5 (layout item 1)", align="hi")
    m.next("C601", "U601", "N", 0, 0, 0, "charge-pump capacitor at pins 4 / 5")
    m.decouple("C602", "U601", "5 VS", "E", 2.0)
    
    m.decouple("C601", "U601", "4/5 VCAP-VS", "S", 2.0)
    for tp_, pin_ in (("TP304", 4), ("TP306", 1)):   # gate and common-source test pads AT Q301 (CRITIC M14 of the P review)
        m.hug(tp_, "Q301", pin_, "test pad at the Q301 %s pad" % ("gate" if pin_ == 4 else "source"))
    depth = -min(m.rect(r)[1] for r in m.parts if not r.startswith("_"))
    # (no notch kept free: VLOAD leaves S at the Q602 drain into the strip between the hub and the boost)
    u3 = m.rect("U301")
    wz = B(0.0, 9.55, px1 - 7.05, -u5[3] - 0.05)          # W zone between the fuse and the monitor
    pk = B(u5[2] + 0.1, 18.65, q2[0] - 0.05, bar0 - 0.05)   # pocket between the post place and the bank bar
    col = (d3[2] + 0.1, -bar0 + 0.1, DROP, 0.0)             # column E of the TVS, N of the bar
    mid = (u3[2] + 0.1, -bar0 + 0.1, d3[0] - 0.05, f[1] - 0.1) if False else (q1[2] + 0.1, -bar0 + 0.1, DROP, 0.0)

    def pour(refs, boxes, why, near=None):
        for ref in refs:
            for bx_ in boxes:
                try:
                    m.fill([ref], bx_, why, None, near or ((bx_[0] + bx_[2]) / 2, (bx_[1] + bx_[3]) / 2))
                    break
                except ValueError:
                    continue
            else:
                raise ValueError("b03_hub: no place for %s" % ref)
    m.fill(["C502"], B(0.0, 14.0, px1 - 7.05, bar0 - 0.05), "VS bypass AT pin 6 (ina228 layout item 2)", None, pad_at(m, "U501", 6))
    m.decouple("C502", "U501", "6 VS", "W", 2.0)
    pour(["C501", "R502", "R503"], [B(0.0, 12.0, px1 - 7.05, bar0 - 0.05), pk], "INA228 input filter at the IC end of the Kelvin pair", ((u5[0] + u5[2]) / 2, u5[3] + 0.8))
    pour(["R603", "C603", "R601", "R602", "TP601"], [B(q62[2] + 0.2, bar1 + 0.05, DROP, depth), B(0.0, bar1 + 0.05, DROP, bar1 + 3.5)], "gate slew parts RG / Cdvdt, LOAD_EN pull-down, force-on series resistor, VLOAD test pad", (q62[2] + 2.5, -(bar1 + 2.0)))
    pour(["R304", "C303", "Q304", "R310", "R311", "R312", "C305", "D303", "D304"], [mid], "gate network of the reverse block beside the IC: RG / Cdvdt, gate clamp transistor with its base feeds, source-node Schottky", (u3[2] + 2.0, (u3[1] + u3[3]) / 2))
    pour(["J101"], [mid], "pack-A NTC header (top entry) at the battery end of the hub: the NTC pair arrives with the battery leads", (f[2] + 4.0, -3.4))
    pour(["JP601"], [mid], "force-on jumper (MCU-008) at the battery end, beside the NTC header", (f[2] + 12.0, -2.0))
    pour(["Q303", "R306", "R307", "R303", "TP302", "D302"], [pk, wz, mid], "bypass switch Q303 / R303 with its gate divider, BAT_BANK test pad, leakage-return Schottky: at the bank node")
    pour(["R504", "TP501"], [wz, pk, mid], "ALERT pull-up and the VBAT_SYS test pad by the monitor")
    pour(["TP301", "TP305", "D305", "R313", "C304", "R305", "R308", "R309", "JP301", "TP303"], [mid, wz, B(0.0, 0.0, f[2], 2.1), B(q62[2] + 0.2, bar1 + 0.05, DROP, depth)],
         "enable loop (plug-present), enable delay and clamp, loop bridge, test pads", (f[2] + 4.0, -10.0))
    m.unblock()
    bx = m.box(list(m.parts))
    fa = pad_at(m, "F301", "BATA_P")
    m.port("BATA_P / battery + from J301, from below onto the fuse's battery pad", fa[0], bx[3], "N", 7, 2.9, "battery A lead to hub 7 A: 2.9 mm on 1 oz outer")
    nb = pad_at(m, "R501", "BAT_BANK")
    m.port("BAT_BANK to the ports (bank bar; W end at the shunt's bank pad)", nb[0], nb[1], "W", 15, 8.3, "VBAT bus 15 A: 8.3 mm on one layer, 4.1 mm on each of two (trace_widths.md); the bar is 3.4 mm on top + bottom per 12 A port feed")
    ns = pad_at(m, "R501", "VBAT_SYS")
    m.port("VBAT_SYS from the charger", bx[0], ns[1], "W", 8, 3.5, "charger output to hub 8 A: 3.5 mm; lands on the shunt's system pad at the W edge")
    vl = pad_at(m, "Q602", "VLOAD")
    m.port("VLOAD", vl[0], bx[1], "S", 12, 6.1, "VLOAD 12 A (_shared.yaml); 12 A row of trace_widths.md: 6.1 mm; leaves at the E end of the load FET row")
    gd = pad_at(m, "D301", "GND")
    m.port("GND (star point at the hub)", gd[0], gd[1], "N", 15, 8.3)
    m.port("I2C_A / INA_ALERT_N / LOAD_EN, +3V3_AON", m.parts["U501"]["x"], bx[1], "S")
    m.port("CHG_TS (J101, pack-A NTC lead) to the charger", m.parts["J101"]["x"], bx[3], "N", None, None, "top-entry header: lead rises from the board")
    m.keepout("fuse and holder up to 15.0 mm (seated height to be measured); finger / puller access from above", *m.rect("F301"))
    m.note("lm74502.md section 9 (p.19) and Figure 11-1 (p.20): CIN at VS, GATE / SRC close to the FETs, thick source / drain copper, charge-pump capacitor away from the MOSFET, short gate trace.")
    m.note("ina228.md section 9 (p.39), Figure 10-1: Kelvin connection, bypass at VS / GND, sense traces straight from the shunt pads to pins 10 / 9.")
    m.note("Fifth round (30 Nov): folded. Battery + comes up from the header pin onto the fuse's W pad, runs E through the fuse, turns S (up the board) through Q301 and Q302 to the bank node on the bank bar, 13.6 mm E of the battery pin. The bar runs W to the shunt and E to a lane down the E edge (port 2). Loads leave at the E end of the load FET row.")
    m.need("N side: battery + from the battery header straight below the fuse's W pad, 7 A.")
    m.need("W edge: BAT_BANK to port 1 (12 A, bottom layer under the bar) and VBAT_SYS from the charger (8 A, 3.5 mm) onto the shunt's S pad.")
    m.need("E edge: the bank bar's lane down to port 2 (12 A, top + bottom); VLOAD E through the free notch to the Starlink switch and back W to the Pi buck.")
    m.need("The fuse (up to 15.0 mm) must be outside the lid pedestal and reachable with the lid off.")
    return [m]
