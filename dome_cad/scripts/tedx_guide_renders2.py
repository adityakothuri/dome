"""Extra step pictures for the build guide (12 Nov): exploded overview, adapter bonding, battery gauge, Pi stack (label fixed).
    .venv/bin/python scripts/tedx_guide_renders2.py   -> reports/tedx/guide/e0*.jpg, g03_pi.jpg"""
import sys
from pathlib import Path
import cadquery as cq
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tedx_guide_renders as G
PR, COL, P, Dv, AC, BC, OUT, z, box = G.PR, G.COL, G.P, G.Dv, G.AC, G.BC, G.OUT, G.z, G.box

def main():
    parts = {k: G.load(k) for k in ("A_base", "A_lid", "adapter", "well_cover", "wing_base", "wing_L_base", "wing_lid", "stand", "release_key")}
    mir = lambda s: s.mirror("YZ")
    T = lambda s, dx=0, dy=0, dz=0: s.translate(cq.Vector(dx, dy, dz))
    act = lambda s, c, **k: PR.actor(s, COL[c] if isinstance(c, str) else c, **k)
    # e01 exploded: back of the kit toward the viewer (-z), dish side away
    ex = [act(T(parts["adapter"], dz=60), "adapter"), act(parts["A_base"], "A", spec=.25), act(T(parts["well_cover"], dz=-40), "cover"),
          act(T(parts["A_lid"], dz=-95), "lid", spec=.25), act(T(parts["stand"], dz=-170), "leg", spec=.3),
          act(T(parts["wing_base"], dx=70), "wing", spec=.25), act(T(parts["wing_lid"], dx=70, dz=-80), "wlid", spec=.25),
          act(T(parts["wing_L_base"], dx=-70), "wing", spec=.25), act(T(mir(parts["wing_lid"]), dx=-70, dz=-80), "wlid", spec=.25),
          act(T(parts["release_key"], dy=-70, dz=60), "hi")]
    for k in ("pack_AR", "pack_AL"):
        ex.append(act(T(box(AC[k]["box"]), dz=-45), "battery"))
    b = BC["pack_B"]["box"]
    ex += [act(T(box(b), dx=70, dz=-40), "battery"), act(T(mir(box(b)), dx=-70, dz=-40), "battery"), act(T(box(AC["pi_stack"]["box"]), dz=-20), "pi")]
    PR.render(ex, ((760, -620, -900), (0, -85, -60), (0, 1, 0)), OUT / "e01_exploded.jpg", size=(1500, 1100))
    G.H_ = 1100
    G.annotate(OUT / "e01_exploded.jpg", [((300, 520), "wing base", (-120, 170)), ((520, 330), "wing lid", (-60, -150)), ((400, 440), "battery (4)", (-250, -200)),
               ((660, 760), "A base", (120, 150)), ((940, 470), "A lid", (60, 230)), ((1120, 400), "kickstand plate", (120, -170)), ((580, 960), "release key", (200, 40)),
               ((500, 790), "adapter (glued under A)", (-200, 120)), ((808, 692), "Pi stack (green)", (330, 110))],
               "All the parts, pulled apart. You are looking at the back of the kit; the dish would be behind it.")
    G.H_ = 1000
    # e02 adapter, seen from the dish side
    PR.render([act(parts["A_base"], "A", spec=.2), act(T(parts["adapter"], dz=0), (.55, .57, .60), spec=.2)],
              ((0, -91, 1000), (0, -91, 0), (0, 1, 0)), OUT / "e02_adapter.jpg", ortho=108)
    G.annotate(OUT / "e02_adapter.jpg", [((600, 290), "latch arm: NO glue here", (-260, 170)), ((900, 290), "latch arm: NO glue here", (260, 170)),
               ((410, 620), "glue line: outer edge only", (-150, 160)), ((750, 640), "adapter plate (light grey), seen from the dish side", (0, 230))], "Step 5: glue the adapter under A")
    # e03 gauge in A (both pockets) and in the right wing
    V = G.Back(40, -91, 108)
    gz = [act(box(AC[k]["box"]), (.98, .55, .10)) for k in ("pack_AR", "pack_AL")] + [act(box(BC["pack_B"]["box"]), (.98, .55, .10))]
    V.shot([act(parts["A_base"], "A", spec=.2), act(parts["adapter"], "adapter"), act(parts["wing_base"], "wing", spec=.2)] + gz, "e03_gauge.jpg",
           [(G.ctr("pack_AR"), "gauge standing on edge, holes up the dish", (-60, 260)), (G.ctr("pack_AL"), "then the other pocket", (200, 200)),
            (G.ctr("pack_B", BC), "gauge lying flat in each wing", (-40, -330))], "Step 3b: try the battery gauge in all four pockets, then fit the lids")
    # g03 again, label inside the frame
    V0 = G.Back(0, -91, 108)
    V0.shot([act(parts["A_base"], "A", spec=.2), act(parts["adapter"], "adapter"), act(parts["well_cover"], "cover"), G.cmp_actor("pi_stack", "pi")], "g03_pi.jpg",
            [((0, -25), "well cover: Starlink cable through the slot, butyl round it", (0, 140)), (G.ctr("pi_stack"), "Pi 5 + NVMe Base + Witty Pi (USB ports face UP the dish)", (0, 150))]
            + [(tuple(Dv["pi_insert"][0]), "screw post (M2.5 x 6)", (-190, 70)), (tuple(Dv["pi_insert"][1]), "screw post (M2.5 x 6)", (200, -60)),
               (tuple(Dv["pi_pocket"][0]), "pocket post (bolt head)", (200, 70)), (tuple(Dv["pi_pocket"][1]), "pocket post (bolt head)", (-200, -60))], "Step 8: well cover and the Pi stack")

if __name__ == "__main__":
    main()
