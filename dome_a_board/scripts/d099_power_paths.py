"""D-099 power-path check (kipython). For every Power / PV class net (not GND), join the net's copper by geometric
contact using pads, filled pours, vias and only tracks at least WMIN mm wide, and report whether the net's
current-carrying pads (Q / F / J / L / NT / D parts, R with a milliohm value) all land in one island.
A net split here means some power pad is fed only through a track narrower than WMIN (or not at all).
Use: kipython scripts/d099_power_paths.py BOARD [--wmin 0.8] [--erode 0.4] [--net NAME] [--all]
--erode E opens every fill by E mm (necks narrower than 2E disappear; re-inflated by E - 0.05 so fills still touch their pads).
--all also prints nets that pass."""
import sys, pcbnew
NM = 1e6
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
WMIN = float(arg("--wmin", "0.8")); ONLY = arg("--net", None)
# Per-net minimum where state/calcs/trace_widths.md asks for less than WMIN ("0.3 mm track or wider" rows:
# AM_VBUS 0.57 A, CHG_VIN_DAMP, CHG_REGN, CHG_DRV_SUP, CHG_VACP, PI_3V3); PWRBTN_A / PWRBTN_B are Power-class button
# lines (no trace_widths row, microamp-level) and use the same 0.3 mm floor.
NETW = {n: 0.3 for n in ("AM_VBUS", "CHG_VIN_DAMP", "CHG_REGN", "CHG_DRV_SUP", "CHG_VACP", "PI_3V3", "PWRBTN_A", "PWRBTN_B")}
ERODE = float(arg("--erode", "0"))  # mm: open the fills (deflate, re-inflate 0.05 less) to drop pour necks under 2 x ERODE
b = pcbnew.LoadBoard(sys.argv[1])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
def polyhit(a, b):
    c = pcbnew.SHAPE_POLY_SET(a); c.BooleanIntersection(b)
    return c.OutlineCount() > 0


CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]


def powerpad(p):
    f = p.GetParentFootprint(); r = f.GetReference(); v = f.GetValue().lower()
    if r.startswith("JP") or r.startswith("TP"): return False
    if r[:1] in "QFJLD" or r.startswith("NT"): return True
    return r.startswith("R") and ("mohm" in v or "mω" in v or "m ohm" in v)


nets = {}
for nm, ni in b.GetNetsByName().items():
    s = str(nm)
    if not s or s.split("/")[-1] == "GND": continue
    if ni.GetNetClassName() in ("Power", "PV") or ONLY:
        if ONLY and s.split("/")[-1] != ONLY: continue
        nets[s] = []
tracks = {}
for t in b.GetTracks():
    if t.GetNetname() in nets: tracks.setdefault(t.GetNetname(), []).append(t)
pads = {}
for p in b.GetPads():
    if p.GetNetname() in nets: pads.setdefault(p.GetNetname(), []).append(p)
zones = {}
for z in b.Zones():
    if not z.GetIsRuleArea() and z.GetNetname() in nets: zones.setdefault(z.GetNetname(), []).append(z)
bad = 0
for full in sorted(nets):
    pp = [p for p in pads.get(full, []) if powerpad(p)]
    if len(pp) < 2: continue
    items = []
    for t in tracks.get(full, []):
        wmin = min(WMIN, NETW.get(full.split("/")[-1], WMIN))
        if t.Type() != pcbnew.PCB_VIA_T and t.GetWidth() < wmin * NM - 1: continue
        items.append(("t", t, {L: t.GetEffectiveShape(L) for L in CU if t.IsOnLayer(L)}))
    for p in pads.get(full, []):
        items.append(("p", p, {L: p.GetEffectiveShape(L) for L in CU if p.IsOnLayer(L)}))
    for z in zones.get(full, []):
        for L in CU:
            if not z.IsOnLayer(L): continue
            f = z.GetFilledPolysList(L)
            for k in range(f.OutlineCount()):
                fr = pcbnew.SHAPE_POLY_SET(); fr.AddOutline(f.Outline(k))
                for h in range(f.HoleCount(k)): fr.AddHole(f.Hole(k, h))
                if ERODE:
                    fr.Unfracture(); fr.Deflate(int(ERODE * NM), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 8000)
                    fr.Inflate(int((ERODE - 0.05) * NM), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 8000)
                    if fr.OutlineCount() == 0: continue
                items.append(("z", fr, {L: fr}))
    n = len(items); par = list(range(n))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for i in range(n):
        for j in range(i + 1, n):
            pass  # zone-zone overlap of the same net also connects
            if find(i) == find(j): continue
            for L, si in items[i][2].items():
                sj = items[j][2].get(L)
                if sj is None: continue
                hit = (sj.Collide(si.Outline(0).CPoint(0)) or si.Collide(sj.Outline(0).CPoint(0)) or polyhit(si, sj)) if (items[i][0] == "z" and items[j][0] == "z") else (sj.Collide(si, 0) if items[j][0] == "z" else si.Collide(sj, 0))
                if hit: par[find(i)] = find(j); break
    groups = {}
    ppu = {p.m_Uuid.AsString() for p in pp}
    for i, it in enumerate(items):
        if it[0] == "p" and it[1].m_Uuid.AsString() in ppu:
            groups.setdefault(find(i), []).append("%s.%s" % (it[1].GetParentFootprint().GetReference(), it[1].GetNumber()))
    ok = len(groups) == 1
    if not ok: bad += 1
    if not ok or "--all" in sys.argv:
        print("%s %s: %d group(s) %s" % ("OK " if ok else "SPLIT", full.split("/")[-1], len(groups),
              " | ".join(" ".join(sorted(g)) for g in sorted(groups.values(), key=len, reverse=True))))
print("nets split:", bad, "(WMIN %.2f mm; 0.3 mm for %s)" % (WMIN, ", ".join(sorted(NETW))))
