# B5_starlink + switched outputs: harsh audit, run 1 (18 Dec 2026)

Reviewer: independent block reviewer (B5). Inputs read: `audit/REVIEWER_BRIEF.md`, `audit/FACTS.md`, `audit/blocks/B5_starlink.txt`, the U1401 part of `audit/blocks/B7_i2c_usb_ui.txt`, the enable nets in `audit/blocks/ALL.txt`, `audit/raw/*` (ERC/DRC JSON, schematic.pdf p.17, single-pin / NC lists), the sheet text of `kicad/dome-a-core/17_starlink.kicad_sch` and `18_audiomoth_ui.kicad_sch` (read only), the copper of `dome-a-core.kicad_pcb` around U1201 / J1201 (read only, parsed with python), datasheets in `refs/datasheets/` and `refs/web/rpi/`, and the designer's `state/calcs/starlink_direct.md`, `starlink_hss.md`, `starlink_den_hold.md`, `pi_uv_cut.md`, `protection_coordination.md`, `two_pack_a.md`, `state/ARCHITECTURE_V7.md`. `state/CRITIC/` and other review reports were NOT read. DECISIONS / RISKS were read only to quote the designer's reason for items already flagged.

Calcs: `audit/tools/calcs_B5_starlink.py`, output saved in `audit/tools/calcs_B5_starlink_output.txt` (cited below as "out L<n>").

New evidence fetched: the official Starlink Mini specification sheet (it was not on file). `https://starlink.com/public-files/specification_sheet_mini_x.pdf`, downloaded 18 Dec 2026, saved as `audit/datasheets/starlink_mini_spec_sheet.pdf` (sha256 7c2b6207...40f1ba) and its text as `audit/datasheets/starlink_mini_spec_sheet.txt`. Page 3: "Power Consumption Average: 25-40W" (txt line 68), "Input Rating 12-48V 60W Max" (txt line 70). This confirms FACTS F5 and PARTS.md section 11. The dish's real brown-out voltage, its input capacitance and its start-up surge are NOT published: UNKNOWN.

Owner context (not proof): `state/DECISIONS.md` D-022 item 1 (30 Nov 2026): "Starlink runs from the battery directly: the 30 V boost is removed. ... The Starlink path keeps its switch and protection. To do: redesign note with currents at 10 to 14.6 V, connector and cable drop, low-voltage behaviour".

## 1. Scope and what was checked

Block: sheet 17 (U1201 BTG7016A-1EPW Starlink switch and its 29 parts, J1201), plus the switching part of U1401 TPS2553 on sheet 18, plus every Pi-driven enable that switches a load (SL_SW_EN, AM_EN, P1_CHG_EN, P2_CHG_EN, ICHG_A_EN, CHG_VABS). The "relay block" of the audit prompt maps to these switched outputs (FACTS F6).

Checked: dish input range vs the bus over its whole range, with every series drop; U1201 pinout, footprint against the package drawing (p.79, p.80), every setting resistor against its table, OCT / I2t / thermal levels, inrush with and without CLS, the DEN peak hold, the IS sense chain into the ADS1115, the GND network, default state with the Pi off, booting and halted, the output protection (D1201, D1204, C1209), J1201 rating and keying, the U1201 copper and thermal vias in the layout, what the bus and the Pi buck see when the dish switches or faults; U1401 ILIM, EN default, FAULT, input source, pinout and footprint; every enable line against the Pi pad pull bounds.

ERC / DRC: `audit/raw/erc.json` and `drc.json` contain no entry naming U1201, J1201, U1401 or any SL_ / AM_ net (checked by string count). The single-pin nets of this block are only the intended no-connects (U1201.6 IDL, U1201.11 NC, U1401.4 /FAULT) and AM_PI_VBUS (J1402.1 + TP1402, intended: the Pi port's VBUS is not used).

## 2. Pin tables

### U1201 BTG7016A-1EPW (PG-TSDSO-14 + exposed pad)
Datasheet: `refs/datasheets/btg7016a-1epw.pdf` Rev. 1.11. Pin definitions p.7, p.8; application p.77, p.78.

| Pin | Datasheet name / function | Net | What the datasheet requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | GND, logic ground | SL_DGND -> R1206 47 R -> GND; R1204, R1205, C1201 return here | RGND 47 ohm between GND pin and module ground; RI2t, ROCT to the GND pin; CVSGND 22 nF VS to GND pin | OK | p.7, p.17, p.18, p.77, p.78 |
| 2 | IN, high-active input, latched | SL_IN <- R1201 4.7 k <- SL_SW_EN (R1211 4.7 k to GND) | RIN 4.7 k; "if not used 10 k to GND"; 3.3 V compatible, VDI(TH) 0.8 / 2.0 V | OK (levels out L101, L113) | p.7, p.15, p.19, p.78 |
| 3 | DEN, diagnosis enable / latch reset | SL_DENP <- R1202 4.7 k <- SL_DEN_HOLD (D1205 / C1212 / R1213 peak hold of SL_SW_EN) | RDEN 4.7 k; high keeps diagnosis and all protections; low + IN high + low current = idle mode with protections OFF | OK by design, margin thin (B5-007) | p.16, p.25, p.38, p.78 |
| 4 | IS, sense current output | SL_IS -> R1207 1.00 k to GND; R1208 4.7 k -> SL_IMON (R1212 1.30 k, C1204 10 nF, D1202 to PI_3V3) -> U465 AIN2 | RSENSE > 820 ohm; RIS_PROT 4.7 k; RC >= 1 us | OK: 849 ohm min (out L79); 10.6 us (out L93) | p.57, p.63, p.78 |
| 5 | I2t curve select | SL_I2T -> R1205 21.5 k 1 % -> SL_DGND | RI2t_3 window 20.74..22.46 k | OK: 21.285..21.715 k (out L46) -> curve 3, 5.5/6.1/6.7 A | p.55 |
| 6 | IDL, open-drain idle flag | NC | "If not used: left open" | OK | p.7 |
| 7 | OCT, overcurrent threshold | SL_OCT -> R1204 30.1 k -> SL_DGND | IOCT 6.5..55.6 uA; < 30 uA = no VDS / VS derating | OK: 15.1..18.1 uA; IL(OCT) 9.1..20.0 A (out L37-L45) | p.21, p.40, p.48 |
| 8, 9, 10, 12, 13, 14 | OUT | SL_VIN (all six) | all OUT pins joined on the PCB | OK (netlist; footprint pads 8-10, 12-14 on SL_VIN) | p.8 note 1 |
| 11 | NC, not bonded | NC | none | OK | p.8 |
| EP (symbol "15") | VS, supply | VBAT_SYS; CVS1 C1202 100 nF to GND | VS 28 V abs max (bus clamp 26.0 V); RthJA 34.8 K/W assumes vias from the EP into the first inner plane | Electrical OK; THERMAL WRONG (B5-002) | p.9, p.12 note 2 |
| Footprint | pads 1-7 at x -2.85, 8-14 at x +2.85, pitch 0.65, 1.31 x 0.45; EP 2.65 x 4.0; pin 14 opposite pin 1 | `libs/dome-a-local.pretty/Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias` | Figure 56 land pattern: same pads, pitch, EP | OK | p.79, p.80 |

### U1401 TPS2553DBVR (SOT-23-6, switching part only)
Datasheet: `refs/datasheets/tps2553.pdf` (SLVS841G). Pin table p.4 (txt lines 143-180).

| Pin | Name / function | Net | Requirement | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | IN | +5V_PI (C1401 100 nF + C1402 10 uF) | 0.1 uF or more at the pin; VIN <= 6.5 V rec., 7 V abs | OK (+5V_PI <= 5.25 V) | p.4, p.5 |
| 2 | GND | GND | - | OK | p.4 |
| 3 | EN, active HIGH (TPS2553) | AM_EN, R1402 4.7 k to GND, GPIO23 | VIH 1.1 V, VIL 0.66 V; IEN +/-0.5 uA; no internal pull | OK: 0.39 V worst with Pi pad pull-up (out L114) | p.4, p.5, p.6 |
| 4 | /FAULT, open-drain output | NC | output only; no do-not-float rule | OK electrically; not monitored (B5-009) | p.4, p.7 |
| 5 | ILIM | R1401 52.3 k 1 % to GND | 15..232 k | OK: IOS 448 / 502 / 562 mA (out L130-L132) | p.5, p.16, p.17, p.21 |
| 6 | OUT | AM_VBUS: C1403 150 uF, C1404 100 nF, R1404 4.7 k bleed, D1401 VBUS, J1401.1 | USB bulk >= 120 uF | OK; start in current limit 1.7-2.2 ms (out L133-L134) | p.4, p.23 |
| Footprint | copper-lcsc SOT-23-6: 1,2,3 one side, 4 opposite 3, 6 opposite 1, counter-clockwise | - | DBV pinout Figure 5-1 | OK | p.4 |

## 3. Findings

```
ID: B5-001
Severity: BLOCKER (by the brief's own rule: "if the bus can fall below the dish's minimum input before the Pi/BMS cuts out, that is a BLOCKER unless something handles it"; no hardware is damaged)
Block / sheet / refs: B5, sheet 17, U1201, JP1201, J1201, dish lead; bus VBAT_SYS / BAT_BANK (R501); Pi software contract state/ARCHITECTURE_V7.md lines 74, 80
Fact: The dish is rated 12-48 V, 60 W max, 25-40 W average (starlink_mini_spec_sheet.pdf p.3). It is fed straight from VBAT_SYS through U1201 (D-022, boost removed). U1201's only undervoltage cut is VS(UV) 2.0-2.75 V (btg p.26), so the board has NO hardware undervoltage cut for the dish. The series path bank -> dish is R501 1 mohm + RDS(on) 18 typ / 33 max mohm + JP1201 1 mohm + PCB + two JST VH contacts (10 / 20 mohm max each, jst_vh p.1) + a 16 AWG lead of unspecified length (HARNESS.md line 87) + a barrel plug with no rating on file: 58.9 mohm typ, 139.4 mohm worst (out L6). The Pi software contract only says "Boot under 12.0 V bank (INA237): refuse loads ... Halt cleanly before 11.0 V" (ARCHITECTURE_V7 line 74); it contains no dish-off threshold while running. SPEC.md 1.5 (older) says Starlink off "< 12.0 V on load". The Pi buck's own hardware stop is 9.36..10.83 V (pi_uv_cut.md section 2, designer calc). Pack cut-off is below that (FACTS F1, two_pack_a.md).
Conclusion: The dish connector reaches its 12.0 V rated minimum at a bank of 12.13 V (25 W, typ path) to 12.70 V (60 W, worst path, Pi at 5 A) (out L9-L14). At the 12.0 V bank figure the dish already sees 11.25-11.87 V (out L17-L19); at the 11.0 V halt it sees 10.17-10.86 V (out L20-L22); down at the Pi buck's hardware stop it sees 8.35-10.69 V (out L23-L28). Between a bank of about 12.7 V and the Pi halt (11.0 V) or the buck cut (9.4-10.8 V) the dish runs out of its specification with nothing switching it off. A 60 W dish also walks into U1201's own I2t curve-3 minimum (5.5 A) at a bank of 11.68 V (out L31), so at low charge the dish can see trip / reset / restart cycling. Dish brown-out bank voltage (spec-based): 12.13 to 12.70 V depending on load and path; the dish's real UVLO is not published.
Unknown: The Starlink Mini's real brown-out / UVLO voltage and its behaviour below 12 V; the LF-H / wing pack voltage against state of charge (NOT ON FILE: how much of the bank capacity lies under 12.7 V on load); the dish lead length; barrel contact resistance; PCB path resistance (ASSUMED 2-6 mohm).
Evidence: audit/datasheets/starlink_mini_spec_sheet.pdf p.3 (txt l.68, l.70); btg7016a-1epw.pdf p.26 (VS(UV)), p.35-p.36 (RDS(on)); jst_vh.pdf p.1 (contact resistance); out L6, L9-L28, L31; ARCHITECTURE_V7.md l.74; SPEC.md l.136; pi_uv_cut.md section 2
Fix: (1) Software contract (ARCHITECTURE_V7, Measurements / Watchdogs): "Dish OFF (SL_SW_EN low) whenever V_dish_est = V_BANK(INA237) - I_dish(AIN2) x 0.14 ohm - 0.001 x I_bank < 12.0 V for 2 s; dish restart only when V_BANK >= 13.0 V at rest" (0.14 ohm = worst path of out L6; tighten after the bench). (2) Fix the dish lead in HARNESS.md: 16 AWG, <= 0.5 m, named barrel plug with a rating. (3) Optional hardware backstop for a hung Pi: gate IN with a bus comparator (TLV7022 is on file) at about 12.3 V falling / 12.9 V rising.
Bench test that proves the fix: Dish on a programmable supply through the real J1201 lead at 60 W (dish in heavy use or a 2.4 ohm load): sweep the bank 14.6 -> 10.5 V; record dish voltage at the barrel, the bank at which the dish reboots, and that the Pi drops SL_SW_EN before the barrel voltage reaches 12.0 V.
```

```
ID: B5-002
Severity: MAJOR
Block / sheet / refs: B5, layout, U1201 exposed pad (pad 15 = VBAT_SYS) and its 6 thermal vias at (107.63 +/- 0.6, 87.35 + {-1.3, 0, 1.3})
Fact: The datasheet's RthJA 34.8 K/W is a JEDEC 2s2p simulation "with a thermal via array under the exposed pad contacted the first inner copper layer" (btg p.12, Table 5 note 2). In dome-a-core.kicad_pcb the only filled copper at the EP and via points is a 129 mm2 VBAT_SYS pour on F.Cu; In1.Cu and In4.Cu there are GND planes (the VBAT_SYS vias are cleared from them) and In2, In3, B.Cu have no copper at those points (python point-in-polygon on the filled zones). The designer's thermal.md line 83 says "the board must have them" and all U1201 rows (thermal.md lines 65-67) use 34.8 K/W.
Conclusion: The vias carry heat to nothing; the 34.8 K/W basis is not met, so the designer's Tj 99 C (5 A) / 122 C (6.7 A, the I2t curve-3 "for ever" ceiling) in 70 C air are optimistic. With 50-60 K/W (ASSUMED, no inner-plane contact) Tj is 111-120 C at 5 A and 144-159 C at 6.7 A: over the project's 130 C rule and into the 150 C minimum absolute shutdown (out L66-L74; TJ(ABS) 150 / 175 / 200 C, btg p.46). A thermal trip latches the dish off until the Pi resets it (p.42).
Unknown: The real RthJA of this layout (no thermal model on file); box air (70 C design-to is the designer's figure).
Evidence: btg7016a-1epw.pdf p.12 Table 5 note 2, p.36 (RDS(ON)_150 33 mohm), p.46; kicad_pcb zone fills (VBAT_SYS F.Cu only at the EP); thermal.md l.65-67, l.83; out L63-L74
Fix: Add VBAT_SYS copper islands on In2.Cu, In3.Cu and B.Cu under U1201 (>= 10 x 10 mm each, more if room) stitched by the existing 6 EP vias plus 6-10 more 0.3 mm vias in the VBAT_SYS pour beside the package; keep In1/In4 GND clearances. Re-run thermal.py with a stated RthJA source.
Bench test that proves the fix: Thermocouple on U1201 top (PsiJT 3.8 typ / 6.4 max K/W, p.12) with 6.7 A resistive load on TP1202 for 30 min in a 45 C chamber: Tj = Ttop + 1.48 W x 6.4 K/W <= 110 C (so that 70 C air stays under 130 C).
```

```
ID: B5-003
Severity: MAJOR
Block / sheet / refs: B5, U1201 R1204 (OCT) / R1205 (I2t) against the A pack fuses F301 / F321 (sheets 11 / 12), dish lead fault
Fact: OCT with R1204 30.1 k trips at 9.1 A (hot, min part) to 20.0 A (cold, max part) (out L37-L44, eq. 2/3 p.40, Table 13 p.48; the eq. reading is checked against the table, out L36). Between the dish load and the OCT, only the I2t curve 3 acts: from cold it takes 2.2-7.5 s at 10 A and 1.5-4.7 s at 12 A (out L49-L50; eq. 4 and 6, p.50-p.51; Table 14 p.55). The A pack fuses are 10 A MINI (BOM F301 / F321). The designer's own protection_coordination.md line 13 lists 8 FAIL rows: "between about 10 A and the cold OCT maximum the fuse can open before the switch's slow I2t corner"; row C6-45-12 (dish 12 A + Pi / board 2.4 A on one pack): "fuse minimum opening 0.75 s; switch slow corner 4.7 s: FAIL".
Conclusion: A partial (resistive) fault in the dish lead, the barrel plug or the dish (water in a connector of an outdoor lead in ~100 % RH) drawing 10-20 A can blow an internal A pack fuse before U1201 acts. In an unattended box that permanently loses a pack until someone opens it. The switched output's protection does not coordinate with the upstream fuse; the OCT window is too wide (min/max ratio 2.2) to place it between 6.7 A and the fuse.
Unknown: The fuse curves were not re-derived here (designer's figures, LPM p.1-p.2); how the current splits between the two A packs and the docks at the moment of the fault (ideal-diode OR: one pack can carry it all).
Evidence: btg7016a-1epw.pdf p.40, p.48, p.50-p.51, p.55; out L36-L53; protection_coordination.md l.13, l.68-75 (designer's FAIL rows); BOM F301 / F321
Fix: Firmware breaker in the software contract: sample AIN2 every 10 ms while the dish is on; I_dish > 6.0 A for 50 ms (or > 8 A for 10 ms) -> SL_SW_EN low, retry after 60 s, max 3 retries per hour. Hardware option: an inline field-replaceable blade fuse (e.g. 7.5 A ATO in an IP67 holder) in the dish lead at J1201, chosen so that its curve opens before the 10 A pack fuse at every current from 10 A to 20 A (needs its datasheet in refs/ and a coordination table).
Bench test that proves the fix: Through J1201, step a 1.0 ohm then 0.7 ohm load (12-18 A at 12.8 V) with both A packs and a single A pack: the dish path opens (firmware or lead fuse) and F301 / F321 survive; log U1201 IS and the pack currents.
```

```
ID: B5-004
Severity: MAJOR
Block / sheet / refs: B5, sheet 17, D1201 SS54 (MDD, SMA) on SL_VIN, 6 mm from U1201 on the same SL_VIN copper
Fact: D1201 is reverse-biased at VBAT_SYS (up to 14.6 V) whenever the dish is on. Datasheet IR max: 1.0 mA at 25 C and 50 mA at 100 C at rated 40 V; RthJA 60 C/W typical "on 2.0 x 2.0 in copper"; Tj max 125 C for SS52..SS54 (ss54_mdd.pdf p.1). Fitting IR(max) through those two points gives a doubling every 13.3 C (out L140). The BTG7016A itself handles the wire-harness inductance "up to 10 uH with IL(NOM)_85" with its internal VDS clamp (btg p.45); a 1-15 uH lead stores 0.02-3 mJ against EAS 26 mJ / EAR 7.3 mJ (p.11; out L54-L57). D1204 (SMDJ16A, cathode on SL_OUT) already forward-clamps any negative SL_OUT excursion (smdj_littelfuse p.1, VF at 100 A 3.5 V).
Conclusion: With the datasheet maximum leakage, D1201 has no thermal operating point (runaway) at 85 C local board temperature even if IR is scaled down by 14.6/40, and at 70 C with unscaled IR (out L141-L148). D1201 sits on SL_VIN copper heated by U1201 (99-120 C junction at 5 A, B5-002). A Schottky that runs away usually fails short; a shorted D1201 shorts SL_VIN to GND and the dish never starts again (U1201 trips OCT on every attempt). The part's protective job is already done by U1201's clamp and by D1204: it adds a failure mode without a needed function.
Unknown: Real leakage of this vendor's part at 14.6 V and 85-110 C (only typical Fig. 2 and the 40 V max are given); local copper temperature (no thermal model).
Evidence: ss54_mdd.pdf p.1 (IR, RthJA, Tj); btg7016a-1epw.pdf p.11, p.45; smdj_littelfuse.pdf p.1; out L54-L57, L140-L148; layout positions D1201 (109.64, 93.65), U1201 (107.63, 87.35)
Fix: DNP D1201 (keep the footprint). If a freewheel is still wanted for the link-out bench case, fit a low-leakage part instead (e.g. a planar fast-recovery or a trench Schottky with IR <= 1 mA at 125 C and 40 V, datasheet to refs/) and re-run the self-heating check.
Bench test that proves the fix: With D1201 removed, switch a 2.4 ohm + 10 uH load off at 14.6 V and trip OCT into a short through 1 m of lead: scope SL_VIN and SL_OUT (negative excursion stays above -(VDS clamp - VS)) and confirm U1201 still switches normally afterwards. If a diode is fitted: measure its IR at 14.6 V in an 85 C chamber.
```

```
ID: B5-005
Severity: MAJOR
Block / sheet / refs: B5 / B7, SL_SW_EN (GPIO12), AM_EN (GPIO23); Pi halt state; ARCHITECTURE_V7.md l.70 ("Before a halt"), out/BRINGUP.md
Fact: The halt sequence in the software contract is "ICHG_REG = 2.80 A, dock lines low, ICHG_A_EN low, then WATCHDOG = 00b" (ARCHITECTURE_V7 l.70): it does not drop SL_SW_EN or AM_EN. The Pi halts at a bank of 11.0 V (l.74). POWER_OFF_ON_HALT defaults to 0 on Pi 5 (docs_raspberry-pi_eeprom-bootloader.txt l.62-72: "Default: 1 on Compute Modules since CM5 and Keyboard models; otherwise 0"); only with 1 does halt "switch off all PMIC outputs". The setting appears only in RISKS.md (l.499, l.523) and the sheet notes; it is not in out/BRINGUP.md or in ARCHITECTURE_V7. The RP1 GPIO state in WARM_STANDBY is not on file (RP1 PADS PUE / PDE reset "varies", refs/datasheets/txt/rpi5_rp1_peripherals.txt l.2242, l.2257).
Conclusion: The design's claim "dish OFF whenever the Pi is halted" (sheet 17 note 1) is not enforced. If GPIO12 keeps its last high state in the default halt, the dish (25-40 W, 2-3.8 A at 11 V) runs on while the Pi waits for its RTC alarm at a bank already at 11.0 V, until the Pi buck's hardware stop at 9.36-10.83 V removes PI_3V3: the bank is drawn 0.2-1.6 V deeper than the software intends, with the dish at 10.2-10.9 V (out L20-L25). Same for the AudioMoth port.
Unknown: GPIO12 / GPIO23 level in WARM_STANDBY; whether the bootloader-side halt resets RP1.
Evidence: ARCHITECTURE_V7.md l.70, l.74; refs/web/rpi/docs_raspberry-pi_eeprom-bootloader.txt l.62-72; docs_raspberry-pi_bootflow-eeprom.txt l.36-43; RISKS.md l.499 (designer: LOW, open); out L20-L25
Fix: (1) ARCHITECTURE_V7 halt sequence: "SL_SW_EN low, AM_EN low, BTN_LED low" before WATCHDOG = 00b. (2) out/BRINGUP.md Pi image checklist: `POWER_OFF_ON_HALT=1` and `WAKE_ON_GPIO=0` in the EEPROM config, read back with `rpi-eeprom-config` ("If 1 and WAKE_ON_GPIO=0 then sudo halt will switch off all PMIC outputs", eeprom-bootloader l.64). (3) Keep the RTC-alarm wake check: the RTC doc gives exactly these two settings for wake-alarm low-power mode (docs_raspberry-pi_rtc.txt l.10-26).
Bench test that proves the fix: With SL_SW_EN high and the dish (or 5 ohm load) on, run `sudo halt`: TP1203 (SL_IN) and TP1403 (AM_EN) fall to 0 V within 1 s and stay there for 10 min; the RTC alarm wakes the Pi.
```

```
ID: B5-006
Severity: MAJOR
Block / sheet / refs: B5 power budget against the A packs (sheets 11 / 12), U1201 CLS mode
Fact: The A pack (LF-H) discharge limit on record is "7 A protection + 7 A polyswitch"; its protection thresholds, delays, internal resistance and short-circuit behaviour are NOT FOUND (two_pack_a.md l.13, l.18; no pack datasheet in refs/). The packs are OR-ed by ideal diodes, so one pack can carry the whole load. Load through the bank: 60 W dish at 12 V = 5.0 A plus the Pi buck input at 5 A = 2.34 A (out L14 inputs; 7.3 A); at the I2t ceiling 6.7 A + 2.4 A = 9.1 A; in CLS mode U1201's limit is IL(HOCT) 31-50 A with auto-restart for up to tCLS 100 ms (btg p.31, p.35, p.47) and in CLS mode the load-current slot of the IS pin (#1) is Z (Table 15, p.59), so a short on the dish lead is not visible as load current until the burst ends.
Conclusion: The switched dish load alone can push a single A pack over its 7 A protection, and a dish start into a shorted lead drives up to 100 ms of 31-50 A pulses through the bank, a sag of 1.9-5.1 V peak at VBAT_SYS (out L157, L161). Whether that trips an A pack's protection (and so drops the bus and resets the Pi) is not known. A plain ON into a short or an overload is safe for the Pi: the OCT trip is a microsecond event and the buck EN filter is 9.6 ms (out L153-L160, L162).
Unknown: LF-H PCM / polyswitch thresholds and delays and their derating at 45-70 C; the CLS auto-restart duty into a short; dish start-up surge.
Evidence: two_pack_a.md l.13, l.18; btg7016a-1epw.pdf p.31, p.35, p.47, p.59; out L153-L162; ARCHITECTURE_V7.md l.80 (CLS start rules)
Fix: (1) Get the LF-H pack datasheet (PCM thresholds, delays, polyswitch part) into refs/ and add a pack-protection row for "dish 60 W + Pi 5 A on one pack" and for "CLS into a short". (2) Software contract: CLS burst length 5 ms maximum (enough for 470 uF at the slow corner: 14.6 V / 0.007 V/us = 2.1 ms), then IN low and an IS read; at most 3 start attempts per hour; refuse a dish start if only one A pack path reads current (PAC1954) and the Pi load is high.
Bench test that proves the fix: Bank of one A pack only, 45 C chamber: (a) dish (or 2.4 ohm) + Pi under stress-ng for 1 h: pack stays connected; (b) CLS start into a shorted J1201 lead: scope VBAT_SYS, PI_5V_EN and the pack current; the pack stays on and the Pi does not reset.
```

```
ID: B5-007
Severity: MINOR
Block / sheet / refs: B5, sheet 17, D1205 / C1212 / R1213 / R1202 -> U1201.3 DEN; R1206
Fact: DEN steady-high at the device pin, referred to U1201 pin 1: VOH 2.9 V min (RP1 table, docs_raspberry-pi_gpio-on-raspberry-pi.txt l.595) - D1205 VF 0.24..0.32 V (bat54 p.2) - 25 uA x 4.7 k - IGND 7.4 mA x 47 ohm GND lift = 2.11..2.19 V against VDI(TH) max 2.0 V (p.19): margin +0.11..+0.19 V (out L98-L100). If DEN reads low while IN is high, the part enters I2t mode without diagnosis (IS = Z, the firmware reads 0 A) or, below IL(IDLE) 0.9-1.7 A, idle mode where "the overcurrent threshold protection, the I2t protection, the temperature protection ... are not active" (p.25, p.28, p.38).
Conclusion: Works on paper with a small margin that stacks the RP1 VOH minimum, a diode drop and the GND lift. The designer has a bench step for it (BRINGUP l.46-47) and lists it as open in RISKS.
Unknown: RP1 VOH under 0.8-3 mA load (table gives no current condition); IGND at VS 14.6 V (spec at 20 V).
Evidence: btg7016a-1epw.pdf p.19, p.20, p.25, p.28, p.38; bat54ht1g.pdf p.2; out L98-L101
Fix: If the bench shows DEN under 2.3 V at pin 3 vs pin 1: change R1202 from 4.7 k to 2.2 k (still limits DEN current to < 2 mA abs max at a 7 V clamp, p.9) or feed the hold node through a PMEG-class lower-VF diode.
Bench test that proves the fix: Scope DEN (TP1204) minus U1201 pin 1 during a 30 kHz / 50 % CLS start and 10 min of dish running at 60 W: never below 2.1 V.
```

```
ID: B5-008
Severity: MINOR
Block / sheet / refs: B5, sheet 17, D1202 BAT54HT1G (SL_IMON -> PI_3V3), U465 AIN2
Fact: D1202 is reverse-biased by about 3.2 V on the ADC node. Its leakage is specified only at 25 C (2 uA max at 25 V, bat54 p.2); hot leakage is not on file. The node's source resistance is 1.06 k; scale 26.9 mV/A (out L82).
Conclusion: Each 10 uA of hot leakage reads as 0.39 A of dish current, 30 uA as 1.18 A (out L90-L92). This biases the firmware's after-CLS "normal load" check (a short reads near 0 A in CLS, sheet note 4) toward accepting a short; the OCT then trips, so the result is a nuisance trip, not damage. The fault threshold (0.70 V) is not affected materially.
Unknown: BAT54HT1G IR at 3.2 V and 70-100 C.
Evidence: bat54ht1g.pdf p.2; out L82, L90-L92; sheet 17 note 9
Fix: Firmware: read AIN2 with SL_SW_EN low and DEN low (IS = Z, p.57) before every start and subtract it as offset.
Bench test that proves the fix: Board at 85 C, dish off: AIN2 reading with SL_SW_EN low; must be < 5 mV after offset correction.
```

```
ID: B5-009
Severity: MINOR
Block / sheet / refs: B7 sheet 18, U1401.4 /FAULT (NC), AM_VBUS, J1401 to the IP67 bulkhead
Fact: /FAULT is not connected (nc list). TPS2553 (not -1) is auto-retry (p.3 table); a sustained short on AM_VBUS cycles in current limit / thermal shutdown (135 C in limit, p.7). The AudioMoth's peak current is not on file (sheet 18 note 2: NOT MEASURED); ILIM 448 mA min (out L130-L132).
Conclusion: A wet outdoor USB port can hold U1401 in a 0.36 W average / 2.9 W peak cycle forever (designer's figure, sheet 18 note 7) and the Pi cannot see why the AudioMoth is gone. If the AudioMoth (plus the USB environment sensor that moved into its casing, FACTS F7) peaks above 448 mA, it browns out in normal use.
Unknown: AudioMoth + env-sensor peak current.
Evidence: tps2553.pdf p.3, p.7, p.16-p.17; out L130-L134; nc_flagged_ic_pins.txt
Fix: Route /FAULT to a free Pi GPIO with a 10 k pull-up to PI_3V3 (J1401.5 / J1001 has no free circuit, so otherwise: firmware drops AM_EN when the AudioMoth does not enumerate within 10 s, bounded retries). Measure the AudioMoth peak before the order.
Bench test that proves the fix: AudioMoth recording at its highest rate with the env sensor: peak AM_VBUS current < 400 mA on a current probe; short J1401.1 to GND: the Pi logs the fault and drops AM_EN.
```

```
ID: B5-010
Severity: MINOR
Block / sheet / refs: B5, J1201 JST B2PS-VH, the dish lead
Fact: J1201 posts are tin only (jst_vh p.3 per sheet note 12); ground truth 16.1 asks for gold (owner exception in RISKS). The lead's far end (barrel plug, length, wire colour) is "not specified" (HARNESS.md l.87); J1201 is keyed only at the board end, so a wrong-polarity barrel crimp puts SL_OUT on the dish's sleeve. Rating is fine: 5.0 / 6.7 A = 50 / 67 % of 10 A with 16 AWG (out L168-L170, jst_vh p.1). J1201 is the only 3.96 mm VH header; J401 / J431 (Mini-Fit 4.2 mm, 2 circuits) share pin 1 = GND with it, so a forced mismatch keeps polarity.
Conclusion: Contact rating and keying are adequate; the risk is the unspecified, hand-made far end and tin contacts in ~100 % RH.
Unknown: Dish reverse-polarity tolerance; fretting behaviour of tin VH contacts over months.
Evidence: jst_vh.pdf p.1; HARNESS.md l.28-32, l.87; out L168-L170
Fix: Specify the lead in HARNESS.md (16 AWG, <= 0.5 m, named 5.5 / 2.5 plug with a current rating, centre +), add the "meter the barrel polarity" step to BRINGUP, and apply contact grease on the VH mating per the enclosure humidity plan.
Bench test that proves the fix: Continuity / polarity check of every lead; 4-wire resistance of the mated J1201 + lead + barrel < 60 mohm.
```

```
ID: B5-011
Severity: MINOR
Block / sheet / refs: B5, REL-009 (force-on), sheet 17 note 4
Fact: There is no dish force-on; a plain IN high cannot start a dish with more than about 22 uF of input capacitance (out L59) and needs a 30 kHz CLS burst from the Pi. RISKS.md l.494 records "REL-009 not met for the dish, Gate 1 accepted"; DECISIONS.md l.154 still reads "OPEN, Adi to say whether REL-009 covers the Starlink"; requirements.json REL-009 "passes": false.
Conclusion: Dish connectivity depends entirely on Pi firmware (accepted risk); the repo's records disagree on whether the owner closed it.
Unknown: The owner's final word.
Evidence: out L58-L62; RISKS.md l.494; DECISIONS.md l.154; requirements.json REL-009
Fix: One DECISIONS entry closing D-012 F9 for the dish (owner exception) so the records agree.
Bench test that proves the fix: n/a (documentation); acceptance test "dish cold start after a Pi power cycle" (RISKS l.494).
```

```
ID: B5-012
Severity: NIT
Block / sheet / refs: B5, SL_IS / SL_IMON -> U465 AIN2
Fact: If U1201's IS pin failed to VS during a 26 V bus surge, D1202 clamps AIN2 to 3.65-3.70 V, over the ADS1115 VDD + 0.3 V = 3.6 V (ads1115 txt l.186) (out L89). At 14.6 V the divider alone gives 3.16 V (out L88). Normal maxima: 2.79 V at IIS(SAT) 15 mA (out L87).
Conclusion: Double fault only; R1208 4.7 k limits the current to 4.8 mA.
Unknown: ADS1115 input current abs max not read.
Evidence: ads1115 txt l.186; bat54ht1g.pdf p.2; out L85-L89
Fix: None needed; optionally R1212 1.30 k -> 1.21 k.
Bench test that proves the fix: n/a.
```

```
ID: B5-013
Severity: NIT
Block / sheet / refs: B5 layout, SL_OUT between J1201.2 and JP1201.2; SL_IMON test access
Fact: The SL_OUT F.Cu fill narrows to 1.35 mm at x = 119.5 mm (filled-polygon scan); the designer's width table asks 1.4 mm for 6.7 A (trace_widths.md l.27). SL_IMON has no test pad (sheet 17 note 14: probe R1212 pin 1).
Conclusion: The neck is about 1 mm long: negligible heating; test access is by component pad only.
Unknown: none material.
Evidence: kicad_pcb SL_OUT filled polygon; trace_widths.md l.27; sheet 17 note 14
Fix: Widen the SL_OUT pour around J1201 pin 1 clearance to >= 1.6 mm; optional 1 mm pad on SL_IMON.
Bench test that proves the fix: n/a.
```

Checked and clean (no finding): U1201 pinout and footprint; R1204 / R1205 values and windows; RGND, CVS1, CVSGND, COUT per Fig. 54; RSENSE >= 820 ohm; CSENSE RC; IS scale (26.9 mV/A) and the 0.70 V fault threshold (normal max 0.57 V at 20 A, fault min 0.817 V: out L84-L85); default OFF with Pi off and booting (out L113); the IN latch cannot hold the channel on against R1211 + R1201; D1204 orientation and stand-off (16.0 V vs 14.6 V); C1209 rating; inductive energy (out L54-L57); a plain-ON short or overload cannot reach the Pi buck EN stop (9.6 ms filter, out L153-L162); TPS2553 ILIM, EN default, input source (+5V_PI, Pi's own USB VBUS left unused: no back-feed between them), pinout and footprint; every enable line stays off with the Pi pad pull-up bound (out L113-L119).

Enable lines, boot state (cites `refs/web/rpi/docs_raspberry-pi_gpio-on-raspberry-pi.txt` l.595 VOH 2.9 V, l.667 RPU 37/55/86 k, l.675 RPD 35/55/98 k; `hat_plus_spec.txt` l.221-225 "all pins as inputs with either a weak pad pull-up or pull-down ... must tolerate"). The default pull of each RP1 GPIO is NOT ON FILE (RP1 PADS PUE / PDE reset "varies", refs/datasheets/txt/rpi5_rp1_peripherals.txt l.2242, l.2257; the docs point to the BCM2835 sheet, which is neither on file nor the RP1): the brief's "GPIO 0-8 pull-up, others pull-down" is UNVERIFIED, so every line was checked against a pull-UP of 37 k min to 3.465 V (ASSUMED +5 %):

| Net | GPIO | Pull-down | Worst input during boot | Off threshold | Margin | Load switched |
|---|---|---|---|---|---|---|
| SL_SW_EN | 12 | R1211 4.7 k | 0.61 V at U1201 IN (incl. 25 uA through R1201) | 0.8 V (btg p.19) | +0.19 V | Starlink |
| AM_EN | 23 | R1402 4.7 k | 0.39 V | 0.66 V (tps2553 p.5) | +0.27 V | AudioMoth USB |
| P1_CHG_EN | 17 | R429 2.7 k | 0.24 V (Q115 / Q110 gates; U407 EN 0.24 V) | 0.5 V (NX138BK 25 C) / 1.091 V (LM74800) | +0.26 / +0.85 V | dock R charge path |
| P2_CHG_EN | 27 | R459 2.7 k | 0.24 V | as P1 | +0.26 V | dock L charge path |
| ICHG_A_EN | 22 | R180 2.7 k | 0.24 V | 0.5 V | +0.26 V | A-pair ICHG ceiling |
| CHG_VABS | 24 | R113 2.2 k | 0.19 V | 0.5 V | +0.31 V | absorb voltage |

No load can turn on during boot with either pull; nothing chatters because each line has an external pull-down that holds it while the pad pull changes (HAT+ spec l.221-223). The NX138BK threshold at 70-85 C is only a typical curve (nx138bk Fig. 12): UNVERIFIED hot margin for the four NX138BK gates (sub-threshold leakage only, no turn-on at 0.24 V is expected but not proven).

## 4. Coverage

| Error class | Status | Reason |
|---|---|---|
| Wrong pinout | COVERED | U1201 and U1401 pin by pin vs datasheet tables; diode pin 1 = cathode checked for D1201 / D1204 (KiCad D_SMA / D_SMC) and D1202 / D1205 (local SOD-323, onsemi case 477-02 pin 1 cathode) |
| Wrong footprint / package | COVERED | U1201 vs Fig. 55 / 56; U1401 vs Fig. 5-1; J1201 B2PS-VH by name only (VH drawing pad dims not compared: PARTIAL for J1201) |
| Voltage domain mismatch | COVERED | IN / DEN 3.3 V compatible, IS divider into a 3.3 V ADC, EN of U1401 |
| Absolute-max violation | COVERED | VS 28 V vs 26.0 V clamp; DI / AI currents; ADS1115 input (B5-012); TPS2553 7 V |
| Missing pull-up / pull-down | COVERED | all six enables, IN / DEN, FAULT |
| Wrong power-up default | COVERED | Pi off / booting (table above); halt state is a finding (B5-005) |
| Sequencing | PARTIAL | dish start (CLS) and latch reset checked against the datasheet; firmware timing is a contract, not code |
| Back-powering | COVERED | inverse current OUT -> VS (p.32, only if something drives SL_OUT; nothing does); AM_VBUS vs Pi USB VBUS (not joined); IS pin only to its own ADC |
| Current / thermal overload | COVERED | B5-002, B5-003, B5-004; J1201 and TPS2553 thermal |
| Missing protection | COVERED | dish undervoltage (B5-001), dish-lead overload vs pack fuse (B5-003), AM short (B5-009) |
| Power budget overrun | PARTIAL | dish + Pi on one pack (B5-006) depends on pack data NOT ON FILE |
| I2C address collision | BLIND for this block | U465 (0x48) belongs to B7; not re-checked here |
| Connector mirror | COVERED | J1201 pin 1 GND / pin 2 SL_OUT matches HARNESS; far end unspecified (B5-010) |
| Mechanical mismatch | BLIND | VH plug vs Mini-Fit headers (cannot mate?) and J1201 position vs the enclosure opening not checked against the CAD |
| Missing test access | COVERED | TP1201-TP1205 present; SL_IMON has none (B5-013); TP1202 dummy-load pads present |

## 5. Bench tests for the BLIND and UNKNOWN items

1. Dish brown-out and input behaviour (B5-001, B3): programmable supply through the real lead, dish at full load: record the barrel voltage at which the dish reboots and its current against voltage from 14.6 V down to 10 V.
2. Dish input capacitance and start surge (B3): CLS start at 30 kHz / 50 % with a current probe on J1201: peak current and ramp; confirm no OCT trip and a single DEN rising edge (TP1204).
3. U1201 thermal at 6.7 A (B5-002): see B5-002.
4. Pack protection under the dish load and a CLS start into a short (B5-006): see B5-006.
5. D1201 leakage or removal (B5-004): see B5-004.
6. Halt state of GPIO12 / GPIO23 (B5-005): see B5-005.
7. RP1 default pull per header GPIO (UNVERIFIED): with the board disconnected, measure each of GPIO12, 17, 22, 23, 24, 27 to GND through 100 k while the Pi boots (pad pull direction and value), then repeat with the board fitted: each line < 0.3 V for the whole boot (scope, 1 s/div, from power-on to Linux user space).
8. VH mating and mismatch (BLIND mechanical): try a 2-circuit Mini-Fit dock plug on J1201 and the VHR-2N on J401 / J431: neither must seat or latch.
9. NX138BK hot threshold (UNVERIFIED): at 85 C, gate at 0.30 V, drain at 5 V through 10 k: drain current < 1 uA.
