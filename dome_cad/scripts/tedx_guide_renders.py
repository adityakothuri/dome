"""Step pictures for Dome_Construction.md, rendered from the real TEDx CAD (step/tedx/*.step + tedx/layout.json).

    .venv/bin/python scripts/tedx_guide_renders.py
Writes reports/tedx/guide/*.jpg and the two wiring diagrams (*.png). Shaded CAD views with labels, not photos.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cadquery as cq
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import batteries_rev14 as BT  # noqa: E402
import product_rev14 as PR  # noqa: E402

LAY = json.loads((ROOT / "tedx" / "layout.json").read_text())
P, Dv, AC, BC = LAY["params"], LAY["derived"], LAY["A"], LAY["B"]
ST, OUT = ROOT / "step" / "tedx", ROOT / "reports" / "tedx" / "guide"
z, box = PR.z, PR.boxsolid
COL = dict(PR.COL)
COL.update(A=(.20, .21, .23), lid=(.16, .165, .175), wing=(.45, .46, .48), wlid=(.50, .51, .53), leg=(.30, .31, .34), hinge=(.30, .31, .33),
           insert=(.95, .65, .10), fuse=(.95, .80, .20), wago=(.95, .50, .10), relay=(.80, .25, .22), bme=(.62, .40, .80), pi=(.22, .62, .36),
           port=(.80, .81, .83), pp=(.85, .15, .15), cover=(.55, .57, .60), hi=(.10, .65, .95), desic=(.90, .90, .85))
FONT = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 25)
FONT_S = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 21)
W_, H_ = 1500, 1000


def load(k):
    return cq.importers.importStep(str(ST / f"tedx_{k}.step")).val()


def cyl(x, y, f0, f1, r):
    return cq.Solid.makeCylinder(r, f1 - f0, cq.Vector(x, y, z(f1)))


class Back:
    """orthographic view of the kit's back (dish behind it, +y up; the kit's +x is on the LEFT, as you see it on the bench)"""

    def __init__(self, fx, fy, half_h):
        self.fx, self.fy, self.h = fx, fy, half_h
        self.cam = ((fx, fy, -1000), (fx, fy, -30), (0, 1, 0))
        self.s = (H_ / 2) / half_h

    def px(self, x, y):
        return W_ / 2 - (x - self.fx) * self.s, H_ / 2 - (y - self.fy) * self.s

    def shot(self, actors, name, labels=(), title=None):
        p = OUT / name
        PR.render(actors, self.cam, p, ortho=self.h)
        annotate(p, [(self.px(x, y), t, d) for (x, y), t, d in labels], title)


class Bottom:
    """orthographic view of A's bottom face (the port face); the back of the kit is up"""

    def __init__(self, fx, ff, half_h):
        self.fx, self.ff, self.h = fx, ff, half_h
        self.cam = ((fx, -1200, z(ff)), (fx, -150, z(ff)), (0, 0, -1))
        self.s = (H_ / 2) / half_h

    def px(self, x, f):
        return W_ / 2 - (x - self.fx) * self.s, H_ / 2 - (f - self.ff) * self.s

    def shot(self, actors, name, labels=(), title=None):
        p = OUT / name
        PR.render(actors, self.cam, p, ortho=self.h)
        annotate(p, [(self.px(x, f), t, d) for (x, f), t, d in labels], title)


def annotate(path, labels, title=None):
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    for (px, py), text, (dx, dy) in labels:
        tx, ty = px + dx, py + dy
        d.line([(px, py), (tx, ty)], fill=(20, 20, 20), width=3)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(255, 255, 255), outline=(20, 20, 20), width=3)
        bb = d.textbbox((0, 0), text, font=FONT_S)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        x0 = tx - w / 2 if abs(dx) < 40 else (tx if dx > 0 else tx - w)
        y0 = ty - h - 8 if dy < 0 else ty + 4
        x0 = min(max(x0, 8), W_ - w - 12)
        y0 = min(max(y0, 8), H_ - h - 14)
        d.rectangle([x0 - 7, y0 - 5, x0 + w + 7, y0 + h + 9], fill=(255, 255, 255), outline=(20, 20, 20), width=2)
        d.text((x0, y0), text, fill=(10, 10, 10), font=FONT_S)
    if title:
        d.rectangle([0, 0, W_, 52], fill=(20, 22, 26))
        d.text((18, 12), title, fill=(255, 255, 255), font=FONT)
    im.save(path, quality=90)


def cmp_actor(name, color, grp=AC, op=1.0, mirror=False):
    s = box(grp[name]["box"])
    if mirror:
        s = s.mirror("YZ")
    return PR.actor(s, COL[color], op)


def ctr(name, grp=AC):
    b = grp[name]["box"]
    return (b[0] + b[1]) / 2, (b[2] + b[3]) / 2


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    parts = {k: load(k) for k in ("A_base", "A_lid", "adapter", "well_cover", "wing_base", "wing_L_base", "wing_lid", "stand", "release_key")}
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    mir = lambda s: s.mirror("YZ")  # noqa: E731
    A_HALF, a_bot, TOP, SPLIT, WT, WSPLIT = Dv["A_HALF"], Dv["a_bot"], Dv["TOP"], Dv["SPLIT"], Dv["WT"], Dv["W_SPLIT"]
    lg = Dv["leg"]
    base = [PR.actor(parts["A_base"], COL["A"], spec=.2), PR.actor(parts["adapter"], COL["adapter"])]
    V = Back(0, -91, 108)

    # --- 0 the finished kit ---
    L00, M00 = parts["stand"], box(lg["moving_leaf"])
    hinge0 = [PR.actor(sh, COL["hinge"]) for sh in (M00, mir(M00), box(lg["fixed_leaf"]), mir(box(lg["fixed_leaf"])))]
    for sx in (1, -1):
        hinge0.append(PR.actor(cq.Solid.makeCylinder(P["HINGE"]["knuckle_d"] / 2, 38, cq.Vector(sx * lg["x_c"] - 19, lg["knuckle"][0], z(lg["knuckle"][1])), cq.Vector(1, 0, 0)), COL["hinge"]))
    kit = [PR.actor(dish, COL["dish"], spec=.15), PR.actor(parts["A_base"], COL["A"], spec=.25), PR.actor(parts["A_lid"], COL["lid"], spec=.25), PR.actor(parts["adapter"], COL["adapter"]),
           PR.actor(parts["wing_base"], COL["wing"], spec=.25), PR.actor(parts["wing_lid"], COL["wlid"], spec=.25), PR.actor(parts["wing_L_base"], COL["wing"], spec=.25),
           PR.actor(mir(parts["wing_lid"]), COL["wlid"], spec=.25), PR.actor(L00, (.15, .155, .17), spec=.3)] + hinge0
    PR.render(kit, ((470, 300, -720), (0, -70, -40), (0, 1, 0)), OUT / "g00_kit.jpg")
    PR.render(kit, ((-430, -560, -560), (0, -100, -40), (0, 1, 0)), OUT / "g00_kit_low.jpg")
    # --- 1 printed parts, laid out ---
    lay = [(parts["A_base"], COL["A"], (0, 0, 0)), (parts["A_lid"], COL["lid"], (0, 0, -70)), (parts["adapter"], COL["adapter"], (0, 0, 55)),
           (parts["well_cover"], COL["cover"], (0, 0, -30)), (parts["wing_base"], COL["wing"], (45, 0, 0)), (parts["wing_lid"], COL["wlid"], (45, 0, -60)),
           (parts["wing_L_base"], COL["wing"], (-45, 0, 0)), (mir(parts["wing_lid"]), COL["wlid"], (-45, 0, -60)),
           (parts["stand"], COL["leg"], (0, 0, -125)), (parts["release_key"], COL["hi"], (0, -60, 55))]
    PR.render([PR.actor(s.translate(cq.Vector(*t)), c, spec=.25) for s, c, t in lay], ((640, -640, -760), (0, -85, -45), (0, 1, 0)), OUT / "g01_printed_parts.jpg")
    annotate(OUT / "g01_printed_parts.jpg", [], "Printed parts (11 pieces + 6 small test coupons)")

    # --- 2 inserts ---
    ins = [cyl(x, y, SPLIT - 6, SPLIT + 0.6, 2.6) for x, y in Dv["A_bosses"]]
    ins += [cyl(x, y, P["FLOOR"], P["FLOOR"] + P["PI_POSTS"] + 0.8, 2.4) for x, y in Dv["pi_insert"]]
    ins += [cyl(sx * Dv["lock"]["x"], Dv["lock"]["y"], Dv["finger"][5] - 5, Dv["finger"][5] + 0.6, 2.6) for sx in (1, -1)]
    lab = [((x, y), "M3 insert", (70 if x < 0 else -70, -70 if y > -100 else 70)) for x, y in Dv["A_bosses"][:1]]
    lab += [((Dv["pi_insert"][0][0], Dv["pi_insert"][0][1]), "2 x M2.5 inserts (the two narrow Pi posts)", (-230, -110))]
    lab += [((Dv["pi_pocket"][0][0], Dv["pi_pocket"][0][1]), "wide post: no insert", (-170, 60))]
    lab += [((Dv["lock"]["x"], Dv["lock"]["y"]), "M3 insert (wing lock), both sides", (-60, 110))]
    lab += [((Dv["A_bosses"][-1][0], Dv["A_bosses"][-1][1]), "4 x M3 inserts (lid)", (120, -60))]
    V.shot(base + [PR.actor(s, COL["insert"]) for s in ins], "g02_inserts_A.jpg", lab, "Step 4: heat-set inserts in the A base (orange)")

    # --- 3 well cover + Pi ---
    a3 = base + [PR.actor(parts["well_cover"], COL["cover"]), cmp_actor("pi_stack", "pi")]
    V.shot(a3, "g03_pi.jpg", [(ctr("pi_stack"), "Pi 5 + NVMe Base + Witty Pi (USB ports face UP the dish)", (0, 130)),
                              (ctr("well_cover"), "well cover: Starlink DC cable through the slot, butyl tape", (0, -120))], "Step 8: well cover and the Pi stack")

    # --- 4 electronics ---
    el = [cmp_actor(k, "fuse") for k in ("fuse_F1", "fuse_F2", "fuse_F5", "fuse_F6")] + [cmp_actor("wago_bus", "wago"), cmp_actor("relay_3click", "relay"),
                                                                                         cmp_actor("bme688", "bme"), cmp_actor("desiccant", "desic")]
    V.shot(a3 + el, "g04_electronics.jpg",
           [(ctr("fuse_F1"), "F1 10 A (pack R)", (-30, -150)), (ctr("fuse_F2"), "F2 10 A (pack L)", (120, -150)), (ctr("fuse_F5"), "F5 5 A (Starlink)", (-10, -105)),
            (ctr("fuse_F6"), "F6 5 A (Witty Pi)", (170, 40)), (ctr("wago_bus"), "4 x WAGO: +BUS / -BUS", (-190, 190)), (ctr("relay_3click"), "Relay 3 Click", (-190, -60)),
            ((AC["bme688"]["box"][1] + 1, -35), "BME688 (under F1)", (-230, 150)), (ctr("desiccant"), "silica gel", (-190, 30))], "Step 9: fuses, bus, relay and sensor (VHB tape)")

    # --- 5 ports (bottom face) ---
    B = Bottom(0, 38, 62)
    pa = [PR.actor(cq.Solid.makeCylinder(p["od"] / 2, p["proud"], cq.Vector(p["x"], a_bot + 1.2, z(p["f"])), cq.Vector(0, -1, 0)), COL["port"], spec=.6) for p in LAY["ports"]]
    names = dict(pv_plug="M12 blanking plug\n(spare vent nut inside)", vent_1="vent", vent_2="vent", pushbutton="power button", usbc="USB-C (AudioMoth)")
    off = dict(pv_plug=(170, -40), vent_1=(0, -130), vent_2=(0, 150), pushbutton=(-170, -40), usbc=(170, 60))
    B.shot([PR.actor(parts["A_base"], COL["A"], spec=.2), PR.actor(parts["A_lid"], COL["lid"], spec=.2)] + pa, "g05_ports.jpg",
           [((p["x"], p["f"]), names[p["name"]].replace("\n", " "), off[p["name"]]) for p in LAY["ports"]], "Step 6: the five ports on A's bottom face (kit's back is up)")

    # --- 6 batteries in A ---
    lp, _ = BT.build_LFH(lead_len=8.0)
    real = []
    for k in ("pack_AR", "pack_AL"):
        b = AC[k]["box"]
        c = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, z((b[4] + b[5]) / 2))
        cols_ = [(0, -1, 0), (-1, 0, 0), (0, 0, -1)]      # both packs the same way round: board up, leads at the top end
        real += PR.bat_actors(BT.placed(lp, cols_, c), show_cells=True)
    V.shot(a3 + el + real, "g06_batteries_A.jpg",
           [(ctr("pack_AR"), "pack R: on edge, board side up", (-200, 230)), (ctr("pack_AL"), "pack L: the same way round", (200, 230)),
            ((AC["pack_AR"]["box"][1], -110), "VHB strip on the face against the outer wall", (-150, -60)),
            ((AC["pack_AL"]["box"][0] + 12, AC["pack_AL"]["box"][3]), "leads come out at the TOP end", (230, -30))], "Step 13: the two packs in A (last, when they arrive)")

    # --- 7 wing ---
    Vw = Back(114, -91, 104)
    b = BC["pack_B"]["box"]
    cW = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, z((b[4] + b[5]) / 2))
    wp = PR.bat_actors(BT.placed(lp, [(0, -1, 0), (0, 0, 1), (-1, 0, 0)], cW), show_cells=True)
    wi = [PR.actor(parts["wing_base"], COL["wing"], spec=.2), cmp_actor("fuse_B", "fuse", BC), cmp_actor("pp_B", "pp", BC), cmp_actor("desiccant_B", "desic", BC)]
    wi += [PR.actor(cyl(x, y, WSPLIT - 6, WSPLIT + 0.6, 2.6), COL["insert"]) for x, y in Dv["B_bosses"]]
    Vw.shot(wi + wp, "g07_wing.jpg", [(ctr("pack_B", BC), "pack lies flat, board side toward A", (0, 90)), (ctr("fuse_B", BC), "F3 / F4 10 A fuse holder", (-330, 60)),
                                      (ctr("pp_B", BC), "Powerpole (red on top)", (130, -60)), (tuple(Dv["B_bosses"][0]), "2 x M3 inserts", (-190, -90)),
                                      ((b[1], -120), "VHB on this side (outer wall)", (-150, 130))], "Step 11: inside a wing (right wing shown; left is its mirror)")

    # --- 8 hinge / kickstand close-up ---
    def leg_at(al):
        piv = cq.Vector(0, lg["knuckle"][0], z(lg["knuckle"][1]))
        return parts["stand"].rotate(piv, piv + cq.Vector(1, 0, 0), al), box(lg["moving_leaf"]).rotate(piv, piv + cq.Vector(1, 0, 0), al)
    L0, M0 = leg_at(0)
    kn = cq.Solid.makeCylinder(P["HINGE"]["knuckle_d"] / 2, 38, cq.Vector(lg["x_c"] - 19, lg["knuckle"][0], z(lg["knuckle"][1])), cq.Vector(1, 0, 0))
    hk = [PR.actor(L0, COL["leg"], spec=.4), PR.actor(M0, COL["hinge"]), PR.actor(box(lg["fixed_leaf"]), COL["hinge"]), PR.actor(kn, COL["hinge"])]
    closed = [PR.actor(parts["A_base"], COL["A"], spec=.2), PR.actor(parts["A_lid"], COL["lid"], spec=.2), PR.actor(parts["wing_base"], COL["wing"], spec=.2),
              PR.actor(parts["wing_lid"], COL["wlid"], spec=.2)]
    PR.render(closed + hk, ((330, 110, -330), (100, -45, -70), (0, 1, 0)), OUT / "g08_hinge.jpg")
    annotate(OUT / "g08_hinge.jpg", [((640, 250), "fixed leaf: 2 x M4 x 8 into nuts in A's ear", (-170, -120)), ((760, 470), "moving leaf: 2 x M4 x 8 into the stand's inserts", (160, -130)),
                                     ((900, 800), "the stand folds flat: plate on A, rails in the steps", (120, 60))], "Step 12: hinge and stand (right side)")

    # --- 9 exploded mount ---
    tW = cq.Vector(0, -P["SLIDE"], -45)
    allc = [PR.actor(dish, COL["dish"], spec=.15), PR.actor(parts["A_base"], COL["A"], spec=.2), PR.actor(parts["A_lid"], COL["lid"], spec=.2), PR.actor(parts["adapter"], COL["adapter"]),
            PR.actor(parts["wing_L_base"], COL["wing"], spec=.2), PR.actor(mir(parts["wing_lid"]), COL["wlid"], spec=.2),
            PR.actor(parts["wing_base"].translate(tW), COL["wing"], spec=.2), PR.actor(parts["wing_lid"].translate(tW), COL["wlid"], spec=.2),
            PR.actor(leg_at(110)[0], COL["leg"])]
    PR.render(allc, ((520, -380, -560), (40, -80, -40), (0, 1, 0)), OUT / "g09_wing_on.jpg")
    annotate(OUT / "g09_wing_on.jpg", [((420, 560), "1. lower the wing on, 12 mm low", (-80, 150)), ((560, 420), "2. slide it UP the dish until it stops", (-200, -150)),
                                       ((700, 330), "3. one M3 x 10 lock screw (under the stand rail)", (150, -160))], "Step 14: wings slide on")
    print("guide renders written to", OUT)


if __name__ == "__main__":
    main()
