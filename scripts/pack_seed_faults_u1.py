#!/usr/bin/env python3
"""Seeded-fault run on a U1 layout (round 7): do the checks still bite on a POLYGON outline (band + two legs)?
  .venv/bin/python scripts/pack_seed_faults_u1.py state/placement/layout_U1_min_i.json > out/seeded_faults_U1_min_i.txt
One fault at a time is put into a copy of the layout; a fault is CAUGHT when the named check FAILS and its line holds the expected words, which the
unseeded run did not have (same rule as scripts/pack_seed_faults.py, whose runner is used). Faults that need something the layout does not have
(an under-board block, a bus that was not routed) are printed as SKIPPED, not counted as caught."""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pack_seed_faults as sf  # noqa: E402
import floorplan_pack as fp  # noqa: E402

MODS = sf.MODS
mod, cor = sf.mod, sf.cor


def faults(L):
    P = {pl["id"]: fp.Placed(pl, MODS[pl["module"]]) for pl in L["modules"]}
    find = lambda ref: next(q for p in P.values() for q in p.parts if q["ref"] == ref)
    has = lambda cid: any(c["id"] == cid for c in L["corridors"])
    l101, q101 = find("L101"), find("Q101")
    tall = max((q for p in P.values() for q in p.parts if q["h"] >= 11.9 and p.id == "charger"), key=lambda q: -abs(q["cx"] - l101["cx"]) - abs(q["cy"] - l101["cy"]))
    F = []

    def f(check, words, what, fn, need=True):
        F.append((check, words, what, fn, need))
    # ---- the polygon itself
    f("inside", "past the allowed area", "POLYGON: button header moved into the notch between the legs (Xb 80, Yb -30)", lambda L: mod(L, "button").update(xb=80.0, yb=-30.0))
    f("inside", "past the allowed area", "POLYGON: Pi regulator pushed 4 mm over the right leg's inner edge", lambda L: mod(L, "pi").update(xb=mod(L, "pi")["xb"] + 4.0))
    f("inside", "past the allowed area", "POLYGON: humidity sensor moved 3 mm over the band's left end", lambda L: mod(L, "sht").update(xb=mod(L, "sht")["xb"] + 3.0))
    f("stretch", "outside its stretch", "POLYGON: PV header slid 6 mm up the right short end, past the 18 mm plug-clear stretch", lambda L: mod(L, "conn_pv").update(yb=mod(L, "conn_pv")["yb"] + 6.0))
    f("stretch", "conn_starlink", "POLYGON: Starlink header moved to Xb 110 on the lower edge (over the Pi sockets: no plug edge there)", lambda L: mod(L, "conn_starlink").update(xb=110.0))
    f("stretch", "lies on no plug-capable edge", "POLYGON: battery A2 header moved onto the foot of the left leg (no leg edge takes a plug)", lambda L: mod(L, "conn_battery2").update(xb=160.0, yb=-57.0))
    f("rests", "off the board", "POLYGON: a rest moved into the notch between the legs", lambda L: L["rests"][0].update(xb=80.0, yb=-30.0), bool(L.get("rests")))
    f("screws", "keep-out leaves the board", "POLYGON: first screw moved into the notch between the legs", lambda L: L["screws"][0].update(xb=90.0, yb=-20.0))
    f("reach", "from a screw, limit", "POLYGON: every screw on the left leg (Yb < 0, Xb > 140) removed", lambda L: L.update(screws=[s for s in L["screws"] if not (s["yb"] < 0 and s["xb"] > 140)]))
    f("corridors", "off the board", "POLYGON: first rectangle of bus VBAT_SYS moved into the notch", lambda L: cor(L, "VBAT_SYS")["rects"][0].update(xb0=80.0, xb1=84.0, yb0=-20.0, yb1=-10.0), has("VBAT_SYS"))
    f("under", "limit", "POLYGON: an under-board block entered 12 mm tall (legs allow 10)", lambda L: None, False)
    # ---- the rest, one per check that has something to break
    f("modules", "MIRRORED", "module 'switch' mirrored", lambda L: mod(L, "switch").update(mirror=True))
    f("overlap", "button", "button header moved onto port 2", lambda L: mod(L, "button").update(xb=mod(L, "port2")["xb"], yb=mod(L, "port2")["yb"]))
    f("screws", "inside the keep-out", "first screw moved onto the charger's FETs", lambda L: L["screws"][0].update(xb=round(q101["cx"], 1), yb=round(q101["cy"], 1)))
    f("pedestal", "inside a pedestal", "pedestal of L101 stretched over a 12 mm capacitor (%s)" % tall["ref"],
      lambda L: L["pedestals"][0].update(xb0=min(L["pedestals"][0]["xb0"], tall["r"][0] - 1), yb0=min(L["pedestals"][0]["yb0"], tall["r"][1] - 1), xb1=max(L["pedestals"][0]["xb1"], tall["r"][2] + 1), yb1=max(L["pedestals"][0]["yb1"], tall["r"][3] + 1)))
    f("lid blocks", "is not listed", "one lid block deleted from the layout", lambda L: L["lid_blocks"].pop(0))
    f("lid steps", "not wholly under", "2.0 mm step of the first stepped block shortened by 4 mm", lambda L: L["lid_steps"][0]["inner"].update(xb1=L["lid_steps"][0]["inner"]["xb1"] - 4.0))
    f("bosses", "apart", "lid bosses 20 mm apart", lambda L: L.update(bosses=[[20.0, 29.0], [40.0, 49.0]]))
    f("access", "from the nearest edge", "humidity sensor moved 10 mm in from the edge", lambda L: mod(L, "sht").update(xb=mod(L, "sht")["xb"] - 10.0))
    f("ground", "no star ground", "star ground deleted", lambda L: L.update(star_ground=None))
    f("corridors", "VBAT_SYS is missing", "bus VBAT_SYS deleted", lambda L: L["corridors"].remove(cor(L, "VBAT_SYS")), has("VBAT_SYS"))
    f("returns", "VBAT_SYS (8.0 A) has no ground-return", "ground return of VBAT_SYS deleted", lambda L: L["corridors"].remove(cor(L, "GND_VBAT_SYS")), has("GND_VBAT_SYS"))
    f("leads", "J1701", "button header moved 60 mm right", lambda L: mod(L, "button").update(xb=mod(L, "button")["xb"] - 60.0))
    f("leads", "J102", "pack A2 NTC header (PROVISIONAL) moved 50 mm left of its plug", lambda L: mod(L, "ntc2").update(xb=mod(L, "ntc2")["xb"] + 50.0, yb=30.0))
    f("fields", "no via field", "the first via field deleted", lambda L: L["via_fields"].pop(0), bool(L.get("via_fields")))
    f("under bus", "under a FET", "port 1 bank feed moved under the charger's buck FETs", lambda L: cor(L, "BAT_BANK_P1")["rects"][0].update(xb0=q101["r"][0] - 10, xb1=q101["r"][2] + 10, yb0=q101["cy"] - 3.125, yb1=q101["cy"] + 3.125), has("BAT_BANK_P1"))
    import pack_checks5 as c5
    ql = next((c["id"] for c in L["corridors"] if c5.quiet_corridor(c)), None)      # a sense / NTC / reference / bus / USB lane the layout really has
    f("quiet lanes", "L101", "quiet lane %s moved under the charger inductor" % ql, lambda L: cor(L, ql)["rects"][0].update(xb0=l101["cx"] - 8, xb1=l101["cx"] + 8, yb0=l101["cy"] - 0.25, yb1=l101["cy"] + 0.25), ql is not None)
    f("spacing", "AON_BAT and 3V3_AON are", "lane 3V3_AON moved 0.05 mm beside lane AON_BAT",
      lambda L: cor(L, "3V3_AON")["rects"][0].update(xb0=cor(L, "AON_BAT")["rects"][0]["xb0"], xb1=cor(L, "AON_BAT")["rects"][0]["xb1"], yb0=cor(L, "AON_BAT")["rects"][0]["yb1"] + 0.05, yb1=cor(L, "AON_BAT")["rects"][0]["yb1"] + 0.55), has("AON_BAT") and has("3V3_AON"))
    pvp = next(d for d in find("J201")["pads"] if d["net"] == "PV_NEG")
    f("metal", "from the rest", "a rest moved 1 mm beside the PV header's PV_NEG joint", lambda L: L["rests"][0].update(xb=round(pvp["x"], 2), yb=round(pvp["r"][3] + 3.0, 2)), bool(L.get("rests")))
    f("zones", "PV-voltage pad", "button header moved onto the PV protection block (PV-voltage pads beside a low-voltage connector)", lambda L: mod(L, "button").update(xb=mod(L, "pv")["xb"] + 1.0, yb=mod(L, "pv")["yb"] + 16.0))
    return F


def main():
    path = sys.argv[1]
    L0 = json.load(open(path))
    base = sf.run(L0)
    print("seeded-fault run on %s (outline %s); unseeded: %d checks, FAIL: %s" % (os.path.relpath(path, fp.ROOT), L0.get("outline_file"), len(base), ", ".join(k for k, v in base.items() if v[0] == "FAIL") or "none"))
    print("%-12s %-8s %s" % ("check", "result", "fault -> what the check then says"))
    caught = n = 0
    seeded = set()
    for check, words, what, fn, need in faults(L0):
        if not need:
            print("%-12s %-8s %s -> the layout has nothing to seed this fault into" % (check, "SKIPPED", what))
            continue
        L = copy.deepcopy(L0)
        n += 1
        try:
            fn(L)
            r = sf.run(L)
            st, msg = r.get(check, ("?", "check did not run"))
        except Exception as ex:
            st, msg = "ERROR", "%s: %s" % (type(ex).__name__, ex)
        hit = st == "FAIL" and words in msg and (words not in base.get(check, ("", ""))[1] or msg != base[check][1])
        caught += hit
        seeded.add(check)
        k = msg.find(words)
        print("%-12s %-8s %s -> %s" % (check, "CAUGHT" if hit else "MISSED", what, ("..." + msg[max(0, k - 70):k + 110] + "...") if k >= 0 else "[%s] %s" % (st, msg[:150])))
    print("%d of %d seeded faults caught. Checks with no seeded fault: %s" % (caught, n, ", ".join(k for k in base if k not in seeded) or "none"))
    return 0 if caught == n else 1


if __name__ == "__main__":
    sys.exit(main())
