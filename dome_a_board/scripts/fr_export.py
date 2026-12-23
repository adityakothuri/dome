"""Export a Freerouting-ready Specctra DSN of the board (kipython). Use: kipython scripts/fr_export.py BOARD OUT.dsn

Why (routing session 10 Dec 2026): KiCad 10's DSN export writes ONE class (w 0.2 / c 0.2, via 0.6 / 0.3) and each
copper zone as its OUTLINE. For this board that is wrong in three ways, fixed here on a throwaway copy in memory:
 1. zones on F.Cu / In2.Cu / B.Cu are exported as their real FILL (outline replaced by the fractured fill polygons),
    so Freerouting sees the copper that exists and not the larger strip outlines;
 2. In1.Cu (one solid GND plane) is declared a power layer: no signal routing on it, other nets' vias pass through
    (KiCad's refill cuts their clearance);
 3. classes are re-written from the board's net classes: PV w 0.3 / c 0.6 plus a PV-to-signal class_class 1.0
    (D-054; D-088 B; the D-079 group exemptions and the D-088 U101 area are not modelled: stricter than the board), Power w 0.4 / c 0.16, gate drive w 0.3 / c 0.16, signals w 0.2 / c 0.16,
    every via 0.85 / 0.3 (D-031). Board minimum clearance 0.15; 0.16 keeps a margin for Freerouting's rounding.
The board file itself is never written. KiCad DRC judges the imported result.
"""
import re, sys, pcbnew
board, out = sys.argv[1], sys.argv[2]
# D-092 (10 Dec): --simple = the owner's simple DSN rules: rule areas left out (the D-088 U101 area and keep-outs
# showed up as false conflicts), PV 0.6 mm to PV and 1.0 mm to every other class, all other nets 0.16 mm.
SIMPLE = "--simple" in sys.argv
b = pcbnew.LoadBoard(board)
if SIMPLE:
    ra = [z for z in b.Zones() if z.GetIsRuleArea()]
    for z in ra:
        b.Remove(z)
    print("rule areas left out:", len(ra))
IN1 = pcbnew.In1_Cu
n = 0
for z in list(b.Zones()):
    if z.GetIsRuleArea() or not z.IsOnCopperLayer():
        continue
    lays = [l for l in z.GetLayerSet().Seq() if pcbnew.IsCopperLayer(l)]
    if IN1 in lays or pcbnew.In4_Cu in lays:
        continue
    # Grow the fill by (zone clearance - 0.16) + 0.02 mm: a track Freerouting keeps 0.16 mm from the grown fill is
    # then at least the zone clearance from the real fill, so KiCad's refill does not pull the pour back (a first
    # run without this split 18 power pours at their necks). PV zones: the PV class 1.0 mm rule already covers it.
    fill = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(lays[0]))
    grow = 0.02 if z.GetNetClassName() == "PV" or "PV" in z.GetNetClassName().split(",") else max(0.0, z.GetLocalClearance() / 1e6 - 0.16) + 0.02
    fill.Inflate(int(grow * 1e6), pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, 20000, True)
    fill.Fracture()
    o = z.Outline()
    o.RemoveAllContours()
    for i in range(fill.OutlineCount()):
        ln = fill.Outline(i)
        if ln.PointCount() < 3:
            continue
        o.NewOutline()
        for k in range(ln.PointCount()):
            p = ln.CPoint(k)
            o.Append(p.x, p.y)
    if o.OutlineCount() == 0:
        b.Remove(z)      # empty fill: Freerouting 1.9 crashes on a zero-point polygon
        continue
    n += 1
print("zones as fills:", n)
if not pcbnew.ExportSpecctraDSN(b, out):
    sys.exit("export failed")
cls_of = {}
for name, net in b.GetNetsByName().items():
    cls_of[str(name)] = net.GetNetClassName()
GATE = re.compile(r"(HIDRV|LODRV|_Q10\d_G|BTST|DRV_SUP|CHG_REGN)")
# D-088 B (10 Dec): the board's real class clearances, not 1.0 mm for PV to everything: PV class 0.6 mm (net class),
# PV to signal 1.0 mm by a class_class rule (D-054), every other pair 0.16 (board 0.15 + rounding margin).
RULES = {"PV": (300, 600), "Power": (400, 160), "Gate": (300, 160), "Sig": (200, 160), "Gnd": (300, 160), "GateP": (300, 160)}
# D-090a (10 Dec): signal classes and GND stitching use the 0.6 / 0.3 via; PV and Power keep 0.85 / 0.3 (D-031).
VIA = {"PV": 850, "Power": 850, "Gate": 600, "Sig": 600, "Gnd": 600, "GateP": 850}
CLASS_CLASS = [("PV", "Sig", 1000), ("PV", "Gnd", 160)]
if SIMPLE:
    CLASS_CLASS = [("PV", c, 1000) for c in ("Power", "Gate", "Sig", "Gnd", "GateP")]
# D-095a (10 Dec): --d095a = low-current signal nets (group Sig: Default class, not gate drive) at track 0.15 /
# clearance 0.155 (board 0.15 + rounding margin) and the 0.45 / 0.2 via; PV, Power, Gate, Gnd unchanged.
D095A = "--d095a" in sys.argv
if D095A:
    RULES["Sig"] = (150, 155)
    VIA["Sig"] = "450:200"
t = open(out).read()
# Freerouting 1.9 routes OTHER nets straight through a (plane ...) on a signal layer (second run, 10 Dec: 82 nets cut
# into power pours). Every F.Cu / In2.Cu / B.Cu plane is therefore also written as a keepout of the same polygon:
# the plane still joins its own pads, nothing else may enter it.
kos = []
for m in re.finditer(r"\(plane (\S+|\"[^\"]*\") \(polygon (F\.Cu|In2\.Cu|In3\.Cu|B\.Cu) 0 ([^()]*)\)\)", t):
    kos.append("    (keepout \"\" (polygon %s 0 %s))\n" % (m.group(2), m.group(3)))
i = t.index("    (plane ")
t = t[:i] + "".join(kos) + t[i:]
print("plane keepouts", len(kos))
t = re.sub(r"(\(layer In[14]\.Cu\s*\(type )signal\)", r"\1power)", t)
# KiCad writes only the via padstacks its net classes name (all 0.85 here): add the D-090a 0.6 / 0.3 padstack.
ps = re.search(r'    \(padstack "Via\[0-5\]_850:300_um".*?\n    \)\n', t, re.S).group(0)
if '(padstack "Via[0-5]_600:300_um"' not in t:
    ps = re.search(r'    \(padstack "Via\[0-5\]_850:300_um".*?\n    \)\n', t, re.S).group(0)
    t = t.replace(ps, ps + ps.replace("850", "600"), 1)
if D095A and '(padstack "Via[0-5]_450:200_um"' not in t:
    t = t.replace(ps, ps + ps.replace("850:300", "450:200").replace("850", "450"), 1)
t = re.sub(r'\(via (?:"Via\[0-5\]_\d+:\d+_um" ?)+\)', '(via "Via[0-5]_850:300_um" "Via[0-5]_600:300_um"' + (' "Via[0-5]_450:200_um"' if D095A else '') + ')', t, count=1)
t = re.sub(r"\(rule\s*\(width 200\)\s*\(clearance 200\)\s*\(clearance 50 \(type smd_smd\)\)\s*\)",
           "(rule (width 200) (clearance 160) (clearance 100 (type smd_smd)))", t, count=1)
i0 = t.index("\n    (class ")
i1 = t.index("\n  )\n  (wiring")
toks = []
for blk in re.findall(r"\n    \(class \S+ (.*?)\n      \(circuit", t[i0:i1], re.S):
    toks += re.findall(r'"[^"]*"|[^\s"]+', blk)
groups = {k: [] for k in RULES}
for tok in toks:
    nm = tok.strip('"')
    c = cls_of.get(nm) or cls_of.get(nm.replace("{slash}", "/")) or "Default"
    g = "PV" if "PV" in c.split(",") else "Gnd" if nm == "GND" else ("GateP" if "Power" in c.split(",") else "Gate") if GATE.search(nm) else "Power" if "Power" in c.split(",") else "Sig"
    groups[g].append(tok)
blocks = []
for g, nets in groups.items():
    if not nets:
        continue
    w, c = RULES[g]
    blocks.append("\n    (class %s %s\n      (circuit (use_via \"Via[0-5]_%s_um\"))\n      (rule (width %d) (clearance %d))\n    )"
                  % (g, " ".join(nets), VIA[g] if isinstance(VIA[g], str) else "%d:300" % VIA[g], w, c))
for a, b2, c in CLASS_CLASS:
    if groups.get(a) and groups.get(b2):
        blocks.append("\n    (class_class (classes %s %s)\n      (rule (clearance %d))\n    )" % (a, b2, c))
t = t[:i0] + "".join(blocks) + t[i1:]
# D-088 D: every existing wire / via is fixed (KiCad exports unlocked copper as "route", which Freerouting may rip up)
# D-095 (11 Dec): --unfix-sig leaves the Sig group's (low-current signal) copper as "route" so Freerouting may rip it up
if "--unfix-sig" in sys.argv:
    sig = set(x.strip('"') for x in groups["Sig"])
    t = re.sub(r'\(net ("[^"]*"|[^\s()]+)\)\s*\(type route\)\)',
               lambda m: m.group(0) if m.group(1).strip('"') in sig else m.group(0).replace("(type route))", "(type fix))"), t)
t = t.replace("(type route))", "(type fix))") if "--unfix-sig" not in sys.argv else t
open(out, "w").write(t)
print({g: len(v) for g, v in groups.items()})
