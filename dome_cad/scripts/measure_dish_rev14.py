"""Step 1 of rev14 (R567 layout): measure the Starlink Mini back from the official STEP.

Inputs: reports/dish_heightfield.npz (scripts/dish_heightfield.py, ray-cast from behind,
1 mm grid) and reports/dish_interface.json (v41 flank probe: floor foot under the lips).
Writes the "dish" block of rev14/layout.json (keeps any other blocks).

Heights are mm above the recess floor (dish z -6.46), positive toward the back.
Run: .venv/bin/python scripts/measure_dish_rev14.py
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FLOOR_Z = -6.46


def main():
    d = np.load(ROOT / "reports" / "dish_heightfield.npz")
    xs, ys, B = d["xs"], d["ys"], FLOOR_Z - d["z"]
    iface = json.loads((ROOT / "reports" / "dish_interface.json").read_text())
    foot = {r["y"]: r["R"]["foot_x"] for r in iface["flank_profile"]}

    def row(y):
        return B[np.argmin(abs(ys - y))]

    def edge(y):
        """Half-width of the recess as seen from behind (first x > 0 with back > 0.6 mm)."""
        r = row(y)
        for i in range(np.argmin(abs(xs)), len(xs)):
            if r[i] > 0.6:
                return float(xs[i]), float(r[i:i + 3].max())
        return None, 0.0

    # latch end wall: last floor row at x = 40 (beside the port pocket) going up the dish
    c40 = B[:, np.argmin(abs(xs - 40))]
    latch_y = float(max(ys[j] for j in range(len(ys)) if ys[j] < 20 and abs(c40[j]) < 0.6))
    bottom_y = float(ys.min())

    stations = []
    for y in [-4, -10, -20, -30, -40, -50, -60, -70, -80, -90, -100, -110, -120, -130, -140]:
        hx, wall = edge(y)
        stations.append({"y": y, "below_latch": round(latch_y - y, 1),
                         "half_width_from_behind": hx, "half_width_at_floor": foot.get(y, hx),
                         "wall_height": round(wall, 1)})

    side = (xs >= 60) & (xs <= 120)
    ps = np.polyfit(xs[side], row(-20)[side], 1)
    top = (ys >= 20) & (ys <= 140)
    pt = np.polyfit(ys[top], B[:, np.argmin(abs(xs))][top], 1)

    dish = {
        "source": "references/Starlink_G4_Mini_Dish.stp, ray-cast heightfield (scripts/dish_heightfield.py)",
        "status": "CAD-measured from the official STEP; not checked on a physical dish",
        "frame": "dish frame, CLAUDE.md s4; heights in mm above the recess floor (z -6.46), toward the back",
        "dish_size": [260.0, 299.0], "dish_thickness_at_recess": round(6.56 - FLOOR_Z, 2),
        "dish_max_thickness": round(6.56 + 30.10, 2), "sky_face_z": 6.56, "recess_floor_z": FLOOR_Z,
        "latch_y": latch_y, "port_pocket": {"y": [2.5, 12.5], "roof_above_floor": [17.5, 19.5]},
        "bottom_edge_y": bottom_y, "latch_to_bottom_edge": round(latch_y - bottom_y, 1),
        "recess_width_at_latch": {"between_lips_from_behind": 2 * stations[0]["half_width_from_behind"],
                                  "at_floor_under_lips": round(2 * foot[-4], 1), "y": -4},
        "recess_edge": "straight V, widens 0.60 mm per mm per side all the way down; flank lips (6 mm overhang) "
                       "y -4..-56 only; meets the dish edge rim at y about -143, open across the full width at the bottom edge",
        "recess_width_near_bottom_edge": {"y": -140, "width": 2 * edge(-140)[0]},
        "recess_width_at_bottom_edge": "open: floor runs to the 3-6 mm edge rim, about 248 of 260",
        "stations": stations,
        "raised_back": {
            "shape": "four-sided pyramid; the recess is cut into its lower half",
            "apex_above_floor": round(float(np.nanmax(B)), 1), "apex_y": 5.0,
            "side_faces": {"slope_deg": round(float(np.degrees(np.arctan(-ps[0]))), 1),
                           "falls_toward": "the dish's side edges (+-x); height depends on x only",
                           "height_formula": "about 0.265 * (130 - |x|) mm above floor"},
            "top_face": {"slope_deg": round(float(np.degrees(np.arctan(-pt[0]))), 1),
                         "falls_toward": "the dish's top edge (+y)"},
        },
    }
    out = ROOT / "rev14" / "layout.json"
    data = json.loads(out.read_text()) if out.exists() else {}
    data["dish"] = dish
    out.write_text(json.dumps(data, indent=1))
    print(json.dumps({k: dish[k] for k in ("latch_y", "latch_to_bottom_edge", "recess_width_at_latch",
                                          "recess_width_near_bottom_edge", "raised_back")}, indent=1))
    for s in stations:
        print(s)


if __name__ == "__main__":
    main()
