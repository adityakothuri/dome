"""Grid A* router for explicit power / Kelvin / gate-drive tracks (kipython only).

Why: Copper 1.1.1's guided router reads the project's D-054 PV rule (1.0 mm) as the clearance of EVERY
net class (pcb_route_plan rules.min_clearance 1.0, every class 1.0), so it cannot leave a 0.5 mm pitch pad
(TOOLS.md, routing session 9 Dec 2026). This router keeps KiCad's own clearances (net class + the
D-054 / D-079 DRU rules, re-stated in clr() below) and KiCad's DRC (kicad-cli) stays the judge.

Use: kipython scripts/route_astar.py BOARD JOBS.json [--write]
JOBS.json = [{"name":..., "net":..., "start":[x,y] | "start_pad":"R1.2", "goal_pad":"U1.3" | "goal":[x,y],
              "width":0.25, "layers":["F.Cu","In2.Cu"], "kelvin":true, "via":[0.85,0.3], "margin":15,
              "avoid_same_net":true}]
Every job is routed on the board as left by the jobs before it. Writes the board only with --write.
D-093: "inpad": true puts a 0.4 / 0.2 via-in-pad (resin filled, capped) at the centre of an eligible SMD end pad
(inpad_ok) and routes from / to it; "gnd_inpad": "R1.2" places one GND via-in-pad alone (In1 plane).
"""
import heapq
import json
import math
import sys

import numpy as np
import pcbnew

G = 0.1            # grid pitch, mm
KELVIN_REFS = {"U502", "R103", "R104", "R105", "R106", "R502", "R503"}
SAFE = 0.06        # extra clearance for grid / diagonal error, mm
NM = 1e6

PV_NETS = {"CHG_ACN", "CHG_ACP", "CHG_BTST1", "CHG_BTST1_C", "CHG_HIDRV1", "CHG_Q101_G", "CHG_SNB1",
           "CHG_SW1", "CHG_VACP", "CHG_VIN", "CHG_VIN_DAMP", "PV_CONN_P", "PV_NEG", "PV_POS", "PV_Q_D"}
PV_IN_GROUP = {"PV_CONN_P", "PV_POS", "CHG_VIN", "CHG_ACP", "CHG_ACN", "CHG_VACP", "CHG_VIN_DAMP"}
PV_SW1_GROUP = {"CHG_SW1", "CHG_BTST1", "CHG_BTST1_C", "CHG_HIDRV1", "CHG_Q101_G", "CHG_SNB1"}
PV_MINUS = {"PV_NEG", "PV_Q_D"}
# D-088: inside rule area U101_FANOUT the charger's own nets keep only 0.15 mm between them (scripts/d088_rule.py).
D088_NETS = {"CHG_BTST1", "CHG_BTST1_C", "CHG_BTST2", "CHG_BTST2_C", "CHG_HIDRV1", "CHG_HIDRV2", "CHG_LODRV1",
             "CHG_LODRV2", "CHG_Q101_G", "CHG_Q102_G", "CHG_Q103_G", "CHG_Q104_G", "CHG_SW1", "CHG_SW2", "CHG_REGN",
             "CHG_DRV_SUP", "CHG_ACN", "CHG_ACP", "CHG_VACP", "CHG_VIN"}
CLASS = {}   # short net name -> KiCad net class name(s), filled by Router()


def short(n):
    return n.split("/")[-1]


def clr(net_a, net_b, ref_b=""):
    """Clearance KiCad asks between copper of net_a (being routed) and an item of net_b (ref_b = owner ref)."""
    a, b = short(net_a), short(net_b)
    if ref_b.startswith("H"):
        return 0.5
    if ref_b == "U101":
        return 0.15
    ina, inb = a in PV_NETS, b in PV_NETS
    if ina or inb:
        if (a in PV_IN_GROUP and b in PV_IN_GROUP) or (a in PV_SW1_GROUP and b in PV_SW1_GROUP):
            return 0.15
        c = 0.6
        # D-054: PV to signal (non PV / Power / Stage) 1.0; PV to J* / TP* pads 1.0; PV+ to PV- 1.0.
        # D-054 exempts the Power and Stage classes (PV class baseline 0.6 applies); CLASS is filled from the board
        # by Router(); a net not found there gets 1.0 (conservative).
        if ina != inb:
            other = b if ina else a
            cl = CLASS.get(other, "")
            c = 0.6 if ("Power" in cl.split(",") or "Stage" in cl.split(",")) else 1.0
        if ref_b.startswith("J") or ref_b.startswith("TP"):
            c = 1.0
        if (a in PV_MINUS) != (b in PV_MINUS) and ina and inb:
            c = 1.0
        return c
    return 0.15


class Router:
    def __init__(self, path):
        self.ignore_sig = False
        self.path = path
        self.b = pcbnew.LoadBoard(path)
        for nm, ni in self.b.GetNetsByName().items():
            CLASS[short(str(nm))] = ni.GetNetClassName()
        self.layer_ids = {self.b.GetLayerName(l): l for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu) if self.b.IsLayerEnabled(l)}
        self.added = []
        self.fanout = None
        for z in self.b.Zones():
            if z.GetIsRuleArea() and z.GetZoneName() == "U101_FANOUT":
                self.fanout = z
        self.max_nodes = 3_000_000
        self.kelvin_pts = set()
        for t in self.b.GetTracks():
            if t.Type() == pcbnew.PCB_TRACE_T and t.GetWidth() == int(0.25 * NM):
                self.kelvin_pts.add((t.GetStart().x, t.GetStart().y))
                self.kelvin_pts.add((t.GetEnd().x, t.GetEnd().y))

    # ---- geometry -------------------------------------------------------------------------------
    def obstacles(self, layer, box):
        """(netname, ref, item, kind) of every copper item on `layer` touching box [x0,y0,x1,y1] mm."""
        lid = self.layer_ids[layer]
        x0, y0, x1, y1 = box
        out = []
        for fp in self.b.GetFootprints():
            bb = fp.GetBoundingBox(False)
            if pcbnew.ToMM(bb.GetRight()) < x0 - 3 or pcbnew.ToMM(bb.GetLeft()) > x1 + 3 or \
               pcbnew.ToMM(bb.GetBottom()) < y0 - 3 or pcbnew.ToMM(bb.GetTop()) > y1 + 3:
                continue
            for p in fp.Pads():
                if p.IsOnLayer(lid) or (p.HasHole() and p.GetDrillSize().x > 0):
                    out.append((p.GetNetname(), fp.GetReference(), p, "pad"))
        for t in self.b.GetTracks():
            if t.Type() == pcbnew.PCB_VIA_T:
                out.append((t.GetNetname(), "", t, "via"))
            elif t.GetLayer() == lid:
                out.append((t.GetNetname(), "", t, "track"))
        for z in self.b.Zones():
            if z.GetIsRuleArea():
                if z.IsOnLayer(lid) and z.GetDoNotAllowTracks():
                    out.append(("", "", z, "keepout"))
                continue
            if z.IsOnLayer(lid):
                out.append((z.GetNetname(), "", z, "zone"))
        return out

    @staticmethod
    def poly_of(item, kind, lid, inflate_mm):
        ps = pcbnew.SHAPE_POLY_SET()
        inf = int(round(inflate_mm * NM))
        if kind == "zone":
            fill = item.GetFilledPolysList(lid)
            if fill is None or fill.OutlineCount() == 0:
                return None
            ps = pcbnew.SHAPE_POLY_SET(fill)
            if inf > 0:
                ps.Inflate(inf, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000)
            return ps
        if kind == "keepout":
            ps = pcbnew.SHAPE_POLY_SET(item.Outline())
            if inf > 0:
                ps.Inflate(inf, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000)
            return ps
        if kind == "pad" and not item.IsOnLayer(lid):
            # inner layer of a THT pad with its ring removed: the hole (plus 0.2 hole clearance)
            r = item.GetDrillSize().x / 2 + int(0.2 * NM) + inf
            ps.NewOutline()
            c = item.GetPosition()
            for k in range(24):
                a = 2 * math.pi * k / 24
                ps.Append(int(c.x + r * math.cos(a)), int(c.y + r * math.sin(a)))
            return ps
        item.TransformShapeToPolygon(ps, lid, inf, 5000, pcbnew.ERROR_OUTSIDE)
        return ps

    def raster(self, mask, ps, ox, oy):
        H, W = mask.shape
        for i in range(ps.OutlineCount()):
            ch = ps.Outline(i)
            n = ch.PointCount()
            if n < 3:
                continue
            pts = np.array([[ch.CPoint(j).x, ch.CPoint(j).y] for j in range(n)], dtype=float) / NM
            gx = (pts[:, 0] - ox) / G
            gy = (pts[:, 1] - oy) / G
            r0 = max(int(math.ceil(gy.min())), 0)
            r1 = min(int(math.floor(gy.max())), H - 1)
            if r1 < r0 or gx.max() < 0 or gx.min() > W - 1:
                continue
            x1, y1 = gx, gy
            x2, y2 = np.roll(gx, -1), np.roll(gy, -1)
            rows = np.arange(r0, r1 + 1, dtype=float)[:, None]
            cond = ((y1 <= rows) & (y2 > rows)) | ((y2 <= rows) & (y1 > rows))
            dy = np.where(y2 - y1 == 0, 1e-9, y2 - y1)
            xi = x1 + (rows - y1) * (x2 - x1) / dy
            for k, r in enumerate(range(r0, r1 + 1)):
                xs = np.sort(xi[k][cond[k]])
                for a, b2 in zip(xs[0::2], xs[1::2]):
                    c0 = max(int(math.ceil(a)), 0)
                    c1 = min(int(math.floor(b2)), W - 1)
                    if c1 >= c0:
                        mask[r, c0:c1 + 1] = True

    def edge_mask(self, mask, ox, oy, inset):
        """True where a centre line point is closer than `inset` to the board edge or outside it."""
        outl = pcbnew.SHAPE_POLY_SET()
        self.b.GetBoardPolygonOutlines(outl, False)
        inside = np.zeros_like(mask)
        shr = pcbnew.SHAPE_POLY_SET(outl)
        shr.Deflate(int(inset * NM), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000)
        self.raster(inside, shr, ox, oy)
        mask |= ~inside

    def core_mask(self, shape, ox, oy, half):
        """D-088: cells where an item of half-size `half` lies wholly inside U101_FANOUT, eroded by one cell so a
        segment leaving a core cell ends inside the area too (the area is convex)."""
        m = np.zeros(shape, bool)
        if self.fanout is None:
            return m
        ps = pcbnew.SHAPE_POLY_SET(self.fanout.Outline())
        ps.Deflate(int((half + SAFE) * NM), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000)
        self.raster(m, ps, ox, oy)
        c = m.copy()
        c[1:, :] &= m[:-1, :]; c[:-1, :] &= m[1:, :]; c[:, 1:] &= m[:, :-1]; c[:, :-1] &= m[:, 1:]
        c[0, :] = c[-1, :] = c[:, 0] = c[:, -1] = False
        return c

    # ---- D-093 via-in-pad ---------------------------------------------------------------------------
    def inpad_ok(self, pad, ipv):
        """D-093: may a via-in-pad (ipv = [dia, drill]) sit at this pad's centre? SMD pad only, its smaller side at
        least dia + 0.1, signal net or GND (never PV / Power), not an IC pin at 0.5 mm pitch or less unless it is the
        footprint's exposed (largest) pad, and the via clears every other net on the other layers."""
        if pad.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
            return False, "not smd"
        net = pad.GetNetname()
        cl = CLASS.get(short(net), "")
        if short(net) != "GND" and ("PV" in cl.split(",") or "Power" in cl.split(",") or short(net) in PV_NETS):
            return False, "power net"
        sz = pad.GetSize(pad.GetPrincipalLayer()) if hasattr(pad, "GetPrincipalLayer") else pad.GetSize()
        if min(sz.x, sz.y) < (ipv[0] + 0.1) * NM:
            return False, "pad too small"
        fp = pad.GetParentFootprint()
        pads = list(fp.Pads())
        if len(pads) > 3:
            area = lambda p: p.GetSize().x * p.GetSize().y
            if area(pad) < max(area(p) for p in pads):
                cs = [p.GetPosition() for p in pads if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
                pitch = min((math.hypot(a.x - b.x, a.y - b.y) for k, a in enumerate(cs) for b in cs[k + 1:]
                             if (a.x, a.y) != (b.x, b.y)), default=1e9) / NM
                if pitch <= 0.55:
                    return False, "fine-pitch IC pin"
        c = pad.GetPosition()
        x, y = c.x / NM, c.y / NM
        r = ipv[0] / 2
        for L in self.layer_ids:
            lid = self.layer_ids[L]
            for (n2, ref, item, kind) in self.obstacles(L, [x - 2, y - 2, x + 2, y + 2]):
                if kind == "zone":
                    continue            # pours refill round the via; DRC checks they stay whole
                if item is pad:
                    continue
                if kind == "keepout":
                    if item.Outline().Contains(c) and (item.GetDoNotAllowVias() or item.GetDoNotAllowTracks()):
                        return False, "keepout"
                    continue
                hole = (kind == "via") or (kind == "pad" and item.HasHole() and item.GetDrillSize().x > 0)
                if hole:
                    hr = (item.GetDrill() if kind == "via" else item.GetDrillSize().x) / 2 / NM
                    hp = item.GetPosition()
                    if math.hypot(hp.x / NM - x, hp.y / NM - y) < hr + ipv[1] / 2 + 0.5 + 0.02:
                        return False, "hole to hole"
                if n2 == net:
                    continue
                if kind == "pad" and not item.IsOnLayer(lid):
                    continue
                if kind in ("track", "via", "pad") and item.IsOnLayer(lid):
                    cc = clr(net, n2, ref) if n2 else 0.15
                    sh = item.GetEffectiveShape(lid)
                    if sh.Collide(c, int((r + cc + 0.02) * NM)):
                        return False, "clearance %s %s on %s" % (short(n2), ref, L)
        return True, ""

    def place_inpad(self, spec, ipv):
        fp, pads = self.pad(spec)
        ok, why = self.inpad_ok(pads[0], ipv)
        if not ok:
            return None, why
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(pads[0].GetPosition())
        v.SetWidth(int(round(ipv[0] * NM)))
        v.SetDrill(int(round(ipv[1] * NM)))
        v.SetNet(pads[0].GetNet())
        v.SetLocked(True)
        self.b.Add(v)
        self.added.append(v)
        return {"length_mm": 0.0, "vias": 1, "inpad": 1, "segments": 0, "layers": []}, ""

    # ---- routing --------------------------------------------------------------------------------
    def pad(self, spec):
        ref, num = spec.split(".")
        fp = self.b.FindFootprintByReference(ref)
        return fp, [p for p in fp.Pads() if p.GetNumber() == num]

    def build_masks(self, net, box, w, vd, avoid_same, own_keys=(), soft_zones=False):
        """Per-layer centre-line obstacle masks for a track of width w on `net`, and the via mask (vd)."""
        ox, oy = box[0], box[1]
        W = int((box[2] - box[0]) / G) + 1
        H = int((box[3] - box[1]) / G) + 1
        masks, vmask = {}, np.zeros((H, W), bool)
        d088 = short(net) in D088_NETS and self.fanout is not None
        tcore = self.core_mask((H, W), ox, oy, w / 2) if d088 else None
        vcore = self.core_mask((H, W), ox, oy, vd / 2) if d088 else None
        self.last_core = tcore
        for L in self.layer_ids:
            lid = self.layer_ids[L]
            mk = np.zeros((H, W), bool)
            vm = np.zeros((H, W), bool)
            for (n2, ref, item, kind) in self.obstacles(L, box):
                same = (n2 == net)
                if kind == "zone" and not same and L in ("In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu"):
                    continue    # the inner GND plane refills round a via (no track is routed on In1)
                if soft_zones == "GND" and kind == "zone" and short(n2) == "GND":
                    continue    # GND pours (In1 plane under them) may refill round new copper; DRC checks GND whole
                if soft_zones and soft_zones != "GND" and kind == "zone" and not same and (soft_zones is True or L in soft_zones):
                    continue    # other nets' pours refill round new copper; the caller checks they stay whole
                if self.ignore_sig and not same and kind in ("track", "via") and item.GetNetClassName() == "Default" \
                        and not (kind == "via" and item.GetWidth(pcbnew.F_Cu) < 0.6 * NM):
                    continue    # D-095f rip-up: other low-current signal copper is ignored; the caller rips what collides
                if kind == "pad" and item.IsOnLayer(lid) and (same or (ref, item.GetNumber()) in own_keys):
                    # no via in or touching any pad (mega prompt 5.6), own net included
                    ps = self.poly_of(item, kind, lid, vd / 2 + 0.05)
                    if ps is not None:
                        self.raster(vm, ps, ox, oy)
                if kind == "pad" and (ref, item.GetNumber()) in own_keys:
                    continue
                kel = same and ((kind == "track" and abs(item.GetWidth() - 0.25 * NM) < 1000) or
                                (kind == "via" and (item.GetPosition().x, item.GetPosition().y) in self.kelvin_pts) or
                                (kind == "pad" and ref in KELVIN_REFS and ref not in [k[0] for k in own_keys]))
                if same and not avoid_same and not kel:
                    continue
                if kind == "keepout":
                    c = 0.0
                elif n2 == "" and kind == "pad" and not ref.startswith("H"):
                    c = 0.15
                else:
                    c = (0.15 if (kel and kind != "pad") else 0.05) if same else clr(net, n2, ref)
                if d088 and not same and short(n2) in D088_NETS and kind != "zone" or \
                        (d088 and not same and kind == "zone" and short(n2) in D088_NETS):
                    # D-088: relaxed (0.15) only where the new copper lies wholly inside U101_FANOUT
                    for (dst, half, core) in ((mk, w / 2, tcore), (vm, vd / 2, vcore)):
                        a1 = np.zeros((H, W), bool); a2 = np.zeros((H, W), bool)
                        ps = self.poly_of(item, kind, lid, half + c + SAFE)
                        if ps is not None:
                            self.raster(a1, ps, ox, oy)
                        ps = self.poly_of(item, kind, lid, half + 0.15 + SAFE)
                        if ps is not None:
                            self.raster(a2, ps, ox, oy)
                        dst |= (a1 & ~core) | (a2 & core)
                    continue
                ps = self.poly_of(item, kind, lid, w / 2 + c + SAFE)
                if ps is not None:
                    self.raster(mk, ps, ox, oy)
                ps = self.poly_of(item, kind, lid, vd / 2 + c + SAFE)
                if ps is not None:
                    self.raster(vm, ps, ox, oy)
            self.edge_mask(mk, ox, oy, 0.5 + w / 2 + SAFE)
            masks[L] = mk
            vmask |= vm
        self.edge_mask(vmask, ox, oy, 0.5 + vd / 2 + SAFE)
        return masks, vmask

    def route(self, job):
        net = job["net"]
        netinfo = self.b.FindNet(net)
        if netinfo is None:
            raise SystemExit("no net %s" % net)
        ipv = job.get("inpad_via", [0.4, 0.2])
        self.inpad_exact = {}
        if job.get("gnd_inpad"):
            out, why = self.place_inpad(job["gnd_inpad"], ipv)
            self.why = why
            return out
        ins = ing = False
        if job.get("inpad"):
            # D-093: a via in the start pad and / or the goal pad; swap ends so the in-pad end is the start
            _, sp = self.pad(job["start_pad"])
            ins, why_s = self.inpad_ok(sp[0], ipv)
            ing, why_g = (False, "no goal pad")
            if "goal_pad" in job:
                _, gp = self.pad(job["goal_pad"])
                ing, why_g = self.inpad_ok(gp[0], ipv)
            if not ins and ing:
                job = dict(job, start_pad=job["goal_pad"], goal_pad=job["start_pad"])
                ins, ing = True, False
            if not ins:
                self.why = "no in-pad end (%s / %s)" % (why_s, why_g)
                return None
        w = job.get("width", 0.25)
        layers = job.get("layers", ["F.Cu"])
        vd, vdr = job.get("via", [0.85, 0.3])
        kelvin = job.get("kelvin", False)
        sfp, spads = (None, [])
        if "start_pad" in job:
            sfp, spads = self.pad(job["start_pad"])
        gfp, gpads = self.pad(job["goal_pad"]) if "goal_pad" in job else (None, [])
        sx, sy = job["start"] if "start" in job else (pcbnew.ToMM(spads[0].GetPosition().x), pcbnew.ToMM(spads[0].GetPosition().y))
        self.max_nodes = job.get("max_nodes", 3_000_000)
        fan = job.get("fanout_via", False)
        if fan:
            gx_, gy_ = sx, sy
        else:
            gx_, gy_ = job["goal"] if "goal" in job else (pcbnew.ToMM(gpads[0].GetPosition().x), pcbnew.ToMM(gpads[0].GetPosition().y))
        m = job.get("margin", 12)
        box = [min(sx, gx_) - m, min(sy, gy_) - m, max(sx, gx_) + m, max(sy, gy_) + m]
        ox, oy = box[0], box[1]
        W = int((box[2] - box[0]) / G) + 1
        H = int((box[3] - box[1]) / G) + 1
        own_keys = set((p.GetParentFootprint().GetReference(), p.GetNumber()) for p in spads + gpads)
        self.ignore_sig = job.get("ignore_sig", False)
        masks, vmask = self.build_masks(net, box, w, vd, kelvin or job.get("avoid_same_net", False), own_keys,
                                        soft_zones=job.get("soft_zones", False))
        # D-095c: no In1 (GND plane) hop inside the given keep-out boxes [x0, y0, x1, y1] mm
        if "In1.Cu" in masks:
            for x0, y0, x1, y1 in job.get("in1_forbid", []):
                i0, i1 = max(int((y0 - oy) / G), 0), min(int((y1 - oy) / G) + 1, H)
                j0, j1 = max(int((x0 - ox) / G), 0), min(int((x1 - ox) / G) + 1, W)
                if i0 < i1 and j0 < j1:
                    masks["In1.Cu"][i0:i1, j0:j1] = True
        goal = {}
        if kelvin and sfp is not None:
            # Kelvin: the layer change sits outside the shunt's own footprint (pads + gap)
            bb = sfp.GetBoundingBox(False)
            i0 = max(int((pcbnew.ToMM(bb.GetTop()) - vd / 2 - oy) / G), 0)
            i1 = min(int((pcbnew.ToMM(bb.GetBottom()) + vd / 2 - oy) / G) + 1, H)
            j0 = max(int((pcbnew.ToMM(bb.GetLeft()) - vd / 2 - ox) / G), 0)
            j1 = min(int((pcbnew.ToMM(bb.GetRight()) + vd / 2 - ox) / G) + 1, W)
            vmask[i0:i1, j0:j1] = True
        # start / goal cells
        for L in layers:
            lid = self.layer_ids[L]
            g = np.zeros((H, W), bool)
            if L not in job.get("goal_layers", layers) or fan:
                goal[L] = g
                if not fan:
                    continue
            for p in gpads:
                if p.IsOnLayer(lid):
                    ps = pcbnew.SHAPE_POLY_SET()
                    p.TransformShapeToPolygon(ps, lid, -int(0.05 * NM), 5000, pcbnew.ERROR_INSIDE)
                    self.raster(g, ps, ox, oy)
            if "goal" in job and not gpads:
                gr = job.get("goal_radius", 0.3)
                yy, xx = np.ogrid[:H, :W]
                g |= ((yy * G + oy - gy_) ** 2 + (xx * G + ox - gx_) ** 2) <= gr * gr
            goal[L] = g
            masks[L] &= ~g  # the goal pad itself is not an obstacle
            # start pad: free inside it (the track leaves from the given point)
            for p in spads:
                if p.IsOnLayer(lid):
                    ps = pcbnew.SHAPE_POLY_SET()
                    p.TransformShapeToPolygon(ps, lid, 0, 5000, pcbnew.ERROR_INSIDE)
                    s = np.zeros((H, W), bool)
                    self.raster(s, ps, ox, oy)
                    if job.get("block_start_pad"):
                        masks[L] |= s       # Kelvin: leave from the given edge point, never across the pad
                    else:
                        masks[L] &= ~s
        si, sj = int(round((sy - oy) / G)), int(round((sx - ox) / G))
        L0 = job.get("start_layer", layers[0])
        masks[L0][si, sj] = False
        if fan:
            # any legal via spot at least `fan_min` mm from the pad centre: a dog-bone to the plane
            yy, xx = np.ogrid[:H, :W]
            ring = ((yy * G + oy - sy) ** 2 + (xx * G + ox - sx) ** 2) >= job.get("fan_min", 0.6) ** 2
            goal[L0] = (~vmask) & (~masks[L0]) & ring
            job["end_via"] = True
        if job.get("goal_pour"):
            # D-088 C: or end on this net's own pour on the start layer, away from the start pad's own copper
            lid = self.layer_ids[L0]
            gp = np.zeros((H, W), bool)
            for z in self.b.Zones():
                if not z.GetIsRuleArea() and z.GetNetname() == net and z.IsOnLayer(lid):
                    fl = z.GetFilledPolysList(lid)
                    if fl is not None and fl.OutlineCount():
                        self.raster(gp, pcbnew.SHAPE_POLY_SET(fl), ox, oy)
            near = np.zeros((H, W), bool)
            for p in spads:
                ps = pcbnew.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(ps, lid, int(job.get("pour_min", 0.5) * NM), 5000, pcbnew.ERROR_OUTSIDE)
                self.raster(near, ps, ox, oy)
            gp &= ~near & ~masks[L0]
            self.pour_goal = gp
            goal[L0] = goal.get(L0, np.zeros((H, W), bool)) | gp
        self.inpad_goal_cell = None
        if ins:
            # D-093: the start pad's own centre takes a via-in-pad (checked by inpad_ok)
            vmask[si, sj] = False
            c = spads[0].GetPosition()
            self.inpad_exact[(si, sj)] = (c.x / NM, c.y / NM)
        if ing:
            c = gpads[0].GetPosition()
            gi_, gj_ = int(round((c.y / NM - oy) / G)), int(round((c.x / NM - ox) / G))
            for L in layers:
                if not gpads[0].IsOnLayer(self.layer_ids[L]):
                    goal[L][gi_, gj_] = True
                    masks[L][gi_, gj_] = False
            self.inpad_exact[(gi_, gj_)] = (c.x / NM, c.y / NM)
            self.inpad_goal_cell = (gi_, gj_)
        self.ipv = ipv
        path = self.astar(masks, vmask, goal, layers, (L0, si, sj), job.get("via_cost", 25),
                          job.get("layer_cost", {}), (int(round((gy_ - oy) / G)), int(round((gx_ - ox) / G))),
                          hw=0.0 if fan else 1.0)
        if path is None:
            return None
        return self.emit(path, ox, oy, net, w, vd, vdr, job)

    def astar(self, masks, vmask, goal, layers, start, via_cost, layer_cost, gtarget, hw=1.0):
        H, W = vmask.shape
        li = {L: k for k, L in enumerate(layers)}
        dirs = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, -1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (1, 1, 1.4142)]
        gi, gj = gtarget

        def h(i, j):
            di, dj = abs(i - gi), abs(j - gj)
            return hw * ((max(di, dj) - min(di, dj)) + 1.4142 * min(di, dj))
        L0, i0, j0 = start
        best = {}
        prev = {}
        k0 = (li[L0], i0, j0)
        best[k0] = 0.0
        pq = [(h(i0, j0), 0.0, k0, -1)]
        lc = [layer_cost.get(L, 1.0) for L in layers]
        n = 0
        while pq:
            f, gcost, k, d0 = heapq.heappop(pq)
            if gcost > best.get(k, 1e18) + 1e-9:
                continue
            l, i, j = k
            if goal[layers[l]][i, j]:
                path = [k]
                while k in prev:
                    k = prev[k]
                    path.append(k)
                return [(layers[a], b2, c) for a, b2, c in reversed(path)]
            n += 1
            if n > self.max_nodes:
                return None
            for d, (di, dj, c) in enumerate(dirs):
                a, b2 = i + di, j + dj
                if a < 0 or b2 < 0 or a >= H or b2 >= W or masks[layers[l]][a, b2]:
                    continue
                nc = gcost + c * lc[l] + (0.0 if d == d0 or d0 < 0 else 0.3)
                kk = (l, a, b2)
                if nc < best.get(kk, 1e18):
                    best[kk] = nc
                    prev[kk] = k
                    heapq.heappush(pq, (nc + h(a, b2), nc, kk, d))
            if not vmask[i, j]:
                for l2 in range(len(layers)):
                    if l2 == l or masks[layers[l2]][i, j]:
                        continue
                    kk = (l2, i, j)
                    nc = gcost + via_cost
                    if nc < best.get(kk, 1e18):
                        best[kk] = nc
                        prev[kk] = k
                        heapq.heappush(pq, (nc + h(i, j), nc, kk, -1))
        return None

    def emit(self, path, ox, oy, net, w, vd, vdr, job):
        netinfo = self.b.FindNet(net)
        ex = getattr(self, "inpad_exact", {})
        pts = [(L,) + ex[(i, j)] if (i, j) in ex else (L, ox + j * G, oy + i * G) for (L, i, j) in path]
        small = set(ex.values())
        gc = getattr(self, "inpad_goal_cell", None)
        end_small = gc is not None and (path[-1][1], path[-1][2]) == gc and path[-1][0] != "F.Cu"
        if "start" in job:
            pts[0] = (pts[0][0], job["start"][0], job["start"][1])
        if "goal" in job and "goal_pad" not in job:
            pts.append((pts[-1][0], job["goal"][0], job["goal"][1]))
        segs, vias = [], []
        run = [pts[0]]
        for p in pts[1:]:
            if p[0] != run[-1][0]:
                segs.append(run)
                vias.append((p[1], p[2]))
                run = [p]
            else:
                run.append(p)
        segs.append(run)
        added = []
        length = 0.0
        core = getattr(self, "last_core", None)
        def inz(p):
            if core is None:
                return False
            i, j = int(round((p[2] - oy) / G)), int(round((p[1] - ox) / G))
            return 0 <= i < core.shape[0] and 0 <= j < core.shape[1] and bool(core[i, j])
        for run in segs:
            # collapse collinear points (never across a D-088 core boundary: segments stay wholly in or out)
            simp = [run[0]]
            for k in range(1, len(run) - 1):
                a, b2, c = simp[-1], run[k], run[k + 1]
                if inz(a) != inz(b2) or inz(b2) != inz(c):
                    simp.append(b2)
                    continue
                if abs((b2[1] - a[1]) * (c[2] - a[2]) - (b2[2] - a[2]) * (c[1] - a[1])) > 1e-9:
                    simp.append(b2)
            if len(run) > 1:
                simp.append(run[-1])
            for a, b2 in zip(simp, simp[1:]):
                if abs(a[1] - b2[1]) < 1e-9 and abs(a[2] - b2[2]) < 1e-9:
                    continue
                t = pcbnew.PCB_TRACK(self.b)
                t.SetStart(pcbnew.VECTOR2I(int(round(a[1] * NM)), int(round(a[2] * NM))))
                t.SetEnd(pcbnew.VECTOR2I(int(round(b2[1] * NM)), int(round(b2[2] * NM))))
                t.SetWidth(int(round((w[a[0]] if isinstance(w, dict) else w) * NM)))
                t.SetLayer(self.layer_ids[a[0]])
                t.SetNet(netinfo)
                t.SetLocked(True)
                self.b.Add(t)
                added.append(t)
                length += math.hypot(a[1] - b2[1], a[2] - b2[2])
        if job.get("end_via"):
            pg = getattr(self, "pour_goal", None)
            i_, j_ = path[-1][1], path[-1][2]
            if not (pg is not None and pg[i_, j_]):
                vias.append((pts[-1][1], pts[-1][2]))
        self.pour_goal = None
        if end_small:
            vias.append(ex[gc])
        n_in = 0
        for (x, y) in vias:
            sm = (x, y) in small
            n_in += sm
            v = pcbnew.PCB_VIA(self.b)
            v.SetPosition(pcbnew.VECTOR2I(int(round(x * NM)), int(round(y * NM))))
            v.SetWidth(int(round((self.ipv[0] if sm else vd) * NM)))
            v.SetDrill(int(round((self.ipv[1] if sm else vdr) * NM)))
            v.SetNet(netinfo)
            v.SetLocked(True)
            self.b.Add(v)
            added.append(v)
        self.added += added
        return {"length_mm": round(length, 2), "vias": len(vias), "inpad": n_in, "segments": len(added) - len(vias),
                "layers": sorted(set(p[0] for p in pts))}


def main():
    global G
    path, jobs_path = sys.argv[1], sys.argv[2]
    global SAFE
    if "--safe" in sys.argv:
        SAFE = float(sys.argv[sys.argv.index("--safe") + 1])
    if "--grid" in sys.argv:
        G = float(sys.argv[sys.argv.index("--grid") + 1])
    write = "--write" in sys.argv
    r = Router(path)
    jobs = json.load(open(jobs_path))
    res = []
    for job in jobs:
        r.why = ""
        out = r.route(job)
        res.append({"name": job.get("name", job["net"]), "net": job["net"], "ok": out is not None, **(out or {}),
                    **({"why": r.why} if out is None and r.why else {})})
        print(json.dumps(res[-1]), flush=True)
    if write:
        r.b.Save(path)
        print("saved", path)
    return res


if __name__ == "__main__":
    main()
