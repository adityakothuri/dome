#!/usr/bin/env python3
"""Arithmetic for state/calcs/shrink_options.md. Reads only: out/G1_blocks.txt and state/placement/modules/*.json.
Writes nothing. Run:  .venv/bin/python state/calcs/shrink_options.py

Rules used here (all stated in the .md as well):
- "box" = the module bounding box in out/G1_blocks.txt. "cy" = sum of part courtyards in the module json.
- A part removed from a block that stays: box saving = cy saved x (box / cy of that module). Marked [scaled]. It is an
  estimate: a block does not always shrink in proportion.
- A whole block removed: box saving = its box. Marked [box].
- Sizes of parts that are NOT in any module json are marked [est] in the .md and are not computed here.
"""
import collections
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODS = {}
for f in sorted(glob.glob(os.path.join(ROOT, "state", "placement", "modules", "*.json"))):
    d = json.load(open(f))
    MODS[d["module"]] = d


def cy(p):
    return p["courtyard_w"] * p["courtyard_l"]


def kind(p):
    return re.sub(r"#\d+$", "", p["kind"])


# ---- 1. the G1 list: id -> (module, box mm2)
BLK, CONN = {}, {}
sec = 0
for line in open(os.path.join(ROOT, "out", "G1_blocks.txt")):
    if re.match(r"^\d\. ", line):
        sec = int(line[0])
    m = re.match(r"^\s+(\w+)\s+(\w+)\s+(\d+)\s+([\d.]+) x\s*([\d.]+)\s+(\d+)\s", line)
    if sec == 1 and m:
        BLK[m.group(1)] = (m.group(2), float(m.group(4)) * float(m.group(5)))
    m = re.match(r"^\s+(conn_\w+)\s+(\w+)\s+([\d.]+) x\s*([\d.]+)\s+(\d+)\s", line)
    if sec == 2 and m:
        CONN[m.group(1)] = (m.group(2), float(m.group(3)) * float(m.group(4)), float(m.group(3)))
SLIDE = 400.0
TB = sum(v[1] for v in BLK.values())
TC = sum(v[1] for v in CONN.values())
BASE = TB + TC + SLIDE
print("1. Baseline (out/G1_blocks.txt): blocks %.0f + connectors %.0f + slide path %.0f = %.0f mm2; connector edge %.1f mm"
      % (TB, TC, SLIDE, BASE, sum(v[2] for v in CONN.values())))


def ratio(mod):
    d = MODS[mod]
    return d["bounding_box"]["area_mm2"] / d["courtyard_area_sum_mm2"]


# ---- 2. block table
print("\n2. Blocks: box, courtyard sum, fill, room left inside the box, three largest part groups (share of the courtyard sum)")
for i, (mod, box) in sorted(BLK.items(), key=lambda t: -t[1][1]):
    d = MODS[mod]
    c = d["courtyard_area_sum_mm2"]
    g = collections.defaultdict(lambda: [0, 0.0])
    for p in d["parts"]:
        g[kind(p)][0] += 1
        g[kind(p)][1] += cy(p)
    top = sorted(g.items(), key=lambda t: -t[1][1])[:3]
    print("   %-10s %-14s parts %3d  box %5.0f  cy %5.0f  fill %3.0f %%  room %5.0f  | %s"
          % (i, mod, len(d["parts"]), box, c, 100 * c / box, box - c,
             "; ".join("%s x%d %.0f (%.0f %%)" % (k, v[0], v[1], 100 * v[1] / c) for k, v in top)))

# ---- 3. passives and test pads by block (G1 scope, instances counted)
print("\n3. Passives and pads per block instance: count / courtyard mm2")
PK = ["0402", "0603", "0805", "1206", "1210", "2512"]
tot = collections.Counter()
tota = collections.Counter()
s0603_lv = 0.0
s0603_lv_n = 0
c0603_lv = 0.0
c0603_lv_n = 0
tp_n = 0
tp_box = 0.0
PER_REF = {}   # (module, ref) -> box saving already taken by 7b (resistors only) or 7c, per instance
PER_BLK = collections.Counter()   # block id -> the same, summed
for i, (mod, box) in sorted(BLK.items()):
    d = MODS[mod]
    c = collections.Counter()
    a = collections.Counter()
    for p in d["parts"]:
        k = kind(p)
        m = re.match(r"^(R|C|L|LED)(0402|0603|0805|0806|1206|1210|2512)", k)
        if m and m.group(2) in PK:
            c[m.group(2)] += 1
            a[m.group(2)] += cy(p)
            if m.group(2) == "0603" and m.group(1) == "R":
                # 0603 resistor -> 0402: courtyard 2.96 x 1.46 -> 1.86 x 0.94 (both sizes are in the module files)
                v = (cy(p) - 1.86 * 0.94) * ratio(mod)
                s0603_lv += v
                s0603_lv_n += 1
                PER_REF[(mod, p["ref"])] = v
                PER_BLK[i] += v
            if m.group(2) == "0603" and m.group(1) == "C" and "100 V" not in p["part"]:
                # 0603 capacitor not marked 100 V -> 0402 (1.82 x 0.92): NOT in any package, see the .md
                c0603_lv += (cy(p) - 1.82 * 0.92) * ratio(mod)
                c0603_lv_n += 1
        if k == "TP":
            c["TP"] += 1
            a["TP"] += cy(p)
            tp_n += 1
            # 1.5 mm pad in a 2.5 x 2.5 courtyard -> 1.0 mm pad in 2.0 x 2.0 (same 0.5 mm margin; REL-012 floor is 1.0 mm)
            v = (cy(p) - 2.0 * 2.0) * ratio(mod)
            tp_box += v
            PER_REF[(mod, p["ref"])] = v
            PER_BLK[i] += v
        if k in ("TP2", "LINK2512", "LINK3", "HDR2", "SJ", "PADS4"):
            c[k] += 1
            a[k] += cy(p)
    tot.update(c)
    tota.update(a)
    if c:
        print("   %-10s %s" % (i, "  ".join("%s %d/%.0f" % (k, c[k], a[k]) for k in PK + ["TP", "TP2", "LINK2512", "LINK3", "HDR2", "SJ", "PADS4"] if c[k])))
print("   TOTAL      %s" % "  ".join("%s %d/%.0f" % (k, tot[k], tota[k]) for k in PK + ["TP", "TP2", "LINK2512", "LINK3", "HDR2", "SJ", "PADS4"] if tot[k]))
print("   0603 resistors: %d; moved to 0402 [scaled]: %.0f mm2 of boxes" % (s0603_lv_n, s0603_lv))
print("   0603 capacitors not marked 100 V: %d; moved to 0402 [scaled]: %.0f mm2 of boxes (not in any package)" % (c0603_lv_n, c0603_lv))
print("   test pads: %d; 1.5 mm -> 1.0 mm pads [scaled]: %.0f mm2 of boxes" % (tp_n, tp_box))


# ---- 4. levers
def part_cy(mod, refs):
    d = MODS[mod]
    got = {p["ref"]: cy(p) for p in d["parts"]}
    missing = [r for r in refs if r not in got]
    assert not missing, (mod, missing)
    return sum(got[r] for r in refs)


def scaled(mod, refs, n=1):
    c = part_cy(mod, refs)
    return c, c * ratio(mod) * n


L = collections.OrderedDict()
NET = {}   # the same lever when 7b and 7c are already taken (no double count)


def taken(mod, refs, n=1):
    return n * sum(PER_REF.get((mod, r), 0.0) for r in refs)


def lever(key, text, box, dbl=0.0):
    L[key] = box
    NET[key] = box - dbl
    print("   %-6s %7.0f  %s%s" % (key, box, text, "  (%.0f after 7b / 7c)" % (box - dbl) if dbl > 0.5 else ""))


print("\n4. Levers: mm2 of boxes saved")
c, b = scaled("b01_charger_a", ["C138"])
lever("1a", "charger: 4 -> 3 output polymers (C138), cy %.0f [scaled]" % c, b)
c, b = scaled("b01_charger_a", ["C107"])
c2 = 4.6 * 3.2
lever("1b", "charger: 7 -> 6 input polymers (C107) plus one more 1210 ceramic, cy %.0f - %.1f [scaled]" % (c, c2), (c - c2) * ratio("b01_charger_a"))
c, b = scaled("b01_charger_a", ["L101"])
lm = 14.1 * 10.8
lever("1c", "charger at 5 A: inductor 15.52 x 13.15 -> a 14.1 x 10.8 class part (size of L1001, [est]), cy %.0f - %.0f [scaled]" % (c, lm), (c - lm) * ratio("b01_charger_a"))
c7 = part_cy("b01_charger_a", ["C101", "C102", "C103", "C104", "C105", "C106", "C107"])
c3 = 3 * part_cy("b01_charger_a", ["C127"])
lever("1d", "charger, ONLY if the panel is a 22 V class part: 7 x 100 V polymers -> 3 x 35 V polymers, cy %.0f - %.0f [scaled]" % (c7, c3), (c7 - c3) * ratio("b01_charger_a"))
c, b = scaled("b01_charger_a", ["Q103", "Q104", "D104"])
lever("1e", "charger buck-only (new controller, not on file): Q103, Q104, D104, cy %.0f [scaled]; gate parts not counted" % c, b)
tp2b = sum(cy(p) * ratio("b12_boost_a") for p in MODS["b12_boost_a"]["parts"] if kind(p) == "TP2")
lever("2", "Starlink from the battery bus: boost block removed [box] (net figure also less its dummy-load pads, 8a)", BLK["boost"][1], PER_BLK["boost"] + tp2b)
c, b = scaled("b12_boost_a", ["C1234", "C1235"])
lever("2b", "boost kept, the two 12 mm output polymers replaced by ceramics: cy %.0f - 11 x 14.7 [scaled]" % c, (c - 11 * 4.6 * 3.2) * ratio("b12_boost_a"))
STAGE = ["Q301", "Q302", "U301", "C301", "C302", "TP304", "TP306", "R304", "C303", "Q304", "R310", "R311", "R312", "C305", "D303", "D304",
         "Q303", "R306", "R307", "R303", "D305", "R313", "C304", "R305", "R308", "R309", "JP301", "TP303"]
c, b = scaled("b03_in", STAGE, 2)
lever("3a", "battery inputs: both reverse-battery stages removed, fuse + test pad kept, cy %.0f each [scaled] x 2" % c, b, taken("b03_in", STAGE, 2))
EXTRA = ["Q304", "R310", "R311", "R312", "C305", "D303", "Q303", "R306", "R307", "R303", "D305", "R313", "C304", "R305", "R308", "R309", "JP301"]
c, b = scaled("b03_in", EXTRA, 2)
lever("3b", "battery inputs: back to the plain D-013 stage (D-017 additions out), cy %.0f each [scaled] x 2" % c, b, taken("b03_in", EXTRA, 2))
c = part_cy("b03_in", ["F301"]) - 7.38 * 3.66
lever("3c", "one blade holder kept, the other replaced by a soldered 2410 fuse (size of F201), cy %.0f [scaled]" % c, c * ratio("b03_in"))
LD = ["Q601", "Q602", "U601", "C601", "C602", "R603", "C603", "R601", "R602", "TP601", "JP601"]
c, b = scaled("b03_bar", LD)
lever("3d", "bank bar: master load disconnect removed, cy %.0f [scaled]; overlaps 7a and 8b" % c, b, taken("b03_bar", LD) + (part_cy("b03_bar", ["JP601"]) - 3.3 * 2.5) * ratio("b03_bar"))
lever("3e", "battery headers 4 -> 2 circuits (Mini-Fit 2 box in G1) x 2 [box]", 2 * (CONN["conn_battery1"][1] - CONN["conn_dockL"][1]))
SUB = collections.OrderedDict([
    ("switch: 2 FETs + controller", ["Q401", "Q402", "U401", "C401", "C402", "R406", "R407", "R408"]),
    ("current sense: shunt + amplifier", ["R401", "U402", "C403", "R402", "R403", "C404", "R404", "C405"]),
    ("hardware trip: comparator + latch", ["U403", "C406", "U404", "C407", "R405", "R409", "R410", "R411"]),
    ("port TVS", ["D401"]),
    ("port voltage sense", ["R412", "R413", "R414", "C408", "R415"]),
    ("wing temperature input", ["J402", "D402", "R416", "R417", "R418", "R419", "R420"]),
    ("test pads", ["TP401", "TP402", "TP403"]),
])
print("        dock port sub-functions (b04_port, per port): cy and box share [scaled]")
chk = 0.0
for k, refs in SUB.items():
    c, b = scaled("b04_port", refs)
    chk += c
    print("          %-36s cy %5.1f  box %5.0f" % (k, c, b))
print("          sum cy %.1f against the module's %.1f" % (chk, MODS["b04_port"]["courtyard_area_sum_mm2"]))
c, b = scaled("b04_port", SUB["wing temperature input"], 2)
c2, b2 = scaled("b04_shared", ["U465", "C469", "C409", "C439"])
lever("4a", "wing temperature inputs out of both ports (%.0f) and the I2C converter out of the shared strip (%.0f) [scaled]" % (b, b2), b + b2, taken("b04_port", SUB["wing temperature input"], 2))
lever("4b", "second A-pack comparator strip (ts2) removed, firmware reads it instead [box]", BLK["ts2"][1], PER_BLK["ts2"])
lever("4c", "port TVS in an SMB body (7.3 x 4.5, size of D703; no 15 V SMB part on file, [est]) x 2 [scaled]",
      2 * (part_cy("b04_port", ["D401"]) - 7.3 * 4.5) * ratio("b04_port"))
lever("5a", "dock headers replaced by soldered leads x 2 [box]; solder pads not counted", CONN["conn_dockL"][1] + CONN["conn_dockR"][1])
lever("5b", "PV header Mini-Fit 6 -> Mini-Fit 4 (only once the battery headers are 2-circuit, 3e) [box]", CONN["conn_pv"][1] - CONN["conn_battery1"][1])
lever("5b2", "PV header Mini-Fit 6 -> Mini-Fit 2 (same part as a battery or dock header: mix-up) [box]", CONN["conn_pv"][1] - CONN["conn_dockL"][1])
pi = CONN["conn_pi"]
lever("5c", "Pi header 14 -> 12 circuits: 3.0 mm narrower [box depth %.2f]" % (pi[1] / pi[2]), 3.0 * pi[1] / pi[2])
lever("5d", "Pi header removed (direct mating; ruled out by the owner, CAD_SYNC exchange 50) [box]", pi[1])
lever("6a", "coin cell slide path laid over test pads, a set-back strip or the board edge [box]", SLIDE)
c, b = scaled("ui_usb", ["SW1801", "SW1802", "R1803"])
lever("6b", "BOOTSEL and RUN as pads instead of two buttons, cy %.0f [scaled]" % c, b)
lever("6c", "service USB-C removed as well (SWD pads only): rest of the usb block, status LED and its resistor (12 mm2) moved", BLK["usb"][1] - b - 12, PER_BLK["usb"])
c = part_cy("b08_mcu", ["U802"]) if any(p["ref"] == "U802" for p in MODS["b08_mcu"]["parts"]) else 0
fl = [p for p in MODS["b08_mcu"]["parts"] if kind(p) == "SOIC8W"][0]
ee = [p for p in MODS["b11_pi_sig"]["parts"] if kind(p) == "SOIC8"][0]
lever("6d", "flash in WSON 6 x 5 (6.5 x 5.5 courtyard [est]) and EEPROM in TSSOP-8 (3.5 x 6.9 [est]) [scaled]",
      (cy(fl) - 6.5 * 5.5) * ratio("b08_mcu") + (cy(ee) - 3.5 * 6.9) * ratio("b11_pi_sig"))
tight = 0.0
for i in ("mcu", "pi", "bar"):
    mod, box = BLK[i]
    t = box - 1.5 * MODS[mod]["courtyard_area_sum_mm2"]
    tight += t
    print("        %-4s box %.0f against courtyard x 1.5 = %.0f: %.0f over the 19.1 budget" % (i, box, 1.5 * MODS[mod]["courtyard_area_sum_mm2"], t))
lever("7a", "mcu, pi and bar boxes drawn down to the 19.1 budget (courtyard x 1.5) [est]", tight)
lever("7b", "0603 resistors to 0402 (%d parts) [scaled]" % s0603_lv_n, s0603_lv)
lever("7c", "test pads 1.5 -> 1.0 mm (%d pads) [scaled]" % tp_n, tp_box)
c = sum(part_cy(m, [r]) * ratio(m) for m, r in (("b01_charger_a", "TP111"),) )
tp2 = 0.0
for mod in ("b01_charger_a", "b10_pi_a", "b12_boost_a"):
    for p in MODS[mod]["parts"]:
        if kind(p) == "TP2":
            tp2 += cy(p) * ratio(mod)
lever("8a", "three dummy-load pad pairs removed (load lands on the link pads) [scaled]", tp2)
hd = (part_cy("b03_bar", ["JP601"]) - 3.3 * 2.5) * ratio("b03_bar") + (part_cy("b11_pi_sig", ["JP1001"]) - 3.3 * 2.5) * ratio("b11_pi_sig")
lever("8b", "two 2.54 mm jumper headers -> solder jumpers (3.3 x 2.5, size of JP301) [scaled]", hd)
c, b = scaled("b07_aon", ["C708"])
lever("8c", "always-on: unfitted second output capacitor footprint C708 removed [scaled]", b)
c, b = scaled("b12_switch", ["Q1201"])
lever("8d", "Starlink switch: ideal-diode FET Q1201 removed (needs another controller, not on file) [scaled]", b)
lever("under", "blocks that may go under the board (out/G1_blocks.txt): mcu, aon, shared, ts2, sht [box]", sum(BLK[i][1] for i in ("mcu", "aon", "shared", "ts2", "sht")))

# ---- 5. packages
print("\n5. Packages (boxes include connectors and slide path, as in out/G1_blocks.txt section 4). Levers after A use the net figure (no double count with 7b / 7c / 8a / 8b)")


def pack(name, keys, start, net=True):
    s = sum((NET if net else L)[k] for k in keys)
    t = start - s
    print("   %-36s saves %5.0f -> boxes %6.0f mm2; board at 65 %% fill %6.0f, at 75 %% fill %6.0f mm2   [%s]"
          % (name, s, t, t / 0.65, t / 0.75, " ".join(keys)))
    return t


print("   %-36s              boxes %6.0f mm2; board at 65 %% fill %6.0f, at 75 %% fill %6.0f mm2" % ("today (G1 list)", BASE, BASE / 0.65, BASE / 0.75))
P1 = ["1a", "5c", "6a", "6b", "7a", "7b", "7c", "8a", "8b", "8c"]
t1 = pack("A no requirement touched", P1, BASE, net=False)
t1f = pack("A without its three estimates", ["1a", "5c", "6b", "7c", "8a", "8b", "8c"], BASE, net=False)
P2 = ["5a", "3e", "5b", "6c", "4b", "3c"]
t2 = pack("B small requirement changes (A +)", P2, t1)
t2b = pack("B + Starlink without the boost", ["2"], t2)
P3 = ["2", "1c", "3a", "3d", "4a"]
t3 = pack("C aggressive (B +)", P3, t2)
# under the board: G1's candidates, less what A already took out of them, less ts2 from B on
UND = ("mcu", "aon", "shared", "ts2", "sht")
uA = sum(BLK[i][1] - PER_BLK[i] for i in UND) - (BLK["mcu"][1] - 1.5 * MODS["b08_mcu"]["courtyard_area_sum_mm2"]) - L["8c"]
uB = uA - (BLK["ts2"][1] - PER_BLK["ts2"])
uC = uB - b2   # the I2C converter leaves the shared strip (lever 4a); b2 is its box share
print("   under-board candidates (G1: mcu, aon, shared, ts2, sht = %.0f): after A %.0f, after B %.0f, after C %.0f mm2" % (L["under"], uA, uB, uC))
for name, t, u in (("today", BASE, L["under"]), ("A", t1, uA), ("B", t2, uB), ("B + no boost", t2b, uB), ("C", t3, uC)):
    print("   %-13s two-sided: top boxes %6.0f mm2; board at 65 %% %6.0f, at 75 %% %6.0f mm2" % (name, t - u, (t - u) / 0.65, (t - u) / 0.75))
print("   yardsticks: first envelope 174 x 66.5 = %.0f mm2; two packs 2 x 110 x 71 = %.0f mm2" % (174 * 66.5, 2 * 110 * 71))
