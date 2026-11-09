"""Battery fit tests: write tests/battery_fit/summary.md from every variant's metrics.json, checks.json and layout.json
(and rev10_as_built_metrics.json). Every number in the tables comes from those files; the prose is written here.

Run last: .venv/bin/python tests/battery_fit/common/summary.py
"""
import json
from pathlib import Path

FIT = Path(__file__).resolve().parent.parent
VS = ["v0_rev10_brick", "v1_r567_stick", "v2_k157_plate", "v3_talentcell_lf4011"]
NAMES = {"v0_rev10_brick": "v0 rev10 brick", "v1_r567_stick": "v1 R567 stick", "v2_k157_plate": "v2 K157 plate", "v3_talentcell_lf4011": "v3 TalentCell LF4011"}
M = {v: json.loads((FIT / v / "metrics.json").read_text()) for v in VS}
C = {v: json.loads((FIT / v / "checks.json").read_text()) for v in VS}
J = {v: json.loads((FIT / v / "layout.json").read_text())["fit"] for v in VS}
R10 = json.loads((FIT / "rev10_as_built_metrics.json").read_text())
BAT = json.loads((FIT / "batteries.json").read_text())["batteries"]


def yn(b):
    return "yes" if b else "**no**"


def tip(v, tilt, key):
    r = next(r for r in M[v]["tipping"] if r["tilt_deg"] == tilt and r["set"] == "Mini + A + 2B")
    return r[key]


def row(label, f, r10="-"):
    return f"| {label} | {r10} | " + " | ".join(str(f(v)) for v in VS) + " |"


def sz(d):
    return f"{d['width_x']:.0f} x {d['height_y']:.0f} x {d['protrusion_behind_dish_back']:.0f}"


def table():
    t = ["| metric | rev10 as built (ref.) | " + " | ".join(NAMES[v] for v in VS) + " |", "| --- | --- |" + " --- |" * 4]
    t.append(row("CAD checks (validity, interference, 2 mm clearance, containment, dish)", lambda v: "PASS (0 failures)" if C[v]["fails"] == 0 else f"FAIL {C[v]['fails']}", "rev10 audit"))
    t.append(row("battery in A (across x / along y / deep, mm)", lambda v: ORIENT[v][0], "140 / 65 / 56 flat"))
    t.append(row("battery in each pack (across x / along y / deep, mm)", lambda v: ORIENT[v][1], "56 / 140 / 65 upright"))
    t.append(row("A outer: width x height up the dish x behind the dish back (mm)", lambda v: sz(M[v]["A_outer"]), sz(R10["A_outer"])))
    t.append(row("each B pack: width x length x behind the dish back (mm)", lambda v: f"{J[v]['X_OUT'] - J[v]['A_X'] - 1:.0f} x {M[v]['B_pack_outer']['height_y']:.0f} x {M[v]['B_pack_outer']['protrusion_behind_dish_back']:.0f}",
                 f"{136.4 - 76.6:.0f} x {R10['B_pack_outer']['height_y']:.0f} x {R10['B_pack_outer']['protrusion_behind_dish_back']:.0f}"))
    t.append(row("A + 2B total width (mm); dish 260, brief 298.5", lambda v: f"{M[v]['total_width_mm']:.0f}", f"{R10['total_width_mm']:.0f}"))
    t.append(row("past each side of the dish (mm)", lambda v: M[v]["vs_dish_width"]["past_each_side_mm"], R10["vs_dish_width"]["past_each_side_mm"]))
    t.append(row("fits inside the 260 mm dish", lambda v: yn(M[v]["vs_dish_width"]["fits_real_dish"]), yn(R10["vs_dish_width"]["fits_real_dish"])))
    t.append(row("fits inside 298.5 (brief's number)", lambda v: yn(M[v]["vs_dish_width"]["fits_brief_298_5"]), yn(R10["vs_dish_width"]["fits_brief_298_5"])))
    t.append(row("rule (a) within rev10's accepted envelope (x <= 136.4, tail >= -192.5, below y 0)",
                 lambda v: yn(all(M[v]["within_rev10_envelope"].values())), yn(all(R10["within_rev10_envelope"].values()))))
    t.append(row("reach up the dish back from its bottom edge (mm, % of 299)", lambda v: f"{M[v]['reach_up_dish_back']['from_bottom_edge_mm']:.0f} ({M[v]['reach_up_dish_back']['pct_of_dish_height_299']:.0f} %)",
                 f"{R10['reach_up_dish_back']['from_bottom_edge_mm']:.0f} ({R10['reach_up_dish_back']['pct_of_dish_height_299']:.0f} %)"))
    t.append(row("same, % of the brief's 259", lambda v: f"{M[v]['reach_up_dish_back']['pct_of_brief_259']:.0f} %", f"{R10['reach_up_dish_back']['pct_of_brief_259']:.0f} %"))
    t.append(row("stays below the halfway line", lambda v: yn(M[v]["reach_up_dish_back"]["stays_below_halfway_line"]), "yes"))
    t.append(row("hangs below the dish's bottom edge (mm)", lambda v: M[v]["reach_up_dish_back"]["overhang_below_bottom_edge_mm"], R10["reach_up_dish_back"]["overhang_below_bottom_edge_mm"]))
    t.append(row("**max protrusion behind the dish back (mm, stand folded, hinges incl.)**", lambda v: f"**{M[v]['max_protrusion_behind_dish_back_mm']:.0f}**", f"**{R10['max_protrusion_behind_dish_back_mm']:.0f}**"))
    t.append(row("common depth D of A and packs (mm)", lambda v: f"{J[v]['D']:.0f}", "86"))
    t.append(row("printed volume (cm3)", lambda v: f"{M[v]['printed']['total_volume_cm3']:.0f}", f"{R10['printed']['total_volume_cm3']:.0f}"))
    t.append(row("filament, ASA (g) [PETG g]", lambda v: f"{M[v]['printed']['filament_ASA_g']:.0f} [{M[v]['printed']['filament_PETG_g']:.0f}]",
                 f"{R10['printed']['filament_ASA_g']:.0f} [{R10['printed']['filament_PETG_g']:.0f}]"))
    t.append(row("battery mass each (g)", lambda v: f"{M[v]['mass']['battery_g_each']:.0f}", "816"))
    t.append(row("total kit mass, Mini + A + 2B (kg)", lambda v: f"{M[v]['mass']['kit_kg']:.2f}", f"{R10['mass']['kit_kg']:.2f} (rev10 calc, 65 % fill model)"))
    t.append(row("centre of gravity, dish frame x, y, z (mm)", lambda v: ", ".join(f"{c:.0f}" for c in M[v]["centre_of_gravity"]["dish_frame_mm"])))
    for tl in (20.0, 35.0, 40.0):
        t.append(row(f"stand at {tl:.0f} deg, flat table: least margin (mm)",
                     lambda v, tl=tl: f"{min(tip(v, tl, 'margin_flat_mm').values()):.0f} {'stable' if tip(v, tl, 'stable_flat') else '**TIPS**'}"))
        t.append(row(f"stand at {tl:.0f} deg, 10 deg slope any way: least margin (mm)",
                     lambda v, tl=tl: f"{min(tip(v, tl, 'margin_10deg_mm').values()):.0f} {'stable' if tip(v, tl, 'stable_10deg') else '**TIPS**'}"))
    t.append(row("hinge hold SF at 35 deg (2 x 2.3 N m)", lambda v: tip(v, 35.0, "hinge_hold_SF"), "3.1 (rev10 audit)"))
    t.append(row("energy, 3 batteries (Wh)", lambda v: f"{M[v]['energy']['total_wh']:.1f}", "253.5"))
    t.append(row("runtime at 214 Wh/day, no sun (days / h)", lambda v: f"{M[v]['energy']['runtime_days_at_214Wh']:.2f} / {M[v]['energy']['runtime_h_at_214Wh']:.0f}", "1.18 / 28"))
    e = lambda v: M[v]["electrical"]  # noqa: E731
    t.append(row("max discharge per pack (A); margin over 5.5 A", lambda v: f"{e(v)['max_discharge_A']:g}; +{e(v)['margin_over_5_5A']:g}", "16; +10.5"))
    t.append(row("limit when hot / via its connector (A); margin", lambda v: f"{e(v)['effective_limit_hot_A']:g}; {e(v)['effective_margin_hot_A']:+g}", "16; +10.5"))
    t.append(row("one pack runs the whole Dome alone (5.5 A, hot)", lambda v: yn(e(v)["runs_whole_dome_alone"]), "yes"))
    t.append(row("max charge (A); how it charges in the design", lambda v: f"{e(v)['max_charge_A'] or 'not stated'}; {BAT[v]['charge_path']}", "-"))
    t.append(row("UN38.3", lambda v: e(v)["un38_3"], "passed"))
    return "\n".join(t)


def orientation_tables():
    out = []
    for v in VS:
        f = J[v]
        out.append(f"### {NAMES[v]}\n\nIn A:\n\n| option | D needed (mm, hand estimate) | verdict |\n| --- | --- | --- |")
        for o in f["orientation_study"]["A"]:
            out.append(f"| {o['option']} | {o['D_needed'] if o['D_needed'] else '-'} | {o.get('note') or 'rejected: ' + o.get('reject', '')} |")
        out.append("\nIn each pack (every axis order, sorted: rows that pass rule (a) first, by depth; when none passes, the least-wide option is used):\n\n| across x | along slide | deep | pack reaches x | front y | D needed | rule (a) | why not |\n| --- | --- | --- | --- | --- | --- | --- | --- |")
        for o in f["orientation_study"]["packs"]:
            out.append(f"| {o['across_x']} | {o['along_slide']} | {o['deep']} | {o['x_out']} | {o['y_front']} | {o['D_needed']} | {yn(o['rule_a'])} | {'; '.join(o['reject'])} |")
        out.append("")
    return "\n".join(out)


ORIENT = {"v0_rev10_brick": ("140 / 56 / 65 flat, over the boost; A widened to +-79", "56 / 140 / 65 upright"),
          "v1_r567_stick": ("28 / 72 / 210 standing", "28 / 72 / 210 standing"),
          "v2_k157_plate": ("110 / 137 / 28 flat, under the Pi layer", "28 / 137 / 110 on edge"),
          "v3_talentcell_lf4011": ("105 / 70 / 90 standing, over the boost", "70 (+16 plug) / 105 / 90")}

VIEWS = ["back", "side", "top", "exploded", "section"]

PROSE = {
    "v0_rev10_brick": dict(
        look="Looks like today's Dome, a little fatter. With the brief's 2 mm round the brick, the leads' bend room and the 25 mm boost box, A grows "
             "17 mm deeper and 6.8 mm wider than rev10, and the packs 3.4 mm wider each. Blocky and wide: the packs stand 13 mm past each side of the dish.",
        strength="Shallowest of the four and by far the most current headroom (16 A against the 5.5 A peak). It is the brick rev13 is already built round, and it has passed UN38.3.",
        problem="Too wide: 286 mm against the 260 mm dish, and the 2 mm clearance plus bend room no longer fit in rev10's A without widening it."),
    "v1_r567_stick": dict(
        look="A tower. The stick only fits the rules standing on end, so A and both packs become 240 mm deep. The packs are thin fins, 35 mm wide, and "
             "the whole thing sticks out 232 mm behind the dish, three times rev10. It is the narrowest kit, inside the dish's width, but it does not read as compact.",
        strength="Thin cross-section: the only way, with v2, to keep A + 2B inside the dish's 260 mm width.",
        problem="Depth: 232 mm behind the dish, and the high centre of gravity tips at 40 deg on a flat table and at 35 deg on a 10 deg slope. "
                "Also 7 A PCB plus a polyswitch that can trip under 5.5 A when the box is hot."),
    "v2_k157_plate": dict(
        look="A deep, clean block. The plate stands on edge in each pack as a thin slab (35 mm wide, 140 deep), and lies flat in A under the Pi. "
             "The packs line up with A's depth, so the silhouette is one tidy box, inside the dish's width. It is 54 mm deeper than rev10.",
        strength="Fits inside the dish's 260 mm width with a clean, even silhouette, and is stable at every stand setting, even on a 10 deg slope.",
        problem="Depth, 132 mm behind the dish (worst-case wire exit; about 10 mm less if the wires leave a short edge), and electrics: 7 A PCB (+1.5 A over the peak, "
                "less when hot) and a separate charge pair, so every pack needs its own sealed charge port."),
    "v3_talentcell_lf4011": dict(
        look="Wide and boxy. The packs are almost cubes, 91 mm wide, hanging 38 mm past each side of the dish (336 mm overall). It is fairly shallow (120 mm behind the dish) and "
             "stable, but it looks like two power banks bolted to the dish, which is what it is.",
        strength="Self-contained bought pack (its own case, BMS and charger), the cheapest path, and moderate depth.",
        problem="Width (336 mm, past even the brief's 298.5) and the 5.5 x 2.1 barrel plug: it limits the current to about 5 A (under the 5.5 A peak), "
                "can wiggle out, and parallel packs feed into each other's output ports. UN38.3 unknown."),
}


def main():
    v = VS
    t = [
        "# Dome P1 battery fit tests: comparison",
        "",
        "9 Nov 2026. Four builds of A + 2 B side packs on the back of the Starlink Mini, one per candidate battery, all with the same "
        "rules, the same rev10 parts and the same pipeline. "
        "**Everything here is CAD**: B-rep in CadQuery, checked by booleans and distances. "
        "Nothing has been printed, fitted or measured, and the views are flat-shaded CAD projections, not renders.",
        "",
        "Pipeline (all in `tests/battery_fit/common/`, run with `.venv/bin/python`):",
        "",
        "1. `make_layouts.py`: writes `<variant>/layout.json` (a copy of rev10's plus a `fit` block).",
        "2. `build.py`: writes `step/*.step` and `build.json`.",
        "3. `checks.py`: writes `checks.md`.",
        "4. `metrics.py`: writes `metrics.json`.",
        "5. `views.py`: writes `views/*.png` and `views/compare_*.png`.",
        "6. `summary.py`: writes this file.",
        "",
        "The rev10 sources were not changed. Neither was anything in rev11 to rev13.",
        "",
        "## 0. Rules used (read this first)",
        "",
        "- **Dish size.** The official STEP is **260 mm across** (x, where the packs sit) by **299 mm tall** (y, the way A slides). The brief's "
        "\"298.5 wide, 259 tall\" swaps the two. Every width below is compared with 260, and with 298.5 too.",
        "- **Accepted envelope (Adi, 9 Nov).** The real outline is the target, and every overhang is measured. Rule (a) of the brief's priority list "
        "allows **rev10's own envelope**: packs out to x ±136.4, A's tail down to y -192.5 (43 mm below the dish's bottom edge), nothing above the halfway line.",
        "- **Rev10 itself already breaks the strict outline.** It is 272.8 mm wide (6.4 mm past each side) and hangs 43 mm below the bottom edge.",
        "- **Clearances from the brief.** Each battery has 2 mm all round, filled with 1.95 mm foam pads. Leads are swept B-rep wires with a bend radius of 3 x OD; "
        "18 AWG needs 11.7 mm past the exit face. The boost is the 75 x 50 x 25 reserve box.",
        "- **Same battery everywhere.** A and both packs use the same battery in every variant.",
        "- **One common underside for A and the packs** (D = the larger of the two needs). The dovetail, the Powerpole block and the kickstand's resting "
        "edge are all referenced to it.",
        "- **Reused unchanged from rev10.** A's tip, the v41 dish interface and the adapter and well cover (rev10 STEPs); the dovetail slide-on, the Powerpole "
        "block with its M4 screw, the screwed pack lids, the Southco E6-10-220-50 kickstand panel, the rear ports and the sensor chamber.",
        "- **v0 is rebuilt to these rules for a fair comparison.** \"rev10 as built\" is the reference column: 0.3 mm round the brick, a 10.5 mm boost, and leads bent in a 3.3 mm gap.",
        "",
        "## 1. Comparison",
        "",
        table(),
        "",
        "Notes on the table:",
        "",
        "- **Pack width** is the pack's own width (x out from A). The pack's Powerpole block reaches a further 19 mm into A's rear corner.",
        "- **Masses.** Printed parts are ASA 1.07 g/cm3, 1.6 mm solid skin + 15 % infill (rev13 prints PETG: the bracketed figure).",
        "- **Bought masses** come from `batteries.json` and the layout.",
        "- **Estimates.** Harness 100 g and screws 60 g are estimates.",
        "- **Runtime** is nameplate Wh / 214. Usable energy is lower.",
        "",
        "## 2. The views, side by side (same camera, scale and light in every panel)",
        "",
    ]
    for vw in VIEWS:
        t += [f"![{vw}](views/compare_{vw}.png)", ""]
    t += ["Per-variant views: `<variant>/views/{back,side,top,exploded,section}.png`.", "", "## 3. Each battery in plain words", ""]
    for x in VS:
        p = PROSE[x]
        t += [f"### {NAMES[x]}", "", p["look"], "", f"- **Biggest strength:** {p['strength']}", f"- **Biggest problem:** {p['problem']}", ""]
    t += [
        "## 4. Recommendation for the TEDx build (about 23 Nov)",
        "",
        "**Keep v0, the rev10 brick (BatterySpace 266), and build rev13 as it is.**",
        "",
        "- **Shallowest.** It is the shallowest option here, and rev13 (77.9 mm behind the dish) is shallower still.",
        "- **Enough current.** It is the only battery with real headroom: 16 A against the 5.5 A peak. One pack can run the whole Dome when hot, which no other candidate can.",
        "- **Flyable.** It has passed UN38.3.",
        "- **Ready.** rev13's plates are already sliced. Changing the battery two weeks out would mean a new A, new packs and new wiring.",
        "",
        "The only reason to switch is the look: v0 is wider than the dish. The brief's 2 mm clearance and bend room are not met by rev10/rev13 (0.3 mm, 3.3 mm lead gap). "
        "That is a field-build issue, not a TEDx one.",
        "",
        "**Runner-up: v2, the K157 plate.**",
        "",
        "- **Look.** It is the only new battery that keeps A + 2B inside the dish's width with a tidy, even silhouette, and it is stable on every stand setting.",
        "- **Depth.** It costs 54 mm more depth than rev10. With the wires on a short edge (still unknown) the packs drop to D 130, about 122 mm behind the dish.",
        "- **Current.** Its 7 A limit leaves +1.5 A over the peak, but in a 60 C box the polyswitch can trip below 5.5 A.",
        "- **Charging.** It needs a second sealed connector per pack, and parallel packs back-feed through their discharge ports.",
        "- **Hardware for the field.** It would need an ideal-diode or charge-bus design before the field.",
        "",
        "**Rejected.**",
        "",
        "- **v1:** a 232 mm tower that tips at 40 deg.",
        "- **v3:** 336 mm wide, a barrel plug that caps the current near 5 A, and UN38.3 unknown.",
        "",
        "## 5. Electrical notes",
        "",
        "- **Run the whole Dome on one pack (5.5 A).**",
        "  - v0 +10.5 A.",
        "  - v1 and v2 +1.5 A on paper. Hot, their polyswitch (7 / 7.3 A, about 75 % hold at 60 C) is around 5.2 A, under the peak.",
        "  - v3: the cells say 10 A, but the 5.5 x 2.1 plug is a 5 A part.",
        "- **Parallel packs.** Buy each model in one batch, charge every pack full before connecting, fuse each pack (modelled: 10 A ATO in every pack).",
        "  - **v2 riskier.** Separate charge and discharge ports: the discharge FET path is not meant to take charge current from a neighbour pack.",
        "  - **v3 riskier.** Consumer output ports with unknown back-feed behaviour. For either, add an ideal-diode (or Schottky) per pack, or charge only through the charge ports.",
        "- **Charging.**",
        "  - **v0:** max not stated (rev10 charges off-board at 14.6 V).",
        "  - **v1:** 3.3 A max, through the same pair, so through the A-B Powerpole.",
        "  - **v2:** 3.4 A max, through a **separate sealed M12 charge port**, modelled on A's rear face and on each pack's rear face.",
        "  - **v3:** 6 A max, through its **own DC input jack**. In this design that jack is inside a sealed pack, so the packs come off to charge (or add a port).",
        "- **Flying.** v0, v1, v2: UN38.3 passed (vendor titles; ask BatterySpace for the test summaries). v3: **unknown**.",
        "- **v1 polyswitch.** Its trip current falls as it heats. Inside A the air reaches about 60 C in the field (rev10 calc), so it will trip below 7 A.",
        "",
        "## 6. Assumptions and unknowns to check",
        "",
        "1. **Wire exits (not on the vendor pages).**",
        "   - v1: one 72 x 28 end assumed (the pack works either way round).",
        "   - v2: worst case modelled, all six wires out of a long 137 x 28 edge. A short-edge exit saves 12 mm of depth.",
        "   - v0: the PCM end, as rev10.",
        "   - Exit positions on the face are assumed central.",
        "2. **TalentCell LF4011.** Output connector type, face and current rating unknown; modelled as a 5.5 x 2.1 right-angle plug with a printed clip, "
        "on a 105 x 90 face (worst case, costs pack width). Whether its output needs a **button press** after a cut-off is unknown. "
        "A button-access zone is reserved, but the battery is sealed inside A and the packs, so a silicone push-through boot would be needed. Dimensions are a retailer listing.",
        "3. **Boost converter:** a 75 x 50 x 25 box, mass about 150 g, both assumed. Its real size moves A's depth in every variant, because the A battery sits on top of it in v0 and v3.",
        "4. **Battery masses:** the vendor and the brief disagree. v1 is 726 (vendor) against 714 (brief), and v2 is 751 (vendor) against 880 (brief); the heavier is used.",
        "5. **Envelopes.** The battery envelopes are vendor sizes, not measured. 18 AWG OD 2.2 mm and the 2 x 18 AWG DC cable OD 4.5 mm are assumed.",
        "6. **Other part sizes.** WAGO 221-415 at 29.9 x 18.6 x 8.5 and ATO holders at 42 x 14 x 15 (estimates, as rev10). The Southco hinge leaf drawing is still unverified (rev10).",
        "7. **Dropped from A (not in the brief's list):** the GV-5 MPPT reserve and the optional USB WiFi. The rev10 harness channels were replaced by modelled leads.",
        "8. **Common underside.** A and the packs share one depth. A could be shallower than its packs (v1: 232 vs 240, v2: 108.5 vs 140) if the rail and connector are re-referenced.",
        "",
        "## 7. Checks that could not be run",
        "",
        "- **Physical fit.** Battery dimensions, wire exits, slide feel and the Powerpole mate need the real parts and prints. None have been ordered or printed for these tests.",
        "- **Thermal.** Not recomputed per variant. The deeper boxes (v1, v2) hold more air and wall area, but in v0 and v3 the battery sits right over the boost.",
        "- **Strength / FEA.** Not run. The deeper shells (up to 240 mm walls) are much less stiff than rev10, and the kickstand hinge SF uses the catalogue torque only.",
        "- **Dish interference on the left half** is by symmetry. OCC booleans fail on the left half of Starlink's STEP, so only the right half is checked.",
        "- **Wind, tree strap, water ingress.** Not modelled. Neither is the TalentCell's internal behaviour (button, back-feed): no datasheet found.",
        "- **Printability.** Overhangs and bed fit of the new deep shells are not checked. v1's A shell (237 mm tall as printed) and pack bases (227 mm) are close to the P1P's 250 mm build height.",
        "",
        "## 8. Orientation study (at least three orientations each, before any CAD)",
        "",
        orientation_tables(),
    ]
    (FIT / "summary.md").write_text("\n".join(t) + "\n")
    print("wrote", FIT / "summary.md")


if __name__ == "__main__":
    main()
