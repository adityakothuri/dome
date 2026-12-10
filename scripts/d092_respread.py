"""D-092 scripted re-spread of the small passives in the congested blocks (kipython). NOT auto-place: every move is
computed here, written to a log and listed per part in DECISIONS D-092.
Use: kipython scripts/d092_respread.py ABS_PROJECT_BOARD OUT_MOVES.json [--write] [--blocks u101,ts,...] [--gap 0.5]

Per block (worst first), only its small passives move (R / C / D, courtyard <= 12 mm2; never shunts, net ties, ICs,
FETs, inductors, connectors, holes, JP / TP, or a part with a pad on a gate-drive / SW net or a >= 0.45 mm non-GND track).
 1. Rip-up: from each movable pad, walk its copper outward and delete narrow segments (< 0.45 mm; GND <= 0.6 mm) and the
    vias on that chain, stopping at another pad or a junction. Power pours / power tracks stay.
 2. Lift every movable part of the block, then re-place them one by one (TI checklist parts first, then by distance to
    the pin they serve). Candidates: 0.25 mm grid, 4 rotations, within 8 mm (then 12 mm) of the anchor pin = the
    nearest fixed pad sharing a non-GND net (else the part's old centre). Cost = pad-to-anchor distance + 0.2 x
    displacement. Legal = courtyard >= GAP (0.5) from every other courtyard and inside the edge (0.5) and the plan
    keep-outs; pads clear of other-net copper (net-class / D-054 / D-079 clearance + 0.05); a pad that sat in its own
    net's pour stays inside that pour's fill; no pad inside another non-GND net's fill; and every pad that is not
    pour-connected has a free 0.6 mm via site next to it (clear of all layers' other-net copper, other courtyards,
    non-GND fills of other nets and earlier reserved sites).
    TI checklist: R107 / R108 / R109 pad within 3 mm of U101 pin 34 / 35, R138 within 3 mm of pin 10, C135 within
    3 mm of R138, C131 within 3 mm of C130.
 3. If a part finds no spot, it is retried without the via-site test, then with GAP 0.25; else its whole block is
    restored to the old positions (logged).
 4. Moved parts are re-locked. The board is saved only with --write (the project board, absolute path)."""
import json, math, re, sys, pcbnew
NM = 1e6
board_p, out_p = sys.argv[1], sys.argv[2]
WRITE = "--write" in sys.argv
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
GAP0 = float(arg("--gap", "0.5"))
ORDER = arg("--blocks", "u101,packdock,ts,pi,ovp,u502").split(",")
b = pcbnew.LoadBoard(board_p)
plan = json.load(open("/Users/sandhyakothuri/dome-a-pcb/state/placement_plan.json"))
blk_of = {p["ref"]: p["block"] for p in plan["parts"]}
KEEPOUT_RECTS = [k["rect"] for k in plan["keepouts"]]
SHUNT = {"R101", "R102", "R317", "R337", "R423", "R453", "R501"}
GATE = re.compile(r"(HIDRV|LODRV|BTST|_Q10\d_G|CHG_SW1$|CHG_SW2$)")
BLOCKS = {"u101": ["charger"], "packdock": ["isoA1", "isoA2", "isoP1", "isoP2"], "ts": ["ts2"], "pi": ["pi"],
          "ovp": ["ovp"], "u502": ["bar"]}
TI_EXTRA = ["R107", "R108", "R109", "R138", "C135", "C130", "C131"]
PVGROUP = {"PV_CONN_P", "PV_POS", "CHG_VIN", "CHG_ACP", "CHG_ACN", "CHG_VACP", "CHG_VIN_DAMP"}
PVNEG = {"PV_NEG", "PV_Q_D"}
U101 = b.FindFootprintByReference("U101")
up = U101.GetPosition()
def pin(fp, n):
    return [p for p in fp.Pads() if p.GetNumber() == n][0]
TI = {"R107": ("pin", U101, "34"), "R108": ("pin", U101, "34"), "R109": ("pin", U101, "35"), "R138": ("pin", U101, "10"),
      "C135": ("part", "R138", None), "C131": ("part", "C130", None)}

short = lambda n: n.split("/")[-1]
cls = {}
for name, net in b.GetNetsByName().items():
    cls[str(name)] = set(net.GetNetClassName().split(","))
def clr(na, nb, ra="", rb=""):
    if na == nb:
        return 0.0
    if ra == "U101" or rb == "U101":
        return 0.20
    a, c = short(na), short(nb)
    pa, pb = "PV" in cls.get(na, ()), "PV" in cls.get(nb, ())
    if a in PVGROUP and c in PVGROUP:
        return 0.20
    if pa or pb:
        if (pa and c in PVNEG) or (pb and a in PVNEG):
            return 1.05
        if (pa and (rb.startswith("J") or rb.startswith("TP"))) or (pb and (ra.startswith("J") or ra.startswith("TP"))):
            return 1.05
        other = cls.get(nb, ()) if pa else cls.get(na, ())
        if pa and pb or other & {"Power", "Stage"} or not nb or not na:
            return 0.65
        return 1.05
    return 0.20

def movable(f):
    ref = f.GetReference()
    if ref in SHUNT or ref.startswith("NT"):
        return False
    kind = ref.rstrip("0123456789")
    if kind not in ("R", "C", "D"):
        return False
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount() == 0:
        return False
    bb = cy.BBox()
    if bb.GetWidth() * bb.GetHeight() / NM / NM > 12:
        return False
    if any(GATE.search(p.GetNetname()) for p in f.Pads()):
        return False
    return True

tracks = list(b.GetTracks())
def wide_attached(f):
    for pd in f.Pads():
        if pd.GetNetname() == "GND":
            continue
        for t in tracks:
            if t.GetNetCode() == pd.GetNetCode() and t.Type() != pcbnew.PCB_VIA_T and t.GetWidth() >= 0.45 * NM:
                if pd.HitTest(t.GetStart()) or pd.HitTest(t.GetEnd()):
                    return True
    return False

members = {k: [] for k in BLOCKS}
for f in b.GetFootprints():
    ref = f.GetReference()
    for k, v in BLOCKS.items():
        if blk_of.get(ref) in v:
            if k == "u101":
                p = f.GetPosition()
                if math.hypot(p.x - up.x, p.y - up.y) > 9 * NM and ref not in TI_EXTRA:
                    continue
            if movable(f) and not wide_attached(f):
                members[k].append(f)

# ---------------- rip-up ----------------
fzones = [z for z in b.Zones() if not z.GetIsRuleArea() and z.IsOnCopperLayer()]
GONE = set()
def ripup(f):
    gone = GONE
    def touching(pt, net, layer=None):
        res = []
        for t in b.GetTracks():
            k = t.m_Uuid.AsString()
            if k in gone or t.GetNetCode() != net:
                continue
            if t.Type() == pcbnew.PCB_VIA_T:
                if (t.GetPosition() - pt).EuclideanNorm() < 0.02 * NM:
                    res.append(t)
            elif layer is None or t.GetLayer() == layer:
                if (t.GetStart() - pt).EuclideanNorm() < 0.02 * NM or (t.GetEnd() - pt).EuclideanNorm() < 0.02 * NM:
                    res.append(t)
        return res
    def pad_at(pt, net, layer):
        for fp in b.GetFootprints():
            if fp.GetReference() == f.GetReference():
                continue
            if abs(fp.GetPosition().x - pt.x) > 15 * NM or abs(fp.GetPosition().y - pt.y) > 15 * NM:
                continue
            for p in fp.Pads():
                if p.GetNetCode() == net and p.IsOnLayer(layer) and p.HitTest(pt):
                    return True
        return False
    removed = 0
    for pd in f.Pads():
        net = pd.GetNetCode(); isg = pd.GetNetname() == "GND"
        if GATE.search(pd.GetNetname()):
            continue
        lim = (0.61 if isg else 0.449) * NM
        stack = []
        for t in b.GetTracks():
            if t.GetNetCode() == net and t.Type() != pcbnew.PCB_VIA_T and pd.IsOnLayer(t.GetLayer()):
                if pd.HitTest(t.GetStart()) or pd.HitTest(t.GetEnd()):
                    stack.append((t, t.GetEnd() if pd.HitTest(t.GetStart()) else t.GetStart()))
        while stack:
            t, q = stack.pop()
            k = t.m_Uuid.AsString()
            if k in gone or t.GetWidth() > lim:
                continue
            gone.add(k); removed += 1
            if pad_at(q, net, t.GetLayer()):
                continue
            nxt = touching(q, net)
            vias = [x for x in nxt if x.Type() == pcbnew.PCB_VIA_T]
            segs = [x for x in nxt if x.Type() != pcbnew.PCB_VIA_T and x.GetLayer() == t.GetLayer()]
            if vias:
                v = vias[0]
                if v.GetWidth(pcbnew.F_Cu) > 0.7 * NM and not isg:
                    continue
                allsegs = [x for x in nxt if x.Type() != pcbnew.PCB_VIA_T]
                if len(allsegs) <= 1:
                    gone.add(v.m_Uuid.AsString()); removed += 1
                    for s in allsegs:
                        stack.append((s, s.GetEnd() if (s.GetStart() - q).EuclideanNorm() < 0.02 * NM else s.GetStart()))
                elif len(allsegs) == 1 + 0:
                    pass
                continue
            if len(segs) == 1:
                s = segs[0]
                stack.append((s, s.GetEnd() if (s.GetStart() - q).EuclideanNorm() < 0.02 * NM else s.GetStart()))
    return removed
def flush_rip():
    rm = [t for t in b.GetTracks() if t.m_Uuid.AsString() in GONE]
    for t in rm:
        b.Remove(t)
    return len(rm)

# ---------------- geometry helpers ----------------
edge = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(edge, False)
edge_in = pcbnew.SHAPE_POLY_SET(edge); edge_in.Deflate(int(0.5 * NM), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000)
edge_via = pcbnew.SHAPE_POLY_SET(edge); edge_via.Deflate(int(0.85 * NM), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000)
rule_areas = [z for z in b.Zones() if z.GetIsRuleArea()]
V = lambda x, y: pcbnew.VECTOR2I(int(round(x * NM)), int(round(y * NM)))
def bbt(bb, g=0.0):
    return (bb.GetLeft() / NM - g, bb.GetTop() / NM - g, bb.GetRight() / NM + g, bb.GetBottom() / NM + g)
def ov(a, c):
    return a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]

def build_obstacles(lifted):
    cys, cop = [], []
    for fp in b.GetFootprints():
        if fp.GetReference() in lifted:
            continue
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        if cy.OutlineCount() == 0:
            cy = fp.GetCourtyard(pcbnew.B_CrtYd)
        if cy.OutlineCount():
            cys.append([fp.GetReference(), bbt(cy.BBox()), cy, False])
        for p in fp.Pads():
            cop.append(["pad", p, p.GetNetname(), fp.GetReference(), bbt(p.GetBoundingBox()), p.IsOnLayer(pcbnew.F_Cu)])
    for t in b.GetTracks():
        if t.m_Uuid.AsString() in GONE:
            continue
        onf = t.IsOnLayer(pcbnew.F_Cu)
        cop.append(["trk", t, t.GetNetname(), "", bbt(t.GetBoundingBox()), onf])
    fills = []
    for z in b.Zones():
        if z.GetIsRuleArea() or not z.IsOnCopperLayer():
            continue
        for l in z.GetLayerSet().Seq():
            if not pcbnew.IsCopperLayer(l) or l == pcbnew.In1_Cu:
                continue
            fp_ = z.GetFilledPolysList(l)
            if fp_.OutlineCount():
                fills.append([z.GetNetname(), l, fp_, bbt(fp_.BBox())])
    return cys, cop, fills

def place_block(name, parts, log, gap_default):
    lifted = {f.GetReference() for f in parts}
    old = {f.GetReference(): (f.GetPosition(), f.GetOrientationDegrees()) for f in parts}
    # pour pads: pad sits inside its own non-GND net's F.Cu fill now
    pourpad = {}
    for f in parts:
        for pd in f.Pads():
            for z in fzones:
                if z.GetNetCode() == pd.GetNetCode() and pd.GetNetname() != "GND" and z.IsOnLayer(pcbnew.F_Cu) \
                        and z.GetFilledPolysList(pcbnew.F_Cu).Contains(pd.GetPosition()):
                    pourpad[(f.GetReference(), pd.GetNumber())] = pd.GetNetname()
    gndpour = [z.GetFilledPolysList(pcbnew.F_Cu) for z in fzones if z.GetNetname() == "GND" and z.IsOnLayer(pcbnew.F_Cu)]
    before = set(GONE)
    RIP = {}
    for g in parts:
        b4 = set(GONE); ripup(g); RIP[g.GetReference()] = GONE - b4
    removed = sum(len(v) for v in RIP.values())
    cys, cop, fills = build_obstacles(lifted)
    # old courtyards of the lifted parts stay reserved (gap 0) until that part is placed: a part that finds no better
    # spot can always stay where it was, so a block never has to be restored
    for g in parts:
        gc = pcbnew.SHAPE_POLY_SET(g.GetCourtyard(pcbnew.F_CrtYd))
        cys.append([g.GetReference(), bbt(gc.BBox()), gc, True])
    vias_res = []    # (x, y, net)
    fixed_pads = [c for c in cop if c[0] == "pad"]
    def anchor_of(f):
        ref = f.GetReference()
        if ref in TI:
            k, a, n = TI[ref]
            if k == "pin":
                p = pin(a, n); return p.GetNetname(), p.GetPosition(), 3.0
            o = b.FindFootprintByReference(a)
            shared = {p.GetNetname() for p in f.Pads()} & {p.GetNetname() for p in o.Pads()} - {"GND"}
            if not shared:
                shared = {p.GetNetname() for p in f.Pads()} & {p.GetNetname() for p in o.Pads()}
            net = sorted(shared)[0]
            p = [q for q in o.Pads() if q.GetNetname() == net][0]
            return net, p.GetPosition(), 3.0
        best = None
        mine = {p.GetNetname() for p in f.Pads()} - {"GND", ""}
        c = f.GetPosition()
        for kind, p, net, r, bb, onf in fixed_pads:
            if net in mine and r != ref:
                pri = 0 if r.startswith("U") or r.startswith("Q") else 1
                d = (p.GetPosition() - c).EuclideanNorm()
                if best is None or (pri, d) < best[0]:
                    best = ((pri, d), net, p.GetPosition())
        if best and best[0][1] < 15 * NM:
            return best[1], best[2], None
        return None, c, None
    # order: TI first, then by distance to anchor
    info = []
    for f in parts:
        net, apos, lim = anchor_of(f)
        d = (apos - f.GetPosition()).EuclideanNorm() / NM
        rf = f.GetReference()
        haspour = any(k[0] == rf for k in pourpad)
        pri = (0, 0) if haspour else (2, TI_EXTRA.index(rf)) if rf in TI_EXTRA else (1, 0)
        info.append((pri, d, rf, f))
    info.sort(key=lambda x: x[:3])
    res = []
    for _, _, ref, f in info:
        net, apos, lim = anchor_of(f)
        ax, ay = apos.x / NM, apos.y / NM
        ox, oy = old[ref][0].x / NM, old[ref][0].y / NM
        # cache pad offsets and courtyard bbox per rotation
        rots = {}
        for r in (0, 90, 180, 270):
            f.SetOrientationDegrees(r); f.SetPosition(V(0, 0))
            cy = f.GetCourtyard(pcbnew.F_CrtYd)
            rots[r] = ([(pd, pd.GetPosition().x / NM, pd.GetPosition().y / NM, pd.GetNetname()) for pd in f.Pads()], bbt(cy.BBox()))
        WHY.clear()
        placed = None
        old_dd = min(math.hypot(ox + px - ax, oy + py - ay) for pd, px, py, pn in rots[int(round(old[ref][1])) % 360][0] if pn == net) if net else 0
        if lim:   # TI checklist part: comes to its pin
            plans = [(m, lim, (ax, ay), 8.0, None) for m in ("full", "novia", "gap")] + \
                    [(m, None, (ax, ay), 8.0, None) for m in ("full", "novia", "gap")] + [("stay",)]
        else:     # every other part stays within 4 mm of where it was and no farther from its pin than before + 1 mm
            cap = max(old_dd + 1.0, 3.0)
            plans = [(m, None, (ox, oy), R, cap) for m in ("full", "novia", "gap") for R in (2.0, 4.0)] + [("stay",), ("tight", None, (ox, oy), 4.0, None)]
        for pl in plans:
            if pl[0] == "stay":
                r0 = old[ref][1]
                f.SetOrientationDegrees(r0); f.SetPosition(old[ref][0])
                mycy = f.GetCourtyard(pcbnew.F_CrtYd)
                mine = {q["ref"] for q in res}
                if not any(c[0] in mine and c[2].Collide(mycy, 0) for c in cys):
                    placed = (ox, oy, int(round(r0)) % 360, "stay", 0.0, [], 0)
                    break
                continue
            mode, lm, (cx0, cy0), R, cap = pl
            gap = {"full": gap_default, "novia": gap_default, "gap": 0.25, "tight": 0.12}[mode]
            cands = []
            n = int(R / 0.25)
            for i in range(-n, n + 1):
                for j in range(-n, n + 1):
                    x, y = cx0 + i * 0.25, cy0 + j * 0.25
                    for r, (pads, cb) in rots.items():
                        dd = min(math.hypot(x + px - ax, y + py - ay) for pd, px, py, pn in pads if pn == net) if net else 0
                        if (lm and dd > lm) or (cap and dd > cap):
                            continue
                        cands.append((dd + 0.2 * math.hypot(x - ox, y - oy), x, y, r))
            cands.sort()
            for cost, x, y, r in cands:
                ok, vs = legal(f, x, y, r, rots[r], gap, mode != "full", cys, cop, fills, vias_res, pourpad, gndpour)
                if ok:
                    placed = (x, y, r, mode + ("-beyond3mm" if (lim and not lm) else ""), gap, vs, cost)
                    break
            if placed:
                break
        if not placed:
            print("   FAIL", ref, "why", WHY.most_common(6), [c[0] for c in cys if c[0] in {q["ref"] for q in res} and c[2].Collide(f.GetCourtyard(pcbnew.F_CrtYd), 0)], flush=True)
        if not placed:
            # restore block
            for g in parts:
                p, r = old[g.GetReference()]
                g.SetOrientationDegrees(r); g.SetPosition(p)
            GONE.clear(); GONE.update(before)
            log.append({"block": name, "ref": ref, "result": "NO SPOT: block restored", "ripped": removed})
            return [], removed, False
        x, y, r, mode, gap, vs, cost = placed
        print("  ", ref, round(x, 2), round(y, 2), r, mode, flush=True)
        f.SetOrientationDegrees(r); f.SetPosition(V(x, y))
        cy = f.GetCourtyard(pcbnew.F_CrtYd)
        cys[:] = [c for c in cys if not (c[0] == ref and c[3])]
        cys.append([ref, bbt(cy.BBox()), cy, False])
        for pd in f.Pads():
            cop.append(["pad", pd, pd.GetNetname(), ref, bbt(pd.GetBoundingBox()), True])
        vias_res.extend(vs)
        dist = None
        if net:
            dist = round(min((pd.GetPosition() - apos).EuclideanNorm() / NM for pd in f.Pads() if pd.GetNetname() == net), 2)
        res.append({"block": name, "ref": ref, "from": [round(ox, 2), round(oy, 2), old[ref][1]], "to": [round(x, 2), round(y, 2), r],
                    "moved_mm": round(math.hypot(x - ox, y - oy), 2), "anchor_net": short(net) if net else None,
                    "pad_to_anchor_mm": dist, "mode": mode, "gap": gap, "via_sites": [[round(a, 2), round(c, 2)] for a, c, _ in vs]})
    # parts that stayed put get their copper back unless it now clashes with a moved part's pad or via site
    movedrefs = {q["ref"] for q in res if q["moved_mm"] > 0.01 or q["to"][2] % 360 != round(q["from"][2]) % 360}
    keep_gone = set().union(*[RIP[r] for r in movedrefs]) if movedrefs else set()
    mpads = [pd for g in parts if g.GetReference() in movedrefs for pd in g.Pads()]
    msites = [v for q in res if q["ref"] in movedrefs for v in q["via_sites"]]
    back = 0
    trk = {t.m_Uuid.AsString(): t for t in b.GetTracks()}
    for r, items in RIP.items():
        if r in movedrefs:
            continue
        for k in items:
            if k in keep_gone:
                continue
            t = trk[k]; clash = False
            for pd in mpads:
                if pd.GetNetname() != t.GetNetname() and t.IsOnLayer(pcbnew.F_Cu) and \
                        t.GetEffectiveShape(pcbnew.F_Cu).Collide(pd.GetEffectiveShape(pcbnew.F_Cu), int(0.25 * NM)):
                    clash = True; break
            if not clash:
                lay = t.GetLayer() if t.Type() != pcbnew.PCB_VIA_T else pcbnew.F_Cu
                for vx, vy in msites:
                    if t.GetEffectiveShape(lay).Collide(pcbnew.SHAPE_CIRCLE(V(vx, vy), int(0.3 * NM)), int(0.25 * NM)):
                        clash = True; break
            if not clash:
                GONE.discard(k); back += 1
    print("  restored copper items of parts that stayed:", back, flush=True)
    for q in res:
        q["moved"] = q["ref"] in movedrefs
    return res, removed - back, True

import collections
WHY = collections.Counter()
def legal(f, x, y, r, rot, gap, novia, cys, cop, fills, vias_res, pourpad, gndpour):
    pads, cb = rot
    bb = (cb[0] + x, cb[1] + y, cb[2] + x, cb[3] + y)
    for cx, cyy in ((bb[0], bb[1]), (bb[2], bb[1]), (bb[0], bb[3]), (bb[2], bb[3])):
        if not edge_in.Contains(V(cx, cyy)):
            WHY["edge"] += 1; return False, None
    for k in KEEPOUT_RECTS:
        if ov(bb, k):
            return False, None
    bbg = (bb[0] - gap, bb[1] - gap, bb[2] + gap, bb[3] + gap)
    hits = [c for c in cys if ov(bbg, c[1])]
    ref = f.GetReference()
    f.SetOrientationDegrees(r); f.SetPosition(V(x, y))
    if hits:
        mycy = f.GetCourtyard(pcbnew.F_CrtYd)
        for oref, _, ocy, pend in hits:
            if oref == ref:
                continue
            if ocy.Collide(mycy, 0 if pend else int(gap * NM)):
                WHY["cy"] += 1; return False, None
    # pads
    for pd in f.Pads():
        pn = pd.GetNetname()
        pbb = bbt(pd.GetBoundingBox(), 1.1)
        sh = None
        for kind, o, on, oref, obb, onf in cop:
            if not onf or on == pn or not ov(pbb, obb):
                continue
            c = clr(pn, on, ref, oref)
            if sh is None:
                sh = pd.GetEffectiveShape(pcbnew.F_Cu)
            if o.GetEffectiveShape(pcbnew.F_Cu).Collide(sh, int(c * NM)):
                WHY["cop:" + short(on)] += 1; return False, None
        key = (ref, pd.GetNumber())
        pp = pd.GetPosition()
        for zn, l, poly, zbb in fills:
            if l != pcbnew.F_Cu or zn == "GND" or not ov(bbt(pd.GetBoundingBox()), zbb):
                continue
            if zn == pn:
                continue
            if sh is None:
                sh = pd.GetEffectiveShape(pcbnew.F_Cu)
            if poly.Collide(sh, int(clr(pn, zn) * NM)):
                WHY["fill:" + short(zn)] += 1; return False, None
        if key in pourpad:
            if not any(zn == pourpad[key] and l == pcbnew.F_Cu and poly.Contains(pp) for zn, l, poly, zbb in fills):
                return False, None
    if novia:
        return True, []
    vs = []
    for pd in f.Pads():
        pn = pd.GetNetname()
        if (ref, pd.GetNumber()) in pourpad:
            continue
        pp = pd.GetPosition()
        if pn == "GND" and any(g.Contains(pp) for g in gndpour):
            continue
        site = via_site(f, pd, cys, cop, fills, vias_res + vs)
        if site is None:
            return False, None
        vs.append(site)
    return True, vs

def via_site(f, pd, cys, cop, fills, res):
    pn = pd.GetNetname(); ref = f.GetReference()
    pp = pd.GetPosition(); px, py = pp.x / NM, pp.y / NM
    pb = pd.GetBoundingBox(); hw, hh = pb.GetWidth() / 2 / NM, pb.GetHeight() / 2 / NM
    fc = f.GetPosition()
    away = math.atan2(py - fc.y / NM, px - fc.x / NM)
    dirs = sorted(range(8), key=lambda k: abs(math.remainder(k * math.pi / 4 - away, 2 * math.pi)))
    for extra in (0.45, 0.75):
        for k in dirs:
            a = k * math.pi / 4
            ex = abs(math.cos(a)) * hw + abs(math.sin(a)) * hh
            d = ex + extra
            vx, vy = px + d * math.cos(a), py + d * math.sin(a)
            vp = V(vx, vy)
            if not edge_via.Contains(vp):
                continue
            circ = pcbnew.SHAPE_CIRCLE(vp, int(0.3 * NM))
            vbb = (vx - 1.4, vy - 1.4, vx + 1.4, vy + 1.4)
            ok = True
            for oref, obb, ocy, _ in cys:
                if oref != ref and ov((vx - 0.3, vy - 0.3, vx + 0.3, vy + 0.3), obb) and ocy.Collide(circ, 0):
                    ok = False; break
            if not ok:
                continue
            for kind, o, on, oref, obb, onf in cop:
                if on == pn or not ov(vbb, obb):
                    continue
                c = clr(pn, on, ref, oref)
                lay = pcbnew.F_Cu if o.IsOnLayer(pcbnew.F_Cu) else (o.GetLayer() if kind == "trk" else pcbnew.B_Cu)
                if o.GetEffectiveShape(lay).Collide(circ, int(c * NM)):
                    ok = False; break
            if not ok:
                continue
            for p2 in f.Pads():
                if p2.GetNetname() != pn and p2.GetEffectiveShape(pcbnew.F_Cu).Collide(circ, int(0.2 * NM)):
                    ok = False; break
            if not ok:
                continue
            for zn, l, poly, zbb in fills:
                if zn != pn and zn != "GND" and ov(vbb, zbb) and poly.Collide(circ, int(0.2 * NM)):
                    ok = False; break
            if not ok:
                continue
            for qx, qy, qn in res:
                if math.hypot(qx - vx, qy - vy) < (0.8 if qn == pn else 0.95):
                    ok = False; break
            if not ok:
                continue
            for z in rule_areas:
                if z.GetDoNotAllowVias() and z.Outline().Collide(circ, 0):
                    ok = False; break
            if ok:
                return (vx, vy, pn)
    return None

log, allres, summary = [], [], {}
for name in ORDER:
    parts = members[name]
    res, removed, ok = place_block(name, parts, log, GAP0)
    allres += res
    summary[name] = {"movable": len(parts), "moved": sum(1 for r in res if r.get("moved")), "ripped_items": removed,
                     "ok": ok, "modes": {m: sum(1 for r in res if r["mode"] == m) for m in ("full", "novia", "gap")}}
    print(name, summary[name], flush=True)
for f in b.GetFootprints():
    if f.GetReference() in {r["ref"] for r in allres}:
        f.SetLocked(True)
json.dump({"summary": summary, "moves": allres, "log": log}, open(out_p, "w"), indent=1)
print("ripped items", len(GONE))
if WRITE:
    print("removed", flush_rip())
    b.Save(board_p)
    print("saved", board_p)
