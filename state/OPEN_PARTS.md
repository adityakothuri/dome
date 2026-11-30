# Open parts: proposals of 2026-11-30

Every choice here is **PROPOSED** for the owner; nothing is ordered and nothing was bought. Rules applied, quoted from `design/DOME_A_PCB_MEGA_PROMPT.md` section 16.1:
- "Temperature: every IC and passive rated at least -40 to +85 C".
- "Voltage derating: ceramic caps used at <= 50% of rated voltage after DC-bias derating; all other parts <= 80% of their voltage rating at worst case."
- "Current derating: connectors, fuses, inductors and FETs at <= 80% of rated current at 45 C ambient inside the box."
- "No part with fewer than 500 units in stock at LCSC".
- 16.1 states **no power-derating figure for resistors** and SPEC.md has none either (searched for "50 %"): sense resistors are given as a plain percentage of rated power.

Stock = JLC assembly lookup (`scripts/stock_q.py`, Copper `parts_search`) on 2026-11-30, as `lcsc | part | maker | package | class | stock`. Datasheet facts are in the `state/datasheets/` file named in each section, with pages. [calc] = arithmetic here on numbers from the calc named; the calcs themselves were not changed.

What changed in the intent files: part / lcsc / value / ds / note of the parts below, the package text of 57 passives, and the pin lists of SW1801 / SW1802 (section 6). No net gained or lost a function. `scripts/intent_check.py`: RESULT: PASS (571 components, 292 nets).

---

## 1. Port switch FETs Q401, Q402, Q431, Q432 (B04)

| Candidate | LCSC | Class | Stock | VDS | RDS(on) max at 10 V | Datasheet in repo | Verdict |
|---|---|---|---|---|---|---|---|
| **BSC014N06NS** (Infineon, PG-TDSON-8) | C113391 | Extended | 29,816 | 60 V | 1.45 mohm | `bsc014n06ns.md` (already used at Q302) | **PROPOSED** |
| SQJA60EP-T1_GE3 (Vishay, PowerPAK SO-8L) | C727567 | Extended | 2,992 | 60 V (listing) | not read | none | not read; would share the SQJA36EP footprint |
| NTMFS5C612NLT1G (onsemi, SO-8FL) | C348543 | Extended | 28,896 | 60 V (listing) | not read | none | not read |
| BSC028N06NS / BSC039N06NS (Infineon) | C148250 / C534330 | Extended | 594 / 3,920 | 60 V (listing) | not read | none | thin stock / not read |
| SQJA36EP (40 V, the calc's part) | C2761031 | Extended | 2,461 (29 Nov) | 40 V | 1.24 mohm | `sqja36ep.md` | 98 to 107 % of VDS: `port_switch.md` concern 1 |

Evidence, `bsc014n06ns.md` (pages of `refs/datasheets/bsc014n06ns.pdf`): VDS 60 V (p.5); VGS +/-20 V (p.3); RDS(on) 1.2 typ / 1.45 max mohm at VGS 10 V, 1.6 / 2.2 mohm at 6 V (p.5); ID 31 A at TA 25 C on the 50 K/W board (p.3); pulsed 1028 A; avalanche 580 mJ at 50 A (p.3); Ciss 6500 typ / 8125 max pF, Crss 59 / 118 pF, gfs 75 min / 150 typ S at 50 A (p.5); SOA at 14.6 V about 25 A for 1 ms [curve, +/-40 %] (p.7); -55 to 175 C. Pins: 1, 2, 3 source, 4 gate, 5 to 8 and pad drain (p.1).

Gate drive: the LM74502 charge pump turns on at 10.3 V min and off at 13.9 V max above VS (`lm74502.md` p.5), so the FET is driven at or above the 10 V at which RDS(on) is specified; the controller asks for a VGS rating of 15 V or more (p.4): 20 V here.

| Check | Operating value (source) | Rating | Ratio | Rule | Verdict |
|---|---|---|---|---|---|
| VDS, turn-off kick, 0.5 uH loop | 39.1 V (`port_switch.md` section 5) | 60 V | 65 % | 80 % | PASS |
| VDS, 0.25 uH loop, from 0 A | 42.7 V (same table) | 60 V | 71 % | 80 % | PASS |
| VDS, reversed pack on an OFF port | 29.2 V (section 5.1) | 60 V | 49 % | 80 % | PASS |
| ID continuous | 7.0 A (D-018) | 31 A at TA 25 C; no 45 C figure | 23 % | 80 % | PASS |
| ID at the highest hardware trip | 10.72 A | 31 A | 35 % | 80 % | PASS |
| VGS | 13.9 V | 20 V | 70 % | 80 % | PASS |
| Peak fault current | 199 A worst row | 1028 A pulsed | 19 % | - | PASS |
| Turn-on into a short (linear mode) | 12.9 to 14.9 A for 22 to 36 us, 2.3 mJ **with the SQJA36EP constants** | about 25 A for 1 ms at 14.6 V [curve]; 9 A after the calc's own -40 % and 60 % factors = 131 mJ [calc] | about 2 % on energy | - | PASS on the old numbers; re-run needed |

Consequences for `port_switch.md` (not changed): `port_switch.py` line 69 holds `FET_CISS, FET_CRSS, FET_GFS, FET_VTH = 5309e-12, 138e-12, 95.0, (2.5, 3.0, 3.5)`. For this part they become 6500e-12, 59e-12, 150 (typ at 50 A; 75 min), (2.1, 2.8, 3.3). Rough effect [calc, same formulas]: gate ramp 3.1 to 5.9 V/ms (was 3.8 to 7.3), short-circuit ramp about 0.46 to 0.89 A/us (was 0.36 to 0.69), current reached about 13.5 to 16.1 A. Pair resistance 2.90 mohm max at 25 C against 2.48: 142 mW at 7 A against 122 mW. 10 x Ciss of two FETs = 0.13 uF typ / 0.16 uF max: the 0.22 uF VCAP capacitor still meets the LM74502's rule. Sections 5, 6, 7 and 9 need the re-run before capture. Not AEC qualified (the SQJA36EP is).

## 2. Clamp, freewheel and TVS diodes

### D1201 (SL_VIN negative clamp), D1301, D1302 (spare-output freewheel): SS54, MDD, C22452

| Candidate | LCSC | Class | Stock | Rating (source) | Verdict |
|---|---|---|---|---|---|
| **SS54** MDD, SMA | C22452 | **Basic** | 1,419,224 | 40 V, 5 A, IFSM 120 A, VF 0.55 V max at 5 A, IR 1 mA at 25 C / 50 mA at 100 C (`ss54.md`, p.1) | **PROPOSED** for all three |
| SS34 MDD, SMA | C8678 | Basic | 2,107,838 | 40 V 3 A (listing; sheet not read) | 3.66 A pulse is over its 3 A average figure: not taken |
| SS56 / SS510 (60 / 100 V) | C18199169 / C65010 | Preferred / Extended | 1,003,534 / 316,512 | same MDD sheet: VF 0.70 / 0.85 V max at 5 A (p.1) | more voltage margin, worse forward drop: not taken |
| FSV12100V onsemi, TO-277 | C895434 | Extended | 956 | 100 V 12 A, 0.485 V typ at 5 A (`fsv12100v.md`) | fallback: best forward drop, thin stock |

| Ref | Check | Operating value (source) | Rating | Ratio | Verdict |
|---|---|---|---|---|---|
| D1201 | reverse voltage | 26.0 V bus TVS clamp (`boost_lm5123.md`) | 40 V | 65 % | PASS (80 %) |
| D1201 | surge | about 40 A for about 100 us (calc concern 12, an estimate) | 120 A, 8.3 ms | 33 % | PASS |
| D1301 / D1302 | reverse voltage | 26.0 V; `spares.md` section 6 asks >= 32.5 V | 40 V | 65 % | PASS |
| D1301 / D1302 | pulse | 3.66 A decaying over up to 42 ms, 34 mJ | 5 A average, 120 A surge | 73 % of the average figure | PASS |
| all | temperature | 45 C box | Tj -55 to +125 C | | PASS |

Left open by this part: (a) the -0.3 V limits (LM5123 BIAS / CSP, TPS16630 OUT) are not met by any Schottky at these currents: 0.55 V max at 5 A; the calcs already carry this, bench capture needed. (b) Leakage is given at 40 V only; it flows only while the switch in front of it is on.

### D1202, D1203 (ADC pad clamps to +3V3_AON): BAT54HT1G, onsemi, C21107

| Candidate | LCSC | Class | Stock | Notes |
|---|---|---|---|---|
| **BAT54HT1G** onsemi, SOD-323 | C21107 | Extended | 141,230 | sheet read: `bat54ht1g.md`. **PROPOSED** |
| BAT54WS-7-F Diodes Inc | C124205 | Extended | 45,678 | not read |
| BAT54WS hongjiacheng | C7502694 | Preferred | 11,610 to 411,862 (two queries disagreed) | not read; no maker sheet known |
| BAS170WS-E3-08 Vishay (70 V, lower leakage class) | C968656 | Extended | 1,683 | not read; higher forward drop expected, which is the limit here |
| 1PS76SB10 Nexperia | C179319 | Extended | 4,909 | not read |

Numbers (`bat54ht1g.md`): VR 30 V; VF 0.32 V max at 1 mA, 0.40 V max at 10 mA, 25 C (p.2); about 0.39 V at 3 mA and -40 C [curve, Fig. 2]; leakage 2 uA max at 25 V, 25 C (p.2); at 3.3 V about 2 nA at 25 C and 0.25 uA at 85 C [curve, Fig. 3, typical]. Pin 1 cathode, pin 2 anode (p.1, p.4).

| Ref | Fault current through the clamp [calc] | Pad voltage above the rail | Limit (`gpio_map.md` rule 2) | Leakage error at 85 C typ [calc] |
|---|---|---|---|---|
| D1202 (SL_IMON) | (6 V - 3.3 V - VF) / 1 k = about 2.4 mA | < 0.40 V at 25 C; about 0.39 V typ at -40 C | 0.5 V | 0.25 uA x 5.3 k = 1.3 mV on a 1.09 V reading at 7 A |
| D1203 (SL_VOUT_SENSE) | 30 V / 10 k with R1227 open = 2.7 mA | same | 0.5 V | 0.25 uA x 909 ohm = 0.2 mV |

Reverse voltage 3.47 V / 30 V = 12 %. Open: no maximum forward voltage below 25 C and no maximum leakage above 25 C in the sheet.

### D1204 (Starlink output TVS): 5.0SMDJ36A/TR13, Brightking, C522690

| Candidate | LCSC | Stock | VRWM | VBR | VC at IPP | Clamp at 20 A / 50 A [calc, straight line from VBR max] | Sheet |
|---|---|---|---|---|---|---|---|
| **5.0SMDJ36A/TR13** Brightking, 5 kW | C522690 | 1,159 | 36.0 V | 40.00 to 44.20 V | 58.1 V at 86.1 A | **47.4 V / 52.3 V** | `5.0smdj36a.md` (p.3). **PROPOSED** |
| SMDJ36A/TR13 Brightking, 3 kW | C310125 | 1,364 | 36.0 V | 40.00 to 44.20 V | 58.1 V at 51.6 A | 49.6 V / 57.7 V | `refs/datasheets/txt/smdj_brightking.txt` p.3, row read; no summary file |
| SMCJ36A/TR13 Brightking, 1.5 kW | C310049 | 11,723 | 36 V | not read | 58.1 V (listing family) | higher still | sheet in repo, row not read |
| 5.0SMDJ36A Littelfuse | C720180 | 2,221 | | | | | own sheet not in the repo |
| 33 V parts | | | 33.0 V | 36.70 to 40.60 V | 53.3 V | | would conduct at the 33.7 V overvoltage threshold: rejected |

Surge level stated: **20 A and 50 A, 10/1000 us, the ASSUMED levels of `battery_side.md` section 8**; the surge the Starlink cable must survive is not defined anywhere (same gap as D201 / D301 in `derating.md`).

| Check | Value | Limit | Ratio | Verdict |
|---|---|---|---|---|
| Stand-off against the output | 30.0 V; 33.7 V overvoltage threshold max | 36.0 V | 83 % / 94 % | does not conduct |
| Clamp at 20 A | 47.4 V | 60 V (LM5123 SW abs max, 60 V FETs) | 79 % | PASS (80 %) |
| Clamp at 50 A | 52.3 V | 60 V | 87 % | under 60 V, **over the 80 % rule** |
| Clamp at full IPP 86.1 A | 58.1 V | 60 V | 97 % | under 60 V, over the rule |

The 80 % line is crossed at about 23.5 A [calc]. No 36 V TVS can do better at a large surge (VBR max is already 74 % of 60 V). Unidirectional: band = cathode to SL_OUT; the sheet numbers no terminals.

## 3. Sense resistors R1201, R1212 (B12)

| Ref | Candidate | LCSC | Stock | Power at 70 C | TCR with terminals | Verdict |
|---|---|---|---|---|---|---|
| R1201, 2 mohm | **CSS2H-2512K-2L00F** Bourns | C2093761 | 2,282 | 5 W (terminal temperature) | +/-75 ppm/C | **PROPOSED**: same sheet and same pad layout as R501 (`css2h-2512k-2l00f.md`) |
| | WSLP25122L000FEA Vishay | C2090981 | 3,005 | 3 W | +/-275 ppm/C (`wslp.txt` p.2) | alternative; worse TCR |
| | WSL25122L000FEA Vishay (as R401 / R431) | C844899 | 6,391 (29 Nov) | 1 W | +/-275 ppm/C | 43 % at the breaker maximum; under the intent's ">= 2 W" |
| R1212, 5 mohm | **WSLP25125L000FEA** Vishay | C844913 | 1,999 | 3 W | +/-110 ppm/C | **PROPOSED** (`wslp25125l000fea.md`) |
| | WSL25125L000FEA (as R101 / R102) | C844900 | 2,634 | 1 W | | 89 % at the maximum current limit: not taken |
| | CSS2H-2512K-5L00x Bourns | - | not listed | 2.5 W | | "available upon request" in its own sheet (p.1 note 4) |

| Ref | Operating power (source) | Rating | Ratio |
|---|---|---|---|
| R1201 | 127 mW at 7.97 A; 432 mW at the 14.7 A breaker maximum (`boost_lm5123.md` section 12) | 5 W | 2.5 % / 8.6 % |
| R1212 | 0.25 W at 10.5 V in; 0.89 W at the 13.33 A maximum limit (section 5) | 3 W | 8 % / 30 % |

No 50 % rule for sense parts exists in the mega prompt or SPEC; the intent's ">= 2 W" is met by both. Land patterns from the sheets: R1201 pads 3.40 x 1.80 mm, gap 3.40 mm, sense tracks from the inner pad edges (Bourns p.2); R1212 pads 2.11 (along) x 3.68 (across) mm, gap 3.18 mm (Vishay p.2), identical to the R101 / R102 footprint. Both AEC-Q200; the WSLP states "sulfur resistance by construction". Open: the K-alloy Bourns part has up to 5 nH (p.1): fast edges are over-read by the LM74910 (bench).

## 4. Isolation links, selector, jumpers

| Ref | Requirement (intent) | Proposal | LCSC | Stock | Datasheet figure | In use [calc] |
|---|---|---|---|---|---|---|
| JP101 | >= 10.6 A, <= 2 mohm | **CSS2H-2512R-1L00F**, 1.0 mohm metal strip as a link | C4175647 | 2,288 | 5 W at a 70 C terminal (`css2h-2512r-1l00f.md` p.1) | 8.44 A: 71 mW (1.4 %), 8.4 mV |
| JP1002 | >= 6.3 A, <= 2 mohm | same part | C4175647 | | | 5 A: 25 mW, 5.0 mV |
| JP1201 | 2-1: >= 2.75 A; 2-3: >= 10 A; gap stands 33.7 V | ONE of the same part on a 3-pad footprint (three 3.40 x 1.80 mm pads on a 5.20 mm pitch) | C4175647 | | | 2.2 A: 4.8 mW, 2.2 mV; bypass 8.0 A: 64 mW, 8 mV; open gap 3.40 mm |
| JP301 | solder jumper, normally open | copper only: KiCad `SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm` | none | | | microamps through 220 k |
| JP601, JP1001 | 2-pin 2.54 mm header | **PZ254V-11-02P** XFCN | C492401 | 833,960 | 3 A, -40 to +105 C (`pz254v-11-02p.md` p.1) | 3.5 mA / 0.5 mA |

**The honest limit of the link proposal:** the Bourns sheet gives a power rating, not a current rating. sqrt(5 W / 1 mohm) = 70.7 A is arithmetic, not a datasheet line; the intent asked for "a datasheet current rating". The only part in that sheet with a stated current is the tinned-copper jumper CSS2H-2512C-000 (< 0.1 mohm, 100 A, p.1), which is not in the JLC lookup. Other candidates seen, none read: WSLP25121L000FEA (1 mohm, 3 W, C844705, 4,430: same Vishay sheet as R1212, also power-rated), Milliohm HoT2512D-3W-0R (C556651, 16,354), generic 2512 0 ohm chips (no usable rating at 8 A).

What the added drop does:
- **Pi rail (`pi_rail.md` section 3):** the drop list there has the ideal-diode FET and the harness, not the link. 1.0 mohm x 5 A = 5.0 mV (5.1 mV with 1 % and 75 ppm/C over 40 C). Worst header voltage at 5 A 4.884 V becomes about 4.879 V: **margin to the 4.86 V floor 22 mV -> about 17 mV**. The 16 mV no-load margin to 5.25 V does not move. The calc must be re-run with this term.
- **Charger:** the link is outside the FB loop (R110 senses CHG_BAT), so the battery sees 8.4 mV less at the 8.44 A ceiling and the full set-point as the current tapers. No calc figure moves by more than its rounding.
- **Starlink:** 2.2 mV in 30 V; nothing.

## 5. Load pad pairs TP111, TP1001, TP1202

No purchased part. Footprint: two plated holes on a **5.08 mm pitch, drill 1.3 mm, pad 2.6 mm**, not populated, silkscreen "+" and "GND". These are the numbers of the KiCad library footprint `TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal`, read from the library file on this Mac (not from memory), so a 5.08 mm screw terminal drops in for bench work, or two wires are soldered in. Pad 1 square (the + side).

| Ref | Test current | Copper to each hole, outer 1 oz (`trace_widths.md`) | Note |
|---|---|---|---|
| TP111 | 8.5 A at 14.6 V | >= 3.5 mm (8 A row), poured | solid connection or >= 4 spokes |
| TP1001 | 5 A at 5.3 V | >= 1.8 mm (5 A row) | |
| TP1202 | 2.2 A at 30 V | >= 0.6 mm (2.2 A row) | copper gap between the pads 2.48 mm at 33.7 V [calc] |

Open: the current a 1.3 mm plated hole with a soldered wire carries is not in any repo file; the wire gauge must fit the 1.3 mm drill. SPEC 1.3 bans screw-terminal splices inside the box: the position is for the bench only and ships empty.

## 6. Small parts

| Ref | Proposal | LCSC | Class | Stock | Key datasheet facts | Check |
|---|---|---|---|---|---|---|
| BT901 | **BAT-HLD-001** TE / Linx retainer clip | C7501066 | Extended | 661 | all metal (phosphor bronze, nickel), 4.2 mm high, tabs 1.8 x 5.2 mm, 17.0 mm PCB pad = cell - (`bat-hld-001.md`) | **temperature not stated on the drawing** |
| SW1801, SW1802 | **PTS526SK15SMTR2 LFS** C&K | C2689521 | Extended | 15,962 | 12 V DC, 50 mA, -40 to 85 C, 250 gf, 200,000 operations; terminals 1-2 common, 3-4 common (`pts526.md` p.1, p.2) | 3.47 V = 29 %, < 3.5 mA = 7 % |
| D1802 | **KT-0603R** KENTO, red 0603 | C2286 | **Basic** | 8,292,006 | VF 1.8 to 2.4 V at 20 mA, 25 mA max, -40 to +85 C; terminal 1 anode (`kt-0603r.md` p.2, p.3) | R1805 stays 1 k: 0.9 to 1.5 mA [calc] |
| C1403 | **10TPB150ML** Panasonic POSCAP | C347536 | Extended | 1,577 | 150 uF, 10 V at 105 C, -55 to +105 C, 40 mohm, 2.0 A ripple, 150 uA leakage, 7.3 x 4.3 x 2.8 mm (`10tpb150ml.md`) | 5.3 V = 53 % (80 % rule); not a wet electrolytic |
| R701 | **CRCW120647R0FKEAHP** Vishay | C3008836 | Extended | 4,303 | 0.75 W, 200 V, -55 to +155 C, AEC-Q200; single pulse about 80 W at 1 ms [curve] (`crcw1206-hp.md` p.1, p.5) | 9 W surge = about 11 %; 19 mW = 2.5 % |
| C704 | **GRM1555C1H222JA01D** Murata | C385029 | Extended | 23,920 | C0G, 2200 pF 5 %, 50 V, -55 to +125 C (`grm1555c1h222ja01.md` p.1) | 2.09 to 2.31 nF inside the LM5163's 1.5 to 2.5 nF |
| J401, J431 | **Molex 39-30-1020** (D-014) | C240832 (supplier number) | not in the JLC lookup | LCSC 6,500 | 600 V; HCS 45750 terminals, 16 AWG, 2 circuits: 12.5 A (`connectors.md` slot 2, HCS-PS p.9) | 7.0 A / (12.5 x 0.8) = 70 %; 10.72 A trip = 86 % of 12.5 A |

Candidates compared and dropped:
- Coin-cell holder: MYOUNG BS-08-B2AA002 (C964790, 707): -25 to +85 C in its drawing (`connectors.md` slot 9). Q&J CR2032-BS-6-1 (C70377, 46,627): the supplier returns no datasheet, so nothing can be read. Harwin S8421-45R (C5185176): stock 2. Other MYOUNG BS-06 / BS-08 / BS-12 holders (1,000 to 2,600 each): not read.
- Buttons: Alps SKRPACE010 (C139797, 129,171): its own page says -30 to +85 C (`refs/datasheets/txt/skrpace010.txt` p.1). XKB TS-1187A-B-A-B (C318884, Basic, 597,773): not read. Omron B3U-1000P (C231329): not read.
- LED: Lite-On LTST-C191KGKT (C125098), Everlight 19-217 (C2986059): not read; the Basic part was taken.
- C1403: Panasonic OS-CON 10SVP150MX (C347568, 861): 7 mm tall, not read. Honor / Ymin / Aishi polymer parts: unknown makers or through-hole. KEMET T520 / A700: stock under 25.
- R701: Panasonic ERJ-P08F47R0V (C4215476): stock 381. Vishay RCS120647R0FKEA: 162.

**SW1801 / SW1802 pin lists changed (the one connectivity edit, forced by the part):** two logical contacts became the part's four terminals. SW1801: 1, 2 on MCU_USB_BOOT, 3, 4 on GND. SW1802: 1, 2 on MCU_RUN, 3, 4 on MCU_RUN_BTN. Same nets as before.

**QUESTION (J401 / J431 pin order, NOT changed).** Two sources disagree:
- `state/intent/B04_ports.yaml`: J401.1 = P1_PORT (port +), J401.2 = GND; "an intent choice" (same for J431).
- `state/datasheets/connectors.md` slot 2 (Molex drawing MF-RA p.1 image): circuit 1 = the bottom pin, nearest the board, planned as PORT-; circuit 2 (top) = PORT+. `B03_hub.yaml` J301 follows this sense ("pack - on the board-side circuit ... same sense as the 2-circuit dock ports").
A harness crimped to one and a board built to the other gives a reversed pack on the port. The owner picks one; block, connectors.md and harness drawing must then agree. The same question is written above J401 and J431 in the block file.

## 7. ESD parts for the NTC lines

### Dock NTC lines (J402, J432): PESD24VL1BA,115, Nexperia, C69324 (PROPOSED, NOT in the netlist)

| Candidate | LCSC | Stock | VRWM | Leakage | Clamp | Verdict |
|---|---|---|---|---|---|---|
| **PESD24VL1BA,115** Nexperia, SOD-323, bidirectional | C69324 | 19,770 | 24 V | 1 nA typ / 50 nA max at 24 V, 25 C | 40 V at 1 A, 70 V at 3 A (8/20 us) | **PROPOSED** (`pesd24vl1ba.md`, p.3, p.4) |
| PESD15VL1BA,115 Nexperia | C85378 | 36,299 | 15 V (listing) | not read | | 14.6 V = 97 % of stand-off: rejected |
| PESD24VS1UB,115 Nexperia, SOD-523 | C85382 | 88,205 | 24 V (listing) | not read | | unidirectional by its name: conducts with a reversed pack; not read |
| PESD5V0S1BL (in the library) | | | 5 V | | | conducts from a 14.6 V lead (`wing_ntc.md` section 5): rejected there |

- Stand-off: 14.6 V of either sign against 24 V = 61 %; VBR 25.4 V min, so it never conducts in a wiring fault.
- Leakage against the signal [calc from `wing_ntc.md` node levels]: source resistance 47 k in parallel with the NTC = about 4 k (70 C) to 25 k (-20 C); 50 nA gives 0.2 to 1.3 mV at the node and 0.04 to 0.22 mV at the ADC pin (signal 49 to 312 mV): under 0.1 %. No hot leakage figure is in the sheet: run the `wing_ntc.md` section 6 bench test with the part fitted.
- What stands behind the 40 to 70 V clamp: R417 / R447 limit the current to 15 mA; the ADC pin is behind 150 k with 100 nF (2.7 ms): it does not move in an ESD event [calc].
- **Four parts would be needed** (signal and return of each dock), cathode 1 on the line at the connector, cathode 2 on GND. Adding them is a netlist change: not done here. The QUESTION in `B04_ports.yaml` (line "PRT-013") stays, now with a part to point at.

### Pack A's NTC line (J101 / CHG_TS): NOT chosen
The BQ25756 TS pin is limited to 6 V and -0.3 V (`bq25756.md` p.6) and J101.1 goes straight to it. A 24 V part does not conduct at 14.6 V but clamps at 40 to 70 V: no protection for a 6 V pin. The 5 V part (PESD5V0S1BL, already in the library) protects the pin against ESD but conducts if the lead touches pack + (14.6 V), with nothing to limit the current. So the ESD part depends on the open QUESTION at J101 (a resistor in each leg plus a clamp, `wing_ntc.md` section 9): with a series resistor in the TS leg the answer is PESD24VL1BA at the connector plus a clamp at the pin; without one, PESD5V0S1BL at the pin and the lead-on-pack case accepted. A series resistor changes the TS divider: a decision for the charger block's owner.

## 8. LCSC numbers that were missing

| Ref | Part | LCSC | Class | Stock | Note |
|---|---|---|---|---|---|
| J201 | Molex 39-30-1060 | **NOT FOUND** | | | queries 39-30-1060, 39301060, 0039301060, "Molex 39-30-1060", 5569-06A2: nothing. Hand-fitted / consigned |
| J401, J431 | Molex 39-30-1020 | C240832 (supplier number, `connectors.md`) | not in the JLC lookup | LCSC 6,500 | same situation as J301 (C293510, LCSC 3,135) |
| J101, J402, J432 | BM02B-GHS-TBT(LF)(SN) | C161690 | Extended | 59,976 | |
| J1601 | BM04B-GHS-TBT(LF)(SN) | C161692 | Extended | 5,235 | |
| J1401 | BM05B-GHS-TBT(LF)(SN)**(N)** | C189891 | Extended | 32,528 | only listing; the (N) suffix is not explained in `jst_gh.txt` |
| J1701 | BM06B-GHS-TBT(LF)(SN) | C189892 | Extended | 5,531 | |
| J1402 | BM07B-GHS-TBT(LF)(SN) | C5305068 | Extended | 6,964 | C378970 = the (N) variant, 17,721 |
| U501 | INA228AIDGSR | C2887910 | Extended | 679 | above 500, thin; $6.66 |
| D202 | BZT52C12, Changjing (JSCJ), SOD-123 | C43491 | Extended | 188,787 | the maker whose sheet `bzt52c12.md` read; hongjiacheng C19077410 is Preferred but unread |

0.1 % resistors with no in-stock part at the written value:

| Ref | Written | In stock at that value | Options | Result by the calc's own formula [calc] | Consequence |
|---|---|---|---|---|---|
| R109 | 24.6k 0.1% 0603 | RT0603BRD0724K6L C861250: 15; TNPW060324K6BEEA: none | (a) **24.3k 0.1% (C136968, 24,023) + 300R 0.1% (C705763, 6,706) in series** = 24.6k | ACOV = 1.2 x 1088.0 / 24.6 = 53.07 V: unchanged | one more part and one more net in B01: a decision |
| | | | (b) 24.9k 0.1% alone (C136967, 10,682) | ACOV 52.45 V typ; minimum about 51.65 V against the 51.64 V cold Voc; ACUV 13.56 V | no margin at the cold end: not acceptable |
| | | | (c) 24.3k alone | ACOV 53.71 V typ, about 54.1 V max | over the 54 V TVS stand-off: not acceptable |
| R704 | 204k 0.1% 0603 | none | (a) 200k (C728585, 205,680) + 4.02k (C491130, 21,215) in series = 204.02k | 1.2 x (1 + 357 / 204.02) = 3.2998 V | one more part |
| | | | (b) 205k alone (C861217, 4,859) with 357k | 3.2898 V (-10 mV): rail 3.23 to 3.38 V, margin to 3.135 V 0.10 V (was 0.11) | no new part |
| | | | (c) **205k with R703 = 360k (C861347, 6,807), both 0603** | 1.2 x (1 + 360 / 205) = 3.3073 V (+7 mV): rail 3.25 to 3.40 V | no new part, both values in stock in 0603; RFB1 moves 0.8 % (CB and ripple terms of `always_on.md` sections 4, 5 to re-run) |
| R703 | 357k 0.1% 0603 | 0603: 2 (PTFR0603B357KP9) | 357k in **0805**: RT0805BRD07357KL C865422, 3,038; or option (c) above | value unchanged in 0805 | package change, or the pair change of (c) |
| R462 | 806k 0.1% (no package) | 0603: 4 | **0805: ARG05BTC8063, C2828713, 5,010** | thresholds unchanged (2.2515 / 0.2485 V) | package written into the intent as 0805 |

R109, R703 and R704 were NOT changed in the intent (they have a value and a package already; the choice needs the owner). Recommended: R109 option (a); R703 / R704 option (c).

## 9. Packages for the 57 passives that had none (54 in B04, 3 in B08)

Rule used:
1. **0402** for logic pull resistors, series and filter resistors and bypass / filter capacitors on nets that never exceed 3.47 V, where a Basic 0402 part exists.
2. **0603** for any capacitor on a net above 3.47 V, for 1 uF and larger, and for 0.1 % resistors (stock is in 0603).
3. **0805** only where the 0.1 % value is not stocked smaller (806k).
4. Capacitor voltage = at least twice the net's highest continuous voltage (the 50 % ceramic rule, applied to the continuous voltage as `derating.md` does), rounded up to a stocked Basic rating.

| Refs | Role | Net voltage (intent / calc) | 50 % rule needs | Written into the value text | Ratio | LCSC, class, stock |
|---|---|---|---|---|---|---|
| C401, C431 | LM74502 VCAP to VS | 13.9 V across (pump turn-off max, `lm74502.md` p.5) | >= 27.8 V | 0.22 uF 50 V X7R 0603 | 28 % | C344195, Extended, 480,307 (the 25 V Basic part C21120 would be 56 %) |
| C402, C432 | LM74502 VS bypass on Pn_SH | 14.6 V continuous; 26.0 V at the bus TVS clamp | >= 29.2 V | 0.1 uF 50 V X7R 0603 | 29 % (52 % during the clamp pulse) | C14663, Basic, 46,521,773 |
| C403, C433 | INA186 input filter | about 21 mV across at the trip; both ends at bus potential | | 22 nF 50 V X7R 0603 | < 1 % | C21122, Basic, 945,291 |
| C404, C407, C434, C437, C467, C468, C469 | 3.3 V bypass | 3.47 V | >= 6.94 V | 0.1 uF 16 V X7R 0402 | 22 % | C1525, Basic, 26,514,997 |
| C405, C406, C408, C409, C435, C436, C438, C439, C465, C466 | 3.3 V bypass, ADC and tap filters | <= 3.47 V | >= 6.94 V | 100 nF 16 V X7R 0402 | <= 22 % | C1525, Basic |
| C461 to C464 | REF33xx input and output, 1 uF | 3.47 / 1.25 / 2.5 V | >= 6.94 V | 1 uF 50 V X5R 0603 | 7 % | C15849, Basic, 16,457,344 |
| R402, R403, R432, R433 | INA186 input filter | no voltage across | | 10 ohm 1% 0402 | | C25077, Basic, 2,958,277 |
| R404, R415, R434, R445 | ADC series | <= 3.47 V | | 1k 1% 0402 | | C11702, Basic |
| R405, R435 | CLR_N pull-up | 3.47 V: 1.2 mW of 62.5 mW | | 10k 1% 0402 | 2 % | C25744, Basic |
| R406 / R436, R407 / R437 | EN divider | 3.47 V | | 100k 1% 0402, 200k 1% 0402 | | C25741, C25764, Basic |
| R408, R438 | OV pull-down | 3.47 V | | 1M 1% 0402 | | C26083, Basic, 2,976,312 |
| R409, R410, R439, R440 | EN / ARM pull-downs | 3.47 V: 2.6 mW | | 4.7k 1% 0402 | 4 % | C25900, Basic |
| R411, R441 | Q read-back series | 1.55 mA worst: 5 mW | | 2.2k 1% 0402 | 8 % | C25879, Basic |
| R414, R444 | port divider bottom | 1.955 V | | 66.5k 0.1% 0603 | | C2684569, Extended, **2,593** |
| R461, R463 | threshold string | 2.5 V | | 100k 0.1% 0603 | | C122538, Extended, 1,222,407 |
| R462 | threshold string | 2.5 V | | 806k 0.1% 0805 | | C2828713, Extended, 5,010 |
| R802 (B08) | ADC_AVDD series | 3.47 V | | value still TBD, package 0402 | | - |
| R1801, R1802 (B08) | USB-C CC pull-downs | 5.5 V | | value still TBD, package 0402 | | - |

Not checked: DC-bias loss of the 0402 16 V X7R parts at 3.3 V (no curve in the repo); whether the 0.1 % thin-film parts count as sulfur-resistant (REL-004). The REF33xx output capacitor type against `ref33xx.md` was not re-read for X5R: to confirm.

## 10. Every distinct passive value in the intent: proposed LCSC part

From `state/footprints.md` section 3 (lookup of 2026-11-30: same package and value, tolerance at least as tight, voltage at least as high, stock >= 500, Basic first), with the section 9 rows added. "Rating" is the supplier listing text, not a datasheet reading: no generic passive datasheet was read. Nothing from this table is written into the intent files. 130 value strings: 58 Basic, 5 Preferred, 59 Extended, 8 with no candidate.

| Kind | Value as written in the intent | Package | Qty | Refs | Rating (what the listing says) | LCSC | Maker part | Class | Stock | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| C | 0.1 uF 16 V X7R 0402 | 0402 | 9 | C502 C404 C407 C434 C437 C467 ... | 100nF 16V X7R ±10% 0402 | C1525 | CL05B104KO5NNNC | Basic | 26514997 |  |
| C | 0.1 uF 50 V X7R 0402 | 0402 | 4 | C1010 C1011 C1017 C1006 | 100nF 50V X7R ±10% 0402 | C307331 | CL05B104KB54PNC | Basic | 20333906 |  |
| C | 0.33 uF 0402 X7R 10%, >= 10 V | 0402 | 1 | C1802 | 16V 330nF X7R ±10% 0402 | C301942 | 0402B334K160NT | Extended | 21756 | value text leaves a choice open: read it |
| C | 100 nF 0402 25 V X7R 10% | 0402 | 17 | C804 C805 C807 C808 C809 C810 ... | 100nF 50V X7R ±10% 0402 | C307331 | CL05B104KB54PNC | Basic | 24005815 |  |
| C | 100 nF 16 V X7R 0402 | 0402 | 16 | C405 C406 C408 C409 C435 C436 ... | 100nF 16V X7R ±10% 0402 | C1525 | CL05B104KO5NNNC | Basic | 26514997 |  |
| C | 100 pF 50 V C0G 0402 | 0402 | 3 | C706 C1014 C1604 | 100pF 50V C0G ±5% 0402 | C1546 | 0402CG101J500NT | Basic | 2380260 |  |
| C | 15 pF 0402 50 V C0G 5% | 0402 | 2 | C819 C820 | 15pF 50V C0G ±5% 0402 | C1548 | 0402CG150J500NT | Basic | 1260033 |  |
| C | 150 pF 50 V C0G 0402 | 0402 | 1 | C1001 | 150pF 50V NP0 ±5% 0402 | C106998 | CC0402JRNPO9BN151 | Extended | 495837 |  |
| C | 3.3 nF 50 V C0G or X7R 0402 / 0603 | 0402 | 1 | C705 | 3.3nF 50V C0G ±5% 0402 | C1518207 | GRM1555C1H332JE01D | Extended | 89707 | value text leaves a choice open: read it |
| C | 33 pF 5% 50 V C0G 0402 | 0402 | 2 | C1305 C1315 | 33pF 50V C0G ±5% 0402 | C1562 | 0402CG330J500NT | Basic | 1562315 |  |
| C | 4.7 uF 0402 6.3 V X5R 20% | 0402 | 4 | C801 C802 C803 C806 | 10V 4.7uF X5R ±20% 0402 | C23733 | CL05A475MP5NRNC | Basic | 1858838 |  |
| C | 47 nF X7R 0402 | 0402 | 1 | C1012 | 47nF 50V X7R ±10% 0402 | C880605 | TCC0402X7R473K500AT | Extended | 1246481 |  |
| C | 0.1 uF 10% 100 V X7R 0603 | 0603 | 6 | C1201 C1202 C1204 C1223 C1224 C1225 | 100V 100nF X7R ±10% 0603 | C15725 | CL10B104KC8NNNC | Extended | 1440458 |  |
| C | 0.1 uF 10% X7R 0603 | 0603 | 1 | C1207 | 100nF 50V X7R ±10% 0603 | C14663 | CC0603KRX7R9BB104 | Basic | 46521773 |  |
| C | 0.1 uF 10% X7R 0603, >= 25 V | 0603 | 1 | C1217 | 100nF 50V X7R ±10% 0603 | C14663 | CC0603KRX7R9BB104 | Basic | 46521773 | value text leaves a choice open: read it |
| C | 0.1 uF 100 V X7R 0603 | 0603 | 1 | C302 | 100V 100nF X7R ±10% 0603 | C15725 | CL10B104KC8NNNC | Extended | 1440458 |  |
| C | 0.1 uF 50 V X7R 0603 | 0603 | 5 | C501 C602 C402 C432 C1013 | 100nF 50V X7R ±10% 0603 | C14663 | CC0603KRX7R9BB104 | Basic | 46521773 |  |
| C | 0.22 uF 50 V X7R 0603 | 0603 | 3 | C601 C401 C431 | 220nF 50V X7R ±10% 0603 | C344195 | TCC0603X7R224K500CT | Extended | 480307 |  |
| C | 0.47 uF 50 V X7R 0603 | 0603 | 1 | C301 | 470nF 50V X7R ±10% 0603 | C513577 | CC0603KRX7R9BB474 | Extended | 1756610 |  |
| C | 1 uF 10% X7R 0603, >= 16 V | 0603 | 1 | C1219 | 1uF 25V X7R ±10% 0603 | C29936 | CL10B105KA8NNNC | Extended | 2681454 | value text leaves a choice open: read it |
| C | 1 uF 16 V X7R 0603 | 0603 | 1 | C1603 | 16V 1uF X7R ±10% 0603 | C93816 | 0603B105K160NT | Extended | 633386 |  |
| C | 1 uF 50 V X5R 0603 | 0603 | 4 | C461 C462 C463 C464 | 1uF 50V X5R 10% 0603 | C15849 | CL10A105KB8NNNC | Basic | 16457344 |  |
| C | 100 nF 10% 10 V X7R 0603 | 0603 | 2 | C134 C135 | 100nF 50V X7R ±10% 0603 | C14663 | CC0603KRX7R9BB104 | Basic | 50349394 |  |
| C | 100 nF 10% 100 V X7R 0603 | 0603 | 7 | C112 C114 C116 C117 C126 C130 ... | 100V 100nF X7R ±10% 0603 | C15725 | CL10B104KC8NNNC | Extended | 1440458 |  |
| C | 100 nF 10% 25 V X7R 0603 | 0603 | 2 | C118 C119 | 100nF 50V X7R ±10% 0603 | C14663 | CC0603KRX7R9BB104 | Basic | 50349394 |  |
| C | 100 nF 10% X7R 0603 | 0603 | 3 | C1208 C1303 C1313 | 100nF 50V X7R ±10% 0603 | C14663 | CC0603KRX7R9BB104 | Basic | 46521773 |  |
| C | 100 pF 0603 | 0603 | 1 | C1218 | 100pF 50V C0G ±5% 0603 | C14858 | CL10C101JB8NNNC | Basic | 5011436 | dielectric not stated in the intent |
| C | 100 pF 5% 50 V C0G 0603 | 0603 | 1 | C1215 | 100pF 50V C0G ±5% 0603 | C14858 | CL10C101JB8NNNC | Basic | 5011436 |  |
| C | 120 pF 5% 50 V C0G 0603 | 0603 | 1 | C1222 | 120pF 50V NP0 ±5% 0603 | C107035 | CC0603JRNPO9BN121 | Extended | 991702 |  |
| C | 2.2 nF 100 V X7R 0603 | 0603 | 1 | C1236 (DNP) | 100V 2.2nF X7R ±10% 0603 | C113804 | CC0603KRX7R0BB222 | Extended | 125678 | DNP: C1236 |
| C | 22 nF 10% 100 V X7R 0603 | 0603 | 1 | C303 | 100V 22nF X7R ±10% 0603 | C313105 | CC0603KRX7R0BB223 | Extended | 72952 |  |
| C | 22 nF 10% X7R 0603, >= 16 V | 0603 | 2 | C1304 C1314 | 22nF 50V X7R ±10% 0603 | C21122 | CL10B223KB8NNNC | Basic | 945680 | value text leaves a choice open: read it |
| C | 22 nF 50 V X7R 0603 | 0603 | 2 | C403 C433 | 22nF 50V X7R 10% 0603 | C21122 | CL10B223KB8NNNC | Basic | 945291 |  |
| C | 3.3 nF 10% 100 V X7R 0603 | 0603 | 1 | C603 | 100V 3.3nF X7R ±10% 0603 | C113805 | CC0603KRX7R0BB332 | Extended | 21606 |  |
| C | 33 nF 10% 100 V X7R 0603 | 0603 | 1 | C1206 | 100V 33nF X7R ±10% 0603 | C576851 | CC0603KRX7R0BB333 | Extended | 9120 |  |
| C | 33 pF 100 V C0G 0603, placeholder value | 0603 | 2 | C132 (DNP) C133 (DNP) | 100V 33pF NP0 ±5% 0603 | C576807 | CC0603JRNPO0BN330 | Extended | 22801 | value text leaves a choice open: read it; DNP: C132 C133 |
| C | 4.7 uF 10% X7R or X6S, >= 16 V, 0603 or 0805 | 0603 | 1 | C1216 | 16V 4.7uF X7R ±10% 0603 | C389010 | GRM188Z71C475KE21D | Extended | 98216 | value text leaves a choice open: read it |
| C | 47 nF 10% 50 V X7R 0603 | 0603 | 1 | C305 | 47nF 50V X7R ±10% 0603 | C1622 | CL10B473KB8NNNC | Basic | 1436837 |  |
| C | 470 nF 10% 16 V X7R 0603 | 0603 | 2 | C115 C129 | 25V 470nF X7R ±10% 0603 | C1623 | CL10B474KA8NNNC | Basic | 817738 |  |
| C | 470 pF 5% 50 V C0G 0603 | 0603 | 1 | C1220 | 470pF 50V NP0 ±5% 0603 | C106211 | CC0603JRNPO9BN471 | Extended | 169005 |  |
| C | 6.8 nF 10% 50 V C0G or X7R 0603 | 0603 | 1 | C1221 | 50V 6.8nF C0G ±5% 0603 | C162241 | GRM1885C1H682JA01D | Extended | 42355 | value text leaves a choice open: read it |
| C | 68 nF 10% X7R 0603, >= 16 V | 0603 | 1 | C1205 | 50V 68nF X7R ±10% 0603 | C31658 | CL10B683KB8NNNC | Preferred | 101071 | value text leaves a choice open: read it |
| C | 0.47 uF 10% 50 V X7R 0805 | 0805 | 1 | C1203 | 470nF 50V X7R ±10% 0805 | C13967 | CL21B474KBFNNNE | Basic | 939227 |  |
| C | 1 uF 10% 100 V X7R 0805 | 0805 | 6 | C113 C1214 C1301 C1311 C1302 C1312 | 100V 1uF X7R ±10% 0805 | C5370002 | CC0805KKX7R0BB105 | Extended | 284307 |  |
| C | 10 uF 0805 16 V X5R 10% | 0805 | 1 | C818 | 10uF 25V X5R ±10% 0805 | C15850 | CL21A106KAYNNNE | Basic | 3710191 |  |
| C | 10 uF 10 V X7R 0805 | 0805 | 1 | C1602 | 10V 10uF X7R ±20% 0805 | C5189822 | CS2012X7R106M100NRE | Extended | 157941 |  |
| C | 10 uF 16 V X7R 0805 | 0805 | 1 | C1402 | 10uF 16V X7R ±10% 0805 | C95841 | CL21B106KOQNNNE | Extended | 248832 |  |
| C | 4.7 uF 10% 25 V X7R 0805 | 0805 | 3 | C120 C121 C304 | 25V 4.7uF X7R ±10% 0805 | C354262 | CC0805KKX7R8BB475 | Extended | 626597 |  |
| R | 0R 0402 | 0402 | 3 | R804 R1005 R1006 | 0Ω 50V 62.5mW Thick Film Resistor ±1% ±800ppm/℃ 0402 | C17168 | 0402WGF0000TCE | Basic | 11691449 |  |
| R | 1.00k 0.1% 0402 or 0603 | 0402 | 1 | R1020 | 1kΩ 50V 62.5mW Thin Film Resistor ±0.1% ±25ppm/℃ 0402 | C852624 | RT0402BRD071KL | Extended | 470369 | value text leaves a choice open: read it |
| R | 10 ohm 1% 0402 | 0402 | 4 | R402 R403 R432 R433 | 10 ohm 1% 62.5 mW 50 V thick film 0402 (listing) | C25077 | 0402WGF100JTCE | Basic | 2958277 |  |
| R | 10.0k 0.1% 0402 or 0603 | 0402 | 1 | R1003 | 10kΩ 50V 62.5mW Thin Film Resistor ±0.1% ±25ppm/℃ 0402 | C190095 | RT0402BRD0710KL | Extended | 1953429 | value text leaves a choice open: read it |
| R | 100k 1% 0402 | 0402 | 7 | R406 R436 R709 R1804 (DNP) R1008 R1014 ... | 100kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C25741 | 0402WGF1003TCE | Basic | 10695066 | DNP: R1804 |
| R | 10k 1% 0402 | 0402 | 17 | R504 R405 R435 R805 (DNP) R809 R810 ... | 10kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C25744 | 0402WGF1002TCE | Basic | 30158992 | DNP: R805 |
| R | 1M 1% 0402 | 0402 | 2 | R408 R438 | 1 Mohm 1% 62.5 mW 50 V thick film 0402 (listing) | C26083 | 0402WGF1004TCE | Basic | 2976312 |  |
| R | 1k 1% 0402 | 0402 | 14 | R602 R404 R415 R434 R445 R803 ... | 1kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C11702 | 0402WGF1001TCE | Basic | 24720747 |  |
| R | 1k 1% 0402 (at most 3.47 mA even with Vf = 0; with KT-0603R, PROPOSED 2026-11-30: 0.9 to 1.5 mA at 3.3 V for VF 2.4 to 1.8 V, the 20 mA figures, kt-0603r.md p.3) | 0402 | 1 | R1805 | 1 kohm 1% 62.5 mW 50 V thick film 0402 | C11702 | 0402WGF1001TCE | Basic | 24720747 | same part as the other 1k 1% 0402 |
| R | 2.2k 1% 0402 | 0402 | 3 | R411 R441 R1022 | 2.2kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C25879 | 0402WGF2201TCE | Basic | 3857746 |  |
| R | 200k 1% 0402 | 0402 | 4 | R407 R437 R1009 R1604 | 200kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C25764 | 0402WGF2003TCE | Basic | 2984667 |  |
| R | 210k 1% 0402 | 0402 | 1 | R1601 | 210kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C2998176 | FRC0402F2103TS | Extended | 470229 |  |
| R | 27.4k 1% 0402 | 0402 | 1 | R702 | 27.4kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C5159682 | FRC0402F2742TS | Extended | 214203 |  |
| R | 27R 1% 0402 | 0402 | 2 | R807 R808 | 27Ω 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C25100 | 0402WGF270JTCE | Extended | 549268 |  |
| R | 3.9k 1% 0402 | 0402 | 2 | R1101 R1102 | 3.9kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C51721 | 0402WGF3901TCE | Preferred | 361689 |  |
| R | 330R 1% 0402 | 0402 | 1 | R1021 | 330Ω 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C25104 | 0402WGF3300TCE | Basic | 1900214 |  |
| R | 33R 1% 0402 | 0402 | 1 | R801 | 33Ω 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C25105 | 0402WGF330JTCE | Basic | 3790737 |  |
| R | 4.7k 1% 0402 | 0402 | 12 | R601 R409 R410 R439 R440 R1007 ... | 4.7kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C25900 | 0402WGF4701TCE | Basic | 11559110 |  |
| R | 47 ohm 1% 0402 | 0402 | 2 | R1607 R1608 | 47Ω 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C25118 | 0402WGF470JTCE | Preferred | 1224398 |  |
| R | 49.9R 1% 0402 | 0402 | 1 | R1004 | 49.9Ω 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C25120 | 0402WGF499JTCE | Basic | 1008591 |  |
| R | 52.3k 1% 0402 | 0402 | 1 | R1401 | 50V 52.3kΩ 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | C26982 | 0402WGF5232TCE | Extended | 568573 |  |
| R | 75.0k 0.1% 0402 or 0603 | 0402 | 1 | R1002 | 25V 62.5mW 75kΩ Thin Film Resistor ±0.1% ±25ppm/℃ 0402 | C319479 | AR02BTC7502 | Extended | 22072 | value text leaves a choice open: read it |
| R | TBD (USB Type-C Rd; no source in the repo), 0402 | 0402 | 2 | R1801 R1802 | - | - | - | - | - | no value yet: nothing to look up |
| R | TBD (no sourced value; 0R until calculated: ADC_AVDD must stay >= 2.97 V, DS p.1342), 0402 | 0402 | 1 | R802 | - | - | - | - | - | no value yet: nothing to look up |
| R | 0R 0603 | 0603 | 9 | R129 R130 R131 R132 R133 R134 ... | 0Ω 100mW 75V Thick Film Resistor ±1% 0603 | C21189 | 0603WAF0000T5E | Basic | 13877141 |  |
| R | 1.8k 5% 0603 | 0603 | 2 | R137 R138 | 1.8kΩ 100mW 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C4177 | 0603WAF1801T5E | Basic | 410785 |  |
| R | 10 ohm 1% 0603 | 0603 | 2 | R502 R503 | 100mW 10Ω 75V Thick Film Resistor ±1% ±400ppm/℃ 0603 | C22859 | 0603WAF100JT5E | Basic | 5264990 |  |
| R | 100R 1% 0603 | 0603 | 1 | R1214 | 100mW 100Ω 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C22775 | 0603WAF1000T5E | Basic | 12447455 |  |
| R | 100k 0.1% 0603 | 0603 | 2 | R461 R463 | 100k 0.1% 25 ppm thin film 100 mW 75 V 0603 | C122538 | RT0603BRD07100KL | Extended | 1222407 |  |
| R | 100k 1% 0603 | 0603 | 2 | R1207 R1222 | 100kΩ 100mW 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C25803 | 0603WAF1003T5E | Basic | 13442954 |  |
| R | 10R 1% 0603 | 0603 | 5 | R103 R104 R105 R106 R127 | 100mW 10Ω 75V Thick Film Resistor ±1% ±400ppm/℃ 0603 | C22859 | 0603WAF100JT5E | Basic | 5264990 |  |
| R | 10k 1% 0603 | 0603 | 15 | R115 R140 (DNP) R121 (DNP) R123 R124 R125 ... | 100mW 10kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C25804 | 0603WAF1002T5E | Basic | 38166052 | DNP: R140 R121 |
| R | 133k 1% 0603 | 0603 | 1 | R118 | 100mW 133kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C2933141 | FRC0603F1333TS | Extended | 44948 |  |
| R | 14.3k 1% 0603 | 0603 | 1 | R1218 | 100mW 14.3kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C2933145 | FRC0603F1432TS | Extended | 182731 |  |
| R | 15.0k 0.1% 0603 | 0603 | 2 | R1216 R1217 | 100mW 15kΩ 75V Thin Film Resistor ±0.1% ±25ppm/℃ 0603 | C326733 | RT0603BRD0715KL | Extended | 251151 |  |
| R | 150k 1% 0603 | 0603 | 2 | R418 R448 | 100mW 150kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C22807 | 0603WAF1503T5E | Basic | 734117 |  |
| R | 16.5k 1% 0603 | 0603 | 1 | R114 | 100mW 16.5kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C2933155 | FRC0603F1652TS | Extended | 44387 |  |
| R | 18.2k 1% 0603 | 0603 | 2 | R1302 R1312 | 100mW 18.2kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C2933164 | FRC0603F1822TS | Extended | 217117 |  |
| R | 1M 1% 0603 | 0603 | 1 | R202 | 100mW 1MΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C22935 | 0603WAF1004T5E | Basic | 5057367 |  |
| R | 1k 1% 0603 | 0603 | 7 | R603 R1203 R1206 R1209 R1227 R1305 ... | 100mW 1kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C21190 | 0603WAF1001T5E | Basic | 34910721 |  |
| R | 2.2M 1% 0603 | 0603 | 1 | R307 | 100mW 2.2MΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C22938 | 0603WAF2204T5E | Preferred | 144859 |  |
| R | 2.87k 1% 0603 | 0603 | 1 | R117 | 100mW 2.87kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C2933189 | FRC0603F2871TS | Extended | 180556 |  |
| R | 204k 0.1% 0603 | 0603 | 1 | R704 | - | - | - | - | - | (!) no in-stock row met the filters |
| R | 220k 1% 0603 | 0603 | 3 | R305 R308 R309 | 100mW 220kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C22961 | 0603WAF2203T5E | Basic | 795797 |  |
| R | 226k 1% 0603 | 0603 | 1 | R120 | 100mW 226kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C103432 | RTT032263FTP | Extended | 43495 |  |
| R | 24.6k 0.1% 0603 | 0603 | 1 | R109 | - | - | - | - | - | (!) no in-stock row met the filters |
| R | 24.9k 1% 0603 | 0603 | 1 | R1204 | 100mW 24.9kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C137761 | RC0603FR-0724K9L | Extended | 1627724 |  |
| R | 249k 1% 0603 | 0603 | 1 | R708 | 100mW 249kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C2933177 | FRC0603F2493TS | Extended | 524297 |  |
| R | 3.3M 1% 0603 | 0603 | 1 | R306 | 100mW 3.3MΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C2933199 | FRC0603F3304TS | Extended | 308203 |  |
| R | 32.0k 0.1% 0603 | 0603 | 1 | R111 | 32kΩ 50V 62.5mW Thin Film Resistor ±0.1% ±25ppm/℃ 0603 | C304066 | AR03BTC3202 | Extended | 13233 |  |
| R | 33k 1% 0603 | 0603 | 2 | R419 R449 | 100mW 33kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C4216 | 0603WAF3302T5E | Basic | 2548740 |  |
| R | 357k 0.1% 0603 | 0603 | 1 | R703 | - | - | - | - | - | (!) no in-stock row met the filters |
| R | 4.32k 1% 0603 | 0603 | 1 | R1205 | 100mW 4.32kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C2933221 | FRC0603F4321TS | Extended | 39150 |  |
| R | 4.7M 1% 0603 | 0603 | 1 | R311 | 100mW 4.7MΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C23163 | 0603WAF4704T5E | Preferred | 157615 |  |
| R | 4.7k 1% 0603 | 0603 | 10 | R113 R116 R122 R417 R447 R1211 ... | 100mW 4.7kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C23162 | 0603WAF4701T5E | Basic | 17358591 |  |
| R | 470k 1% 0603 | 0603 | 1 | R310 | 100mW 470kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C23178 | 0603WAF4703T5E | Basic | 786737 |  |
| R | 47k 1% 0603 | 0603 | 2 | R416 R446 | 100mW 47kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C25819 | 0603WAF4702T5E | Basic | 4427486 |  |
| R | 49.9R 1% 0603 | 0603 | 1 | R1202 | 100mW 49.9Ω 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C23185 | 0603WAF499JT5E | Basic | 985869 |  |
| R | 49.9k 1% 0603 | 0603 | 1 | R1215 | 100mW 49.9kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C23184 | 0603WAF4992T5E | Basic | 1216422 |  |
| R | 5.36k 1% 0603 | 0603 | 2 | R1301 R1311 | 100mW 5.36kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C25973 | 0603WAF5361T5E | Extended | 24673 |  |
| R | 523k 1% 0603 | 0603 | 1 | R112 | 100mW 523kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C5126197 | FRC0603F5233TS | Extended | 113245 |  |
| R | 56k 1% 0603 | 0603 | 1 | R1221 | 100mW 56kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C23206 | 0603WAF5602T5E | Basic | 547135 |  |
| R | 6.34k 1% 0603 | 0603 | 1 | R1208 | 100mW 6.34kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | C23087 | 0603WAF6341T5E | Extended | 34016 |  |
| R | 63.4k 0.1% 0603 | 0603 | 1 | R108 | 100mW 63.4kΩ 75V Thin Film Resistor ±0.1% ±25ppm/℃ 0603 | C2684568 | ARG03BTC6342 | Extended | 9680 |  |
| R | 66.5k 0.1% 0603 | 0603 | 2 | R414 R444 | 66.5k 0.1% 25 ppm thin film 100 mW 75 V 0603 | C2684569 | ARG03BTC6652 | Extended | 2593 |  |
| R | 9.09k 1% 0603 | 0603 | 1 | R119 | 100mW 75V 9.09kΩ Thick Film Resistor ±1% ±100ppm/℃ 0603 | C2930134 | FRC0603F9091TS | Extended | 35040 |  |
| R | TBD pending the button's datasheet (may be 0 ohm), 0603 | 0603 | 1 | R1702 | - | - | - | - | - | value text leaves a choice open: read it |
| R | TBD pending the button's datasheet, 0603 | 0603 | 1 | R1701 | - | - | - | - | - | value text leaves a choice open: read it |
| R | 0R 0805 | 0805 | 1 | R128 | 0Ω 125mW 150V Thick Film Resistor ±1% ±800ppm/℃ 0805 | C17477 | 0805W8F0000T5E | Basic | 3420827 |  |
| R | 121k 1% 0805 | 0805 | 1 | R705 | 121kΩ 125mW 150V Thick Film Resistor ±1% ±100ppm/℃ 0805 | C2933296 | FRC0805F1213TS | Extended | 11147 |  |
| R | 215k 0.1% 0805 | 0805 | 4 | R412 R413 R442 R443 | 125mW 150V 215kΩ Thin Film Resistor ±0.1% ±25ppm/℃ 0805 | C2441256 | ARG05BTC2153N | Extended | 4906 |  |
| R | 249k 0.1% 0805 | 0805 | 1 | R110 | 130mW 150V 249kΩ Thin Film Resistor ±0.1% ±10ppm/℃ 0805 | C7470230 | PTFR0805B249KN9 | Extended | 12351 |  |
| R | 499k 1% 0805 | 0805 | 2 | R706 R707 | 125mW 150V 499kΩ Thick Film Resistor ±1% ±100ppm/℃ 0805 | C17721 | 0805W8F4993T5E | Extended | 123740 |  |
| R | 806k 0.1% 0805 | 0805 | 1 | R462 | 806k 0.1% thin film 0805 (listing) | C2828713 | ARG05BTC8063 | Extended | 5010 |  |
| R | 100k 1%, working voltage >= 100 V (1206, or 2 x 49.9k 0805) | 1206 | 1 | R201 | 100kΩ 200V 250mW Thick Film Resistor ±1% ±100ppm/℃ 1206 | C17900 | 1206W4F1003T5E | Basic | 916459 | value text leaves a choice open: read it |
| R | 10R 1% 1206 0.75 W | 1206 | 1 | R139 (DNP) | 10Ω 200V 250mW Thick Film Resistor ±1% ±400ppm/℃ 1206 | C17903 | 1206W4F100JT5E | Basic | 1508472 | (!) listing is 0.25 W, the intent asks 0.75 W: not a match; DNP: R139 |
| R | 10k 1% 1206, 0.25 W, 200 V class | 1206 | 1 | R1226 | 10kΩ 200V 250mW Thick Film Resistor ±1% ±100ppm/℃ 1206 | C17902 | 1206W4F1002T5E | Basic | 1930250 |  |
| R | 1M 0.1%, working voltage >= 100 V (1206, or 2 x 499k 0.1% 0805) | 1206 | 1 | R107 | 1MΩ 200V 250mW Thin Film Resistor ±0.1% ±25ppm/℃ 1206 | C309662 | RT1206BRD071ML | Extended | 43181 | value text leaves a choice open: read it |
| R | 2.2k 1% 1206 | 1206 | 2 | R420 R450 | 2.2kΩ 200V 250mW Thick Film Resistor ±1% ±100ppm/℃ 1206 | C2930413 | FRC1206F2201TS | Extended | 579109 |  |
| R | 3.3R 0.75 W 1206, placeholder value | 1206 | 2 | R135 (DNP) R136 (DNP) | 200V 250mW 3.3Ω Thick Film Resistor ±200ppm/℃ ±5% 1206 | C2907471 | FRC1206J3R3 TS | Extended | 639264 | value text leaves a choice open: read it; (!) listing is 0.25 W, the intent asks 0.75 W: not a match; DNP: R135 R136 |
| R | 4.7k 1% 1206, 0.25 W | 1206 | 1 | R303 | 200V 250mW 4.7kΩ Thick Film Resistor ±1% ±100ppm/℃ 1206 | C17936 | 1206W4F4701T5E | Basic | 1703511 |  |
| R | 2R 0.5 W 1210 | 1210 | 1 | R1225 (DNP) | 200V 2Ω 500mW Thick Film Resistor ±1% ±200ppm/℃ 1210 | C2999610 | FRC1210F2R00TS | Extended | 229719 | DNP: R1225 |

Rows that still need a decision: the 8 with "-" (24.6k, 204k, 357k: section 8; five TBD values); "10R 1% 1206 0.75 W" and "3.3R 0.75 W 1206" (DNP snubber positions: the listed parts are 0.25 W, not a match; the CRCW1206-HP series of R701 is 0.75 W in 1206 and has these values, not looked up); thin stock: 66.5k 0.1% 0603 (2,593), 215k 0.1% 0805 (4,906).

---

## Still not chosen

| Ref | What | Why it is open |
|---|---|---|
| J201 | LCSC number for Molex 39-30-1060 | not in the JLC lookup under any spelling; no supplier number in the repo |
| J401, J431, J301 | JLC assembly of the Mini-Fit Jr headers | supplier numbers exist (C240832, C293510) but the JLC assembly lookup returns nothing: hand-fit or consign |
| J401, J431 | pin order | QUESTION in section 6: block file against connectors.md slot 2 / J301 |
| Q401, Q402, Q431, Q432 | calc re-run | `port_switch.py` still has the SQJA36EP constants |
| JP101, JP1002, JP1201 | a link with a datasheet CURRENT rating | the proposed part is power-rated (70.7 A is arithmetic); the 100 A jumper of the same sheet is not stocked |
| JP1002 | `pi_rail.md` re-run | 5 mV more drop: margin 22 -> about 17 mV |
| BT901 | -40 C on paper | the proposed clip's drawing states no temperature; product spec 108-1691 not in the repo; stock 661 |
| D1204 | surge level | not defined; over the 80 % rule above about 23.5 A |
| D1201, D1301, D1302 | -0.3 V pin limits | no Schottky meets them at these currents; bench capture |
| ESD, dock NTC lines | adding four PESD24VL1BA to B04 | netlist change, needs the owner; hot leakage not in the sheet |
| ESD, pack A NTC line (J101) | part | depends on the open TS-protection circuit (QUESTION at J101) |
| R109 | 24.6k 0.1% | stock 15; series pair 24.3k + 300R proposed, needs a part added |
| R703, R704 | 357k / 204k 0.1% 0603 | stock 2 / none; 360k + 205k proposed (3.307 V), or 357k in 0805 with 200k + 4.02k |
| R802 | value | no sourced value (ADC_AVDD filter) |
| R1801, R1802 | value | USB Type-C Rd: no source in the repo |
| R1701, R1702 | value | wait for the panel button's datasheet |
| R135, R136, R139 | 0.75 W 1206 parts (DNP) | listed candidates are 0.25 W |
| J1401 | (N) suffix of the only stocked BM05B | not explained in the GH sheet |
| TP111, TP1001, TP1202 | current capacity of a 1.3 mm plated hole | no repo source |
| several | figures marked "to confirm on the rendered page" in the new datasheet files | **DONE 2026-11-30 (second pass): every such figure was read on the rendered page and the summary files say "confirmed on the rendered page p.N" beside it.** Corrected: BSC014N06NS safe operating area (16.2 A for 1 ms and 3.05 A for 10 ms at 14.6 V, not 25 and 4.5; the 100 us line is 170 A), BAS21 maximum leakage at 70 C (1.7 uA at 200 V, not 1.2), KT-0603R pad width (not dimensioned; drawn 0.70 mm). Confirmed without change: SS54 outline, BAT54HT1G and PESD24VL1BA footprints, PTS526 land numbers, 10TPB150ML row, CRCW-HP pads and pulse voltage, PZ254V hole (1.02 mm), ADS1115 tables, BAT-HLD-001 drawing. Still not in any sheet: land patterns for SS54, 5.0SMDJ36A and 10TPB150ML; a maximum SS54 leakage or forward drop at the currents and voltages used; BAT-HLD-001 temperature range. `port_switch.md`, `spares.md` and `derating.md` regenerated; `battery_input_stage`, `battery_side`, `wing_ntc` and `boost_lm5123` still carry the earlier readings (not re-run) |
