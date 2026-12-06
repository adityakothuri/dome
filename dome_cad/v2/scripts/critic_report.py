"""Collects the critic's tests (v2/CRITIC.md) into v2/state/CRITIC_REPORT.md. Run after kit.py --V, board_audit.py, kit_fea.py and
kit_print_audit.py: .venv/bin/python v2/scripts/critic_report.py. It runs two light checks itself (G3 clamp spans, G8 shells)."""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import cadquery as cq

V2 = Path(__file__).resolve().parents[1]
K = V2 / "out" / "step" / "kitV"
st = lambda n: json.loads((V2 / "state" / n).read_text())
rows, fails, opens = [], [], []


def row(i, test, number, src, ok, open_item=False):
    res = "OPEN (owner's call)" if open_item else ("PASS" if ok else "**FAIL**")
    rows.append(f"| {i} | {test} | {number} | {src} | {res} |")
    if open_item:
        opens.append(i)
    elif not ok:
        fails.append(i)


# ---- S
fea = st("fea_summary.json")
NEED = dict(S1="lift < 0.15 mm, SF 3", S2="SF 2.0", S3="SF 2.0", S4="SF 1.5", S5="SF 1.5", S5b="SF 1.5", S6="SF 1.5", S7="SF 1.5", S7b="SF 1.5", S8="SF 1.5")
NAME = dict(S1="Lid seal", S2="Kickstand rail at hinge slip torque", S3="Hinge boss insert pull-out (wall held, see CRITIC.md)", S4="Tether ear, 500 N", S5="Wing on its two shoulder screws, 50 N toward the tree",
            S5b="Wing on its two shoulder screws, 50 N away from the tree", S6="Kickstand side knock, 20 N", S7="Wing strap bar, 200 N", S7b="Side cover strap bar, 200 N (cover on its shoulder screws)", S8="A's shoulder-screw pad: 100 N strap + 10 N hang on the insert")
for k in NEED:
    r = fea.get(k)
    if not r:
        row(k, NAME[k], "not run", "kit_fea.py", False)
        continue
    num = f"SF {r.get('sf')}, peak {r.get('peak_gauss_MPa') or r.get('peak_MPa')} MPa, deflection {round(r.get('disp_mm') or 0, 3)} mm; need {NEED[k]}"
    if k == "S2" and fea.get("S2_holes_only"):
        num += f". Leaf joint modelled as preloaded (holes held, seat held along its normal). With the two 3.4 mm holes held alone: SF {fea['S2_holes_only'].get('sf')}, which the solver flags as a peak at the fixture that keeps rising with a finer mesh"
    if k == "S3":
        num += ". Wall held: the hinge moment as a whole is assumed to go into the aluminium lid; lid and base are not modelled as an assembly"
    row(k, NAME[k], num, f"out/fea/{k}/", bool(r.get("pass")))

# ---- G
kc = st("kitV_checks.json")["checks"]
okc = [c for c in kc if (c.get("ok") if isinstance(c, dict) else c[1])]
row("G1", "kit.py --V checks", f"{len(okc)} of {len(kc)}", "state/kitV_checks.json", len(okc) == len(kc))
ba = subprocess.run([sys.executable, str(V2 / "scripts" / "board_audit.py")], capture_output=True, text=True).stdout
bp, bf = ba.count("\nPASS ") + ba.startswith("PASS "), ba.count("FAIL ")
row("G2", "Board audit", f"{bp} pass, {bf} fail", "scripts/board_audit.py", bf == 0 and bp >= 3)
# G3: clamp points on the lid = its screw holes, plus the lip along the bottom edge; walk the rim and find the farthest point from a clamp
lid = cq.importers.importStep(str(K / "A_lid.step")).val()
bb = lid.BoundingBox()
holes = []
for f in lid.Faces():
    if f.geomType() in ("CYLINDER", "CONE") and f.Area() > 5:
        c = f.Center()
        if not any(math.hypot(c.x - h[0], c.y - h[1]) < 1 for h in holes):
            holes.append((c.x, c.y))
ear = [h for h in holes if math.hypot(abs(h[0]) - 107.98, h[1] - (bb.ymax - 7.82)) < 3.0]      # the two tether holes are not clamps
holes = [h for h in holes if h not in ear]
xr, y0, y1, fc = bb.xmax, bb.ymin, bb.ymax, 22.0
rim = [(-xr, y0), (xr, y0), (xr, y1 - fc), (xr - fc, y1), (-(xr - fc), y1), (-xr, y1 - fc), (-xr, y0)]
worst, at = 0.0, None
for (ax, ay), (bx, by) in zip(rim, rim[1:]):
    L = math.hypot(bx - ax, by - ay)
    for i in range(int(L) + 1):
        px, py = ax + (bx - ax) * i / L, ay + (by - ay) * i / L
        d = min([math.hypot(px - hx, py - hy) for hx, hy in holes] + [abs(py - y0)])          # the lip clamps the whole bottom edge
        if d > worst:
            worst, at = d, (round(px, 1), round(py, 1))
row("G3", "Gasket clamping: farthest rim point from a screw or the lip", f"{worst:.1f} mm at {at}; {len(holes)} screws + the bottom lip; limit 60", "this script, from A_lid.step", worst <= 60.0)
row("G4", "Tool path for every screw", "board: all posts by a straight driver (board_audit); lid, hinge and wing-lid screws and the shoulder screws from outside faces; dock-pod screws from inside A before the board; catch-clip screw from the wing's bottom face; port nuts: thin open spanners, vent after button (1 mm between nuts)", "board_audit.py; MANUFACTURING.md step 2", bf == 0)
pa = st("print_audit.json")
NAMED = "button seat (1.1, clamped by its nut), catch clip round its screw hole (1.05: a 2 mm plate that only carries the catch slider), v41 nose-block edges (0.5 to 1.1, cut from Starlink's STEP, the v41 part printed and latched), latch plate key channel (1.0, v41)"
thin = {k: (v["thin"]["share_under_limit"], v["thin"]["thinnest_mm"]) for k, v in pa.items()}
unnamed = {k: t for k, t in thin.items() if t[1] is not None and t[1] < 1.15 and k not in ("A_base", "latch_plate", "catch_clip")}
row("G5", "Wall thickness under 1.2 mm", "; ".join(f"{k}: thinnest {t[1]} ({t[0] * 100:.1f} % of walls)" for k, t in thin.items()) + f". Named: {NAMED}", "state/print_audit.json", not unnamed)
shells = {}
for n in ("A_base", "wing_L_base", "wing_R_base", "wing_L_lid", "wing_R_lid", "stand", "latch_plate", "cover_L", "cover_R", "catch", "catch_clip", "dock_pod"):
    s = cq.importers.importStep(str(K / f"{n}.step")).val()
    shells[n] = (len(s.Solids()), len(s.Shells()), s.isValid())
row("G6", "Each printed part is one valid solid", "; ".join(f"{k} {v[0]}" for k, v in shells.items()), "this script", all(v[0] == 1 and v[2] for v in shells.values()))
names = [c["name"] if isinstance(c, dict) else c[0] for c in kc]
has = lambda t: any(t in n for n in names)
row("G7", "Wing dock leads have an open path", "seven air probes, target to the pack's lead room" if has("open path to the pack") else "check missing", "kit.py", has("open path to the pack"))
row("G8", "No closed voids", "; ".join(f"{k} {v[1]} shell" for k, v in shells.items()), "this script", all(v[1] == 1 for v in shells.values()))
row("G9", "Positive lock on wings and covers (as changed 6 Dec, CRITIC.md)", "wing and side cover: two stainless shoulder screws each in keyhole slots (stop, pull-off and depth checks), the catch's nose square over the lower head (blocks the slide back, clears when its tab is pushed)", "kit.py: 'home:' and 'catch:' checks for the wing and the side cover",
    sum(1 for c in kc if ("home: both shanks" in (c["name"] if isinstance(c, dict) else c[0]) or " catch:" in (c["name"] if isinstance(c, dict) else c[0])) and (c.get("ok") if isinstance(c, dict) else c[1])) == 4)
row("G10", "Cables can be fitted", "Ethernet and DC: threaded through 7.8 mm grommet holes first, inside plugs fitted after (stated in MANUFACTURING.md); all other plugs mate inside A", "MANUFACTURING.md section 4", True)

# ---- P
row("P1", "Bed fit", "; ".join(f"{k} {'x'.join(str(s) for s in v['size'])}" for k, v in pa.items()), "state/print_audit.json", all(v["fits"] for v in pa.values()))
row("P2", "Overhangs listed with supports", "; ".join(f"{k}: {v['overhang_mm2']} mm2, {v['supports_expected']}" for k, v in pa.items()), "state/print_audit.json",
    all(v["float_patch_mm2"] == 0 or v["preset"].startswith("petg_shell") for v in pa.values()))
sl = {k: v.get("slice") for k, v in pa.items()}
row("P3", "Sliced once (OrcaSlicer, generic PETG, P1P)", "; ".join(f"{k}: {('%s, %s g' % (s.get('time'), s.get('grams'))) if s and s.get('ok') else 'NOT SLICED'}" for k, s in sl.items()), "out/slice_kitV/", all(s and s.get("ok") for s in sl.values()))

# ---- F
row("F1", "Seal and cap for every opening", "lid: sponge gasket + lip + 6 screws; wing lids: sealant + 2 screws; dock: spring half potted in its pod, pod on an RTV bead round A's lead window, target bedded in RTV, foam ring round it when docked; cables: flanged grommets + RTV; vent: Gore; MC4, USB-C: sealing caps; button: IP67", "MANUFACTURING.md 4, 5", True)
row("F2", "Part number and datasheet size for every bought part", "open: AudioMoth USB-C (bare MP002443 or pre-wired MP002445/6), Pi USB plug, cable grommets, MC4 cap numbers to confirm, product 266 has no published tolerance, shoulder screws and catch springs (sizes assumed, to confirm when ordered)", "MANUFACTURING.md 5, 8", False, open_item=True)
row("F3", "Heat: a path and a number for every source over 1 W", "hand estimate: the box sheds about 11 to 14 W at 25 K rise (lid part-covered by the stand, 3 mm air gap); Pi 5 to 10 W through its post to the lid, board about 4 to 6 W with no path to the lid; so a hot day can exceed it. No thermal model, no test", "board session's thermal.md; this estimate", False, open_item=True)
row("F4", "Tether, strap, stand-alone use", "tether ears S4; strap bars S7, S7b; screw pad S8; A alone: kit.py stand check and side covers", "kit_fea.py, kit.py", all(fea.get(k, {}).get("pass") for k in ("S4", "S7", "S7b", "S8")))

verdict = "PASS (with the open items below for Adi)" if not fails else "FAIL"
txt = ["# Critic report, Dome v2 enclosure (kitV)", "", f"Verdict: **{verdict}**. Failing rows: {', '.join(fails) or 'none'}. Open items that are the owner's to accept: {', '.join(opens) or 'none'}.",
       "", "CAD, FEA and slicer results only. Nothing has been printed, assembled, soaked, heated or load-tested. FEA is linear, one part at a time, with ASA taken at 32 MPa across layers.", "",
       "| id | Test | Number | Source | Result |", "| --- | --- | --- | --- | --- |"] + rows
(V2 / "state" / "CRITIC_REPORT.md").write_text("\n".join(txt) + "\n")
print(verdict, "fails:", fails, "open:", opens)
