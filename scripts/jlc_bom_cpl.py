"""jlc_bom_cpl.py OUT_DIR -- JLC BOM + CPL from kicad-cli bom_raw.csv / pos.csv (session 12).
Hand-fit parts (ORDER_NOTES: fuse holders F301/F321/F401/F431, every J* connector, D-014) and test points / wire pads
(TP*, copper only) are left out of both files; DNP parts are left out. pos.csv rows are read from the ends of the row
(a value can carry an unquoted comma), so Ref = first field, PosX / PosY / Rot / Side = last four."""
import csv, sys, re
O = sys.argv[1]
handfit = lambda ref: ref.startswith(("J", "TP", "NT")) or ref in ("F301", "F321", "F401", "F431")
rows = list(csv.DictReader(open(O + "/bom_raw.csv")))
keep = set(); n = 0; miss = []
with open(O + "/BOM_JLC.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for r in rows:
        if r.get("DNP", "").strip() not in ("", "0"): continue
        refs = [x for x in r["Ref"].split(",") if x and not handfit(x)]
        if not refs: continue
        w.writerow([r["Value"], ",".join(refs), r["Footprint"].split(":")[-1], r["LCSC"]]); n += 1; keep.update(refs)
        if not r["LCSC"].strip(): miss.append(",".join(refs))
c = 0
with open(O + "/CPL_JLC.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    rr = list(csv.reader(open(O + "/pos.csv")))[1:]
    for r in rr:
        if r[0] not in keep: continue
        w.writerow([r[0], r[-4] + "mm", r[-3] + "mm", "Top" if r[-1].lower().startswith("top") else "Bottom", r[-2]]); c += 1
pos_refs = set(r[0] for r in rr)
print("BOM lines", n, "assembled refs", len(keep), "CPL rows", c, "missing LCSC", miss, "BOM refs without CPL", sorted(keep - pos_refs))
