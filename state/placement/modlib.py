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
MOD_DIR = os.environ.get("MODLIB_OUT") or os.path.join(ROOT, "state", "placement", "modules")   # round 19: MODLIB_OUT = scratch folder for a trial build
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
kind("MICROFIT_20", 33.65, 12.3, 8.77, (33.65, 12.3), "round 21 (V6): J1001 = Molex 43045-2001 (gold finish of 43045-2000, UF3-RA p.1 chart, refs/datasheets/txt/molex_sd-43045_microfit_ra_header.txt line 74); width A 33.65 (same chart, line 19); depth and height as the other Micro-Fit headers; courtyard read from KiCad's Molex_Micro-Fit_3.0_43045-2000_2x10_P3.00mm_Horizontal (FP_FIXED)")
kind("TSDSO14", 4.9, 3.9, 1.15, (6.0, 3.9), "round 21 (V6): btg7016a-1epw.md section 1: PG-TSDSO-14 body 4.9 x 3.9, lead span 6.0, 1.15 max (p.79); courtyard and pads of KiCad's Package_SO:Infineon_PG-TSDSO-14-22 (STAND-IN: the p.80 land pattern is not compared)", "EST")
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
    (r"SHT40", "SHT40"), (r"PESD5V0S1BL", "SOD882"), (r"43045-20", "MICROFIT_20"), (r"BTG7016A|BTS700[48]", "TSDSO14"),
    (r"TPL5010DDC|TPS70933DBV", "SOT23_5"),      # round 22: V6b Pi recovery timer + its LDO (tpl5010.md / tps709.md section 1); courtyards from the footprint files
]
REF_KIND = {
    "JP101": "LINK2512", "JP1002": "LINK2512", "JP1201": "LINK2512", "J1201": "MINIFIT_2", "JP301": "SJ", "JP601": "HDR2", "JP1001": "HDR2",      # round 20: JP1201 is ONE two-pad link and J1201 a Mini-Fit Jr 2 in the netlist since D-022 (B12_starlink.yaml); round-20 fix: JP301 / JP601 / JP1001 had been swallowed by this comment in the first round-20 edit
    "R701": "R1206", "C704": "C0402", "BT901": "COINCLIP", "SW1801": "PTS526", "SW1802": "PTS526", "D1802": "LED0603",
    "J1802": "PADS4", "J401": "MINIFIT_2", "J431": "MINIFIT_2", "R1212": "R2512P",      # round 21: R1201 is a 0603 resistor in V6 (was "R2512C")
    "D1202": "SOD323",
    "D1203": "SOD323", "D1201": "SMA", "D1204": "SMC", "D1301": "SMA", "D1302": "SMA", "C1403": "C7343",
    "R1801": "R0402", "R1802": "R0402", "R802": "R0402",
    # round 19: links of the V4 change list and of REL-006 = CSS2H-2512R-1L00F strips (as JP101); JP1203 = 2-pin header (as JP601); D106 = BAT54H (as D1202)
    "JP302": "LINK2512", "JP322": "LINK2512", "JP401": "LINK2512", "JP431": "LINK2512", "JP103": "LINK2512", "JP104": "LINK2512", "JP701": "LINK2512",
    "JP1203": "HDR2", "D106": "SOD323", "TP703": "TP3", "D109": "SOD323",      # round 20: D109 BAT54HT1G as D106
}
TBD_NOTE = {}

# ---- KiCad footprint courtyards (state/footprints.json, 30 Nov 2026) replace the estimated courtyards.
# The file gives two numbers per footprint in the footprint's own frame; they are mapped onto this library's
# w (x at rot 0) and l by the longer-to-longer rule, except the 3-lead SOT-23 kinds, where the longer number
# is across the leads (w). Parts with no courtyard in the file take the one of the same footprint elsewhere:
FP_SAME_AS = {"Q401": "Q302", "Q402": "Q302", "Q431": "Q302", "Q432": "Q302", "D1204": "D201"}
# ---- Round 19 (2 Dec 2026): parts added to the netlist since the footprint audit (pack isolation V4, D-026 / D-028, and the B01 / B02 / B07 / B08 / B12 additions).
# state/footprints.json has no row for them. Each takes the footprint row of an EXISTING reference with the same part number (or the same size code for
# passives and test pads), so its courtyard and pads are read from a footprint file, not typed. Package per part: state/calcs/pack_isolation_a2.md 1.6
# (DFN-5 6.06 x 7.02, SOT-23-6 4.10 x 3.40, SMC 9.80 x 6.70, SOD-123W 4.50 x 2.20, TO-277A 5.30 x 7.30, 2512 strip 7.50 x 3.90, 1206 4.60 x 2.30,
# 0603 2.96 x 1.46, test pad 2.50 x 2.50) = the rows of state/footprints.md. 0402: no row with a courtyard in footprints.json: KiCad library file via fp_name().
R19_SAME = {
    "Q1203": ["Q305", "Q306", "Q307", "Q403", "Q404", "Q405"],                                   # NTMFS5C670NLT1G, DFN-5
    "U1002": ["U302", "U303", "U304", "U405", "U406", "U407"],                                   # LM74700QDBVRQ1, SOT-23-6
    "C301": ["C306", "C307", "C308", "C309", "C310", "C311", "C410", "C411", "C412", "C413", "C414", "C415"],   # 0603 capacitors
    "D401": ["D306"],                                                                            # SMDJ15CA, SMC
    "D305": ["D403", "D404"],                                                                    # PMEG10010ELRX, SOD-123W (D302 keeps its own row)
    "TP301": ["TP307", "TP308", "TP309", "TP310", "TP404", "TP405", "TP406", "TP407", "TP805", "TP806", "TP807", "TP808", "TP809", "TP810", "TP811", "TP812"],
    "C122": ["C503", "C504", "C505", "C506"],                                                    # CL31B106KBHNNNE, 1206
    "D103": ["D107"],                                                                            # FSV12100V, TO-277A
    "D202": ["D105"],                                                                            # BZT52, SOD-123
    "D402": ["D203"],                                                                            # BAS21, SOT-23
    "R304": ["R142", "R143", "JP102"],
    "R303": ["R141", "R1229"],                                                                            # 0R 1206 (TS lead series position)                                                   # 0603 resistors / 0 ohm link
    "R1320": [],
}
for o_, rs_ in R19_SAME.items():
    for r_ in rs_:
        FP_SAME_AS[r_] = o_
        m_ = re.match(r"([A-Z]+)(\d+)$", r_)
        off_ = {3: 20, 4: 30}.get(int(m_.group(2)) // 100)
        if off_:
            FP_SAME_AS["%s%d" % (m_.group(1), int(m_.group(2)) + off_)] = o_      # second instance (stage 2: + 20; port 2: + 30)
# ---- Round 20 (2 Dec 2026): parts of netlist revision a3 (9fdb0a2). Each takes the footprint row of an EXISTING reference with the same part number
# (or the same size code for passives and test pads), as R19_SAME; no offset rule (the a3 references of A2 are A1 + 10, of P2 = P1 + 30, listed in full).
R20_SAME = {
    "Q105": ["Q351", "Q352", "Q361", "Q362", "Q407", "Q437"],                    # NX138BKVL, SOT-23 (TO-236AB)
    "Q303": ["Q406", "Q436"],                                                    # BSS84LT1G, SOT-23
    "U464": ["U351"],                                                            # TLV8802DGKR, VSSOP-8
    "U501": ["U103"],                                                            # INA228AIDGSR, VSSOP-10
    "U403": ["U102"],                                                            # TLV7022DDFR, SOT-23-8
    "C502": ["C139", "C141", "C142", "C143", "C144", "C145", "C146", "C351", "C352", "C361"],   # 0402 capacitors
    "C301": ["C140"],                                                            # 0603 capacitor
    "C113": ["C353", "C363"],                                                    # 0805 capacitors
    "R504": ["R354", "R356", "R357", "R358", "R359", "R364", "R366", "R367", "R368", "R369", "R427", "R428", "R457", "R458"],   # 0402 resistors
    "R304": ["R144", "R145", "R146", "R147", "R148", "R150", "R151", "R152", "R153", "R154", "R155", "R156", "R157", "R158",
             "R353", "R360", "R363", "R370", "R425", "R426", "R455", "R456"],    # 0603 resistors
    "R110": ["R351", "R352", "R361", "R362"],                                    # 0805 resistors
    "R107": ["R355", "R365", "R424", "R454"],                                    # 1206 resistors
    "R303": ["R149"],                                                            # 0R 1206 (A2 NTC lead series position, as R141)
    "D202": ["D108"],                                                            # BZT52, SOD-123 (as D105)
    "TP301": ["TP113"],                                                          # test pad
}
for o_, rs_ in R20_SAME.items():
    for r_ in rs_:
        FP_SAME_AS[r_] = o_
# ---- Round 21 (2 Dec 2026): parts of netlist V6 (D-029) with no row of their own: the row of an existing reference with the same part number / size code.
R21_SAME = {
    "F301": ["F401", "F431"],                                                    # Littelfuse 0891010 in Keystone 3557-2 (dock fuses, V6)
    "R504": ["R429", "R459", "R1023"],                                           # 0402 resistors (dock Dc EN pull-downs, Pi EN divider top)
    "R304": ["R159"],                                                            # 0603 resistor (CE pull-up lower leg)
    "TP301": ["TP1004"],                                                         # test pad
    "R1202": ["R1201"],                                                          # V6: R1201 is RIN 4.7 k 0603 (was the 2 mohm CSS2H shunt of the LM74910 switch)
    "C1202": ["C1203"],                                                          # V6: C1203 is COUT 100 nF 0603 (its footprints.json row is the old 0805 part)
    "C1401": ["C1204"],                                                          # V6: C1204 is CSENSE 10 nF 0402 (its row is the old 0603 part)
}
# ---- Round 22 (2 Dec 2026): netlist V6b Pi recovery timer (B10_pi.yaml U1004 / U1005 and their parts; in the working tree). Footprint rows of existing references:
# U1004 TPL5010DDCR, DDC 6-lead SOT-23 (tpl5010.md section 1: "SOT-23-Thin-6", body 3.00 x 3.00 nominal) -> the SOT-23-6 row of U1002 (KiCad SOT-23-6; the DDC
# thin-body land is NOT compared: ASSUMED same courtyard); U1005 TPS70933DBVR, DBV 5-pin SOT-23 (tps709.md section 1, p.3) -> KiCad Package_TO_SOT_SMD:SOT-23-5
# (FP_STANDIN / FP_FROM_FILE below; no footprints.json row); passives by size code.
R21_SAME.update({"TP301": R21_SAME.get("TP301", []) + ["TP1403"], "D1701": ["D1704"], "R504": R21_SAME.get("R504", []) + ["R1026", "R1027"], "U1002": ["U1004"], "R304": R21_SAME.get("R304", []) + ["R1024", "R1025"], "C502": ["C1019"], "C113": ["C1020"], "C301": ["C1021"]})
for o_, rs_ in R21_SAME.items():
    for r_ in rs_:
        FP_SAME_AS[r_] = o_
# J401 / J431 (footprint named in footprints.json, courtyard 'not found' there): read from the KiCad library file
# Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal: 6.4 x 22.25, mating face 0.5 mm inside its front line.
# J301 is an imported footprint (10.26 x 21.39 in the file); the 22.25 depth of the KiCad family is used so that the
# mating face sits 0.5 mm inside the front line as for the other two Mini-Fit headers (same pin rows, MF-RA p.1).
FP_FIXED = {"J401": (6.4, 22.25), "J431": (6.4, 22.25), "J301": (10.26, 22.25), "J1201": (8.86, 17.25)}      # round 20: J1201 = Molex 39-30-1020, the dock header's part
# round 22 (2 Dec 2026): J1201 is a JST VH B2PS-VH in the netlist (B12_starlink.yaml V6b; connectors.md correction 2026-12-02 + section 12 row VH: 7.86 wide, 10.9 deep,
# 8.5 high, holes 1.65 on 3.96 mm, VH p.3 / p.4). Courtyard 8.86 x 17.25 and pads READ from KiCad's Connector_JST:JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal (F.Fab body
# y 4.0..13.4, posts to 14.9 = 10.9 deep as the sheet; courtyard 0.5 past the posts = the CONN_FACE convention). The size-class LABEL stays MINIFIT_2 so that the
# checker's through-hole / edge-connector rules (keyed on the label prefix; checker not edited) still apply to it: the solder tail length under the board is
# therefore the Mini-Fit figure (ASSUMED for the VH: not on file). Mated plug room in front of the face NOT ON FILE (VH p.4 '(20.5)' unexplained): the module keeps
# the Mini-Fit plug keep-out (ASSUMED).
# round 21: J1001 (43045-2001, 20 circuits) and U1201 (BTG7016A-1EPW, PG-TSDSO-14) have no row in state/footprints.json (its J1001 / U1201 rows describe the
# 14-circuit header and the removed LM74910): courtyard READ from the KiCad library file named in FP_STANDIN at load time (see _load_fp)
FP_FROM_FILE = ("J1001", "U1201", "U1005")      # round 22: U1005 TPS70933DBVR (SOT-23-5)
# ---- Round 20 (2 Dec 2026): rows of state/footprints.json that describe the part a reference WAS before D-022 (30 V boost removed). The netlist part decides;
# each takes the row of a reference that carries the same part / size code today: Q1203 SQJA36EP (was the boost's DFN-5 FET; the DFN-5 row is still what
# R19_SAME copies to the cell FETs, so this is applied AFTER FP_SAME_AS), C1210 1 uF 0805 (was 1210), R1226 27 k 0603 (was 1206).
FP_STALE = {"Q1203": "Q1201", "C1210": "C1203", "R1226": "R1227"}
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
    for r, o in FP_STALE.items():
        if o in _fp:
            _fp[r] = _fp[o]
        else:
            _fp.pop(r, None)
    for r, (a, b) in FP_FIXED.items():
        _fp[r] = (a, b, "KiCad library file / see FP_FIXED", "PASS")
    for r in FP_FROM_FILE:
        cy_ = fp_read(FP_STANDIN[r][0])["cy"]
        _fp[r] = (round(cy_[2] - cy_[0], 2), round(cy_[3] - cy_[1], 2), FP_STANDIN[r][0].split(":")[-1], "PASS")
    _fp["-"] = None
    for r in sorted(intent()):       # register every courtyard once, in a fixed order
        if r in PROVISIONAL:
            continue                 # round 7: after the loop, so that the derived size-class names of rounds 3 to 6 do not move
        try:
            _base_kind(r)
        except KeyError:
            continue
        _with_fp(r, _base_kind(r)[0])
    for r, v in PROVISIONAL.items():
        if v[0] in _fp:
            _fp[r] = _fp[v[0]]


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

# ---- Round 7 (30 Nov 2026): PROVISIONAL references. NOT in any intent file. They come from the PROPOSAL of state/calcs/two_pack_a.md section 6
# ("NOT APPLIED"; "the block owner numbers them") and exist here only so that the floorplan has their area and their nets. Each copies the part and
# the footprint of an existing reference (`like`). Every module that holds one lists it under `provisional` in its JSON; scripts/cluster_check.py
# prints them as PROVISIONAL and fails on any other reference that is in no intent file. The second battery-A input stage is not listed here: it is
# the SECOND INSTANCE of module b03_in (references + 20, nets renamed by the instance's `net_map`), flagged `provisional` on the instance.
TP6 = "state/calcs/two_pack_a.md section 6"
PROVISIONAL = {}      # round 20: emptied. Revision a3 (netlist 9fdb0a2) put the A2 NTC comparator into B01_charger.yaml (U102, C139, R144 to R158, C142 to C146, D108, D109) with its own values and references; R191 to R193, D141, D142 do not exist in it.
PROVISIONAL_R19 = {
    # ref: (like, part / value text, role, {pin: net}, source)
    "U102": ("U403", "TLV7022DDFR", "pack A2 temperature window comparator, open-drain outputs onto CHG_TS (H3)",
             {"1": "CHG_TS", "7": "CHG_TS", "2": "CHG_TS2", "5": "CHG_TS2", "3": "CHG_TS2_HI", "6": "CHG_TS2_LO", "8": "CHG_REGN", "4": "GND"},
             TP6 + " row 'add comparator (H3)': VCC = CHG_REGN, OUTA / OUTB -> CHG_TS, inputs CHG_TS2 / CHG_TS2_HI / CHG_TS2_LO. Pin NUMBERS from tlv7022.md section 2 (p.4): 1 OUTA, 2 INA-, 3 INA+, 4 VEE, 5 INB+, 6 INB-, 7 OUTB, 8 VCC; which input takes the signal is copied from U403 and is NOT solved in the calc"),
    "C139": ("C406", "0.1 uF (0402 as C406: size ASSUMED, the calc names none)", "U102 supply bypass", {"1": "CHG_REGN", "2": "GND"}, TP6 + " row 'add comparator (H3)'"),
    "R191": ("R119", "9.09k 1% 0603", "A2 divider, REGN to CHG_TS2 (as R119)", {"1": "CHG_REGN", "2": "CHG_TS2"}, TP6 + " row 'add A2 divider (H3)'"),
    "R192": ("R120", "226k 1% 0603", "A2 divider, CHG_TS2 to GND (as R120)", {"1": "CHG_TS2", "2": "GND"}, TP6 + " row 'add A2 divider (H3)'"),
    "R193": ("R119", "0.1 % 0603, value to be solved", "threshold string, REGN to CHG_TS2_HI", {"1": "CHG_REGN", "2": "CHG_TS2_HI"}, TP6 + " row 'add threshold string (H3)'"),
    "R144": ("R119", "0.1 % 0603, value to be solved", "threshold string, CHG_TS2_HI to CHG_TS2_LO", {"1": "CHG_TS2_HI", "2": "CHG_TS2_LO"}, TP6 + " row 'add threshold string (H3)'"),
    "R145": ("R119", "0.1 % 0603, value to be solved", "threshold string, CHG_TS2_LO to GND", {"1": "CHG_TS2_LO", "2": "GND"}, TP6 + " row 'add threshold string (H3)'"),
    # lead protection, both A NTC leads: "per lead: 2 series resistors, 1 clamp diode, to be designed with the NTC part". No references are given
    # in the calc: R146 to R149, D141, D142 are MY placeholders. Sizes: 0603 as R119, diode as D305 (SOD-123W): ASSUMED for area only.
    "R146": ("R119", "series resistor, to be designed", "lead A1 protection, TS wire (placeholder; node split of CHG_TS not designed)", {"1": "CHG_TS", "2": "CHG_TS"}, TP6 + " row 'add lead protection, both A NTC leads'"),
    "R147": ("R119", "series resistor, to be designed", "lead A1 protection, return wire (placeholder)", {"1": "GND", "2": "GND"}, TP6 + " row 'add lead protection'"),
    "D141": ("D305", "clamp diode, to be designed (SOD-123W assumed)", "lead A1 clamp", {"K": "CHG_TS", "A": "GND"}, TP6 + " row 'add lead protection'"),
    "R148": ("R119", "series resistor, to be designed", "lead A2 protection, TS wire: header side CHG_TS2_IN, divider side CHG_TS2", {"1": "CHG_TS2_IN", "2": "CHG_TS2"}, TP6 + " row 'add lead protection' / row 'add NTC header' (J102.1 = CHG_TS2_IN)"),
    "R149": ("R119", "series resistor, to be designed", "lead A2 protection, return wire (placeholder)", {"1": "GND", "2": "GND"}, TP6 + " row 'add lead protection'"),
    "D142": ("D305", "clamp diode, to be designed (SOD-123W assumed)", "lead A2 clamp", {"K": "CHG_TS2", "A": "GND"}, TP6 + " row 'add lead protection'"),
}      # round 7 to 19 table, kept as history only (not read)
# second instance of the battery-A input stage (module b03_in) and of the battery header (conn_battery): references + 20, nets renamed as the
# calc's table says (the first stage keeps today's intent names; the calc's rename of the first stage to BATA1_ / HUB1_ is NOT applied in the intent).
STAGE2 = dict(name="battery A2 input stage", ref_offset=20)      # round 19: in the netlist since V4 (B03_hub.yaml); its nets are read from the intent by the checker's instance rule


def intent():
    if not _intent:
        for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "B*.yaml"))):
            d = yaml.safe_load(open(f))
            for r, c in d["components"].items():
                c["_file"] = os.path.basename(f)
                _intent[r] = c
        for r, (like, part, role, pn, src) in PROVISIONAL.items():
            assert r not in _intent, "%s is in an intent file now: take it out of modlib.PROVISIONAL" % r
            c = dict(_intent[like])
            c.update(role=role, part=part, value=part, _file="PROVISIONAL", _provisional=dict(like=like, source=src))
            c.pop("dnp", None)
            _intent[r] = c
    return _intent


def kind_of(ref):
    """Return (kind, note): size class from the intent text, courtyard from state/footprints.json where the footprint exists."""
    _load_fp()
    k, note = _base_kind(ref)
    return _with_fp(ref, k), note


def _base_kind(ref):
    c = intent()[ref]
    if ref in PROVISIONAL:
        return _base_kind(PROVISIONAL[ref][0])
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
        rs = [self.rect(r) for r in self.parts] + [tuple(r) for r in getattr(self, "box_extra", [])]      # round 13: a module may count a declared lane (free copper, no parts) into its box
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
                ref=ref, part=str(p.get("part_override") or c.get("part") or c.get("value") or "")[:200], kind=p["kind"],   # part_override (round 10): a def may name a PROVISIONAL part where the module is not drawn on the netlist part (ui_usb J1801)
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


# =====================================================================================================
# Third round (30 Nov 2026, after CRITIC 2026-11-30_modules_and_layout_P): pads from the footprint FILES.
# Nothing below is typed in: every pad position is read from the .kicad_mod text named in state/footprints.json
# (project libraries, or KiCad's own library where that file names one). Parts with no footprint yet get the
# stand-in named in FP_STANDIN, each listed in the README.
# A footprint is never mirrored: the KiCad frame (x right, y down, seen from the part side) is turned into this
# library's frame (x right, y up, seen from the part side) by y -> -y, then ROTATED by base rotation + part rot.
# =====================================================================================================
KICAD_FP = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
LOCAL_FP = os.path.join(ROOT, "kicad", "dome-a-core", "libs")
FP_STANDIN = {  # ref -> (lib:name, why)
    "JP101": ("dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", "link = CSS2H-2512R-1L00F, same footprint as R501"),
    "JP1002": ("dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", "as JP101"),
    "JP302": ("dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", "as JP101"), "JP322": ("dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", "as JP101"),
    "JP401": ("dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", "as JP101"), "JP431": ("dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", "as JP101"),
    "JP103": ("dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", "as JP101"), "JP104": ("dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", "as JP101"),
    "JP701": ("dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", "as JP101"),
    "JP1203": ("Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", "2-pin 2.54 mm header as JP601 (footprints.json row JP601)"),
    "D106": ("Diode_SMD:D_SOD-323", "BAT54H as D1202"), "D109": ("Diode_SMD:D_SOD-323", "round 21: BAT54HT1G as D106"),
    "R1212": ("dome-a-local:R_Shunt_Vishay_WSL2512_0R005-0R0069", "WSLP2512 5 mohm = footprint of R101"),
    "D1201": ("Diode_SMD:D_SMA", "SS54"), "D1301": ("Diode_SMD:D_SMA", "SS54"), "D1302": ("Diode_SMD:D_SMA", "SS54"),
    "D1202": ("Diode_SMD:D_SOD-323", "BAT54H"), "D1203": ("Diode_SMD:D_SOD-323", "BAT54H"), "D1204": ("Diode_SMD:D_SMC", "5.0SMDJ36A"),
    "D1802": ("LED_SMD:LED_0603_1608Metric", "KT-0603R"),
    "C1403": ("Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D", "10TPB150ML D3L; footprint choice not in footprints.json"),
    "J401": ("Connector_Molex:Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal", "candidate named in footprints.json"),
    "J431": ("Connector_Molex:Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal", "candidate named in footprints.json"),
    "J1201": ("Connector_JST:JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal", "round 22: JST B2PS-VH (B12_starlink.yaml V6b; connectors.md section 12 row VH); was Molex 39-30-1020"),
    "JP1201": ("dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin", "round 20: one two-pad CSS2H-2512R-1L00F link, as JP101"),
    "J1001": ("Connector_Molex:Molex_Micro-Fit_3.0_43045-2000_2x10_P3.00mm_Horizontal", "round 21: 43045-2001 is the gold finish of 43045-2000 (UF3-RA p.1 chart)"),
    "U1005": ("Package_TO_SOT_SMD:SOT-23-5", "round 22: TPS70933DBVR, DBV 5-pin SOT-23 (tps709.md section 1, Figure 5-1 p.3)"),
    "U1201": ("Package_SO:Infineon_PG-TSDSO-14-22", "round 21: BTG7016A-1EPW PG-TSDSO-14 (btg7016a-1epw.md p.79); STAND-IN, land pattern p.80 not compared"),
}
# pads typed from a datasheet FILE of the repo because no footprint file exists (each flagged EST in the module JSON):
# (number, x, y, w, h, through-hole) in the footprint frame x right, y up, origin = courtyard centre
FP_SYNTH = {
    "TP2": ([("1", -2.54, 0, 2.6, 2.6, True), ("2", 2.54, 0, 2.6, 2.6, True)], "load pad pair: two plated holes at 5.08 mm, 2.6 mm pads (intent note of TP111 / TP1001 / TP1202)"),
    "LINK3": ([("1", -5.2, 0, 1.8, 3.4, False), ("2", 0, 0, 1.8, 3.4, False), ("3", 5.2, 0, 1.8, 3.4, False)], "three CSS2H pads in a row (css2h-2512k-2l00f.md section 9)"),
    "COINCLIP": ([("1", -10.5, 0, 1.8, 5.2, False), ("1", 10.5, 0, 1.8, 5.2, False), ("2", 0, 0, 17.0, 17.0, False)], "bat-hld-001.md section 1: tab pads 1.8 x 5.2 at 21.0 centres (+), dia 17.0 pad under the cell (-); the 17 mm disc is taken as its square"),
    "PTS526": ([("1", -3.15, 1.85, 0.7, 0.7, False), ("1", 3.15, 1.85, 0.7, 0.7, False), ("2", -3.15, -1.85, 0.7, 0.7, False), ("2", 3.15, -1.85, 0.7, 0.7, False)], "pts526.md section 1 / 9: 7.0 overall, 3.7 row pitch, 0.7 pads; which pads are common is to confirm on the page"),
    "USBC_V": ([("S", -4.0, 0, 0.9, 2.0, True), ("S", 4.0, 0, 0.9, 2.0, True)] + [("A%d" % (i + 1), -2.75 + 0.5 * i, 1.6, 0.3, 1.05, False) for i in range(12)],
               "connectors.md slot 8.2 (SHOU HAN TYPE-C 16P LTH6.8, vertical): body 8.94 x 3.16, 6.80 high, leads 1.05 long at 0.50 pitch in two rows, shell legs. Pad table NOT FOUND there: pad positions are a stand-in for area only, treated as a 9 x 7.5 mm part (task figure)"),
}
kind("USBC_V", 8.94, 3.16, 6.8, src="connectors.md slot 8.2: vertical USB-C, 8.94 x 3.16 body, 6.80 +/-0.15 high; treated as 9 x 7.5 mm with its leads and shell legs (coordinator, third round). PART CHANGE against the netlist (J1801 is the right-angle HRO part there)", flag="EST", cy=(9.0, 7.5))
FP_SYNTH["TP3"] = ([("1", -2.54, 0, 2.0, 2.0, False), ("2", 0, 0, 2.0, 2.0, False), ("3", 2.54, 0, 2.0, 2.0, False)], "TP703: three bare pads in a row on a 2.54 mm pitch (netlist value text); pad size 2.0 mm ASSUMED (round 19)")
kind("TP3", 7.08, 2.0, 0.0, (7.08, 2.0), "TP703: three bare solder pads in a row, 2.54 mm pitch (B07_always_on.yaml value text); pad 2.0 mm ASSUMED; courtyard = pads + 0.25", "EST")
FET_KINDS = ("TDSON8", "TDSON8FL", "SO8L", "DFN5x6", "TO277")
EDGE_CONN = ("MINIFIT", "MICROFIT")
_fpfile, _fpcache = {}, {}


def fp_name(ref):
    """lib:name of the footprint of `ref`, or None (then FP_SYNTH by kind, or no pads)."""
    if not _fpfile:
        for e in json.load(open(os.path.join(ROOT, "state", "footprints.json"))):
            n = (e.get("footprint") or "").strip()
            if re.match(r"^[\w.\-]+:[\w.\-]+$", n):
                for r in e["refs"]:
                    _fpfile[r] = n
        for r, o in FP_SAME_AS.items():
            if o in _fpfile:
                _fpfile[r] = _fpfile[o]
        for r, o in FP_STALE.items():
            if o in _fpfile:
                _fpfile[r] = _fpfile[o]
            else:
                _fpfile.pop(r, None)
        for r, (n, why) in FP_STANDIN.items():
            _fpfile[r] = n
    if ref in PROVISIONAL:
        return fp_name(PROVISIONAL[ref][0])
    if ref in _fpfile:
        return _fpfile[ref]
    b = _base_kind(ref)[0]
    return {"TP": "TestPoint:TestPoint_Pad_D1.5mm", "R0402": "Resistor_SMD:R_0402_1005Metric", "C0402": "Capacitor_SMD:C_0402_1005Metric",
            "R0603": "Resistor_SMD:R_0603_1608Metric", "C0603": "Capacitor_SMD:C_0603_1608Metric", "R0805": "Resistor_SMD:R_0805_2012Metric",
            "C0805": "Capacitor_SMD:C_0805_2012Metric"}.get(b)


def _sexp(txt):
    tok = re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+', txt)
    st, cur = [], []
    for t in tok:
        if t == "(":
            st.append(cur)
            cur = []
        elif t == ")":
            done, cur = cur, st.pop()
            cur.append(done)
        else:
            cur.append(t[1:-1] if t.startswith('"') else t)
    return cur[0]


def fp_read(name):
    """Pads and courtyard of a footprint file, in the KiCad frame turned y-up: {'pads': [(num, x, y, w, h, th)], 'cy': (x0, y0, x1, y1), 'file': path}."""
    if name in _fpcache:
        return _fpcache[name]
    lib, fp = name.split(":")
    path = os.path.join(LOCAL_FP, lib + ".pretty", fp + ".kicad_mod")
    if not os.path.exists(path):
        path = os.path.join(KICAD_FP, lib + ".pretty", fp + ".kicad_mod")
    t = _sexp(open(path).read())
    pads, xs, ys = [], [], []

    def get(node, key):
        for c in node:
            if isinstance(c, list) and c and c[0] == key:
                return c
        return None
    for n in t:
        if not isinstance(n, list) or not n:
            continue
        if n[0] == "pad":
            at, size = get(n, "at"), get(n, "size")
            lay = " ".join(get(n, "layers")[1:]) if get(n, "layers") else ""
            if n[2] == "np_thru_hole" or ("Cu" not in lay):
                if n[2] != "np_thru_hole":
                    continue
            x, y = float(at[1]), -float(at[2])
            rot = float(at[3]) if len(at) > 3 else 0.0
            w, h = float(size[1]), float(size[2])
            if int(round(rot)) % 180 == 90:
                w, h = h, w
            prim = get(n, "primitives")
            if n[3] == "custom" and prim:   # custom copper: bounding box of the anchor and every primitive point (pad frame, turned by the pad angle)
                px, py = [-w / 2, w / 2], [-h / 2, h / 2]
                def walk(q):
                    for c in q:
                        if isinstance(c, list):
                            if c and c[0] == "xy":
                                ax, ay = _rot(float(c[1]), -float(c[2]), int(round(rot)) % 360)
                                px.append(ax)
                                py.append(ay)
                            else:
                                walk(c)
                walk(prim)
                x, y = x + (min(px) + max(px)) / 2, y + (min(py) + max(py)) / 2
                w, h = max(px) - min(px), max(py) - min(py)
            pads.append((n[1], x, y, w, h, n[2] in ("thru_hole", "np_thru_hole")))
        elif n[0] in ("fp_line", "fp_rect", "fp_poly", "fp_circle") and get(n, "layer") and get(n, "layer")[1] == "F.CrtYd":
            if n[0] == "fp_circle":
                c, e = get(n, "center"), get(n, "end")
                rad = ((float(c[1]) - float(e[1])) ** 2 + (float(c[2]) - float(e[2])) ** 2) ** 0.5
                xs += [float(c[1]) - rad, float(c[1]) + rad]
                ys += [-float(c[2]) - rad, -float(c[2]) + rad]
                continue
            for key in ("start", "end"):
                c = get(n, key)
                if c:
                    xs.append(float(c[1]))
                    ys.append(-float(c[2]))
            pts = get(n, "pts")
            if pts:
                for c in pts[1:]:
                    if isinstance(c, list) and c[0] == "xy":
                        xs.append(float(c[1]))
                        ys.append(-float(c[2]))
    if not xs:   # no courtyard in the file: pad extent + 0.25
        xs = [p[1] - p[3] / 2 - CLR for p in pads] + [p[1] + p[3] / 2 + CLR for p in pads]
        ys = [p[2] - p[4] / 2 - CLR for p in pads] + [p[2] + p[4] / 2 + CLR for p in pads]
    _fpcache[name] = dict(pads=pads, cy=(min(xs), min(ys), max(xs), max(ys)), file=os.path.relpath(path, ROOT) if path.startswith(ROOT) else path)
    return _fpcache[name]


def _rot(x, y, r):
    r %= 360
    return {0: (x, y), 90: (-y, x), 180: (-x, -y), 270: (y, -x)}[r]


_PINMAP = {  # logical pin names of the intent -> pad numbers of the footprint FILE, per size class.
    # FETs: pad numbering of the three FET footprint files read as text (S = 1..3, G = 4, D = 5.. / tab); checked in pads_of() by pad size:
    # the drain is the largest pad, the gate the lone small pad on the source side.
}
_base_rot = {}


def base_rot(k, name):
    """Rotation that brings the footprint file into this library's rot-0 convention for size class k (see the comments at KINDS):
    ICs pin 1 upper left / pins down the W side; FETs drain E; edge connectors mating face S (pads N); two-pad parts pad 1 W."""
    key = (k, name)
    if key in _base_rot:
        return _base_rot[key]
    f = fp_read(name)
    d = K[k]
    base = k.split("#")[0]
    c = f["cy"]
    ccx, ccy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
    fw, fl = c[2] - c[0], c[3] - c[1]
    cands = []
    for r in (0, 90, 180, 270):
        w, l = (fw, fl) if r % 180 == 0 else (fl, fw)
        if abs(w - d["cw"]) < 0.06 and abs(l - d["cl"]) < 0.06:
            cands.append(r)
    if not cands:
        # the size class holds another courtyard than the file: the FILE wins (longer side along the class's longer side)
        cands = [r for r in (0, 90, 180, 270) if (((fw, fl) if r % 180 == 0 else (fl, fw))[0] >= ((fw, fl) if r % 180 == 0 else (fl, fw))[1]) == (d["cw"] >= d["cl"])] or [0, 90, 180, 270]
    cu = [p for p in f["pads"] if p[0] not in ("", "MP")]

    def score(r):
        pp = [(p[0],) + _rot(p[1] - ccx, p[2] - ccy, r) + (p[3] * p[4],) for p in cu]
        if base in FET_KINDS:
            dr = [q for q in pp if q[0].isdigit() and int(q[0]) >= (3 if base == "TO277" else 5)]
            return (-sum(q[1] for q in dr) / len(dr), 0)
        if base.startswith(EDGE_CONN):
            th = [q for q in pp]
            return (-sum(q[2] for q in th) / len(th), 0)
        one = [q for q in pp if q[0] in ("1", "A1")]
        if not one:
            return (0, 0)
        return (round(min(q[1] for q in one), 3), -round(max(q[2] for q in one), 3))
    r = min(cands, key=score)
    _base_rot[key] = r
    return r


def pads_of(ref, k=None):
    """Pads of `ref` at part rot 0 in this library's frame, origin = courtyard centre: [(number, x, y, w, h, th)], courtyard (w, l), source text, flag."""
    if k is None:
        k = kind_of(ref)[0]
    base = k.split("#")[0]
    if base in FP_SYNTH:
        return FP_SYNTH[base][0], (K[k]["cw"], K[k]["cl"]), "typed from " + FP_SYNTH[base][1], "EST"
    name = fp_name(ref)
    if not name:
        return [], (K[k]["cw"], K[k]["cl"]), "no footprint", "NONE"
    f = fp_read(name)
    r = base_rot(k, name)
    c = f["cy"]
    ccx, ccy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
    out = []
    for p in f["pads"]:
        x, y = _rot(p[1] - ccx, p[2] - ccy, r)
        w, h = (p[3], p[4]) if r % 180 == 0 else (p[4], p[3])
        out.append((p[0], round(x, 3), round(y, 3), w, h, p[5]))
    fw, fl = (c[2] - c[0], c[3] - c[1]) if r % 180 == 0 else (c[3] - c[1], c[2] - c[0])
    return out, (round(fw, 2), round(fl, 2)), "%s (%s), turned %d" % (name, f["file"], r), ("STANDIN" if ref in FP_STANDIN else "")


_netof = {}


def nets():
    """(ref, intent pin name) -> net, from state/intent/B*.yaml."""
    if not _netof:
        for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "B*.yaml"))):
            d = yaml.safe_load(open(f))
            for n, v in (d.get("nets") or {}).items():
                for p in (v or {}).get("pins", []):
                    r, pin = str(p).split(".", 1)
                    _netof[(r, pin)] = n
        for r, v in PROVISIONAL.items():
            for pin, n in v[3].items():
                _netof[(r, pin)] = n
    return _netof


def pad_nets(ref, pads):
    """Net of each pad: intent pin names are datasheet numbers for ICs and connectors; discretes use D/G/S, A/K, P/N, 1/2."""
    N = nets()
    mine = {pin: n for (r, pin), n in N.items() if r == ref}
    nums = [p[0] for p in pads]
    out = []
    if not mine:
        return [None] * len(pads)
    if set(mine) <= set(nums):
        return [mine.get(p[0]) for p in pads]
    base = _base_kind(ref)[0]
    if set(mine) <= {"D", "G", "S"}:
        if base.startswith("SOT23"):   # nx138bk.md / 2n7002.md / bss84l.md pin tables: 1 gate, 2 source, 3 drain
            m = {"1": "G", "2": "S", "3": "D"}
        else:                          # state/footprints.md rows of the four power-FET footprints: pads 1 to 3 source, 4 gate, 5 and up drain
            m = {"1": "S", "2": "S", "3": "S", "4": "G"}
        return [mine.get(m.get(p[0], "D")) if p[0] not in ("", "MP") else None for p in pads]
    if set(mine) <= {"B", "E", "C"}:   # mmbt3904l.md pin table: 1 base, 2 emitter, 3 collector
        return [mine.get({"1": "B", "2": "E", "3": "C"}.get(p[0])) for p in pads]
    if set(mine) <= {"A", "K"} and base.startswith("SOT23"):   # bas21.md pin table: 1 anode, 2 n.c., 3 cathode
        return [mine.get({"1": "A", "3": "K"}.get(p[0])) for p in pads]
    if set(mine) <= {"A", "K"} and base == "TO277":   # fsv12100v.md / KiCad TO-277A: pads 1, 2 anode, pad 3 (tab) cathode
        return [mine.get({"1": "A", "2": "A", "3": "K"}.get(p[0])) for p in pads]
    two = {"A": "2", "K": "1", "P": "1", "N": "2"}   # KiCad diode / LED footprints: pad 1 = cathode; polarised capacitors: pad 1 = +
    return [mine.get(p[0]) or next((n for pin, n in mine.items() if two.get(pin) == p[0]), None) for p in pads]


_build0 = Module.build


def _build(self):
    out = _build0(self)
    bx = min([self.rect(r)[0] for r in self.parts] + [r[0] for r in getattr(self, "box_extra", [])])
    by = min([self.rect(r)[1] for r in self.parts] + [r[1] for r in getattr(self, "box_extra", [])])
    for p in out["parts"]:
        pads, cy, src, flag = pads_of(p["ref"], p["kind"])
        pn = pad_nets(p["ref"], pads)
        lst = []
        for (num, x, y, w, h, th), net in zip(pads, pn):
            rx, ry = _rot(x, y, p["rot"])
            ww, hh = (w, h) if p["rot"] % 180 == 0 else (h, w)
            lst.append(dict(n=num, net=net, x=round(p["x"] + rx, 3), y=round(p["y"] + ry, 3), w=round(ww, 3), h=round(hh, 3), th=th))
        p["pads"] = lst
        p["pad_source"] = src
        p["pad_flag"] = flag
    out["extra_checks"] = dict(gate_paths=getattr(self, "gates", []), boot_paths=getattr(self, "boots", []), kelvin=getattr(self, "kelv", []),
                               lid_blocks=getattr(self, "lids", []), far_from=getattr(self, "fars", []))
    for kv in out["extra_checks"]["kelvin"] + out["extra_checks"]["lid_blocks"]:
        for key in ("route", "rect"):
            if key in kv and not kv.get("_shifted"):
                kv[key] = [[round(q[0] - bx, 3), round(q[1] - by, 3)] for q in kv[key]]
                kv["_shifted"] = True
    out["handedness"] = "as drawn; may be ROTATED in 90 degree steps, never mirrored (CRITIC 2026-11-30 C1)"
    prov = [dict(ref=p["ref"], like=PROVISIONAL[p["ref"]][0], part=PROVISIONAL[p["ref"]][1], source=PROVISIONAL[p["ref"]][4]) for p in out["parts"] if p["ref"] in PROVISIONAL]
    if prov:
        out["provisional"] = prov
    with open(os.path.join(MOD_DIR, self.name + ".json"), "w") as f:
        json.dump(out, f, indent=1)
    return out


Module.build = _build


def _gate(self, ic, pin, res, fet, max_detour=3.0):
    """Gate-drive path IC pin -> gate resistor -> FET gate pad: the resistor must lie on the straight line (detour limit is my figure)."""
    self.__dict__.setdefault("gates", []).append(dict(ic=ic, pin=str(pin), res=res, fet=fet, max_detour_mm=max_detour))


def _boot(self, ic, pin, res, cap, max_mm=4.0):
    """Bootstrap: IC pin -> series resistor -> capacitor; the resistor between the pin and the capacitor (limit is my figure)."""
    self.__dict__.setdefault("boots", []).append(dict(ic=ic, pin=str(pin), res=res, cap=cap, max_mm=max_mm))


def _kelvin(self, name, shunt, route, away_from, width=0.8, min_mm=2.0):
    """Kelvin pair: a route (polyline, module frame before the final shift) `width` wide for the two traces, which must cross no pad of another net
    and stay `min_mm` from every pad of the nets in `away_from` (switch nodes). Width and distance are my figures."""
    self.__dict__.setdefault("kelv", []).append(dict(name=name, shunt=shunt, route=[list(q) for q in route], away_from=away_from, width=width, min_mm=min_mm))


def _lid(self, name, x0, y0, x1, y1, fets, max_h=1.2):
    """Lid block of state/calcs/thermal.md section 5: 15 x 20 mm, nothing taller than max_h inside it, the named FETs inside it."""
    self.__dict__.setdefault("lids", []).append(dict(name=name, rect=[[x0, y0], [x1, y1]], fets=fets, max_h=max_h))


def _far(self, ref, nets_, min_mm, why=""):
    """A part (test pad, sense part) that must keep `min_mm` (my figure unless `why` names a file) pad to pad from every pad of the nets named."""
    self.__dict__.setdefault("fars", []).append(dict(ref=ref, nets=nets_, min_mm=min_mm, why=why))


Module.gate, Module.boot, Module.kelvin, Module.lid, Module.far = _gate, _boot, _kelvin, _lid, _far


def pad_at(m, ref, pin_or_net):
    """Position of a pad of a part ALREADY placed in Module m (frame before the final shift): by intent pin name / pad number, or by net name."""
    p = m.parts[ref]
    pads, cy, src, flag = pads_of(ref, p["kind"])
    pn = pad_nets(ref, pads)
    N = nets()
    want = N.get((ref, str(pin_or_net)), pin_or_net)
    best = [(q, n) for q, n in zip(pads, pn) if q[0] == str(pin_or_net)] or [(q, n) for q, n in zip(pads, pn) if n == want]
    if not best:
        raise KeyError("%s has no pad %s" % (ref, pin_or_net))
    xs = [_rot(q[1], q[2], p["rot"]) for q, n in best]
    return (p["x"] + sum(x for x, y in xs) / len(xs), p["y"] + sum(y for x, y in xs) / len(xs))


def _block(self, name, x0, y0, x1, y1):
    """Reserve a lane (Kelvin route, gate lane) so that later fill() calls keep out of it. Removed again by unblock()."""
    K["_" + name] = dict(w=0, l=0, h=0, cw=round(x1 - x0, 3), cl=round(y1 - y0, 3), src="lane", flag="", cw0=0, cl0=0, src0="")
    self.parts["_" + name] = dict(kind="_" + name, x=(x0 + x1) / 2, y=(y0 + y1) / 2, rot=0, why="", note="")


def _unblock(self):
    for n in [n for n in self.parts if n.startswith("_")]:
        del self.parts[n]


def _pad_to(self, ref, pin, xy, rot=0, why="", k=None):
    """Place `ref` at rotation `rot` so that its pad `pin` (intent pin name or net) lies at xy."""
    kk = k or kind_of(ref)[0]
    pads, cy, src, flag = pads_of(ref, kk)
    pn = pad_nets(ref, pads)
    want = nets().get((ref, str(pin)), pin)
    sel = [q for q, n in zip(pads, pn) if q[0] == str(pin)] or [q for q, n in zip(pads, pn) if n == want]
    ox, oy = _rot(sum(q[1] for q in sel) / len(sel), sum(q[2] for q in sel) / len(sel), rot)
    return self.at(ref, xy[0] - ox, xy[1] - oy, rot, why, k)


Module.lane, Module.unblock, Module.pad_to = _block, _unblock, _pad_to


def _hug(self, cap, ic, pin, why="", slide=(0, 0.4, -0.4, 0.8, -0.8, 1.2, -1.2, 1.6, -1.6, 2.0, -2.0, 2.6, -2.6), rots=None):
    """Place a two-pad capacitor against the courtyard edge of `ic` nearest to pad `pin`, with the capacitor pad that is on the pin's net
    as close to the pin as the courtyards allow; slides along the edge until it overlaps nothing. Pad positions from the footprint files."""
    px, py = pad_at(self, ic, pin)
    net = None
    p = self.parts[ic]
    pads, cy, src, flag = pads_of(ic, p["kind"])
    for q, n in zip(pads, pad_nets(ic, pads)):
        if q[0] == str(pin):
            net = n
    r = self.rect(ic)
    side = min((("W", px - r[0]), ("E", r[2] - px), ("S", py - r[1]), ("N", r[3] - py)), key=lambda t: t[1])[0]
    k = kind_of(cap)[0]
    cpads, ccy, _, _ = pads_of(cap, k)
    cn = pad_nets(cap, cpads)
    best = None
    for rot in (rots or (0, 90, 180, 270)):
        w, l = self._dims(k, rot)
        mine = [_rot(q[1], q[2], rot) for q, n in zip(cpads, cn) if n == net]
        if not mine:
            raise KeyError("%s has no pad on %s (pin %s of %s)" % (cap, net, pin, ic))
        ox, oy = mine[0]
        for s in slide:
            if side in "WE":
                x = r[0] - w / 2 if side == "W" else r[2] + w / 2
                y = py - oy + s
            else:
                y = r[1] - l / 2 if side == "S" else r[3] + l / 2
                x = px - ox + s
            rc = (x - w / 2, y - l / 2, x + w / 2, y + l / 2)
            if any(min(rc[2], q[2]) - max(rc[0], q[0]) > 2e-3 and min(rc[3], q[3]) - max(rc[1], q[1]) > 2e-3 for q in (self.rect(o) for o in self.parts)):
                continue
            d = ((x + ox - px) ** 2 + (y + oy - py) ** 2) ** 0.5
            if best is None or d < best[0] - 1e-6:
                best = (d, x, y, rot)
    if best is None:   # the edge is full: nearest free place to the pin (both rotations tried at 0 / 90 / 180 / 270 by pad distance)
        cands = []
        for rot in (0, 90, 180, 270):
            w, l = self._dims(k, rot)
            ox, oy = [_rot(q[1], q[2], rot) for q, n in zip(cpads, cn) if n == net][0]
            rs = [self.rect(o) for o in self.parts]
            xs = {q[2] for q in rs} | {q[0] - w for q in rs}
            ys = {q[3] for q in rs} | {q[1] - l for q in rs}
            for x0 in xs:
                for y0 in ys:
                    if abs(x0 - px) > 8 or abs(y0 - py) > 8:
                        continue
                    rc = (x0, y0, x0 + w, y0 + l)
                    if any(min(rc[2], q[2]) - max(rc[0], q[0]) > 2e-3 and min(rc[3], q[3]) - max(rc[1], q[1]) > 2e-3 for q in rs):
                        continue
                    cands.append((((x0 + w / 2 + ox - px) ** 2 + (y0 + l / 2 + oy - py) ** 2) ** 0.5, x0 + w / 2, y0 + l / 2, rot))
        if not cands:
            raise ValueError("%s: no free place for %s at %s pin %s" % (self.name, cap, ic, pin))
        best = min(cands)
    return self.at(cap, best[1], best[2], best[3], why)


Module.hug = _hug
PORT_PAD_MIN = 1.5      # mm2, MY figure: pad copper that counts as a power pad when a port is set (fourth round)
REF_KIND["J1801"] = "USBC_V"   # third round: vertical service USB-C used with the lid off (coordinator); a PART CHANGE against the netlist


_build1 = Module.build


def _build2(self):
    """Third round: a power port is moved onto the box edge beside the nearest PAD of its net (CRITIC 3c / M14: ports must be where the net is)."""
    out = _build1(self)
    bb = out["bounding_box"]
    netn = {q["net"] for p in out["parts"] for q in p["pads"] if q["net"]}
    for pt in out["ports"]:
        if not pt.get("current_A"):
            continue
        tok = pt.get("nets") or [t for t in re.findall(r"[+\w]+", pt["net"]) if t in netn][:1]
        if not tok:
            continue
        pads = [q for p in out["parts"] for q in p["pads"] if q["net"] == tok[0]]
        # Fourth round: a power port may only stand at a POWER pad of its net (pad copper of PORT_PAD_MIN mm2 or more, my figure), where one exists:
        # the third round let a port jump to the pad of a test point or a small diode on the same net (hub BAT_BANK), which is not where the current is.
        big = [q for q in pads if q["w"] * q["h"] >= PORT_PAD_MIN - 1e-9]
        pads = big or pads
        def edge(q):
            c = [("W", q["x"] - q["w"] / 2, (0.0, q["y"])), ("E", bb["w"] - q["x"] - q["w"] / 2, (bb["w"], q["y"])),
                 ("S", q["y"] - q["h"] / 2, (q["x"], 0.0)), ("N", bb["h"] - q["y"] - q["h"] / 2, (q["x"], bb["h"]))]
            same = [t for t in c if t[0] == pt["side_of_box"]]
            best = min(c, key=lambda t: t[1])
            return same[0] if same and same[0][1] <= 3.0 else best
        cand = sorted(((edge(q)[1] > 3.0, ((q["x"] - pt["x"]) ** 2 + (q["y"] - pt["y"]) ** 2) ** 0.5, edge(q), q) for q in pads), key=lambda t: (t[0], t[1]))
        if cand:
            far, d, (side, de, xy), q = cand[0]
            if far:
                # no power pad of the net within 3 mm of the box edge: the port is the PAD itself. Ground goes down to the inner-1 plane by a via field
                # at the pad; any other net needs a free LANE from the pad to the box edge, which scripts/cluster_check.py tests against the courtyards.
                wl = pt.get("min_copper_mm") or 1.0
                if tok[0] == "GND":
                    pt["entry"] = "via field to the inner-1 ground plane at the pad"
                else:
                    # the lane starts at the pad's own edge (not its centre) and runs to the box edge
                    if side == "W":
                        lane = [0.0, q["y"] - wl / 2, q["x"] - q["w"] / 2, q["y"] + wl / 2]
                    elif side == "E":
                        lane = [q["x"] + q["w"] / 2, q["y"] - wl / 2, bb["w"], q["y"] + wl / 2]
                    elif side == "S":
                        lane = [q["x"] - wl / 2, 0.0, q["x"] + wl / 2, q["y"] - q["h"] / 2]
                    else:
                        lane = [q["x"] - wl / 2, q["y"] + q["h"] / 2, q["x"] + wl / 2, bb["h"]]
                    pt["lane"] = [round(v, 2) for v in lane]
                    pt["entry"] = "lane %.1f mm wide from the %s edge to the pad" % (wl, side)
                pt["note"] = (pt.get("note") or "") + " [fourth round: no power pad of %s within 3 mm of the box edge; port set AT the pad, %.1f mm inside (%s); it was stated at (%.1f, %.1f)]" % (tok[0], de, pt["entry"], pt["x"], pt["y"])
                pt["x"], pt["y"], pt["side_of_box"] = round(q["x"], 2), round(q["y"], 2), "inside (" + side + ")"
            elif (abs(xy[0] - pt["x"]) + abs(xy[1] - pt["y"])) > 0.01:
                pt["note"] = (pt.get("note") or "") + " [third round: port set on the box edge at the nearest %s pad, %.1f mm inside; it was stated at (%.1f, %.1f)]" % (tok[0], max(de, 0), pt["x"], pt["y"])
                pt["x"], pt["y"], pt["side_of_box"] = round(xy[0], 2), round(xy[1], 2), side
    with open(os.path.join(MOD_DIR, self.name + ".json"), "w") as f:
        json.dump(out, f, indent=1)
    return out


Module.build = _build2


def tp_near(m, pairs, why="test pad (V6d: a labelled test point on every rail and EN line, ground truth 16.3)"):
    """Round 22: test pads the netlist added while the floorplan was being made (V6d, working tree). Each (tp, near_ref) whose tp is in the intent and not yet
    placed goes into the free space of the module's box, as near near_ref as it can; if the box is full, the box is grown 1 mm at a time on its four sides
    in turn (at most 4 mm) until it fits."""
    I = intent()
    for tp, near in pairs:
        if tp not in I or tp in m.parts:
            continue
        rs = [m.rect(r) for r in m.parts] + [tuple(r) for r in getattr(m, "box_extra", [])]
        bx = (min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs))
        nr = m.rect(near) if near in m.parts else bx
        pt = ((nr[0] + nr[2]) / 2, (nr[1] + nr[3]) / 2)
        done = False
        for g_ in range(0, 5):
            for side in ((0, 0, 0, 0),) if g_ == 0 else ((0, -g_, 0, 0), (0, 0, 0, g_), (-g_, 0, 0, 0), (0, 0, g_, 0)):
                box = (bx[0] + side[0], bx[1] + side[1], bx[2] + side[2], bx[3] + side[3])
                try:
                    m.fill([tp], box, why, None, pt)
                    done = True
                    break
                except ValueError:
                    continue
            if done:
                break
        if not done:
            raise ValueError("%s: no place for %s" % (m.name, tp))
