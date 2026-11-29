"""B pack, block level (phase 4 start): the shell's outer box docked on both sides of A, checked against Starlink's STEP.
Run: .venv/bin/python v2/scripts/build_b.py   Writes v2/state/build_b_checks.json
"""
import json
import sys
from pathlib import Path
import cadquery as cq
sys.path.insert(0, str(Path(__file__).parent))
import build_a as A

L, V2, ROOT = A.L, A.V2, A.ROOT
dk, o = L["dock"], L["A"]["outline"]
bs = dk["B_shell"]


def b_box(side):
    yc = dk[side]["centre_y"]
    x0, x1 = (o["x0"] - bs["out_x"], o["x0"]) if side == "near" else (o["x1"], o["x1"] + bs["out_x"])
    return A.box(x0, x1, yc - bs["along_y"] / 2, yc + bs["along_y"] / 2, bs["d"][0], bs["d"][1]), (x0, x1, yc)


def main():
    d = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    dish_d = d.intersect(cq.Solid.makeBox(160, 320, 60, cq.Vector(0, -160, -40))).mirror("XY").translate(cq.Vector(0, 0, -6.46))
    for side in ("near", "far"):
        b, (x0, x1, yc) = b_box(side)
        part = b if side == "far" else b.mirror("YZ")      # the dish half is the +x one; the near pack is checked mirrored
        v, g = A.vol_common(part, dish_d), A.dist(part, dish_d)
        A.check(f"B on the {side} dock vs the dish STEP: no interference, gap >= 1.0", v < 0.01 and g >= 1.0, f"{v:.1f} mm3, gap {g:.2f} mm")
        over = max(0.0, (x1 if side == "far" else -x0) - 130.0)
        print(f"  {side}: x {x0:.1f}..{x1:.1f}, y {yc - bs['along_y']/2:.1f}..{yc + bs['along_y']/2:.1f}; {over:.0f} mm past the dish's side edge")
    inner = bs["d"][1] - 1.5 - bs["d"][0] - bs["floor_t"]
    A.check("B inside height holds the 19 mm pack + 1 mm each side", inner >= bs["pack"][2] + 2 * bs["pack_clear"] - 1e-6, f"{inner:.1f} mm")
    A.check("B connector at mid thickness (one part for both sides)", abs(dk["centre_d"] - sum(bs["d"]) / 2) < 0.01, f"d {dk['centre_d']}")
    car = dk["carrier"]["size"][0] / 2
    for x, y in L["seal"]["screws"]:
        for side in ("near", "far"):
            if abs(x - dk[side]["wall_x"]) < 12 and abs(y - dk[side]["centre_y"]) < car + 3.2:
                A.check(f"lid screw post at ({x}, {y}) clear of the {side} dock carrier", False, "overlaps in y")
    kit = o["x1"] - o["x0"] + 2 * bs["out_x"]
    print(f"kit width {kit:.1f}")
    (V2 / "state" / "build_b_checks.json").write_text(json.dumps(A.CHECKS, indent=1))
    print(len(A.CHECKS), "checks,", sum(not c["ok"] for c in A.CHECKS), "failed")


if __name__ == "__main__":
    main()
