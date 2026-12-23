**Verdict: NOT FIT for Gate 1 sign-off of the fallback additions (b3d0287) or of B12 round 2 (8ba288c); the rebuilt checks (aaecae7) are FIT as a drift guard on what `rules.yaml` lists and NOT FIT as the gate for the fallback parts. Findings: 1 CRITICAL, 4 HIGH, 8 MEDIUM, 6 LOW.**

# Fallbacks in B01 / B02 / B07, B12 round 2, and the rebuilt rule checks, 2 Dec 2026

Scope: (1) commit b3d0287, `state/intent/B01_charger.yaml`, `B02_pv_input.yaml`, `B07_always_on.yaml`, `state/calcs/ts_lead_protection.md` / `.py`; (2) commit 8ba288c, `state/intent/B12_starlink.yaml`, `state/DECISIONS.md` D-027; (3) commit aaecae7, `scripts/intent_rules.py`, `intent_lib.py`, `intent_check.py`, `intent_seed_faults.py`, `netlist_diff.py`, `state/intent/rules.yaml`, `overnight/checks/`. Artifacts only. Nothing outside this file was edited. Not reviewed, as instructed: `pack_isolation_a2.*`, `starlink_kick.*`, `pv_negative_surge.*`. The tree moved during the review (ec64962, 7ab88cb, bd98239, 7716292, 7946c57 landed after aaecae7). Commit 7946c57 changes B12 again (clamp moved to SL_VIN, Q1203, C1210, damping footprints): NOT reviewed here; B12 was read as committed in 8ba288c.

The KiCad schematic holds none of these parts (`grep -c 'LM74910\|BQ25756' kicad/dome-a-core/*.kicad_sch` = 0). "ERC 0->0, DRC 1->1" in the three commit messages says nothing about them.

## Findings

### C1 (critical). The external-charger landing is drawn for a charger type the named charger is not. A Genasun GV-5 landed as the TP203 / TP112 notes describe puts the PV string straight across the battery bus.
Evidence:
- `B02_pv_input.yaml` TP203: pad 1 = PV_POS, pad 2 = GND "on purpose"; note: "land the PV + and PV - wires of an external solar charger here; the panel stays plugged into J201". `B01_charger.yaml` TP112: pad 1 = VBAT_SYS, pad 2 = GND. Both blocks: GV-5 terminal arrangement and input limit "UNVERIFIED (no datasheet on file)". The B02 comment itself says a charger with common PV+ and battery + "cannot be landed at all".
- Genasun GV-5 manual rev 4.1 (2021), p.5: "Never connect the panel negative to the battery negative, as your batteries may be damaged. Note: In the GV-5, the positive side of the battery is connected internally to the positive side of the solar panel." p.7 table: Max Input Voltage 27 V; Recommended Max Panel Voc at STC 22 V; rated charging current 5 A; battery temperature compensation disabled on Li models. Source: https://sunforgellc.com/wp-content/uploads/2022/04/GV-5_Manual-rev.4.1-2021-2022_PD.pdf (fetched 1 Dec, text extracted with pdftotext).
- Ground truth 16.4 names this charger. `requirements.json` REL-007 is CRITICAL.
- Path with a GV-5 on the pads [my trace from the block nets]: panel + -> J201.3 -> F201 -> PV_POS -> TP203.1 -> GV-5 internal positive bar -> TP112.1 -> VBAT_SYS -> R501 -> pack +. Pack - -> GND -> Q201 (gate at 12 V from PV_POS through R201, so ON) -> PV_NEG -> J201.1 -> panel -. No regulating element is in that loop. TP203.2 and TP112.2 are both GND, which is the connection the manual forbids.
- The string is 36 V nominal, 52 V cold (`rules.yaml` operating_points; `charger_bq25756.md` 4b), against the GV-5's 27 V limit. String Isc 6 A is under F201 (10 A), so the fuse never opens.
Why it matters: a field technician with a failed BQ25756, the ground truth's charger and this board's own notes connects a 36 to 52 V source at 6 A to a 14.6 V bank with no charge termination. When the pack protection opens, the bus rises into D301 (breakdown 17.8 to 19.7 V, `B12` D1204 note for the same part): about 6 A x 19 V = 110 W continuous in an SMC TVS [calc], and 26 V-class parts on VBAT_SYS behind it. The GV-5 itself is over its input limit by 9 to 25 V. The fallback that is meant to save the deployment can end it with heat.
What settles it: an owner decision on which external charger is the fallback for a 36 V string (terminal commonality and maximum Voc read from its manual and filed in `state/datasheets/`), then pads drawn for that charger. For any common-positive unit the panel cannot stay on J201: only the battery pair lands on the board. Until then the TP203 note must not tell anyone to land a charger there. No bench test is needed to decide this; the manual is enough.

### H1 (high). C1 of the 2 Dec B12 review is reduced, not closed: the breaker is now under the header's full figure but still above the 80 % rule, above the main fuse once the Pi is counted, and above anything known about the dish cable and plug.
Evidence (values recomputed from `lm74910-q1.pdf` eq. 3 p.19 / eq. 11 p.32, eq. 6 p.22, thresholds p.7, p.8; R1201 2 mohm, R1202 49.9R, R1204 36.5 k, R1203 499R):
- Breaker 6.11 / 8.20 / 10.39 A, fast trip 11.13 / 12.62 / 14.60 A. Agrees with the block and `starlink_direct.md` 3.2. Fast-trip minimum is above breaker maximum: last review's L1 is closed.
- Header: Molex PS-45750-001 rev D2 p.9, wire-to-board, dual row 2 circuits, 18 AWG: 10.5 A; p.7 lists the 5569 right-angle header. Confirmed. 5.00 A is 60 % of the derated 8.4 A: INT-003 met at the design load. Breaker maximum 10.39 A is 99 % of the full figure and 124 % of the derated figure. The same page: figure is for a 30 C rise over room ambient, "PCB trace design may greatly affect temperature rise results". `calcs/trace_widths.md` has no row for SL_VIN / SL_OUT at 10.4 A (grep: none). In 63 to 66 C air a contact held at 10.4 A sits at 93 to 96 C against the 105 C tin limit (p.12) [calc].
- Main fuse: F301 is 10 A (`B03_hub.yaml` line 13). Re-rating about 95 % at 60 C (`fuses_lowprofile.md` line 42). Breaker maximum plus the Pi (2.1 to 2.6 A) = 12.5 to 13.0 A = 132 to 137 % of the hot fuse [calc]; the sheet's 135 % row opens in 0.75 to 120 s. A typical part (8.2 A) plus the Pi is 10.8 A = 108 %. The block says "NOT shown: that F301 holds". BATA_P is declared at a 7.3 A pack limit with a 7 A polyswitch (`B03_hub.yaml` line 94): one A pack alone cannot feed a fault at the breaker minimum plus the Pi.
- Outside the board: the dish cable gauge and the barrel plug's current rating are not on file (`starlink_direct.md` section 4, Q3). The breaker minimum is 6.11 A.
- The HCS terminal for 18 AWG and its insulation range are not on file (J1201 note).
- Breaker minimum 6.11 A against 60 W at the ladder's lowest opening voltage, 6.96 A (R1208 note): on a low bank with firmware absent the breaker trips and retries every 1.54 s before the ladder opens. R1208 is still "OPEN until B1".
Why it matters: the likeliest field fault (resistive fault at the outdoor plug, 6 to 10 A) is still carried for ever by the switch on most parts. On a high-window part with the Pi running it opens the main fuse within two minutes: the station is dead until someone replaces a fuse, where a breaker trip would have recovered by itself.
What settles it: a table in `starlink_direct.md` with breaker maximum + other bus loads against F301 hot, per pack count; the dish cable and plug rating; the 18 AWG HCS terminal; a `trace_widths.md` row at 10.4 A; bench tests B1 and B3 on the real dish (no board needed). C1 can be called closed when the breaker maximum plus the Pi is under the fuse's hot 110 % point or the owner accepts that the fuse may open first.

### H2 (high). D-027 puts three identical 2-circuit Mini-Fit headers on the board (J401, J431, J1201). Ground truth 1.3 and INT-004 forbid it, and the "no harm" argument rests on a dock-port circuit that is being replaced.
Evidence: J1201 note: "SAME PART AS THE DOCK PORTS ... INT-004 ... is NOT MET"; D-027 is "agent's choice on the review branch; needs Adi". Ground truth 1.3: "Plugging any harness into the wrong socket must be mechanically impossible". The mix-up check (`starlink_direct.md` section 4) uses the PWR-028 port behaviour of 30 Nov; D-024 / D-026 item 2 and `pack_isolation_a2` change that circuit. "Both claims are untested: bench test B7."
My trace of the wing pack on J1201 with the 8ba288c nets: pack + on SL_OUT, through JP1201 and Q1202's body diode to SL_CD; Q1201's body diode blocks toward VLOAD; the LM74910 is powered from the pack through VS. No path to the bus: agrees with the block. The pack then sits on a node with no fuse, no shunt and D1201's leakage (1 mA at 25 C, 50 mA at 100 C at 40 V, `ss54.md` figures in the block), reads as "output on" at SL_VOUT_SENSE, and is not charged. The Molex header drawing SD-5569-002 p.1 note 9 also says connectors are not to be mated or unmated live.
Why it matters: a technician swapping packs in the forest gets a station where one pack silently does nothing and the dish does not start. `rules.yaml` now cites D-027 as the source for J1201's pins, so an unapproved choice is already an expectation.
What settles it: the owner's ruling, recorded. Options that keep the rule are the owner's and the author's to find; the 2x2 header with two contacts per pole is one the calc already lists (option I, same part as battery A: same problem) so a keyed or different-count part has to be found or the rule waived in DECISIONS.md.

### H3 (high). The default netlist diff calls a schematic "IDENTICAL" when a not-fitted part is fitted, when a value differs, and when a diode's pads are the wrong way round on its symbol.
Evidence (synthetic kicad-cli XML from the block files, one change each, `netlist_diff.py state/intent FILE`):
- D105 `dnp` property removed: `differences: 0, RESULT: IDENTICAL`. With `--values`: `DNP D105: intent not fitted, schematic fitted`.
- R1204 36.5 k -> 24.9 k in the XML only: `IDENTICAL` by default; `VALUE` line with `--values`. (`intent_rules.py --kicad-netlist` does catch this one through R4.)
- D203 pads 1 and 2 exchanged with the pin functions kept: `IDENTICAL` with and without `--values`; no rule line either. `intent_lib.py` `kicad_pin_id` drops the pad number of every A/K, D/G/S, P/N, B/E/C part by design.
- `netlist_diff.py` docstring: `--values` "off by default".
Why it matters: ground truth 6 says "the diff must be empty" and makes this the check that catches what ERC cannot. Whether a part is fitted is electrical, not free text: R140 fitted moves the hot charge cut-off to 26 C and removes the cold one [calc: 10 k across the NTC; branch 4.86 k at the 34.375 % threshold]; R121 with R122 puts CE at 1.14 V; D105 puts an unverified zener on the TS node. SOT-23 pad order is the classic AI-board killer (ground truth 7 item 1) and this loader cannot see it.
What settles it: DNP compared always; pad numbers of discretes compared once the intent carries them (BAS21 pin 1 = A, 3 = K and BAT54HT1G pin 1 = K are already in the notes); or a written statement that the 20.2 footprint audit owns pad order, with a seed that proves it.

### H4 (high). The rule set does not cover the parts these commits added: 12 of 18 new seeds on the block files pass unnoticed, among them a permanently disabled charger, an unpowered MCU rail and the bench stand-in left fitted.
Evidence: seeded-fault table below. `rules.yaml` entries that touch the new parts: JP701 in `intended_links`, R141 as an optional leg of the two TS set-points, J1201 pins, two B12 set-points (nominal only), U1201.6 / .7 enable pins. Nothing for JP102, R142, TP112, TP203, R1228 value, JP1203, D1201, D105, D106, C1205, J1201 part or rating, F301.
Why it matters: "69 of 69" is true and is a statement about 69 faults the rules were written against. On faults of a different kind in the newest blocks the catch rate is 5 of 18. The fallbacks are the parts nobody exercises until the day they are needed.
What settles it: entries for each fallback state (link in / link out levels for CE; a source for every rail; pad pairs on named nets; force-on divider against the EN threshold as a set-point with a window), a rule that every fitted DNP-by-default part is listed, and these seeds added to the script.

### M1 (medium). M8 of the 1 Dec review is not closed: as netlisted the TS pin is exactly as unprotected as before.
Evidence: `B01_charger.yaml` R141 `value: "0R 1206"`, D105 and D106 `dnp: true`. J101.1 reaches U101.8 through a link. The return wire case (b) "stays OPEN": J101.2 is on GND, a pack + touch is a short through a 1 A GH contact outside F301. PWR-006 is CRITICAL in `requirements.json`.
What settles it: the owner's ruling the block asks for (overnight N-6), with M2 below in front of him.

### M2 (medium). The protected TS option (R141 2.2 k, D105, D106, R119 13.7 k, R120 out) is not shown to detect an unplugged NTC, and its cold cut-off is worse than the -4.9 C stated.
Evidence:
- Thresholds recomputed independently (10 k, B3380, VT1 73.25 %, VT5 34.375 %, `bq25756.pdf` p.10, p.11): today 0.2 / 45.2 C; R141 alone 2.0 / 64.4 C; option A -4.9 / 44.6 C; B -7.5 / 45.5; C 0.2 / 54.9; series limit 613 ohm. All agree with the calc. Fault cases: 5.47 V at 14.6 V, 5.73 V at 26.0 V, 6.5 mA at -14.6 V. Agree.
- Calc section 3: "NTC unplugged ... With 0.1 mA in the zener the node is at 78 % of REGN: still above". That figure is for the present 9.09 k / 226 k divider. With option A (13.7 k, R120 not fitted) 0.1 mA drops 1.37 V: node at 3.63 V = 72.6 % of a 5.0 V REGN, under the 73.25 % cold threshold [calc]. So the margin for "no NTC = fault" under option A is about 98 uA of zener current at 3.66 V.
- BZT52C5V1: 4.8 to 5.4 V at 5 mA, ZZK 480 ohm at 1 mA (`bzt52c_diodes.txt` p.2): a soft knee. Its current at 3.5 to 4.8 V is not in either sheet (the calc says so). At the cold threshold the node impedance is 9.4 k: each 10 uA moves the cut-off about 1.9 C colder [calc from the calc's own 0.19 C per uA].
Why it matters: an unplugged NTC that reads "in window" charges with no temperature protection; a cold cut-off drifting toward -10 C charges LiFePO4 below freezing. Both are the unsafe direction and both hang on one unmeasured diode curve.
What settles it: the bench measurement the calc already lists, done at 25 C and hot on at least five diodes, before option A is offered as a choice; or a clamp with a hard knee.

### M3 (medium). D203 adds a single-fault path from PV+ to ground with no resistance in it, in the part of the circuit a surge stresses.
Evidence: `B02_pv_input.yaml`: D203 A on PV_Q_G, K on PV_POS, across R201 100 k; D202 12 V zener from PV_Q_G to GND. BAS21 pinning 1 = A, 2 = n.c., 3 = K (`bas21.pdf` p.2): the block is right. Ratings 200 V, 9 A for 1 us (p.3), 100 nA at 25 C / 100 uA at 150 C (p.4): confirmed. A shorted D203 puts the string on a 500 mW zener; when that shorts, the string's Isc flows PV_POS -> D203 -> D202 -> GND -> Q201 body diode -> PV_NEG through signal copper. Isc is 6 A, F201 is 10 A: the fuse never opens. The last review said this (M4, "what it adds"); the part went in unchanged in the same commit that filed that review.
What settles it: a number for the fault current and the copper it flows in, and either a series element or a recorded acceptance. The hot-threshold number (0.6 V against a minimum threshold at 85 to 100 C) is still missing from the note.

### M4 (medium). The stored netlist was committed stale for three commits after the check that is meant to prevent it was added.
Evidence: at bd98239, `git show HEAD:state/intent_netlist.yaml` checked with `intent_check.py --check --stored`: `STALE ... 3 component(s) differ: C1012, C1303, C1313 ... RESULT: FAIL`. ec64962 changed the blocks and its message says "rule failures 30->27"; the rebuilt file stayed uncommitted in the working tree through 7ab88cb and bd98239. `GATE1_SUMMARY.md` line 34 at bd98239: "`intent_check.py --check` ... PASS". True for the working tree, false for the commit. 7946c57 committed a rebuild.
What settles it: the check run on the committed tree (a pre-commit hook or the commit script), not on the working tree.

### M5 (medium). One rule is weaker than in the first version: seven PV-side polymer capacitors that failed, and that the last review called real, are now a NOTE.
Evidence: a76593e R6: every capacitor's net voltage (the clamp level on PV and bus nets) against 50 % / 80 %. aaecae7 R6a: the steady level against 50 % / 80 %; R6b: the clamp level against 100 %. C101 to C107 (`100SXV15M`, 100 V polymer, PV_POS / CHG_VIN at the 87.1 V clamp) are at 87 %: FAIL before, now in the line "20 more part(s) would fail ... Owner's choice". Ground truth 7 item 3: "voltage rating >= 1.25 x worst-case voltage it sees (PV side uses cold Voc + surge clamp)": 87.1 x 1.25 = 109 V against 100 V. `2026-12-02_intent_rule_checks.md` failure table: this group "Real"; the 13 bus ceramics at 26.0 V "Artefact". The relaxation is right for the 13 and wrong for the 7. No DECISIONS entry. `accepted_open` is empty, so the mechanism built for this was not used.
Nothing else is weaker: the Q106 ceiling window went from 7.5 to 8.5 A to 7.5 to 8.0 A; sense, enable, I2C, connector and logic rules are all wider than before.
What settles it: R6b at 80 % for non-ceramics on clamp levels (FAIL), the owner accepting those seven through `accepted_open` if he chooses.

### M6 (medium). The field procedure for the charger fallback needs a 2512 metal strip removed from an 8.5 A pour, and two identical unpopulated pad pairs sit side by side with opposite meanings.
Evidence: JP101 = CSS2H-2512R-1L00F on copper "at least 3.5 mm ... poured" (TP111 note); TP112 note: "only with JP101 and JP102 removed"; "Never fit TP111 and TP112 the wrong way round: TP111 is the BQ25756's own output". Both are the same 5.08 mm two-hole footprint "beside JP101". JP102 is an 0603 at the CE pin of a QFN.
Why it matters: one iron in a humid forest will struggle with a 2512 strip on a power pour; a charger landed on TP111 by mistake back-feeds the dead BQ25756's output stage and capacitors. If JP102 is removed and JP101 left in, nothing is damaged (CE high, IQ only); the reverse (JP101 out, JP102 in) leaves the BQ25756 regulating into its own capacitors: also benign. The risk is the pad mix-up and the rework.
What settles it: different footprints or silk for the two pad pairs, a thermal-relief decision for JP101, and the procedure written into `out/FIELD_SERVICE.md` and tried once on the first board.

### M7 (medium). With the Starlink force-on jumper in, the only hardware cut for the dish is at 8.77 to 9.79 V, level with the pack cut-off, and the breaker may cycle first.
Evidence: JP1203 note: "there is no firmware low-battery cut for the dish: only the ladder R1207 / R1208 ... and the breaker act"; R1208 note: "fails the calc's own test" with the 36.5 k breaker. Divider recomputed: 2.36 V at 3.47 V, 2.25 V at 3.30 V, 2.12 V at 3.135 V with 1 % parts, against V(ENF) rising 1.05 V max (`lm74910-q1.pdf` p.7) and V(SLEEPR) 1.05 V max (p.9); EN leakage 200 nA max (p.7). The jumper works and the margin is 2.0 x. MCU driving low sinks 1.6 mA and wins. Jumper open, MCU blank: 0 V through R1211, OFF. A leak across the open 2.54 mm header would have to be under 19 k to reach the 0.6 V minimum rising threshold [calc]: not a humidity risk.
Why it matters: the fallback state ("firmware not ready") is the state in which the bank is run flat every night. Two jumpers are needed (JP601 as well) and both are friction shunts on headers; ground truth 16.1 wants no unlatched headers for field power, and the B01 note on JP102 gives the reason itself ("a shunt that falls off").
What settles it: R1208 decided from bench test B1 before capture; a ruling on shunt against solder link for the force-on jumpers.

### M8 (medium). None of the added parts is in the footprint or floorplan data, and no floorplan passes without them.
Evidence: `grep -c` for TP112, TP203, TP703, JP701, JP102, JP1203, D203, D105 in `state/footprints.json` and `state/floorplan_data.json`: 0 each. `GATE1_SUMMARY.md` items 2 and section 4: best layout 32 of 34, "without the isolation parts". Added area, my estimate with clearances: two 5.08 mm pad pairs about 50 mm2 each, TP703 24 mm2, JP701 (2512 on the Bourns pads, 10.2 mm long) 44 mm2, JP1203 13 mm2, small parts 30 mm2: about 210 mm2. J1201 changes from 9.65 x 8.77 mm to 5.4 x 9.6 mm with 23.4 mm of plug room. `idle_budget.md` has no line for R142 (14 uA, the block says so).
What settles it: the parts entered in the footprint and floorplan files before the next packing round.

### L1 (low). JP701 is a 5 W 2512 strip in a 0.15 A path, chosen because it is "the only link on the BOM whose datasheet is in the repo". It costs 44 mm2 on a board that does not fit. The 0R 0805 alternative needs one datasheet line.
### L2 (low). R141's text contradicts itself: `value: "0R 1206"`, role "FITTED AS 0R (a link)", note "do not replace it with a link". An assembler or a later agent reads one of the three.
### L3 (low). `ts_lead_protection.md` section 2 gives R141 44 mW / 206 mW / 95 mW; I get 38 / 189 / 93 mW from the same currents and 2.178 k. The file's figures are on the safe side; the method is not stated. REGN is lifted to the clamp level through R119 with REGN off (`bq25756.pdf` p.21: REGN on only with VAC valid and charge enabled); what the IC does with 5 V on REGN and no VAC is not found, as the calc says.
### L4 (low). TP203 and TP112 are bare plated holes 2.48 mm apart at 52 V and 14.6 V, uncoated by rule (16.2 keep-out over test points), in condensing air. IPC-2221 spacing is met; electrochemical migration over months is not addressed. A note to fill or coat unused landings would do.
### L5 (low). `GATE1_SUMMARY.md` line 39 (bd98239) lists this review before it existed and states "critical fixed in D-027". See H1: reduced, not closed.
### L6 (low). `rules.yaml` J1201 entry cites D-027, the author's own unapproved entry, as its source, and the header of the file says entries change "only with a DECISIONS.md entry". The rule and the decision were written by the same hand on the same night; the entry guards drift only and should say so, like the "block file only" entries.

## Walk of each fallback

| State | What the board does [from the nets; nothing measured] | Verdict |
|---|---|---|
| JP102 in, R122 in, MCU blank | CE pin 0.064 V (0.066 V worst) against VIL 0.4 V (`bq25756.pdf` p.13): charger ON on the 13.5 V hold leg | as the note says |
| JP102 in, MCU drives high | CE 3.3 V, charger off, REGN off (p.21) | as the note says |
| JP102 out, any MCU state | CE 2.88 V worst (1 uA x 251.5 k) against VIH 1.3 V; a leak under about 160 k to ground would be needed to defeat it [calc] | holds. Firmware must not set DIS_CE_PIN (REG0x17 bit 4, p.43) |
| JP102 out, JP101 out, external charger on TP112 / TP203 | depends on the charger's internal common: see C1 | NOT FIT with the named charger |
| JP102 out, panel absent | nothing powered on the charger; R142 draws nothing extra | fine |
| JP101 out, JP102 in | BQ25756 regulates into C128 / C138 and TP111 | fine (D-016 F7) |
| JP701 in | 0.15 mV drop, outside the FB loop | fine |
| JP701 out, load on TP703.1 / .2 | regulator alone; FB, ripple network, output capacitors and PGOOD pull-up all on AON_3V3_REG (nets checked) | as the note says |
| JP701 out, bench supply on TP703.3 / .2 | MCU alone; nothing reaches U701 (R709 moved to the regulator side) | as the note says |
| JP701 lost | whole always-on rail dead; TP703.1 to .3 wire restores it | new series part in the only MCU supply; a solder joint, acceptable |
| D203, daylight negative surge / reversed string / dusk | not re-walked: `pv_negative_surge.*` is under revision | see M3 for the added fault path only |
| JP1203 in, MCU blank, JP601 in | EN / SLEEP 2.12 to 2.36 V, dish ON at power-up | works; M7 |
| JP1203 in, MCU blank, JP601 out | VLOAD dead, EN at 2.3 V on an unpowered LM74910 (EN rated to 65 V, p.6) | harmless, dish off |
| JP1203 out, MCU blank | 0 V through R1211 4.7 k: OFF | 16.4 "MCU absence" met for this load |

No added part turns a load ON with a blank MCU. No added part leaks into a megohm node as netlisted: R142 is 249 k on a logic pin; D105 / D106 are not fitted (if fitted they sit on the TS node: M2). Sneak path between rails: only through an external charger (C1).

## Seeded faults (mine; scratch copy of `state/intent`, `--dir`, expectations from the committed `rules.yaml`; baseline 27 FAIL lines; one fault at a time; scratch deleted)

| ID | Fault | Result | Line that caught it |
|---|---|---|---|
| X01 | D203 reversed (anode on PV_POS) | CAUGHT | R11 forward biased by declared levels |
| X02 | JP102 not fitted: charger off for good | MISSED | R2 notes CE "high (defined)" |
| X03 | R142 returned to GND: removing JP102 no longer disables the charger | MISSED | |
| X04 | JP701 not fitted: +3V3_AON has no source | MISSED | no rule that a rail has a source |
| X05 | TP112.1 on CHG_BAT instead of VBAT_SYS | MISSED | |
| X06 | TP203.2 on PV_NEG instead of GND | MISSED | |
| X07 | R1228 straight to +3V3_AON, JP1203 left out: dish ON with a blank MCU | CAUGHT | R2 on U1201.6 and U1201.7, 2.36 V |
| X08 | R1204 back to 24.9 k (the old breaker) | CAUGHT | R4 nominal 12.02 A against 8.2 A |
| X09 | J1201 changed to Micro-Fit 2-circuit, 8.5 A, same pins | MISSED | no connector rating rule |
| X10 | D1201 negative clamp marked not fitted | MISSED | no rule that a protection part is fitted |
| X11 | R1228 2.2 k -> 22 k: 0.61 V with the jumper in, force-on dead | MISSED | no set-point for the force-on level |
| X12 | R141 2.2 k with the divider unchanged (hot cut-off 64 C) | CAUGHT | R4 TS hot 64.38 C, cold 2.02 C |
| X13 | F301 10 A -> 30 A | MISSED | no fuse rule |
| X14 | D1202 cathode to +5V_PI: ADC pad clamped at 5.6 V | MISSED | R11 has no level for SL_IMON; R7 does not see diodes |
| X15 | D105 fitted as a 12 V zener | WRONG RULE (counted missed) | R8 "no LCSC number" only |
| X16 | C1205 68 nF -> 6.8 uF: breaker waits 0.1 s | MISSED | listed under not covered |
| X17 | R140 (10 k NTC stand-in) left fitted: hot cut-off at 26 C, no cold cut-off | MISSED | |
| X18 | R121 and R122 both fitted | CAUGHT | R2 CE at 1.14 V, undefined |
| K1 | schematic only: D203 pads exchanged, functions kept | MISSED by diff, diff --values and rules | |
| K2 | schematic only: D105 fitted (DNP in the intent) | MISSED by default diff; caught with `--values` | DNP line |
| K3 | schematic only: R1204 24.9 k | MISSED by default diff; caught by rules on the KiCad netlist | R4 |

Block-file seeds: 5 of 18 caught by a rule that ought to catch them. Schematic-side seeds: 0 of 3 caught by the default diff.

## Rules sampled against their sources (22 entries, all read in the PDF text with the page)

All agree: CE VIL 0.4 / VIH 1.3 V and "do not leave floating" (`bq25756` p.13, p.3); TS T1 73.25 %, T5 34.375 % (p.10, p.11); KICHG 48 / 50 / 52 (p.8); VREF_ACUV 1.095 / 1.1 / 1.106 and VREF_ACOV 1.184 / 1.2 / 1.206 (p.8); RFBG 33 / 55 ohm (p.8, p.61); 133 k = 250 kHz (p.22); pins 11 to 14, 18 to 21, 25 to 30 (p.4, p.5) used by R1, R4 and R12; LM74910 V(ENF) falling min 0.41 V, I(EN) (p.7), V(SLEEPF) min 0.41 V (p.9), V(UVLOF) 0.533 / 0.55 / 0.573 (p.7), ILIM equation (p.19, p.32), ISCP bias 9.5 / 10.5 / 12 uA (p.7), SCP threshold 17.86 / 20 / 22.77 mV (p.8), equation 6 (p.22); LM5163 VREF 1.181 / 1.2 / 1.218, EN rising 1.45 / 1.5 / 1.55, falling 1.35 / 1.4 / 1.44 (p.5); TPS56837 VFB 0.591 / 0.6 / 0.609 (p.5); LM74502 EN/UVLO rising 1.16 / 1.24 / 1.32, falling min 1.027 (p.5); TPS2553 EN 0.66 V (p.6) and 23950 equation (p.17); TPS1663 V(SHUTF) 0.8 V, I(SHDN) 10 uA (p.9); HAT+ 3.9 k (p.6); INA228 pins 9 / 10 (p.3) and GND, GND = 1000000b (p.19); RV-3028 1010010b (p.93); SHT40 0x44 (p.1); J401 / J1201 circuit order (`connectors.md` lines 163, 164). Not checked: the TPS1663 I(OL) = 18 / R equation page; the calc line numbers cited for windows.

## Classification of the failures (30 at aaecae7: 20 design, 10 data; 27 now after ec64962: 20 design, 7 data)

Right, line by line. Design: 4 R4 (hold and absorb worst case under their windows; Q106 ceiling nominal 8.03 A over 8.0; Pi rail 5.25 V worst over 5.202) and 16 R6a (14 at 52 % on 52 V, C801 / C803 at 55 %). Data: F201 open decision, J201 no LCSC, five TBD values; the three missing voltage ratings were closed by ec64962 (read: 25 V and 16 V added). Two remarks: (a) two of the 16 R6a lines are DNP footprints (C132, C136) counted as design; (b) three real design findings do not appear as FAIL at all: the seven polymer capacitors of M5, and six enable nets over their off level under RP2350 erratum E9 printed as one WARN (CHG_CE_N 0.62 V against 0.4 V among them). The E9 line is owned by `gpio_map.md` and needs a bench answer, but a gate that prints it as WARN will be read as green.

## Is this a gate to trust

For what it lists, yes: it reads pins not net names, checks leg topology before values, runs worst case, refuses unlisted connectors and ICs, fails on a stale stored file, has no accepted findings, and runs the same rules on a KiCad netlist. I would let it guard B01's set-points, the FET and sense relations, the connector pin plan and the default-off enables.
Not for: fallback and bring-up parts (H4); fitted / not fitted in the schematic (H3); pad order of discretes (H3); ratings of anything but capacitor voltage (connectors, fuses, FETs, TVS, resistors: X09, X13; `derating.py` owns them and was not reviewed here); levels an IC or a diode puts on a net (X14, B03); timing parts (X16); a rail with no source (X04); protection parts present (X10); DC bias; placement; the reverse-string and surge states. Structural limit: `rules.yaml` and the blocks have one author; entries sourced from the block or from the author's own DECISIONS entry guard drift only.

## Ratings asked for

| Aspect | Rating | Evidence |
|---|---|---|
| Readability | MINOR | New nets are named (CHG_CE_PIN, CHG_TS_LEAD, AON_3V3_REG, SL_FORCE) and each added part states its purpose and its state by default. Against it: status fields of 1,500 to 2,500 characters with history first; R141 contradicts itself (L2); J1201's note is about 600 words; D-027 is a decision record written by the agent for the owner to find. |
| Correctness | SEVERE | Pin mappings right where checked: U101 pins 7, 8, 24 (p.3, p.4), BAS21 1 = A / 3 = K (p.2), BAT54HT1G 1 = K / 2 = A (p.4), BZT52C5V1 row (p.2), U1201 EN / SLEEP (p.4, p.7, p.9), HCS 10.5 A (p.9). BQ25756 EVM followed for CE (JP13, R56, UG p.7, p.17) with the MCU on the jumper's far side, stated. Wrong: external-charger landing against the named charger (C1); breaker against F301 and the lead (H1); PV-side single-fault path (M3). Battery fusing: F301 at 132 to 137 % hot under a Starlink fault plus the Pi. Pi 5 limits: not touched by these commits. |
| Placement | MINOR | Nothing forces a bad placement by itself; about 210 mm2 of landings and links are absent from `footprints.json` / `floorplan_data.json` and the best floorplan fails 2 of 34 without them (M8). TP203 must sit at J201 with 87 V spacing, TP112 / TP111 at JP101 on 3.5 mm copper: both in the densest power area. |
| Layer count | not applicable | No change here adds a plane, a controlled impedance or a converter; D-022 item 4 fixes 4 layers. |
| Field survival | SEVERE | C1 (string across the bank through the fallback); tin Mini-Fit at up to 93 to 96 C under a held fault, 100 cycles (PS-45750-001 p.12); three identical headers (H2); zener on a 9 k node if option A is taken (M2); bare 52 V landings uncoated (L4); friction shunts for the force-on state (M7). No megohm node added as netlisted. Thermal: the added parts dissipate nothing in normal use (JP701 23 uW, R142 46 uW [calc]). |
| Reuse of audited reference designs | MINOR | CE jumper and pull-up: TI BQ25756EVM (JP13, R56), noted. Force-on: the board's own JP1001 / R1022 pattern, noted. LM74910 values: TI's equations and example (p.32), noted. No reference behind: D203 across R201; the TS clamp network (its own calc says the diode data is missing); the external-charger landing (no charger manual on file). |

## What I verified and found correct
- Every added or changed part's pins against the PDF text: U101.7 / .8 / .24, D203, D105, D106, R142, JP102, JP701 net split (L701.2, C707, C708, R703, C705, R709 on AON_3V3_REG; only JP701.2 and TP703.3 on +3V3_AON from B07), U1201.6 / .7, J1201 circuit order against `connectors.md` and the HCS spec.
- TS calc: all four threshold rows for five divider cases, the 613 ohm limit, the three fault-case pin voltages and lead currents (independent script, results equal to the stored file to the printed digit).
- CE levels 0.064 / 0.066 / 2.88 V; force-on divider 2.36 / 2.25 / 2.12 V; breaker and fast-trip windows; HCS 10.5 A; F301 opening rows and re-rating.
- BQ25756 statements in the B01 comment: REGN on only with VAC valid and charge enabled (p.21); IQ_VAC 0.75 / 1 mA not switching (p.8); DIS_CE_PIN at REG0x17 (p.43); CE "do not leave floating" (p.3).
- `intent_check.py --check` on the working tree: PASS, 538 then 542 components as the tree moved. `intent_rules.py`: FAIL 27 (R4 4, R6 16, R8 7), equal to the stored `intent_rules_loop5.txt` less the three R6d lines closed by ec64962. `intent_seed_faults.py` run once: 69 of 69, 7 blind spots, self-tests 0 failed, exit 0; output equal to the stored file except the baseline counts (27 / 26 against 30 / 29).
- Nothing in `requirements.json` is marked passing for REL-006, REL-007, REL-009, PWR-006, INT-003, INT-004.

## What I could not verify
- Any behaviour on hardware. Nothing here is measured.
- The dish: minimum voltage, start-up current, cable gauge, plug rating.
- BZT52C5V1 current below its knee and hot; BAT54HT1G cold forward voltage; BQ25756 TS pin input current and behaviour with REGN back-fed.
- Which external charger the owner intends for a 36 V string; whether any on the market is common-negative at 60 V input.
- That a 2512 strip on the JP101 pour can be removed with a field iron.
- Mini-Fit footprint pin 1 for J1201 against the Molex drawing (the block says it is still to be confirmed).
- `derating.py`, `thermal.py`, `trace_widths.md` contents beyond the greps above.
- B12 as changed by 7946c57; `starlink_kick`, `pv_negative_surge`, `pack_isolation_a2` (excluded).
- The 5 lines of `rules.yaml` whose source is a calc line number were not opened at that line.

## Checks of the checkers
- Three scripts run; outputs compared with the stored files (above).
- 18 new block-file seeds and 3 schematic-side seeds, different in kind from the 69: 5 caught, 1 wrong rule, 12 missed; 0 of 3 by the default diff.
- Committed stored netlist at bd98239 tested against the blocks: STALE (M4).
- First version of the rules (`git show a76593e:...`) compared entry by entry: one weakening (M5), one tightening (Q106 window), the rest additive.

## Scores (out of 10)
- Electrical correctness: 6. Pins and arithmetic are right everywhere I looked; the two system-level interfaces added (external charger, breaker against fuse) are not.
- Protection and safety: 3. A mandated fallback that can put the array on the bank; TS pin still bare; a new resistor-less path on the PV side.
- Thermal: 7. Nothing added dissipates in normal use; the hot spots are fault states (header at a held 10 A, TVS under C1).
- Manufacturability: 5. Hand-fitted Mini-Fit, HCS terminal for 18 AWG not found, D105 without a supplier number, three unpopulated landings, parts not yet in the footprint file.
- Testability and bring-up: 6. Each block can now be run alone into a load; B12's EN, fault and sense lines still have no test points (last review M6, open); the field procedure is untried.
- Documentation and traceability: 5. Every number has a source and the open points are stated; the summary claims a critical is fixed and a check passes ahead of the evidence (L5, M4); decisions are being written by the author for the owner.
- Schedule realism: 2. Gate 1 was due 2 Dec. Open before capture: the external charger choice, INT-004, the TS option, R1208, bench tests B1 / B3 / B7 on a dish nobody has measured, and a floorplan that does not pass.

Sources outside the repo:
- Genasun GV-5 manual, revision 4.1, 2021, Sunforge LLC, p.5 and p.7: https://sunforgellc.com/wp-content/uploads/2022/04/GV-5_Manual-rev.4.1-2021-2022_PD.pdf
- TI BQ25756 SLUSEN5A, TI BQ25756EVM user's guide, TI LM74900-Q1 / LM74910-Q1 SNOSDE6C, Molex PS-45750-001 rev D2, Molex SD-5569-002, Nexperia BAS21, onsemi BAT54HT1G, Diodes Inc BZT52C series, Littelfuse 0891 (repo copies under `refs/datasheets/`, pages as cited).
