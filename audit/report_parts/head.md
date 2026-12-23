# Dome A core board: harsh audit report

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
