# B4_pi_5v, run 1: Raspberry Pi 5 V supply (sheet 16_pi_supply)

Reviewer: independent block reviewer, 18 Dec 2026. Hostile review: guilty until proven.
Calcs: `audit/tools/calcs_B4_pi_5v.py` (run `python3 audit/tools/calcs_B4_pi_5v.py`; output lines are tagged `[Cnn.x]` and cited below).
Abbreviations for evidence: TPS = `refs/datasheets/tps56837.pdf` (SLVSGM3B); LM = `refs/datasheets/lm74700-q1.pdf` (SNOSD17G); BSC = `refs/datasheets/bsc014n04ls.pdf` (Rev 2.7); MWSA = `refs/datasheets/mwsa1004s.pdf` (page 8 rendered); MF = `refs/datasheets/molex_ps-43045-001_microfit.pdf` (PS-43045); PSU = `refs/web/rpi/docs_raspberry-pi_power-supplies.txt`; GPIO = `refs/web/rpi/docs_raspberry-pi_gpio-on-raspberry-pi.txt`; HAT = `refs/web/rpi/hat_plus_spec.txt`; SCH16 = `audit/raw/schematic.pdf` page 16; NET = `audit/blocks/B4_pi_5v.txt` / `ALL.txt`.

## 1. Scope and what was checked

Parts: U1001 TPS56837RPAR, U1002 LM74700QDBVRQ1, Q1001 BSC014N04LS, L1001 MWSA1004S-3R3MT, C1001 to C1018, R1001 to R1008, R1020, R1022, R1023, JP1001 (force-on header), JP1002 (1 mohm link), J1001 (Molex 43045-2001 Pi harness header), TP1001 to TP1005. Nets crossing the block were followed into the parts they reach (U106, U465, U501, U502, U1401, U407, U437, U1201, Q105, Q115 to Q117, Q1701, D1202, D1205, D1701, D1704) for the back-power and pull-up checks only.

Checked:
- Every pin of U1001, U1002, Q1001, L1001, J1001, JP1001, JP1002 against the datasheet (section 2).
- TPS56837: input range vs bank range and the SMDJ16A clamp; FB divider with VFB and resistor tolerance; output caps vs Table 7-2; MODE / frequency / current limit; soft start; inductor ripple, peak, RMS, Isat at the real load and at the valley limit; thermal (with what is on file).
- EN hardware low-voltage cut: start / stop with tolerance, against the pack PCM cut-off; force-on jumper; default power-up state.
- LM74700 + Q1001: orientation, gate drive, VCAP sizing, drop at 5 A, reverse blocking when the Pi runs on its USB-C.
- 5 V budget, J1001 terminal current, voltage at the Pi header pins (static worst, end-of-life, load step), Pi USB 600 mA / 1.6 A configuration.
- Every J1001 signal line: what drives / pulls it, any rail above 3.3 V, any back-power path into the Pi's GPIO or 3V3 while the Pi is off or in STANDBY.
- Test access on +5 V, EN, PG.

Not checked here (other blocks / BLIND, section 5): the PCB copper and via count around U1001 (layout), the Pi-end crimp terminal and the Pi header pin ratings (no datasheet on file), the Pi 5's own input capacitance, input maximum and brown-out level (not published, not on file).

## 2. Pin tables

### U1001 TPS56837RPAR (VQFN-HR 10, RPA0010A)

| Pin | DS name / function | Net (NET) | What the datasheet requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | EN, enable; divider from VIN for external UVLO; internal Ip 1 uA, Ih 3 uA | PI_5V_EN: R1023 97.6 k to VBAT_SYS, R1007 10.7 k to GND, C1018 1 uF, R1022 86.6 k via JP1001, TP1005 | <= 5.5 V rec, 6 V abs; VEN_ON 1.18 typ / 1.26 max, VEN_OFF 1.00 min / 1.07 typ | OK (2.67 V worst at the 26 V clamp; 5.05 V with JP1001 fitted). UV levels: see B4-001 | TPS p.3 T4-1, p.4, p.5, p.14 Fig.6-2 Eq.2-4; [C02.2-4], [C03.1] |
| 2 | FB | PI_FB: R1003 10.0 k 0.1 % to GND; R1020 909 R from PI_FB_MID; C1001 150 pF from PI_FF | VOUT = 0.6 x (1 + R6/R7); 1 % or better resistors; FB <= 5.5 V | OK (5.071 / 5.158 / 5.245 V) | TPS p.18 Eq.6, p.5; [C01.2] |
| 3 | AGND | GND | Join PGND at one point | OK in netlist; single-point join is layout: UNVERIFIABLE here | TPS p.3, p.23 |
| 4 | PG, open drain, pull-up to < 5.5 V (TI: 100 k) | PI_5V_PG: R1008 100 k to PI_5V_BUCK, TP1004 | <= 5.5 V rec, 6 V abs | OK (5.245 V max). Nothing reads PG (TP only) | TPS p.3, p.4, p.15 |
| 5 | SS, cap to AGND | PI_SS: C1012 47 nF 25 V | Tss = Css x 0.6 / 6 uA | OK, 4.70 ms (4.23 to 5.17 ms) | TPS p.13 Eq.1, p.6; [C07.1] |
| 6 | SW | PI_SW: L1001.1, C1011.2 | to inductor, short wide trace | OK (netlist) | TPS p.3 |
| 7 | BOOT | PI_BOOT: R1006 0 R to C1011 0.1 uF 50 V X7R to SW | 0.1 uF, X5R or better, >= 10 V | OK | TPS p.21 7.2.2.5 |
| 8 | VIN | VBAT_SYS: C1007/8/9/15/16 10 uF 50 V X7R 1206, C1010 0.1 uF 50 V 0603 | 4.5 to 28 V rec, 32 V abs; > 10 uF ceramic + 0.1 uF; rating > max VIN | OK: 26.0 V clamp = 93 % of 28 V rec, 81 % of 32 V abs | TPS p.4, p.20 7.2.2.4; [C03.3] |
| 9 | PGND | GND | power ground | OK | TPS p.3 |
| 10 | MODE, resistor to AGND | PI_MODE: R1001 10.0 k 1 % | 10 k = 500 kHz, ILIM-1 (6 / 7.2 / 8.5 A valley) | OK | TPS p.13 Table 6-1, p.5 |

Footprint `copper-lcsc:VQFN-10_L3.0-W3.0-P0.50-TPS56838RPAR` (read from the .kicad_pcb): pins 1-4 one row at 0.5 pitch, 5 and 10 at the row ends 0.47 inward, 7 in line with 5, 6 a 1.8 x 0.25 bar between 5 and 7, 9 a 0.4 x 2.1 bar, 8 a bar with 3 fingers. Compared by eye with TI's RPA0010A land pattern (TPS p.32, rendered): same arrangement and sizes within about 0.1 mm. OK.

### U1002 LM74700QDBVRQ1 (SOT-23-6 DBV)

| Pin | DS name / function | Net | What the datasheet requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | VCAP, charge-pump cap to ANODE | PI_OR_VCAP: C1013 0.1 uF 50 V X7R 0603 (10 %) to PI_5V_ANODE | >= 0.1 uF (min); >= 10 x Ciss (60 nF with Ciss max) | SUSPECT: nominal = the minimum, 90 nF at -10 % (B4-008) | LM p.5 rec op, p.17; [C08.1] |
| 2 | GND | GND | ground | OK | LM p.3 |
| 3 | EN | PI_5V_ANODE | high > 2.6 V max, may be tied to ANODE | OK (always on) | LM p.3, p.6, p.15 |
| 4 | CATHODE, to FET drain | +5V_PI (C1006 0.1 uF, C1005 22 uF, C1401, C1402, U1401.IN, J1001.10/.20) | >= 0.1 uF | OK | LM p.3, p.5 |
| 5 | GATE, to FET gate | PI_OR_GATE: Q1001.4 | FET VGS >= 15 V rating | OK (BSC +/-20 V) | LM p.3, p.17; BSC p.3 |
| 6 | ANODE, input, to FET source | PI_5V_ANODE: C1017 0.1 uF, JP1002.2, Q1001.1-3 | >= 22 nF; 4 to 60 V operating | OK (5.07 to 5.25 V) | LM p.5, p.6 |

### Q1001 BSC014N04LS (TDSON-8 FL)

| Pin | DS name | Net | Requirement | Verdict | Citation |
|---|---|---|---|---|---|
| 1, 2, 3 (+ fused source bar) | S | PI_5V_ANODE | source = ideal-diode anode (buck side) | OK | BSC p.1 pin drawing; LM p.16 Fig.10-1 |
| 4 | G | PI_OR_GATE | gate from LM GATE | OK | BSC p.1 |
| 5, 6, 7, 8 + drain pad | D | +5V_PI | drain = cathode (Pi side) | OK. Body diode S to D = buck to Pi: forward direction correct, Pi-to-buck blocked | BSC p.1; LM p.15 9.4.2.3 |

VDS 40 V min (BSC p.4) against at most 26 V across it: OK. VGS(th) 1.2 to 2.0 V (BSC p.4) within LM's 2 V max advice (LM p.17): OK. RDS(on) 1.5 / 1.9 mohm at 4.5 V is below LM's 4 to 10 mohm window at 5 A [C08.4]: see B4-010.

### L1001 MWSA1004S-3R3MT

| Pin | Function | Net | Requirement | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | winding | PI_SW | non-polarised | OK | MWSA p.8 |
| 2 | winding | PI_5V_BUCK | 3.3 uH per Table 7-2 (5 V, 500 kHz); Isat > peak; Irms > RMS | OK in normal use (peak 6.83 A = 53 % of 12.8 A; RMS 5.6 A = 59 % of 9.5 A); fault peak 11.0 to 11.6 A = 86 to 91 % (B4-005) | TPS p.19 T7-2, p.20 Eq.8-10; MWSA p.8; [C04.1], [C04.2], [C11.3] |

### J1001 Molex 43045-2001 (board end), harness to the Pi 5 header

Pi-end header functions from GPIO "Pin names, types, and typical functions" (line of each pin row given). Harness map from `out/HARNESS.md` l.54-68 and SCH16 J1001 caption.

| Circuit | Net | Pi end | Pi header function (GPIO l.) | Requirement | Verdict |
|---|---|---|---|---|---|
| 1 | P1_CHG_EN | pin 11 | GP17 (l.187) | 3.3 V logic, never > 3.3 V | OK (only pull-down R429 2.7 k; R430 33.2 k to U407 EN/UVLO, leakage <= 200 nA, no pull-up, lm7480-q1.txt l.343, 52/200 nA; R183 1 M to a gate) |
| 2 | I2C_A_SDA | pin 3 | GP2, 1.8 k pull-up to 3.3 V (l.147) | no pull-up to another rail | OK (no board pull-up; U106 B side, U465, U501, U502 all on PI_3V3) |
| 3 | I2C_A_SCL | pin 5 | GP3, 1.8 k pull-up (l.157) | same | OK |
| 4, 5, 8, 9, 18, 19 | GND | pins 6, 9, 14, 20, 25, 30 | GND (l.162, 177, 202, 232, 257, 282) | 0.83 A each at 5 A | OK [C10.1] |
| 6 | P2_CHG_EN | pin 13 | GP27 (l.197) | 3.3 V logic | OK (R459 2.7 k down; R460 33.2 k to U437 EN; R184 1 M) |
| 7 | SL_SW_EN | pin 32 | GP12 (l.292) | 3.3 V logic | OK (R1211 4.7 k down; R1201 4.7 k to U1201 IN; D1205 anode here, cathode to the DEN hold: no reverse feed) |
| 10, 20 | +5V_PI | pins 2, 4 | 5V, "accepts 5 V power input" (l.142, l.152) | 2.5 A each at 5 A vs 3.5 A ref rating | OK at 5 A (71 %); see B4-002 / B4-004 / B4-005 |
| 11 | PI_3V3 | pin 1 (or 17) | 3V3 output (l.137, l.217) | board loads only on the Pi's 3.3 V | OK (no back-power source found, section 3 note) |
| 12 | CHG_VABS | pin 18 | GP24 (l.222) | 3.3 V logic | OK (R113 2.2 k down, Q105 gate) |
| 13 | AM_EN | pin 16 | GP23 (l.212) | 3.3 V logic | OK (R1402 4.7 k down; U1401 EN, abs max 7 V, tps2553.txt l.204; rec 6.5 V l.238) |
| 14, 15 | PWRBTN_A / B | Pi J2 pads (2-way tail) | power-button pads (power-button.txt) | no drive from the board | OK (only J1701 button and PESD5V0S1BL to board GND, VRWM 5 V); Pi J2 pad voltage NOT ON FILE |
| 16 | BTN_LED | pin 33 | GP13 (l.297) | 3.3 V logic | OK (R1703 2.2 k down, Q1701 gate) |
| 17 | ICHG_A_EN | pin 15 | GP22 (l.207) | 3.3 V logic | OK (R180 2.7 k down; R187 1 M to a gate) |

Board-end footprint `Molex_Micro-Fit_3.0_43045-2000_2x10_P3.00mm_Horizontal`: pads 1-10 one row, 11-20 the other row at 3.0 mm, matching the "circuit k + 10 above circuit k" table (ARCHITECTURE_V7 l.90). Pi-end orientation: B4-004.

### JP1001, JP1002, test points

| Ref | Pins / nets | Requirement | Verdict |
|---|---|---|---|
| JP1001 PZ254V-11-02P | 1 VBAT_SYS, 2 PI_FORCE (R1022 86.6 k to EN) | force-on (REL-009); EN <= 5.5 V | OK at the 26 V clamp (5.05 V); 5.5 V reached only above 28.3 V, 6.0 V above 30.9 V [C03.1], [C03.2] |
| JP1002 CSS2H-2512R-1L00F 1 mohm | 1 PI_5V_BUCK, 2 PI_5V_ANODE | link, removable to isolate the buck | OK (5.05 mV at 5 A) [C09.2] |
| TP1001 2-pad 5.08 mm | PI_5V_BUCK / GND | 5 A dummy load at the buck | OK |
| TP1002 | +5V_PI | 5 V test point | OK |
| TP1003 | PI_3V3 | | OK |
| TP1004 | PI_5V_PG | PG test point | OK |
| TP1005 | PI_5V_EN | EN test point | OK |

No pad on PI_5V_ANODE (JP1002.2 pad serves) and none on PI_OR_VCAP (probe C1013): acceptable.

## 3. Findings

```
ID: B4-001
Severity: MAJOR
Block / sheet / refs: B4 / 16_pi_supply / U1001.1 PI_5V_EN, R1023, R1007, C1018
Fact: The EN divider stops the Pi rail at VBAT_SYS 10.44 V typ, 9.36 to 10.83 V over resistor tolerance, VEN_OFF min and an
  ASSUMED +/-50 % on Ip/Ih (TPS p.5 gives Ip, Ih and VEN_OFF max as typ/blank) [C02.2], [C02.4]. The dock (wing) pack's PCM
  cuts at 2.3 +/- 0.08 V per cell = 8.88 to 9.52 V per pack (batteryspace_pcm_5175.pdf p.1; DECISIONS.md l.680) [C02.5].
  The A packs (LF-H) are cut-off "set at >= 8 V" only (DECISIONS.md l.184): no upper bound on file. The designer's check
  (state/calcs/pi_uv_cut.md section 4 'stop, worst low, above the lowest bus with a pack at its cut-off: 9.36 V > 7.65 V')
  uses the obsolete 8 V cut-off; RISKS.md l.99 calls the real 9.2 V "less severe", which is the wrong direction for this check.
Conclusion: The claim "the hardware cut acts long before any pack reaches its own protection" (pi_uv_cut.md section 5) is
  false for the wing packs: STOP min 9.36 V sits 159 mV under the PCM's 9.52 V maximum [C02.6], and one low cell by only
  50 mV makes the PCM trip at a pack total of 9.67 V [C02.7]. With a hung Pi (the case the cut exists for) a wing pack can
  enter PCM cut-off before the rail goes off; for the LF-H packs the order cannot be proved at all. Re-tuning R1023 alone
  cannot fix it: STOP min 9.70 V already pushes START max to 13.41 V, over the 13.08 V charger-hold value the designer
  checks START against [C02.11]. The TPS56837 EN comparator is too loose (1.00 V falling min vs 1.26 V rising max, Ip/Ih
  typical only) for a window between ~9.6 V and ~13.1 V.
Unknown: LF-H PCM threshold; PCM release condition after over-discharge (charger needed or self-recovery); the path drop
  pack cells to VBAT_SYS at the cut current (helps the margin by I x R_path, not on file); Ip/Ih real spread.
Evidence: SCH16 R1023/R1007/U1001.1; TPS p.5, p.14 Eq.2-3; batteryspace_pcm_5175.pdf p.1; DECISIONS.md l.184, l.680-684;
  calcs_B4_pi_5v.py [C02.4] [C02.5] [C02.6] [C02.7] [C02.8] [C02.11]
Fix: Replace the EN-pin threshold with a precision detector: reference (REF33xx, on file) + comparator (TLV7022/TLV7032 on
  file) powered from VBAT_SYS through its own low-Iq supply, open-drain output on PI_5V_EN, resistor hysteresis; set STOP
  min >= 9.9 V (PCM max 9.52 V + 0.38 V for imbalance) and START max <= 13.0 V. Re-run pi_uv_cut against 8.88-9.52 V and
  get the LF-H cut-off figure from BatterySpace. If the owner keeps the EN divider, record in DECISIONS that the PCM may
  cut first and that the Pi software halt (out/PI_SOFTWARE.md section 5) is the only guard.
Bench test that proves the fix: bench supply on a pack port, ramp VBAT_SYS down at 10 mV/s with 3 A on TP1001: record the
  stop level on TP1002 on 5 boards at 25 C and 60 C (all >= 9.9 V); ramp up: start <= 13.0 V. Then a wing pack discharged
  on a 2 A load with the Pi rail running: the rail must stop before the pack's PCM opens (pack voltage logged).
```

```
ID: B4-002
Severity: MAJOR
Block / sheet / refs: B4 / 16_pi_supply / R1002, R1020, R1003, JP1002, Q1001, J1001.10/.20 + GND circuits, harness
Fact: PI_5V_BUCK is 5.071 / 5.158 / 5.245 V [C01.2]; FB senses ahead of JP1002 and Q1001 (no remote sense, TPS p.3).
  At 5 A the drop to the Pi pins is 174 mV with the Micro-Fit's own maximum contact + crimp at both ends (MF p.12
  items 1-2; Pi end ASSUMED equal, no C-Grid III sheet on file) and 191 mV with the designer's 20 mohm Pi-end assumption
  [C09.2]: Pi pins 4.896 / 4.880 V worst. MEC-001c and SPEC.md l.83 require >= 5.0 V at the header at 5 A; PWR-007
  requires 5.1 V +/-2 % (5.202 V max) and the buck goes to 5.245 V [C01.3]. The Pi 5 flags low voltage below 4.63 V +/-5 %
  = 4.398 to 4.862 V (PSU l.201). Load-step dip is not in the budget: TI's own 0 to 4 A step on 2 x 22 uF dips roughly
  60 to 100 mV (TPS p.22 Fig.7-10, [curve]). The Micro-Fit spec allows +20 mohm per contact after durability / humidity
  tests (MF p.12 items 10 ff); with that, the Pi pins fall to 4.763 V [C09.2].
Conclusion: MEC-001c and PWR-007 both fail by design (the designer records the conflict as D-038 / RISKS l.461, no owner
  ruling). The worst-case static margin to the top of the Pi's low-voltage band is +18 to +35 mV; any load step over
  ~35 mV at full load, or contact growth in a near-100 %-humidity box, drops the header under 4.862 V [C09.3]: a
  worst-case Pi will log under-voltage / throttle in the field. Brown-out level unknown.
Unknown: Pi-end terminal and header-pin contact resistance; Pi 5 input maximum (only the CM5's 5.25 V is on file,
  rpi5_cm5_datasheet.txt l.1113); Pi 5 PMIC reset threshold (rpi5_docs_power_supply.txt l.223 lists an under-voltage PMIC reset reason, no level; rpi5_pmic_features_whitepaper.txt has none); real load steps of Pi 5 + NVMe + USB.
Evidence: SCH16 FB divider caption and note 5; TPS p.5, p.18 Eq.6, p.22 Fig.7-10; MF p.8, p.12; PSU l.201;
  requirements.json MEC-001c, PWR-007; calcs_B4_pi_5v.py [C01.2] [C01.3] [C09.1] [C09.2] [C09.3]
Fix: Cut the uncompensated drop instead of the margins: (a) take the FB top (R1004) from +5V_PI at J1001 (after JP1002 and
  Q1001; keeps 49.9 R for loop injection) so 34 mV of link + FET drop is regulated out, and verify the loop with the Pi
  attached; (b) specify gold-plated Pi-end terminals and measure their contact resistance; (c) get the owner's ruling on
  MEC-001c/PWR-007 in DECISIONS. If (a) is rejected, raise the set point only with a published Pi 5 input maximum.
Bench test that proves the fix: board 1, real Pi 5 + NVMe + 100 mm harness: Pi header pins 2/4 to 6 with a scope (20 MHz BW)
  at idle, stress-ng + fio + USB hot-plug; min must stay >= 4.90 V; `vcgencmd get_throttled` = 0x0 after 24 h at 45 C.
```

```
ID: B4-003
Severity: MAJOR
Block / sheet / refs: B4 / 16_pi_supply / R1004, R1002, R1020 (FB top leg), R1003, U1001 high-side FET, U1002, +5V_PI
Fact: U1001 sees its output only through FB (TPS p.3 Table 4-1); its OVP trips at 125 % of target measured at FB
  (TPS p.15 6.3.6). An open in any of the three series parts of the top leg (R1004 0402, R1002 0603, R1020 0402) or a short
  of R1003 holds FB low, so the converter drives to its 98 % duty limit (TPS p.16 6.3.11) and +5V_PI rises toward VBAT_SYS
  (up to 14.6 V, 26 V clamp) with no OVP trip. A shorted high-side FET does the same. LM74700 has no OV function
  (LM p.3 Table 5-1). Nothing else cuts +5V_PI. +5V_PI feeds the Pi 5, the NVMe, and U1401 TPS2553 (IN abs max 7 V,
  tps2553.txt l.204).
Conclusion: A single open solder joint (three of them in series, two 0402) destroys the Pi, the SSD and the AudioMoth
  switch at a station nobody can visit. The designer lists it as HIGH and open (RISKS.md l.472); bring-up T16 only
  catches it on day one.
Unknown: Pi 5 input maximum (not on file).
Evidence: SCH16 note 4; TPS p.3, p.15, p.16; LM p.3; RISKS.md l.472
Fix: Replace U1002 LM74700 with LM74910-Q1 (refs/datasheets/lm74910-q1.pdf: back-to-back FETs, OV cut-off, circuit breaker,
  3 to 65 V) and add a second BSC014N04LS in common-drain; OV divider to trip at 5.6 to 5.8 V, circuit breaker at about
  6.5 A (also closes B4-005). Second choice: a comparator on PI_5V_BUCK with its own divider (not FB) pulling PI_5V_EN low
  (covers FB faults, not a shorted high-side FET).
Bench test that proves the fix: harness unplugged, 1 A load on TP1002, lift R1002 one end with power off, power up:
  TP1002 must stay below 5.8 V (scope, single shot); repeat with R1003 shorted.
```

```
ID: B4-004
Severity: MAJOR
Block / sheet / refs: B4 / 16_pi_supply / J1001 harness, Pi-end 2 x 20 crimp housing
Fact: out/HARNESS.md l.52: "The Pi's 40-pin header has no key, so this plug can go on rotated or shifted by a row, and either
  way puts 5 V on a ground or 3.3 V pin and kills the Pi." MEC-001c requires the harness "keyed". Rotated 180 deg, the
  +5 V cavities (Pi pins 2, 4) land on pins 39 (GND) and 37 (GPIO), GND cavities land on GPIO pins; GPIO pins are not 5 V
  tolerant (GPIO l.96). The only current limit is U1001's valley limit, 6.6 to 9.8 A [C04.3], [C10.1]; no fuse on +5V_PI.
Conclusion: MEC-001c "keyed" is not met; one wrong plug-in during field assembly or service destroys the Pi and pushes
  up to 9.8 A through one Micro-Fit circuit (280 % of its 3.5 A reference rating) [C10.1]. Paint marks and a continuity
  check (the designer's mitigation) are procedure, not keying.
Unknown: enclosure clip geometry (not in the enclosure BOM, HARNESS.md l.50).
Evidence: out/HARNESS.md l.50-52; requirements.json MEC-001c; GPIO l.96; calcs_B4_pi_5v.py [C04.3] [C10.1]
Fix: Pi end in a fully loaded-width 2 x 20 housing with a polarising rib that bears on a feature only one orientation
  allows (enclosure clip that captures the housing in one orientation), plus the LM74910-Q1 circuit breaker of B4-003 so a
  mis-mate trips in microseconds instead of heating a contact.
Bench test that proves the fix: try to fit the Pi-end plug rotated and shifted by one row on a Pi in the enclosure: it must
  not seat. With the breaker fitted, short +5V_PI to GND at J1001: current must stop within 1 ms (scope on TP1002).
```

```
ID: B4-005
Severity: MINOR
Block / sheet / refs: B4 / 16_pi_supply / U1001 (ILIM-1), L1001, J1001.10/.20
Fact: Between the design load (5.56 A: Pi 5 A + AudioMoth TPS2553 limit 562 mA max [C04.0]) and the valley limit band
  (6.58 A min [C04.3], up to 9.8 A) nothing limits current. At 9.8 A each +5 V circuit carries 4.9 A = 140 % of the
  Micro-Fit 3.5 A reference [C10.1]; L1001 exceeds its 9.5 A heat rating (MWSA p.8); fault peak 8.5 A + ripple = 11.0 A at
  14.6 V and 11.6 A at the 26 V clamp = 86 to 91 % of the 12.8 A Isat before roll-off [C04.2].
Conclusion: A partial short on the Pi side (USB device, NVMe) is not cut; connector and inductor run above rating with
  no time limit. Owner accepted it as PLAN exception 10 (SCH16 note 4); still out of the 80 % rule (INT-003).
Unknown: Isat definition margin (MWSA notes p.11 not re-read); real fault duration.
Evidence: TPS p.5, p.15; MWSA p.8; MF p.8; calcs_B4_pi_5v.py [C04.0] [C04.2] [C04.3] [C10.1]
Fix: LM74910-Q1 circuit breaker at about 6.5 A (B4-003). Independently: IHLP4040DZER3R3M01 (3.3 uH row: 18.6 A Isat column, refs/datasheets/txt/ihlp4040dz-01.txt l.39)
  for L1001 if the breaker is not adopted.
Bench test that proves the fix: electronic load on TP1002 stepped 5 to 9 A for 60 s: breaker trips < 1 s; without it,
  thermocouple on J1001 pin 10 and L1001: record the rise.
```

```
ID: B4-006
Severity: MINOR
Block / sheet / refs: B4 / Pi configuration (out/PI_SOFTWARE.md, out/BRINGUP.md)
Fact: INT-008 requires "Pi EEPROM/HAT+ config allows 5 A (PSU_MAX_CURRENT=5000 or HAT+ declaration), documented in
  BRINGUP.md"; SPEC.md l.83 says the same. out/PI_SOFTWARE.md l.14 sets only `usb_max_current_enable=1`; neither file
  contains PSU_MAX_CURRENT, and BRINGUP.md has no check of either. There is no HAT+ EEPROM (D-030).
  usb_max_current_enable=1 forces the USB high current limit (docs_configuration_reference.txt l.1093); without a 5 A
  supply the Pi 5 restricts USB to 600 mA (PSU l.118). PSU_MAX_CURRENT "instructs the firmware to skip USB power-delivery
  negotiation and assume ... the given current rating" (docs_raspberry-pi_eeprom-bootloader.txt l.619-625).
Conclusion: USB gets 1.6 A as long as config.txt holds the line, so the main effect is covered; INT-008 as written is not
  met, and what the firmware does after a failed PD negotiation with header power is NOT ON FILE.
Unknown: firmware behaviour (warnings, max_current value) without PSU_MAX_CURRENT on header power.
Evidence: requirements.json INT-008; SPEC.md l.83; out/PI_SOFTWARE.md l.14; refs/web/rpi files above
Fix: Add `PSU_MAX_CURRENT=5000` to the EEPROM list in PI_SOFTWARE.md section 1; add to BRINGUP.md: `vcgencmd get_config
  usb_max_current_enable` = 1 and `/proc/device-tree/chosen/power/max_current` = 5000.
Bench test that proves the fix: Pi on the board only (no USB-C), read both values; a 1.2 A USB load on a Pi USB port stays
  powered (no `usb_over_current_detected`).
```

```
ID: B4-007
Severity: MINOR
Block / sheet / refs: B4 / 16_pi_supply / +5V_PI ceiling, U1001 Eco-mode
Fact: No-load Pi pin maximum is 5.245 V - 13 mV = 5.232 V [C09.4]. TPS56837 is Eco-mode; TI's 10 mA waveform shows about
  50 mV p-p output ripple on the 2-cap EVM (TPS p.21 Fig.7-6, 100 mV/div, [curve]). The designer's 18 mV ceiling margin
  uses CCM ripple only (SCH16 note 5). The only published 5 V maximum on file is the CM5's 5.25 V (rpi5_cm5_datasheet.txt
  l.1113); the Pi 5's is not on file.
Conclusion: With a halted Pi (STANDBY, about 3 mA) the peak at the Pi can reach about 5.257 V, over the proxy ceiling by
  a few mV. Low impact, but the "centred in the window" claim does not hold at light load.
Unknown: Pi 5 input maximum; ripple with 3 + 1 caps plus the Pi's own capacitance.
Evidence: TPS p.1, p.16 6.4.2, p.21 Fig.7-6; calcs_B4_pi_5v.py [C09.4]
Fix: None needed if B4-002 (a) is adopted (set point can drop by ~30 mV); otherwise measure and record.
Bench test that proves the fix: Pi halted (STANDBY), scope at the Pi header pins 2-6, 20 MHz BW: max peak recorded <= 5.25 V.
```

```
ID: B4-008
Severity: MINOR
Block / sheet / refs: B4 / 16_pi_supply / C1013 (U1002.1 VCAP)
Fact: C1013 = 0.1 uF 10 % X7R (CC0603KRX7R9BB104). LM74700 recommended operating conditions: VCAP to ANODE 0.1 uF minimum
  (LM p.5); 10 x Ciss = 60 nF with Ciss 6020 pF max (BSC p.4; LM p.17) [C08.1].
Conclusion: Nominal equals the minimum; at -10 % the part is 90 nF, under the datasheet minimum (DC bias at 12-13 V not on file).
Unknown: DC-bias loss of this 0603 50 V part.
Evidence: SCH16 C1013; LM p.5, p.17; BSC p.4; [C08.1]
Fix: C1013 = 0.22 uF 50 V X7R 0603. Gate-enable delay rises to 0.22 uF x 7.7 V / 162 uA + 0.11 ms = 10.6 ms worst
  (body diode carries the start-up current that long; check Q1001 body-diode energy at the Pi's inrush).
Bench test that proves the fix: scope VCAP-ANODE (across C1013) at power-up: reaches > 7.7 V, then cycles 12.1/13 V; Q1001
  VDS < 50 mV at 5 A within 15 ms of PI_5V_ANODE crossing 4 V.
```

```
ID: B4-009
Severity: MINOR
Block / sheet / refs: B4 / 16_pi_supply / sheet note 6, +5V_PI
Fact: SCH16 note 6 states "Nothing else sits on +5V_PI." NET: +5V_PI also has U1401.1 (TPS2553 IN), C1401, C1402.
Conclusion: The reverse-current analysis on the sheet omits the AudioMoth switch: with the board rail off and the Pi on its
  own USB-C, the Pi's 5 V back-feeds through J1001 into U1401 and, with AM_EN high, powers the AudioMoth from the Pi's
  USB-C supply. Not harmful (the ideal diode still blocks the buck side), but the note is wrong.
Unknown: none.
Evidence: SCH16 note 6; NET +5V_PI node list
Fix: Correct note 6 to list U1401, C1401, C1402 on +5V_PI and state the AudioMoth back-feed case.
Bench test that proves the fix: n/a (documentation); optionally Pi on USB-C, board unpowered, AM_EN high: AM_VBUS reads ~5 V.
```

```
ID: B4-010
Severity: NIT
Block / sheet / refs: B4 / 16_pi_supply / Q1001 with U1002
Fact: LM p.17 advises 20 mV / I <= RDS(on) <= 50 mV / I, i.e. 4 to 10 mohm at 5 A; BSC014N04LS is 1.5 / 1.9 mohm (BSC p.4)
  [C08.4]. With the FET fully on, the fast reverse comparator (-17 to -2 mV, LM p.6) needs 1.3 to 11 A of reverse current
  [C08.5]. PRT-006 names an "eFuse"; the design uses an ideal diode.
Conclusion: In regulated mode (the normal state at all loads here, [C08.3]) the gate is backed off and the DC reverse current
  is zero, so the function holds; the fast turn-off on a sudden reverse is slower than TI intends. Wording of PRT-006 differs.
Unknown: transient reverse current when the buck output collapses with a Pi on USB-C.
Evidence: LM p.6, p.15, p.17; BSC p.4; [C08.3] [C08.4] [C08.5]
Fix: none required; reword PRT-006 to "ideal diode".
Bench test that proves the fix: Pi on USB-C at 5.25 V, board rail at 5.16 V, then pull JP1002: current into PI_5V_ANODE peak < 2 A (current probe), DC < 10 uA.
```

Checked and clean (no finding):
- VIN vs bank: max charge 14.6 V, PCM over-charge 15.70 V, SMDJ16A VRWM 16 V, clamp 26.0 V: 93 % of the 28 V recommended maximum, 81 % of the 32 V abs max [C03.3]. SW ringing headroom (6 V to abs max) depends on layout: UNVERIFIED.
- EN at the clamp 2.67 V (5.05 V with JP1001) under 5.5 V [C03.1].
- MODE 10 k: 500 kHz, ILIM-1 (TPS p.13). Duty 0.55 max at the lowest stop, under 62 % (TPS p.16); on-time 397 ns min > 50 ns, off-time 898 ns min > 150 ns [C04.1].
- Output caps 3 x GRM32ER71E226KE15L (the same part TI uses): 52.5 uF effective, between TI's 1 x and 10 x; C1001 150 pF in TI's 100-200 pF band; L 3.3 uH = Table 7-2 (TPS p.19-20) [C05.1].
- Soft start 4.70 ms [C07.1]; inrush into board capacitance 0.09 A [C07.2].
- Converter capability 6.58 A min vs 5.56 A load = 84 % [C04.3]; inductor normal peak 6.83 A = 53 % of Isat, RMS 59 % of Irms [C04.1], [C11.3].
- U1001 thermal: about 0.77 W, Tj 83 C (TI EVM 30 C/W) to 113 C (JEDEC 68.1 C/W) at an ASSUMED 60 C board, under the 150 C TSD minimum [C11.2].
- Ideal diode: orientation correct; drop 13 to 29 mV at 5 A, 0.145 W [C08.3]; gate drive enabled 2.3 ms typ / 4.9 ms worst after start [C08.2]; with the buck off the gate is held at ANODE (LM p.14-15) and the body diode blocks the Pi's USB-C: reverse leakage <= 2.2 uA + IDSS (1 uA at 25 C, 100 uA at 125 C) [C08.6]. HAT+ "must only source current and tolerate accidental use while connected to USB-C power" (HAT l.406) is met. The Pi's own USB VBUS (J1402.1) goes only to TP1402: no back-feed into the Pi's USB port.
- 5 V budget: Pi side 5.0 A ("5V/5A DC power via USB-C", refs/datasheets/txt/rpi5_product_brief.txt l.90; USB 1.6 A inside that, PSU l.118) + AudioMoth <= 562 mA via U1401 (tps2553 Eq.1) = 5.56 A from the buck; J1001 carries the Pi side only: 2.5 A per +5 V circuit = 71 %, 0.83 A per GND circuit = 24 % of 3.5 A [C10.1]. Pi 5 board, NVMe and AudioMoth typical/peak currents: NOT ON FILE.
- GPIO lines: no J1001 line has a pull-up to any rail; each has a pull-down to GND; nothing on the board drives a Pi GPIO above 3.3 V. DC load with all lines high 8.4 mA, max 1.5 mA per line, vs 16 mA / 50 mA (PSU l.140-143) [C12.1], [C12.2].
- Back-power with the Pi in STANDBY (5 V on, 3V3 off, HAT p.5) or off: the PI_3V3 loads are U106 TCA9517A (I/O high-Z and 5.5 V tolerant when unpowered, tca9517a.txt l.28-29, l.870-871), U465 ADS1115 (inputs fed only from PI_3V3-biased dividers and SL_IMON, which is 0 V with the BTG7016A IN and DEN low: DEN hold tau 22 k x 22 nF = 0.48 ms), U501 INA237 (bus and shunt inputs may be live with VS off, ina237.txt l.607-610), U502 PAC1954 (digital pins leakage +/-0.5 uA "powered or unpowered", pac195x.txt l.374; SENSE pins +/-6 uA), R416/R446 (NTC bias), R1701 (LED), D1202 (cathode on PI_3V3, anode SL_IMON at 0 V). No source drives PI_3V3 or a GPIO when the Pi is off.
- Test points on +5 V (TP1002, TP1001), EN (TP1005), PG (TP1004), PI_3V3 (TP1003): present.
- Default at power-up: JP1001 open; rail on above 11.59 to 12.94 V, off below 9.36 to 10.83 V; Pi boots on power (WAIT_FOR_POWER_BUTTON default 0, eeprom-bootloader.txt l.73-80); enables held low by pull-downs while the Pi boots (gpio_map.md levels not re-derived here).

## 4. Coverage against the error classes

| Class | Status | Reason |
|---|---|---|
| Wrong pinout | COVERED | All pins of U1001, U1002, Q1001, L1001, J1001, JP1001/2 vs datasheets; Pi header map vs GPIO table text |
| Wrong footprint / package | PARTIAL | U1001 vs RPA0010A land (p.32) by eye; Q1001 TDSON-8 FL pads and nets from the .kicad_pcb; J1001 rows; L1001 and SOT-23-6 footprints not re-measured (designer's audit state/footprints.md not re-done) |
| Voltage domain mismatch | COVERED | Every J1001 line traced; all 3.3 V or GND-referenced; PG pull-up 5.245 V < 5.5 V |
| Absolute-max violation | COVERED | VIN, EN, PG, FB, BOOT, LM74700 pins, Q1001 VGS/VDS, caps; SW ringing BLIND (layout) |
| Missing pull-up / pull-down | COVERED | EN, PG, MODE, SS defined; all GPIO enables have pull-downs |
| Wrong power-up default | COVERED | EN divider default, JP1001 open, Pi boots on power; body-diode plateau timing [C08.2] |
| Sequencing | PARTIAL | Buck soft start then LM74700 gate enable covered; Pi PMIC start threshold vs the 2-5 ms body-diode plateau NOT ON FILE |
| Back-powering | COVERED | Pi USB-C into the board (blocked), board into the Pi's USB port (none), PI_3V3 / GPIO back-feed with Pi off or in STANDBY (none found); B4-009 note error |
| Current / thermal overload | PARTIAL | Inductor, converter, connector, FET covered by calc; layout copper and via count BLIND; Pi-end terminal rating not on file (B4-005) |
| Missing protection | COVERED | B4-003 (no OV cut), B4-005 (no overcurrent cut below the valley limit), B4-004 |
| Power budget overrun | PARTIAL | Converter and J1001 vs the 5 A Pi design figure covered; Pi 5 / NVMe / AudioMoth real currents NOT ON FILE |
| I2C address collision | BLIND | Not in this block (B7) |
| Connector mirror | PARTIAL | Board-end rows checked; Pi-end plug unkeyed (B4-004) |
| Mechanical mismatch | BLIND | Harness length / clip / enclosure not in scope |
| Missing test access | COVERED | TP on +5 V, EN, PG, 3V3, buck output |

## 5. Bench tests for the BLIND / UNKNOWN items

1. Pi brown-out and under-voltage threshold: Pi 5 on a lab supply through the header, ramp 5.1 V down at 10 mV/s under stress-ng: record the `vcgencmd get_throttled` under-voltage bit voltage and the reset voltage.
2. Pi-end contact resistance: 4-wire measurement, Pi header pin to wire, 10 samples, before and after 100 h at 40 C / 93 % RH.
3. Load-step dip at the Pi pins: Pi 5 + NVMe, boot from cold and USB hot-plug of a 900 mA device; scope at header pins 2-6, 20 MHz BW.
4. SW-node ringing at VIN 26 V (bench supply at the clamp level, 5 A load): SW peak < 32 V, probe with a tip-and-barrel at U1001 pins 6/9.
5. U1001 and L1001 temperature: 5 A for 1 h in the closed box at 45 C ambient, thermocouples on U1001 and L1001: Tj estimate < 125 C.
6. Power-up profile: scope PI_5V_BUCK, +5V_PI and VCAP-ANODE together at power-up with the Pi attached: confirm the body-diode plateau duration and that the Pi boots every time (50 cycles).
7. Loop stability with the Pi attached: inject at R1004 (49.9 R), measure phase margin at 1 A and 5 A (Pi capacitance not on file).
8. LF-H and wing-pack PCM cut-off and release: discharge each pack type at 1 A to cut-off, log voltage; then apply 13.4 V through a 1 A limit and record whether and when the PCM releases.
