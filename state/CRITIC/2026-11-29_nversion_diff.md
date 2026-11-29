# N-version netlist diff: B1 charger, B12 Starlink, B10 Pi (2026-11-29)

Set A = `state/intent/B01_charger.yaml`, `B12_starlink.yaml`, `B10_pi.yaml`.
Set B = `state/nversion/B01_charger.yaml`, `B12_starlink.yaml`, `B10_pi.yaml` (notes: `state/nversion/NOTES.md`).

## 0. Method and limits

- Both sets were loaded with a script (`nvdiff.py` in the session scratch directory, PyYAML). For every pin of every IC, FET
  and connector the script listed the other pins on the same net in A and in B, after translating B's reference designators to
  A's by role (hand-written map; B's `qty:` groups mapped to A's individual capacitors). I then judged each pin by reading both
  files; the script only found the candidates.
- Rule for SAME: the pin lands on the same electrical node with the same kinds of parts, treating fitted 0 ohm links as shorts
  and ignoring test points and DNP footprints. Different values on an otherwise identical network are not a pin difference; they
  are listed in the passive tables (section 3) and as findings.
- Pin names and functions are taken from the pin tables in `state/datasheets/*.md`, which carry the datasheet page numbers.
  Pages below are those pages. `refs/datasheets/txt/bq25756.txt` has no page breaks, so for that part I checked the quoted
  sentences exist in the text and took the page from `bq25756.md`.
- Refs are written A / B. "DS" = the IC's datasheet as summarised in the named `.md` file.
- Not checked: anything outside the three blocks, footprints, the correctness of either set where both agree. Agreement of two
  sets that read the same calc files (`NOTES.md` section 0) is weak evidence for values and strong only for pin numbers.

## 1. Summary tables

### B1 charger
| Part | Pins compared | Same | Different |
|---|---|---|---|
| U101 BQ25756 (36 + pad) | 37 | 35 | 2 (pin 7 CE, pin 11 FBG) |
| Q101 to Q104 power FETs | 12 | 12 | 0 |
| Q105 FB-leg FET, Q106 ICHG FET | 6 | 5 | 1 (Q105 source) |
| J101 NTC header | 2 | 2 | 0 |
| **Block total** | **57** | **54** | **3** |

### B12 Starlink
| Part | Pins compared | Same | Different |
|---|---|---|---|
| U1201 LM74910-Q1 (24 + pad) | 25 | 25 | 0 |
| U1202 LM5123-Q1 (20 + pad) | 21 | 21 | 0 |
| Q1201 to Q1204 | 12 | 12 | 0 |
| J1201 Starlink connector | 4 | 2 | 2 (circuits 1 and 4) |
| **Block total** | **62** | **60** | **2** |

### B10 Pi (with B11 EEPROM)
| Part | Pins compared | Same | Different |
|---|---|---|---|
| U1001 TPS56837 | 10 | 10 | 0 |
| U1002 LM74700-Q1 (DBV) | 6 | 6 | 0 |
| U1003 PCA9306 (DCT) | 8 | 8 | 0 |
| U1101 / U1004 CAT24C32 | 8 | 8 | 0 |
| Q1001 ideal-diode FET | 3 | 3 | 0 |
| Q1002 shutdown FET | 3 | 1 | 2 (gate, drain) |
| J1001 Pi harness connector | 14 | 0 | 14 (every circuit number) |
| **Block total** | **52** | **36** | **16** |

All three blocks: 171 pins compared, 150 same, 21 different. No IC pin is swapped, shorted or left open in one set and
not the other. The differences are the two connector pin-outs, two charger strap choices, the Pi shutdown FET network,
component values, and parts that exist in one set only.

Findings by severity: CRITICAL 2 (F1, F2), HIGH 8 (F3 to F10), MEDIUM 9 (F11 to F19), LOW 6 (F20 to F25).

## 2. Pin tables

### 2.1 U101 BQ25756 (`bq25756.md` section 2, DS p.3 to p.5)
| Pin | Name | Set A | Set B | Verdict |
|---|---|---|---|---|
| 1 | SCL | I2C_A_SCL only | same | SAME |
| 2 | SDA | I2C_A_SDA only | same | SAME |
| 3 | INT | CHG_INT_N, 10 k to +3V3_AON | same | SAME |
| 4 | STAT1 | CHG_STAT1, 10 k to +3V3_AON | same | SAME |
| 5 | STAT2 | CHG_STAT2, 10 k to +3V3_AON | same | SAME |
| 6 | PG | CHG_PG_N, 10 k to +3V3_AON | same | SAME |
| 7 | CE | CHG_CE_N; R122 10 k to GND fitted, R121 10 k to +3V3_AON DNP: charger ON with a blank MCU | CHG_CE_N; R129 10 k to JP101, bridged to +3V3_AON by default: charger OFF with a blank MCU | **DIFFERENT** (F11) |
| 8 | TS | 9.09 k to REGN, 226 k to GND, J101.1, TP | same, plus DNP 10 k to GND (R127) | SAME (F17) |
| 9 | ICHG | 16.5 k to GND; 10 k to Q106 drain (source GND); 1.8 k + 100 nF to GND; TP | same | SAME |
| 10 | ILIM_HIZ | 2.87 k to GND; 1.8 k + 100 nF to GND; TP | same | SAME |
| 11 | FBG | bottom of RBOT (32 k) only | bottom of RBOT and Q105 source | **DIFFERENT** (F12) |
| 12 | FB | 249 k to VBAT_SYS, 32 k to FBG, 523 k to Q105 drain | same divider; top taken ahead of link JP102; TP107 on the node | SAME (F7, F18) |
| 13 | SRN | 10 ohm from battery side of RBAT_SNS; 470 nF to SRP; 100 nF to GND | same | SAME |
| 14 | SRP | 10 ohm from converter side of RBAT_SNS; 470 nF; 100 nF to GND | same | SAME |
| 15 | NC | open | open | SAME |
| 16 | NC | open | open | SAME |
| 17 | PGND | GND | GND | SAME |
| 18 | SW2 | Q104 source, Q103 drain, L101, BTST2 capacitor, DNP snubber (plus DNP D104, TP) | same without D104 and the TP | SAME |
| 19 | HIDRV2 | 0 ohm to Q104 (boost high side) gate | same | SAME |
| 20 | BTST2 | 0 ohm (R130) to 100 nF and diode cathode | direct to 100 nF and diode cathode | SAME (F24) |
| 21 | LODRV2 | 0 ohm to Q103 (boost low side) gate | same | SAME |
| 22 | PGND | GND | GND | SAME |
| 23 | DRV_SUP | 4.7 uF; 10 ohm from REGN; 0 ohm (R128) to both diode anodes; TP | 4.7 uF; 10 ohm from REGN; diode anodes direct | SAME (F24) |
| 24 | REGN | 4.7 uF; 10 ohm to DRV_SUP; top of TS divider; TP | same | SAME |
| 25 | LODRV1 | 0 ohm to Q102 (buck low side) gate | same | SAME |
| 26 | BTST1 | 0 ohm (R129) to 100 nF and diode cathode | direct | SAME (F24) |
| 27 | HIDRV1 | 0 ohm to Q101 (buck high side) gate | same | SAME |
| 28 | SW1 | Q101 source, Q102 drain, L101, BTST1 capacitor, DNP snubber (plus DNP D103, TP) | same without D103 and the TP | SAME |
| 29 | ACN | 10 ohm from converter side of RAC_SNS; 470 nF; 100 nF to GND | same | SAME |
| 30 | ACP | 10 ohm from panel side of RAC_SNS; 470 nF; 100 nF to GND | same | SAME |
| 31 | NC | open | open | SAME |
| 32 | VAC | PV_POS, 1 uF + 100 nF | same | SAME |
| 33 | VAC | PV_POS, top of the ACUV / ACOV divider | same | SAME |
| 34 | ACUV | tap RAC1 / RAC2 | same (values differ, F4) | SAME |
| 35 | ACOV | tap RAC2 / RAC3 | same (values differ, F4) | SAME |
| 36 | FSW_SYNC | 133 k to GND | same | SAME |
| 37 | pad | GND | GND | SAME |

FETs: Q101 (D converter input, S SW1), Q102 (D SW1, S GND), Q103 (D SW2, S GND), Q104 (D converter output, S SW2), each gate
through 0 ohm from the driver named above: SAME in both. Both sets use the datasheet's naming (Q103 boost low, Q104 boost high;
HIDRV2 = boost high-side gate, LODRV2 = boost low-side gate, `bq25756.md` pin rows 19, 21, p.4). Q106: SAME. Q105: gate and
drain SAME, source GND (A) against FBG (B): DIFFERENT (F12). J101: pin 1 TS, pin 2 GND in both.

### 2.2 U1201 LM74910-Q1 (`lm74910-q1.md` section 2, DS p.3, p.4)
| Pin | Name | Both sets | Verdict |
|---|---|---|---|
| 1 | DGATE | Q1201 gate | SAME |
| 2 | A | VLOAD, Q1201 source, 0.1 uF to GND | SAME |
| 3 | SW | top of the UVLO ladder (100 k) | SAME |
| 4 | UVLO | 100 k from SW, 6.34 k and 0.1 uF to GND | SAME |
| 5 | OV | GND | SAME |
| 6 | EN | SL_SW_EN, tied to SLEEP, 10 k to GND | SAME |
| 7 | SLEEP | tied to EN | SAME |
| 8 | NC | open | SAME |
| 9 | TMR | 68 nF to GND | SAME |
| 10 | IMON | 4.32 k to GND; 1 k to SL_IMON (100 nF, Schottky to +3V3_AON) | SAME |
| 11 | ILIM | 24.9 k to GND | SAME |
| 12 | FLT | SL_FLT_N, 10 k to +3V3_AON | SAME |
| 13 | GND | GND | SAME |
| 14 | HGATE | Q1202 gate; 1 k + 33 nF to GND | SAME |
| 15 | OUT | SL_VIN: Q1202 source, 0.1 uF, clamp Schottky to GND, boost input capacitors, RS, LM5123 BIAS (B adds one end of the DNP bypass link JP1202) | SAME (F8) |
| 16 | SLEEP_OV | open | SAME |
| 17 | NC | open | SAME |
| 18 | ISCP | 1 k to the common-drain node | SAME |
| 19 | CS- | Q1202-drain end of RSENSE | SAME |
| 20 | CS+ | 49.9 ohm to the common-drain end of RSENSE | SAME |
| 21 | NC | open | SAME |
| 22 | VS | common-drain node, 0.1 uF to GND | SAME |
| 23 | CAP | 0.47 uF to VS | SAME |
| 24 | C | common-drain node (Q1201 drain) | SAME |
| 25 | RTN pad | no net, isolated island | SAME |

### 2.3 U1202 LM5123-Q1 (`lm5123-q1.md` section 2, DS p.4, p.5)
| Pin | Name | Both sets | Verdict |
|---|---|---|---|
| 1 | CSP | 0 ohm from the supply end of RS; 100 pF to CSN | SAME |
| 2 | CSN | 100 ohm from the inductor end of RS | SAME |
| 3 | VOUT/SENSE | QH drain, 0.1 uF, output capacitors, bleed divider (A: straight to J1201; B: through fitted link JP1201) | SAME (F2, F7) |
| 4 | PGOOD | SL_PG; 56 k to VCC, 100 k to GND | SAME |
| 5 | HO | 0 ohm to Q1204 gate | SAME |
| 6 | SW | inductor, Q1203 drain, Q1204 source, HB capacitor, DNP snubber (A adds a TP) | SAME (F18) |
| 7 | HB | 0.1 uF to SW | SAME |
| 8 | BIAS | SL_VIN, 1 uF to GND | SAME |
| 9 | VCC | 4.7 uF, PGOOD pull-up, TP | SAME |
| 10 | PGND | GND | SAME |
| 11 | LO | 0 ohm to Q1203 gate | SAME |
| 12 | MODE | GND | SAME |
| 13 | UVLO/EN | 10 k from SL_BOOST_EN (10 k pull-down on the MCU side), 100 pF to GND | SAME |
| 14 | SYNC/DITHER/VH/CP | GND | SAME |
| 15 | RT | 49.9 k to GND | SAME |
| 16 | VREF/RANGE | 470 pF to GND; 15 k to TRK | SAME |
| 17 | SS | 1 uF to GND | SAME |
| 18 | TRK | 15 k from VREF, 15 k to GND | SAME |
| 19 | AGND | GND | SAME |
| 20 | COMP | 14.3 k + 6.8 nF to GND; 120 pF to GND | SAME |
| 21 | EP | GND | SAME |

Q1201 (S VLOAD, D common drain), Q1202 (D sense resistor, S SL_VIN), Q1203 (D SW, S GND), Q1204 (S SW, D SL_30V): SAME.

J1201 (`connectors.md` slot 4):
| Circuit | Set A | Set B | Verdict |
|---|---|---|---|
| 1 | +30 V | GND | **DIFFERENT** (F2) |
| 2 | +30 V | +30 V (after JP1201, with TVS) | SAME |
| 3 | GND | GND | SAME |
| 4 | GND | +30 V | **DIFFERENT** (F2) |

### 2.4 U1001 TPS56837 (`tps56837.md` section 2, DS p.3)
| Pin | Name | Set A | Set B | Verdict |
|---|---|---|---|---|
| 1 | EN | PI_5V_EN, 10 k to GND | same, plus 2.2 k to an OPEN jumper to +3V3_AON | SAME (F9) |
| 2 | FB | 76.8 k top (49.9 ohm above it), 10 k to GND, 0 ohm + 150 pF across the 76.8 k | same; the 0 ohm and 150 pF are in the other order | SAME |
| 3 | AGND | GND | GND | SAME |
| 4 | PG | PI_5V_PG, 100 k to +3V3_AON | same | SAME |
| 5 | SS | 47 nF to GND | same | SAME |
| 6 | SW | inductor, bootstrap capacitor | same | SAME |
| 7 | BOOT | 0 ohm then 0.1 uF to SW | same | SAME |
| 8 | VIN | VLOAD, 3 x 10 uF + 0.1 uF | same | SAME |
| 9 | PGND | GND | GND | SAME |
| 10 | MODE | 10 k to GND | same | SAME |

### 2.5 U1002 LM74700-Q1, DBV (`lm74700-q1.md` section 2b, DS p.3)
| Pin | Name | Set A | Set B | Verdict |
|---|---|---|---|---|
| 1 | VCAP | 0.1 uF to ANODE | same | SAME |
| 2 | GND | GND | GND | SAME |
| 3 | EN | tied to ANODE | same | SAME |
| 4 | CATHODE | +5V_PI: Q1001 drain, 22 uF, 0.1 uF, harness | same | SAME |
| 5 | GATE | Q1001 gate | same | SAME |
| 6 | ANODE | buck output directly (3 x 22 uF on the node), Q1001 source | buck output through fitted link JP1002, Q1001 source | SAME (F16) |

Q1001: S buck side, D +5V_PI, G GATE: SAME.

### 2.6 U1003 PCA9306, DCT (`pca9306.md` section 2, DS p.4)
| Pin | Name | Both sets | Verdict |
|---|---|---|---|
| 1 | GND | GND | SAME |
| 2 | VREF1 | PI_3V3 (the Pi's own 3.3 V) direct | SAME |
| 3 | SCL1 | Pi SCL on the harness, no pull-up of ours | SAME |
| 4 | SDA1 | Pi SDA on the harness, no pull-up of ours | SAME |
| 5 | SDA2 | I2C_PI_SDA, 10 k to +3V3_AON | SAME |
| 6 | SCL2 | I2C_PI_SCL, 10 k to +3V3_AON | SAME |
| 7 | VREF2 | 200 k to PI_3V3, 100 pF to GND | SAME |
| 8 | EN | 10 k to PI_3V3 | SAME |

### 2.7 U1101 (A) / U1004 (B) CAT24C32 (`cat24c32.md` section 2, DS p.1, p.2; only pin 1 is numbered in the datasheet, concern 6)
| Pin | Name | Both sets | Verdict |
|---|---|---|---|
| 1, 2, 3 | A0, A1, A2 | GND (address 0x50) | SAME |
| 4 | VSS | GND | SAME |
| 5 | SDA | ID_SD on the harness, 3.9 k to PI_3V3 | SAME |
| 6 | SCL | ID_SC on the harness, 3.9 k to PI_3V3 | SAME |
| 7 | WP | 1 k to PI_3V3, test pad | SAME |
| 8 | VCC | PI_3V3, 100 nF | SAME |

### 2.8 Q1002 shutdown FET (`2n7002.md`, p.1: G = 1, S = 2, D = 3)
| Pin | Set A | Set B | Verdict |
|---|---|---|---|
| G | 1 k from PI_SHDN_REQ, then 10 k to GND at the gate | PI_SHDN_REQ direct, 10 k to GND | **DIFFERENT** (F10) |
| D | harness shutdown line direct, 10 k to PI_3V3 | 330 ohm to the harness line, 10 k to PI_3V3 on the harness side | **DIFFERENT** (F15) |
| S | GND | GND | SAME |

### 2.9 J1001 Pi harness connector (`connectors.md` slot 6)
| Circuit | Set A | Set B | Verdict |
|---|---|---|---|
| 1 | +5V_PI | GND | DIFFERENT |
| 2 | +5V_PI | GND | DIFFERENT |
| 3 | PI_3V3 | GND | DIFFERENT |
| 4 | ID_SD | Pi SDA | DIFFERENT |
| 5 | ID_SC | Pi SCL | DIFFERENT |
| 6 | Pi SDA | heartbeat | DIFFERENT |
| 7 | Pi SCL | open | DIFFERENT |
| 8 | GND | +5V_PI | DIFFERENT |
| 9 | GND | +5V_PI | DIFFERENT |
| 10 | GND | PI_3V3 | DIFFERENT |
| 11 | heartbeat | ID_SD | DIFFERENT |
| 12 | shutdown line | ID_SC | DIFFERENT |
| 13 | spare, test pad | shutdown line | DIFFERENT |
| 14 | spare, test pad | GND | DIFFERENT |

By function both carry the same signals (2 x +5 V, Pi 3.3 V, ID_SD, ID_SC, SDA, SCL, heartbeat, shutdown); A has 3 grounds,
B has 4. See F1.

## 3. Passive networks

### 3.1 B1 charger
| Network | Set A | Set B | Verdict |
|---|---|---|---|
| FB divider | 249 k 0.1 % / 32.0 k 0.1 % to FBG / 523 k 1 % switched | same values | SAME values; switched-leg return differs (F12); sense point ahead of JP102 in B (F7) |
| ICHG | 16.5 k + switched 10 k, 1.8 k + 100 nF | same | SAME |
| ILIM_HIZ | 2.87 k, 1.8 k + 100 nF | same | SAME |
| FSW | 133 k | same | SAME |
| TS | 9.09 k / 226 k | same, plus DNP 10 k | SAME (F17) |
| ACUV / ACOV | 1 M / 64.9 k / 22.6 k, 1 % | 1 M / 63.4 k / 24.6 k, 0.1 % | **DIFFERENT** (F4) |
| Sense resistors | 5 mohm 1 % 2512, WSL25125L000FEA | 5 mohm 1 % 2512, part TBD | SAME value (F20) |
| Sense filters | 10 ohm x 4, 470 nF x 2, 100 nF x 4 | same | SAME |
| VAC capacitors | 1 uF + 100 nF, 100 V | same | SAME |
| REGN / DRV_SUP | 4.7 uF each, 10 ohm between | same | SAME |
| Bootstrap | 100 nF x 2; V1FM10; 0 ohm in each BTST line and in the anode feed | 100 nF x 2; PMEG10010ELR; no series parts | **DIFFERENT** part (F13), series parts (F24) |
| Gate resistors | 0 ohm x 4 | 0 ohm x 4 | SAME |
| CE default | 10 k to GND fitted (ON) | 10 k to +3V3_AON by jumper (OFF) | **DIFFERENT** (F11) |
| Open-drain pull-ups | 10 k x 4 to +3V3_AON | same | SAME |
| Gate pull-downs Q105, Q106 | 10 k each | same | SAME |
| Inductor | SRP1265A-100M, 10 uH | IHLP6767GZER100M11, 10 uH | **DIFFERENT** (F5) |
| Input capacitors | 3 + 4 x 15 uF 100 V polymer, 4 x 4.7 uF 100 V, 100 nF | same | SAME |
| Output capacitors | converter side: 4 x 22 uF 25 V + 100 nF + 100 uF 25 V polymer; battery side: 100 uF 25 V polymer | converter side: 4 x 10 uF 50 V + 100 nF; battery side: 2 x 39 uF 35 V polymer + 2 x 10 uF 50 V | **DIFFERENT** (F3) |
| Snubbers | DNP 3.3 ohm + 33 pF on SW1 and SW2 | same | SAME |

### 3.2 B12 Starlink
Every value on the LM74910 and the LM5123 is the same in both sets: RSENSE 2 mohm, RSET 49.9 ohm, RISCP 1 k, RILIM 24.9 k,
RIMON 4.32 k + 1 k + 100 nF + Schottky clamp, CTMR 68 nF, UVLO ladder 100 k / 6.34 k / 0.1 uF, RG 1 k + 33 nF, CAP 0.47 uF,
0.1 uF on A, VS and OUT, FLT 10 k, EN pull-down 10 k, SL_VIN clamp Schottky, CIN 4 x 4.7 uF + 39 uF, RS 5 mohm, CSP 0 ohm,
CSN 100 ohm, 100 pF, L 6.8 uH SRP1265A-6R8M, both FETs, 0 ohm gate resistors, CHB 0.1 uF, CBIAS 1 uF, CVCC 4.7 uF, CVOUT 0.1 uF,
VREF divider 15 k / 15 k + 470 pF, RT 49.9 k, COMP 14.3 k + 6.8 nF + 120 pF, CSS 1 uF, EN 10 k series + 100 pF + 10 k pull-down,
PGOOD 56 k / 100 k, COUT 8 x 4.7 uF + 2 x 15 uF + 2 x 0.1 uF, DNP snubber 2 ohm + 2.2 nF, bleed divider 10 k / 1 k + clamp.
Blank-MCU state: switch off and boost off in both. The only differences are parts that exist in one set (section 4).

### 3.3 B10 Pi
| Network | Set A | Set B | Verdict |
|---|---|---|---|
| Feedback | 49.9 ohm, 76.8 k 0.1 %, 10 k 0.1 %, 0 ohm + 150 pF across the top | same | SAME |
| MODE, SS, BOOT | 10 k; 47 nF; 0 ohm + 0.1 uF | same | SAME |
| Inductor, input and output capacitors | 3.3 uH MWSA1004S; 3 x 10 uF 50 V + 0.1 uF; 3 x 22 uF 25 V | same | SAME |
| EN default | 10 k to GND (OFF) | 10 k to GND (OFF); 2.2 k + open jumper to +3V3_AON | default SAME; force-on only in B (F9) |
| PG | 100 k to +3V3_AON | same | SAME |
| Ideal diode | 0.1 uF VCAP to ANODE, 22 uF + 0.1 uF on CATHODE | same | SAME |
| PCA9306 | 200 k + 100 pF, 10 k EN, 10 k x 2 MCU side | same | SAME |
| EEPROM | 3.9 k x 2, 1 k WP, 100 nF | same | SAME |
| Heartbeat | 1 k series, 100 k to GND on the MCU side | 10 k series, 100 k to GND on the harness side | **DIFFERENT** (F14) |
| PI_3V3_PRESENT | 1 k series, 100 k to GND on the MCU side | 10 k series, 100 k to GND on the PI_3V3 side | **DIFFERENT** (F14) |
| Shutdown FET | gate 1 k series then 10 k to GND; drain direct; 10 k to PI_3V3 | gate direct with 10 k to GND; 330 ohm in the drain; 10 k to PI_3V3 | **DIFFERENT** (F10, F15) |

## 4. Components in one set only (by role)

| Block | Only in A | Only in B |
|---|---|---|
| B1 | CE pull-up footprint (DNP) beside the fitted pull-down; 0 ohm in each BTST line and in the diode anode feed; DNP Schottky footprints across the buck low-side and boost high-side FETs; DNP input damping 10 ohm + 2.2 uF; 100 uF polymer on the converter side of RBAT_SNS; test points on SW1, SW2, converter output, DRV_SUP, ground | CE default 3-pad jumper; output isolation link JP102; DNP 10 k TS stand-in; 2 x 10 uF ceramics on the battery side of RBAT_SNS; test points on FB and on the charger output after RBAT_SNS |
| B12 | test point on the boost SW node | output isolation link JP1201; DNP boost bypass link JP1202; TVS on the Starlink output |
| B10 | 1 k gate series resistor on the shutdown FET; test point on PI_3V3; two spare harness circuits on test pads | force-on resistor + jumper on EN; isolation link JP1002 between the buck and the ideal diode; 330 ohm in the shutdown line; fourth ground circuit; one open harness circuit (power button question) |

## 5. Findings

### CRITICAL

**F1. Pi harness connector J1001: the two sets assign every circuit differently, and +5 V and GND are exchanged.**
- A: circuits 1, 2 = +5V_PI; 3 = PI_3V3; 4, 5 = ID_SD, ID_SC; 6, 7 = SDA, SCL; 8, 9, 10 = GND; 11 heartbeat; 12 shutdown; 13, 14 spare.
  A's own note says the choice "MUST be re-checked against the chosen header's numbering" and that the part waits for `connectors.md`
  (A was written at 01:45, `connectors.md` at 10:33).
- B: circuits 1, 2, 3, 14 = GND; 4, 5 = SDA, SCL; 6 heartbeat; 7 open; 8, 9 = +5V_PI; 10 = PI_3V3; 11, 12 = ID_SD, ID_SC; 13 shutdown.
- Source: `connectors.md` slot 6 (Molex 43045-1400 / -1401, numbering from drawing UF3-RA p.1: bottom row 1 to 7, top row 8 to 14)
  proposes exactly B's table. It is marked "proposal only". No datasheet fixes the assignment; the header's circuit numbering is fixed.
- Effect if the board follows A and the harness follows `connectors.md`: the harness ground wires land on +5V_PI (1, 2) and PI_3V3 (3),
  and the 5 V wires land on GND (8, 9). The Pi gets reversed 5 V.
- Neither set meets the document's own advice to "keep +5V1 and GND out of the same column" (`connectors.md` section 14 item 3):
  circuit 8 sits above 1 and 9 above 2, so A (5 V on 1, 2; GND on 8, 9) and B (GND on 1, 2; 5 V on 8, 9) both put 5 V and ground in
  the two end columns. The slot 6 table has the same flaw.
- Agrees with the repo source: B. Action: change A's J1001 to one agreed table before capture, fix the column issue in that table
  (for example 5 V on 8, 9 with 1, 2 used for signals and grounds moved to other columns), record it in DECISIONS.md, and make the
  harness drawing from the same table. Confirm circuit 1 on the footprint against UF3-RA p.1.

**F2. Starlink connector J1201: +30 V and GND are on different circuits (A by row, B by column).**
- A: circuits 1, 2 = +30 V; 3, 4 = GND. Part TBD. A's note: "pin order is an intent choice and must be re-checked".
- B: circuits 1, 3 = GND; 2, 4 = +30 V. Part 43045-0400.
- Source: `connectors.md` slot 4 (UF3-RA p.1) proposes B's table and gives the reason in section 14 item 3: wired by row, "every
  column offers GND + 30 V to a partially inserted spare plug"; wired by column a 2-circuit plug sees no voltage. It also says the
  position of circuit 3 above circuit 1 is inferred and must be confirmed on the footprint.
- Effect if the board follows A and the harness follows `connectors.md`: circuit 1 (+30 V on the board) and circuit 3 (GND on the
  board) are joined by the harness's two ground wires, and circuits 2 and 4 likewise by the two +30 V wires. The 30 V rail is shorted
  through the cable as soon as the boost starts.
- Agrees with the repo source: B. Action: change A to the by-column table, confirm the numbering on the footprint, record in DECISIONS.md.

### HIGH

**F3. Charger output capacitors: A's parts are rated below the bus clamp voltage; B's bank is at the 80 uF minimum and has no bulk on the converter side.**
- A: converter side of RBAT_SNS 4 x 22 uF 25 V X7R + 100 uF 25 V polymer (25SVPF100M); battery side 100 uF 25 V polymer.
- B: converter side 4 x 10 uF 50 V X7R only; battery side 2 x 39 uF 35 V polymer (35SVPF39M) + 2 x 10 uF 50 V.
- Datasheet: COUT minimum 80 uF after derating (`bq25756.md` section 4, DS p.7; "minimum recommended capacitor for converter
  stability is 80uF", p.65); TI's curves used 160 uF (p.15, p.66); "distribute equally on either side" of the sense resistor (p.61,
  p.62); Figure 7-1 shows 80 uF at the Q4 drain and 80 uF at the battery node (p.59).
- A against that: capacitance is fine (2 x 100 uF x 0.8 = 160 uF, split evenly). Voltage is not: VBAT_SYS is declared 26.0 V in
  `_shared.yaml` (battery TVS clamp, `tvs_bat_smdj16a.md`: VC 26.0 V at IPP) and all six parts are 25 V. No surge rating for the
  SVPF series was found (`bulk_caps.md` "NOT FOUND" list). The ceramics sit at 58 % of rating at 14.6 V, over the 50 % rule, and
  their DC-bias value is not in any file (`bulk_caps.md` concern 6). Leakage 2 x 500 uA max against the 1 mA idle budget (concern 5).
- B against that: voltage is fine. Capacitance: 2 x 39 x 0.8 = 62.4 uF polymer plus 6 x 3.8 uF = 22.6 uF ceramic at 14.6 V
  (`cl31b106kbhnnne.md`: typical -62.4 % at 14.6 V) = 85 uF typical, 83 uF with the ceramics at -10 % [calc]. B's notes assumed
  50 % bias loss; the measured figure is 62 %. The polymer's endurance limit allows a further 20 % change (`bulk_caps.md` concern 7).
  The converter side of RBAT_SNS has about 15 uF effective and no bulk part, against "distribute equally". Leakage 2 x 273 uA.
- Agrees with the datasheet: neither. Action: use B's voltage ratings and A's arrangement: 35 V polymer on both sides of RBAT_SNS
  (three 35SVPF39M give 93.6 uF at -20 %, `bulk_caps.md` table) plus 50 V ceramics at the half-bridge, then re-run the leakage sum.

**F4. ACUV / ACOV divider values differ; A's ACOV point is above the stand-off of the TVS that A's own B2 block uses.**
- A: 1 M / 64.9 k / 22.6 k, 1 %: ACOV 57.0 / 57.7 / 58.0 V, ACUV 13.67 V (`calcs/charger_bq25756.md` section 4).
- B: 1 M / 63.4 k / 24.6 k, 0.1 %: ACOV 52.37 / 53.07 / 53.34 V, 52.26 to 53.45 V with resistor tolerance, ACUV 13.60 V (section 4b).
- Datasheet: thresholds 1.2 V (ACOV) and 1.1 V (ACUV), equations (1) and (2) (`bq25756.md` section 5.5, DS p.8, p.20). Any divider
  is allowed; the internal OVP is 72 to 76 V (p.8). So the IC accepts both.
- Repo: `state/intent/B02_pv_input.yaml` D201 is the 54 V part (5.0SMDJ54CA, D-011 PROPOSED; `5.0smdj54ca.md`: VRWM 54.0 V, VBR
  60.0 V min, p.3). PWR-001: "ACOV set above [cold Voc], below TVS standoff". With A's values the charger keeps running up to
  58 V (59 V with 1 % resistors [calc]), 1 V under the TVS's minimum breakdown. Calc section 4b says B01 "takes these values if
  D-011 is approved".
- Agrees with the datasheet: both. Agrees with the repo's TVS choice: B. Action: A takes the 4b values with 0.1 % resistors in the
  same change that fixes D-011; if the 58 V TVS is chosen instead, B's values are the wrong ones. One decision, both files.

**F5. Charger inductor: B's part can fall outside the BQ25756 L/DCR window.**
- A: Bourns SRP1265A-100M, 10 uH, DCR 13.2 typ / 16.5 max mohm, Isat 15.5 A, Irms 10 A, 6.5 mm (`srp1265a.md`, p.1).
- B: Vishay IHLP6767GZER100M11, 10 uH, DCR 8.89 typ / 9.33 max mohm, saturation 17 A, heat 19 A, 7.0 mm, LCSC TBD.
- Datasheet: "the inductor's time constant must be between 0.05 uH/mohm and 1.26 uH/mohm" (`bq25756.md` concern 15, DS p.7, p.61).
  A: 0.48 to 0.91 over tolerance, inside. B: 1.125 nominal, 1.35 with L at +20 %, outside, and no minimum DCR is given
  (`srp1265a.md` alternatives table). The same table notes the IHLP's "Rated operating voltage (across inductor) = 50 V" against
  48.8 V in buck mode (98 %), and that it is a commercial, not AEC, series.
- A's weak point: 8.14 A rms is 81 % of Irms, one point over the 80 % rule (`srp1265a.md` concern 1).
- Agrees with the datasheet: A. Action: keep the SRP1265A-100M; accept or rule on the 81 % figure at Gate 1.

**F6. No TVS on the Starlink output in A (REL-005).**
- A: SL_30V goes straight to J1201; comment "No output TVS: the calc asks for none".
- B: D1204 on the connector side, stand-off at least 36 V, clamp under 60 V, part TBD.
- Source: REL-005 "ESD/TVS protection on every line that leaves the enclosure". LM5123 SW abs max 60 V (`lm5123-q1.md`, DS p.6); the
  FETs are 60 V parts. The Starlink cable is the longest line leaving the box.
- Agrees with the requirement: B. Action: add the TVS to A and choose a part with a datasheet file; B's limits (above the 33.7 V
  OVP maximum, below 60 V) are the right window.

**F7. No isolation links in A's three blocks (REL-006).**
- A: charger output hard-wired to VBAT_SYS, boost output to J1201, buck output to the ideal diode.
- B: JP102 (charger to VBAT_SYS, with FB and SRN on the charger side so it regulates into a dummy load), JP1201 (30 V rail to the
  connector), JP1002 (buck to ideal diode). All fitted, parts TBD.
- Source: REL-006 "Every power block isolatable by a 0 ohm link or solder jumper". No datasheet issue: FB "from the battery
  terminals" (`bq25756.md` pin 12, DS p.4) is met with the link fitted.
- Agrees with the requirement: B. Action: add the three links to A. Each needs a real part and current rating (10.6 A, 3 A, 6.3 A
  in B's notes) and adds milliohms in a power path, so check the drop. See F16 for where JP1002 should sit.

**F8. No boost bypass in A (REL-008).**
- A: none. B: DNP link JP1202 from the switched boost input (SL_VIN) to the connector, to be fitted only with JP1201 removed.
- Source: REL-008 "Starlink boost bypass option present". The path stays behind the LM74910 switch, so the breaker still protects it.
- Agrees with the requirement: B. Action: add to A. Mark on the schematic that JP1201 and JP1202 must never both be fitted (it would
  tie the 30 V output to the boost input).

**F9. Force-on without firmware (REL-009): A has nothing in these blocks, B covers the Pi rail only.**
- A: no force-on part on PI_5V_EN, SL_SW_EN or SL_BOOST_EN (the only jumper in Set A is JP601 on LOAD_EN in `B03_hub.yaml`).
- B: 2.2 k + open jumper from +3V3_AON to the buck EN pin; nothing for the Starlink (NOTES item 16: the switch-then-boost sequence
  with at least 60 ms between needs a delay circuit that no file designs).
- Datasheet check of B's EN network: 3.47 V x 10 k / 12.2 k = 2.84 V, above the 1.26 V maximum rising threshold and under the
  5.5 V recommended maximum (`tps56837.md` pin 1 row, DS p.4, p.5). Allowed.
- Agrees with the requirement: B for the Pi; neither for the Starlink. Action: add B's EN jumper to A, and decide at Gate 1
  whether REL-009 includes the Starlink; if yes it needs a designed delay, not a jumper.

**F10. Pi shutdown FET gate drive: A divides the gate voltage, B does not.**
- A: MCU pin -> 1 k -> gate, 10 k from the gate to GND. The gate gets 10 / 11 = 91 % of the pin voltage.
- B: MCU pin direct to the gate, 10 k to GND.
- Datasheet: 2N7002 threshold 1 V min / 2.5 V max at 250 uA, no RDS(on) figure below VGS = 5 V (`2n7002.md` section 5, p.2;
  concern 6 says the low level at 3.3 V drive "is not guaranteed by any table row"). The FET must sink 0.33 mA.
  RP2350 VOH minimum is quoted as 2.62 V in `calcs/pi_rail.md` section 7 (its load condition was not re-read here).
  A: 2.62 x 0.909 = 2.38 V, below the 2.5 V maximum threshold; 3.0 V with the pin at 3.3 V. B: 2.62 V to 3.3 V.
- Agrees with the datasheet: neither is guaranteed; B is better by 0.3 V. Action: in A move the 10 k pull-down to the MCU side of
  the 1 k (or drop the 1 k). Better, replace the 2N7002 in this position with a part specified at VGS 2.5 V (`2n7002.md` concern 10);
  the same applies to Q105 and Q106 in both sets (NOTES item 4).

### MEDIUM

**F11. CE default state.** A: pull-down fitted, charger ON with a blank MCU. B: jumper to +3V3_AON, charger OFF with a blank MCU,
second jumper position for ON. Datasheet: "CE pin must be pulled HIGH or LOW, do not leave floating" (`bq25756.md` pin 7, DS p.3):
both allowed. The repo disagrees with itself: D-009 item 1 (PROPOSED) wants off by default; PWR-030 and the 13.5 V / 3 A
no-firmware defaults assume the charger runs alone. Action: Gate 1 decision; B's 3-pad jumper is the tidier footprint for either answer.

**F12. Return of the switched FB leg.** A: Q105 source to GND. B: Q105 source to FBG. Datasheet: bottom of the divider goes to
FBG, "not to ground"; FBG is high-impedance when VAC is outside the window, "minimizing battery leakage" (`bq25756.md` pin 11,
section 5.1, DS p.4): B follows the text. Cost of A: about 19 uA from the battery whenever CHG_VABS is high with no PV
(14.6 V / 772 k [calc]) and a 2 mV shift. Cost of B: the FET source floats to battery voltage every night, so VGS is -14.6 V
standing and -26 V at the bus clamp, over the 2N7002's +/-20 V limit (`2n7002.md` section 3, p.1). Action: keep A's GND return and
add the firmware rule "CHG_VABS low whenever CHG_PG_N is high", or keep B's and add a gate clamp. Record which.

**F13. Bootstrap diode part.** A: V1FM10-M3/H (the EVM part). B: PMEG10010ELR. Both 100 V, 1 A (`v1fm10.md` p.1; `pmeg10010elr.md`).
Leakage at 100 V, 25 C: 50 uA max against 150 nA max (`v1fm10.md` concerns 3, 4). Datasheet gives no diode part (`bq25756.md`
concern 16, DS p.59). Both allowed; B's part is the lower-leakage one. Action: take the PMEG unless stock says otherwise.

**F14. Heartbeat and PI_3V3_PRESENT input networks.** A: 1 k series, 100 k pull-down on the MCU side. B: 10 k series, 100 k
pull-down on the harness side. Both keep the pad under 3.63 V with the MCU unpowered (`i2c_isolation.md` section 2, RP2350 DS
p.1336). Both have the same weakness: an RP1 pad pull-up of 37 k minimum against 100 k leaves the line at 2.4 V, read as high
(`rpi5.md` section on RP1 levels, [DOC-GPIO]). Action: take 10 k series, and lower the pull-down or pick a Pi GPIO that boots pulled down.

**F15. Series resistor in the Pi shutdown line.** B has 330 ohm between the FET drain and the harness; A has none. If the Pi
pin is ever an output driving high while the FET is on, A shorts it to ground; B limits it to 10 mA, under the 16 mA per-pin
figure (`rpi5.md`, [DOC-GPIO] "Outputs"). Low level with B: about 0.11 V [calc], under VIL 0.8 V. Action: add the 330 ohm to A.

**F16. Where the buck isolation link sits relative to the LM74700.** B puts JP1002 between the output capacitors and ANODE, so
ANODE's required 22 nF minimum (`lm74700-q1.md` pin 6 row, DS p.5, p.17) is only present through the link. A has the capacitors
on the ANODE node. Action: when adding the link (F7), put a 100 nF at the ANODE pin on the diode side of it.

**F17. DNP bring-up footprints.** A only: Schottky footprints across the buck low-side and boost high-side FETs and an input
damping 10 ohm + 2.2 uF (all on the EVM, `bq25756evm.md` D7, D8, R10 + C13). B only: DNP 10 k from TS to GND as a bench stand-in
for the NTC (EVM R41 / JP6); without it or an NTC plugged in, TS reads a cold fault and neither board will charge on the bench
(NOTES item 11, B's arithmetic). Datasheet requires none of these. Action: keep A's footprints if area allows and add B's TS resistor.

**F18. Test points on sensitive nodes.** A puts test points on SW1, SW2 and the boost SW node; B puts one on FB. Layout rules ask
for small switch-node copper and a short, guarded FB node (`bq25756.md` layout items, DS p.71; A's own net notes). Action: no
test point on FB (measure at the divider top); keep switch-node access as a bare via or pad no larger than the trace.

**F19. Power-button circuit and spare circuits on the Pi harness.** A: no power-button circuit, two spares on test pads, 3 grounds.
B: circuit 7 left open for it, 4 grounds, no spare. CON-006 asks for a power-button circuit; `rpi5.md` section 6 says the Pi 5
button is the J2 pad pair, not a header signal. Neither set can meet CON-006 as worded. Action: change CON-006 or design a J2 lead;
decide with F1.

### LOW

**F20. Parts not chosen in B.** Both charger sense resistors, the inductor's LCSC number, both bootstrap diodes' LCSC numbers are
TBD in B; A names WSL25125L000FEA (C844900). `shunt_wsl2512.md` covers the WSL2512 family for the 2 mohm B4 shunt (Vishay
document 30100) and has no 5 mohm entry, so the charger part still needs its own check. Take A's part number.

**F21. Stale `ds:` fields in A.** A marks `ds: MISSING` for parts whose files now exist: 2N7002 (`2n7002.md`), V1FM10
(`v1fm10.md`), FSV12100V (`fsv12100v.md`), BSC014N04LS (`bsc014n04ls.md`), CL31B106
(`cl31b106kbhnnne.md`), MWSA1004S (`mwsa1004s-3r3mt.md`). B points some `ds:` fields at raw text or PDF files instead of the
`.md` summaries.

**F22. Net voltage annotations.** CHG_FBG and CHG_FB_SW are 1.6 V in A and 26.0 V in B; the datasheet says FBG is high-impedance
outside the input window (DS p.4), so the node can rise to battery voltage: B's figure is the safe one (in A's topology CHG_FB_SW
stays near ground, but CHG_FBG still floats). Other small differences (SL_SS 5.5 against 1.0 V, SL_IMON_RAW 5.5 against 3.3 V,
PI_3V3 3.3 against 3.47 V) do not change any part.

**F23. Reference designators and format.** B calls the EEPROM U1004; A's U1101 follows the README rule for block 11. B uses
`qty:` groups, which the README format and `intent_check.py` do not define. B omits package sizes on most passives; A gives them.

**F24. 0 ohm footprints in the bootstrap path.** A copies the EVM's 0 ohm parts in each BTST line and in the diode anode feed
(`bq25756evm.md` pin rows 20, 23, 26); B wires them direct as Figure 7-1 does (DS p.59). Electrically the same.

**F25. Other test-point differences.** A: converter output before RBAT_SNS, DRV_SUP, charger ground, PI_3V3. B: charger output
after RBAT_SNS. No electrical effect.
