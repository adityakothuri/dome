#!/usr/bin/env python3
"""Library V8 symbols for schematic capture (state/LIBRARY_V8.md, state/footprints.md "V8 audits of 5 Dec").

Rewrites kicad/dome-a-core/libs/dome-a-local.kicad_sym with:
  BTG7016A-1EPW, LM74800_DRR   unchanged, from scripts/gen_lib_v7.py (byte-identical output checked 5 Dec)
  BQ25756_3U    the audited copper-lcsc:BQ25756RRVR_C19272232 symbol split into three units so the charger can be drawn
                over three sheets the way TI's Fig 7-1 reads (bq25756.pdf p.59): A input sense (VAC, ACP, ACN, ACUV,
                ACOV), B power stage (gate drivers, SW, BTST, DRV_SUP, REGN, PGND, EP), C output sense and control
                (SRP, SRN, FB, FBG, ICHG, ILIM_HIZ, TS, CE, FSW_SYNC, I2C, INT, STAT1/2, PG, NC). Pin numbers, names and
                types are copied from the source symbol by this script and compared after writing: no pin is typed by hand.
  C_Polarized_PN  KiCad Device:C_Polarized with its two pins NAMED P (pad 1, +) and N (pad 2, -): the intent names
                polarised capacitor pins P / N (state/intent/README.md), and the netlist checker reads pin functions.
  BAS21_AK      KiCad Device:D graphics with pin 1 = A, pin 3 = K and no pin 2 (bas21.md pin table: 1 A, 2 n.c., 3 K).
                KiCad's Diode:BAS21 has a pin 2 of type no_connect, which the netlist export lists as a third pin
                function 'NC', so the netlist checker could not read the part by its A / K names.
  BSC070N10LS5  KiCad Transistor_FET:IRF8721PBF-1 glyph (1-3 S, 4 G, 5-8 D) with the BSC070N10LS5's own properties
                (critic 2026-12-08_sch_05_charger_bridge_r1 M1: the KiCad symbol's 30 V description reached the netlist).
Run: .venv/bin/python scripts/gen_lib_v8.py   then check: kicad-cli sym export svg -o out/tmp/sym_v8 kicad/dome-a-core/libs/dome-a-local.kicad_sym
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_lib_v7 as g7  # noqa: E402
import kicad_lib as K  # noqa: E402

LIB = os.path.join(g7.LIB, "dome-a-local.kicad_sym")
KI = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"
f = g7.f

# unit -> (left pins top to bottom, right pins top to bottom); entries are pin NUMBERS of the source symbol.
# None leaves a gap of one grid step.
UNITS = {
    1: (["32", "33", "30", "29"], ["34", "35"]),                                   # A: input sense
    2: (["26", "27", "28", "25", None, "23", "24"], ["20", "19", "18", "21", None, "17", "22", "37"]),  # B: power stage
    3: (["14", "13", "12", "11", None, "9", "10", "8", "36"], ["1", "2", "7", None, "3", "4", "5", "6", None, "15", "16", "31"]),  # C
}
# Pin type corrections against the source symbol (names and numbers are never changed):
#   24 REGN: "Internal 5 V LDO output" (bq25756.md pin table row 24, p.4) -> power_out, so the TLV7022 / TCA9517A
#   power inputs on CHG_REGN are driven for ERC without a PWR_FLAG.
#   29 ACN, 30 ACP, 34 ACUV, 35 ACOV: type I (analog input) in the pin table (bq25756.md rows 29, 30, 34, 35, p.5) ->
#   input (critic 2026-12-08_sch_04_charger_input_r3 L3; the source symbol types them passive). VAC 32 / 33 (type P)
#   stay passive: power_in would need a PWR_FLAG on CHG_VACP that the sheet plan does not list (RISKS, plan owner).
TYPE_FIX = {"24": "power_out", "29": "input", "30": "input", "34": "input", "35": "input"}
UNIT_NAME = {1: "A input sense", 2: "B power stage", 3: "C output sense and control"}
W = {1: 10.16, 2: 10.16, 3: 12.7}


def bq25756_3u():
    src = {p["num"]: p for p in K.symbol("copper-lcsc:BQ25756RRVR_C19272232")["pins"]}
    used = [n for u in UNITS.values() for side in u for n in side if n]
    assert sorted(used, key=int) == sorted(src, key=int), "unit split must use every source pin exactly once"
    name = "BQ25756_3U"
    s = (f'\t(symbol "{name}"\n\t\t(pin_names\n\t\t\t(offset 1.016)\n\t\t)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n')
    s += g7.prop("Reference", "U", -12.7, 15.24, hide=False, justify="left")
    s += g7.prop("Value", "BQ25756RRVR", -12.7, -17.78, hide=False, justify="left")
    s += g7.prop("Footprint", "copper-lcsc:TQFN-36_L6.0-W5.0-P0.50-BL-EP-1", 0, -20.32)
    s += g7.prop("Datasheet", "refs/datasheets/bq25756.pdf", 0, -22.86)
    s += g7.prop("Description", "TI BQ25756 buck-boost charge controller, 3 units (A input sense, B power stage, C output sense and control); pins = copper-lcsc:BQ25756RRVR_C19272232 (audited 30 Nov, footprints.md A; bq25756.pdf p.3 to p.5); EP = 37 = PGND", 0, -25.4)
    s += g7.prop("LCSC", "C19272232", 0, -27.94)
    s += g7.prop("MPN", "BQ25756RRVR", 0, -30.48)
    s += g7.prop("Manufacturer", "Texas Instruments", 0, -33.02)
    s += g7.prop("ki_keywords", "charger buck-boost BQ25756", 0, -35.56)
    for unit, (left, right) in UNITS.items():
        n = max(len(left), len(right))
        top = round((n + 1) * 2.54 / 2 / 1.27) * 1.27
        bot = top - (n + 1) * 2.54
        w = W[unit]
        # bug fix 8 Dec 2026 (critic 2026-12-08_sch_04_charger_input_r1 L3): the unit name sat 1.27 mm under the top edge,
        # 0.1 mm from the first row's pin names (U101 unit A 'A input sense' touched VAC / ACUV). The body now grows one
        # 1.27 mm band on the top side only (pins do not move) and the name sits in that band.
        s += (f'\t\t(symbol "{name}_{unit}_1"\n\t\t\t(rectangle\n\t\t\t\t(start {f(-w)} {f(top + 1.27)})\n\t\t\t\t(end {f(w)} {f(bot)})\n'
              '\t\t\t\t(stroke\n\t\t\t\t\t(width 0.254)\n\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type background)\n\t\t\t\t)\n\t\t\t)\n'
              f'\t\t\t(text "{UNIT_NAME[unit]}"\n\t\t\t\t(at 0 {f(top)} 0)\n\t\t\t\t(effects\n\t\t\t\t\t(font\n\t\t\t\t\t\t(size 1.016 1.016)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)\n')
        for side, x, rot in ((left, -w - 2.54, 0), (right, w + 2.54, 180)):
            y = top - 2.54
            for num in side:
                if num:
                    p = src[num]
                    s += g7.pin(TYPE_FIX.get(num, p["type"]), x, y, rot, p["name"], num)
                y -= 2.54
        s += '\t\t)\n'
    s += '\t\t(embedded_fonts no)\n\t)\n'
    return s, src


def raw_symbol(lib, name):
    txt = open(os.path.join(KI, lib + ".kicad_sym")).read()
    m = re.search(r'^\t\(symbol "%s"\n.*?^\t\)\n' % re.escape(name), txt, flags=re.M | re.S)
    return m.group(0)


def set_prop(block, key, val):
    return re.sub(r'(\(property "%s" )"[^"]*"' % re.escape(key), lambda m: m.group(1) + '"' + val + '"', block, count=1)


def c_polarized_pn():
    s = raw_symbol("Device", "C_Polarized").replace('"C_Polarized', '"C_Polarized_PN')
    # pin 1 -> name P, pin 2 -> name N (pin names stay hidden, as in the KiCad symbol)
    s = re.sub(r'(\(name )""(\s*\(effects[^\n]*\n(?:.*\n){0,6}?\s*\)\s*\)\s*\(number "1")', r'\1"P"\2', s, count=1)
    s = re.sub(r'(\(name )""(\s*\(effects[^\n]*\n(?:.*\n){0,6}?\s*\)\s*\)\s*\(number "2")', r'\1"N"\2', s, count=1)
    # bug fix 8 Dec 2026 (critic 2026-12-08_sch_04_charger_input_r1 L3): KiCad's C_Polarized has EMPTY pin names, so
    # its pin_names block has no hide; once named P / N they printed inside every polymer body. Hide them, as the
    # comment above always intended.
    s, n = re.subn(r'(\(pin_names\n\t\t\t\(offset [0-9.]+\)\n)(\t\t\))', r'\1\t\t\t(hide yes)\n\2', s, count=1)
    assert n == 1, "C_Polarized pin_names block not found"
    s = set_prop(s, "Description", "Polarized capacitor; pin 1 = P (+, pad 1), pin 2 = N (-, pad 2): KiCad Device:C_Polarized with named pins for the intent's P / N")
    return s


def bas21_ak():
    s = raw_symbol("Device", "D").replace('(symbol "D"', '(symbol "BAS21_AK"').replace('"D_0_1"', '"BAS21_AK_0_1"').replace('"D_1_1"', '"BAS21_AK_1_1"')
    # Device:D: pin 1 = K, pin 2 = A. BAS21 SOT-23: pin 1 = A, pin 3 = K (bas21.md pin table; bas21.pdf p.1)
    s = re.sub(r'(\(name "K"(?:.*\n){0,7}?\s*\(number )"1"', r'\1"3"', s, count=1)
    s = re.sub(r'(\(name "A"(?:.*\n){0,7}?\s*\(number )"2"', r'\1"1"', s, count=1)
    s = set_prop(s, "Value", "BAS21")
    s = set_prop(s, "Footprint", "Package_TO_SOT_SMD:SOT-23")
    s = set_prop(s, "Datasheet", "refs/datasheets/bas21.pdf")
    s = set_prop(s, "Description", "BAS21 switching diode, SOT-23: pin 1 A, pin 3 K, pad 2 n.c. (no pin) (bas21.md pin table)")
    # bug fix 8 Dec 2026 (critic 2026-12-08_sch_03_pv_input_r3 L5): Device:D carries Sim.Pins "1=K 2=A"; the renumbered
    # symbol has no pin 2, so a SPICE run would map the diode backwards. Pin 1 = A, pin 3 = K.
    s, n = re.subn(r'(\(property "Sim\.Pins" )"[^"]*"', r'\1"1=A 3=K"', s, count=1)
    assert n == 1, "Device:D has no Sim.Pins property to fix"
    return s


def raw_bas21_from(txt):
    return re.search(r'^\t\(symbol "BAS21_AK"\n.*?^\t\)\n', txt, flags=re.M | re.S).group(0)


def tlv7022_od():
    """copper-lcsc:TLV7022DDFR_C2862588 (audited, footprints.md E) with OUTA / OUTB typed open_collector: the TLV7022
    is the open-drain member of the family (tlv7022.md line 9, p.1); the import types them 'output', so ERC flags the
    intended wire-OR of pins 1 and 7 (A1_CHG_EN, A2_CHG_EN) as output-to-output (found on the 5 Dec throwaway test)."""
    txt = open(os.path.join(g7.LIB, "copper-lcsc.kicad_sym")).read()
    m = re.search(r'^\t\(symbol "TLV7022DDFR_C2862588"\n.*?^\t\)\n', txt, flags=re.M | re.S)
    s = m.group(0).replace('TLV7022DDFR_C2862588', 'TLV7022_OD')
    s = s.replace('"Footprint" "TLV7022_OD"', '"Footprint" "copper-lcsc:SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR"')
    s, n = re.subn(r'\(pin output line(\s*\(at[^\n]*\n(?:.*\n){0,3}?\s*\(name "OUT[AB]")', r'(pin open_collector line\1', s)
    assert n == 2, n
    # 9 Dec 2026 (critic 2026-12-08_sch_08_charger_ts_a1_r1 L4): the import types the four comparator inputs passive;
    # tlv7022.txt lines 264-267 (p.4) type INA-, INA+, INB-, INB+ "I". Typed input so ERC flags a floating input.
    s, n = re.subn(r'\(pin passive line(\s*\(at[^\n]*\n(?:.*\n){0,3}?\s*\(name "IN[AB][-+]")', r'(pin input line\1', s)
    assert n == 4, n
    return s


def bsc070n10ls5():
    """KiCad Transistor_FET:IRF8721PBF-1 glyph (generic SO-8 N-MOSFET: pins 1-3 S, 4 G, 5-8 D) renamed BSC070N10LS5 with
    the real part's properties. Added 8 Dec 2026 (critic 2026-12-08_sch_05_charger_bridge_r1 M1): placing the KiCad
    symbol itself left its library description '14A Id, 30V Vds, HEXFET ... SO-8' in the netlist libsource of the 100 V
    FETs Q101 to Q104 (and Q201). Pins: bsc070n10ls5.md section 2 (p.1): 1, 2, 3 Source; 4 Gate; 5 to 8 Drain."""
    s = raw_symbol("Transistor_FET", "IRF8721PBF-1").replace('"IRF8721PBF-1', '"BSC070N10LS5')
    s = set_prop(s, "Value", "BSC070N10LS5")
    s = set_prop(s, "Footprint", "dome-a-local:Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm")
    s = set_prop(s, "Datasheet", "refs/datasheets/bsc070n10ls5.pdf")
    s = set_prop(s, "Description", "Infineon BSC070N10LS5 N-channel OptiMOS 5, 100 V, 8.5 mohm max at VGS 4.5 V, PG-TDSON-8; pins 1-3 S, 4 G, 5-8 D (bsc070n10ls5.md 2, p.1)")
    s = set_prop(s, "ki_keywords", "OptiMOS N-Channel MOSFET 100V logic level")
    s = set_prop(s, "ki_fp_filters", "*TDSON*")
    assert "IRF8721" not in s and "30V" not in s and "HEXFET" not in s.split("ki_keywords")[0], "IRF8721 text left in BSC070N10LS5"
    return s


def main():
    bq, src = bq25756_3u()
    body = g7.btg_sym() + g7.lm74800_sym() + bq + c_polarized_pn() + bas21_ak() + tlv7022_od() + bsc070n10ls5()
    txt = ('(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "dome-a-gen_lib_v8")\n\t(generator_version "1.0")\n' + body + ')\n')
    open(LIB, "w").write(txt)
    K._libcache.clear()
    # read back and compare
    got = K.symbol("dome-a-local:BQ25756_3U")["pins"]
    have = {p["num"]: (p["name"], p["type"]) for p in got}
    want = {n: (p["name"], TYPE_FIX.get(n, p["type"])) for n, p in src.items()}
    assert have == want, ("BQ25756_3U pin set differs", set(have.items()) ^ set(want.items()))
    assert len(got) == 37
    pn = {p["num"]: p["name"] for p in K.symbol("dome-a-local:C_Polarized_PN")["pins"]}
    assert pn == {"1": "P", "2": "N"}, pn
    ak = {p["num"]: p["name"] for p in K.symbol("dome-a-local:BAS21_AK")["pins"]}
    assert ak == {"1": "A", "3": "K"}, ak
    assert '"Sim.Pins" "1=A 3=K"' in raw_bas21_from(open(LIB).read()), "BAS21_AK Sim.Pins not fixed"
    od = {p["num"]: (p["name"], p["type"]) for p in K.symbol("dome-a-local:TLV7022_OD")["pins"]}
    src2 = {p["num"]: (p["name"], p["type"]) for p in K.symbol("copper-lcsc:TLV7022DDFR_C2862588")["pins"]}
    assert {n: v[0] for n, v in od.items()} == {n: v[0] for n, v in src2.items()}
    assert all(od[n][1] == "input" for n in ("2", "3", "5", "6")), od
    assert od["1"][1] == od["7"][1] == "open_collector" and K.symbol("dome-a-local:TLV7022_OD")["units"] == 2
    fet = {p["num"]: p["name"] for p in K.symbol("dome-a-local:BSC070N10LS5")["pins"]}
    assert fet == {"1": "S", "2": "S", "3": "S", "4": "G", "5": "D", "6": "D", "7": "D", "8": "D"}, fet
    assert fet == {p["num"]: p["name"] for p in K.symbol("Transistor_FET:IRF8721PBF-1")["pins"]}
    print("dome-a-local.kicad_sym written: BTG7016A-1EPW, LM74800_DRR, BQ25756_3U (37 pins = source), C_Polarized_PN (1 P, 2 N), BAS21_AK (1 A, 3 K), TLV7022_OD (2 units, OUTA/OUTB open_collector, inputs input), BSC070N10LS5 (1-3 S, 4 G, 5-8 D)")


if __name__ == "__main__":
    main()
