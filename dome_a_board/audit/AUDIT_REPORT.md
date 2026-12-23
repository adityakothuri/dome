# Dome A core board: harsh audit report

> **Update 19 Dec 2026 (after the audit, D-104):** FAB is now **GO**. BAT-001 accepted by Adi; PV-001 accepted with no copper (D-104 b); SL-002 fixed in copper (U1201 VBAT_SYS islands on In2 / In3 / B.Cu + 8 vias, DRC 0 / 0 / 0); MECH-001 and PI-004 fixed in the buy list and harness. The other findings are bench tests or documents. Evidence: `out/d104/`, `state/DECISIONS.md` D-104.

Audit of `~/dome-a-pcb`, branch `overnight/2026-12-01`, HEAD e4f14ca. Run overnight, 17 to 18 Dec 2026, unattended and read-only. The design files are unmodified (`git status` clean on `kicad/dome-a-core`).

Inputs:
- kicad-cli 10.0.7 outputs in `audit/raw/`
- 14 independent block reviews in `audit/reviews/`
- 2 critic passes in `audit/critic/`
- the merge in `audit/merged/`

Every fix is listed in `audit/PATCHES.md`.

## 1. Verdict

**FAB: NO-GO.** Two BLOCKERs have neither a copper fix nor a written owner acceptance on file:
- PV-001: a PV-fed fault (short, partly shorted TVS, or earth loop) is fed by the string all day, and nothing opens it.
- BAT-001: a wing mated reversed at a dock drives the LM74800 OUT pin to -2 to -3.5 V, against a -0.3 V absolute minimum.

**BENCH POWER-ON: GO.** On a bench, with a current-limited PV source, a meter polarity check of every harness and a visual check of the 33 polarised parts, neither BLOCKER can fire. The bench is also where CHG-003, LAY-002, SL-002 and I2C-001 get settled.

Counts after merge and two critic passes:
- **2 BLOCKER**, **20 MAJOR** root causes (6 of the majors are owner-accepted or partly accepted, tagged below).
- 17 merged MINOR root causes, plus the reviewers' individual MINOR / NIT findings (section 4).

Deterministic checks are clean, but that is not the verdict: ERC 0 errors, DRC 0 errors, 0 unconnected, 0 parity. Every finding below passes DRC.

Not known: whether the 12 Dec fab pack has already been ordered. The repo's last note reads "Next: Adi orders". The pack itself matches the audited design (R2M, critic round 1, section 4).

### How severities were set

- A root cause seen in 2 or more runs is kept as written.
- A root cause seen in one run was re-checked by the critic against its sources.
- Owner acceptances do NOT lower severity (DECISIONS_LOG A-08). They are tagged **[OWNER-ACCEPTED: decision ID]**.
- Critic verdicts adopted: A-10, plus the round-3 critic.
- The loop stopped after round 3 (A-05: at most 3 rounds). Round 3 found no new BLOCKER or MAJOR root cause. Round 2 had added branches to existing root causes only.

---

## 2. Blockers

### PV-001: PV-fed faults are never cleared (three branches)
- **Severity:** BLOCKER (unsafe: sustained heating in a sealed box beside LiFePO4 packs, at an unattended site).
- **Block:** PV entry (sheet 03) and charger input.
- **Fact:**
  - The string is a current source of about 6 A Isc (FACTS F4, ASSUMED: no panel datasheet). F201 is a 0451010.MRL, 10 A, in PV_CONN_P -> PV_POS.
  - Q201 (BSC070N10LS5) has its source on GND and its drain on PV_NEG. Its gate is fed only from PV_POS (R201 / R202 / D202).
  - **Branch a (short at PV_POS or CHG_VIN to GND).** VGS = 0, so the return flows through Q201's body diode: 3.7 to 5.3 W at 6 A (VSD from bsc070n10ls5.pdf p.8, Diagram 12). The drain copper is about 2.6 cm2, against the datasheet's 6 cm2 basis for 50 K/W (p.3, footnote 1), so Tj goes well over 150 C.
  - **Branch b (partly shorted PV TVS D201 / D204 / D206).** Loop J201.3 -> F201 -> PV_POS -> TVS -> PV_NEG -> J201.1, with no Q201 in it. Dissipation is 30 to 108 W from about 0.05 ohm to tens of ohms (48.6 W at 1.35 ohm), against a 6.5 W steady rating. The "fails short" behaviour is quoted from the Littelfuse SMDJ sheet; the ordered part is Brightking.
  - **Branch c (earth loop).** PV+ faults to earth while the dish DC minus is earthed: string+ -> earth -> J1201.1 -> GND -> Q201 -> PV_NEG -> J201.1, with no F201 in it.
  - RISKS R-021 (HIGH, open) lists a PV isolator as mitigation. `out/FIELD_SERVICE.md` l.21 says "There is no solar switch". D-103c says no isolator is in the build. `out/PI_SOFTWARE.md` has no PV heater check, and that check is blind above 1.35 ohm anyway.
  - The OS-CON maker asks for a protective circuit against short failure (oscon_sxv p.5, 1.2-1).
- **Conclusion:** one failed part (a surge-killed TVS, a cracked MLCC or a shorted polymer) gives a fault that is fed every sunny day. No device, person or procedure can end it. This meets the brief's "unsafe".
- **Unknown:**
  - real panel Isc;
  - whether the Brightking part fails short or resistive;
  - whether the dish DC minus is bonded to its mount (the meter check exists only in `state/BONDING_FLOATING_BOX.md` l.35-37);
  - RthJA of Q201 on this board.
- **Evidence:**
  - Reviews: B1r1-002, B1r2-002, R2E-001, R2E-002.
  - Critic round 1: PV-001, CRIT-001. Critic round 3: section 1, CRIT3-001.
  - Data and calcs: `audit/blocks/B1_pv_entry.txt`, `audit/tools/calcs_B1_pv_entry_run1.py` [C6], `calcs_R2_electrical_run1.out.txt`.
- **Fix:** P-01. Either:
  - Copper: a thermal or "VAC below the daylight value" disconnect in the PV- lead directly at J201.1, ahead of every shunt part. This is the only single location that opens all three branches.
  - Owner decision: a written acceptance of R-021 naming all three branches, with RISKS, ARCHITECTURE_V7, PI_SOFTWARE, BRINGUP and FIELD_SERVICE made consistent.
- **Bench test:** 52 V / 6 A CC supply, 10 min each, thermocouples on Q201 and the TVS land:
  - PV_POS shorted at TP203;
  - 1 ohm across D206;
  - 3 ohm across D206.

### BAT-001: a reversed pack or wing drives the LM74800 OUT pin below its absolute minimum
- **Severity:** BLOCKER for the docks P1 / P2, which are mated in the field. MAJOR for A1 / A2, which are shop-crimped into polarised Mini-Fit housings.
- **Block:** packs, docks and bank (sheets 11 to 14).
- **Fact:**
  - U304.9 / U324.9 / U407.9 / U437.9 (OUT) sit on the pack node (PK_A1, PK_A2, P1_PK, P2_PK). The port TVS (SMDJ16A, D306 / D326 / D401 / D431) has its cathode on the same node and its anode on GND.
  - Reversed polarity forward-clamps the node to -2 to -3.5 V (SMDJ VF max 3.5 V at 100 A).
  - LM7480 absolute maximum: OUT -0.3 V while V(A) > 0 (lm7480-q1 p.4, section 7.1).
  - The dock pin order in the enclosure files is + + NTC NTC - -, which is not palindromic. It is recorded only in uncommitted dome_cad files and not in the board repo. The wing bases are mirror parts, and the magnet orientation is set by a paint dot.
- **Conclusion:** a wing hung reversed is a repeatable field event. Each one is expected to kill that dock's charge controller, so that wing can never be charged again. The LM74700 discharge parts on the same node survive.
- **Unknown:** whether OUT survives a sub-millisecond excursion, since no pin current limit is published. Whether the enclosure mechanics physically prevent a reversed mate.
- **Evidence:**
  - Reviews: B3r1-001, B3r2-002, R2M-003.
  - Critic round 1: BAT-001. Critic round 3: R2M-003.
  - Netlist: `audit/blocks/B3_packs_docks.txt` l.256-257, l.553.
  - Datasheets: lm7480-q1 txt l.229-232; smdj_littelfuse txt l.46-48.
- **Fix:** P-02.
  - No copper: a palindromic dock map (+ - NTC NTC - +), recorded as final in dock_carrier.json, the build guide and HARNESS.md. Plus a harness polarity check before first mate.
  - Copper, rev B: a low-side reverse-polarity FET (NTMFS5C670NL) in each port return.
- **Bench test:** on a sacrificial board only, a 1 A-limited 13 V supply reversed on J401. Then measure U407 function. On every board, mate each wing in both bays against a 1 A-limited supply and check polarity at TP404 / TP434.

---

## 3. Majors

Each has the same fields. Details and full calcs are in the cited review. "Runs" lists the independent reviewers that reported the root cause.

### PV-002: PV TVS clamp 87.1 V = 102.5 % of U101 abs max 85 V [OWNER-ACCEPTED: D-084c, re-accepted 10 Dec as D-089j]
- **Block:** PV entry and charger.
- **Fact:** 5.0SMDJ54CA VC is 87.1 V at 57.5 A (5.0smdj_brightking txt l.161). U101 VAC / ACP / ACN / SW1 / SW2 are rated 85 V abs max (bq25756 p.6). The pair holds U101 under 85 V only up to about 98 A at 25 C and 77 A at 85 C (10/1000 us).
- **Conclusion:** U101 is out of its absolute rating in a full-rated surge. Accepted by the owner.
- **Unknown:** the site surge level.
- **Evidence:** B1r1-001, B1r2-001, B2r2-007; `state/calcs/pv_surge_board.md`.
- **Fix:** none unless the owner reopens it (P-19).
- **Bench test:** none practical.

### CHG-001: the ICHG ceiling is one total (7.04 to 7.64 A), not per pack [OWNER-ACCEPTED: D-083.2, Pi watchdog only]
- **Block:** charger.
- **Fact:** with a dock line high, the hardware pin ceiling is 7.04 / 7.34 / 7.64 A. A wing's maximum charge is 6.6 A (batteryspace_266.md). There is no per-path hardware limit. The only guard is the Pi charge loop plus a 5 s hardware watchdog (`out/PI_SOFTWARE.md` l.13), which has no image yet and has not been benched.
- **Conclusion:** a hung Pi with a dock line high can push about 7.6 A into one wing, 116 % of its maximum.
- **Evidence:** B2r1-001, B2r2-001, B3r2-003; critic round 1.
- **Fix:** P-08.
- **Bench test:** hang the Pi (kill the charge loop) with a dock line high. The watchdog must reset it within 5 s. Log IBAT.

### CHG-003: charger stage and board heat in the sealed box
- **Block:** charger and layout.
- **Fact:**
  - Q101 dissipates 1.5 to 2.2 W, for a Tj of 118 to 156 C at 45 C ambient on the datasheet RthJA (B2r1-003).
  - Q101 to Q104 have no thermal vias in their drain tabs (L1-013).
  - The board dissipates 11.8 W at noon worst case (L1 C-05 to C-09). At an ASSUMED h of 6 to 10 W/m2K that is 27 to 45 K over box air.
  - The lid blocks are not in any board thermal calc (R2M-008).
- **Conclusion:** the 65 C copper / 70 C terminal limits that every current check assumes are not shown to hold.
- **Unknown:** box air temperature; real RthJA.
- **Evidence:** B2r1-003, L1-003, L1-013, R2M-008.
- **Fix:** P-05.
- **Bench test:** the closed-box soak (section 12, item 1).

### CHG-004: a shorted Q101 puts up to 52 V on the 35 V output polymers [OWNER-ACCEPTED: PLAN exception 20 / D-084c]
- **Block:** charger.
- **Fact:** C127 / C137 (35SVPF39M) sit on CHG_OUT. With Q101 and Q104 shorted, CHG_OUT follows the string: 149 % of the polymers' rating, 104 % of the 50 V X7R. Nothing can cut the string, so the cascade ends in PV-001.
- **Evidence:** B2r2-003, B2r1-011, B1r1-010.
- **Fix:** P-19.
- **Bench test:** none.

### I2C-001: U106 joins and leaves bus A at every REGN edge, including MPPT sweeps
- **Block:** I2C and charger.
- **Fact:**
  - U106 VCCA is CHG_REGN and U106 EN is PI_3V3 (ALL l.1471-1478). Its drivers stay off until VCCA > 0.8 V (tca9517a l.870-871).
  - REGN is off in HIZ (bq25756 p.22). Each full MPPT sweep "momentarily enters HIZ" (p.29), up to 72 times a day.
  - The designer's mitigation, ADC_EN = 1 while EN_MPPT = 1 (D-089l), is not in `out/PI_SOFTWARE.md` or the ARCHITECTURE_V7 init list (R2E-003).
  - There is no bus-recovery rule anywhere.
- **Conclusion:** bus A (INA237, PAC1954, ADS1115) can hang mid-transfer when the charger segment drops off. REGN also gates the A1 / A2 charge paths.
- **Unknown:** whether the sweep's HIZ step really drops REGN (the datasheet does not say).
- **Evidence:** B2r2-002, B7-002, B2r1-005, R2E-003, R2E-004; critic rounds 1 and 3.
- **Fix:** P-09, P-33.
- **Bench test:** i2c read loop on 0x10 / 0x40 / 0x48 / 0x6B while the PV crosses VAC_OK 1000 times and during 20 MPPT sweeps. Pass: zero unrecovered hangs.

### I2C-002: bus-A low levels vs the INA237 VIL of 0.4 V
- **Block:** I2C.
- **Fact:** INA237 VIL is 0.4 V max (ina237 txt l.309). The Pi's VOL is 0.4 V max, plus a 39 mV ground offset. TCA9517A VILC is 0.45 V typical-only (tca9517a l.307).
- **Conclusion:** the INA237 is out of spec on paper. Writes through U106 to the charger may fail at the worst corner. Critic correction: the charger-driven buffered lows are not addressed to the INA237.
- **Evidence:** B7-003, B2r2-004; critic round 1.
- **Fix:** P-10.
- **Bench test:** an error-counter soak at 85 C.

### BAT-002: with ORed discharge the fullest pack carries the whole load, and no one sees it
- **Block:** packs and bank.
- **Fact:**
  - The ideal-diode OR means the highest pack carries all of a load of up to 12.6 A.
  - The A-pack LF-H "7 A protection" is a record, not a datasheet.
  - The U502 VBUS inputs all read CHG_BUS, so no pack-node voltage or per-pack discharge current is measured.
  - One dock at 12.59 A puts J401 at 101 % of its 12.5 A rating [OWNER-ACCEPTED: D-083.1].
  - The bought pre-crimped leads are rated 9 A (MECH-001), which gives 140 %.
  - The Maxnetic dock has 2 pins per pole: one open pin leaves 7.4 A on the other, 103 % of its 7.2 A single-pin open-air rating (R2M-001).
- **Conclusion:** a blown fuse, an open PCM or a shorted Dd FET is invisible to the Pi. Connectors run at or over their rating in the one-pack case.
- **Evidence:** B3r1-002, B3r2-004 / -005 / -006, B5-006, L2-001, R2M-001; critic rounds 1 and 3.
- **Fix:** P-06, P-34.
- **Bench test:** the closed-box soak with thermocouples on J401 and the Maxnetic halves. Run one dock at 10 A for 1 h.

### BAT-003: dock contacts are live with no wing-presence interlock [agent acceptance D-089g, not the owner's]
- **Block:** docks.
- **Fact:** the dock contacts are dead only while P*_CHG_EN is low. With it high and no wing, J401.2 / J431.2 sit at CHG_BUS. A short gives a repeated cap dump of about 200 A for 5 us, putting the PAC1954 sense pair over 500 mV. The NTC harnesses can be swapped between docks (L2-003).
- **Evidence:** B3r2-001, L2-003, B3r1-009, B2r2-012.
- **Fix:** P-07.
- **Bench test:** with no wing, set the dock EN high and short the dock contacts through 0.1 ohm. Scope the PAC1954 SENSE pins.

### PI-002: Pi header at 4.880 to 4.896 V worst case at 5 A
- **Block:** Pi 5 V.
- **Fact:**
  - Buck setpoint 5.071 / 5.158 / 5.245 V. FB senses ahead of Q1001, JP1002 and the harness.
  - Worst case at the Pi header 4.880 V; Pi under-voltage flag at 4.63 V +/-5 % (rpi5_docs_power_supply l.201); static margin +18 to +35 mV.
  - This fails MEC-001c by design. D-038 has no owner ruling.
- **Unknown:** Pi-end contact resistance; Pi 5 input maximum.
- **Evidence:** B4-002, B4-007; critic round 1 re-run [C01.2] [C09.2].
- **Fix:** P-11.
- **Bench test:** step 2 of section 11.

### PI-003: no overvoltage cut on +5V_PI [OWNER-ACCEPTED: D-084e]
- **Block:** Pi 5 V.
- **Fact:** one open FB top resistor joint, or a shorted high-side FET, puts the bank (up to 14.6 V, 26 V clamp) on the Pi, the NVMe and U1401 (7 V abs max).
- **Evidence:** B4-003; RISKS sheet 16 item 18.
- **Fix:** P-12.
- **Bench test:** none (destructive).

### PI-004: Pi-end 2x20 housing has no key and no latch
- **Block:** Pi harness.
- **Fact:** HARNESS.md l.50-52 states the hazard. D-084f ruled "keyed housing (polarising plug / clipped pin)", but it is not implemented: the clip is not in the enclosure BOM. A rotated or shifted housing puts 5 V on GND or GPIO, at up to 9.8 A with no fuse.
- **Evidence:** B4-004, L2-004.
- **Fix:** P-16.
- **Bench test:** fit check: the housing must not seat rotated or shifted.

### SL-001: Starlink Mini runs below its 12 V minimum, with no cut
- **Block:** Starlink.
- **Fact:**
  - "Input Rating 12-48V 60W Max" (`audit/datasheets/starlink_mini_spec_sheet.txt` l.70). The dish is fed straight from VBAT_SYS (the boost was removed in D-022).
  - The dish connector is under 12.0 V once the bank is under 12.13 to 12.70 V (path 59 to 139 mohm).
  - There is no hardware UV cut, and no dish-off rule in either software contract.
- **Conclusion:** out of spec in the field. The dish will brown out or restart, with no damage. Downgraded from BLOCKER by the critic.
- **Unknown:** the dish's real behaviour below 12 V; the dish lead and plug.
- **Evidence:** B5-001; critic round 1 re-run (byte-identical).
- **Fix:** P-17.
- **Bench test:** step 3 of section 11, and section 12 item 2.

### SL-002: U1201 thermal holes reach no inner copper
- **Block:** Starlink and layout.
- **Fact:** all six 0.3 mm holes of U1201 pad 15 reach a VBAT_SYS fill on F.Cu only. In1 to In4 and B.Cu have none there; the B.Cu VBAT_SYS pour spans y 104 to 122.8 mm, and U1201 is at y 87.35. The datasheet's 34.8 K/W assumes a via array into inner copper. Estimated Tj is 144 to 159 C at 6.7 A in 70 C air (TSD minimum 150 C).
- **Evidence:** B5-002, L1-015; critic round 1's own board read. CRIT-004: the merge's own check could not fail.
- **Fix:** P-03.
- **Bench test:** 5 A into an e-load for 30 min with a thermocouple on the U1201 case.

### SL-003: dish switch vs 10 A pack fuse coordination
- **Block:** Starlink and packs.
- **Fact:** the BTG7016A OCT is 9.10 to 19.99 A. Between about 10 A and the OCT, only its I2t trip acts (2.24 to 7.49 s at 10 A). The designer's protection_coordination.md lists 8 FAIL rows.
- **Conclusion:** a resistive dish-lead fault can open a board pack fuse (F301 / F321, replaceable on a site visit) first.
- **Evidence:** B5-003; critic round 1 correction.
- **Fix:** P-14.
- **Bench test:** a 12 A e-load on SL_OUT with a 1 A-limited pack supply. Observe which device trips.

### SL-004: D1201 SS54 leakage runaway [agent decision D-085.6, bench item]
- **Block:** Starlink.
- **Fact:** IR is 1.0 mA at 25 C and 50 mA at 100 C at 40 V. TJ maximum is 125 C (ss54_mdd txt l.75-80). The part sits on SL_VIN copper heated by U1201.
- **Conclusion:** thermal runaway is possible at 70 to 85 C local, and a short kills the dish path.
- **Evidence:** B5-004; critic round 1.
- **Fix:** P-13.
- **Bench test:** hot-plate IR test (BRINGUP D-085 items).

### LAY-002: charger gate drive 19 to 25 mm long, under 20 mil wide
- **Block:** layout.
- **Fact:**
  - U101 is 18.5 to 21.1 mm from each FET gate. HIDRV / LODRV run 19.4 to 24.6 mm at 0.2 to 0.5 mm, with 2 vias each.
  - GND sits under only 55 to 62 % of LODRV.
  - TI asks for short traces of at least 20 mil (bq25756 p.71 to 72).
  - Gate resistor footprints R131 to R134 already exist at the FETs.
- **Unknown:** the real ringing.
- **Evidence:** L1-002, B2r1-007; critic round 1.
- **Fix:** P-04.
- **Bench test:** Q102 VGS and SW1 at 53 V and 7.5 A, with 500 MHz bandwidth.

### MECH-001: bought pre-crimped leads are standard Mini-Fit, not HCS
- **Block:** harness.
- **Fact:** BOM_FLAT.md l.34-35 buys Molex 2153412124 / 2153411124. A distributor listing gives "Current Rating 9 A" (critic round 1 [S1]); the Molex drawing was not reachable. HARNESS.md specifies HCS 45750.
- **Conclusion:** J401 / J431 would run at 140 % at 12.6 A and 122 % at 11 A.
- **Evidence:** L2-002; critic round 1.
- **Fix:** P-15.
- **Bench test:** part of the BAT-002 soak.

### DOC-001: COATING.md contradicts itself; test points left bare
- **Block:** production.
- **Fact:**
  - COATING.md l.17-21 masks the lid-block areas, but the blocks press on component tops, not copper (R2M-007). l.23-25 says the charger area "must be covered".
  - All 58 TPs are left bare. TP434 (14.6 V) is 1.0 mm from TP437 (U437 EN). About 403 k of film leakage would enable the dock-L charge path.
- **Evidence:** L2-005, R2M-007; critic round 1.
- **Fix:** P-20, P-38.
- **Bench test:** after coating, measure TP434 to TP437 resistance after 24 h at 85 % RH.

### DOC-002: BRINGUP.md is notes, not a procedure
- **Block:** production.
- **Fact:** BRINGUP.md l.1 says the procedure is "a Phase 7 deliverable". It has 9 PROPOSED items, no I2C scan, no switched-output step, no polarity inspection (R2M-004), and a reference to an isolator that does not exist.
- **Evidence:** L2-009, R2M-004; critic rounds 1 and 3.
- **Fix:** P-21, P-32. Section 11 of this report is a draft.
- **Bench test:** n/a.

### CRIT-001: the risk register overstates the PV fault protection
- **Block:** documents.
- **Fact:** RISKS R-021 cites an isolator (D-066) and a firmware heater alarm ("switch the PV isolator OFF"). There is no isolator (FIELD_SERVICE l.21, D-103c), and PI_SOFTWARE has no heater check.
- **Conclusion:** the documented mitigation of PV-001 does not exist.
- **Evidence:** critic round 1 CRIT-001; CRIT3-001.
- **Fix:** P-01, option C, or a real isolator.
- **Bench test:** n/a.

---

## 4. Minors and readability

### 4.1 Merged MINOR root causes

| ID | Block | Fact (short) | Fix | Evidence |
|---|---|---|---|---|
| CHG-002 | charger | No RC filter on the ICHG pin (6.8 to 22.6 k). TI E2E recommends one above 5 k; the datasheet does not require it. | P-22 (DNP footprint) | B2r1-002; critic round 1 |
| PI-001 | Pi 5 V | The Pi buck stops at 9.36 to 10.83 V (EN currents typical only); the wing PCM cuts at 8.88 to 9.52 V, so the Pi can lose power uncleanly | P-23 | B4-001; critic round 1 |
| USB-001 | USB | D1401 D- clamp on a 14.5 mm branch, not flow-through | P-24 | B7-001; critic round 1 re-measure |
| LAY-001 | layout | Pack-node necks: 0.9 to 1.4 W at 12.6 A (D-102e said 0.1 W); about 20 mm from the fuses | P-25 | L1-001, L1-009; critic round 1 |
| SCH-001 | readability | 46,366 words of sheet notes; 57 "OPEN"; sheet 6 has 5 functions; sheet 16 buck rotated. Grade C- | P-29 | B9-001 to B9-005 |
| PV-003 | charger sense | ACN tied to the Q101 drain feed (reads about 10 % high); R182 VAC feed on the ACP island | P-26 | B1r2-003, L1-005, B2r1-006 |
| CRIT-002 | software contract | ARCHITECTURE_V7 and PI_SOFTWARE disagree (halt lines, UV figures, EN_TERM) | P-27 | critic round 1, R2E-004 |
| CRIT-003 | bank | Five standard-termination 10 uF MLCCs on VBAT_SYS, fed by 4 packs; no fuse opens on a resistive crack | P-28 | critic round 1 |
| CRIT-004 | audit process | The merge's SL-002 check could not fail (fixed by the critic's own read) | n/a | critic round 1 |
| R2M-004 | assembly | 33 polarised 2-pin parts; table E1 lies outside the order pack; no unpowered polarity check in BRINGUP | P-32 | R2M-004; critic round 3 |
| R2M-002 | docks | Dock socket at 100.7 % of 12.5 A [OWNER-ACCEPTED: D-083.1] | P-06 | R2M-002 |
| R2M-003 | docks | Dock pin order + + NTC NTC - -, recorded only in dome_cad | P-35, P-02 | R2M-003 |
| R2M-007 / -008 | enclosure | Lid blocks press on component tops; two gap-pad materials named | P-38 | R2M-007, R2M-008 |
| R2E-004 | software | EN_TERM set vs 0; hiccup about 2 Hz with no pack accepting charge | P-33 | R2E-004 |
| R2E-005 | Starlink | AIN2 20 mV over abs max in a switch fault | P-36 | R2E-005 |
| R2E-006 | USB | USBLC6 VBUS on switched AM_VBUS can be back-fed via D+ / D- | P-37 | R2E-006 |
| L1-016 | stack-up | Inner copper 15.2 um in the board vs 17.5 um in ORDER_NOTES | P-30 | L1-016 |

### 4.2 Reviewers' individual MINOR / NIT findings

The table below is generated from `audit/merged/findings_raw.json`. Each row's full text (Fact / Conclusion / Unknown / Evidence / Fix / Bench test) is in the review file named in "Source". Rows already merged into a root cause above are included for traceability.

| ID | Sev | Source (audit/reviews/) | Fact (truncated) | Fix (truncated) |
|---|---|---|---|---|
| B1-003 | MINOR | B1_pv_entry_run1 | 0451010.MRL: 10 A, 125 V, interrupting 50 A at 125 VDC / 400 A at 32 VDC, melting I2t 26.46 A2s (littelfuse_451_453.pdf p.2); "standard derating of 25 % for continuous operation" plus the temperature re-rating curve (p.3; about 97 | Keep F201 (voltage and interrupt ratings are right) but put the Littelfuse pulse-cycle derating chart on file and state F201's real role (battery/bench-fed faul |
| B1-004 | MINOR | B1_pv_entry_run1 | D111 (ACP) and D112 (ACN) sit behind 10 ohm each. PMEG10010ELR leakage: 150 nA max at 100 V 25 C, 500 uA max at 100 V 125 C (pmeg10010elr.pdf p.5); no 85 C maximum on file. 1 mV of ACP-ACN = 0.5 A at 2 mohm. | None in hardware unless the bench shows > 1 mV: then fit D111/D112 from the same reel and place them on one shared copper island (thermal match), or replace bot |
| B1-005 | MINOR | B1_pv_entry_run1 | No blocking part between the bank and PV_POS. Battery -> PV is blocked only by Q104's body diode (S = SW2, D = CHG_OUT: anode on SW2) with the converter stopped (ALL.txt Q104 pins), and by EN_REV = 0 (reset value 0x0; reset by REG | Firmware rule: never write EN_REV (REG0x19 bit 0), and verify it reads 0 after each boot; log it in ARCHITECTURE_V7. No hardware change. |
| B1-006 | MINOR | B1_pv_entry_run1 | CVAC 1 uF minimum (bq25756.pdf p.7); "Connect a 1 uF capacitor from pin to PGND" (p.5). C113 = GCJ31CR72A105KA01L, 1 uF 100 V X7R 1206 (Murata line-up listing in refs/datasheets/txt/gcm32dc72a475ke02.txt L9161: "3.2x1.6mm X7R 1.0u | Change C113 to GCJ32DR72A225KA01L (2.2 uF 100 V X7R 1210 soft termination, already on the BOM as C108 to C111, LCSC C388903), or put the Murata SimSurfing DC-bi |
| B1-007 | MINOR | B1_pv_entry_run1 | The input-regulation floor set by ACUV is 8.81 to 9.11 V [C5] (VACUV_DPM 1.198 to 1.222 V, p.10). Below the point where the load exceeds what the panel can give, the device regulates VAC at that floor (p.20). MPPT is off at POR (s | Owner ruling on the trade: keep the 9 V floor (shaded-panel case) or raise it to about 0.8 x Vmp of the string. If kept, state in the energy budget that no-Pi r |
| B1-008 | MINOR | B1_pv_entry_run1 | Sheet 03 note 2 says silkscreen at J201 reads 'PV SERIES STRING, 52 V MAX' (D-064) and note 12 says TP202 carries silkscreen 'PV-, NOT GND' (D-066). The PCB has only gr_text "PV-", "PV+", "PV IN" near J201; "PV- probe, NOT GND" ex | Add F.SilkS text beside J201 "PV STRING 52 V MAX" (or the B1-001 value) and beside TP202 "PV- NOT GND". |
| B1-009 | MINOR | B1_pv_entry_run1 | DRC reports 32 silk_over_copper warnings: the silkscreen outlines of all eight polymers are clipped by their own pads (audit/raw/drc.json). A reversed OS-CON is in the maker's short-circuit list ("Applying reverse voltage", oscon_ | Move the polarity bar/"+" outside the pad mask on the footprint; add pad-1 "+" text; make polymer polarity a first-article check item in ORDER_NOTES. |
| B1-010 | MINOR | B1_pv_entry_run1 | With the battery disconnected and PV present, CHG_OUT is held only by BAT_OVP: converter stops when FB > VBAT_OV, 102.5 to 105.5 % of VFB_REG (bq25756.pdf p.11; p.33 "such as occurs when the load is removed or the battery is disco | For B2 to decide: a second, independent output OV sense (e.g. a resistor from CHG_OUT/SRN into the ACOV-style comparator, or a TVS/crowbar on CHG_OUT rated unde |
| B1-011 | NIT | B1_pv_entry_run1 | (a) Note 6: "layout routes the divider top from the pin 33 pad only". PCB: R107 pad 1 -> via (185.51, 39.44) -> In3.Cu -> joins the R182 feed at (181.44, 29.64) -> via (176.75, 29.635) -> F.Cu -> C113 pad -> pins 32/33, which are  | Correct notes 1, 5, 6 (and the RISKS 33 V line); close the R107 rating item with the TNPW citation; pick one Voc(25 C) basis (44 or 46 V) everywhere. |
| B1-004 | MINOR | B1_pv_entry_run2 | In a negative common-mode surge PV_POS is held by D207 (VF 0.598/0.670 V typ/max at 12 A, more at higher current; fsv12100v.pdf p.2); each pin net is held by a PMEG10010ELR behind 10 ohm, VF 505/565 mV typ/max at 0.1 A (pmeg10010e | use a Schottky with VF < 0.3 V at 0.1 A at each pin net (a larger-die 100 V trench part; choose from a datasheet showing VF at 100 mA), or raise R103/R104 to 22 |
| B1-005 | MINOR | B1_pv_entry_run2 | VDPM floor (ACUV pin) 8.86-9.07 V (calc C1.4). EN_MPPT = 0 at POR (bq25756.pdf p.45); VAC_DPM register at minimum code by default so the ACUV pin sets the floor (p.29). Without a running Pi (the black-start case) MPPT is off. | owner decision: keep D-064 and make the Pi set VAC_DPM / EN_MPPT on every boot and after every BQ25756 watchdog reset; or raise the ACUV floor (for example R108 |
| B1-006 | MINOR | B1_pv_entry_run2 | CVAC minimum 1 uF (bq25756.pdf p.7; the row does not say "after derating", unlike CIN/COUT). C113 is 1 uF nominal, -10 %, X7R at 36-52 V DC. No Murata DC-bias curve for this part is on file (refs/datasheets/mlcc_soft/murata_GCJ_se | fit a 2.2 uF 100 V X7R 1210 (the GCJ32DR72A225 already in the BOM) in C113's place, or file the Murata curve and show >= 1 uF at 52 V. |
| B1-007 | MINOR | B1_pv_entry_run2 | All PV-voltage margins rest on ASSUMED panel data (FACTS F4; R-002): ACOV minimum 52.34 V vs cold Voc 51.64 V = 0.70 V (calc C1.8); TVS VRWM 54 V vs 52 V = 2 V (C4.7). | put the panel datasheet on file; purchase spec "per-panel STC Voc <= 25.0 V, Voc tempco on file"; re-run C1.8/C1.9. |
| B1-008 | MINOR | B1_pv_entry_run2 | Test points exist only on PV_POS (TP201), PV_NEG (TP202), CHG_VIN (TP101). Sheet 4 note 12 lists the missing ones as OPEN. | add 1.0 mm test pads on CHG_ACP, CHG_ACN (adjacent, for a differential probe), CHG_VACP, CHG_ACUV, PV_Q_G. |
| B1-009 | MINOR | B1_pv_entry_run2 | J201 takes HCS 45750-3112 terminals, 16 AWG only (molex_ps-45750 p.8; HARNESS line 87); the field cable is 10 AWG; the 10->16 AWG transition at the MC4 bulkhead is not specified (HARNESS "Still open"). J201 rating: 10 A per circui | specify the bulkhead pigtail (MC4 bulkhead with 16 AWG leads, or a 10-to-16 AWG butt splice with adhesive heat-shrink) in HARNESS.md. |
| B1-010 | NIT | B1_pv_entry_run2 | Note 6 says "layout routes the divider top from the pin 33 pad only". In the PCB R107.1 joins CHG_VACP at the R182 output tee (In3.Cu 181.44, 29.64 mm), not at pin 33. | correct the note (or route R107's track from the pin 33 pad). |
| B1-011 | NIT | B1_pv_entry_run2 | Note 5 rates R107 from the Yageo RT datasheet (50 V precision mode, "OPEN") but the BOM part is Vishay TNPW12061M00BEEA; TNPW1206 operating voltage is 200 V (vishay_tnpw_e3.pdf p.1). | correct the note and close the RISKS item. |
| B1-012 | NIT | B1_pv_entry_run2 | DRC reports silk_over_copper (silkscreen clipped by solder mask) on every polymer outline (drc.json). | check the Gerber silk; enlarge the "+" if clipped. |
| B2_charger-004 | MINOR | B2_charger_run1 | The no-Pi ceiling is 2.12 / 2.21 / 2.30 A (calc C03) at RICHG 22.6 k, but KICHG is characterised only at 10 k, 5 k and 3.33 k (bq25756.pdf p.8). The designer records that the ceiling is not proven hot: Pi GPIO boot pull-ups (RP1 r | Stiffen the pull-downs (e.g. 1 k on the dock lines and ICHG_A_EN) or add a series pull-down FET gated by a Pi-alive signal; characterise KICHG at 22.6 k. |
| B2_charger-005 | MINOR | B2_charger_run1 | HIZ turns REGN off (bq25756.pdf p.21, p.22) and each MPPT full sweep "momentarily enters HIZ mode to measure input source open-circuit voltage" (p.29). REGN supplies the A-pack window comparators and their EN pull-ups, U106 VCCA a | Gate the comparator outputs with a REGN-good delay (RC on the EN pull-up, or power the comparators from an always-on rail when REGN is down); firmware: no I2C w |
| B2_charger-006 | MINOR | B2_charger_run1 | R104.1 sense trace runs on In2.Cu to a via at (193.61, 55.45). From that via one F.Cu trace (0.25 mm x 2.60 mm) goes to the inner edge of R101 pad 2 (196.21, 55.45), and a second F.Cu trace (0.30 mm x 1.40 mm) goes to Q101 pad 8 ( | Delete the 0.30 mm F.Cu segment from the ACN via to Q101 pad 8 so the sense line touches only R101.2; delete the SRP stub; optionally move taps to pad centres p |
| B2_charger-007 | MINOR | B2_charger_run1 | U101 sits about 20 to 24 mm from the FETs (U101 at 171.8, 35.7; Q101 190.2, 52.4; Q104 153.5, 52.4). Gate-drive nets from the pins: HIDRV1 19.4 mm (widths 0.2 and 0.5 mm, F.Cu and B.Cu, 2 vias), HIDRV2 22.6 mm (0.25 to 0.5 mm, 2 v | Move U101 closer to the bridge or widen gate traces to >= 0.5 mm along their whole length with HIDRV/SW paired on adjacent layers; keep the 0 R footprints to fi |
| B2_charger-008 | MINOR | B2_charger_run1 | With no Pi the charger runs on POR values (bq25756.pdf p.39 to p.47): VRECHG 97.6 % of VFB_REG, VBAT_LOWV 71.4 %, EN_TERM 1 with ITERM = lower of 10 % of the pin (0.22 A) and 2 A, EN_PFM 1, safety timer 12 h. TI's LiFePO4 note rec | Accept and document for the no-Pi mode, or move the no-Pi defaults by hardware (not possible for these bits: they are register-only). Firmware already writes th |
| B2_charger-009 | MINOR | B2_charger_run1 | Absorb is 14.21 V nominal, hold 13.48 V (calc C01). The hold-mode VBAT_OV trip is 104 % of 13.48 V = 14.01 V nominal (13.71 to 14.33 V) (calc C02, VBAT_OV p.11). Switching CHG_VABS low with the pack still at absorb voltage puts VB | Firmware: stop charging (or lower ICHG_REG to 0.4 A) for a few minutes before dropping CHG_VABS, then clear the fault flag; or accept and document. |
| B2_charger-010 | MINOR | B2_charger_run1 | ACOV trips at 52.34 / 53.15 / 53.52 V (calc C06, VREF_ACOV p.10). The cold-Voc design figure is 52 V, ASSUMED with no panel datasheet on file (FACTS F4): margin 0.34 V at the low corner. Above ACOV the converter does not switch (p | Raise ACOV to about 56 V (R109 24.3 k gives 1.2 / (24.3 / 1154.3) = 57.0 V nominal; check the IC's 70 V VAC operating limit p.7) once the panel datasheet is on  |
| B2_charger-011 | MINOR | B2_charger_run1 | With Q101 and Q104 shorted (or HIDRV1 stuck) CHG_OUT and CHG_BAT follow the string, up to 52 V (ASSUMED): the 35 V polymers sit at 149 % and the 50 V X7R at 104 % of rating (calc C15). The OV barrier (U105, Q108/Q109, trip 15.98 t | 50 V polymers on CHG_OUT/CHG_BAT (e.g. 50SVPF39M, same footprint family, 8 x 11.9 mm: footprint change), or accept as documented. |
| B2_charger-012 | MINOR | B2_charger_run1 | The TS pin is on a fixed divider at 55.45 to 56.44 % of REGN, always in the normal band (calc C17); the charger's own NTC protection never acts. The A packs are temperature-gated by U104/U102 per path; the window is cold 1.7 to 5. | Split the string per pack (two strings) or add a plausibility check: the Pi reads both taps (or CHG_TS_HOT) through the ADS1115 and alarms; bring-up test of eac |
| B2_charger-013 | MINOR | B2_charger_run1 | (a) Sheet 04 note: "TS reads the A1 pack NTC divider (sheet 08)" while TS is on the fixed R171/R172 divider (sheet 06, D-050). (b) C118, C119 (BTST) Value/Rating fields "25 V" and C135 "10 V" while the MPN CC0603KRX7R9BB104 is the | Correct the notes and fields; put the LF-H datasheet on file; correct FACTS F2. |
| B2_charger-014 | NIT | B2_charger_run1 | Board pads 0.3 x 0.7 mm at row centres +/-2.5 / +/-3.0 mm (5.0 / 6.0 mm apart); EP 4.5 x 3.5 mm. TI land (bq25756.pdf p.81): 0.25 x 0.6 mm at 4.8 / 5.8 mm, EP 4.6 x 3.6. Pad-to-pad gap 0.2 mm vs TI 0.25 mm; EP-to-pad gap 0.4 mm. T | Use TI's land (0.25 x 0.6 at 4.8 / 5.8) and update the library copy to match the board copy's paste. |
| B2_charger-015 | NIT | B2_charger_run1 | All four open-drain status pins are no-connect. The Pi gets charger state only over I2C, which is dead whenever REGN is off (finding 005) and when the Pi is off. | A test pad on STAT1 and PG with a 100 k pull-up to REGN (PG may be pulled to up to 40 V, p.6). |
| B2_charger-004 | MINOR | B2_charger_run2 | The B-side low driven by U106 is 0.45 / 0.52 / 0.60 V (tca9517a.txt line 298, p.7). INA237 VIL max is 0.4 V (ina237.txt EC table line 310). PAC1954 0.8 V, ADS1115 0.3 VDD, Pi 0.8 V: those are fine [C14]. | none required if the bench test passes; otherwise put the charger on its own Pi bus or use a buffer without static offset. |
| B2_charger-005 | MINOR | B2_charger_run2 | With no Pi, EN_MPPT = 0 at POR (p.45) and VAC_DPM POR 4.2 V (p.40), so the input-regulation floor is the ACUV pin at VACUV_DPM: 8.87 / 8.96 / 9.05 V [C1]. The demand at the no-Pi ceiling is about 32.4 W [C2]. | accept (no-Pi is a recovery mode) or add the designer's own rejected option (a floor that rises with no Pi). |
| B2_charger-006 | MINOR | B2_charger_run2 | ACOV trip 52.45 V minimum on the reference spread alone, 52.34 V with 0.1 % resistors (designer 4d table); cold Voc design 52 V (FACTS F4): 0.34 to 0.45 V margin [C1]. ACOV release is 50 mV under 1.2 V on the pin (p.8), about 4 %  | accept, or ACOV at about 55 V if the TVS stand-off allows. |
| B2_charger-007 | MINOR | B2_charger_run2 | VAC, ACP, ACN, SW1, SW2 abs max 85 V (bq25756.txt p.6). The PV clamp on sheet 03 is 87.1 V at its rated pulse current. The designer records U101 at 102.5 % of abs max there and "inside its rating only below about 98 A (25 C) / 77  | accept in DECISIONS, or a lower-clamp TVS (which collides with ACOV, finding 006). |
| B2_charger-008 | MINOR | B2_charger_run2 | "When testing without a real battery, connect 2000 uF of capacitance across the input" of the load (bq25756evm_ug.txt line 405, p.9). This board has 138 uF on CHG_BAT [C8] and sits with no accepting pack at every dawn (before U105 | none until the bench test; if it rings, add bulk on CHG_BAT. |
| B2_charger-009 | MINOR | B2_charger_run2 | KICHG is specified at RICHG 10 k, 5 k, 3.33 k; KILIM at 5 k, 2.5 k, 1.67 k (bq25756.txt p.8, p.9). Netlist: RICHG 22.61 k / 8.44 k / 6.81 k, RILIM 7.15 k. | bench verify. |
| B2_charger-010 | MINOR | B2_charger_run2 | Ripple 3.46 A p-p (45 %) at 36 V typical, up to 6.17 A p-p (81 %) at 52 V with L -20 % and 212 kHz, against TI's 20 to 40 % (p.61) [C6]. | accept or 15 uH in the same body if one exists. |
| B2_charger-011 | MINOR | B2_charger_run2 | TLV7022 outputs are released (high impedance) by the POR until VCC has been above 1.6 V for 20 us, and while VCC ramps down (p.8, p.15, as quoted on sheet 09 note 6). With the 4.7 ms input filters the designer computes a 5 to 17 m | hold A1 / A2_CHG_EN low with a REGN-delayed open-drain (or RC on the U304 / U324 EN) so the paths cannot close before the comparators settle. |
| B2_charger-012 | MINOR | B2_charger_run2 | Four identical 2-pin JST GH headers on one edge take each other's leads (sheet 09 note 12, "RISKS sheet 09 round 2 item 3, owner"). | keyed or different-pitch headers per pack, or colour-coded and length-limited leads (designer uses tags). |
| B2_charger-013 | NIT | B2_charger_run2 | The designer's charger calc of record describes a different circuit from the netlist: section 2 R114 22.6 k alone (netlist 15.8 k + 6.81 k + R179 ladder); section 3 RILIM 2.87 k with 5 mohm (netlist 7.15 k, 2 mohm); section 5 TS o | regenerate the calc file from the netlist. |
| B2_charger-014 | NIT | B2_charger_run2 | C118 / C119 value field "25 V", C135 "10 V", spec field "50 V", MPN CC0603KRX7R9BB104 the same for all; L101 footprint name "SRP1265A-220M" on an -100M part; JP101 note "8.44 A / 0.8" and TP111 "3.03 A / 8.44 A" are old ceilings;  | correct the fields. |
| B2_charger-015 | NIT | B2_charger_run2 | INT, STAT1, STAT2, PG unconnected. | TP or LED on STAT1 / PG. |
| B2_charger-016 | NIT | B2_charger_run2 | CVAC minimum 1 uF (p.7); C113 is 1 uF nominal 100 V X7R 1206 at up to 52 V; LM74800 caps 0.1 uF nominal. DC-bias curves not on file (designer RISKS line 334 says the same for the LM74800 caps). | 2.2 uF 100 V for C113. |
| B3-003 | MINOR | B3_packs_docks_run1 | The wing pack is product 266 with PCM-LFP12.8V16A, "Overcurrent detection protection: 90~110A" (refs/datasheets/batteryspace_pcm_5175.pdf p.1). A reversed wing crowbar current is 49 to 188 A depending on loop resistance [C4]; belo | Closed by the B3-001 preferred fix (no crowbar). If the crowbar stays: SMDJ16A -> a 5 kW part with higher IFSM in the same SMC footprint is not available; use 7 |
| B3-004 | MINOR | B3_packs_docks_run1 | FACTS F2 gives the wing as "PR-CU-R567 84 Wh 6.6 Ah, 7 A protection, charge 1.32 A standard / 3.3 A max". The repo (batteryspace_266.md, 6 Dec, D-082) says the wing is BatterySpace product 266: 16 A rate, PCM over-current trip 90  | Owner to confirm product 266; update FACTS F2. |
| B3-005 | MINOR | B3_packs_docks_run1 | All four U502 channels take VBUS from SENSE+ (-1 variant), and every SENSE+ is CHG_BUS (NT301, NT321, NT401, NT431). No pack-node voltage reaches any ADC (U465 inputs: two NTCs, SL_IMON, PI_3V3). ARCHITECTURE_V7 rule ICHG_A_EN: "b | Closed by the B3-002 shunt move (SENSE+ on the pack side makes VBUS = pack voltage). Otherwise delete the "A pack voltages" branch from ARCHITECTURE_V7. |
| B3-006 | MINOR | B3_packs_docks_run1 | R501's footprint has Kelvin sense pads (pad 1 at 100.45, 33.58; pad 2 at 102.5, 33.58). R503 (IN-) is routed to R501's sense pad 2 (layout parse). R502 pad 1 (IN+) has a 0.4 mm F.Cu track that ends at (101.95, 26.56) on the BAT_BA | Route R502.1 with a 0.25 mm track directly to R501's inner sense pad 1 (100.45, 33.58), mirroring R503; no other BAT_BANK copper on that track. |
| B3-007 | MINOR | B3_packs_docks_run1 | SENSE pins connect straight to the shunt pads through net ties (no series R, no clamp). Abs max /SENSE+ - SENSE-/ 500 mV (pac195x p.5, txt 241) = 100 A in 5 mohm [C8]. A dock whose EN is already high when an empty wing (10 V) is p | 10 ohm 0402 in series with each of the 8 SENSE pins (ISENSE 6 uA max -> 60 uV, 12 mA error) and a BAT54S-class anti-parallel pair across each pair at the IC sid |
| B3-008 | MINOR | B3_packs_docks_run1 | Dead-bank hot plug of a full wing (13.4 V) into 19 to 51 uF through 40 to 160 mohm and 0.1 to 0.6 uH: 40 to 155 A peak for microseconds, I2t <= 0.09 % of the fuse, bank ring <= 20.8 V [C5]; with the bank held by the A packs (dV 0. | Bench-qualify, or document "swap wings only with the dish off" in FIELD_SERVICE.md (cuts the break current to Pi load only); correct load_inrush_v7 inputs. |
| B3-009 | MINOR | B3_packs_docks_run1 | The two A-pack headers are identical, the two dock power headers are identical, and the four NTC headers are identical GH 2-pin parts. | Use 3-pin GH (BM03B-GHS-TBT) for dock L NTC with pin 3 NC, or key by harness length and colour tags in HARNESS.md; firmware cross-check: a dock's NTC must chang |
| B3-010 | MINOR | B3_packs_docks_run1 | The dock EN default rests on one 2.7 k pull-down per dock. With a Pi pad pull-up of 37 to 100 k (ASSUMED; not in a Pi datasheet on file) EN is 91 to 236 mV, below V(ENF) min 0.30 V (lm7480-q1 p.5) [C12]. If R429 opens, EN follows  | Second pull-down at the LM74800 side: 100 k from P1_CHG_ENP / P2_CHG_ENP to GND (with R430 33.2 k the on-level from a 3.3 V GPIO is 2.48 V, still above 1.267 V) |
| B3-011 | NIT | B3_packs_docks_run1 | 14.6 V / VRWM 16.0 V = 91 % [C9]; the U105 OV trip lets CHG_BUS reach 15.98 to 17.01 V, under VBR min 17.8 V [C9]. Clamp 26.0 V at 115.4 A vs BTG7016A VS 28 V (93 %), TPS56837 VIN 32 V (81 %), LM74700 CATHODE 75 V, INA237 VBUS 85  | None required; record as a PLAN exception. |
| B3-007 | MINOR | B3_packs_docks_run2 | LM74800 recommended minimum 0.1 uF for CAP to A, VS to GND and A to GND (lm7480-q1.pdf p.4) and 100 nF CAP to VS and VS to GND (p.3); LM74700 0.1 uF minimum for CATHODE and VCAP to ANODE (lm74700-q1.pdf p.5). These positions use 0 | Replace the 50 V positions with 0.22 uF 50 V X7R 0603 GCJ188R71H224KA01D (C354388, already on the BOM as C309). Larger CAP slows turn-on only to 0.71 to 1.29 ms |
| B3-008 | MINOR | B3_packs_docks_run2 | Sheet 11 note 4 (OPEN): "A1_CHG_EN is released for 5 to 17 ms at each REGN start before U104 pulls it low; the LM74800 EN-to-gate time is not on file". It is on file: tEN(dly)_DGATE 98 / 175 / 270 us (lm7480-q1.pdf p.6) and TDRV_E | Add 1 uF 16 V X7R 0603 from A1_CHG_EN and from A2_CHG_EN to GND: with R177 / R178 100 k the line needs about 0.27 x 100 ms = 27 ms to reach 1.267 V from a 5 V R |
| B3-010 | MINOR | B3_packs_docks_run2 | Nothing limits current between BAT_BANK and VBAT_SYS (R501 1 mohm only). VBAT_SYS carries five 10 uF 50 V X7R 1206 standard-termination MLCCs CL31B106KBHNNNE (ALL.txt), while 0603 positions on the same rail use soft-termination GC | Use soft-termination 10 uF 50 V 1206 parts on VBAT_SYS (select and verify an MPN; B4 owns the parts). |
| B3-011 | MINOR | B3_packs_docks_run2 | Sheet 13 note 4: "SINGLE FAULT: R429 open lets that pull-up lift EN over V(UVLOR) while the Pi boots: the dock charges (up to 7.64 A) with no firmware and no NTC check". With the designer's 37 k / 3.465 V pad pull-up bound the lin | Replace R429 (and R459) by two 5.6 k 0603 in parallel: 0.244 V with both, 0.455 V with one open, both under V(UVLOR) 1.195 V min (out:L181-182); Pi load 1.18 mA |
| B3-012 | NIT | B3_packs_docks_run2 | Field text of TP308 "U302 EN: to GND = Q305 gate off" and TP309 "U303 EN: to GND = Q306 gate off" (sub-netlist PARTS), while the twins TP328 / TP329 / TP405 / TP406 / TP435 / TP436 read "gate drive off ONLY", with "body diode stil | Copy the A2 field text and caption to TP308 / TP309. |
| B3-013 | MINOR | B3_packs_docks_run2 | A wing NTC lead touching pack + (14.6 V) feeds 240 uA (Pi on) to 311 uA (Pi off) into PI_3V3 through R416 (out:L71-72) and, with the Pi off, drives AIN0 to about 2.57 V (designer, sheet 13 note 9) against ADS1115's VDD + 0.3 V abs | Accept and document (low priority). If fixed: feed R416 / R446 from PI_3V3 through a series Schottky (anode on PI_3V3) so the rail cannot be back-fed, and re-ru |
| B4-005 | MINOR | B4_pi_5v_run1 | Between the design load (5.56 A: Pi 5 A + AudioMoth TPS2553 limit 562 mA max [C04.0]) and the valley limit band (6.58 A min [C04.3], up to 9.8 A) nothing limits current. At 9.8 A each +5 V circuit carries 4.9 A = 140 % of the Micr | LM74910-Q1 circuit breaker at about 6.5 A (B4-003). Independently: IHLP4040DZER3R3M01 (3.3 uH row: 18.6 A Isat column, refs/datasheets/txt/ihlp4040dz-01.txt l.3 |
| B4-006 | MINOR | B4_pi_5v_run1 | INT-008 requires "Pi EEPROM/HAT+ config allows 5 A (PSU_MAX_CURRENT=5000 or HAT+ declaration), documented in BRINGUP.md"; SPEC.md l.83 says the same. out/PI_SOFTWARE.md l.14 sets only `usb_max_current_enable=1`; neither file conta | Add `PSU_MAX_CURRENT=5000` to the EEPROM list in PI_SOFTWARE.md section 1; add to BRINGUP.md: `vcgencmd get_config usb_max_current_enable` = 1 and `/proc/device |
| B4-007 | MINOR | B4_pi_5v_run1 | No-load Pi pin maximum is 5.245 V - 13 mV = 5.232 V [C09.4]. TPS56837 is Eco-mode; TI's 10 mA waveform shows about 50 mV p-p output ripple on the 2-cap EVM (TPS p.21 Fig.7-6, 100 mV/div, [curve]). The designer's 18 mV ceiling marg | None needed if B4-002 (a) is adopted (set point can drop by ~30 mV); otherwise measure and record. |
| B4-008 | MINOR | B4_pi_5v_run1 | C1013 = 0.1 uF 10 % X7R (CC0603KRX7R9BB104). LM74700 recommended operating conditions: VCAP to ANODE 0.1 uF minimum (LM p.5); 10 x Ciss = 60 nF with Ciss 6020 pF max (BSC p.4; LM p.17) [C08.1]. | C1013 = 0.22 uF 50 V X7R 0603. Gate-enable delay rises to 0.22 uF x 7.7 V / 162 uA + 0.11 ms = 10.6 ms worst (body diode carries the start-up current that long; |
| B4-009 | MINOR | B4_pi_5v_run1 | SCH16 note 6 states "Nothing else sits on +5V_PI." NET: +5V_PI also has U1401.1 (TPS2553 IN), C1401, C1402. | Correct note 6 to list U1401, C1401, C1402 on +5V_PI and state the AudioMoth back-feed case. |
| B4-010 | NIT | B4_pi_5v_run1 | LM p.17 advises 20 mV / I <= RDS(on) <= 50 mV / I, i.e. 4 to 10 mohm at 5 A; BSC014N04LS is 1.5 / 1.9 mohm (BSC p.4) [C08.4]. With the FET fully on, the fast reverse comparator (-17 to -2 mV, LM p.6) needs 1.3 to 11 A of reverse c | none required; reword PRT-006 to "ideal diode". |
| B5-007 | MINOR | B5_starlink_run1 | DEN steady-high at the device pin, referred to U1201 pin 1: VOH 2.9 V min (RP1 table, docs_raspberry-pi_gpio-on-raspberry-pi.txt l.595) - D1205 VF 0.24..0.32 V (bat54 p.2) - 25 uA x 4.7 k - IGND 7.4 mA x 47 ohm GND lift = 2.11..2. | If the bench shows DEN under 2.3 V at pin 3 vs pin 1: change R1202 from 4.7 k to 2.2 k (still limits DEN current to < 2 mA abs max at a 7 V clamp, p.9) or feed  |
| B5-008 | MINOR | B5_starlink_run1 | D1202 is reverse-biased by about 3.2 V on the ADC node. Its leakage is specified only at 25 C (2 uA max at 25 V, bat54 p.2); hot leakage is not on file. The node's source resistance is 1.06 k; scale 26.9 mV/A (out L82). | Firmware: read AIN2 with SL_SW_EN low and DEN low (IS = Z, p.57) before every start and subtract it as offset. |
| B5-009 | MINOR | B5_starlink_run1 | /FAULT is not connected (nc list). TPS2553 (not -1) is auto-retry (p.3 table); a sustained short on AM_VBUS cycles in current limit / thermal shutdown (135 C in limit, p.7). The AudioMoth's peak current is not on file (sheet 18 no | Route /FAULT to a free Pi GPIO with a 10 k pull-up to PI_3V3 (J1401.5 / J1001 has no free circuit, so otherwise: firmware drops AM_EN when the AudioMoth does no |
| B5-010 | MINOR | B5_starlink_run1 | J1201 posts are tin only (jst_vh p.3 per sheet note 12); ground truth 16.1 asks for gold (owner exception in RISKS). The lead's far end (barrel plug, length, wire colour) is "not specified" (HARNESS.md l.87); J1201 is keyed only a | Specify the lead in HARNESS.md (16 AWG, <= 0.5 m, named 5.5 / 2.5 plug with a current rating, centre +), add the "meter the barrel polarity" step to BRINGUP, an |
| B5-011 | MINOR | B5_starlink_run1 | There is no dish force-on; a plain IN high cannot start a dish with more than about 22 uF of input capacitance (out L59) and needs a 30 kHz CLS burst from the Pi. RISKS.md l.494 records "REL-009 not met for the dish, Gate 1 accept | One DECISIONS entry closing D-012 F9 for the dish (owner exception) so the records agree. |
| B5-012 | NIT | B5_starlink_run1 | If U1201's IS pin failed to VS during a 26 V bus surge, D1202 clamps AIN2 to 3.65-3.70 V, over the ADS1115 VDD + 0.3 V = 3.6 V (ads1115 txt l.186) (out L89). At 14.6 V the divider alone gives 3.16 V (out L88). Normal maxima: 2.79  | None needed; optionally R1212 1.30 k -> 1.21 k. |
| B5-013 | NIT | B5_starlink_run1 | The SL_OUT F.Cu fill narrows to 1.35 mm at x = 119.5 mm (filled-polygon scan); the designer's width table asks 1.4 mm for 6.7 A (trace_widths.md l.27). SL_IMON has no test pad (sheet 17 note 14: probe R1212 pin 1). | Widen the SL_OUT pour around J1201 pin 1 clearance to >= 1.6 mm; optional 1 mm pad on SL_IMON. |
| B7-004 | MINOR | B7_i2c_usb_ui_run1 | - Both lines are 0.15 mm on F.Cu over the In1 GND plane (zone fill check: GND under every sampled point). - Stackup: h 0.2104 mm, er 4.4, t 0.07 mm. - Closest edge gap is 1.13 mm. Single-ended Z0 ≈ 68 Ω; Zdiff ≈ 136 Ω (IPC-2141 ap | Reroute as a coupled pair, about w 0.25 / s 0.20 mm on F.Cu (≈ 90 Ω by IPC-2141 [C82]; confirm with the JLC impedance calculator for this stackup). Match to wit |
| B7-005 | MINOR | B7_i2c_usb_ui_run1 | `audit/raw/drc.json`: "Drilled hole too close to other hole (rule 'Copper jlc: hole to hole' min 0.5000 mm; actual 0.4501 mm)" and "… actual 0.4931 mm". There is also a silk overlap between U106 and C154. | Spread each via pair to at least 0.5 mm hole-to-hole (move one via by ≥ 0.06 mm), then rerun DRC. |
| B7-006 | MINOR | B7_i2c_usb_ui_run1 | - The PV0 button datasheet is not in refs. The LED VF values (2.8 V for B/G/W, 1.8 V for R/Y/O at 20 mA) come only from DECISIONS D-089d. - LED current would be 12.6-14.2 mA for red and 3.2-4.7 mA for white [C62-C65]. - With J1701 | Get the PV0 datasheet into refs. Size R1701 for the chosen colour. Use a 0805 (≥ 0.125 W) or a 1206 part so a short is survivable. |
| B7-007 | MINOR | B7_i2c_usb_ui_run1 | - Raspberry Pi documents only "a Normally Open momentary switch bridging the two pads" (`rpi5_docs_power_button.txt` l.31). No pad voltage or current is published. - The diodes have VRWM 5 V, leakage 100 nA max and Cd 35-45 pF (`p | Measure the J2 pads before order. If either pad exceeds 3.6 V or has an impedance above 100 kΩ, change the ESD part or add series R. Keep the routing as is othe |
| B7-008 | NIT | B7_i2c_usb_ui_run1 | U1401.4 is NC [netlist]. The open-drain fault output is optional (`tps2553.pdf` p.4). | Optional. Route /FAULT to a spare GPIO with a 10 k pull-up to PI_3V3, or accept. |
| B7-009 | NIT | B7_i2c_usb_ui_run1 | R1404 4.7 k with C1403 150 uF (+20 %) gives tau 0.85 s; AM_VBUS reaches 0.5 V after about 2.0 s [C60]. PI_SOFTWARE.md has no AudioMoth power-cycle timing. | Add a rule to PI_SOFTWARE.md: AM_EN low for at least 3 s. |
| B7-010 | NIT | B7_i2c_usb_ui_run1 | - I2C_A_SDA/SCL have no TP [C93-C94]; they are reachable only at J1001.2/3 (Micro-Fit) or the device pins. - CHG_SDA/SCL have no TP; they are reachable only at the R174/R175 0402 pads. - Other rails have TPs (TP1003, TP105, TP1401 | Add four TPs: I2C_A_SDA, I2C_A_SCL, CHG_SDA, CHG_SCL. |
| B7-011 | NIT | B7_i2c_usb_ui_run1 | - `state/calcs/charger_bq25756.md` l.217 has the REGN gate-drive budget over 1 W by up to 12 % (four FETs, 80 nC, 288 kHz, 52-53.45 V). - Table 6-1 (`bq25756.pdf` p.21-22): in buck mode only the buck HS and LS FETs switch, and the | Correct the calc and pass it to block B2 for closure. |
| L1_layout_power-004 | MINOR | L1_layout_power_run1 | buck input loop area through the smallest cap C112 (100 nF 0603) 43.2 mm2; through the 2.2 uF caps 56-81 mm2 (B-02 lines 44-61). Boost output loop C126 34.7 mm2, 10 uF caps 44-76 mm2 (B-03 lines 62-71). In1 GND under 97-99 % of ev | rotate Q101 so its source pins face Q102's drain tab (as Q103/Q104 mirrored pair), widen the strip to the full source-pin width. |
| L1_layout_power-005 | MINOR | L1_layout_power_run1 | DC solve at 7.4 A puts the ACN sense point 1.463 mV below the R101.2 pad (-9.9 % of the 14.8 mV shunt drop): the sense via at (193.61,55.45) is tied by a 0.3 mm F.Cu track to the Q101 drain feed at (192.21,55.45) as well as to R10 | cut the extra joins so each sense track leaves its shunt pad on the pad's inner edge only; or correct ICHG / IAC limits in the Pi's charger configuration by the |
| L1_layout_power-006 | MINOR | L1_layout_power_run1 | filtered ACP/ACN are not routed as a pair: median gap 1.1-1.6 mm, up to 7.02 mm, ACN changes to B.Cu where ACP is absent (E-02 lines 146-147); SRN runs 13.2 mm on B.Cu with no partner (E-03 line 149). Plan distance from ACP/ACN to | route ACP/ACN and SRP/SRN side by side on one layer over In1; move C116/C117/C131 to the pins or DNP them. |
| L1_layout_power-007 | MINOR | L1_layout_power_run1 | CHG_SW1 copper 137.4 mm2 (F.Cu 123.3, B.Cu 9.6); CHG_SW2 120.7 mm2 (C-01/C-02 lines 91-105). The nodes include the D103 cathode tab (22.7 mm2) and D104 pads, test-point strips and snubber pads (C-04 lines 110-117). Nets on lower l | if D103/D104 stay DNP, shrink their tabs to the minimum or remove the footprints; take TP102/TP103 off the long strip. |
| L1_layout_power-008 | MINOR | L1_layout_power_run1 | the solver puts 3.65 A, 3.04 A, 2.48 A and 2.54 A in one 0.3 mm via; segments > 1 A: CHG_LINK 5, VBAT_SYS 4, BAT_BANK from P1 10, GND charging 4 (paths_out lines 123, 390, 328 and the GND charging case at line 474 ff.). One 0.3 mm | add 3-4 vias beside each listed via, or move the transition into a pour region with a via field. |
| L1_layout_power-009 | MINOR | L1_layout_power_run1 | worst IPC-2221B margins: BAT_BANK from P1 0.42 (F.Cu 0.98 mm at (100.2,37.4)), from P2 0.54, CHG_LINK B.Cu 0.68 (0.80 mm carrying 6.74 A), VBAT_SYS 0.75 (F.Cu 2.19 mm, 1.20 W, R501.2 132 mV above U1001.8, local 10.9 K at (106.5,56 | widen where the pour narrows; not needed if L1-003 soak passes. |
| L1_layout_power-010 | MINOR | L1_layout_power_run1 | R110.1 is on CHG_BAT at R102.2 (E-05/E-06 lines 154-155). Between that point and pack A1: 64.8 mohm (JP101, two ideal-diode pairs, R317, fuse, copper) = 551 mV at 8.5 A, 259 mV at 4 A, 65 mV at 1 A (calcs C-13). TI: "Route the top | document the drop; if the full charge is short, raise VREG by the drop at termination current (65 mV at 1 A), not at 8.5 A. |
| L1_layout_power-011 | MINOR | L1_layout_power_run1 | PI_SW F.Cu effective width 0.42 mm at (31.4,131.0), between the VIN pad 8 and the BOOT parts; 9.8 A (TPS56837 valley-limit design current) gives margin 0.29, 200 mW, 10.7 K local (paths_out lines 392-400); at the 5 A Pi load margi | move R1006/C1011 off the SW copper side so the SW pour widens right at pin 6. |
| L1_layout_power-012 | MINOR | L1_layout_power_run1 | PGND pad 9: no via in the pad; nearest GND vias 0.99 mm and 1.33 mm away through the F.Cu pour (F-01 line 157, F-04 line 181). AGND pin 3 sits on the same F.Cu GND pour as PGND, nearest via 2.81 mm. TI: "Put at least two vias for  | add two vias inside or touching the PGND pad (POFV is in the order, D-097 a). |
| L1_layout_power-013 | MINOR | L1_layout_power_run1 | no thermal vias in the drain tabs of Q101, Q102, Q103, Q104, Q306, Q1001; Q305 has one (F-01 lines 161-167). Q104 is held on during buck-mode charging: 0.85 W (C-05 line 11), +35 K by a 650 mm2 2 oz RthJA proxy (C-10 line 42). | add 4-6 filled vias into each drain tab (POFV is already ordered) where the tab net allows (not SW nodes Q102/Q103 if the SW area must stay small). |
| L1_layout_power-014 | MINOR | L1_layout_power_run1 | no F.Cu or B.Cu GND copper reaches these pins; on In1 and In4 they join the plane through thermal-relief spokes of 3.23 mm total width per layer (J1201.1: 2.42 mm) (K-02 lines 240-259). The GND discharge case returns 6.3 A per lay | set the zone connection of these pads to solid (pad override), add F.Cu/B.Cu GND copper to the pins. |
| L1_layout_power-015 | MINOR | L1_layout_power_run1 | at its 6.7 A design current and 33 mohm (max at 150 C) the switch dissipates 1.48 W; with the datasheet's 34.8 K/W (2s2p with 35 um inner layers and a via array) the junction is 52 K over local air (C-10 line 47). The board's EP h | none in copper beyond the B.Cu VBAT_SYS pour already there; keep the OCT threshold at the 5 A need, not 6.7 A. |
| L1_layout_power-016 | NIT | L1_layout_power_run1 | the .kicad_pcb stack-up gives inner copper 0.0152 mm (A-02, A-03 lines 13-14); ORDER_NOTES and the brief quote 0.5 oz as 0.0175 mm. DECISIONS D-097 a records 0.0152. | state 0.5 oz = 15.2 um finished (JLC) in ORDER_NOTES. |
| L2-006 | MINOR | L2_dfm_mech_run1 | pads 1.50 mm on 1.02 mm holes: ring 0.24 mm. JLC-web: PTH annular ring, multilayer 2 oz: "0.254 mm or above". | pad 1.55 mm (ring 0.265) if the 3.0 mm pitch row clearance allows; otherwise ask JLC to confirm in writing before production. |
| L2-007 | MINOR | L2_dfm_mech_run1 | U106 different-net pad gap 0.150 mm (pads 2/3 CHG_SCL / CHG_SDA). JLC-web: 2 oz soldermask "Min. pad spacing: 0.20 mm (any color)"; SMD pad to pad clearance 0.15 mm. U101, U1201, U465, U501 gaps are 0.200 mm, exactly the 2 oz limi | none needed if JLC accepts; inspect U106 / U101 by AOI and X-ray (ask for it), then the I2C presence step of L2-009. |
| L2-008 | MINOR | L2_dfm_mech_run1 | these pads carry paste over 100 % of the pad (no reduction, no windows). U101 (72 %, = TI p.82) and U1201 (9.80 mm2, = Infineon Figure 56 p.80) follow their makers' stencils exactly. | get Infineon's PG-TDSON-8 footprint/stencil note; if it recommends windows, split pad 8 paste into 4 windows at about 70 %. |
| L2-010 | MINOR | L2_dfm_mech_run1 | the only dedicated GND test points are two flat 1.5 mm SMD pads (TP110, TP305). The 2-pad TPs have 1.3 mm holes with a GND pad but nothing fitted. There is no rail status LED anywhere (only the panel-button LED, through J1701). | solder a bare-wire loop into TP111.2 / TP1001.2 / TP1202.2 on every board at bring-up (no board change); rev B: two keystone-type GND loops near the charger and |
| L2-011 | MINOR | L2_dfm_mech_run1 | Keystone p.42 lists the 3557-2 as "LOW PROFILE MINI FUSE HOLDER For Littelfuse Low Profile Mini 897 series or equivalent", "Low insertion force", contacts tin-nickel plated brass; the fuse is the 0891 (58 V) series with "silver pl | buy the holders and fuses now (they are hand-fit parts), measure seated height and pull-out force; ship packs with fuses out; if retention is low, the lid clear |
| L2-012 | MINOR | L2_dfm_mech_run1 | routed board file dated 12 Dec 19:17. Against V19: outline identical (vertex offsets are the R 1.0 corner arcs), 8 holes 0.000 mm, 14 connector pin-1s 0.000-0.005 mm, nets identical. Six parts not in the V19 model (D403, D404, D43 | regenerate board_model from the routed PCB (6 layers, all 460 footprints with heights) and have the enclosure session re-run kitF against it before any print. |
| L2-013 | MINOR | L2_dfm_mech_run1 | HARNESS.md describes PV leads "from the MC4 bulkheads"; the enclosure now uses two glands with MC4 extension tails butt-spliced to 16 AWG Mini-Fit leads (BUILD_GUIDE_FLAT line 161). HARNESS.md says the panel button wiring is a GH  | one harness document, owned by the board session, updated to the kitF build. |
| L2-014 | NIT | L2_dfm_mech_run1 | no "+" / "-" or cavity marks beside the pack and dock headers; the four fuses are labelled "10A" but not with the pack they protect. | rev B silk: "+ 3 / - 1" at J301/J321, "+ 2 / - 1" at J401/J431, "A1", "A2", "R", "L" beside each fuse. |
| B9-006 | MINOR | B9_readability_run1 | Net PV_Q_D is labelled on the D203 cathode / R203 node, with a note saying "PV_Q_D = D203 K / R203 node, not Q201 drain". The name says "drain" and the note has to deny it. | Rename it to something like PV_TOFF_K. Delete the note. |
| B9-007 | MINOR | B9_readability_run1 | SL_VIN is U1201's OUT pins 8-14. The power tree reads "U1201 -> SL_VIN -> JP1201". A net called VIN that is a switch output misleads a cold reader. | Rename it to SL_SW_OUT or SL_OUT_PRE. |
| B9-008 | MINOR | B9_readability_run1 | The local comparator feedback node is CHG_TS_COLDF. Twin sheet 8 uses CHG_TS1_COLDF. The name nearly collides with the global CHG_TS_COLD on the same sheet. | Rename it to CHG_TS2_COLDF. |
| B9-009 | MINOR | B9_readability_run1 | Twin sheet 9 replaces sheet 8's single R120 226 k with R145 182 k + R154 44.2 k. Its mid node CHG_TS2_MID carries the note "NOT READ by anything since V6". The page shows a dead node. | Use the sheet 8 single resistor, or say in 5 words why the split exists. No version history on the face. |
| B9-010 | MINOR | B9_readability_run1 | The pack node is drawn twice: the top band (connector, fuse, discharge pair) and the bottom band (charge path output), joined only by a label. On sheet 11 that label (PK_A1) is global. On sheets 12-14 PK_A2, P1_PK and P2_PK are lo | Join the bands with a wire, or keep one label kind on all four sheets and say why sheet 11's is global (JP103) next to the label. |
| B9-011 | MINOR | B9_readability_run1 | The CHG_SW2 wire runs straight through both anode pins (1 and 2) of DNP D104 (FSV12100V 3-pin glyph). Junction dots sit on the pins, and the pin numbers overlap the glyph. D103 (sheet 5), D207 (sheet 3) and D107 (sheet 10) use the | Use a 2-pin Schottky symbol with stacked anode pins, or end the wires at the pins with one stub. |
| B9-012 | MINOR | B9_readability_run1 | The value text "39 uF 35 V polymer" of C128 runs over the lead wire of C138. | Space C128 and C138 further apart, or shorten the value field. |
| B9-013 | MINOR | B9_readability_run1 | The ESD diodes for the wing NTC connector J402 (D403/D404) and J432 (D433/D434) are not at the connector. They sit in the gap between the discharge pair and the charge path, joined by label. U406/U436's GND pin wire passes right n | Draw the ESD parts at the J402/J432 pins, inside the NTC front-end block (zone B-C, columns 6-7). Use upright GND symbols. |
| B9-014 | MINOR | B9_readability_run1 | The USB data path J1402 (from the Pi) to D1401 (USBLC6) to J1401 (to the AudioMoth) is drawn only as AM_DP/AM_DM label stubs on all three parts. D1401 has the same label on both sides of each line (pins 1/6, 3/4). A reader cannot  | Draw one left-to-right lane: J1402, then D1401 in line, then J1401, with wires. |
| B9-015 | MINOR | B9_readability_run1 | Two unrelated blocks share the sheet: the AudioMoth USB power switch (B14) and the panel button/LED ring (B17). | Either split them, or draw a titled box round each with its own IN/OUT line. |
| B9-016 | MINOR | B9_readability_run1 | The boost-side output caps that close the Q103/Q104 hot loop (C126 100 nF, C122-C125) are on sheet 6. Sheet 5 shows only the buck-side input ceramics. The power stage's two hot loops cannot be seen on one page. | Move C126 and C122-C125 to sheet 5 next to Q103/Q104, or mark them with a 1-line callout there. |
| B9-017 | MINOR | B9_readability_run1 | The legend says "Arrows: rail, highest running V / design A". But CHG_BAT shows 8.5 A (sheet 2 calls 8.5 A "typed", while the ICHG ceiling is 7.64 A), and +5V_PI shows 9.8 A (sheet 2: the U1001 valley limit; design 5 A). | Show design currents on the arrows (7.64 A, 5 A), or change the legend to "limit". |
| B9-018 | MINOR | B9_readability_run1 | The title block reads Rev A on all 18 sheets, but the dates vary: 2026-12-05 (sheets 1-2), 12-08 (six sheets), 12-09 (ten sheets). There is no revision history. "Reviewer:" is blank on sheets 1-14 and "open, signed at HUMAN GATE 2 | Use one release date and revision for the set, add a revision table on sheet 1, and make the reviewer field the same on every sheet. |
| B9-019 | MINOR | B9_readability_run1 | The block diagram shows power only. Pi control, I2C bus A and the enables are "not drawn here". | Add a thin control lane: Pi J1001 to the EN nets and the I2C monitors. It is the second thing a reader asks after power. |
| B9-020 | MINOR | B9_readability_run1 | A "FIRMWARE SETTINGS (not drawn: the Pi must use these)" block of register values (ADCRANGE, CURRENT_LSB, SHUNT_CAL, FSR) sits in the drawing area. | Move it to the firmware document. At most keep the I2C addresses at each IC, which are already shown. |
| B9-021 | NIT | B9_readability_run1 | The VBAT_SYS power symbol below JP104 points down, the ground convention. Everywhere else VBAT_SYS points up. | Use the upward power symbol. |
| B9-022 | NIT | B9_readability_run1 | VAC pins 32 and 33 are joined only through the CHG_VACP label, one stub from R182/D110 and one from R107. A 4-line note explains it. | Fine on purpose. Add a 2-word tag "one net" at the pins instead of the paragraph. |
| B9-023 | NIT | B9_readability_run1 | The Q105 / CHG_VABS path flows right to left (input on the right edge). The sheet notes this. | Acceptable. It goes away if B9-004 is fixed. |
| B9-024 | NIT | B9_readability_run1 | Reference designators sit detached from their symbols. The FET field blocks "Dc FET 1, DGATE (TI Q1) / NTMFS5C670NLT1G / C179626 / Q307" are right-aligned about 10 mm up and to the left, with the ref on the last line. On sheet 13  | Put the ref on the top line, next to the symbol. Show the LCSC code in the BOM, not on the drawing. |
| B9-025 | NIT | B9_readability_run1 | Notes use the same small type as the component fields. There is no visual hierarchy between a 1-line design rule and a 20-line fault analysis. | After B9-001, use a larger, bold PURPOSE / IN / OUT / NO-PI / PROTECTIONS header (as on sheets 17/18) and small type only for the value callouts. |

Round-2 minors (R2E-004..006, R2M-002/003/005..008) are in `audit/reviews/R2_electrical_run1.md` and `R2_mech_doc_run1.md`; they are merged in 4.1.

## 5. Coverage matrix (blocks x error classes)

C = COVERED, P = PARTIAL, B = BLIND, N/A = cannot occur. Built by critic round 1 (`audit/critic/2026-12-18_round1.md` section 3), updated with round 2. Bench tests for the remaining BLIND cells: section 12 and the critic report.

| Class | PV entry | Charger | Packs/docks/bank | Pi 5 V | Starlink + switched | I2C/USB/UI/rails | Layout power | DFM/mech/conn | Schematic readability |
|---|---|---|---|---|---|---|---|---|---|
| Wrong pinout | C: U101 unit A, Q201, D207 vs DS (B1 x2) | C: U101 full table (B2 x2) | C: LM74700/LM74800/PAC1954 tables; PAC1954 re-checked by me | C: TPS56837, LM74700, J1001 | C: BTG7016A, TPS2553 (TPS2553 re-checked by me) | C: TCA9517A, INA237, ADS1115 (TCA9517A re-checked) | P: power pins only | C: connector pin maps (L2) | N/A |
| Wrong footprint / package | P: Q201 land vs Infineon p.11 checked by me; polymer silk clipped | P: U101 EP paste checked; FET 100 % paste (L2-008) | P: WSON-12 RTN floating verified; land sizes not compared | C: VQFN-10 vs RPA0010A (B4) | P: U1201 EP checked; SS54 SMA not | P: VSSOP/SOT not compared to land patterns | P: pads used as polygons only | P: 3557-2 + 0891 fit unverified | N/A |
| Voltage domain mismatch | C: ACUV/ACOV, gate clamp | C: REGN 5 V vs 6 V pins | C: EN/UVLO levels | C: EN pin 6 V max | C: IN/DEN 3.3 V | P: B-side VOL vs VIL/VILC (I2C-002) | N/A | N/A | N/A |
| Abs-max violation | C: TVS clamp vs 85 V (PV-002) | C: SW, VAC | C: OUT pin (BAT-001), PAC sense | C: +5V_PI OV (PI-003) | C: SS54 Tj, IS | P: PESD5V0S1BL vs unknown J2 pad voltage | P: SW overshoot unprovable from layout | N/A | N/A |
| Missing pull-up/down | C: gate network | C: CE, I2C-A pull-ups | C: EN pull-downs | C: GPIO pull-downs | C: R1211, R1402 | C: bus A uses Pi 1.8 k | N/A | N/A | N/A |
| Wrong power-up default | C: Q201 off at 0 V | C: no-Pi 13.48 V / 2.21 A | P: A paths hardware-enabled in daylight | P: enables stay under threshold with the Pi pull-ups (R2E lead 1); bootloader drive NOT ON FILE | P: depends on GPIO12 at boot | C: U106 EN | N/A | N/A | N/A |
| Sequencing | C: hot plug, string current source | P: REGN vs Pi bus | P: hot-mate order (FIELD_SERVICE l.25-26) | P: start/stop window vs charger hold | P: CLS start, DEN hold | P: REGN edges vs traffic | N/A | N/A | N/A |
| Back-powering | C: night backfeed (EN_REV firmware) | C: EN_REV | C: LM74700 reverse block | P: Pi USB-C back-feed unchecked | C: TPS2553 reverse | C: R2E-006 (small, bled by R1404) | N/A | N/A | N/A |
| Current / thermal overload | C: Q201 fault (PV-001), F201 | C: Q101 (CHG-003) | C: J401 101 %, fuses | C: L1001, contacts | C: U1201 (SL-002), D1201 | C: R1701 short | P: copper solved; parts and box need a soak | P: terminal class (MECH-001) | N/A |
| Missing protection | C: no clearing device (PV-001, CRIT-001) | C: shorted Q101 (CHG-004) | C: reversed pack, live contacts | C: no OV cut | C: fuse coordination | P: USB ESD geometry | N/A | P: coating plan | N/A |
| Power budget overrun | P: no panel datasheet; polymer ripple 66 % / 55 % (R2E lead 2) | C: ICHG ceiling vs packs | C: discharge sharing | C: 5 A rail | P: dish lead unknown | C: REGN 70 mA, PI_3V3 | C: board losses 11.8 W | N/A | N/A |
| I2C address collision | N/A | C: 0x6B | C: 0x10, 0x40, 0x48 | N/A | N/A | C: map, no collision | N/A | N/A | N/A |
| Connector mirror | C: J201 cross-mate | N/A | P: order + + NTC NTC - - found in dome_cad, not palindromic (R2M-003, BAT-001) | C: J1001 rows (B4) | C: J1201 VH polarised | C: GH maps | N/A | P: E1/E3 table checks 0 degrees by function; not in the order pack (R2M-004) | N/A |
| Mechanical mismatch | **B: MC4 lead to J201 harness** | P: blocks press on component tops (R2M-007); thermal path not in calcs (R2M-008) | P: wing carrier, mirror bases | P: Pi-end retention clip missing | **B: dish lead / plug** | N/A | N/A | P: pre-crimped leads vs HARNESS | N/A |
| Missing test access | C: TP201-203 | C: TP101-118 | C: TP307/327/404/434 | C: TP1001-1005 | P: TP1201-1205 unused in BRINGUP | P: no I2C scan step | P: no Kelvin pads at R101/R102 | C: 58 TPs | N/A |

Bench tests for the BLIND cells:
1. **Pi 5 V / wrong power-up default:** scope the six enables at J1001 through cold boot, `reboot`, `halt`, POWER_OFF_ON_HALT 0 and 1. Pass: none above 0.8 V for more than 1 ms.
2. **I2C/USB / back-powering:** AM_EN low, AudioMoth attached, Pi enumerating its USB. Measure AM_VBUS and the current into U1401 OUT. Pass: under 0.3 V and under 100 uA.
3. **Packs / connector mirror:** mate each wing in both bays and both orientations against a 1 A-limited 13 V supply on the wing side, before any real pack. Measure polarity at TP404 / TP434. Pass: + on + in every allowed mating; the mechanics prevent the rest.
4. **PV / mechanical:** crimp the real MC4 bulkhead lead into the J201 harness as built. Measure mated drop at 7.5 A for 1 h and pull-test the splice. Pass: under 30 mV and no movement.
5. **Charger / mechanical:** close the lid with its gap-pad blocks. Measure the Q101-Q104 case temperatures at 7.5 A charge and 44 V in a 45 C chamber. Inspect the pads afterwards for mask damage or copper exposure.
6. **Starlink / mechanical:** measure the named dish lead + plug loop resistance. Run 60 W into the dish for 1 h, logging the plug temperature and the voltage at the barrel.

Remaining BLIND cells and their tests:
- PV mechanical (MC4 lead into J201): crimp the real lead and measure the mated drop at 7.5 A for 1 h.
- Starlink mechanical (dish lead and plug): name the cable, measure the loop resistance, run 60 W for 1 h.

## 6. ERC / DRC disposition

Source: `audit/raw/erc.json` and `audit/raw/drc.json`, from kicad-cli 10.0.7. The commands are in `audit/raw/COMMANDS.txt`.
- ERC: 0 errors, 1 warning.
- DRC (`--schematic-parity --all-track-errors --refill-zones`): 0 errors, 0 unconnected, 0 parity issues, 47 warnings.

Every row below is dispositioned. Nothing is waived, and no rule was changed.

| # | Type | Objects | Class | Reason / action |
|---|---|---|---|---|
| D1 | track_dangling | GND F.Cu stub 1.6 mm at (93.89, 50.70) | real, harmless | Delete it in rev B. |
| D2, D3 | isolated_copper | CHG_BUS F.Cu fill islands at (89.08, 26.54) and (91.10, 26.13) | real, harmless | Set the zone to remove islands and refill. |
| D4 to D12 | hole_to_hole (9) | Via pairs 0.415 to 0.499 mm apart, edge to edge, all on low-voltage signal nets (L2 table) | acceptable | The project rule is 0.5 mm; JLC's capability page gives 0.2 mm. |
| D13 | lib_footprint_mismatch | U101 TQFN-36 | acceptable | The board copy was edited for paste. 72 % paste, which equals TI's example stencil (bq25756.pdf p.82). |
| D14 | silk_overlap | F321 / F301 | cosmetic | The holder bodies are 0.8 mm apart. |
| D15 | silk_overlap | U106 / C154 | cosmetic, check | Confirm U106 pin 1 in JLC's placement preview. |
| D16 to D47 | silk_over_copper (32) | Outlines of the polymer caps C101 to C107 and C160 | cosmetic | The fab clips silk at the mask openings. Polarity comes from the CPL rotation; check it in JLC's preview. |
| E1 | pin_to_pin | U502 pin 15 on GND, #FLG1101 | false positive | Pin 15 defaults to GPIO input (pac195x.txt line 1101). The tie to GND is intended. This is the owner-known warning D-085.4. |

A clean DRC does NOT mean clean copper. DRC checks clearances, not current or thermal limits. Layout findings LAY-001, LAY-002, SL-002 and CHG-003 all pass DRC.

## 7. BQ25756 checklist

**SOURCE BLIND.** TI's own checklist page (E2E FAQ thread 1357460) returned an HTTP 403 captcha on both tries. The rows below are rebuilt from:
- bq25756.pdf section 7 (p.59 to 65), section 9 (p.71 to 72), the pin table (p.3 to 5) and the recommended operating conditions (p.7);
- the EVM guide and SLUAAT5.

They come from `audit/reviews/B2_charger_run1.md` 3.2 and were cross-checked by run 2.

| Row | Requirement | Design | Verdict |
|---|---|---|---|
| 1 | CVAC >= 1 uF at VAC (p.7) | C113 1 uF 100 V X7R 1206 + C114 100 nF | PASS on nominal. Effective capacitance at 36 to 52 V is UNVERIFIED: no DC-bias curve on file. |
| 2 | ACUV/ACOV divider referenced to pin 33 (p.4) | R107 from CHG_VACP | PASS (note 6 wording is stale: B1-011) |
| 3 | RAC_SNS 2 or 5 mohm (p.7, p.62) | R101 2 mohm | PASS |
| 4 | ACP/ACN 10 ohm + 470 nF differential + 100 nF common-mode (p.4, p.59) | R103/R104, C115, C116/C117 | PASS |
| 5 | RBAT_SNS 5 mohm (p.24) | R102 5 mohm | PASS |
| 6 | SRP/SRN filter (p.4) | R105/R106, C129 to C131 | PASS |
| 7 | Kelvin sense from the pad centres, pairs away from SW (p.72) | ACN is tied to the Q101 drain feed, so the input current reads about 10 % high; ACP feeds R182 | FAIL, MINOR (PV-003) |
| 8 | FB divider 0.1 % | R110/R111 0.1 % | PASS |
| 9 | Divider top at the regulation point (p.72) | Taken at CHG_BAT, 64.8 mohm before pack A1 (L1-010) | PARTIAL |
| 10 | ICHG pull-down, not floating (p.4) | R181 + ladder | PASS |
| 11 | RC on ICHG/ILIM when > 5 k (E2E 1451199, EVM) | ILIM yes; ICHG no | **FAIL, MAJOR (CHG-002)** |
| 12 | FSW resistor | R118 133 k | PASS |
| 13 | TS divider with the NTC on the pack (p.27; SLUAAT5 p.4) | Fixed divider, per-path comparators | DEVIATION, by design (D-050) |
| 14 | CE driven (p.4) | Strap via JP102 | PASS |
| 15 | NC pins left open | Open | PASS |
| 16 | REGN / DRV_SUP 4.7 uF, 10 ohm link (p.7) | C120, C121, R127 | PASS |
| 17 | BTST caps close to the IC (p.71) | 8.9 mm away | PARTIAL |
| 18 | L 2.2 to 15 uH, DCR window (p.60) | 10 uH, 13.2/16.5 mohm | PASS |
| 19 | Isat >= IL + dI/2 (eq. 11) | 11.49 vs 15.5 A | PASS. Ripple is 45 to 81 %, against TI's 20 to 40 % (B2r2-010, MINOR). |
| 20 | CIN, COUT >= 80 uF after derating (p.7) | 105 / 140 uF | PASS |
| 21 | Bulk on both sides of each shunt (p.61) | 4+4 / 2+2 polymers | PASS |
| 22 | CSW < 160/VIN nF (p.63) | 0.88 nF | PASS |
| 23 | FET losses / thermal (p.62 to 64) | BSC070N10LS5; Q101 Tj 118 to 156 C at 45 C ambient | **FAIL, MAJOR (CHG-003)** |
| 24 | Gate drive >= 20 mil, short (p.71) | 19 to 25 mm, 0.2 to 0.5 mm, 2 vias each | **FAIL, MAJOR (LAY-002)** |
| 25 | Hot loops tight, same side (p.71) | Buck input 43 mm2 through C112; In1 GND under 97 to 99 % | PASS, marginal (L1-004) |
| 26 | Thermal pad: vias to GND, filled (p.82) | 16 vias, 72 % paste, POFV | PASS |
| 27 | Programming resistors with short ground (p.72) | 4.1 to 5.6 mm | PARTIAL |
| 28 | I2C pull-ups (p.3) | 10 k to REGN | PASS, but see I2C-001 |
| 29 | Snubber placeholders (EVM) | DNP footprints | PASS |
| 30 | LiFePO4 registers VRECHG / VBAT_LOWV (SLUAAT5 p.3) | Written by firmware only; the PORs stay with no Pi | PARTIAL |
| 31 | System load parallel to the battery for MPPT (p.30) | Loads are on VBAT_SYS behind the packs | INFO |

## 8. Power budget

Sources:
- FACTS F9 (ARCHITECTURE_V7)
- `audit/tools/calcs_L1_layout_power_out.txt` [C-05 to C-09]
- `audit/reviews/B4_pi_5v_run1.md` section 3
- `audit/reviews/B7_i2c_usb_ui_run1.md` section 2
- `state/calcs/standing_v7.md`
- the Starlink Mini spec sheet (`audit/datasheets/starlink_mini_spec_sheet.txt` p.3)

### 8.1 Loads

| Load | Rail | Typical | Worst / limit | Basis |
|---|---|---|---|---|
| Raspberry Pi 5 + NVMe + USB | +5V_PI | NOT ON FILE (3 A assumed by L1) | 5.0 A (Pi PSU rating) | rpi5_product_brief l.90 |
| AudioMoth | AM_VBUS from +5V_PI | NOT ON FILE | 0.448 to 0.562 A (U1401 limit) | tps2553 Eq.1 |
| +5V_PI buck output | from VBAT_SYS | | 5.56 A design; 6.58 to 9.8 A valley limit | B4-005 |
| Starlink Mini | SL_OUT from VBAT_SYS | 25 to 40 W (1.95 to 3.12 A at 12.8 V) | 60 W = 5.0 A at 12.0 V; more below 12 V, which is outside the dish's spec | Starlink spec sheet p.3; starlink_direct.md |
| PI_3V3 loads (U106 B side, U465, U501, U502, LED, NTC feeds) | PI_3V3 from the Pi | 21.1 mA | 41.7 mA (J1701.1 shorted) | B7 C36/C37 |
| CHG_REGN loads (gate drive, comparators, U106 A side, pull-ups) | REGN LDO | 4.0 mA static + 12.7 mA gate | 29.4 mA vs 70 mA limit; LDO 0.81 W vs TI 1 W | B7 C48 to C52 |

### 8.2 Bank and standby

| Item | Typical | Worst | Basis |
|---|---|---|---|
| Bank current, all loads | 5.5 A | 12.6 A (design) | FACTS F9 |
| Bank standby, Pi off, PV dark | 837 uA | 1332 uA (datasheet maximums) | standing_v7.md. PWR-010 is met on the typical figure only (D-083.4, owner accepts typical). |

### 8.3 Board dissipation

| Item | Typical | Worst | Basis |
|---|---|---|---|
| Board loss, noon | | 11.8 W (charger stage 5.30 W + charge path 4.68 W + Pi + dish) | L1 C-05, C-06, C-09 |
| Board loss, night | 1.5 W | 9.7 W (12.6 A from one pack) | L1 C-07, C-08 |
| Board mean rise over box air | 6 K | 27 to 45 K (h 10 to 6 W/m2K, ASSUMED) | L1 C-09. The box air temperature is NOT ON FILE. |

### 8.4 Margin verdict

- The 5 V rail and REGN are in budget.
- The bank-side copper and connectors run at 101 to 126 % in the 12.6 A single-pack case (BAT-002, LAY-001). The 10 A pack fuse, not the copper, sets the sustained ceiling at about 10 to 11 A.
- The thermal budget of the sealed box is UNKNOWN. This is CHG-003, and it needs the closed-box soak test.

## 9. Open questions for the owner

These were not asked during the run; the audit took the conservative choice for each (see `audit/DECISIONS_LOG.md`). Only Adi can settle them:

1. **PV-001.** Fix in copper (P-01 option A: a disconnect on PV- at J201.1), or accept R-021 in writing with "no isolator, no clearing device, branches a, b and c"?
2. **BAT-001.** Can the dock pin map become palindromic (+ - NTC NTC - +) in the carrier? Is the map in `dock_carrier.json` final? It is marked "proposal" and is not committed.
3. **Has the 12 Dec fab pack been ordered?** Nothing in the repo says so. If it has, every copper item in PATCHES becomes rev B, and the no-copper items still apply.
4. **Harness terminals (MECH-001).** HCS-terminated leads, or the bought 215341 standard leads? The BOM and HARNESS.md disagree.
5. **Dish earthing (PV-001 branch c).** Will the Starlink mount or mast be earthed, and is the dish DC minus bonded to it?
6. **Facts this audit's prompt gave that the repo contradicts.** The repo was used in each case (A-03):
   - F1: pack A is 2 x LF-H 57.6 Wh, not CU-K157 84 Wh.
   - F2: the wings are BatterySpace 266, not PR-CU-R567 or 57.6 Wh B packs.
   - F3: there is no Witty Pi.
   - F5: the Starlink runs direct, with no boost.
   - F6: there are no relays.
   - F7: there is no env-sensor port.
   - F12: 6 layers, not 4. L1 justifies them: 96 unmergeable overlaps on 4 layers.
   If any prompt fact is the newer intent, the design is out of date.
7. **Missing data that only the owner can get:**
   - the panel datasheet (Voc, Isc) and coldest site temperature;
   - the LF-H pack datasheet (PCM over-current and under-voltage levels);
   - the Starlink Mini lead and plug.

## 10. Decisions log summary

Full log: `audit/DECISIONS_LOG.md`.

- **A-01:** the audit target is `~/dome-a-pcb` at HEAD e4f14ca. Outputs go in `~/dome-a-pcb/audit/`. The old Nov 3 LT8491 audit in `dome_a_board/audit/` was left alone.
- **A-02:** no git commit. The prompt forbids commits to shared branches; the audit files are left untracked for the owner.
- **A-03:** the prompt's system facts were reconciled with the repo (FACTS.md). The repo wins where it is newer and owner-approved; conflicts are listed in the open questions.
- **A-04:** datasheets are cited from the PDF and txt layers directly, with no separate extraction pass.
- **A-05:** two runs for the three highest-risk blocks (PV entry, charger, packs/docks), one run for the rest, one critic, at most three rounds. This follows the owner's recorded "no endless audit loops" rule instead of the prompt's 3 runs x 5 rounds.
- **A-06:** reviewers parsed the board with Python. Only one kicad-cli pass was run, because of the Mac's 8 GB memory.
- **A-07:** reviewers did not read the designer's critic reports (`state/CRITIC/`), so they stayed independent. The critic may use those reports only as a source of leads.
- **A-08:** owner-accepted risks keep their severity in this report, tagged with the decision ID. An acceptance is a decision, not a fix.
- **A-09:** FACTS F2 was corrected. The wing pack is BatterySpace 266 (16 A PCM, 6.6 A max charge), not PR-CU-R567. Both B3 runs flagged the error.
- **A-10:** the critic's round-1 verdicts were adopted:
  - SL-001 goes from BLOCKER to MAJOR.
  - Five findings go to MINOR.
  - SL-005 is rejected.
  - BAT-001 is split by port type.
- **A-11:** round 2 covered the critic's 12 leads with two reviewers. Leads 3 (LF-H data) and 8 (dish lead) cannot be settled from files and are left UNKNOWN.
- **A-12:** the loop stopped after round 3. Round 3 found no new BLOCKER or MAJOR root cause: every round-2 finding joined an existing one, and A-05 caps the audit at 3 rounds. The prompt's "two clean rounds" rule was met for one round only. The cap follows the owner's recorded "no endless audit loops" rule.

## 11. Bench bring-up plan (for a first-timer)

Rules for the whole plan:
- One board, one step at a time, with a current-limited bench supply. Stop at the first step that fails.
- Never connect a real pack, the Pi, the dish or a PV string until the step for it says so.
- Connector names and cavities come from `out/HARNESS.md`. Go by the cavity numbers moulded on the housings. The board silkscreen has no + / - marks (L2-014).

Tools:
- a 0 to 60 V / 10 A bench supply with a current limit
- a DMM
- a 2-channel scope
- an electronic load (5 to 10 A)
- a thermocouple meter
- a USB-I2C adapter or a spare Pi with `i2cdetect`
- an insulated mat
- safety glasses: the polymers and the TVS can fail open-air

### Step 0. Unpowered checks

1. Inspect under a loupe.
   - Polymer cap polarity: C101 to C107, C160, C127/C128/C137/C138.
   - Pin 1 of U101, U106, U1001, U1201, U502.
   - Fuse holders seated.
2. Measure resistance to GND.
   - Nets: VBAT_SYS, BAT_BANK, CHG_BUS, CHG_VIN, PV_POS, +5V_PI, PI_3V3, CHG_REGN.
   - Each must be well above 100 ohm, apart from the expected loads. A few ohms means a short: stop.
3. Run the existing unpowered checks in `out/BRINGUP.md`:
   - ICHG pin resistance
   - each ICHG FET pair (TP119/TP120/TP121)
   - ICHG enable pull-downs

### Step 1. Bank side, no Pi, no dish

1. Set the bench supply to 12.8 V, 0.5 A limit. Connect it in place of pack A1 at J301, per the HARNESS cavity map (+ and - only).
2. Expect: a few mA, then nothing else.
   - VBAT_SYS should sit at about 12.8 V minus one ideal-diode drop.
   - The Pi buck must stay OFF: its enable threshold is 11.59 to 12.94 V rising (B4).
3. Raise the supply to 13.2 V. The Pi buck should start.
   - +5V_PI at TP1001/TP1002: 5.07 to 5.25 V with no load.
   - PG at TP1004 high.
4. Lower the supply slowly. Log the voltage at which +5V_PI turns off. Expect 9.36 to 10.83 V (PI-001).
5. Repeat steps 1 to 4 with the supply at J321 (A2). Then repeat them at J401 and J431 with a wing NTC fitted (dock R / L).
   - The bank must come up from each port.
   - A port's own charge path must stay off: its *_CHG_EN line is low with no Pi.
6. Reverse polarity: **do NOT test it on this board**. BAT-001 says it damages the LM74800, so test it only on a sacrificial board, if at all.

### Step 2. The Pi 5 V rail under load (no Pi yet)

1. Supply at 12.8 V with a 6 A limit. Put the e-load on the Pi end of the J1001 harness, between the 5 V and GND cavities, per HARNESS.md.
2. Step the load 0, 1, 3 and 5 A.
   - At each step log: the 5 V at the harness Pi end, the bank current, and the U1001 / L1001 temperatures.
   - Pass: at least 4.9 V at 5 A at the harness end (PI-002). If it reads 4.88 V, the design worst case has come true; record it.
3. Run a 0 to 4 A load step and scope the dip at the harness end.
4. Only then connect a Pi 5. Boot it and run `vcgencmd get_throttled`; the result must be 0x0.
   - Run `i2cdetect -y 1`. Expect 0x10 (PAC1954), 0x40 (INA237) and 0x48 (ADS1115). 0x6B (BQ25756) appears only once REGN is up.

### Step 3. AudioMoth and Starlink switches (Pi running)

1. AudioMoth: set AM_EN high and check AM_VBUS at TP1401.
   - Short AM_VBUS through a 1 ohm resistor. The current must fold back to 0.45 to 0.56 A, and U1401 must cycle without heating the board.
2. Starlink with an e-load first, never the dish first.
   - Load SL_OUT at 2, 5 and 6.7 A. Log the U1201 case temperature over 30 min at 5 A (SL-002).
   - Read SL_IMON on ADS1115 AIN2 and compare it with the e-load current.
3. Start the dish with the Pi's CLS burst (B5-011). Log the bank voltage and the dish current.
   - Step the bench supply down (SL-001) and log where the dish drops out.

### Step 4. Charger, PV simulator (most dangerous step)

1. Run the U105 barrier test from BRINGUP.md first, before any PV.
2. Set up the PV simulator, or a bench supply with a 2 ohm series resistor, at 36 V with a 3 A limit, on J201 per the HARNESS map. The bank side must be on a bench supply sinking load, or a real A pack through its fuse.
3. With no Pi, the charger must start on its own and hold at 2.12 to 2.30 A (the no-Pi ceiling).
   - Log REGN at TP105, CHG_VIN at TP101 and the battery current.
4. Raise the input to 44 V and 6 A. With the Pi, set ICHG per PI_SOFTWARE.
   - Scope SW1/SW2 and the Q102 VGS at full load (LAY-002).
   - Log the temperatures of Q101 and L101 over 30 min (CHG-003).
5. Raise the input to 53.0 V. ACOV must trip at 52.34 to 53.52 V (B2r1-010).
6. Pull PV while charging. CHG_BUS must not back-feed PV_POS.

### Step 5. Closed-box soak

Run the soak in section 12, item 1, before any field use.

## 12. What a human must still check

These are things no file in the repo can settle. Each needs a person, a part in hand or a bench:

1. **Closed-box thermal soak (CHG-003, SL-002, LAY-001, BAT-002).**
   - Conditions: assembled board in the sealed v2 enclosure, 45 C ambient, PV simulator at Vmp with the charger at 7.5 A, and at the same time Pi 5 A and dish 5 A, for 2 h.
   - Thermocouples on: Q101, Q104, U1201, D1201, F301/F431 and their necks, J401, R501, L101 and the box air.
   - Pass: every part under its derated limit, and board copper under 65 C.
2. **Starlink Mini below 12 V (SL-001).**
   - Feed a real dish from a bench supply. Step the voltage down from 12.8 V while it is online.
   - Record its current, and the voltage at which it reboots or stops.
   - This sets the firmware cut level. No document gives it.
3. **The Pi 5 header voltage under real load (PI-002).**
   - Use the real harness, Pi 5, NVMe and USB loads.
   - Scope the header 5 V during boot and stress. Log `vcgencmd get_throttled`.
4. **Pi-end harness (PI-004, MECH-001).**
   - Confirm the Pi-end housing is keyed or clipped as D-084f says.
   - Confirm the series of the pre-crimped Molex 215341 leads (HCS or standard 5556). Their current rating depends on it.
5. **Wing PCM undervoltage behaviour (PI-001).**
   - Discharge a real product-266 wing through the board at the Pi + dish load and log the voltage.
   - Pass: the Pi shuts down cleanly before the wing PCM opens.
6. **TI's own BQ25756 checklist (section 7).** It could not be fetched. Download it in a browser and compare it with section 7.
7. **Surge level of the site (PV-002).** Not on file. Only the owner can say if 98 A at 25 C, 10/1000 us, is enough.
8. **PV string data (B1-007, B2r1-010).** Every PV margin rests on an ASSUMED 52 V cold Voc. Read the real panel datasheet and the coldest site temperature.
9. **LF-H A-pack datasheet (BAT-002).** Its "7 A protection" is a record, not a datasheet. Confirm its OC and UV levels.
10. **Hot leakage of D1201 SS54 from the JLC lot (SL-004).** Use the hot-plate test already in BRINGUP.md.
11. **USB ESD (USB-001).** Look at D1401 routing in the KiCad 3D/2D view. If the clamp is on a stub, accept or re-route it.
12. **JLC DFM preview.** Check the polymer polarity, U106 pin 1 and the U101 paste.

---
Audit files: `audit/raw/` (deterministic), `audit/blocks/` (sub-netlists), `audit/reviews/` (14 reviews), `audit/critic/` (rounds 1 and 3), `audit/merged/`, `audit/tools/` (every calc script and stored output), `audit/FACTS.md`, `audit/DECISIONS_LOG.md`, `audit/PROGRESS.md`, `audit/PATCHES.md`.
