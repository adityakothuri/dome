# B1_pv_entry, run 2: independent block review (harsh audit, 18 Dec 2026)

Reviewer: independent block reviewer, run 2. Did not read audit/reviews/*run1*, state/CRITIC/, audit/AUDIT_REPORT.md.
Calcs: `audit/tools/calcs_B1_pv_entry_run2.py` (run it; result lines are tagged `[Cx.y]` and cited below as `calc Cx.y`).
Datasheet page numbers are PDF pages of the files in `refs/datasheets/` (bq25756.pdf PDF page = printed page).

## 1. Scope and what was checked

Block: sheet 03_pv_input (schematic.pdf p.3) and sheet 04_charger_input (p.4); 43 parts, 45 nets (`audit/blocks/B1_pv_entry.txt`).

Signal path traced J201 pin by pin to the BQ25756 input pins:
- J201.3 -> PV_CONN_P -> F201 -> PV_POS -> {D201/D204 bidir TVS to PV_NEG, D206 uni TVS to GND, D207 Schottky GND->PV_POS, C101/C102/C103/C160 bulk, R201 gate feed, R203/D203 fast turn-off, R182 -> CHG_VACP -> U101.32/33 (+C113, C114, D110, R107 divider), R103 -> CHG_ACP -> U101.30 (+C115, C116, D111), R101 (2 mohm shunt) -> CHG_VIN -> {C104-C107, R104 -> CHG_ACN -> U101.29 (+C115, C117, D112), Q101 drain (sheet 05)}}.
- J201.1 -> PV_NEG -> Q201 drain (source = GND), D205 bidir TVS to GND, D201/D204 return, TP202.
- Divider R107/R108/R109 -> CHG_ACUV (U101.34), CHG_ACOV (U101.35).

Method: netlist (`audit/raw/netlist.xml` via the block file), the schematic PDF pages, read-only parse of `kicad/dome-a-core/dome-a-core.kicad_pcb` (footprint pads, tracks, zones, vias of every block net), `audit/raw/drc.json` / `erc.json` (no ERC and no DRC error on any block net; only silk-clipping warnings on the polymer caps), and the datasheets of the exact orderable parts. For every part the question was "what kills it, and can it happen here".

Topics covered (as requested): reverse string polarity; surge on the 80 m cable with no earth (line-to-line, common mode, negative); TVS standoff vs Voc and clamp vs the BQ25756 85 V abs max; F201 rating, I2t and breaking capacity; input capacitors (voltage, DC bias, ripple, rush); ACUV/ACOV thresholds with tolerance; night backfeed and leakage; battery unplugged with PV present (input side); J201 current and keying; ESD; RAC_SNS value and Kelvin connection (layout checked).

## 2. Pin tables

### U101 BQ25756RRVR, unit A (sheet 04). Datasheet bq25756.pdf Table 4-1 p.3-5, abs max p.6, ROC p.7
Footprint copper-lcsc:TQFN-36_L6.0-W5.0: pad order checked counter-clockwise 1..36, EP 37 = GND, 3.5 x 4.5 mm (package RRV0036A p.80: body 4.9-5.1 x 5.9-6.1, EP 3.5-3.7 x 4.5-4.7). Pads 29-36 on one 5 mm edge in the order 29 ACN, 30 ACP, 31 NC, 32 VAC, 33 VAC, 34 ACUV, 35 ACOV, 36 FSW_SYNC: matches Figure 4-1 p.3.

| Pin | DS name / function | Net | Datasheet requires | Verdict | Citation |
|---|---|---|---|---|---|
| 29 | ACN, input-sense negative | /04_charger_input/CHG_ACN (R104 10 R from CHG_VIN = converter side of R101; C115 470 nF to ACP; C117 100 nF to GND; D112 K) | sense resistor negative side; 0.47 uF ACN-ACP; optional 0.1 uF to PGND; -0.3..85 V; ACP-ACN +/-0.3 V | OK (polarity right: ACN on the converter side). Surge: see B1-001, B1-004 | p.5, p.6, Fig 7-1 p.59 |
| 30 | ACP, input-sense positive | CHG_ACP (R103 10 R from PV_POS = source side; C116 100 nF to GND; D111 K) | Kelvin to the shunt pad centre (p.72); 0.1 uF to PGND | SUSPECT: its Kelvin trace also carries the VAC pin supply current (B1-003) | p.5, p.72 |
| 31 | NC | unconnected (no-connect flag; pad has no copper attached) | leave floating, do not tie to PGND | OK | p.5 |
| 32 | VAC | CHG_VACP | 1 uF pin to PGND; pins 32/33 one input | OK (C113 1 uF + C114 100 nF at the pins). R182 10 R in series is not in TI's Fig 7-1 (design deviation D-069): passes the IC supply current, so all CHG_VACP thresholds sit 10-210 mV above PV_POS (calc C1.7). C113 effective C at bias UNVERIFIABLE (B1-006) | p.5, p.7 CVAC, p.59 |
| 33 | VAC (IC bias input) | CHG_VACP | "Pin 33 is the input bias to power the IC, and ACOV/ACUV resistor divider must be connected relative to pin 33" | OK electrically; the divider top actually tees off at R182's output (In3, 181.44 / 29.64 mm), about 12 mm of 0.3 mm track upstream of the pins: under 1 mV error. The sheet note claims "routed from the pin 33 pad only": not true (B1-010) | p.5 |
| 34 | ACUV | CHG_ACUV (R107 / R108 junction) | divider VAC-ACUV-ACOV-PGND; VREF_ACUV 1.095/1.1/1.106 V; VACUV_DPM 1.198/1.210/1.222 V; abs max 85 V | OK: trip 8.10 / 8.15 / 8.21 V, DPM floor 8.86 / 8.96 / 9.07 V (calc C1.3, C1.4); pin sees 11.8 V at the 87.1 V clamp (C1.6). Consequence of the low floor: B1-005 | p.8, p.10, p.20 eq. 2 |
| 35 | ACOV | CHG_ACOV (R108 / R109 junction) | VREF_ACOV 1.184/1.2/1.206 V | OK: trip 52.34 / 53.15 / 53.52 V, release about 50.9 V (hysteresis typ only) (C1.1, C1.2). Margin 0.70 V over the ASSUMED cold Voc (B1-007) | p.8, p.20 eq. 1 |
| 1-28, 36, 37 | other units (sheets 05/06/07) | see block file | | not in this block's scope (B2); nets cross-checked only: 17/22/37 = GND, 15/16 NC floating (OK p.4) | p.3-5 |

### Q201 BSC070N10LS5ATMA1 (reverse-polarity FET in the PV return). bsc070n10ls5.pdf p.1 pinout, p.3-5 ratings
| Pin | DS | Net | Requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1, 2, 3 | Source | GND | | OK | p.1 |
| 4 | Gate | PV_Q_G (R201 100 k from PV_POS, R202 1 M to GND, D202 12 V zener to GND, D203 to PV_Q_D) | VGS +/-20 V; VGS(th) 1.1/1.7/2.3 V | OK: on from 2.5 V of string, 4.5 V gate at 5 V string, clamped <= 12.7 V (calc C2.1, C2.2) | p.3, p.4 |
| 5-8 + tab | Drain | PV_NEG | VDS 100 V | OK in normal and reversed string (52 V, C2.3); 87 % at the 87.1 V clamp (designer exception) | p.4 |
Footprint dome-a-local PG-TDSON-8: pad map matches p.1; land differs slightly from Infineon Fig 2 p.11 (S/G-to-drain gap 1.39 mm vs 1.25 mm, drain pad 4.56 mm vs 4.41 mm): acceptable.

### Discrete semiconductors, pin to net
| Part | Pin: DS name -> net | Verdict | Citation |
|---|---|---|---|
| D207 FSV12100V TO-277A | 1 A -> GND, 2 A -> GND, 3 K (tab) -> PV_POS | OK (footprint pad 3 is the 4.8 x 4.72 mm tab) | fsv12100v.pdf p.1 |
| D203 BAS21 SOT-23 | 1 A -> PV_Q_G, 2 n.c. -> no net, 3 K -> PV_Q_D | OK | bas21.pdf p.2 Table 2 |
| D110 / D111 / D112 PMEG10010ELRX | 1 K -> CHG_VACP / CHG_ACP / CHG_ACN, 2 A -> GND | OK | pmeg10010elr.pdf p.1 Table 2 |
| D206 5.0SMDJ54A (uni) | 1 K -> PV_POS, 2 A -> GND | OK (KiCad D_SMC pad 1 = K) | 5.0smdj_brightking.pdf p.3 |
| D201 / D204 / D205 5.0SMDJ54CA (bidir) | PV_POS-PV_NEG / PV_POS-PV_NEG / PV_NEG-GND | OK (no polarity) | p.3 |
| D202 BZT52C12 SOD-123 | 1 K -> PV_Q_G, 2 A -> GND | OK by KiCad D_SOD-123 pad 1 = K; JSCJ sheet gives no pin numbers (band = K) | bzt52c_jscj.pdf p.1 |
| C101-C107, C160 100SXV15M | 1 (+) -> PV_POS / CHG_VIN, 2 (-) -> GND | OK: footprint pad 1 is the chamfered side and carries the silk "+" | oscon_sxv_100sxv15m.pdf p.1 drawing |
| J201 Molex 39-30-1060 | 1 -> PV_NEG, 3 -> PV_CONN_P, 2/4/5/6 no-connect | OK: footprint rows (pads 1-3 at 7.30 mm from the pegs, 4-6 at +5.50 mm) and circuit 1 position match SD-5569 p.1 hole layout "viewed from component side"; part on F.Cu, not mirrored | molex_sd-5569-002_minifit_ra_header.pdf p.1 |
| R101 WSL2512 2 mohm | 1 -> PV_POS, 2 -> CHG_VIN | OK; 0.001-0.0049 ohm land pattern variant | wsl.pdf p.1-2 |

## 3. Findings

```
ID: B1-001
Severity: MAJOR
Block / sheet / refs: B1 / 03_pv_input, 04_charger_input / D201, D204, D206, U101.29/.30/.32/.33, C101-C107, C160
Fact: D201 || D204 (5.0SMDJ54CA) are the only line-to-line clamp. Datasheet: VBR 60.0-66.3 V at 1 mA, VC 87.1 V at IPP 57.5 A (10/1000 us), VRWM 54 V (5.0smdj_brightking.pdf p.3). BQ25756 VAC/ACP/ACN abs max 85 V (bq25756.pdf p.6); SW1/SW2 also 85 V. No arrester is fitted and the box has no earth (FACTS, DECISIONS line 524). The VAC/ACP/ACN pins are behind 10 ohm + 0.1-1.1 uF (tau about 1-11 us), which does not attenuate a 10/1000 us surge.
Conclusion: one TVS at its own rating clamps at 102.5 % of the IC abs max (calc C4.2). With two in parallel the IC passes 85 V at about 103 A (both at VBRmax, 25 C, no layout inductance; C4.4) or the low-VBR part hits its own rating at 97.6 A (C4.5). Above that, the BQ25756 input pins and the SW nodes are over abs max. The ratio is structural: 85 V / 52 V cold Voc = 1.63 while VC/VRWM of this family = 1.61 (C4.8), so no single-stage TVS with VRWM > 52 V can protect the IC at its own rated pulse. The OS-CON polymers in parallel take an estimated 7-37 A each before the TVS conducts at 57-300 A total surge (equal-share estimate, C8.5); the maker recommends protection above 23.5 A rush per part (oscon p.5 s.1.4).
Unknown: the surge the 80 m tree-hung cable will actually deliver (no requirement, no site data); VBR temperature coefficient (not in the datasheet, C4.6); IPP derating at 35-60 C (Fig.2 p.4 is a curve); current sharing with D204 sitting 17 mm from D201 (layout) for fast (8/20) edges.
Evidence: schematic p.3 D201/D204; kicad_pcb D201 (194.67,131.85), D204 (194.67,115.05); 5.0smdj_brightking.pdf p.3 row 5.0SMDJ54CA; bq25756.pdf p.6; calc C4.1-C4.9, C8.4, C8.5.
Fix: (1) owner writes the design surge (waveform, peak) into SPEC; (2) for any figure above about 100 A, add parallel 5.0SMDJ54CA at J201 (3 parts: 85 V at 155 A, 4 parts: 207 A, calc C4.9) with matched short loops to J201.1/J201.3; (3) if an earth rod is possible at the site, fit the listed Bourns 1440-PV-48-D arrester at the bulkhead (D-055 note) so the board TVS only sees the residual through the harness.
Bench test that proves the fix: 10/1000 us (or 8/20 us) surge generator into J201 line-to-line at the design peak with the converter running from a 36 V current-limited source; scope VAC (U101.33) and CHG_VIN against GND with a 100 MHz probe: peak < 85 V; charger still charges afterwards; repeat 10 pulses each polarity.
```

```
ID: B1-002
Severity: MAJOR
Block / sheet / refs: B1 / 03_pv_input, 04_charger_input / Q201, F201, D206, D207, C101-C107, C160 (and every PV_POS/CHG_VIN-to-GND part on sheet 05)
Fact: PV source current is limited to the string Isc (6 A, ASSUMED, FACTS F4); F201 is 10 A (littelfuse_451_453.pdf p.2). In any PV_POS-to-GND or CHG_VIN-to-GND short (shorted D206 or D207 after a surge, shorted polymer, cracked input MLCC) the Q201 gate is pulled to 0 V (R201 from PV_POS) and the string current returns GND -> Q201 body diode -> PV_NEG. Q201 VSD up to 1.1 V (at 40 A, p.5); RthJA 50 C/W (p.3); Tj max 150 C. OS-CON: dominant failure mode is short; for 8 mm parts above about 0.5 A the seal may lift, gas may vent, worst case ignition; maker asks for a protective circuit (oscon_sxv_100sxv15m.pdf p.5 s.1.2-1).
Conclusion: 4.8-6.6 W in Q201 = 240-330 C rise (calc C3.2): Q201 is destroyed every sunny day after any such short, and the shorted part (polymer or MLCC) is fed up to 6 A all day with nothing that can ever open (calc C5.2). In a sealed box next to LiFePO4 packs this is a heat / venting hazard, not only a loss of charging. The designer records it (sheet 3 note 9, RISKS item 2) as an open owner acceptance; it is not mitigated.
Unknown: Q201 VSD at 6 A (Diagram on p.8 not read; 1.1 V at 40 A is the upper bound); actual heat path of the board; polymer derated failure rate (0.35 failures/yr at the maker's undefined reference, C8.6, no acceleration factors on file).
Evidence: netlist PV_Q_G / R201 / Q201; bsc070n10ls5.pdf p.3, p.5; littelfuse_451_453.pdf p.2; oscon p.5; calc C3.2, C5.2, C8.6, C8.7.
Fix: (a) minimum: FSV12100V (100 V 12 A, VF 0.485 V typ at 5 A, fsv12100v.pdf p.2) anode GND, cathode PV_NEG, directly across Q201 on its maximum land (RthJA 40 C/W, p.2): the fault then costs about 3 W in a part rated for it (calc C3.3) instead of destroying Q201; (b) for the fed-short hazard itself: owner ruling between accepting it in writing or adding a disconnect that opens the PV string when PV_POS is near 0 V in daylight (no part chosen here).
Bench test that proves the fix: 36 V / 6 A current-limited supply into J201, short PV_POS to GND with a 6 A-rated link for 30 min at 35 C ambient in the closed box; thermocouple on Q201 and the added Schottky: Q201 < 100 C, Schottky Tj estimate < 125 C, no charring.
```

```
ID: B1-003
Severity: MAJOR
Block / sheet / refs: B1 / 04_charger_input / R101, R103, R182, U101.30 (ACP), U101.32/33 (VAC); layout
Fact: In the PCB, the ACP sense line starts at R101 pad 1's inner edge (196.35, 54.23 mm), runs 0.25 mm wide on F.Cu (2.7 mm) and In2.Cu (22.2 mm, 0.5 oz) to a small PV_POS island (zone PWR_PV_POS_F.Cu_5, 178.1-184.2 x 31.1-38.7 mm). That island carries BOTH R103.1 (ACP) and R182.1 (the VAC feed). No other PV_POS copper reaches the island (only via 180.11/37.655). U101 pin 33 powers the IC and its REGN LDO, which feeds DRV_SUP through R127 (gate drive for Q101-Q104): IQ_VAC 1 mA max not switching (bq25756.pdf p.8) plus Qg 20 nC max per FET (bsc070n10ls5.pdf p.4) x 250 kHz (R118 133 k, bq25756.pdf p.61). TI: "Use Kelvin-sensing ... connect the current sense traces to the center of the pads" (p.72).
Conclusion: the VAC supply current flows through about 92 mohm of the ACP Kelvin trace (calc C6.1), so V(ACP) reads low by 0.09 mV (idle), 1.0 mV (buck, 11 mA) and 1.9 mV (buck-boost, 21 mA), i.e. 0.05 / 0.50 / 0.96 A of input-current error at 2 mohm (calc C6.2), plus any REGN static load not counted. The IAC ADC under-reads and the real input current limit sits up to about 1 A above the ILIM_HIZ / IAC_DPM setting; this is larger than the datasheet accuracy (+/-7 % at 5 A, p.9). The sheet 04 drawing note "Kelvin pair from the R101 pad centres" does not describe the layout.
Unknown: REGN static load (B2 parts); finished inner copper thickness; whether the Pi software uses IAC for energy accounting or limits.
Evidence: kicad_pcb PV_POS segments 196.21,54.255->193.61,54.255 (F.Cu), 193.61,54.255->180.91,41.555->180.91,38.455->180.11,37.655 (In2.Cu), zone PWR_PV_POS_F.Cu_5; R182 pad 1 at (183.12,32.19); bq25756.pdf p.8, p.61, p.72; calc C6.1-C6.4.
Fix: feed R182.1 from the PV_POS power copper by its own track (for example from the C160 / zone PWR_PV_POS_F.Cu_6 area, or a separate trace from R101 pad 1's outer half) and leave the island with R103.1 only, so the ACP trace carries only the ACP pin current; take both sense traces from the pad centres per p.72.
Bench test that proves the fix: converter switching in buck-boost into a 13 V load, input current measured by an external 0.1 % shunt meter at 1, 3, 5 A; read IAC_ADC: error before vs after < 2 % of reading + 50 mA.
```

```
ID: B1-004
Severity: MINOR
Block / sheet / refs: B1 / 03, 04 / D207, D110, D111, D112, R182, R103, R104, U101.29/.30/.32/.33
Fact: In a negative common-mode surge PV_POS is held by D207 (VF 0.598/0.670 V typ/max at 12 A, more at higher current; fsv12100v.pdf p.2); each pin net is held by a PMEG10010ELR behind 10 ohm, VF 505/565 mV typ/max at 0.1 A (pmeg10010elr.pdf p.5). BQ25756 VAC/ACP/ACN minimum -0.3 V (bq25756.pdf p.6).
Conclusion: the pins sit at about -0.5 to -0.57 V during such a surge, outside the abs max; the 10 ohm limits the node current to about 0.1 A but how much goes into the IC's own ESD structure is not in the datasheet. Designer-acknowledged (exception 19), not proven safe.
Unknown: pin current share; surge magnitude.
Evidence: schematic p.4 note 7; datasheets as cited.
Fix: use a Schottky with VF < 0.3 V at 0.1 A at each pin net (a larger-die 100 V trench part; choose from a datasheet showing VF at 100 mA), or raise R103/R104 to 22-47 ohm only after checking the ACP/ACN filter time constant against p.61-62.
Bench test that proves the fix: negative 10/1000 us common-mode pulse PV_POS/PV_NEG to GND at the design peak; probe U101.33 / .30 / .29: minimum > -0.3 V; IC still charges.
```

```
ID: B1-005
Severity: MINOR
Block / sheet / refs: B1 / 04 / R107, R108, R109, U101.34
Fact: VDPM floor (ACUV pin) 8.86-9.07 V (calc C1.4). EN_MPPT = 0 at POR (bq25756.pdf p.45); VAC_DPM register at minimum code by default so the ACUV pin sets the floor (p.29). Without a running Pi (the black-start case) MPPT is off.
Conclusion: whenever the panels' available power is below the converter's demand (overcast, dawn), the input-voltage loop parks the string on the current-source side at about 9 V: harvest about 27 % of the panel's Pmp (calc C1.10, panel shape ASSUMED). Black-start after a flat battery under cloud is about 3-4 x slower than the panels allow. The low floor is a deliberate trade for the one-panel-shaded case (sheet 4 note 5, D-064).
Unknown: panel I-V curve; site irradiance statistics.
Evidence: schematic p.4 note 5; bq25756.pdf p.29, p.45; calc C1.4, C1.10.
Fix: owner decision: keep D-064 and make the Pi set VAC_DPM / EN_MPPT on every boot and after every BQ25756 watchdog reset; or raise the ACUV floor (for example R108 to place VACUV_DPM near 24-26 V) and accept no charging with one panel shaded.
Bench test that proves the fix: string simulator (or one-panel stand-in) at 20 % irradiance, Pi absent; measure VAC and charge power: VAC parks at the chosen floor and charge power matches the design.
```

```
ID: B1-006
Severity: MINOR
Block / sheet / refs: B1 / 04 / C113 (GCJ31CR72A105KA01L 1 uF 100 V X7R 1206), U101.32/33
Fact: CVAC minimum 1 uF (bq25756.pdf p.7; the row does not say "after derating", unlike CIN/COUT). C113 is 1 uF nominal, -10 %, X7R at 36-52 V DC. No Murata DC-bias curve for this part is on file (refs/datasheets/mlcc_soft/murata_GCJ_series.pdf has no part-level data).
Conclusion: effective VAC capacitance at bias is UNVERIFIABLE; very likely well under 1 uF. Plus C114 100 nF.
Unknown: the DC-bias derating of GCJ31CR72A105.
Evidence: netlist C113, C114 on CHG_VACP; bq25756.pdf p.7.
Fix: fit a 2.2 uF 100 V X7R 1210 (the GCJ32DR72A225 already in the BOM) in C113's place, or file the Murata curve and show >= 1 uF at 52 V.
Bench test that proves the fix: LCR at 1 kHz with 52 V bias on a loose part; ripple on U101.33 at full charge current.
```

```
ID: B1-007
Severity: MINOR
Block / sheet / refs: B1 / 03, 04 / D201, D204, D205, D206, R107-R109, Q201, J201 silkscreen
Fact: All PV-voltage margins rest on ASSUMED panel data (FACTS F4; R-002): ACOV minimum 52.34 V vs cold Voc 51.64 V = 0.70 V (calc C1.8); TVS VRWM 54 V vs 52 V = 2 V (C4.7).
Conclusion: a "12 V 100 W" panel with STC Voc above about 25.7 V each trips ACOV at a 20 C dawn (C1.9) and stops charging until the panels warm; a panel with higher Voc would put the TVS into continuous conduction. Nothing on file stops the wrong panel being bought.
Unknown: the actual panel.
Evidence: calc C1.8, C1.9, C4.7; schematic p.3 note 2.
Fix: put the panel datasheet on file; purchase spec "per-panel STC Voc <= 25.0 V, Voc tempco on file"; re-run C1.8/C1.9.
Bench test that proves the fix: measure each panel's Voc in sun before shipping; string Voc at the coldest expected panel temperature < 51 V.
```

```
ID: B1-008
Severity: MINOR
Block / sheet / refs: B1 / 03, 04 / no test pad on CHG_ACP, CHG_ACN, CHG_VACP, CHG_ACUV, CHG_ACOV, PV_Q_G
Fact: Test points exist only on PV_POS (TP201), PV_NEG (TP202), CHG_VIN (TP101). Sheet 4 note 12 lists the missing ones as OPEN.
Conclusion: ACP-ACN offset (B1-003), the divider thresholds and Q201's gate cannot be probed without landing on 0603 pads near the IC.
Unknown: none.
Evidence: netlist; schematic p.4 note 12.
Fix: add 1.0 mm test pads on CHG_ACP, CHG_ACN (adjacent, for a differential probe), CHG_VACP, CHG_ACUV, PV_Q_G.
Bench test that proves the fix: bring-up procedure reads all five with a DMM.
```

```
ID: B1-009
Severity: MINOR
Block / sheet / refs: B1 / 03 / J201, harness (out/HARNESS.md lines 22, 87)
Fact: J201 takes HCS 45750-3112 terminals, 16 AWG only (molex_ps-45750 p.8; HARNESS line 87); the field cable is 10 AWG; the 10->16 AWG transition at the MC4 bulkhead is not specified (HARNESS "Still open"). J201 rating: 10 A per circuit, dual-row 6-circuit wire-to-board, 16 AWG, all circuits powered, 30 C rise over room temperature (molex_ps-45750 p.9); used at 6-7.32 A = 60-73 % (calc C10.1), only 2 of 6 powered: OK. Keying: every J201 column holds only one PV contact, so the 2-way and 4-way pack/dock plugs (both contacts in one column, HARNESS line 24) cannot bridge PV+ and PV-: OK.
Conclusion: the connector itself is adequate; the undefined splice is the weak point (crimp/splice of 10 AWG to 16 AWG in a humid box).
Unknown: splice method, location.
Evidence: HARNESS.md; molex_ps-45750 p.8-9.
Fix: specify the bulkhead pigtail (MC4 bulkhead with 16 AWG leads, or a 10-to-16 AWG butt splice with adhesive heat-shrink) in HARNESS.md.
Bench test that proves the fix: 7.3 A for 2 h at 35 C, splice and J201 contact temperature rise < 30 C.
```

```
ID: B1-010
Severity: NIT
Block / sheet / refs: B1 / 04 / R107, U101.33, sheet 4 note 6
Fact: Note 6 says "layout routes the divider top from the pin 33 pad only". In the PCB R107.1 joins CHG_VACP at the R182 output tee (In3.Cu 181.44, 29.64 mm), not at pin 33.
Conclusion: electrically negligible (< 1 mV at 21 mA through about 20 mohm of 0.3 mm track); the note is wrong.
Unknown: none.
Evidence: kicad_pcb CHG_VACP segments 176.75,29.635->182.8,29.635 and 181.44,32.19->181.44,29.64 (In3.Cu); bq25756.pdf p.5.
Fix: correct the note (or route R107's track from the pin 33 pad).
Bench test that proves the fix: none needed.
```

```
ID: B1-011
Severity: NIT
Block / sheet / refs: B1 / 04 / R107, sheet 4 note 5
Fact: Note 5 rates R107 from the Yageo RT datasheet (50 V precision mode, "OPEN") but the BOM part is Vishay TNPW12061M00BEEA; TNPW1206 operating voltage is 200 V (vishay_tnpw_e3.pdf p.1).
Conclusion: R107 at 45 V (52 V input) / 75 V (87.1 V clamp) is 38 % of its rating (calc C1.5); the "OPEN" item can be closed; the note cites the wrong datasheet.
Unknown: none.
Evidence: bom.csv R107; vishay_tnpw_e3.pdf p.1.
Fix: correct the note and close the RISKS item.
Bench test that proves the fix: none needed.
```

```
ID: B1-012
Severity: NIT
Block / sheet / refs: B1 / 04 / C101-C107, C160 silkscreen
Fact: DRC reports silk_over_copper (silkscreen clipped by solder mask) on every polymer outline (drc.json).
Conclusion: outline segments are clipped; the "+" mark polygons are outside the pads (footprint parse) and should survive. Low risk for an assembly-polarity error.
Unknown: final rendered silk.
Evidence: audit/raw/drc.json; footprint copper-lcsc:CAP-SMD_BD8.0 silk polygons.
Fix: check the Gerber silk; enlarge the "+" if clipped.
Bench test that proves the fix: visual inspection of the bare board.
```

### Checked and clean (no finding)
- **Reverse string.** Q201 body diode blocks; gate held about one diode drop below source by D202; Q201 VDS 52 V of 100 V; D201/D204/D205 stay under VRWM 54 V, F201 intact; only leakage flows (GND -> D206/D207 -> PV_POS) (calc C2.3; bsc070n10ls5.pdf p.4). The exact negative level of PV_POS / VAC (leakage-defined) is a bench item (PARTIAL).
- **F201** 0451010.MRL: 50 A @125 VDC and 400 A @32 VDC interrupting (covers a battery backfeed at 14.6 V); a 57.5 A 10/1000 surge is 9 % of its 26.46 A2s melting I2t, 98 A is 26 % (calc C5.1). It cannot clear any PV-fed fault (C5.2; see B1-002).
- **Input capacitance**: polymers alone give 96 uF at -20 % vs CIN 80 uF after derating (calc C8.1; bq25756.pdf p.7); ripple 3.82 A rms at the 7.64 A ceiling vs 9.4 A rms of four converter-side polymers (C8.3). Polymers have no DC-bias loss; 100 V parts at 52 % of rating at 52 V.
- **RAC_SNS** 2 mohm: TI's preferred value for power-path use and the value KILIM / IAC accuracy are specified at (bq25756.pdf p.9, p.62); 112 mW at 7.47 A vs 1 W (calc C11.1; wsl.pdf p.1); ROC 0-10 mohm (p.7). Value OK; connection see B1-003.
- **Hot-plug and load dump** on 80 m: lumped model with a PV I-V source gives peaks 52.0-52.8 V for L 43-117 uH, C 96-140 uF (calc C9.3), under the TVS VBR min 60 V; the designer's stiffer voltage-source model gives 58.6 V (state/calcs/pv_cable.md section 2). Panel and cable capacitance not modelled.
- **Night backfeed**: battery -> CHG_OUT is blocked by Q104's body diode (Q104 drain = CHG_OUT, source = SW2, netlist) with the converter off; EN_REV = 0 at POR and reset by watchdog (bq25756.pdf p.45). Leakage path Q104/Q101 IDSS <= 1 uA at 25 C (bsc070n10ls5.pdf p.4). Software that sets EN_REV = 1 at night would drive VAC: software item, not this block.
- **Battery unplugged with PV present** (input side): the converter stopping from full input current causes no input overshoot beyond Voc in the model (C9.3); the output-side behaviour is block B2/B3.
- **ESD on PV lines**: 5 kW TVS at the connector on PV+/PV- (line-line and to GND), pins behind 10 ohm and 0.1-1.1 uF; BQ25756 HBM 2 kV (p.6). Contact ESD at J201 is clamped by D201/D204/D205/D206 before reaching any IC.
- **Q201 normal conduction**: 0.25-0.46 W, 13-23 C rise (calc C3.1).
- **Gate network**: zener 0.23-0.74 mA, < 10 mW (C2.2); R201 CRCW1206-HP 200 V (crcw-hp.pdf p.1); D203 BAS21 VR 200 V (bas21.pdf p.1).
- **Divider resistor ratings and pin voltages**: R107 75 V at clamp vs 200 V; ACUV/ACOV pins 11.8 V / 2.0 V at clamp (C1.5, C1.6).
- **PV current path copper**: 1.6 mm, 2 oz outer tracks and 5-via clusters; rough IPC-2221 external estimate about 18 C rise at 7.3 A (arithmetic in the review, not in code; not a finding).
- **Clearance**: DRC rules give the PV net class 0.6 mm / 1.0 mm to signals (dome-a-core.kicad_dru), DRC shows no clearance error on block nets.

## 4. Coverage against the error classes

| Class | Status | Reason |
|---|---|---|
| Wrong pinout | COVERED | Every IC/diode/FET/connector pin checked against its datasheet and the footprint pad map (section 2) |
| Wrong footprint/package | COVERED | U101 RRV0036A, Q201 TDSON-8, D207 TO-277A, J201 SD-5569, polymer V-chip polarity, R101 land variant; minor land deviation noted for Q201 |
| Voltage domain mismatch | COVERED | Pin voltages at 52 V and at the 87.1 V clamp (C1.6); C115 16 V sees only ACP-ACN |
| Absolute-max violation | COVERED | B1-001 (positive surge), B1-004 (negative surge) |
| Missing pull-up/pull-down | COVERED | Q201 gate pull-down R202; ACUV/ACOV divided, none floating; NC pin 31 floating as required |
| Wrong power-up default | COVERED | EN_MPPT = 0, VAC_DPM min code -> B1-005 |
| Sequencing | PARTIAL | Startup through Q201 body diode below 2.5 V checked (C2.1); dawn ramp vs ACUV/ACOV deglitch (p.14) not simulated |
| Back-powering | COVERED | Night backfeed blocked (Q104 orientation); reverse string; TP203 unpopulated |
| Current/thermal overload | COVERED | Q201, R101, J201, F201, polymers; fault case B1-002 |
| Missing protection | COVERED | B1-001, B1-002, B1-004 |
| Power budget overrun | PARTIAL | VAC/REGN current estimated for the Kelvin error only; REGN LDO dissipation ((VAC - 5 V) x up to 21 mA = up to about 1 W at 52 V vs the 1 W SOA basis, p.21) belongs to B2 and is flagged here for B2 |
| I2C address collision | BLIND (n/a) | No I2C device on these sheets (U101 SCL/SDA are on sheet 06) |
| Connector mirror | COVERED | J201 footprint vs Molex SD-5569 p.1; not mirrored |
| Mechanical mismatch | PARTIAL | J201 hole layout checked; polymer height 11.9 mm vs enclosure not checked (floorplan says zone CHGI outside the 8 mm pedestal) |
| Missing test access | COVERED | B1-008 |

## 5. Bench tests for BLIND / PARTIAL items and UNKNOWNs
1. Reverse string: 52 V source reversed into J201 with battery connected; read PV_POS and U101.33 vs GND at 25 C and 60 C: must stay above -0.3 V; Q201 drain leakage < 100 uA.
2. Dawn ramp: PV_POS ramped 0 -> 45 V over 10 min and back (string simulator with 80 m cable); log PG, VAC, charge current: no chatter at the ACUV / ACOV edges.
3. Surge (B1-001 / B1-004) as written in each finding, at the owner's design peak, with the polymer temperatures and post-test leakage of C101-C107/C160 measured (rush limit 23.5 A per part).
4. Kelvin error (B1-003) before and after the reroute.
5. Q201 / Schottky fault soak (B1-002).
6. C113 effective capacitance at 52 V (B1-006).
7. REGN load: measure I(VAC) at idle, buck and buck-boost to replace the estimate in C6.2 (also feeds B2's REGN SOA check).
