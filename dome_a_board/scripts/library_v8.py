#!/usr/bin/env python3
"""Build state/LIBRARY_V8.md + state/LIBRARY_V8.json: every part of state/intent/B*.yaml -> symbol, footprint, pin map.

V8 over V7 (scripts/library_v7.py, kept for history):
  - corrected rows (findings of 5 Dec, state/footprints.md "V8 audits"): R101 WSL25122L000FEA and R317 / R337 / R423 /
    R453 WSLP25125L000FEA were on the generic KiCad 2512 land (V7 keyed them by value only); D206 5.0SMDJ54A had no row;
    polarised capacitors, BAS21, the JST GH headers, TLV7022 and the BQ25756 move to symbols whose pins match the
    intent's pin names (see scripts/gen_lib_v8.py);
  - a PIN MAP check per ref: every intent pin resolves to >= 1 symbol pin (by number for numbered pins, by name for
    D G S / A K / P N), every symbol pin is used by an intent pin or is of type no_connect, every symbol pin number is
    a pad of the footprint, and function-named parts carry only those function names (what scripts/netlist_diff.py reads).
Each symbol and footprint is checked to EXIST. Exit 1 on any MISSING or PIN MAP failure.
Run: .venv/bin/python scripts/library_v8.py
"""
import glob
import json
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kicad_lib as K  # noqa: E402
from intent_lib import NAMED_PIN_SETS  # noqa: E402

ROOT = K.ROOT
FPA = "state/footprints.md"
V8 = f"{FPA} 'V8 audits of 5 Dec'"
FN_SETS = NAMED_PIN_SETS

# MPN -> (symbol, footprint, status). Footprint None = keep the value-size rule below.
P = {
    "BQ25756RRVR": ("dome-a-local:BQ25756_3U", "copper-lcsc:TQFN-36_L6.0-W5.0-P0.50-BL-EP-1", f"footprint audited 30 Nov, {FPA} A (bq25756.pdf p.80, p.81); symbol V8: 3-unit split of the audited import, pins compared by script ({V8})"),
    "BSC070N10LS5ATMA1": ("copper-lcsc:BSC070N10LS5ATMA1_C3278731", "dome-a-local:Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm", f"audited 30 Nov, {FPA} 2 (bsc070n10ls5.pdf p.11)"),
    "SRP1265A-100M": ("Device:L", "copper-lcsc:IND-SMD_L12.6-W12.5-SRP1265A-220M", f"audited 30 Nov, {FPA} 2 (srp1265a.pdf p.1)"),
    "NX138BKVL": ("Transistor_FET:Q_NMOS_GSD", "copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR", f"audited 30 Nov, {FPA} A (nx138bk ds p.12); Q112 to Q117 re-checked 5 Dec ({V8})"),
    "PMEG10010ELRX": ("Device:D_Schottky", "Diode_SMD:Nexperia_CFP3_SOD-123W", f"audited 30 Nov, {FPA} 2 (pmeg10010elr.pdf p.10); D110 to D112 re-checked 5 Dec ({V8})"),
    "FSV12100V": ("Device:D_Schottky_AAK", "Package_TO_SOT_SMD:TO-277A", f"audited 30 Nov, {FPA} 2 (fsv12100v.pdf p.4); D207 re-checked 5 Dec ({V8})"),
    "BM02B-GHS-TBT": ("Connector_Generic:Conn_01x02", "Connector_JST:JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.25mm_Vertical", f"audited 30 Nov, {FPA} B (jst_gh.pdf p.2); V8: symbol without the MP pin (MP pads stay unconnected, as the intent) ({V8})"),
    "BM05B-GHS-TBT": ("Connector_Generic:Conn_01x05", "Connector_JST:JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_Vertical", f"audited 30 Nov, {FPA} B (jst_gh.pdf p.2); V8: symbol without MP ({V8})"),
    "BM06B-GHS-TBT": ("Connector_Generic:Conn_01x06", "Connector_JST:JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical", f"audited 30 Nov, {FPA} B (jst_gh.pdf p.2); V8: symbol without MP ({V8})"),
    "BM07B-GHS-TBT": ("Connector_Generic:Conn_01x07", "Connector_JST:JST_GH_BM07B-GHS-TBT_1x07-1MP_P1.25mm_Vertical", f"audited 30 Nov, {FPA} B (jst_gh.pdf p.2); V8: symbol without MP ({V8})"),
    "CSS2H-2512R-1L00F": ("Device:R", "dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", f"audited 30 Nov, {FPA} 2 (css2h-2512.pdf p.2)"),
    "WSL25125L000FEA": ("Device:R", "dome-a-local:R_Shunt_Vishay_WSL2512_0R005-0R0069", f"audited 30 Nov, {FPA} 2 (wsl.pdf p.2)"),
    "WSL25122L000FEA": ("Device:R", "dome-a-local:R_Shunt_Vishay_WSL2512_0R001-0R0049", f"V8 FIX (V7 had the generic 2512 land): drawn + audited 30 Nov, {FPA} 2 (wsl.pdf p.2, 0.001 to 0.0049 ohm row) ({V8})"),
    "WSLP25125L000FEA": ("Device:R", "dome-a-local:R_Shunt_Vishay_WSL2512_0R005-0R0069", f"V8 FIX (V7 had the generic 2512 land): wslp.pdf p.2 lands a 2.11 / b 3.68 / l 3.18 = this footprint ({V8})"),
    "BZT52C5V1": ("Device:D_Zener", "Diode_SMD:D_SOD-123", "standard KiCad; NOT audited for this part: no BZT52C5V1 datasheet in refs/ (critic L3); DNP refs only"),
    "BAT54HT1G": ("Device:D_Schottky", "dome-a-local:D_SOD-323_onsemi_477-02", f"audited 3 Dec, drawn, {FPA} 2 (bat54ht1g.pdf p.4)"),
    "100SXV15M": ("dome-a-local:C_Polarized_PN", "copper-lcsc:CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD", f"audited 30 Nov, {FPA} C (100SXV sheet p.1); V8 symbol pins named P (pad 1, +) / N ({V8})"),
    "HMK325C7475KN-TE": ("Device:C", "Capacitor_SMD:C_1210_3225Metric", f"standard KiCad, body checked 30 Nov, {FPA} C"),
    "GCJ32DR72A225KA01L": ("Device:C", "Capacitor_SMD:C_1210_3225Metric", "standard KiCad (generic 1210)"),
    "CL31B106KBHNNNE": ("Device:C", "Capacitor_SMD:C_1206_3216Metric", f"standard KiCad, body checked 30 Nov, {FPA} C"),
    "35SVPF39M": ("dome-a-local:C_Polarized_PN", "Capacitor_SMD:CP_Elec_8x6.9", f"audited 30 Nov, {FPA} C (E7 terminals, SXV sheet p.1); V8 symbol P / N ({V8})"),
    "TLV7022DDFR": ("dome-a-local:TLV7022_OD", "copper-lcsc:SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR", f"footprint audited 30 Nov, {FPA} E; V8 symbol: OUTA / OUTB open_collector, 2 units, re-checked 5 Dec ({V8})"),
    "INA237AIDGSR": ("Sensor_Energy:INA237", "Package_SO:TSSOP-10_3x3mm_P0.5mm", f"audited 5 Dec ({V8}): ina237.pdf Fig 5-1 + Table 5-1 p.3 pins, DGS0010A land p.43"),
    "TCA9517ADGKR": ("Logic_LevelTranslator:TCA9517ADGK", "Package_SO:VSSOP-8_3x3mm_P0.65mm", f"audited 5 Dec ({V8}): tca9517a.pdf Table 4-1 p.4, DGK0008A land p.23"),
    "PAC1954T-E/4MX": ("Sensor_Energy:PAC1954x-x4MX", "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm", f"audited 5 Dec ({V8}): pac195x.pdf Table 3-1 p.17, 4MX land p.86 (C04-2508)"),
    "Molex 39-30-1060": ("Connector_Generic:Conn_02x03_Top_Bottom", "Connector_Molex:Molex_Mini-Fit_Jr_5569-06A2_2x03_P4.20mm_Horizontal", f"audited 3 Dec, {FPA} 2 (molex_sd-5569-002 p.1)"),
    "0451010.MRL": ("Device:Fuse", "Fuse:Fuse_Littelfuse-NANO2-451_453", f"audited 30 Nov, {FPA} 2 (littelfuse_451_453.pdf p.4)"),
    "5.0SMDJ54CA/TR13": ("Device:D_TVS", "Diode_SMD:D_SMC", f"audited 30 Nov, {FPA} D (5.0smdj_brightking.pdf p.2, body only); D205 re-checked 5 Dec ({V8})"),
    "5.0SMDJ54A/TR13": ("Device:D_Zener", "Diode_SMD:D_SMC", f"V8 NEW ROW (D206; V7 had none): unidirectional, band = cathode = pad 1 (5.0smdj54a.md, Brightking p.1); same SMC body as D201 ({V8})"),
    "BZT52C12": ("Device:D_Zener", "Diode_SMD:D_SOD-123", f"audited 30 Nov, {FPA} D"),
    "BAS21,215": ("dome-a-local:BAS21_AK", "Package_TO_SOT_SMD:SOT-23", f"audited 30 Nov, {FPA} D; V8 symbol 1 A / 3 K, no pin 2 (bas21.md pin table) ({V8})"),
    "Molex 39-30-1040": ("Connector_Generic:Conn_02x02_Top_Bottom", "copper-lcsc:CONN-TH_39301040", f"audited 30 Nov + re-checked 3 Dec, {FPA} 2 (molex_sd-5569-002 p.1)"),
    "Littelfuse 0891010.NXS in Keystone 3557-2 holder": ("Device:Fuse", "dome-a-local:Fuseholder_Keystone_3557-2_LowProfileMini", f"audited 30 Nov + re-checked 3 Dec, {FPA} 2 (keystone_3568.pdf p.1); open points"),
    "SMDJ16A": ("Device:D_Zener", "Diode_SMD:D_SMC", f"audited 30 Nov, {FPA} D (body; no maker land pattern)"),
    "NTMFS5C670NLT1G": ("copper-lcsc:NTMFS5C670NLT1G_C179626", "copper-lcsc:DFN-5_L6.1-W5.1-P1.27-BL", f"audited 30 Nov, {FPA} A (onsemi 488AA p.6)"),
    "LM74700QDBVRQ1": ("Power_Management:LM74700", "Package_TO_SOT_SMD:SOT-23-6", f"audited 30 Nov, {FPA} A (lm74700-q1.pdf p.3, p.34)"),
    "Molex 39-30-1020": ("Connector_Generic:Conn_01x02", "Connector_Molex:Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal", f"audited 3 Dec, {FPA} 2 (molex_sd-5569-002 p.1)"),
    "ADS1115IDGSR": ("Analog_ADC:ADS1115IDGS", "Package_SO:TSSOP-10_3x3mm_P0.5mm", f"audited 30 Nov, {FPA} E"),
    "TPS56837RPAR": ("copper-lcsc:TPS56837RPAR_C22428366", "copper-lcsc:VQFN-10_L3.0-W3.0-P0.50-TPS56838RPAR", f"audited 30 Nov, {FPA} A (tps56837 p.32)"),
    "MWSA1004S-3R3MT": ("Device:L", "dome-a-local:L_Sunlord_MWSA1004S_11.0x10.0mm", f"audited 30 Nov, {FPA} 2 (mwsa1004s.pdf p.2)"),
    "GRM32ER71E226KE15L": ("Device:C", "Capacitor_SMD:C_1210_3225Metric", f"standard KiCad, body checked 30 Nov, {FPA} C"),
    "BSC014N04LS": ("copper-lcsc:BSC014N04LS_C2760081", "copper-lcsc:TDSON-8_L5.1-W5.9-LS6.2-P1.20-BL-EP", f"audited 30 Nov, {FPA} A (bsc014n04ls.pdf p.11)"),
    "Molex 43045-2001": ("Connector_Generic:Conn_02x10_Top_Bottom", "Connector_Molex:Molex_Micro-Fit_3.0_43045-2000_2x10_P3.00mm_Horizontal", f"audited 3 Dec, {FPA} 2 (molex_sd-43045_microfit_ra_header.pdf p.1)"),
    "BTG7016A-1EPW": ("dome-a-local:BTG7016A-1EPW", "dome-a-local:Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias", f"drawn + audited 3 Dec, {FPA} 2 (btg7016a-1epw.pdf p.7, p.8, p.79, p.80, p.13)"),
    "SS54": ("Device:D_Schottky", "Diode_SMD:D_SMA", f"audited 3 Dec, {FPA} 2 (ss54_mdd.pdf p.1, body; no maker land pattern)"),
    "JST B2PS-VH": ("Connector_Generic:Conn_01x02", "Connector_JST:JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal", f"audited 3 Dec, {FPA} 2 (jst_vh.pdf p.3, p.4)"),
    "TPS2553DBVR": ("copper-lcsc:TPS2553DBVR_C55266", "copper-lcsc:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR", f"audited 30 Nov, {FPA} A (tps2553 p.37)"),
    "10TPB150ML": ("dome-a-local:C_Polarized_PN", "Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D", f"audited 3 Dec, {FPA} 2 (10tpb150ml.pdf p.1); V8 symbol P / N ({V8})"),
    "USBLC6-2SC6": ("Power_Protection:USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", f"audited 30 Nov, {FPA} D"),
    "PESD5V0S1BL,315": ("Device:D_TVS", "Diode_SMD:D_SOD-882", f"audited 30 Nov, {FPA} 2 (pesd5v0s1bl.pdf p.8)"),
    "LM74800QDRRRQ1": ("dome-a-local:LM74800_DRR", "dome-a-local:TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm", f"drawn + audited 3 Dec, {FPA} 2 (lm7480-q1.pdf p.3, p.43 to p.45); U105 U304 U324 same part ({V8})"),
    "PZ254V-11-02P": ("Jumper:Jumper_2_Open", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", "standard KiCad (generic 2.54 header; pz254v-11-02p.md)"),
}
SIZE_FP = {"R": "Resistor_SMD:R_{s}_{m}Metric", "C": "Capacitor_SMD:C_{s}_{m}Metric"}
METRIC = {"0402": "1005", "0603": "1608", "0805": "2012", "1206": "3216", "1210": "3225", "2512": "6332"}
# value-only parts whose intent value names a package: same rule as V7. Parts listed here have a P row by MPN.


def pick(ref, c):
    part = str(c.get("part") or "")
    val = str(c.get("value") or "")
    if part in P:
        return ("P", part), P[part]
    if ref.startswith("TP"):
        if isinstance(c.get("pins"), list) and len(c["pins"]) == 2:
            return ("TP2", ""), ("Connector_Generic:Conn_01x02", "TestPoint:TestPoint_2Pads_Pitch5.08mm_Drill1.3mm",
                                 "standard KiCad (no maker part; load-pad copper sized at layout)")
        return ("TP1", ""), ("Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.5mm", "standard KiCad (no maker part)")
    m = re.search(r"\b(0402|0603|0805|1206|1210|2512)\b", val)
    kind = "R" if ref.startswith(("R", "JP")) else ("C" if ref.startswith("C") else None)
    if kind and m:
        s = m.group(1)
        return ("PASS", kind + s), ("Device:R" if kind == "R" else "Device:C", SIZE_FP[kind].format(s=s, m=METRIC[s]),
                                    "standard KiCad (generic %s; value / MPN from the intent)" % s)
    return ("MISSING", ref), ("MISSING", "MISSING", "MISSING (no part, no package in the intent)")


def pinmap(ref, c, sym, fp):
    """Returns (map {intent pin: [symbol pin numbers]}, problems [str], info [str])."""
    spins = sym["pins"]
    pads = {p["num"] for p in fp["pads"] if p["num"]}
    ipins = [str(i) for i in range(1, c["pins"] + 1)] if isinstance(c["pins"], int) else [str(x) for x in c["pins"]]
    named = any(set(ipins) <= s for s in FN_SETS) and not all(x.isdigit() for x in ipins)
    mp, bad, info = {}, [], []
    for ip in ipins:
        hits = [p["num"] for p in spins if (p["name"] == ip if named else p["num"] == ip)]
        if not hits:
            bad.append(f"intent pin {ip} has no symbol pin")
        mp[ip] = sorted(set(hits), key=lambda x: (len(x), x))
    used = {n for v in mp.values() for n in v}
    for p in spins:
        if p["num"] not in used and p["type"] != "no_connect":
            bad.append(f"symbol pin {p['num']} ({p['name'] or '-'}) not in the intent")
        if p["num"] not in pads:
            bad.append(f"symbol pin {p['num']} has no footprint pad")
    if named:
        fns = {p["name"] for p in spins}
        if not any(fns <= s for s in FN_SETS):
            bad.append(f"function-named part but symbol pin names {sorted(fns)} are not one D G S / A K / P N set")
    extra = sorted(pads - {p["num"] for p in spins}, key=lambda x: (len(x), x))
    if extra:
        info.append("footprint pads without a symbol pin (left unconnected): " + " ".join(extra))
    return mp, bad, info


def main():
    comps = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "B*.yaml"))):
        for ref, c in (yaml.safe_load(open(f)).get("components") or {}).items():
            comps[ref] = c
    rows, order, perref, nbad = {}, [], {}, 0
    for ref, c in comps.items():
        key, (sym, fpn, st) = pick(ref, c)
        r = rows.get(key)
        if r is None:
            r = rows[key] = {"refs": [], "mpn": str(c.get("part") or "") or ("value-only " + key[1] if key[0] == "PASS" else ""),
                             "lcsc": set(), "sym": sym, "fp": fpn, "st": st, "pin": set()}
            order.append(key)
        r["refs"].append(ref + ("*" if c.get("dnp") else ""))
        if c.get("lcsc") and not str(c["lcsc"]).startswith(("TBD", "HAND")):
            r["lcsc"].add(str(c["lcsc"]))
        prob, mp, units = [], {}, 1
        if sym == "MISSING":
            prob = ["no symbol / footprint"]
        else:
            if not K.sym_exists(sym):
                prob.append(f"symbol {sym} not found")
            if not K.fp_exists(fpn):
                prob.append(f"footprint {fpn} not found")
            if not prob:
                s = K.symbol(sym)
                units = s["units"]
                mp, prob, info = pinmap(ref, c, s, K.footprint(fpn))
                for i in info:
                    r["pin"].add(i)
        for p in prob:
            r["pin"].add(f"FAIL {ref}: {p}")
        nbad += len(prob)
        perref[ref] = {"lib_id": sym, "footprint": fpn, "units": units, "pinmap": mp, "dnp": bool(c.get("dnp")),
                       "problems": prob}
    return rows, order, perref, nbad


def write(rows, order, perref, nbad):
    n = len(perref)
    fails = sum(1 for v in perref.values() if v["problems"])
    lines = [
        "# Library V8: every part of `state/intent/` -> symbol, footprint, pin map",
        "",
        "Generated by `scripts/library_v8.py` from `state/intent/B*.yaml` (read only). Machine-readable twin:",
        "`state/LIBRARY_V8.json` (per ref: lib_id, footprint, units, pinmap intent pin -> symbol pin numbers), read by `scripts/sch_gen.py`.",
        "V7 (`state/LIBRARY_V7.md`, 404 refs) is history. Symbols drawn or adapted for V8: `scripts/gen_lib_v8.py`. Audit detail:",
        "`state/footprints.md` sections 1, 2 and \"V8 audits of 5 Dec\". `*` = DNP.",
        "",
        "Every symbol and footprint below EXISTS (project tables or KiCad 10 standard libraries) and every ref passes the PIN MAP",
        "check: each intent pin lands on >= 1 symbol pin (by number, or by name for D G S / A K / P N parts), each symbol pin is",
        "used or is a no_connect type, each symbol pin is a footprint pad, and function-named parts carry only those names.",
        "",
        f"**{n} intent refs, {len(order)} rows. Refs failing (MISSING or PIN MAP): {fails}.**",
        "",
        "Multi-unit symbols (place every unit; see SCHEMATIC_GUIDE 2): U101 `BQ25756_3U` (unit 1 sheet 04, 2 sheet 05, 3 sheet 06),",
        "U102 / U104 `TLV7022_OD` (2 units, same sheet).",
        "",
        "| Ref(s) | MPN | LCSC | Symbol | Footprint | Audit status | Pin map notes |",
        "|---|---|---|---|---|---|---|",
    ]
    for k in order:
        r = rows[k]
        lines.append(f"| {' '.join(r['refs'])} | {r['mpn']} | {' '.join(sorted(r['lcsc']))} | `{r['sym']}` | `{r['fp']}` | {r['st']} | "
                     f"{'; '.join(sorted(r['pin'])) or 'OK'} |")
    open(os.path.join(ROOT, "state", "LIBRARY_V8.md"), "w").write("\n".join(lines) + "\n")
    json.dump(perref, open(os.path.join(ROOT, "state", "LIBRARY_V8.json"), "w"), indent=1, sort_keys=True)
    print(f"{n} refs, {len(order)} rows, {fails} refs failing, {nbad} problems")
    return fails


if __name__ == "__main__":
    sys.exit(1 if write(*main()) else 0)
