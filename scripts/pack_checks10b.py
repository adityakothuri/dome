#!/usr/bin/env python3
"""Floorplan checker V10b (4 Dec 2026, round 30): V10 (scripts/pack_checks10.py, installed unchanged) with two changes. Both are logged under
"Rule changes for Adi to review (4 Dec, round 30)" in overnight/STATE.md.

  .venv/bin/python scripts/floorplan_pack_v10b.py state/placement/layout_V17_D89.75.json > out/V17_D89.75_check.txt

1. OWNER-DIRECTED (Adi, 4 Dec 2026, relayed by the coordinator): "we dont need a 45mm limit for screws. this pcb needs only like 6-8 screws max,
   dont overdo it (unless completely necessary)."
   The V8 row `reach` (every board point within 45 mm of a screw) is RETIRED. It is not deleted silently: its figure is still printed, as
   information, inside the new row. The new row `screw rule` FAILS unless ALL of these hold:
   a. the layout has 5 to 8 screw posts (owner: 6 to 8 max, do not overdo it; the 5 posts of V16b / V17 are the minimum the outline file gives);
   b. the plate model (state/calcs/board_flex_v17.py `suff`: the critic's overnight_5 M2 model on the layout's outline, posts and rests) under
      the lid gap pads (state/placement/ENCLOSURE_PAD_FORCES.md):
      - every lid contact keeps contact in the nominal and the worst case (mean board deflection under the pad smaller than the pad's squeeze);
      - the largest deflection in the worst case and with 85 N as a fixed force is DEF_LIM or less;
   c. a 20 N push straight down at each edge connector's mating face and at each top-entry header (critic overnight_5 M8's figure; the in-plane
      mate forces of BOARD_SHAPE_REQUIREMENTS.md section 7 go into the posts as shear and do not bend the board) deflects the board at that
      point by DEF_LIM or less, with the rests carrying push.
   The 20 N PULL cases (unmating, where rests do not hold) are computed and printed but not judged. No unmate force is on file for the GH
   headers (refs/datasheets/txt/jst_gh.txt gives none), and the bench test of BOARD_SHAPE_REQUIREMENTS.md section 7 is the evidence owed.
   DEF_LIM = 0.5 mm is MY figure (no board-flex limit is on file); Adi to accept or set one.
   The plate model runs in KiCad's Python (the only interpreter here with numpy), as a subprocess. Results are cached by input hash in out/tmp/flex_cache.
3. ADDED `pv spacing` (solar audit H3): every pad on a PV net (intent v over 50 V, which is exactly D-054's list) keeps 1.0 mm from every pad on
   a net of 50 V or less of ANOTHER part, inside modules and across them; pads of one footprint exempt (KiCad custom rule in PLAN). V10's `pads` tested
   corridors against pads only.
2. Plane under a via field at the project pitch (model correction to V9 `returns`, V10's own via model). V9 counts a non-GND via field as a solid
   hole in the GND plane, because at V8's 1.0 mm pitch the web between antipads was under layer_count.md V6g rule 2. At the 1.3 mm pitch V10
   enforces, rule 2 states a 0.6 mm web between 0.7 mm antipads, so the plane is perforated, not cut. V10b leaves such a field's cells in the
   plane (it no longer splits regions). In every `returns` slice they count only for the web fraction 0.6 / 1.3 of their width. Fields at a
   smaller pitch are still cut whole.
"""
import hashlib
import io
import json
import math
import os
import subprocess
import sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402
import pack_checks9 as c9  # noqa: E402
import pack_checks10 as c10  # noqa: E402

VERSION = "V10b (4 Dec 2026, round 30: V10 + the owner's screw rule in place of `reach`, plane perforation at the 1.3 mm via pitch)"
SCREWS = (5, 8)
DEF_LIM = 0.5
PUSH_N = 20.0
LID_FIXED_N = 85.0
WEB = 0.6 / 1.3      # layer_count.md V6g rule 2: 0.6 mm web per 1.3 mm pitch
KIPY = "/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
FLEX = os.path.join(fp.ROOT, "state", "calcs", "board_flex_v17.py")
TOP_ENTRY = ("J101", "J102", "J402", "J432", "J1401", "J1402", "J1701")
CACHE = os.path.join(fp.ROOT, "out", "tmp", "flex_cache")


# ---------------------------------------------------------------- 2. perforated plane
def _perforated(f):
    return f["net"] != "GND" and c5.VIA_PITCH >= 1.3 - 1e-9


def install_plane():
    init9, slices9 = c9.Plane.__init__, c9.Plane.slices

    def init(self, X):
        keep = X.fields
        X.fields = [f for f in keep if not _perforated(f)]
        try:
            init9(self, X)
        finally:
            X.fields = keep
        self.perf = [c5.rr(f) for f in keep if _perforated(f)]
        for r in self.perf:
            self.cuts.append((r, c9.VIA_CLR, "perforated via field (web %.0f %%)" % (100 * WEB)))

    def in_perf(self, x, y):
        return any(r[0] - c9.VIA_CLR <= x <= r[2] + c9.VIA_CLR and r[1] - c9.VIA_CLR <= y <= r[3] + c9.VIA_CLR for r in self.perf)

    def slices(self, c, need):
        out = []
        for (x, y, unc, labs, seg), k in zip(slices9(self, c, need), _slice_rects(c)):
            r = c5.rr(k)
            lost = 0
            if k["flow"] == "x":
                hw = need + (r[3] - r[1]) / 2
                ixx = self.ix(x)
                for j in range(self.iy(y - hw), self.iy(y + hw) + 1):
                    if 0 <= j < self.ny and 0 <= ixx < self.nx and self.g[j][ixx] and in_perf(self, self.ox + (ixx + 0.5) * c9.PLANE_STEP, self.oy + (j + 0.5) * c9.PLANE_STEP):
                        lost += 1
            else:
                hw = need + (r[2] - r[0]) / 2
                iyy = self.iy(y)
                for j in range(self.ix(x - hw), self.ix(x + hw) + 1):
                    if 0 <= iyy < self.ny and 0 <= j < self.nx and self.g[iyy][j] and in_perf(self, self.ox + (j + 0.5) * c9.PLANE_STEP, self.oy + (iyy + 0.5) * c9.PLANE_STEP):
                        lost += 1
            out.append((x, y, unc - lost * c9.PLANE_STEP * (1 - WEB), labs, seg))
        return out
    c9.Plane.__init__ = init
    c9.Plane.slices = slices


def _slice_rects(c):
    """The rectangle each of pack_checks9.Plane.slices' samples comes from, in the same order."""
    out = []
    for k in c["rects"]:
        r = c5.rr(k)
        n = max(1, int(round(((r[2] - r[0]) if k["flow"] == "x" else (r[3] - r[1])) / c9.PLANE_STEP)))
        out += [k] * n
    return out


# ---------------------------------------------------------------- 1. the owner's screw rule
def flex_inputs(X):
    L = X.L
    od = json.load(open(os.path.join(fp.ROOT, L["outline_file"])))
    H = L["board"]["h"]
    ev = lambda v: float(eval(str(v).replace("D", "(%r)" % H))) if isinstance(v, str) else float(v)
    pads = []
    for st in L.get("lid_steps", []):
        i, o = st["inner"], st["outer"]
        pads.append(dict(name=st["name"] + " (2.0 mm step)", rect=[i["xb0"], i["yb0"], i["xb1"], i["yb1"]], t=1.0, s=0.2))
        pads.append(dict(name=st["name"] + " (3.5 mm step)", rect=[o["xb0"], o["yb0"], o["xb1"], o["yb1"]], t=2.0, s=0.6, minus=[i["xb0"], i["yb0"], i["xb1"], i["yb1"]]))
    for pd in L.get("pedestals", []):
        if pd.get("ref") == "L101":
            pads.append(dict(name="L101 pedestal", rect=[pd["xb0"], pd["yb0"], pd["xb1"], pd["yb1"]], t=1.5, s=0.5))
        elif pd.get("ref") == "L1001":
            pads.append(dict(name="L1001 pedestal", rect=[pd["xb0"], pd["yb0"], pd["xb1"], pd["yb1"]], t=1.0, s=0.25))
    conns = []
    for p in X.P.values():
        if getattr(p, "edge_y", None) is not None and p.parts:
            conns.append(["%s (edge header)" % p.parts[0]["ref"], round(p.face[0], 2), round(p.face[1], 2), PUSH_N])
        for q in p.parts:
            if q["ref"] in TOP_ENTRY:
                conns.append(["%s (top entry)" % q["ref"], round(q["cx"], 2), round(q["cy"], 2), PUSH_N])
    return dict(polygon=[[ev(x), ev(y)] for x, y in od["polygon"]], posts=[[s["xb"], s["yb"], s["id"]] for s in L["screws"]],
                rests=[[r["xb"], r["yb"], r["id"]] for r in L["rests"]], pads=pads, conns=sorted(conns))


def flex(X):
    inp = flex_inputs(X)
    key = hashlib.sha1(json.dumps(inp, sort_keys=True).encode()).hexdigest()[:16]
    os.makedirs(CACHE, exist_ok=True)
    out = os.path.join(CACHE, key + ".json")
    if not os.path.exists(out):
        ip = os.path.join(CACHE, key + "_in.json")
        json.dump(inp, open(ip, "w"))
        if not os.path.exists(KIPY):
            return None, "KiCad's Python (numpy) not found at %s: the plate model cannot run" % KIPY
        r = subprocess.run([KIPY, FLEX, "suff", ip, out], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(out):
            return None, "plate model failed: %s" % (r.stderr.strip().splitlines()[-1:] or ["?"])[0]
    return json.load(open(out)), None


def check_screw_rule(X, reach_line):
    bad, rows = [], ["screw rule (OWNER-DIRECTED, round 30): 5 to 8 posts; plate model (state/calcs/board_flex_v17.py suff), limit %.1f mm (MY figure):" % DEF_LIM]
    n = len(X.L.get("screws", []))
    if not (SCREWS[0] <= n <= SCREWS[1]):
        bad.append("%d screw posts: the owner's rule is %d to %d" % (n, SCREWS[0], SCREWS[1]))
    R, err = flex(X)
    if R is None:
        bad.append(err)
    else:
        for c in R["cases"]:
            if c["kind"] == "lid":
                lost = [p["pad"] for p in c["pads"] if not p["keeps_contact"]]
                if "85 N" not in c["case"] and lost:
                    bad.append("%s: lid contact lost at %s (board moves away by more than the pad's squeeze)" % (c["case"], "; ".join(lost)))
                if "nominal" not in c["case"] and c["max_mm"] > DEF_LIM + 1e-9:
                    bad.append("%s: the board deflects %.2f mm at (%.0f, %.0f), limit %.1f mm" % (c["case"], c["max_mm"], c["at"][0], c["at"][1], DEF_LIM))
                rows.append("  %-40s max %.3f mm at (%.0f, %.0f); contact kept: %s" % (c["case"], c["max_mm"], c["at"][0], c["at"][1], ", ".join("%s %s" % (p["pad"][-22:], "yes" if p["keeps_contact"] else "NO") for p in c["pads"])))
            else:
                judged = " push " in c["case"]
                if judged and c["at_load_mm"] > DEF_LIM + 1e-9:
                    bad.append("%s: %.2f mm at the plug, limit %.1f mm" % (c["case"], c["at_load_mm"], DEF_LIM))
                rows.append("  %-40s %.3f mm at the plug (%s)" % (c["case"], c["at_load_mm"], "judged" if judged else "pull: reported, not judged (no unmate force on file)"))
    pushes = [c for c in (R or {}).get("cases", []) if c["kind"] == "conn" and " push " in c["case"]]
    worst = max(pushes, key=lambda c: c["at_load_mm"]) if pushes else None
    ok = "%d posts (owner: 5 to 8); lid pads keep contact (nominal, worst); worst-case lid deflection %.2f mm, 85 N fixed %.2f mm, every connector push of %.0f N %.2f mm or less (largest %s), limit %.1f mm (MY figure). Retired 45 mm reach rule, for information: %s" % (
        n, next((c["max_mm"] for c in (R or {}).get("cases", []) if c["case"].startswith("lid worst")), float("nan")),
        next((c["max_mm"] for c in (R or {}).get("cases", []) if c["case"].startswith("lid 85")), float("nan")),
        PUSH_N, worst["at_load_mm"] if worst else float("nan"), worst["case"] if worst else "-", DEF_LIM, reach_line[18:].strip())
    return ("screw rule", bad, ok), rows


# ---------------------------------------------------------------- 3. PV spacing between parts (solar audit H3)
PV_PART = 1.0
PV_V = 50.0      # intent v over 50 V = exactly D-054's list of PV nets (87.1 / 92.3 V); the 31 to 40 V gate-drive nets are not PV


def clr_of(net):
    return PV_PART


def check_pv_spacing(X):
    """Every pad on a net over 30 V keeps its clearance (D-054 1.0 mm; the barrier group 0.6 mm, NEW_PARTS_D046.md) from every pad on a net of 30 V
    or less of ANOTHER part on the same side, copper edge to copper edge, board frame. Pads of one footprint are exempt (the BQ25756's 0.5 mm
    pitch; KiCad custom rule in PLAN). V10's `pads` tests corridors against pads only, so module-internal spacing could not fail (solar audit H3)."""
    HV = {n for n, v in fp.intent()["v"].items() if v > PV_V}
    pads = [(p.side, q["ref"], d) for p, q, d in X.pads if d["net"]]
    pads.sort(key=lambda t: t[2]["r"][0])
    bad = []
    for i in range(len(pads)):
        sa, ra, da = pads[i]
        a = da["r"]
        for j in range(i + 1, len(pads)):
            sb, rb, db = pads[j]
            b = db["r"]
            if b[0] > a[2] + PV_PART:
                break
            if ra == rb or (sa != sb and not (da["th"] or db["th"])) or da["net"] == db["net"]:
                continue
            ha, hb = da["net"] in HV, db["net"] in HV
            if ha == hb:
                continue
            lim = clr_of(da["net"] if ha else db["net"])
            g = c5.gap(a, b)
            if g < lim - 1e-6:
                bad.append("%s.%s (%s) is %.2f mm from %s.%s (%s), %.1f mm needed" % ((ra, da["n"], da["net"], g, rb, db["n"], db["net"], lim) if ha else (rb, db["n"], db["net"], g, ra, da["n"], da["net"], lim)))
    return ("pv spacing", sorted(set(bad)), "every pad on a PV net (intent v over 50 V: D-054's list) keeps 1.0 mm from every pad of another part on a net of 50 V or less, inside modules and across them (D-054, solar audit H3); pads of one footprint exempt"), []


# ---------------------------------------------------------------- installation over V10
_DONE = {}


def install():
    if _DONE:
        return
    c10.install()
    install_plane()
    _DONE["x"] = 1
    v10_check = fp.check

    def check(path, mods, show_ports=False):
        buf = io.StringIO()
        with redirect_stdout(buf):
            ok, row = v10_check(path, mods, show_ports)
        X = c9._ST.get("X") or c5.LAST_CTX
        lines = buf.getvalue().splitlines()
        reach = next((ln for ln in lines if ln.startswith("reach ")), "reach (not reported)")
        (nm, bad, okm), rows = check_screw_rule(X, reach)
        txt = ("; ".join(bad[:fp.MAXBAD]) + (" (+%d more)" % (len(bad) - fp.MAXBAD) if len(bad) > fp.MAXBAD else "")) if bad else okm
        newrow = "%-11s %-5s %s" % (nm, "PASS" if not bad else "FAIL", txt)
        (nm2, bad2, okm2), _ = check_pv_spacing(X)
        txt2 = ("; ".join(bad2[:fp.MAXBAD]) + (" (+%d more)" % (len(bad2) - fp.MAXBAD) if len(bad2) > fp.MAXBAD else "")) if bad2 else okm2
        pvrow = "%-11s %-5s %s" % (nm2, "PASS" if not bad2 else "FAIL", txt2)
        fails = [f for f in row.get("fails", []) if f != "reach"] + (["screw rule"] if bad else []) + (["pv spacing"] if bad2 else [])
        L = json.load(open(path))
        out = []
        for ln in lines:
            if ln.startswith("checker V10 "):
                out.append("checker %s: V10 installed unchanged, then the V10b changes (scripts/pack_checks10b.py docstring)" % VERSION)
            if ln.startswith("reach "):
                out.append(newrow)
                continue
            if ln.startswith("pads "):
                out.append(ln)
                out.append(pvrow)
                continue
            if ln.startswith("RESULT "):
                ln = "RESULT %s: %s" % (L.get("option", "?"), "PASS" if not fails else "FAIL (%s)" % ", ".join(fails))
            out.append(ln)
        out += [""] + rows
        print("\n".join(out))
        return not fails, dict(row, ok=not fails, fails=fails)
    fp.check = check
