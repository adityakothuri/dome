# Parts sourcing D-046 (4 Dec 2026)

Date of every stock figure: **2026-12-04**. Stock = **JLC assembly stock** (not LCSC retail), read live through Copper `parts_get` / `parts_search`
and the JLC parts-search API (`jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList`, exact-MPN matches only).
Ground truth 16.1: >= 500 in stock, -40..+85 C or wider, ceramics X7R / X5R (C0G where the netlist asks C0G), anti-sulfur (AS) resistors in sense,
feedback, threshold and divider paths. Nothing here edits the intent; these are PROPOSALS for capture. Machine-readable copy: `parts_d046.yaml`.

## 0. Anti-sulfur claims: where each one comes from (no LCSC listing title says "anti-sulfur"; every claim is the maker's datasheet)
| Tag | Family | Maker statement (quoted) | File, page |
|---|---|---|---|
| AF | Yageo AF thick film | title "ANTI-SULFURATED CHIP RESISTORS"; features "AEC-Q200 qualified", "Superior resistance against sulfur containing atmosphere"; FOS test ASTM-B-809 (p.8); -55 to +155 C (p.6) | `refs/datasheets/yageo_af_antisulfur.pdf` (V.5, 17 Sep 2019; Farnell mirror 3046028.pdf), p.1, p.2 |
| RCA | Vishay RCA e3 thick film | "Sulfur Resistant Thick Film Chip Resistors"; "Superior resistance against sulfur containing atmosphere, according to ASTM B809-95 and ANSI/EIA-977"; "AEC-Q200 qualified"; -55 to +155 C | `refs/datasheets/vishay_rca_e3.pdf` (doc 20037, rev 07-May-2025), p.1 |
| RK | KOA RK73H-RT thick film | "flat chip resistors (anti-sulfuration)"; "Excellent anti-sulfuration characteristic due to using high sulfuration-proof inner top electrode material"; "AEC-Q200 Qualified"; ordering code "R: Anti-Sulfur" (RK73H**1E/1J R** T...) | `refs/datasheets/koa_rk73-rt.pdf` (catalog p.69-72, 1/04/24), p.1; sulfuration test p.4 |
| TNPW | Vishay TNPW e3 thin film | "Superior sulfur resistance verified according to ASTM B 809 and ANSI/EIA-977"; "AEC-Q200 qualified"; sulfur test table p.6 | `refs/datasheets/vishay_tnpw_e3.pdf` (doc 28758, rev 10-Apr-2026), p.1 |
| ERJUP | Panasonic ERJ-UP | "Anti-Sulfurated Thick Film Chip Resistors (Anti-Surge Type)"; "High resistance to sulfurization achieved by adopting Anti-Sulfurated electrode material"; "AEC-Q200 compliant"; -55 to +155 C | `refs/datasheets/panasonic_erj-up.pdf`, p.1 |
| ERJU | Panasonic ERJ-S / ERJ-U | "Anti-Sulfurated Thick Film Chip Resistors"; "High resistance to sulfurization achieved by adopting an Au-based inner electrode (Series ERJS) and Ag-Pd-based inner electrode (Series ERJU)" | `refs/datasheets/panasonic_erj-s_erj-u.pdf`, p.1 |
NOT counted as AS: Yageo RT thin film (the copy on file, `refs/datasheets/yageo_rt_2004.pdf` V.1 2004, has no sulfur statement), Panasonic ERA-xA (no sulfur claim found;
Panasonic's AS thin film is ERA-xV / ERA-xK, none needed here), Panasonic ERJ-PA, Bourns CR-...AS (no datasheet read). Uni-Royal 0402WGF / 0603WAF parts used as fallbacks are plain
thick film, -55..+155 C per their LCSC listings.

Families searched for every AS gap (exact MPN, JLC stock): Yageo AF, Vishay TNPW (B/D/F tolerance codes), Vishay RCA (FKEA / FKED / FKEAHP), Panasonic ERJ-U, ERJ-S,
ERJ-UP, KOA RK73H-RT. JLC lists most of these values but with **0** assembly stock (LCSC numbers given in the notes so a consign or a later restock can be checked).

## 1. The 137 fitted parts with no LCSC number (grouped by identical part)
Class: Basic = no JLC setup fee; Extended = about 3 USD per unique line. "AS" column: YES = an AS part is proposed (tag = section 0 source);
NO (none stocked) = AS is wanted but no AS part of that value and size has >= 500 at JLC: the fallback is a standard thick-film part of the exact value, and the
nearest stocked AS value is named in the note (a value change: NOT applied; owner and the calc file must accept it, hard rule "never silently swap a part").
AS wanted beyond the critic's M4 list (my reading of the nets): the current-sense input filters R103 to R106 / R502 / R503, the IS-to-ADC resistor R1208, the ICHG / ILIM RC
resistors R137 / R138, the CE divider R142 / R159, the EN pull-downs R429 / R459, the force-on EN feed R1022 and the FB feed-forward 0R R1005.

| Refs | Value as written | Proposed MPN | LCSC | JLC stock | Class | AS | Note |
|---|---|---|---|---|---|---|---|
| C1001 | 150 pF 50 V C0G 0402 | CL05C151JB5NNNC (Samsung) | C86286 | 11882 | Extended | n/a  |  |
| C1006, C1010, C1011, C1017 | 0.1 uF 50 V X7R 0402 | CL05B104KB54PNC (Samsung) | C307331 | 19070019 | Basic | n/a  | no soft-termination 0402 at JLC (GCJ has no 0402) |
| C1012 | 47 nF 25 V X7R 0402 | CC0402KRX7R8BB473 (Yageo) | C107020 | 266310 | Extended | n/a  | Samsung CL05B473KA5NNNC C318631 has only 226 |
| C1013, C118, C119, C134, C135, C501 | 0.1 uF 50 V X7R 0603 | CC0603KRX7R9BB104 (Yageo) | C14663 | 35024465 | Basic | n/a  |  |
| C1018 | 1.0 uF 25 V X7R 0603 | CL10B105KA8NNNC (Samsung) | C29936 | 2858193 | Extended | n/a  |  |
| C113 | 1 uF 100 V X7R 0805 | 0805B105K101NT (Fenghua) | C5445369 | 8874 | Extended | n/a  | standard termination; PV_POS net: soft options in section 4 are 1206 or 1210 (no X7R soft 0805 at JLC) |
| C115, C129 | 470 nF 16 V X7R 0603 | CL10B474KO8NNNC (Samsung) | C105526 | 59963 | Extended | n/a  | Basic alternative at higher voltage: CL10B474KA8NNNC C1623 (25 V) |
| C116, C117, C130, C131 | 100 nF 100 V X7R 0603 | CL10B104KC8NNNC (Samsung) | C15725 | 629638 | Extended | n/a  | soft alternative already in use: GCJ188R72A104KA01D C161117 (57,144) |
| C120, C121 | 4.7 uF 25 V X7R 0805 | CL21B475KAFNNNE (Samsung) | C98195 | 199412 | Extended | n/a  |  |
| C1204 | 10 nF 50 V X7R 0402 | CL05B103KB5NNNC (Samsung) | C15195 | 6941977 | Basic | n/a  |  |
| C139, C1401, C1404, C142, C143, C144, C145, C409, C439, C469, C502, C507 | 100 nF 16 V X7R 0402 | CL05B104KO5NNNC (Samsung) | C1525 | 35415319 | Basic | n/a  |  |
| C306, C307, C308, C326, C327, C328, C410, C411, C440, C441 | 0.47 uF 50 V X7R 0603 | 0603B474K500NT (Fenghua) | C77572 | 57339 | Extended | n/a  | standard termination; no soft 0.47 uF 50 V 0603 at JLC (section 4) |
| C309, C329, C413, C443 | 1 uF 50 V X5R 0603 | CL10A105KB8NNNC (Samsung) | C15849 | 14500178 | Basic | n/a  | no soft 1 uF 50 V 0603 at JLC; 0805 soft GCJ21BR71H105KA01L C354368 if the footprint may grow |
| JP1001 | 1x2 pin header 2.54 mm, normally open | PZ254V-11-02P (XFCN) | C492401 | 770410 | Extended | n/a  | the part already named in B10_pi.yaml JP1001 note (pz254v-11-02p.md); -40 to +105 C (LCSC listing). If JP1001 becomes a solder-in 0 ohm link instead: 0603 0R Basic C21189, or AS AF0603JR-070RL C144114 (5,729) |
| JP102, R129, R130, R131, R132, R133, R134 | 0R 0603 | 0603WAF0000T5E (UNI-ROYAL) | C21189 | 12715055 | Basic | n/a  |  |
| R1001 | 10k 1% 0402 | RCA040210K0FKED | C2077241 | 30714 | Extended | YES src RCA |  |
| R1004 | 49.9R 1% 0402 | RK73H1ERTTP49R9F | C2599068 | 17129 | Extended | YES src RK |  |
| R1005 | 0R 0402 | AF0402JR-070RL | C144043 | 40700 | Extended | YES src AF | R1005 sits in the FB feed-forward branch: AS jumper offered; Basic C17168 is the cheaper choice |
| R1006 | 0R 0402 | 0402WGF0000TCE (UNI-ROYAL) | C17168 | 10467940 | Basic | n/a  |  |
| R1007 | 10.7k 1% 0402 | 0402WGF1072TCE (UNI-ROYAL) | C270654 | 173611 | Extended | NO (none stocked)  | NO anti-sulfur 10.7k 0402 with JLC stock (AF C2097942, TNPW C1870325, ERJ-U C1012968, ERJ-S C4326439, RK73-RT C3961720 all 0). Nearest stocked AS: AF0402FR-0710K5L C5581335 (10.5k, -1.9 %, 23,271): a value change, owner + pi_uv_cut.md recalc needed |
| R1008 | 100k 1% 0402 | 0402WGF1003TCE (UNI-ROYAL) | C25741 | 9813045 | Basic | n/a  |  |
| R1020 | 909R 1% 0402 | 0402WGF9090TCE (UNI-ROYAL) | C11550 | 7566 | Extended | NO (none stocked)  | NO anti-sulfur 909R 0402 stocked (TNPW C2088694, ERJ-U C1858625, ERJ-S C4148282, RK73-RT C2598962 all 0). Nearest AS 1.00k (+10 %): not usable in the FB chain |
| R1022 | 86.6k 1% 0402 | 0402WGF8662TCE (UNI-ROYAL) | C19709 | 19477 | Extended | NO (none stocked)  | EN force-on path; NO anti-sulfur 86.6k 0402 stocked (TNPW C1694596, ERJ-U C4306558, ERJ-S C4130928, RK73-RT C7343178 all 0) |
| R1023 | 97.6k 1% 0402 | 0402WGF9762TCE (UNI-ROYAL) | C62742 | 11561 | Extended | NO (none stocked)  | NO anti-sulfur 97.6k 0402 stocked (TNPW C4281889, ERJ-U C4317207, ERJ-S C2127700, RK73-RT C4163736 all 0). Nearest AS: RK73H1ERTTP1003F C2599043 (100k, +2.5 %, 19,109): value change, recalc |
| R103, R104, R105, R106, R502, R503 | 10R 0603 (0.1 % thin film) | TNPW060310R0BEEA | C844675 | 22958 | Extended | YES src TNPW | sense-filter resistor in the INA/charger current-sense inputs: AS added by me (not in the critic list); Basic 0603WAF100JT5E C22859 is the alternative |
| R112 | 523k 1% 0603 | 0603WAF5233T5E (UNI-ROYAL) | C23076 | 39464 | Extended | NO (none stocked)  | NO anti-sulfur 523k 0603 stocked (ERJ-U C1859073, ERJ-S C4170073, ERJ-UP C1869639 all 0; AF/TNPW not listed). Nearest AS 453k (-13 %): not usable |
| R113, R1201, R1202, R1203, R1211, R122, R1404 | 4.7k 1% 0603 | 0603WAF4701T5E (UNI-ROYAL) | C23162 | 16417010 | Basic | n/a  |  |
| R114 | 22.6k 1% 0603 | 0603WAF2262T5E (UNI-ROYAL) | C22959 | 29458 | Extended | NO (none stocked)  | NO AS 22.6k stocked (AF C2098207, TNPW C1870359, ERJ-U/S/UP all 0). Nearest AS: AF0603FR-0722K1L C2838732 (22.1k, -2.2 %, 5,005): ICHG +2.3 %, recalc |
| R117 | 2.87k 1% 0603 | AF0603FR-072K87L | C5581611 | 1337 | Extended | YES src AF |  |
| R118 | 133k 1% 0603 | 0603WAF1333T5E (UNI-ROYAL) | C22870 | 29052 | Extended | NO (none stocked)  | NO AS 133k stocked (AF C7071220, TNPW C1694344, ERJ-U/S/UP all 0). Nearest AS: TNPW0603130KBEEA C2089521 (130k 0.1 %, -2.3 %, 4,313): FSW +2 %, recalc |
| R119, R144 | 9.09k 1% 0603 | 0603WAF9091T5E (UNI-ROYAL) | C23125 | 35395 | Extended | NO (none stocked)  | AF0603FR-079K09L C2098846 is AS but only 377 in stock (< 500, fails 16.1). Nearest AS >= 500: TNPW06038K87BEEA C4185952 (8.87k, -2.4 %, 4,583): moves the TS thresholds, recalc |
| R120 | 226k 1% 0603 | 0603WAF2263T5E (UNI-ROYAL) | C33619 | 5839 | Extended | NO (none stocked)  | NO AS 226k stocked. Nearest AS: AF0603FR-07220KL C4265371 (220k, -2.7 %, 5,009) or ERJ-UP3F2203V C1870074: recalc |
| R1204 | 30.1k 1% 0603 | 0603WAF3012T5E (UNI-ROYAL) | C23000 | 80895 | Extended | NO (none stocked)  | Intent asks AS (REL-004). AF0603FR-0730K1L C4044287 has 6; TNPW/ERJ/RK73-RT/RCA 30.1k all 0. BEST AS OPTION: AF0603FR-0730KL C144100 (30.0k, -0.33 %, 3,521, AS): inside the 1 % band of 30.1k, but it is a value change: re-run starlink_hss.md trip window (owner) |
| R1205 | 21.5k 1% 0603 | 0603WAF2152T5E (UNI-ROYAL) | C22911 | 36816 | Extended | NO (none stocked)  | TNPW060321K5BEEA C4347105 is AS but 105 in stock (< 500). Nearest AS >= 500: TNPW060321K8BEEA C1693789 (21.8k, +1.4 %, 1,887): check the I2t curve-3 band in btg7016a-1epw.md |
| R1206 | 47R 1% 0603 | 0603WAF470JT5E (UNI-ROYAL) | C23182 | 940750 | Basic | n/a  |  |
| R1207 | 1.00k 1% 0603 | AF0603FR-071KL | C144087 | 130535 | Extended | YES src AF |  |
| R1208, R417, R447 | 4.7k 1% 0603 | AF0603FR-074K7L | C144108 | 8847 | Extended | YES src AF |  |
| R127 | 10R 1% 0603 | 0603WAF100JT5E (UNI-ROYAL) | C22859 | 4560506 | Basic | n/a  |  |
| R128 | 0R 0805 | 0805W8F0000T5E (UNI-ROYAL) | C17477 | 4392449 | Basic | n/a  |  |
| R137, R138 | 1.82k 0.1 % 0603 for a 1.8k 5 % position | TNPW06031K82BEEA | C3009004 | 948 | Extended | YES src TNPW | ICHG / ILIM RC resistor: 1.82k is +1.1 % from 1.8k, inside the 5 % tolerance written; AS 1.8k parts have 17 (AF C144089) / 2 (TNPW). Alternative without AS: 0603WAF1801T5E C4177 Basic (1 %). FLAG: value differs from the nominal, owner to accept |
| R1401 | 52.3k 1% 0402 | 0402WGF5232TCE (UNI-ROYAL) | C26982 | 552588 | Extended | NO (none stocked)  | NO anti-sulfur 52.3k 0402 stocked (TNPW C2073485, ERJ-U C3986109, ERJ-S C2127963, RK73-RT C2599103 all 0). Nearest AS: AF0402FR-0751K1L C723564 (51.1k, -2.3 %, 5,512): ILIM changes about +2 %, recalc |
| R1402, R1703 | 4.7k 1% 0402 | 0402WGF4701TCE (UNI-ROYAL) | C25900 | 13890176 | Basic | n/a  |  |
| R141, R149 | 0R 1206 | AF1206JR-070RL | C705049 | 4514 | Extended | YES src AF |  |
| R142 | 1M 1% 0603 | AF0603FR-071ML | C144090 | 19902 | Extended | YES src AF | CE divider upper leg: AS added by me |
| R143 | 22k 1% 0603 | 0603WAF2202T5E (UNI-ROYAL) | C31850 | 1701692 | Basic | n/a  |  |
| R145 | 182k 1% 0603 | 0603WAF1823T5E (UNI-ROYAL) | C22894 | 16864 | Extended | NO (none stocked)  | NO AS 182k stocked. Nearest AS: AF0603FR-07180KL C4290363 (180k, -1.1 %, 1,185): recalc A2 NTC thresholds |
| R150, R155, R158, R416, R446 | 47k 1% 0603 | AF0603FR-0747KL | C144107 | 50802 | Extended | YES src AF |  |
| R154 | 44.2k 1% 0603 | 0603WAF4422T5E (UNI-ROYAL) | C23056 | 157999 | Extended | NO (none stocked)  | TNPW060344K2BEEA C4077560 AS has 11. Nearest AS >= 500: TNPW060345K3BEEA C2075695 (45.3k, +2.5 %) or AF0603FR-0743KL C4199089 (43k, -2.7 %): recalc |
| R156 | 3.3M 1% 0603 | 0603WAF3304T5E (UNI-ROYAL) | C26096 | 330353 | Extended | NO (none stocked)  | NO AS part above 1M is stocked in 0603 (AF/ERJ-U/RK73-RT/TNPW checked). Hysteresis feedback: no AS option |
| R157 | 2.2M 1% 0603 | 0603WAF2204T5E (UNI-ROYAL) | C22938 | 138895 | Extended | NO (none stocked)  | As R156: ERJ-U03F2204V C20024363 / ERJ-S03F2204V C20024197 exist with 0 stock. No AS option |
| R159 | 280k 1% 0603 | 0603WAF2803T5E (UNI-ROYAL) | C22970 | 133096 | Extended | NO (none stocked)  | CE divider lower leg; NO AS 280k stocked (AF C5942684, TNPW C2079027, ERJ-U/S/UP all 0). Nearest AS TNPW0603287KBEEA C1870350 (+2.5 %) |
| R1701 | TBD 0603 | TBD | - | - | - | n/a  | needs the button LED datasheet |
| R1702 | TBD 0603 | TBD | - | - | - | n/a  | needs the button LED datasheet |
| R202 | 1M 1% 0603 | 0603WAF1004T5E (UNI-ROYAL) | C22935 | 4642165 | Basic | n/a  |  |
| R314, R315, R316, R334, R335, R336, R421, R422, R451, R452 | 10k 1% 0402 | 0402WGF1002TCE (UNI-ROYAL) | C25744 | 26445070 | Basic | n/a  |  |
| R418, R448 | 150k 1% 0603 | AF0603FR-07150KL | C144085 | 4970 | Extended | YES src AF |  |
| R419, R449 | 33k 1% 0603 | AF0603FR-0733KL | C2100515 | 93663 | Extended | YES src AF |  |
| R420, R450 | 2.2k 1% 1206 | AF1206FR-072K2L | C855138 | 1330 | Extended | YES src AF |  |
| R429, R459 | 2.7k 1% 0402 | AF0402FR-072K7L | C6463123 | 18742 | Extended | YES src AF | EN pull-down; AS at no extra cost (the generic 2.7k 0402 C25885 is Extended too) |
| R430, R460 | 33.2k 0603 (0.1 % thin film, tighter than the 1 % asked) | TNPW060333K2BEEA | C2075328 | 837 | Extended | YES src TNPW | only AS 33.2k with >= 500 (AF C6738226 has 18) |

Count, the 37 refs of the critic's M4 AS list: **21 sourced AS** (R1001, R1004, R117, R1207, R141, R149, R150, R155, R158, R416 to R420, R430, R446 to R450, R460);
**16 have no AS part in JLC stock at the written value** (R1007, R1020, R1023, R112, R114, R118, R119, R144, R120, R1204, R1205, R1401, R145, R154, R156, R157).
For those 16 the choice is the owner's: (a) standard thick film at the exact value (listed, all >= 500), logged as a REL-004 exception, (b) move to the nearest stocked AS
value and re-run the calc (named per row), or (c) consign the AS part (the LCSC numbers with 0 JLC stock are in the notes).
Temperature: every resistor listed is -55..+155 C (LCSC listing or maker sheet); capacitors are X7R / X5R / C0G per the listing's dielectric field.
R1701 / R1702: no value: **needs the button LED datasheet**.

## 2. U501 INA228AIDGSR (C2887910): 91 in JLC stock
Other INA228 order codes at JLC (live): INA228AIDGST C2862904: 0; INA228AQDGSRQ1 C5214669: 3, C32710522: 0. No INA228 reel with >= 500.
INA238AIDGSR C2868250: 1; INA238AIDGST C4370984: 0; INA238AQDGSRQ1 C2876521: 0.
**Stocked equivalent: INA237AIDGSR, LCSC C2864837, 10,688 in JLC stock, Extended.** Datasheet `refs/datasheets/ina237.pdf` (SBOSA20A), note `state/datasheets/ina237.md`.

| Pin | INA228 (ina228.pdf p.3) | INA237 (ina237.pdf p.3) |
|---|---|---|
| 1 | A1 | A1 |
| 2 | A0 | A0 |
| 3 | ALERT (open drain) | ALERT (open drain) |
| 4 | SDA | SDA |
| 5 | SCL | SCL |
| 6 | VS 2.7-5.5 V | VS 2.7-5.5 V |
| 7 | GND | GND |
| 8 | VBUS | VBUS |
| 9 | IN- | IN- |
| 10 | IN+ | IN+ |
- Pin-for-pin identical, same DGS VSSOP-10 package (both p.3).
- Address straps: same Table 7-2, 16 addresses from A1 / A0 = GND / VS / SDA / SCL; A1 = A0 = GND -> 1000000 = 0x40 (INA237 p.18; INA228 p.19). U501's 0x40 holds.
- Voltage: common mode -0.3..85 V, VBUS 0..85 V (INA237 p.3 abs max, p.5); inputs withstand 0..85 V "regardless of whether the device has power applied or not" (p.36). Takes the 0..26 V bank.
- Resolution: 16-bit vs 20-bit ADC (p.1). Shunt LSB 5 uV / 1.25 uV (p.23) vs 312.5 nV / 78.125 nV (INA228 p.25); bus LSB 3.125 mV (p.23) vs 195.3125 uV (INA228 p.5);
  offset +/-50 uV vs +/-1 uV max; gain error 0.3 % vs 0.05 % (both p.1). **No ENERGY / CHARGE accumulators** (register map p.20). TA -40..125 C (p.4).
- Verdict: a drop-in footprint and netlist swap; a firmware change (LSBs, SHUNT_CAL, Pi-side charge integration) and an accuracy loss. Not applied: owner decision.

## 3. U502 PAC1954T-E/4MX (C3687526): 500 in JLC stock (exactly at the 16.1 floor)
Live: the same part under another number: none with QFN stock (PAC1954T-E/J6CX C3686247 is WLCSP-16, 100). PAC1944T-E/4MX C3688047: 31 (and the PAC1944 is the
low-voltage member, not checked against >= 32 V); PAC1934T-I/JQ C623960: 428 (UQFN-16 4x4, a different footprint, and < 500); PAC1953T-E/4MX C3686150: 0;
PAC1952 / PAC1951 (fewer channels): <= 10 or 0. INA3221AIRGVR C181255 (4,394) is 3-channel and its listing says -0.3..26 V common mode: under the 32 V asked.
**Result: no stocked drop-in or near drop-in 4-channel, >= 32 V, I2C high-side monitor at JLC. Keep C3687526 (500); order early or consign spares.**

## 4. Soft-termination / flex-safe MLCCs (battery nets), live 4 Dec 2026
New maker sources filed: `refs/datasheets/mlcc_soft/tdk_cna_series.pdf` (TDK CNA catalog, August 2026: "Automotive grade, soft termination (Low resistance type)", "Fail-safe design in battery line",
"Qualified based on AEC-Q200", p.1, p.3; X7R -55 to +125 C, p.4); `refs/datasheets/mlcc_soft/kemet_c1078_ftcap_auto.pdf` (KEMET/Yageo C1078 "Flexible Termination System (FT-CAP) X7R ... (Automotive Grade)",
"mitigating flex cracks which can result in low IR or short circuit failures", p.1; ordering code "X = Flexible termination", "R = X7R", p.1; AEC-Q200, -55 to +125 C, p.2).
Murata GRJ: web page murata.com/en-global/products/capacitor/ceramiccapacitor/overview/lineup/smd/grj, fetched 4 Dec 2026: "Chip Multilayer Ceramic Capacitors with Soft Termination for Consumer Electronics &
Industrial Equipment", "Cracking of the ceramic element is suppressed by the resin of the external electrodes, which releases the stress" (no PDF obtained; not AEC-Q200 per that page's application table).
Murata GCJ: as before (`murata_GCJ_series.pdf`).

| Asked | Best soft part (X7R / X5R), LCSC, JLC stock | Size as asked? | Note |
|---|---|---|---|
| 10 uF 50 V 1206 / 1210 | **TDK CNA6P1X7R1H106KT000A, C694544, 1,440** (1210, X7R) | 1210 | TDK catalog lists this capacitance as CNA6P1X7R1H106K250AE (p.6, C2182452 has 0 stock); the "T000A" suffix is not in the catalog: suffix UNVERIFIED, series/value/voltage/dielectric codes match p.4. Second: Murata GRJ32ER71H106KE11L C710759, 728 (1210, X7R, GRJ = non-automotive). No soft 10 uF 50 V in 1206 with stock (CNA5L1 C5449151 / CNC5L1 C6489763: 0) |
| 1 uF 50 V 0603 / 0805 | **Murata GCJ21BR71H105KA01L, C354368, 2,923** (0805, X7R); KEMET C0805X105K5RACAUTO C3858054, 958 (0805, X7R, FT-CAP auto) | 0805 only | none in 0603 |
| 0.47 uF 50 V 0603 | none in 0603. 0805: Murata GRJ21BR71H474KE01L C469530, 724 (X7R). KEMET C0805X474K5RECAUTO C2174553 (1,364) has an "E" in the failure-rate/design position that the C1078 ordering table (p.1, only "A") does not decode: UNVERIFIED | no | |
| 0.22 uF 50 V 0603 | Murata GCJ188R71H224KA01D C354388, 5,760 (X7R) | yes | already known (mlcc_soft_termination.md) |
| 0.1 uF 50 V 0402 / 0603 | 0603: GCJ188R71H104KA12D C161115, 22,766 (in use). 0402: none (no GCJ / GRJ / CNA / FT-CAP 0402 with stock) | 0603 only | |
| 4.7 uF 100 V 1210 | none in X7R 1210 (CNA6P1X7R2A475K250AE C2183215: 0; CNC6P1X7R2A475K250AE C5331025: 0; GCJ32DC72A475KE01L C437430: 2, X7S). **1206 X7R: Murata GRJ31CZ72A475KE01L C3864744, 2,945** | no (1206) | 1210 X7S GRJ32DC72A475KE11L C710758 (901) is X7S: excluded by 16.1 |
| 1 uF 100 V 0805 | none in X7R 0805 (GCJ21BC72A105KE02L / GRJ21BC72A105KE11L are X7S). **1206 X7R: Murata GCJ31CR72A105KA01L C354362, 6,234**; KEMET C1206X105J1RACAUTO C1882843, 1,632 (+/-5 %). 1210 X7R: KEMET C1210X105K1RACTU C26230665, 3,072 | no (1206/1210) | |
Holy Stone "C0603X..." / "C1210X..." parts at JLC carry an X in the same position as KEMET's flex code but are Holy Stone standard parts (brand field): not soft termination, ignored.

## 5. New parts (live, 4 Dec 2026)
| Part | LCSC | JLC stock | Class | Package | Listing rating |
|---|---|---|---|---|---|
| LM74800QDRRRQ1 | C3215600 | 3,605 | Extended | SON-12 3x3 | -40..+125 C, 3-65 V |
| BSC070N10LS5ATMA1 | C3278731 | 1,620 | Extended | TDSON-8 | 100 V, -55..+150 C |
| NX138BKVL | C551589 | 9,980 | Extended | TO-236AB (SOT-23) | 60 V, -55..+150 C |
| TLV7022DDFR | C2862588 | 3,701 | Extended | TSOT-23-8 | -40..+125 C |
| 113 k 0.1 % 0603 thin film | TNPW0603113KBEEA, C1870356 | 3,827 | Extended | 0603 | 0.1 %, 25 ppm/C, -55..+155 C; AS (TNPW, section 0) |
| 10.0 k 0.1 % 0603 thin film | TNPW060310K0BEEA, C844890 | 81,139 | Extended | 0603 | same family; ratio 113/10.0 = 11.30 exactly; AS |
| 19.1 k 1 % 0603 | 0603WAF1912T5E, C22897 | 221,322 | Extended | 0603 | NOT AS: no AS 19.1k stocked (TNPW060319K1BEEA C1854562 0, BEEN C3009193 4, ERJ-U/S/UP 0). Nearest AS: TNPW060319K6BEEA C2079053 (19.6k, +2.6 %) |
| 12.7 k 1 % 0603 | 0603WAF1272T5E, C22866 | 34,279 | Extended | 0603 | NOT AS: none stocked (TNPW C2075571 0, ERJ-U/S/UP 0). Nearest AS: TNPW060312K6BEEA C2075990 (12.6k, -0.8 %, 1,467) |
| 10.0 k 1 % 0603 | AF0603FR-0710KL, C144081 | 308,539 | Extended | 0603 | AS (AF) |
| 100 k 1 % 0603 | AF0603FR-07100KL, C183030 | 5,558 | Extended | 0603 | AS (AF); or TNPW0603100KBEEA C844888 (41,084, 0.1 %) |
| 47 k 1 % 0603 | AF0603FR-0747KL, C144107 | 50,802 | Extended | 0603 | AS (AF) |
| 2.2 k 1 % 0603 | ERJ-UP3F2201V, C1870059 | 2,907 | Extended | 0603 | AS (ERJUP); AF0603FR-072K2L C1883528 has only 414 |

## 6. I2C buffer / isolator shortlist (datasheets in refs/datasheets/, text in txt/)
| Part | LCSC (best stocked code) | JLC stock | Powered-off behaviour, quoted |
|---|---|---|---|
| TCA9517A | TCA9517ADGKR C201698 (VSSOP-8) | 15,787 | p.1: "High-impedance I2C pins when powered-off"; p.11: "All inputs and I/Os are over-voltage tolerant to 5.5V, even when the device is unpowered (VCCB and/or VCCA = 0V)." TA -40..85 C (p.5) |
| TCA9517 | TCA9517DR C182421 (SOIC-8); TCA9517DGKRQ1 C1848315 (705); TCA9517DGKR C544515: 0 | 4,551 | p.1: "High-Impedance I2C Pins When Powered-Off"; p.10: "All inputs and I/Os are over-voltage tolerant to 5.5 V, even when the device is unpowered (VCCB and/or VCCA = 0 V)." TA -40..85 C (p.5) |
| PCA9306 | PCA9306DCTR C123752 (SM-8); PCA9306DCUR C33196 (4,932) | 59,712 | p.1: "High-impedance SCL1, SDA1, SCL2, and SDA2 pins for EN = low"; "When EN is low, the translator switch is off, and a high-impedance state exists between ports." No sentence about the unpowered state found (searched powered-off / partial power / Ioff / unpowered) |
| TCA4307 | TCA4307DGKR C880333 (MSOP-8) | 9,701 | p.10, 7.3.5: "When the supply voltage is below the UVLO threshold, the I2C and digital I/O pins are a high impedance state to prevent leakage currents from flowing through the device." Single supply (one VCC for both sides). TA -40..125 C (p.4) |
| TCA9803 | TCA9803DGKR C2687966 (VSSOP-8) | 5,458 | p.12, 9.3.5: "The SCLA and SDAA pins enters a high impedance state when either VCCA or VCCB fall below their UVLO voltages." B side, same page: "When VCCB falls below UVLO, the current source turns off, and a weak pull-up is connected to prevent the B-pins from floating": B side is NOT high-Z. 9.3.6: "All I2C bus pins has protection circuitry to prevent current from flowing to the VCC pins from the I2C bus pins." TA -40..125 C (p.4) |
| TCA9617B | TCA9617BDGKR C527429 (VSSOP-8) | 8,920 | p.1: "Powered-off high-impedance I2C bus pins"; p.10: "The SCL and SDA lines shall be at high-impedance when either one of the supplies is powered off." TA -40..85 C (p.4) |
Closest match to "high-impedance when either side is unpowered": TCA9617B (explicit, both supplies) and TCA9517A / TCA9517 (high-Z when powered off, tolerant with VCCA and/or VCCB = 0 V).

## 7. Could not source (needs an owner decision)
- R1701, R1702: value TBD, needs the button LED datasheet.
- AS at the written value, no JLC stock: R1007, R1020, R1023, R1022, R1401 (0402); R112, R114, R118, R119, R144, R120, R1204, R1205, R145, R154, R156, R157, R159 (0603);
  new 19.1 k and 12.7 k. Fallback standard parts with exact values are listed.
- U502: no second source at JLC (section 3).
- Soft MLCC in the asked size: 10 uF 50 V 1206, 1 uF 50 V 0603, 0.47 uF 50 V 0603, 0.1 uF 50 V 0402, 4.7 uF 100 V 1210 X7R, 1 uF 100 V 0805 X7R (alternatives in other sizes in section 4).
