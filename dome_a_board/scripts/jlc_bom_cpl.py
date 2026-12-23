"""jlc_bom_cpl.py OUT_DIR -- JLC BOM + CPL from kicad-cli bom_raw.csv / pos.csv / netlist.xml (D-102, audit B1 / M1 / M2).

What goes to JLC: every fitted (not DNP) schematic part, except
  - the named hand-fit parts in HANDFIT (through-hole connectors and fuse holders, D-014 / D-102; out/ORDER_NOTES.md),
  - copper-only items: test pads TP*, net ties NT*.
DNP is decided per BOM row; fab_pack_cli.sh groups by DNP, so a row never mixes fitted and DNP parts. A mixed row is an error.
Rotation: KiCad's angle plus ROT_ADD for the footprints whose JLC library part is drawn turned (audit table E3,
state/CRITIC/2026-12-12_final_bom_cpl_assembly.md). The JLC placement preview is still the authority.
Gate (exit 1): every fitted schematic part that is not hand-fit / TP / NT must be in the BOM and in the CPL, with an LCSC number.
pos.csv rows are read from the ends of the row (a value can carry an unquoted comma)."""
import csv, sys, re
import xml.etree.ElementTree as ET
O = sys.argv[1]
# D-102 l (12 Dec 2026, Adi: "plug and play", no soldering by him): JLC fits every through-hole part it stocks (J301, J321,
# J401, J431, J1201, JP1001: wave / hand soldering in the PCBA order). Not in JLC stock, so not in the assembly files:
# D-107 (19 Dec 2026, Adi: no hand soldering): the last six are JLC-fitted now: F301 / F321 / F401 / F431 XFCN XF-508P-B-B
# (C19727305), J201 Molex 39-30-1060 (C114098), J1001 Molex 43045-2000 (C485576). Nothing is hand-fit.
HANDFIT = set()
copper_only = lambda ref: re.match(r"^(TP|NT)\d", ref) is not None
ROT_ADD = [  # (footprint name regex, degrees to add); first match wins
    (r"^SOT-23-6$", 270), (r"^TSSOP-10_3x3mm_P0\.5mm$", 270), (r"^VSSOP-8_3x3mm_P0\.65mm$", 270),
    (r"^Infineon_PG-TSDSO-14", 270), (r"^TO-277A$", 90), (r"^SOT-23$", 180), (r"^JST_GH_BM0\dB-GHS-TBT", 180),
    (r"^Molex_Mini-Fit_Jr_5569-02A2_2x01_P4\.20mm_Horizontal$", 180), (r"^PinHeader_1x02_P2\.54mm_Vertical$", 270),
    # D-107, fitted from the EasyEDA library footprints (pads paired by number, error 0.00 mm; method reproduces J401 / J1201):
    (r"^Molex_Mini-Fit_Jr_5569-06A2_2x03_P4\.20mm_Horizontal$", 180), (r"^Molex_Micro-Fit_3\.0_43045-2000_2x10_P3\.00mm_Horizontal$", 180),
]
# Position correction where JLC's library origin is not the KiCad anchor: (footprint regex, (dx, dy) in the KiCad footprint
# frame at rotation 0, mm, y down). TO-277A: KiCad anchor is 2.765 mm from the two small leads, JLC's origin 2.03 mm
# (fix verification m1, 12 Dec 2026): move the origin 0.735 mm toward the leads so the leads land on their pads.
POS_ADD = [(r"^TO-277A$", (0.0, -0.735)),
           # through-hole sockets JLC fits (EasyEDA library origin vs KiCad anchor, derived 12 Dec 2026, out/audit_fix/rotation_rederive.txt)
           (r"^Molex_Mini-Fit_Jr_5569-02A2_2x01_P4\.20mm_Horizontal$", (0.0, 2.75)),
           (r"^JST_VH_B2PS-VH_1x02_P3\.96mm_Horizontal$", (1.98, 0.0)),
           (r"^JST_GH_BM0\dB-GHS-TBT", (0.0, 0.275)),                                     # critic 2026-12-20 L-1, EasyEDA fit 0.27-0.28
           (r"^PinHeader_1x02_P2\.54mm_Vertical$", (0.0, 1.27)),
           (r"^Molex_Mini-Fit_Jr_5569-06A2_2x03_P4\.20mm_Horizontal$", (4.2, 2.75)),            # D-107
           (r"^Molex_Micro-Fit_3\.0_43045-2000_2x10_P3\.00mm_Horizontal$", (13.5, 1.5))]       # D-107
def pos_add(fp, rot_deg):
    import math
    for rx, (lx, ly) in POS_ADD:
        if re.search(rx, fp):
            a = math.radians(rot_deg); c, s = math.cos(a), math.sin(a)
            return (lx * c + ly * s, -lx * s + ly * c)      # board dx, dy (y down) for a counter-clockwise footprint rotation
    return (0.0, 0.0)
def rot_add(fp):
    for rx, a in ROT_ADD:
        if re.search(rx, fp): return a
    return 0
rows = list(csv.DictReader(open(O + "/bom_raw.csv")))
keep = {}; n = 0; err = []
with open(O + "/BOM_JLC.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for r in rows:
        allrefs = [x for x in r["Ref"].split(",") if x]
        if r.get("DNP", "").strip() not in ("", "0"): continue
        refs = [x for x in allrefs if x not in HANDFIT and not copper_only(x)]
        if not refs: continue
        fp = r["Footprint"].split(":")[-1]
        if not r["LCSC"].strip(): err.append("no LCSC: " + ",".join(refs))
        w.writerow([r["Value"], ",".join(refs), fp, r["LCSC"]]); n += 1
        for x in refs: keep[x] = fp
c = 0; turned = []
with open(O + "/CPL_JLC.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    rr = list(csv.reader(open(O + "/pos.csv")))[1:]
    for r in rr:
        if r[0] not in keep: continue
        a = rot_add(keep[r[0]]); rot = (float(r[-2]) + a) % 360
        if a: turned.append(r[0])
        dx, dy = pos_add(keep[r[0]], float(r[-2]))          # pos.csv Y is the board y negated
        x = "%.6f" % (float(r[-4]) + dx); y = "%.6f" % (float(r[-3]) - dy)
        w.writerow([r[0], x + "mm", y + "mm", "Top" if r[-1].lower().startswith("top") else "Bottom", ("%.4f" % rot).rstrip("0").rstrip(".") if rot % 1 else "%d" % rot]); c += 1
pos_refs = set(r[0] for r in rr)
# gate against the schematic netlist
want = set(); dnp = set()
for comp in ET.parse(O + "/netlist.xml").getroot().find("components"):
    ref = comp.get("ref"); props = {p.get("name") for p in comp.findall("property")}
    if "dnp" in props: dnp.add(ref); continue
    if ref in HANDFIT or copper_only(ref): continue
    want.add(ref)
miss_bom = sorted(want - set(keep)); extra = sorted(set(keep) - want); miss_cpl = sorted(set(keep) - pos_refs)
if miss_bom: err.append("fitted parts missing from the BOM: " + ",".join(miss_bom))
if extra: err.append("BOM parts that are DNP / hand-fit / not in the schematic: " + ",".join(extra))
if miss_cpl: err.append("BOM parts without a position row: " + ",".join(miss_cpl))
if c != len(keep): err.append("CPL rows %d != BOM refs %d" % (c, len(keep)))
print("BOM lines", n, "assembled refs", len(keep), "CPL rows", c, "| schematic fitted (not hand-fit / TP / NT)", len(want),
      "| DNP", len(dnp), "| hand-fit", len(HANDFIT), "| rotation added on", len(turned), "parts")
if err:
    print("FAB PACK GATE FAIL:"); [print("  " + e) for e in err]; sys.exit(1)
print("FAB PACK GATE PASS")
