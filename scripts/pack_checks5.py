#!/usr/bin/env python3
"""Fifth-round checks of a module packing (called by scripts/floorplan_pack.py). Files only, no KiCad.

Written after CRITIC 2026-11-30_layout_R4 finding H4: the checker owns every limit, exemption and test path. Nothing here is read from the
layout file except geometry (where things stand and where copper runs). What the layout may state and what is then VERIFIED here:
  corridors[].carries   nets a lane carries (width and reach are tested)
  via_fields[]          rectangles reserved for layer-change vias (size, clearance and attachment are tested)
  lid_steps[]           stepped lid blocks (heights, pads and what stands under each step are tested)
Checks added (name in the output):
  flow        power chains DERIVED from the pad nets (series parts between power nets), from the connector pin to the connector pin,
              following the drawn corridors; running back is counted along Xb AND along Yb
  leads       lead start points and limits fixed here; every exception is listed here with its reason and printed as an exception
  fields      every layer change of 1 A or more has a via field of the right size; every ground return ends on a through-hole pin or a ground field
  under bus   no bus on an inner or the bottom layer under a foreign exposed pad / FET / controller / sensitive analogue pad; no inner-2 copper under the Pi buck
  quiet lanes sense, NTC, reference and USB lanes away from switch-node pads and inductor bodies
  spacing     corridors of different nets 0.15 mm apart on a layer; copper 0.5 mm from every screw hole
  shared nets every net that joins two or more modules has a corridor, a lane that carries it, or a path in the channel-capacity routing;
              nets of the listed kinds (I2C, charger control, NTC, sense, USB, references) MUST have a lane
  channels    channel capacity: all other inter-module nets routed over a 2 mm grid on top / inner 2 / bottom at 0.15 / 0.15 mm
  metal       PV-voltage pads away from screw heads and rests; through-hole tails in the rail bands; Pi harness plug room against the Pi post
  posts       no rest or screw post in or within 0.5 mm of an under-board module box
  lid steps   stepped lid blocks: FETs wholly under the 2.0 mm step, nothing taller than its step allows, clear of pedestals, bosses, screws
"""
import glob
import heapq
import itertools
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- limits. Source named at each; "MY figure" = no repo file gives it
DOUBLE_BACK = 15.0       # MY figure of the third round, unchanged; applied per axis since the fifth round (was Xb only)
CHAINS = [               # (name, source part, source net, load part, load net): mega prompt 19.1 "PV connector -> ... -> output connectors"
    ("PV to battery A", "J201", "PV_CONN_P", "J301", "BATA_P"),
    ("battery A to dock R", "J301", "BATA_P", "J401", "P1_PORT"),
    ("battery A to dock L", "J301", "BATA_P", "J431", "P2_PORT"),
    ("battery A to Starlink", "J301", "BATA_P", "J1201", "SL_OUT"),
    ("battery A to the Pi", "J301", "BATA_P", "J1001", "+5V_PI"),
]
CHAINS_2PACK = [         # round 7: the second pack of battery A (J321, PROVISIONAL, state/calcs/two_pack_a.md section 6); tested only when J321 is placed
    ("PV to battery A2", "J201", "PV_CONN_P", "J321", "BATA2_P"),
    ("battery A2 to dock R", "J321", "BATA2_P", "J401", "P1_PORT"),
    ("battery A2 to dock L", "J321", "BATA2_P", "J431", "P2_PORT"),
    ("battery A2 to Starlink", "J321", "BATA2_P", "J1201", "SL_OUT"),
    ("battery A2 to the Pi", "J321", "BATA2_P", "J1001", "+5V_PI"),
]
CHAIN_SKIP = {("JP1201", "SL_VIN")}   # selector link positions that are not the normal path: JP1201 pad 3 (SL_VIN) is the boost BYPASS position (B12_starlink.yaml, JP1201)
CHAIN_GAP = 12.0         # MY figure: a corridor end further than this from the part it should join is reported as "not joined"
# ---- round 11: the electrical test that replaces the geometric run-back test as the FAIL condition of `flow` (PACKING.md R11.3, limit-change table).
# The geometric figure DOUBLE_BACK (15 mm) had no source; review 2026-11-30_layout_U2b L5 judged the long runs it flags "acceptable electrically". It is still
# computed and printed, as a WARNING. What fails now: a chain whose drawn copper drops or loses more than its budget.
# Budget of a bus = the copper of the connectivity plan's own length target (PACKING.md R10.1, table lines 18 to 30) at the width state/calcs/trace_widths.md
# asks for its design current (table lines 7 to 16; the same figures as floorplan_pack.REQUIRED), 1 oz outer copper, 20 C. Budget of a chain = the sum over
# its buses. The Pi rail has its own figure: state/calcs/pi_rail.md line 45, board copper 2 mohm max EACH WAY (bus and return tested separately).
# state/calcs/battery_side.md line 206 gives NO figure for board copper ("NOT FOUND: no layout yet"); the drawn copper of the battery chains is printed against
# its line 208 (10.8 to 34.9 mohm on the board without copper).
FLOW_LEN = {"PV_CONN_P": 15.0, "PV_POS": 30.0, "VBAT_SYS": 30.0, "BATA": 20.0, "BATA2": 20.0, "BANK_A1": 30.0, "BANK_A2": 30.0, "BAT_BANK_P1": 40.0, "BAT_BANK_P2": 40.0,
            "PORT1": 15.0, "PORT2": 15.0, "VLOAD_SL": 40.0, "SL_VIN": 15.0, "SL_OUT": 30.0, "VLOAD_PI": 60.0}      # mm, PACKING.md R10.1 "Length target"
FLOW_NEED = {"BANK_A1": (2.9, 7.0), "BANK_A2": (2.9, 7.0), "BATA2": (2.9, 7.0)}      # (width mm, A) where floorplan_pack.REQUIRED has no row: trace_widths.md line 8 (battery A lead to hub)
FLOW_SL_DIRECT = 30.0    # mm added to SL_VIN's length target when the boost is out of scope (D-022): the switch output then also covers the plan's boost-to-header run
PI_RAIL_MOHM = 2.0       # state/calcs/pi_rail.md line 45: "Board copper ASSUMED 1 typ / 2 max mohm each way"
CHAIN_BUSES = {          # buses in series along each chain (the copper inside a module is the module's own and is not counted here)
    "PV to battery A": ["PV_CONN_P", "PV_POS", "VBAT_SYS", "BANK_A1", "BATA"], "battery A to dock R": ["BATA", "BANK_A1", "BAT_BANK_P1", "PORT1"],
    "battery A to dock L": ["BATA", "BANK_A1", "BAT_BANK_P2", "PORT2"], "battery A to Starlink": ["BATA", "BANK_A1", "VLOAD_SL", "SL_VIN", "SL_OUT"],
    "battery A to the Pi": ["BATA", "BANK_A1", "VLOAD_PI", "5V_PI"]}
A2_SUB = {"BATA": "BATA2", "BANK_A1": "BANK_A2"}      # the second pack's chains: the same buses with its own lead and bank strip (its nets are PROVISIONAL and not in the intent, so its chain cannot be derived from the pad nets)
RHO_CU, T_OUTER, T_INNER = 1.72e-8, 35e-6, 15.2e-6   # as scripts/floorplan_pack.py (RHO, T_OUT, T_IN)
LEAD_MAX = 40.0          # MY figure of the third round, unchanged: header centre to where the lead arrives
LEAD_RULES = {           # header: (what, where the lead arrives, exception limit or None, reason of the exception)
    "J1401": ("AudioMoth M8 lead", ("point", 195.0, 27.0), None, ""),                       # CAD_SYNC exchanges 19 to 21: left wall, Yb 27
    "J1701": ("panel button lead", ("point", 195.0, 54.0), None, ""),                       # same: left wall, Yb 54
    "J1402": ("Pi-USB cable to the AudioMoth port", ("point", 110.0, 0.0), 80.0,
              "internal cable from the Pi's USB sockets (Xb 98.5 to 120 below the lower edge, envelope v3), not a field lead; 80 mm is the third round's figure"),
    "J402": ("wing R NTC pair (with the dock R lead)", ("plug", "J401"), None, ""),         # the pair arrives with the dock lead at the PLUG (lower edge), not at the back of the header
    "J432": ("wing L NTC pair (with the dock L lead)", ("plug", "J431"), None, ""),
    "J101": ("pack-A NTC pair (with the battery leads)", ("plug", "J301"), None, ""),
    "J102": ("pack-A2 NTC pair (with the second pack's leads; PROVISIONAL header)", ("plug", "J321"), None, ""),   # round 7: same rule, same 40 mm
}
VIA_A = 1.0              # A per 0.3 mm via: state/calcs/trace_widths.md "at least one 0.3 mm via per ampere" (rule until the plating figure is on disk: ASSUMPTION)
VIA_DRILL, VIA_PAD = 0.3, 0.6   # mega prompt 5.6: vias 0.3 / 0.6 mm default
VIA_PITCH = 1.0          # MY figure: 0.6 mm pad + 0.4 mm between pads
FIELD_NEAR = 3.0         # MY figure: a via field this close to the corridor end / the pad it serves
FIELD_AMPS = 1.0         # layer changes below this are single vias, no field asked
EP_MIN = 2.0             # mm2, MY figure: an SMD pad of a U or Q part this large is an exposed pad / tab (thermal-via field)
BUS_AMPS = 1.0           # a corridor of this current or more is a bus for the "under" rules
CTRL_PADS = 8            # a U part with this many pads or more is a controller
SWITCH_PAD_GAP = 2.0     # quiet lane to a switch-node pad, plan view (the Kelvin-lane figure of scripts/cluster_check.py, third round)
TRACK, SPACE = 0.15, 0.15   # mega prompt 5.6: signal track / space >= 0.15 mm (JLC minimum 0.09, section 2.1; state/TOOLS.md: template net class Default 0.15)
HOLE_R, HOLE_CLR = 1.6, 0.5  # M3 clearance hole 3.2 mm (ASSUMPTION, as scripts/floorplan_gen.py round 4) + 0.5 mm copper to an edge (mega prompt 5.6)
HV_V, HV_METAL = 30.0, 3.0   # PV-voltage pad to enclosure metal (screw head, rest): the working creepage figure of round 3 (SPEC: creepage UNSET)
SCREW_HEAD_R, REST_R = 3.25, 2.0
BAND_CLEAR, BOARD_T = 3.5, 1.6   # rail bands: 3.5 mm clear under the board (CAD_SYNC exchange 22); board 1.6 mm (JLC04161H-7628, state/TOOLS.md)
TAIL = {"MINIFIT": 3.6 + 0.76,   # connectors.md line 130: Mini-Fit tail 3.6 +/-0.76 below the seating plane
        "MICROFIT": 3.18 + 0.25}  # round 9: Micro-Fit 3.0 right-angle header, tail 3.18 below the seating plane, 2-place tolerance +/-0.25 (Molex SD-43045-001 rev H1 sheet 1,
                                  # refs/datasheets/molex_sd-43045_microfit_ra_header.pdf; connectors.md Micro-Fit table). Other through-hole kinds (jumper header, USB-C legs, test loops, fuse holder): NOT ON FILE
TAIL["JSTVH"] = TAIL["MINIFIT"]      # round 36: the JST VH tail length is not on file; the Mini-Fit figure (ASSUMED), as before when J1201 carried the MINIFIT_2 label
UNDER_HAZ_GAP = 1.0      # MY figure (round 9): an under-board module box this close, in plan view, to a switch-node pad, an inductor body or a hot loop on the other side counts as "under" it
LEADPAD_GAP = 0.5        # the underside-box-to-joint figure of round 3, applied to the soldered dock-lead pads (they are through-hole joints that are not parts)
DOCK_LEAD_MAX = 40.0     # coordinator, round 9 (CAD_SYNC exchange 40): dock lead "about 40 mm or less in both shell variants", straight line from the carrier to the header face / the + pad
TAIL_MARGIN = 0.5        # MY figure (the underside-box-to-joint figure of round 3)
PI_POST = (62.5, -27.5, 17.0)   # aluminium post on the Pi's processor, 17 x 17 (coordinator 30 Nov; CRITIC M7)
PI_PLUG_ROOM = 7.65 + 19.1      # connectors.md line 346: in front of the 14-circuit Micro-Fit header's face
CONN_FACE = 0.5          # state/placement/modlib.py: mating face 0.5 mm behind the courtyard front line
PIBUCK_CU = 15.0         # thermal.md section 5 priority 7 / tps56837.md item 14
VENT = (174.0, 51.5)     # refs/pcb_envelope_v3 leads_start.vent: left wall, Yb 51.5
SHT_VENT_MAX, SHT_HOT_MIN, SHT_BUS_MIN, SHT_BUS_A = 30.0, 25.0, 10.0, 5.0   # first two: round 3 (MY figures); bus distance and current: MY figures, new (CRITIC M9)
LANE_KINDS = [           # nets that must have a named lane (coordinator, fifth round), by intent class or name
    ("class", "analog-sense", "sense / reference / NTC line"), ("class", "diff-pair", "differential pair"),
    ("name", r"^I2C_|_SDA$|_SCL$|_ID_SD$|_ID_SC$", "I2C bus"), ("name", r"^CHG_", "charger control line"), ("name", r"NTC|_TS$", "NTC line"),
    ("name", r"^PS_V", "port threshold reference"), ("name", r"XIN|XOUT", "crystal")]
LANE_REACH = 1.0         # a lane must come this close to the box of every module that has a pad of a net it carries
GRID, FINE = 2.0, 0.5    # channel grid and the raster under it, mm
MOD_SHARE = 0.5          # MY figure: inside a module's own box half of the free gaps between parts is left for nets passing through or leaving
LID_STEP = dict(fet_clear=2.0, cap_clear=3.5, pad_min=0.5, pad_max=1.5, ped_gap=0.5, boss_gap=3.0, post_gap=3.0)
# coordinator, fifth round: ONE machined block per FET pair, 2.0 mm above the board over the FETs and 3.5 mm over the 2 mm ceramics beside them
# (thermal.md section 4.3 column "B-step"). pad_min / pad_max: MY figures for a gap pad that is compressible and still a short path.
PED_PAD = (0.8, 1.3)     # inductor pad thickness wanted: thermal.md assumes 1.0 mm (1.0 to 1.3); 0.8 = MY lower figure for tolerance take-up

_INT = {}


def intent():
    if not _INT:
        import yaml
        nets = {}
        for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "*.yaml"))):
            d = yaml.safe_load(open(f)) or {}
            for sec in ("nets", "shared"):
                for n, v in (d.get(sec) or {}).items():
                    e = nets.setdefault(n, {})
                    for k in ("class", "v", "i"):
                        if isinstance(v, dict) and v.get(k) is not None and (k not in e or sec == "shared"):
                            e[k] = v[k]
        _INT.update(nets)
    return _INT


def ncls(net):
    return (intent().get(net) or {}).get("class") or "signal"


def is_power(net):
    e = intent().get(net) or {}
    return net != "GND" and str(e.get("class", "")).startswith("power") and (e.get("i") is None or float(e["i"]) >= 1.0)


def ov(a, b, eps=1e-6):
    return min(a[2], b[2]) - max(a[0], b[0]) > eps and min(a[3], b[3]) - max(a[1], b[1]) > eps


def gap(a, b):
    return math.hypot(max(a[0] - b[2], b[0] - a[2], 0.0), max(a[1] - b[3], b[1] - a[3], 0.0))


def pt_rect(x, y, r):
    return math.hypot(max(r[0] - x, 0, x - r[2]), max(r[1] - y, 0, y - r[3]))


def area(r):
    return (r[2] - r[0]) * (r[3] - r[1])


def infl(r, d):
    return (r[0] - d, r[1] - d, r[2] + d, r[3] + d)


def rr(r):
    return (r["xb0"], r["yb0"], r["xb1"], r["yb1"])


def exposed_pads(q):
    """Exposed pads / tabs of an IC or FET: SMD pads of EP_MIN mm2 or more on a U or Q part (found from the footprint pads, no typed package list)."""
    if not re.match(r"[UQ]\d", q["ref"]):
        return []
    return [d for d in q["pads"] if not d["th"] and area(d["r"]) >= EP_MIN]


def is_controller(q):
    return q["ref"].startswith("U") and len(q["pads"]) >= CTRL_PADS


def is_fet(q):
    return q["ref"].startswith("Q") and bool(exposed_pads(q))


def clayer(c):
    return {"inner": "inner2"}.get(c.get("layer", "top"), c.get("layer", "top"))


def cnet(c):
    return c.get("net", c["id"])


def centre_line(c):
    """Polyline along the middle of a corridor, bends at the crossing of the centre lines."""
    rs = [rr(r) for r in c["rects"]]
    fl = [r["flow"] for r in c["rects"]]
    mid = [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) for r in rs]

    def ends(k):
        r = rs[k]
        return [(r[0], mid[k][1]), (r[2], mid[k][1])] if fl[k] == "x" else [(mid[k][0], r[1]), (mid[k][0], r[3])]
    if len(rs) == 1:
        return ends(0)
    joints = []
    for k in range(len(rs) - 1):
        if fl[k] != fl[k + 1]:
            joints.append((mid[k + 1][0], mid[k][1]) if fl[k] == "x" else (mid[k][0], mid[k + 1][1]))
        else:
            a, b = rs[k], rs[k + 1]
            joints.append(((max(a[0], b[0]) + min(a[2], b[2])) / 2, (max(a[1], b[1]) + min(a[3], b[3])) / 2))
    first = max(ends(0), key=lambda p: math.hypot(p[0] - joints[0][0], p[1] - joints[0][1]))
    last = max(ends(len(rs) - 1), key=lambda p: math.hypot(p[0] - joints[-1][0], p[1] - joints[-1][1]))
    return [first] + joints + [last]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def plen(pts):
    return sum(dist(a, b) for a, b in zip(pts, pts[1:]))


class Ctx:
    def __init__(self, L, P, W, H, O=None):
        import outline
        self.L, self.P, self.W, self.H = L, P, W, H
        self.O = O or outline.load(L)
        self.cor = L.get("corridors", [])
        self.screws, self.rests = L.get("screws", []), L.get("rests", [])
        self.parts = [(p, q) for p in P.values() for q in p.parts]
        self.pads = [(p, q, d) for p, q in self.parts for d in q["pads"]]
        self.byref = {q["ref"]: (p, q) for p, q in self.parts}
        self.fields = L.get("via_fields", [])
        self.netmods = {}
        for p, q, d in self.pads:
            if d["net"] and d["net"] != "GND":
                self.netmods.setdefault(d["net"], {}).setdefault(p.id, []).append((q, d))
        # switch nodes: a power net on an inductor pad that has at most one capacitor pad on the board (rails have their bulk capacitors)
        capn = {}
        for p, q, d in self.pads:
            if q["ref"].startswith("C"):
                capn[d["net"]] = capn.get(d["net"], 0) + 1
        self.switch_nets = sorted({d["net"] for p, q, d in self.pads if re.match(r"L\d", q["ref"]) and d["net"] != "GND" and capn.get(d["net"], 0) <= 1 and not q["kind"].startswith("LINK")})
        self.inductors = [(p, q) for p, q in self.parts if re.match(r"L\d", q["ref"]) and q["kind"].startswith("L")]


# ---------------------------------------------------------------- flow
def derive_chain(X, sref, snet, dref, dnet):
    """Series path from net snet to net dnet through parts that join two power nets (fewest parts, then shortest)."""
    adj = {}
    for p, q in X.parts:
        if re.match(r"(C|J|TP)\d", q["ref"]):      # capacitors, connectors and test pads are not series parts (links JPnnn are)
            continue
        pn = sorted({d["net"] for d in q["pads"] if d["net"] and is_power(d["net"])})
        if q["kind"].startswith("LINK3") and len(pn) == 3:      # three-pad selector link: the middle pad is the common one; the two outer pads are never joined to each other
            ds = sorted((d for d in q["pads"] if d["net"] in pn), key=lambda d: (d["x"], d["y"]))
            mid_net = ds[len(ds) // 2]["net"]
            for o in pn:
                if o != mid_net and (q["ref"], o) not in CHAIN_SKIP:
                    adj.setdefault(o, []).append((mid_net, p, q))
                    adj.setdefault(mid_net, []).append((o, p, q))
            continue
        if len(pn) != 2:
            continue
        if q["ref"].startswith("U") and not any(sum(1 for d in q["pads"] if d["net"] == n_) >= 2 or any(d["net"] == n_ and area(d["r"]) >= EP_MIN for d in q["pads"]) for n_ in pn):
            continue      # a controller that only senses two power nets is not in the path; an IC with its own switch has several pins or a tab on each
        for a in pn:
            for b in pn:
                if a != b:
                    adj.setdefault(a, []).append((b, p, q))
    best, pq, n = {snet: 0.0}, [(0.0, 0, snet, [])], 0
    while pq:
        c, _, net, path = heapq.heappop(pq)
        if net == dnet:
            return path
        if c > best.get(net, 1e18) + 1e-9:
            continue
        for b, p, q in adj.get(net, []):
            prev = path[-1][1] if path else None
            step = 1000.0 + (dist((prev["cx"], prev["cy"]), (q["cx"], q["cy"])) if prev else 0.0)
            if c + step < best.get(b, 1e18):
                best[b] = c + step
                n += 1
                heapq.heappush(pq, (c + step, n, b, path + [(p, q, net, b)]))
    return None


def pad_pt(q, net):
    ds = [d for d in q["pads"] if d["net"] == net]
    return (sum(d["x"] for d in ds) / len(ds), sum(d["y"] for d in ds) / len(ds)) if ds else (q["cx"], q["cy"])


def corridor_path(X, net, a, b):
    """Best ordered run of up to three corridors of `net` from point a to point b: (points, loose mm, ids). None if the net has no corridor."""
    cs = [c for c in X.cor if cnet(c) == net]
    if not cs:
        return None
    lines = {c["id"]: centre_line(c) for c in cs}
    best = None
    for n in range(1, min(3, len(cs)) + 1):
        for seq in itertools.permutations(cs, n):
            for flips in itertools.product((0, 1), repeat=n):
                pts, loose, cur = [], 0.0, a
                for c, f in zip(seq, flips):
                    ln = lines[c["id"]][::-1] if f else lines[c["id"]]
                    loose += dist(cur, ln[0])
                    pts += ln
                    cur = ln[-1]
                loose += dist(cur, b)
                if best is None or loose < best[1] - 1e-9:
                    best = (pts, loose, [c["id"] for c in seq])
    return best


def check_flow(X):
    bad, rows, warn = [], [], []
    import floorplan_pack as _fp
    no_boost = _fp.BOOST_MOD in set(X.L.get("dropped", []))      # read from the layout: this module may be loaded beside a second copy of floorplan_pack (run as a script)
    alias = {"SL_OUT": "SL_VIN"} if no_boost else {}
    for name, sref, snet, dref, dnet in CHAINS + (CHAINS_2PACK if "J321" in X.byref else []):
        dnet = alias.get(dnet, dnet)      # round 11 (D-022): without the boost the Starlink header is on the switch output net
        if sref not in X.byref or dref not in X.byref:
            if dref not in X.byref and sref in X.byref:
                rows.append("%s: %s is not placed (dropped scope), chain not tested" % (name, dref))
            else:
                bad.append("chain '%s': %s is not placed" % (name, sref if sref not in X.byref else dref))      # stays a FAIL: a chain without its source cannot be tested at all
            continue
        path = derive_chain(X, sref, snet, dref, dnet)
        if path is None:
            warn.append("chain '%s': no series path from %s to %s in the placed pad nets (geometry not followed; the electrical test below uses the chain's bus list)" % (name, snet, dnet))
            continue
        pts = [pad_pt(X.byref[sref][1], snet)]
        prev_mod, used, notes = X.byref[sref][0].id, [], []
        hops = [(p, q, a, b) for p, q, a, b in path] + [(X.byref[dref][0], X.byref[dref][1], dnet, None)]
        for p, q, a, b in hops:
            tgt = pad_pt(q, a)
            if p.id != prev_mod:
                cp = corridor_path(X, a, pts[-1], tgt)
                if cp is None:
                    notes.append("no corridor of %s between %s and %s" % (a, prev_mod, p.id))
                else:
                    open_ = pt_rect(cp[0][0][0], cp[0][0][1], X.P[prev_mod].box) + pt_rect(cp[0][-1][0], cp[0][-1][1], p.box)
                    if open_ > CHAIN_GAP:
                        notes.append("corridor(s) %s of %s end %.0f mm short of the boxes of %s and %s" % ("+".join(cp[2]), a, open_, prev_mod, p.id))
                    pts += cp[0]
                    used += cp[2]
            pts.append(tgt)
            if b is not None:
                pts.append(pad_pt(q, b))
            prev_mod = p.id
        bx = (sum(abs(v[0] - u[0]) for u, v in zip(pts, pts[1:])) - abs(pts[-1][0] - pts[0][0])) / 2
        by = (sum(abs(v[1] - u[1]) for u, v in zip(pts, pts[1:])) - abs(pts[-1][1] - pts[0][1])) / 2
        rows.append("%s: %s. Path %.0f mm, straight %.0f mm; runs back %.0f mm along Xb, %.0f mm along Yb. Buses: %s" % (
            name, " > ".join([sref] + [q["ref"] for p, q, a, b in path] + [dref]), plen(pts), dist(pts[0], pts[-1]), bx, by, ", ".join(used) or "none"))
        for n_ in notes:
            warn.append("chain '%s': %s" % (name, n_))
        if bx > DOUBLE_BACK or by > DOUBLE_BACK:
            warn.append("chain '%s' runs back %.0f mm along Xb and %.0f mm along Yb (the third round's figure is %.0f on each)" % (name, bx, by, DOUBLE_BACK))
    # ---- electrical test (round 11): drop and loss of each chain's drawn copper against its budget
    need = {r[0]: (r[1], r[2]) for r in _fp.REQUIRED}
    need.update(FLOW_NEED)
    by_id = {c["id"]: c for c in X.cor}

    def res(c):
        """mohm of a corridor: length over its narrowest width (as the bus table of floorplan_pack.py)."""
        ln = sum((k["xb1"] - k["xb0"]) if k["flow"] == "x" else (k["yb1"] - k["yb0"]) for k in c["rects"])
        w = min((k["yb1"] - k["yb0"]) if k["flow"] == "x" else (k["xb1"] - k["xb0"]) for k in c["rects"])
        t = T_OUTER if clayer(c) in ("top", "bottom") else T_INNER
        return RHO_CU * (ln / 1000.0) / ((max(w, 0.01) / 1000.0) * t) * 1000.0

    def bus_res(bid):
        """(mohm, missing) of a bus: its corridor, parts named <bus>_... in series, a doubled copy in parallel."""
        cs = [c for c in X.cor if cnet(c) != "GND" and (c["id"] == bid or c["id"].startswith(bid + "_"))]
        if not cs:
            return None
        dbl = [c for c in cs if c.get("doubled_with") in by_id]
        if len(dbl) == 2:
            r1, r2 = res(dbl[0]), res(dbl[1])
            return r1 * r2 / (r1 + r2) + sum(res(c) for c in cs if c not in dbl)
        return sum(res(c) for c in cs)

    def ret_res(bid):
        cs = [c for c in X.cor if cnet(c) == "GND" and bid in c.get("returns_for", [])]
        return sum(res(c) for c in cs) if cs else None

    def budget(bid):
        if bid == "5V_PI":
            return PI_RAIL_MOHM, 5.0
        w, a = need[bid]
        ln = FLOW_LEN[bid] + (FLOW_SL_DIRECT if (bid == "SL_VIN" and no_boost) else 0.0)
        return RHO_CU * (ln / 1000.0) / ((w / 1000.0) * T_OUTER) * 1000.0, a
    erows = []
    for name, sref, snet, dref, dnet in CHAINS + (CHAINS_2PACK if "J321" in X.byref else []):
        if sref not in X.byref or dref not in X.byref:
            continue      # reported above (dropped scope, or a part that is not placed: the latter already stands in `warn` and in `modules`)
        base = name.replace("battery A2", "battery A").replace("PV to battery A2", "PV to battery A")
        if name == "PV to battery A2":
            base = "PV to battery A"
        buses = [(A2_SUB.get(b, b) if "A2" in name else b) for b in CHAIN_BUSES[base]]
        if no_boost:
            buses = [b for b in buses if b != "SL_OUT"]
        dv = dw = bv = bw = rv = 0.0
        miss = []
        for b in buses:
            r = bus_res(b)
            rb, amps = budget(b)
            bv += rb * amps
            bw += rb * amps * amps / 1000.0
            if r is None:
                miss.append(b)
                continue
            dv += r * amps
            dw += r * amps * amps / 1000.0
            rr_ = ret_res(b)
            if rr_ is not None:
                rv += rr_ * amps
        if miss:
            bad.append("chain '%s': bus %s is not drawn, its drop cannot be tested" % (name, ", ".join(miss)))
        if dv > bv + 1e-6:
            bad.append("chain '%s': drawn copper drops %.0f mV, budget %.0f mV (length targets of the plan at the trace_widths.md widths)" % (name, dv, bv))
        if dw > bw + 1e-9:
            bad.append("chain '%s': drawn copper loses %.2f W, budget %.2f W" % (name, dw, bw))
        if rv > bv + 1e-6:
            bad.append("chain '%s': its ground returns drop %.0f mV, budget %.0f mV each way" % (name, rv, bv))
        erows.append("%s: %s. Drawn %.0f mV / %.2f W, budget %.0f mV / %.2f W; returns %.0f mV" % (name, " + ".join(buses), dv, dw, bv, bw, rv))
    pi_txt = "+5V_PI not drawn"
    if "J1001" in X.byref:
        r5, g5 = bus_res("5V_PI"), ret_res("5V_PI")
        if r5 is not None and r5 > PI_RAIL_MOHM + 1e-9:
            bad.append("+5V_PI copper is %.2f mohm from the regulator to the header, limit %.1f each way (pi_rail.md line 45)" % (r5, PI_RAIL_MOHM))
        if g5 is not None and g5 > PI_RAIL_MOHM + 1e-9:
            bad.append("+5V_PI return copper is %.2f mohm, limit %.1f each way (pi_rail.md line 45)" % (g5, PI_RAIL_MOHM))
        pi_txt = "+5V_PI %s mohm out, %s mohm back (%.1f allowed each way, pi_rail.md line 45)" % ("%.2f" % r5 if r5 is not None else "?", "%.2f" % g5 if g5 is not None else "?", PI_RAIL_MOHM)
    lines = ["power chains (derived, both axes):"] + ["  " + r for r in rows]
    lines += ["power chains, electrical (round 11: this is what `flow` fails on; budget = plan length targets at the trace_widths.md widths, 1 oz, 20 C; copper inside modules not counted):"] + ["  " + r for r in erows]
    lines += ["WARNING flow (geometric run-back, limit %.0f mm, MY figure of round 3: printed, NOT a fail since round 11): %s" % (DOUBLE_BACK, w_) for w_ in warn] or ["flow, geometric run-back: no chain over %.0f mm" % DOUBLE_BACK]
    return ("flow", bad, "%d power chains: drawn copper of every chain within its drop and loss budget, out and back; %s. Geometric run-back (%.0f mm figure): %d WARNING line(s) below, not a fail" % (
        len(erows), pi_txt, DOUBLE_BACK, len(warn))), lines


# ---------------------------------------------------------------- leads
def check_leads(X):
    bad, rows = [], []
    ghs = sorted(q["ref"] for p, q in X.parts if q["kind"].startswith("GH_"))
    for ref in ghs:
        if ref not in LEAD_RULES:
            bad.append("lead header %s has no rule in the checker (LEAD_RULES)" % ref)
            continue
        what, st, exc, why = LEAD_RULES[ref]
        p, q = X.byref[ref]
        if st[0] == "plug":
            lp = next((q_ for q_ in X.L.get("lead_pads", []) if q_.get("port") == p.id), None) if st[1] not in X.byref else None
            if st[1] not in X.byref and lp is None:
                bad.append("%s: its plug %s is not placed" % (ref, st[1]))
                continue
            if lp is not None:      # round 7: the dock lead is SOLDERED (no plug): the NTC pair arrives with it at the layout's lead pads of this port
                start = tuple(lp["plus"])
                d = dist((q["cx"], q["cy"]), start)
                rows.append("%-6s %-40s at Xb %6.1f, Yb %5.1f; lead arrives at its soldered pads (%.0f, %.0f): %.0f mm, limit %.0f" % (ref, what, q["cx"], q["cy"], start[0], start[1], d, LEAD_MAX))
                if d > LEAD_MAX:
                    bad.append("%s (%s) is %.0f mm from the soldered pads its lead arrives at (limit %.0f)" % (ref, what, d, LEAD_MAX))
                continue
            pc, qc = X.byref[st[1]]      # the lead arrives at the plug: on the board edge the connector's mating face stands on
            start = (qc["cx"], pc.face[1]) if (pc.face and pc.out and pc.out[0] == 0) else ((pc.face[0], qc["cy"]) if pc.face else (qc["cx"], 0.0))
        else:
            # round 11: the arrival points are outline-file data (`lead_points`); the typed ones are those of the 174 mm envelope. An outline without any
            # ("envelope": "none", G1): the lead arrives at the board edge nearest its header
            # round 14 (seeded-fault gap c): "the nearest board edge" let a header moved anywhere along an edge pass. An outline file now has to
            # DECLARE the arrival point of every lead header (`lead_points`, "W" / "D" allowed); an outline without the key fails here, it is not passed
            lp_ = X.O.env("lead_points", "default")
            if lp_ is None or (lp_ != "default" and ref not in lp_):
                bad.append("%s (%s): the outline file declares no arrival point for its lead (`lead_points`): the test cannot be made, so it fails (round 14)" % (ref, what))
                rows.append("%-6s %-40s at Xb %6.1f, Yb %5.1f; NO declared arrival point in the outline file" % (ref, what, q["cx"], q["cy"]))
                continue
            elif lp_ != "default":
                start = tuple(X.O.ev(v) for v in lp_[ref][:2])
                what = what + " [declared in the outline file]"
            else:
                start = (st[1], st[2])
        d = dist((q["cx"], q["cy"]), start)
        lim = exc if exc is not None else LEAD_MAX
        rows.append("%-6s %-40s at Xb %6.1f, Yb %5.1f; lead arrives at (%.0f, %.0f): %.0f mm, limit %.0f%s" % (
            ref, what, q["cx"], q["cy"], start[0], start[1], d, lim, ("  EXCEPTION to %.0f: %s" % (LEAD_MAX, why)) if exc is not None else ""))
        if d > lim:
            bad.append("%s (%s) is %.0f mm from where its lead arrives (limit %.0f)" % (ref, what, d, lim))
    # round 9: where the dock leads start (outline file `dock_carriers`: wall position and the carrier's span in each shell variant). Straight line, the longer of the variants
    for side_, hdr, port in (("R", "J401", "port1"), ("L", "J431", "port2")):
        car = (X.O.d.get("dock_carriers") or {}).get(side_)
        if not car:
            continue
        if hdr in X.byref:
            pc, qc = X.byref[hdr]
            pt, how = ((qc["cx"], pc.face[1]) if (pc.out and pc.out[0] == 0) else (pc.face[0], qc["cy"])), "header %s face" % hdr
        else:
            lp = next((q_ for q_ in X.L.get("lead_pads", []) if q_.get("port") == port), None)
            if lp is None:
                bad.append("dock %s: neither its header %s nor soldered lead pads are in the layout" % (side_, hdr))
                continue
            pt, how = tuple(lp["plus"]), "soldered + pad"
        ds = [dist(pt, (car["x"], min(max(pt[1], a), b))) for a, b in car["spans"]]
        rows.append("dock %s lead: %s at (%.1f, %.1f); carrier on the wall at Xb %.1f, Yb %s: %s mm straight, limit %.0f" % (
            side_, how, pt[0], pt[1], car["x"], " or ".join("%.1f..%.1f" % (a, b) for a, b in car["spans"]), " / ".join("%.0f" % d_ for d_ in ds), DOCK_LEAD_MAX))
        if max(ds) > DOCK_LEAD_MAX:
            bad.append("dock %s lead: %s at (%.1f, %.1f) is %.0f mm from its carrier (limit %.0f in both shell variants, CAD_SYNC exchange 40)" % (side_, how, pt[0], pt[1], max(ds), DOCK_LEAD_MAX))
    for ld in X.L.get("leads", []):
        if ld.get("max_mm") is not None:
            rows.append("NOTE: the layout states max_mm %.0f for %s: IGNORED, limits are the checker's" % (ld["max_mm"], ld.get("ref")))
    exc = ["%s %.0f mm" % (r, v[2]) for r, v in LEAD_RULES.items() if v[2] is not None]
    return ("leads", bad, "%d lead headers within %.0f mm of where their lead arrives (plug face for the NTC pairs). Exceptions: %s" % (len(ghs), LEAD_MAX, "; ".join(exc) or "none")), ["lead headers:"] + ["  " + r for r in rows]


# ---------------------------------------------------------------- via fields, return ends
def field_problems(X, f, skip_cor=()):
    """Why a via-field rectangle cannot be built (empty list = fine). Vias go through every layer."""
    r, net, out = rr(f), f["net"], []
    need = math.ceil(f.get("amps", 0) / VIA_A - 1e-9)
    fit = int((r[2] - r[0] + 1e-6) / VIA_PITCH) * int((r[3] - r[1] + 1e-6) / VIA_PITCH)
    if fit < need:
        out.append("holds %d vias at %.1f mm pitch, %d needed for %.1f A at %.1f A per via" % (fit, VIA_PITCH, need, f.get("amps", 0), VIA_A))
    if not X.O.rect_inside(r, 0.5 - 1e-6):
        out.append("closer than 0.5 mm to the outline")
    for p, q, d in X.pads:
        if (d["th"] or True) and gap(r, d["r"]) < (0.2 if d["net"] == net else 0.3) - 1e-6:
            out.append("on or within %.1f mm of pad %s.%s (%s): no vias in pads (mega prompt 5.6)" % (0.2 if d["net"] == net else 0.3, q["ref"], d["n"], d["net"]))
            break
    for p, q in X.parts:
        if ov(r, q["body"], 1e-4) and not any(d["net"] == net for d in q["pads"]):
            out.append("under the body of %s" % q["ref"])
            break
    for s in X.screws:
        if pt_rect(s["xb"], s["yb"], r) < 3.5 + 0.3:
            out.append("in the post / head of %s" % s["id"])
    for s in X.rests:
        if net != "GND" and pt_rect(s["xb"], s["yb"], r) < REST_R + 0.3:
            out.append("on rest %s" % s["id"])
    for c in X.cor:
        if cnet(c) == net or c["id"] in skip_cor:
            continue
        if net == "GND" and clayer(c) == "inner1":
            continue
        hv_ = "PV" in c["id"] or float((intent().get(cnet(c)) or {}).get("v", 0) or 0) > HV_V      # round 13 (review M4): PV-voltage copper keeps 0.5 mm (PACKING.md R10.1)
        for k in c["rects"]:
            if gap(r, rr(k)) < SPACE - 1e-6:
                out.append("through the %s copper of %s (%s)" % (clayer(c), c["id"], cnet(c)))
                break
            if hv_ and gap(r, rr(k)) < 0.5 - 1e-6:
                out.append("%.2f mm from the PV-voltage copper of %s (0.5 needed)" % (gap(r, rr(k)), c["id"]))
                break
    for g in X.fields:
        if g is not f and g["net"] != net and gap(r, rr(g)) < SPACE - 1e-6:
            out.append("meets via field %s" % g.get("id", "?"))
        elif g is not f and g.get("id") != f.get("id") and g["net"] == net and ov(r, rr(g), 1e-4):      # round 13 (review M5): two fields of one net on the same place cannot both hold their vias
            out.append("overlaps via field %s of the same net by %.2f x %.2f mm: their vias cannot both be there" % (g.get("id", "?"), min(r[2], rr(g)[2]) - max(r[0], rr(g)[0]), min(r[3], rr(g)[3]) - max(r[1], rr(g)[1])))
    for p in X.P.values():      # round 13 (review C1): a via field of another net may not stand in a power lane a module declares (vias go through every layer)
        for z in getattr(p, "lanes", []):
            if z["net"] != net and gap(r, z["r"]) < SPACE - 1e-6:
                out.append("in the power lane '%s' (%s, %s) of %s" % (z["name"], z["net"], z["layer"], p.id))
    for p in X.P.values():
        if net != "GND" and p.side == "bottom" and ov(r, p.box):
            out.append("in the underside box of %s" % p.id)
    return out


def end_info(X, c, end):
    """(kind, point, part, pad) of a corridor end: kind = th | smd | junction | field | port."""
    e = c[end]
    k = c["rects"][0 if end == "from" else -1]
    rk = rr(k)
    if "field" in e:
        f = next((g for g in X.fields if g.get("id") == e["field"]), None)
        return ("field", None, None, f)
    if "junction" in e:
        return ("junction", tuple(X.L.get("junctions", {}).get(e["junction"], (0, 0))), None, e["junction"])
    p = X.P.get(e.get("module"))
    if p is None:
        return ("none", None, None, None)
    if "lane" in e:      # round 13: the end stands on a power lane the module declares
        z = next((z for z in getattr(p, "lanes", []) if z["name"] == e["lane"] and z["net"] == cnet(c) and gap(z["r"], rk) < 1e-6), None)
        if z is None:
            return ("port", None, None, None)
        return ("lane", ((rk[0] + rk[2]) / 2, (rk[1] + rk[3]) / 2), (p, None), z)
    if "net" in e:
        cand = [(pt_rect(d["x"], d["y"], rk), q, d) for q in p.parts for d in q["pads"] if d["net"] == e["net"] and (not e.get("ref") or q["ref"] == e["ref"])]
    else:
        try:
            pp = p.port(e["port"])
        except KeyError:
            return ("none", None, None, None)
        cand = [(math.hypot(d["x"] - pp["bx"], d["y"] - pp["by"]), q, d) for q in p.parts for d in q["pads"] if d["net"] == cnet(c)]
    if not cand:
        return ("port", None, None, None)
    dmin, q, d = min(cand, key=lambda t: t[0])
    return ("th" if d["th"] else "smd", (d["x"], d["y"]), (p, q), d)


def check_fields(X):
    bad, rows = [], []
    for f in X.fields:
        pr = field_problems(X, f)
        r = rr(f)
        near = any(d["net"] == f["net"] and gap(r, d["r"]) <= FIELD_NEAR for p, q, d in X.pads) or any(cnet(c) == f["net"] and any(gap(r, rr(k)) < 1e-6 for k in c["rects"]) for c in X.cor)
        if not near:
            pr.append("no pad or corridor of %s within %.0f mm" % (f["net"], FIELD_NEAR))
        rows.append("%-14s %-9s %4.1f A  Xb %6.2f..%6.2f, Yb %5.2f..%5.2f  %d vias of %.1f / %.1f mm at %.1f mm pitch (%.1f A each)  %s" % (
            f.get("id", "?"), f["net"], f.get("amps", 0), r[0], r[2], r[1], r[3], int((r[2] - r[0] + 1e-6) / VIA_PITCH) * int((r[3] - r[1] + 1e-6) / VIA_PITCH), VIA_DRILL, VIA_PAD, VIA_PITCH, VIA_A, f.get("for", "")))
        for m in pr:
            bad.append("via field %s (%s): %s" % (f.get("id", "?"), f["net"], m))

    def has_field(net, amps, pt, rk):
        for f in X.fields:
            if f["net"] == net and f.get("amps", 0) >= amps - 1e-6 and (gap(rr(f), rk) <= FIELD_NEAR or (pt and pt_rect(pt[0], pt[1], rr(f)) <= FIELD_NEAR)):
                return True
        return False
    jl = {}
    for c in X.cor:
        for end in ("from", "to"):
            if "junction" in c[end]:
                jl.setdefault(c[end]["junction"], set()).add(clayer(c))
    for c in X.cor:
        amps, net, layer = c.get("amps", 0), cnet(c), clayer(c)
        if amps < FIELD_AMPS:
            continue
        for end in ("from", "to"):
            kind, pt, pq, d = end_info(X, c, end)
            rk = rr(c["rects"][0 if end == "from" else -1])
            if kind == "th":
                continue
            if kind == "field":
                if d is None:
                    bad.append("%s: %s end names a via field that is not in the layout" % (c["id"], end))
                elif d["net"] != net or d.get("amps", 0) < amps - 1e-6 or gap(rr(d), rk) > 1.0:
                    bad.append("%s: via field %s at its %s end is of %s for %.1f A, %.1f mm from the corridor" % (c["id"], d.get("id"), end, d["net"], d.get("amps", 0), gap(rr(d), rk)))
                continue
            if kind == "lane":
                if d["layer"] != layer and not any(z["layer"] == layer for z in pq[0].lanes if z["name"] == d["name"]) and not has_field(net, amps, pt, rk):
                    bad.append("%s (%s, %.1f A) ends on the %s lane '%s' of %s and has no via field of %d vias within %.0f mm" % (c["id"], layer, amps, d["layer"], d["name"], pq[0].id, math.ceil(amps / VIA_A - 1e-9), FIELD_NEAR))
                continue
            if kind == "smd":
                side_layer = "top" if pq[0].side == "top" else "bottom"
                if layer != side_layer and not has_field(net, amps, pt, rk):
                    bad.append("%s (%s, %.1f A) ends at %s.%s on the %s side (pad %.1f mm2) and has no via field of %d vias within %.0f mm%s" % (
                        c["id"], layer, amps, pq[1]["ref"], d["n"], side_layer, area(d["r"]), math.ceil(amps / VIA_A - 1e-9), FIELD_NEAR,
                        ": a ground return must end on a through-hole pin or a ground via field (CRITIC H4)" if net == "GND" else " (CRITIC H5)"))
            elif kind == "junction":
                if len(jl.get(d, ())) > 1 and not has_field(net, amps, pt, rk):
                    bad.append("%s changes layer at junction %s and has no via field there" % (c["id"], d))
                elif net == "GND" and not has_field(net, amps, pt, rk):
                    bad.append("ground return %s ends at junction %s with no ground via field there: a return must end on a through-hole pin or a ground field (CRITIC H4)" % (c["id"], d))
            elif kind in ("port", "none"):
                bad.append("%s: its %s end is on no pad of %s" % (c["id"], end, net))
    return ("fields", bad, "%d via fields, each sized at %.1f A per %.1f mm via and clear of pads, bodies and foreign copper on every layer; every layer change of %.0f A or more has one; every ground return ends on a through-hole pin or a ground field" % (
        len(X.fields), VIA_A, VIA_DRILL, FIELD_AMPS)), ["via fields (ASSUMPTION %.1f A per %.1f / %.1f mm via until the plating figure is on file):" % (VIA_A, VIA_DRILL, VIA_PAD)] + ["  " + r for r in rows]


# ---------------------------------------------------------------- buses under parts, quiet lanes, spacing
def sensitive(net):
    return ncls(net) in ("analog-sense", "diff-pair") or bool(re.search(r"XIN|XOUT", net or ""))


def check_under(X):
    bad = []
    top = [(p, q) for p, q in X.parts if p.side == "top"]
    sq = None
    if "U1001" in X.byref:
        q = X.byref["U1001"][1]
        sq = (q["cx"] - PIBUCK_CU / 2, q["cy"] - PIBUCK_CU / 2, q["cx"] + PIBUCK_CU / 2, q["cy"] + PIBUCK_CU / 2)
    for c in X.cor:
        net, layer, amps = cnet(c), clayer(c), c.get("amps", 0)
        if layer == "top" or net == "GND":
            continue
        endm = {c[e].get("module") for e in ("from", "to")}
        hit = {}
        for k, r_ in enumerate(c["rects"]):
            r = rr(r_)
            if sq and layer == "inner2" and ov(r, sq, 1e-4):
                hit.setdefault("inner-2 copper under the Pi buck's %.0f x %.0f mm (tps56837.md item 14: inner 2 there is ground for heat)" % (PIBUCK_CU, PIBUCK_CU), []).append("rect %d" % k)
            for p, q in top:
                own = any(d["net"] == net for d in q["pads"])
                for d in exposed_pads(q):
                    if d["net"] != net and ov(r, d["r"], 1e-4):
                        hit.setdefault("under an exposed pad / tab (thermal-via field)", []).append("%s.%s" % (q["ref"], d["n"]))
                if amps >= BUS_AMPS and not own and ov(r, q["body"], 1e-4):
                    if is_fet(q):
                        hit.setdefault("under a FET", []).append(q["ref"])
                    elif is_controller(q):
                        hit.setdefault("under a controller", []).append(q["ref"])
                if amps >= BUS_AMPS and not own:      # a part that is itself on the bus (the divider at a port's output pad) is not foreign
                    for d in q["pads"]:
                        if d["net"] and sensitive(d["net"]) and d["net"] != net and ov(r, infl(d["r"], 0.25), 1e-4):
                            hit.setdefault("under sensitive analogue pads", []).append("%s (%s)" % (q["ref"], d["net"]))
        for what, refs in hit.items():
            u = sorted(set(refs))
            bad.append("%s (%s, %.1f A) runs %s: %s%s" % (c["id"], layer, amps, what, ", ".join(u[:10]), " (+%d)" % (len(u) - 10) if len(u) > 10 else ""))
    return ("under bus", bad, "no inner or bottom run under a foreign exposed pad or tab; no bus of %.0f A or more under a FET, a controller (U with %d pads or more) or a sensitive analogue pad; no inner-2 copper under the Pi buck" % (BUS_AMPS, CTRL_PADS)), []


def quiet_corridor(c):
    nets = [cnet(c)] + list(c.get("carries", []))
    return any(sensitive(n) or any(k == "name" and re.search(v, n) for k, v, w in LANE_KINDS) for n in nets)


def check_quiet(X):
    bad = []
    swp = [(p, q, d) for p, q, d in X.pads if d["net"] in X.switch_nets]
    n = 0
    for c in X.cor:
        if not quiet_corridor(c) or cnet(c) == "GND":
            continue
        n += 1
        hit = {}
        for k, r_ in enumerate(c["rects"]):
            r = rr(r_)
            for p, q, d in swp:
                g = gap(r, d["r"])
                if g < SWITCH_PAD_GAP - 1e-6:
                    key = "%s.%s (%s)" % (q["ref"], d["n"], d["net"])
                    hit[key] = min(hit.get(key, 9), g)
            for p, q in X.inductors:
                if ov(r, q["body"], 1e-4):
                    hit["body of %s" % q["ref"]] = 0.0
        if hit:
            it = sorted(hit.items(), key=lambda t: t[1])
            bad.append("lane %s (%s) passes %s" % (c["id"], clayer(c), "; ".join("%.2f mm from %s" % (g, k_) if g > 0 else "under / over %s" % k_ for k_, g in it[:5]) + (" (+%d)" % (len(it) - 5) if len(it) > 5 else "")))
    return ("quiet lanes", bad, "%d sense / NTC / reference / bus / USB lanes %.0f mm or more from every switch-node pad (%s) and not under an inductor body" % (n, SWITCH_PAD_GAP, ", ".join(X.switch_nets))), []


def check_spacing(X):
    bad = []
    rs = [(c["id"], cnet(c), clayer(c), rr(k)) for c in X.cor for k in c["rects"]]
    seen = set()
    for a in range(len(rs)):
        for b in range(a + 1, len(rs)):
            A, B = rs[a], rs[b]
            if A[1] == B[1] or A[2] != B[2] or (A[0], B[0]) in seen:
                continue
            g = gap(A[3], B[3])
            if not ov(A[3], B[3], 1e-4) and g < SPACE - 1e-6:
                seen.add((A[0], B[0]))
                bad.append("%s and %s are %.2f mm apart on %s (%.2f needed)" % (A[0], B[0], g, A[2], SPACE))
    for cid, net, layer, r in rs:
        for s in X.screws:
            d = pt_rect(s["xb"], s["yb"], r)
            if d < HOLE_R + HOLE_CLR - 1e-6 and (cid, s["id"]) not in seen:
                seen.add((cid, s["id"]))
                bad.append("%s (%s) is %.2f mm from the hole wall of %s (%.1f needed)" % (cid, layer, d - HOLE_R, s["id"], HOLE_CLR))
    return ("spacing", bad, "corridors of different nets %.2f mm or more apart on each layer; all copper %.1f mm or more from every screw hole (3.2 mm hole ASSUMED)" % (SPACE, HOLE_CLR)), []


# ---------------------------------------------------------------- shared nets, lanes, channel capacity
def lane_kind(net):
    for k, v, what in LANE_KINDS:
        if (k == "class" and ncls(net) == v) or (k == "name" and re.search(v, net)):
            return what
    return None


class Raster:
    def __init__(self, O):
        self.ox, self.oy = math.floor(O.bbox[0] / GRID) * GRID, math.floor(O.bbox[1] / GRID) * GRID      # origin of the grid: the outline's bounding box (legs reach below Yb 0)
        self.nx, self.ny = int(math.ceil((O.bbox[2] - self.ox) / FINE)), int(math.ceil((O.bbox[3] - self.oy) / FINE))
        self.c = [bytearray(self.nx) for _ in range(self.ny)]

    def rect(self, r, d=0.0):
        r = (r[0] - self.ox, r[1] - self.oy, r[2] - self.ox, r[3] - self.oy)
        x0, x1 = max(0, int(math.floor((r[0] - d) / FINE + 1e-6))), min(self.nx, int(math.ceil((r[2] + d) / FINE - 1e-6)))
        y0, y1 = max(0, int(math.floor((r[1] - d) / FINE + 1e-6))), min(self.ny, int(math.ceil((r[3] + d) / FINE - 1e-6)))
        if x1 > x0:
            for y in range(y0, y1):
                self.c[y][x0:x1] = b"\x01" * (x1 - x0)

    def disc(self, cx, cy, rad):
        cx, cy = cx - self.ox, cy - self.oy
        for iy in range(max(0, int((cy - rad) / FINE)), min(self.ny, int((cy + rad) / FINE) + 1)):
            for ix in range(max(0, int((cx - rad) / FINE)), min(self.nx, int((cx + rad) / FINE) + 1)):
                if math.hypot((ix + 0.5) * FINE - cx, (iy + 0.5) * FINE - cy) < rad:
                    self.c[iy][ix] = 1


LAYERS = ("top", "inner2", "bottom")


def build_rasters(X):
    R = {l: Raster(X.O) for l in LAYERS}
    r0 = R["top"]
    off = bytearray(r0.nx * r0.ny)
    for iy in range(r0.ny):      # cells closer than 0.5 mm to the outline, or off the board
        for ix in range(r0.nx):
            x, y = r0.ox + (ix + 0.5) * FINE, r0.oy + (iy + 0.5) * FINE
            if not X.O.rect_inside((x - FINE / 2, y - FINE / 2, x + FINE / 2, y + FINE / 2), 0.5 - 1e-6):
                off[iy * r0.nx + ix] = 1
    for l in LAYERS:
        for iy in range(r0.ny):
            row = off[iy * r0.nx:(iy + 1) * r0.nx]
            if any(row):
                R[l].c[iy] = bytearray(a_ | b_ for a_, b_ in zip(R[l].c[iy], row))
        for s in X.screws:
            R[l].disc(s["xb"], s["yb"], {"top": SCREW_HEAD_R, "bottom": 3.5}.get(l, HOLE_R + HOLE_CLR))
        for p, q, d in X.pads:
            if d["th"]:
                R[l].rect(d["r"], 0.3)
        for f in X.fields:
            R[l].rect(rr(f), SPACE)
    for p, q in X.parts:
        R["top" if p.side == "top" else "bottom"].rect(q["r"])
        if p.side == "top":
            for d in exposed_pads(q):
                R["bottom"].rect(d["r"])
                R["inner2"].rect(d["r"])
    for p in X.P.values():
        if p.side == "bottom":
            R["inner2"].rect(p.box)
        for k in p.keep:
            if "slide path" in k["what"]:
                R["top"].rect(k["r"])
    for r in X.L.get("reserved", []):
        R["top"].rect(rr(r))
    for s in X.rests:
        R["bottom"].disc(s["xb"], s["yb"], REST_R)
    if "U1001" in X.byref:
        q = X.byref["U1001"][1]
        R["inner2"].rect((q["cx"] - PIBUCK_CU / 2, q["cy"] - PIBUCK_CU / 2, q["cx"] + PIBUCK_CU / 2, q["cy"] + PIBUCK_CU / 2))
    for c in X.cor:
        l = clayer(c)
        if l in R:
            for k in c["rects"]:
                R[l].rect(rr(k), SPACE)
    return R


def check_channels(X):
    """Shared-net coverage and channel capacity."""
    bad_s, bad_c, rows = [], [], []
    shared = {n: m for n, m in X.netmods.items() if len(m) >= 2}
    bycor = {}
    for c in X.cor:
        for n in [cnet(c)] + list(c.get("carries", [])):
            bycor.setdefault(n, []).append(c)
    need_lane, free_nets, have, partly = [], [], 0, {}
    for n in sorted(shared):
        cs = bycor.get(n, [])
        kind = lane_kind(n)
        if cs:
            have += 1
            # reach: every module with a pad of the net must have the lane (or a corridor end) at its box; the lane's pieces must hang together
            rs = [rr(k) for c in cs for k in c["rects"]]
            # round 6 (seeded-fault run: a lane that only PASSES a module's box counted as reaching it): a module is reached when a lane of the net ENDS
            # in it (its from / to end, whose distance to the pad the corridors check tests) or ends on a junction at the edge of its box
            jn = X.L.get("junctions", {})

            def ends_at(c_, m_):
                for e_ in ("from", "to"):
                    if c_[e_].get("module") == m_:
                        return True
                    j_ = jn.get(c_[e_].get("junction"))
                    if j_ and X.P[m_].side == "bottom" and pt_rect(j_[0], j_[1], X.P[m_].box) <= LANE_REACH + c_.get("width_mm", 0) / 2:
                        return True
                return False
            miss = [m for m in shared[n] if not any(ends_at(c_, m) for c_ in cs)]
            if miss and kind:
                bad_s.append("%s (%s): its lane (%s) does not reach %s" % (n, kind, "+".join(c["id"] for c in cs), ", ".join(miss)))
            elif miss:
                partly[n] = (miss, cs)      # the branches to these modules are counted in the channel routing
            comp = list(range(len(cs)))
            for a in range(len(cs)):
                for b in range(a + 1, len(cs)):
                    if any(gap(rr(k1), rr(k2)) <= LANE_REACH for k1 in cs[a]["rects"] for k2 in cs[b]["rects"]) or \
                       any(any(gap(X.P[m].box, rr(k1)) <= LANE_REACH for k1 in cs[a]["rects"]) and any(gap(X.P[m].box, rr(k2)) <= LANE_REACH for k2 in cs[b]["rects"]) for m in shared[n]) or \
                       (set(cs[a][e].get("junction") for e in ("from", "to")) & set(cs[b][e].get("junction") for e in ("from", "to")) - {None}):
                        ca, cb = comp[a], comp[b]
                        comp = [ca if x == cb else x for x in comp]
            if len(set(comp)) > 1:
                bad_s.append("%s: its lanes (%s) are %d separate pieces" % (n, "+".join(c["id"] for c in cs), len(set(comp))))
        elif kind:
            need_lane.append((n, kind))
        else:
            free_nets.append(n)
    for c in X.cor:
        k = len(set(c.get("carries", [])) | {cnet(c)}) if c.get("carries") else 0
        if k:
            wmin = min((r["yb1"] - r["yb0"]) if r["flow"] == "x" else (r["xb1"] - r["xb0"]) for r in c["rects"])
            if wmin < k * (TRACK + SPACE) + SPACE - 1e-6:
                bad_s.append("lane %s carries %d nets in %.2f mm: %.2f mm needed at %.2f / %.2f" % (c["id"], k, wmin, k * (TRACK + SPACE) + SPACE, TRACK, SPACE))
    if need_lane:
        groups = {}
        for n, kind in need_lane:
            groups.setdefault(kind, []).append(n)
        for kind, ns in sorted(groups.items()):
            bad_s.append("%d %s%s without a lane: %s%s" % (len(ns), kind, "s" if len(ns) > 1 else "", ", ".join(ns[:12]), " (+%d)" % (len(ns) - 12) if len(ns) > 12 else ""))
    # ---- channel capacity for the rest
    R = build_rasters(X)
    gox, goy = R["top"].ox, R["top"].oy
    cn, cm = int(math.ceil((X.O.bbox[2] - gox) / GRID)), int(math.ceil((X.O.bbox[3] - goy) / GRID))
    k_ = int(round(GRID / FINE))
    inbox = {l: [[False] * cn for _ in range(cm)] for l in LAYERS}
    for p in X.P.values():
        l = "top" if p.side == "top" else "bottom"
        for cy in range(cm):
            for cx in range(cn):
                if p.box[0] <= gox + (cx + 0.5) * GRID <= p.box[2] and p.box[1] <= goy + (cy + 0.5) * GRID <= p.box[3]:
                    inbox[l][cy][cx] = True

    solid = [[any(p.side == "bottom" and p.box[0] <= gox + (cx + 0.5) * GRID <= p.box[2] and p.box[1] <= goy + (cy + 0.5) * GRID <= p.box[3] for p in X.P.values()) for cx in range(cn)] for cy in range(cm)]

    def fcell(l, ix, iy):
        return 0 <= ix < R[l].nx and 0 <= iy < R[l].ny and not R[l].c[iy][ix]
    cap = {}
    freec = {l: [[0] * cn for _ in range(cm)] for l in LAYERS}
    for l in LAYERS:
        for cy in range(cm):
            for cx in range(cn):
                freec[l][cy][cx] = sum(1 for j in range(k_) for i in range(k_) if fcell(l, cx * k_ + i, cy * k_ + j))
                for dx, dy in ((1, 0), (0, 1)):
                    x2, y2 = cx + dx, cy + dy
                    if x2 >= cn or y2 >= cm:
                        continue
                    if dx:
                        n = sum(1 for j in range(k_) if fcell(l, cx * k_ + k_ - 1, cy * k_ + j) and fcell(l, x2 * k_, cy * k_ + j))
                    else:
                        n = sum(1 for i in range(k_) if fcell(l, cx * k_ + i, cy * k_ + k_ - 1) and fcell(l, cx * k_ + i, y2 * k_))
                    t = n * FINE / (TRACK + SPACE)
                    if inbox[l][cy][cx] or inbox[l][y2][x2]:
                        t *= MOD_SHARE
                    cap[(l, cx, cy, dx, dy)] = int(t + 1e-6)
    used = {}
    cell = lambda x, y: (min(cn - 1, max(0, int((x - gox) / GRID))), min(cm - 1, max(0, int((y - goy) / GRID))))

    def edge(l, a, b):
        (x1, y1), (x2, y2) = sorted((a, b))
        return (l, x1, y1, x2 - x1, y2 - y1)
    free_nets += sorted(partly) + [n for n, kind in need_lane]      # nets that should have a lane and have none still load the channels
    cent = {}
    for n in free_nets:
        pts = [(d["x"], d["y"]) for m in shared[n].values() for q, d in m]
        cent[n] = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))

    def terms(n):
        out = []
        for m, pl in shared[n].items():
            if n in partly and m not in partly[n][0]:
                continue
            q, d = min(pl, key=lambda t: dist((t[1]["x"], t[1]["y"]), cent[n]))
            out.append((m, cell(d["x"], d["y"]), "top" if X.P[m].side == "top" else "bottom", q["ref"], q["r"]))
        return out

    def seed(n, t):
        """Cells a net starts from: its corridor (if it has one), else its first terminal."""
        if n in partly:
            return {(clayer(c) if clayer(c) in LAYERS else "inner2", (cx, cy)) for c in partly[n][1] for k in c["rects"]
                    for cx in range(cell(k["xb0"], goy)[0], cell(k["xb1"], goy)[0] + 1) for cy in range(cell(gox, k["yb0"])[1], cell(gox, k["yb1"])[1] + 1)}, t
        return escape(t[0]), t[1:]

    def escape(u):
        """A terminal may leave from any cell its own part's courtyard touches (plus one ring): the fan-out of a part is the module's business."""
        r = infl(u[4], GRID)
        a, b = cell(r[0], r[1]), cell(r[2], r[3])
        return {(l, (cx, cy)) for cx in range(a[0], b[0] + 1) for cy in range(a[1], b[1] + 1) for l in LAYERS if l == u[2] or freec[l][cy][cx] >= 4}

    def hp(n):
        t = terms(n) or [(0, (0, 0))]
        return max(c[1][0] for c in t) - min(c[1][0] for c in t) + max(c[1][1] for c in t) - min(c[1][1] for c in t)
    unrouted, routes = [], {}
    # round 13 (review M2): the routes are SAVED in the layout (`routes`: net -> [[layer, cx, cy, dx, dy] track edges, ["via", cx, cy, layer a, layer b]]) and
    # VALIDATED here on this grid: every edge free, no grid edge over its capacity, every terminal of the net joined. A layout without them is routed here as
    # before (so `channels` still says whether routes exist) and FAILS `routes`. scripts/floorplan_gen*.py save what this router finds (X.routes_out).
    saved = X.L.get("routes")
    st = X.route_state = dict(n_free=len(free_nets), n_saved=0, bad=[])
    if saved is not None:
        for n in sorted(free_nets, key=hp):
            t = terms(n)
            if not t:
                continue
            if n not in saved:
                st["bad"].append("no saved route for %s" % n)
                unrouted.append("%s (no saved route)" % n)
                continue
            par = {}

            def fnd(a):
                while par.setdefault(a, a) != a:
                    par[a] = par[par[a]]
                    a = par[a]
                return a
            why, es = None, []
            for e in saved[n]:
                if e[0] == "via":
                    _, x, y, la, lb = e
                    if not (0 <= x < cn and 0 <= y < cm and la in LAYERS and lb in LAYERS and abs(LAYERS.index(la) - LAYERS.index(lb)) <= 2):
                        why = "a via off the grid"
                        break
                    if not ((freec[lb][y][x] >= 4 and freec[la][y][x] >= 1) or (freec[la][y][x] >= 4 and freec[lb][y][x] >= 1)):
                        why = "a via at Xb %.0f, Yb %.0f where the layers have no free cell" % (gox + (x + 0.5) * GRID, goy + (y + 0.5) * GRID)
                        break
                    par[fnd((la, (x, y)))] = fnd((lb, (x, y)))
                else:
                    l, x, y, dx, dy = e
                    e = (l, x, y, dx, dy)
                    if cap.get(e, 0) <= 0:
                        why = "a track on %s at Xb %.0f, Yb %.0f where no track fits" % (l, gox + (x + 0.5) * GRID, goy + (y + 0.5) * GRID)
                        break
                    es.append(e)
                    par[fnd((l, (x, y)))] = fnd((l, (x + dx, y + dy)))
            if why is None:
                groups = []
                if n in partly:
                    groups.append(sorted(seed(n, t)[0]))
                groups += [sorted(escape(u)) for u in t]
                for gcells in groups:
                    for c_ in gcells[1:]:
                        par[fnd(gcells[0])] = fnd(c_)
                if len({fnd(gc[0]) for gc in groups if gc}) > 1:
                    why = "its saved route does not join all %d ends of the net" % len(groups)
            if why is None:
                for e in es:
                    used[e] = used.get(e, 0) + 1
                routes[n] = es
                st["n_saved"] += 1
            else:
                st["bad"].append("saved route of %s: %s" % (n, why))
                unrouted.append("%s (saved route invalid: %s)" % (n, why))
        over = [e for e, u in used.items() if u > cap.get(e, 0)]
        if over:
            e = over[0]
            st["bad"].append("%d grid edges carry more saved routes than tracks fit (first: %s at Xb %.0f, Yb %.0f: %d routes, %d tracks)" % (len(over), e[0], gox + (e[1] + 0.5) * GRID, goy + (e[2] + 0.5) * GRID, used[e], cap.get(e, 0)))
            bad_c.append("saved routes exceed the channel capacity on %d grid edges" % len(over))
        for n in saved:
            if n not in free_nets:
                pass      # a saved route of a net that now has a lane: ignored
    X.routes_out = {}
    for n in (sorted(free_nets, key=hp) if saved is None else []):
        t = terms(n)
        if not t:
            continue
        tree, rest = seed(n, t)
        path_edges = []
        ok = True
        for u in sorted(rest, key=lambda u: abs(u[1][0] - t[0][1][0]) + abs(u[1][1] - t[0][1][1])):
            m, c0, l0, ref = u[:4]
            start = sorted(escape(u))
            dd, prev, pq, goal = {}, {}, [], None
            for s in start:
                dd[s] = 0.0
                prev[s] = None
                heapq.heappush(pq, (0.0, s))
            while pq:
                g, s = heapq.heappop(pq)
                if g > dd.get(s, 1e18) + 1e-9:
                    continue
                if s in tree:
                    goal = s
                    break
                l, (x, y) = s
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    x2, y2 = x + dx, y + dy
                    if not (0 <= x2 < cn and 0 <= y2 < cm):
                        continue
                    e = edge(l, (x, y), (x2, y2))
                    c_, u_ = cap.get(e, 0), used.get(e, 0)
                    if u_ >= c_:
                        continue
                    ng = g + 1.0 + 3.0 * u_ / c_
                    if ng < dd.get((l, (x2, y2)), 1e18) - 1e-9:
                        dd[(l, (x2, y2))] = ng
                        prev[(l, (x2, y2))] = (s, e)
                        heapq.heappush(pq, (ng, (l, (x2, y2))))
                if l != "inner2" and solid[y][x]:      # a via through the solid inner-2 ground over an under-board module (a hole in the plane, not a run on it)
                    lo = "bottom" if l == "top" else "top"
                    if freec[lo][y][x] >= 4 and freec[l][y][x] >= 1:
                        ng = g + 6.0
                        if ng < dd.get((lo, (x, y)), 1e18) - 1e-9:
                            dd[(lo, (x, y))] = ng
                            prev[(lo, (x, y))] = (s, None)
                            heapq.heappush(pq, (ng, (lo, (x, y))))
                li = LAYERS.index(l)
                for lj in (li - 1, li + 1):
                    if 0 <= lj < 3 and freec[LAYERS[lj]][y][x] >= 4 and freec[l][y][x] >= 1:
                        ng = g + 4.0
                        if ng < dd.get((LAYERS[lj], (x, y)), 1e18) - 1e-9:
                            dd[(LAYERS[lj], (x, y))] = ng
                            prev[(LAYERS[lj], (x, y))] = (s, None)
                            heapq.heappush(pq, (ng, (LAYERS[lj], (x, y))))
            if goal is None:
                ok = False
                unrouted.append("%s (%s in %s cannot reach the rest of the net)" % (n, ref, m))
                continue
            s = goal
            while prev[s] is not None:
                tree.add(s)
                s2, e = prev[s]
                if e:
                    used[e] = used.get(e, 0) + 1
                    path_edges.append(e)
                else:
                    X.routes_out.setdefault(n, []).append(["via", s[1][0], s[1][1], s2[0], s[0]])
                s = s2
            tree.add(s)
        routes[n] = path_edges
        X.routes_out.setdefault(n, [])
        X.routes_out[n] += [list(e) for e in path_edges]
    for u in unrouted:
        bad_c.append("no free channel for " + u)
    full = [e for e, u in used.items() if u >= cap.get(e, 0)]
    # cuts: every 20 mm along Xb and Yb, tracks that fit per layer against the nets with pads on both sides
    rows.append("channel capacity at %.2f mm track / %.2f mm space (mega prompt 5.6), %.0f mm grid; power strips, lanes, via fields, pads of through-hole parts, exposed pads and screw holes removed; inside a module box %.0f %% of the gaps between parts (MY figure):" % (TRACK, SPACE, GRID, 100 * MOD_SHARE))
    rows.append("  %d nets join two or more modules (ground excluded): %d have a corridor or lane, %d must have a lane and have none, %d go through the channel routing (%d routed, %d not)" % (
        len(shared), have, len(need_lane), len(free_nets), len(free_nets) - len({u.split(" ")[0] for u in unrouted}), len({u.split(" ")[0] for u in unrouted})))
    rows.append("  cut            nets that must cross   tracks that fit: top / inner 2 / bottom   crossings routed: top / inner 2 / bottom")
    for axis, step in (("x", 20.0), ("y", 10.0)):
        lo_ = X.O.bbox[0] if axis == "x" else X.O.bbox[1]
        v = math.floor(lo_ / step) * step + step
        while v < (X.O.bbox[2] if axis == "x" else X.O.bbox[3]) - 1:
            ci = int((v - (gox if axis == "x" else goy)) / GRID) - 1
            must = 0
            for n in free_nets:
                ps = [(d["x"], d["y"]) for m in shared[n].values() for q, d in m]
                vals = [p[0] if axis == "x" else p[1] for p in ps]
                if min(vals) < v < max(vals):
                    must += 1
            caps, us = [], []
            for l in LAYERS:
                es = [(l, ci, j, 1, 0) for j in range(cm)] if axis == "x" else [(l, i, ci, 0, 1) for i in range(cn)]
                caps.append(sum(cap.get(e, 0) for e in es))
                us.append(sum(used.get(e, 0) for e in es))
            rows.append("  %sb = %-5.0f     %3d                    %4d / %4d / %4d                          %3d / %3d / %3d%s" % ("X" if axis == "x" else "Y", v, must, caps[0], caps[1], caps[2], us[0], us[1], us[2], "   SHORT" if must > sum(caps) else ""))
            if must > sum(caps):
                bad_c.append("cut %sb = %.0f: %d nets must cross, %d tracks fit" % ("X" if axis == "x" else "Y", v, must, sum(caps)))
            v += step
    if full:
        fx = sorted(full, key=lambda e: (e[0], e[1], e[2]))
        rows.append("  grid edges used to capacity: %d (%s)" % (len(full), "; ".join("%s Xb %.0f Yb %.0f" % (e[0], gox + ((e[1] + 1) * GRID if e[3] else (e[1] + 0.5) * GRID), goy + ((e[2] + 1) * GRID if e[4] else (e[2] + 0.5) * GRID)) for e in fx[:12]) + (" ..." if len(fx) > 12 else "")))
    lens = sorted(((len(v) * GRID, n) for n, v in routes.items()), reverse=True)
    rows.append("  longest channel-routed nets: " + "; ".join("%s %.0f mm" % (n, l) for l, n in lens[:8]))
    r1 = ("shared nets", bad_s, "%d nets join two or more modules: %d on a corridor or lane that reaches every module of the net, %d through the channel routing; every I2C, charger-control, NTC, sense, reference and USB net has a lane" % (len(shared), have, len(free_nets)))
    r2 = ("channels", bad_c, "%d inter-module signal nets routed on the %.0f mm channel grid at %.2f / %.2f mm; every cut (Xb every 20 mm, Yb every 10 mm) has more tracks than nets that must cross" % (len(free_nets), GRID, TRACK, SPACE))
    return [r1, r2], rows


# ---------------------------------------------------------------- metal, bands, plug room, humidity sensor
def band_x(y, left, W=174.0):
    a0, b0, a1, b1, y1 = 3.8, 25.8, 31.7, 53.7, 46.5     # scripts/floorplan_pack.py BAND_R / BAND_Y1 (coordinator 30 Nov)
    lo, hi = a0 + (a1 - a0) * y / y1, b0 + (b1 - b0) * y / y1
    return (W - hi, W - lo) if left else (lo, hi)


def check_metal(X):
    bad, rows = [], []
    nv = {n: float(v.get("v", 0) or 0) for n, v in intent().items()}
    worst = {}
    for p, q, d in X.pads:
        if nv.get(d["net"], 0) <= HV_V:
            continue
        for s in X.screws:
            g = pt_rect(s["xb"], s["yb"], d["r"]) - SCREW_HEAD_R
            if p.side == "top" or d["th"]:
                if g < worst.get((q["ref"], s["id"]), (9e9,))[0]:
                    worst[(q["ref"], s["id"])] = (g, d["net"], "head of")
        if d["th"]:
            for s in X.rests:
                g = pt_rect(s["xb"], s["yb"], d["r"]) - REST_R
                if g < worst.get((q["ref"], s["id"]), (9e9,))[0]:
                    worst[(q["ref"], s["id"])] = (g, d["net"], "rest")
    for (ref, sid), (g, net, what) in sorted(worst.items(), key=lambda t: t[1][0]):
        if g < HV_METAL - 1e-6:
            bad.append("PV-voltage pad of %s (%s) is %.2f mm from the %s %s (%.0f wanted; creepage UNSET in the SPEC)" % (ref, net, g, what, sid, HV_METAL))
    # through-hole tails in the rail bands
    for p, q, d in X.pads:
        if not d["th"] or p.side != "top" or d["y"] > 46.5:
            continue
        if d["y"] < 0.0 and X.O.under_zone(d["r"]):
            continue      # round 7: a joint over an under-zone of the outline file (a leg of U1): the rail bands run under the band only (Yb 0 to 46.5)
        for left in ((False, True) if X.O.env("rail_bands", "default") is not None else ()):      # round 11: no rail bands on an outline that has none
            lo, hi = band_x(d["y"], left, 174.0)
            if lo <= d["x"] <= hi:
                kind = next((k for k in TAIL if q["kind"].startswith(k)), None)
                if kind is None:
                    bad.append("%s.%s (%s) is a through-hole joint in the %s rail band; its tail length is not on file" % (q["ref"], d["n"], q["kind"], "left" if left else "right"))
                else:
                    m = float(X.O.d.get("rail_clear_mm", BAND_CLEAR)) - (TAIL[kind] - BOARD_T)      # round 8: the outline file may state the clear height over the rails (U2: 7.0 mm, enclosure exchange 39)
                    if m < TAIL_MARGIN - 1e-6:
                        bad.append("%s.%s tail leaves %.2f mm in the rail band (%.1f wanted)" % (q["ref"], d["n"], m, TAIL_MARGIN))
                    rows.append((q["ref"], m))
    tails = sorted({(r, round(m, 2)) for r, m in rows})
    # Pi harness plug room against the Pi post
    info = []
    has_post = X.O.env("pi_post", "default") is not None      # round 11: the Pi post is outline-file data; absent on G1
    if "J1001" in X.byref and has_post:
        p, q = X.byref["J1001"]
        face = p.y0 + CONN_FACE
        px0, px1, ptop = PI_POST[0] - PI_POST[2] / 2, PI_POST[0] + PI_POST[2] / 2, PI_POST[1] + PI_POST[2] / 2
        if p.x0 < px1 and p.x1 > px0 and face - PI_PLUG_ROOM < ptop:
            bad.append("Pi harness plug room: header face Yb %.1f needs %.2f mm in front (to Yb %.2f); the Pi post (Xb %.1f..%.1f) starts at Yb %.1f and overlaps the header span Xb %.1f..%.1f by %.1f mm (connectors.md line 346; CRITIC M7)" % (
                face, PI_PLUG_ROOM, face - PI_PLUG_ROOM, px0, px1, ptop, p.x0, p.x1, min(p.x1, px1) - max(p.x0, px0)))
    # humidity sensor: to the vent, to hot parts (found, not typed) and to buses
    if "U1501" in X.byref:
        ps, qs = X.byref["U1501"]
        vent = X.O.env("vent", "default")      # round 11: outline-file data; None = the vent is cut at the edge nearest the sensor (G1), the sensor's edge distance is tested under `access`
        VENT_ = VENT if vent in ("default", None) else tuple(vent)
        dv = dist((qs["cx"], qs["cy"]), VENT_ if vent is not None else X.O.edge_point(qs["cx"], qs["cy"]))
        if dv > SHT_VENT_MAX:
            bad.append("humidity sensor U1501 is %.0f mm from the vent at (%.0f, %.1f), limit %.0f (my figure)" % (dv, VENT_[0], VENT_[1], SHT_VENT_MAX))
        hot = [(gap(qs["r"], q["r"]), q["ref"]) for p, q in X.parts if (is_fet(q) and any(is_power(d["net"]) for d in q["pads"])) or (p, q) in X.inductors or (is_controller(q) and exposed_pads(q))]
        hot.sort()
        if hot and hot[0][0] < SHT_HOT_MIN:
            bad.append("humidity sensor U1501 is %.1f mm from the power part %s (limit %.0f, my figure; %d power parts nearer than that)" % (hot[0][0], hot[0][1], SHT_HOT_MIN, sum(1 for h in hot if h[0] < SHT_HOT_MIN)))
        bus = sorted((min(gap(qs["r"], rr(k)) for k in c["rects"]), c["id"]) for c in X.cor if c.get("amps", 0) >= SHT_BUS_A)
        if bus and bus[0][0] < SHT_BUS_MIN:
            bad.append("humidity sensor U1501 is %.1f mm from the %s bus (limit %.0f for buses of %.0f A or more, my figure)" % (bus[0][0], bus[0][1], SHT_BUS_MIN, SHT_BUS_A))
        info.append("  humidity sensor: %.0f mm from the vent; nearest power part %s %.1f mm; nearest bus of %.0f A or more %s" % (dv, hot[0][1] if hot else "-", hot[0][0] if hot else -1, SHT_BUS_A, ("%s %.1f mm" % (bus[0][1], bus[0][0])) if bus else "-"))
    return ("metal", bad, "PV-voltage pads %.0f mm or more from screw heads and rests; through-hole tails in the rail bands leave %.1f mm or more (%s); %s; humidity sensor within %.0f mm of the vent, %.0f mm from power parts, %.0f mm from buses" % (
        HV_METAL, TAIL_MARGIN, ", ".join("%s %.2f mm" % t for t in tails) or "none in a band", "Pi harness plug room clear of the Pi post" if has_post else "no Pi post on this outline", SHT_VENT_MAX, SHT_HOT_MIN, SHT_BUS_MIN)), info


# ---------------------------------------------------------------- stepped lid blocks, pedestals
def check_lid_steps(X):
    bad, rows = [], []
    steps = X.L.get("lid_steps", [])
    H = X.H
    top = [(p, q) for p, q in X.parts if p.side == "top"]
    pairs = [lb for p in X.P.values() for lb in p.lids]
    peds = [rr(p_) for p_ in (X.L.get("pedestals") or [])]
    bosses = [(a, H - 7.0, b, H) for a, b in X.L.get("bosses", [])] + [(X.O.ev(a), H - 7.0, X.O.ev(b), H) for a, b in ((X.O.d.get("lid_bosses") or {}).get("hinge_blocks_xb") or [])]
    for lb in pairs:
        st = [s for s in steps if set(s.get("fets", [])) == set(lb["fets"])]
        if not st:
            bad.append("no stepped lid block for the FET pair %s" % " + ".join(lb["fets"]))
            continue
        s = st[0]
        inner, outer = rr(s["inner"]), rr(s["outer"])
        if not (inner[0] >= outer[0] - 1e-6 and inner[1] >= outer[1] - 1e-6 and inner[2] <= outer[2] + 1e-6 and inner[3] <= outer[3] + 1e-6):
            bad.append("lid block %s: the 2.0 mm step is not inside the block" % s["name"])
        fh = []
        for f in lb["fets"]:
            q = X.byref[f][1]
            fh.append(q["h"])
            if not (q["body"][0] >= inner[0] - 1e-6 and q["body"][1] >= inner[1] - 1e-6 and q["body"][2] <= inner[2] + 1e-6 and q["body"][3] <= inner[3] + 1e-6):
                bad.append("lid block %s: %s is not wholly under the %.1f mm step" % (s["name"], f, LID_STEP["fet_clear"]))
        hi_in, hi_out, n_out = 0.0, 0.0, []
        for p, q in top:
            if ov(q["body"], inner, 1e-4):
                hi_in = max(hi_in, q["h"])
                if q["h"] > LID_STEP["fet_clear"] - LID_STEP["pad_min"] + 1e-6:
                    bad.append("lid block %s: %s (%.2f mm) under the %.1f mm step leaves under %.1f mm for the pad" % (s["name"], q["ref"], q["h"], LID_STEP["fet_clear"], LID_STEP["pad_min"]))
            elif ov(q["body"], outer, 1e-4):
                hi_out = max(hi_out, q["h"])
                n_out.append(q["ref"])
                if q["h"] > LID_STEP["cap_clear"] - LID_STEP["pad_min"] + 1e-6:
                    bad.append("lid block %s: %s (%.2f mm) under the %.1f mm step leaves under %.1f mm for the pad" % (s["name"], q["ref"], q["h"], LID_STEP["cap_clear"], LID_STEP["pad_min"]))
        pad_f = LID_STEP["fet_clear"] - min(fh)
        if LID_STEP["fet_clear"] - max(fh) < LID_STEP["pad_min"] - 1e-6 or pad_f > LID_STEP["pad_max"] + 1e-6:
            bad.append("lid block %s: pad on the FETs would be %.2f to %.2f mm (allowed %.1f to %.1f)" % (s["name"], LID_STEP["fet_clear"] - max(fh), pad_f, LID_STEP["pad_min"], LID_STEP["pad_max"]))
        if min(outer[2] - outer[0], outer[3] - outer[1]) < 6.0 - 1e-6:
            bad.append("lid block %s is under 6 x 6 mm" % s["name"])
        for pr in peds:
            if gap(outer, pr) < LID_STEP["ped_gap"] - 1e-6:
                bad.append("lid block %s is %.2f mm from a pedestal rectangle (%.1f wanted)" % (s["name"], gap(outer, pr), LID_STEP["ped_gap"]))
        for b in bosses:
            if gap(outer, b) < LID_STEP["boss_gap"] - 1e-6:
                bad.append("lid block %s is %.1f mm from a lid boss" % (s["name"], gap(outer, b)))
        for sc in X.screws:
            if pt_rect(sc["xb"], sc["yb"], outer) - 3.5 < LID_STEP["post_gap"] - 1e-6:
                bad.append("lid block %s is %.1f mm from the post of %s" % (s["name"], pt_rect(sc["xb"], sc["yb"], outer) - 3.5, sc["id"]))
        for o in st[1:] + [t for t in steps if t is not s]:
            if o is not s and ov(outer, rr(o["outer"]), 1e-4):
                bad.append("lid blocks %s and %s overlap" % (s["name"], o["name"]))
        rows.append("  %-28s 2.0 mm step Xb %6.2f..%6.2f, Yb %5.2f..%5.2f = %5.1f mm2 (FETs %.2f mm, pad %.2f mm, tallest under it %.2f)" % (
            s["name"], inner[0], inner[2], inner[1], inner[3], area(inner), max(fh), LID_STEP["fet_clear"] - max(fh), hi_in))
        rows.append("  %-28s 3.5 mm step Xb %6.2f..%6.2f, Yb %5.2f..%5.2f = %5.1f mm2 with the 2.0 mm step inside, %5.1f mm2 outside it (tallest under it %.2f mm, pad %.2f mm; %d parts)" % (
            "", outer[0], outer[2], outer[1], outer[3], area(outer), area(outer) - area(inner), hi_out, LID_STEP["cap_clear"] - hi_out, len(n_out)))
    for ped in X.L.get("pedestals") or []:
        ind = [q for p, q in X.inductors if ov(q["body"], rr(ped), 1e-4)]
        if ind and ped.get("clear") is not None:
            pad = ped["clear"] - max(q["h"] for q in ind)
            rows.append("  pedestal over %s: underside %.1f mm above the board, inductor %.1f mm, pad %.1f mm" % (ind[0]["ref"], ped["clear"], ind[0]["h"], pad))
            if not (PED_PAD[0] - 1e-6 <= pad <= PED_PAD[1] + 1e-6):
                bad.append("pedestal over %s: underside at %.1f mm leaves a %.1f mm pad on the %.1f mm inductor (%.1f to %.1f wanted: thermal.md assumes 1.0)" % (ind[0]["ref"], ped["clear"], pad, ind[0]["h"], PED_PAD[0], PED_PAD[1]))
            for p, q in top:
                if ov(q["body"], rr(ped), 1e-4) and q["h"] > ped["clear"] - PED_PAD[0] + 1e-6 and q not in ind:
                    bad.append("pedestal over %s: %s (%.1f mm) stands under it" % (ind[0]["ref"], q["ref"], q["h"]))
    return ("lid steps", bad, "%d FET pairs each under one stepped block: FETs wholly under the %.1f mm step with a %.1f to %.1f mm pad, nothing under the %.1f mm step taller than %.1f mm, clear of pedestals, bosses and screw posts; inductor pedestals leave a %.1f to %.1f mm pad" % (
        len(pairs), LID_STEP["fet_clear"], LID_STEP["pad_min"], LID_STEP["pad_max"], LID_STEP["cap_clear"], LID_STEP["cap_clear"] - LID_STEP["pad_min"], PED_PAD[0], PED_PAD[1])), ["stepped lid blocks and pedestals:"] + rows


POST_CLR = 0.5           # MY figure: rest post (4 mm round) or screw post (7 mm round) to an under-board module box or part (coordinator, fifth round: the
                         # enclosure build found rest (98.0, 20.25) inside the MCU block of R4_min; the old test only looked at part courtyards, without clearance)


def check_posts(X):
    bad, n = [], 0
    under = [p for p in X.P.values() if p.side == "bottom"]
    posts = [(s["id"], "rest", s["xb"], s["yb"], REST_R) for s in X.rests] + [(s["id"], "screw post", s["xb"], s["yb"], 3.5) for s in X.screws]
    for sid, what, x, y, rad in posts:
        for p in under:
            n += 1
            g = pt_rect(x, y, p.box) - rad
            if g < POST_CLR - 1e-6:
                gp = min(pt_rect(x, y, q["r"]) - rad for q in p.parts)
                bad.append("%s %s at (%.2f, %.2f), %.0f mm round, %s the under-board box of %s (Xb %.1f..%.1f, Yb %.1f..%.1f); nearest part courtyard %.2f mm; %.1f mm clear of the box wanted" % (
                    what, sid, x, y, 2 * rad, ("stands %.2f mm inside" % -g) if g < 0 else ("is %.2f mm from" % g), p.id, p.box[0], p.box[2], p.box[1], p.box[3], gp, POST_CLR))
    return ("posts", bad, "%d rests and %d screw posts each %.1f mm or more clear of every under-board module box (%s)" % (len(X.rests), len(X.screws), POST_CLR, ", ".join(p.id for p in under) or "none")), []


# ---------------------------------------------------------------- round 9: what an under-board block may not sit under
def check_under_parts(X):
    """Under-board module BOX against the other side: soldered lead pads (through-hole joints that are not parts), switch-node pads, inductor bodies,
    hot loops (module files' `hot_loops`: rectangle round the bodies of the loop's parts). Joints of through-hole PARTS, the inner-2 ground over the box and
    bottom buses through the box are tested in scripts/floorplan_pack.py ('under', 'corridors'); power via fields in the box in 'fields'."""
    bad, n = [], 0
    under = [p for p in X.P.values() if p.side == "bottom"]
    over = [p for p in X.P.values() if p.side != "bottom"]
    for p in under:
        b = p.box
        for lp in X.L.get("lead_pads", []):
            rad = lp.get("pad", 3.2) / 2
            for nm in ("plus", "minus"):
                n += 1
                g = pt_rect(lp[nm][0], lp[nm][1], b) - rad
                if g < LEADPAD_GAP - 1e-6:
                    bad.append("%s is %.2f mm from the soldered %s lead pad (%s) at (%.1f, %.1f): a through-hole joint; %.1f mm wanted" % (p.id, max(g, 0.0), lp.get("lead", "dock"), nm, lp[nm][0], lp[nm][1], LEADPAD_GAP))
        for o in over:
            sw = sorted({"%s.%s (%s)" % (q["ref"], d["n"], d["net"]) for q in o.parts for d in q["pads"] if d["net"] in X.switch_nets and gap(b, d["r"]) < UNDER_HAZ_GAP - 1e-6})
            n += 1
            if sw:
                bad.append("%s sits under the switch-node pad(s) %s of %s (%.1f mm in plan wanted, my figure)" % (p.id, ", ".join(sw[:4]) + (" (+%d)" % (len(sw) - 4) if len(sw) > 4 else ""), o.id, UNDER_HAZ_GAP))
            for q in o.parts:
                if re.match(r"L\d", q["ref"]) and q["kind"].startswith("L") and not q["kind"].startswith("LINK") and gap(b, q["body"]) < UNDER_HAZ_GAP - 1e-6:
                    bad.append("%s sits under the inductor %s of %s" % (p.id, q["ref"], o.id))
            for hl in o.mod.get("hot_loops") or []:
                qs = [q for q in o.parts if q["ref0"] in hl["parts"]]
                if not qs:
                    continue
                r = (min(q["body"][0] for q in qs), min(q["body"][1] for q in qs), max(q["body"][2] for q in qs), max(q["body"][3] for q in qs))
                n += 1
                if gap(b, r) < UNDER_HAZ_GAP - 1e-6:
                    bad.append("%s sits under the hot loop '%s' of %s (%s; Xb %.1f..%.1f, Yb %.1f..%.1f)" % (p.id, hl["name"], o.id, " ".join(q["ref"] for q in qs), r[0], r[2], r[1], r[3]))
    return ("under parts", bad, "%d under-board blocks (%s): none under a soldered lead pad, a switch-node pad, an inductor or a hot loop of the other side (%.1f mm in plan, my figure)" % (
        len(under), ", ".join(p.id for p in under) or "none", UNDER_HAZ_GAP)), []


LAST_CTX = None


def run(L, P, W, H, O=None):
    """All fifth-round checks: ([(name, bad, okmsg)], [report lines])."""
    global LAST_CTX
    import pack_checks6 as c6
    X = LAST_CTX = Ctx(L, P, W, H, O)
    res, lines = [], []
    for fn in (c6.check_flow, check_leads, check_fields, check_under, check_quiet, check_spacing, check_channels, check_metal, check_posts, check_under_parts, check_lid_steps):
        r, ln = fn(X)
        res += r if isinstance(r, list) else [r]
        lines += ln
    lines.append("switch nodes found (power net on an inductor pad with at most one capacitor): %s" % ", ".join(X.switch_nets))
    return res, lines
