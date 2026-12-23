**Verdict: NOT FIT for schematic capture of the solar path. Findings: 2 CRITICAL (BLOCKER), 4 HIGH, 7 MEDIUM, 5 LOW.**

# Solar input and charging energy path: independent audit (4 Dec 2026, before the floorplan handoff)

Scope: PV lead to the pack nodes. J201, F201, D201/D204, Q201 and its gate network, the BQ25756 stage (U101, Q101 to Q104, L101, R101/R102, the input and output capacitors, the ACUV/ACOV/ICHG/ILIM resistors), the OV barrier U105/Q108/Q109, the ICHG pin switching (D-047), the PV-side placement in floorplan V17 and round 30 (in progress), and the energy claims.
Inputs: artifacts only. I did not edit the design.
Severity names: C = BLOCKER, H = HIGH, M = MEDIUM, L = LOW.
Placement state: re-read at 10:57. `layout_V17_D89.75.json` (03:22) is still the stored layout. `out/tmp/r30_check.txt` (10:51) is round 30, which is still running. `modules/b02_pv_v8.json` was rebuilt at 08:37 and is the version I read.

---

## Findings

### C1 (BLOCKER): The surge design covers line-to-line only. Nothing on the board limits a common-mode surge between the PV conductors and board GND, and the arrester that exception 19 counts on has no earth.
- **Evidence.**
  - `calcs/pv_spd_candidates.md` §3 states: "the board rides with the cable and has no earth, so D201 does not see common mode at all". No calc tests this.
  - Board GND leaves the box on other conductors: the Starlink cable (J1201), the AudioMoth lead (J1401/J1402, 80 mm lead per r30_check `leads`), the dock contacts on the wings (J401/J431) and the panel button (J1701). In a tree-mounted station the AudioMoth or dish cable can sit at a different potential from the PV cable during a lightning-induced event.
  - Between PV_NEG and GND there is only Q201 (`intent/B02_pv_input.yaml` nets PV_NEG / GND). It is rated V(BR)DSS 100 V min and EAS 55 mJ (`refs/datasheets/txt/bsc070n10ls5.txt` lines 93, 141). There is no clamp from PV_NEG to GND or from PV_POS to GND.
  - The input capacitors C101 to C107 return to GND, not to PV_NEG (`B01_charger.yaml` GND pin list).
  - At night Q201 is off. A positive common-mode event then reaches VAC versus PGND through Q201 avalanche (about 100 V or more). That is over the 85 V absolute maximum on VAC/ACP/ACN (`bq25756.txt` p.6).
  - A negative common-mode event pulls PV_POS below GND through the Q102/Q101 body diodes. That is under the -0.3 V absolute minimum on VAC (p.6).
  - PLAN exception 19 (`PLAN.md:62`) and D-055 assign common mode to the Bourns 1440-PV-48-D, which "needs an earth at the box, which is not on file". `RISKS.md` R-016 says the same.
- **Why it matters.** A 20 to 80 m cable strung through trees picks up common-mode surge more than any other kind. With no earth the arrester does nothing. With an earth but no bonding plan, its 0.5 to 0.6 kV residual to PE (`pv_spd_candidates.md` table) appears between the PV lines and whatever else references the board. The BQ25756 is a single point of failure, and the project allows no second spin.
- **What would settle it.**
  1. A written earthing and bonding scheme for the whole box: which conductors are bonded where, the arrester PE, the dish, the AudioMoth lead. This is an owner decision, and the calc must show where common-mode current flows on the board.
  2. Add footprints now, so the schematic can carry them: a clamp across Q201 drain to source (for example a unidirectional 5.0SMDJ54A, cathode on PV_NEG: stand-off 54 V above the 52 V reversed string, clamp 87.1 V under Q201's 100 V; Brightking table row, `5.0smdj_brightking.txt:161`), and a footprint for a bond or GDT from GND to an earth terminal near J201.
  3. Rewrite exception 19 to state the common-mode residual plainly.

### C2 (BLOCKER): No overcurrent device can ever open on a PV-sourced fault, and the PV nets still carry standard-termination MLCCs. A cracked capacitor becomes a heater fed by up to the string's power, all day, for months.
- **Evidence.**
  - F201 is rated 10 A. The string Isc is 6 A. The F201 note says "A 10 A fuse is never opened by the 6 A string itself" (`B02_pv_input.yaml` F201).
  - C108 to C111 are HMK325C7475KN-TE, 4.7 µF 100 V X7S 1210, standard termination, directly on CHG_VIN.
  - C112, C114, C116 and C117 are 0603 parts on PV-voltage nets (`B01_charger.yaml`).
  - The rule checker flags this group: `FAIL R26 ... soft termination OPEN for 4.7 uF 100 V X7S 1210: C108, C109, C110, C111, C1209`. I re-ran it and got the same output.
  - PLAN exception 9 (`PLAN.md:52`) lists only the VBAT_SYS, charge-pump and charger-output ceramics. Exception 18 claims every open rule finding "is an item of this list". For C108 to C111 that is not true.
  - The project's own source says a flex crack "can become a short, 'heating or ignition'" (`datasheets/mlcc_soft_termination.md:7`). On that basis it treated the battery nets as CRITICAL (D-053).
  - Board strain at C108 is 340 µε at the worst case and 491 µε at the 85 N fixed load, under lid pads that press the charger FETs 7.5 mm away (`calcs/board_flex_v17.md:17-18`).
- **Why it matters.**
  - A resistive short on PV_POS or CHG_VIN takes V × I up to the string's maximum-power point (about 198 W, `pv_config.md` §1). No fuse opens and nothing switches off.
  - The same applies to a TVS that fails partly short, and to a polymer that fails resistive. That last case is already noted for the output side in `charge_ovp_barrier.md` §4: "36 W at 1 ohm".
  - The box is sealed and holds LiFePO4 packs.
- **What would settle it.**
  - Fit soft or open-mode parts on every PV-voltage ceramic. The netlist already carries GCJ32DR72A225KA01L (2.2 µF 100 V X7R 1210, soft) as C136. Eight of those could replace the four X7S parts, subject to a stock check and a DC-bias capacitance check against the 80 µF minimum (`bq25756.txt` p.7). Consigning GCJ32DC72A475KE01L (18 at JLC) is the other route.
  - Add a PV-side fault plan: a thermal fuse or PTC is not usable at 6 A continuous without a calc, so at minimum write the failure mode, with the PV power figure, into RISKS and exception 9.

### H1: VAC_DPM = 24 V, the 15 V hardware floor and the cable drop together throw away all harvest when one panel is shaded. The project's own calcs call that "the normal case under canopy".
- **Evidence.**
  - The firmware init sets `REG0x08 VAC_DPM = 24.0 V` (`ARCHITECTURE_V7.md:54`, `PLAN.md:33`).
  - Datasheet: VAC_DPM is "the lower search window for Full Panel Sweep", and the device regulates VAC to "the higher of VAC_DPM register or VACUV_DPM pin voltage" (`bq25756.txt` lines 2603-2606, 1346-1347; VACUV_DPM 1.198/1.21/1.222 V, line 629). That gives a hardware floor of 14.81 to 15.11 V (`charger_bq25756.md` §4b).
  - With one panel bypassed, the lit panel's Vmp is 14.0 to 15.8 V when hot (`pv_config.md` table §1, ASSUMED). Subtract the bypass-diode drop (not on file) and the cable drop at Imp: 0.79 V at 20 m, 3.17 V at 80 m (`pv_cable.md:11-14`). The box then sees about 10 to 15 V.
  - Result: at 80 m that is below ACUV (13.54 V), so the charger stops. At any length it is below the 24 V firmware floor, so the sweep never reaches the lit panel's peak.
  - `charger_bq25756.md:82` and `:98` chose the 15 V floor "so the charger keeps working when one panel is fully shaded", and `pv_config.md` §9 says "lit panel's power kept". The 24 V register and the cable drop undo both.
- **Why it matters.** The panels hang in trees. A daily shadow across one panel then gives zero harvest instead of about half, and the 589 Wh/day budget (exception 15) has only +40 to +57 Wh of margin.
- **What would settle it.**
  1. Firmware: VAC_DPM no higher than the hardware floor. Note that the "bad VAC_MPP" worry in `ARCHITECTURE_V7.md:54` does not apply, because the sweep picks the voltage giving maximum current.
  2. Hardware: re-derive ACUV for one bypassed panel at 80 m. Example only, re-run the calc: R107 1 M, R108 ≈ 86.6 k, R3 ≈ 25.2 k puts ACUV near 11 V and keeps ACOV near 53 V, using VREF_ACUV 1.1 V and VREF_ACOV 1.2 V (`bq25756.txt:459, 471`).
  3. Bench: run the EVM from a panel with one module covered, at the real cable length.

### H2: The energy budget silently depends on both docks being present, inside 0 to 45 °C and taking at least 0.30 A. Otherwise the D-047 hardware ceiling cuts harvest to about half, and `energy_v6.md` still reports a ceiling that no longer exists.
- **Evidence.**
  - Pin ceiling (`calcs/ichg_hw_ceiling.md:13-15`): with no dock line high, 2.10 / 2.21 / 2.32 A; with one, 4.53 to 5.00 A; with both, 6.95 to 7.68 A. It is a cap on the TOTAL output, A packs and loads included (`bq25756.txt` p.24, quoted there).
  - `energy_v6.md:5,38,42-49` (written before D-047) still claims "6.00 A, A pair alone ... 641 Wh/day".
  - I re-ran the same half-sine model (200 W × 0.85 × 0.95, 12 h, clipped at ceiling × 13.5 V). At 4.0 PSH: both docks 646 Wh, docks only 629 Wh, one dock line 573 Wh, no dock line 317 Wh. At 3.0 PSH: 485, 485, 485, 303 Wh. Budget: 589 Wh/day (`PLAN.md:58`).
  - Dock lines drop whenever a dock is absent, out of window, full (path under 0.30 A, `ARCHITECTURE_V7.md:65`) or the Pi is not awake.
  - In the modelled hot box the A paths are hardware-blocked most of the day (`pack_temp_energy.md:14-17`). In the no-Pi or Pi-hung state the docks are blocked too, so harvest is zero while the loads drain the bank in full sun.
- **Why it matters.** The owner's instruction (D-044) was "charge properly". With the docks off the wings, or hot in the sun on the dish's back (their temperature is not on file, `pack_temp_energy.md:34`), the station gets about 30 W of charger output. The two LF-H packs then share 2.2 A, below one pack's 2.25 A standard rate.
- **What would settle it.**
  - Re-run `energy_v6.py` with the D-047 ceiling per dock state.
  - Get an owner decision on whether the "A pair alone" state must meet the budget. If it must, the ceiling switch needs an A-path term: an ICHG leg switched by A1_CHG_EN / A2_CHG_EN, bounded by D-044's 90 % rule per pack.
  - Fix the stale lines in `energy_v6.md` and PLAN exception 15.

### H3: The floorplan's PV clearance check cannot fail on module-internal placement. The charger module puts PV-voltage pads 0.41 to 0.99 mm from low-voltage pads, and an exposed 52 to 87 V test pad 0.75 mm from the Pi's I2C bus and 3.3 V.
- **Evidence.**
  - I computed pad-to-pad gaps from `state/placement/modules/b01_charger_a_v8.json` and `b02_pv_v8.json`: different parts, one net at PV voltage and the other not.
  - The charger module has 56 pairs under 1.0 mm. Examples:
    - C115.2 (ACN) to R175.1 (REGN): 0.41 mm.
    - R129.1 (BTST1) to R175: 0.41 mm.
    - C113.1 (PV_POS) to U101 pins 34, 35, 36: 0.49 mm.
    - TP101 (CHG_VIN) to U106 pins 6, 7, 8 (I2C_A_SDA, I2C_A_SCL, PI_3V3): 0.75 mm.
  - The PV module has 2 pairs, for example R201.1 (PV_POS) to D203.1 (gate): 0.71 mm.
  - The r30 `pads` check reports PASS, "1.0 mm for PV-voltage copper" (`out/tmp/r30_check.txt:39`), because it tests corridors against pads only (`scripts/pack_checks6.py:85-110`).
  - `HANDOFF_V17.md:83` defers module-internal PV clearance to routing. Part-to-part spacing cannot be fixed by routing.
  - The rules on file: 1.0 mm (D-054) and PRT-016's 0.5 mm. IPC-2221B for 51 to 100 V: B2 external uncoated 0.6 mm, A6 component terminations uncoated 0.5 mm, B4/A7 coated 0.13 mm (column values from [philipmcgaw.com](https://philipmcgaw.com/creepage-and-clearance/), a secondary source; not checked against the standard).
  - Test points are conformal-coating keep-outs (mega prompt 16.2).
- **Why it matters.**
  - Several of these pairs break even the 0.5 mm floor of PRT-016.
  - TP101 is a probe target. A slipped probe, or condensation on the uncoated area, puts the string on bus A and PI_3V3, which kills the Pi and every device on the bus.
  - A KiCad DRC netclass at 1.0 mm will also fire on the BQ25756's own 0.5 mm-pitch pins. That makes a waiver necessary, which breaks hard rule 4, unless a custom rule is written now.
- **What would settle it.**
  - Move U106 and its pull-ups away from TP101 and the ACP/ACN/BTST1 group, and move TP101.
  - Add a module-internal pad-to-pad PV check to `cluster_check_v10.py` and seed it.
  - Write the KiCad custom DRC rule (PV netclass 1.0 mm, with an explicit same-footprint pad exemption) and get it approved as a rule, not a waiver.

### H4: The rule checker cannot catch a wrong PV TVS. A 33 V stand-off part on this 52 V string passes.
- **Evidence.** Seed F: D201 changed to 5.0SMDJ33CA/TR13 in a copy of `state/intent`, then `scripts/intent_rules.py --dir`. Result: 29 findings, identical to the baseline, so not caught. `rules.yaml` has no rule tying the TVS stand-off or breakdown to the cold Voc or to ACOV.
- **Why it matters.** D-043's own note: a 33 V TVS on the series string conducts the 6 A Isc at about 40 V, "240 W against its 6.5 W steady rating", and the 10 A fuse never opens. A wrong LCSC number at BOM time therefore becomes a fire, and no script would see it.
- **What would settle it.** An R4-style rule: TVS VRWM ≥ cold Voc and VBR(min, cold) > ACOV(max), with VC(max) ≤ 85 V shown as an accepted exception. Seed it with this fault.

### M1: The cold-Voc / ACOV / TVS window is 1.7 V wide, rests on unverified panel data, and the ACOV hysteresis can lock the charger out for a cold morning.
- **Evidence.**
  - ACOV is 52.26 to 53.45 V against a 51.64 V cold Voc (margin 0.62 V) and the 54 V stand-off (`charger_bq25756.md:113-120`; I reproduced the arithmetic).
  - The Voc tempco of -0.35 %/°C is ASSUMED, and there has been no panel datasheet since 28 Nov (R-002).
  - VREF_ACOV_HYS is 50 mV on a 1.2 V reference (`bq25756.txt:471-474`), so the release point is 4.2 % lower, at 50.1 to 51.2 V. Once tripped, an open-circuit string at 52.5 V does not fall back below release until the cells warm by roughly 14 °C.
  - The J201 label reads "55 V MAX" (D-054), which is above the ACOV maximum.
  - The SPEC B2 rule asks for a stand-off of 1.1 × cold Voc. The design gives 1.05 (`pv_input.md` §2).
- **Why it matters.** Charging is lost on cold Dallas burn-in mornings. Salonga (47.6 V) is fine. If the real panel's Voc is 0.5 V higher than assumed, burn-in data stops meaning anything.
- **What would settle it.** The panel datasheet (Voc, β_Voc, bypass diodes) and a cold-morning Voc measurement (T4 of `pv_config.md` §14). Relabel the input at the ACOV minimum.

### M2: Firmware rules collide with MPPT and with the load current flowing through pack nodes.
- **Evidence.**
  - Before every full sweep the charger "momentarily enters HIZ mode" (`bq25756.txt` p.29-30).
  - The dock-line rule drops a line on "a near-zero path reading with the line high" (`ARCHITECTURE_V7.md:65`). Only ICHG_REG is frozen during sweeps (`:62`).
  - Every 10-minute sweep can therefore drop the dock lines, and with them the hardware pin ceiling (D-047).
  - Separately, the per-path limits (3.00 A / 2.85 A) count load current that leaves through a pack node (D-044 item 1). A 60 W dish drawn through one dock node (about 4.4 A) makes the loop cut ICHG_REG while that pack is actually discharging.
- **Why it matters.** Harvest is lost for reasons other than safety, and the loop may limit-cycle.
- **What would settle it.**
  - Suspend the near-zero and threshold rules while MPPT_STAT = 10b and for a settle time after it.
  - Subtract the bank-shunt load reading from the decision, or analyse it.
  - Add a loop case on the EVM bench list (`dawn_start.md` §5).

### M3: There is no rated DC disconnect for the PV string, yet the procedures require live mating and unmating.
- **Evidence.**
  - J201 note: "Never mate or unmate live (MF-RA p.1 note 9)" (`B02_pv_input.yaml` J201).
  - Stäubli MC4 instructions: do not disconnect under load ([PV_MA231](https://www.staubli.com/content/dam/spot/PV_MA231-en.pdf)).
  - The fault response is "alarm 'unplug the PV'" (`ARCHITECTURE_V7.md:63`, D-046), and the bench plan hot-plugs the real string into J201 (`PLAN.md:110`).
- **Why it matters.** At 36 V and 3.4 A a DC arc will damage contacts in a sealed box. The person asked to unplug in a fault is a non-engineer.
- **What would settle it.** A DC-rated PV isolator at the bulkhead, or a written procedure (cover the panels or work at dusk) referenced in FIELD_SERVICE and in the alarm text.

### M4: The current through RAC_SNS during a surge edge may exceed the ACP–ACN ±0.3 V absolute maximum. Not analysed.
- **Evidence.**
  - R101 (5 mΩ) separates C101 to C103 (PV side) from C104 to C111 (converter side, about 67 µF nominal) (`B01_charger.yaml` nets PV_POS, CHG_VIN).
  - ACP versus ACN is limited to -0.3 to +0.3 V (`bq25756.txt` p.6).
  - Example: a 36 to 80 V edge in 10 µs charges the converter-side bank at about 290 A, which is about 1.5 V across R101. The 2 × 10 Ω / 470 nF filter has τ ≈ 9.4 µs, so it attenuates the pulse only partly. [calc, rough]
- **Why it matters.** It is a quiet way to lose the current-sense front end of the single charger.
- **What would settle it.** A SPICE run of the TVS, R101 and capacitor split with the 10/1000 µs and 8/20 µs pulses. Or move the bulk to the PV side of R101, as far as TI's Fig 7-1 allows.

### M5: Every PV requirement still shows no evidence, and the exceptions list does not match the findings.
- **Evidence.**
  - `requirements.json`: 178 of 178 have `passes: false` and `evidence: null`, including PWR-001, PRT-001, PRT-002, PRT-007 and PRT-016.
  - Exception 19 says the arrester covers common mode (see C1).
  - Exception 9 omits the PV ceramics of R26 (see C2).
  - Exception 15 uses the energy figures from before D-047 (see H2).
  - `thermal.md` and `idle_budget.md` predate D-046 and D-047 (thermal.md has no Q108/Q109 rows; the barrier loss is only in `charge_ovp_barrier.md` §3).
- **What would settle it.** Update evidence paths for the PV requirements, correct exceptions 9, 15 and 19, and re-run `thermal.py`.

### M6: The charger QFN sits at 1063 µε worst-case sustained strain next to post S4, and no limit is on file.
- **Evidence.** `board_flex_v17.md:17, 32`. This is unchanged by R5.
- **Why it matters.** It is solder-joint fatigue on the one part that has no fallback (R-013: no usable external charger).
- **What would settle it.** Move S4 or U101 (the critic's earlier remedy), or get a maker or IPC/JEDEC-9704 strain limit and judge against it.

### M7: F201 cannot protect anything on the PV side, but it is a soldered, non-replaceable part in the surge path.
- **Evidence.**
  - Every line-to-line TVS current passes through F201 (PV_CONN_P → F201 → PV_POS → D201/D204).
  - A 98 A, 10/1000 µs pulse is 6.9 A²s [calc, I²τ/2 with τ = 1.443 ms], 26 % of the 26.46 A²s melting I²t (`littelfuse_451_453.txt:126`), every time.
  - No battery back-feed path to PV exists: two ideal-diode stages (U105/Q108 and the four LM74800 paths) block it.
- **Why it matters.** Repeated surges age the fuse. An open F201 is a dead station that needs a soldering iron.
- **What would settle it.** Justify F201's job in writing. Otherwise make it field-replaceable or remove it (an owner decision; PRT-007 requires a fuse). The pulse-cycle derating chart is not on file.

### L1: The gate-drive budget is overstated, in the safe direction.
- **Evidence.** The datasheet formula uses QG(TOT)1,2 (`bq25756.txt:1389`). Table 6-1 (p.21) shows only the buck leg switching in buck mode, with the boost high side ON. The worst case is therefore about 0.54 W, not 1.08 to 1.12 W (D-045 item 2, R-016 item 3).
- **What would settle it.** Correct the note. The bench REGN measurement stays.

### L2: PV+ and PV- take different routes between J201 and the TVS.
- **Evidence.** PV_CONN_P is a 30 mm detour round the pin row, top and bottom copper. PV_NEG is a 3.5 mm direct run (`r30_check.txt:96-98`, layout corridors). The loop encloses about 150 mm².
- **What would settle it.** Route them as a pair. Inductive drop is small for 10/1000 µs but matters for fast fronts.

### L3: The energy model leaves out cable loss.
- **Evidence.** 80 m of cable loses 5.2 % at the ceiling current (`pv_cable.md:14`). The 0.85 derate is a rev10 estimate with no cable term.
- **What would settle it.** Add the cable term.

### L4: Packs coming out of BMS cut-off get fast charge with no precharge.
- **Evidence.** VBAT_LOWV 55 % × 13.5 V = 7.4 V, so a pack recovering at 8 to 9.2 V gets fast charge (2.2 to 3.0 A) at once. The cell precharge requirement for LF-H and PR-CU-R567 is not on file.
- **What would settle it.** The pack vendor's charge spec.

### L5: TP202 is PV_NEG, which is not ground.
- **Why it matters.** A scope ground clipped there shorts Q201.
- **What would settle it.** Silkscreen "PV−, NOT GND" and a BRINGUP note.

---

## What I verified and found correct
- **BQ25756 limits** (`bq25756.txt` p.6-7): absolute maximum 85 V on VAC/ACUV/ACOV/ACP/ACN/SRP/SRN/FB; SW1 down to -2 V; ACP−ACN ±0.3 V; VAC recommended maximum 70 V; COUT and CIN of 80 µF minimum after derating.
- **ACOV/ACUV arithmetic** (1 M / 63.4 k / 24.6 k, 0.1 %) reproduces: 52.26 / 53.07 / 53.45 V, ACUV 13.54 to 13.67 V, regulation floor 14.81 to 15.11 V.
- **ICHG pin states** reproduce: 22.6 k → 2.21 A; 10.50 k → 4.76 A; 6.84 k → 7.31 A typical.
- **ILIM**: 2.87 k gives 6.62 to 7.32 A, above the 6 A Isc.
- **D201 row**: VRWM 54 V, VBR 60.0 to 66.3 V, VC 87.1 V at 57.5 A, PM(AV) 6.5 W (`5.0smdj_brightking.txt:45, 161`).
- **F201**: 10 A, 125 V, 5.6 mΩ, I²t 26.46 A²s.
- **Q201** (BSC070N10LS5): 100 V min, EAS 55 mJ, IS,pulse 318 A.
- **Hot-plug peak bound**: Voc + Isc·√(L/C) gives 59.1 V for 117 µH / 84 µF. I agree with the reasoning, given an Isc-limited source.
- **Input stability of the charger on the long cable** (constant-power load on series R-L-C): it needs R > L/(C·|Rin|). That is 0.118 Ω against 0.53 Ω at 80 m and 0.029 Ω against 0.137 Ω at 20 m, so stable on this criterion. [calc]
- **Night back-feed** is blocked by two ideal-diode stages in series (U105/Q108 DGATE and each pack's LM74800 pair). This is checked at netlist level, not measured.
- **Reversed string**: Q201 blocks, and the bidirectional TVS does not conduct at 52 V. No current loop exists, apart from Q201 Coss charge.
- **OV barrier**: trip 15.98 to 17.01 V and release 14.59 to 15.56 V reproduce from 124 k / 10.0 k with the LM74800 OV thresholds as quoted. Release stays above the 14.31 V absorb maximum.

## What I could not verify
- Panel Voc, Isc, temperature coefficients and bypass diodes (R-002); cable geometry; site irradiance and canopy shading; the dock temperature in sun.
- The arrester's V-I curve below 3 kA, its line-to-line Up, and whether an earth exists at the site.
- KICHG at 22.6 k and 10.5 k: TI specifies it only at 10, 5 and 3.33 k.
- The TVS temperature coefficient (Littelfuse's 0.1 %/°C applied to Brightking), TVS 8/20 µs ratings, and the 85 °C sharing ratio for D201/D204.
- The surge-voltage rating and failure mode of the OS-CON polymers. Sustained-strain limits for the MLCCs and the QFN.
- The IPC-2221B column values come from a secondary web source, not the standard itself.
- The round-30 placement is not final: the layout file is still V17 and r30 is running. The module files I scanned are the current ones.
- The EVM hot-loop area (marked "NOT FOUND" in the module notes), so the 1.2 × EVM rule (19.3) is unevaluated.
- I did not run the floorplan checker (round 30 is using it, and the Mac has 8 GB) or any KiCad ERC/DRC. No schematic exists yet.

## Checks of the checkers
- **`intent_rules.py` re-run** on `state/intent`: 29 findings, line-for-line identical to `overnight/checks/intent_rules_d057.txt`.
- **Six PV seeds**, run on a copy with `--dir`:

  | Seed | Fault | Result | Rule that caught it |
  |---|---|---|---|
  | A | R109 → 22.6 k (ACOV 56.9 V) | CAUGHT | R4 |
  | B | J201 pins 1 and 3 swapped | CAUGHT | R5, R12, R15 |
  | C | R117 → 4.7 k (ILIM 4.3 A) | CAUGHT | R4 |
  | D | D204 not fitted | CAUGHT | R16 |
  | E | Q201 drain and source swapped | CAUGHT | R12, R17 |
  | F | D201 → 5.0SMDJ33CA | **MISSED** | none (H4) |

- **Floorplan checker `pads` (PV 1.0 mm)**: static scan of the module files shows 58 PV-to-low-voltage pad pairs under 1.0 mm while the check reports PASS. The check cannot fail on module-internal spacing (H3).
- **V17 seeded faults file**: N6 is listed "MISSED" although its output line shows the Q102 message. Seeding into a check that already fails cannot tell caught from not caught. In r30 `returns` now passes, so that seed should be re-run.

## Scores (out of 10)
- **Electrical correctness: 5.** The charger arithmetic is sound and reproduces. The shading floor and VAC_DPM, and the D-047 energy coupling, are design errors.
- **Protection and safety: 3.** Line-to-line only. Common mode is unprotected, the PV source can never be interrupted, and the PV MLCCs are standard termination.
- **Thermal: 5.** Rows exist at 70 °C air, but `thermal.md` predates D-046/D-047 and the QFN strain is open.
- **Manufacturability: 5.** J201 is hand-fit, the polymers are 12 mm tall, and module PV spacing breaks the project's own rule.
- **Testability and bring-up: 6.** Test points and a bench list exist. The EVM afternoon has not run, and TP101/TP202 are hazards.
- **Documentation and traceability: 5.** The files are thorough, but stale energy figures, wrong exceptions and 0 of 178 requirements with evidence undercut them.
- **Schedule realism: 2.** Gate 1 is unsigned on Dec 4. The EVM bench is required before ordering. The Dec 5 Gate 2 cannot be met.

**Is the solar path ready for schematic capture? No.** First:
1. Decide the earthing and bonding scheme and add a PV_NEG–GND clamp footprint (C1).
2. Replace the standard-termination PV ceramics (C2).
3. Fix ACUV and VAC_DPM for one shaded panel on an 80 m cable (H1).
4. Re-run the energy budget per dock state with the D-047 ceiling, and get an owner ruling (H2).
5. Add a TVS stand-off rule to the checker (H4).

Then move U106 and TP101 and add a module-internal PV clearance check before the placement handoff (H3).
