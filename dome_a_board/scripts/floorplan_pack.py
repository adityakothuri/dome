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

Fourth issue (30 Nov 2026): depth limit 97 with 92 preferred (enclosure answer 3); the top-edge screw (60, 88.5) may stand at (80, 88.5), a ninth post is
allowed in Xb 90..106, Yb 40..50 and the reach is printed with and without it; a second set of lid blocks (3.5 mm above the board, 2.2 mm parts under
them) is checked beside the first; through-hole pads of another net stop a TOP corridor too; three more small lanes are required (TS, P1_SENSE, P2_SENSE);
the USB pair must name its reference layer (top over inner 1, or bottom next to a solid inner 2). Layouts are written by scripts/floorplan_gen.py.
Third issue (30 Nov 2026, after CRITIC 2026-11-30_modules_and_layout_P section 5). Limits come from repo files or the coordinator's notes
(named at the constants); the ones that are MY figures are grouped under "MY figures" and printed with their check.
Checks (exit status 1 if any FAIL in any layout):
  modules      every module file placed once (one variant per group; `dropped` lists blocks the layout leaves out); NO MIRROR
  depth        board depth within 97 (92 preferred: a deeper layout is printed as such)
  inside       boxes inside the board; every part BODY 1.0 mm from the outline
  overlap      no two boxes on the same side overlap
  stretch      edge connectors at rot 0 in their plug-room stretch, battery header in its window, 1 mm between neighbours
  screws       the enclosure's eight M3 screws (CAD_SYNC exchange 26; fourth round: alternative (80, 88.5), ninth post), each within 5 mm of its position; no part courtyard in the
               6.5 mm keep-out (top) or under the 7 mm post (underside). Screws standing in a module's routing room are named
  reach        no board point further than 45 mm from a screw
  rests        not under a solder joint or an underside part, not in a rail band; a rest or screw near every edge connector
  pedestal     rectangles hold no header, no jumper and nothing that COUNTS over 9.0 mm (top-entry GH = 7.3 mated + 5 wire;
               jumper header 8.6); both power inductors are under one
  lid blocks   every FET pair's block (from the module) is listed in the layout, 6 x 6 mm or more, nothing over 1.2 mm under it,
               3 mm from lid bosses and screw posts
  bosses       two 9 mm bosses 100 to 130 mm apart; parts under them within the boss height (mated heights)
  access       coin cell path on the board with NOTHING of any net in it (no box, pad, top copper, part); humidity sensor at an
               edge, near the vent end, away from hot parts; USB-C vertical or at an edge
  under        underside modules: height, 1 A, bands, 0.5 mm from solder joints, lead zone, NO inner-2 run over them;
               nothing takes the Pi buck's bottom copper
  ground       star ground point stated, by the battery minus pin; MCU away from both
  corridors    required buses and small lanes present; widths tested against the SUM of the currents on shared copper
               (IPC-2221 as state/calcs/trace_widths.py); junctions balance; inner and bottom runs clear of through-hole pads
               and courtyards, lid-block via fields and thermal-pad ICs; PV clearance; ends joined; length against port distance
  returns      a ground-return corridor for every bus of 1 A or more, sized and not much longer than the bus; the bottom ground
               fill stays in one piece (1 mm grid; bottom buses, foreign through-hole pads and screw posts cut it)
  flow         no power chain runs back along Xb (mega prompt 19.1)
  zones        hot blocks apart; crystal / ADC parts away from switch nodes; PV-voltage pads away from low-voltage connectors
  leads        every GH lead header has a lead entry and is within LEAD_MAX of the lead's start
Reported: fill, parts counting over 5 mm with positions (rule 1.4), lid blocks, bus table with returns, distances.
"""
import glob
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import outline  # noqa: E402
MODS = os.path.join(ROOT, "state", "placement", "modules")
if os.environ.get("PACK_MODS"):      # re-check of an older layout against the module files it was drawn with (out/tmp/modules_R4 for R4_min)
    MODS = os.environ["PACK_MODS"]
OUT = os.path.join(ROOT, "out")

MAXBAD = int(os.environ.get("PACK_MAXBAD", 8))   # findings printed per check (scripts/pack_seed_faults.py prints them all; PACK_MAXBAD=999 for a full list)
BOARD_W = 174.0          # refs/pcb_envelope_v3/board_envelope_v3.json board.w
DEPTH_NOW = 66.5         # same file, board.h
DEPTH_PREF = 92.0        # enclosure answer 3 of 30 Nov (second round): the depth the shell is being built to
DEPTH_MAX = 97.0         # coordinator, fourth round (enclosure answer 3): "depth up to 97 hits nothing on the enclosure side and costs height only
                         # (kit 5.2 mm taller); 92 is still preferred". The limit was 92 in the third round; a layout over 92 is printed as such.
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
TH_KINDS = ("MINIFIT", "MICROFIT", "JSTVH", "FUSEHOLDER", "HDR2", "USBC", "TP2")      # round 36: + JSTVH (J1201 JST B2PS-VH, its own kind since round 36)  # footprints with solder joints under the board (USBC shell legs: assumed)
CONN_KINDS = ("MINIFIT", "MICROFIT", "JSTVH", "GH_", "USBC", "COIN", "PADS4", "HDR2")
GH_MATED = 7.3           # connectors.md slot 7: top-entry GH mated height
REST_NEAR = 12.0         # a rest this close to each edge connector's box (my figure for "near each plug group")
REST_MID = 12.0          # a rest this close to the pedestal centre
NO_BOTTOM_BUS = "pedestal contact zone"   # my limit: a bottom-layer bus may not run under a power stage's contact zone (thermal-via field)
SHT_EDGE = 1.0           # my figure: humidity sensor courtyard this close to the outline counts as "at a board edge" (plus EDGE)
# LEAD_MAX, lead start points and exceptions: scripts/pack_checks5.py (fifth round: the checker owns them, the layout cannot set them)
RHO, T_CU = 1.72e-8, 35e-6   # as CRITIC 2026-11-29_floorplan H2 [calc]
# required buses: (id, need mm on 1 oz outer copper from state/calcs/trace_widths.md, amps)
REQUIRED = [
    ("PV_CONN_P", 3.1, 7.3), ("PV_NEG", 3.1, 7.3), ("PV_POS", 3.1, 7.3), ("VBAT_SYS", 3.5, 8.0), ("BATA", 2.9, 7.0),
    ("BAT_BANK_P1", 6.1, 12.0), ("BAT_BANK_P2", 6.1, 12.0), ("PORT1", 6.1, 12.0), ("PORT2", 6.1, 12.0),
    ("VLOAD_PI", 0.8, 2.7), ("VLOAD_SL", 3.2, 7.5), ("VLOAD_SP", 2.9, 6.8), ("SL_VIN", 3.2, 7.5), ("SL_OUT", 0.6, 2.2),
    ("5V_PI", 1.8, 5.0), ("SP1_OUT", 1.1, 3.4), ("SP2_OUT", 1.1, 3.4)]
SL_DIRECT_A = 6.0        # round 13, LIMIT CHANGE (PACKING.md R13 table): without the boost (DECISIONS D-022) the Starlink bus is sized for 6 A, not the boost's 7.5 A input:
                         # state/calcs/starlink_direct.md section 2 / 4 (60 W at 10 V = 6.00 A, the highest row of the connector table; 5 A design, breaker for a 5 A load)
                         # and its line 217 ("must be redrawn for 6 A"). Width by the formula of trace_widths.py (no 6 A row in trace_widths.md).


def required_for(no_boost):
    """REQUIRED with the Starlink input buses at SL_DIRECT_A when the layout drops the boost."""
    if not no_boost:
        return list(REQUIRED)
    w6 = math.ceil(width_for(SL_DIRECT_A, True) * 10 - 1e-9) / 10.0
    return [(i, w6, SL_DIRECT_A) if i in ("VLOAD_SL", "SL_VIN") else (i, w, a) for i, w, a in REQUIRED]


REQUIRED_2PACK = [("BATA2", 2.9, 7.0)]   # round 7: second battery-A lead, header J321 to fuse F321 (two_pack_a.md: 7 A per pack, 18 AWG); asked only when J321 is placed
INNER = {"SL_OUT": 4.0, "SP1_OUT": 6.0, "SP2_OUT": 6.0, "VLOAD_PI": 5.0, "5V_PI": 11.0}  # inner 0.0152 mm widths, trace_widths.md
SWITCH_NODE_PARTS = ("L101", "Q101", "Q102", "Q103", "Q104", "L1201", "Q1203", "Q1204", "L1001", "U1001", "L701", "U701")
HOT_PARTS = ("L101", "Q101", "Q102", "Q103", "Q104", "L1201", "Q1203", "Q1204", "L1001", "U1001", "Q1201", "Q1202")


def load_modules():
    return {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(os.path.join(MODS, "*.json"))}


SCREWS_FIXED = [(35.2, 8.0), (160.0, 8.0), (3.5, 30.0), (170.5, 30.0), (3.5, 88.5), (170.5, 88.5), (60.0, 88.5), (104.5, 88.5)]  # CAD_SYNC exchange 26
SCREW_MOVE = 5.0         # each may move up to 5 mm (exchange 26)
# coordinator, fourth round (enclosure answers 1 and 2): the top-edge screw at (60, 88.5) may stand at (80, 88.5) instead; a NINTH post is allowed
# anywhere in Xb 90..106, Yb 40..50 (default (98, 45); 7 mm round underneath, 6.5 mm circle on top). The reach is printed with and without it.
SCREW_ALT = {(60.0, 88.5): [(80.0, 88.5)]}
NINTH_BOX = (90.0, 40.0, 106.0, 50.0)
LID_B_H, LID_B_PAD, LID_B_CLEAR = 2.2, 1.5, 3.5   # enclosure answer 4: a lid block 3.5 mm above the board over 2.2 mm ceramics, 1.5 mm pad (second rule, reported beside the first)
WIRE_ALLOW = 5.0         # coordinator, third round: top-entry headers count as mated height + 5 mm of wire
JUMPER_H = 8.6           # pz254v-11-02p.md: pin header 8.6 mm above the board; shunt height NOT FOUND there
LID_MIN, LID_H, LID_CLEAR = 6.0, 1.2, 3.0   # enclosure side, third round: blocks >= 6 x 6 mm, nothing over 1.2 mm inside, 3 mm from a boss or a screw post
LEAD_ZONE = (117.0, 174.0, 8.0)   # exchange 22: under 8 mm clear under the board between Xb 117 and 174 (leads cross)
PIBUCK_CU = 15.0         # thermal.md section 5 priority 7: about 15 x 15 mm of unbroken copper round the Pi buck on both outer layers
DT, T_OUT, T_IN = 20.0, 0.035, 0.0152   # state/calcs/trace_widths.py
# ---- MY figures (no repo file gives them); each is printed with the check that uses it
MCU_STAR_MIN = 15.0      # MCU package to the star ground point and to the battery minus pin, plan view
HOT_GAP = 3.0            # between the boxes of two hot blocks
HOT_MODS = ("b01_charger", "b10_pi", "b12_boost", "b07_aon")
SHT_VENT_MAX = 30.0      # humidity sensor to the left (vent) end
SHT_HOT_MIN = 25.0       # humidity sensor to the nearest hot part
HV_V = 30.0              # a net above this (intent `v`) counts as a PV-voltage net
HV_CONN_GAP = 3.0        # PV-voltage pad to a low-voltage connector pad (creepage for 60 V coated is NOT SET in state/SPEC.md)
PLUG_GAP = 1.0           # between the courtyards of neighbouring edge connectors
# DOUBLE_BACK and the power chains: scripts/pack_checks5.py (chains are derived from the pad nets, both axes)
DETOUR = (1.5, 10.0)     # a bus may be 1.5 x the Manhattan distance of its ports + 10 mm long
RETURN_LEN = (1.3, 10.0)  # a return path may be 1.3 x its bus + 10 mm long
GND_ISLAND = 25.0        # mm2: a separate bottom ground region this large or larger is a cut
QUIET_MIN = 10.0         # crystal / ADC parts to the nearest switch-node part, plan view
SMALL_LANES = [("AON_PV", "PV_POS to the always-on buck's solar leg"), ("AON_BAT", "VBAT_SYS to the always-on buck's battery leg"), ("3V3_AON", "+3V3_AON from the always-on buck to the MCU"),
               ("5V_AM", "+5V_PI to the AudioMoth port"), ("USB", "USB pair, service socket to the MCU"),
               # added in the fourth round (CRITIC M8, M10, M11 and the coordinator's list): sense lines that leave their module
               ("TS", "pack-A NTC line CHG_TS, header J101 at the hub to the charger"), ("P1_SENSE", "port 1 sense lines to the shared references / ADC and the MCU"),
               ("P2_SENSE", "port 2 sense lines to the shared references / ADC and the MCU")]


def width_for(amps, outer=True):
    """state/calcs/trace_widths.py: IPC-2221B, 20 C rise."""
    k = 0.048 if outer else 0.024
    a = (amps / (k * DT ** 0.44)) ** (1 / 0.725)
    return a / ((T_OUT if outer else T_IN) / 0.0254) * 0.0254


def eff_h(q):
    """Height that counts under a lid feature: mated height + wire for top-entry GH headers, the real height of jumper headers."""
    if q["kind"].startswith("GH_"):
        return GH_MATED + WIRE_ALLOW
    if q["kind"].startswith("HDR2"):
        return max(q["h"], JUMPER_H)
    return q["h"]


_INTENT = {}


def intent():
    if not _INTENT:
        import yaml
        nets, nv = {}, {}
        for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "*.yaml"))):
            d = yaml.safe_load(open(f)) or {}
            for n, v in (d.get("nets") or {}).items():
                for pin in (v or {}).get("pins", []):
                    r, pn = str(pin).split(".", 1)
                    nets[(r, pn)] = n
                if (v or {}).get("v") is not None:
                    nv[n] = max(nv.get(n, 0), float(v["v"]))
            for n, v in (d.get("shared") or {}).items():
                if isinstance(v, dict) and v.get("v") is not None:
                    nv[n] = max(nv.get(n, 0), float(v["v"]))
        _INTENT.update(nets=nets, v=nv)
    return _INTENT


NET_ALIAS = {}           # round 11 (DECISIONS D-022 item 1): set by scope_alias() from the layout's `dropped` list; empty for every layout that keeps the boost
BOOST_MOD = "b12_boost_a"


def scope_alias(dropped):
    """D-022: with the 30 V boost removed the Starlink header is fed by the switch output. The header's pads carry the name SL_OUT in the module file
    (state/intent is not edited); on a layout that drops the boost they are the switch output net SL_VIN."""
    global NET_ALIAS
    NET_ALIAS = {"SL_OUT": "SL_VIN"} if BOOST_MOD in set(dropped or ()) else {}
    return NET_ALIAS


def shift_ref(ref, off):
    import re
    m = re.match(r"([A-Z]+)(\d+)$", ref)
    return "%s%d" % (m.group(1), int(m.group(2)) + off) if m else ref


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
        self.box = (self.x0, self.y0, self.x1, self.y1)
        self.face, self.out = None, None
        self.parts = []
        off = 0
        inst = {}
        if mod.get("instances"):
            idx = {"1": 0, "R": 0, "2": 1, "L": 1}.get(str(pl.get("instance", "1")), 0)
            inst = mod["instances"][idx]
            off = inst["ref_offset"]
        # round 7: a PROVISIONAL instance (second battery-A stage / header, state/calcs/two_pack_a.md section 6) is not in the intent: its references
        # are the first instance's + ref_offset (single exceptions in ref_map), its nets are renamed by the instance's net_map (regex, replacement)
        import re as _re
        rmap, nmap = inst.get("ref_map") or {}, inst.get("net_map") or []
        self.provisional = bool(inst.get("provisional"))

        def nren(n):
            if n in NET_ALIAS:
                return NET_ALIAS[n]
            if n in ren:
                return ren[n]
            for rx, to in (nmap if n else []):
                if _re.search(rx, n):
                    return _re.sub(rx, to, n)
            return n

        def rref(r):
            r2 = shift_ref(r, off) if off else r
            return rmap.get(r2, r2)
        ren = {}
        if off:
            N = intent()["nets"]
            for (r, pn), n in N.items():
                r2 = shift_ref(r, off)
                if any(p["ref"] == r for p in mod["parts"]) and (r2, pn) in N:
                    ren[n] = N[(r2, pn)]
        self.ren = ren
        for p in mod["parts"]:
            cx, cy = self.pt(p["x"], p["y"])
            sw = (p["rot"] + self.rot) % 180 != 0
            w, l = (p["courtyard_l"], p["courtyard_w"]) if sw else (p["courtyard_w"], p["courtyard_l"])
            bw, bl = (p["l"], p["w"]) if sw else (p["w"], p["l"])
            pads = []
            for q in p.get("pads", []):
                px, py = self.pt(q["x"], q["y"])
                pw, ph = (q["w"], q["h"]) if self.rot % 180 == 0 else (q["h"], q["w"])
                pads.append(dict(n=q["n"], net=nren(q["net"]), x=px, y=py, th=q["th"], r=(px - pw / 2, py - ph / 2, px + pw / 2, py + ph / 2)))
            self.parts.append(dict(ref=rref(p["ref"]), ref0=p["ref"], kind=p["kind"], h=p["h"], cx=cx, cy=cy, r=(cx - w / 2, cy - l / 2, cx + w / 2, cy + l / 2),
                                   body=(cx - bw / 2, cy - bl / 2, cx + bw / 2, cy + bl / 2), pads=pads))
        self.lids = []
        for lb in (mod.get("extra_checks") or {}).get("lid_blocks", []):
            a, b = self.pt(*lb["rect"][0]), self.pt(*lb["rect"][1])
            self.lids.append(dict(name="%s: %s" % (self.id, lb["name"]), fets=lb["fets"], r=(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))))
        self.ports = [dict(p, bx=self.pt(p["x"], p["y"])[0], by=self.pt(p["x"], p["y"])[1]) for p in mod["ports"]]
        if self.edge_y is not None:      # edge connector: the board edge is the module line y = edge_y, the plug leaves toward -y (turned with the module)
            ex, ey = self.pt(self.w / 2, self.edge_y)
            fx, fy = self.pt(self.w / 2, self.edge_y - 1.0)
            self.face, self.out = (ex, ey), (int(round(fx - ex)), int(round(fy - ey)))
            self.box = (min(self.x0, ex), min(self.y0, ey), max(self.x1, ex), max(self.y1, ey))
        self.keep = []
        # round 13 (CRITIC 2026-11-30_layout_G1 C1, H1): a module DECLARES its bus copper and its free channels as keep-outs whose text starts with
        #   "LANE name=<id> net=<NET> amps=<A> layer=<top|bottom> dir=<x|y> node=<REF> :: text"   copper of that net the module reserves for bus current
        #   "CHANNEL layer=<top|bottom> :: text"                                                   a strip of the box a foreign bus may cross
        # (two LANE entries of one name on top and bottom = a doubled lane). scripts/pack_checks6.py tests them; nothing else may be read from the layout.
        self.lanes, self.channels = [], []
        for k in mod["keepouts"]:
            a, b = self.pt(k["x0"], k["y0"]), self.pt(k["x1"], k["y1"])
            r_ = (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
            self.keep.append(dict(what=k["what"], r=r_))
            head = k["what"].split("::")[0].split()
            kv = dict(t.split("=", 1) for t in head[1:] if "=" in t)
            if head and head[0] == "LANE":
                d_ = kv.get("dir", "x")
                if self.rot % 180:
                    d_ = "y" if d_ == "x" else "x"
                self.lanes.append(dict(name=kv["name"], net=nren(kv["net"]), amps=float(kv["amps"]), layer=kv.get("layer", "top"), dir=d_, node=rref(kv["node"]) if kv.get("node") else None, r=r_, module=self.id))
            elif head and head[0] == "CHANNEL":
                self.channels.append(dict(layer=kv.get("layer", "top"), r=r_))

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
            if p["ref"] == ref or (p["ref0"] == ref and not self.provisional):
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


RAILS = "default"      # round 11: set from the outline file by set_outline(); "default" = the 174 mm envelope's bands, None = the outline has none


def set_outline(O):
    """Round 11: take the rail bands from the outline (Outline.env): typed figures for every outline of rounds 2 to 10, absent on a free outline (G1)."""
    global RAILS
    RAILS = O.env("rail_bands", "default")


def band_hit(r, left):
    """True if rectangle r touches the rail band (parallelogram) on the right (left=False) or its mirror about Xb 87."""
    if RAILS is None:
        return False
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
    O = outline.load(L)      # round 6: the outline is a polygon (disjoint rectangles) from an outline file; W / H below are the band's width and top edge
    set_outline(O)
    res, info = [], []

    def grow_in(r, m, out):
        """r grown by m on every side except the side the plug leaves by."""
        return (r[0] - (0 if out == (-1, 0) else m), r[1] - (0 if out == (0, -1) else m), r[2] + (0 if out == (1, 0) else m), r[3] + (0 if out == (0, 1) else m))
    NV = intent()["v"]

    def add(name, bad, okmsg):
        res.append((name, not bad, "; ".join(bad[:MAXBAD]) + (" (+%d more)" % (len(bad) - MAXBAD) if len(bad) > MAXBAD else "") if bad else okmsg))

    scope_alias(L.get("dropped"))
    no_boost = BOOST_MOD in set(L.get("dropped", []))
    P = {}
    bad_mod = []
    for pl in L["modules"]:
        if pl["module"] not in mods:
            bad_mod.append("unknown module %s" % pl["module"])
            continue
        P[pl["id"]] = Placed(pl, mods[pl["module"]])
        if pl.get("mirror"):
            bad_mod.append("%s (%s) is MIRRORED: a part cannot be mirrored, the arrangement shown cannot be built (CRITIC C1)" % (pl["id"], pl["module"]))
    reserved = L.get("reserved", [])
    boxes = [(p.id, p.side, p.box) for p in P.values()] + [(r["id"], r.get("side", "top"), (r["xb0"], r["yb0"], r["xb1"], r["yb1"])) for r in reserved]
    screws, rests = L.get("screws", []), L.get("rests", [])
    bosses = [tuple(b) for b in L.get("bosses", BOSSES)]
    LB = O.d.get("lid_bosses")      # round 14: outline U4 (CAD_SYNC exchange 59): two hinge blocks and two plain bosses on the top wall, positions fixed by the enclosure
    hinge = [tuple(O.ev(v) for v in r) for r in LB["hinge_blocks_xb"]] if LB else []
    peds = L.get("pedestals") or ([L["pedestal"]] if L.get("pedestal") else [])
    dropped = set(L.get("dropped", []))
    top_parts = [(p, q) for p in P.values() if p.side == "top" for q in p.parts]
    bot_parts = [(p, q) for p in P.values() if p.side == "bottom" for q in p.parts]
    allpads = [(p, q, d) for p in P.values() for q in p.parts for d in q["pads"]]
    thpads = [(p, q, d) for p, q, d in allpads if d["th"]]

    def find(ref):
        for p in P.values():
            q = p.part(ref)
            if q:
                return p, q
        return None, None

    # ---- modules: completeness and no mirroring
    bad = list(bad_mod)
    use = {}
    for p in P.values():
        use[p.pl["module"]] = use.get(p.pl["module"], 0) + 1
    groups = {}
    for n, m in mods.items():
        if m.get("variant_group"):
            groups.setdefault(m["variant_group"], []).append(n)
        elif n not in dropped:
            want = len(m["instances"]) if m.get("instances") else 1
            if n == "conn_dock":      # round 8: a dock lead that is SOLDERED (the layout's lead_pads) has no header (enclosure exchanges 36 / 39: soldered dock leads accepted)
                want -= len(L.get("lead_pads", []))
            if use.get(n, 0) != want:
                bad.append("%s placed %d times, wanted %d" % (n, use.get(n, 0), want))
        elif use.get(n, 0):
            bad.append("%s is listed as dropped but is placed" % n)
    for g, ns in groups.items():
        if all(n in dropped for n in ns) and not any(use.get(n, 0) for n in ns):
            continue      # round 11 (D-022): a whole variant group may be out of scope (the boost), if the layout says so in `dropped`
        if sum(use.get(n, 0) for n in ns) != 1:
            bad.append("variant group %s: %d placed, wanted exactly one of %s" % (g, sum(use.get(n, 0) for n in ns), sorted(ns)))
    add("modules", bad, "%d modules, each module file placed once (one variant per group), none mirrored%s" % (len(P), ("; DROPPED by the layout: " + ", ".join(sorted(dropped))) if dropped else ""))

    dmax, dpref = O.d.get("D_max"), O.d.get("D_pref")
    if dmax is not None:
        add("depth", ["board depth %.1f is over the enclosure's limit %.1f by %.1f mm" % (H, dmax, H - dmax)] if H > dmax + 1e-9 else [],
            "depth %.1f (limit %.1f; preferred %.1f%s)" % (H, dmax, dpref or dmax, ": this layout is %.1f mm OVER the preferred depth" % (H - dpref) if dpref and H > dpref + 1e-9 else ""))
    else:
        add("depth", [], "band depth %.1f; outline %s, %.0f mm2 (the outline file sets no depth limit: the depth is what is being looked for)" % (H, O.name, O.area))

    bad = []
    for i, s, b in boxes:
        out_ = P[i].out if (i in P and P[i].face) else None
        if not O.rect_inside(grow_in(b, EDGE - 1e-6, out_), 0.0):
            bad.append("%s reaches %.2f mm past the allowed area (Xb %.1f..%.1f, Yb %.1f..%.1f)" % (i, O.over(grow_in(b, EDGE, out_)), b[0], b[2], b[1], b[3]))
    for p, q in top_parts + bot_parts:   # part bodies 1.0 mm from the outline (mega prompt 19.3), from the body, not the courtyard; an edge connector's own plug side excepted
        if not O.rect_inside(grow_in(q["body"], 1.0 - 1e-6, p.out if p.face else None), 0.0):
            bad.append("%s body is %.2f mm from the outline (1.0 needed)" % (q["ref"], O.edge_dist(q["body"])))
    add("inside", bad, "every box inside the board, %.2f mm or more from the outline; every part body 1.0 mm or more" % EDGE)

    bad = []
    for a in range(len(boxes)):
        for b in range(a + 1, len(boxes)):
            if boxes[a][1] == boxes[b][1] and ov(boxes[a][2], boxes[b][2]):
                ra, rb = boxes[a][2], boxes[b][2]
                bad.append("%s / %s (%s) by %.1f x %.1f mm" % (boxes[a][0], boxes[b][0], boxes[a][1], min(ra[2], rb[2]) - max(ra[0], rb[0]), min(ra[3], rb[3]) - max(ra[1], rb[1])))
    add("overlap", bad, "no two boxes on the same side overlap (%d boxes)" % len(boxes))

    # ---- edge connectors on the plug-capable edge stretches of the outline (round 6: any edge, both axes, plug room), gaps between plugs
    bad, spans = [], []
    SIDE = {(0, -1): "S", (-1, 0): "XMIN", (1, 0): "XMAX", (0, 1): "N"}
    for p in P.values():
        if p.edge_y is None:
            continue
        key = p.pl["module"] + ((":" + p.pl["instance"]) if p.pl["module"] == "conn_dock" else "")
        side = SIDE.get(p.out)
        horiz = side in ("S", "N")
        at = p.face[1] if horiz else p.face[0]
        lo_, hi_ = (p.box[0], p.box[2]) if horiz else (p.box[1], p.box[3])
        if p.side != "top":
            bad.append("%s is not on top" % p.id)
        es = [e for e in O.plug if e["side"] == side and abs(e["at"] - at) <= 0.011]
        if not es:
            bad.append("%s: its mating face (%.2f, %.2f), plug leaving toward %s, lies on no plug-capable edge of the outline%s" % (p.id, p.face[0], p.face[1], side, " (box starts at Yb %.2f, its set-back needs %.2f)" % (p.y0, -p.edge_y) if side == "S" else ""))
            spans.append((p.id, lo_, hi_, "off the edge", p.box, side, at))
            continue
        ok_e = sorted([e for e in es if "allow" not in e or key in e["allow"]], key=lambda e: e["from"])
        runs = []
        for e in ok_e:      # neighbouring allowed stretches form one run: a plug may straddle them
            if runs and e["from"] <= runs[-1][1] + 1e-6:
                runs[-1][1] = max(runs[-1][1], e["to"])
                runs[-1][2] = min(runs[-1][2], e.get("room", 0))
            else:
                runs.append([e["from"], e["to"], e.get("room", 0)])
        run = next((r_ for r_ in runs if lo_ >= r_[0] - 1e-6 and hi_ <= r_[1] + 1e-6), None)
        if run is None:
            bad.append("%s plug span %s %.1f..%.1f is outside its stretch %s (%s)" % (p.id, "Xb" if horiz else "Yb", lo_, hi_, " / ".join(e["id"] for e in ok_e) or "(none allowed on this edge)", "; ".join("%.1f..%.1f" % (r_[0], r_[1]) for r_ in runs) or "-"))
        else:
            kind = p.parts[0]["kind"]
            need = next((v for k_, v in sorted(outline.PLUG_ROOM.items(), key=lambda t: -len(t[0])) if kind.startswith(k_)), None)
            if not O.legacy and need is not None and run[2] < need - 1e-6:
                bad.append("%s (%s) needs %.2f mm in front of its mating face (connectors.md section 13), its stretch has %.1f" % (p.id, kind, need, run[2]))
            if not O.legacy and need is None:
                bad.append("%s (%s): plug room not on file" % (p.id, kind))
            if not O.legacy and need is not None:
                # round 14 (seeded-fault gap a): the plug room itself, the plug's span x the room connectors.md asks in front of the face, must be free of
                # the board (another part of the outline) and of every neighbour that stands above our board's top plane (outline `neighbours`, h > 0)
                rm = ((lo_, at - need, hi_, at) if side == "S" else (lo_, at, hi_, at + need)) if horiz else ((at - need, lo_, at, hi_) if side == "XMIN" else (at, lo_, at + need, hi_))
                cov = O.cover((rm[0] + 1e-3, rm[1] + 1e-3, rm[2] - 1e-3, rm[3] - 1e-3))
                if cov > 1e-3:
                    bad.append("%s: its plug room (%s %.1f..%.1f, %.2f mm in front of the face) runs into the board itself (%.1f mm2 of the outline in it)" % (p.id, "Xb" if horiz else "Yb", lo_, hi_, need, cov))
                for nb in O.d.get("neighbours", []):
                    nr = tuple(O.ev(v) for v in nb["rect"])
                    if float(nb.get("h", 0)) > 0 and ov(rm, nr, 1e-6):
                        bad.append("%s: its plug room (%s %.1f..%.1f, %.2f mm in front of the face) runs into the neighbour '%s' (%s)" % (p.id, "Xb" if horiz else "Yb", lo_, hi_, need, nb.get("id", "?"), nb.get("note", nb.get("what", ""))[:60]))
        win = (O.d.get("windows") or {}).get(key)
        if win and (lo_ < win[0] - 1e-6 or hi_ > win[1] + 1e-6):
            bad.append("%s plug span Xb %.1f..%.1f is outside the battery window (Xb %.0f..%.0f)" % (p.id, lo_, hi_, win[0], win[1]))
        inside = [e["id"] for e in es if lo_ >= e["from"] - 1e-6 and hi_ <= e["to"] + 1e-6]
        spans.append((p.id, lo_, hi_, inside[0] if inside else "straddles", p.box, side, at))
    sp = sorted(spans, key=lambda t: (t[5] or "", t[6], t[1]))
    for a_, b_ in zip(sp, sp[1:]):
        if a_[5] == b_[5] and abs(a_[6] - b_[6]) < 0.011 and b_[1] - a_[2] < PLUG_GAP - 1e-6:
            bad.append("%s and %s are %.2f mm apart (plug and finger room: %.1f, my figure)" % (a_[0], b_[0], b_[1] - a_[2], PLUG_GAP))
    add("stretch", bad, "all %d edge connectors with their mating face on a plug-capable edge stretch of the outline, inside it%s, %.1f mm or more between neighbours" % (len(spans), "" if O.legacy else ", with the plug room connectors.md asks, that room free of the board and of raised neighbours (round 14)", PLUG_GAP))

    # ---- screws: the enclosure's eight, fixed keep-outs
    bad, moved = [], []
    used = set()
    fixed = SCREWS_FIXED if O.legacy else [tuple(O.ev(c) for c in v) for v in (O.d.get("screws_fixed") or [])]      # round 15: "D-3.5" style values (posts that move with the depth)
    alt_ = SCREW_ALT if O.legacy else {tuple(float(v) for v in k_.split(",")): [tuple(a_) for a_ in v_] for k_, v_ in (O.d.get("screw_alt") or {}).items()}
    nbox = NINTH_BOX if O.legacy else O.d.get("ninth_box")
    for k, (nx, ny) in enumerate(fixed):
        alts = [(nx, ny)] + alt_.get((nx, ny), [])
        near = [(math.hypot(s["xb"] - ax, s["yb"] - ay), s, (ax, ay)) for s in screws for ax, ay in alts if math.hypot(s["xb"] - ax, s["yb"] - ay) <= SCREW_MOVE + 1e-6 and s["id"] not in used]
        if not near:
            bad.append("no screw within %.0f mm of the enclosure's position (%.1f, %.1f)%s" % (SCREW_MOVE, nx, ny, " or its alternative (%.1f, %.1f)" % alts[1] if len(alts) > 1 else ""))
        else:
            d, sc, at = min(near, key=lambda t: t[0])
            used.add(sc["id"])
            if at != (nx, ny):
                moved.append("%s (%.1f, %.1f) stands at the ALTERNATIVE (%.1f, %.1f) for (%.1f, %.1f), moved %.1f mm from it" % (sc["id"], sc["xb"], sc["yb"], at[0], at[1], nx, ny, d))
            elif d > 0.05:
                moved.append("%s (%.1f, %.1f) moved %.1f mm from (%.1f, %.1f)" % (sc["id"], sc["xb"], sc["yb"], d, nx, ny))
    ninth = [s for s in screws if s["id"] not in used] if fixed else []
    NINTH_BOX_ = nbox or (-1e9, -1e9, 1e9, 1e9)
    for s9 in ninth:
        if not (NINTH_BOX_[0] - 1e-6 <= s9["xb"] <= NINTH_BOX_[2] + 1e-6 and NINTH_BOX_[1] - 1e-6 <= s9["yb"] <= NINTH_BOX_[3] + 1e-6):
            bad.append("%s (%.1f, %.1f) is neither one of the enclosure's eight nor inside the ninth-post window Xb %.0f..%.0f, Yb %.0f..%.0f" % ((s9["id"], s9["xb"], s9["yb"]) + (NINTH_BOX[0], NINTH_BOX[2], NINTH_BOX[1], NINTH_BOX[3])))
    if len(ninth) > 1:
        bad.append("%d extra posts, one ninth post is allowed" % len(ninth))
    if ninth:
        moved.append("NINTH post %s at (%.1f, %.1f)" % (ninth[0]["id"], ninth[0]["xb"], ninth[0]["yb"]))
    if fixed and len(screws) - len(ninth) != len(fixed):
        bad.append("%d of the enclosure's %d screws are in the layout" % (len(screws) - len(ninth), len(fixed)))
    if not screws:
        bad.append("no screws in the layout")
    in_box = []
    for s in screws:
        if not O.rect_inside((s["xb"] - SCREW_KEEP / 2, s["yb"] - SCREW_KEEP / 2, s["xb"] + SCREW_KEEP / 2, s["yb"] + SCREW_KEEP / 2), -1e-6):
            bad.append("%s keep-out leaves the board" % s["id"])
        for plist, lim, what in ((top_parts, SCREW_KEEP / 2, "keep-out"), (bot_parts, SCREW_POST / 2, "post")):
            for p, q in plist:
                d = pt_rect(s["xb"], s["yb"], q["r"])
                if d < lim - 1e-6:
                    bad.append("%s (%s) is %.2f mm inside the %s of %s" % (q["ref"], p.id, lim - d, what, s["id"]))
        for r in reserved:
            if pt_rect(s["xb"], s["yb"], (r["xb0"], r["yb0"], r["xb1"], r["yb1"])) < SCREW_KEEP / 2 - 1e-6:
                bad.append("%s is inside the keep-out of %s" % (r["id"], s["id"]))
        for p in P.values():
            if pt_rect(s["xb"], s["yb"], p.box) < 1e-6:
                in_box.append("%s in %s" % (s["id"], p.id))
    add("screws", bad, (("%d screws at the enclosure's positions; no part" if fixed else "%d screws PROPOSED by the board side (the outline file fixes none); no part") + " courtyard in a 6.5 mm keep-out (top) or under a 7 mm post (underside). Moved: %s. Standing in a module's routing room: %s") % (
        len(screws), "; ".join(moved) or "none", ", ".join(in_box) or "none"))
    def reach(scs):
        far, where = 0.0, None
        for yy in range(int(math.floor(O.bbox[1])), int(math.ceil(O.bbox[3])) + 1):
            for xx in range(int(math.floor(O.bbox[0])), int(math.ceil(O.bbox[2])) + 1):
                if not any(q_[0] - 1e-9 <= xx <= q_[2] + 1e-9 and q_[1] - 1e-9 <= yy <= q_[3] + 1e-9 for q_ in O.rects):
                    continue
                d = min(math.hypot(xx - s["xb"], yy - s["yb"]) for s in scs)
                if d > far:
                    far, where = d, (xx, yy)
        return far, where
    far, where = reach(screws) if screws else (999.0, (0, 0))
    far8, where8 = reach([s for s in screws if s not in ninth]) if len(screws) > len(ninth) else (999.0, (0, 0))
    add("reach", ["furthest board point (Xb %.0f, Yb %.0f) is %.1f mm from a screw, limit %.0f (with the shell's eight alone: %.1f mm at (%.0f, %.0f))" % (where[0], where[1], far, SCREW_REACH, far8, where8[0], where8[1])] if far > SCREW_REACH or not screws else [],
        "furthest board point is %.1f mm from a screw (limit %.0f)%s" % (far, SCREW_REACH, "; with the shell's eight alone it is %.1f mm at (%.0f, %.0f): the ninth post is what closes this check" % (far8, where8[0], where8[1]) if ninth else ""))

    th = [(p.id, q["ref"], q["r"]) for p, q in top_parts if q["kind"].startswith(TH_KINDS) or any(d["th"] for d in q["pads"])]

    # ---- rests
    bad = []
    for r in rests:
        if not O.rect_inside((r["xb"] - REST_D / 2, r["yb"] - REST_D / 2, r["xb"] + REST_D / 2, r["yb"] + REST_D / 2), -1e-6):
            bad.append("%s is off the board" % r["id"])
        for p, q, d in thpads:
            if pt_rect(r["xb"], r["yb"], d["r"]) < REST_D / 2 + 0.5 - 1e-6:
                bad.append("%s is under a solder joint of %s (%s)" % (r["id"], q["ref"], p.id))
        for p, q in bot_parts:
            if pt_rect(r["xb"], r["yb"], q["r"]) < REST_D / 2 - 1e-6:
                bad.append("%s is under the underside part %s" % (r["id"], q["ref"]))
        rr = (r["xb"] - REST_D / 2, r["yb"] - REST_D / 2, r["xb"] + REST_D / 2, r["yb"] + REST_D / 2)
        if band_hit(rr, False) or band_hit(rr, True):
            bad.append("%s stands in a rail band (CAD_SYNC exchange 22: nothing under the board there)" % r["id"])
        for s in screws:
            if math.hypot(r["xb"] - s["xb"], r["yb"] - s["yb"]) < (REST_D + SCREW_POST) / 2:
                bad.append("%s collides with the post of %s" % (r["id"], s["id"]))
    for p in P.values():
        if p.edge_y is not None and not any(pt_rect(r["xb"], r["yb"], p.box) <= REST_NEAR for r in list(rests) + list(screws)):
            bad.append("no rest or screw within %.0f mm of %s" % (REST_NEAR, p.id))
    add("rests", bad, "%d rests: none under a solder joint or an underside part, none in a rail band; a rest or screw within %.0f mm (my figure) of every edge connector" % (len(rests), REST_NEAR))

    # ---- pedestals, lid blocks
    bad, tall = [], []
    for p, q in top_parts + bot_parts:
        if eff_h(q) > 5.0:
            tall.append((q["ref"], q["h"], eff_h(q), q["cx"], q["cy"], p.id, p.side))
    prs = [(ped["xb0"], ped["yb0"], ped["xb1"], ped["yb1"]) for ped in peds]
    if not peds:
        bad.append("no pedestal rectangle in the layout")
    for a in range(len(prs)):
        for b in range(a + 1, len(prs)):
            if ov(prs[a], prs[b]):
                bad.append("pedestal rectangles %d and %d overlap" % (a, b))
    for p, q in top_parts:
        for pr in prs:
            if ov(q["r"], pr):
                if eff_h(q) > PED_CLEAR:
                    bad.append("%s (%s) counts %.1f mm (%s) inside a pedestal of %.1f" % (q["ref"], p.id, eff_h(q), "mated + %.0f mm wire" % WIRE_ALLOW if q["kind"].startswith("GH_") else "body", PED_CLEAR))
                elif q["kind"].startswith(("HDR2", "GH_", "MINIFIT", "MICROFIT", "JSTVH", "USBC")):
                    bad.append("%s (%s) is a header / jumper inside a pedestal (%.1f mm before its shunt or plug)" % (q["ref"], p.id, eff_h(q)))
    need = []
    for p in P.values():
        for ref in ("L101", "L1201"):
            q = p.part(ref)
            if q:
                need.append((ref, q["body"]))
    for n, r in need:
        if not any(r[0] >= pr[0] - 1e-6 and r[1] >= pr[1] - 1e-6 and r[2] <= pr[2] + 1e-6 and r[3] <= pr[3] + 1e-6 for pr in prs):
            bad.append("inductor %s (pad to the pedestal, thermal.md section 5 priority 4 / 5) is not under a pedestal" % n)
    add("pedestal", bad, "%d pedestal rectangle(s) %s: both power inductors under one; no header, jumper or part counting over %.1f mm inside" % (
        len(peds), "; ".join("Xb %.1f..%.1f, Yb %.1f..%.1f" % (pr[0], pr[2], pr[1], pr[3]) for pr in prs), PED_CLEAR))

    bad = []
    lids = [lb for p in P.values() for lb in p.lids]
    listed = {b["name"]: (b["xb0"], b["yb0"], b["xb1"], b["yb1"]) for b in L.get("lid_blocks", [])}
    for lb in lids:
        r = lb["r"]
        if lb["name"] not in listed or max(abs(a - b) for a, b in zip(listed[lb["name"]], r)) > 0.02:
            bad.append("lid block '%s' is not listed in the layout with its rectangle (Xb %.2f..%.2f, Yb %.2f..%.2f)" % (lb["name"], r[0], r[2], r[1], r[3]))
        if r[2] - r[0] < LID_MIN - 1e-6 or r[3] - r[1] < LID_MIN - 1e-6:
            bad.append("lid block '%s' is smaller than %.0f x %.0f" % (lb["name"], LID_MIN, LID_MIN))
        if not O.rect_inside(r, -1e-6):
            bad.append("lid block '%s' leaves the board" % lb["name"])
        for p, q in top_parts:
            if q["h"] > LID_H + 1e-6 and ov(q["body"], r):
                bad.append("lid block '%s': %s (%s, %.2f mm) is under it, limit %.1f" % (lb["name"], q["ref"], p.id, q["h"], LID_H))
        for a, b in bosses + hinge:
            if rect_gap(r, (a, H - BOSS_DEPTH, b, H)) < LID_CLEAR - 1e-6:
                bad.append("lid block '%s' is %.1f mm from the lid boss at Xb %.1f..%.1f (%.0f needed)" % (lb["name"], rect_gap(r, (a, H - BOSS_DEPTH, b, H)), a, b, LID_CLEAR))
        for s in screws:
            if pt_rect(s["xb"], s["yb"], r) < SCREW_POST / 2 + LID_CLEAR - 1e-6:
                bad.append("lid block '%s' is %.1f mm from the post of %s (%.0f needed)" % (lb["name"], pt_rect(s["xb"], s["yb"], r) - SCREW_POST / 2, s["id"], LID_CLEAR))
    if len(lids) < (2 if no_boost else 3):
        bad.append("lid blocks: %d found, three FET pairs need one each (charger buck leg, charger boost leg, boost)" % len(lids))
    # second rule (added, fourth round): the same FET pairs under a block 3.5 mm above the board, 2.2 mm parts allowed under it
    lids_b = []
    for b in L.get("lid_blocks_3p5", []):
        r = (b["xb0"], b["yb0"], b["xb1"], b["yb1"])
        lids_b.append((b["name"], r))
        if r[2] - r[0] < LID_MIN - 1e-6 or r[3] - r[1] < LID_MIN - 1e-6:
            bad.append("3.5 mm lid block '%s' is smaller than %.0f x %.0f" % (b["name"], LID_MIN, LID_MIN))
        if r[0] < 0 or r[1] < 0 or r[2] > W or r[3] > H:
            bad.append("3.5 mm lid block '%s' leaves the board" % b["name"])
        for f in b.get("fets", []):
            pf, qf = None, None
            for p in P.values():
                if p.part(f):
                    qf = p.part(f)
            if not qf or not (qf["body"][0] >= r[0] - 1e-6 and qf["body"][1] >= r[1] - 1e-6 and qf["body"][2] <= r[2] + 1e-6 and qf["body"][3] <= r[3] + 1e-6):
                bad.append("3.5 mm lid block '%s': %s is not wholly under it" % (b["name"], f))
        for p, q in top_parts:
            if q["h"] > LID_B_H + 1e-6 and ov(q["body"], r):
                bad.append("3.5 mm lid block '%s': %s (%s, %.2f mm) is under it, limit %.1f" % (b["name"], q["ref"], p.id, q["h"], LID_B_H))
        for a, b2 in bosses + hinge:
            if rect_gap(r, (a, H - BOSS_DEPTH, b2, H)) < LID_CLEAR - 1e-6:
                bad.append("3.5 mm lid block '%s' is %.1f mm from the lid boss at Xb %.1f..%.1f" % (b["name"], rect_gap(r, (a, H - BOSS_DEPTH, b2, H)), a, b2))
        for sc in screws:
            if pt_rect(sc["xb"], sc["yb"], r) < SCREW_POST / 2 + LID_CLEAR - 1e-6:
                bad.append("3.5 mm lid block '%s' is %.1f mm from the post of %s" % (b["name"], pt_rect(sc["xb"], sc["yb"], r) - SCREW_POST / 2, sc["id"]))
    for i_ in range(len(lids_b)):
        for j_ in range(i_ + 1, len(lids_b)):
            if ov(lids_b[i_][1], lids_b[j_][1]):
                bad.append("3.5 mm lid blocks '%s' and '%s' overlap" % (lids_b[i_][0], lids_b[j_][0]))
    add("lid blocks", bad, "%d lid blocks listed, each %.0f x %.0f mm or more, nothing over %.1f mm under them, %.0f mm from bosses and screw posts: %s" % (
        len(lids), LID_MIN, LID_MIN, LID_H, LID_CLEAR, "; ".join("%s %.1f x %.1f" % (lb["name"], lb["r"][2] - lb["r"][0], lb["r"][3] - lb["r"][1]) for lb in lids)))

    # ---- lid bosses
    bad, n_under = [], 0
    for p, q in top_parts:
        for a, b in bosses + hinge:
            if ov(q["r"], (a, H - BOSS_DEPTH, b, H)):
                n_under += 1
                lim = boss_limit(q["r"][3], H)
                if eff_h(q) > lim + 1e-6:
                    bad.append("%s (%s) counts %.1f mm under the boss at Xb %.1f..%.1f where %.1f mm is allowed" % (q["ref"], p.id, eff_h(q), a, b, lim))
    if LB:      # round 14 limit change (table in PACKING.md Round 14): the outline's bosses replace the 100 to 130 mm pair rule; they may not move
        want = [tuple(O.ev(v) for v in r) for r in LB["plain_bosses_xb"]]
        if sorted(bosses) != sorted(want):
            bad.append("the plain lid bosses must stand where the outline file puts them (Xb %s, CAD_SYNC exchange 59); the layout has Xb %s" % (" and ".join("%.1f..%.1f" % w for w in want), " and ".join("%.2f..%.2f" % b for b in bosses)))
    elif len(bosses) != 2 or any(abs((b - a) - BOSS_W) > 1e-6 for a, b in bosses):
        bad.append("two bosses, each %.0f mm wide, are required" % BOSS_W)
    else:
        d = abs((bosses[1][0] + bosses[1][1]) / 2 - (bosses[0][0] + bosses[0][1]) / 2)
        if not (BOSS_APART[0] - 1e-6 <= d <= BOSS_APART[1] + 1e-6):
            bad.append("boss centres are %.1f mm apart, allowed %.0f to %.0f" % (d, BOSS_APART[0], BOSS_APART[1]))
    add("bosses", bad, "bosses at Xb %s%s; %d parts under them, all within the boss height" % (" and ".join("%.2f..%.2f" % b for b in bosses), (" and hinge blocks at Xb %s (outline file)" % " and ".join("%.1f..%.1f" % b for b in hinge)) if hinge else "", n_under))

    # ---- corridors (parsed first: several later checks need them)
    cor = [c for c in L.get("corridors", [])]
    allrects = []   # (id, net, layer, rect, amps, corridor)
    for c in cor:
        layer = {"inner": "inner2"}.get(c.get("layer", "top"), c.get("layer", "top"))
        c["_layer"] = layer
        for r in c["rects"]:
            allrects.append((c["id"], c.get("net", c["id"]), layer, (r["xb0"], r["yb0"], r["xb1"], r["yb1"]), c.get("amps", 0), c))

    # ---- access: coin cell path, service USB-C, humidity sensor
    bad = []
    for p in P.values():
        for k in p.keep:
            if SLIDE in k["what"]:
                r = k["r"]
                if not O.rect_inside(r, CU_EDGE - 1e-6):
                    bad.append("coin cell slide path leaves the board (Xb %.1f..%.1f, Yb %.1f..%.1f)" % r)
                for i, side, b in boxes:
                    if side == "top" and i != p.id and ov(r, b):
                        bad.append("coin cell path: %s is in it (nothing of any net may be: bare pads would be bridged by the cell)" % i)
                for p2, q, d in allpads:
                    if p2.side == "top" and p2.id != p.id and ov(r, d["r"]):
                        bad.append("coin cell path: pad %s.%s (%s) is in it" % (q["ref"], d["n"], d["net"]))
                for cid, net, layer, rr, amps, c in allrects:
                    if layer == "top" and ov(r, rr):
                        bad.append("coin cell path: top copper of %s is in it" % cid)
                for sc in screws:
                    if pt_rect(sc["xb"], sc["yb"], r) < SCREW_KEEP / 2 - 1e-6:
                        bad.append("coin cell path is blocked by the head of %s" % sc["id"])
                for p2, q in top_parts:
                    if p2.id != p.id and q["h"] > 0 and rect_gap(q["body"], r) < 1e-6:
                        bad.append("coin cell path: %s stands in it" % q["ref"])
    pu, qu = find("J1801")
    if qu and not qu["kind"].startswith("USBC_V"):
        d = O.edge_dist(qu["r"])
        if d > EDGE + 0.01:
            bad.append("service USB-C J1801 is the right-angle part and is %.1f mm from the nearest edge" % d)
    ps, qs = find("U1501")
    hotq = [find(r)[1] for r in HOT_PARTS if find(r)[1]]
    if qs:
        d = O.edge_dist(qs["r"])
        if d > EDGE + SHT_EDGE + 1e-6:
            bad.append("humidity sensor U1501 is %.1f mm from the nearest edge" % d)
        if O.env("vent", "default") is not None and W - qs["cx"] > SHT_VENT_MAX:
            bad.append("humidity sensor U1501 is %.0f mm from the left (vent) end, limit %.0f (my figure)" % (W - qs["cx"], SHT_VENT_MAX))
        dh = min(rect_gap(qs["r"], h["r"]) for h in hotq) if hotq else 999
        if dh < SHT_HOT_MIN:
            bad.append("humidity sensor U1501 is %.1f mm from a hot part, limit %.0f (my figure)" % (dh, SHT_HOT_MIN))
    add("access", bad, ("coin cell path on the board with no box, pad, top copper or part in it; humidity sensor at an edge, within %.0f mm of the vent end and %.0f mm or more from hot parts; USB-C %s" if O.env("vent", "default") is not None else
                      "coin cell path on the board with no box, pad, top copper or part in it; humidity sensor at an edge (the outline file places the vent at the edge nearest the sensor: no %.0f mm test) and %.0f mm or more from hot parts; USB-C %s") % (
        SHT_VENT_MAX, SHT_HOT_MIN, "vertical (lid off; PART CHANGE against the netlist)" if qu and qu["kind"].startswith("USBC_V") else "at an edge"))

    # ---- underside
    bad = []
    under = [p for p in P.values() if p.side == "bottom"]
    if L.get("one_sided") and under:
        bad.append("one-sided option has underside boxes: %s" % ", ".join(p.id for p in under))
    for p in under:
        hm = p.mod["max_height"]["mm"]
        zone = O.under_zone(p.box)      # round 6: a region of the outline file where underside parts are allowed (the legs), with its own height
        if hm > (zone["max_h"] if zone else UNDER_H_MAX):
            bad.append("%s is %.1f mm tall (%s), limit %.1f" % (p.id, hm, p.mod["max_height"]["part"], zone["max_h"] if zone else UNDER_H_MAX))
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
        if not zone and b[3] > UNDER_YB_MAX + 1e-6:
            bad.append("%s reaches Yb %.1f, over the flat step from Yb %.1f (3.5 mm clear)" % (p.id, b[3], UNDER_YB_MAX))
        if band_hit(b, False) or band_hit(b, True):
            # round 9 (CAD_SYNC exchange 40, answer 2): on an outline that says so, parts up to `under_rail_h_max` may sit over the trimmed rail bands (rails 7 mm below the underside)
            rh = O.d.get("under_rail_h_max")
            if rh is None:
                bad.append("%s is under a rail band" % p.id)
            elif hm > rh + 1e-9:
                bad.append("%s is under a rail band and %.1f mm tall (limit %.1f over the trimmed rails)" % (p.id, hm, rh))
        if O.env("lead_zone", "default") is not None and b[2] > LEAD_ZONE[0] and hm > UNDER_H_MAX:
            bad.append("%s is in the lead zone Xb %.0f..%.0f (under %.0f mm clear) and is %.1f mm tall" % (p.id, LEAD_ZONE[0], LEAD_ZONE[1], LEAD_ZONE[2], hm))
        for p2, q, d in thpads:
            if p2.side == "top" and rect_gap(b, d["r"]) < 0.5 - 1e-6:
                bad.append("%s is %.2f mm from a solder joint of %s (%s); 0.5 mm wanted (my figure)" % (p.id, rect_gap(b, d["r"]), q["ref"], p2.id))
        for cid, net, layer, rr, amps, c in allrects:
            if layer == "inner2" and ov(b, rr, 1e-4):
                bad.append("%s has the inner-2 run %s over it: the layer next to underside parts must be solid ground (CRITIC H1)" % (p.id, cid))
    pb, qb = find("U1001")
    if qb:
        sq = (qb["cx"] - PIBUCK_CU / 2, qb["cy"] - PIBUCK_CU / 2, qb["cx"] + PIBUCK_CU / 2, qb["cy"] + PIBUCK_CU / 2)
        for p in under:
            for q in p.parts:
                if ov(sq, q["r"]):
                    bad.append("%s (%s) is under the Pi buck's %.0f x %.0f mm of bottom copper (thermal.md section 5 priority 7)" % (q["ref"], p.id, PIBUCK_CU, PIBUCK_CU))
                    break
        for cid, net, layer, rr, amps, c in allrects:
            if layer == "bottom" and net != "GND" and ov(sq, rr, 1e-4):
                bad.append("bottom bus %s runs through the Pi buck's bottom copper" % cid)
    add("under", bad, ("underside: %s (5.0 mm or lower, 1 A or less, no connector, clear of the rail bands or within the height the outline file allows over them, clear of solder joints, solid inner 2 over them; nothing takes the Pi buck's bottom copper)" % ", ".join("%s %.1f mm" % (p.id, p.mod["max_height"]["mm"]) for p in under)) if under else "nothing under the board; nothing takes the Pi buck's bottom copper")

    # ---- ground: star point, MCU position
    bad = []
    star = L.get("star_ground")
    pm, qm = find("U801")
    bm = [(p, q, d) for p, q, d in thpads if q["kind"].startswith("MINIFIT_4") and d["net"] == "GND"]
    if not star:
        bad.append("no star ground point in the layout (CRITIC H2)")
    if not bm:
        bad.append("battery minus pin not found")
    if star and bm:
        d = min(math.hypot(star["xb"] - d_["x"], star["yb"] - d_["y"]) for p, q, d_ in bm)
        if d > 10.0:
            bad.append("star ground is %.1f mm from the battery minus pin (10 wanted, my figure)" % d)
    if qm:
        if star and pt_rect(star["xb"], star["yb"], qm["r"]) < MCU_STAR_MIN:
            bad.append("MCU package is %.1f mm from the star ground (limit %.0f, my figure)" % (pt_rect(star["xb"], star["yb"], qm["r"]), MCU_STAR_MIN))
        for p, q, d_ in bm:
            if rect_gap(qm["r"], d_["r"]) < MCU_STAR_MIN:
                bad.append("MCU package is %.1f mm from the battery minus pin (limit %.0f, my figure)" % (rect_gap(qm["r"], d_["r"]), MCU_STAR_MIN))
                break
    add("ground", bad, "star ground at (%.1f, %.1f) by the battery minus pin; MCU %.0f mm or more from both" % (star["xb"], star["yb"], MCU_STAR_MIN) if star else "")

    # ---- corridors
    bad = []
    have = {c["id"] for c in cor}
    skip = set()
    if "b13_spares" in dropped:
        skip |= {"VLOAD_SP", "SP1_OUT", "SP2_OUT"}
    if no_boost:      # D-022: no boost, so no 30 V bus; SL_VIN (7.5 A) runs from the switch to the Starlink header and is tested as every other bus
        skip |= {"SL_OUT"}
    REQUIRED = required_for(no_boost) + (REQUIRED_2PACK if find("J321")[1] else [])
    for rid, need, amps in REQUIRED:
        if rid not in have and rid not in skip:
            bad.append("required bus %s is missing" % rid)
    for rid, what in SMALL_LANES:
        if rid not in have:
            bad.append("required lane %s is missing (%s)" % (rid, what))
    for c in cor:   # added: the USB pair must name its reference layer, and that layer must be the solid ground (inner 1) next to it
        if c["id"] != "USB":
            continue
        if c.get("_layer") == "top" and c.get("ref_layer") == "inner1":
            continue          # layer_count.md: the pair on the top layer over the inner-1 ground
        if c.get("_layer") == "bottom" and c.get("ref_layer") == "inner2":
            # the MCU is under the board: the pair may run on the bottom next to inner 2, if inner 2 is solid along it (no inner-2 run over any of its rectangles)
            for r in c["rects"]:
                rr = (r["xb0"] - 1.0, r["yb0"] - 1.0, r["xb1"] + 1.0, r["yb1"] + 1.0)
                for cid, net, layer, r2, amps, c2 in allrects:
                    if layer == "inner2" and ov(rr, r2, 1e-4):
                        bad.append("USB pair (bottom, reference inner 2): the inner-2 run %s lies over it; its reference layer must be solid there" % cid)
            continue
        bad.append("USB pair: must run on the top layer over inner 1 (layer_count.md; rp2350_minimal_design.md item 7), or on the bottom next to a solid inner 2, and say so (`ref_layer`)")
    needs = {r[0]: r for r in REQUIRED}
    paths, juncs = [], {}
    cid_of = {c["id"]: c for c in cor}
    endpts = {}
    for c in cor:
        layer = c["_layer"]
        outer = layer in ("top", "bottom")
        amps = c.get("amps", needs.get(c["id"], (0, 0, 0))[2])
        c["_amps"] = amps
        want = max(width_for(amps, outer), 0.2)
        # fifth round: a bus may be DOUBLED (layer_count.md: second copy on the other outer layer). Both copies must be drawn, on different outer layers,
        # and together carry the design current; each is then sized for its own share (trace_widths.md: "split over top and bottom").
        twin = cid_of.get(c.get("doubled_with")) if c.get("doubled_with") else None
        if c.get("doubled_with") and (twin is None or twin.get("doubled_with") != c["id"] or not outer or twin["_layer"] == layer or twin["_layer"] not in ("top", "bottom") or twin.get("net") != c.get("net")):
            bad.append("%s says it is doubled with %s: that copy is missing, on the same layer or not an outer-layer copy of the same net" % (c["id"], c.get("doubled_with")))
            twin = None
        if c["id"] in needs and twin is not None:
            if amps + twin.get("amps", 0) < needs[c["id"]][2] - 1e-6:
                bad.append("%s + %s are entered at %.1f A together, the design current is %.1f A" % (c["id"], twin["id"], amps + twin.get("amps", 0), needs[c["id"]][2]))
        elif c["id"] in needs and outer:
            want = max(want, needs[c["id"]][1] - 0.05) if amps >= needs[c["id"]][2] - 1e-6 else want
        if c["id"] in needs and twin is None and amps < needs[c["id"]][2] - 1e-6:
            bad.append("%s is entered at %.1f A, the design current is %.1f A" % (c["id"], amps, needs[c["id"]][2]))
        if layer in ("inner1", "inner2") and c.get("net", c["id"]) != "GND" and amps > 3.4 + 1e-6:
            bad.append("%s: %.1f A on a 0.0152 mm inner layer (trace_widths.md: the big currents stay on the outer layers)" % (c["id"], amps))
        length, wmin, prev = 0.0, 1e9, None
        end_mods = {c[e_].get("module") for e_ in ("from", "to")} - {None}
        for k, r in enumerate(c["rects"]):
            rr = (r["xb0"], r["yb0"], r["xb1"], r["yb1"])
            wd = (rr[3] - rr[1]) if r["flow"] == "x" else (rr[2] - rr[0])
            ln = (rr[2] - rr[0]) if r["flow"] == "x" else (rr[3] - rr[1])
            length += ln
            wmin = min(wmin, wd)
            # current through this rectangle = its own + every other corridor of the same net and layer that shares copper with it
            shared = sorted({o[0] for o in allrects if o[0] != c["id"] and o[1] == c.get("net", c["id"]) and o[2] == layer and ov(o[3], rr, 1e-4)})
            tot = amps + sum(cid_of[o]["_amps"] if "_amps" in cid_of[o] else cid_of[o].get("amps", needs.get(o, (0, 0, 0))[2]) for o in shared)
            w_need = max(width_for(tot, outer), 0.2) if shared else want
            if wd < w_need - 0.05:
                bad.append("%s rect %d is %.2f mm wide and carries %.1f A%s: needs %.1f mm" % (c["id"], k, wd, tot, (" (shared with %s)" % ", ".join(shared)) if shared else "", w_need))
            if not O.rect_inside(rr, CU_EDGE - 1e-6):
                bad.append("%s rect %d is closer than %.1f mm to the outline or off the board" % (c["id"], k, CU_EDGE))
            net = c.get("net", c["id"])
            if layer in ("top", "bottom"):
                for i, side, b in boxes:
                    if side == layer and ov(rr, b, 1e-4) and i not in end_mods:
                        # round 13 (review H1): the layout's `through` list is no longer read. A bus may be inside a box only if it ENDS in that module
                        # (its pads are then tested one by one under `pads`) or where the module declares a free CHANNEL on that layer
                        cut = (max(rr[0], b[0]), max(rr[1], b[1]), min(rr[2], b[2]), min(rr[3], b[3]))
                        chs = [ch["r"] for ch in (P[i].channels if i in P else []) if ch["layer"] == layer]
                        if not any(cut[0] >= q_[0] - 1e-6 and cut[1] >= q_[1] - 1e-6 and cut[2] <= q_[2] + 1e-6 and cut[3] <= q_[3] + 1e-6 for q_ in chs):
                            bad.append("%s rect %d runs through %s (not a module it ends in, and not inside a free channel that module declares)" % (c["id"], k, i))
                for s in screws:
                    if pt_rect(s["xb"], s["yb"], rr) < (SCREW_KEEP if layer == "top" else SCREW_POST) / 2 - 1e-6:
                        bad.append("%s rect %d crosses the keep-out of %s" % (c["id"], k, s["id"]))
            if layer == "bottom":
                for rs in rests:
                    if pt_rect(rs["xb"], rs["yb"], rr) < REST_D / 2 - 1e-6 and net != "GND":
                        bad.append("%s rect %d (bottom) runs under rest %s" % (c["id"], k, rs["id"]))
            if layer == "top":   # added in the fourth round: a through-hole pad of another net stands on EVERY layer, the top one included
                for p, q, d in thpads:
                    if d["net"] != net and rect_gap(rr, d["r"]) < 0.3 - 1e-6:
                        bad.append("%s rect %d (top) meets the through-hole pad %s.%s (%s)" % (c["id"], k, q["ref"], d["n"], d["net"]))
            if layer != "top":
                # through-hole joints and courtyards, via fields of power parts
                for p, q, d in thpads:
                    if d["net"] != net and rect_gap(rr, d["r"]) < 0.3 - 1e-6:
                        bad.append("%s rect %d (%s) meets the through-hole pad %s.%s (%s)" % (c["id"], k, layer, q["ref"], d["n"], d["net"]))
                if net != "GND":
                    for i, ref, b in th:
                        if ov(rr, b, 1e-4) and i not in c.get("ends", []):
                            bad.append("%s rect %d (%s) runs through the through-hole courtyard of %s (%s)" % (c["id"], k, layer, ref, i))
                    for lb in lids:
                        if ov(rr, lb["r"], 1e-4):
                            bad.append("%s rect %d (%s) runs under the thermal-via field of lid block '%s'" % (c["id"], k, layer, lb["name"]))
            if "PV" in c["id"] or NV.get(net, 0) > HV_V:
                for i, side, b in boxes:
                    if side == layer and not ov(rr, b, 1e-4) and rect_gap(rr, b) < PV_CLR - 1e-6 and i not in c.get("ends", []):
                        bad.append("%s rect %d is %.2f mm from %s (PV clearance %.1f)" % (c["id"], k, rect_gap(rr, b), i, PV_CLR))
            if prev is not None and rect_gap(prev, rr) > 1e-6:
                bad.append("%s rect %d does not touch rect %d" % (c["id"], k, k - 1))
            prev = rr
        pts = []
        for end, k in (("from", 0), ("to", -1)):
            e = c[end]
            r = c["rects"][k]
            rk = (r["xb0"], r["yb0"], r["xb1"], r["yb1"])
            if "junction" in e:
                juncs.setdefault(e["junction"], {"in": [], "out": []})["in" if end == "to" else "out"].append(c)
                jp = L.get("junctions", {}).get(e["junction"])
                if not jp:
                    bad.append("%s: junction %s is not in the layout" % (c["id"], e["junction"]))
                    continue
                if pt_rect(jp[0], jp[1], rk) > 1.0:
                    bad.append("%s: junction %s at (%.1f, %.1f) is %.1f mm from the corridor" % (c["id"], e["junction"], jp[0], jp[1], pt_rect(jp[0], jp[1], rk)))
                pts.append(tuple(jp))
                continue
            if e["module"] not in P:
                bad.append("%s: %s module %s is not placed" % (c["id"], end, e["module"]))
                continue
            pm_ = P[e["module"]]
            if "lane" in e:   # round 13: ends ON a power lane the module declares for this net (tested for touching under `pads`)
                lz = [z for z in pm_.lanes if z["name"] == e["lane"] and z["net"] == c.get("net", c["id"])]
                if not lz:
                    bad.append("%s: %s declares no lane '%s' of %s" % (c["id"], e["module"], e["lane"], c.get("net", c["id"])))
                    continue
                z = min(lz, key=lambda z: rect_gap(z["r"], rk))
                if rect_gap(z["r"], rk) > 1e-6:
                    bad.append("%s: its %s end is %.2f mm from the lane '%s' of %s" % (c["id"], end, rect_gap(z["r"], rk), e["lane"], e["module"]))
                pts.append((min(max((rk[0] + rk[2]) / 2, z["r"][0]), z["r"][2]), min(max((rk[1] + rk[3]) / 2, z["r"][1]), z["r"][3])))
                continue
            if "net" in e:   # ends on the pads of a net of that module (nearest pad to the corridor end)
                cand = [(pt_rect(d["x"], d["y"], rk), d) for q in pm_.parts for d in q["pads"] if d["net"] == e["net"] and (not e.get("ref") or q["ref"] == e["ref"])]
                if not cand:
                    bad.append("%s: %s has no pad on net %s" % (c["id"], e["module"], e["net"]))
                    continue
                dmin, dd = min(cand, key=lambda t: t[0])
                if dmin > 1.0:
                    bad.append("%s: nearest %s pad of %s is %.1f mm from the corridor end" % (c["id"], e["net"], e["module"], dmin))
                pts.append((dd["x"], dd["y"]))
                continue
            try:
                pp = pm_.port(e["port"])
            except KeyError as ex:
                bad.append(str(ex))
                continue
            d = pt_rect(pp["bx"], pp["by"], rk)
            if d > 1.0:
                bad.append("%s: %s port '%s' of %s at (%.1f, %.1f) is %.1f mm from the corridor" % (c["id"], end, e["port"], e["module"], pp["bx"], pp["by"], d))
            pts.append((pp["bx"], pp["by"]))
        endpts[c["id"]] = pts
        if len(pts) == 2 and c.get("net", c["id"]) != "GND":
            man = abs(pts[0][0] - pts[1][0]) + abs(pts[0][1] - pts[1][1])
            if length > DETOUR[0] * man + DETOUR[1]:
                bad.append("%s is %.0f mm long for ports %.0f mm apart (limit %.1f x + %.0f, my figure)" % (c["id"], length, man, DETOUR[0], DETOUR[1]))
        t_cu = T_OUT if outer else T_IN
        wuse = wmin if wmin < 1e8 else 0
        rr_ = RHO * (length / 1000.0) / ((max(wuse, 0.01) / 1000.0) * (t_cu / 1000.0)) if wuse else 0
        paths.append((c["id"], layer, want, wuse, length, amps, rr_ * 1000, rr_ * amps * 1000, rr_ * amps * amps, c.get("returns_for")))
    for j, v in juncs.items():
        if all(o.get("net") == "GND" for o in v["in"] + v["out"]):
            continue          # a ground via field where a return strip ends (fifth round): tested under 'fields', no current balance to check
        if len(v["in"]) == 1:
            out_sum = sum(o["_amps"] for o in v["out"])
            lim = v["in"][0].get("limit_A")
            want_a = min(out_sum, lim) if lim else out_sum
            if v["in"][0]["_amps"] < want_a - 1e-6:
                bad.append("junction %s: %s feeds it at %.1f A, the branches take %.1f A%s" % (j, v["in"][0]["id"], v["in"][0]["_amps"], out_sum, (" (limited to %.1f A: %s)" % (lim, v["in"][0].get("limit_src", "?"))) if lim else ""))
        else:
            bad.append("junction %s has %d feeders, exactly one wanted" % (j, len(v["in"])))
    for a in range(len(allrects)):
        for b in range(a + 1, len(allrects)):
            A, B = allrects[a], allrects[b]
            if A[1] == B[1] or A[2] != B[2]:
                continue
            if ov(A[3], B[3], 1e-4):
                bad.append("%s and %s overlap on %s" % (A[0], B[0], A[2]))
            elif (NV.get(A[1], 0) > HV_V or NV.get(B[1], 0) > HV_V or "PV" in A[0] or "PV" in B[0]) and rect_gap(A[3], B[3]) < PV_CLR - 1e-6:
                bad.append("%s and %s are %.2f mm apart (PV clearance %.1f)" % (A[0], B[0], rect_gap(A[3], B[3]), PV_CLR))
    add("corridors", bad, "%d corridors, %d rectangles: free of boxes on their layer, wide enough for the SUM of the currents on shared copper, clear of through-hole joints and via fields, joined to their ports" % (len(cor), len(allrects)))

    # ---- returns: every power bus has a ground return; bottom ground fill stays in one piece
    bad = []
    covered = {}
    for c in cor:
        if c.get("net", c["id"]) == "GND":
            for b in c.get("returns_for", []):
                covered.setdefault(b, []).append(c)
    plen = {pp[0]: pp[4] for pp in paths}
    nobus = [rid for rid, need, amps in REQUIRED if rid not in have and rid not in skip and amps >= 1.0]
    if nobus:
        bad.append("%d required buses are not drawn (%s ...): their returns cannot be tested" % (len(nobus), ", ".join(nobus[:4])))
    for c in cor:
        net = c.get("net", c["id"])
        if net == "GND" or c["_amps"] < 1.0:
            continue
        rets = covered.get(c["id"], [])
        if not rets:
            bad.append("%s (%.1f A) has no ground-return corridor" % (c["id"], c["_amps"]))
            continue
        if sum(r["_amps"] for r in rets) < c["_amps"] - 1e-6:
            bad.append("%s (%.1f A): its return corridors are sized for %.1f A" % (c["id"], c["_amps"], sum(r["_amps"] for r in rets)))
        for r in rets:
            if plen[r["id"]] > RETURN_LEN[0] * sum(plen[b] for b in r.get("returns_for", []) if b in plen) + RETURN_LEN[1]:
                bad.append("return %s is %.0f mm long for %.0f mm of bus (limit %.1f x + %.0f, my figure)" % (r["id"], plen[r["id"]], sum(plen[b] for b in r.get("returns_for", []) if b in plen), RETURN_LEN[0], RETURN_LEN[1]))
    # bottom ground fill connectivity, 1 mm grid
    gx0, gy0 = int(math.floor(O.bbox[0])), int(math.floor(O.bbox[1]))
    nx, ny = int(math.ceil(O.bbox[2])) - gx0, int(math.ceil(O.bbox[3])) - gy0
    blocked = [[False] * nx for _ in range(ny)]
    obst = [rr for cid, net, layer, rr, amps, c in allrects if layer == "bottom" and net != "GND"]
    obst += [z["r"] for p in P.values() for z in p.lanes if z["layer"] == "bottom" and z["net"] != "GND"]      # round 13: the bottom copy of a module's power lane is bottom copper
    obst += [(d["r"][0] - 0.3, d["r"][1] - 0.3, d["r"][2] + 0.3, d["r"][3] + 0.3) for p, q, d in thpads if d["net"] != "GND"]
    obst += [(s["xb"] - SCREW_POST / 2, s["yb"] - SCREW_POST / 2, s["xb"] + SCREW_POST / 2, s["yb"] + SCREW_POST / 2) for s in screws]
    for iy in range(ny):
        for ix in range(nx):
            cx, cy = gx0 + ix + 0.5, gy0 + iy + 0.5
            if not O.rect_inside((cx, cy, cx, cy), CU_EDGE - 1e-6) or not any(q_[0] <= cx <= q_[2] and q_[1] <= cy <= q_[3] for q_ in O.rects):
                blocked[iy][ix] = True
                continue
            for o in obst:
                if o[0] - 0.25 <= cx <= o[2] + 0.25 and o[1] - 0.25 <= cy <= o[3] + 0.25:
                    blocked[iy][ix] = True
                    break
    seen = [[False] * nx for _ in range(ny)]
    regions = []
    for iy in range(ny):
        for ix in range(nx):
            if blocked[iy][ix] or seen[iy][ix]:
                continue
            stack, n, sx_, sy_ = [(ix, iy)], 0, 0, 0
            seen[iy][ix] = True
            while stack:
                x, y = stack.pop()
                n += 1
                sx_ += x
                sy_ += y
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    x2, y2 = x + dx, y + dy
                    if 0 <= x2 < nx and 0 <= y2 < ny and not blocked[y2][x2] and not seen[y2][x2]:
                        seen[y2][x2] = True
                        stack.append((x2, y2))
            regions.append((n, gx0 + sx_ / n + 0.5, gy0 + sy_ / n + 0.5))
    regions.sort(reverse=True)
    big = [r for r in regions if r[0] >= GND_ISLAND]
    if len(big) > 1:
        bad.append("the bottom ground fill is cut into %d regions of %.0f mm2 or more by bottom-layer buses: %s" % (len(big), GND_ISLAND, "; ".join("%d mm2 round (%.0f, %.0f)" % r for r in big[:5])))
    add("returns", bad, "every bus of 1 A or more has a ground-return corridor sized for its current; bottom ground fill in one piece on a 1 mm grid (%d slivers under %.0f mm2 ignored)" % (len(regions) - len(big), GND_ISLAND))

    # ---- zones: hot blocks apart, quiet parts away from switch nodes, PV voltage away from low-voltage connectors
    bad = []
    hot = [p for p in P.values() if p.pl["module"].startswith(HOT_MODS)]
    for a in range(len(hot)):
        for b in range(a + 1, len(hot)):
            A, B = hot[a], hot[b]
            g = rect_gap(A.box, B.box) if A.side == B.side else (0.0 if ov(A.box, B.box) else rect_gap(A.box, B.box))
            if g < HOT_GAP - 1e-6:
                bad.append("hot blocks %s and %s are %.1f mm apart%s (limit %.0f, my figure)" % (A.id, B.id, g, " (through the board)" if A.side != B.side else "", HOT_GAP))
    sw = [(r, find(r)) for r in SWITCH_NODE_PARTS]
    quiet = []
    for ref, label in (("Y801", "MCU crystal"), ("C817", "MCU ADC supply"), ("U465", "port ADC"), ("U501", "INA228")):
        p, q = find(ref)
        if not q:
            continue
        ds = sorted((rect_gap(q["r"], s[1][1]["r"]), s[0]) for s in sw if s[1][1])
        if not ds:
            continue
        quiet.append((label, ref, p.side, ds[0][1], ds[0][0]))
        if ds[0][0] < QUIET_MIN:
            bad.append("%s %s is %.1f mm from the switch-node part %s (limit %.0f, my figure)" % (label, ref, ds[0][0], ds[0][1], QUIET_MIN))
    hv = [(p, q, d) for p, q, d in allpads if NV.get(d["net"], 0) > HV_V]
    hvparts = {q["ref"] for p, q, d in hv}
    lvc = [(p, q, d) for p, q, d in allpads if q["kind"].startswith(("MINIFIT", "MICROFIT", "JSTVH", "GH_", "USBC", "HDR2", "PADS4")) and q["ref"] not in hvparts and d["net"]]
    gaps = {}
    for p, q, d in hv:
        for p2, q2, d2 in lvc:
            if q2["ref"] == q["ref"]:
                continue
            g = rect_gap(d["r"], d2["r"])
            if g < gaps.get(q2["ref"], (1e9,))[0]:
                gaps[q2["ref"]] = (g, q["ref"], d["net"], p2.id)
    for ref, (g, r2, net, mid) in sorted(gaps.items(), key=lambda t: t[1][0]):
        if g < HV_CONN_GAP - 1e-6:
            bad.append("PV-voltage pad of %s (%s) is %.1f mm from a pad of the low-voltage connector %s in %s (limit %.0f, my figure; creepage for 60 V coated is NOT SET in the SPEC)" % (r2, net, g, ref, mid, HV_CONN_GAP))
    add("zones", bad, "hot blocks %.0f mm or more apart; crystal / ADC parts %.0f mm or more from switch-node parts; PV-voltage pads %.0f mm or more from low-voltage connector pads (nearest: %s)" % (
        HOT_GAP, QUIET_MIN, HV_CONN_GAP, "; ".join("%s %.1f mm from %s" % (ref, v[0], v[1]) for ref, v in sorted(gaps.items(), key=lambda t: t[1][0])[:4])))

    # ---- fifth round: flow, leads, via fields, buses under parts, quiet lanes, spacing, shared nets, channels, metal, posts, lid steps (scripts/pack_checks5.py)
    import pack_checks5 as c5
    res5, lines5 = c5.run(L, P, W, H, O)
    for n5, b5, ok5 in res5:
        add(n5, b5, ok5)
    import pack_checks6 as c6      # round 13: pads, lanes, balance, routes (flow and channels of pack_checks5 call into it)
    res6, lines6 = c6.run(L, P, W, H, O)
    for n6, b6, ok6 in res6:
        add(n6, b6, ok6)
    lines5 += lines6
    # ---------- report
    top_a = sum((b[2] - b[0]) * (b[3] - b[1]) for i, s, b in boxes if s == "top")
    bot_a = sum((b[2] - b[0]) * (b[3] - b[1]) for i, s, b in boxes if s == "bottom")
    cor_a = sum((r[3][2] - r[3][0]) * (r[3][3] - r[3][1]) for r in allrects if r[2] == "top")
    area = O.area
    ok = all(r[1] for r in res)
    print("=" * 100)
    print("%s  (%s)   board %.1f x %.1f = %.0f mm2%s" % (os.path.basename(path), L.get("title", ""), W, H, area, "" if len(O.rects) == 1 else "  (outline %s: band %.0f x %.1f + %d more rectangles)" % (O.name, W, H, len(O.rects) - 1)))
    for n, o, d in res:
        print("%-11s %-5s %s" % (n, "PASS" if o else "FAIL", d))
    print("fill: top boxes %.0f mm2 = %.1f %% of the board; with top corridors (%.0f mm2) %.1f %%; underside boxes %.0f mm2" % (top_a, 100 * top_a / area, cor_a, 100 * (top_a + cor_a) / area, bot_a))
    print("\nconnector spans along the lower edge:")
    for i, a, b, st, bx_, sd_, at_ in sp:
        if sd_ == "S":
            print("  %-14s Xb %6.2f .. %6.2f  footprint to Yb %5.2f  %s" % (i, a, b, bx_[3], st))
        else:
            print("  %-14s %s edge at %s %.1f: %s %6.2f .. %6.2f, footprint Xb %.2f .. %.2f  %s" % (i, sd_, "Yb" if sd_ in ("S", "N") else "Xb", at_, "Xb" if sd_ in ("S", "N") else "Yb", a, b, bx_[0], bx_[2], st))
    print("parts counting over 5.0 mm (mega prompt 1.4; GH top entry = %.1f mated + %.0f wire):" % (GH_MATED, WIRE_ALLOW))
    for ref, h, eh, x, y, mid, side in sorted(tall, key=lambda t: (-t[2], t[3])):
        print("  %-6s %4.1f mm%s at Xb %6.1f, Yb %5.1f  (%s, %s)" % (ref, h, (" (counts %.1f)" % eh) if eh != h else "", x, y, mid, side))
    print("lid blocks, second rule (3.5 mm above the board, parts up to %.1f mm under them, %.1f mm pad):" % (LID_B_H, LID_B_PAD))
    for n_, r_ in lids_b:
        print("  %-34s Xb %6.2f..%6.2f, Yb %5.2f..%5.2f  %.1f x %.1f mm = %.0f mm2" % (n_, r_[0], r_[2], r_[1], r_[3], r_[2] - r_[0], r_[3] - r_[1], (r_[2] - r_[0]) * (r_[3] - r_[1])))
    print("lid blocks:")
    for lb in lids:
        print("  %-34s Xb %6.2f..%6.2f, Yb %5.2f..%5.2f  %.1f x %.1f mm" % ((lb["name"],) + (lb["r"][0], lb["r"][2], lb["r"][1], lb["r"][3]) + (lb["r"][2] - lb["r"][0], lb["r"][3] - lb["r"][1])))
    print("bus paths (drop and loss at the corridor's current over its narrowest width, 20 C, [calc]):")
    for cid, layer, want, wuse, ln, amps, mo, mv, wl, rf in paths:
        print("  %-13s %-6s need %4.1f mm, narrowest %5.2f mm, length %6.1f mm, %4.1f A: %5.2f mohm, %5.1f mV, %4.2f W%s" % (cid, layer, want, wuse, ln, amps, mo, mv, wl, ("  return of " + ", ".join(rf)) if rf else ""))
    for ln5 in lines5:
        print(ln5)
    print("distances (plan view):")
    for label, ref, side, r2, d in quiet:
        print("  %-16s %-5s (%s) to the nearest switch-node part %s: %.1f mm" % (label, ref, side, r2, d))
    if qs:
        cd = sorted((rect_gap(qs["r"], r[3]), r[0]) for r in allrects) or [(0, "-")]
        print("  humidity sensor at Xb %.1f, Yb %.1f: %.1f mm from the left end, %.1f mm from the nearest hot part, %.1f mm from the nearest bus (%s)" % (
            qs["cx"], qs["cy"], W - qs["cx"], min(rect_gap(qs["r"], h["r"]) for h in hotq) if hotq else -1, cd[0][0], cd[0][1]))
    for ref, (g, r2, net, mid) in sorted(gaps.items(), key=lambda t: t[1][0])[:8]:
        print("  PV-voltage pad (%s, %s) to low-voltage connector %s (%s): %.1f mm" % (r2, net, ref, mid, g))
    if qm and bm:
        print("  MCU package to the battery minus pin: %.1f mm%s" % (min(rect_gap(qm["r"], d_["r"]) for p, q, d_ in bm), (", to the star ground: %.1f mm" % pt_rect(star["xb"], star["yb"], qm["r"])) if star else ""))
    fets = [find(r)[1] for r in ("Q101", "Q102", "Q103", "Q104") if find(r)[1]]
    if fets and O.env("pi_post", "default") is not None:
        cx = sum(f["cx"] for f in fets) / len(fets)
        cy = sum(f["cy"] for f in fets) / len(fets)
        print("  charger FET group centre Xb %.1f, Yb %.1f: %.0f mm from the Pi processor post at (%.1f, %.1f)" % (cx, cy, math.hypot(cx - PI_POST[0], cy - PI_POST[1]), PI_POST[0], PI_POST[1]))
    if show_ports:
        print("ports (board frame):")
        for p in P.values():
            print("  %-12s %-16s %-6s rot %3d box Xb %6.2f..%6.2f Yb %5.2f..%5.2f" % (p.id, p.pl["module"], p.side, p.rot, p.box[0], p.box[2], p.box[1], p.box[3]))
            for q in p.ports:
                print("      (%6.2f, %5.2f) %s A  %s" % (q["bx"], q["by"], q["current_A"], q["net"][:70]))
    for nl in L.get("no_lead", []):
        print("NO LEAD: %s (%s / %s)" % (nl["what"], nl["module"], nl["ref"]))
    print("RESULT %s: %s" % (L.get("option", "?"), "PASS" if ok else "FAIL (%s)" % ", ".join(n for n, o, d in res if not o)))
    draw(path, L, P, reserved, boxes, th, ok, lids, O)
    return ok, dict(option=L.get("option"), H=H, W=W, fill=100 * top_a / area, fill_c=100 * (top_a + cor_a) / area, ok=ok,
                    fails=[n for n, o, d in res if not o], paths=paths, under=[p.id for p in under], far=far)


COL = {"b01": "#f2b8b8", "b10": "#f2c9a8", "b12": "#f2b8d0", "b03": "#e0c8f0", "b04": "#f7e7a6", "b02": "#f4d9a0", "b07": "#cfe8c4",
       "b08": "#b8d4f2", "b13": "#d8d8d8", "b15": "#cfe8c4", "con": "#c9c9c9", "ui_": "#bfe3e0"}
NETCOL = {"PV": "#d97706", "VBAT": "#7c3aed", "BATA": "#7c3aed", "BAT_": "#b91c1c", "PORT": "#b91c1c", "VLOA": "#0369a1", "SL_V": "#0369a1",
          "SL_O": "#be185d", "5V_P": "#15803d", "SP1_": "#525252", "SP2_": "#525252"}


def draw(path, L, P, reserved, boxes, th, ok, lids=(), O=None):
    H, W = L["board"]["h"], L["board"]["w"]
    O = O or outline.load(L)
    S, M = 8.0, 60.0
    free_env = O.d.get("envelope") == "none"      # round 11: no stretches, Pi post or rail bands to draw; the plug-capable edges are drawn instead
    X1, Y0 = O.bbox[2], O.bbox[1]
    below = 30.0 if Y0 >= 0 else 6.0   # mm drawn below the lowest edge (plug-room stretches of a plain rectangle)
    S = 8.0 if len(O.rects) == 1 else 6.0
    wpx, hpx = (O.bbox[2] - O.bbox[0]) * S + 2 * M, (H - Y0 + below) * S + 2 * M + 40
    X = lambda xb: M + (X1 - xb) * S          # seen from the part side: Xb 0 at the right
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
             'red outline = pedestal 9.0 mm, coloured strips = bus corridors (green = ground returns, dashed = not on top), yellow = lid blocks, red squares = parts over 9.0 mm, + = screw, o = rest</text>')
    if O.poly and len(O.rects) > 1:
        o.append('<polygon points="%s" fill="#ffffff" stroke="#111" stroke-width="2"/>' % " ".join("%.1f,%.1f" % (X(x), Y(y)) for x, y in O.poly))
        for e in O.plug:
            a_, b_ = ((e["from"], e["at"]), (e["to"], e["at"])) if e["side"] in ("S", "N") else ((e["at"], e["from"]), (e["at"], e["to"]))
            o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#16a34a" stroke-width="6"/>' % (X(a_[0]), Y(a_[1]), X(b_[0]), Y(b_[1])))
        for nb in O.d.get("neighbours", []):
            q_ = nb["rect"]
            o.append(R(q_, fill="#eee", fill_opacity=0.5, stroke="#999", stroke_dasharray="5 4"))
            o.append(T((q_[0] + q_[2]) / 2, (q_[1] + q_[3]) / 2, nb["id"], 9, "#666"))
    else:
        o.append(R((0, 0, W, H), fill="#ffffff", stroke="#111", stroke_width=2))
    if False:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#888" stroke-dasharray="8 5"/>' % (X(0), Y(DEPTH_NOW), X(W), Y(DEPTH_NOW)))
        o.append(T(W - 1, DEPTH_NOW + 0.4, "today's top edge Yb 66.5", 10, "#666", "start"))
    if H > DEPTH_MAX and not free_env:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c00" stroke-width="2" stroke-dasharray="8 5"/>' % (X(0), Y(DEPTH_MAX), X(W), Y(DEPTH_MAX)))
        o.append(T(W - 1, DEPTH_MAX + 0.4, "hard limit Yb 90", 10, "#c00", "start"))
    if not free_env:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#99c" stroke-dasharray="3 4"/>' % (X(0), Y(UNDER_YB_MAX), X(W), Y(UNDER_YB_MAX)))
    # stretches
    if free_env:
        for e in O.plug:
            a_, b_ = ((e["from"], e["at"]), (e["to"], e["at"])) if e["side"] in ("S", "N") else ((e["at"], e["from"]), (e["at"], e["to"]))
            o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#16a34a" stroke-width="5" stroke-opacity="0.5"/>' % (X(a_[0]), Y(a_[1]), X(b_[0]), Y(b_[1])))
    if len(O.rects) == 1 and not free_env:
        for n, a, b in STRETCHES:
            o.append(R((a, -below + 12, b, -0.3), fill="#eef3ee" if "no plug" not in n else "#f3e6e6", stroke="#aaa"))
            o.append(T((a + b) / 2, -below + 14, n, 10, "#555"))
        o.append(R((PI_POST[0] - 8.5, -below + 0.5, PI_POST[0] + 8.5, -below + 11), fill="#ddd", stroke="#777"))
        o.append(T(PI_POST[0], -below + 5, "Pi post (Yb -27.5)", 9, "#444"))
    # bands
    a0, b0, a1, b1 = BAND_R
    ym = min(BAND_Y1, H)
    for mir in (() if free_env else (False, True)):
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
            if c.get("net") == "GND":
                col = "#16a34a"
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
    for p in P.values():
        for z in p.lanes:
            o.append(R(z["r"], fill="#7c3aed", fill_opacity=0.30 if z["layer"] == "top" else 0.10, stroke="#7c3aed", stroke_width=1.2, stroke_dasharray="" if z["layer"] == "top" else "4 3"))
        for z in p.channels:
            o.append(R(z["r"], fill="none", stroke="#0891b2", stroke_width=1, stroke_dasharray="2 2"))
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
    for lb in lids:
        o.append(R(lb["r"], fill="#fde047", fill_opacity=0.35, stroke="#a16207", stroke_width=2))
        o.append(T((lb["r"][0] + lb["r"][2]) / 2, lb["r"][3] - 1.4, "lid block", 8, "#713f12"))
    if L.get("star_ground"):
        sg = L["star_ground"]
        o.append('<path d="M%.1f %.1f l8 14 l-16 0 z" fill="#16a34a"/>' % (X(sg["xb"]), Y(sg["yb"]) - 9))
        o.append(T(sg["xb"], sg["yb"] - 2.2, "star ground", 9, "#166534"))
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
    if "--outline" in sys.argv:      # check a layout against another outline file (the rectangle proof: --outline state/placement/outline_R97.json)
        k_ = sys.argv.index("--outline")
        os.environ["PACK_OUTLINE"] = sys.argv[k_ + 1]
        del sys.argv[k_:k_ + 2]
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
            r["option"], "%.0f x %.1f" % (r.get("W", 174.0), r["H"]), r["fill"], r["fill_c"], "PASS" if r["ok"] else "FAIL", ", ".join(r["under"]) or "nothing",
            "%s %.0f mm" % (lp[0], lp[4]) if lp else "-"))
    return 0 if all(r["ok"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
