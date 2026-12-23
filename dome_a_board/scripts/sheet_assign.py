#!/usr/bin/env python3
"""Assign every intent ref to exactly one schematic sheet; count symbols; list inter-sheet nets; check the twins.

Writes (never touches the intent):
  state/schematic/sheets.yaml            the sheet list read by scripts/sch_sheets.py (file, title, page)
  state/schematic/sheet_assignment.yaml  per sheet: refs, unit placements, symbol count, power-symbol rails,
                                         global nets (with the other sheets they reach), local nets
Exit 1 if a ref is unassigned or assigned twice, a sheet is over MAX symbols, or a twin pair differs in structure.
Run: .venv/bin/python scripts/sheet_assign.py
"""
import json
import os
import re
import sys
from collections import defaultdict

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from intent_lib import load  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "state", "schematic")
MAX = 40
# Rails drawn with power symbols (global by nature, no label needed). Every other net that crosses sheets gets a
# global label named exactly as the net.
RAILS = ["GND", "PV_POS", "CHG_REGN", "CHG_BUS", "BAT_BANK", "VBAT_SYS", "+5V_PI", "PI_3V3"]
# A power symbol is itself a power input (ERC "power pin not driven", seen on the 5 Dec throwaway), so every rail needs
# one driver: a library power_out pin (CHG_REGN: U101 REGN in BQ25756_3U) or ONE PWR_FLAG drawn at the rail's source.
PWR_FLAG_AT = {"GND": ("11_pack_a1", "J301.1, pack A1 negative: the battery return is the ground reference"),
               "PV_POS": ("03_pv_input", "F201.2: the PV rail enters from J201 through F201"),
               "CHG_BUS": ("10_charge_ovp", "Q109 S / U105 OUT: the charger rail leaves the OV barrier"),
               "BAT_BANK": ("15_bank_monitor", "R501.1 / D301: the bank bus fed by the discharge pairs of sheets 11 to 14"),
               "VBAT_SYS": ("15_bank_monitor", "R501.2: the system rail leaves the bank shunt"),
               "+5V_PI": ("16_pi_supply", "Q1001 D / U1002 CATHODE: the Pi rail leaves the ideal diode"),
               "PI_3V3": ("16_pi_supply", "J1001.11: the Pi's own 3.3 V enters on the harness")}


def R(*names):
    out = []
    for n in names:
        m = re.match(r"([A-Z]+)(\d+)-(\d+)$", n)
        out += [f"{m.group(1)}{i}" for i in range(int(m.group(2)), int(m.group(3)) + 1)] if m else [n]
    return out


SHEETS = [
    ("02_power_tree", "Power tree: every rail, source to load", []),
    ("03_pv_input", "PV input and protection (B2)", "BLOCK:B2"),
    ("04_charger_input", "Charger input sense, ACUV / ACOV, input bulk (B1, U101 unit A)",
     ["U101:1"] + R("R101", "R182", "R103", "R104", "R107-109", "C113-117", "D110-112", "C101-107", "C160", "R139", "C136", "TP101")),
    ("05_charger_bridge", "Charger power stage: 4-switch buck-boost (B1, U101 unit B)",
     ["U101:2"] + R("Q101-104", "L101", "C108-111", "C156-159", "C112", "D101-104", "R127-136", "C118-121", "C132", "C133",
                    "TP102", "TP103", "TP105", "TP107", "TP110")),
    ("06_charger_output", "Charger output sense, FB, ILIM, FSW, CE, TS pin, I2C buffer (B1, U101 unit C)",
     ["U101:3"] + R("R102", "R105", "R106", "C129-131", "C122-126", "C127", "C137", "C128", "C138", "TP104",
                    "R110-113", "Q105", "R117", "R138", "C135", "TP109", "R118", "JP102", "R142", "R159", "R122", "TP114",
                    "R171", "R172", "TP106", "U106", "C154", "C155", "R174", "R175")),
    ("07_charger_ichg", "Charger ICHG ceiling ladder (B1)",
     R("R181", "TP118", "R114", "TP108", "R137", "C134", "R179", "Q110-117", "R183-187", "R180", "TP117", "TP119-121")),
    ("08_charger_ts_a1", "Pack A1 NTC: charger TS input and A1 temperature window U104 (B1)",
     R("J101", "R140", "R141", "D105", "D106", "R119", "R120", "R146-148", "C144", "C145", "U104", "C152", "R166", "R167",
       "C150", "C151", "R176", "R168", "R169", "R177")),
    ("09_charger_ts_a2", "Pack A2 NTC: A2 temperature window U102 (B1)",
     R("J102", "R151", "R149", "D108", "D109", "R144", "R145", "R154", "U102", "C139", "R150", "R155", "C142", "C143",
       "R158", "R156", "R157", "R178")),
    ("10_charge_ovp", "Charger output link and over-voltage barrier U105, CHG_BUS (B1)",
     R("JP101", "TP111", "TP116", "U105", "Q108", "Q109", "C147-149", "C153", "R164", "R165", "R173", "TP115", "D107", "R143",
       "TP113", "TP112", "JP103", "JP104")),
    ("11_pack_a1", "Pack A1 port: fuse, crowbar, discharge pair, charge switch, shunt (B3)",
     R("J301", "F301", "D306", "Q305", "U302", "C306", "R314", "TP308", "Q306", "U303", "C307", "R315", "TP309", "Q307", "Q308",
       "U304", "C308", "C312", "TP310", "C309", "C310", "C311", "TP307", "JP302", "R317")),
    ("12_pack_a2", "Pack A2 port (twin of sheet 11) (B3)",
     R("J321", "F321", "D326", "Q325", "U322", "C326", "R334", "TP328", "Q326", "U323", "C327", "R335", "TP329", "Q327", "Q328",
       "U324", "C328", "C332", "TP330", "C329", "C330", "C331", "TP327", "JP322", "R337")),
    ("13_dock_r", "Dock R (port 1): fuse, crowbar, discharge pair, charge switch, shunt, wing NTC (B4)",
     R("J401", "D401", "F401", "TP401", "Q403", "U405", "C410", "R421", "TP405", "Q404", "U406", "C411", "R422", "TP406",
       "Q405", "Q408", "U407", "C412", "C416", "R429", "R430", "TP407", "C413", "C414", "C415", "TP404", "JP401", "R423",
       "J402", "R416-420", "D402", "C409")),
    ("14_dock_l", "Dock L (port 2, twin of sheet 13) (B4)",
     R("J431", "D431", "F431", "TP431", "Q433", "U435", "C440", "R451", "TP435", "Q434", "U436", "C441", "R452", "TP436",
       "Q435", "Q438", "U437", "C442", "C446", "R459", "R460", "TP437", "C443", "C444", "C445", "TP434", "JP431", "R453",
       "J432", "R446-450", "D432", "C439")),
    ("15_bank_monitor", "Battery bank bus, shunt R501, monitors INA237 / PAC1954 / ADS1115 (B3, B4)",
     R("D301", "TP302", "TP305", "R501", "U501", "R502", "R503", "C501", "C502", "TP501", "U502", "C507", "U465", "C469")),
    ("16_pi_supply", "Pi 5 V buck, ideal diode, Pi harness J1001 (B10)", "BLOCK:B10"),
    ("17_starlink", "Starlink output switch BTG7016A on VBAT_SYS (B12)", "BLOCK:B12"),
    ("18_audiomoth_ui", "AudioMoth USB power switch and panel button / LED (B14, B17)", "BLOCK:B14+B17"),
]
TWINS = [("11_pack_a1", "12_pack_a2", 20), ("13_dock_r", "14_dock_l", 30), ("08_charger_ts_a1", "09_charger_ts_a2", None)]


def main():
    comps, nets, nc, seen, errs, warn, _ = load()
    if errs:
        sys.exit("intent does not load: " + "; ".join(errs[:3]))
    lib = json.load(open(os.path.join(ROOT, "state", "LIBRARY_V8.json")))
    plan, owner, units_of = [], {}, defaultdict(dict)
    problems = []
    for page, (f, title, spec) in enumerate(SHEETS, start=2):
        if isinstance(spec, str):
            blks = spec.split(":")[1].split("+")
            items = [r for r, c in comps.items() if c["block"] in blks]
        else:
            items = spec
        refs, unit_list = [], []
        for it in items:
            ref, _, unit = it.partition(":")
            if ref not in comps:
                problems.append(f"{f}: {ref} is not in the intent")
                continue
            if unit:
                if unit in units_of[ref]:
                    problems.append(f"{ref} unit {unit} on two sheets")
                units_of[ref][unit] = f
                unit_list.append({"ref": ref, "unit": int(unit)})
            else:
                if ref in owner:
                    problems.append(f"{ref} on {owner[ref]} and {f}")
                owner[ref] = f
            if ref not in refs:
                refs.append(ref)
        plan.append({"file": f, "title": title, "page": page, "refs": refs, "units": unit_list})
    for ref, us in units_of.items():
        want = {str(i) for i in range(1, lib[ref]["units"] + 1)}
        if set(us) != want:
            problems.append(f"{ref}: units {sorted(us)} placed, symbol has {sorted(want)}")
        owner.setdefault(ref, "+".join(sorted(set(us.values()))))
    missing = sorted(set(comps) - set(owner))
    for r in missing:
        problems.append(f"{r} not assigned")
    # which sheets each net touches (a split ref counts on the sheet that draws the unit carrying the pin)
    pin_sheet = {}
    for s in plan:
        for ref in s["refs"]:
            if ref in units_of:
                continue
            for ip in lib[ref]["pinmap"]:
                pin_sheet[f"{ref}.{ip}"] = s["file"]
    import kicad_lib as K
    for ref, us in units_of.items():
        spins = {p["num"]: p["unit"] for p in K.symbol(lib[ref]["lib_id"])["pins"]}
        for ip, nums in lib[ref]["pinmap"].items():
            pin_sheet[f"{ref}.{ip}"] = us[str(spins[nums[0]])]
    net_sheets = defaultdict(set)
    for name, n in nets.items():
        for p in n["pins"]:
            net_sheets[name].add(pin_sheet[p])
    out = {"generated_by": "scripts/sheet_assign.py (do not edit; edit the SHEETS table in the script)",
           "max_symbols": MAX, "rails_as_power_symbols": RAILS, "sheets": {}}
    table = []
    for s in plan:
        f = s["file"]
        nsym = sum(lib[r]["units"] for r in s["refs"] if r not in units_of) + len(s["units"])
        if nsym > MAX:
            problems.append(f"{f}: {nsym} symbols > {MAX}")
        here = sorted(n for n, ss in net_sheets.items() if f in ss)
        rails = [n for n in here if n in RAILS]
        glob_ = {n: sorted(net_sheets[n] - {f}) for n in here if n not in RAILS and len(net_sheets[n]) > 1}
        local = [n for n in here if n not in RAILS and len(net_sheets[n]) == 1]
        out["sheets"][f] = {"title": s["title"], "page": s["page"], "symbols": nsym, "refs": s["refs"],
                            "units": s["units"], "rails": rails, "global": glob_, "local": local}
        table.append((s["page"], f, len(s["refs"]), nsym, len(glob_), len(local)))
    # twins: same count and same net structure after mapping refs by offset
    for a, b, off in TWINS:
        A, B = out["sheets"][a], out["sheets"][b]
        if A["symbols"] != B["symbols"] and off is not None:
            problems.append(f"twin {a}/{b}: symbols {A['symbols']}/{B['symbols']}")
        ga, gb = set(A["global"]), set(B["global"])
        norm = (lambda n: re.sub(r"A1|A2|P1|P2|TS1|TS2", "X", n))
        only_a = sorted(n for n in ga if norm(n) not in {norm(m) for m in gb})
        only_b = sorted(n for n in gb if norm(n) not in {norm(m) for m in ga})
        if only_a or only_b or len(A["local"]) != len(B["local"]):
            note = (f"intent asymmetry, draw it visibly: global only on {a}: {only_a or '-'}; only on {b}: {only_b or '-'}; "
                    f"local nets {len(A['local'])}/{len(B['local'])}")
            out["sheets"][a]["twin_note"] = out["sheets"][b]["twin_note"] = note
            print("TWIN NOTE", a, b, note)
        if off:
            for r in A["refs"]:
                m = re.match(r"([A-Z]+)(\d+)$", r)
                tw = f"{m.group(1)}{int(m.group(2)) + off}"
                if tw not in B["refs"]:
                    problems.append(f"twin {a}/{b}: {r} has no {tw}")
                elif comps[r].get("part") != comps[tw].get("part") or comps[r].get("value") != comps[tw].get("value") or bool(comps[r].get("dnp")) != bool(comps[tw].get("dnp")):
                    problems.append(f"twin {a}/{b}: {r} / {tw} differ in part, value or DNP")
    # rail drivers: a rail with no library power_out pin needs one PWR_FLAG at its source (PWR_FLAG_AT)
    need = {}
    for name in RAILS:
        outs = []
        for p in nets[name]["pins"]:
            ref, ip = p.split(".")
            sp = {q["num"]: q["type"] for q in K.symbol(lib[ref]["lib_id"])["pins"]}
            if any(sp[n] == "power_out" for n in lib[ref]["pinmap"][ip]):
                outs.append(p)
        if not outs:
            if name not in PWR_FLAG_AT:
                problems.append(f"rail {name}: no power_out pin and no PWR_FLAG source named")
            else:
                need[name] = {"sheet": PWR_FLAG_AT[name][0], "at": PWR_FLAG_AT[name][1]}
        else:
            out.setdefault("rail_drivers", {})[name] = outs
    out["pwr_flag_needed"] = need
    os.makedirs(OUT, exist_ok=True)
    yaml.safe_dump({"sheets": [{"file": s["file"], "title": s["title"], "page": s["page"]} for s in plan]},
                   open(os.path.join(OUT, "sheets.yaml"), "w"), sort_keys=False, width=200)
    yaml.safe_dump(out, open(os.path.join(OUT, "sheet_assignment.yaml"), "w"), sort_keys=False, width=200)
    print(f"{len(owner)} of {len(comps)} refs assigned; {len(plan)} sheets + root block diagram")
    print("page | sheet | refs | symbols | global nets | local nets")
    for t in table:
        print(" | ".join(str(x) for x in t))
    print("PWR_FLAG (one each, at the source):", "; ".join(f"{k} on {v['sheet']}" for k, v in out["pwr_flag_needed"].items()))
    print("rails driven by a library power_out pin:", out.get("rail_drivers", {}))
    for p in problems:
        print("PROBLEM", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
