#!/usr/bin/env python3
"""Round 10 (30 Nov 2026): paper budget for outline S1 (board stacked over the Pi and the packs) and the signal-bundle table of the connectivity plan.
  .venv/bin/python scripts/s1_budget.py > out/S1_budget.txt
Reads state/placement/outline_S1.json (box frame, provisional, CAD_SYNC exchange 44), the module files and the intent (through floorplan_pack.Placed, so
second-instance nets are renamed as in the checker). NOTHING is placed: this is arithmetic on boxes, pads and plug rooms, printed so that the numbers in
PACKING.md round 10 have a source. [calc] throughout."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import outline  # noqa: E402
import pack_checks5 as c5  # noqa: E402

MODS = fp.load_modules()
DROPPED = ("ui_env", "b13_spares", "conn_spare")
TAIL_KINDS = ("MINIFIT", "MICROFIT", "FUSEHOLDER", "HDR2", "USBC")      # parts whose solder tails stand under the board (TP2 / PADS4 are bare plated holes)
INST = {"b03_in": ("1", "2"), "b03_ntc": ("1", "2"), "conn_battery": ("1", "2"), "b04_port": ("1", "2"), "conn_dock": ("R", "L")}
IDS = {"b01_charger_a": "charger", "b01_ts2": "ts2", "b02_pv": "pv", "b03_bar": "bar", "b03_in": "in", "b03_ntc": "ntc", "b04_port": "port", "b04_shared": "shared", "b07_aon": "aon",
       "b08_mcu": "mcu", "b10_pi_a": "pi", "b11_pi_sig": "pisig", "b12_boost_a": "boost", "b12_switch": "switch", "b15_sht40": "sht", "conn_battery": "conn_battery", "conn_dock": "conn_dock",
       "conn_pi": "conn_pi", "conn_pv": "conn_pv", "conn_starlink": "conn_starlink", "ui_audiomoth": "audiomoth", "ui_button": "button", "ui_coin": "coin", "ui_usb": "usb"}


def placed_all():
    P = {}
    for name, m in sorted(MODS.items()):
        if name in DROPPED or name not in IDS:
            continue
        for k in INST.get(name, (None,)):
            pid = IDS[name] + (k or "")
            pl = dict(id=pid, module=name, xb=0.0, yb=0.0, rot=0, side="top")
            if k:
                pl["instance"] = k
            P[pid] = fp.Placed(pl, m)
    return P


def main():
    S = json.load(open(os.path.join(fp.ROOT, "state", "placement", "outline_S1.json")))
    P = placed_all()
    print("S1 paper budget and signal bundles (scripts/s1_budget.py; nothing placed) [calc]")
    # ---- 1. envelope
    bx = S["box"]["board_and_plug_room_inside"]
    print("\n1. Envelope (box frame X from the right inner wall, Y from the bottom inner wall; %s)" % S["status"][:60])
    room = {"Mini-Fit (PV, battery, dock)": 23.4 - 3.5, "Micro-Fit 4 (Starlink)": 20.35 - 0.5, "Micro-Fit 14 (Pi harness)": 26.75 - 5.0}
    for k, v in room.items():
        print("   plug past the board edge, %-28s %.2f mm (module keep-outs: room in front of the face less the set-back)" % (k + ":", v))
    top = bx[3] - max(room.values())
    x0, x1 = bx[0] + room["Mini-Fit (PV, battery, dock)"], bx[2] - room["Mini-Fit (PV, battery, dock)"]
    print("   board top edge at Y %.2f or lower with the Pi harness header on it (%.2f with PV / Starlink only)" % (top, bx[3] - room["Mini-Fit (PV, battery, dock)"]))
    print("   board short ends at X %.1f and %.1f if a Mini-Fit header stands on each: width %.1f; with no plug on the short ends X %.0f..%.0f: width %.0f" % (x0, x1, x1 - x0, bx[0], bx[2], bx[2] - bx[0]))
    yp = S["under"]["packs_top_to_y"]
    print("   packs under the board below Y %.0f: band for parts with solder tails and for edge plugs = Y %.0f..%.2f = %.2f mm deep" % (yp, yp, top, top - yp))
    # ---- 2. area
    box = lambda p: (p.box[2] - p.box[0]) * (p.box[3] - p.box[1])
    blocks = sum(box(p) for i, p in P.items() if not p.pl["module"].startswith("conn_"))
    conns = sum(box(p) for i, p in P.items() if p.pl["module"].startswith("conn_"))
    slide = 20.0 * 20.0
    tot = blocks + conns + slide
    print("\n2. Area: %d blocks %.0f mm2 + %d edge-connector footprints %.0f + coin cell slide path %.0f = %.0f mm2 (reduced scope, two battery inputs, comparator)" % (
        sum(1 for p in P.values() if not p.pl["module"].startswith("conn_")), blocks, sum(1 for p in P.values() if p.pl["module"].startswith("conn_")), conns, slide, tot))
    post = S["pi_post_hole"]["rect"]
    print("   %-34s %9s %8s %s" % ("board (X span x Y span)", "area mm2", "fill %", "note"))
    for w, y0, note in ((x1 - x0, 2.0, "largest with docks on the short ends"), (x1 - x0, 14.0, ""), (x1 - x0, 24.0, ""), (x1 - x0, 34.0, ""), (bx[2] - bx[0], 2.0, "largest, no plug on a short end"), (bx[2] - bx[0], 34.0, "")):
        h = top - y0
        a = w * h - (post[2] - post[0] + 2.0) * max(0.0, top - (post[1] - 1.0))
        print("   %5.1f x %5.1f (Y %4.1f..%.2f)        %9.0f %8.1f %s" % (w, h, y0, top, a, 100 * tot / a, note))
    print("   fill reached before: 77.2 % (R5_min, FAILED 8 checks), 71.3 % (U2b, FAILED 6), 67 to 69 % (layouts that passed placement only). PACKING.md rounds 5 to 9")
    full = sum(MODS[n]["bounding_box"]["w"] * MODS[n]["bounding_box"]["h"] * k for n, k in (("ui_env", 1), ("b13_spares", 1), ("conn_spare", 2)))
    print("   full scope adds: environment port, spare switches, two spare headers = %.0f mm2 of boxes and three more buses (VLOAD_SP 6.8 A, SP1_OUT, SP2_OUT 3.4 A)" % full)
    # ---- 3. parts with tails
    print("\n3. Parts with solder tails (may not stand over the packs, 0.5 mm under the board, below Y %.0f): module, part, kind, where in the module (x, y of w x h)" % yp)
    for i, p in sorted(P.items()):
        if i.endswith("2") or i.endswith("L"):
            continue
        for q in p.parts:
            if q["kind"].startswith(TAIL_KINDS):
                m = p.mod["bounding_box"]
                src = next(t for t in p.mod["parts"] if t["ref"] == q["ref0"])
                print("   %-13s %-6s %-12s (%.1f, %.1f) of %.1f x %.1f, %.1f mm tall" % (p.pl["module"], q["ref0"], q["kind"], src["x"], src["y"], m["w"], m["h"], q["h"]))
    print("   bare plated holes (no tail unless a wire is soldered for the bench): %s" % ", ".join(sorted("%s %s" % (p.pl["module"], q["ref0"]) for i, p in P.items() for q in p.parts if q["kind"] in ("TP2", "PADS4") and not (i.endswith("2") or i.endswith("L")))))
    # ---- 4. edge budget
    w = lambda n: MODS[n]["bounding_box"]["w"]
    print("\n4. Plug edges: header widths PV %.2f, Pi harness %.2f, Starlink %.2f, battery %.2f x 2, dock %.2f x 2 = %.2f mm (+ 1 mm between neighbours)" % (
        w("conn_pv"), w("conn_pi"), w("conn_starlink"), w("conn_battery"), w("conn_dock"), w("conn_pv") + w("conn_pi") + w("conn_starlink") + 2 * w("conn_battery") + 2 * w("conn_dock")))
    print("   top edge X %.1f..%.1f less the Pi post notch X %.1f..%.1f: %.1f mm free; each short end Y %.0f..%.2f: %.2f mm" % (x0, x1, post[0] - 1, post[2] + 1, x1 - x0 - (post[2] - post[0] + 2), yp, top, top - yp))
    # ---- 5. hub geometry against the flow rule
    st, br, pt = MODS["b03_in"], MODS["b03_bar"], MODS["b04_port"]
    pp = lambda m, key: next(q for q in m["ports"] if key in q["net"])
    a, b = pp(st, "BATA_P"), pp(st, "BAT_BANK")
    print("\n5. Hub geometry against `flow` (no chain may run back more than %.0f mm along either axis; scripts/pack_checks5.py DOUBLE_BACK)" % c5.DOUBLE_BACK)
    print("   input stage: battery + in at (%.1f, %.1f), bank node out at (%.1f, %.1f): %.1f mm apart along one axis, %.1f along the other" % (a["x"], a["y"], b["x"], b["y"], abs(a["y"] - b["y"]), abs(a["x"] - b["x"])))
    print("   battery header: footprint %.2f deep behind the edge + %.1f set-back; port block %.2f long (bank in at one end, PORT+ out at the other)" % (MODS["conn_battery"]["bounding_box"]["h"], 3.0, pt["bounding_box"]["w"]))
    print("   header + stage in line: %.2f mm; plug-and-tail band is %.2f mm deep: the stage cannot stand behind its header inside the band" % (MODS["conn_battery"]["bounding_box"]["h"] + st["bounding_box"]["h"], top - yp))
    # ---- 6. signal bundles
    X = c5.Ctx(dict(corridors=[], screws=[], rests=[], via_fields=[], board=dict(w=174.0, h=97.0)), P, 174.0, 97.0, outline.Outline(outline.default_dict(174.0, 97.0), D=97.0))
    pairs = {}
    for n, m in sorted(X.netmods.items()):
        if len(m) < 2:
            continue
        ms = sorted(m)
        hub = "mcu" if "mcu" in ms else ("shared" if "shared" in ms else ms[0])
        kind = c5.lane_kind(n) or ("power" if c5.is_power(n) else "signal")
        for o in ms:
            if o != hub:
                pairs.setdefault((o, hub), {}).setdefault(kind, []).append(n)
    print("\n6. Signal bundles: nets shared by two or more blocks (ground excluded), as a star to the MCU where the MCU is on the net (else to the port references, else to the first block)")
    print("   %-14s %-9s %5s  %s" % ("block", "to", "nets", "by kind (must-have-a-lane kinds named; 'signal' goes through the channel routing; 'power' = a bus of the power plan)"))
    tot_n = 0
    for (o, hub), kinds in sorted(pairs.items(), key=lambda t: (t[0][1], -sum(len(v) for v in t[1].values()))):
        n_ = sum(len(v) for v in kinds.values())
        tot_n += n_
        print("   %-14s %-9s %5d  %s" % (o, hub, n_, "; ".join("%d %s" % (len(v), k) for k, v in sorted(kinds.items()))))
    print("   %d block-to-block net ends in all; %d nets join two or more blocks" % (tot_n, sum(1 for m in X.netmods.values() if len(m) >= 2)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
