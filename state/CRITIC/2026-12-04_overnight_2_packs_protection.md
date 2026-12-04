NOT FIT to start schematic capture of the battery side (B03 / B04 / CHG_BUS) as drawn. Findings: 1 critical, 3 high, 6 medium, 7 low.

# Critic: battery packs, isolation and protection (audit area 2 of 5), netlist V7 + D-044 + D-045

Review date 3 Dec 2026 (file dated 4 Dec as briefed). Branch `overnight/2026-12-01`, HEAD 34a55e6. Read-only on the design; nothing outside this file was edited. Scratch under `out/tmp/critic/`, deleted.

Read: `state/SPEC.md`, `ARCHITECTURE_V7.md`, `PLAN.md`, `RISKS.md`, `DECISIONS.md` (D-018, D-022, D-024, D-026, D-028, D-029, D-032, D-033, D-039, D-040, D-044, D-045), `intent/B03_hub.yaml`, `intent/B04_ports.yaml`, `intent/_shared.yaml`, the CHG_BUS / CE / TS lines of `intent/B01_charger.yaml`, calcs `pack_isolation_v7`, `reversed_pack_v6`, `load_inrush_v7`, `charge_sense`, `thermal` (head), `pi_uv_cut` (thresholds), headers of `mixed_bank`, `two_pack_a`, `idle_budget`; datasheet notes `lm7480.md`, `lm74700-q1.md`, `fuses_lowprofile.md`, `tvs_bat_smdj16a.md`. Datasheet text opened at source: LM74700-Q1 SNOSD17G (pin table p.3, abs max p.5, EC p.6, p.7), LM7480-Q1 SNOSD95C (Table 6-1 p.3, abs max p.4, EC p.5), PAC195X DS20006539D (abs max and ESD diagram p.5, Table 3-1 p.17, Table 6-1, ordering), INA228 (Table 5-1, address table), NTMFS5C670NL (max ratings p.1, EC p.2), BQ25756 (watchdog EC p.14, REG0x02 p.39, REG0x17 p.42, REG0x18 p.44), Littelfuse LP-MINI 0891 REV07272021 p.1.

## Findings (most severe first)

### C1. The battery bus has no barrier against a resistive fault below the pack protections, and 31 standard-termination MLCCs sit across it. A cracked capacitor can burn unattended.
- Evidence:
  - `intent_rules.py -q` (re-run, identical to `overnight/checks/intent_rules_d045.txt`): R26 OPEN for C503, C504, C505, C506 (BAT_BANK), C1007, C1008, C1009, C1015, C1016, C1010 (VBAT_SYS), C309, C329, C413, C443 (pack nodes), C122 to C125 (charger output), all standard termination.
  - No switch the Pi can open: the load disconnect U601 is removed (D-033). The Dd EN pins have only test pads (B03_hub.yaml lines 27 to 33).
  - Protection is four 10 A fuses plus each pack's own 7 A protection. With four packs sharing through the ideal diodes, a fault draws up to about 4 x 7 A before any single pack protection acts.
  - PLAN exceptions 8 and 9 accept both points ("Nothing limits a partial short on the bank copper"; "34 battery-net capacitors are standard termination"). Gate 1 is not signed, so neither is accepted yet.
- My numbers: a cracked MLCC that settles at 1 / 2 / 5 ohm on a 13.3 V bus dissipates 177 / 88 / 35 W at 13.3 / 6.7 / 2.7 A. None of those currents opens a 10 A fuse (LPM p.1: 110 % for 360,000 s minimum). The 2 and 5 ohm cases also stay under one pack's 7 A, and with four packs sharing each pack sees a quarter of the current.
- Aggravating factor (see M1): the discharge ideal diodes take their EN from VBAT_SYS. If a fault pulls VBAT_SYS under the LM74700 V(EN_IL) of 0.5 to 1.22 V (SNOSD17G p.6), all eight Dd controllers shut down. The fault current then runs through body diodes (VSD up to 1.2 V, NTMFS p.2) instead of 6 mohm channels.
- Why it matters: in a sealed box in a forest, a 35 to 180 W hot spot on FR4 is a fire, and nothing on the board ends it until a pack runs flat or its PTC trips. Flex-crack stress is real here. J1001 needs up to 160 N to mate (critic 2026-12-04 M2). Four fuse holders and five Mini-Fit headers are hand-soldered. The board has screw posts and thermal cycling.
- Settles it (owner decision plus a netlist change):
  - Replace every bus-to-GND MLCC by a series pair placed at 90 degrees to each other, or by an open-mode or floating-electrode part (consigned if JLC has none), or by a polymer capacitor.
  - Or put back one electronic cut with a current limit on VBAT_SYS that the Pi can trip.
  - Tie Dd EN as in M1.
  - At minimum, the owner signs exception 8 and 9 with the fire consequence written in plain words.

### H1. A Pi reset, crash or commanded dock-off moves the docks' charge current into the A packs while ICHG_REG stays high. One LF-H can take up to about 7.3 A (212 % of its maximum) for up to about 40 s.
- Evidence:
  - The dock EN lines fall within microseconds of any Pi reset. They have 2.7 k pull-downs (R429 / R459, B04_ports.yaml lines 39, 95), and the watchdog reset is deliberate (D-040 item 1).
  - The same reset drops the dish switch IN (SL_SW_EN pull-down, `_shared.yaml` line 26), so the load falls at the same instant.
  - ICHG_REG is a charger register. It is not touched by a Pi reset. It returns to POR only on charger watchdog expiry (REG0x02 "Reset by: REG_RESET, WATCHDOG", BQ25756 p.39; EN_ICHG_PIN likewise, p.44).
  - The watchdog is 40 s at WATCHDOG = 01 (p.42). The EC table gives a tolerance only for the 160 s setting (130 min, 160 typ, no max, p.14).
  - `charge_sense.md` section 5 ("Hung loop") says "only a coincident load trip or pack unplug can push one path toward the total". It misses that the Pi watchdog reset itself cuts both docks.
  - The firmware list (ARCHITECTURE_V7.md line 43, PLAN "Docks") has no rule to lower ICHG_REG before a commanded dock-off.
- My numbers: before the reset, total 7.50 A (top 7.80 A) with each dock at up to 2.85 A. After it, the docks carry 0 and the dish is off. The A pair then takes about 7.8 - 0.5 (Pi boot load, ASSUMED) = 7.3 A. Split evenly that is 3.65 A each, 106 % of 3.45 A. If the other A pack is full, absent or BMS-open, one LF-H takes all of it: 212 % of its maximum and over its 7 A protection (D-018). It lasts until the charger watchdog expires or the charge service restarts (Pi 5 boot-to-service time NOT ON FILE).
- Why it matters: this is a routine event (watchdog reset, kernel panic, `reboot`, OS update), not a fault. It hits the pack the design is meant to protect.
- Settles it:
  - Hardware: keep EN_ICHG_PIN = 1 always, and raise the ICHG pin ceiling only through a small N-FET that switches a second RICHG in parallel. Gate that FET from the dock EN lines (or a third Pi line with its own pull-down). The pin then falls back to 2.2 A in the same microseconds as the docks.
  - Firmware, in addition: before any commanded dock-off, lower ICHG_REG by that dock's reading and wait 2 periods.

### H2. Any fault on either A-pack NTC, an unplugged A pack, or an A pack above 45 C stops ALL charging, docks included. One taped wire can kill the station.
- Evidence:
  - PLAN exception 13: "One A pack too hot, too cold or unplugged pauses all charging. An open A1 NTC needs a field visit."
  - D-040 item 3: EN_TS is never cleared, and U102 acts by pulling TS low.
  - The docks are charged only by the same charger, so a TS stop also stops them.
  - The board's design environment is 70 C air inside the box (`calcs/thermal.md` table header). RISKS R-011 is still CRITICAL and open: "battery A above its 45 C charge limit most of the time". The GATE1_SUMMARY line 45 marks thermal stale.
- Why it matters: the A packs and their NTCs share the box with the board. If the box air passes 45 C at midday, the station stops charging exactly when the sun is up, every day. An NTC lead taped to a pack (tape in near-100 % RH) that comes loose or breaks is a single point of failure for the whole station, against ground-truth 13c ("flag it HIGH"). The docks, outside the box and checked in software, would still be chargeable but are blocked.
- Settles it:
  - An owner decision on per-pack gating. For example, give each A pack an LM74800 path like the docks, with its own NTC window on EN, and remove the global TS gate. Or tell an open NTC apart from cold and allow charging of the other packs.
  - The enclosure session's measured or calculated pack temperature at the 45 C ambient case.

### H3. A shorted charger high-side FET leaves each pack's BMS as the only overvoltage barrier. After the BMS opens, about 117 W lands in a pack-node SMDJ16A. The free OV cut of the LM74800 is tied off.
- Evidence:
  - The A-pack Dc paths are always on with the rail (R316 / R336 from CHG_BUS, B03_hub.yaml lines 37, 68). The LM74700 has no overvoltage function (SNOSD17G pin table p.3).
  - The LM74800 OV pin is tied to GND (B04 U407 note; lm7480.md section 2). Yet "When the voltage at OVP exceeds the overvoltage cut-off threshold then the HGATE is pulled low" (SNOSD95C p.3).
  - There is no positive TVS and no fuse on CHG_BUS; JP101 is a 1 mohm link (B01_charger.yaml lines 58, 234 to 237). The PV fuse F201 is 10 A against a 6 A Isc, so it never opens (D-045 item 3).
- My numbers: a buck high-side short puts the string (Isc about 6 A) on CHG_BUS. It goes through Dc into the A packs until their BMS overcharge cut opens (threshold NOT ON FILE for either pack). Then PK_A1 / PK_A2 rise to the SMDJ16A breakdown, 17.8 to 19.7 V (tvs_bat_smdj16a.md line 38): 6 A x about 19.5 V = 117 W in an SMC body, until it fails.
- Why it matters: the buck high-side switch shorting is the most common converter failure. The cells then depend on one barrier the project has no data for, and the board burns a TVS.
- Settles it: an OV cut between CHG_BUS and every pack, at about 15 V:
  - Use the LM74800 OV ladder on the docks (SW to OV, p.3: no new IC).
  - Give the A packs the same LM74800 path as H2 suggests.
  - Or add a CHG_BUS overvoltage crowbar with a fuse it can open.
  - Get the pack BMS OV thresholds on file.

### M1. The eight discharge ideal diodes take EN from VBAT_SYS, downstream of themselves. The reason given is stale, and the choice worsens bus faults.
- Evidence:
  - R314 / R315 / R334 / R335 / R421 / R422 / R451 / R452 roles read "high with the loads on, shutdown at night" (B03_hub.yaml line 27).
  - Since D-033, VBAT_SYS is never switched, so "shutdown at night" no longer happens.
  - TI's always-on connection is EN to ANODE ("Can be connected to ANODE for always ON operation", SNOSD17G p.3, p.15).
- Why it matters: in a bus collapse (C1, or a hard short before the pack protection acts), the controllers shut down. The gates are pulled to the anodes and the current moves into the body diodes. That is several watts per DFN5 for a resistive fault that holds the bus near 1 V. It is also a start-up dependency: the Dd only enhance after BAT_BANK has come up through their body diodes.
- Settles it: EN of each Dd tied to its own pack node (ANODE), directly or through the existing 10 k. Re-run R2 and R23.

### M2. A reversed dock pack with its charge line HIGH is fed by the charger through both LM74800 FETs. The claim that docks have no alternate branch holds only with EN low.
- Evidence:
  - `reversed_pack_v6.md` 3b and D-044 item 5 say "Q408 blocks it" and "the dock shunts are not in that loop".
  - With EN high, HGATE drives Q408 on relative to OUT, and DGATE sees V(A) - V(C) far above 50 mV. So both FETs are on (SNOSD95C p.3 pin functions; the LM74800 has no current limit).
  - By day the charger plus 4 x 39 uF of polymer feed the crowbar D401 / D431 through R423 / R453. At night CHG_BUS is pulled below ground through D107, as in the A-pack case. R423 / R453 and U502 then see the same over-limit stress as R317 / R337 (PAC195X p.5: SENSE pins -0.3 V abs min).
  - The OUT-pin row the note uses (-0.3 V, valid only for V(A) > 0) is the lenient one. At night CHG_BUS is bled to 0 V by R143, so the "V(A) <= 0" row applies: OUT minimum = V(A) = 0 V (SNOSD95C p.4).
- When it happens: a wing swapped while its line is high (the NTC is read on a polling interval that is not specified), or a reversed wing whose NTC still reads in-window.
- Settles it:
  - Firmware: drop the dock line on any NTC change or on a near-zero path reading before re-enabling.
  - Correct `reversed_pack_v6.md` 3b and PLAN exception 5 to say "with EN low".
  - Optionally add 100 ohm in each U502 SENSE line (up to 1 k allowed, `charge_sense.md` section 6 citing p.6).

### M3. The per-pack loop measures path current (pack charge plus any load passing through that node). Its "slash to 2.80 A" rule will be hit by ordinary dish load drops, so the 646 Wh/day harvest figure is not shown.
- Evidence:
  - `charge_sense.md` section 1: "the reading includes the load current that passes through a pack node".
  - Section 5 rule 2: any path more than 0.10 A over its threshold sets ICHG_REG to 2.80 A, then the total ramps back at 0.5 A/s (15 s from 0 to 7.5 A).
  - D-044 item 7: 646 Wh/day assumes the ceiling holds.
  - PLAN exception 15: the margin is +57 Wh/day at 4 PSH (about 10 %).
- Mechanism: when one pack is the limiting path, a fall in dish power (it varies continuously) hands the freed charger current mostly to the lowest pack. That path crosses its threshold, and the loop drops to 2.80 A.
- Also: the shunt position gives no per-pack voltage and no discharge current. All four PAC1954 VBUS readings are CHG_BUS, so firmware cannot tell an absent pack from a full one.
- Settles it: move the four shunts to the pack side (between fuse and pack node) and run the PAC1954 bipolar (bidirectional mode, PAC195X p.~8 figures). That gives true pack current, pack voltage and discharge share. Or simulate the loop against a recorded dish power trace and replace rule 2 with a proportional cut.

### M4. Discharge sharing in V7 is not computed. Ideal-diode OR puts the whole load on the highest pack, and each pack's 7 A PTC derates to roughly 4 A in a 70 C box.
- Evidence:
  - `mixed_bank.md` line 3: "STALE since 2 Dec ... per-pack discharge / charge diodes (V4) change who carries the load ... re-run pending".
  - The design load is 12.6 A (BAT_BANK note, `_shared.yaml` line 6), against 7 A protection plus a 7 A polyswitch per pack (D-018).
  - Littelfuse PPTC derating tables: hold current at 70 C is about 60 % of the 20 C value (e.g. AGRF400 4.1 A to 2.5 A). This came from a search summary of Littelfuse catalog pages; I did not open the tables myself. Pack PTC part and curve NOT ON FILE.
- Why it matters: a freshly charged pack carrying dish + Pi alone can trip its PTC. The load then cascades to the next pack, a repeat of R-009 that the V7 topology makes more likely.
- Settles it: re-run `mixed_bank` on V7 with pack resistance and PTC derating ranges. Bench: two real packs at different SoC, dish + Pi load, 50 C chamber or a hot box.

### M5. No coulomb counting and no pack voltage while the Pi is off. The SoC-based behaviour of SPEC 1.5 cannot be computed.
- Evidence: U501 (INA228) and U502 (PAC1954) are on PI_3V3, which is off whenever the Pi is halted (`_shared.yaml` line 19). R501 sees load current only (B03 line 84). SPEC 1.5 thresholds are in % SoC (20 / 10 / 25 %).
- Why it matters: the Pi wakes with no record of charge or load during its sleep. LiFePO4 OCV is flat across the working range, so a voltage estimate of SoC is poor. This follows from the owner's MCU cut (D-029), and the owner should hear it plainly.
- Settles it: an owner decision on a voltage-based policy, or supply U501 from an always-on source (a few hundred uA from the bank).

### M6. Fuse and holder fit is unverified at the moment the footprint is frozen.
- Evidence: LP-MINI "is designed to mate with tuning-fork terminals" (LPM p.1). Keystone lists the 3557-2 for "Littelfuse Low Profile Mini 897 series", while the fuse sheet names 0891 (`fuses_lowprofile.md` lines 45, 51, 137). The seated height is a bound of 8.4 to 15.0 mm. Four positions on this board use this pair, and the field-replaceable fuse depends on it.
- Settles it: buy one holder and one fuse and measure the fit and height before capture, or choose a holder whose drawing names the 0891.

### L1. J301 / J321 header current is over the 80 % rule.
- 7.0 to 7.3 A on 20 AWG HCS in a 4-circuit housing is 87.5 to 91 % of 8 A (B03_hub.yaml line 14).
- The same note says the leads are 18 AWG in the role text and 20 AWG in the rating text.
- Exception 7 covers this. The lead gauge must be settled before the harness is drawn.

### L2. The calcs say "no body-diode rating on file", but the NTMFS5C670NL lists IS = 68 A (Source Current, Body Diode, NTMFS p.1).
- The 251 A / 0.8 ms question for Q307 / Q327 can be bounded from the transient thermal curve.
- The extracted text reads "IDM 440 A, tp = 10 ms". It is probably 10 us lost in extraction; check it on the rendered page before citing it.

### L3. "40 s" for the charger watchdog is a typical figure.
- BQ25756 gives min / typ only for the 160 s setting (p.14).
- Exception 11 and H1 durations should say "about 40 s, maximum not specified".

### L4. The standby figure in exception 14 (0.66 to 1.04 mA) rests on `idle_budget.md`, which carries a STALE banner (line 3).
- My partial recount, in-scope parts only:
  - 8 x LM74700 Dd at 80 / 130 uA (SNOSD17G p.6): 0.64 / 1.04 mA.
  - Dd EN sinks: 24 to 40 uA.
  - Pi buck EN divider: about 123 uA at 13.3 V.
  - CE divider: about 10 uA.
- That already reaches about 0.8 to 1.2 mA before the Pi buck and Pi. It is not a problem, but the number is not verified.

### L5. Documentation drift on the packs.
- SPEC: A = CU-K157 84 Wh. D-018: A = PR-CU-R567. D-044: A = 2 x LF-H, docks PR-CU-R567. `mixed_bank.md`: wings = "product 266", 16 A PCM, 6.6 A charge.
- No BMS data (OV threshold, charge over-current, short-circuit delay, release rule) is on file for either pack.
- Every protection conclusion above leans on those numbers.

### L6. SMDJ16A pack-node TVS at 14.6 V is 91 % of its 16 V stand-off, against the 80 % rule of 16.1.
- Hot leakage at 14.6 V is NOT ON FILE (2 uA max at 16 V, 25 C).
- The design note asks to accept it; the owner has not.

### L7. Plug-in inrush of 126 to 261 A peak runs through tin Mini-Fit contacts on every pack plug-in (`load_inrush_v7.md` section 3).
- A make-current rating is NOT ON FILE.
- Contact wear over repeated wing swaps is unquantified.

## What I verified and found correct
- LM74700-Q1 DBV pin map (1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE; SNOSD17G p.3) matches every instance: U302 to U304, U322 to U324, U405, U406, U435, U436. Dd ANODE on the pack node, CATHODE on BAT_BANK; Dc ANODE on the x_CHG_IN node, CATHODE on the pack node.
- Capacitor rules met in the netlist:
  - VCAP 0.47 uF is at least 0.1 uF and at least 10 x Ciss (1400 pF, NTMFS p.2).
  - ANODE has at least 22 nF; CATHODE has at least 0.1 uF.
  - Worst-case gate-enable delay is 22 ms (75 us + 0.47 uF x 7.7 V / 162 uA, p.6, p.7).
- LM74800 DRR pins 1 to 12 + RTN pad (SNOSD95C Table 6-1 p.3) match U407 / U437 net for net. The common-drain orientation of Q405 / Q408 blocks both ways with EN low. EN thresholds V(ENF) 0.3 / 0.67 / 0.93 V and UVLO 1.091 to 1.267 V (p.5) match the note. 2.7 k against a 93.6 uA pad pull gives 0.25 V, under 0.3 V.
- PAC1954T-E/4MX is the -1 (high-side) variant. VQFN pins 1 to 16 + EP (Table 3-1 p.17) match U502. ADDRSEL to GND gives 0010 000 = 0x10 (Table 6-1). SENSE pins tolerate 32 V (40 V abs) with VDD at 0 V, and sit on a floating ESD rail (p.5), so there is no sneak path from CHG_BUS into PI_3V3.
- INA228 pins (Table 5-1) and A1 = A0 = GND giving 0x40 match U501.
- NTMFS5C670NL: 60 V, +/-20 V VGS, 6.1 mohm max at 10 V, Ciss 1400 pF, pins S 1-3, G 4, D 5 (p.1, p.2).
- BQ25756: ICHG_REG POR is 20 A, and both ICHG_REG and EN_ICHG_PIN are reset by the watchdog (p.39, p.44). WATCHDOG 01 = 40 s (p.42).
- Littelfuse 0891: 58 V DC, 1000 A interrupting rating, 10 A cold resistance 7.59 mohm, typical I2t 102 A2s, opening times (LPM p.1).
- Pack-to-pack isolation in the default build: I walked every path between pack nodes (Dd to BAT_BANK, Dc to CHG_BUS, LM74800 pairs, U502 SENSE pins, VBAT_SYS loads, JP links DNP). No path lets one pack charge another with healthy parts. Single-FET failure is the known exception (D-028 item 3a).

## What I could not verify
- Any pack BMS figure: overcharge cut, charge over-current threshold, short-circuit delay, release behaviour with a load or charger attached, PTC part and curve. These decide C1, H1, H3 and M4.
- Whether the BQ25756 starts and charges correctly onto a rail with no battery directly on it (packs behind ideal diodes, R143 22 k bleed): bench item, not checked.
- Pi 5 boot-to-service time, and RP1 default GPIO pulls.
- Box air and pack temperature at the 45 C ambient case (R-011).
- LP-MINI fit and height in the Keystone 3557-2.
- The real split of load and charge across the four nodes (no pack resistance on file).
- SMDJ16A forward voltage and short-pulse rating (Brightking), and the NTMFS body-diode pulse capability.
- The PPTC derating figure in M4 comes from a search summary of Littelfuse tables, not a page I read.

## Checks of the checkers
- Re-ran `scripts/intent_rules.py -q` on `state/intent`: 32 failures {R4 3, R6 18, R8 2, R18 3, R26 6}. The FAIL lines match `overnight/checks/intent_rules_d045.txt` exactly (diff 0 lines).
- Seed 1 (copy of the intent dir): Q408 drain and source swapped, so both body diodes point the same way. It was caught by R23 (wiring and three pack-to-pack paths) and by R27 (off-path conducts).
- Seed 2: Q307 drain and source swapped (A1 charge diode reversed). It was caught by R23 (wiring and three pack-to-pack paths) and by R28.
- No rule can see H1 (a dynamic current shift), H2 (a global TS gate), H3 (no OV cut), M1 (EN source of an always-on ideal diode) or M2 (behaviour with EN high). These are design-review items, not netlist rules. R23 / R27 walk default-build gate states only, as the script says of itself.

## Scores
- Electrical correctness, 6/10: pinouts, capacitor rules and isolation topology are right. The firmware-reset charge shift and the stale Dd EN choice are not.
- Protection and safety, 4/10: there is no barrier against a sub-fuse bus fault on cracked MLCCs and no OV cut after the charger. Reverse-pack damage is accepted rather than prevented.
- Thermal, 5/10: board parts pass on paper at 70 C air. The packs in that same air, and their global TS gate, are unresolved.
- Manufacturability, 6/10: four hand-fitted holders with unverified fuse fit, five hand-fitted headers, PAC1954 stock at exactly 500.
- Testability and bring-up, 7/10: EN test pads on every controller, DNP fallback links, a concrete bench list.
- Documentation and traceability, 6/10: good page citations. Pack identities and stale calcs (`mixed_bank`, `idle_budget`) conflict, and the BMS data is missing.
- Schedule realism, 3/10: Gate 1 is unsigned on 3 Dec, capture is planned for 4 Dec and Gate 2 for 5 Dec, and C1 / H1 to H3 need owner decisions and netlist changes first.
