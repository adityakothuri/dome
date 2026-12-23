# Soft-termination (flex-mitigating) MLCCs for the battery-connected nets

Written 3 Dec 2026 for fix 2 of `state/CRITIC/2026-12-03_plan_freeze.md` (H2). Netlist V6g. Nothing here is from memory: every
rating line is the maker's page or the LCSC / JLC listing read through Copper `parts_get` / `parts_search` on 3 Dec 2026.

## 1. Why (the review's sources, not re-read here)
- TDK, "Flex Crack Countermeasures": a flexure crack can become a short, "heating or ignition"; humidity speeds the step from an open crack to a short; countermeasures for battery lines are soft termination and serial / open-mode designs (critic H2, sources list).
- KEMET, "Technical Overview of Flex Mitigation Solutions": same (critic H2).

## 2. The maker's statement used: Murata GCJ series
File: `refs/datasheets/mlcc_soft/murata_GCJ_series.pdf` (Murata web page "GCJ Series | Lineup | Murata Manufacturing Co., Ltd.", printed 24 Mar 2026, 4 pages;
fetched 3 Dec 2026 from a mirror, extranet.mandieselturbo.com/electronics/datasheets/muRata/GCJxx_series/GCJ.pdf, because murata.com and the LCSC PDF links
returned HTML to curl). Read with pdftotext.
- p.1, title: "GCJ Series / Soft Termination Chip Multilayer Ceramic Capacitors for Automotive Powertrain/Safety Equipment".
- p.1: "Cracking caused by flexing stress after board mounting is minimized due to resin external electrodes!"
- p.1, Features 1: "The resin external electrodes suppress cracks by board deflection. Cracking of the ceramic element is suppressed by the resin of the external electrodes, which releases the stress."
- p.1, note: "Cracks may occur in the capacitor body if excessive stress beyond the 'guaranteed range of board bending strength' provided in the specifications is applied. Capacitors with cracks in them may cause a drop in insulation resistance, which could lead to a short circuit." (so placement still matters: section 5).
- p.2, Specifications: "Main applications: Battery Lines and Powertrains for automotive"; AEC-Q200 / VW80808 (100 V or less).
- p.3, p.4 lineup chart (high dielectric constant type): 1.6 x 0.8 mm: 100 V 1,000 pF to 0.1 uF; 50 V 1,000 pF to 1 uF. 3.2 x 2.5 mm: 100 V 2.2 uF. No size smaller than 1.6 x 0.8 mm appears (no 0402). The 3.2 x 1.6 mm 50 V row is cut off in the print; no 10 uF 50 V 3.2 x 1.6 mm part was found at LCSC (section 4).
- The part-number series prefix (GCJ188 = 1.6 x 0.8 mm, GCJ32 = 3.2 x 2.5 mm) is read from the LCSC listing's package field for each part below, not decoded from memory.
- NOT ON FILE: the per-part "Detailed Specification Sheet" (board bending strength figure). LCSC's PDF links answered curl with HTML.

## 3. Parts chosen (same capacitance, voltage, dielectric and size as the part they replace; JLC assembly stock 3 Dec 2026)
| Murata part | LCSC | LCSC / JLC listing (Copper parts_get) | JLC stock | Replaces on |
|---|---|---|---|---|
| GCJ188R71H104KA12D | C161115 | "100nF 50V X7R ±10% 0603", Extended | 23,022 | C310, C311, C330, C331, C414, C415, C444, C445, C602, C1202, C1203 |
| GCJ188R71H224KA01D | C354388 | "220nF 50V X7R ±10% 0603", Extended | 4,800 | C601 |
| GCJ188R71H223KA01D | C161116 | "22nF 50V X7R ±10% 0603", Extended | 12,015 | C1201 |
| GCJ188R72A104KA01D | C161117 | "100V 100nF X7R ±10% 0603", Extended | 57,526 | C112, C114, C126 |
| GCJ32DR72A225KA01L | C388903 | "100V 2.2uF X7R ±10% 1210", Extended | 697 | C136 (not fitted footprint) |

Each is a Murata GCJ part (section 2: soft termination) at JLC with at least 500 in stock (ground truth 16.1). Cost: five Extended parts, about 3 USD setup each at JLC (listing `setup_fee_usd`).
Alternative on file, not used: KEMET C0603X104K5RACTU (C77381, 3,928; KEMET's "X" flexible-termination code is NOT backed by a KEMET page on file, so not chosen).

## 4. OPEN: no soft-termination part with JLC stock for these values (kept as they are)
Searched 3 Dec 2026 (Copper parts_search, LCSC provider): Murata GCJ188 / GCJ21 / GCJ31 / GCJ32 / GCJ155 and GRJ188 / GRJ31 families; KEMET C0402X / C0603X / C0805X / C1206X / C1210X;
TDK CNA / CNC (soft termination, Digi-Key lists CNC5L1X7R1H106K160AE) by part number: not at JLC; AVX FlexiTerm codes: not found; Samsung "VPN" parts are automotive, but
Samsung's own pages for CL10B474KB8VPN and CL31B106KAHVPN do not say soft termination (read 3 Dec 2026), so not used.

| Value (as in the netlist) | Refs | Best candidate found and why it is not taken |
|---|---|---|
| 10 uF 50 V X7R 1206 | C122, C123, C124, C125, C503, C504, C505, C506, C1007, C1008, C1009, C1015, C1016 (13) | none in 1206 at 50 V. GCJ32EC71H106KA01K (C2167917, 3,906): 1210 and X7S, a footprint and dielectric change (16.1 asks X7R / X5R). TDK CNC5L1X7R1H106K160AE (Digi-Key): not at JLC, consign |
| 4.7 uF 100 V X7S 1210 | C108, C109, C110, C111, C1209 (5) | GCJ32DC72A475KE01L (C437430): 18 in stock, under 500 |
| 0.47 uF 50 V X7R 0603 | C306, C307, C308, C326, C327, C328, C410, C411, C412, C440, C441, C442 (12) | in Murata's lineup (p.3: 50 V up to 1 uF in 1.6 x 0.8), not at JLC |
| 1 uF 50 V X5R 0603 | C309, C329, C413, C443 (4) | as above |
| 1 uF 100 V X7R 0805 | C113 (1) | GCJ21BC72A105KE02L (C524548, 4,918): X7S, not X7R |
| 0.1 uF 50 V X7R 0402 | C1010 (1) | GCJ has no 0402 (p.3) |

36 fitted capacitors stay standard termination. The 13 bulk 10 uF parts on BAT_BANK, CHG_OUT and VLOAD are the ones the review named first: **H2 is NOT closed by this change.**
Owner choices, each a change the brief did not allow me to make alone: (a) 1210 X7S GCJ32EC71H106KA01K in place of the 1206 bulk (footprint + dielectric), (b) consign TDK CNC parts, (c) series pairs (new parts).

## 5. Placement rule given to every capacitor in scope (PROPOSED distances; no maker figure on file)
Each in-scope capacitor carries a `placement` field in its block file:
- at least 5 mm from any screw-post pad edge and from the board edge;
- not beside or under a Mini-Fit, JST VH or fuse-holder body: at least 3 mm from the body outline;
- long side parallel to the nearest board edge or bend line.
The 5 mm / 3 mm figures are ASSUMED (the TDK / KEMET notes give the mechanism, not a number on file); the floorplan checker owns them at placement.

## 6. Scope (what "battery-connected" means here)
A ceramic capacitor with a pin on one of the nets in `rules.yaml` `flex_caps.nets` (the battery bank and load bus, the pack nodes and leads, the charger rail and
outputs, the PV input after the fuse, the Starlink feed and output). Not in scope: capacitors whose battery-side pin is behind a series resistor (CHG_ACP / ACN,
CHG_SRP / SRN, CHG_INP / INN filters, the snubbers, SL_DAMP), and the charger's internal supplies and switch-node bootstraps (CHG_REGN, CHG_DRV_SUP, BTST).
Rule R26 (`scripts/intent_rules.py`) checks the list.
