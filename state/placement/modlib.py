"""Builder library for placement modules (state/placement/modules/*.json).

A module is one circuit block arranged around a local origin. It can later be dropped into any
board outline, rotated in 90 degree steps or mirrored. Nothing here touches KiCad.

Frame: x to the right, y up, mm. After build the lower-left corner of the bounding box is (0, 0).
rot is counter-clockwise in 90 degree steps. At rot 0 a part's w lies along x and its l along y.

Sizes: every entry of KINDS names the repo file (and page) the numbers come from. Entries with
flag 'GENERIC' or 'NOT FOUND' are estimates and are listed in the README so they can be checked
once against the KiCad footprints.
"""
import glob
import json
import os
import re

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MOD_DIR = os.path.join(ROOT, "state", "placement", "modules")
CLR = 0.25  # courtyard clearance per side, mm. ASSUMED: no repo file states a courtyard clearance.

# kind: body w, l, h; land = extent of pads / leads (w, l); src; flag ('' | GENERIC | NOT FOUND | EST)
# courtyard = max(body, land) + CLR per side.
K = {}


def kind(name, w, l, h, land=None, src="", flag="", cy=None):
    lw, ll = land if land else (w, l)
    cw, cl = cy if cy else (round(max(w, lw) + 2 * CLR, 2), round(max(l, ll) + 2 * CLR, 2))
    K[name] = dict(w=w, l=l, h=h, cw=cw, cl=cl, src=src, flag=flag, cw0=cw, cl0=cl, src0=src)


G = "GENERIC"
NF = "NOT FOUND"
# chip passives: body = EIA size code; land = body + 0.5 mm on the length (toe allowance, ESTIMATE)
kind("R0402", 1.0, 0.5, 0.4, (1.5, 0.5), "EIA 0402 size code; no datasheet file in the repo gives it", G)
kind("C0402", 1.0, 0.5, 0.6, (1.5, 0.5), "EIA 0402 size code; no datasheet file in the repo gives it", G)
kind("R0603", 1.6, 0.8, 0.55, (2.1, 0.8), "EIA 0603 size code; no datasheet file in the repo gives it", G)
kind("C0603", 1.6, 0.8, 0.9, (2.1, 0.8), "EIA 0603 size code; no datasheet file in the repo gives it", G)
kind("R0805", 2.0, 1.25, 0.65, (2.5, 1.25), "EIA 0805 size code; no datasheet file in the repo gives it", G)
kind("C0805", 2.0, 1.25, 1.35, (2.5, 1.25), "EIA 0805 size code; no datasheet file in the repo gives it", G)
kind("R1206", 3.2, 1.6, 0.7, (3.7, 1.6), "body as the 1206 capacitor in cl31b106kbhnnne.md (3.2 x 1.6); resistor height generic", G)
kind("C1206", 3.4, 1.8, 1.8, (3.7, 1.8), "cl31b106kbhnnne.md section 1: 3.20 +/-0.20 x 1.60 +/-0.20, 1.80 max thick (W table, C p.27)")
kind("C1210", 3.5, 2.7, 2.1, (3.7, 2.7), "bulk_caps.md A2: 1210 3.2 +/-0.30 x 2.5 +/-0.20, t 2.1 max (HMK325 p.1, p.2)")
kind("C1210H", 3.5, 2.7, 2.7, (3.7, 2.7), "bulk_caps.md: GRM32ER71E226KE15L 3.2 +/-0.3 x 2.5 +/-0.2 x 2.5 +/-0.2 (p.1)")
kind("R1210", 3.2, 2.5, 0.7, (3.7, 2.5), "1210 body as bulk_caps.md; resistor height generic", G)
kind("R2512", 6.5, 3.25, 0.78, (6.85, 3.25), "css2h-2512r-1l00f.md section 1: 6.35 +/-0.15 x 3.05 +/-0.20, H max 0.78 (p.2); WSL2512 dimensions not extracted in shunt_wsl2512.md, same size code")
kind("SJ", 1.6, 0.8, 0.0, (2.1, 0.8), "solder jumper JP301: 0603-size pads assumed", NF)
kind("TP", 1.5, 1.5, 0.0, (1.5, 1.5), "test pad 1.5 mm: mega prompt 16.3 asks >= 1.0 mm; 1.5 chosen")
kind("PADS4", 9.6, 2.0, 0.0, (9.6, 2.0), "J1802: 4 bare pads; 2.54 mm pitch assumed (pitch not in the intent)", NF)
kind("L0806", 2.2, 1.8, 1.0, (3.0, 1.6), "aota-b201610s3r3-101-t.md: 2.00 +/-0.20 x 1.60 +/-0.20, 1.00 max; land 3.00 x 1.60 (p.4)")
# ICs. rot 0: pin 1 at the upper left, pins 1.. down the W side (QFN: W, S, E, N counter-clockwise).
# The counter-clockwise order is the usual convention and is CONFIRMED only for the RP2350B (rp2350b.md, DS p.1332).
kind("QFN36_5x6", 5.1, 6.1, 1.0, (5.4, 6.4), "bq25756.md section 1: body 4.9-5.1 x 5.9-6.1, h 1.0 max (p.80); land rows 4.8 / 5.8 centres, pads 0.6 long (p.81)")
kind("RGE24", 4.1, 4.1, 1.0, (4.4, 4.4), "lm74910-q1.md section 1: 3.9-4.1 square, 1.0 max (p.48); land 3.8 row spacing, pads 0.6 (p.49)")
kind("RGR20", 3.65, 3.65, 1.0, (3.95, 3.95), "lm5123-q1.md section 1: 3.35-3.65 square, 1.0 max (p.45); land pads 0.6 long (p.46), row spacing not in the md: body + 0.3 assumed", "EST")
kind("RPA10", 3.1, 3.1, 1.0, (3.3, 3.3), "tps56837.md section 1: 2.9-3.1 square, 1 mm max (p.31); land pattern not in the md", "EST")
kind("QFN80", 10.0, 10.0, 0.9, (10.573, 10.573), "rp2350b.md section 1: 10 x 10 BSC, A 0.90 max (DS p.1327); land outer span 10.573 (DS p.1328)")
kind("DDF8", 1.7, 2.95, 1.1, (3.65, 2.95), "lm74502.md / lm74700-q1.md section 1: SOT-23-THIN body 2.90 x 1.60, 1.1 max; land 2.6 row spacing + 1.05 pads (lm74700 p.31)")
kind("SOT23", 1.4, 3.0, 1.1, (2.5, 3.0), "nx138bk.md section 1: length 2.8-3.0, width over leads 2.1-2.5, body 1.2-1.4, height 0.9-1.1 (p.11)")
kind("SOT23_REF", 1.4, 2.92, 1.1, (2.37, 2.92), "ref33xx.md section 1: DBZ 2.92 x 2.37 (p.1); height not in the md, SOT-23 value used", "EST")
kind("SOT23_5", 1.6, 3.05, 1.45, (3.7, 3.05), "tps2553.md / tps3840.md section 1: DBV body 2.75-3.05 long, 1.45 max; land 2.6 row spacing + 1.1 pads (tps2553 p.37)")
kind("VSSOP10", 3.1, 3.1, 1.1, (5.85, 3.1), "ina228.md section 1: body 2.9-3.1 square, 1.1 max (p.45); land 4.4 row centres + 1.45 pads (p.46)")
kind("VSSOP8", 3.0, 3.0, 1.1, (5.85, 3.0), "tlv8802.md section 1: DGK 3.00 x 3.00 (p.1); height and land not in the md: INA228 DGS values used", "EST")
kind("DCT8", 2.8, 3.1, 1.3, (4.25, 3.1), "pca9306.md section 1: DCT body 2.9-3.1 long, lead span 3.95-4.25, 1.3 max (p.28)")
kind("DCU8", 2.3, 2.0, 0.9, (3.1, 2.0), "sn74lvc1g74.md section 1: DCU 2.30 x 2.00 (p.1); span 3.1 from pca9306.md p.1; height not in the md", "EST")
kind("SOIC8", 4.0, 5.0, 1.75, (6.2, 5.0), "cat24c32.md section 1: D 4.80-5.00, E1 3.80-4.00, E 5.80-6.20, height 1.75 max (p.16)")
kind("SOIC8W", 5.28, 5.28, 2.16, (7.9, 5.28), "w25q128jv.md section 1: 5.28 x 5.28 body, 7.90 across leads, 2.16 max (p.68)")
kind("SOPWR8", 4.0, 5.0, 1.7, (6.95, 5.0), "lm5163.md section 1: body 4.8-5.0 x 3.8-4.0, 1.7 max (p.36); land 5.4 row centres + 1.55 pads (p.37)")
kind("HTSSOP20", 4.5, 6.6, 1.2, (7.3, 6.6), "tps1663.md section 1: body 6.4-6.6 x 4.3-4.5, 1.2 max (p.40); land 5.8 row centres + 1.5 pads (p.42)")
kind("RV3028", 1.5, 3.2, 0.8, (2.0, 3.2), "rv-3028-c7.md section 1: 3.2 x 1.5 x 0.8 max; land 2.0 across the rows, 3.2 long (p.107)")
kind("XTAL3225", 3.4, 2.7, 0.8, (3.6, 2.7), "abm8-272-t3.md section 1: 3.2 +/-0.2 x 2.5 +/-0.2, 0.8 max; land 2 x 1.4 + 0.8 gap, rows 1.6 apart, pads 1.1 (p.2)")
kind("SHT40", 1.6, 1.6, 0.73, (1.8, 1.6), "sht40.md section 1: 1.5 +/-0.1 square, 0.63 +/-0.1 with membrane (p.15, p.16); land 1.4 + 2 x 0.2 (p.16)")
kind("SOD882", 1.02, 0.62, 0.5, (1.3, 0.7), "pesd5v0s1bl.md section 1: 1 x 0.6 x 0.48 body (p.2); footprint 1.3 x 0.7 printed on Fig. 10 (p.8)")
kind("SOD123W", 2.8, 1.9, 1.1, (4.4, 1.9), "pmeg10010elr.md section 1: body 2.4-2.8 x 1.5-1.9, 3.7 over leads, 1.1 max (p.9); 4.4 = largest footprint dimension on Fig. 17 (p.10)")
kind("SOD123", 2.85, 1.7, 1.35, (4.05, 1.7), "bzt52c12.md section 1: E 2.55-2.85, D 1.40-1.70, A 1.35 max; pad span X1 4.05 (D p.4)")
kind("SMC", 7.11, 6.22, 2.8, (8.13, 6.22), "tvs_bat_smdj16a.md / 5.0smdj54ca.md section 1: L 6.60-7.11, D 5.59-6.22, T 7.75-8.13 over leads, H 2.80 max (p.2); land pattern NOT FOUND in either sheet")
kind("SMB", 4.57, 3.94, 2.5, (6.8, 3.94), "smbj58a.md section 1: B 4.06-4.57, A 3.30-3.94, J 2.50 max (p.5); pad span X1 6.80 (p.6)")
kind("TO277", 6.65, 4.75, 1.2, (7.1, 4.75), "fsv12100v.md section 1: D 6.65 max, E 4.75 max, A 1.20 max; footprint 4.65 + 1.00 + 1.45 long (p.4)")
# power FETs. rot 0: source and gate leads on the W side, drain tab on the E side.
kind("TDSON8", 6.1, 5.35, 1.2, (6.4, 5.35), "bsc070n10ls5.md / bsc014n06ns.md section 1: D 4.80-5.35, E 5.70-6.10, A 1.20 max (p.10 / p.11); land is a drawing only: +0.3 assumed")
kind("TDSON8FL", 6.42, 5.35, 1.2, (6.7, 5.35), "bsc014n04ls.md section 1: D 5.35 max, E1 6.42 max, A 1.20 max (p.10); land is a drawing only: +0.3 assumed")
kind("SO8L", 6.25, 5.0, 1.1, (6.6, 5.0), "sqja36ep.md section 1: E 6.05-6.25 with leads, D1 4.80-5.00, A 1.10 max (p.7); land is a drawing only (p.8): +0.35 assumed")
kind("DFN5x6", 6.15, 5.15, 1.1, (6.5, 5.15), "ntmfs5c670nl.md section 1: DFN5 5 x 6 mm (SO-8FL), A 1.10 max (p.6); exact D / E not in the md: 5.15 x 6.15 assumed", "EST")
# inductors. rot 0: terminals on the W and E sides.
kind("L_SRP1265A", 14.0, 12.8, 6.5, (14.2, 12.8), "srp1265a.md section 1: 13.5 +/-0.5 x 12.5 +/-0.3, 6.5 max; land 14.2 overall (p.1)")
kind("L_MWSA1004", 11.5, 10.3, 4.0, (13.6, 10.3), "mwsa1004s-3r3mt.md section 1: A 10.0 +/-0.3, B 11.0 +/-0.5, C 4.0 max; land I + J + I = 13.6 (p.2). Which body side the pads span is read as B")
kind("L_SRN6045", 6.3, 6.3, 4.5, (6.5, 6.3), "srn6045ta-470m.md section 1: 6.0 +/-0.3 square, 4.5 max; land span 6.5 x 5.1 (p.1)")
# polymer cans. rot 0: terminals on the W and E sides.
kind("POLY_E12", 8.5, 8.5, 12.0, (9.3, 8.5), "bulk_caps.md A1: 100SXV15M case E12, base 8.3 +/-0.2 square, 12.0 max tall (SXV p.1, p.2); land pattern NOT FOUND: base + 1.0 assumed")
kind("POLY_E7", 8.5, 8.5, 7.0, (9.3, 8.5), "bulk_caps.md B: 35SVPF39M case E7, base 8.3 x 8.3, 6.9 (+0.1) tall (SVPF p.1); land pattern NOT FOUND: base + 1.0 assumed")
# connectors. rot 0: mating face on the S side (plug comes from -y), width along x.
MF = "connectors.md slot 1.4 / slot 2 (MF-RA p.1): width 5.4 / 9.6 / 13.8, body depth 12.8, height 9.6 + 0.4; pin rows 13.9 and 19.4 mm behind the face + 1.5 mm pad = 20.9 (CRITIC 2026-11-29_floorplan H1, MF-RA p.1 rendered)"
kind("MINIFIT_2", 5.4, 12.8, 10.0, (6.4, 20.9), MF)
kind("MINIFIT_4", 9.6, 12.8, 10.0, (10.6, 20.9), MF)
kind("MINIFIT_6", 13.8, 12.8, 10.0, (14.8, 20.9), MF)
UF = "connectors.md slots 4 to 6 (UF3-RA p.1): widths as state/floorplan.md (6.7 / 9.7 / 24.7), depth 12.3 with the pin rows, 8.77 high over the latch ramp"
kind("MICROFIT_2", 6.7, 12.3, 8.77, (6.7, 12.3), UF)
kind("MICROFIT_4", 9.7, 12.3, 8.77, (9.7, 12.3), UF)
kind("MICROFIT_14", 24.7, 12.3, 8.77, (24.7, 12.3), UF)
GH = "connectors.md slot 7 (GH p.3): top entry 4.25 high, 4.05 deep; width B = (n - 1) x 1.25 + 4.5 (jst_gh.txt table, as CRITIC C3); land depth +1.0 assumed"
for n in (2, 4, 5, 6, 7):
    kind("GH_%d" % n, (n - 1) * 1.25 + 4.5, 4.05, 4.25, ((n - 1) * 1.25 + 4.5, 5.05), GH)
kind("USBC", 8.94, 7.35, 3.26, (9.4, 8.0), "connectors.md slot 8.1 (USBC-RA p.1): 8.94 wide, 7.35 deep, 3.26 high; land extent assumed")
kind("COIN", 24.1, 15.7, 5.3, (29.6, 15.7), "connectors.md slot 9 (COIN p.1): body 24.10 x 15.70, 5.30 high; pads 25.7 apart, 4.3 and 3.5 long = about 29.6 end to end")
kind("FUSEHOLDER", 19.8, 6.8, 15.0, (19.8, 6.8), "fuses_lowprofile.md option A (K42): Keystone 3557-2 19.8 x 6.8 mm; seated fuse height NOT on a drawing: 8.4 to 15.0 bounds, upper bound used")
kind("FUSE_2410", 6.1, 2.6, 2.6, (7.1, 2.6), "0451010.MRL: '2410 package per the stock listing; dimensions page not read' (connectors.md slot 10.3): 6.1 x 2.6 from the size code, height assumed", NF)
# ---- parts chosen on 30 Nov 2026 (intent notes 'PROPOSED 2026-11-30'); KLIB = courtyard read from the KiCad library footprint file
KLIB = "courtyard read from the KiCad library file "
kind("SMA", 4.5, 2.8, 2.45, src="ss54.md section 1: body 3.80-4.50 x 2.30-2.80, 4.70-5.30 over the leads, 1.85-2.45 high (p.1); " + KLIB + "Diode_SMD/D_SMA (7.0 x 3.5)", cy=(7.0, 3.5))
kind("SOD323", 1.8, 1.35, 1.0, src="bat54ht1g.md section 1: D 1.60-1.80, E 1.15-1.35, HE 2.30-2.70, A 1.00 max (p.4); " + KLIB + "Diode_SMD/D_SOD-323 (3.2 x 1.9)", cy=(3.2, 1.9))
kind("C7343", 7.3, 4.3, 2.8, src="10tpb150ml.md section 1: D3L 7.3 x 4.3 x 2.8 (p.1); land not in the sheet: " + KLIB + "Capacitor_Tantalum_SMD/CP_EIA-7343-31_Kemet-D (8.82 x 4.8), footprint choice not yet in footprints.json", flag="EST", cy=(8.82, 4.8))
kind("PTS526", 5.2, 5.2, 1.5, (7.0, 4.4), "pts526.md section 1 / 9: body 5.2 +/-0.2 square, 6.4 over the leads, 1.5 high; land figures 7 (overall) and 3.7 row pitch + 0.7 pad (p.2), attribution to confirm on the page", "EST")
kind("COINCLIP", 22.9, 15.3, 4.2, (22.8, 17.0), "bat-hld-001.md section 1: outline 22.9 over the tabs x 15.3, 4.2 high; tab pads 1.8 x 5.2 at 21.0 centres, dia 17.0 pad under the cell (drawing)")
kind("LED0603", 1.6, 0.8, 0.6, src="kt-0603r.md section 1: 1.6 x 0.8 x 0.6 (p.2); " + KLIB + "LED_SMD/LED_0603_1608Metric (2.96 x 1.46)", cy=(2.96, 1.46))
kind("TP2", 7.68, 2.6, 0.0, (7.68, 2.6), "load pad pair: two plated holes at 5.08 mm, pad 2.6 mm (intent note of TP111 / TP1001 / TP1202, 30 Nov), NOT populated; courtyard = pads + 0.25 (a fitted terminal block would be 11.17 x 10.81)", "EST")
kind("LINK2512", 6.5, 3.25, 0.78, src="JP101 / JP1002 = CSS2H-2512R-1L00F used as a link: css2h-2512r-1l00f.md section 1; courtyard of R_Shunt_Bourns_CSS2H-2512_Kelvin (state/footprints.json row R501)", cy=(7.5, 3.9))
kind("LINK3", 6.5, 3.25, 0.78, (12.2, 3.4), "JP1201: three CSS2H pads in a row (pads 3.40 across x 1.80 along, 3.40 between inner edges: css2h-2512k-2l00f.md section 9), the two link positions sharing the centre pad: 2 x 5.2 + 1.8 = 12.2 long [calc]; footprint not drawn yet", "EST")
kind("R2512C", 6.5, 3.25, 1.09, src="css2h-2512k-2l00f.md section 1: 6.35 +/-0.15 x 3.05 +/-0.20, H 1.09 max (p.2); same footprint as R501 (state/footprints.json)", cy=(7.5, 3.9))
kind("R2512P", 6.6, 3.43, 0.89, src="wslp25125l000fea.md section 1 / 9: 6.35 x 3.18 x 0.635 +/-0.254; pads a 2.11, b 3.68, l 3.18 = the WSL2512 5 mohm footprint (state/footprints.json row R101)", cy=(7.9, 4.18))
kind("HDR2", 5.08, 2.54, 8.6, (5.08, 2.54), "pz254v-11-02p.md section 1: 2.54 mm pitch, insulator 2.50 + mating pin 6.1 = 8.6 above the board (p.1); courtyard from state/footprints.json (PinHeader_1x02_P2.54mm_Vertical)")

PART_KIND = [  # (regex on the intent 'part' text, kind)
    (r"BQ25756", "QFN36_5x6"), (r"BSC070N10|BSC014N06", "TDSON8"), (r"BSC014N04", "TDSON8FL"),
    (r"SRP1265A", "L_SRP1265A"), (r"NX138|BSS84|MMBT3904|BAS21", "SOT23"), (r"PMEG10010", "SOD123W"),
    (r"FSV12100", "TO277"), (r"BM0(\d)B", "GH_"), (r"WSL2512|CSS2H", "R2512"), (r"100SXV15M", "POLY_E12"),
    (r"HMK325", "C1210"), (r"CL31B", "C1206"), (r"35SVPF39M", "POLY_E7"), (r"39-30-1060", "MINIFIT_6"),
    (r"39-30-1040", "MINIFIT_4"), (r"0451010", "FUSE_2410"), (r"SMDJ", "SMC"), (r"BZT52", "SOD123"),
    (r"0891010", "FUSEHOLDER"), (r"LM74502|INA186|TLV7022", "DDF8"), (r"SQJA36EP", "SO8L"),
    (r"INA228|ADS1115IDGS", "VSSOP10"), (r"SN74LVC1G74DCU", "DCU8"), (r"REF33", "SOT23_REF"),
    (r"TPS3840|TPS2553DBV|LM74700QDBV|USBLC6", "SOT23_5"), (r"TLV8802DGK", "VSSOP8"), (r"LM5163", "SOPWR8"),
    (r"SMBJ58A", "SMB"), (r"SRN6045", "L_SRN6045"), (r"GRM32ER", "C1210H"), (r"RP2350B", "QFN80"),
    (r"AOTA", "L0806"), (r"ABM8", "XTAL3225"), (r"W25Q128JVS", "SOIC8W"), (r"RV-3028", "RV3028"),
    (r"TYPE-C", "USBC"), (r"TPS56837", "RPA10"), (r"MWSA1004", "L_MWSA1004"), (r"43045-14", "MICROFIT_14"),
    (r"43045-04", "MICROFIT_4"), (r"43045-02", "MICROFIT_2"), (r"PCA9306DCT", "DCT8"), (r"CAT24C32W", "SOIC8"),
    (r"LM74910", "RGE24"), (r"LM5123", "RGR20"), (r"NTMFS5C670", "DFN5x6"), (r"TPS16630PWP", "HTSSOP20"),
    (r"SHT40", "SHT40"), (r"PESD5V0S1BL", "SOD882"),
]
REF_KIND = {
    "JP101": "LINK2512", "JP1002": "LINK2512", "JP1201": "LINK3", "JP301": "SJ", "JP601": "HDR2", "JP1001": "HDR2",
    "R701": "R1206", "C704": "C0402", "BT901": "COINCLIP", "SW1801": "PTS526", "SW1802": "PTS526", "D1802": "LED0603",
    "J1802": "PADS4", "J401": "MINIFIT_2", "J431": "MINIFIT_2", "R1201": "R2512C", "R1212": "R2512P", "D1202": "SOD323",
    "D1203": "SOD323", "D1201": "SMA", "D1204": "SMC", "D1301": "SMA", "D1302": "SMA", "C1403": "C7343",
    "R1801": "R0402", "R1802": "R0402", "R802": "R0402",
}
TBD_NOTE = {}

# ---- KiCad footprint courtyards (state/footprints.json, 30 Nov 2026) replace the estimated courtyards.
# The file gives two numbers per footprint in the footprint's own frame; they are mapped onto this library's
# w (x at rot 0) and l by the longer-to-longer rule, except the 3-lead SOT-23 kinds, where the longer number
# is across the leads (w). Parts with no courtyard in the file take the one of the same footprint elsewhere:
FP_SAME_AS = {"Q401": "Q302", "Q402": "Q302", "Q431": "Q302", "Q432": "Q302", "D1204": "D201"}
# J401 / J431 (footprint named in footprints.json, courtyard 'not found' there): read from the KiCad library file
# Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal: 6.4 x 22.25, mating face 0.5 mm inside its front line.
# J301 is an imported footprint (10.26 x 21.39 in the file); the 22.25 depth of the KiCad family is used so that the
# mating face sits 0.5 mm inside the front line as for the other two Mini-Fit headers (same pin rows, MF-RA p.1).
FP_FIXED = {"J401": (6.4, 22.25), "J431": (6.4, 22.25), "J301": (10.26, 22.25)}
ACROSS_IS_W = ("SOT23", "SOT23_REF")
CONN_FACE = 0.5   # KiCad Molex footprints: mating face 0.5 mm behind the courtyard front line (library files, 30 Nov)
_fp, _derived = {}, {}


def _load_fp():
    if _fp:
        return
    rows = json.load(open(os.path.join(ROOT, "state", "footprints.json")))
    for e in rows:
        mm = re.match(r"\s*([0-9.]+) x ([0-9.]+)", e.get("courtyard_w_l_mm") or "")
        if not mm:
            continue
        for r in e["refs"]:
            _fp[r] = (float(mm.group(1)), float(mm.group(2)), e["footprint"].split(":")[-1], e["verdict"])
    for r, o in FP_SAME_AS.items():
        _fp[r] = _fp[o]
    for r, (a, b) in FP_FIXED.items():
        _fp[r] = (a, b, "KiCad library file / see FP_FIXED", "PASS")
    _fp["-"] = None
    for r in sorted(intent()):       # register every courtyard once, in a fixed order
        try:
            _base_kind(r)
        except KeyError:
            continue
        _with_fp(r, _base_kind(r)[0])


def _with_fp(ref, k):
    f = _fp.get(ref)
    if not f or k in ("TP2", "LINK3", "LINK2512", "R2512C", "R2512P", "SMA", "SOD323", "C7343", "LED0603", "PTS526", "COINCLIP"):
        return k
    base = k.split("#")[0]
    b = K[base]
    hi, lo = max(f[0], f[1]), min(f[0], f[1])
    cw, cl = (hi, lo) if (base in ACROSS_IS_W or b["cw0"] >= b["cl0"]) else (lo, hi)
    key = (base, cw, cl)
    if key not in _derived:
        n = sum(1 for kk in _derived if kk[0] == base)
        name = base if n == 0 else "%s#%d" % (base, n + 1)
        d = dict(b)
        d.update(cw=cw, cl=cl, flag="" if b["flag"] in ("GENERIC", "EST") else b["flag"],
                 src=b["src0"] + "; courtyard %.2f x %.2f = KiCad footprint %s (state/footprints.json)" % (cw, cl, f[2]))
        K[name] = d
        _derived[key] = name
    return _derived[key]


_intent = {}


def intent():
    if not _intent:
        for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "B*.yaml"))):
            d = yaml.safe_load(open(f))
            for r, c in d["components"].items():
                c["_file"] = os.path.basename(f)
                _intent[r] = c
    return _intent


def kind_of(ref):
    """Return (kind, note): size class from the intent text, courtyard from state/footprints.json where the footprint exists."""
    _load_fp()
    k, note = _base_kind(ref)
    return _with_fp(ref, k), note


def _base_kind(ref):
    c = intent()[ref]
    if ref in REF_KIND:
        return REF_KIND[ref], TBD_NOTE.get(ref, "")
    part = str(c.get("part", ""))
    for rx, k in PART_KIND:
        mm = re.search(rx, part)
        if mm:
            return (k + mm.group(1) if k == "GH_" else k), ""
    if ref.startswith("TP"):
        pins = c.get("pins")
        n = pins if isinstance(pins, int) else len(pins)
        return ("TP2" if n == 2 else "TP"), ""
    val = str(c.get("value", ""))
    mm = re.search(r"\b(0402|0603|0805|1206|1210|2512)\b", val)
    pre = "R" if ref.startswith("R") else "C"
    if mm:
        k = pre + mm.group(1)
        if k not in K:
            k = "R2512"
        return k, ""
    if ref[0] in "RC":
        return pre + "0603", "package not named in the intent value text: 0603 assumed"
    raise KeyError("no kind for %s (%s)" % (ref, part))


class Module:
    def __init__(self, name, block, title, origin="lower-left corner of the bounding box; x right, y up; mm", variant_group=None, variant=None):
        self.name, self.block, self.title, self.origin = name, block, title, origin
        self.variant_group, self.variant = variant_group, variant
        self.parts, self.dec, self.loops, self.ports, self.keep, self.notes = {}, [], [], [], [], []
        self.needs, self.instances, self.problems, self.extra = [], None, [], {}

    # ---- geometry helpers
    def _dims(self, k, rot):
        d = K[k]
        return (d["cw"], d["cl"]) if rot % 180 == 0 else (d["cl"], d["cw"])

    def rect(self, ref):
        p = self.parts[ref]
        w, l = self._dims(p["kind"], p["rot"])
        return (p["x"] - w / 2, p["y"] - l / 2, p["x"] + w / 2, p["y"] + l / 2)

    def at(self, ref, x, y, rot=0, why="", k=None):
        assert ref not in self.parts, ref
        note = ""
        if k is None:
            k, note = kind_of(ref)
        self.parts[ref] = dict(kind=k, x=round(x, 3), y=round(y, 3), rot=rot % 360, why=why, note=note)
        return self

    def next(self, ref, to, side, gap=0.0, rot=0, shift=0.0, why="", k=None, align="c"):
        """Place ref against part `to` on side N/E/S/W, courtyards `gap` apart. align c/lo/hi along the edge."""
        if k is None:
            kk, _ = kind_of(ref)
        else:
            kk = k
        w, l = self._dims(kk, rot)
        x0, y0, x1, y1 = self.rect(to) if isinstance(to, str) else to
        if side in "NS":
            x = {"c": (x0 + x1) / 2, "lo": x0 + w / 2, "hi": x1 - w / 2}[align] + shift
            y = y1 + gap + l / 2 if side == "N" else y0 - gap - l / 2
        else:
            y = {"c": (y0 + y1) / 2, "lo": y0 + l / 2, "hi": y1 - l / 2}[align] + shift
            x = x1 + gap + w / 2 if side == "E" else x0 - gap - w / 2
        return self.at(ref, x, y, rot, why, k)

    def flow(self, refs, x0, y0, width, why="", rot=0, down=True, gap=0.0):
        """Fill rows left to right from (x0, y0), wrapping at `width`. Returns the box used (x0, ya, x1, yb)."""
        x, y, rowh, xmax = x0, y0, 0.0, x0
        for r in refs:
            k, _ = kind_of(r)
            w, l = self._dims(k, rot)
            if x + w > x0 + width + 1e-6 and x > x0:
                y = y - rowh - gap if down else y + rowh + gap
                x, rowh = x0, 0.0
            cy = y - l / 2 if down else y + l / 2
            self.at(r, x + w / 2, cy, rot, why)
            x += w + gap
            xmax = max(xmax, x - gap)
            rowh = max(rowh, l)
        yend = y - rowh if down else y + rowh
        return (x0, min(y0, yend), xmax, max(y0, yend))

    def fill(self, refs, box, why="", rot=0, near=None, corner="tl", gap=0.0):
        """Pour refs into the free space of box (x0, y0, x1, y1): each part goes to the free position (courtyards
        touching a box edge or an already placed part) closest to `near` (x, y), or, without `near`, row by row from
        the corner 'tl' / 'tr' / 'bl' / 'br'. rot None = try 0 and 90. Raises if a part finds no free position."""
        x0, y0, x1, y1 = box
        for r in refs:
            k, _ = kind_of(r)
            best = None
            for rt in ((0, 90) if rot is None else (rot,)):
                w, l = self._dims(k, rt)
                if w > x1 - x0 + 1e-6 or l > y1 - y0 + 1e-6:
                    continue
                rs = [q for q in (self.rect(o) for o in self.parts) if q[2] > x0 - w and q[0] < x1 + w and q[3] > y0 - l and q[1] < y1 + l]
                xs = {x0, x1 - w} | {q[2] + gap for q in rs} | {q[0] - gap - w for q in rs}
                ys = {y0, y1 - l} | {q[3] + gap for q in rs} | {q[1] - gap - l for q in rs}
                if near:
                    xs.add(near[0] - w / 2)
                    ys.add(near[1] - l / 2)
                for x in xs:
                    if x < x0 - 1e-6 or x + w > x1 + 1e-6:
                        continue
                    for y in ys:
                        if y < y0 - 1e-6 or y + l > y1 + 1e-6:
                            continue
                        if any(min(x + w, q[2]) - max(x, q[0]) > 1e-6 and min(y + l, q[3]) - max(y, q[1]) > 1e-6 for q in rs):
                            continue
                        cx, cy = x + w / 2, y + l / 2
                        if near:
                            sc = (round(((cx - near[0]) ** 2 + (cy - near[1]) ** 2) ** 0.5, 3), round(-cy, 3), round(cx, 3))
                        else:
                            sc = {"tl": (round(-(y + l), 2), round(x, 2)), "tr": (round(-(y + l), 2), round(-x, 2)),
                                  "bl": (round(y, 2), round(x, 2)), "br": (round(y, 2), round(-x, 2))}[corner]
                        if best is None or sc < best[0]:
                            best = (sc, cx, cy, rt)
            if best is None:
                raise ValueError("%s: no free position for %s in box %s" % (self.name, r, [round(v, 1) for v in box]))
            self.at(r, best[1], best[2], best[3], why)
        return self.box(refs)

    def free_check(self):
        rs = [(r, self.rect(r)) for r in self.parts]
        bad = [(a[0], b[0]) for i, a in enumerate(rs) for b in rs[i + 1:]
               if min(a[1][2], b[1][2]) - max(a[1][0], b[1][0]) > 2e-3 and min(a[1][3], b[1][3]) - max(a[1][1], b[1][1]) > 2e-3]
        if bad:
            raise ValueError("%s: courtyards overlap: %s" % (self.name, bad[:12]))

    def box(self, refs):
        rs = [self.rect(r) for r in refs]
        return (min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs))

    # ---- annotations
    def decouple(self, cap, ic, pin, side, max_mm=2.0):
        self.dec.append(dict(cap=cap, ic=ic, pin=pin, side=side, max_mm=max_mm))

    def loop(self, name, refs, evm=""):
        self.loops.append(dict(name=name, parts=refs, evm=evm))

    def port(self, net, x, y, side, current_A=None, min_copper_mm=None, note=""):
        self.ports.append(dict(net=net, x=x, y=y, side_of_box=side, current_A=current_A,
                               min_copper_mm=min_copper_mm, note=note))

    def keepout(self, what, x0, y0, x1, y1):
        self.keep.append(dict(what=what, x0=x0, y0=y0, x1=x1, y1=y1))

    def note(self, s):
        self.notes.append(s)

    def need(self, s):
        self.needs.append(s)

    def problem(self, s):
        self.problems.append(s)

    # ---- output
    def build(self):
        self.free_check()
        rs = [self.rect(r) for r in self.parts]
        bx0, by0 = min(r[0] for r in rs), min(r[1] for r in rs)
        bx1, by1 = max(r[2] for r in rs), max(r[3] for r in rs)
        sx, sy = -bx0, -by0
        I = intent()
        parts = []
        for ref, p in self.parts.items():
            d = K[p["kind"]]
            c = I.get(ref, {})
            flag = d["flag"]
            note = "; ".join(s for s in (p["note"], ("size " + flag) if flag else "") if s)
            parts.append(dict(
                ref=ref, part=str(c.get("part") or c.get("value") or "")[:80], kind=p["kind"],
                dnp=bool(c.get("dnp")), w=d["w"], l=d["l"], h=d["h"], courtyard_w=d["cw"], courtyard_l=d["cl"],
                courtyard_rule="KiCad footprint courtyard (state/footprints.json) where the footprint exists; else max(body, land) + %.2f mm per side" % CLR, size_source=d["src"], size_flag=note,
                x=round(p["x"] + sx, 3), y=round(p["y"] + sy, 3), rot=p["rot"], side="top",
                why=p["why"] or str(c.get("role", ""))[:90], role=str(c.get("role", ""))[:90]))
        pos = {p["ref"]: (p["x"], p["y"]) for p in parts}
        loops = []
        for lp in self.loops:
            pts = [pos[r] for r in lp["parts"]]
            a = 0.0
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                a += x1 * y2 - x2 * y1
            loops.append(dict(name=lp["name"], parts=lp["parts"], estimated_loop_area_mm2=round(abs(a) / 2, 1),
                              method="polygon through the part centres in loop order", evm=lp["evm"]))
        ports = [dict(p, x=round(p["x"] + sx, 2), y=round(p["y"] + sy, 2)) for p in self.ports]
        keep = [dict(k, x0=round(k["x0"] + sx, 2), y0=round(k["y0"] + sy, 2), x1=round(k["x1"] + sx, 2),
                     y1=round(k["y1"] + sy, 2)) for k in self.keep]
        hmax = max(p["h"] for p in parts)
        out = dict(
            module=self.name, block=self.block, title=self.title, units="mm", origin=self.origin,
            variant_group=self.variant_group, variant=self.variant, instances=self.instances,
            intent_files=sorted({I[r]["_file"] for r in self.parts if r in I}),
            parts=parts, decoupling=self.dec, hot_loops=loops, ports=ports, keepouts=keep,
            bounding_box=dict(w=round(bx1 - bx0, 2), h=round(by1 - by0, 2), area_mm2=round((bx1 - bx0) * (by1 - by0), 1)),
            courtyard_area_sum_mm2=round(sum(p["courtyard_w"] * p["courtyard_l"] for p in parts), 1),
            max_height=dict(mm=hmax, part=[p["ref"] for p in parts if p["h"] == hmax][0],
                            over_9mm=[dict(ref=p["ref"], h=p["h"]) for p in parts if p["h"] > 9.0]),
            needs_from_neighbours=self.needs, problems=self.problems, notes=self.notes, **self.extra)
        os.makedirs(MOD_DIR, exist_ok=True)
        with open(os.path.join(MOD_DIR, self.name + ".json"), "w") as f:
            json.dump(out, f, indent=1)
        return out
