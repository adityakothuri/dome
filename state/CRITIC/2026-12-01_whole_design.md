NOT FIT to sign Gate 1 and start schematic capture. Findings: 2 critical, 9 high, 11 medium, 2 low.

# Whole-design review, Dome A core board, 1 Dec 2026 (before HUMAN GATE 1)

Reviewer: independent critic (pcb-critic role). Artifacts only. Nothing outside `state/CRITIC/` was edited on purpose; one script I ran rewrites a state file (see "Checks of the checkers", item 1; git shows no change).
Scope read: ground truth sections 1, 7, 8, 12, 14 to 16, 18 to 20; `DECISIONS.md` (all); `RISKS.md`; `GATE1_SUMMARY.md`; intent blocks B01, B02, B03, B04, B07, B08 (power and USB parts), B10, B12; calcs `starlink_direct`, `two_pack_a`, `pv_config` (in part), `pv_input` and `charger_bq25756` (in part); both reference studies' check lists; `PACKING.md` rounds 16 to 17; `out/V6_D96_check.txt`; `out/seeded_faults_G2.txt`; `scripts/floorplan_pack.py` (parts), `scripts/intent_check.py` (all); `requirements.json` (by script). Datasheet PDFs opened: BQ25756, LM74502, LM74910-Q1, LM5163, INA228, INA186, TPS56837, LM74700-Q1, PMEG10010ELR.

The short version: the pin-level work is good and I found no wrong IC pin in 108 pins checked at the PDF. The design is not ready because the thing to be captured is not defined. The owner changed the architecture four times in 48 hours (D-021 to D-024). None of it is in the netlist. The battery paralleling circuit required by D-024 does not exist on paper. No floorplan passes on the frozen enclosure outline. Capturing the present netlist would be capturing a board that will not be built.

---

## Findings

### C1 (critical). Packs are joined with nothing that limits or blocks pack-to-pack current, and the battery A stage closes by itself. D-024 is violated by every battery path in the netlist and by the proposed second stage.
Evidence:
- LM74502 datasheet p.1 (SNOSDE5A): "does not have reverse current blocking and is suitable for input reverse polarity protection only." It is the controller of U301 (B03), U401 and U431 (B04), and of the proposed U321 (`two_pack_a.md` section 6).
- `B03_hub.yaml`: BAT_BANK = {Q302.D, R501.1, R401.1, R431.1 ...}. Battery A and both dock ports meet on one copper node through bidirectional switches.
- `B03_hub.yaml` R305 / R308 / R309 / C304: U301 enables itself 0.14 to 0.96 s after the plug loop closes. No voltage comparison, no MCU control (TP303 note: "a firmware disconnect could be added here later").
- `two_pack_a.md` 1.2 [its calc, method checked]: 0.11 to 0.29 V of difference puts 3.45 A (the pack's maximum charge current) into the receiving pack on the zero-ohm bound; 6.6 V (full pack against a pack at cut-off) gives 80 to 204 A, or 36 to 50 A with an assumed 50 mohm per pack. FET SOA at 1 to 7 V is "not shown to be inside the SOA".
- `DECISIONS.md` D-024: circuit "NOT chosen"; `state/calcs/pack_isolation.md` does not exist (checked 1 Dec 20:40).
Why it matters: a lithium pack charged at 10 times its rating by its neighbour, through a FET in its linear region, with only an undocumented pack protection board and a 10 A fuse behind it. This is the one place on the board where a fire is credible. It is also now an owner requirement with no circuit.
What settles it: an owner-approved isolation topology (see answer B), its calc, its critic pass, then the netlist change. Until then B03 and B04 are not capturable.

### C2 (critical for the gate). No floorplan passes on the frozen enclosure outline, three of the failures cannot be cured by placement, and the layout being packed is not the full board.
Evidence:
- `out/V6_D96_check.txt` line 432: `RESULT V6_D96: FAIL (inside, corridors, returns, flow, shared nets)`. D 94 and D 98 also fail (`PACKING.md` R17.1).
- `PACKING.md` R17.2 items 1 to 3: PV header hangs 0.5 mm off the frozen outline; PV_CONN_P 4.05 mohm against 2.38; Starlink round trip 25.28 mohm against 15.0, "structural on this outline".
- `V6_D96_check.txt` line 3: "DROPPED by the layout: b12_boost_a, b13_spares, conn_spare, conn_starlink, conn_starlink_mf2, ui_env". Spares (SPEC B13, CON-005) and the env port (B16, CON-007) are still in the SPEC and the netlist; no decision drops them (D-020 item 2 and GATE1 item 0 are open questions).
- The layout holds the two-stage LM74502 arrangement. Any D-024 circuit adds controllers and FETs to the most crowded strip of the board (see answer B: about 4 more 5 x 6 mm FETs and 4 more controllers for the hardware option).
- Finger room between the five plugs on the 78.5 mm stretch is 2.5 mm and 1.0 mm (R17.1), against the layout's own 3 mm figure.
- The only passing layout (G2, 192 x 112 rectangle) is on an outline the enclosure does not offer.
Why it matters: ground truth 19.1: "HUMAN GATE 1 now includes the floorplan." There is none to approve. A board that does not fit the frozen box is not a board.
What settles it: the D-024 topology first (it changes the module list), then scope decisions (spares, env port), then a layout that passes on envelope v5 or a changed envelope, then seeded faults and a critic pass on that layout.

### H1. The intent netlist offered for Gate 1 is not the design that was decided. Four decisions are unapplied.
Evidence: `GATE1_SUMMARY.md` line 13 "571 components, 292 nets", same as my run of `intent_check.py`; `B12_starlink.yaml` still holds U1202 and the whole boost; `B03_hub.yaml` has one battery input. Full list by reference in answer C.
Why it matters: Gate 1 signs "the intent netlist". Signing this one signs a 30 V boost the owner removed and a single-pack hub. Every later audit (pin audit, N-version diff, netlist diff) would be anchored to a superseded file.
What settles it: apply D-021 / D-022 / D-024 changes to the block files as one reviewed revision, re-run the structural check, critic pass on the changed blocks only.

### H2. PV input: the surge clamp exceeds the charger's absolute maximum, the over-voltage window has 0.4 V of margin on a cold morning, and the real panel is still unknown.
Evidence:
- BQ25756 datasheet p.6 (SLUSEN5A): VAC, ACP, ACN, SW1 absolute maximum 85 V; recommended VAC 70 V (p.7).
- `B02_pv_input.yaml` D201 5.0SMDJ54CA, PV_CONN_P "v: 87.1". 87.1 V is over 85 V. `GATE1_SUMMARY.md` item 4 says so.
- ACOV: R107 / R108 / R109 = 1 M / 63.4 k / 24.6 k, VREF_ACOV 1.184 / 1.2 / 1.206 V (p.8). My calc: trip 52.37 / 53.07 / 53.34 V; release (50 mV hysteresis) about 50.9 V. Design cold Voc 52 V (`pv_config.md` section 1). Margin 0.37 V at the low threshold. If it trips at dawn the charger stays off until the open-circuit voltage falls below about 50.9 V.
- `RISKS.md` R-002 and `pv_config.md` section 0: no panel model, no datasheet, two disagreeing figure sets on file.
Why it matters: the charger IC is a single point of failure with a 0.5 mm QFN that cannot be replaced in the field. A long cable up a tree in the Congo basin will see induced surges.
What settles it: the panel datasheet; the owner's choice between series (sign the D-011 exceptions) and parallel (`pv_config.md` section 12: 33 V TVS, 1 % divider). Parallel removes the conflict on paper. It needs its bench test T1 (buck-boost region near 14 V) and a check of the 12 A shorted-input case against the 10 A fuse and connector.

### H3. Heat: the box cannot shed its load and the charger is built to stop charging at 45 C pack temperature. RISKS R-011 is still open and still rated CRITICAL by its author.
Evidence: `RISKS.md` R-011; `GATE1_SUMMARY.md` item 1 (box sheds about 11 W at 70 C inside, 45 C outside; typical day 9 to 12 W); D-020 item 5 (charger FET 136 C against 130 C on the worst column); `charger_bq25756.md` line 109 (hot threshold placed at 45 C); line 122 (JEITA warm band starts at 32 C). `thermal.md` has not been re-run for the board without the boost and with four packs (file date 30 Nov 04:50, before D-022).
Why it matters: a sealed dark box in tropical sun sits above 45 C for hours at exactly the time the panels deliver. No charge in the hours of best sun means an energy deficit that grows daily. This is my first candidate for field failure.
What settles it: owner decision on the design ambient; a heated mock-up box (the author's own suggestion: one day); `thermal.md` re-run after D-022; a firmware-independent statement of what the charger does between 32 and 45 C (see H4).

### H4. The fallbacks that section 16.4 makes mandatory are missing or do not work.
Evidence:
- Charger fallback (REL-007): no external-charger landing and no disable jumper in `B01_charger.yaml` or `B02_pv_input.yaml` (grep for "Genasun", "external charger", "REL-007", "landing": no hit). JP101 and TP111 isolate and load the charger; they are not a place to land a GV-5 on the PV side.
- Charging without firmware: default FB is the 13.5 V "hold" leg (Q105 off, R113 pull-down). Above 32 C the default JEITA warm setting is 97.6 % of VFB_REG (datasheet p.46, REG0x1C reset 0x57, JEITA_VSET = 10b; warm band from the calc's own table, which I recomputed: T3 at 44.75 % of REGN = 32.4 C with RT1 9.09 k, RT2 226 k, B3380). 13.5 x 0.976 = 13.18 V = 3.29 V per cell. That is below the LiFePO4 charge plateau. A board with a blank or hung MCU in a warm box does not charge its packs to any useful level. EN_MPPT also resets to 0 (p.45).
- Starlink fallback: with the boost gone there is nothing to bypass. If the dish does not run from a sagging 4S pack, the only fallback is an external boost lead on J1201. `starlink_direct.md` 3.2 proposes RILIM 36.5 k: breaker minimum 6.1 A. An external 30 V boost at 66 W and 10.5 V draws 6.98 A (`boost_lm5123.md` figure quoted in `starlink_direct.md` section 0). The proposed breaker would trip the fallback.
- Starlink force-on without firmware (REL-009): "not designed" (`GATE1_SUMMARY.md` item 11). With no boost it is one resistor and one jumper; it is still absent.
- No isolation link between +3V3_AON and the MCU (16.4 lists "3.3 V to MCU"): `B07_always_on.yaml` L701.2 goes straight to the rail.
Why it matters: one spin, no respin time. The ground truth says "one spin means no single point of failure". Charger and always-on buck are both single points.
What settles it: add the landing pads and jumper; decide the no-firmware charge voltage with the warm band in mind; keep the breaker setting compatible with an external boost until the dish bench test is done; add the two small links.

### H5. Starlink direct from the battery (D-022) rests on an unmeasured dish, and the output as netlisted is over its connector rating.
Evidence: `starlink_direct.md` section 0: dish range 12 to 48 V from a relayed spec sheet; "Discharge curve ... NOT on file"; section 4 option A: Micro-Fit 2x2 on 20 AWG at 5.00 A is 114 % of the derated figure; 3.4: R1208 "left OPEN until bench test B1". `OPEN_HARDWARE_REFERENCES.md` section 4: no primary or measured data found anywhere; reports of reboot loops at 12 V and start-up demand between 60 and 100 W, all unverified.
Why it matters: the dish's stated minimum (12.0 V) is inside the pack's working range (12.8 V nominal, less 0.15 to 0.4 V of path drop). The breaker minimum proposed (6.1 A = 73 W at 12 V) is below the highest unverified start-up figure. A trip-and-retry loop every 1.54 s is a plausible first-day result. The owner's decision stands; the risk is that it is ordered untested.
What settles it: bench tests B1 and B3 of that calc on the real dish with a bench supply and a series resistor, before the order, not after. It needs no board. Until then keep RILIM at 24.9 k and choose connector option G or E.

### H6. The battery A input stage is an unproven, home-made protection circuit in series with the only energy source. Its enable margin is a few microamps, and it is about to be doubled and then redesigned.
Evidence:
- `B03_hub.yaml` Q304 note: "My addition, not from a reference design"; D-017: "Eight single-part faults silently remove the protection"; three windows where a reversed pack still meets closed FETs; hot-plug overshoot "about 55 V on the 60 V FET", "not analysed"; pack-side clamp "not yet in the netlist" (`GATE1_SUMMARY.md` section 8; confirmed: no TVS on BATA_F in the block).
- Enable margin, my calc: EN node = Vpack / 3 less I(EN) x (440 k parallel 220 k = 146.7 k). With 5 uA maximum sink (LM74502 p.5) that is 2.33 V at 9.2 V and 1.93 V at 8.0 V. Rising threshold maximum 1.32 V (p.5). Extra leakage that stops the stage from enabling at 9.2 V: (2.33 - 1.32) / 146.7 k = 6.9 uA; at 8.0 V: 4.2 uA. Leakage sources on that node: D305 (PMEG10010ELR: 150 nA max at 25 C, no hot maximum in the datasheet, p.2), C304 4.7 uF X7R (insulation resistance not on file), and the board surface under coating at 100 % humidity.
- Many megohm nodes in protective paths: R306 / R307 3.3 M / 2.2 M, R311 4.7 M, R706 to R708 998 k / 249 k (the block's own note: "1 uA of surface leakage moves the threshold about 1.0 V").
Why it matters: if this stage does not enable, the station is dead with full packs. If it enables when it should not, C1 applies. Humid, hot, unattended for months is the worst environment for microamp-biased protection.
What settles it: the D-024 choice may replace this stage entirely with reference-design ideal-diode circuits; prefer that. If it stays: lower the enable divider impedance by a factor of 5 to 10 (cost about 100 uA per stage, an idle-budget decision), add the pack-side clamp, bench tests B1 / B2 / B7 on a breadboard or dead-bug before the order.

### H7. There is no datasheet for the battery packs. Every pack limit in the design is a vendor-page line relayed through two sessions.
Evidence: no pack file in `state/datasheets/` or `refs/datasheets/` (listing); `two_pack_a.md` section 0 "NOT FOUND: internal resistance, short-circuit current, protection thresholds and delays, charge over-current protection, temperature limits, discharge curve"; NTC beta assumed B3380 (D-015).
Why it matters: R-009 (one pack cannot carry the load), fuse interrupting margin (902 A bound against 1000 A), current sharing, the D-024 design and the TS thresholds all turn on these numbers. The 45 C charge limit is "an assumption" (D-018 item 8).
What settles it: BatterySpace datasheet or an email to the vendor; one hour with a real pack, a meter and a load (internal resistance, cut-off voltage, whether the protection limits charge current).

### H8. `GATE1_SUMMARY.md` is out of date and cannot be signed as written.
Evidence: its own line 3: "DRAFT, not ready for sign-off, and partly out of date (30 Nov, midday)". Section 1 still describes "Starlink Mini (30 V, made by a boost converter)" and "one pack inside Dome A". Section 4 describes the 174 x 97 rectangle. D-024 is not mentioned. The calc table lists `boost_lm5123` as a headline. Item 0 patches in D-022 but the body contradicts it. The claim "Critic on the revision: 0 critical, 4 high, all acted on" predates D-021 to D-024.
Why it matters: hard rule 10 (honest reporting). The owner signs what this page says.
What settles it: rewrite after C1, C2 and H1 are closed.

### H9. Schedule: the Dec 8 order date cannot be met, and no new date has been given to the owner.
Evidence: section 15 of the ground truth: "If any slips, tell the human immediately with the new projected date and what you will cut." `PROGRESS.md` says "AT RISK" five times (lines 70 to 139) and never gives a date or a cut list. See answer F for my estimate.
What settles it: a dated re-plan with a cut list, in `DECISIONS.md`, today.

### M1. The floorplan checker lets the layout under test set its own scope, and many of its limits are the author's figures.
Evidence: `floorplan_pack.py` line 428: `dropped = set(L.get("dropped", []))` (L is the layout file); line 463 reports it and passes. Lines 106 to 109, 545, 633, 785 to 867, 1033, 1083, 1135 to 1161: twelve limits marked "my figure" (hot blocks 3 mm apart, quiet parts 10 mm from switch nodes, PV pads 3 mm from low-voltage pads with "creepage for 60 V coated is NOT SET in the SPEC"). `REQUIRED` (line 113) is a hand-typed bus list, not derived from the intent netlist. No seeded-fault run exists for V4, V5 or V6 on the real outline with the current generator (`PACKING.md` line 6); `seeded_faults_G2.txt` is on the G1 rectangle. D-023: the ground truth's flow rule is downgraded to a warning pending the owner. Details in answer D.

### M2. The only automated gate on the intent netlist is a bookkeeping check.
Evidence: my seeded faults on a scratch copy (see "Checks of the checkers"): swapped SRP / SRN on the BQ25756, flipped polarity on dock header J401, FB resistor changed tenfold: all PASS. Only an orphaned pin was caught. The section 20.4 electrical rule scripts (EN default, I2C collisions, 3.3 V pad on a 5 V net, decoupling) do not exist in `scripts/`.
Why it matters: "intent_check PASS" in the gate summary reads stronger than it is. Pin correctness rests on the human-style audits alone.
What settles it: write the 20.4 rule scripts against the intent netlist now; they carry over to the schematic netlist unchanged.

### M3. Calcs stale against D-021 to D-024.
- `boost_lm5123.md`: void (no boost). Still feeds `derating.md`, `thermal.md`, `idle_budget.md`, `gpio_map.md`.
- `thermal.md` (30 Nov 04:50): includes boost loss, one bar pack. `starlink_direct.md` 7.1 patches the budget but the file itself is not re-run.
- `idle_budget.md` (30 Nov 01:31): one battery stage, boost present. A second stage adds 68.6 / 91.4 uA (`two_pack_a.md` section 0). Worst case was already over the 1 mA of PWR-010.
- `derating.md`: 130 rows, 17 fail, 13 not found; rows for the boost parts are dead, rows for the second stage and the new Starlink connector are missing.
- `battery_side.md`, `battery_input_stage.md`, `low_voltage.md`: single battery input, PR-CU-R567 bar pack, boost minimum 8.77 V corner.
- `port_switch.py`: still the SQJA36EP constants although Q401 / Q402 / Q431 / Q432 are now BSC014N06NS (the block file says so itself, `B04_ports.yaml` Q401 note).
- `charger_bq25756.md`: R114 16.5 k (3.0 A) against the proposed 22.6 k; pack list changed.
- `gpio_map.md`, `i2c_map.md`: SL_BOOST_EN and SL_PG freed; inputs for a second A pack (presence, NTC, per-pack current if D-024 needs it) not allocated.
- `trace_widths.md`: IPC-2221 formula, no 6 A row, IPC-2152 check "not done" (GATE1 section 5). `layer_count.md` argues 4 layers partly from the boost.
- `pv_cold_voc.md`, `pv_input.md`: valid for series only.

### M4. `requirements.json` no longer matches the design and has no requirement for D-024.
Evidence (script output): 172 requirements, `passes` null on all. Stale against D-022: PWR-008, PWR-009, PWR-019, PWR-020, PWR-033, REL-008. Contradicted by proposals not yet ruled on: PRT-003 (15 A fuse), CON-001 (2 circuits per polarity), PWR-003 (8 A ceiling), PWR-024, SNS-005. No requirement text matches "packs must not charge each other". `verify_by` is the same sentence for most PWR rows ("schematic review + datasheet page ... + netlist diff"): not a test with a pass criterion. Hard rule 2 forbids rewording; the superseding decisions must be linked per requirement instead.

### M5. Negative-going PV surge in daylight is not analysed; the path runs through the charger's body diodes and takes the VAC pin below its limit.
Evidence: `pv_input.md` line 50 treats the negative surge with Q201 off ("clamp 87.1 V against 100 V"). In daylight Q201 is on. Its gate discharges through R201 parallel R202 = 90.9 k against Ciss 2.1 to 2.7 nF (`bsc070n10ls5.md` line 46): 0.19 to 0.25 ms [calc], against a microsecond surge front. With Q201 on, PV_NEG = GND, and PV_POS is clamped at about two diode drops below GND by Q102 and Q101 (`B01_charger.yaml`: GND - Q102 - CHG_SW1 - Q101 - CHG_VIN - R101 - PV_POS). The bidirectional TVS (breakdown about 60 V) never conducts. VAC pins 32 / 33 sit directly on PV_POS; absolute minimum -0.3 V (p.6). The seven polarised polymer input capacitors see the same reverse voltage once discharged.
Why it matters: half of all induced surges are negative-going. Probably survivable for small ones (the capacitors absorb 3.8 mC at 36 V first), not shown for large ones.
What settles it: a line in the calc; likely a Schottky from GND to PV_POS at the connector, or the D103 position fitted, or series resistance in the VAC pin feed if the datasheet allows it.

### M6. Dock header polarity is stated two ways in the same file.
Evidence: `B04_ports.yaml` J401 and J431 `note`: "pin 1 = port +, pin 2 = GND"; the nets: `P1_PORT: [Q402.D, D401.1, J401.2 ...]`, `GND: [J401.1 ...]`; the comment above says "RESOLVED ... circuit 1 = GND, circuit 2 = port +". The nets and the comment agree; the part note is the old text.
Why it matters: the harness drawing and the footprint pin 1 check will be made from these notes. A reversed dock harness puts -14.6 V on a port.
What settles it: one sentence fixed in the block file before capture; "CONFIRM ON THE FOOTPRINT" items for J301, J401, J431, J201, J1001 closed against the Molex drawing.

### M7. Pi rail: no over-voltage protection, and 16 to 17 mV of margin at the header.
Evidence: `B10_pi.yaml`: U1001 TPS56837 from VLOAD (up to 14.6 V, 26 V at the clamp), LM74700 ideal diode, no eFuse. `GATE1_SUMMARY.md` item 8: header 4.86 to 5.23 V, "The Pi loses the over-voltage cut-off the SPEC's eFuse would have given". A shorted high-side switch in the buck puts the bank voltage on the Pi and the NVMe.
What settles it: owner ruling (item 8), or a 5.6 V-class crowbar or OVP switch; measure the header voltage at 5 A on the first board.

### M8. The charger's TS pin leaves the board unprotected, and four packs share one TS pin.
Evidence: `B01_charger.yaml` CHG_TS note: "Abs max 6 V; NOT protected against the NTC lead touching a pack terminal"; J101 pin 1 = TS node. The NTC is taped to a pack by hand next to the pack's own terminals. `two_pack_a.md` section 4: one TS pin for four packs; the second A pack by a comparator "bench check needed", the wings by firmware only.
Why it matters: one slipped lead kills the charger IC (single point, not field-replaceable). With firmware down, nobody watches three of the four pack temperatures.
What settles it: the series-resistor-and-clamp network already designed for the wing leads (`wing_ntc.md`) applied to J101 with the divider error recomputed.

### M9. The reference-design check lists are not in the netlist.
Evidence: `VENDOR_REFERENCE_DESIGNS.md` lists 18 checks, `OPEN_HARDWARE_REFERENCES.md` 18; the triage `refs/CAPTURE_CHECKLIST.md` (seen, not reviewed) proposes 8 added parts and leaves 2 calcs, 2 bench items and 2 owner items. None is applied. Vendor item 4 (no clamp at the LM74910 input; D301 is in another block, behind 1 mohm and a FET pair) and open-hardware item 2 (no pre-charge when the load disconnect closes onto the Pi and Starlink input capacitors) need numbers before capture.

### M10. Idle current is over the 1 mA requirement on paper and will rise.
Evidence: `GATE1_SUMMARY.md` item 6 (worst case 532 to 1,226 uA before 1.09 mA of polymer leakage); second stage +68.6 / +91.4 uA; any D-024 ideal-diode controller adds its own. PWR-010 stays unmet or needs rewording by the owner.

### M11. Values and parts still "TBD" or placeholder in blocks offered for sign-off.
Evidence: R802 "TBD (no sourced value)"; R1801 / R1802 "TBD"; R1208 open; J201 no LCSC number (my `intent_check` run: "NOTE no LCSC number: J201"); snubber R135 / R136 / C132 / C133 "placeholder value"; F201 "STILL OPEN FOR DECISION"; F301 holder height "a bound, 8.4 to 15.0 mm ... buy and measure before the footprint is frozen"; thirteen rating-deciding parts "proposals, not approved" (`GATE1_SUMMARY.md` section 8); Maxnetic footprint unverified (item 16).

### L1. `scripts/intent_check.py` writes `state/intent_netlist.yaml` on every run, before it reports, even when it fails (line 92 comes before line 98). A check should not rewrite the artifact it checks; a failed run leaves a netlist on disk built from faulty blocks.

### L2. The service USB-C does not power the MCU (`B08_mcu.yaml` MCU_USB_VBUS: "not a supply of this board"). Flashing needs battery or PV present. Fine by design; it must be in BRINGUP.md, and it means a board with a dead always-on buck cannot even be interrogated.

---

## Answers to the brief's questions

### A. Is the architecture sound for an unattended tropical deployment?
Sound in outline, not in the battery section.
- Charger: BQ25756 with hardware-strapped voltage and current (FB and ICHG legs switched by FETs, not registers) is the right idea: a watchdog reset cannot change them. Weak points: clamp over the absolute maximum (H2), TS and JEITA defaults that under-charge when warm (H4), 45 C stop (H3), one TS pin for four packs (M8).
- Battery paralleling: not sound. Hard parallel of 2 to 4 packs with bidirectional switches, self-closing on A (C1). Sharing depends on tin contact resistance (0 to 10 mohm each against 16 mohm of path).
- Load switching: sound. Load disconnect, LM74910 breaker with ideal diode on the dish, latched hardware trip on the ports, pull-downs on every enable, sized for the RP2350 pad erratum.
- Supervisor: sound as hardware (reset supervisor, RTC, always-on buck from battery or PV). It is a single point with no bypass, and the no-firmware state does less than the summary implies (H4).

Three most likely field failures:
1. Heat. Box above 45 C in sun: charger suspended or in the reduced-voltage band during the best charging hours; energy deficit; dish and Pi shed until the station is mostly off (H3, H4).
2. Battery path. Contact resistance drift on tin Mini-Fit contacts and dock pins in humid air skews sharing; one pack hits its 7 A protection under dish + Pi; the rest follow; brown-out loop. Or a megohm-biased enable stops a stage from closing (H6). Or packs exchange current after a wing is swapped (C1).
3. PV-side surge or wiring event on the long tree cable: clamp above the IC limit (H2), daylight negative surge through the power stage (M5), a series string put on a board fitted for parallel.

Three most likely first-spin bench failures:
1. Charger does not charge as expected: TS divider with an unknown NTC beta puts it in a fault or warm band; ACOV / ACUV window; buck-boost transition region if the panels go parallel; power-stage layout on a U-shaped 4-layer board with long returns (PV to battery path 366 to 395 mm in the current layout).
2. Dish trips the breaker or will not boot at battery voltage through the path drop (H5).
3. A battery or port switch does not turn on or chatters: the custom enable, bypass and clamp network of the A stage, and the LM74502 OV pin used as a logic input (vendor check 11: no TI document shows that use).
Close fourth: Pi under-voltage warnings at 5 A (M7).

### B. D-024: which circuits violate it, and what classes of solution exist
Violators today: U301 / Q301 / Q302 (B03, battery A stage); U401 / Q401 / Q402 and U431 / Q431 / Q432 (B04, dock ports); the node BAT_BANK itself (all packs on one copper); the proposed U321 / Q321 / Q322 (`two_pack_a.md` section 6). Not violators: U601 (loads only), U1201 (ideal diode toward the dish), the charger (four-switch stage blocks battery to PV with EN_REV = 0).

The requirement has two readings and the owner should say which: (i) no bulk transfer or inrush between packs; (ii) no current from one pack into another, ever. Packs in hard parallel always exchange small currents as the load changes, so reading (ii) rules out a common bidirectional bus.

Classes, my view:
1. Procedure and firmware only. Keep the switches; give the A stages an MCU enable and a pack-side voltage sense like the ports; close a pack only within 0.2 V of the bus. Cost: about 4 dividers, 2 buffer channels, 2 to 4 MCU pins, no power parts. Meets reading (i) while firmware is alive. Does not meet (ii). Fails open questions: blank MCU (A stages must then default open, which breaks "charge with no firmware"), and recovery of a pack from cut-off.
2. Two buses with a diode per pack per direction. Discharge bus: each pack feeds the loads through its own ideal diode. Charge bus: the charger feeds each pack through its own ideal diode plus a blocking FET (a body diode alone would feed a reversed pack). Hardware guarantee for reading (ii), independent of firmware. Cost per pack: 3 FETs and 2 controllers against 2 FETs and 1 controller today; for four packs about 4 more power FETs, 4 more controllers and their passives, roughly 400 to 600 mm2 before routing, on a board with no passing floorplan. Side effects to design for: the bank shunt no longer sees net current in one place (INA228 must move to the common return or become two); the charger's sense point changes; on discharge the highest pack carries the whole load until it sags to the next, so the 7 A pack limit (R-009) comes back even with four packs present; ideal-diode controllers add standing current. Reference designs exist for this class (vendor study check 2), which is a strong reason to prefer it over another home-made stage.
3. One pack at a time, break before make. No cross current by construction. Fails at once: one pack cannot carry dish + Pi (7 A).
4. Fewer packs on the board. D-022 allows dropping one A pack. One A pack plus two wings is still a paralleling problem; it only shrinks class 2 by one channel.
5. A converter per pack. Out of reach for area, cost and date.
Recommendation to the owner: class 2 if reading (ii) is meant; class 1 only with a written exception that small equalising currents are accepted and that a blank MCU leaves A's packs disconnected. Either way the D-017 stage should be re-examined rather than copied: an ideal-diode controller is itself a reverse-battery protector on the discharge side.

### C. Stale or inconsistent netlist items against D-021 to D-024
- B12 (D-022): remove U1202, Q1203, Q1204, L1201, R1212 to R1225, C1209 to C1211 (one stays), C1213 to C1236 except as `starlink_direct.md` section 1 lists, TP1203, TP1204, nets SL_SW / SL_30V / SL_BOOST_EN / SL_PG / SL_VCC and the rest of the boost. Change R1203, R1204, R1205, R1226, R1227, D1204, JP1201 (three-pad to two-pad), J1201 (part), D1201 position. R1208 open. Status line still says "30 V synchronous boost".
- B03 (D-021 / D-022 item 5 / D-024): single J301 / F301 / U301 stage; needs the second input (J321, F321 and its stage) or the D-024 replacement. Notes still say 20 AWG, 8 A, 7.3 A, CU-JAS351 / PR-CU-R567 (the pack is now LF-H, 18 AWG, 7 A). No pack-side clamp. R501 / U501 position depends on the D-024 topology.
- B04 (D-024, `mixed_bank.md`): U401 / U431 topology; wing pack type; J401 / J431 note (M6); a third NTC input if hardware option H3 is taken.
- B01 (D-021): R114 16.5 k and R115 10 k (proposal 22.6 k / 8.66 k); J102 and the A2 temperature comparator (U102, R141 to R145) absent; TS lead protection absent. If panels go parallel: R107 to R109.
- B02 (D-022 item 2): D201 if parallel; silkscreen note.
- B08: MCU pins SL_BOOST_EN, SL_PG freed; new signals unallocated; R802, R1801, R1802 TBD.
- B13, B16 (scope): in the netlist, dropped by every V-series layout, no decision.
- `_shared.yaml`: BAT_BANK / VBAT_SYS current notes.
- Outside the netlist: `SPEC.md` still names the CU-K157, the L shape, 30 V, 3 ports (not to be edited without approval; the approval list must exist).

### D. Is the floorplan checker a trustworthy gate?
For geometry on a given module set: reasonably. The stored seeded-fault run catches 40-odd faults on G2, and the author records where a seed was replaced rather than hiding it. For "this board can be built and works": no. A layout can pass and still be wrong in these ways:
1. Scope. The layout lists what it drops and the checker accepts the list (M1). V6 passes `modules` without spares and env port.
2. Module truth. Checks run on module boxes and corridor rectangles. If a module file is wrong (footprint, pad net, missing part from the D-024 or reference-list changes), every check is wrong with it. Modules were built from the pre-D-024 netlist.
3. Rectangles are not copper. No real DRC, no via count from a router, no plane splits from real anti-pads. `returns` already reports the bottom ground cut into 4 regions by buses; with real clearances it gets worse.
4. Limits without a source ("my figure"), including the PV creepage figure, hot-block spacing of 3 mm, and the lane-length rule. Budgets for the `flow` electrical test "are not all from calcs" (D-023).
5. No thermal check beyond spacing and lid-block presence. The heat path (lid blocks, pedestal) is geometry only.
6. No power-stage check: hot-loop area against the EVM (19.3) is not in the 34 checks; the charger module's internal arrangement is trusted from `cluster_check.py`.
7. Assembly reality: latch finger room is reported in prose, not failed (2.5 and 1.0 mm in V6 with `stretch` PASS at "1.0 mm or more between neighbours"); hand-soldering access to through-hole header rows; fuse holder height is a bound, not a drawing value.
8. The bus list `REQUIRED` is typed by hand; a new supply net (a charge bus for D-024) is not required until someone adds it.
9. No seeded-fault run on the outline and generator actually in use (V4 to V6).
10. The mega prompt's flow rule is switched to a warning (D-023, owner ruling pending); V6 shows 10 warnings, worst path 395 mm for 130 mm straight.
Treat a PASS as "necessary", and require the KiCad placement with courtyards and DRC to confirm it before routing.

### E. What must be true before schematic capture starts (in order)
1. Owner rulings recorded in `DECISIONS.md`: D-024 reading and topology (answer B); panels series or parallel; scope (spares, env port, one or two packs in A); main fuse 10 A or 15 A; D-023 flow rule; charger default with no firmware; reversed-battery exception.
2. Pack datasheet (or one hour of measurements on a real pack) and the panel datasheet on file.
3. `pack_isolation.md` written, critic-reviewed, approved.
4. Block files revised for D-021, D-022, D-024 and the capture check list; M6 and M11 text fixed; structural check PASS; independent critic pass on B01 (changes), B03, B04, B12.
5. Calcs re-run where they set a rating: thermal, idle budget, derating, battery side, port switch (new FET), charger values, GPIO map.
6. A floorplan that passes on the frozen envelope with the revised module set and the full approved scope, seeded faults on that outline, critic pass.
7. `GATE1_SUMMARY.md` rewritten; schedule re-plan with dates and cuts; owner signs Gate 1.
Can wait until capture: LCSC numbers for hand-fitted connectors; snubber placeholder values (DNP); silkscreen text; showcase items; hierarchical sheet pin question (R-003); the 20.4 style checker.
Can wait until the bench (but must be listed in BRINGUP.md now): NTC beta and TS thresholds in degrees; LM5163 burst behaviour; LM74502 OV pin as a logic input; RP2350 stepping; AudioMoth current; real idle current; night back-feed measurement.
Must NOT wait for the first board, because it needs no board and decides parts: the dish at 12 to 14.6 V through a series resistor (H5); pack-to-pack current between two real packs at a known voltage difference (C1, H7).

### F. Schedule realism
Ground truth dates: Gate 1 Dec 2, Gate 2 Dec 5, Gate 3 and order Dec 8, boards Dec 17 to 19, deploy Jan 4.
- Gate 1 on Dec 2: not possible. Open at 20:40 on Dec 1: the D-024 circuit and its calc, three unapplied decisions, a floorplan (17 packing rounds since 30 Nov, none passing on the real outline, three failures needing enclosure or netlist changes), two datasheets, and about 20 owner rulings. Earliest credible: Dec 4 to 5, and only if the owner rules on item 1 of answer E on Dec 2 and the scope is cut.
- Gate 2: about 600 components over 10 to 12 sheets, drawn to section 18 by explicit coordinates, with 100 % pin audit, cold-read tests and netlist diff: 3 to 4 working days after Gate 1. Dec 8 to 9.
- Gate 3: placement by plan, routing of a 100 V buck-boost and a 5 A buck on a U-shaped 4-layer board, DRC by two tools, six persona reviews, footprint audit, human engineer review twice (not the agent's to schedule): 5 to 7 days. Dec 14 to 16.
- JLC assembled, expedited, plus hand-fitted Molex headers and fuse holders: boards about Dec 24 to 29.
- That leaves 4 to 9 days, across the holidays, for bring-up, firmware integration, a 24 h soak and a forced flat-battery recovery that the plan gave 14 days.
Jan 4 is reachable only with cuts made now: spares and env port out (already out of the layout), one decision on packs that avoids a new custom circuit (class 2 from reference designs, or fewer packs), rail LEDs and silk art out, and the two no-board bench tests run this week in parallel. If the owner wants no cuts, the honest date for the order is mid-December and for a burned-in unit mid-January.

---

## What I verified and found correct
- BQ25756 U101: all 37 pins (36 + pad) against Table 4-1, datasheet p.3 to p.5. SRP / SRN and ACP / ACN on the correct sides of R102 / R101. NC pins 15, 16, 31 left open. VAC on both 32 and 33.
- LM74502 U301 / U601 / U401 / U431: 8 pins against p.3; OV to ground where unused (p.3); EN rising 1.16 / 1.24 / 1.32 V, OV rising 1.165 / 1.25 / 1.333 V (p.5).
- LM74910-Q1 U1201: 20 connected pins and 4 NC against Table 5-1 (p.3, p.4): A on the source of the ideal-diode FET, C and VS on the common drain, OUT on the source of the disconnect FET, CS+ through RSET from the common-drain end, CS- at the FET end.
- LM5163 U701: 8 pins + pad (p.3); EN abs max 100 V; bootstrap 1.5 to 2.5 nF limit against the 2.2 nF C0G (p.4).
- INA228 U501: 10 pins (p.3); IN+ on the bank side so positive = discharge.
- INA186 U402 / U432 (DDF): VS 1, ENABLE 2, REF 3, OUT 5, IN+ 7, IN- 8; inputs to 42 V abs with respect to ground.
- TPS56837 U1001: 10 pins (p.3). LM74700-Q1 U1002 (DBV): 6 pins (p.3), VCAP capacitor to ANODE.
- Recomputed and agreed: charge voltage 13.49 V / 14.22 V from R110 / R111 / R112 and VFB 1.536 V; ICHG 3.03 A at 16.5 k and 8.03 A at 16.5 k parallel 10 k with KICHG 50 (48 to 52: 2.9 to 3.2 A and 7.7 to 8.4 A); ILIM 6.97 A (KILIM 50 at 2 mohm, scaled to 5 mohm; datasheet text confirms the 2 mohm reference); ACUV 13.6 V; TS thresholds 0 C and 45 C with B3380; always-on 3.30 V and UVLO 7.51 V; Pi set point 5.160 V; port trip +/-10.01 A; LM74910 breaker 12.02 A today and 8.20 A at 36.5 k, fast trip 15.25 A, UVLO 9.23 V.
- The built `intent_netlist.yaml` is byte-identical to a fresh build from the block files (git diff empty after my run).
- Earlier critic fixes present in the blocks: D305 and R313 on the enable node; 4.7 k pull-downs on every enable I looked at (R601, R409, R410, R1007, R1211, R1220, R113, R116, R122); D1204; isolation links JP101, JP1002, JP1201.
- Topology: charger output lands on the battery side of the load disconnect; loads see 0 V with U601 off (body diodes oppose); the four-switch stage's Q104 body diode blocks battery to PV.

## What I could not verify
- RP2350B pins (not opened; 8 GB machine, large PDF). B13, B14, B15, B16, B17 blocks. `footprints.md`, `OPEN_PARTS.md`, `CAD_SYNC.md`, `mixed_bank.md` beyond its headings, `SPEC.md` line by line.
- `thermal.md`, `derating.md`, `idle_budget.md`, `pi_rail.md`, `battery_input_stage.md` numbers: not recomputed; I only checked whether they match the decisions.
- The packing scripts were not run (instruction: a layout worker is active). I compared stored outputs with the code only. The SVGs were not looked at as pictures. The enclosure envelope files were listed, not checked against `outline_V6.json`.
- Full closure of every finding in the ten earlier critic reports: sampled only (listed above).
- Any outside source. No web search was made in this pass; every fact is from a PDF or file in the repo. Starlink Mini behaviour, IPC-2152 widths, JLCPCB capability and Type-C Rd values remain unverified.
- X7R insulation resistance of C304 and hot leakage of D305 (no figure on file), so the 6.9 uA margin in H6 is a margin, not a predicted failure.
- Whether SRC of the port LM74502 may sit a few millivolts above VS during pack-to-bus current (abs max "SRC to GND ... V(VS)", p.4): about 10 mV at 7 A through Q401; not analysed anywhere.
- The reverse-PV state of the VAC pin with Q201 off (microamp leakage through R201 and D202): looks benign, not computed.

## Checks of the checkers
1. `scripts/intent_check.py`, run once on the real tree: PASS, 571 components, 292 nets, 1535 pins. Disclosure: this script writes `state/intent_netlist.yaml` (line 92). I did not know that before running it. `git status` and `git diff` show the file unchanged.
2. Seeded faults on a scratch copy of `state/intent/` (copy deleted afterwards):
   - SRP and SRN pins of U101 swapped: PASS (missed).
   - R601 removed from LOAD_EN: FAIL, "pin R601.1 is on no net" (caught, as an orphan pin, not as a missing pull-down).
   - J401 polarity flipped: PASS (missed).
   - R111 32.0 k changed to 3.20 k: PASS (missed).
3. `floorplan_pack.py`: read, not run. `dropped` is taken from the layout (line 428). Stored `seeded_faults_G2.txt` read: every listed fault CAUGHT or marked REPLACED / NOT APPLICABLE with a reason; it is for outline G1, not V6. No seeded run exists for V4 to V6 beyond `seeded_faults_V4.txt` (not read).
4. Stored `out/V6_D96_check.txt` agrees with `PACKING.md` R17.1 (29 of 34, same five failing checks).
Scratch files were kept in the session scratch directory, not under `out/`, because another worker is writing there; they are deleted.

## Scores (out of 10)
- Electrical correctness: 5. Pins and set-points check out; the battery section's architecture is undefined.
- Protection and safety: 4. Uncontrolled pack-to-pack current, clamp over an absolute maximum, unproven custom reverse-battery stage.
- Thermal: 3. Open critical risk, stale calc, charge stop at 45 C in a box that runs hotter.
- Manufacturability: 4. No floorplan on the real outline; hand-fitted headers and holders; 1.0 to 2.5 mm between latching plugs.
- Testability and bring-up: 6. Test points, dummy-load pads and isolation links are there; fallbacks are not.
- Documentation and traceability: 6. Sources cited to the page almost everywhere; the gate summary and requirements lag the decisions by two days.
- Schedule realism: 2. Order date not reachable; no revised date on record.
