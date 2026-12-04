#!/usr/bin/env python3
"""Build state/LIBRARY_V7.md: every part of state/intent/B*.yaml (read only) -> symbol, footprint, audit status.

Each symbol and footprint named here is checked to EXIST (project tables + KiCad 10 standard libraries);
a missing one is written as MISSING. Run: .venv/bin/python scripts/library_v7.py
"""
import glob
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRJ = os.path.join(ROOT, "kicad", "dome-a-core")
KI = "/Applications/KiCad/KiCad.app/Contents/SharedSupport"

CUT = {"U601", "Q601", "Q602", "U103", "U1003", "U1501", "Q106", "R115", "R116"}  # V7 cuts (netlist agent)
CUT_MPN = {"PCA9306DCTR", "SHT40-AD1P-R2"}

FPA = "state/footprints.md"
# MPN -> (symbol, footprint, status)
P = {
    "BQ25756RRVR": ("copper-lcsc:BQ25756RRVR_C19272232", "copper-lcsc:TQFN-36_L6.0-W5.0-P0.50-BL-EP-1", f"audited 30 Nov, {FPA} A (bq25756.pdf p.80, p.81)"),
    "BSC070N10LS5ATMA1": ("copper-lcsc:BSC070N10LS5ATMA1_C3278731", "dome-a-local:Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm", f"audited 30 Nov, {FPA} 2 (bsc070n10ls5.pdf p.11)"),
    "SRP1265A-100M": ("Device:L", "copper-lcsc:IND-SMD_L12.6-W12.5-SRP1265A-220M", f"audited 30 Nov, {FPA} 2 (srp1265a.pdf p.1)"),
    "NX138BKVL": ("Transistor_FET:Q_NMOS_GSD", "copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR", f"audited 30 Nov, {FPA} A (nx138bk ds p.12)"),
    "PMEG10010ELRX": ("Device:D_Schottky", "Diode_SMD:Nexperia_CFP3_SOD-123W", f"audited 30 Nov, {FPA} 2 (pmeg10010elr.pdf p.10)"),
    "FSV12100V": ("Device:D_Schottky_AAK", "Package_TO_SOT_SMD:TO-277A", f"audited 30 Nov, {FPA} 2 (fsv12100v.pdf p.4)"),
    "BM02B-GHS-TBT": ("Connector_Generic_MountingPin:Conn_01x02_MountingPin", "Connector_JST:JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.25mm_Vertical", f"audited 30 Nov, {FPA} B (jst_gh.pdf p.2)"),
    "BM05B-GHS-TBT": ("Connector_Generic_MountingPin:Conn_01x05_MountingPin", "Connector_JST:JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_Vertical", f"audited 30 Nov, {FPA} B (jst_gh.pdf p.2)"),
    "BM06B-GHS-TBT": ("Connector_Generic_MountingPin:Conn_01x06_MountingPin", "Connector_JST:JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical", f"audited 30 Nov, {FPA} B (jst_gh.pdf p.2)"),
    "BM07B-GHS-TBT": ("Connector_Generic_MountingPin:Conn_01x07_MountingPin", "Connector_JST:JST_GH_BM07B-GHS-TBT_1x07-1MP_P1.25mm_Vertical", f"audited 30 Nov, {FPA} B (jst_gh.pdf p.2)"),
    "CSS2H-2512R-1L00F": ("Device:R", "dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", f"audited 30 Nov, {FPA} 2 (css2h-2512.pdf p.2)"),
    "WSL25125L000FEA": ("Device:R", "dome-a-local:R_Shunt_Vishay_WSL2512_0R005-0R0069", f"audited 30 Nov, {FPA} 2 (wsl.pdf p.2)"),
    "BZT52C5V1": ("Device:D_Zener", "Diode_SMD:D_SOD-123", "standard KiCad; NOT audited for this part: no BZT52C5V1 datasheet in refs/ (bzt52c_*.pdf cover the series; maker not chosen, critic L3)"),
    "BAT54HT1G": ("Device:D_Schottky", "dome-a-local:D_SOD-323_onsemi_477-02", f"audited 3 Dec, drawn, {FPA} 2 (bat54ht1g.pdf p.4)"),
    "100SXV15M": ("Device:C_Polarized", "copper-lcsc:CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD", f"audited 30 Nov, {FPA} C (100SXV sheet p.1)"),
    "HMK325C7475KN-TE": ("Device:C", "Capacitor_SMD:C_1210_3225Metric", f"standard KiCad, body checked 30 Nov, {FPA} C (hmk325c7475kn.pdf p.1, p.2)"),
    "GCJ188R72A104KA01D": ("Device:C", "Capacitor_SMD:C_0603_1608Metric", "standard KiCad (generic 0603)"),
    "GCJ188R71H104KA12D": ("Device:C", "Capacitor_SMD:C_0603_1608Metric", "standard KiCad (generic 0603)"),
    "GCJ188R71H224KA01D": ("Device:C", "Capacitor_SMD:C_0603_1608Metric", "standard KiCad (generic 0603)"),
    "GCJ188R71H223KA01D": ("Device:C", "Capacitor_SMD:C_0603_1608Metric", "standard KiCad (generic 0603)"),
    "GCJ32DR72A225KA01L": ("Device:C", "Capacitor_SMD:C_1210_3225Metric", "standard KiCad (generic 1210)"),
    "CL31B106KBHNNNE": ("Device:C", "Capacitor_SMD:C_1206_3216Metric", f"standard KiCad, body checked 30 Nov, {FPA} C"),
    "35SVPF39M": ("Device:C_Polarized", "Capacitor_SMD:CP_Elec_8x6.9", f"audited 30 Nov, {FPA} C (E7 terminals, SXV sheet p.1)"),
    "TLV7022DDFR": ("copper-lcsc:TLV7022DDFR_C2862588", "copper-lcsc:SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR", f"audited 30 Nov, {FPA} E"),
    # D-046 to D-060 (4 Dec 2026): KiCad 10 stock items; pin numbers to be checked pad by pad at capture (ground truth 20.2)
    "INA237AIDGSR": ("Sensor_Energy:INA237", "Package_SO:TSSOP-10_3x3mm_P0.5mm", "D-060: pin-for-pin INA228 (ina237.md section 2, p.3): same land as U501 before; footprint audit owed"),
    "TCA9517ADGKR": ("Logic_LevelTranslator:TCA9517ADGK", "Package_SO:VSSOP-8_3x3mm_P0.65mm", "D-051: tca9517a.txt Table 4-1 p.4 (DGK VSSOP-8); footprint audit owed"),
    "PAC1954T-E/4MX": ("Sensor_Energy:PAC1954x-x4MX", "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm", "D-044 (critic overnight_4 M2): symbol pins 1..17 = Table 3-1 p.17; VQFN 3x3, 0.5 mm, EP 1.10 (pac195x p.84)"),
    "INA228AIDGSR": ("Sensor_Energy:INA228", "Package_SO:TSSOP-10_3x3mm_P0.5mm", f"audited 30 Nov, {FPA} E (ina228.pdf DGS)"),
    "Molex 39-30-1060": ("Connector_Generic:Conn_02x03_Top_Bottom", "Connector_Molex:Molex_Mini-Fit_Jr_5569-06A2_2x03_P4.20mm_Horizontal", f"audited 3 Dec, {FPA} 2 (molex_sd-5569-002 p.1)"),
    "0451010.MRL": ("Device:Fuse", "Fuse:Fuse_Littelfuse-NANO2-451_453", f"audited 30 Nov, {FPA} 2 (littelfuse_451_453.pdf p.4)"),
    "5.0SMDJ54CA/TR13": ("Device:D_TVS", "Diode_SMD:D_SMC", f"audited 30 Nov, {FPA} D (5.0smdj_brightking.pdf p.2, body only)"),
    "BZT52C12": ("Device:D_Zener", "Diode_SMD:D_SOD-123", f"audited 30 Nov, {FPA} D"),
    "BAS21,215": ("Diode:BAS21", "Package_TO_SOT_SMD:SOT-23", f"audited 30 Nov, {FPA} D"),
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
    "10TPB150ML": ("Device:C_Polarized", "Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D", f"audited 3 Dec, {FPA} 2 (10tpb150ml.pdf p.1, terminals; no maker land pattern)"),
    "USBLC6-2SC6": ("Power_Protection:USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", f"audited 30 Nov, {FPA} D"),
    "PESD5V0S1BL,315": ("Device:D_TVS", "Diode_SMD:D_SOD-882", f"audited 30 Nov, {FPA} 2 (pesd5v0s1bl.pdf p.8)"),
    "LM74800QDRRRQ1": ("dome-a-local:LM74800_DRR", "dome-a-local:TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm", f"drawn + audited 3 Dec, {FPA} 2 (lm7480-q1.pdf p.3, p.43 to p.45)"),
    "LM74800MDRRR": ("dome-a-local:LM74800_DRR", "dome-a-local:TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm", f"drawn + audited 3 Dec, {FPA} 2 (lm7480.pdf p.3, p.40 to p.42)"),
}
SIZE_FP = {"R": "Resistor_SMD:R_{s}_{m}Metric", "C": "Capacitor_SMD:C_{s}_{m}Metric"}
METRIC = {"0402": "1005", "0603": "1608", "0805": "2012", "1206": "3216", "1210": "3225", "2512": "6332"}


def lib_index():
    """nickname -> path for symbols and footprints (project tables + KiCad standard dirs)."""
    syms, fps = {}, {}
    for f in glob.glob(os.path.join(KI, "symbols", "*.kicad_sym")):
        syms[os.path.basename(f)[:-10]] = f
    for d in glob.glob(os.path.join(KI, "footprints", "*.pretty")):
        fps[os.path.basename(d)[:-7]] = d
    for tbl, dst in (("sym-lib-table", syms), ("fp-lib-table", fps)):
        for name, uri in re.findall(r'\(name "([^"]+)"\)\(type "KiCad"\)\(uri "([^"]+)"\)', open(os.path.join(PRJ, tbl)).read()):
            dst[name] = uri.replace("${KIPRJMOD}", PRJ)
    return syms, fps


SYMS, FPS = lib_index()
_symcache = {}


def sym_exists(lid):
    lib, name = lid.split(":", 1)
    if lib not in SYMS:
        return False
    if lib not in _symcache:
        _symcache[lib] = set(re.findall(r'^\t\(symbol "([^"]+)"', open(SYMS[lib]).read(), re.M))
    return name in _symcache[lib]


def fp_exists(fid):
    lib, name = fid.split(":", 1)
    return lib in FPS and os.path.exists(os.path.join(FPS[lib], name + ".kicad_mod"))


def main():
    rows = {}
    order = []
    for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "B*.yaml"))):
        for ref, c in (yaml.safe_load(open(f)).get("components") or {}).items():
            part = str(c.get("part") or "")
            val = str(c.get("value") or "")
            lcsc = str(c.get("lcsc") or "")
            dnp = bool(c.get("dnp"))
            if ref in CUT or part in CUT_MPN:
                key = ("CUT", part or ref)
                sym, fp, st = "-", "-", "cut in V7"
            elif part in P:
                key = ("P", part)
                sym, fp, st = P[part]
            elif ref.startswith("TP"):
                pins = c.get("pins")
                if isinstance(pins, list) and len(pins) == 2:
                    key = ("TP2", "")
                    sym, fp, st = ("Connector_Generic:Conn_01x02", "TestPoint:TestPoint_2Pads_Pitch5.08mm_Drill1.3mm",
                                   "standard KiCad (no maker part; load-pad copper sized at layout)")
                else:
                    key = ("TP1", "")
                    sym, fp, st = "Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.5mm", "standard KiCad (no maker part)"
            elif ref == "JP1001":
                key = ("JP1001", "")
                sym, fp, st = "Jumper:Jumper_2_Open", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", "standard KiCad (generic 2.54 header; MPN not chosen)"
            else:
                m = re.search(r"\b(0402|0603|0805|1206|1210|2512)\b", val)
                kind = "R" if ref.startswith(("R", "JP")) else ("C" if ref.startswith("C") else None)
                if kind and m:
                    s = m.group(1)
                    key = ("PASS", kind + s)
                    sym = "Device:R" if kind == "R" else "Device:C"
                    fp = SIZE_FP[kind].format(s=s, m=METRIC[s])
                    st = "standard KiCad (value only, generic %s)" % s
                else:
                    key = ("MISSING", ref)
                    sym, fp, st = "MISSING", "MISSING", "MISSING (no part, no package in the intent)"
            if key not in rows:
                rows[key] = {"refs": [], "mpn": part or ("value-only " + key[1][1:] + " " + ("resistor" if key[1][:1] == "R" else "capacitor") if key[0] == "PASS" else ""),
                             "lcsc": set(), "sym": sym, "fp": fp, "st": st}
                order.append(key)
            rows[key]["refs"].append(ref + ("*" if dnp else ""))
            if lcsc and lcsc != "TBD":
                rows[key]["lcsc"].add(lcsc)
    out = []
    bad = 0
    for k in order:
        r = rows[k]
        if r["st"] != "cut in V7" and "MISSING" not in r["st"]:
            if not sym_exists(r["sym"]):
                r["st"] = "MISSING: symbol %s not found. " % r["sym"] + r["st"]
                bad += 1
            if not fp_exists(r["fp"]):
                r["st"] = "MISSING: footprint %s not found. " % r["fp"] + r["st"]
                bad += 1
        out.append(r)
    return out, bad


def write(rows, bad):
    n = sum(len(r["refs"]) for r in rows)
    lines = [
        "# Library V7: every part of `state/intent/` -> symbol, footprint, audit status",
        "",
        "Generated 2026-12-03 by `scripts/library_v7.py` from `state/intent/B*.yaml` (read only; the netlist agent owns them).",
        "Every symbol and footprint in the table was checked by the script to EXIST in the project tables or in KiCad 10's",
        "standard libraries; `kicad-cli fp export svg` / `sym export svg` load every project library file without error (3 Dec).",
        "Audit detail (pad by pad against the maker drawing, with document and page) is in `state/footprints.md` sections 1 and 2.",
        "`*` = DNP. Refs the netlist agent cuts in V7 (U601, Q601, Q602, U103, PCA9306 U1003, SHT40 U1501, Q106, R115, R116) are marked \"cut in V7\" and not audited; refs already removed from the intent when this ran do not appear at all.",
        "",
        "**LM74800** (LCSC C7216630 LM74800MDRRR or C3215600 LM74800QDRRRQ1; the netlist agent is adding it, the table shows the refs present when this ran):",
        "symbol `dome-a-local:LM74800_DRR`, footprint `dome-a-local:TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm`, drawn + audited 3 Dec",
        "(lm7480-q1.pdf p.3, p.43 to p.45; lm7480.pdf p.3, p.40 to p.42, same drawing). Set Value / MPN / LCSC per instance. Pad 13 RTN floating.",
        "",
        f"{n} intent refs, {len(rows)} rows. Rows with a MISSING symbol or footprint: {bad} (plus any row whose status starts with MISSING).",
        "",
        "| Ref(s) | MPN | LCSC | Symbol | Footprint | Audit status |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        refs = " ".join(r["refs"])
        lines.append(f"| {refs} | {r['mpn']} | {' '.join(sorted(r['lcsc']))} | `{r['sym']}` | `{r['fp']}` | {r['st']} |")
    open(os.path.join(ROOT, "state", "LIBRARY_V7.md"), "w").write("\n".join(lines) + "\n")
    print(f"{n} refs, {len(rows)} rows, {bad} missing lib items")


if __name__ == "__main__":
    rows, bad = main()
    write(rows, bad)
    sys.exit(1 if bad else 0)
