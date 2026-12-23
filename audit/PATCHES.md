# PATCHES: every fix as a concrete edit list (BLOCKERs first)

Audit of 18 Dec 2026 on `~/dome-a-pcb` at HEAD e4f14ca. The audit itself changed nothing in the design.

How to use this list:
- These are PROPOSED edits, each tied to a finding ID in `audit/AUDIT_REPORT.md`.
- "Copper" means a schematic + layout respin of the 12 Dec fab pack.
- "No copper" means documents, harness, BOM value or firmware only. It can land before or after the order.
- Every part named below is already in the BOM or in `refs/datasheets/` unless it is marked NEW.
- Pin numbers and ratings are not given from memory. Each edit names the net and refdes, and the datasheet page in the finding.
- Recorded owner decisions are named where they exist. The owner may accept instead of fixing: write the acceptance into `state/DECISIONS.md` and `state/RISKS.md`.

---

## BLOCKER

### P-01: PV-001. PV-fed faults are never cleared (Copper, or an owner acceptance in writing)

This one root cause has three branches. In each, the string is a roughly 6 A current source, F201 (10 A) cannot open, and nothing else in the loop opens:
- (a) **Short to GND.** A short at PV_POS or CHG_VIN to GND runs through Q201's body diode. Loss 3.7 to 5.3 W at 6 A, Tj well over 150 C on about 2.6 cm2 of drain copper. (B1r1-002, B1r2-002)
- (b) **Partly shorted TVS.** A partly shorted PV TVS (D201 / D204 / D206) takes 30 to 108 W across a band from about 0.05 ohm to tens of ohms. The loop is J201.3 -> F201 -> PV_POS -> D201/D204 -> PV_NEG -> J201.1, with no Q201 in it. (R2E-001, CRIT3-001)
- (c) **Earth loop.** A PV+ fault to earth while the dish DC minus is earthed: string+ -> earth -> J1201.1 -> GND -> Q201 -> PV_NEG -> J201.1, with no F201 in it. (R2E-002)

R-021's isolator is not in the enclosure build (CRIT-001).

**Option A, the only single copper fix that opens all three branches:**
1. Sheet 03: a disconnect in series with the PV- lead directly at J201.1, ahead of every shunt part (D201, D204, D205, D206, Q201 and the PV_POS / CHG_VIN capacitors).
2. Its trip must be thermal, or "VAC below the expected daylight value". A fixed 5 V threshold misses branch (b) above 0.83 ohm.
3. It must carry the clamped surge current, because it sits between the cable and the TVS group.
4. Candidates:
   - a one-shot thermal cutoff on the PV- lead, thermally coupled to the TVS group and Q201;
   - a series 100 V N-FET pair (BSC070N10LS5, on the BOM) driven by a comparator (TLV7022, on the BOM) with a precharge path.
5. Calculate it per B1r1-002 and the round-3 critic section 1. Do not use the earlier "Schottky across Q201" idea: it protects Q201 only, in branch (a), and clears nothing.

**Option B, no copper, partial:**
1. Meter the real Starlink Mini's DC minus against its mount, and make that a deployment gate (the check exists only in `state/BONDING_FLOATING_BOX.md` l.35-37). Keep the dish mount unearthed, or the DC lead floating. This closes branch (c) only.
2. Fit a field-accessible PV isolator at the bulkhead. This makes R-021's mitigation true, but only with a person on site.

**Option C, owner decision:** record in DECISIONS that R-021 is accepted in writing with "no isolator, no clearing device; branches a, b and c". Then make RISKS R-021, ARCHITECTURE_V7 l.66, PI_SOFTWARE, BRINGUP.md l.10 and FIELD_SERVICE.md say the same thing.

Note: the software heater check sees nothing above 1.35 ohm (CRIT3-001).

**Bench test.** Use a 52 V / 6 A CC supply.
1. Branch (a): PV_POS shorted at TP203 for 10 min.
2. Branch (b): 1 ohm and 3 ohm power resistors across D206's pads.
3. For both: thermocouples on Q201 and the TVS land.

### P-02: BAT-001. A reversed wing at a dock drives the LM74800 OUT pin to -2 to -3.5 V

This is a BLOCKER for the docks P1/P2 and a MAJOR for A1/A2.

Why: the port TVS (SMDJ16A) forward-clamps the pack node. U407.9 / U437.9 (and U304.9 / U324.9) sit on that node, against an abs min of -0.3 V (lm7480-q1 p.4).

No copper, minimum for the docks:
1. Make the six-position Maxnetic dock map palindromic, either + / - / NTC / NTC / - / + or - / + / NTC / NTC / + / -. Record it as FINAL in:
   - `~/dome/dome_cad/v2/pcb_envelope/dock_carrier.json`
   - the wing build guide
   - `out/HARNESS.md`
2. A carrier rotated 180 degrees, or built as the mirror, then still mates + to +.

No copper, all ports:
- Add a polarity continuity check of every pack and wing harness before first mate to the ordered BRINGUP procedure (P-21).

Copper (rev B, removes the mechanism):
1. Add a low-side reverse-polarity N-FET in each port return: J301.1, J321.1, J401.1 and J431.1 to GND.
   - Part: NTMFS5C670NL, on the BOM. Drain to the connector minus, source to GND.
   - Gate from the port + through 10 k, with a 12 V zener (BZT52C12) and 1 M gate to source.
2. A reversed pack then sees an OFF FET and the TVS never conducts forward. See B3r1-001 for the full text.

Bench: 1 A-limited 13 V supply, reversed, on a sacrificial board only.

---

## MAJOR (copper)

### P-03: SL-002. U1201 (BTG7016A) thermal holes reach no inner copper

Layout:
1. Add VBAT_SYS islands of at least 10 x 10 mm on In2.Cu, In3.Cu and B.Cu under U1201. Keep the In1 / In4 GND clearances.
2. Stitch them with the 6 EP holes plus 6 to 10 new 0.3 mm vias in the VBAT_SYS pour beside the package.

Re-run `state/calcs/thermal.py` with a stated RthJA source.

### P-04: LAY-002. Charger gate drive is 19 to 25 mm long and under 20 mil wide

1. Before any respin: the bench decides. Do the Vgs bump test at 53 V and 7.5 A on Q102. Tune R131 to R134 (0R footprints already at the FETs, 4 to 6 mm away) and the REG0x3B / REG0x3C drive-strength and dead-time registers.
2. Respin only if the test fails. Then place U101 between Q101/Q102 and Q103/Q104 (EVM arrangement), or route each HIDRV/SW and LODRV/PGND pair at 0.5 mm or more on F.Cu over unbroken In1.

### P-05: CHG-003, L1-003, L1-013. Charger stage and board heat in the sealed box

1. Layout: add thermal vias in the Q101 to Q104 drain tabs (POFV is already ordered). Add B.Cu copy pours under Q101 and Q104.
2. Firmware: cap ICHG_REG until the closed-box soak passes. Going from 8.44 A to 5 A cuts conduction loss by about 65 %.
3. Decide on the soak (human check 1).

### P-06: BAT-002, L2-001, B3r2-004 to -006. ORed discharge: one pack carries the whole load, unseen

1. Copper (rev B): dock and pack headers with 4 circuits, two per pole (39-30-1040 as J301, HCS 16 AWG).
2. Copper (rev B): move each 5 mohm shunt (R317, R337, R423, R453) from the charge branch to the pack lead, between the fuse and the port node. Set U502 bidirectional, so that each channel reads charge AND discharge and VBUS reads the real pack voltage (pac195x p.5).
3. No copper: specify 16 AWG HCS 45750-3112 on all four pack and dock harnesses (see P-15). Firmware: if one U502 channel reads above 9 A for 60 s, shed the dish.

### P-07: BAT-003. Live dock contacts, no wing-presence interlock

1. Copper: an NX138BKVL per dock.
   - Drain on P1_CHG_ENP / P2_CHG_ENP, source to GND.
   - Gate from P1_NTC / P2_NTC through a divider that conducts at no-NTC (about 2.2 V or more), plus 1 M to GND. See B3r2-001.
2. No copper: firmware rule "enable a dock only while its NTC reads in-window and U502 shows the pack". Harness: each power lead and its NTC lead in one sleeve with one tag (L2-003).

### P-08: CHG-001. The ICHG ceiling is a total, not per pack

Copper or values (B2r1-001, B3r2-003):
- Re-cut the dock-line leg so the ceiling with one dock line high is at most 80 % of 6.6 A: total RICHG >= 52 / 5.28 = 9.85 k, about 10 k.
- Size R179 for 2 x 3.45 A shared.
- Or remove the dock-line contribution, and raise the current only by I2C register, which the BQ25756 watchdog resets.

No copper alternative: bench-prove the Pi 5 s hardware watchdog (D-083.2). Record "per-pack limits are firmware-only" in DECISIONS.

### P-09: I2C-001. U106 joins and leaves bus A at every REGN edge

1. No copper, minimum: in PI_SOFTWARE.md and the I2C driver:
   - Treat a NACK at 0x6B as "charger asleep".
   - On a timeout or SDA held low: up to 9 SCL pulses by GPIO bit-bang, then STOP, then re-init the monitors.
   - Read registers twice, or plausibility-check them.
2. Copper: either drive U106 EN from a spare Pi GPIO, so firmware connects the charger only when the bus is idle, or replace U106 with a hot-swap buffer that has stuck-bus recovery. TCA4307 is in refs; check its levels against the BQ25756 VIL first.

### P-10: I2C-002. Bus-A low levels vs the INA237 VIL of 0.4 V

Copper: move U106 to a second Pi I2C bus, so bus A carries no buffered lows. Confirm the GPIO is free in gpio_map.md first. Or replace U501 with a monitor whose VIL is at least 0.6 V. Add no board pull-up on bus A.

No copper: the bench test at 85 C and at the worst Pi VOL. Write error counters into the software.

### P-11: PI-002. Pi header at 4.88 to 4.90 V at 5 A

1. Copper: take the FB top (R1004) from +5V_PI at J1001, after JP1002 and Q1001, keeping 49.9 R for loop injection. Verify the loop with the Pi attached.
2. No copper: gold-plated Pi-end terminals. Owner ruling on MEC-001c / PWR-007 in DECISIONS.

### P-12: PI-003. No OV cut on +5V_PI

Owner-accepted in D-084e. Listed for completeness:
- Replace U1002 LM74700 with LM74910-Q1 (on file).
- Add a second BSC014N04LS, common drain.
- OV trip at 5.6 to 5.8 V. Circuit breaker at about 6.5 A, which also closes B4-005 and the mis-mate case of PI-004.

### P-13: SL-004. D1201 SS54 leakage runaway (TJ max 125 C, IR 50 mA at 100 C)

BOM only: make D1201 DNP (keep the footprint). If a freewheel is still wanted, use a low-leakage part with a hot IR datasheet on file, at most 1 mA at 125 C and 40 V.

### P-14: SL-003. Dish switch vs 10 A pack fuse coordination

No copper:
- Firmware breaker: sample AIN2 every 10 ms while the dish is on. If I_dish > 6.0 A for 50 ms, or > 8 A for 10 ms, set SL_SW_EN low. Retry after 60 s, at most 3 per hour.
- Or an inline field-replaceable fuse in the dish lead. Its curve must open before the 10 A pack fuse at every current from 10 to 20 A, so its datasheet is needed.

---

## MAJOR (no copper)

### P-15: MECH-001. Bought pre-crimped leads vs HCS terminals

Pick one spec and write it in both `~/dome/dome_cad/v2/refine/BOM_FLAT.md` and `out/HARNESS.md`:
- Either buy HCS (45750-series) pre-crimped leads, confirmed on the Molex drawing,
- or crimp HCS 45750-3112 in-house.

Specify the inline splice and the MC4 lead gauge. The 215341 leads are listed at 9 A, which puts J401/J431 at 140 % at 12.6 A.

### P-16: PI-004. Pi-end housing has no key and no latch (D-084f not implemented)

Specify and model the retention: a latching, keyed 2x20 housing, or a printed clamp bar over the housing screwed to the Pi standoffs. Plug a cavity and clip the matching pin. Ship the kit with J1001 unplugged.

### P-17: SL-001. Starlink Mini below its 12 V minimum

1. Add to PI_SOFTWARE.md: "Dish OFF (SL_SW_EN low) whenever V_dish_est = V_BANK(INA237) - I_dish(AIN2) x 0.14 ohm - 0.001 x I_bank < 12.0 V for 2 s. Restart only at V_BANK >= 13.0 V at rest." Tighten 0.14 ohm after the bench.
2. Name the dish lead in HARNESS.md: 16 AWG, at most 0.5 m, a named barrel plug with a rating.

### P-18: CRIT-001. The R-021 mitigation does not exist

Fold this into P-01, option A, B or C. Make RISKS, ARCHITECTURE_V7, PI_SOFTWARE, BRINGUP and FIELD_SERVICE agree.

### P-19: PV-002 (D-084c) and CHG-004 (PLAN exception 20)

Both are owner-accepted. Nothing to do unless the owner reopens them. If CHG-004 is reopened: 50 V output polymers in the same footprint.

### P-20: DOC-001. COATING.md contradicts itself

1. Rewrite it:
   - Coat the lid-block areas.
   - Coat every TP except the GND pads (TP110, TP305) and the dummy-load hole pairs.
2. Rev B: at least 2.54 mm between a pack-voltage TP and an enable TP (TP434 / TP437 is 1.0 mm).

### P-21: DOC-002. BRINGUP.md is notes, not a procedure

Replace it with the ordered sequence in AUDIT_REPORT section 11. That covers the I2C scan, the AudioMoth switch, the Starlink switch and the polarity checks.

---

## MINOR (grouped; details in AUDIT_REPORT section 4)

- **P-22, CHG-002:** add an RC footprint on U101 pin 9 (ICHG), DNP: 1.8 k + 100 nF + a second 100 nF in series, so a shorted cap cannot drop the ceiling. Copper; worth adding if any respin happens.
- **P-23, PI-001:** precision UV detector for PI_5V_EN (REF33xx + TLV7022, on file), STOP at 9.9 V or more. Copper. Or accept: the wing PCM does its job.
- **P-24, USB-001:** reroute D1401 flow-through, J1401 to the clamp to J1402, with no branch. Copper.
- **P-25, LAY-001:** widen the PK_A1 / PK_A2 / P1_PK / P2_PK necks to at least 2 mm of 2 oz, or add B.Cu copies with 6 or more vias. Copper. Correct D-102e's "about 0.1 W" to 0.9 to 1.4 W at 12.6 A.
- **P-26, PV-003:** take ACN from the R101.2 pad centre only. Feed R182 from the PV_POS pour, not the ACP island. Copper.
- **P-27, CRIT-002:** make PI_SOFTWARE.md the single software contract. Merge in the ARCHITECTURE_V7 software rules plus P-09, P-14 and P-17. Fix the 9.5 to 10.8 V figure to 9.36 to 10.83 V.
- **P-28, CRIT-003:** C1007 to C1009, C1015 and C1016 go to soft termination (GCJ, datasheet on file), or two in series at 90 degrees. Or an owner acceptance.
- **P-29, SCH-001:** move the sheet-note history into DECISIONS. Keep at most 300 words per sheet, no "OPEN" text on a release drawing, split sheet 6, and rotate the sheet 16 buck upright.
- **P-30, L1-016:** correct the 17.5 um inner copper in ORDER_NOTES to the board's 15.2 um (0.5 oz finished), or ask JLC which applies.
- **P-32, R2M-004 (polarised parts):** put table E1 of `state/CRITIC/2026-12-12_final_bom_cpl_assembly.md` into the order pack. Add an unpowered visual polarity check of all 33 polarised two-terminal parts (7 unidirectional TVS, 13 polymers, diodes, LEDs) to BRINGUP. No copper.
- **P-33, R2E-003 / R2E-004 (joins I2C-001):** add to PI_SOFTWARE.md the init rule "ADC_EN = 1 whenever EN_MPPT = 1" (D-089l). Settle EN_TERM: PI_SOFTWARE says set, ARCHITECTURE_V7 says 0. Bench: scope REGN through 20 full MPPT sweeps.
- **P-34, R2M-001 (joins BAT-002):** the Maxnetic dock carries 2 pins per pole. One open pin puts 7.4 A on the other, 103 % of its 7.2 A single-pin open-air rating. Use the thermocouple test that MANUFACTURING.md l.97 already requires, and a firmware dock current cap. Rev B: 3 pins per pole.
- **P-35, R2M-003:** record the dock pin order (+ + NTC NTC - -, not palindromic) in the board repo (HARNESS.md). Mark magnet polarity by the maker's N/S, not a paint dot. See P-02.
- **P-36, R2E-005:** raise R1208 to 10 k. AIN2 sits 20 mV over its abs max in a Starlink switch fault (BOM value).
- **P-37, R2E-006:** move the D1401 VBUS pin from AM_VBUS to +5V_PI (Copper), or accept it.
- **P-38, R2M-007 / R2M-008:** COATING.md: the lid blocks press on component tops, not copper, so coat everything. Make the two enclosure BOMs name one gap-pad material.
- **P-39, R2M-006 (audit input only):** re-export `audit/raw/bom.csv` with the DNP column, quoting the fields.
- **P-31, DRC hygiene:** delete the GND stub at (93.89, 50.70). Set the CHG_BUS zone to remove islands.
