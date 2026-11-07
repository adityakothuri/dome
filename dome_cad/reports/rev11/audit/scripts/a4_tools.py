"""Audit A4: tool access. Each driver is a cylinder on the screw axis, from the head face outward: hex-key short leg
(r = key across-corners / 2 + 0.5 mm, 25 mm) plus a hand/handle zone (r 8, 25..80 mm) for straight drivers. Checked against
every part present at that assembly step (dish frame; stand panel folded unless stated)."""
import json, sys
from pathlib import Path
import cadquery as cq
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import rev11_layout  # noqa
import rev10_parts as RP  # noqa
import build_p1_cq as M  # noqa
import layout_p1 as L  # noqa
from audit_v53 import common  # noqa
ld = lambda n: cq.importers.importStep(str(ROOT / f"step/rev11/dome_p1r11_{n}.step")).val()
P = {n: ld(n) for n in ["a_shell", "a_cover", "adapter", "well_cover", "stand_bar", "b_side_r", "b_side_l", "b_side_r_lid", "b_side_l_lid"]}
dish = cq.importers.importStep(str(ROOT / "references/Starlink_G4_Mini_Dish.stp")).val().Solids()[0]
panel_folded = RP.to_d(M.build_stand_panel(180.0))
hinges_f = [RP.to_d(h) for h in M.stand_hinges(180.0)]
def tool(o, d, r_key, L_key=25.0, r_hand=8.0, L_hand=55.0):
    v = cq.Vector(*d)
    a = cq.Solid.makeCylinder(r_key, L_key, cq.Vector(*o) + v * 0.3, v)
    b = cq.Solid.makeCylinder(r_hand, L_hand, cq.Vector(*o) + v * L_key, v)
    return a, b
Z_OUT = -95.5            # cover outer face (dish frame z); bar outer face -102
cases = []
for x, y in [(47.4, -20.0), (61.9, -48.0)]:
    for sx in (1, -1):
        cases.append((f"M3 x 12 button through bar ({sx * x}, {y}) [2 mm key]", (sx * x, y, -102.0), (0, 0, -1), 1.3,
                      ["a_shell", "a_cover", "stand_bar", "b_side_r", "b_side_l", "panel_folded", "hinges", "dish"]))
for x, y in [(69.0, -135.0), (52.7, -187.5)]:
    for sx in (1, -1):
        cases.append((f"M3 x 10 csk rear cover ({sx * x}, {y}) [2 mm key], packs on, panel folded", (sx * x, y, Z_OUT), (0, 0, -1), 1.3,
                      ["a_shell", "a_cover", "stand_bar", "b_side_r", "b_side_l", "panel_folded", "hinges", "dish"]))
        cases.append((f"M3 x 10 csk rear cover ({sx * x}, {y}) [2 mm key], before the stand", (sx * x, y, Z_OUT), (0, 0, -1), 1.3,
                      ["a_shell", "a_cover", "b_side_r", "b_side_l", "dish"]))
for sx, pk in ((1, "b_side_r"), (-1, "b_side_l")):
    cases.append((f"M4 x 30 pack screw ({sx * 71}, n 30) [3 mm key]", (sx * 71.0, -192.5, -65.5), (0, -1, 0), 2.2,
                  ["a_shell", "a_cover", "stand_bar", "b_side_r", "b_side_l", "panel_folded", "hinges", "dish"]))
cases.append(("M3 x 8 pack lid screw (82, -187.1) with pack on A on the dish [2 mm key]", (82.0, -187.1, -22.2), (0, 0, 1), 1.3,
              ["a_shell", "b_side_r", "dish"]))
cases.append(("M3 x 8 adapter screw (51.5, -38) from the dish side, before mounting [2 mm key]", (51.5, -38.0, -6.5), (0, 0, 1), 1.3,
              ["a_shell", "adapter"]))
things = dict(P, panel_folded=panel_folded, dish=dish)
rows = []
for lab, o, d, rk, present in cases:
    a, b = tool(o, d, rk)
    hit_k, hit_h = {}, {}
    for n in present:
        shapes = hinges_f if n == "hinges" else [things[n]]
        for s in shapes:
            v1, v2 = common(a, s), common(b, s)
            if v1 > 0.05: hit_k[n] = round(hit_k.get(n, 0) + v1, 1)
            if v2 > 0.05: hit_h[n] = round(hit_h.get(n, 0) + v2, 1)
    rows.append(dict(screw=lab, key_blocked_by=hit_k, hand_zone_blocked_by=hit_h, ok=not hit_k))
    print(rows[-1])
json.dump(rows, open(ROOT / "reports/rev11/audit/a4_tools.json", "w"), indent=1)
