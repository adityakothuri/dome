#!/usr/bin/env python3
"""Seeded-fault run on the packing checker (mega prompt 20.5): one fault per check is injected into a copy of a layout; each check must fail ON ITS FAULT.
  .venv/bin/python scripts/pack_seed_faults.py [state/placement/layout_R5_min.json]  > out/seeded_faults_R5_min.txt
A fault counts as CAUGHT when the named check FAILS and its line now holds the expected words, which the unseeded run did not have. Files only; the
copies are written to out/tmp and removed."""
import contextlib
import copy
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402

MODS = fp.load_modules()
fp.MAXBAD = 10 ** 6


def run(L):
    L = copy.deepcopy(L)
    L["option"] = "seedtmp"
    path = os.path.join(fp.ROOT, "out", "tmp", "layout_seedtmp.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(L, open(path, "w"))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fp.check(path, MODS)
    out = {}
    for ln in buf.getvalue().splitlines():
        for st in ("PASS", "FAIL"):
            k = ln.find(" " + st + " ")
            if 0 < k <= 12 and ln[:k].strip() and not ln.startswith(" "):
                out[ln[:k].strip()] = (st, ln[k + 6:].strip())
    for f in (path, os.path.join(fp.ROOT, "out", "floorplan_seedtmp.svg")):
        if os.path.exists(f):
            os.remove(f)
    return out


def mod(L, mid):
    return next(m for m in L["modules"] if m["id"] == mid)


def cor(L, cid):
    return next(c for c in L["corridors"] if c["id"] == cid)


def faults(L):
    P = {pl["id"]: fp.Placed(pl, MODS[pl["module"]]) for pl in L["modules"]}
    find = lambda ref: next(q for p in P.values() for q in p.parts if q["ref"] == ref)
    l101, u101, q101 = find("L101"), find("U101"), find("Q101")
    tall = max((q for p in P.values() for q in p.parts if q["h"] >= 11.9 and p.id == "charger"), key=lambda q: -abs(q["cx"] - l101["cx"]) - abs(q["cy"] - l101["cy"]))
    F = []

    def f(check, words, what, fn):
        F.append((check, words, what, fn))
    f("modules", "MIRRORED", "module 'switch' mirrored", lambda L: mod(L, "switch").update(mirror=True))
    f("inside", "past the allowed area", "humidity sensor moved 1.5 mm over the outline", lambda L: mod(L, "sht").update(xb=mod(L, "sht")["xb"] + 3.0))
    f("overlap", "port2 / aon", "always-on supply moved onto port 2", lambda L: mod(L, "aon").update(xb=mod(L, "port2")["xb"], yb=mod(L, "port2")["yb"]))
    f("stretch", "conn_dockL", "dock L header moved into the no-plug stretch (Xb 120)", lambda L: mod(L, "conn_dockL").update(xb=120.0))
    f("stretch", "conn_starlink", "Starlink header set back 2 mm from the edge", lambda L: mod(L, "conn_starlink").update(yb=2.0))
    f("screws", "inside the keep-out", "screw H7 moved onto the charger's FETs", lambda L: next(s for s in L["screws"] if s["id"] == "H7").update(xb=round(q101["cx"], 1), yb=round(q101["cy"], 1)))
    f("reach", "from a screw, limit", "ninth post H9 removed", lambda L: L.update(screws=[s for s in L["screws"] if s["id"] != "H9"]))
    f("rests", "off the board", "rest R1 moved off the board", lambda L: L["rests"][0].update(xb=-5.0))
    f("posts", "under-board box", "rest moved into the MCU's under-board box", lambda L: L["rests"][-1].update(xb=P["mcu"].box[0] + 3.0, yb=P["mcu"].box[1] + 12.0))
    f("pedestal", "inside a pedestal", "pedestal of L101 stretched over a 12 mm capacitor (%s)" % tall["ref"],
      lambda L: L["pedestals"][0].update(xb0=min(L["pedestals"][0]["xb0"], tall["r"][0] - 1), yb0=min(L["pedestals"][0]["yb0"], tall["r"][1] - 1), xb1=max(L["pedestals"][0]["xb1"], tall["r"][2] + 1), yb1=max(L["pedestals"][0]["yb1"], tall["r"][3] + 1)))
    f("lid blocks", "is not listed", "one lid block deleted from the layout", lambda L: L["lid_blocks"].pop(0))
    f("lid steps", "not wholly under", "2.0 mm step of the first stepped block shortened by 4 mm", lambda L: L["lid_steps"][0]["inner"].update(xb1=L["lid_steps"][0]["inner"]["xb1"] - 4.0))
    f("bosses", "apart", "lid bosses 20 mm apart", lambda L: L.update(bosses=[[20.0, 29.0], [40.0, 49.0]]))
    f("access", "from the nearest edge", "humidity sensor moved 10 mm in from the edge", lambda L: mod(L, "sht").update(xb=mod(L, "sht")["xb"] - 10.0))
    f("under", "flat step", "MCU block moved up to Yb 30", lambda L: mod(L, "mcu").update(yb=30.0))
    f("ground", "no star ground", "star ground deleted", lambda L: L.update(star_ground=None))
    f("corridors", "PORT2 is missing", "bus PORT2 deleted", lambda L: L["corridors"].remove(cor(L, "PORT2")))
    f("returns", "PORT2 (12.0 A) has no ground-return", "ground return of PORT2 deleted", lambda L: L["corridors"].remove(cor(L, "GND_PORT2")))
    f("zones", "aon and boost are", "always-on supply moved against the boost", lambda L: mod(L, "aon").update(yb=P["boost"].box[1] - 16.8 - 1.0))
    f("flow", "dock L' runs back", "port 2 output drawn as a 60 mm loop up the board", lambda L: cor(L, "PORT2")["rects"].__setitem__(slice(0, 0), [dict(cor(L, "PORT2")["rects"][0], yb1=cor(L, "PORT2")["rects"][0]["yb1"] + 30.0, flow="y")]))
    f("leads", "J1701", "button header moved 50 mm right", lambda L: mod(L, "button").update(xb=mod(L, "button")["xb"] - 50.0))
    f("fields", "no via field", "the first 12 A via field deleted", lambda L: L["via_fields"].pop(0))
    f("under bus", "under a FET", "port 1 bank feed moved under the charger's buck FETs", lambda L: cor(L, "BAT_BANK_P1")["rects"][0].update(xb0=q101["r"][0] - 10, xb1=q101["r"][2] + 10, yb0=q101["cy"] - 3.125, yb1=q101["cy"] + 3.125))
    f("under bus", "exposed pad", "inner-2 lane AON_BAT moved under the charger IC's exposed pad", lambda L: cor(L, "AON_BAT")["rects"][0].update(xb0=u101["cx"] - 5, xb1=u101["cx"] + 5, yb0=u101["cy"] - 0.25, yb1=u101["cy"] + 0.25))
    f("quiet lanes", "L101", "NTC lane TS moved under the charger inductor", lambda L: cor(L, "TS")["rects"][0].update(xb0=l101["cx"] - 8, xb1=l101["cx"] + 8, yb0=l101["cy"] - 0.25, yb1=l101["cy"] + 0.25))
    f("spacing", "AON_BAT and 3V3_AON are", "lane 3V3_AON moved 0.05 mm beside lane AON_BAT",
      lambda L: cor(L, "3V3_AON")["rects"][0].update(xb0=cor(L, "AON_BAT")["rects"][0]["xb0"], xb1=cor(L, "AON_BAT")["rects"][0]["xb1"], yb0=cor(L, "AON_BAT")["rects"][0]["yb1"] + 0.05, yb1=cor(L, "AON_BAT")["rects"][0]["yb1"] + 0.55))
    f("shared nets", "does not reach hub", "I2C lane to the hub deleted", lambda L: L["corridors"].remove(cor(L, "L_hub_mcu")))
    f("channels", "no free channel", "a 3 mm wall of foreign copper drawn round the MCU box on the bottom, inner 2 and top",
      lambda L: L["corridors"].extend(dict(id="WALL_%s_%d" % (ly, k), net="WALL", layer=ly, amps=0.0, width_mm=3.0, rects=[dict(xb0=r[0], yb0=r[1], xb1=r[2], yb1=r[3], flow="x")],
                                           **{"from": dict(junction="W0"), "to": dict(junction="W0")})
                                      for ly in ("top", "inner", "bottom") for k, r in enumerate(((P["mcu"].box[0] - 6, P["mcu"].box[3] + 1, P["mcu"].box[2] + 6, P["mcu"].box[3] + 4), (P["mcu"].box[0] - 6, 0.6, P["mcu"].box[0] - 3, P["mcu"].box[3] + 4),
                                                                                                 (P["mcu"].box[2] + 3, 0.6, P["mcu"].box[2] + 6, P["mcu"].box[3] + 4)))))
    pvp = next(d for d in find("J201")["pads"] if d["net"] == "PV_NEG")
    f("metal", "from the rest R1", "rest R1 moved 1 mm beside the PV header's PV_NEG joint", lambda L: L["rests"][0].update(xb=round(pvp["r"][2] + 3.0, 2), yb=round(pvp["y"], 2)))
    f("depth", "over the enclosure's limit", "band depth entered as 99 mm", lambda L: L["board"].update(h=99.0))
    return F


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(fp.ROOT, "state", "placement", "layout_R5_min.json")
    L0 = json.load(open(path))
    base = run(L0)
    print("seeded-fault run on %s; unseeded: %d checks, FAIL: %s" % (os.path.relpath(path, fp.ROOT), len(base), ", ".join(k for k, v in base.items() if v[0] == "FAIL") or "none"))
    print("%-12s %-8s %s" % ("check", "result", "fault -> what the check then says"))
    caught, seeded = 0, set()
    for check, words, what, fn in faults(L0):
        L = copy.deepcopy(L0)
        try:
            fn(L)
            r = run(L)
            st, msg = r.get(check, ("?", "check did not run"))
        except Exception as ex:      # a fault the checker cannot even read is NOT caught
            st, msg = "ERROR", "%s: %s" % (type(ex).__name__, ex)
        hit = st == "FAIL" and words in msg and (words not in base.get(check, ("", ""))[1] or msg != base[check][1])
        caught += hit
        seeded.add(check)
        k = msg.find(words)
        print("%-12s %-8s %s -> %s" % (check, "CAUGHT" if hit else "MISSED", what, ("..." + msg[max(0, k - 70):k + 110] + "...") if k >= 0 else "[%s] %s" % (st, msg[:150])))
    print("%d of %d seeded faults caught. Checks with no seeded fault: %s" % (caught, len(faults(L0)), ", ".join(k for k in base if k not in seeded) or "none"))
    return 0 if caught == len(faults(L0)) else 1


if __name__ == "__main__":
    sys.exit(main())
