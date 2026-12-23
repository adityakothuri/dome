# B1_pv_entry, run 1: independent block review (harsh audit, 18 Dec 2026)

Reviewer: independent block reviewer, artifacts only. Calcs: `audit/tools/calcs_B1_pv_entry_run1.py` (run with `python3`; every number below cites its output tag `[Cn]`). Datasheet paths are under `refs/datasheets/`; "txt L" = line in `refs/datasheets/txt/<name>.txt`.

## 1. Scope and what I checked

Block: sheets 03_pv_input and 04_charger_input (schematic.pdf pages 3 and 4), sub-netlist `audit/blocks/B1_pv_entry.txt` (43 parts, 45 nets). Read: REVIEWER_BRIEF, FACTS, the sub-netlist, both sheet texts (all notes), the BOM rows, ERC/DRC JSON for these sheets, and the PCB file read-only for pad geometry, silkscreen text and the CHG_VACP route. Designer calcs read only to locate claims (pv_cold_voc.md, f201_justification.md, pv_input.md 4, pv_surge_board.md); every number I use is recomputed in my script from datasheets.

Checked:
- Every U101 unit-A pin (29 to 35) against bq25756.pdf Table 4-1 (p.3 to p.5) and the footprint pad order (PCB pads 1 to 37 vs Figure 4-1 p.3: same counter-clockwise order, EP = 37).
- Reverse polarity: full path trace with a reversed string, with and without battery.
- TVS D201/D204/D205/D206 standoff vs Voc (52 V design, and 18 C Salonga), clamp vs U101 abs max and every other part on PV_POS / PV_NEG.
- F201: continuous rating, voltage, I2t vs surge, what it can and cannot clear.
- Input capacitor ratings; MLCC DC bias (no curve on file).
- ACUV / ACOV with reference spread, 0.1 % tolerance and TCR, vs Voc, TVS standoff, abs max.
- Night backfeed through Q201 and through the BQ25756 power stage.
- Battery disconnected with PV present (PV-side contribution only).
- J201: rating, pinout on the footprint, cross-mating against every other Mini-Fit Jr header on the board.
- Footprint pin order for U101, Q201, D207, F201, D206 (polarity), J201 (read from the .kicad_pcb).
- ERC: 0 violations on both sheets (audit/raw/erc.json). DRC: 0 unconnected, 0 parity; 32 silk-over-copper warnings on C101 to C107 / C160 (audit/raw/drc.json).

Not checked (out of block or not possible): converter bridge (sheet 05), charge output and FB divider (06/07), copper widths of the PV pours (zones exist on PV_POS, PV_NEG, PV_CONN_P; widths not computed), surge waveform/level at the site (no data on file).

## 2. Pin tables

### U101 BQ25756RRVR, unit A (sheet 04) — bq25756.pdf Table 4-1 p.5, abs max p.6, ROC p.7

| Pin | Datasheet name / function | Net | What the datasheet requires | Verdict | Citation |
|---|---|---|---|---|---|
| 29 | ACN, input sense negative | /04_charger_input/CHG_ACN: R104 10R to CHG_VIN (converter side of R101), C115 470 nF to ACP, C117 100 nF to GND, D112 K | 0.47 uF ACN-ACP; optional 0.1 uF to PGND (p.5); -0.3 to 85 V abs max, ACP-ACN +/-0.3 V (p.6) | SUSPECT: connection right (ACN on the converter side of RAC_SNS, so forward current gives ACP > ACN); pin sees 87.1 V at the TVS rated pulse, over 85 V (B1-001) | p.5, p.6; [C3] |
| 30 | ACP, input sense positive | CHG_ACP: R103 10R to PV_POS, C115, C116 100 nF to GND, D111 K | 0.47 uF ACP-ACN, 0.1 uF to PGND (p.5); abs max as pin 29 | SUSPECT: as pin 29 (B1-001) | p.5, p.6 |
| 31 | NC | unconnected (no-connect flag) | "Leave this pin floating, do not tie to PGND" (p.5) | OK | p.5; PCB pad 31 net unconnected |
| 32 | VAC (power, regulated in reverse mode) | CHG_VACP: R182 10R from PV_POS, C113 1 uF, C114 100 nF | 1 uF from pin to PGND (p.5); CVAC 1 uF min (p.7); abs max 85 V (p.6); ROC VAC 4.2 to 70 V (p.7) | SUSPECT: 87.1 V at rated pulse (B1-001); C113 effective capacitance at 52 V not provable (B1-006) | p.5, p.6, p.7 |
| 33 | VAC (IC bias; divider reference) | CHG_VACP (same net), R107 top | "ACOV/ACUV resistor divider must be connected relative to pin 33" (p.5) | OK electrically (pins 32/33 tied by a stub at the pads; divider error from the shared route is microvolts); sheet note 6's routing claim is wrong (B1-011) | p.5; PCB CHG_VACP segments |
| 34 | ACUV | CHG_ACUV: R107 1M / R108 130k | Divider VAC to PGND; do not float (p.5); eq. 2 (p.20) | OK: 8.05 to 8.25 V trip, floor 8.81 to 9.11 V [C5] | p.5, p.20, p.8, p.10 |
| 35 | ACOV | CHG_ACOV: R108 / R109 26.1k to GND | Divider VAC to PGND; do not float (p.5); eq. 1 (p.20) | OK: trip 52.04 to 53.84 V with TCR, above 51.64 V and under 54 V stand-off [C5] | p.5, p.20, p.8 |
| 17, 22, 37 | PGND / thermal pad (unit B, sheet 05) | GND | Tie to PGND; EP star-connected (p.4, p.5) | OK by netlist (reviewed by B2) | p.4, p.5 |

All other U101 pins (1 to 28, 36) sit on sheets 05 to 07 and belong to B2; their nets are listed in the sub-netlist and their PCB pad positions match Figure 4-1 (p.3).

### Discrete parts with a pinout (not ICs, checked because a swap kills the protection)

| Ref.pin | Datasheet name | Net | Requirement | Verdict | Citation |
|---|---|---|---|---|---|
| Q201.1-3 | S | GND | — | OK | bsc070n10ls5.pdf p.1 (pins 1-3 S, 4 G, 5-8 D) |
| Q201.4 | G | PV_Q_G | VGS +/-20 V | OK: max 12.7 V (D202), min about -0.6 V [C3] | p.3 Table 2; bzt52c_jscj.pdf p.2 |
| Q201.5-8 + tab | D | PV_NEG | VDS 100 V | OK at 52 V (52 %); 87 % at clamp [C3] | p.4 |
| D207.1, .2 / .3 | Anode 1, Anode 2 / Cathode (tab) | GND / PV_POS | VR 100 V | OK pinout; PCB pads 1, 2 = GND, 3 (4.8 x 4.72 tab) = PV_POS | fsv12100v.pdf p.1 |
| D206.1 / .2 | K (band) / A | PV_POS / GND | unidirectional TVS reverse-biased in normal use | OK (D_SMC pad 1 = cathode, on PV_POS) | 5.0smdj_brightking.pdf p.1 "band denotes cathode" |
| D203.1 / .3 | A / K (pin 2 n.c.) | PV_Q_G / PV_Q_D | — | OK | bas21.pdf p.2 Table 2 |
| D202.1 / .2 | K / A | PV_Q_G / GND | 12 V clamp on gate | OK | bzt52c_jscj.pdf p.2 |
| D110-D112.1 / .2 | K / A | pin net / GND | — | OK | pmeg10010elr.pdf p.1 (pin 1 K) |
| F201 pads | — | PV_CONN_P / PV_POS | pad 1.96 x 3.15, pitch 4.91 | OK (matches recommended layout) | littelfuse_451_453.pdf p.4 |
| J201.1 / .3 (others empty) | Circuit 1 / 3, same row, 8.4 mm apart | PV_NEG / PV_CONN_P | 2x3, 4.2 mm pitch, rows 5.5 mm | OK (PCB pads 1 (0,0), 3 (8.4,0), 4-6 at y 5.5) | PCB file; molex_sd-5569-002 drawing |

## 3. Findings

```
ID: B1-001
Severity: MAJOR
Block / sheet / refs: B1 / 03, 04 / D201, D204, D205, D206; U101.29, .30, .32, .33; C101-C107, C160, D207, Q201, D110-D112
Fact: D201/D204 (5.0SMDJ54CA) and D206 (5.0SMDJ54A) clamp PV_POS. Datasheet: VRWM 54 V, VBR 60.0 to 66.3 V, VC 87.1 V at IPP 57.5 A (10/1000 us), 25 C (5.0smdj_brightking.pdf p.3); IPP derates linearly to 0 at 150 C (p.4 Fig. 2). BQ25756 VAC, ACP, ACN abs max 85 V (bq25756.pdf p.6). VAC, ACP, ACN reach PV_POS through 10 ohm + 100 nF / 1 uF (time constants 1 to 10 us), so they follow the clamp for a 10/1000 or 8/20 us pulse.
Conclusion: (1) One TVS at its own rated pulse puts 87.1 V on VAC/ACP/ACN = 102.5 % of abs max [C2, C3]; one part alone reaches 85 V at 51.7 A [C2]. (2) The pair D201||D204 stays under 85 V only while the lower-VBR part is inside its rating: 97.6 A at 25 C, but with the Fig. 2 derating the rated pair capability is 74.6 A at 50 C, 65.4 A at 60 C, 42.4 A at 85 C ambient [C2]; the designer's "77 A at 85 C" (sheet 03 note 7, sheet 04 note 5) is not backed by the datasheet derating. A surge past the rating breaks the TVS (typically short), which leads into B1-002. (3) The 52 V design Voc that forces the 54 V part comes from a -10 C "Dallas burn-in" case (state/calcs/pv_cold_voc.md). At the Salonga minimum of about 18 C the string Voc is 45.1 V (44 V basis, FACTS F4) or 47.1 V (46 V basis, D-004) with -0.35 %/C UNVERIFIED [C1]: the 54 V stand-off is 6.9 V above the field worst case. (4) Every 100 V part on the node (polymers, GCJ MLCCs, D207, D110-D112, Q201 VDS) is at 87 % at 87.1 V and reaches 100 V at 93 A in one part [C2, C3]; the OS-CON maker forbids impulse voltage above rated (oscon_sxv_100sxv15m.pdf p.4).
Unknown: panel datasheet (Voc at STC, temperature coefficient): none on file (R-002); site surge level; TVS VBR temperature coefficient (not on the datasheet); per-polymer surge current (designer H1, NOT ANALYSED; [C2] gives 25 A/cap at 200 A, over the 23.5 A rapid-charge limit, oscon p.5 1.4); Q201 Miller turn-on during a night common-mode surge (sheet 03 note 8, not analysed, not analysable without layout parasitics).
Evidence: schematic.pdf p.3 notes 7, 8; p.4 note 5; audit/blocks/B1_pv_entry.txt PV_POS net; 5.0smdj_brightking.pdf p.3 row 5.0SMDJ54A/CA, p.4 Fig. 2; bq25756.pdf p.6; calcs [C1], [C2], [C3].
Fix: Design the clamp for the site, not for a -10 C burn-in. After the real panel datasheet confirms Voc(STC) <= 46.0 V: D201, D204, D205 -> 5.0SMDJ51CA; D206 -> 5.0SMDJ51A (same SMC footprint; p.3: VRWM 51 V, VBR 56.7 to 62.7 V, VC 82.4 V at 60.7 A). One part then holds 85 V up to its own rating (85 V would need 68.7 A > 60.7 A); the pair is rating-limited at 102.9 A at 76.4 V [C7]; 100 V parts drop to 82 % at clamp. Re-set the ACOV divider to R107 1M / R108 127k / R109 28.0k (0.1 %): ACOV 48.46 to 50.14 V incl. TCR, above 47.13 V and below the 51 V stand-off; ACUV 8.10 to 8.30 V [C7]. Consequence to accept: a -10 C cold dawn on a burn-in bench (51.64 V) trips ACOV until the panel warms; the stand-off is exceeded by 0.64 V there (still 5 V under VBR min). Silkscreen the limit as "PV STRING, 50 V MAX". If the panel Voc(STC) turns out above 46 V, no stand-off fixes this: the owner must accept the charger exposure in writing.
Bench test that proves the fix: on a sacrificial board, 10/1000 us surge generator line-to-line into J201 with 80 m of the field cable, steps from 10 A to the rated IPP (60.7 A) at 25 C and with the board in a 60 C chamber; differential probe U101 pin 32 to pin 37 (PGND) and ACP-ACN; pass = VAC peak < 85 V, |ACP-ACN| < 0.3 V, charger still charges after each step, TVS leakage at 47 V unchanged (< 2 uA).
```

```
ID: B1-002
Severity: BLOCKER
Block / sheet / refs: B1 / 03, 04 / F201, Q201, D201, D204, D206, D207, C101-C107, C160, C113, C114, C116, C117 (and every CHG_VIN capacitor on sheet 05)
Fact: The string is a current source capped at Isc (about 6 A, FACTS F4). F201 is 10 A (littelfuse_451_453.pdf p.2); 100 % of rating = 4 h minimum opening time (p.1). Q201's gate is fed only from PV_POS (R201 100k / R202 1M / D202), so when PV_POS is shorted to GND the gate is at 0 V and the return current GND -> PV_NEG flows in Q201's body diode (source = GND, drain = PV_NEG; bsc070n10ls5.pdf p.1). VSD at 6 A read from Diagram 12 p.8: about 0.62 to 0.88 V. RthJA 50 K/W, Tj max 150 C (p.3). OS-CON 100SXV15M: "the most common failure mode is a short circuit"; for an 8 mm part above about 0.5 A "sealing rubber may be turned over ... in the worst case, the shorted-out section may ignite. For safety, install a redundant circuit or a protective circuit" (oscon_sxv_100sxv15m.pdf p.5, 1.2-1). TVS parts that exceed their pulse rating (B1-001) fail toward short.
Conclusion: Any single short from PV_POS (or CHG_VIN, through R101) to GND, which is the normal end-of-life of a TVS after an over-rated surge, of a polymer, or of a cracked MLCC, is fed by the string all day, every day: F201 never opens (6 A < 10 A; [C4]), nothing else on the board opens the loop, and Q201's body diode dissipates 3.7 to 6.6 W, Tj 157 to 375 C at 45 C ambient for RthJA 30 to 50 K/W [C6]. Q201 is destroyed (if it fails short, reverse-polarity protection is gone silently; if open, charging stops). The shorted part itself (an OS-CON at 6 A) is in the maker's ignition case, inside a sealed, unattended box. A shorted D201/D204 instead shorts the string: no heat in Q201, but charging ends for good and F201 again does not open. The same happens if someone connects a string above 60 V (TVS conducts continuously, 6 A x 60 V = 360 W, fails short). The designer knows (RISKS R-021 HIGH, OPEN; f201_justification.md section 1); a stated risk is not a protective circuit, and the OS-CON datasheet asks for one.
Unknown: real RthJA of Q201 on this 6-layer board (pour area not computed); TVS/polymer short resistance; panel Isc (ASSUMED).
Evidence: schematic.pdf p.3 notes 4, 9; B1_pv_entry.txt nets PV_POS, PV_Q_G, PV_NEG; littelfuse_451_453.pdf p.1, p.2; bsc070n10ls5.pdf p.1, p.3, p.8 Diagram 12; oscon_sxv_100sxv15m.pdf p.5; calcs [C4], [C6].
Fix: The protective element must open the string loop on a voltage criterion, because the fault current equals the normal current. Required function: when PV_POS - GND stays below about 5 V for more than about 1 s while the string is present, the PV return path blocks in BOTH directions; start-up through a precharge path. Concrete topology to calculate and capture: add a second 100 V N-FET (BSC070N10LS5, already on the BOM) in series with Q201, drains common (GND - Q201 S/D - MID - Q201B D/S - PV_NEG), so the pair has no body-diode path GND -> PV_NEG; drive Q201 as now (gate from PV_POS, referenced to GND); drive Q201B from a floating 12 V gate supply referenced to PV_NEG that is enabled only when PV_POS - GND > 8 V (e.g. an optocoupled or photovoltaic-isolator gate driver powered from the string; part and datasheet to be put on file); bypass the pair with 10 k 1 W (2512, 200 V) so the input bulk precharges (tau about 1.2 s with 120 uF) and a short only draws Voc / 10 k = 5 mA. The LM74800 already on the board is NOT usable here (A/VS abs max 70 V, lm7480.pdf 7.1, under the 87.1 V clamp). Until a circuit exists, do not describe F201 as protection for PV-fed faults anywhere.
Bench test that proves the fix: bench supply in CC mode emulating the string (52 V, 6.0 A limit) on J201; short PV_POS to GND at TP203 pads with a 10 mohm link for 10 min; thermocouple on Q201 and on the shorting link. Pass = string current < 10 mA within 2 s, Q201 case rise < 5 K. Then remove the short: charger restarts by itself within 10 s.
```

```
ID: B1-003
Severity: MINOR
Block / sheet / refs: B1 / 03 / F201
Fact: 0451010.MRL: 10 A, 125 V, interrupting 50 A at 125 VDC / 400 A at 32 VDC, melting I2t 26.46 A2s (littelfuse_451_453.pdf p.2); "standard derating of 25 % for continuous operation" plus the temperature re-rating curve (p.3; about 97 % at 50 C read from the graph).
Conclusion: Voltage rating (125 V vs 52 V Voc) and interrupting rating for the battery-fed faults it exists for (400 A at 32 V vs a 14.6 V bank) are adequate. Continuous: limit 7.31 A at 50 C [C4]; Isc 6 A = 82 %, an irradiance-enhanced 7.5 A (cloud edge, 1.25 x rule UNVERIFIED) = 103 %, the charger's own ILIM ceiling 7.47 A = 102 % [C4]. Surge ageing: 9 % of melting I2t per 57.5 A pulse, 26 % per 98 A pulse [C4]; the pulse-cycle chart is not on file. F201 can never open on a PV-fed fault (see B1-002).
Unknown: box internal ambient at F201 (sealed box, 25 to 35 C outside); Littelfuse pulse-cycling derating (not on file); real panel Isc.
Evidence: littelfuse_451_453.pdf p.1, p.2, p.3; schematic.pdf p.3 note 9; calcs [C4].
Fix: Keep F201 (voltage and interrupt ratings are right) but put the Littelfuse pulse-cycle derating chart on file and state F201's real role (battery/bench-fed faults only). If the panel datasheet shows Isc(STC) > 5.8 A, set ILIM (R117) so input current stays at or under 7.3 A at 50 C, or move to a 12 A part only after checking its 65 V rating against the open-fuse voltage.
Bench test that proves the fix: 7.5 A DC through F201 for 4 h in a 50 C chamber with the board's copper; log fuse body temperature and resistance before/after (pass: no opening, resistance change < 5 %).
```

```
ID: B1-004
Severity: MINOR
Block / sheet / refs: B1 / 04 / D111, D112, R103, R104, U101.29/.30
Fact: D111 (ACP) and D112 (ACN) sit behind 10 ohm each. PMEG10010ELR leakage: 150 nA max at 100 V 25 C, 500 uA max at 100 V 125 C (pmeg10010elr.pdf p.5); no 85 C maximum on file. 1 mV of ACP-ACN = 0.5 A at 2 mohm.
Conclusion: A leakage mismatch appears as input-current error: negligible at 25 C, up to 5 mV = 2.5 A at the 125 C maximum [C8]. If D111 leaks more, ACP reads low and the charger allows more real input current than ILIM (pushes F201/J201, B1-003).
Unknown: leakage at the real board temperature (50 to 85 C) at 36 to 52 V.
Evidence: B1_pv_entry.txt CHG_ACP / CHG_ACN nets; pmeg10010elr.pdf p.5; calcs [C8].
Fix: None in hardware unless the bench shows > 1 mV: then fit D111/D112 from the same reel and place them on one shared copper island (thermal match), or replace both with a lower-leakage 100 V Schottky with a hot maximum on file.
Bench test that proves the fix: board in an 85 C chamber, VAC 52 V from a bench supply, converter off (CE high), read the IAC ADC over I2C and measure ACP-ACN with a 6.5-digit meter. Pass: |ACP-ACN| < 0.5 mV.
```

```
ID: B1-005
Severity: MINOR
Block / sheet / refs: B1 / 03, 04 / U101 (EN_REV), Q101/Q104 (sheet 05), Q201
Fact: No blocking part between the bank and PV_POS. Battery -> PV is blocked only by Q104's body diode (S = SW2, D = CHG_OUT: anode on SW2) with the converter stopped (ALL.txt Q104 pins), and by EN_REV = 0 (reset value 0x0; reset by REG_RESET, WATCHDOG, adapter plug-in; bq25756.pdf p.45). Reverse mode runs whenever EN_REV = 1, SRN > 3.8 V, DRV_SUP valid and TS in range (p.30). Q201's gate follows PV_POS, so if anything holds PV_POS up at night Q201 turns on and the dark string is connected. Battery drain with VAC = 0: IQ_BAT 17 uA typ, no maximum (p.8).
Conclusion: Healthy hardware + EN_REV = 0: no night backfeed path (proven from the pin descriptions only). Single firmware write of EN_REV = 1 drives the bank into the panels up to VAC_REV/IAC_REV; a shorted Q104 + Q101 pair does the same with no limit except the packs' PCM. The BQ25756's own internal leakage from SRN/SRP to VAC is not stated anywhere.
Unknown: IC internal VAC leakage with the battery present; firmware (out of block).
Evidence: ALL.txt Q101/Q104 pins; bq25756.pdf p.8, p.30, p.45; schematic.pdf p.3 note 14.
Fix: Firmware rule: never write EN_REV (REG0x19 bit 0), and verify it reads 0 after each boot; log it in ARCHITECTURE_V7. No hardware change.
Bench test that proves the fix: night emulation: bank connected, PV dark (J201 open, then a 1 k resistor across J201), all loads off; measure J201 voltage and the current in the 1 k (pass < 10 uA) and battery current (pass < 50 uA, ADC off). Repeat after a Pi boot.
```

```
ID: B1-006
Severity: MINOR
Block / sheet / refs: B1 / 04 / C113 (U101.32/.33 VAC)
Fact: CVAC 1 uF minimum (bq25756.pdf p.7); "Connect a 1 uF capacitor from pin to PGND" (p.5). C113 = GCJ31CR72A105KA01L, 1 uF 100 V X7R 1206 (Murata line-up listing in refs/datasheets/txt/gcm32dc72a475ke02.txt L9161: "3.2x1.6mm X7R 1.0uF +/-10% GCJ31CR72A105KA01#"). No DC-bias curve for this part is on file. At 52 V the part sits at 52 % of rating.
Conclusion: The effective VAC capacitance at the operating point cannot be shown to meet 1 uF; X7R class II parts lose capacitance under DC bias. UNVERIFIABLE, not proven wrong.
Unknown: C113 capacitance at 36 to 52 V.
Evidence: B1_pv_entry.txt C113; bq25756.pdf p.5, p.7; refs/datasheets/mlcc_soft/murata_GCJ_series.pdf (no bias curve).
Fix: Change C113 to GCJ32DR72A225KA01L (2.2 uF 100 V X7R 1210 soft termination, already on the BOM as C108 to C111, LCSC C388903), or put the Murata SimSurfing DC-bias curve for GCJ31CR72A105KA01L at 52 V on file showing >= 1 uF.
Bench test that proves the fix: LCR meter with DC bias fixture, 1 kHz, 52 V bias, on a loose part from the reel: pass >= 1.0 uF.
```

```
ID: B1-007
Severity: MINOR
Block / sheet / refs: B1 / 04 / R107, R108, R109, U101.34
Fact: The input-regulation floor set by ACUV is 8.81 to 9.11 V [C5] (VACUV_DPM 1.198 to 1.222 V, p.10). Below the point where the load exceeds what the panel can give, the device regulates VAC at that floor (p.20). MPPT is off at POR (sheet 04 note 10; EN_MPPT = 0 cited there as p.45). With no Pi (dead-bank recovery) MPPT stays off.
Conclusion: In no-Pi mode at low irradiance (dawn, overcast), when 31 W of charge exceeds the panel's power, the operating point falls to the ~9 V floor and harvest drops to about 0.27 of the available maximum power [C9]. The floor was set this low on purpose for the one-panel-shaded case (D-064). Dead-bank recovery under overcast is therefore slower than the designer's power figures suggest.
Unknown: panel I-V curves (no datasheet); real irradiance profile at Salonga.
Evidence: bq25756.pdf p.10, p.20; schematic.pdf p.4 notes 5, 10; calcs [C5], [C9].
Fix: Owner ruling on the trade: keep the 9 V floor (shaded-panel case) or raise it to about 0.8 x Vmp of the string. If kept, state in the energy budget that no-Pi recovery harvests ~27 % below the panel's power.
Bench test that proves the fix: PV simulator (or a real string) with a 36 V Vmp curve at 10 % and 30 % irradiance, Pi absent, bank at 11 V: log VAC and charge current; compare against the curve's maximum power.
```

```
ID: B1-008
Severity: MINOR
Block / sheet / refs: B1 / 03 / J201, TP202 (PCB silkscreen)
Fact: Sheet 03 note 2 says silkscreen at J201 reads 'PV SERIES STRING, 52 V MAX' (D-064) and note 12 says TP202 carries silkscreen 'PV-, NOT GND' (D-066). The PCB has only gr_text "PV-", "PV+", "PV IN" near J201; "PV- probe, NOT GND" exists only as a hidden F.Fab property of TP202. No text containing "MAX" or "NOT GND" is on any silkscreen layer (dome-a-core.kicad_pcb, gr_text list).
Conclusion: Two documented field/bench warnings are missing from the board: the string voltage limit (a > 60 V string kills the TVS, B1-002) and the "PV- is not GND" warning (a scope ground on TP202 bypasses Q201).
Unknown: whether the bulkhead label carries the limit.
Evidence: schematic.pdf p.3 notes 2, 12; kicad/dome-a-core/dome-a-core.kicad_pcb gr_text and TP202 properties.
Fix: Add F.SilkS text beside J201 "PV STRING 52 V MAX" (or the B1-001 value) and beside TP202 "PV- NOT GND".
Bench test that proves the fix: inspect the fabricated board / gerber silkscreen layer.
```

```
ID: B1-009
Severity: MINOR
Block / sheet / refs: B1 / 04 / C101-C107, C160 (footprint copper-lcsc:CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD)
Fact: DRC reports 32 silk_over_copper warnings: the silkscreen outlines of all eight polymers are clipped by their own pads (audit/raw/drc.json). A reversed OS-CON is in the maker's short-circuit list ("Applying reverse voltage", oscon_sxv_100sxv15m.pdf p.5).
Conclusion: Whether the polarity mark survives the clipping is not visible in the data; a reversed polymer on PV_POS becomes the B1-002 fault on first sun.
Unknown: the rendered silkscreen; JLC's polarity mapping for this LCSC footprint (pad 1 = + per the symbol P_1).
Evidence: drc.json silk_over_copper entries for C101 to C107, C160; B1_pv_entry.txt C101.1 P_1 -> PV_POS.
Fix: Move the polarity bar/"+" outside the pad mask on the footprint; add pad-1 "+" text; make polymer polarity a first-article check item in ORDER_NOTES.
Bench test that proves the fix: first-article photo of each polymer against the gerber "+" mark; then power at 52 V CC 0.1 A and check leakage current < 1 mA.
```

```
ID: B1-010
Severity: MINOR
Block / sheet / refs: B1 / 03, 04 / design inputs (cross-ref B2): CHG_OUT parts during battery-absent operation
Fact: With the battery disconnected and PV present, CHG_OUT is held only by BAT_OVP: converter stops when FB > VBAT_OV, 102.5 to 105.5 % of VFB_REG (bq25756.pdf p.11; p.33 "such as occurs when the load is removed or the battery is disconnected"). BAT_OVP is sensed on FB only. CHG_OUT carries 35 V polymers C127/C137 (35SVPF39M) and 50 V MLCCs C122 to C125 (ALL.txt). PV_POS can supply up to 52 V (cold) into the buck-boost.
Conclusion: Healthy FB divider: CHG_OUT stays within 105.5 % of the charge setpoint with no battery: safe. A single open of the FB top resistor (R110, sheet 06) makes FB read 0, defeats BAT_OVP, and lets the converter drive CHG_OUT toward and above PV_POS: the 35 V and 50 V parts on CHG_OUT are then overstressed, and with the battery present the charger never reaches CV. The sheet 10 OV barrier protects CHG_BUS, not CHG_OUT. Out of my block: handed to B2.
Unknown: the BQ25756 behaviour with FB stuck at 0 (no SRN-based output OVP is described).
Evidence: bq25756.pdf p.11 VBAT_OV, p.33 6.3.9.1.3; ALL.txt C122-C127, C137, R110, CHG_FB.
Fix: For B2 to decide: a second, independent output OV sense (e.g. a resistor from CHG_OUT/SRN into the ACOV-style comparator, or a TVS/crowbar on CHG_OUT rated under 35 V) or 50 V+ output polymers.
Bench test that proves the fix: battery off, PV from a 40 V CC supply, lift R110 on a sacrificial board, record CHG_OUT: pass = it never exceeds 30 V.
```

```
ID: B1-011
Severity: NIT
Block / sheet / refs: B1 / 04 / R107, U101.32/.33 (PCB CHG_VACP route); sheet notes 1, 5, 6
Fact: (a) Note 6: "layout routes the divider top from the pin 33 pad only". PCB: R107 pad 1 -> via (185.51, 39.44) -> In3.Cu -> joins the R182 feed at (181.44, 29.64) -> via (176.75, 29.635) -> F.Cu -> C113 pad -> pins 32/33, which are tied by a 0.3 mm stub at the pads. (b) Note 5 cites the Yageo RT table (50 V precision mode) for R107 and leaves its rating OPEN; R107 is TNPW12061M00BEEA, Umax 200 V (vishay_tnpw_e3.pdf p.1 table), 37.7 % at 87.1 V [C3]. (c) Note 1: "Voc about 44 V at 25 C, design cold Voc 51.64 V at -10 C (-0.35 %/C)": 44 V gives 49.39 V; 51.64 V needs the 46 V basis of pv_cold_voc.md [C1]; FACTS F4 says 44 V. RISKS line 46 still talks about a 33 V TVS.
Conclusion: Electrically harmless (route drop is microvolts; R107 is rated), but the sheet text is wrong in three places and leaves a closed item open.
Unknown: none.
Evidence: dome-a-core.kicad_pcb CHG_VACP segments/vias; schematic.pdf p.4 notes 1, 5, 6; vishay_tnpw_e3.pdf p.1; calcs [C1], [C3].
Fix: Correct notes 1, 5, 6 (and the RISKS 33 V line); close the R107 rating item with the TNPW citation; pick one Voc(25 C) basis (44 or 46 V) everywhere.
Bench test that proves the fix: none (documentation).
```

Items checked and found clean (no finding):
- Reverse polarity: a reversed 52 V string sees Q201 off (gate clamped to about -0.6 V by D202, VGS within +/-20 V), Q201 blocking 52 % of VDS, D201/D204/D205 under their 54 V stand-off, D206/D207/D110-D112 forward-biased but carrying only Q201 + TVS leakage (IDSS 1 uA max at 25 C, bsc070n10ls5.pdf p.4; IR 2 uA per TVS, p.3). F201 carries no current. Proven up to 54 V reversed; above that D201/D204 conduct.
- Gate network: VGS max 12.7 V (64 % of 20 V); D203 BAS21 at 37.5 % of 200 V at clamp; R201 CRCW1206-HP at 38 % of 200 V; R107 at 37.7 % of 200 V; ACUV / ACOV pins at 11.76 / 1.97 V at clamp [C3].
- ACOV window at the site: 4.91 V above the 18 C Voc (46 V basis), and 0.16 V under the 54 V stand-off at the worst TCR corner [C5]. ACOV is not surge protection (100 us enter deglitch, p.14): correctly stated on the sheet.
- Hot plug: the string is a current source, so the cable ring overshoot is bounded at about Isc x Z0 = 3.8 to 4.7 V over Voc (cable L ASSUMED 48 uH) [C11]; polymer inrush is capped at Isc, under 23.5 A.
- J201: 6 to 7.5 A = 60 to 75 % of the 10 A wire-to-board rating for a 6-circuit dual-row Mini-Fit at 16 AWG, all circuits loaded (molex_ps-45750-001-001 p.9; 5569 headers listed as mates, p.7) [C10]; 600 V rating (p.8). Cross-mating: J201's PV pins are circuits 1 and 3, same row, 8.4 mm apart; every other Mini-Fit header (J301/J321 2x2, J401/J431 2x1) is smaller, so a stray pack plug in J201's shroud can touch at most one PV pin and a PV plug cannot enter a smaller shroud: no cross-mate can connect a pack across the PV input.

## 4. Coverage

| Error class | Status | Reason |
|---|---|---|
| Wrong pinout | COVERED | U101 unit A vs Table 4-1 and Figure 4-1; Q201, D207, D206, D203, D202, D110-112, F201, J201 vs datasheets and PCB pads |
| Wrong footprint/package | PARTIAL | Pad order and key pad sizes checked (U101, F201, D207, J201); Q201 custom TDSON-8 land dimensions and polymer footprint dimensions not measured against drawings |
| Voltage domain mismatch | COVERED | Every PV-node part rated against 52 V and 87.1 V [C3] |
| Absolute-max violation | COVERED | B1-001 (VAC/ACP/ACN 87.1 V > 85 V); negative clamp -0.57 V vs -0.3 V min accepted by designer (exception 19), pin current share not in datasheet: noted, not re-analysed |
| Missing pull-up/pull-down | COVERED | ACUV/ACOV driven by divider (not floating), NC pin floating as required |
| Wrong power-up default | COVERED | No firmware on these sheets; ACUV/ACOV hardware window; EN_REV = 0 at reset (B1-005) |
| Sequencing | PARTIAL | Dawn start through Q201 body diode traced; ACOV cold-dawn behaviour computed; no transient simulation |
| Back-powering | COVERED | B1-005 (night backfeed), reversed string traced |
| Current/thermal overload | PARTIAL | F201, Q201 (channel and body diode), J201, R101 checked; PV pour widths and box internal temperature not computed |
| Missing protection | COVERED | B1-002 (no PV-fed short protection), B1-001 |
| Power budget overrun | PARTIAL | Only the input side (ILIM vs F201/J201); budget belongs to other blocks |
| I2C address collision | COVERED (n/a) | No I2C device has its address set on these sheets |
| Connector mirror | COVERED | J201 pad 1 / 3 positions vs circuit numbering and silkscreen "PV-"/"PV+" placement (PV- label left of pin 1, PV+ right of pin 3) |
| Mechanical mismatch | BLIND | Header orientation vs the enclosure bulkhead not checked (enclosure files out of scope) |
| Missing test access | COVERED | TP201/TP202/TP101 present; no pads on CHG_ACP/ACN/ACUV/ACOV/VACP (designer-flagged; R108 pads usable); missing silk warnings B1-008 |

## 5. Bench tests that would settle the BLIND / UNKNOWN items

1. Surge (B1-001): 10/1000 us line-to-line and common-mode surges on a sacrificial board at 25 C and 60 C, probing U101 pin 32 to PGND and ACP-ACN; also Q201 VDS and gate during a night (Q201-off) common-mode surge to settle the Miller turn-on question.
2. PV-fed short (B1-002): CC 52 V / 6 A source, PV_POS shorted to GND at TP203, thermocouple on Q201 (before the fix this should be run only briefly to confirm the dissipation, on a sacrificial board).
3. Reversed string: CC 52 V / 6 A reversed on J201, bank connected: PV_POS to GND must stay above -0.3 V, input current < 100 uA.
4. Night backfeed (B1-005): bank on, 1 k across J201, measure.
5. ACOV/ACUV: ramp a CC-limited supply on J201 from 45 V to 56 V and back, record the stop/restart points at TP201; ramp down from 12 V to 7 V for ACUV and the floor.
6. C113 DC bias (B1-006) and D111/D112 hot leakage (B1-004).
7. Mechanical: fit the PV harness plug in J201 with the enclosure bulkhead in place (latch side, cable bend radius for 10 AWG reduced to 16 AWG at the plug).
