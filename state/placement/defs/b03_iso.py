"""Round 19 (2 Dec 2026): pack isolation V4 (DECISIONS D-026, D-028; state/calcs/pack_isolation_a2.md 1.1 to 1.3; netlist B03_hub.yaml, B04_ports.yaml, B01_charger.yaml).

  b03_iso  isolation cell of one A pack: discharge pair Dd-a / Dd-b (source = pack node, drain = BAT_BANK), charge diode Dc (source = CHG_BUS, drain = pack
           node), one LM74700 per FET with its VCAP capacitor, EN resistor and EN test pad, the three node capacitors, the pack-node test pad, the pack
           node's leak-return Schottky and the NOT FITTED fallback link across the Dd pair. Used twice: A1 = Q305.. ; A2 = every reference + 20.
  b04_iso  the same cell for one dock pack. Used twice: P1 = Q403.. ; P2 = every reference + 30.
  b01_rail the charger-rail parts on the battery side of JP101 that belong at the cells, not at the charger IC: negative clamp D107, bleed R143, landing
           pads TP112 and the two NOT FITTED fallback links JP103 (CHG_BUS to PK_A1) and JP104 (CHG_BUS to VBAT_SYS).
Layout source: lm74700-q1.md (layout section, SNOSD17G p.23: controller close to its FET, GATE short and direct, VCAP capacitor at pins 1 / 6); Figure 10-1 (p.16).
A charger behind per-pack ideal diodes and two controllers in parallel on one source are NOT from a figure on file (pack_isolation_a2.md 1.1).
Sizes: every courtyard and pad is read from the footprint file of an existing reference with the same part number (modlib.R19_SAME). Nothing typed.

Frame as b03_hub.py: x from the W edge, yr from the N edge; used turned 180 on the board (N = toward the lower edge).
  yr 0 .. Z        small parts; a free entry lane for the pack node from the N edge
  yr Z .. Z + 3.5  PACK NODE strip across the cell (declared lane)
  beyond           FET row: Dc lying at the W end (source W = CHG_BUS leaves at the W edge), Dd-a and Dd-b upright (source N on the strip, drain at the far edge =
                   BAT_BANK, where the bank lane or the bank feed lands)"""
from modlib import Module, pad_at
from b03_hub import put, pour

WC = 20.0
PKW = 3.5       # pack-node strip: 10 A class on 1 oz outer needs 4.6 mm (trace_widths formula); 7 A per A pack 2.9 mm, 12 A dock 6.1 mm. The strip is 3.5 mm PLUS the FET source pads: ASSUMED adequate, to be poured wider in layout
ENTRY = 3.5
ENTRY_CLR_A = 1.3   # round 22: A cells (see modules())
ENTRY_CLR_P = 1.3   # round 22: dock cells: 6.1 + 1.3 = 7.4 mm (0.8 left the 6.25 mm PK_P2 strip no way through)
ORDER_P = __import__("os").environ.get("ISO_ORDER_P", "jp,tp,caps,ren")   # round 22: the only pour order (of 24 x 5 near points tried) that keeps TP407 in the dock cell with the 7.4 mm entry lane
ENTRY_CLR = 0.8   # round 22: the entry lane is the bus width + 0.8 mm (router keeps 0.15 mm to the neighbouring pads on each side; R21.5: a 4.7 mm strip found no way through a 4.7 mm lane)
ORDER = "jp,tp,caps,ren"   # round 22: test pads before the node capacitors and EN resistors (found by trying ten orders: an order that keeps every part, TP310 included, in both cells at +1 mm)
ZONE_EXTRA = 1.0  # round 22: the small-part zone 1 mm deeper, so that the wider entry lane does not push TP310 out of the A cell


def cell(name, block, title, r, pk, off, inst_names, zone_h, entry_x, PKW=PKW, PKA=12, ECLR=None, order=None, mirror=False, inst=None, zx=None):
    """r = dict of references; pk = pack-node net of instance 1.
    Round 22: mirror=True = the same arrangement drawn the other way round (Dc at the E end, its CHG_BUS source at the E edge); every part is placed and
    turned, NOT mirrored (a part cannot be mirrored). entry_x is in the final frame. off = None: one instance (r holds that instance's references)."""
    m = Module(name, block, title)
    X = (lambda x: WC - x) if mirror else (lambda x: x)
    WE = "E" if mirror else "W"
    B = lambda x0, yr0, x1, yr1: (x0, -yr1, x1, -yr0)
    Z = zone_h + (ZONE_EXTRA if zx is None else zx)
    yf = Z + PKW
    put(m, r["dc"], X(3.51), yf + 0.5 + 3.03, "CHG_BUS", WE, "charge diode Dc lying at the %s end" % WE + ": source (CHG_BUS) at the cell's edge, drain (pack node) beside the strip")
    put(m, r["dda"], X(7.02 + 0.3 + 3.03), yf + 3.51, pk, "N", "discharge diode Dd-a upright: source N on the pack-node strip, drain S = BAT_BANK at the cell's far edge")
    put(m, r["ddb"], X(7.02 + 0.6 + 6.06 + 3.03), yf + 3.51, pk, "N", "discharge diode Dd-b upright beside Dd-a, same nets (the pair of pack_isolation_a2.md section 2)")
    depth = yf + 7.02
    m.lane("pk", 0.0, -yf, WC, -Z)
    EW = max(ENTRY, PKW) + (ENTRY_CLR if ECLR is None else ECLR)
    m.lane("entry", entry_x - EW / 2, -Z, entry_x + EW / 2, 0.0)
    zone = B(0.0, 0.0, WC, Z)
    gx = {k: pad_at(m, r[k], "G" if False else 4)[0] for k in ("dc", "dda", "ddb")}
    for k, u, c in (("dda", "ua", "ca"), ("ddb", "ub", "cb"), ("dc", "uc", "cc")):
        pour(m, [r[u]], [zone], "LM74700 of %s directly across the pack-node strip from its FET's gate pad (GATE short and direct, p.23)" % r[k], ((max(gx[k], 7.5 if k == "dc" else 4.5) if not mirror else min(gx[k], WC - (7.5 if k == "dc" else 4.5))), -Z + 0.2))      # round 21: at least 4.5 mm (Dc controller 7.5 mm) in from the W edge so that its VCAP capacitor stays inside the cell
        m.hug(r[c], r[u], 1, "VCAP capacitor at pins 1 / 6 of %s (p.5, p.17)" % r[u])
        if m.rect(r[c])[0] < -1e-6 or m.rect(r[c])[2] > WC + 1e-6 or m.rect(r[c])[3] > 1e-6:      # round 22: also when hugged out over the N edge      # round 21: a VCAP capacitor hugged outside the W edge is put back inside the cell, as near its pin as the zone allows
            del m.parts[r[c]]
            pour(m, [r[c]], [zone], "VCAP capacitor at pins 1 / 6 of %s (p.5, p.17), inside the cell" % r[u], pad_at(m, r[u], 1))
        m.decouple(r[c], r[u], "1 VCAP", WE, 2.0)
    order = (order or ORDER).split(",")
    tpn = (X(2.0), -1.5)
    for grp in order:      # round 22: the pour order is a parameter (the greedy fill leaves TP310 no place in some orders)
        if grp == "jp":
            pour(m, [r["jp"]], [zone], "fallback level B link across the Dd pair, pack node to BAT_BANK, NOT FITTED (pack_isolation_a2.md 4.2)", (X(WC - 4.0), -1.5))
        elif grp == "caps":
            pour(m, [r["cpk"], r["cbank"], r["cchg"]], [zone], "node capacitors: pack node (Dd anode / Dc cathode), BAT_BANK at the Dd cathodes, CHG_BUS at the Dc anode (p.5)", (WC / 2, -Z + 1.0))
        elif grp == "ren":
            pour(m, r["ren"], [zone], "EN feed resistors (10 k from VLOAD / CHG_BUS; a dock's Dc EN has a 4.7 k pull-down instead, V6)", (WC / 2, -Z / 2))
        elif grp == "tp":
            pour(m, r["tp"], [zone], "pack-node test pad and the three EN test pads (bring-up test T13)", tpn)
    if r.get("leak"):
        pour(m, [r["leak"]], [zone], "leak-return Schottky of the pack node (anode GND)", (entry_x + 4.0, -1.5))
    m.unblock()
    bx = m.box(list(m.parts))
    top = min(0.0, max(m.rect(p_)[3] for p_ in m.parts))      # round 22: with the dock pour order no part touches the zone's N edge (top 0.25 mm in): the box is the parts
    bx = (min(bx[0], 0.0), min(bx[1], -depth), max(bx[2], WC), top)
    m.box_extra = [(0.0, -depth, WC, top)]
    m.keepout("LANE name=pk net=%s amps=%g layer=top dir=x node=%s :: pack-node strip joining the Dd sources and the Dc drain, %.1f mm (pack_checks7 I2 / I3); the pack node enters it from the N edge through the free entry lane" % (pk, PKA, r["dda"], PKW), 0.0, -yf, WC, -Z)
    m.port("%s (pack node) from its input stage / port switch, through the entry lane onto the strip" % pk, entry_x, 0.0, "N", 12, 6.1, "A pack 7 A (2.9 mm), dock pack 12 A (6.1 mm): the entry lane is %.1f mm; a dock's node enters over the FET row's side as well" % ENTRY)
    da, db = pad_at(m, r["dda"], "BAT_BANK"), pad_at(m, r["ddb"], "BAT_BANK")
    m.port("BAT_BANK (drains of the Dd pair) onto the bank lane", (da[0] + db[0]) / 2, -depth, "S", 12, 6.1, "both drain tabs at the far edge: 12 mm of pad along the edge")
    dc = pad_at(m, r["dc"], "CHG_BUS")
    m.port("CHG_BUS (charger rail) onto the Dc source", X(0.0), dc[1], WE, 8.5, 3.7, "charger rail 8.5 A (_shared.yaml)")
    if inst:
        m.instances = inst
    elif off is not None:
        m.instances = [{"name": inst_names[0], "ref_offset": 0}, {"name": inst_names[1], "ref_offset": off}]
    if mirror:
        m.note("Round 22: drawn the other way round (Dc and its CHG_BUS source at the E edge) so that the charger rail lands in the free gap beside this cell; parts turned, none mirrored.")
    m.note("lm74700-q1.md layout section (SNOSD17G p.23) and Figure 10-1 (p.16). V4 PROPOSAL / UNVERIFIED (D-028): the circuit is not released for capture (critic 2026-12-02 pack_isolation_a2).")
    m.note("Thermal: three DFN-5 FETs, 0.3 to 0.6 W each at 7 to 10 A (pack_isolation_a2.md 6.2); copper is the drain / source pours of the strip and the bank lane. No lid block declared: ASSUMED not needed, NOT checked against thermal.md.")
    m.need("Far edge: BAT_BANK (bank lane or a bank feed). N edge: the pack node. %s edge: CHG_BUS, 8.5 A." % WE)
    return m


def rail():
    m = Module("b01_rail", "B01", "B1 charger rail at the isolation cells: negative clamp, bleed, landing pads, the two NOT FITTED fallback links (V4, D-028)")
    m.at("D107", 0, 0, 90, "CHG_BUS negative clamp (anode GND, cathode CHG_BUS) at the battery side of JP101")
    # round 22: JP104 (VBAT_SYS) beside the clamp and JP103 (PK_A1) under it, so that, with the module turned 180 beside the bar's shunt end, the VBAT_SYS
    # pad faces the shunt's system pad at its height with nothing between (round 21 order: JP103 there, its PK_A1 pad in the way)
    m.next("JP104", "D107", "E", 0.3, 0, 0, "fallback level B link CHG_BUS to VBAT_SYS, NOT FITTED: CHG_BUS pad toward the clamp", align="hi")
    m.next("JP103", "JP104", "S", 0.3, 0, 0, "fallback level A link CHG_BUS to PK_A1, NOT FITTED")
    m.next("R143", "D107", "S", 0.2, 0, 0, "CHG_BUS bleed 22 k", align="lo")
    m.next("TP112", "JP103", "S", 0.3, 0, 0, "landing pad pair CHG_BUS / GND (plated holes, NOT populated; STOP note in the netlist)", align="hi")
    bx = m.box(list(m.parts))
    k = pad_at(m, "D107", "CHG_BUS")
    m.port("CHG_BUS (charger rail)", k[0], bx[3], "N", 8.5, 3.7, "charger rail 8.5 A")
    a = pad_at(m, "JP103", "PK_A1")
    m.port("PK_A1 (fallback level A, link NOT FITTED)", bx[2], a[1], "E", 8.5, 3.7)
    v = pad_at(m, "JP104", "VBAT_SYS")
    m.port("VBAT_SYS (fallback level B, link NOT FITTED) to the shunt's system pad", bx[2], v[1], "E", 8, 3.5)
    m.note("Round 19. No layout figure applies. JP103 / JP104 are fitted only in the fallback levels of pack_isolation_a2.md 4.2; their copper must still carry the charger current.")
    m.need("Beside the A1 cell and the bank bar: CHG_BUS, PK_A1 and VBAT_SYS all within reach.")
    return m


A = dict(dda="Q305", ddb="Q306", dc="Q307", ua="U302", ub="U303", uc="U304", ca="C306", cb="C307", cc="C308", cpk="C309", cbank="C310", cchg="C311",
         ren=["R314", "R315", "R316"], tp=["TP307", "TP308", "TP309", "TP310"], jp="JP302", leak=None)      # round 21 (V6): leak Schottky D302 removed from the netlist
P = dict(dda="Q403", ddb="Q404", dc="Q405", ua="U405", ub="U406", uc="U407", ca="C410", cb="C411", cc="C412", cpk="C413", cbank="C414", cchg="C415",
         ren=["R421", "R422", "R429"] + [r_ for r_ in ("R430",) if r_ in __import__("modlib").intent()], tp=["TP404", "TP405", "TP406", "TP407"], jp="JP401", leak=None)      # V6: R423 -> R429 (Dc EN pull-down), D404 removed
ZONE_H = 11.0
ZX_A = float(__import__('os').environ.get('ISO_ZX_A', '2.0'))   # round 23: A small-part zone (1.0 -> 2.0 mm extra) for the 7.8 mm entry lane
A1_EX = float(__import__('os').environ.get('ISO_A1_EX', '16.1'))   # round 23: A1 entry lane centre (was 17.0: a 7.8 mm lane must stay inside the 20 mm cell)
A2_EX = float(__import__('os').environ.get('ISO_A2_EX', '13.0'))
PK_W, PK_I = 6.5, 12.6   # round 23 (V6f): every pack node 12.6 A (_shared.yaml PK_A1, B04_ports.yaml P1_PK) -> 6.5 mm strip (was A 4.7 / 10 A, dock 6.1 / 12 A)


def modules():
    # round 22: the two A cells are separate modules: A1 drawn the other way round (Dc on its A2 side) with its entry lane at 17.0, A2 as before with its
    # entry lane at 14.0 (one instance, references + 20): the two charge diodes face a common 4 mm gap where the charger rail lands (R21.5: no landing at A2).
    # Entry lanes: bus width + ENTRY_CLR_A (1.3 mm; 0.8 mm left the 4.75 mm strip no way through: trial log PACKING.md Round 22).
    return [cell("b03_iso_m", "B03", "B3 isolation cell of pack A1 (V4), drawn with the charge diode on the E side (round 22): Dd pair, Dc, three LM74700, node capacitors, fallback link", A, "PK_A1", None,
                 ("A1 isolation cell",), ZONE_H, A1_EX, PK_W, PK_I, ECLR=ENTRY_CLR_A, mirror=True, zx=ZX_A),
            cell("b03_iso", "B03", "B3 isolation cell of pack A2 (V4): Dd pair, Dc, three LM74700, node capacitors, fallback link", A, "PK_A1", None,
                 ("A2 isolation cell",), ZONE_H, A2_EX, PK_W, PK_I, ECLR=ENTRY_CLR_A, zx=ZX_A, inst=[{"name": "A2 isolation cell", "ref_offset": 20}]),
            cell("b04_iso", "B04", "B4 isolation cell of one dock pack (V4): Dd pair, Dc, three LM74700, node capacitors, fallback link", P, "P1_PK", 30,
                 ("P1 isolation cell (dock R)", "P2 isolation cell (dock L)"), ZONE_H + 2.0, float(__import__('os').environ.get('ISO_P_EX', '11.0')), PK_W, PK_I, zx=float(__import__('os').environ.get('ISO_ZX_P', '1.0')),
                 ECLR=ENTRY_CLR_P, order=ORDER_P),
            rail()]
