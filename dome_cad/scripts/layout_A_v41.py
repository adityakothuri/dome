"""Dome A v41 layout table: the single source of truth for every part and reserved zone.

Coordinates are dish frame x / y with h = height above the adapter plate top (z = -9.5 - h).
Boxes are (x0, x1, y0, y1, h0, h1). Status: "verified" = checked in CAD against a STEP,
"assumed" = from CLAUDE.md or a datasheet guess, not yet measured on a real part.

Run directly to write reports/dome_A_layout_v41.json.
"""
import json
from pathlib import Path

# --- shell (CLAUDE.md 6.1, unchanged from v40) ---
OUTLINE = [(-43.5, -2.0), (43.5, -2.0), (120.0, -149.0), (-120.0, -149.0)]
R_CORNER = 10.0
WALL = 3.0
FLOOR = 2.0            # v41: the base has its own sealed floor, h 0 to 2
PART_H = 48.0          # base / cap split
H_LID = 61.0
GROOVE = dict(inset=0.7, width=1.6, depth=1.8)   # measured from the v40 base (cap tongue 1.0 x 1.2 fits it)
BOSS_R, INSERT_R, INSERT_DEPTH = 4.0, 2.0, 7.0
BOSSES = [(s * x, y) for x, y in [(51.5, -38.0), (77.0, -87.0), (102.5, -136.0)] for s in (-1, 1)]

# --- dish interface (from reports/dish_interface.json, STEP-measured, not yet on a real dish) ---
DISH_FLOOR_H = -3.04         # recess floor, z -6.46
PLATE_T = 3.0                # adapter plate h -3 to 0, dish face sits on the floor
CL_DISH = 0.5                # nominal base/nose clearance to the dish, FDM ASA (0.35 for MJF)
CL_DISH_AX = (0.6, 0.5, 0.6)  # axis shifts used to cut it (x, y, h); 45 deg faces get about 0.42
CL_PLATE = 0.4               # adapter plate edge clearance to the dish
RAIL_BAND = dict(y0=-60.0, y1=-2.0, h0=2.0, h1=24.0, extra=4.0, x_min=30.0)  # inner wall thickening behind the lip cut
SHADOW_STEPS = 7             # 45 deg relief above the flank lip, mm (printability, no flat overhang)

# nose blocks: reach under the port-pocket roof, beside the plug channel
NOSE = dict(x0=19.0, x1=41.0, y0=-3.0, y1=12.5, h0=0.0, h1=19.5)

# Starlink plug channel and the A-side well (outside the sealed volume)
WELL = dict(x0=-27.0, x1=26.0, y0=-38.0, y1=-5.0, wall=2.0, h1=12.0)
CABLE_WINDOW = dict(x0=-17.0, x1=17.0, h0=0.0, h1=11.0)
GLANDS = [dict(name="M12 Starlink DC", x=-13.0, y=-22.0, hole_r=6.1),
          dict(name="M16 split, Ethernet", x=11.0, y=-22.0, hole_r=8.1)]
COVER_T = 2.5

# latch (upper divots); one per side, mirrored
DIVOT_UP = dict(cx=23.55, cy=-43.17, len=19.33, wid=3.10, depth=1.96, y0=-44.72, y1=-41.62)
LATCH = dict(
    arm_x0=19.5, arm_x1=46.0,          # free end .. root
    arm_y0=-48.5, arm_y1=-42.0,
    slot=0.8,
    tooth_x0=21.0, tooth_x1=30.0,
    tooth_y0=-44.42, tooth_y1=-42.42,  # lock face 0.3 off the divot's -y wall when seated
    tooth_h=1.2, tooth_lead=0.5,
    key_x0=20.6, key_x1=29.4, key_depth=1.7, key_t=1.5, key_chamfer=1.5,
    relief_depth=1.8,                  # pocket in the base floor above the arm
    pad=dict(x0=16.0, x1=50.0, y0=-52.0, y1=-39.0, h1=4.0),
)
CSK = dict(d_head=6.3, d_hole=3.4)    # M3 ISO 10642 into M3 x 6 inserts in the boss bottoms

# --- wall ports (CLAUDE.md 6.3); body zones are ASSUMED until parts are measured ---
PORTS = [
    dict(name="switch 12 mm IP67 LED", wall="bottom", x=-85.0, h=14.0, hole_r=6.0, body_r=9.0, body_len=30.0),
    dict(name="PV gland M12", wall="bottom", x=85.0, h=14.0, hole_r=6.0, body_r=9.5, body_len=12.0),
    dict(name="breather vent M12", wall="left", y=-100.0, h=13.0, hole_r=6.0, body_r=9.0, body_len=8.0),
    dict(name="AudioMoth USB-C 12 mm", wall="left", y=-116.0, h=14.0, hole_r=6.0, body_r=9.0, body_len=30.0),
    dict(name="RP-SMA bulkhead", wall="right", y=-100.0, h=13.0, hole_r=3.3, body_r=6.0, body_len=15.0),
    dict(name="service USB-C 12 mm", wall="right", y=-116.0, h=14.0, hole_r=6.0, body_r=9.0, body_len=30.0),
]

# --- interior (CLAUDE.md 6.5), boxes (x0, x1, y0, y1, h0, h1) ---
ZONES = {
    "battery":        dict(box=(-71, 71, -146, -61, 2, 27), status="assumed 142 x 85 x 25, sharp box (part number open)"),
    "tray":           dict(box=(-72, 71, -146, -61, 27, 29), status="v40 STEP reused"),
    "pi_stack":       dict(box=(-72, -16, -146, -61, 29.5, 57.5), status="assumed"),
    "pi_plug_room":   dict(box=(-52, -16, -61, -44, 29.5, 57.5), status="assumed"),
    "pcb":            dict(box=(17, 71, -146, -61, 29.5, 43.5), status="assumed (board not designed)"),
    "usb_wifi":       dict(box=(17, 45, -146, -126, 44.5, 57.5), status="assumed"),
    "harness_L":      dict(box=(-72, -16, -61, -47, 29.5, 57.5), status="assumed"),
    "harness_R":      dict(box=(17, 71, -61, -47, 29.5, 57.5), status="assumed"),
    "fuse_block":     dict(box=(-16, 16, -146, -128, 29.5, 50), status="assumed"),
    "gland_nuts":     dict(box=(-24, 22, -34, -10, 14.5, 26), status="assumed"),
}

# Starlink plug bodies: placeholder envelopes in the port channel (CLAUDE.md 14 item 1: measure them)
PLUG_KEEPOUT = [dict(name="DC plug", box=(-17, -3, -6, 12.4, -3.04, 9)),
                dict(name="Ethernet plug", box=(7, 17, -6, 12.4, -3.04, 9))]


def as_dict():
    return {k: v for k, v in globals().items() if k.isupper()}


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "reports" / "dome_A_layout_v41.json"
    out.write_text(json.dumps(as_dict(), indent=1))
    print("wrote", out)
