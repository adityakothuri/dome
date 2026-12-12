NOT FIT for sheet sign-off (guide 4 "Critic: no open HIGH or CRITICAL") — CRITICAL 0, HIGH 2, MEDIUM 5, LOW 11 (18 findings; 7 carried from RISKS.md)

# Critic, schematic sheet 10_charge_ovp, round 1 (independent, artifacts only)

Scope: `kicad/dome-a-core/10_charge_ovp.kicad_sch`, `out/schematic/10_charge_ovp.pdf`, check outputs in `out/sch/10_charge_ovp/`, against `state/intent_netlist.yaml`, `state/intent/B01_charger.yaml`, `state/schematic/sheet_assignment.yaml`, `state/calcs/charge_ovp_barrier.md`, `state/datasheets/lm7480.md`, `bsc070n10ls5.md`, `fsv12100v.md`, the datasheet text files in `refs/datasheets/txt/`, DECISIONS, RISKS, PLAN, the mega prompt (7, 16, 18), SCHEMATIC_GUIDE 3, 4 and 6, and SCHEMATIC_BEST_PRACTICES (all rules).

Bottom line: every pin is on its intent net and every pin number and name matches the datasheet. No wrong net or pin was found. The sheet fails on one design rating: U105 OUT sits on CHG_BUS, and the drawing itself declares CHG_BUS going to −1 to −2.2 V. That is outside U105's −0.3 V absolute minimum. Three protection or thermal claims on the sheet are not supported by the calcs behind them.

## ERC and netlist diff (re-run by me, 9 Dec)

Commands:
- `kicad-cli sch erc --format json --severity-all --severity-exclusions` on the root;
- `kicad-cli sch export netlist --format kicadxml`;
- `scripts/netlist_diff.py`, with and without `--allow-unchecked-pads`;
- Copper `verify(erc)`.

kicad-cli and Copper agree: 3 errors and 3 warnings, the same set as the stored `out/sch/10_charge_ovp/erc.json`.

| ERC item | Sheet | Status |
|---|---|---|
| isolated_pin_label PK_A1 (364.49, 83.82) | 10 | PENDING isolated_pin_label PK_A1 -> resolves on sheet 11 (`sheet_assignment.yaml` lines 444-445: `PK_A1: - 11_pack_a1`) |
| power_pin_not_driven GND (reported once per net at #PWR101, sheet 04; covers U105.7 and the GND symbols here) | 04 / 10 | expected: the single GND PWR_FLAG is planned at J301.1 on sheet 11 (`sheet_assignment.yaml` lines 965-968) |
| power_pin_not_driven VBAT_SYS (reported once per net at #PWR629, sheet 06; covers the VBAT_SYS symbol at JP104.2 here) | 06 / 10 | PENDING power_pin_not_driven VBAT_SYS -> resolves on sheet 15 (`sheet_assignment.yaml` lines 978-980: PWR_FLAG at R501.2) |
| power_pin_not_driven PI_3V3; isolated_pin_label I2C_A_SCL / SDA | 06 | not this sheet |

Unexpected ERC items on sheet 10: **0**. The CHG_BUS PWR_FLAG is drawn where the plan puts it (lines 972-974).

Netlist diff, restricted to the 20 refs of this sheet:
- 20 parts and 50 pins on both sides;
- differences: 0;
- 3 parts with UNCHECKED pads (D107, Q108, Q109).

Without `--allow-unchecked-pads` the result is "INCOMPLETE", exit 1. The stored `netlist_diff.txt` says "IDENTICAL" (see L6). `fields_pads_check.py`: PASS (re-run).

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | What settles it |
|---|---|---|---|---|---|---|
| H1 | HIGH | design | no | U105 OUT (pin 9, on CHG_BUS) is taken below its absolute minimum by an excursion the design itself declares, and also by a reversed source on TP112. D107 cannot hold it inside the rating. | LM7480-Q1 SNOSD95C p.4 Abs Max: "VSNS, SW, EN/UVLO, C, OV, OUT to GND, V(A) > 0 V: −0.3 to 70 V"; for V(A) ≤ 0 the minimum is V(A), i.e. 0 V at night (`refs/datasheets/txt/lm7480-q1.txt` lines 232-233). Intent CHG_BUS note (`intent_netlist.yaml` ~line 5412) and sheet note 7: "CHG_BUS −1 to −2.2 V for microseconds in the D-017 window event"; D107 "clamps ... a reversed source landed on TP112". A Schottky at amps conducts at 0.4 V or more (fsv12100v.md 5: 0.485 V typ at 5 A), so even TP112 reversal exceeds −0.3 V. Not in RISKS. The earlier critic (2026-12-04 overnight_2 M2) raised the same row for U407 / U437, not for U105. | Re-derive the CHG_BUS negative excursion for the V7 topology: the A paths are now back-to-back LM74800s, so the D-017 event may no longer reach CHG_BUS. If it still does, keep OUT ≥ −0.3 V or show TI's allowance in writing (an E2E answer or app note). Options: a series element in the OUT sense line, which TI does not show, so ask TI; a lower-Vf clamp; or remove the event. The same check is due for U502 SENSE (PAC195X −0.3 V) on sheet 15. |
| H2 | HIGH | design | yes | With a shorted Q101 the barrier leaves the charger side at the string voltage. The four 35 V output polymers then sit at 126-149 % of rating behind a 6 A source until someone pulls the PV plug at an unattended site. A polymer that fails resistive can dissipate tens of watts (fire). | Sheet note 7; `charge_ovp_barrier.md` 4 ("36 W at 1 ohm"); PLAN exception 20 [accept]. D-046 status: "agent's pick, not answered by Adi". | Owner ruling on exception 20, recorded in DECISIONS, or 63 V output polymers. This is a single fault, not a double fault. |
| M1 | MEDIUM | design | no | The "CHG_BUS peaks at 17.24 V" claim models the fault as Isc 6 A into 138 µF. It ignores the inductor current and the charge transfer from the input capacitors through the shorted Q101 and L101. A first-order estimate puts CHG_BUS at about 18 to 19 V when Q109 opens, which is above the 17.8 V minimum breakdown of the pack-node SMDJ16A. | Note 3 and `charge_ovp_barrier.md` 2. My estimate: L101 10 µH (SRP1265A-100M); CHG_VIN about 60 µF polymer plus 8 × 2.2 µF; output 138 to 231 µF. Undamped series-LC transfer gives Z ≈ 0.44 Ω and an inductor current of about 49 A as CHG_BAT crosses 17 V, so dV/dt ≈ 0.24 V/µs. Over the 5.4 µs deglitch (p.7) that adds about 1.3 V, giving about 18.3 V. Inductor saturation makes it worse; ESR and DCR damping make it better. Not modelled on file. | A SPICE run of the Q101-short event (the BQ25756 stops switching, Q104 body diode, real ESR and DCR, L saturation). Or restate the claim as "TVS may conduct briefly". Then check the SMDJ16A pulse energy (small). |
| M2 | MEDIUM | design | no | The FET junction claim (Tj ≈ 104 °C at 0.68 W each) uses RthJA 50 K/W, which Infineon gives for **6 cm² of 70 µm copper per device**, in a vertical board, in still air. The barrier's area budget is about 140 mm² in total, and the floorplan gives it a 5.9 mm strip. | BSC070N10LS5 datasheet p.3, footnote 1 (`bsc070n10ls5.txt` lines 113-120). `charge_ovp_barrier.md` 3 ("about 140 mm2"). DECISIONS (V17 layout): "a 5.9 mm strip". Sheet note 4: "Copper area ... set at layout". | A thermal calc for the copper actually allocated (inner planes plus vias), both FETs heating each other, at the current ceiling of 7.64 A (D-068) in the box ambient. Or reserve 2 × 6 cm². |
| M3 | MEDIUM | design | no | R164 (OV ladder top) is a Yageo RT part that is not anti-sulfur, and it is not on PLAN exception 21's list. If R164 goes open, R165 pulls OV to GND and the barrier silently never trips. There is no test pad on OV to catch this. | Intent R164 sourcing: "anti-sulfur NOT claimed (Yageo RT sheet silent)". R164 / C861097 does not appear in `state/stock/parts_d046.md` (grep: 0 hits), the file that holds exception 21's list. Mega prompt 16.1 requires anti-sulfur in divider paths. RISKS M5 (sheet 06) covers R110 / R111 / R117, not R164. | An anti-sulfur 124 k 0.1 % part (TNPW or ERJ-PB / -U) with stock of 500 or more, or an owner entry adding R164 to exception 21. Add a bring-up trip test, which BRINGUP 'OV barrier U105' proposes; confirm it is in ACCEPTANCE_TEST. |
| M4 | MEDIUM | drawing | no | The Value fields of JP101, JP103 and JP104 are hidden, and so is JP101's Rating "5 W". The glyph shows a plain resistor labelled "isolation link, FITTED" or "fallback A, DNP". The reader cannot see "1 mohm 5 W" on the part, only in note 9. The style checker cannot detect a hidden Value or Rating. | `10_charge_ovp.kicad_sch` lines 3900-3902, 5248-5250, 5314-5316 and 6638-6640: `(hide yes)`. The render at 2400 px shows no value. Guide 3.4 ("Reference and Value"; resistors over 0.1 W show the power rating); mega prompt 18.2. Seeded: I hid R164's Value in a copy and `sch_style_check.py` still reports FIELDS 0 / PASS. | Show a short value ("1 mΩ 5 W 2512") on JP101, JP103 and JP104. Add a visibility test to FIELDS (hidden Value, or a hidden Rating where the guide requires one). |
| M5 | MEDIUM | design | yes | A shorted Q109 removes the OV cut for all four packs. No second layer exists. | Sheet note 7; D-046 item 5; RISKS sheet 10 item 9. | Owner ruling, or the two-resistor OV ladders on U304 / U324 / U407 / U437. |
| L1 | LOW | drawing | partly (RISKS M2, 8.44 A text) | The current figures on the sheet disagree with each other and with the current decision. Note 4 uses "7.68 A pin-ceiling (D-047)", but D-068 sets 7.64 A (`ichg_hw_ceiling.md` line 20; guide 6). JP101's value and note 4 use 8.44 A. TP111's Rating field reads "8.5 A 14.6 V 3.03 A 8.44 A". Q108 / Q109 Rating reads "100 V 10 V". | PDF notes 4 and 9; netlist fields. The cold reader listed "what sets 7.68 A" as unclear. | Cite D-068 at 7.64 A and point to sheet 07. Clean up the Rating fields. Fix the intent text through a D-entry (owner). |
| L2 | LOW | drawing | no | Note 3: "OV pin current 200 nA max x 10 k = 2 mV" is the wrong arithmetic. A pin current shifts the trip by I × R164 = 200 nA × 124 k = 24.8 mV, so the trip is 15.96 to 17.03 V and the release minimum is 14.57 V. The release minimum is still above 14.31 V. | Datasheet p.6, I(OV) 200 nA max (`lm7480-q1.txt` line 364). My calculation: 1.091 × 13.375 − 0.025 = 14.57 V. | Correct note 3 and `charge_ovp_barrier.md` 2. |
| L3 | LOW | drawing | no | Note 10 says "JP101 and JP102 removed" but does not say what JP102 is or where it is drawn (it is the CE link on sheet 06). The VSNS–SW internal switch is not drawn, so the reader has to trust the note. | Cold-read unclear items 5 and 9. Intent JP102: "charger disable link, CHG_CE_N to CHG_CE_PIN". | Write "JP102 (sheet 06, charger CE link)". Add a small text or graphic showing the VSNS–SW switch. |
| L4 | LOW | design | no | Ceramic derating against 16.1 (≤ 50 % after DC bias) and best practice 20 is not shown. C148 and C149 see 52 V on 100 V parts (52 %) in the Q101 fault. C153 sees 26 V on 50 V (52 %) at CHG_BUS's typed level. The DC-bias data for the GCJ parts is not on file, so TI's 0.1 µF minimums (p.4, p.23) are met only at the nominal value. | Sheet note 5 says so itself. | Get the Murata GCJ DC-bias curves on file. Then state the derated C at 14.6 V (CVS, CIN, COUT) and at 13 V (CCAP), against 0.1 µF and 54 nF. |
| L5 | LOW | drawing | no | R164 (about 48 V across it in the 52 V fault) and R173 (52 V with TP115 clipped in the fault) are 0603 parts on a high-voltage net. Their working-voltage rating is not shown, and it is not on file. | Best practice B10. Not verified: Yageo RT / AF working voltage (no datasheet note on file). | Add each resistor's working voltage with its source page. |
| L6 | LOW | tooling | no | The stored `netlist_diff.txt` says "IDENTICAL". It was produced with `--allow-unchecked-pads`, but the script says to use that flag only where the 20.2 footprint audit is on file, and `state/audits/` is empty. Without the flag the result is "INCOMPLETE", exit 1. Pad order is covered by `fields_pads_check.py`, which I checked by seeding faults. | My re-run (above). `scripts/netlist_diff.py` docstring. Guide 4 prescribes the flag, which contradicts the script. | Reconcile guide 4 with the script, or point the flag at `fields_pads_check` evidence. |
| L7 | LOW | drawing / plan | yes | The PWR_FLAG on the local net CHG_OVP_MID is not in `sheet_assignment.yaml` `pwr_flag_needed`. It is acceptable (power does enter at the Q108 drain), but the plan file is stale and the same case will come up on sheets 11 to 14. | RISKS sheet 10 item 1; `sheet_assignment.yaml` lines 965-986. | Owner of `sheet_assign.py` adds the LM74800 middle nodes to the plan. |
| L8 | LOW | design | yes | There is no test pad on CHG_OVP_MID, DGATE, HGATE or OV. Bring-up has to probe component pads. | RISKS sheet 10 item 6; note 8. | Add pads, or accept and record the decision. |
| L9 | LOW | drawing | yes | The trip maximum is rounded to 17.01 V on the sheet but 17.02 V in D-046 and the R164 note. | RISKS sheet 10 item 2. | Align the D-046 and intent texts. |
| L10 | LOW | design | yes | JP103 (level A) breaks D-026 in one direction and the owner has not ruled. TP112 is marked STOP until an external charger is chosen. | Note 10; critic 2026-12-02 pack_isolation_a2 H7 and C1. | Owner ruling. |
| L11 | LOW | design (doc) | yes | The JP101 intent note still says the link is U103's Kelvin shunt. U103 is gone, and the Kelvin footprint keeps two unused tabs. | RISKS sheet 10 item 3; `R_Shunt_Bourns_CSS2H-2512_Kelvin.kicad_mod` (pads 1, 2 duplicated, inner tabs). | Reword the note. Confirm at layout that the unused tabs carry the same net and do not raise a parity error. |

## Cold-read grades (against SPEC, intent and DECISIONS)

| Q | Grade | Why; what on the drawing misled |
|---|---|---|
| q1 what and I/O | correct | IN is CHG_BAT from sheet 06. OUT is CHG_BUS to R317, R337, R423, R453 and U502. PK_A1 and VBAT_SYS go only through the DNP JP103 and JP104. The parts and the common-drain arrangement match the intent. |
| q2 power path | unclear | The path and the pin numbers are right. The currents come from the sheet's stale figures: 7.68 A (D-047), which D-068 replaced with 7.64 A, and 8.44 A. The reader listed the ceiling's origin as unclear. The 17.24 V fault peak is repeated from a model that is not supported (M1). |
| q3 power-up | correct | Matches note 6 and the intent: R173 sets EN from VS, the barrier is closed whenever the charger is up, the rail is dead at night and R143 bleeds it, and a clip on TP115 opens it. |
| q4 protections | correct | The list matches the intent. Misled in two places: D107 is presented as adequate, while U105 OUT is outside its rating at the clamp level (H1, not stated on the sheet); and the 17.24 V margin (M1). |
| q5 unusual | correct | VSNS / VS / C on the middle node with the ladder on SW, EN tied to VS, the metal-strip link with unused Kelvin tabs, TP112 STOP, JP103 / JP104: all right and all explained. |
| unclear list | 9 items = readability defects | Ceiling source (L1). Isc and Voc ASSUMED (open design inputs). DC bias not on file (L4). PK_A1 and the JP103 ruling (L10). JP102 (L3). 17.01 vs 17.02 V (L9). Q109 single point (M5). Copper area (M2). SW internal switch (L3). |

## What I verified and found correct
- U105 pins 1 to 13: numbers and names against Table 6-1 p.3. RTN is a no-connect with a note citing p.3 and p.32.
- Every pin of the 20 refs is on its intent net. I exported the netlist myself (dump in scratch).
- Q108: S on CHG_LINK, D on MID, G on DGATE. Q109: D on MID, S on CHG_BUS, G on HGATE. This is common drain per TI Fig. 10-1, the C pin is on the drain node, and DGATE / HGATE are referenced to A / OUT.
- BSC070N10LS5 pads 1-3 S, 4 G, 5-8 D (datasheet p.1); the local footprint numbers them that way.
- FSV12100V pads 1 and 2 are the anode and pad 3 is the cathode (fsv12100v.txt p.1); the KiCad TO-277A footprint has pads 1 and 2 small and pad 3 large.
- The LIBRARY_V8 pinmaps agree with the above.
- Trip 15.98 / 16.50 / 17.01 V and release 14.59 / 15.14 / 15.56 V, recomputed from p.5 V(OVR) / V(OVF) with 0.1 % parts. The release minimum is above the 14.31 V absorb maximum.
- CCAP: 0.1 µF is at least 10 × 2 × 2700 pF (BSC p.4 Ciss max). C147 at 50 V against CAP−VS 15 V abs (p.4).
- U105 A / VS 70 V abs, 65 V recommended; 52 V is 80 %. EN/UVLO is rated up to 65 V (p.4), so R173 from VS is inside rating at 52 V.
- FET loss: 7.68² × 7 mΩ × 1.65 = 0.68 W, and the path drop is 177 mV. The arithmetic is right; the RthJA basis is not (M2).
- JP103 and JP104 are DNP in both the drawing and the intent. Values, LCSC numbers and MPNs match the intent (fields_pads_check PASS).
- kicad-cli ERC and Copper ERC agree.

## What I could not verify
- Whether the D-017 window event still reaches CHG_BUS in the V7 topology. H1 rests on the intent's declared excursion and on the TP112 reversal case.
- The real peak at CHG_BUS in a Q101 short. M1 is a hand estimate, not a simulation.
- The GCJ DC-bias values, and the Yageo RT / AF working voltages (no notes on file).
- That the Kelvin tabs of the JP101 footprint raise no PCB parity issue.
- Whether the OUT pin can tolerate microsecond negative excursions. TI gives no allowance.

## Checks of the checkers
- `netlist_diff.py`: seeded Q108.G moved to CHG_LINK and U105.3 moved to CHG_LINK. Both were caught (MOVED). A D107 A/K swap was caught only as "pin on two nets", not as a polarity error.
- `fields_pads_check.py`: caught all three seeds, including D107 pads 1 and 3 swapped (two MISMATCH lines).
- `sch_style_check.py`: seeded a hidden Value on R164. It was **not caught** (FIELDS 0, PASS). The FIELDS rule tests only that the field is present (M4).
- ERC re-run matches the stored `erc.json` item for item.

## Scores (out of 10)
- Electrical correctness 7: no wrong pin or net; one absolute-maximum violation is declared but not handled (H1).
- Protection and safety 5: the barrier logic is sound, but the margin claim is not supported (M1), R164 can fail open silently (M3), Q109 is a single layer, and the polymers are over rating in the fault.
- Thermal 4: the junction-temperature claim rests on 6 cm² per FET that the floorplan does not provide.
- Manufacturability 7: all parts have an LCSC number; the 0603 GCJ parts and the WSON need care, and the RTN island needs a footprint check.
- Testability and bring-up 6: TP115 / TP116 / TP113 and the dummy-load pads are good; there are no pads on MID, the gates or OV.
- Documentation and traceability 6: the notes are dense and well cited, but some figures are stale or wrong (L1, L2) and the values are hidden (M4).
- Schedule realism 2: Gate 2 (5 Dec) and Gate 3 (8 Dec) have passed, and sheets 11 to 18 are not drawn.
