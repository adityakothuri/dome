# B2_charger review, run 1: TI BQ25756 MPPT charger U101 (sheets 04 to 10)

Reviewer: independent block reviewer, run 1. Date: 18 Dec 2026.
Calcs: `audit/tools/calcs_B2_charger_run1.py` (run with `python3`, exit 0). "Calc Cnn" below means the block of
that script's output with that ID; each block prints its inputs, the equation with its source page, and the result.

## 1. Scope

- Sub-netlist `audit/blocks/B2_charger.txt` (192 parts, 100 nets, from `audit/raw/netlist.xml`, kicad-cli 10.0.7).
  Off-sheet nets traced in `audit/raw/netlist.xml`: PV_POS, P1/P2_CHG_EN, ICHG_A_EN, CHG_VABS, A1_CHG_EN,
  CHG_BUS, PI_3V3, VBAT_SYS, I2C_A_*.
- Schematic `audit/raw/schematic.pdf` pages 4 to 10 (text extracted with pdftotext, notes read in raw mode).
- Board `kicad/dome-a-core/dome-a-core.kicad_pcb`, parsed read-only with Python (U101 footprint, exposed pad,
  sense routing, gate-drive routing, part distances). No KiCad tool and no Copper tool was run.
- `audit/raw/drc.json` (the one DRC run): 0 unconnected, 0 parity; the only U101 entry is
  `lib_footprint_mismatch` (the board copy of the footprint differs from the library copy: paste apertures, see 014).
- Datasheets (`refs/datasheets/`, text in `refs/datasheets/txt/`; page = PDF page): bq25756.pdf,
  bq25756evm_ug.pdf, bsc070n10ls5.pdf, srp1265a.pdf, oscon_sxv_100sxv15m.pdf, oscon_svpf_35svpf39m.pdf,
  tlv7022.pdf, lm7480-q1.pdf, tca9517a.pdf, pmeg10010elr.pdf, bzt52c_diodes.pdf, bat54ht1g.pdf, ads1115.pdf,
  ina237.pdf, pac195x.pdf, batteryspace_pcm_5175.pdf. TI E2E threads in `refs/web/ti_e2e/` (forum posts, not
  datasheets: 1451199, 1446134, 1494285, 1357460).
- Fetched for this review into `audit/datasheets/`: **SLUAAT5** ("Charging LiFePO4 Battery And Supercapacitor
  Using BQ25756", TI, Dec 2023) fetched OK on try 1 (HTTP 200, 611 809 bytes, 9 pages) as `audit/datasheets/sluaat5.pdf`.
  **BQ25756 schematic/layout checklist: FETCH FAILED twice** (the E2E FAQ page that carries it, thread 1357460,
  returned HTTP 403 with a PerimeterX captcha both times; the saved thread text has the link stripped).
  The checklist in section 3.2 is therefore built from bq25756.pdf sections 7 and 9 plus the EVM guide and is
  marked **BLIND** as to TI's own checklist wording.
- Designer material was read only to find pages (state/datasheets/*.md) and, after flagging, to quote the
  stated reason (state/DECISIONS.md D-050, D-065, D-073, D-082; state/RISKS.md R-017, R-030, R-032).
  No other review report was read.

## 2. Pin tables

### 2.1 U101 BQ25756RRVR (VQFN-36 RRV, 6.0 x 5.0 mm)

Requirement column: bq25756.pdf p.3 to p.5 (pin functions) unless another page is named.

| Pin | Name | Datasheet requirement | Design (net and parts) | Verdict |
|---|---|---|---|---|
| 1 | SCL | Open drain, 10 k pull-up to logic rail | CHG_SCL: R174 10 k to CHG_REGN; U106 SCLA | OK (rail = REGN, off when REGN off, see 005) |
| 2 | SDA | Same | CHG_SDA: R175 10 k to CHG_REGN; U106 SDAA | OK, same note |
| 3 | INT | Open drain, pull-up if used | No connect | OK electrically; see 015 |
| 4 | STAT1 | Open drain | No connect | OK; see 015 |
| 5 | STAT2 | Open drain | No connect | OK; see 015 |
| 6 | PG | Open drain, 40 V abs max (p.6) | No connect | OK; see 015 |
| 7 | CE | Pull high or low, not floating; VIL 0.4 / VIH 1.3 V (p.13) | R159 280 k to GND, R142 1 M from VBAT_SYS, JP102 0 R to CHG_CE_N with R122 4.7 k to GND, TP114 | OK: 0.046 to 0.072 V fitted (enabled), 2.2 to 3.4 V with JP102 out (calc C19) |
| 8 | TS | REGN-TS-PGND divider with a 103AT NTC | R171 10.0 k from REGN, R172 12.7 k to GND, TP106; no thermistor | Deviation: fixed 55.45 to 56.44 % (calc C17). See 012 |
| 9 | ICHG | Pull-down, ICHG = KICHG/RICHG, not floating | R181 6.81 k to CHG_ICHG_N (R114 15.8 k + ladder Q110 to Q117), TP118 | Ceiling OK as designed; no RC on pin: see 002; ceiling level: see 001 |
| 10 | ILIM_HIZ | Pull-down, KILIM/RILIM; > 3.7 V = HIZ | R117 7.15 k 0.1 % to GND; R138 1.8 k + C135 100 nF to GND; TP109 | OK: 6.71 / 6.99 / 7.28 A (calc C05) |
| 11 | FBG | Bottom of FB divider; open outside ACUV/ACOV window | R111 32.0 k to FB | OK |
| 12 | FB | Divider from battery, 0.1 % (p.60) | R110 249 k from CHG_BAT; R112 523 k + Q105 (CHG_VABS) to GND | OK: hold 13.35 to 13.61 V, absorb 14.07 to 14.35 V (calc C01) |
| 13 | SRN | 10 ohm + 100 nF (optional on SRN), 0.47 uF differential (p.4, p.59) | R106 10 ohm from CHG_BAT; C131 100 nF; C129 470 nF 16 V to SRP | OK |
| 14 | SRP | Same | R105 10 ohm from CHG_OUT; C130 100 nF | OK |
| 15 | NC | Leave floating, do not tie to PGND | No connect | OK |
| 16 | NC | Same | No connect | OK |
| 17 | PGND | Power ground | GND | OK |
| 18 | SW2 | Boost switch node | CHG_SW2: Q103 D, Q104 S, L101.2, C119 | OK |
| 19 | HIDRV2 | Gate Q4 | R134 0 R to Q104 gate | OK; routing see 007 |
| 20 | BTST2 | Cap to SW2 | R130 0 R, C119 100 nF to SW2; D102 from CHG_BST_A | OK (C119 MPN is 50 V, value field 25 V: 013) |
| 21 | LODRV2 | Gate Q3 | R133 0 R to Q103 gate | OK; routing see 007 |
| 22 | PGND | Power ground | GND | OK |
| 23 | DRV_SUP | 4.7 uF; may tie to REGN (p.7, p.59) | C121 4.7 uF 25 V; R127 10 ohm from REGN; R128 0 R to CHG_BST_A; TP107 | OK (DC-bias derating UNVERIFIED, calc C14) |
| 24 | REGN | 4.7 uF (p.7) | C120 4.7 uF + C139/C152/C154 100 nF; feeds TS divider, U102/U104, string R146-R148, R177/R178, U106 VCCA, R174/R175, NTC dividers | OK (load 2.2 mA, calc C13) |
| 25 | LODRV1 | Gate Q2 | R132 0 R to Q102 | OK; routing 007 |
| 26 | BTST1 | Cap to SW1 | R129 0 R, C118 100 nF to SW1; D101 | OK |
| 27 | HIDRV1 | Gate Q1 | R131 0 R to Q101 | OK; routing 007 |
| 28 | SW1 | Buck switch node | CHG_SW1: Q101 S, Q102 D, L101.1, C118 | OK |
| 29 | ACN | 10 ohm + 100 nF, 0.47 uF diff | R104 10 ohm from CHG_VIN; C117 100 nF; D112 clamp | OK in schematic; layout tap see 006 |
| 30 | ACP | Same | R103 10 ohm from PV_POS; C116; D111; C115 470 nF 16 V to ACN | OK |
| 31 | NC | Leave floating | No connect | OK |
| 32 | VAC | 1 uF; tie to 33 | CHG_VACP: R182 10 ohm from PV_POS; C113 1 uF 100 V; C114 100 nF; D110 | OK |
| 33 | VAC | Powers the IC; ACUV/ACOV divider referenced here (p.4) | Same net; R107 top of ACUV/ACOV divider from CHG_VACP | OK |
| 34 | ACUV | Divider | R107 1 M / R108 130 k node | OK: UV 8.15 V, DPM floor 8.96 V (calc C06) |
| 35 | ACOV | Divider | R108 / R109 26.1 k node | OK by design; margin to cold Voc 0.34 V (010) |
| 36 | FSW_SYNC | Resistor to PGND, not floating (p.22) | R118 133 k 1 % | OK: 212 / 250 / 288 kHz (calc C07) |
| 37 | Thermal pad | Solder; vias to ground plane; filled/plugged vias under paste (p.5, p.82) | GND; 3.5 x 4.5 mm copper, 12 paste apertures (about 72 % coverage, TI p.82 shows 72 %), 16 GND vias 0.85/0.3 mm; GND pours F.Cu, In1, In4, B.Cu; POFV (FACTS F11) | OK |

### 2.2 U104 / U102 TLV7022DDFR (dual open-drain comparator; tlv7022.pdf p.4 pinout, p.5 to p.8 ratings)

| Pin | Name | Requirement | U104 (A1, sheet 08) | U102 (A2, sheet 09) | Verdict |
|---|---|---|---|---|---|
| 1 | OUTA | Open drain, abs max 7 V (p.5) | A1_CHG_EN | A2_CHG_EN | OK |
| 2 | INA- | Input, VEE-0.3 to 7 V | CHG_TS1_INA (node via R166 47 k, C150 100 nF) | CHG_TS2_INA (R150, C142) | OK |
| 3 | INA+ | Input | CHG_TS1_COLDF (cold tap via R176 47 k, R168 6.8 M from EN) | CHG_TS_COLDF (R158, R156) | OK, positive feedback |
| 4 | VEE | Ground | GND | GND | OK |
| 5 | INB+ | Input | CHG_TS1_INB (node via R167 47 k, R169 6.8 M from EN, C151) | CHG_TS2_INB (R155, R157, C143) | OK, positive feedback |
| 6 | INB- | Input | CHG_TS_HOT (hot tap, C145) | CHG_TS_HOT | OK |
| 7 | OUTB | Open drain | A1_CHG_EN (wire-OR with OUTA) | A2_CHG_EN | OK |
| 8 | VCC | 1.6 to 6.5 V (p.6) | CHG_REGN | CHG_REGN | OK (4.8 to 5.2 V) |

Polarity check: comparator A pulls EN low when node > cold tap (cold, open lead); comparator B pulls EN low
when node < hot tap (hot, shorted NTC). Calc C18 confirms open lead = 96.1 % (off) and shorted NTC = 19.5 % (off).

### 2.3 U105 LM74800QDRRRQ1 (WSON-12; lm7480-q1.pdf p.3 Table 6-1)

| Pin | Name | Requirement | Design | Verdict |
|---|---|---|---|---|
| 1 | DGATE | Gate of ideal-diode FET | CHG_OVP_DG to Q108 gate | OK |
| 2 | A | Anode = source of the external FET | CHG_LINK (Q108 source) | OK |
| 3 | VSNS | Voltage sense | CHG_OVP_MID | OK |
| 4 | SW | Top of OV ladder | CHG_OVP_SW, R164 124 k | OK |
| 5 | OV | Ladder tap | R164 / R165 10.0 k node | OK: trip 15.98 / 16.50 / 17.01 V (calc C20) |
| 6 | EN/UVLO | To VS for always-on, or ladder | R173 100 k from MID; TP115 | OK (enabled whenever MID is up) |
| 7 | GND | System ground | GND | OK |
| 8 | HGATE | Gate of the HSFET | CHG_OVP_HG to Q109 | OK |
| 9 | OUT | Output rail (HSFET source) | CHG_BUS | OK |
| 10 | VS | Common-drain midpoint, 100 nF to GND | CHG_OVP_MID, C148 0.1 uF 100 V | OK |
| 11 | CAP | 100 nF CAP to VS | C147 0.1 uF 50 V to MID | OK |
| 12 | C | Cathode = FET drain | CHG_OVP_MID | OK |
| 13 | RTN (pad) | Leave floating, do NOT connect to GND | No connect | OK |

Abs max (p.4): A -65 to 70 V, VS -1 to 70 V. Worst case on this circuit is a shorted Q101 putting the string on
CHG_LINK: 52 V (ASSUMED cold Voc) < 65 V operating (p.5). OK.

### 2.4 U106 TCA9517ADGKR (VSSOP-8; tca9517a.pdf p.4 Table 4-1)

| Pin | Name | Requirement | Design | Verdict |
|---|---|---|---|---|
| 1 | VCCA | A-side supply 0.9 to 5.5 V | CHG_REGN (4.8 to 5.2 V when on, 0 V when off) | OK, but A side dead whenever REGN is off (005) |
| 2 | SCLA | Pull-up to VCCA | CHG_SCL, R174 10 k to REGN | OK |
| 3 | SDAA | Pull-up to VCCA | CHG_SDA, R175 10 k to REGN | OK |
| 4 | GND | Ground | GND | OK |
| 5 | EN | Active-high enable | PI_3V3 | OK (repeater off with Pi off) |
| 6 | SDAB | Pull-up to VCCB | I2C_A_SDA (Pi bus; pull-ups at the Pi end, B7 scope) | OK for this block |
| 7 | SCLB | Same | I2C_A_SCL | OK for this block |
| 8 | VCCB | B side and device supply 2.7 to 5.5 V | PI_3V3 | OK |

Charger bus with the Pi off: VCCB = EN = 0 V, repeater off, pins high impedance when unpowered (tca9517a.pdf p.1
features, p.11). The charger is not reachable and does not need to be: it runs from straps. Address 0x6B
(bq25756.pdf p.35); bus members ADS1115 0x48 (ads1115.pdf p.20), INA237 0x40 (ina237.pdf p.18 Table 7-2),
PAC1954 0x10 (pac195x.pdf DS page 33 Table 6-1): no collision (calc C21). The B side drives a buffered low of
about 0.5 V and must not face another static-offset buffer (tca9517a.pdf p.1 to p.2): none on I2C_A.

## 3. Findings

```
ID: B2_charger-001
Severity: MAJOR
Block / sheet / refs: B2 / sheet 07 / R181, R114, Q110, Q111, Q115, Q116 (dock legs), P1_CHG_EN, P2_CHG_EN; U101 pin 9
Fact: With either dock line high the ICHG pin sees R181 alone: 6.803 to 6.827 k, ICHG 7.03 / 7.34 / 7.64 A
  (calc C03, KICHG 48/50/52 A*kohm bq25756.pdf p.8, ICHG = KICHG/RICHG p.4). This is one limit on the whole
  charger output. Every pack whose charge path is open shares it; A1/A2 paths are opened by the NTC comparators
  only, not by the Pi. 7.64 A = 222 % of the LF-H maximum 3.45 A (FACTS F1), 116 % of the wing pack 6.6 A
  (D-082), 232 % of 3.3 A (FACTS F2) (calc C03). The A pair leg gives 6.17 A = 179 % of 3.45 A into one A pack
  (calc C03). The only per-pack limit is firmware (per-pack PAC1954 sense and ICHG_REG); a register write
  EN_ICHG_PIN = 0 removes every pin ceiling (bq25756.pdf p.4 pin 9, REG0x18 p.44; sheet 07 note 3 says the same).
  After a Pi hang the charger watchdog (40 s POR, p.44) resets ICHG_REG to its 20 A POR value while the GPIO
  lines stay latched, so the pin ceiling (7.64 A) becomes the operating current until the Pi is reset.
Conclusion: A single firmware fault (wrong split, hung loop with lines high, a stray EN_ICHG_PIN write) charges
  an A pack at up to 2.2 x its maximum with no hardware stop. The designer's bound (sheet 07 note 7: about 5 s,
  "until the Pi hardware watchdog resets the Pi", D-078, R-020) holds only if the kernel watchdog is armed by
  software; nothing on this board forces the dock lines or ICHG_A_EN low on a Pi hang.
Unknown: Whether the LF-H pack BMS has a charge over-current cut and at what level (no LF-H datasheet on file).
  Whether the Pi 5 hardware watchdog is armed in the shipped image. Real split of current between packs at
  different states of charge.
Evidence: calc C03; bq25756.pdf p.4, p.8, p.24, p.44; schematic.pdf p.7 notes 3, 7; netlist P1_CHG_EN (R429 2.7 k
  pull-down, sheet 13). Designer's reason (DECISIONS D-065): "the A pair raises the ICHG ceiling itself", owner
  "i need these to just charge properly"; RISKS R-032 states the 179 % case "held only by firmware or, with a hung Pi,
  for about 5 s".
Fix: Put a hardware per-pack current ceiling where the pack is: either a hardware current limit on each charge
  path, or make the dock legs raise the pin ceiling only to the wing maximum (6.6 A gives RICHG 7.58 k at
  KICHG 50, choose so 52/R <= 6.6 A: R >= 7.88 k) and route the A pair leg so its ceiling never exceeds
  2 x 3.45 A shared with a per-path hardware cap. At minimum: a hardware timeout (e.g. a retriggerable monostable
  fed by a Pi heartbeat) that pulls P1/P2_CHG_EN and ICHG_A_EN low when the heartbeat stops.
Bench test that proves the fix: One A pack at 100 % SOC and one at 20 %, dock line forced high with the Pi halted
  (SIGSTOP the control process, GPIO held); log per-path current (PAC1954 and a clamp meter) for 10 min. Pass:
  no path above its pack maximum at any time; with the fix the lines fall within the stated timeout.
```

```
ID: B2_charger-002
Severity: MAJOR
Block / sheet / refs: B2 / sheets 06, 07 / U101 pin 9, R181, R137 + C134 (DNP, on CHG_ICHG_N)
Fact: Pin 9 net = pin 9, R181 and TP118 only (sheet 07 note). No capacitor is on the pin. R137 1.8 k + C134
  100 nF are DNP and sit on CHG_ICHG_N, behind R181 6.81 k. The pin resistance is 22.6 k (no line), 8.44 k
  (A pair) or 6.81 k (dock) (calc C03/C04). The TI EVM fits R201 1.8 k + C201 100 nF directly on the ICHG pin
  and R200 + C202 on ILIM_HIZ (bq25756evm_ug.pdf p.17). A TI applications engineer: "I recommend installing an RC
  filter in parallel with the ILIM_HIZ and ICHG resistors when these resistors are greater than 5kohm"
  (refs/web/ti_e2e/1451199.txt). The design follows this on ILIM_HIZ (R138 + C135) but not on ICHG. In charge-current
  regulation by the pin, the pin voltage is the regulated quantity (VICHG = VREF_ICHG 2.0 V, bq25756.pdf p.4, p.24),
  so the pin node is part of the current loop. With no Pi this is exactly the regulating limit (ICHG_REG POR 20 A).
Conclusion: The pin-regulated charge (the no-Pi mode, and any time firmware sets ICHG_REG at or above the ceiling)
  runs without the filter TI recommends for resistances above 5 k; the board has no footprint on pin 9 to add it.
  Fitting R137/C134 where they are does not reproduce the EVM network: at high frequency the pin then sees
  6.81 k + (15.8 k || 1.8 k) = 8.43 k instead of 1.8 k (calc C04 text; designer's own note 8).
Unknown: Whether the loop is unstable or only noisy without the RC; TI gives no stability criterion in the datasheet.
Evidence: calc C04; bq25756evm_ug.pdf p.17; refs/web/ti_e2e/1451199.txt; bq25756.pdf p.4, p.24; schematic.pdf p.7
  note 8. Designer's reason (D-073): the RC "is not in the datasheet's application figure ... and the datasheet gives
  it no purpose; on the pin, one shorted capacitor put 1.67 k there (about 30 A: the hardware limit gone)".
Fix: Add a footprint on pin 9 for the EVM RC, but with the capacitor in series with a resistor sized so a shorted
  capacitor cannot drop the ceiling below the dock maximum: e.g. 1.8 k + 100 nF + a second 100 nF in series (two
  capacitors must fail) or a resistor of >= 22 k in the branch with a correspondingly larger capacitor; keep it DNP
  until the bench test decides, as long as the footprint exists on the pin.
Bench test that proves the fix: No Pi, ICHG pin ceiling regulating (2.21 A), battery simulator at 13.0 V,
  VIN 36 V: scope the ICHG pin (TP118) and IBAT (SRP-SRN) with 20 MHz bandwidth for 60 s, with and without the RC.
  Pass: pin ripple < 20 mV pp and IBAT ripple < 5 % of the setpoint, no limit cycling.
```

```
ID: B2_charger-003
Severity: MAJOR
Block / sheet / refs: B2 / sheet 05 / Q101 (buck high side), Q102, Q104 BSC070N10LS5
Fact: At 45 C ambient (sealed box, as the task requires) with the datasheet RthJA 50 C/W (6 cm2 single layer,
  bsc070n10ls5.pdf p.3), TI's loss equations (bq25756.pdf p.63 to p.64, eq.18 to eq.34) give for Q101 at the
  dock-line ceiling 7.64 A: 1.47 W / Tj 118 C at 36 V, 250 kHz; 1.67 W / 128 C at 44 V; 1.91 W / 141 C at 44 V,
  288 kHz; 1.92 to 2.22 W / 141 to 156 C at 53.5 V (calc C11). The loss is dominated by the turn-on overlap
  (ton 24.5 ns from Qsw 9 nC typ and the 3.4 ohm driver, eq.25/27; Qsw has no max in the datasheet). Q102 0.86 to
  1.14 W (88 to 102 C), Q104 0.72 W (81 C). At the no-Pi ceiling 2.30 A all FETs stay under 83 C (calc C11).
Conclusion: At the currents firmware is designed to command (ICHG_REG up to 7.50 A, ARCHITECTURE_V7), Q101
  reaches or passes 125 C on the only thermal figure on file, and passes Tj max 150 C (bsc070n10ls5.pdf p.3,
  Tj, Tstg -55 to 150 C) at 53.5 V and maximum fsw. The board's real RthJA (6 layers, pours) is likely lower but is not
  on file.
Unknown: Real RthJA on this board; air temperature inside the sealed box at full charge (the 45 C ambient is the
  task's figure); Rds(on) temperature factor read from Diagram 9 (p.8) as 1.45 at 125 C (graph image: UNVERIFIED
  reading); how often VIN sits at 44 V or more while charging at 7.6 A (cold, bright mornings with MPPT).
Evidence: calc C11; bsc070n10ls5.pdf p.3, p.4, p.5, p.8; bq25756.pdf p.13, p.63, p.64.
Fix: Either cap ICHG_REG in firmware and the hardware dock ceiling at a current where Q101 Tj < 110 C on a
  measured RthJA, or lower switching loss (fsw towards 212 kHz with RFSW per p.22 eq.3, a gate driver supply on
  DRV_SUP above 5 V per p.64, or a lower-Qsw FET), and add copper/thermal vias under Q101.
Bench test that proves the fix: Closed enclosure in a 45 C chamber, VIN 44 V from a PV simulator, ICHG 7.5 A into a
  battery simulator, 60 min; thermocouple on the Q101 drain tab and IR image with the lid briefly open. Pass:
  case < 105 C (Tj estimate < 110 C with RthJC 1.5 C/W, p.3).
```

```
ID: B2_charger-004
Severity: MINOR
Block / sheet / refs: B2 / sheet 07 / R114, R181, Q110 to Q117, R429, R459, R180
Fact: The no-Pi ceiling is 2.12 / 2.21 / 2.30 A (calc C03) at RICHG 22.6 k, but KICHG is characterised only at
  10 k, 5 k and 3.33 k (bq25756.pdf p.8). The designer records that the ceiling is not proven hot: Pi GPIO boot
  pull-ups (RP1 reset state "varies") against NX138BK subthreshold leakage extrapolate to 3.4 to 4.1 A at 85 C
  (RISKS R-030). 2.30 A into one A pack (the other full) is 67 % of 3.45 A and 102 % of the 2.25 A standard rate.
Conclusion: The no-Pi safety ceiling is a calculated value on an uncharacterised point plus an open leakage risk;
  in the bad case it exceeds the LF-H maximum.
Unknown: KICHG accuracy at 22.6 k; RP1 GPIO state during boot; NX138BK leakage at 0.25 V gate and 85 C.
Evidence: calc C03; bq25756.pdf p.8; RISKS R-030; sheet 07 note 6.
Fix: Stiffen the pull-downs (e.g. 1 k on the dock lines and ICHG_A_EN) or add a series pull-down FET gated by a
  Pi-alive signal; characterise KICHG at 22.6 k.
Bench test that proves the fix: No Pi, board at 85 C, battery simulator 12.8 V: measure IBAT. Then with the Pi
  booting repeatedly (power-cycle 20 times), log the peak IBAT. Pass: <= 2.30 A in both.
```

```
ID: B2_charger-005
Severity: MINOR
Block / sheet / refs: B2 / sheets 06, 08, 09 / U101 REGN, U104, U102, R177, R178, U106 VCCA, R174, R175
Fact: HIZ turns REGN off (bq25756.pdf p.21, p.22) and each MPPT full sweep "momentarily enters HIZ mode to measure
  input source open-circuit voltage" (p.29). REGN supplies the A-pack window comparators and their EN pull-ups,
  U106 VCCA and the charger I2C pull-ups (netlist CHG_REGN). With EN_MPPT = 1 and a 10 min sweep (ARCHITECTURE_V7 init)
  this happens up to 6 times an hour. The designer's power-up simulation shows A1_CHG_EN/A2_CHG_EN released for
  about 5 to 17 ms at every REGN start with a cold pack or open lead (sheet 08 note 6).
Conclusion: Each sweep (a) turns both A charge paths off and back on, (b) briefly enables charging of a cold or
  open-lead A pack, (c) removes the charger from the I2C bus mid-transaction (NACKs, possibly a half-written
  register sequence). All three are documented by the designer; (b) is a hardware safety leak, short and low energy.
Unknown: Whether an enabled ADC keeps REGN up through the sweep's HIZ (p.31 says enabling the ADC powers REGN with
  the system on battery or in HIZ; not confirmed for the sweep). REGN rise time (not on file).
Evidence: bq25756.pdf p.21, p.22, p.29, p.31; schematic.pdf p.8 note 6, p.9; netlist CHG_REGN.
Fix: Gate the comparator outputs with a REGN-good delay (RC on the EN pull-up, or power the comparators from an
  always-on rail when REGN is down); firmware: no I2C writes in the sweep window, verify writes by read-back.
Bench test that proves the fix: EN_MPPT 1, 1 min sweep period, A1 lead open (TP), scope A1_CHG_EN, REGN and the A1
  path current over 20 sweeps. Pass: A1_CHG_EN never above 1.0 V, A1 current zero.
```

```
ID: B2_charger-006
Severity: MINOR
Block / sheet / refs: B2 / layout / R104 (ACN filter), R101 (RAC_SNS), Q101 pad 8; R103, R105, R106
Fact: R104.1 sense trace runs on In2.Cu to a via at (193.61, 55.45). From that via one F.Cu trace (0.25 mm x 2.60 mm)
  goes to the inner edge of R101 pad 2 (196.21, 55.45), and a second F.Cu trace (0.30 mm x 1.40 mm) goes to Q101
  pad 8 (192.21, 55.45), which sits in CHG_VIN F.Cu zone 1. The input current R101 -> Q101 drain therefore has a
  parallel path through the sense trace. ACP (R103), SRP (R105) and SRN (R106) taps land on the inner edges of their
  shunt pads with no such second path; a 0.4 mm CHG_OUT stub hangs off the SRP sense via at (149.95, 53.36),
  ending at (150.90, 53.55) on nothing. TI asks for sense traces from the pad centres, run as differential pairs
  away from switch nodes (bq25756.pdf p.72).
Conclusion: The ACN tap reads below the true R101.2 potential: the measured input current reads 10 to 27 % high,
  so the input current limit acts 10 to 27 % early (calc C22, pour resistance assumed 0.3 to 1.0 mohm). Safe
  direction, but IAC telemetry and ILIM are wrong by that amount.
Unknown: The pour resistance between R101.2 and Q101.8 (not extracted); whether the dangling SRP stub is a DRC
  artefact (DRC lists no dangling track for it).
Evidence: calc C22; board file segments and vias quoted above; bq25756.pdf p.72 Table 9-1.
Fix: Delete the 0.30 mm F.Cu segment from the ACN via to Q101 pad 8 so the sense line touches only R101.2; delete
  the SRP stub; optionally move taps to pad centres per TI.
Bench test that proves the fix: PV simulator at 36 V, known input current 3.00 A (calibrated shunt in series),
  read IAC_ADC and the ILIM_HIZ pin voltage (TP109: VILIM = IAC x RILIM x VREF / KILIM, p.29). Pass: within 3 %.
```

```
ID: B2_charger-007
Severity: MINOR
Block / sheet / refs: B2 / layout / U101 pins 19, 21, 25, 27, 18, 28; R131 to R134; Q101 to Q104; C118, C119
Fact: U101 sits about 20 to 24 mm from the FETs (U101 at 171.8, 35.7; Q101 190.2, 52.4; Q104 153.5, 52.4).
  Gate-drive nets from the pins: HIDRV1 19.4 mm (widths 0.2 and 0.5 mm, F.Cu and B.Cu, 2 vias), HIDRV2 22.6 mm
  (0.25 to 0.5 mm, 2 vias), LODRV1 24.6 mm, LODRV2 21.5 mm (0.2 to 0.5 mm, via In2.Cu); SW1 26.4 mm, SW2 43.2 mm;
  BTST caps C118/C119 8.9 mm from U101. Gate resistors are 0 ohm, snubbers DNP. TI: "Minimize gate drive length
  and aim for at least 20-mil gate drive trace width"; route HIDRV with its SW; BTST and DRV_SUP caps "as close as
  possible to the IC" (bq25756.pdf p.71).
Conclusion: Gate loops are long, necked to 0.2 mm (7.9 mil) in places and change layer; this raises gate-loop
  inductance and ringing, and the risk of dv/dt turn-on of the low-side FETs at 44 to 53 V. Not a schematic error;
  the layout departs from TI's guidance.
Unknown: Whether HIDRV and SW run as a pair along the whole route (not traced segment by segment); actual ringing.
Evidence: board-file parse (net lengths, widths, vias, part distances quoted); bq25756.pdf p.71 Table 9-1.
Fix: Move U101 closer to the bridge or widen gate traces to >= 0.5 mm along their whole length with HIDRV/SW
  paired on adjacent layers; keep the 0 R footprints to fit 2.2 to 4.7 ohm if ringing shows.
Bench test that proves the fix: VIN 53 V, 7.5 A, scope Q102 VGS (differential probe at the FET) and SW1 at
  500 MHz bandwidth. Pass: no VGS excursion above 1.0 V while Q102 is meant to be off; SW1 overshoot < 70 V.
```

```
ID: B2_charger-008
Severity: MINOR
Block / sheet / refs: B2 / sheet 06 / U101 POR register defaults (no-Pi mode)
Fact: With no Pi the charger runs on POR values (bq25756.pdf p.39 to p.47): VRECHG 97.6 % of VFB_REG, VBAT_LOWV
  71.4 %, EN_TERM 1 with ITERM = lower of 10 % of the pin (0.22 A) and 2 A, EN_PFM 1, safety timer 12 h. TI's
  LiFePO4 note recommends VRECHG 93 % and VBAT_LOWV 55 % (audit/datasheets/sluaat5.pdf p.3; also bq25756.pdf p.25),
  and the datasheet recommends EN_PFM = 0 when termination is below 2 A (p.22). TI E2E 1494285 recommends EN_PFM 0
  and EN_TERM 0 without a battery; 1446134 shows terminate / restart cycling with no battery; 1451199 shows a start
  failure into a load under default precharge settings until EN_PRECHG = 0.
Conclusion: The no-Pi mode is safe (hold voltage 13.48 V, ceiling 2.30 A) but not as TI recommends for LiFePO4:
  after termination at 0.22 A the charger waits for 13.15 V (97.6 % of 13.48 V) before recharging, and runs PFM
  against TI's advice. With all pack paths closed (cold, hot, unplugged) the charger sees only R143 22 k and U105
  as load and may cycle or fail to start, which only matters for bring-up.
Unknown: Start-up behaviour into CHG_BUS with every pack path off (bench).
Evidence: bq25756.pdf p.22, p.23, p.25, p.26, p.39 to p.47; sluaat5.pdf p.3; refs/web/ti_e2e/1494285.txt,
  1446134.txt, 1451199.txt; ARCHITECTURE_V7 firmware init (sets VBAT_LOWV 55 %, VRECHG 93 %, EN_TERM 0, EN_PFM 0
  when the Pi runs).
Fix: Accept and document for the no-Pi mode, or move the no-Pi defaults by hardware (not possible for these
  bits: they are register-only). Firmware already writes the LiFePO4 values; add a check that re-applies them after
  every charger watchdog expiry (they reset on watchdog, p.44).
Bench test that proves the fix: No Pi, battery simulator in CV, all pack paths open: confirm the charger starts
  and holds CHG_BUS at 13.48 V +/-1 % for 30 min; then connect a pack at 13.3 V and confirm charging resumes.
```

```
ID: B2_charger-009
Severity: MINOR
Block / sheet / refs: B2 / sheet 06 / Q105, R112, CHG_VABS
Fact: Absorb is 14.21 V nominal, hold 13.48 V (calc C01). The hold-mode VBAT_OV trip is 104 % of 13.48 V =
  14.01 V nominal (13.71 to 14.33 V) (calc C02, VBAT_OV p.11). Switching CHG_VABS low with the pack still at
  absorb voltage puts VBAT above the hold-mode VBAT_OV threshold.
Conclusion: Every absorb-to-hold step can raise a battery over-voltage fault (converter stops, fault flag set)
  until the pack relaxes; harmless to the pack but it is a fault event per day that firmware must expect.
Unknown: How fast the LF-H and wing packs relax from 14.2 V to under 14.0 V after charge stops.
Evidence: calc C01, C02; bq25756.pdf p.11; schematic sheet 06 (R112, Q105, R113).
Fix: Firmware: stop charging (or lower ICHG_REG to 0.4 A) for a few minutes before dropping CHG_VABS, then
  clear the fault flag; or accept and document.
Bench test that proves the fix: Battery simulator with 50 mohm series R at 14.2 V, toggle CHG_VABS; read the fault
  register (BAT_OVP) 1 s later. Pass: no BAT_OVP flag with the firmware sequence.
```

```
ID: B2_charger-010
Severity: MINOR
Block / sheet / refs: B2 / sheet 04 / R107, R108, R109 (ACOV), U101 VAC/ACP/ACN/SW1, Q101/Q102; D206 (B1)
Fact: ACOV trips at 52.34 / 53.15 / 53.52 V (calc C06, VREF_ACOV p.10). The cold-Voc design figure is 52 V,
  ASSUMED with no panel datasheet on file (FACTS F4): margin 0.34 V at the low corner. Above ACOV the converter does
  not switch (p.10, p.21). Separately, the PV-entry TVS D206 5.0SMDJ54A clamps at VC 87.1 V at 57.5 A (netlist value
  field); VAC/ACP/ACN/SW abs max is 85 V (p.6): 102 %. VAC is behind R182 10 ohm + C113 1 uF; ACP/ACN are behind
  10 ohm + 100 nF and PMEG clamps; SW1 and Q101/Q102 (100 V) see the clamp level through the input bus.
Conclusion: On cold, clear mornings the charger may refuse to start until the panels warm and Voc falls below
  52.3 V; a surge at the TVS's rated current exceeds the IC's abs max on the unfiltered pins (rare event).
Unknown: Real panel Voc temperature coefficient and the coldest site temperature; real surge current at the site.
Evidence: calc C06; bq25756.pdf p.6, p.10; FACTS F4; netlist PV_POS (D206).
Fix: Raise ACOV to about 56 V (R109 24.3 k gives 1.2 / (24.3 / 1154.3) = 57.0 V nominal; check the IC's 70 V VAC
  operating limit p.7) once the panel datasheet is on file; accept the surge corner or use a lower-clamp TVS.
Bench test that proves the fix: PV simulator set to Voc 53.0 V, Isc 6 A: confirm the charger starts and tracks.
```

```
ID: B2_charger-011
Severity: MINOR
Block / sheet / refs: B2 / sheet 06 / C127, C137 (CHG_OUT), C128, C138 (CHG_BAT) 35SVPF39M 35 V; C122 to C125 50 V
Fact: With Q101 and Q104 shorted (or HIDRV1 stuck) CHG_OUT and CHG_BAT follow the string, up to 52 V (ASSUMED):
  the 35 V polymers sit at 149 % and the 50 V X7R at 104 % of rating (calc C15). The OV barrier (U105, Q108/Q109,
  trip 15.98 to 17.01 V, calc C20) protects CHG_BUS and the packs, not these capacitors.
Conclusion: A first fault in the bridge over-stresses four polymers; polymer failure mode is usually short, which
  then loads the string (current limited by the PV source and F201 10 A). Designer has this as PLAN exception 20 /
  R-017 (HIGH).
Unknown: Polymer failure mode at 149 % (manufacturer data not on file).
Evidence: calc C15, C20; RISKS R-017; DECISIONS line 482 ("the four 35 V output polymers ... are then over rating").
Fix: 50 V polymers on CHG_OUT/CHG_BAT (e.g. 50SVPF39M, same footprint family, 8 x 11.9 mm: footprint change), or
  accept as documented.
Bench test that proves the fix: Not bench-safe on the build; review only (fault injection on a sacrificial board:
  short Q101 with the string at 45 V and observe).
```

```
ID: B2_charger-012
Severity: MINOR
Block / sheet / refs: B2 / sheets 06, 08, 09 / R171, R172 (TS), R146, R147, R148 (shared window string), U104, U102
Fact: The TS pin is on a fixed divider at 55.45 to 56.44 % of REGN, always in the normal band (calc C17); the
  charger's own NTC protection never acts. The A packs are temperature-gated by U104/U102 per path; the window is
  cold 1.7 to 5.7 C / hot 39.7 to 43.8 C over B 3380 to 3950 and tolerances (calc C18), inside 0 to 45 C. One
  shared string R146/R147/R148 sets both taps for both packs: R147 open puts the cold tap at REGN and the hot tap at
  0 V, so neither comparator can ever trip on either pack (calc C18 tap equations; sheet 08 designer note says the
  same). Dock packs have no hardware temperature cut on this block (Pi only).
Conclusion: The task's expectation (TS pin reading the pack thermistor) is not met by design (D-050); the
  replacement is sound per pack, but one open 0603 removes both temperature cuts of both A packs silently.
Unknown: LF-H pack NTC type (B value) and that the J101/J102 lead is the pack's internal NTC (no LF-H datasheet).
Evidence: calc C17, C18; bq25756.pdf p.11, p.27; DECISIONS D-050 ("one A NTC open / unplugged / hot stops ALL
  charging, docks included" was the reason to move off TS).
Fix: Split the string per pack (two strings) or add a plausibility check: the Pi reads both taps (or CHG_TS_HOT)
  through the ADS1115 and alarms; bring-up test of each cut.
Bench test that proves the fix: With R147 lifted, put a 2 k resistor (hot) on J101: A1_CHG_EN must go low.
  Per-board: 33 k (cold, about 0 C B3435) and 4.4 k (about 45 C) on J101 and J102: EN low in both.
```

```
ID: B2_charger-013
Severity: MINOR
Block / sheet / refs: B2 / sheets 04, 05, 06, 07, 10 / notes and fields
Fact: (a) Sheet 04 note: "TS reads the A1 pack NTC divider (sheet 08)" while TS is on the fixed R171/R172
  divider (sheet 06, D-050). (b) C118, C119 (BTST) Value/Rating fields "25 V" and C135 "10 V" while the MPN
  CC0603KRX7R9BB104 is the 50 V part and the sheet text says 50 V. (c) TP111 / JP101 / intent texts still quote
  "8.44 A" (pre-D-068; designer's own RISKS entry). (d) FACTS F2 gives the wing pack "charge 1.32 A standard /
  3.3 A max" (PR-CU-R567); sheet 07 and D-082 give 6.6 A (BatterySpace 266) and state the PR-CU-R567 figures belonged
  to a different pack. (e) FACTS "LF-H pack" pointer names state/datasheets/batteryspace_266.md and
  batteryspace_pcm_5175.pdf, which describe the wing pack, not the LF-H.
Conclusion: Documentation contradicts the design in five places; (a) misleads bring-up, (b) can lead to a wrong
  BOM substitution (harmless at BTST: 5 V stress), (d)/(e) leave the A-pack limits without a datasheet.
Unknown: The LF-H pack's own charge OV and OC limits.
Evidence: schematic.pdf p.4 note 10, p.5 parts text, p.10 note; netlist value fields; audit/FACTS.md F2 and
  source list; DECISIONS D-082.
Fix: Correct the notes and fields; put the LF-H datasheet on file; correct FACTS F2.
Bench test that proves the fix: Review only.
```

```
ID: B2_charger-014
Severity: NIT
Block / sheet / refs: B2 / layout / U101 footprint copper-lcsc:TQFN-36_L6.0-W5.0-P0.50-BL-EP-1
Fact: Board pads 0.3 x 0.7 mm at row centres +/-2.5 / +/-3.0 mm (5.0 / 6.0 mm apart); EP 4.5 x 3.5 mm. TI land
  (bq25756.pdf p.81): 0.25 x 0.6 mm at 4.8 / 5.8 mm, EP 4.6 x 3.6. Pad-to-pad gap 0.2 mm vs TI 0.25 mm; EP-to-pad
  gap 0.4 mm. The board copy has 12 paste apertures on the EP (about 72 %, matches TI p.82) while the library copy
  has full paste (DRC lib_footprint_mismatch).
Conclusion: Works, but a slightly wider land than TI's: higher bridging risk at 0.2 mm gaps; the library copy, if
  re-synced, would print full paste on the EP.
Unknown: JLC stencil and mask-dam capability at 0.2 mm (L2 scope).
Evidence: board file U101 pad list; bq25756.pdf p.81, p.82; audit/raw/drc.json.
Fix: Use TI's land (0.25 x 0.6 at 4.8 / 5.8) and update the library copy to match the board copy's paste.
Bench test that proves the fix: X-ray of U101 on the first 5 boards: no bridges, EP voiding < 30 %.
```

```
ID: B2_charger-015
Severity: NIT
Block / sheet / refs: B2 / sheet 06 / U101 pins 3 to 6 (INT, STAT1, STAT2, PG)
Fact: All four open-drain status pins are no-connect. The Pi gets charger state only over I2C, which is dead
  whenever REGN is off (finding 005) and when the Pi is off.
Conclusion: No hardware status (no LED, no Pi input) for field debugging of a charger that will not start.
Unknown: None.
Evidence: netlist U101 pins 3 to 6; bq25756.pdf p.3.
Fix: A test pad on STAT1 and PG with a 100 k pull-up to REGN (PG may be pulled to up to 40 V, p.6).
Bench test that proves the fix: Review only.
```

### 3.1 Checked and found correct (no finding)

- R102 = 5 mohm as required when the ICHG pin is used (bq25756.pdf p.24, p.62); R101 = 2 mohm (p.62).
- SRP/SRN and ACP/ACN filters 10 ohm / 470 nF / 100 nF match Figure 7-1 (p.59); polarity right (SRP on the
  converter side, ACP on the source side).
- FB: hold 13.35 to 13.61 V, absorb 14.07 to 14.35 V worst case (calc C01), under the wing PCM trip 15.50 V (margin
  1.15 V) and the 15.6 V over-charge; Pi-dead default = hold (R113 pull-down on CHG_VABS). FB top taken at the SRN
  Kelvin node (R110.1 in the same local pour as R106.1): regulation point correct (p.72).
- ICHG ladder logic: ceilings 2.21 / 5.92 / 7.34 A nominal as the sheet says (calc C03); precharge 20 % and ITERM
  10 % of the pin value (p.23, p.26). Pi-dead lines all pulled low (R429, R459, R180).
- ILIM 6.71 to 7.28 A (calc C05), with its RC on the pin.
- fsw 250 kHz; L 10 uH in 2.2 to 15 uH; L/DCR 0.48 to 0.91 uH/mohm in 0.05 to 1.26 (calc C10); worst peak
  11.49 A vs Isat 15.5 A (calc C08); copper loss 1.0 to 1.3 W, rise about 25 C plus unknown core loss (calc C10).
- CIN 105 uF and COUT 140 uF after derating, >= 80 uF (calc C15); input ripple 3.7 A rms over four 2.35 A
  polymers plus eight ceramics on CHG_VIN; bulk split on both sides of both shunts (p.61).
- CSW 0.88 nF < 160/VIN = 2.99 nF (calc C12). REGN LDO 0.67 W buck at 53.5 V, 0.28 W buck-boost (calc C13),
  under the 1 W SOA (p.21).
- External bootstrap diodes D101/D102 from DRV_SUP via R128 (EVM p.15); BTST droop 0.20 V (calc C14).
- CE: hardware strap, charge enabled with the Pi dead (calc C19). NC pins floating. FBG to the FB bottom.
- OV barrier: back-to-back common-drain per the LM74800 pin table; trip 15.98 to 17.01 V, release 14.59 to
  15.56 V, above the absorb maximum 14.35 V (no nuisance trip) (calc C20). With the packs' paths closed and PV
  present, the charger holds CHG_LINK/CHG_BUS at the hold voltage into R143 22 k. At night CHG_BAT and CHG_BUS are
  unpowered (barrier and pack charge paths block reverse; sheet 08 note), so U105 draws nothing then. JP101 is a
  fitted 1 mohm link (58 mW at 7.64 A); JP103/JP104 DNP bypasses.
- Barrier drop 147 mV at 7.64 A hot (calc C16): the packs see less than CHG_BAT (safe side).
- Exposed pad: 16 GND vias 0.3 mm drill, 72 % paste in 12 windows, POFV (FACTS F11).
- Power-up with the Pi dead: CE low, ICHG_REG 20 A (pin rules), ceiling 2.12 to 2.30 A, hold 13.48 V, TS normal,
  MPPT off (VAC regulated at the ACUV_DPM floor 8.96 V), docks off, A packs gated by their own NTC windows. The
  charger charges safely with the Pi dead, subject to 004.

### 3.2 TI BQ25756 schematic/layout checklist (source BLIND)

**Checklist source: BLIND.** TI's own checklist could not be fetched (HTTP 403 captcha, two tries). Rows below
are built from bq25756.pdf section 7 (Application, p.59 to p.65), section 9 (Layout, p.71 to p.72), the pin table
(p.3 to p.5), ROC (p.7), the EVM guide and SLUAAT5.

| Row | Requirement | Design | Verdict | Evidence |
|---|---|---|---|---|
| 1 | CVAC >= 1 uF at VAC (p.7, Fig 7-1 p.59) | C113 1 uF 100 V 1206 + C114 100 nF, 5 to 6 mm from U101 | PASS (DC-bias derating UNVERIFIED) | netlist; calc C14 |
| 2 | ACUV/ACOV divider referenced to pin 33 (p.4) | R107 from CHG_VACP (pins 32/33) | PASS | netlist |
| 3 | RAC_SNS 2 mohm (or 5) (p.7, p.62) | R101 2 mohm WSL2512 | PASS | netlist |
| 4 | ACP/ACN 10 ohm + 470 nF diff + 100 nF CM (p.4, p.59) | R103/R104, C115, C116/C117 | PASS | netlist |
| 5 | RBAT_SNS fixed 5 mohm (p.24, p.62) | R102 5 mohm | PASS | netlist |
| 6 | SRP/SRN filter as ACP/ACN (p.4, p.59) | R105/R106, C129, C130/C131 | PASS | netlist |
| 7 | Kelvin sense from pad centres, differential pairs away from SW (p.72) | Taps at inner pad edges; ACN has a parallel path to Q101.8 | FAIL (MINOR) | 006, calc C22 |
| 8 | FB divider 0.1 %, RTOP 249 k (p.60, Fig 7-1) | R110/R111 0.1 %, R112 1 % (absorb leg) | PASS | calc C01 |
| 9 | Divider tops to the regulation point (p.72) | R110 on the SRN Kelvin node | PASS | board file |
| 10 | ICHG pull-down, not floating (p.4) | R181 + R114 ladder | PASS | calc C03 |
| 11 | RC on ICHG/ILIM when > 5 k (EVM p.17; E2E 1451199) | ILIM yes; ICHG no | FAIL (MAJOR) | 002, calc C04 |
| 12 | FSW resistor to PGND (p.22) | R118 133 k | PASS | calc C07 |
| 13 | TS divider REGN-TS-PGND with NTC on the pack (p.4, p.27; SLUAAT5 p.4) | Fixed divider, per-path comparators | DEVIATION | 012, calc C17/C18 |
| 14 | CE driven high or low (p.4) | Strap via JP102 | PASS | calc C19 |
| 15 | NC pins 15, 16, 31 floating (p.4, p.5) | No connect | PASS | netlist |
| 16 | REGN and DRV_SUP 4.7 uF, 10 ohm REGN to DRV_SUP (p.7, Fig 7-1) | C120, C121, R127 | PASS | netlist |
| 17 | BTST caps, close to the IC (p.71) | C118/C119 100 nF, 8.9 mm from U101 | PARTIAL | 007 |
| 18 | L 2.2 to 15 uH, DCR 1.75 to 60 mohm, L/DCR window (p.7, p.60) | 10 uH, 13.2/16.5 mohm | PASS | calc C10 |
| 19 | Isat >= IL + dI/2 (eq.11, p.60) | 11.49 A vs 15.5 A | PASS | calc C08 |
| 20 | CIN, COUT >= 80 uF after derating (p.7) | 105 / 140 uF | PASS | calc C15 |
| 21 | Bulk split on both sides of each shunt (p.61) | 4+4 polymers on input, 2+2 on output | PASS | netlist |
| 22 | CSW < 160/VIN nF (p.63) | 0.88 nF | PASS | calc C12 |
| 23 | FET choice: FOM and losses (p.62 to p.64) | BSC070N10LS5 | PARTIAL: thermal at 7.6 A | 003, calc C11 |
| 24 | Gate drive >= 20 mil, short, HIDRV paired with SW, away from LODRV (p.71) | 19 to 25 mm, 0.2 to 0.5 mm, layer changes | FAIL (MINOR) | 007 |
| 25 | Buck input / boost output loops tight, same side (p.71) | All on F.Cu; C112 100 nF about 4.4 mm from Q101/Q102; loop area not measured | PARTIAL | board file |
| 26 | Thermal pad soldered, vias to GND, vias filled under paste (p.5, p.82) | 16 vias, 72 % paste, POFV | PASS | board file, FACTS F11 |
| 27 | Programming resistors with short ground return (p.72) | R117 4.1 mm, R181 4.6 mm, R118 5.6 mm from U101; return path not traced | PARTIAL | board file |
| 28 | I2C pull-ups (p.3) | 10 k to REGN | PASS | netlist |
| 29 | Snubber / damping placeholders (EVM p.15) | R135/C132, R136/C133, R139/C136 DNP footprints | PASS | netlist |
| 30 | LiFePO4 register settings VRECHG 93 %, VBAT_LOWV 55 % (SLUAAT5 p.3) | Firmware writes them; POR does not | PARTIAL | 008 |
| 31 | System load in parallel with the battery for MPPT (p.30) | Charger output feeds packs only (CHG_BUS); loads on VBAT_SYS | INFO: MPPT measures IBAT of the packs only; no rule broken | netlist |

## 4. Coverage

| Error class | Status | Reason |
|---|---|---|
| Wrong pinout | COVERED | U101 36 pins + EP, U102/U104, U105, U106 against datasheet pin tables; Q101 to Q104, Q108/Q109 S/G/D mapping against bsc070n10ls5.pdf p.1 |
| Footprint | PARTIAL | U101 land vs TI land (014); FET footprint is a custom "Gap1.3mm" variant: pad numbering checked, outline dimensions vs bsc070n10ls5.pdf p.10 figure not compared |
| Voltage domain | COVERED | REGN-powered comparators, buffer A side, CE from VBAT_SYS divider, TS, NTC nodes |
| Abs max | COVERED | VAC/SW 85 V vs Voc and TVS (010), CE 6 V (C19), TLV7022 inputs 7 V, LM74800 70 V, output caps in fault (011) |
| Pull-ups | COVERED | I2C to REGN, EN pull-ups to REGN, dock/A line pull-downs |
| Power-up default | COVERED | Pi-dead table in 3.1; register PORs (008) |
| Sequencing | PARTIAL | REGN start release of A enables (005) taken from the designer's simulation, not re-simulated |
| Back-powering | COVERED | TCA9517A unpowered pins high-Z; CHG_BAT/CHG_BUS dead at night via the barrier and pack paths; NTC lead on pack + clamped (D105/D106) |
| Current / thermal | PARTIAL | FET, inductor, shunt, barrier losses calculated (003); real RthJA, core loss and box air temperature not on file |
| Missing protection | COVERED | Per-pack hardware current cap missing (001); TS single point (012) |
| Power budget | COVERED | REGN load and LDO dissipation (C13) |
| I2C address collision | COVERED | C21 |
| Connector mirror | PARTIAL | J101/J102 2-pin NTC leads are symmetric (NTC is unpolarised); mating cable pinout not on file |
| Mechanical | BLIND | Not in this block's brief beyond the U101 land; L2 covers mechanics |
| Test access | COVERED | TP105 to TP120, TP111/TP112 load and external-charger pads; status pins absent (015) |

## 5. Bench tests for the BLIND and UNKNOWN items

1. Q101 thermal (003): 45 C chamber, closed box, VIN 44 V, 7.5 A, 60 min, thermocouple on Q101 tab.
2. ICHG pin stability with and without an RC (002): scope TP118 and IBAT in pin-regulated mode.
3. No-Pi ceiling hot and through Pi boots (004): 85 C, IBAT peak logging.
4. MPPT sweep effects (005): A1_CHG_EN, REGN and A1 current over 20 sweeps with the A1 lead open.
5. Gate ringing (007): Q102 VGS and SW1 at 53 V, 7.5 A, 500 MHz bandwidth.
6. Start-up into a closed CHG_BUS (008): no Pi, all pack paths off.
7. ACOV margin (010): PV simulator at Voc 53.0 V.
8. LF-H pack data: get the LF-H datasheet (charge OV, OC, NTC type) before trusting 001 and 012.
9. Mechanical (BLIND): fit check of U101 paste release and X-ray (014).

## 6. Open questions for the coordinator

- FACTS F2 (wing 3.3 A max, PR-CU-R567) conflicts with D-082 and sheet 07 (BatterySpace 266, 6.6 A). D-082 says
  the 3.3 A figures belonged to another pack. FACTS should be corrected; this review used both (calc C03).
- FACTS "LF-H pack" source row points at the wing-pack files. There is no LF-H datasheet on file, so the A-pack
  limits (3.45 A, OV, NTC) rest on the owner's figures only.
