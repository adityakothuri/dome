#!/usr/bin/env python3
"""Check and draw a module packing (state/placement/layout_<X>.json). Files only, no KiCad.

  .venv/bin/python scripts/floorplan_pack.py                      # all state/placement/layout_*.json
  .venv/bin/python scripts/floorplan_pack.py state/placement/layout_C.json
  .venv/bin/python scripts/floorplan_pack.py --ports state/placement/layout_C.json   # also list every port position

A layout places whole modules of state/placement/modules/*.json (rectangles) on the board.
Frame (refs/pcb_envelope_v3): Xb 0 = right end seen from behind (part side), Yb 0 = lower edge = connector edge, mm.
Placement of a module: `xb`, `yb` = lowest Xb / Yb corner of its box; `mirror` (x -> w - x) then `rot` (counter-clockwise,
90 degree steps) are applied AS SEEN FROM THE SIDE THE PARTS ARE ON (README.md section 10); `side` top | bottom.
Seen from the part side Xb grows to the left, so for a top module Xb = xb + W - x', for a bottom module Xb = xb + x'.

Every limit below is a number from a repo file or from the coordinator's enclosure notes of 30 Nov (named at the constant).
Checks (exit status 1 if any FAIL in any layout):
  depth        board depth within the enclosure's limit (Yb 92, enclosure answer of 30 Nov)
  inside       every module box inside the board, EDGE mm from the outline (connectors start at the lower edge)
  overlap      no two boxes on the same side overlap (connector boxes include their set-back strip)
  stretch      every edge connector at rot 0 on the lower edge, inside a plug-room stretch it is allowed in; the battery header
               inside the window of the arrangement (P: Xb 84 to 98, Q: up to Xb 42)
  screws       no top box inside a screw keep-out (6.5 mm), no underside box under a screw post (7 mm), screws inside the board
  reach        no point of the board further than 45 mm from a screw (1 mm grid)
  ends         no through-hole pad within 6 mm of a short end
  rests        4 mm posts: not under a through-hole footprint, not under an underside box, one within REST_NEAR of each
               edge connector, one within REST_MID of each pedestal centre
  pedestal     no part over 9.0 mm inside a pedestal rectangle; the rectangles cover the charger and boost contact zones and the Pi buck
  bosses       two bosses 9 mm wide, centres 100 to 130 mm apart; no part under a boss taller than the boss allows at that depth
  access       coin cell slide path on the board and free of parts; service USB-C mating face at a board edge; humidity sensor at an edge
  under        underside boxes: whole modules, 5.0 mm or lower, no port over 1 A, no connector, Yb <= 43.9, outside the two
               rail bands, not within 6 mm of a short end, not under a through-hole footprint, screw post or rest;
               none at all in a one-sided option
  corridors    every required bus present; each rectangle on the board, free of boxes on its layer, clear of screw keep-outs,
               wide enough across the current, joined to the next one and to both ports; different nets do not overlap;
               PV rectangles 0.5 mm from other nets' rectangles and boxes; a bottom-layer rectangle not under a through-hole
               footprint, a rest or a power stage's contact zone
  leads        every small-signal lead header within LEAD_MAX of the point where its lead arrives
Reported, not judged: fill, tall-part map, path lengths with drop and loss, distances asked for in the order rules.
"""
import glob
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODS = os.path.join(ROOT, "state", "placement", "modules")
OUT = os.path.join(ROOT, "out")

BOARD_W = 174.0          # refs/pcb_envelope_v3/board_envelope_v3.json board.w
DEPTH_NOW = 66.5         # same file, board.h
DEPTH_MAX = 92.0         # enclosure answer 3 of 30 Nov (second round): depth limit 92 (the envelope file says about 90)
EDGE = 0.75              # box to outline: 1.0 mm part body to edge (mega prompt 19.3) less the 0.25 mm courtyard clearance
CU_EDGE = 0.5            # copper to edge (mega prompt 5.6)
PV_CLR = 0.5             # clearance on PV nets (mega prompt 5.6)
SCREW_KEEP = 6.5         # screw keep-out on top, diameter (BOARD_SHAPE_REQUIREMENTS 5)
SCREW_POST = 7.0         # screw post under the board, diameter (coordinator 30 Nov)
REST_D = 4.0             # rest post diameter (BOARD_SHAPE_REQUIREMENTS 5)
SCREW_REACH = 45.0       # BOARD_SHAPE_REQUIREMENTS 5
PED_CLEAR = 9.0          # lid pedestal height over the board (BOARD_SHAPE_REQUIREMENTS 3)
TALL = 9.0
BOSSES = [(20.5, 29.5), (144.5, 153.5)]   # Xb; the top 7 mm. Enclosure answer 2 of 30 Nov (second round): bosses at Xb 25 and 149, each 9 wide;
BOSS_W, BOSS_APART = 9.0, (100.0, 130.0)  # a layout may propose other positions ("bosses": [[a, b], [a, b]]) if the two centres stay 100 to 130 mm apart
BATTERY_WINDOW = {"P": (84.0, 98.0), "Q": (0.0, 42.0)}   # task text of the second round: P = battery header at Xb 84 to 98 (confirmed by the enclosure side), Q = bay R to about Xb 42
END_TH = 6.0             # no through-hole pad within 6 mm of a short end (CAD_SYNC exchange 14, applied in CRITIC 2026-11-29_floorplan row 6c)
MF_PAD_INSET = 1.7       # Mini-Fit Jr KiCad footprint: outermost pad edge 1.7 mm inside the courtyard side (library file: -3.2 against -1.5)
UF_PAD_INSET = 3.3       # Micro-Fit 3.0 KiCad footprint: outermost pad edge 3.33 mm inside the courtyard side (library file: -4.08 against -0.75)
SLIDE = "slide path"     # keep-out name of the coin cell's path (ui_coin)
BOSS_DEPTH = 7.0
BOSS_H_IN, BOSS_H_EDGE = 8.3, 1.3
UNDER_YB_MAX = 43.9      # flat step from Yb 43.9 to the top edge: 3.5 mm, no parts (envelope; coordinator)
UNDER_H_MAX = 5.0        # coordinator 30 Nov: underside parts up to 5 mm
UNDER_END = 6.0          # no underside parts within 6 mm of the short ends
UNDER_AMP = 1.0          # coordinator: more than 1 A stays on top
# rail bands under the board, no parts (coordinator 30 Nov, replaces the envelope file's band):
# right band Xb 3.8..25.8 at Yb 0 running straight to 31.7..53.7 at Yb 46.5; left band is its mirror about Xb 87
BAND_Y1 = 46.5
BAND_R = (3.8, 25.8, 31.7, 53.7)
STRETCHES = [  # lower edge, envelope plug_room_lower_edge + task corrections
    ("bay R", 0.0, 29.5), ("Pi SD end", 29.5, 39.0), ("over the Pi", 39.0, 98.5), ("Pi sockets: no plug", 98.5, 145.0), ("bay L", 145.0, 174.0)]
ALLOWED = {  # connector module -> stretches its plug may leave from (task text; battery: bay R, the SD-end stretch is flagged)
    "conn_pv": ["bay R"], "conn_battery": ["bay R", "Pi SD end"], "conn_dock:R": ["bay R", "Pi SD end"], "conn_dock:L": ["bay L"],
    "conn_starlink": ["bay L"], "conn_spare": ["over the Pi"], "conn_pi": ["over the Pi"]}
PI_HEADER_WANT = (39.0, 84.0)   # second round: where its +5 V pin suits the Pi regulator, inside the Pi stretch
PI_POST = (62.5, -27.5)  # aluminium post on the Pi's processor (coordinator 30 Nov)
TH_KINDS = ("MINIFIT", "MICROFIT", "FUSEHOLDER", "HDR2", "USBC", "TP2")  # footprints with solder joints under the board (USBC shell legs: assumed)
CONN_KINDS = ("MINIFIT", "MICROFIT", "GH_", "USBC", "COIN", "PADS4", "HDR2")
GH_MATED = 7.3           # connectors.md slot 7: top-entry GH mated height
REST_NEAR = 12.0         # a rest this close to each edge connector's box (my figure for "near each plug group")
REST_MID = 12.0          # a rest this close to the pedestal centre
NO_BOTTOM_BUS = "pedestal contact zone"   # my limit: a bottom-layer bus may not run under a power stage's contact zone (thermal-via field)
SHT_EDGE = 1.0           # my figure: humidity sensor courtyard this close to the outline counts as "at a board edge" (plus EDGE)
LEAD_MAX = 40.0          # my figure for "near where the lead arrives": header centre to the lead's start point
RHO, T_CU = 1.72e-8, 35e-6   # as CRITIC 2026-11-29_floorplan H2 [calc]
# required buses: (id, need mm on 1 oz outer copper from state/calcs/trace_widths.md, amps)
REQUIRED = [
    ("PV_CONN_P", 3.1, 7.3), ("PV_NEG", 3.1, 7.3), ("PV_POS", 3.1, 7.3), ("VBAT_SYS", 3.5, 8.0), ("BATA", 2.9, 7.0),
    ("BAT_BANK_P1", 6.1, 12.0), ("BAT_BANK_P2", 6.1, 12.0), ("PORT1", 6.1, 12.0), ("PORT2", 6.1, 12.0),
    ("VLOAD_PI", 0.8, 2.7), ("VLOAD_SL", 3.2, 7.5), ("VLOAD_SP", 2.9, 6.8), ("SL_VIN", 3.2, 7.5), ("SL_OUT", 0.6, 2.2),
    ("5V_PI", 1.8, 5.0), ("SP1_OUT", 1.1, 3.4), ("SP2_OUT", 1.1, 3.4)]
INNER = {"SL_OUT": 4.0, "SP1_OUT": 6.0, "SP2_OUT": 6.0, "VLOAD_PI": 5.0, "5V_PI": 11.0}  # inner 0.0152 mm widths, trace_widths.md
SWITCH_NODE_PARTS = ("L101", "Q101", "Q102", "Q103", "Q104", "L1201", "Q1203", "Q1204", "L1001", "U1001", "L701", "U701")
HOT_PARTS = ("L101", "Q101", "Q102", "Q103", "Q104", "L1201", "Q1203", "Q1204", "L1001", "U1001", "Q1201", "Q1202")


def load_modules():
    return {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(os.path.join(MODS, "*.json"))}


class Placed:
    """One module on the board: box and every part / port / keep-out in the board frame."""

    def __init__(self, pl, mod):
        self.pl, self.mod, self.id = pl, mod, pl["id"]
        self.side = pl.get("side", "top")
        self.rot, self.mirror = pl.get("rot", 0) % 360, bool(pl.get("mirror", False))
        bb = mod["bounding_box"]
        self.w, self.h = bb["w"], bb["h"]
        self.W, self.H = (self.w, self.h) if self.rot % 180 == 0 else (self.h, self.w)
        self.edge_y = mod.get("board_edge_y")          # connectors only
        self.x0, self.y0 = pl["xb"], pl["yb"]
        self.x1, self.y1 = self.x0 + self.W, self.y0 + self.H
        self.box = (self.x0, 0.0 if self.edge_y is not None else self.y0, self.x1, self.y1)
        self.parts = []
        for p in mod["parts"]:
            cx, cy = self.pt(p["x"], p["y"])
            w, l = (p["courtyard_w"], p["courtyard_l"]) if (p["rot"] + self.rot) % 180 == 0 else (p["courtyard_l"], p["courtyard_w"])
            self.parts.append(dict(ref=p["ref"], kind=p["kind"], h=p["h"], cx=cx, cy=cy, r=(cx - w / 2, cy - l / 2, cx + w / 2, cy + l / 2)))
        self.ports = [dict(p, bx=self.pt(p["x"], p["y"])[0], by=self.pt(p["x"], p["y"])[1]) for p in mod["ports"]]
        self.keep = []
        for k in mod["keepouts"]:
            a, b = self.pt(k["x0"], k["y0"]), self.pt(k["x1"], k["y1"])
            self.keep.append(dict(what=k["what"], r=(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))))

    def pt(self, x, y):
        if self.mirror:
            x = self.w - x
        if self.rot == 90:
            x, y = self.h - y, x
        elif self.rot == 180:
            x, y = self.w - x, self.h - y
        elif self.rot == 270:
            x, y = y, self.w - x
        return ((self.x0 + self.W - x) if self.side == "top" else (self.x0 + x), self.y0 + y)

    def part(self, ref):
        for p in self.parts:
            if p["ref"] == ref:
                return p
        return None

    def port(self, key):
        for p in self.ports:
            if key.lower() in p["net"].lower():
                return p
        raise KeyError("%s has no port matching '%s'" % (self.id, key))


def ov(a, b, eps=1e-6):
    return min(a[2], b[2]) - max(a[0], b[0]) > eps and min(a[3], b[3]) - max(a[1], b[1]) > eps


def rect_gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return math.hypot(dx, dy)


def pt_rect(x, y, r):
    return math.hypot(max(r[0] - x, 0, x - r[2]), max(r[1] - y, 0, y - r[3]))


def band_hit(r, left):
    """True if rectangle r touches the rail band (parallelogram) on the right (left=False) or its mirror about Xb 87."""
    a0, b0, a1, b1 = BAND_R
    lo, hi = max(r[1], 0.0), min(r[3], BAND_Y1)
    if hi <= lo:
        return False
    for i in range(41):
        y = lo + (hi - lo) * i / 40.0
        L = a0 + (a1 - a0) * y / BAND_Y1
        R = b0 + (b1 - b0) * y / BAND_Y1
        if left:
            L, R = 174.0 - R, 174.0 - L
        if r[0] < R - 1e-6 and r[2] > L + 1e-6:
            return True
    return False


def boss_limit(yb_top, H):
    """Tallest part allowed under a boss when the part's far edge is at yb_top."""
    d = max(0.0, min(yb_top, H) - (H - BOSS_DEPTH))
    return BOSS_H_IN - (BOSS_H_IN - BOSS_H_EDGE) * d / BOSS_DEPTH


def check(path, mods, show_ports=False):
    L = json.load(open(path))
    H = L["board"]["h"]
    W = L["board"]["w"]
    res = []     # (check, ok, detail)
    info = []

    def add(name, bad, okmsg):
        res.append((name, not bad, "; ".join(bad[:6]) + (" (+%d more)" % (len(bad) - 6) if len(bad) > 6 else "") if bad else okmsg))

    P = {}
    for pl in L["modules"]:
        if pl["module"] not in mods:
            res.append(("modules", False, "unknown module %s" % pl["module"]))
            continue
        P[pl["id"]] = Placed(pl, mods[pl["module"]])
    reserved = L.get("reserved", [])
    boxes = [(p.id, p.side, p.box) for p in P.values()] + [(r["id"], r.get("side", "top"), (r["xb0"], r["yb0"], r["xb1"], r["yb1"])) for r in reserved]
    screws, rests = L.get("screws", []), L.get("rests", [])
    bosses = [tuple(b) for b in L.get("bosses", BOSSES)]
    peds = L.get("pedestals") or ([L["pedestal"]] if L.get("pedestal") else [])

    # completeness: every module file used the right number of times (one variant per group)
    bad = []
    use = {}
    for p in P.values():
        use[p.pl["module"]] = use.get(p.pl["module"], 0) + 1
    groups = {}
    for n, m in mods.items():
        if m.get("variant_group"):
            groups.setdefault(m["variant_group"], []).append(n)
        else:
            want = len(m["instances"]) if m.get("instances") else 1
            if use.get(n, 0) != want:
                bad.append("%s placed %d times, wanted %d" % (n, use.get(n, 0), want))
    for g, ns in groups.items():
        if sum(use.get(n, 0) for n in ns) != 1:
            bad.append("variant group %s: %d placed, wanted exactly one of %s" % (g, sum(use.get(n, 0) for n in ns), ns))
    add("modules", bad, "%d modules, every module file placed once (one variant per group)" % len(P))

    # depth
    add("depth", ["board depth %.1f is over the enclosure's hard limit %.1f by %.1f mm" % (H, DEPTH_MAX, H - DEPTH_MAX)] if H > DEPTH_MAX + 1e-9 else [],
        "depth %.1f (limit %.1f; today's envelope %.1f, so %+.1f mm of kit height)" % (H, DEPTH_MAX, DEPTH_NOW, H - DEPTH_NOW))

    # inside
    bad = []
    for i, s, b in boxes:
        lo_y = 0.0 if (i in P and P[i].edge_y is not None) else EDGE
        if b[0] < EDGE - 1e-6 or b[2] > W - EDGE + 1e-6 or b[1] < lo_y - 1e-6 or b[3] > H - EDGE + 1e-6:
            over = max(EDGE - b[0], b[2] - (W - EDGE), lo_y - b[1], b[3] - (H - EDGE))
            bad.append("%s reaches %.2f mm past the allowed area (Xb %.1f..%.1f, Yb %.1f..%.1f)" % (i, over, b[0], b[2], b[1], b[3]))
    add("inside", bad, "every box inside the board, %.2f mm or more from the outline" % EDGE)

    # overlap
    bad = []
    for a in range(len(boxes)):
        for b in range(a + 1, len(boxes)):
            if boxes[a][1] == boxes[b][1] and ov(boxes[a][2], boxes[b][2]):
                ra, rb = boxes[a][2], boxes[b][2]
                bad.append("%s / %s (%s) by %.1f x %.1f mm" % (boxes[a][0], boxes[b][0], boxes[a][1], min(ra[2], rb[2]) - max(ra[0], rb[0]), min(ra[3], rb[3]) - max(ra[1], rb[1])))
    add("overlap", bad, "no two boxes on the same side overlap (%d boxes)" % len(boxes))

    # connectors in stretches
    bad = []
    spans = []
    for p in P.values():
        if p.edge_y is None:
            continue
        key = p.pl["module"] + ((":" + p.pl["instance"]) if p.pl["module"] == "conn_dock" else "")
        if p.rot != 0 or p.side != "top" or p.mirror:
            bad.append("%s is not at rot 0, unmirrored, on top (mating face must point at the lower edge; a keyed header cannot be mirrored)" % p.id)
        if abs(p.y0 + p.edge_y) > 0.011:
            bad.append("%s: box starts at Yb %.2f, its set-back needs %.2f" % (p.id, p.y0, -p.edge_y))
        inside = [n for n, a, b in STRETCHES if p.x0 >= a - 1e-6 and p.x1 <= b + 1e-6]
        allowed = ALLOWED.get(key, [])
        if key == "conn_battery" and L.get("arrangement") == "P":
            allowed = ["over the Pi"]
        if key == "conn_battery" and L.get("arrangement") == "Q":
            allowed = ["bay R", "Pi SD end", "over the Pi"]   # limited to Xb 42 by BATTERY_WINDOW
        # a connector may straddle two allowed neighbouring stretches
        lo = min(a for n, a, b in STRETCHES if n in allowed)
        hi = max(b for n, a, b in STRETCHES if n in allowed)
        if p.x0 < lo - 1e-6 or p.x1 > hi + 1e-6:
            bad.append("%s plug span Xb %.1f..%.1f is outside its stretch %s (Xb %.1f..%.1f)" % (p.id, p.x0, p.x1, " / ".join(allowed), lo, hi))
        bw = BATTERY_WINDOW.get(L.get("arrangement"))
        if key == "conn_battery" and bw and (p.x0 < bw[0] - 1e-6 or p.x1 > bw[1] + 1e-6):
            bad.append("%s plug span Xb %.1f..%.1f is outside the battery window of arrangement %s (Xb %.0f..%.0f)" % (p.id, p.x0, p.x1, L.get("arrangement"), bw[0], bw[1]))
        spans.append((p.id, p.x0, p.x1, inside[0] if inside else "straddles", p.y1))
    add("stretch", bad, "all %d edge connectors at rot 0 inside their plug-room stretches" % len(spans))

    # screws
    bad = []
    for s in screws:
        if not (SCREW_KEEP / 2 + CU_EDGE <= s["xb"] <= W - SCREW_KEEP / 2 - CU_EDGE and SCREW_KEEP / 2 + CU_EDGE <= s["yb"] <= H - SCREW_KEEP / 2 - CU_EDGE):
            bad.append("%s keep-out leaves the board" % s["id"])
        for i, side, b in boxes:
            lim = SCREW_KEEP / 2 if side == "top" else SCREW_POST / 2
            d = pt_rect(s["xb"], s["yb"], b)
            if d < lim - 1e-6:
                bad.append("%s is %.2f mm inside the %s of %s" % (i, lim - d, "keep-out" if side == "top" else "post", s["id"]))
    add("screws", bad, "%d screws, no box in a 6.5 mm keep-out (top) or under a 7 mm post (underside)" % len(screws))
    far, where = 0.0, None
    if screws:
        y = 0.0
        while y <= H + 1e-9:
            x = 0.0
            while x <= W + 1e-9:
                d = min(math.hypot(x - s["xb"], y - s["yb"]) for s in screws)
                if d > far:
                    far, where = d, (x, y)
                x += 1.0
            y += 1.0 if y + 1.0 <= H or y >= H else H - y
    add("reach", ["furthest board point (Xb %.0f, Yb %.0f) is %.1f mm from a screw, limit %.0f" % (where[0], where[1], far, SCREW_REACH)] if far > SCREW_REACH or not screws else [],
        "furthest board point is %.1f mm from a screw (limit %.0f)" % (far, SCREW_REACH))

    # through-hole footprints (top parts)
    th = [(p.id, q["ref"], q["r"]) for p in P.values() if p.side == "top" for q in p.parts if q["kind"].startswith(TH_KINDS)]

    # through-hole pads near the short ends
    bad = []
    for i, ref, b in th:
        q = [x for x in P[i].parts if x["ref"] == ref][0]
        inset = MF_PAD_INSET if q["kind"].startswith("MINIFIT") else UF_PAD_INSET if q["kind"].startswith("MICROFIT") else 0.0
        if b[0] + inset < END_TH - 1e-6 or b[2] - inset > W - END_TH + 1e-6:
            bad.append("%s (%s) has through-hole pads within %.0f mm of a short end (pad field Xb %.1f..%.1f)" % (ref, i, END_TH, b[0] + inset, b[2] - inset))
    add("ends", bad, "no through-hole pad within %.0f mm of a short end" % END_TH)

    # rests
    bad = []
    for r in rests:
        if not (REST_D / 2 <= r["xb"] <= W - REST_D / 2 and REST_D / 2 <= r["yb"] <= H - REST_D / 2):
            bad.append("%s is off the board" % r["id"])
        for i, ref, b in th:
            if pt_rect(r["xb"], r["yb"], b) < REST_D / 2 - 1e-6:
                bad.append("%s is under the through-hole footprint of %s (%s)" % (r["id"], ref, i))
        for i, side, b in boxes:
            if side == "bottom" and pt_rect(r["xb"], r["yb"], b) < REST_D / 2 - 1e-6:
                bad.append("%s is under the underside box %s" % (r["id"], i))
        for s in screws:
            if math.hypot(r["xb"] - s["xb"], r["yb"] - s["yb"]) < (REST_D + SCREW_POST) / 2:
                bad.append("%s collides with the post of %s" % (r["id"], s["id"]))
    for p in P.values():
        if p.edge_y is not None and not any(pt_rect(r["xb"], r["yb"], p.box) <= REST_NEAR for r in rests):
            bad.append("no rest within %.0f mm of %s" % (REST_NEAR, p.id))
    for ped in peds:
        pc = ((ped["xb0"] + ped["xb1"]) / 2, (ped["yb0"] + ped["yb1"]) / 2)
        if not any(math.hypot(r["xb"] - pc[0], r["yb"] - pc[1]) <= REST_MID for r in rests):
            bad.append("no rest within %.0f mm of the pedestal centre (Xb %.1f, Yb %.1f)" % (REST_MID, pc[0], pc[1]))
    add("rests", bad, "%d rests: none under a through-hole footprint or an underside box, one near every edge connector and one under the pedestal middle" % len(rests))

    # pedestal
    bad = []
    tall = []
    for p in P.values():
        for q in p.parts:
            if q["h"] > TALL:
                tall.append((q["ref"], q["h"], q["cx"], q["cy"], p.id))
    if not peds:
        bad.append("no pedestal rectangle in the layout")
    else:
        prs = [(ped["xb0"], ped["yb0"], ped["xb1"], ped["yb1"]) for ped in peds]
        for a in range(len(prs)):
            for b in range(a + 1, len(prs)):
                if ov(prs[a], prs[b]):
                    bad.append("pedestal rectangles %d and %d overlap" % (a, b))
        for p in P.values():
            if p.side != "top":
                continue
            for q in p.parts:
                if q["h"] > PED_CLEAR and any(ov(q["r"], pr) for pr in prs):
                    bad.append("%s (%.1f mm, %s) is inside a pedestal" % (q["ref"], q["h"], p.id))
        need = []
        for p in P.values():
            for k in p.keep:
                if "pedestal contact zone" in k["what"]:
                    need.append((p.id + " contact zone", k["r"]))
            for ref in ("U1001", "L1001"):
                q = p.part(ref)
                if q:
                    need.append((ref, q["r"]))
        if len(need) < 4:
            bad.append("pedestal targets missing (charger zone, boost zone, U1001, L1001): found %d" % len(need))
        for n, r in need:
            if not any(r[0] >= pr[0] - 1e-6 and r[1] >= pr[1] - 1e-6 and r[2] <= pr[2] + 1e-6 and r[3] <= pr[3] + 1e-6 for pr in prs):
                bad.append("%s (Xb %.1f..%.1f, Yb %.1f..%.1f) is not covered" % (n, r[0], r[2], r[1], r[3]))
    add("pedestal", bad, "%d pedestal rectangle(s) %s cover the charger and boost contact zones and the Pi buck; no part over %.1f mm inside" % (
        len(peds), "; ".join("Xb %.1f..%.1f, Yb %.1f..%.1f" % (ped["xb0"], ped["xb1"], ped["yb0"], ped["yb1"]) for ped in peds), PED_CLEAR))

    # lid bosses
    bad = []
    n_under = 0
    for p in P.values():
        if p.side != "top":
            continue
        for q in p.parts:
            for a, b in bosses:
                br = (a, H - BOSS_DEPTH, b, H)
                if ov(q["r"], br):
                    n_under += 1
                    h = GH_MATED if q["kind"].startswith("GH_") else q["h"]
                    lim = boss_limit(q["r"][3], H)
                    if h > lim + 1e-6:
                        bad.append("%s (%s) %.1f mm under the boss at Xb %.1f..%.1f where %.1f mm is allowed" % (q["ref"], p.id, h, a, b, lim))
    if len(bosses) != 2 or any(abs((b - a) - BOSS_W) > 1e-6 for a, b in bosses):
        bad.append("two bosses, each %.0f mm wide, are required" % BOSS_W)
    else:
        d = abs((bosses[1][0] + bosses[1][1]) / 2 - (bosses[0][0] + bosses[0][1]) / 2)
        if not (BOSS_APART[0] - 1e-6 <= d <= BOSS_APART[1] + 1e-6):
            bad.append("boss centres are %.1f mm apart, allowed %.0f to %.0f" % (d, BOSS_APART[0], BOSS_APART[1]))
    add("bosses", bad, "bosses at Xb %s%s; %d parts under them, all within the boss height" % (
        " and ".join("%.1f..%.1f" % b for b in bosses), "" if bosses == BOSSES else " (PROPOSED: the enclosure's own positions are 20.5..29.5 and 144.5..153.5)", n_under))

    # coin cell path, service USB-C, humidity sensor
    bad = []
    for p in P.values():
        for k in p.keep:
            if SLIDE in k["what"]:
                r = k["r"]
                if r[0] < CU_EDGE - 1e-6 or r[1] < CU_EDGE - 1e-6 or r[2] > W - CU_EDGE + 1e-6 or r[3] > H - CU_EDGE + 1e-6:
                    bad.append("coin cell slide path leaves the board (Xb %.1f..%.1f, Yb %.1f..%.1f): the cell must slide along the board, not out past the edge" % r)
                for i, side, b in boxes:
                    if side == "top" and i != p.id and ov(r, b) and not any(rv["id"] == i and rv.get("h", 1) == 0 for rv in reserved):
                        bad.append("coin cell slide path is blocked by %s" % i)
                for sc in screws:
                    if pt_rect(sc["xb"], sc["yb"], r) < SCREW_KEEP / 2 - 1e-6:
                        bad.append("coin cell slide path is blocked by the head of %s" % sc["id"])
        q = p.part("J1801")
        if q:
            d = min(q["r"][0], W - q["r"][2], q["r"][1], H - q["r"][3])
            if d > EDGE + 0.01:
                bad.append("service USB-C J1801 is %.1f mm from the nearest edge: a right-angle receptacle needs its mating face at a board edge" % d)
        q = p.part("U1501")
        if q:
            d = min(q["r"][0], W - q["r"][2], q["r"][1], H - q["r"][3])
            if d > EDGE + SHT_EDGE + 1e-6:
                bad.append("humidity sensor U1501 is %.1f mm from the nearest edge (wanted at an edge behind slots)" % d)
    add("access", bad, "coin cell path on the board and free; USB-C mating face at a board edge; humidity sensor at a board edge")


    # underside
    bad = []
    under = [p for p in P.values() if p.side == "bottom"]
    if L.get("one_sided") and (under or any(r.get("side") == "bottom" for r in reserved)):
        bad.append("one-sided option has underside boxes: %s" % ", ".join(p.id for p in under))
    for p in under:
        hm = p.mod["max_height"]["mm"]
        if hm > UNDER_H_MAX:
            bad.append("%s is %.1f mm tall (%s), limit %.1f" % (p.id, hm, p.mod["max_height"]["part"], UNDER_H_MAX))
        amps = max([q["current_A"] or 0 for q in p.mod["ports"]] or [0])
        if amps > UNDER_AMP:
            bad.append("%s carries %.1f A (more than %.0f A stays on top)" % (p.id, amps, UNDER_AMP))
        cn = [q["ref"] for q in p.mod["parts"] if q["kind"].startswith(CONN_KINDS) and not q["kind"] == "PADS4"]
        if cn:
            bad.append("%s holds a connector (%s)" % (p.id, " ".join(cn)))
        tp = [q["ref"] for q in p.mod["parts"] if q["kind"] in ("TP", "TP2", "PADS4")]
        relay = [r for r in reserved if r.get("relays") == p.id]
        if tp and not relay:
            bad.append("%s has %d test / debug pads and no top-side relay strip" % (p.id, len(tp)))
        for r in relay:
            a = (r["xb1"] - r["xb0"]) * (r["yb1"] - r["yb0"])
            want = sum(q["courtyard_w"] * q["courtyard_l"] for q in p.mod["parts"] if q["kind"] in ("TP", "TP2", "PADS4"))
            if a < want - 1e-6:
                bad.append("relay strip %s is %.0f mm2, the pads of %s need %.0f" % (r["id"], a, p.id, want))
        b = p.box
        if b[3] > UNDER_YB_MAX + 1e-6:
            bad.append("%s reaches Yb %.1f, over the flat step from Yb %.1f (3.5 mm clear)" % (p.id, b[3], UNDER_YB_MAX))
        if b[0] < UNDER_END - 1e-6 or b[2] > W - UNDER_END + 1e-6:
            bad.append("%s is within %.0f mm of a short end" % (p.id, UNDER_END))
        if band_hit(b, False):
            bad.append("%s is under the right rail band" % p.id)
        if band_hit(b, True):
            bad.append("%s is under the left rail band" % p.id)
        for i, ref, r in th:
            if ov(b, r):
                bad.append("%s is under the through-hole footprint of %s (%s)" % (p.id, ref, i))
    add("under", bad, ("underside: %s (whole modules, %.1f mm or lower, 1 A or less, no connector, clear of bands, tails, posts)" % (", ".join("%s %.1f mm" % (p.id, p.mod["max_height"]["mm"]) for p in under), UNDER_H_MAX)) if under else "nothing under the board")

    # corridors
    bad = []
    cor = L.get("corridors", [])
    have = {c["id"] for c in cor}
    for rid, need, amps in REQUIRED:
        if rid not in have:
            bad.append("required bus %s is missing" % rid)
    needs = {r[0]: r for r in REQUIRED}
    paths = []
    allrects = []
    for c in cor:
        need = needs.get(c["id"], (None, c.get("need_mm", 0), c.get("amps", 0)))
        layer = c.get("layer", "top")
        want = need[1] if layer in ("top", "bottom") else INNER.get(c["id"])
        if layer == "inner" and want is None:
            bad.append("%s: an inner-layer run is not allowed for this net (trace_widths.md: thin inner copper)" % c["id"])
            continue
        length = 0.0
        wmin = 1e9
        prev = None
        for k, r in enumerate(c["rects"]):
            rr = (r["xb0"], r["yb0"], r["xb1"], r["yb1"])
            wd = (rr[3] - rr[1]) if r["flow"] == "x" else (rr[2] - rr[0])
            ln = (rr[2] - rr[0]) if r["flow"] == "x" else (rr[3] - rr[1])
            length += ln
            wmin = min(wmin, wd)
            if wd < want - 1e-6:
                bad.append("%s rect %d is %.2f mm wide, needs %.1f" % (c["id"], k, wd, want))
            if rr[0] < CU_EDGE - 1e-6 or rr[1] < CU_EDGE - 1e-6 or rr[2] > W - CU_EDGE + 1e-6 or rr[3] > H - CU_EDGE + 1e-6:
                bad.append("%s rect %d is closer than %.1f mm to the outline or off the board" % (c["id"], k, CU_EDGE))
            if layer != "inner":
                for i, side, b in boxes:
                    if side == layer and ov(rr, b, 1e-4):
                        bad.append("%s rect %d runs through %s" % (c["id"], k, i))
                    if "PV" in c["id"] and side == layer and not ov(rr, b, 1e-4) and rect_gap(rr, b) < PV_CLR - 1e-6 and i not in c.get("ends", []):
                        bad.append("%s rect %d is %.2f mm from %s (PV clearance %.1f)" % (c["id"], k, rect_gap(rr, b), i, PV_CLR))
                for s in screws:
                    if pt_rect(s["xb"], s["yb"], rr) < SCREW_KEEP / 2 - 1e-6:
                        bad.append("%s rect %d crosses the keep-out of %s" % (c["id"], k, s["id"]))
                if layer == "bottom":
                    for i, ref, b in th:
                        if ov(rr, b, 1e-4) and i not in c.get("ends", []):
                            bad.append("%s rect %d (bottom layer) runs under the through-hole footprint of %s (%s)" % (c["id"], k, ref, i))
                    for rs in rests:
                        if pt_rect(rs["xb"], rs["yb"], rr) < REST_D / 2 - 1e-6:
                            bad.append("%s rect %d (bottom layer) runs under rest %s" % (c["id"], k, rs["id"]))
                    for p_ in P.values():
                        for kz in p_.keep:
                            if NO_BOTTOM_BUS in kz["what"] and ov(rr, kz["r"], 1e-4):
                                bad.append("%s rect %d (bottom layer) runs under the contact zone of %s" % (c["id"], k, p_.id))
            if prev is not None and rect_gap(prev, rr) > 1e-6:
                bad.append("%s rect %d does not touch rect %d" % (c["id"], k, k - 1))
            prev = rr
            allrects.append((c["id"], c.get("net", c["id"]), layer, rr))
        # ends
        for end, k in (("from", 0), ("to", -1)):
            e = c[end]
            if e["module"] not in P:
                bad.append("%s: %s module %s is not placed" % (c["id"], end, e["module"]))
                continue
            try:
                pp = P[e["module"]].port(e["port"])
            except KeyError as ex:
                bad.append(str(ex))
                continue
            r = c["rects"][k]
            d = pt_rect(pp["bx"], pp["by"], (r["xb0"], r["yb0"], r["xb1"], r["yb1"]))
            if d > 1.0 + (0.0 if layer == "top" else 0.0):
                bad.append("%s: %s port '%s' of %s at (%.1f, %.1f) is %.1f mm from the corridor" % (c["id"], end, e["port"], e["module"], pp["bx"], pp["by"], d))
        amps = need[2] or c.get("amps", 0)
        wuse = wmin if wmin < 1e8 else 0
        rr_ = RHO * (length / 1000.0) / ((want / 1000.0) * (T_CU if layer != "inner" else 15.2e-6)) if want else 0
        paths.append((c["id"], layer, want, wuse, length, amps, rr_ * 1000, rr_ * amps * 1000, rr_ * amps * amps))
    for a in range(len(allrects)):
        for b in range(a + 1, len(allrects)):
            A, B = allrects[a], allrects[b]
            if A[1] == B[1] or A[2] != B[2]:
                continue
            if ov(A[3], B[3], 1e-4):
                bad.append("%s and %s overlap on %s" % (A[0], B[0], A[2]))
            elif ("PV" in A[0] or "PV" in B[0]) and rect_gap(A[3], B[3]) < PV_CLR - 1e-6:
                bad.append("%s and %s are %.2f mm apart (PV clearance %.1f)" % (A[0], B[0], rect_gap(A[3], B[3]), PV_CLR))
    add("corridors", bad, "%d buses, %d rectangles: free of boxes, wide enough, joined to their ports" % (len(cor), len(allrects)))

    # lead headers
    bad = []
    leads = []
    for ld in L.get("leads", []):
        p = P.get(ld["module"])
        q = p.part(ld["ref"]) if p else None
        if not q:
            bad.append("lead header %s / %s not placed" % (ld["module"], ld["ref"]))
            continue
        d = math.hypot(q["cx"] - ld["start"][0], q["cy"] - ld["start"][1])
        leads.append((ld["ref"], ld["what"], q["cx"], q["cy"], ld["start"], d))
        if d > ld.get("max_mm", LEAD_MAX):
            bad.append("%s (%s) is %.0f mm from where its lead starts (limit %.0f)" % (ld["ref"], ld["what"], d, ld.get("max_mm", LEAD_MAX)))
    add("leads", bad, "%d small-signal lead headers within reach of their lead's start point" % len(leads))

    # ---------- report
    top_a = sum((b[2] - b[0]) * (b[3] - b[1]) for i, s, b in boxes if s == "top")
    bot_a = sum((b[2] - b[0]) * (b[3] - b[1]) for i, s, b in boxes if s == "bottom")
    cor_a = sum((r[3][2] - r[3][0]) * (r[3][3] - r[3][1]) for r in allrects if r[2] == "top")
    area = W * H
    ok = all(r[1] for r in res)
    print("=" * 100)
    print("%s  (%s)   board %.1f x %.1f = %.0f mm2" % (os.path.basename(path), L.get("title", ""), W, H, area))
    print("%-10s %-5s %s" % ("check", "", "detail"))
    for n, o, d in res:
        print("%-10s %-5s %s" % (n, "PASS" if o else "FAIL", d))
    print("fill: top boxes %.0f mm2 = %.1f %% of the board; with top corridors (%.0f mm2) %.1f %%; underside boxes %.0f mm2" % (
        top_a, 100 * top_a / area, cor_a, 100 * (top_a + cor_a) / area, bot_a))
    print("\nconnector spans along the lower edge:")
    for i, a, b, st, y1 in sorted(spans, key=lambda t: t[1]):
        print("  %-14s Xb %6.2f .. %6.2f  footprint to Yb %5.2f  %s" % (i, a, b, y1, st))
    print("tall parts (over %.1f mm):" % TALL)
    for ref, h, x, y, mid in sorted(tall, key=lambda t: t[2]):
        print("  %-6s %4.1f mm at Xb %6.1f, Yb %5.1f  (%s)" % (ref, h, x, y, mid))
    print("bus paths (width on the layer named; drop and loss at the design current, 20 C, [calc]):")
    for cid, layer, want, wuse, ln, amps, mo, mv, wl in paths:
        print("  %-12s %-5s need %4.1f mm, narrowest %5.2f mm, length %6.1f mm, %4.1f A: %5.2f mohm, %5.1f mV, %4.2f W" % (cid, layer, want, wuse, ln, amps, mo, mv, wl))
    print("lead headers:")
    for ref, what, x, y, st, d in leads:
        print("  %-6s %-22s at Xb %6.1f, Yb %5.1f; lead starts at (%.0f, %.0f): %.0f mm" % (ref, what, x, y, st[0], st[1], d))
    # distances asked for by the order rules
    def find(ref):
        for p in P.values():
            q = p.part(ref)
            if q:
                return p, q
        return None, None
    sw = [(r, find(r)) for r in SWITCH_NODE_PARTS]
    print("distances (plan view, courtyard to courtyard):")
    for ref, label in (("Y801", "MCU crystal"), ("C817", "MCU ADC supply pin 59 (ADC inputs 52-58 beside it)"), ("U465", "port ADC ADS1115"), ("U501", "INA228"), ("U1501", "humidity sensor")):
        p, q = find(ref)
        if not q:
            continue
        ds = sorted((rect_gap(q["r"], s[1][1]["r"]), s[0], s[1][0].side) for s in sw if s[1][1])
        d, r2, side2 = ds[0]
        print("  %-48s %-6s (%s) to nearest switch-node part %s (%s side): %.1f mm" % (label, ref, p.side, r2, side2, d))
    p, q = find("U1501")
    if q:
        hot = sorted((rect_gap(q["r"], find(r)[1]["r"]), r) for r in HOT_PARTS if find(r)[1])
        cd = sorted((rect_gap(q["r"], r[3]), r[0]) for r in allrects) or [(0, "-")]
        edge = min(q["r"][0], W - q["r"][2], q["r"][1], H - q["r"][3])
        print("  humidity sensor: %.1f mm from the nearest board edge, %.1f mm from the nearest hot part (%s), %.1f mm from the nearest bus rectangle (%s)" % (edge, hot[0][0], hot[0][1], cd[0][0], cd[0][1]))
    pvb = [(i, b) for i, s, b in boxes if i in ("conn_pv", "pv")] + [(r[0], r[3]) for r in allrects if "PV" in r[0]]
    for p_ in P.values():
        if p_.edge_y is not None and p_.id != "conn_pv" or any(q["kind"].startswith("GH_") for q in p_.parts):
            gh = [q["r"] for q in p_.parts if q["kind"].startswith(("GH_", "MINIFIT", "MICROFIT"))]
            d = min(rect_gap(g, b) for g in gh for i, b in pvb) if gh and pvb else None
            if d is not None and d < 30:
                print("  52 V PV copper / parts to the connector in %-14s %.1f mm" % (p_.id + ":", d))
    fets = [find(r)[1] for r in ("Q101", "Q102", "Q103", "Q104") if find(r)[1]]
    if fets:
        cx = sum(f["cx"] for f in fets) / len(fets)
        cy = sum(f["cy"] for f in fets) / len(fets)
        print("  charger FET group centre Xb %.1f, Yb %.1f: %.0f mm from the Pi processor post at (%.1f, %.1f)" % (cx, cy, math.hypot(cx - PI_POST[0], cy - PI_POST[1]), PI_POST[0], PI_POST[1]))
    pp = P.get("conn_pi")
    if pp:
        print("  Pi harness header Xb %.1f..%.1f (wanted about %.0f..%.0f)" % (pp.x0, pp.x1, PI_HEADER_WANT[0], PI_HEADER_WANT[1]))
    if show_ports:
        print("ports (board frame):")
        for p in P.values():
            print("  %-12s %-16s %-6s rot %3d mirror %-5s box Xb %6.2f..%6.2f Yb %5.2f..%5.2f" % (p.id, p.pl["module"], p.side, p.rot, p.mirror, p.box[0], p.box[2], p.box[1], p.box[3]))
            for q in p.ports:
                print("      (%6.2f, %5.2f) %s A  %s" % (q["bx"], q["by"], q["current_A"], q["net"][:70]))
    wi = L.get("screws_if_allowed_in_module_routing_room")
    if wi:
        tparts = [(p_.id, q) for p_ in P.values() if p_.side == "top" for q in p_.parts]
        clr = min(pt_rect(s_["xb"], s_["yb"], q["r"]) for s_ in wi for i_, q in tparts)
        far2, wh2 = 0.0, None
        yy = 0.0
        while yy <= H + 1e-9:
            xx = 0.0
            while xx <= W + 1e-9:
                d_ = min(math.hypot(xx - s_["xb"], yy - s_["yb"]) for s_ in wi)
                if d_ > far2:
                    far2, wh2 = d_, (xx, yy)
                xx += 1.0
            yy += 1.0 if yy + 1.0 <= H or yy >= H else H - yy
        ins = [s_ for s_ in wi if s_.get("inside") not in (None, "free board")]
        print("WHAT-IF, not part of the verdict: %d screws, %d of them inside a module's box in its routing room (%s): nearest part courtyard %.2f mm from a screw centre (keep-out radius %.2f), "
              "furthest board point %.1f mm from a screw at (Xb %.0f, Yb %.0f) (limit %.0f); %.0f mm2 of routing room given up"
              % (len(wi), len(ins), ", ".join(sorted({s_["inside"] for s_ in ins})), clr, SCREW_KEEP / 2, far2, wh2[0], wh2[1], SCREW_REACH, len(ins) * math.pi * (SCREW_KEEP / 2) ** 2))
    for nl in L.get("no_lead", []):
        print("NO LEAD: %s (%s / %s), %.0f mm2 of board" % (nl["what"], nl["module"], nl["ref"], nl.get("area_mm2", 0)))
    for u_ in L.get("unplaced", []):
        print("UNPLACED: %s: %s" % (u_["module"], u_["why"]))
    print("RESULT %s: %s" % (L.get("option", "?"), "PASS" if ok else "FAIL (%s)" % ", ".join(n for n, o, d in res if not o)))
    draw(path, L, P, reserved, boxes, th, ok)
    return ok, dict(option=L.get("option"), H=H, fill=100 * top_a / area, fill_c=100 * (top_a + cor_a) / area, ok=ok,
                    fails=[n for n, o, d in res if not o], paths=paths, under=[p.id for p in under], far=far)


COL = {"b01": "#f2b8b8", "b10": "#f2c9a8", "b12": "#f2b8d0", "b03": "#e0c8f0", "b04": "#f7e7a6", "b02": "#f4d9a0", "b07": "#cfe8c4",
       "b08": "#b8d4f2", "b13": "#d8d8d8", "b15": "#cfe8c4", "con": "#c9c9c9", "ui_": "#bfe3e0"}
NETCOL = {"PV": "#d97706", "VBAT": "#7c3aed", "BATA": "#7c3aed", "BAT_": "#b91c1c", "PORT": "#b91c1c", "VLOA": "#0369a1", "SL_V": "#0369a1",
          "SL_O": "#be185d", "5V_P": "#15803d", "SP1_": "#525252", "SP2_": "#525252"}


def draw(path, L, P, reserved, boxes, th, ok):
    H, W = L["board"]["h"], L["board"]["w"]
    S, M = 8.0, 60.0
    below = 30.0   # mm drawn below the lower edge for the plug-room stretches
    wpx, hpx = W * S + 2 * M, (H + below) * S + 2 * M + 40
    X = lambda xb: M + (W - xb) * S          # seen from the part side: Xb 0 at the right
    Y = lambda yb: M + 40 + (H - yb) * S
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" viewBox="0 0 %.0f %.0f" font-family="Helvetica, Arial, sans-serif">' % (wpx, hpx, wpx, hpx),
         '<defs><pattern id="h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#999" stroke-width="1.2"/></pattern>'
         '<pattern id="b" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="7" stroke="#c7a" stroke-width="1"/></pattern></defs>',
         '<rect width="100%" height="100%" fill="#fafafa"/>']

    def R(r, **kw):
        st = " ".join('%s="%s"' % (k.replace("_", "-"), v) for k, v in kw.items())
        return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>' % (X(r[2]), Y(r[3]), (r[2] - r[0]) * S, (r[3] - r[1]) * S, st)

    def T(xb, yb, s, size=11, fill="#111", anchor="middle", rot=0):
        tr = ' transform="rotate(%d %.1f %.1f)"' % (rot, X(xb), Y(yb)) if rot else ""
        return '<text x="%.1f" y="%.1f" font-size="%d" fill="%s" text-anchor="%s"%s>%s</text>' % (X(xb), Y(yb), size, fill, anchor, tr, s.replace("&", "and").replace("<", ""))

    o.append('<text x="%.0f" y="28" font-size="20">Option %s: %s. Board %.1f x %.1f mm, seen from the part side (Xb 0 at the right). %s</text>' % (
        M, L.get("option", ""), L.get("title", ""), W, H, "CHECK PASS" if ok else "CHECK FAIL"))
    o.append('<text x="%.0f" y="50" font-size="13" fill="#444">solid = top side, dashed blue = under the board, hatched pink = rail bands (no underside parts), grey hatch = lid-screw boss, '
             'red outline = pedestal 9.0 mm, coloured strips = bus corridors, red squares = parts over 9.0 mm, + = screw, o = rest</text>')
    o.append(R((0, 0, W, H), fill="#ffffff", stroke="#111", stroke_width=2))
    if H > DEPTH_NOW:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#888" stroke-dasharray="8 5"/>' % (X(0), Y(DEPTH_NOW), X(W), Y(DEPTH_NOW)))
        o.append(T(W - 1, DEPTH_NOW + 0.4, "today's top edge Yb 66.5", 10, "#666", "start"))
    if H > DEPTH_MAX:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c00" stroke-width="2" stroke-dasharray="8 5"/>' % (X(0), Y(DEPTH_MAX), X(W), Y(DEPTH_MAX)))
        o.append(T(W - 1, DEPTH_MAX + 0.4, "hard limit Yb 90", 10, "#c00", "start"))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#99c" stroke-dasharray="3 4"/>' % (X(0), Y(UNDER_YB_MAX), X(W), Y(UNDER_YB_MAX)))
    # stretches
    for n, a, b in STRETCHES:
        o.append(R((a, -below + 12, b, -0.3), fill="#eef3ee" if "no plug" not in n else "#f3e6e6", stroke="#aaa"))
        o.append(T((a + b) / 2, -below + 14, n, 10, "#555"))
    o.append(R((PI_POST[0] - 8.5, -below + 0.5, PI_POST[0] + 8.5, -below + 11), fill="#ddd", stroke="#777"))
    o.append(T(PI_POST[0], -below + 5, "Pi post (Yb -27.5)", 9, "#444"))
    # bands
    a0, b0, a1, b1 = BAND_R
    ym = min(BAND_Y1, H)
    for mir in (False, True):
        pts = [(a0, 0), (b0, 0), (b0 + (b1 - b0 + a1 - a0 - (a1 - a0)) * 0 + (b1 - b0) * ym / BAND_Y1, ym), (a0 + (a1 - a0) * ym / BAND_Y1, ym)]
        if mir:
            pts = [(174 - x, y) for x, y in pts]
        o.append('<polygon points="%s" fill="url(#b)" stroke="#c7a" stroke-width="0.8"/>' % " ".join("%.1f,%.1f" % (X(x), Y(y)) for x, y in pts))
    for a, b in [tuple(x) for x in L.get("bosses", BOSSES)]:
        o.append(R((a, H - BOSS_DEPTH, b, H), fill="url(#h)", stroke="#777"))
    # corridors
    for c in L.get("corridors", []):
        col = NETCOL.get(c["id"][:4], NETCOL.get(c["id"][:2], "#444"))
        for r in c["rects"]:
            o.append(R((r["xb0"], r["yb0"], r["xb1"], r["yb1"]), fill=col, fill_opacity=0.45 if c.get("layer", "top") == "top" else 0.15, stroke=col,
                       stroke_width=1, stroke_dasharray="" if c.get("layer", "top") == "top" else "4 3"))
        r = c["rects"][len(c["rects"]) // 2]
        o.append(T((r["xb0"] + r["xb1"]) / 2, (r["yb0"] + r["yb1"]) / 2 - 0.5, c["id"], 8, "#000"))
    # modules
    for p in sorted(P.values(), key=lambda p: p.side == "top"):
        col = COL.get(p.pl["module"][:3], "#eee")
        if p.side == "top":
            o.append(R(p.box, fill=col, fill_opacity=0.55, stroke="#333", stroke_width=1.2))
        else:
            o.append(R(p.box, fill="#dbeafe", fill_opacity=0.35, stroke="#1d4ed8", stroke_width=1.6, stroke_dasharray="7 4"))
        for q in p.parts:
            big = (q["r"][2] - q["r"][0]) * (q["r"][3] - q["r"][1]) > 20
            if q["h"] > TALL:
                o.append(R(q["r"], fill="#e2696b", stroke="#900", stroke_width=0.8))
            elif big and p.side == "top":
                o.append(R(q["r"], fill="none", stroke="#666", stroke_width=0.5))
            if big:
                o.append(T(q["cx"], q["cy"] - 0.4, q["ref"], 7, "#333"))
        bx = p.box
        lab = "%s%s" % (p.id, " (under)" if p.side == "bottom" else "")
        tall_box = (bx[3] - bx[1]) > 1.6 * (bx[2] - bx[0])
        o.append(T((bx[0] + bx[2]) / 2, bx[3] - 1.6 if not tall_box else (bx[1] + bx[3]) / 2, lab, 11, "#1d4ed8" if p.side == "bottom" else "#000", rot=-90 if tall_box and (bx[2] - bx[0]) < 9 else 0))
        for q in p.ports:
            if q["current_A"] and q["current_A"] >= 2:
                o.append('<circle cx="%.1f" cy="%.1f" r="3" fill="#0b57a4"/>' % (X(q["bx"]), Y(q["by"])))
    for r in reserved:
        o.append(R((r["xb0"], r["yb0"], r["xb1"], r["yb1"]), fill="#fff7cc", stroke="#a16207", stroke_width=1))
        o.append(T((r["xb0"] + r["xb1"]) / 2, (r["yb0"] + r["yb1"]) / 2 - 0.4, r["id"], 8, "#713f12"))
    for ped in (L.get("pedestals") or ([L["pedestal"]] if L.get("pedestal") else [])):
        o.append(R((ped["xb0"], ped["yb0"], ped["xb1"], ped["yb1"]), fill="none", stroke="#dc2626", stroke_width=2.5, stroke_dasharray="10 4"))
        o.append(T(ped["xb1"] - 1, ped["yb1"] - 2, "pedestal 9.0 mm", 11, "#dc2626", "start"))
    for p in P.values():
        for k in p.keep:
            if SLIDE in k["what"]:
                o.append(R(k["r"], fill="none", stroke="#0e7490", stroke_width=1.5, stroke_dasharray="3 3"))
                o.append(T((k["r"][0] + k["r"][2]) / 2, (k["r"][1] + k["r"][3]) / 2, "coin cell path", 8, "#0e7490"))
    for s in L.get("screws", []):
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" fill-opacity="0.7" stroke="#111" stroke-width="1.5"/>' % (X(s["xb"]), Y(s["yb"]), SCREW_KEEP / 2 * S))
        o.append('<path d="M%.1f %.1f h16 M%.1f %.1f v16" stroke="#111" stroke-width="1.5"/>' % (X(s["xb"]) - 8, Y(s["yb"]), X(s["xb"]), Y(s["yb"]) - 8))
        o.append(T(s["xb"], s["yb"] + 3.6, s["id"], 9))
    for r in L.get("rests", []):
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#047857" stroke-width="2"/>' % (X(r["xb"]), Y(r["yb"]), REST_D / 2 * S))
        o.append(T(r["xb"], r["yb"] - 0.4, r["id"], 7, "#047857"))
    for ld in L.get("leads", []):
        sx, sy = ld["start"]
        xx = min(max(sx, -5), W + 5)
        o.append('<circle cx="%.1f" cy="%.1f" r="5" fill="#f59e0b"/>' % (X(xx), Y(sy)))
        o.append(T(xx, sy + 1.2, ld["what"], 9, "#92400e", "end" if sx < 0 else "start"))
    for x in range(0, int(W) + 1, 10):
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111"/>' % (X(x), Y(H), X(x), Y(H) - 6))
        o.append(T(x, H + 1.2, "%d" % x, 9, "#444"))
    for y in range(0, int(H) + 1, 10):
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111"/>' % (X(0), Y(y), X(0) + 6, Y(y)))
        o.append(T(-1.2, y - 0.4, "%d" % y, 9, "#444", "start"))
    o.append("</svg>")
    os.makedirs(OUT, exist_ok=True)
    name = os.path.join(OUT, "floorplan_%s.svg" % L.get("option", os.path.basename(path)[7:-5]))
    open(name, "w").write("\n".join(o))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    show = "--ports" in sys.argv
    files = args or [f for f in sorted(glob.glob(os.path.join(ROOT, "state", "placement", "layout_*.json"))) if not json.load(open(f)).get("superseded")]
    if not files:
        print("no layout files")
        return 1
    mods = load_modules()
    rows = []
    for f in files:
        ok, row = check(f, mods, show)
        rows.append(row)
    print("=" * 100)
    print("%-7s %-12s %-18s %-6s %-34s %s" % ("option", "board", "fill (boxes/+bus)", "check", "under the board", "longest bus"))
    for r in rows:
        lp = max(r["paths"], key=lambda p: p[4]) if r["paths"] else None
        print("%-7s %-12s %5.1f %% / %5.1f %%    %-6s %-34s %s" % (
            r["option"], "174 x %.1f" % r["H"], r["fill"], r["fill_c"], "PASS" if r["ok"] else "FAIL", ", ".join(r["under"]) or "nothing",
            "%s %.0f mm" % (lp[0], lp[4]) if lp else "-"))
    return 0 if all(r["ok"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
