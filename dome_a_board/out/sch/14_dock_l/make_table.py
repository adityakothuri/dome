"""Sheet 14_dock_l round 1 (9 Dec 2026): derive the placement table state/schematic/14_dock_l.yaml from the round-2 table of
its twin state/schematic/13_dock_r.yaml (SCHEMATIC_GUIDE 1 'Twins': copy the table and offset refs by +30).
Positions are copied unchanged. Text is swapped token by token in both directions (a sheet 13 text naming sheet 14 parts
names sheet 13 parts here). Every swap below is a NAME change backed by the intent (B04 / B10 / B03 nets) or a datasheet line:
  refs of sheet 13 <-> refs of sheet 14 (sheet_assignment.yaml, intent B04 +30; sheet_assign.py twin check: same part / value / DNP)
  nets P1_* <-> P2_*; dock R / port 1 / wing 1 / dock 1 <-> dock L / port 2 / wing 2 / dock 2; T13-P1 <-> T13-P2
  U502 SENSE3- pin 7 / SENSE3+ pin 8 -> SENSE4- pin 9 / SENSE4+ pin 10 (intent P2_CHG_IN = U502.9; pac1954.md table rows 9, 10, p.17)
  U465 AIN0 pin 4 -> AIN1 pin 5 (intent P2_NTC_ADC = U465.5; ads1115.md 2 row 5, Table 4-1 p.3)
  Pi GPIO17 J1001.1 -> GPIO27 J1001.6 (intent B10 nets P2_CHG_EN = J1001.6; J1001 note table: 6 = dock 2 charge enable GPIO27, header pin 13)
  #PWR13xx / #FLG13xx -> #PWR14xx / #FLG14xx
  'RISKS sheet 13 ...' references stay: those items are logged under sheet 13 and cover both docks.
Run: .venv/bin/python out/sch/14_dock_l/make_table.py   (writes state/schematic/14_dock_l.yaml, prints every changed line)
"""
import re
import sys
import yaml

R = "/Users/sandhyakothuri/dome-a-pcb"
src = open(f"{R}/state/schematic/13_dock_r.yaml").read()
sa = yaml.safe_load(open(f"{R}/state/schematic/sheet_assignment.yaml"))["sheets"]
A, B = sa["13_dock_r"]["refs"], sa["14_dock_l"]["refs"]


def tw(r, d):
    m = re.match(r"([A-Z]+)(\d+)$", r)
    return f"{m.group(1)}{int(m.group(2)) + d}"


pairs = {}
for r in A:
    assert tw(r, 30) in B, r
    pairs[r] = tw(r, 30)
    pairs[tw(r, 30)] = r
# fixed (one-way or contextual) replacements applied FIRST, on sheet 13 wording
fixed = [
    ("U502 SENSE3+, pin 8", "U502 SENSE4+, pin 10"),
    ("U502 SENSE3+ (pin 8)", "U502 SENSE4+ (pin 10)"),
    ("SENSE3- (pin 7)", "SENSE4- (pin 9)"),
    ("SENSE3", "SENSE4"),
    ("U465 AIN0, pin 4", "U465 AIN1, pin 5"),
    ("U465 AIN0 = pin 4", "U465 AIN1 = pin 5"),
    ("U465 pin 4", "U465 pin 5"),
    ("AIN0", "AIN1"),
    ("GPIO17", "GPIO27"),
    ("J1001.1)", "J1001.6)"),
    ("J1001.1;", "J1001.6;"),
    ("same bus on sheets 11, 12, 14", "same bus on sheets 11, 12, 13"),
    ("#PWR13", "#PWR14"), ("#FLG13", "#FLG14"),
]
for a, b in fixed:
    src = src.replace(a, b)
# two-way swaps through placeholders
swaps = [(r"\b%s\b" % k, v) for k, v in pairs.items()]
words = [("13_dock_r", "14_dock_l"), ("P1_", "P2_"), ("dock R", "dock L"), ("Dock R", "Dock L"), ("port 1", "port 2"), ("dock 1", "dock 2"),
         ("Dock 1", "Dock 2"), ("wing 1", "wing 2"), ("WING 1", "WING 2"), ("wing pack 1", "wing pack 2"),
         ("Wing pack 1", "Wing pack 2"), ("sheet 13", "sheet 14"), ("Sheet 13", "Sheet 14")]
for a, b in words:
    swaps.append((re.escape(a) + (r"(?![0-9])" if a[-1].isdigit() else ""), b))
    swaps.append((re.escape(b) + (r"(?![0-9])" if b[-1].isdigit() else ""), a))
swaps += [(r"\bP1\b", "P2"), (r"\bP2\b", "P1")]
toks = {}
for i, (pat, rep) in enumerate(swaps):
    key = f"\x00{i}\x00"
    toks[key] = rep
    src = re.sub(pat, key, src)
for k, v in toks.items():
    src = src.replace(k, v)
# references to RISKS items logged under sheet 13 stay sheet 13; a 'sheet 13' that came from the swap of sheet 14 is right
src = src.replace("RISKS sheet 14", "RISKS sheet 13")
src = src.replace("same bus on sheets 11, 12, 14", "same bus on sheets 11, 12, 13")
TWIN = "Sheet 13 (dock R) is the twin (references + 30; caption top left)."
assert src.count("Sheet 13 is the twin (references + 30).") == 1
src = src.replace("Sheet 13 is the twin (references + 30).", TWIN)
# intended twin differences drawn visibly (best practices A5): a caption in the free top-left corner, above J431 / F431
CAP = """notes:
  - at: [25.4, 25.4]
    lines:
      - "TWIN OF SHEET 13 (dock R): references = sheet 13 + 30, P1_ nets renamed P2_, same places."
      - "The intent differs only in partner pins on other sheets: U502 SENSE4- pin 9 / SENSE4+"
      - "pin 10, U465 AIN1 pin 5, Pi GPIO27 on J1001.6, sheet 07 leg Q116 / R184 (sheet 13:"
      - "SENSE3 7 / 8, AIN0 pin 4, GPIO17 on J1001.1, Q115 / R183). Same parts, values, DNP"
      - "and nets: out/sch/14_dock_l/twin_check.txt."
"""
assert src.count("\nnotes:\n") == 1
src = src.replace("\nnotes:\n", "\n" + CAP)
hdr = ("# Sheet 14_dock_l round 1 (9 Dec 2026): generated from the round-2 table of sheet 13 by out/sch/14_dock_l/make_table.py\n"
       "# (positions unchanged; refs + 30; P1_ -> P2_; partner pins SENSE4 9 / 10, AIN1 pin 5, GPIO27 J1001.6). Edit the generator,\n"
       "# not this file (no hand edits after generation in round 1).\n")
out = hdr + src
yaml.safe_load(out)
open(f"{R}/state/schematic/14_dock_l.yaml", "w").write(out)
print("written")
