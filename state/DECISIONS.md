# DECISIONS

Every choice that deviates from SPEC, every part swap, every human gate sign-off.
Status values: PROPOSED (waiting for Adi), APPROVED (who, date), REJECTED.

## D-001  Repo location: `~/dome-a-pcb`, separate from `~/dome`
Status: DONE 2026-11-28 (reversible; say if you want it moved)
The mega prompt asks for an empty git repo. `~/dome/dome_a_board` holds the older Rev B design (different charger, Witty Pi kept), so the new board starts clean here. The old folder is untouched.

## D-002  Requirement categories extended
Status: DONE 2026-11-28
The schema in section 3 lists nine categories. The seed list in section 9 also has reliability, showcase, readability, placement, audit and schedule items, so those six categories (plus documentation) were added. No requirement text was changed: the 82 seeds are verbatim.

## D-003  Copper tools reached through a script in this session
Status: DONE 2026-11-28
See `state/TOOLS.md`. Same server, same tools; only the transport differs. A session started after the install uses the tools natively.

## D-004  Inputs taken from the old dome repo (Adi, 2026-11-28: "reference everything from the old dome repo")
Status: ADOPTED 2026-11-28 on Adi's instruction. Each line cites where it came from. To confirm at Gate 1 with the rest.

| Open item in the mega prompt | Value adopted | Source in `~/dome` |
|---|---|---|
| Solar panel model | Two 100 W 12 V-class panels in series (the Renogy panels on the SPARROW parts list). Vmp about 36 V, Voc about 44 V. **Design limit Voc(max) = 46 V**, marked [approved]. No exact Renogy model number is recorded anywhere in the repo. | `dome_a_board/design/prompt.md:258-259`, `dome_cad/bom/bom.json:1632` |
| PV-side part rating | PV parts rated >= 100 V, marked [approved] | `dome_a_board/design/prompt.md:305,538`, `design_review.md` C4 |
| PV surge | External surge arrester at the MC4 entry, marked [approved], plus a board TVS (SMCJ48A was the earlier pick) | `dome_a_board/design/prompt.md:311`, `docs/connectors.md:122` |
| PV current | Isc about 6 A for the series pair | `dome_a_board/docs/connectors.md:121` |
| B-port count | **3 direct (star).** "Up to three B packs dock directly onto A, each into its own port (one A + three B is the agreed maximum)" | `dome_cad/CLAUDE.md:257`, `:596` |
| Side connector | **Magnetic spring-pin (pogo) connector, i.e. the Mill-Max Maxnetic option.** DuraSwap was considered and rejected (72 x 25 x 26 panel gap, too big). D-shaped, keyed, pins wired - + + - | `dome_cad/CLAUDE.md:450-455`, `:596-597`, `:600` |
| QR-code URL | **Not in the repo.** Placeholder on the silkscreen until Adi gives one (mega prompt section 14 allows this) | searched `*.md`, `*.json`, `*.yaml` |
| Dish geometry | Starlink Mini 260 x 299 mm, recess floor, V-shaped recess stations, wall heights, all CAD-measured from the official STEP | `dome_cad/rev14/layout.json` -> `dish` |
| Pi 5 + NVMe stack size | 85 x 56 x 47 mm block (block-study number) | `dome_cad/rev14/layout.json` -> `inputs.pi_stack` |
| Port hardware | 12 mm IP67 button with LED ring, M12 membrane vent, 12 mm IP67 USB-C bulkhead, hole sizes | `dome_cad/rev14/layout.json` -> `product.ports`, `dome_cad/TEDX_DESIGN.md` |

Note on the series-string Voc: the old design fixed 46 V as the limit for 25 C. Cold-morning Voc and the TVS clamp sit above that, which is why PV parts were set at >= 100 V. `state/calcs/pv_input.md` (Phase 2) will show the numbers.

## D-005  PCB envelope: no CAD exists for the mega prompt's shell
Status: PROPOSED approach, working assumption until the CAD agent replaces it
The old repo has no model of the shell the mega prompt describes (trapezoid, about 260 base x 150 tall x 38 thick, battery bar along the base, Pi beside an L-shaped board). The newest CAD is the TEDx build (A + wings) and the K157 battery-fit tests, which are different layouts. `dome_a_board/out/dome_a_envelope.step` is for the Rev B board in the v41 shell.
Approach: in Phase 2, derive a first envelope by script from numbers that do exist (dish recess stations, Pi stack block, K157 pack, 160 mm battery bar, port zoning from mega prompt 1.4), label it DERIVED, and draw the floorplan inside it. The real `refs/pcb_envelope/` from the CAD agent replaces it before placement (Phase 4). The board outline is not frozen from a derived envelope.

## D-006  Human hardware review is out of scope for the agent
Status: Adi, 2026-11-28
Adi arranges the human engineer review himself. The agent prepares the review package (section 20.8) and does not track or chase who reviews.

## D-007  Enclosure change reported by the CAD session: rounded rectangular box, 2 B docks
Status: PROPOSED, needs Adi's confirmation (it changes SPEC 1.2 B4, 1.3 and 1.4, and D-004's "3 direct")
On 2026-11-28 the CAD session (dome-cad-c1) reported that Adi gave it DOME_ENCLOSURE_MEGA_PROMPT.md as ground truth: Dome A becomes a rounded rectangular box (not a trapezoid) with exactly 2 magnetic B docks (left and right walls); MC4 pair bottom-left facing down; button + M8 + IP67 USB bottom-right facing down; Starlink cable up into the kickstand recess. Its envelope will be `~/dome/dome_cad/v2/pcb_envelope/` plus `PCB_PROMPT_SYNC.md`, due Dec 1, and replaces Appendix A.
Effect here if confirmed: 2 board-side B ports instead of 3 (CON-002 already says "per the approved port count"); the board can be a plain rectangle beside the Pi instead of an L; D-005's script-derived envelope is no longer needed.
What I sent back (rough, all labelled estimates): area 6,500 to 7,500 mm2 wanted (5,800 floor), rectangle preferred, >= 45 mm wide at power stages, height asks, connector families and edge wishes, heat about 12 to 14 W worst case, M3 holes, 1.6 mm board. Verified 2026-11-28 against `~/Downloads/DOME_ENCLOSURE_MEGA_PROMPT (1).md` (the newer of two copies, 397 lines): line 15 rounded rectangular box, lines 97-98 B dock left and right, line 252 "the box has 2 physical docks ... flag the decision for Adi", line 379 envelope v1 on Dec 1. So the box and dock count are Adi's own instruction; the only open point is whether to keep a third board-side port for chaining. Working assumption (ASSUMED): 2 ports, no third.

## D-008  Part substitutions proposed after Phase 1 (hard rule 6: nothing is swapped until approved)
Status: PROPOSED for Gate 1. Evidence for every line is in `state/PHASE1_FINDINGS.md` (F-xx) and the named datasheet files. Stock is JLCPCB assembly stock on 2026-11-28.

| Block | SPEC starting part | Problem (finding) | Proposed | LCSC, stock | Still open |
|---|---|---|---|---|---|
| B7 always-on 3.3 V | TPS62933 | 32 V abs max, cannot sit on the solar leg (F-01) | **LM5163DDAR** | C2873264, 5,097 | idle current at 3.3 V out must be measured (F-18) |
| B10 Pi buck | TPS56637 (6 A) | 83% of rating, thermally marginal (F-05) | **TPS56837RPAR** (8 A), MODE 10.0 k | C22428366, 9,634 | none on paper |
| B10 Pi reverse blocking | TPS25947 eFuse | 91% of rating, up to 225 mV drop (F-05); LM73100 is no better (F-17) | **Ideal-diode controller + external N-FET** on the 5.1 V rail (LM74700-Q1 candidate, C2941042, 6,295) | | calc in Phase 2; overcurrent then rests on the buck limit; this removes a part SPEC names |
| B4 pack ports (x2, D-007) | TPS1HB08 high-side switch | blocks one way only; not stocked (F-02); no single IC does both-way conduct + both-way block (F-17) | **LM74502 + back-to-back N-FETs per port** + shunt + sense amplifier with hardware overcurrent trip | LM74502DDFR C3236215, 11,779 | bidirectional sense/trip part not chosen yet |
| B12 Starlink input switch | TPS1HB08 | not stocked (F-03) | **LM74910-Q1** (or LM74900-Q1) + 2 N-FETs + 2 mOhm sense | C22427891, 1,001 / C20345498, 3,000 | trip level vs the 15 A fuse |
| B13 spare outputs | TPS2HB16 dual | 4 in stock (F-03) | **2 x TPS16630PWPR** | C1849461, 1,637 | SHDN floats ON: default-OFF rests on a pull-down per output |
| B16 sensor port switch | TPS22916 | no current limit, 0.4 mm WCSP bare die (F-13) | a current-limited switch in a leaded/DFN package | | part not chosen yet |
| B2 PV ideal diode | LM74700 | 65 V ANODE vs surge clamp (F-04) | **no swap proposed yet**: protection stage to be designed in Phase 2 (F-18) | | |
| B8 flash | W25Q128 | | full part number **W25Q128JVSIQ** (QE fixed = 1) | C97521, 61,017 (Basic) | |
| B11 ID EEPROM | 24C32 | | **CAT24C32WI-GT3** | C81193, 7,475 | powered from the Pi's 3.3 V via a new harness wire |
| B15 humidity | SHT40 | board is conformal coated (F-16) | **SHT40-AD1P-R2** (protective cover) | C45924513, 1,118 | |
| new | | only 4 MCU ADC inputs (F-15) | 8:1 analogue mux (TMUX1208PWR candidate, C494728, 20,768) | | needs datasheet file |
| new | | brown-out on a slow solar-only start (F-15) | reset supervisor on RUN (TPS3839 / TPS3808 family in stock) | | needs datasheet file |
| B8 MCU | RP2350A (QFN-60, 30 GPIO, 4 ADC) | pin count: about 34 digital signals + 8 analogue once every EN, fault and sense line is counted (F-15); the A needs a mux AND an I/O expander | **RP2350B** (QFN-80, 48 GPIO, 8 ADC): removes both extra chips | C42415655, 7,493 | pin table being extracted; 10 x 10 mm instead of 7 x 7 |
| new | | Pi I2C must be isolated from the MCU bus (F-15) | bus switch or a second MCU I2C port for the Pi link | | topology choice in Phase 2 |

Kept as specified: BQ25756RRVR (C19272232, 5,321), LM74502 for B6, INA228AIDGSR (C2887910, 681: thin), RP2350A (C42411118, 5,625), RV-3028-C7 (C3019759, 1,788), TPS2553DBVR (C55266, 39,102), LM5123-Q1 (C3188675, 1,663).

## D-009  SPEC changes proposed after Phase 1 (need Adi's approval; SPEC.md is not edited until then)
Status: PROPOSED for Gate 1
1. **Charge current ceiling (PWR-003).** SPEC: ICHG resistor sets an 8 A hard ceiling. Problem: with blank or hung firmware the BQ25756 charges at that ceiling on its own, into a lone A pack rated about 3.4 A (F-09), and TI advises thermal monitoring above 5 A in open air (F-16). Proposal: CE pin pulled to "charge off" by default with a fallback jumper, and the hardware ceiling set for one pack, with the MCU switching in a second ICHG resistor as packs are added. Max with A + 2 B packs: 3.4 + 2 x 4.5 = 12.4 A standard charge, still capped at 8 A.
2. **B-port count** 3 to 2 (D-007).
3. **Board shape** L to a 70 x 100 rectangle (D-007, `state/CAD_SYNC.md`), pending Adi's floorplan pick on the CAD side.
4. **Pi harness** gains a Pi 3.3 V wire for the ID EEPROM (F-15); CON-006's pin list grows by one.
5. **Component height:** 5 mm top-side limit for power-stage parts is not achievable for the charger and boost inductors at these currents; proposal 8.0 mm, agreed with CAD (`state/CAD_SYNC.md`).

## D-010  Dock carrier board (asked for by the CAD session)
Status: PROPOSED, needs Adi's approval (new scope: a second, tiny PCB design not in the mega prompt)
What: a 2-layer board of about 45 x 15 mm per B dock, carrying the Mill-Max Maxnetic PCB-tail half and one right-angle Mini-Fit Jr header, 3 pins paralleled per pole. 4 pieces (2 in A, 2 in the B packs). Why: Adi does not solder, and solder-cup Maxnetic parts would need hand-wired pigtails, which the no-pigtail rule (INT-001) forbids.
Cost to the schedule: small if the outline and Maxnetic footprint arrive by Dec 3; it rides the same JLCPCB order. It gets the same checks as the main board (ERC, DRC, footprint audit against the Mill-Max drawing).
Open: who solders the Maxnetic parts to the carrier (JLCPCB will not stock them); temperature-rating exception for the Maxnetic (+80 C max vs the +85 C rule, REL-001); up to 0.12 V and 0.9 W worst case across a dock at 7.3 A.

## D-011  PV input protection architecture (B2)
Status: PROPOSED for Gate 1. Evidence: `state/calcs/pv_input.md`.
1. TVS: bidirectional 5 kW, 54 V stand-off (Brightking 5.0SMDJ54CA/TR13, C522701) across the connector after the fuse. Stand-off margin 1.05 at the -10 C burn-in case, 1.13 at Salonga, instead of the SPEC's 1.1: no real part meets 1.1 and the 85 V clamp limit together.
2. Reverse polarity: 100 V low-side N-FET in the PV return (same part as the charger FETs), as approved in the old design. No ideal-diode controller: the LM74700 named as an example in the SPEC cannot survive behind any usable TVS.
3. Night backfeed: no added part; rests on the power-stage topology and EN_REV = 0, to be measured at bring-up.
4. Exceptions to rule on: BQ25756 at over 80 % of its rating during a surge (unavoidable), 100 V parts over 80 % above 38 A of surge, PWR-016's wording.

## D-012  Battery A facts from the vendor page change B3 and the charger defaults
Status: PROPOSED for Gate 1. Source: CAD_SYNC exchange 7; RISKS R-008, R-009, R-010.
1. Battery connector becomes six circuits (discharge pair, charge pair, gauge pair), power pins on separate nets joined by links (R-008).
2. Main battery fuse 10 A instead of 15 A: the pack cannot deliver more than 7 A and its leads are 18 AWG. The B-pack ports keep their own electronic trip. SPEC says 15 A (B3, PRT-003), so this is Adi's call; the requirement text is not changed.
3. No-firmware charge ceiling: `calcs/charger_bq25756.md` proposes about 3.0 A (2.88 to 3.18 A). The A pack's standard charge is 1.32 A and its maximum 3.4 A, so 3.0 A is inside the maximum by 7 to 15 % but 2.3 times the standard rate. Choice for Adi: keep 3.0 A, or set the default to about 1.3 A and let firmware raise it.
4. Charge temperature sensing by an added NTC lead on the A pack (R-010).

## D-013  Reverse-battery block on the battery A input (addition to the SPEC)
Status: PROPOSED for Gate 1. Requirement: PRT-009.
The SPEC's only reverse-polarity part is the load disconnect (B6), which protects the loads but not the charger output, the INA228 or the always-on regulator, all of which sit on the battery side (`datasheets/lm74502.md` concern 12). A reversed pack would put -14.6 V on pins rated -0.3 V. Proposal: a second LM74502 with two back-to-back FETs between the battery fuse and the bus, enable tied to its supply so it is always on (TI's Figure 9-1 circuit, unchanged). Cost: two FETs, one controller, 45 uA typical / 65 uA maximum of standing current, about 2.5 to 3.8 mohm in the battery path. The battery TVS sits after it so a reversed pack cannot forward-bias the TVS. Also in `state/intent/B03_hub.yaml`: the bank shunt is on the high side between the bank node (battery A + both ports) and the system node (charger output + loads), so the INA228 sees the net current of all packs.

## D-014  Connector plan (replaces the vertical-header plan; changes CON-001, CON-008, CON-009 if approved)
Status: PROPOSED for Gate 1. Evidence: `state/datasheets/connectors.md`, PHASE1_FINDINGS F-31, CAD_SYNC exchange 11.
| Function | Part | Edge, Xb span | Terminals / wire | Load vs 80 % limit |
|---|---|---|---|---|
| Battery A, 4 power leads | Mini-Fit Jr 2x2 right-angle 39-30-1040 | top, 8..18 | HCS 45750, 18 AWG | 7 A vs 7.6 A |
| Battery gauge pair | JST GH 2-pin top entry | top strip | 26 AWG | signal |
| Dock ports x2 | Mini-Fit Jr 2-circuit right-angle 39-30-1020 | top, 19.5..25.5 and 27..33 | HCS, 16 AWG | 7.3 A vs 10 A |
| Starlink | Micro-Fit 2x2 right-angle 43045-0400, wired by column | top, 34.5..44.5 | 20 AWG | 2.2 A vs 4.4 A |
| Spares x2 | Micro-Fit 2-circuit right-angle 43045-0200 | top, 46..53 and 54.5..61.5 | 20 AWG | 3.4 A vs 5.6 A |
| PV | Mini-Fit Jr 2x3 right-angle 39-30-1060, 2 circuits used | bottom, 1..15 | HCS, 16 AWG | 7.3 A vs 8 A |
| Pi harness | Micro-Fit 14-circuit right-angle 43045-1401 (gold, 845 in stock) | bottom, 24..49 | 2 x +5 V, 3 x GND, 20 AWG | 2.5 A per pin if shared; either pin alone at 5 A is 100 to 111 % |
| Env, AudioMoth USB, button + LED | JST GH top entry, 4 / 5 / 6 pin | bottom corner Xb 50..66 | 26 AWG | under 0.8 A |
| Service USB-C | right-angle TYPE-C-31-M-12 | wall edge | lid-off use | n/a |
Points for Adi:
1. CON-001 ("4-pin, 2 circuits per polarity") cannot pass as worded: the maker forbids current sharing. The 2x2 here carries the pack's separate discharge and charge pairs, one lead per pin.
2. PV lead is 16 AWG, as the SPEC table says, not the 14 AWG CAD planned.
3. Battery 2x2 and PV 2x3 and dock 2-circuit share a family and differ only by pin count; partial insertion is untested. PV sits on the opposite edge from the battery and docks.
4. GH pin counts 5 and 6 differ from the "4-pin" in CON-008 / CON-009.
5. Both spares share one part and are interchangeable: accepted, both are the same switched output.
6. Mini-Fit Jr tin headers: field-life basis is 65 C for 3 years; HCS and Micro-Fit 10 years.
7. Who fits the through-hole Molex headers (JLC or by hand) is open until JLC's parts page is checked (CON-013).

## D-015  Battery A is the BatterySpace 57.6 Wh pack (CU-JAS351), the same pack as B
Status: DESIGN INPUT CHANGED by Adi on 29 Nov, as recorded by the enclosure session (`~/dome/dome_cad/v2/state/DECISIONS.md` D18: "im using the 57 wh batteryspace battery"). Not said to this session directly: to be confirmed at Gate 1. SPEC 1.1 still names the CU-K157 and is not edited.
Vendor-page facts (not measured): 3 leads, 305 mm, 20 AWG (red +, black -, white 10 k NTC); protection limit 12 A plus 7 A polyswitch; max discharge 7.3 A; charge standard 4.5 A, max 5.625 A to 14.6 V; cut-off 9.2 V; charge -10 to 45 C. Kit is 173 Wh, not 199.
What changes on the board:
1. Battery header J301 is 2 circuits plus the NTC lead on J101 (`state/intent/B03_hub.yaml`, `B01_charger.yaml`). The links R301/R302 and the gauge test points are gone. This replaces D-012 items 1 and 4 and the battery row of D-014.
2. R-008 (split charge / discharge leads) and R-010 (no NTC) are closed. R-009 stays: one pack still cannot carry the worst-case load alone.
3. The no-firmware charge ceiling of about 3.0 A is now below the pack's standard 4.5 A: D-012 item 3 is no longer a concern.
4. Fuse: 10 A still proposed (pack limit 7.3 A, 20 AWG leads).
Open points:
- The pack's 20 AWG leads at 7.3 A are 81 % of the Mini-Fit HCS rating for 20 AWG (9 A, 2-circuit housing); at the 7 A polyswitch level 78 %.
- The battery header is now the same 2-circuit part as the dock ports. A swap puts an identical pack on a port or on the battery input: no over-voltage, but the battery input has no port switch. A 2x2 housing would tell them apart but is rated 8 A at 20 AWG (7.3 A is 91 %). Adi to choose.
- The NTC's beta value is not on the vendor page, and it is not known whether the white lead returns to pack - inside the pack. The TS divider still assumes B3380.
- The enclosure is being re-studied around the thinner pack (CAD_SYNC exchange 12): the 70 x 100 board position is on hold, so the floorplan cannot be finished for Gate 1 until CAD issues a new envelope.

## D-016  Disposition of the N-version diff (`state/CRITIC/2026-11-29_nversion_diff.md`)
171 IC and connector pins compared: 150 same, 21 different. No IC pin differs except the charger's CE and FBG straps; the rest are connector pin-outs and parts present in one set only. Each difference, fixed or explained:
| Diff | Disposition |
|---|---|
| F1 Pi harness pin-out differs, +5 V and GND exchanged between the two sets | FIX, table rev 3 (after two critic rounds: rev 1 put +5 V above the ID pins, rev 2 put ID_SC beside +5 V). One table for board and harness: bottom row 1 = heartbeat; 2 = I2C SDA; 3 = I2C SCL; 4, 5 = GND; 6, 7 = empty; top row 8 = Pi 3.3 V present; 9 = shutdown request; 10 = ID_SD; 11 = ID_SC; 12 = GND; 13, 14 = +5 V. Nothing sits under +5 V, its only row neighbour is GND, no column holds a supply and ground. Circuit 1 position to be confirmed on the footprint. |
| F2 Starlink header by row vs by column | FIX. By column: 1, 3 = GND; 2, 4 = +30 V (connectors.md section 14 item 3). |
| F3 Charger output capacitors | FIX. 35 V polymers on both sides of the battery sense resistor and 50 V ceramics at the half-bridge; leakage sum redone in the idle budget. |
| F4 ACOV divider | FIX with D-011: 1 M / 63.4 k / 24.6 k 0.1 % (calc section 4b). Reverts if Adi rejects the 54 V TVS. |
| F5 Charger inductor | KEEP mine (SRP1265A-100M): the other part can leave the controller's L/DCR window. 81 % of rms rating stays a Gate 1 exception. |
| F6 No TVS on the Starlink output | FIX. Add, part to choose with a datasheet file (REL-005). |
| F7 No isolation links | FIX. One fitted link at the charger output, boost output and Pi buck output, each with a rated part (REL-006). |
| F8 No boost bypass | FIX. One 3-position selector (boost output / bypass) so both can never be fitted (critic H3). Bypass is a bring-up or emergency mode only: it exceeds one connector circuit's derated rating (REL-008). |
| F9 Force-on without firmware | FIX for the Pi rail (jumper + 2.2 k to the buck enable). Starlink force-on needs a switch-then-boost delay: OPEN, Adi to say whether REL-009 covers the Starlink. |
| F10 Pi shutdown FET gate divider | FIX. Logic-level FET (being chosen), pull-down on the MCU side of the series resistor. Same FET for the other two 2N7002 positions. |
| F11 Charger CE default | OPEN for Adi: D-009 (off by default) against PWR-030 (charge without the MCU). |
| F12 Switched FB leg return | KEEP mine (to GND): returning to FBG puts up to -26 V on a +/-20 V gate. Cost: about 19 uA when the leg is on with no PV; add to the idle budget. |
| F13 Bootstrap diode | FIX. PMEG10010ELR instead of V1FM10 (leakage 150 nA against 50 uA max). |
| F14 Heartbeat / present inputs | KEEP mine: both within pad limits. |
| F15 Series resistor in the Pi shutdown line | FIX. Add 330 ohm. |
| F16 Capacitor at the ideal-diode anode pin | FIX with F7: 100 nF at the pin. |
| F17 Bring-up footprints | FIX. Add the 10 k stand-in footprint for the NTC so the board charges on the bench. |
| F18 Test points | KEEP mine, no test point on FB. |
| F19 Pi power button | OPEN: CON-006 cannot be met as worded, the Pi 5 button is a pad pair, not a header pin. |
| F20 to F25 | Documentation only; taken into the intent revision. |
The intent blocks are revised in one pass after the Pi rail re-run and the FET choice land.

## D-017  Battery A input stage redesigned (replaces the D-013 circuit; reopens the battery rows of D-014 and D-015)
Status: PROPOSED for Gate 1. Requirement: PRT-009. Evidence: `state/calcs/battery_input_stage.md`, `state/CRITIC/2026-11-29_intent_revision.md` H1, H2, `state/intent/B03_hub.yaml`.
Why: the D-013 stage did not block a reversed pack plugged onto a live bus, and pulled a dead bus below ground. From the two power pins alone an empty connector and a cut-off pack look the same, so any circuit that can recover a cut-off pack also energises an empty connector.
Circuit: LM74502 with back-to-back FETs as before, supply on the pack side. Its enable now runs through a wire loop in the battery plug, so the FETs are off with no plug (on 0.2 to 0.6 s after mating, off 1.0 to 1.6 s after unplugging). The bypass that recovers a cut-off pack is 4.7 k through a P-FET that conducts only when the bus is above 1.5 to 3.3 V. A transistor clamps gate to source when the source node goes negative. Bus-side FET is a 60 V part.
Cost: battery header becomes 4 circuits (Molex 39-30-1040: +, -, and the two loop pins), about 0.3 mohm more resistance, standing current 68.6 uA typical / 91.4 uA maximum (was 45 / 65), ten more small parts.
After the independent critic (`state/CRITIC/2026-11-29_battery_input_stage.md`, 0 critical, 2 high): the stage does NOT fully close PRT-009. A reversed pack still meets closed FETs in three windows: (a) up to 2.0 s after any plug leaves a live bus (2.2 to 2.8 s if the bus was at the clamp); (b) if the loop pins mate more than 0.14 to 0.19 s before the power pins; (c) if a power terminal is open while the loop stays closed, with no time limit. Only the fuse and the pack's own protection act then. PRT-009 therefore needs a written exception from Adi for these windows, or a different approach. Critic fix applied: a clamp diode and series resistor on the enable pin (it was left 4.9 V below its limit after a reversed pack was unplugged); gate capacitors raised to 100 V. Eight single-part faults silently remove the protection, so bench tests B1 and B2 are to be run on every board, not once. Hot-plug overshoot on the pack side is not analysed (estimate: about 55 V on the 60 V FET); to be scoped with real leads. Corrected times: on 0.14 to 0.77 s (0.85 s at 8.8 V), off 1.6 to 2.0 s.
Before that review: on paper it passed all eight cases set for it; none is bench-tested. Bench tests B1 to B8 are listed in the calc; B1 and B2 (reversed supply on a dead bus and onto a live bus) must be run before any pack is connected.
Points for Adi:
1. 4-circuit battery plug with a loop wire: accept, or keep the 2-circuit plug (solder jumper JP301 closed) and log an exception to PRT-009 for a reversed pack plugged onto a live bus.
2. Connector rating: 20 AWG in a 4-circuit housing is rated 8 A by the maker's table (7.3 A is 91 %), although only two circuits carry current. INT-003 exception needed either way (2-circuit is 81 %).
3. Not covered: a pack that is both reversed and cut off; a plug held half-mated; mis-crimps into the loop positions; the NTC lead with a reversed pack (charger TS pin); cold margin below about -18 C rests on typical curves.

## D-018  (board shape NOT CONFIRMED: Adi, 30 Nov, said directly to this session that the shape is not confirmed yet; 174 x 66.5 is the working outline only)  Enclosure ground truth D19: board 174 x 66.5 mm, battery A is the 84 Wh bar (PR-CU-R567), wings LF-H, six-pin docks
Status: DESIGN INPUT, approved by Adi on 29 Nov as recorded by the enclosure session (`~/dome/dome_cad/v2/state/DECISIONS.md` D19: "looks good, lets make this our ground truth reference"; model `v2/scripts/prelim_tedx3.py`, commit c5d08a6). Supersedes D-015 (CU-JAS351) and the 70 x 100 outline. SPEC.md still names the CU-K157 and the old form factor and is not edited: SPEC change for Adi to confirm at Gate 1.
Facts (vendor pages, not measured):
- Battery A: BatterySpace PR-CU-R567, 12.8 V 6.6 Ah, 84 Wh, two 18 AWG 12 in leads, 7 A protection + 7 A polyswitch, charge 1.32 A standard / 3.3 A maximum, cut-off 8 V, no NTC lead, no temperature range stated.
- Wing packs: BatterySpace LF-H1P6S4R2WRH-V1, 57.6 Wh each, 7 A, charge 2.25 A standard / 3.45 A maximum, cut-off "set at >= 8 V", no NTC lead. Kit 199 Wh.
- Docks: six-pin Mill-Max Maxnetic, 2 + 2 power and 2 for the wing pack's taped NTC. 9 A per pin at 30 C rise, 7.2 A de-rated, 25 mohm max; no maker statement on paralleling pins.
- Board: 174 x 66.5 mm, 15.5 mm over, 3.5 mm under; all connectors on the lower long edge; Pi lying across below that edge; no battery beside the board.
What changes on the board:
1. Floorplan redrawn: `state/floorplan.md`, `out/floorplan.svg` (check PASS).
2. Battery header stays the 4-circuit Mini-Fit with the plug loop (D-017); with 18 AWG leads 7 A is 74 % of the 9.5 A rating: inside the 80 % rule. Closes point 2 of D-017.
3. A 10 k NTC is taped to each pack by the enclosure side. A's lead goes to J101. The two wing NTCs arrive through the dock connectors: two more temperature inputs are needed and the MCU has no free analogue input. OPEN: a small multiplexer or an I2C converter; not in the netlist yet.
4. Charger: no-firmware default about 3.0 A (2.88 to 3.18) is inside A's 3.3 A maximum by 4 % at the top of tolerance and 2.3 times its standard rate. Option: default about 1.3 A. The 8 A ceiling only with all three packs. For Adi.
5. Ports: 7 A continuous (was 7.3 A); trip unchanged.
6. Pack cut-off 8 V: the board input can fall to about 7.6 V at full current; the calcs' low-voltage corner (8.8 V) to be re-run.
7. Two dock pins in parallel per pole: worst split about 5 A on one pin (69 % of the de-rated figure), one pin open 97 %. Exception to the no-sharing rule for Adi.
8. Charge temperature limit: none published for either pack; 45 C kept as an assumption.

## D-019  Open items for Adi from the night of 29 to 30 Nov (both sessions worked on assumptions; nothing here is approved)
1. **Board depth.** The circuit blocks, drawn from real part sizes, do not fit 174 x 66.5 on one side or two (`state/placement/PACKING.md`). The board has to grow toward the top edge, to somewhere between about 76 and 92 mm (1 mm of kit height per mm), with three low blocks under the board, or more depth with nothing under it. Number follows from the second packing round.
2. **Battery A leads land in the middle of the connector edge** (Xb 84 to 98) instead of the right-hand bay, so power flows one way across the board. The enclosure side says this works.
3. **Outside environment sensor.** The enclosure side reports you dropped its socket ("I only need AudioMoth and power"). It is still in the SPEC (B16, CON-007) and in the netlist. Drop it from the board too?
4. **Service USB-C** becomes a vertical socket used with the lid off (no wall opening exists for it).
5. **Charge current with no firmware:** about 2.2 A recommended instead of 3.0 A (F-43). **8 A charge state** exceeds pack A's maximum even with all three packs.
6. **Always-on supply's lockout** overlaps the pack's last volt (F-43).
7. **Pack A's temperature sensor lead** to the charger is unprotected against touching pack + (F-43).
8. **Dock connector:** two pins in parallel per pole without the maker's word; six-pin Maxnetic carries the wing sensors.
9. **Two-sided assembly** (three low blocks under the board) if the depth is to stay under about 90 mm.
10. **Disk space on the Mac:** about 600 MB free; both sessions were stopped by it for part of the night. Nothing was deleted. The enclosure session's size list is in `state/CAD_SYNC.md`.
11. LM5163 footprint deviation (0.50 mm PV clearance copy) and the hand-fitted Molex Mini-Fit headers (not in JLC's assembly list): see F-47.

## D-020  Board depth and scope after packing rounds 3 and 4 (30 Nov; updates D-019 items 1, 3 and 9; nothing here is approved)
Evidence: F-52, F-53, F-54, F-55; `state/placement/PACKING.md`; `state/CRITIC/2026-11-30_layout_R4.md`; `state/CAD_SYNC.md` exchanges 27 to 31.
1. **Depth: 97 mm is the working number.** With blocks drawn from real pads, 174 x 92 does not fit: both columns of the board sum to about 97 mm. 92 is not shown to be reachable. The enclosure side says 97 hits nothing; the kit becomes 239.2 mm tall (234.0 at 92, 208.5 at the original 66.5). Adi to accept 97, or say what gives.
2. **Scope at 97 mm.** Without the outside-sensor port and the two spare outputs, everything has a place (layout not yet passing its checks). With them, the spares, the sensor / UI block and the always-on supply do not all fit on top. Adi to choose: drop the outside-sensor port (the shell already has no socket for it), drop or keep the spares, or allow more blocks under the board.
3. **Two-sided assembly.** The working layout puts one block under the board: the processor with its flash, clock and regulator (2.2 mm tall). The enclosure side has cleared the space. Costs a second assembly side at JLC. Adi to accept or refuse.
4. **A ninth support post** under the board near the middle, and seven of the shell's eight screws moved 1 to 5 mm: accepted by the enclosure side, for information.
5. **Heat (R-011), new figures.** Box sheds about 11 W at 70 C inside and 45 C outside (9 W if the Pi's post carries none of its heat); a typical day puts 9 to 12 W in it; Starlink + Pi puts 34 to 40 W. Charger FET at full load with the Pi at 5 W: marginal on the worst-case column (136 C against 130). Stepped lid blocks proposed.
6. **Starlink input clamp diode (SS54)** is probably not enough to keep the LM74910's pin inside -1 V in a full surge (F-55). Needs a different part or a bench capture before Gate 2.

## D-021  New working direction, 30 Nov morning: two LF-H packs in A, U-shaped board (relayed by the enclosure session; NOT yet confirmed by Adi to this session; nothing here is approved)
Evidence: `state/CAD_SYNC.md` exchanges 34 to 36; F-56, F-57, F-58; `state/calcs/two_pack_a.md`; `state/placement/outline_U1.json`. Supersedes D-018 (battery A = PR-CU-R567, outline) and D-020 items 1 to 4 if Adi confirms.
1. **Confirm the direction.** The enclosure session reports Adi judged the 174 x 97 version not worth it and asked for (a) two LF-H1P6S4R2WRH-V1 packs flat in A (four identical packs, 230 Wh) and (b) a board that wraps the Pi. The buildable form is a U: band 174 wide and D deep, plus a 43 x 60 leg each side of the Pi. Shell built at D = 70 as a stand-in: kit 387.2 wide x 212.0 tall x 50.2 thick.
2. **Band depth D.** By area only: 70 to 74 mm with everything on top, 64 to 67 mm with three small blocks under a leg. No packed layout yet.
3. **Docks: pluggable or soldered leads.** Pluggable dock headers fit the plug edge only with zero slack and no screw on the lower edge. Soldered dock leads (pluggable at the carrier end) leave about 10 mm spare. Or the right leg narrows to 38 mm for 5 mm more edge.
4. **Two battery-A inputs.** Two headers, each with its own 10 A fuse and reverse-battery stage (about 1,026 mm2, 32 parts). Shared stage and joined leads are ruled out on reversed-pack grounds (F-57).
5. **Mismatched packs in A.** Nothing limits current between the two packs. Add a voltage-match gate (as the docks have), or accept a fitting procedure (both packs charged before plugging in)?
6. **Charge default about 2.2 A** (R114 22.6 k, R115 8.66 k): safe for a single pack. Firmware ceiling 10.35 A for four packs.
7. **Second A pack's temperature:** a window comparator that stops the charger (11 small parts), bench check needed; or firmware only.
8. **R-009** (one pack cannot carry Starlink + Pi): much reduced with two packs in A, not closed on the worst-case bound, and back in full if one A pack is absent. Should the board sense each A pack's presence or current (second ADS1115 or per-pack sense)?
9. Scope questions of D-020 items 2 and 3 (outside-sensor port, spares, parts under the board) stand.

## D-022  Adi's decisions, 30 Nov (given directly to the PCB session, in answer to the shrink study F-65)
Adi's words: "yes dish runs form battery directly, its two 100w panels in series bu thtat cna be adjusted depending on waht is best for the board, no two sided assembly, six layers is too much as this should be a very ismple board, and yes there will be two packs in dome a but if needed we can get rid fo one."
1. **Starlink runs from the battery directly: the 30 V boost is removed.** Supersedes the 30 V output of PWR-008 by the owner's decision (the requirement text in SPEC.md is not edited; this entry is the record). The Starlink path keeps its switch and protection. To do: redesign note with currents at 10 to 14.6 V, connector and cable drop, low-voltage behaviour (`state/calcs/starlink_direct.md`), then the netlist change in B12.
2. **Panels: two 100 W in series today, but the arrangement may change to what suits the board.** To do: compare series against parallel for the board (input voltage rating, capacitors, FETs, current, connector, fuse) in `state/calcs/pv_config.md` and recommend.
3. **No two-sided assembly.** All surface-mount parts on top. (My reading: a hand-fitted through-hole connector on the underside is not "assembly"; to be confirmed with Adi before relying on it.)
4. **4 layers.** 6 layers ruled out.
5. **Two packs in A confirmed** (D-021 item 1 for the packs). One may be dropped if needed for size.
Also from Adi via the enclosure session (CAD_SYNC exchanges 47 and 50): no stacked board; nothing on top of the Pi; the board is U-shaped round the Pi; the priority is the size the board needs to work properly.
Consequences: D-020 item 3 (processor under the board) is refused; the U layouts U2b with parts under the band are void; the board is the one-sided U (outline U2) without the boost.

## D-023  Deviation to be ruled on by Adi: the "no power path doubles back" test in the packing checker (mega prompt section 19.1)
In round 11 the packing checker's `flow` test (fail if a power chain runs back more than 15 mm; the 15 mm was a round-3 figure with no source) was changed, on the coordinator's instruction, to a warning plus an electrical test (fail if a bus is missing or its copper drop or loss is over budget). The independent review (F-68, H2) points out that this switches off the mega prompt's section 19.1 rule and that the new budgets are not all from calcs. Standing until Adi rules: every remaining flow warning is listed with its drop and loss in each layout's check output; budgets are to be taken from the calcs; the Gate 1 floorplan must show the list. Options for Adi: (a) accept the electrical test in place of the geometric one; (b) require zero doubling back (needs the battery stage module redrawn and probably more area).

## HUMAN GATE 1  (target Dec 2)
Status: **SIGNED by Adi, 5 Dec 2026**, verbatim: "I sign gate 1."
What was presented and is approved with it:
- the netlist at commit 461e339 / 4dbf951 (435 parts, 411 fitted, D-001 to D-078);
- the calculations and the exceptions list in PLAN.md;
- the I2C and GPIO maps;
- floorplan V18 at commit d9b572a: 42 of 47 checker rows, 48 of 48 seeds; the 5 open rows are routing / KiCad-placement items listed in HANDOFF_V18.md;
- outline V9 with 5 posts and 6 rests.

Presented for signature in the same message and taken as signed with this gate (Adi to say if not):
- the scoped D-054 PV clearance rule: 1.0 mm to signal, connectors, test points and metal; 0.6 mm inside the power stage; U101's own pins exempt (D-079);
- the 6 mm limit for the D110 to D112 pin clamps;
- the boost 10 uF loop limit counted at the capacitor's real size.

Still open after the gate:
- the enclosure's written acceptance of outline V9;
- the panel datasheet;
- the pack vendor's precharge requirement;
- the bench tests before ordering.

Next: schematic capture (Phase 3).
## HUMAN GATE 2  (target Dec 5)
Status: NOT REACHED
## HUMAN GATE 3  (target Dec 8)
Status: NOT REACHED

## D-024 (2026-12-01): battery packs must not charge each other (Adi, direct)
Adi, 1 Dec 2026, in answer to the reference-design finding that the LM74502 does not block reverse current (`state/refs/VENDOR_REFERENCE_DESIGNS.md`, check 2): "yeah i dont want battery packs charging eachother."
What it changes: the battery A input stages (B03, and the second stage proposed in `calcs/two_pack_a.md`) and the dock ports (B04) may not let current flow from one pack into another. The same packs still have to be charged from the charger, so a plain ideal diode per pack is not enough on its own.
Status: requirement recorded. The circuit that meets it is NOT chosen: `state/calcs/pack_isolation.md` (owed) compares the options with numbers. No netlist change until Adi approves one.
Also asked the same day: an expert critic agent (`dome_a_board/.claude/agents/pcb-critic.md`) and a project skill for the KiCad tools (`dome_a_board/.claude/skills/dome-kicad/SKILL.md`); reference-design studies (F-76).

## D-025 (2026-12-02, overnight): schedule slip and proposed re-plan (PROPOSAL, needs Adi; ground truth section 15, critic H9)
The section 15 dates cannot be met. Reason: on 1 Dec the whole-design review found the design NOT FIT for Gate 1 (`state/CRITIC/2026-12-01_whole_design.md`): no pack-isolation circuit for D-024, three decisions not yet in the netlist, no floorplan passing on the frozen enclosure outline, no pack or panel datasheet.

| Milestone | Section 15 date | Projected, if Adi rules on the list below on 2 Dec | If rulings come later |
|---|---|---|---|
| HUMAN GATE 1 | Dec 2 | Dec 4 to 5 | rulings + 2 to 3 days |
| HUMAN GATE 2 (schematic) | Dec 5 | Dec 8 to 9 | Gate 1 + 3 to 4 working days |
| HUMAN GATE 3 and order | Dec 8 | Dec 14 to 16 | Gate 2 + 5 to 7 days |
| Boards arrive (JLC assembled, expedited, plus hand-fitted headers) | Dec 17 to 19 | Dec 24 to 29 | |
| Bring-up and burn-in before Jan 2 | 14 days | 4 to 9 days, across the holidays | |
| Deploy | Jan 4 | Jan 4 only with the cuts below; otherwise mid-January | |
Source of the estimates: the critic's answer F (same file). They are estimates, not commitments.

Proposed cuts (section 15 scope rule: nice-to-haves first, never protection, derating, fallbacks, test points or verification):
1. Spare 12 V outputs (B13) and their connectors: out of Rev A. Already absent from every layout since round 15.
2. Outside-sensor port (B16): out of Rev A. The enclosure has no opening for it.
3. Rail LEDs and bottom-silk art (section 14): out.
4. Pack isolation: use the reference-design ideal-diode class (A1) rather than a new custom circuit, or fewer packs.

Rulings needed from Adi on 2 Dec to hold the middle column (each with its evidence in `state/GATE1_SUMMARY.md` section 7 and `overnight/MORNING_REPORT.md`): D-024 reading and circuit class; panels series or parallel; cuts 1 to 3; main fuse 10 A or 15 A; D-023 flow rule; charger behaviour with no firmware; the reversed-battery exception.
Two tests that need no board and decide parts, to run this week: the dish on a bench supply from 12 to 14.6 V through a series resistor; current between two real packs at a known voltage difference.
Status: PROPOSAL. Nothing is cut until Adi says so.

## D-026 (2026-12-01, about 23:00, Adi, direct, during the overnight run)
Adi's words: "(if boost converster can fit, it may be added). also, i dont want battereis to be able to charge eachtoher"
1. **Starlink boost: optional, only if it fits.** D-022 item 1 stands as the baseline (dish from the battery bus, B12 as revised in commit 9f6831b). The 30 V boost may come back if a passing floorplan on the frozen envelope has room for it. The boost circuit as last reviewed is in git at bd4deaa (`state/intent/B12_starlink.yaml`) with `state/calcs/boost_lm5123.md`. My reading: the boost is not to be traded against protection, fallbacks or the pack-isolation parts; it is the last thing placed. Until a layout passes without it, "can fit" is not shown either way. Kept compatible meanwhile: the switch's breaker values stay at the levels that also suit a boost or an external boost lead.
2. **Packs must not be ABLE to charge each other.** This settles the two readings the critic asked about (`state/CRITIC/2026-12-01_whole_design.md` answer B): it is reading (ii), a hardware guarantee, not a firmware rule. That means the two-rail ideal-diode class (class 2 there, "A1" in `state/calcs/pack_isolation.md`): each pack feeds the loads through its own ideal diode and is charged through its own ideal diode, and no common bidirectional bus joins the packs. The firmware-only class is ruled out.
Status: item 2 is a decision on the class. The circuit itself is still a proposal (`state/calcs/pack_isolation_a1.md`) under critic review tonight; the netlist change for B03 / B04 is made on the overnight branch only after that review.

## D-027 (2026-12-02, overnight, agent's choice on the review branch; needs Adi): Starlink output header and breaker
Corrects my own sentence in D-026 item 1 ("the switch's breaker values stay at the levels that also suit a boost"). The independent review (`state/CRITIC/2026-12-02_b12_direct_and_pv_surge.md` C1) showed that those values left the output protected above its header contact, its wire and the 10 A main fuse.
Chosen on branch `overnight/2026-12-01`: J1201 = Mini-Fit Jr 2-circuit 39-30-1020 with HCS terminals on 18 AWG (option G of `state/calcs/starlink_direct.md` section 4: 60 % of the derated figure at 5.00 A); breaker 6.1 / 8.2 / 10.4 A and fast trip 11.1 / 12.6 / 14.6 A (R1204 36.5 k, R1203 499R, R1205 5.11 k); Starlink force-on jumper JP1203 + R1228 added (REL-009).
Given up: an external 30 V boost lead plugged into this header would trip the breaker. If the boost returns on the board (D-026 item 1) the three values and the header are derived again with it.
For Adi: (1) the header is the same part as the dock ports, so INT-004 ("wrong socket mechanically impossible") is not met; on paper a wrong plug does no harm either way (untested); accept with labelled harnesses, or ask for a keyed part. (2) The undervoltage ladder resistor R1208 and the dish's behaviour at 12 V still wait for the bench test on the real dish.
Alternative not taken: keep the Micro-Fit header on 18 AWG (96 % of the derated figure, no board change).
**V6b line (2026-12-02, late, agent's pick, reverses the D-027 header choice; needs Adi):** J1201 changes from the Mini-Fit Jr 39-30-1020 (the dock-port part) to a JST VH side-entry header B2PS-VH (C158007), 16 AWG dish lead. Reason: critic `state/CRITIC/2026-12-02_v6_netlist.md` H2: with the BTG7016A in place of the LM74910 a wing pack on the old header was unfused and could be charged from the bank (btg7016a-1epw.md 7.3.1, p.32). The VH posts are 3.96 mm apart (VH p.3), the Mini-Fit pack plugs 4.20 / 5.50 mm (MF-RA p.1): no pack plug can land on both posts (no maker statement; bench B7 stays). Cost: the VH is rated 10 A with AWG 16 on the standard header (VH p.1), so the I2t ceiling the switch lets through for ever (8.3 A, `calcs/starlink_hss.md` 3) is 104 % of the derated 8.0 A (R18 FAILS; the Mini-Fit HCS part was 99 %); the 5.00 A design load is 63 %. Tin only (no gold on the sheet). Output TVS D1204 kept. Checker: the pack-isolation walk again reaches J1201 (BTG7016A classified as conducting both ways, `rules.yaml` pack_isolation) and fails if J1201 is the part of a pack connector (seed V6j). For Adi: accept the VH (recommended: a mix-up that charges one pack from another is worse than this overrun), or keep the Mini-Fit with labelled harnesses and sign INT-004 with the H2 consequence written in. **Corrected 2 Dec 2026 (V6d, critic `state/CRITIC/2026-12-02_v6b_netlist.md` M4; the earlier text said the overrun was 'a slow-overload corner the I2t curve ends within minutes at most', which is false):** the switch can hold 8.3 A indefinitely: on I2t curve 1 it 'carries at most 8.3 A for ever' and does not trip (`calcs/starlink_hss.md` section 3, line 43). 8.3 A through J1201 is 104 % of the JST VH's derated rating (10 A with AWG 16 x 0.8 = 8.0 A, VH p.1; R18 FAILS), with no time limit. At that current in 70 C box air the switch junction reaches about 149 C and only its thermal shutdown (150 to 200 C) might end it (`calcs/starlink_hss.md` section 7 table, row "I2t curve-1 maximum, for ever"). The 5.00 A design load is 63 %. So the owner is asked to accept a contact run at 104 % of its derated rating for as long as a slow overload lasts, or to pick a lower I2t curve / a Pi software trip on IS with a number.

## D-028 (2026-12-02, morning, Adi, direct; plus the agent's picks where Adi did not answer)
Adi's words: "tbh i think its very iportant that packs cant charge eachtoehr, acause that way a battery close to death (lower cvoltage) and a fresher battery can still work together. imo its an important aspect. adn then the soalr panels shoudl be able to charge all of them. maybe find a seperate env sensor that can connect over usb a or something and i keep it in the audiomoth casing."
1. **Pack isolation is a core function, confirmed (D-026 item 2 stands).** Stated purpose: a nearly flat pack and a fresh pack work on the bus together. The panels must charge ALL packs. My reading: all four packs (two in A, two docks), so variant V4 of `state/calcs/pack_isolation_a2.md` section 1.3 is the one applied to B01 / B03 / B04 on the review branch.
2. **Outside environmental sensor port (B16) leaves the board.** Replaced by a bought USB sensor on the Pi side, kept in the AudioMoth casing (part to be chosen; candidates in the session reply of 2 Dec). Consequence to settle off-board: the AudioMoth lead carries one USB device, so a second device needs a small hub in the casing or a second lead. The MCU can no longer read outside conditions with the Pi off.
3. **Agent's picks, NOT answered by Adi, used so work continues (flagged for him):** (a) the guarantee is not doubled against one failed FET (no second charge diode; `pack_isolation_a2.md` section 8 item 3 as "accept", detection by firmware); (b) reversed-pack rule "unplug the panel, wait 30 s, then change an A pack" accepted as the exception text of section 3.4; (c) GV-5 fallback stays as pads with the procedure "rewire the panels in parallel first" (RISKS R-013); (d) spare outputs (B13) cut per D-025; rail LEDs were never in the netlist, so nothing to cut (SHO-003 stays not met).
Status: the battery circuit stays UNVERIFIED until the BQ25756EVM bench afternoon (`pack_isolation_a2.md` 5.3). No requirement marked passing.

## D-029 (2026-12-02, evening, Adi, relayed by the enclosure session; to be confirmed by Adi in this session): board cuts, Pi 5 is the only computer
Adi's words as relayed: "yes, cut theser, ESPECIALLY the second computer. id like for you to make it simple with good functionaluty, not this overcomplication i never asked for." Earlier, as relayed: "the mppt and voltage regulator + relay cannot be taking up this much space ... make it simple solid like i asked".
1. **Supervisor MCU block removed entirely** (RP2350B, flash, crystal, RTC, coin cell, service USB-C, LM5163 always-on rail). The Pi 5 is the only computer: its own RTC and wake alarm, its own watchdog; it writes the charger, reads the monitors, drives the enables. **Overrides ground-truth block B8 and MCU-005** by the owner's decision. The charger must be safe with no host.
2. **Dock port switches removed:** each dock = fuse + TVS crowbar + its charge diode's EN under Pi control, default off. A reversed dock pack blows its fuse (accepted).
3. **A-pack LM74502 reverse-block stages removed:** fuse + TVS crowbar. A reversed A pack blows F301 / F321 (accepted). Reversed-pack analysis to be redone.
4. **Starlink:** one smart high-side switch with current limit replaces LM74910 + breaker; output TVS kept; dish start-up surge on the bench list.
5. **Kept:** test points, fallback links, the I2C isolator, the discharge FET pair, pack isolation (D-026 / D-028). HAT ID EEPROM may go if config.txt covers it.
6. **Standing direction:** simple and solid, nothing he did not ask for. A block that exists only because the old spec listed it is put to him before it is carried.
7. Owed to him: Pi 5 off-state current and alarm-wake facts on file, and the energy budget re-checked; tell him plainly if it does not survive.

## D-030 (2026-12-02, night, Adi, relayed by the enclosure session): keep the panel power button; HAT ID EEPROM goes
Relayed: KEEP the panel power button ("easy-to-use power button, firm"). The HAT ID EEPROM can go (config.txt usb_max_current_enable=1 does its job). J1001 circuit count is the board's to set (up to 20 fits the left leg).
My reading: the button must really turn the Pi on from halted and off cleanly when running. A Pi 5 GPIO cannot wake a halted Pi 5 (critic 2026-12-02_v6 H4); the Pi 5's own power-button pads J2 do both (raspberry_pi_5_power.md). Agent's pick, needs Adi: the panel button is wired to the Pi's J2 through the harness, its LED ring (if any) from a Pi GPIO.
**V6d line (2026-12-02, night):** wake timer removed (agent's call for simplicity, critic v6b H2/M1); a Pi that halts without a valid alarm stays off until the panel button is pressed: owner exception. Removed: U1004 TPL5010, U1005 TPS70933, R1024, R1025, R1026, R1027, C1019, C1020, C1021 and the nets PI_TMR_3V3, PI_TMR_DLY, PI_TMR_RST, PI_TMR_PET, PI_TMR_DONE; J1001 circuit 13 is empty (no terminal); their rules.yaml rows are listed in `overnight/checks/rules_v6d_removed_rows.txt`. Same batch: test pads on every rail and enable line that had none (critic v6b M9, ground truth 16.3): TP1005 PI_5V_EN, TP1006 PI_ISO_EN, TP114 CHG_CE_PIN, TP1403 AM_EN, TP1203 SL_IN, TP1204 SL_DENP, TP1205 SL_OUT, held by the new rule R25.

## D-031 (2026-12-03, agent's pick, needs Adi): copper stack-up 4 layers, 1.6 mm, 2 oz outer / 1 oz inner
Asked for by the plan-freeze review (`state/CRITIC/2026-12-03_plan_freeze.md` fix 1, H1, M1, M5, M6). Not approved: Adi decides.
1. **4 layers, 1.6 mm FR4, 2 oz finished outer copper, 1 oz finished inner copper.** JLCPCB offers it: "Multi-layer: 1 oz / 2 oz" outer, inner "0.5 oz / 1 oz / 2 oz", "0.5oz by default" (`state/datasheets/jlcpcb_capabilities.md`, capability page read 3 Dec 2026). SPEC 1.4 already asks for 2 oz. A named JLC stack-up for 2 / 1 oz is NOT ON FILE (the impedance page lists 1 oz / 0.5 oz only): confirm at order.
2. **Why:** at 2 oz every outer width halves (`calcs/trace_widths.md` 1, re-run on V6g): the CHG_BUS feed to the A1 / A2 charge diodes needs 1.9 mm (two fit the 7.78 mm window, critic H1), the dock R / A1 gap fits with margin (M1), the bank copper rule becomes 2.0 mm per side doubled (I2t). 1 oz inner makes inner 1 a stronger plane (12.6 A in a 19.5 mm band instead of 39 mm, `calcs/layer_count.md` V6g rule 5).
3. **Layers:** inner 1 GND only (no signal, no other net), inner 2 slow signals and PI_3V3 (no power net of 1 A or more), outer layers all power (`calcs/layer_count.md` V6g table). Plane rules (via-field pitch 1.3 mm with unused inner pads removed, vias per power pad, solid inner-1 ties for the high-current minus pins): same file, rules 1 to 5.
4. **Costs and side effects:** price and lead time against 1 oz / 0.5 oz NOT ON FILE (no quote taken: no spend); 2 oz minimum track / space 0.15 / 0.15 mm (meets ground truth 5.6); 2 oz PTH annular ring 0.254 mm, so vias become 0.3 / 0.85 mm instead of the 5.6 default 0.3 / 0.6 (Adi to accept); hand-fitting the through-hole headers onto 2 oz copper with a solid inner-1 tie is a bench item.
5. Alternative not taken: 1 oz outer with every high-current path doubled and the A cells moved apart about 0.3 mm (critic H1 option); tighter and leaves no margin in the dock R / A1 gap.
Status: PROPOSAL (agent's pick). `trace_widths.md`, `layer_count.md` and `protection_coordination.md` are re-run on it; no requirement marked passing.

## D-032 (2026-12-03, agent's pick, not answered by Adi): dock charge path = LM74800 ideal diode + load switch with a back-to-back FET pair
Asked for by `state/CRITIC/2026-12-03_schematic_readiness.md` C1: with EN low the V6 LM74700 charge diodes (U407 / U437 + Q405 / Q435) still charged the docks through the FET body diode (LM74700-Q1 p.15), so "docks charge only with the Pi on" and the software temperature limit (PLAN exception 4) did not hold.
1. **U407 / U437 = TI LM74800QDRRRQ1 (LCSC C3215600, stock 3617 on 3 Dec 2026)**, common-drain pair Q405 (DGATE) + new Q408 (HGATE), Q435 + new Q438; NTMFS5C670NLT1G for all four (same part as before). New C416 / C446 (VS 0.1 uF); C412 / C442 now CAP-to-VS 0.1 uF GCJ (were 0.47 uF VCAP-to-ANODE). EN pull-downs R429 / R459 4.7 k -> 2.7 k (shutdown under 0.3 V against the Pi pad bound). VSNS / SW to VS, OV to GND (tie-off not stated by TI: UNVERIFIED), RTN pad floating. +4 parts.
2. Why this: EN low turns both gates off and the opposed body diodes block both ways (lm7480.md section 3, p.16, p.17); it keeps "off with the Pi off" and makes the NTC + software temperature gating real. 8 A: 0.66 W per FET, about 110 C on 60 K/W in 70 C air (lm7480.md section 6, pack_isolation_v7.md 3).
3. Alternatives not taken: (a) hardware cold / hot gating per wing with the single FET (critic C1 option b): more parts, and the body diode still carries the charger current; (b) LM74800MDRRR C7216630 (catalog grade, 2195 in stock, dearer, weaker datasheet); (c) LM74801 (no ideal-diode regulation; not needed).
4. Topology: common drain (TI Figure 10-1, p.19). The task text said "common-source"; TI shows common source for 200 V load-dump input protection only (p.18, p.29). Both block both ways when off; common drain is TI's design example at 12 V. Owner may overrule.
5. Cost: in a reversed dock the LM74800 OUT pin goes to about -7.3 V against its -0.3 V row (UNVERIFIED survival, reversed_pack_v6.md 3b); the dock charge FETs no longer carry the fault. New check: rule R27 (off paths) and seeds V7a to V7f.
Status: PROPOSAL (agent's pick). No requirement marked passing.

## D-033 (2026-12-03, agent's pick on the owner's standing direction D-029 item 6, not answered by Adi): the extras of critic M5 are cut
Cut, per the critic's scope table and the task: load disconnect U601 / Q601 / Q602 / C601 / C602 / C603 / R603 / TP601 (VLOAD merged into VBAT_SYS; inrush `calcs/load_inrush_v7.md`: fuse I2t 0.25 % worst, Dd 261 A peak against 440 A / 10 us); charge monitor U103 + R160 / R152 / R153 / C140 / C141 (BQ25756 IBAT ADC instead); PCA9306 U1003 + R1009 / R1010 / C1014 / TP1006 and the board pull-ups R1011 / R1012 (bus A wired to the Pi, its own 1.8 k pull-ups; `calcs/i2c_map.md`); pull-ups R123 to R126 and R1403 (INT / STAT1 / STAT2 / PG / FAULT left open, nc with the datasheet reason); SHT40 U1501 + C1501 (B15 to `state/intent/removed/`); Q106 / R115 / R116 (8 A hardware ceiling: 8 A now only by the Pi's register write). Kept as told: DNP fallback links and pads, test points, discharge FET pairs.
Lost: inrush limiting on VBAT_SYS (shown harmless), an independent charge-current reading, the hardware 8 A option, the inside humidity reading. D-029 item 5 kept the isolator; this reverses that relayed line: owner to confirm.
Parts 390 -> 363 (fitted 364 -> 339) including D-032's +4.

## D-034 (2026-12-03, agent's pick, not answered by Adi): Pi 5 V set point inside PWR-007
Critic M7. R1020 1.00k 0.1 % -> 100 R 1 %: buck 5.021 / 5.106 / 5.192 V, inside 4.998 to 5.202 V (calcs/pi_rail.md V7 bullet; tps56837.md p.5). Cost: header 4.825 V at 5 A in the worst corner, 36 mV under the Pi's worst-case 4.86 V under-voltage flag (typical 4.997 V). Alternative: option D (5.160 V), inside the Pi's limits, 47 mV over PWR-007. Owner exception.

## D-035 (2026-12-03, agent's pick, not answered by Adi): parts of critic M4
F201 = Littelfuse 0451010.MRL (C44479, stock 14447; "STILL OPEN" closed). 0.1 % resistors: Yageo RT0603 / RT1206 / AT0603 and Viking ARG05 parts with LCSC numbers in B01 / B10 (stocks in the block notes). **R109 24.6 k 0.1 % (C861250) has 15 in stock: buy or consign before the order.** R201 = Vishay CRCW1206100KFKEAHP (C3960492, 200 V, crcw1206-hp.md p.1). R107 = Yageo RT1206BRD071ML (C309662): working voltage UNVERIFIED (datasheet not on file). D105 / D108 = BZT52C5V1 C19077401 (DNP; `datasheets/bzt52c5v1.md`). C1402 = CL21B106KOQNNNE C95841 (DC bias UNVERIFIED). 22 uF GRM32ER71E226KE15L (C21397, 89519) keeps 17.5 uF each at 5 V (tps56837.md p.20); 10 uF CL31B106KBHNNNE (C89632, 173053) keeps 37.6 % at 14.6 V (cl31b106kbhnnne.md). J1001, J201: no JLC listing: hand-fit. Basic R / C stay value-only (JLC basic at capture).

## D-036 (2026-12-03, agent's pick, not answered by Adi): R109 (24.6 k 0.1 %) built as a stocked series pair
The single part RT0603BRD0724K6L (C861250) had 15 in stock at JLC (live lookup 3 Dec 2026); no other 24.6 k 0.1 % part is stocked. R3 of the ACUV / ACOV divider is now **R109 24.3 k 0.1 % (RT0603BRD0724K3L, C136968, stock 23715) + new R161 300 R 0.1 % (RT0603BRD07300RL, C705763, stock 6169)** in series, new net CHG_ACOV_MID. Sum 24.6 k exactly; both parts off the same way move the sum by 0.1 %, the tolerance `calcs/charger_bq25756.md` 4b already carries, so ACOV stays 52.26 to 53.45 V (window 51.64 to 54 V). rules.yaml R4 legs and seed S07c follow the pair. +1 part (364 / 340 fitted).
Rejected: a single stocked E192 value for R3 with R2 re-cut (24.3 k or 24.9 k): with R1 fixed at 1 M, holding ACOV moves ACUV to about 15.8 V or 11.9 V (now 13.6 V). Rejected: buy or consign C861250 (15 in stock).
Other V7 picks checked the same day (live JLC lookup): every 0.1 % resistor and every V7-picked part has 500 or more in stock (lowest: CSS2H-2512R-1L00F 2276, MWSA1004S 1652; full list `state/stock/v7_calcs_stock_2026-12-03.txt`), except BTG7016A-1EPW (70, already on the buy list). J1001, J201 stay hand-fit.
Status: PROPOSAL (agent's pick). No requirement marked passing.

## D-037 (2026-12-03, agent's pick, not answered by Adi): Pi 5 V set point raised to clear the Pi's 4.86 V flag (replaces D-034's value)
R1020 100 R -> **1.05 k 1 %**: R6 = 75.0 k + 49.9 R + 1.05 k over 10.0 k, buck 5.079 / 5.166 / 5.253 V. Worst corner at the Pi's pins at 5 A **4.871 V** (flag 4.86 V); no load at most **5.240 V** (working ceiling 5.25 V, the CM5 figure; the Pi 5 publishes none). `calcs/pi_rail.md` section 3a, harness read from the netlist (2 x +5 V, 4 x GND, 22 AWG; board-end contact at the Micro-Fit datasheet maximum 15 mohm, UF3-PS p.12; Pi-end socket 20 mohm ASSUMED). With the corrected harness D-034's 100 R gives 4.815 V, not 4.825 V.
Why: the owner wants the flag designed out. The three routes of the brief, checked: (1) a set point inside PWR-007 cannot do it: the divider is already 0.1 %, the band is VFB +/-1.5 % (tps56837.md p.5), the best inside 5.202 V is 4.822 V; (2) the TPS56837 has no remote sense (FB only, p.3), and a sense wire through the harness lets one shorted crimp drive the Pi to battery voltage; (3) the +5 V circuit count is fixed at 2 by the Pi's two 5 V header pins; six GND circuits gain 17 mV, not enough inside PWR-007 (4.839 V). So one resistor, margins balanced (9 / 10 mV).
Cost: PWR-007's +2 % (5.202 V) is passed by 51 mV at the buck in the top corner (PWR-018 allows a raise for harness drop within the Pi's limits); rules.yaml R4 keeps PWR-007's window and reports it (32 open findings). Net design currents BAT_BANK, VBAT_SYS, GND and the four pack nodes 12.6 -> 12.7 A (Pi buck limit referred to the bus at the higher output, trace_widths.md 2.2).
Rejected: re-pin J1001 (+5 V on 10 / 20, GND on 9 / 19, six GND) with R1020 909 R: margins 18 / 18 mV and 43 mV over PWR-007, but a new harness table, two more wires and re-targeted seeds; not the simplest. Owner may prefer it.
Status: PROPOSAL (agent's pick). Bench: Pi pins at 0 A and 5 A on the first board.

## D-038 (2026-12-03, agent's pick, not answered by Adi): J1001 six GND circuits, Pi set point centred in the Pi's window; PWR-007 is a REQUIREMENT CONFLICT (supersedes D-037's value)
1. **J1001 re-pin (empty circuits only):** 9 NC -> GND, 10 NC -> +5V_PI, 19 +5V_PI -> GND; +5 V on 10 and 20, GND on 4, 5, 8, 9, 18, 19. +5 V on 19 could not stay: GND on 9 would sit under it in one column, which D-016 F1 forbids (rule kept); +5 V on 10 / 20 is one column of +5 V, its row neighbours (9, 19) are GND. More than two +5 V circuits is not possible without a splice: the Pi has two 5 V header pins (rpi5.md section 1). Harness: two more GND wires to Pi GND pins.
2. **R1020 1.05 k -> 909 R 1 %**, centred: Pi pins at 5 A worst **4.880 V** (floor 4.86 V: 4.63 V +5 %, [DOC-PSU] 'Power supply warnings', rpi5.md section 2 item 4), no load at most **5.232 V** (ceiling 5.25 V: CM5 '4.75 V to 5.25 V main power input', [CM5] p.20, rpi5.md item 6; the Pi 5 publishes no maximum, item 5). Margins 18 / 18 mV. `calcs/pi_rail.md` section 3a. `raspberry_pi_5_power.md` carries no voltage figure.
3. **Contact resistance:** board end VERIFIED, Micro-Fit 10 + 5 mohm maximum initial (molex_ps-43045-001_microfit.txt section 6.1 items 1, 2, p.12). Pi end UNVERIFIED: no C-Grid III sheet and no Raspberry Pi header-contact figure on file; 20 mohm ASSUMED. Bound instead: the pick holds 4.86 V for any Pi-end contact up to 25 mohm maximum [calc].
4. **Requirement conflict, not an exception.** With six GND the worst drop is 191 mV; the lowest buck output inside 5.1 V +/-2 % is 4.998 V, and 4.998 - 0.191 = 4.807 V is under the Pi's 4.86 V for every set point inside PWR-007 (best: 4.839 V). The TPS56837 has no remote sense (FB only, p.3). PWR-018 already says the set point may be raised for harness drop within the Pi 5's input limits; PWR-007's centre value contradicts it. **The Pi's own limits govern.**
   **Proposed PWR-007 text for Adi to approve (SPEC / requirements not edited by me):** "Pi 5 V rail: at the Pi's 5 V header pins, at least 4.86 V at 5 A and at most 5.25 V at no load, worst case over part tolerance, temperature and harness (calc in calcs/); regulation band of the buck within +/-2 % of its set point; ripple within Pi spec."
   rules.yaml R4 keeps PWR-007's present window (not weakened) and reports this divider until Adi rules.
5. Net currents unchanged (bank load sum 12.59 A, typed 12.6 A; D-037's 12.7 A undone).
Rejected: D-037 (four GND, 1.05 k: margins 9 / 10 mV); keeping +5 V on 19 with GND on 9 (breaks F1).
Status: PROPOSAL (agent's pick). Bench: Pi pins at 0 A and 5 A on the first board.

## D-039 (2026-12-03, final fixes, agent's pick, not answered by Adi): total charge-current ceiling 3.00 A, replaces "never above 8 A" (CRITIC 2026-12-04_final_readiness H2)
**SUPERSEDED by D-044 (3 Dec 2026):** the 3.00 A total cap below is replaced by per-pack measurement and a 7.50 A total ceiling. Items 4 (the 2.2 A pin is safe) and the order 'ICHG_REG first, then EN_ICHG_PIN = 0' stand.
1. **Rule:** with the Pi in charge, the charger's total output is at most **3.00 A** (ICHG_REG code 3000 mA, 50 mA steps, `bq25756.md` 5.2, p.39), whatever packs are connected, with or without a dock line on. The Pi writes ICHG_REG first and only then clears EN_ICHG_PIN (REG0x18 bit 7; ICHG_REG powers up at 20 A, so the other order is a 20 A window, p.24, p.39). Default and preferred: leave EN_ICHG_PIN = 1 and run on the pin's **2.2 A** (R114 22.6 k).
2. **Number:** top of tolerance 3.00 A x 1.05 (ICHG_REG accuracy +/-5 % at 2 A and +/-3 % at 5 A, p.8: the wider figure taken) x 1.01 (R102 5 mohm 1 %, B01_charger.yaml) = **3.18 A** [calc]: 92 % of an LF-H pack's 3.45 A maximum (D-018 line 185, `calcs/two_pack_a.md` line 14) and 96 % of the PR-CU-R567's 3.3 A maximum (D-018, still named in the J301 / J321 role text; `calcs/charger_bq25756.md` section 2). Both packs on file stay at or under their maximum.
3. **Worst case:** all of the charger's current into ONE pack: one pack alone on the bus (the other three unplugged, fused open or switched off), or the emptiest of several. `two_pack_a.md` 3.2: sharing follows state of charge, "a pack that is emptier than the rest takes more, up to all of it. The only ceiling that is safe without knowing the split is one pack's figure". The board cannot see the split: no per-pack current sense, and U103 is cut (D-033). Loads do not relieve it: the bank draws through the Dd diodes from the fullest pack while the Dc / LM74800 charge paths feed the emptiest [inference from the V7 power path, ARCHITECTURE_V7], so the ceiling is on the charger output, not on output minus load.
4. **The 2.2 A no-firmware ceiling is already safe** for every combination: R114 22.6 k, 2.10 / 2.21 / 2.32 A (`charger_bq25756.md` section 2), top 2.32 A = 67 % of 3.45 A and 70 % of 3.3 A; KICHG at 22.6 k NOT VERIFIED (EVM bench, unchanged). A charger watchdog reset returns ICHG_REG to 20 A and EN_ICHG_PIN to 1 (p.39, p.44), so it falls back to this safe ceiling.
5. **Hardware option evaluated and rejected: R114 16.5 k** (pin ceiling 2.88 / 3.03 / 3.18 A, `two_pack_a.md` 3.1) with the rule "never clear EN_ICHG_PIN". Gain: a firmware bug that writes a large ICHG_REG is capped by the resistor; only clearing one bit defeats it. Cost: the no-firmware and halted current rises to 1.35 x the LF-H standard rate (2.25 A) permanently, at a pin accuracy TI does not give below 5 A (p.8; `charger_bq25756.md` 7); a netlist and rules change. Not clearly safer, so the netlist is unchanged. Rejected too: a load-following ceiling (ICHG = 3.00 A + measured load): a dish trip or Pi shutdown steps the load off faster than the Pi can rewrite the register, and the load is not drawn from the pack taking the charge (item 3).
6. **Consequences:** the "8 A state for running loads from the charger" is withdrawn (`charger_bq25756.md` 7.2); harvest while the Pi is awake is capped near 3.00 A x 13.5 V = 40 W at the bus [calc] (`calcs/energy_v6.py` re-run with I_CAP_FW 3.00). The 8.03 A rows in `thermal.md` and `pack_isolation_v7.md` stay as the bound for a firmware that breaks this rule. PWR-003 ("ICHG resistor sets an 8 A hard ceiling") and FWH-002 ("charge current writable per number of connected packs") do not describe the board: **requirement conflict for Adi**, proposed PWR-003 text: "The ICHG pin sets the no-firmware charge ceiling at or under one pack's standard rate; the firmware total ceiling keeps the weakest pack at or under its maximum charge current with all of it in that pack (3.00 A with the packs on file)". SPEC and requirements not edited.
Status: PROPOSAL (agent's pick). Netlist unchanged. Files: PLAN.md exception 11 and the software list, ARCHITECTURE_V7 software duties, `charger_bq25756.md` section 2 note, `two_pack_a.md` 3.2 note, `energy_v6.py`.

## D-040 (2026-12-03, final fixes, agent's pick, not answered by Adi): Pi watchdog and BQ25756 TS rules in the firmware list (CRITIC 2026-12-04_final_readiness M5)
1. **Pi watchdog, always on:** `kernel_watchdog_timeout` set non-zero in config.txt (default 0 = off) and `BOOT_WATCHDOG_TIMEOUT` set in the EEPROM; systemd's `RuntimeWatchdogSec` is "not enabled by default" on Bookworm, so the OS hands the watchdog to the process that runs the charge loop, and that loop kicks it (`datasheets/raspberry_pi_5_power.md` section 5, [CFG] lines 244 to 262, [BL] lines 159 to 168). Hardware period at most 16.0 s (same section, [WDT]). Why: exception 4 holds only if a hung Pi drops P1_CHG_EN / P2_CHG_EN; a watchdog reset is a SoC reset, the GPIOs go to their reset state and the 2.7 k pull-downs hold each LM74800 EN under 0.3 V (`calcs/pack_isolation_v7.md` section 5). On start the charge service drives both lines low before anything else. The watchdog cannot act from STANDBY, but there the lines are unpowered and pulled down anyway.
2. **BQ25756 watchdog:** either kick it (WD_RST) or set WATCHDOG = 00 only after ICHG_REG <= 3.00 A is written (D-039). A reset returns ICHG_REG / EN_ICHG_PIN to POR (p.39, p.44): the 2.2 A pin ceiling.
3. **EN_TS: never cleared.** "If EN_TS is set to 0, TS pin can be floated or connected to PGND" (`bq25756.md` 5.7, p.28): with EN_TS = 0 the charger ignores TS, which disables both the A1 NTC window and U102's A2 hardware gate (U102 acts only by pulling TS low). EN_TS is reset by REG_RESET only (p.47), not by the charger watchdog, so a cleared bit would last until the next power-on reset at dawn. TS thresholds (REG0x1B) and EN_JEITA stay at their POR values: the divider puts T1 at 0 C and T5 at 45 C with the defaults (`charger_bq25756.md` line 109). Exception 13 (an open A1 NTC stops all charging) is recovered by a field visit, not by firmware. Rejected: EN_TS = 0 allowed "with both A NTCs read in software" (critic's option): the Pi can read A1 through the charger's TS ADC channel (REG0x37, `bq25756.md` ADC table, p.56), but A2's tap is local to U102 (B01 V6 status, net CHG_TS2_MID), so "both read" cannot be checked; and an open A1 NTC is exactly the case where the A1 reading is lost.
Status: PROPOSAL (agent's pick). Documents only: PLAN.md, ARCHITECTURE_V7.

## D-041 (2026-12-03, final fixes, agent's pick, not answered by Adi): BTG7016A exposed-pad vias 0.3 / 0.85 mm, filled and capped (CRITIC 2026-12-04_final_readiness M3)
1. `dome-a-local:Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias` (generator `scripts/gen_lib_v7.py`): six EP vias 0.30 drill / **0.85** pad (were 0.60), the project via at 2 oz (`calcs/layer_count.md` V6g rule 3, JLC 2 oz PTH ring 0.254 mm), same 2 x 3 grid of Infineon Fig. 7 p.13, all inside the EP [calc in footprints.md]. Marked **filled and capped (JLC via-in-pad, resin filled and plated over, POFV)** in the descr and a Cmts.User note. JLC: "default for 6-layer and above", via diameters 0.15 to 0.55 mm (capability page read 3 Dec 2026, `datasheets/jlcpcb_capabilities.md`). **Cost on 4 layers: NOT ON FILE**; read it off the quote.
2. Why: the EP is the switch's only heat path; open vias under paste wick solder (TI LM7480-Q1 SNOSD95C p.44 note 5 asks for filled or tented vias under paste). Rejected: tented from the bottom only, per Fig. 7 (cheaper, keeps open barrels under the top paste); it is the fallback if Adi refuses via-in-pad.
3. Sweep of the other exposed-pad parts: only this footprint has vias in a pad. LM74800 DRR pad is RTN, left floating, no vias (SNOSD95C p.3). BQ25756 EP vias (16, ds p.81) and any FET-pad vias are added at layout under the same rule: a via inside a pasted pad is 0.3 / 0.85, filled and capped. `state/footprints.md` updated; kicad-cli load check 14 / 14.
Status: PROPOSAL (agent's pick). Adds the POFV process to the order (owner pays; not ordered).

## D-042 (2026-12-03, final fixes, agent's pick, not answered by Adi): floorplan V16b = V16 + rest R4 under J1001 + Pi feed typed at 5.9 A + fields at 0.96 A per via (CRITIC 2026-12-04_final_readiness M2, M7)
1. **Rest R4** under the board at (Xb 156.0, Yb -16.34), the far end of J1001 from post S9 (J1001 mates with up to 160 N: Molex PS-43045 6.2 item 7, 8.0 N per circuit x 20). Found with the generator's own rest filters (`scripts/floorplan_gen_v16b.py` rest_j1001). Judgement: one rest takes the push of mating; it does not resist the lift of unmating (critic M2). Rejected for now: a post in the left leg (moves the enclosure's post list and the outline file; not shown to be needed). Bench pull test added to PLAN; a post is the fix if the edge lifts.
2. **Pi-buck branch typed 5.9 A** (`calcs/bus_widths_v7.md`), was 2.7 A; bottom strip widened 2.25 -> 2.50 mm (widest that fits of 6.0 to 2.0 offered). **Every field sized at 0.9596 A per via** (`layer_count.md` V6g rule 3): F_BB_P1 / F_BB_P2 14, F_5V_PI 11, F05 / F06 7. Checker V9 not edited.
3. **Result 32 of 36** (V16: 33). New honest FAILs: `flow` (Pi chains over the plan target at the real current) and `returns` (14-via row cuts the plane under BAT_BANK_P2 by 0.2 mm too much; no two-row place exists near Q433's tab, `scripts/v16b_fieldprobe.py`). Both were hidden in V16 by the 2.7 A typing and 1.0 A per via. Rejected: typing F_BB_P2 at the dock-lead 11.1 A to keep 13 vias (BAT_BANK_P2 and P2_PK are typed 12.6 A in `bus_widths_v7.md`); moving the panel button (no room under the hinge cut-out at D - 8). To be closed at layout (HANDOFF_V16b.md).
Status: PROPOSAL (agent's pick). Board size, outline, posts and connectors unchanged: D 84, 212 x 144 mm, 16,453 mm2.

## D-043 (2026-12-03): owner instruction 3 Dec 2026: panels in parallel
**SUPERSEDED by D-045 (3 Dec 2026, owner: panels in SERIES).** Its parts and divider are withdrawn; kept here as history.
**Owner instruction (Adi, relayed by the coordinator session, 3 Dec 2026):** the two 100 W "12 V" panels are wired in PARALLEL, not in series. Expected about 18 V Vmp, Voc about 22 to 23 V, Imp about 11 A, Isc about 12 A. No panel datasheet is on file (R-002): these are the owner's round figures, **ASSUMED**; the 23 V upper Voc is used (cold Voc 25.82 V, design 26 V, `calcs/pv_cold_voc.md`). This replaces the series string of SPEC 1.1 / D-004 for the PV input path (B02 and the BQ25756 input side of B01).

**Part changes (agent's picks, each with the alternative rejected):**
1. **D201: 5.0SMDJ54CA/TR13 (C522701) -> Brightking 5.0SMDJ33CA/TR13 (LCSC C112941, live JLC stock 10,612, 3 Dec 2026).** Same series, maker, SMC package and footprint. Stand-off 33 V = 1.28 x cold Voc; clamp 53.3 V at 93.9 A = 63 % of the BQ25756 85 V abs max, 53 % of the 100 V parts (`5.0smdj_brightking` p.3; `calcs/pv_input.md` section 2). Rejected: 5.0SMDJ30CA (clamps 48.4 V, but its stand-off is only 0.34 V above the ACOV maximum and it keeps the 1.1 rule only to a 24.3 V panel); 5.0SMDJ36CA (PWR-016 would ask 105 V of the 100 V FETs); a 1.5 kW SMCJ part (surge level undefined, keep 5 kW and the footprint).
2. **ACUV / ACOV divider: R108 63.4 k -> 66.5 k 0.1 % (RT0603BRD0766K5L, C861515, stock 1192); R109 24.3 k -> 45.3 k 0.1 % (RT0603BRD0745K3L, C861415, stock 23231); R161 300 R REMOVED** (D-036's stocked pair no longer needed); R107 1 M unchanged. ACOV 29.00 / 29.45 / 29.66 V (3.18 V over cold Voc, 3.34 V under the TVS stand-off); ACUV 10.89 / 10.94 / 11.00 V; input-regulation floor 11.91 to 12.15 V (`calcs/charger_bq25756.md` 4c). The old 13.6 V ACUV put the floor at 15 V, at or above a hot panel's Vmp (14 to 15.8 V ASSUMED): the charger could not hold a hot panel at its peak. Rejected: keeping 13.6 V (above); 1 % E96 parts (would also pass, 28.48 to 30.19 V; 0.1 % kept to match R107 and because both values are stocked).

**Kept, checked against 12 A / 23 V (agent's picks, `calcs/pv_input.md` sections 3 to 5, `charger_bq25756.md` 3 and 6):**
- R117 2.87 k input limit (6.62 / 6.97 / 7.32 A): never binds at the 3.00 A ceiling (D-039; 2.77 A input at 18 V, 4.34 A at the 11.89 V floor in boost); R101 5 mohm at 7.32 A = 0.27 W (27 %). Rejected: cutting it to about 4 A (no running gain; only useful with a 5 A fuse, rejected below).
- Power stage: worst inductor peak 9.7 A at the 8 A capability (12.2 A needed at 1.25 x, L101 Isat 15.5 A); 4.9 A at the 3.00 A ceiling. In boost Q101 carries at most the 7.32 A input limit, 0.62 W hot. Gate-drive budget falls to 0.57 W of 1 W (was over at 52 to 58 V). Boost-region efficiency and stability with a 12.8 V battery: NOT ON FILE: bench test T1 (`pv_config.md` 14) before deployment.
- Q201 BSC070N10LS5: running at most 7.32 A, 0.62 W hot, about 76 C junction; reversed array 26 %; negative surge 53 %; gate 9.9 V at the charger's lowest start. Plug-in body-diode pulse 12 A for 0.27 ms.
- F201 0451010.MRL: running 73 %; 26 V of 125 V. Isc 12 A only with D201 or the input shorted: 120 %, opening time NOT ON FILE (it may open, isolating the fault, or carry it at about 0.8 W). The 33 V TVS's full pulse is 24 % of its melting I2t. Rejected: 15 A (never opens, J201 unchanged); 5 A + 4 A input limit (one full-rated surge, 6.4 A2s, opens a soldered fuse: 5 A melting I2t 5.57 A2s).
- J201 39-30-1060 HCS 16 AWG: running 7.32 A = 92 % of the derated 8 A (as D-014). Fault 12 A = 120 % of the 10 A guideline (HCS-PS p.9); rise by I^2 [inference] 28 to 43 C, 73 to 88 C at 45 C, under 105 C (p.12). Rejected: per-panel circuit pairs (a 2-circuit pack plug partly inserted would bridge two live PV circuits, D-014 note A; four MC4 bulkheads); Mega-Fit 14 AWG (1.18 mm too tall).
- Input capacitors C101 to C117 and FETs Q101 to Q104 (100 V): 26 % steady, 53 % at the clamp. Not reduced: a 63 V part would be at 85 % in a surge and the 63 / 80 V polymers on file are under 500 in stock.

**Netlist:** `B02_pv_input.yaml` D201; PV_CONN_P / PV_NEG v 87.1 -> 53.3. `B01_charger.yaml` R108, R109, R161 removed, CHG_ACOV_MID removed, CHG_VIN / CHG_ACP / CHG_ACN / CHG_VIN_DAMP / CHG_SW1 / CHG_SNB1 v 53.3, HIDRV1 / Q101_G / BTST1 / BTST1_C v 58.5, ACUV / ACOV pin levels. `_shared.yaml` PV_POS v 53.3. `rules.yaml`: PV_POS rail, operating point 53.3 / 26.0, ACUV expect 10.94, ACOV window [25.82, 33.0] expect 29.45, ILIM window [4.34, 8.0]. Seeds S07c, S27 re-targeted. Checks: intent_check PASS (363 parts, 162 nets); intent_rules 14 findings (was 32: the 18 PV derating rows close); seeds in PROGRESS.
**Width:** PV running width unchanged (7.4 A); new fault-loop row at 12 A for J201 - F201 - D201 (1.2 mm per side doubled, 3.0 mm one layer) in `calcs/bus_widths_v7.md`. Floorplan files NOT edited: the floorplan's PV block needs this width.
**New hazards:** (a) a series string on this board destroys D201 (44 to 52 V over its 36.7 to 40.6 V breakdown): silkscreen "PV 30 V MAX, PANELS IN PARALLEL" at J201 and the bulkhead, install notes. (b) A short across the charger input (downstream of D201) returns 12 A through Q201's body diode, about 13 W (6.6 W in series: pre-existing, doubled). (c) Parallel needs a combiner (MC4 Y) outside the box and a heavier tree cable (10 AWG for long runs, `pv_config.md` 7). RISKS R-014.
**Exception 17 of PLAN.md is gone:** every PV-side part is now inside the 80 % rule at the full rated pulse and inside the 50 % ceramic rule in normal use; the clamp no longer tops 85 V. The undefined surge level / external arrester stays an open item, not an exception.
**Energy:** unchanged. Harvest is set by the 3.00 A ceiling and the array's 200 W (`energy_v6.py` does not model the arrangement); the no-firmware fallback floor moves from about 40 % to about 67 % of Vmp. `energy_v6` not re-run.

**Proposed SPEC text (SPEC.md NOT edited; for Adi to approve):**
- SPEC 1.1 Solar row: "Two panels wired in PARALLEL at the tree (MC4 Y combiner outside the box). *Assumed* 2 x 100 W '12 V' panels: Vmp about 18 V, Imp about 11 A, Voc about 22 to 23 V, Isc about 12 A for the pair; design cold Voc 26 V. Replace with real panel datasheet values (OPEN)."
- SPEC 1.3 connector table, PV row: "PV in, parallel array, about 18 V, <= 7.4 A running (charger input limit), 12 A Isc in a fault".
- SPEC 1.2 B1 "Must verify": "Buck-boost charge 4S LiFePO4 from the parallel array (boost region on hot days) with full-sweep MPPT".
- SPEC B2 TVS rule unchanged (now met: 33 V stand-off >= 1.1 x 26 V, clamp 53.3 V <= 85 V).
Status: owner instruction (arrangement); parts are the agent's picks, not answered by Adi.

## D-044 (2026-12-03): owner instruction 3 Dec 2026, "i need these to just charge properly": per-pack charge-current sense; supersedes D-039's 3.00 A total cap
**Owner instruction (Adi, relayed by the coordinator session, 3 Dec 2026):** the station must charge properly; D-039's 3.00 A total (one pack could take everything) cut the harvest at 4 PSH to about 410 Wh/day. **Pack facts from the owner, superseding every file that says otherwise:** A1 / A2 inside A = BatterySpace LF-H1P6S4R2WRH-V1, 57.6 Wh, 4.5 Ah, charge 2.25 A standard / 3.45 A maximum; the two docks = BatterySpace PR-CU-R567, 12.8 V 6.6 Ah (84.48 Wh), 1.32 A standard / 3.3 A maximum (D-018 lines 183, 184). Parts and numbers below are the agent's picks, not answered by Adi.

1. **Measure each charge path, charge only (netlist).** One 5 mohm shunt in each of the four charge paths, CHG_BUS side of the charge FET: R317 (A1), R337 (A2), R423 (dock R), R453 (dock L), Vishay WSLP25125L000FEA (C844913, JLC stock 3,983, 3 W, 1 %, +/-110 ppm/C; `datasheets/wslp25125l000fea.md`). New nets A1_CHG_IN, A2_CHG_IN, P1_CHG_IN, P2_CHG_IN; the charge FET sources, the LM74700 ANODE / LM74800 A pins and C308 / C311 / C328 / C331 / C415 / C445 moved onto them. One **PAC1954T-E/4MX** (U502, C3687526, JLC stock 500, VQFN-16 3 x 3, 4 channels, 32 V / 40 V abs max; `datasheets/pac1954.md`) reads all four on bus A at **0x10** (ADDRSEL to GND; no collision, `calcs/i2c_map.md`), VDD and PWRDN on PI_3V3 with C507 100 nF; SLOW, GPIO/ALERT2, EP to GND; no filter parts (p.1). The paths are one way, so a shunt never sees discharge; the reading includes the load current that passes through a pack node, so it is an upper bound on that pack's charge current (the safe direction). +6 parts, +4 nets. Rejected (`calcs/charge_sense.md` 2): INA4230 / INA4235 (0.4 mm BGA on 2 oz copper), two INA3221 (26 V input range = the 26 V clamp; 2 ICs), four INA228 (4 ICs; kept as the out-of-stock fallback), amplifiers into a second ADS1115 (the ADS1115 has no free input; most parts). Rejected: shunt on the pack side (would also read pack voltage, but moves the LM74700 CATHODE / LM74800 OUT capacitors off the pins).
2. **Limits (owner target "about 90 % of max or less").** Accuracy budget: shunt 1 % + TCR 0.44 % (25 +/- 40 C) + PAC1954 gain 1.0 % (**ASSUMED**: the datasheet gives +/-0.5 % max at 25 C and only a typical over temperature) = 2.44 % gain, + 20 mA offset (100 uV / 5 mohm). Thresholds on the reading: **A packs 3.00 A, docks 2.85 A**; worst true current 3.10 A (89.7 % of 3.45 A) and 2.94 A (89.1 % of 3.3 A). Total ceiling with the loop running: **ICHG_REG <= 7.50 A** (top 7.80 A, under the 8.03 A at which every charger, FET, inductor and copper row is already checked: no width, thermal or part change). **Safe total** whenever the loop cannot measure: ICHG_REG = 2.80 A (top 2.97 A: 86 % / 90 %). No-firmware / hung-Pi fallback unchanged: the ICHG pin 2.10 / 2.21 / 2.32 A = 67 % / 70 % of the two maxima, all in one pack (charger watchdog 40 s resets ICHG_REG and EN_ICHG_PIN, `bq25756.md` p.39, p.42, p.44).
3. **Firmware (Pi), replacing D-039 item 1 and D-040 item 2's figure:** 100 ms loop: REFRESH_V, read VSENSE1..4_AVG; start, read failure or a reading over its threshold by more than 0.10 A -> ICHG_REG = 2.80 A at once; over by up to 0.10 A -> -0.10 A; all readings at or under threshold - 0.15 A -> +0.05 A (max 7.50 A); ICHG_REG is always written before EN_ICHG_PIN = 0; charger and Pi watchdogs kicked only after a complete good cycle; **WATCHDOG = 00 only with ICHG_REG <= 2.80 A** (was 3.00 A in D-040 item 2). Before a commanded load-off: ICHG_REG -= the measured load + 0.10 A, wait 2 periods, then switch. Before a halt: ICHG_REG = 2.80 A, then WATCHDOG = 00.
4. **What is not covered (exception 11, reworded):** an uncontrolled BTG7016A trip moves the dish's share between paths: worst bound threshold + 2.54 A (dish average) for about 0.25 s, up to the 7.80 A total if the dish was at its trip current; a hung loop leaves the split uncontrolled for up to 40 s (charger watchdog) before the 2.2 A pin rules again. Pack short-pulse charge ratings, pack resistance and the charger's response time are NOT ON FILE (bench).
5. **Reversed A pack (exception 5, widened):** R317 / R337 sit in the alternate fault branch (up to 251 A for 0.8 ms through the Q307 / Q327 body diode, `reversed_pack_v6.md` 3): 1.26 V across the shunt, over the PAC1954's 500 mV differential and -0.3 V common-mode abs max; the shunt's pulse rating is NOT ON FILE (0.25 J). U502 may be damaged; firmware treats a dead U502 as "read failure" = 2.80 A safe total. No series resistors added (8 more parts for a case exception 5 already accepts). The dock shunts are not in that loop.
6. **Fallback level A (JP103, not fitted)** joins CHG_BUS to PK_A1 and bypasses R317 too: in that fallback the A1 reading is lost (rules.yaml fallback row edited, logged).
7. **Energy (`calcs/energy_v6.py` re-run, kit 2 x 57.6 + 2 x 84.48 Wh):** harvest at 4.0 PSH **646 Wh/day** with all four packs taking charge (the array, unclipped), 641 with the A pair alone; was 410 at 3.00 A. Pi always on with the dish on the SPEC schedule (589 Wh/day) now balances at 4.0 PSH (+57 Wh) but needs 3.65 PSH every day and the kit carries it 0.4 days: PLAN exception 15 reworded, a dish schedule is still required for dull days.
8. **Area:** about 190 mm2 (1.2 % of the board); by area every V16b box still fits (box / sum 1.80, 1.59, 3.08: `charge_sense.md` 6): floorplan NOT re-run. Placement items in `placement/HANDOFF_V16b.md`.
9. **Rules (logged in overnight/STATE.md for Adi):** new rule R28 (every pack charge path has exactly one listed shunt, nothing beside it) with seeds D44a to D44h; rows changed for the new topology (sense_pairs +4, bus_A +U502, supply_pins +U502, intended_links +4, four relation rows re-pointed + four 'between' rows, pack_isolation charge rows 'from' re-pointed, U502 classified row, flex_caps nets +4, JP103 fallback row). No row was relaxed to pass.
10. **Pack identity corrections** where a number is decided: J301 / J321 role (LF-H), F401 / F431 notes (PR-CU-R567, same 7 A protection), B01 NTC comments, `charger_bq25756.md` sections 2 and 7 (history labels), `energy_v6` kit. The fuse (10 A), connector (Mini-Fit, 7 A pack protection) and header choices do not change: both packs have 7 A protection + 7 A polyswitch (D-018).

**Proposed requirement text (SPEC and requirements.json NOT edited; for Adi):**
- PWR-003: "The ICHG pin sets the no-firmware charge ceiling (about 2.2 A) at or under 70 % of the smallest pack maximum with all of it in one pack. With firmware, each pack charge path is measured and held at or under 90 % of that pack's maximum charge current worst case over the measurement accuracy, and the total charger output is at most 7.5 A (top 7.8 A)."
- FWH-002: "Firmware holds each pack's measured charge-path current at or under its limit (A packs 3.00 A, docks 2.85 A as read) by adjusting ICHG_REG in a 100 ms loop; any loss of measurement returns the total to 2.80 A; the charger watchdog stays enabled whenever ICHG_REG is above 2.80 A."
Status: owner instruction (measure and charge properly); parts and numbers are the agent's picks, not answered by Adi. Evidence: `calcs/charge_sense.md`, `datasheets/pac1954.md`, `overnight/checks/*_d044.txt`.

## D-045 (2026-12-03): owner instruction 3 Dec 2026: panels in SERIES (supersedes D-043)
**Owner decision (Adi, relayed by the coordinator session, 3 Dec 2026):** the two 100 W panels are wired in SERIES, because they hang in trees with a long 10 AWG run to the box. Panel figures (owner's round numbers, ASSUMED until the panel datasheet is on file, R-002): Vmp about 36 V, Voc about 44 V, cold Voc design 52 V (`pv_cold_voc.md`: 51.64 V at -10 C), Isc about 6 A.

1. **Parts back to the series string checked before D-043 (git 2a9a822^), re-checked, not blindly restored:** D201 Brightking 5.0SMDJ54CA/TR13 (C522701; 54 V stand-off, clamp 87.1 V at 57.5 A, holds the charger under 85 V to about 52 A at 25 C / 41 A at 85 C, `pv_input.md` 2); R108 63.4 k, R109 24.3 k + R161 300 R (0.1 %): ACOV 52.26 to 53.45 V between the 51.64 V cold Voc and the 54 V stand-off, ACUV 13.54 to 13.67 V, input-regulation floor 14.81 to 15.11 V (`charger_bq25756.md` 4b); PV nets typed at the 87.1 V clamp; rules.yaml rows and seeds S07c / S27 back to their series targets. R161 and CHG_ACOV_MID return: 370 parts, 346 fitted, 167 nets.
2. **Against the D-044 ceiling (7.50 A out, top 7.80 A):** input 3.40 A at 36 V; the input limit R117 (6.62 / 6.97 / 7.32 A) stays above the 6 A Isc and never fights MPPT (rule window back to 6.0 to 8.0 A); inductor peak 10.3 A at the ceiling and 53.45 V, 13.1 A needed at 1.25 x the 8 A capability against L101's 15.5 A Isat (85 %); Q101 at 3.40 A in buck is bounded by the 36 V / 8.03 A thermal rows (all 'ok'). **Gate-drive budget is back over on the worst stack** (max QG, 288 kHz, cold dawn): 1.08 W at 52 V, 1.12 W at the 53.45 V ACOV maximum against 1 W; inside at typical QG (`bsc070n10ls5.md` concern 1). Pre-existing with the series string; not fixed here.
3. **F201 / J201 re-rated for 6 A Isc:** F201 0451010.MRL 10 A at most 60 % (and a shorted D201 cannot exceed the Isc, so the fuse holds and the TVS must survive); J201 39-30-1060 HCS 16 AWG at most 6 A of the 10 A guideline (60 %). The D-043 12 A fault-loop width row is withdrawn (PV loop back to the 7.4 A running row; floorplan unaffected).
4. **Long cable (`calcs/pv_cable.md`):** 10 AWG at 45 C, two conductors: at 20 / 30 / 50 / 80 m one way the drop at 5.5 A is 0.79 / 1.19 / 1.98 / 3.17 V (2.2 / 3.3 / 5.5 / 8.8 % of 36 V), loss 4.4 / 6.5 / 10.9 / 17.4 W; at the D-044 ceiling (3.27 A) 0.47 to 1.88 V. Hot-plug at the 52 V cold Voc into 84 to 146 uF through 11 to 117 uH of cable: peak at most **59.1 V** (a PV string cannot drive more than its Isc), 70 % of 85 V; it may just touch D201's lowest cold breakdown (57.9 V) at no more than 6 A. Copper constants and cable geometry are ASSUMED (no cable datasheet).
5. **Surge (exception 19 restored):** an external surge arrester at the cable entry is REQUIRED (D-004). It must: suit a floating DC PV string (PV- is not ground); have a continuous operating voltage of at least 1.1 x 52 V = 57.2 V; and limit what reaches the board so D201 takes no more than about 41 A (10/1000 us, 85 C). No product is picked: none is grounded in a datasheet on file, and the coordination needs its V-I curve and the lead length (open item).
6. **Label:** J201 silkscreen and the bulkhead: "PV SERIES STRING, 60 V MAX" (as instructed). Note: 60 V is above D201's lowest breakdown at -10 C (57.9 V) and above the ACOV maximum (53.45 V): a string whose Voc really reached 60 V would stop the charger (ACOV) and could make D201 conduct on a cold dawn. The label states the absolute limit of the input; the design string is 52 V cold. Flagged for Adi (a 55 V figure would match the design better).
7. **PLAN:** block row, exception 19 (parallel fault) replaced by the restored surge exception, exception 18 count 31, buy list (MC4 Y combiner removed; 10 AWG two-core cable, DC arrester added), bench test (parallel buck / boost test replaced by a hot-plug scope test on the real cable). RISKS R-014 closed (superseded), R-016 added. Rule-row reverts logged in overnight/STATE.md.
Status: owner decision (arrangement); the parts are the pre-D-043 picks re-checked, not answered by Adi. Evidence: `calcs/pv_input.md`, `calcs/pv_cable.md`, `calcs/charger_bq25756.md` 3, 4b, 6, `overnight/checks/*_d045.txt`.


## D-046 (2026-12-04, overnight audit fixes; agent's pick, not answered by Adi): one charger-output over-voltage barrier (U105 LM74800 + Q108 / Q109)
**Findings:** overnight_1 H1, overnight_2 H3, overnight_4 M3 (a shorted Q101 / stuck HIDRV1 puts the PV string on CHG_BUS and the packs).
1. U105 LM74800QDRRRQ1 (already on the BOM as U407 / U437) drives Q108 (DGATE, ideal diode) and Q109 (HGATE, switch), BSC070N10LS5ATMA1 (the charger's own 100 V FET), common drain, between CHG_LINK (JP101.2, charger side) and CHG_BUS. VSNS on VS, OV ladder R164 124 k / R165 10.0 k (0.1 %) on SW, EN from VS through R173 100 k (always on with the charger output, no Pi), TP115 / TP116, C147 / C148 / C149 / C153.
2. Trip 15.98 / 16.50 / 17.02 V, release 14.59 / 15.14 / 15.56 V (lm7480-q1.txt p.5, p.7; `calcs/charge_ovp_barrier.md` 2). The release minimum is above the absorb worst-case maximum 14.31 V so a nuisance trip can never stay latched; the trip maximum (+0.3 V in the 5.4 us deglitch) is under the 17.8 V lowest breakdown of every pack-node SMDJ16A. A first pick of 113 k (trip 14.67 to 15.61 V) was rejected: its release fell to 13.39 V, under the hold level.
3. CHG_BUS and everything on it (U502 SENSE 40 V abs, comparator enables, 50 V ceramics) is held under 17.3 V in the fault. The packs are disconnected once they stop accepting; while they accept, the string current (at most Isc, ASSUMED 6 A) still flows into them: firmware rule (spread it over four packs, alarm 'unplug the PV').
4. Residual, plain: the charger side (CHG_OUT / CHG_BAT / CHG_LINK) sits at the string voltage until the PV plug is pulled; the four 35 V output polymers C127 / C137 / C128 / C138 are then over rating (PLAN exception 20).
5. Not added: OV ladders on the four pack-path LM74800s (2 resistors each): they would protect the packs if Q109 itself failed short, but not U502 or the enables; fewest parts. One line to add later if the owner wants the second layer.
6. Rejected: PV-side SCR / FET crowbar (powered latch, 6 to 9 W SCR dissipation into a current source).
Evidence: `calcs/charge_ovp_barrier.md`; rules R4 rows 'charger-output OV barrier trip / release', R12 rows, seeds D46a to D46c. Area about 140 mm2.

## D-047 (2026-12-04, agent's pick): the ICHG pin ceiling follows the dock lines; EN_ICHG_PIN stays 1
**Findings:** overnight_1 H3, overnight_2 H1 (Pi reset / hang / dock-off leaves ICHG_REG high, one A pack up to about 7.3 A for up to 40 s), overnight_1 H2 item 2 (4 A precharge).
1. Datasheet: 'The actual charge current limit is the lower value between ICHG pin setting and I2C register setting (ICHG_REG)' (bq25756.txt p.24); precharge 20 % and termination 10 % of the pin (p.24, p.41, p.42); EN_ICHG_PIN POR 1 and reset to 1 by WATCHDOG (p.44).
2. Q110 / Q111 NX138BKVL with gates on P1_CHG_EN / P2_CHG_EN switch R162 / R163 19.6 k 0.1 % in parallel with R114. Ceiling: no dock 2.10 / 2.21 / 2.32 A; one 4.53 / 4.76 / 5.00 A; both 6.95 / 7.31 / 7.68 A (under D-044's 7.80 A top). Precharge at most 1.54 A in any state. 19.1 k rejected (7.82 A worst).
3. Firmware never writes EN_ICHG_PIN = 0 (re-sets it every loop). A Pi reset, halt or commanded dock-off drops the ceiling to 2.32 A max in hardware at once.
4. Remaining: Pi HANG with lines latched high while both docks stop accepting: one LF-H up to 7.68 A until the Pi watchdog (kernel_watchdog_timeout 5 s) resets. Firmware also drops a dock line when its path reads under 0.30 A. PLAN exception 11 reworded. The loop's 7.50 A target is now capped by the pin at 6.95 to 7.68 A.
Evidence: `calcs/ichg_hw_ceiling.md`; R4 rows 'ICHG pin ceiling, one / both dock lines high'; seeds D47a, D47b.

## D-048 (2026-12-04, agent's pick): discharge ideal-diode EN from their own pack node
Finding overnight_2 M1. R314 / R315 / R334 / R335 / R421 / R422 / R451 / R452 now from PK_A1 / PK_A2 / P1_PK / P2_PK (LM74700 'Can be connected to ANODE for always ON operation', lm74700-q1.md p.3). A bus collapse no longer shuts the pairs down. Rules R12 / R23 rows re-pointed (logged); seed D48a.

## D-049 (2026-12-04, agent's pick): charger init list every dawn; dawn start analysed; C153 on CHG_BUS
Findings overnight_1 H2, H4, M1, M2, M4, L1. The full per-POR register list (grounded in bq25756.txt p.39 to p.46) is in ARCHITECTURE_V7 'Charger init'. Dawn sequence from the datasheet in `calcs/dawn_start.md`: the charger's 113 uF output (>= COUT 80 uF, p.7) is on the charger side of every ideal diode; no battery-detect routine exists; worst case one terminate / restart at dawn. Hardware: C153 0.1 uF (LM74800 OUT minimum) only. The EVM bench stays a must-do before ordering (cases in `dawn_start.md` 5).

## D-050 (2026-12-04, agent's pick): each A pack is temperature-gated on its own charge path; the TS pin gets a fixed divider
**Findings:** overnight_1 H5, M1, L2; overnight_2 H2 (one A NTC open / unplugged / hot stops ALL charging, docks included; 32 C JEITA warm band).
1. A1 / A2 charge paths become LM74800 + back-to-back pairs (U304 / U324 now LM74800; new Q308 / Q328; C308 / C328 0.1 uF soft; new C312 / C332), the dock circuit. R316 / R336 removed.
2. Enables A1_CHG_EN / A2_CHG_EN pulled up to REGN by R177 / R178 100 k; window comparators U104 (new, A1, copy of U102) and U102 (A2) pull them low when the pack is out of 0.2 to 44.8 C (B3380) / 0.6 to 44.4 C (B3435). Feedback R156 / R157 / R168 / R169 6.8 M from the enable node.
3. TS pin on R171 10.0 k / R172 12.7 k = 55.95 % of REGN, in the normal band: the charger never suspends on temperature and no JEITA band is entered (32 C warm-band cut gone in hardware).
4. Effect: a hot, cold, unplugged or open-NTC A pack blocks only its own path; the other A pack and the docks keep charging. No firmware in the loop. REGN down = A paths off (fail safe). An empty A header is now dead (was live through the LM74700 body diode).
5. Why not 'combine both NTCs': an open lead reads colder than anything real; any combined reading that tolerates it loses cold detection or moves the other pack's hot cut to about 60 C.
6. Parts: +2 FETs, +1 TLV7022, +15 passives; about 130 mm2. The 0 to 45 C window is not loosened.
Evidence: `calcs/a_pack_temp_gate.md`; rules: switch rows U304 / U324 with en_extra (intent_rules.py extended, logged), R4 TS-divider row, R12 U104 rows; seeds D50a to D50c.

## D-051 (2026-12-04, agent's pick): the BQ25756 leaves bus A behind a TCA9517A
Finding overnight_3 H1 / M1, overnight_1 L3. The datasheet gives no unpowered SDA / SCL behaviour (only a 6 V fixed abs max, p.6, and 1 uA leakage for a powered part, p.13): not provable. U106 TCA9517ADGKR (C201698, 15,787): VCCA = REGN (A side to the charger, 10 k pull-ups R174 / R175 to REGN as the charger datasheet asks), VCCB = PI_3V3 (B side on bus A), EN tied on. 'High-impedance I2C pins when powered-off', drivers off until VCCA > 0.8 V and VCCB > 2.5 V (tca9517a.txt p.1, p.16). A-side hard low (0.2 V max) on board ground removes the harness ground offset from the charger's 0.4 V VIL. Firmware rule: never set EN_HIZ or clear EN_CHG (REGN would drop and cut the link; the watchdog restores both in 40 s). TCA9617B (8,920) is the drop-in alternative with the explicit both-supplies wording. +5 parts.

## D-052 (2026-12-04): R113 and R1703 4.7 k -> 2.2 k
Finding overnight_3 M7: 0.194 V against the 37 k pad bound, under the NX138BK 0.33 V at 85 C (nx138bk.md Fig. 12 p.9).

## D-053 (2026-12-04, agent's pick): battery-net ceramics cut to what datasheets ask, soft where stocked
Finding overnight_2 C1. C503 to C506 removed; C309 / C329 / C413 / C443 -> 0.22 uF GCJ soft; C1010 -> 0603 GCJ soft; C113 -> 1206 GCJ soft. Battery-fed standard-termination caps: 14 -> 5 (Pi buck input C1007 to C1009, C1015, C1016: no verified soft part). A bank eFuse rejected: it must pass 12.6 A and cannot see a 3 to 6 A crack. `calcs/mlcc_battery_nets.md`.

## D-054 (2026-12-04): J201 label 55 V; PV clearance 1.0 mm as a layout rule
Finding overnight_1 M5, overnight_5 M4. Label 'PV SERIES STRING, 55 V MAX'. PV-net clearance 1.0 mm on outer layers (IPC-9592 figure via the critic; mega prompt 5.6's 0.5 mm assumed 50 V): a stricter rule, logged for Adi (`placement/NEW_PARTS_D046.md`).

## D-055 (2026-12-04, agent's pick): second PV TVS D204; the arrester is for common mode
Findings overnight_1 H7, overnight_4 H2. No arrester can hold 85 V line to line on its own (`calcs/pv_spd_candidates.md`: residuals 230 V and up; the board TVS conducts from 60 V). D204 = second 5.0SMDJ54CA in parallel: holds 85 V up to about 98 A at 25 C / 77 A at 85 C (was 52 / 41 A) (`calcs/pv_surge_board.md`). Arrester pick for the buy list: Bourns 1440-PV-48-D (IEC 61643-31, Uc 85 V, + and - to earth): needs an earth at the box, not on file. Exception 19 rewritten.

## D-056 (2026-12-04): R1212 1.30 k keeps the Starlink IS fault off the ADS1115 rails
Finding overnight_3 M2. AIN2 at most 3.16 V with IS at 14.6 V; IS load 857 ohm > 820 ohm min. `calcs/starlink_imon_v7.md`.

## D-057 (2026-12-04): button ESD diodes D1701 / D1704 fitted by default
Findings overnight_3 L4, overnight_4 M5 (ground truth 16.2). Day-one bench: remove if a J2 pad sits above 5.0 V. Rules R16 / R24 rows updated (logged).

## D-058 (2026-12-04): what the box temperature does to charging (no board change)
Findings overnight_1 H6, overnight_2 H2. `calcs/pack_temp_energy.md`: in the box as modelled (0.33 W/K, R-011) the A packs sit at 40 to 68 C and may charge only 1.5 to 2.8 h a day; with D-050 the docks still charge. The owner must move A1 / A2 into their own shaded, vented space (pack at outside air + a few K) or accept them as a discharge-only reserve. 0 to 45 C not loosened.

## D-059 (2026-12-04): part numbers for the unsourced fitted parts
Finding overnight_4 M4. `state/stock/parts_d046.md` / `.yaml` (live JLC, 4 Dec 2026). 135 of 137 now carry MPN + LCSC; anti-sulfur where stocked at the value (Yageo AF, Vishay TNPW / RCA, KOA RK73H-RT, Panasonic ERJ-U / UP, maker datasheets quoted); 16 sense / divider positions have no anti-sulfur part at their value and carry a standard part, flagged in the part's sourcing field. R1701 / R1702 still wait for the button datasheet.

## D-060 (2026-12-04, agent's pick): U501 INA228 -> INA237AIDGSR
Finding overnight_4 H1 (INA228 stock 91). INA237 (C2864837, 10,688) is pin-for-pin with the same address table and input range (ina237.md). Loses 20-bit resolution and the charge / energy accumulators (the Pi integrates). PAC1954 (500, no drop-in found) stays on the buy-and-check list.
Status of D-046 to D-060: agent's picks after the five overnight audits, not answered by Adi. Checks: `overnight/checks/*_d057.txt`.

## D-061 (2026-12-04, agent's pick): floorplan V17 at D 89.75, shunts in the cells, OV barrier strip, rest R5
Findings: critic overnight_5 C1, H1, M1, M2, M3, M4, M6.
- **Layout.** `state/placement/layout_V17_D89.75.json` on outline V8 (same file, same A width and U).
- **Shunts and A cells.** Each charge shunt stands in its cell under the Dc FET, with its CHG_BUS via field fed from the bottom trunk. The A cells are drawn like the docks (LM74800 pair); A1 is no longer mirrored.
- **OV barrier.** The D-046 barrier is a 5.9 mm strip between the charger's exit corner and the dock R cell.
- **Other new parts.** U502 is in the bank bar, U104 in the TS strip, D204 beside D201.
- **D 84 -> 89.75 (+5.75 mm, +721 mm2).** The row has no width for four shunt columns. The binding stack is dock L cell + 14-via field + button under the hinge cut-out.
- **Supports.** Five posts (none added). Rest R5 at (21.9, 73.8), chosen by the plate model, halves deflection and S4's load. U101's strain next to S4 is not reduced.
- **Checks.** Checker V10: 32 of 39. Seeds: `out/V17_seeded_faults.txt`.
- **Open.** The enclosure must take D 89.75, R5, the R1 move and the L1001 pedestal from this file (`HANDOFF_V17.md`). Not answered by Adi.

## D-062 (2026-12-04, solar audit C1; owner 4 Dec: NO earth at the site): the board's own clamps carry common mode: D205 across Q201, D206 from PV_POS to GND
**Finding:** `CRITIC/2026-12-04_solar_audit_pre_floorplan_handoff.md` C1 (nothing limited a common-mode surge between the PV conductors and board GND; exception 19 leaned on an arrester that has no earth).
1. **Owner (4 Dec, relayed by the coordinator): there will be no ground rod.** The box floats. No earth terminal, GDT or bond footprint is added (a first draft with them was withdrawn before commit).
2. **D205 = 5.0SMDJ54A/TR13 (Brightking, unidirectional) across Q201, cathode on PV_NEG, anode on GND.** 54 V stand-off above the 52 V reversed string; VBR 60.0 to 66.3 V (57.9 V at -10 C, tempco ASSUMED); VC 87.1 V at 57.5 A under Q201's 100 V (`datasheets/5.0smdj54a.md`, `bsc070n10ls5.txt` line 93). Q201 no longer relies on its 55 mJ avalanche rating.
3. **D206 = the same part from PV_POS to GND, cathode on PV_POS.** Without it, a positive common-mode surge at night (Q201 off) reaches VAC through D201 / D204 plus D205 in series: 120 to 174 V. With it, VAC to PGND is held as line to line is (under 85 V to about 52 A at 25 C; 87.1 V at 57.5 A). Reversed string: D206 is forward-biased but no loop closes (Q201 off, D205 blocks): no current. Negative common mode: D206 conducts forward beside the charger FETs' body diodes; VAC sits near -1 V for the pulse, below the -0.3 V absolute minimum: residual (exception 19). A Schottky cannot hold -0.3 V at surge currents either.
4. **Where common-mode current flows** (no earth): only through another conductor that leaves the box (Starlink cable, AudioMoth lead, dock contacts, button) and sits at a different potential from the PV cable. Path and clamps per case: `calcs/pv_common_mode.md`. Bonding scheme for a floating box: `state/BONDING_FLOATING_BOX.md`.
5. **Arrester:** with no earth the Bourns 1440-PV-48-D's +/PE and -/PE modes do nothing; line to line its two elements in series sit far above the board TVS (about 1.2 kV) and cannot protect the charger. Removed from the buy list as a requirement; listed as optional (it can still spare the cable and the board TVS from a direct kA line-to-line hit).
6. Parts: +2 SMC (about 120 mm2). Stock: C522700 has 164 (under 500): second sources named in the datasheet note. Rule R29 (D-067) checks both positions.
Status: owner decision (no earth); circuit is the agent's pick, not answered by Adi.

## D-063 (2026-12-04, solar audit C2): soft-termination ceramics on the PV nets and SL_OUT
1. C108 to C111 (4.7 uF 100 V X7S HMK325C7475KN-TE, standard termination) -> **eight** GCJ32DR72A225KA01L (2.2 uF 100 V X7R, Murata GCJ soft termination, C388903, JLC 792 live 4 Dec): C108 to C111 + new C156 to C159. C1209 (SL_OUT) -> the same GCJ part (D-022: no calc asks for more there). C116 / C117 (ACP / ACN, standard CL10B104KC8NNNC) -> GCJ188R72A104KA01D (same as C112 / C114).
2. CIN: the BQ25756 80 uF minimum after derating (`bq25756.txt` p.7) is met by the seven polymers alone (84 uF at -20 %, no DC bias, `bulk_caps.md` A1). The ceramics are the high-frequency loop parts: 8 x about 1.0 uF at 52 V (Taiyo 2.2 uF 100 V X7R 1210 curve as a PROXY, -55 %, `bulk_caps.md` A2) = about 8 uF, against about 6.8 uF from the four X7S parts. The GCJ part's own DC-bias curve is NOT ON FILE (Murata refused the fetch): bench item. `calcs/pv_mlcc_d063.md`.
3. Every PV-voltage and battery-voltage ceramic on the PV side is now soft (R26: the 4.7 uF group is closed). Two R26 groups stay open (Pi buck input 10 uF; 0.47 uF charge pumps): exception 9.
4. **PV-side fault mode written down** (RISKS R-021, exception 9): a ceramic, TVS or polymer on PV_POS / CHG_VIN that fails as a resistance is fed by the string's power (up to about 198 W at the maximum-power point, 6 A at a short) all day; F201 (10 A) never opens on a 6 A source and nothing switches off. Soft termination lowers the chance of the crack; it does not bound the energy.
Status: agent's pick, not answered by Adi.

## D-064 (2026-12-04, solar audit H1, M1): ACUV for one shaded panel at 80 m; ACOV kept; VAC_DPM no higher than the floor; J201 label 52 V
1. **R108 63.4 k -> 130 k (TNPW0603130KBEEA, C2089521, 4,306), R109 24.3 k + R161 300 R -> one 26.1 k (RT0603BRD0726K1L, C728586, 8,767), both 0.1 %; R107 1 M kept.** VREF_ACUV 1.095 / 1.1 / 1.106 V, VREF_ACOV 1.184 / 1.2 / 1.206 V, VACUV_DPM 1.198 / 1.21 / 1.222 V (`bq25756.txt` p.8). Worst case with 0.1 % parts: **ACUV 8.10 / 8.15 / 8.21 V, input-regulation floor 8.86 / 8.96 / 9.07 V (was 14.81 to 15.11 V), ACOV 52.34 / 53.15 / 53.52 V (was 52.26 to 53.45 V).** `calcs/charger_bq25756.md` 4d.
2. **Shading:** one panel bypassed, the lit panel hot (Vmp 14.0 V ASSUMED), bypass diode 0.7 V ASSUMED, 80 m at 5.5 A (3.17 V): about 10.1 V at the box, above the 9.07 V floor maximum. The converter boosts there (bench item, `pv_config.md` 2). Q201's gate still sees 0.91 x VAC = 8 V at 9 V: on. New R4 row 'input-regulation floor' holds it under 10.1 V.
3. **TVS ordering intact:** ACOV max 53.52 V < 54 V stand-off (PWR-001); D201 / D204 / D206 breakdown minimum at -10 C 57.9 V > 53.52 V; R29 checks it.
4. **Firmware:** REG0x08 VAC_DPM = 8.84 V (not 24 V): no higher than the floor minimum 8.86 V. The 'bad VAC_MPP' worry does not apply (the sweep picks the maximum-current voltage). ARCHITECTURE_V7 init list item 8 and PLAN changed.
5. **M1:** ACOV hysteresis is 50 mV on the 1.2 V reference: release 4.2 % under the trip = 50.13 to 51.31 V, set by the IC, not the divider. A design string (51.64 V cold) never trips ACOV (minimum 52.34 V, margin 0.70 V, was 0.62 V). If a real panel trips it on a cold dawn, the charger stays off until the open string falls under the release point, i.e. until the cells warm by about 12 C (-0.35 %/C ASSUMED). **J201 / bulkhead label 'PV SERIES STRING, 52 V MAX'** (the ACOV minimum, rounded down). SPEC B2's 1.1 x stand-off rule is NOT met (1.046 x at -10 C): logged as PLAN exception 23 (a 58 V part clamps at 93.6 V, over 85 V, `pv_input.md` 2).
6. No-firmware fallback (EN_MPPT = 0) now regulates at the 9 V floor only when the 2.2 A pin ceiling is not reached, i.e. in weak light: fallback harvest there is lower than at 15 V; with firmware MPPT it does not matter.
Status: agent's pick, not answered by Adi.

## D-065 (2026-12-04, solar audit H2 and M2; owner on record 3 Dec: 'i need these to just charge properly'): the A pair raises the ICHG ceiling itself; one shared switched leg
1. **Topology:** R114 22.6 k stays (no-firmware ceiling 2.10 / 2.21 / 2.32 A). One switched leg R162 (now 9.76 k 0.1 %) to node CHG_ICHG_P. From that node to GND: Q110 (P1_CHG_EN) OR Q111 (P2_CHG_EN) OR R179 3.74 k + Q112 (gate A1_CHG_EN) + Q113 (gate A2_CHG_EN) + Q114 (gate ICHG_A_EN, Pi GPIO22, pull-down R180 2.7 k). R163 removed.
2. **Ceilings** (KICHG 48 / 50 / 52, 1 % / 0.1 %; `calcs/ichg_hw_ceiling.md`): no line 2.10 / 2.21 / 2.32 A; any dock line 7.02 / 7.34 / 7.66 A; A pair alone (both A paths open + ICHG_A_EN) 5.65 / 5.92 / 6.18 A; one A path alone: 2.21 A (the chain needs both enables). Every switched path ends on the one node, so no combination of lines can exceed 7.66 A (D-044 top 7.80 A).
3. **Sizing by D-044's 90 % rule:** A-pair top 6.18 A <= 2 x 0.9 x 3.45 A = 6.21 A. One A pack alone never gets more than the base 2.32 A in hardware (67 % of 3.45 A). In the pair state each pack is held at 3.00 A by the per-path loop while the Pi runs.
4. **Pi reset:** ICHG_A_EN (R180) and both dock lines fall with the Pi's reset: ceiling 2.32 A max at once.
5. **The Pi line:** J1001 has no free circuit (D-038). GPIO22 / circuit 17 (was SL_DEN) is freed by tying the BTG7016A DEN to IN on the board (R1202 from SL_SW_EN; R1203 removed). The firmware already held DEN high whenever the dish is on (idle-mode protection gap, btg7016a p.25, p.38); the latch is still reset by IN low for tDELAY(LR) (p.42); off-state open-load diagnosis (DEN high with IN low) is given up (never used). R2 now assumes 50 uA of latch current on SL_SW_EN (0.67 V < 0.8 V).
6. **Residual (exception 11, reworded):** single dock line now gives 7.34 A (was 4.76 A); with the Pi HUNG and lines latched high, one pack can take up to 7.66 A until the 5 s kernel watchdog resets the Pi (same as D-047's both-dock case, now also with one dock line or the A pair).
7. **Firmware (M2):** dock-line drop rules ('near zero', '< 0.30 A') and the ICHG_A_EN rule are suspended while MPPT_STAT shows a sweep and for 2 s after it; the per-path limit stays on the path reading alone (load through a pack node makes it conservative, never unsafe; analysis in `calcs/charge_sense.md` section 8). ICHG_A_EN high whenever both A paths read open and the loop runs; low before a halt.
Status: owner instruction (charge properly); circuit, values and the DEN change are the agent's picks, not answered by Adi.

## D-066 (2026-12-04, solar audit M4, M3, M7, L1, L4, L5): capacitor split at RAC_SNS; documents
1. **M4 (netlist):** C104, C105, C106 (100SXV15M) move from CHG_VIN to PV_POS: six polymers on the panel side of R101, C107 plus the eight 2.2 uF ceramics and C112 on the converter side. Lumped transient model (`calcs/acp_acn_surge.py`; no SPICE on this Mac): before, ACP - ACN reached 272 mV at 98 A 10/1000 us and 592 mV at 300 A 8/20 us while VAC was still at or under 85 V; after, 93 mV and 202 mV. Rule R12 rows and seed M4a hold it. Bench: input ripple at Q101 drain at 7.5 A.
2. **L5:** TP202 silkscreen 'PV-, NOT GND'; `out/BRINGUP.md` note (a scope ground on TP202 shorts Q201).
3. **M3:** a DC-rated 2-pole PV isolator at the bulkhead (owner buys; spec in `state/PV_ISOLATOR.md`); procedure in `out/FIELD_SERVICE.md`; the 'unplug the PV' alarm text now says 'switch the PV isolator OFF' (ARCHITECTURE_V7).
4. **M7:** F201 kept (PRT-007); justification in `calcs/f201_justification.md`: its one job is a shorted D201 / D204 / D206 or input capacitor fed by a fault ABOVE the string's Isc, i.e. a second source (an external charger on TP203, a reversed bench supply, a wiring fault onto the bank); it cannot open on the string. Surge ageing: 26 % of its I2t per 98 A 10/1000 us pulse.
5. **L1:** the gate-drive note corrected: only the buck leg switches in buck mode (Table 6-1 p.21): about 0.54 W, not 1.08 to 1.12 W (`datasheets/bsc070n10ls5.md` concern 1, RISKS R-016).
6. **L4:** packs leaving BMS cut-off (8 to 9.2 V) get fast charge, not precharge (VBAT_LOWV 55 % = 7.4 V); at most 2.32 A with no Pi, up to the per-path limit with it. The pack vendor's precharge requirement is NOT ON FILE (RISKS R-022).
Status: agent's pick, not answered by Adi.

## D-067 (2026-12-04, solar audit H4): new rule R29, the PV TVS against the string, ACOV and the pins behind them; the audit's six PV seeds made permanent
R29 (`scripts/intent_rules.py` r29_pv_tvs, `rules.yaml` pv_tvs): every fitted diode across PV_POS-PV_NEG (min 2), PV_POS-GND (min 1) and PV_NEG-GND (min 1) needs a rating row for its part number read from the maker's table (Brightking txt lines 147, 161, 163); a part with no row FAILs. Checks: VRWM >= 51.64 V cold Voc; VBR min x (1 - 0.001 x 35) > the R4 ACOV worst-case maximum (line to line and PV_POS-GND) and > the cold Voc; VC <= 85 V (charger) / 100 V (Q201) unless an accepted_vc row names that exact clamp (87.1 V, PLAN exception 19, not signed); unidirectional parts with the cathode on the named net. The audit's seed F (D201 -> 5.0SMDJ33CA) now FAILs R29; seeds A to E (and F) are permanent (PVA to PVF4), plus C1a to C2b, H1a to H2f, M4a. Rule changes logged in overnight/STATE.md. Status: agent's pick, not answered by Adi.

## D-068 (2026-12-04, critic 2026-12-04_D062_D067 H1 and M2): DEN from a peak hold of the IN line; the ICHG pin behind a series resistor, every switch doubled
1. **H1:** the BTG7016A DEN is no longer tied to IN (D-065 item 5). D1205 BAT54HT1G from SL_SW_EN to a hold node, C1212 22 nF and R1213 22 k to GND, R1202 4.7 k to DEN. Through the CLS start PWM (22 to 38 kHz, 30 to 70 %) DEN rises once and never drops under VDI(TH) max 2.0 V (droop at most 0.2 V in the longest low pulse), so no DEN pulse can reach the sequential-diagnosis address window (tDEN(SD_AH) 10 us / tDEN(SD_AC) 25 us, p.59 to p.60, p.71); DEN falls under 0.8 V 0.55 ms after IN goes low, so the address resets (tDEN(SD_TO) 150 us) and the device sleeps. Latch reset by IN low for tDELAY(LR) unchanged; DEN cannot force one (p.42). No extra Pi line. Firmware: CLS PWM at 30 kHz / 50 %, GPIO12 at its strongest drive, SL_SW_EN low at least 5 ms before a restart. `calcs/starlink_den_hold.md`.
2. **M2:** R181 6.81 k 0.1 % in series with U101 pin 9; R114 15.8 k 0.1 % behind it (22.61 k with no line, 2.21 A); the dock switch pairs Q110 + Q115, Q111 + Q116 and the A-pair chain Q112 / Q113 / Q114 + Q117 pull node CHG_ICHG_N to GND; R162 removed; R179 1.82 k. Any dock line: the pin sees R181 alone, 7.04 / 7.34 / 7.64 A. A pair: 6.81 k + (15.8 k || 1.82 k) = 8.44 k, 5.68 / 5.92 / 6.17 A. **Single faults:** one shorted FET of any pair leaves its leg off with the line low (no-firmware ceiling kept); a short of CHG_ICHG_N to GND (bridge, slipped probe on TP108, both FETs of a pair) gives at most 7.64 A, never the 'pin pulled to GND, limit disabled' state of bq25756.txt p.7 note 2 (ICHG_REG POR 20 A). Only a short at pin 9 itself remains: bring-up resistance check (TP118, `out/BRINGUP.md`). The no-firmware R4 row now walks every DC path from pin 9 with all switches off (rule change, logged); seeds K10, M2a to M2d.
Status: agent's pick, not answered by Adi.

## D-069 (2026-12-04, critic M4 and H3): RAC_SNS 2 mohm with an equal 4 / 4 polymer split and an eighth polymer; VAC pins behind 10 ohm
1. R101 5 mohm -> **2 mohm** (WSL25122L000FEA, C844899, 6,386): the value the datasheet specifies KILIM, IAC_DPM accuracy and the IAC ADC at (bq25756.txt lines 581 to 591, 870 to 872). R117 2.87 k -> 7.15 k 0.1 %: ILIM 6.71 / 6.99 / 7.27 A.
2. Polymers split **4 / 4** as TI asks (p.61): C101 to C103 + new C160 on the panel side, C104 to C107 on the converter side (D-066's 6 / 1 reversed). CIN 8 x 15 uF x 0.8 = 96 uF, 20 % over the 80 uF minimum (was 5 %). Surge model re-run (`calcs/acp_acn_surge.md`): ACP - ACN 98 mV at 98 A 10/1000 us and 216 mV at 300 A 8/20 us. Ripple: R101 now carries roughly a third of the input ripple, about 1.2 A rms at 7.5 A out, 3 mW (estimate in the same file).
3. R182 10 ohm (TNPW) from PV_POS to the VAC pins 32 / 33 (net CHG_VACP with C113, C114 and the divider top R107): limits the pins' share of a negative common-mode surge (D-071). The EVM has a 0 ohm position at pin 32. VAC draws 1 mA max not switching (txt line 450) plus the REGN supply.
Status: agent's pick, not answered by Adi.

## D-070 (2026-12-04, critic M3): D205 is the bidirectional 5.0SMDJ54CA
D205 -> 5.0SMDJ54CA/TR13 (C522701, 2,936), the D201 / D204 part. Reversed string blocked (54 V stand-off, 57.9 V cold breakdown, against 51.64 V); positive clamp 87.1 V under Q201's 100 V; negative PV_NEG is carried by Q201's body diode (318 A pulse), as before D-062. Only D206 still uses the unidirectional 5.0SMDJ54A (C522700, 164 in stock): 5 boards need 5, 6 with attrition (the D-062 note's '6' was right only for one per board; it was two). A second source's datasheet is still NOT ON FILE (LCSC refused the downloads): R-023 open.
Status: agent's pick, not answered by Adi.

## D-071 (2026-12-04, critic H3): negative common mode: D207 Schottky PV_POS to GND, R203 in the D203 leg
D207 FSV12100V (C895434, 936; VRRM 100 V, IFSM 220 A, VF 0.67 V max at 12 A, already on the BOM as DNP D103 / D104) anode GND, cathode PV_POS; R203 47 ohm (C23182) between D203's cathode and PV_POS. Bound model (`calcs/pv_negative_cm.md`, D206 VF bounded by the Littelfuse SMDJ class figure 3.5 V at 100 A, ASSUMED to cover the 5 kW part): at 100 A total PV_POS -1.7 V, 15 A through the body diodes and R101 (ACP - ACN -31 mV), 4 mA in D203; ACP - ACN inside -0.3 V up to about 480 A. The VAC pins remain beyond -0.3 V by up to about 1 V at 100 A, current-limited by R182: residual, exception 19 rewritten. Turn-off of Q201 through D203 + 47 ohm: 0.13 us added.
Status: agent's pick, not answered by Adi.

## D-072 (2026-12-04, critic H2): R29 matched by LCSC number and widened to every diode on a net of 40 V or more
Rows in `rules.yaml` pv_tvs.parts carry the LCSC numbers they were read for; a part whose lcsc is not listed FAILs. Every fitted D-part with a pin on a net whose declared v is 40 V or more is checked (TVS: stand-off, cold breakdown against the cold Voc and, on PV nets, the ACOV maximum, clamp against 85 V unless an accepted row names that position; rectifiers: VRRM against the nets' declared v). Rows added for FSV12100V, BAS21,215 and PMEG10010ELRX. The critic's missed seeds K1, K3, K10, K12 are permanent and caught. Rule changes logged in overnight/STATE.md.
Status: agent's pick, not answered by Adi.

## D-073 (2026-12-04, critic 2026-12-04_D068_D072 H1; owner 4 Dec: "capacitor is not going to crack on the board", no added parts): the EVM ICHG RC leaves the pin, not fitted
The EVM RC on pin 9 (R201 1.8 k + C201 100 nF, bq25756evm.md line 40) is not in the datasheet's application figure (Fig 7-1, p.59) and the datasheet gives it no purpose; on the pin, one shorted capacitor put 1.67 k there (about 30 A: the hardware limit gone). Zero-cost fix: R137 / C134 become NOT FITTED footprints behind R181 (on CHG_ICHG_N), kept for the EVM bench (fit them there only if the charge-current regulation is steadier with them; a short there would give 6.17 A, not 30 A). The pin net is pin 9, R181 and TP118 only. A first version with two soft capacitors in series was withdrawn before commit (owner: no added parts). Rule: the no-firmware R4 row shorts every fitted capacitor on the pin network one at a time (seed CR1: the RC fitted back on the pin).

## D-074 (2026-12-04, critic M1): 1 M gate resistors on the upper FETs of every ICHG switch
R183 to R187 (AF0603FR-071ML, C144090, 19,902) in series with the gates of Q110, Q111, Q112, Q113, Q114. A drain-gate short of any of them now couples CHG_ICHG_N or the A chain to its line only through 1 M: 6.81 k + (15.8 k || 1.0 M) = 22.37 k, 2.33 A max (was 5.70 A for Q110, 6.16 A into A2 for Q112). NX138BK IGSS 0.3 uA max at 5 V (nx138bk.md p.7): at most 0.3 V lost when on; Ciss 20 pF: 20 us gate time constant. The no-firmware R4 row now also shorts every FET on the network drain-source and drain-gate one at a time (seeds CR10, CR11, CR12).

## D-075 (2026-12-04, critic M2): Schottky clamps on the VAC, ACP and ACN pin nets
D110 / D111 / D112 PMEG10010ELRX (C179426, 24,845; as D101), anode GND, cathode on CHG_VACP / CHG_ACP / CHG_ACN, behind R182 / R103 / R104. In a 100 A negative common-mode surge each pin net is held at about -0.57 V (VF max at 0.1 A) instead of -1.7 V; the current into each pin's own structure is what flows at that level (not in the datasheet). Leakage 500 uA max at 125 C, 100 V; D111 and D112 match, so the ACP - ACN offset is their difference across 10 ohm: under 1 mV at 85 C (estimate, bench). The pins remain beyond -0.3 V by up to about 0.27 V: stated in exception 19.

## D-076 (2026-12-04, critic M4, L2, L3, L6): value rows for R182 / R203, switch midpoint pads, proposed-exception tags
R4 rows: R182 4.7 to 22 ohm, R203 33 to 470 ohm (seeds CR4, CR9). TP119 / TP120 / TP121 on the switch-pair midpoints so each FET of each pair can be checked at bring-up. CHG_VACP note: R182 drop up to 0.24 V. `intent_rules.py` tags each open finding with the PLAN exception it is proposed under ('PROPOSED ..., NOT SIGNED'); the result stays FAIL until the owner signs (accepted_open is the owner's only).

## D-077 (2026-12-04, critic M3, L1, L4, L5): stability reading corrected, R139 / C136 stay DNP; firmware hard-codes; notes
1. `long_cable_stability.md`: the static operating point at the MPP has a right-half-plane root with any constant-power load (R_series = R_cable + V/I > |Rin| = V/I); every MPPT charger relies on its input-voltage loop for that. The 1.4 kHz R-L-C itself is damped by the panel's own resistance (smallest margin about 3 x). A passive leg that matched it with the cable alone would need about 4 x the input capacitance (some 28 polymers); C136 (2.2 uF) does nothing at 1.4 kHz and, fitted, is one more ceramic on PV_POS (R-021). **R139 / C136 stay DNP** (coordinator asked to fit it: not done, reason here); bench case 9.
2. Firmware constants (ARCHITECTURE_V7): CLS PWM exactly 30 kHz / 50 % (not a range); SL_SW_EN low at least 5 ms before any restart (a constant, enforced in the start routine); no IS (AIN2) sample for 1 ms after SL_SW_EN goes low.
3. KILIM at 7.15 k and KICHG at 22.61 k lie outside the resistor values the datasheet tests (5 / 2.5 / 1.67 k; 10 / 5 / 3.33 k): bench items, the windows have margin.
4. Hot-plug calc re-run with eight polymers and the GCJ ceramics: 58.6 V worst (was 59.1 V).
Status of D-073 to D-077: agent's picks, not answered by Adi.

## D-078 (2026-12-04, OWNER-ACCEPTED; critic 2026-12-04_D068_D072 M5): what a hung Pi can do to one pack
**Owner, 4 Dec 2026 (relayed by the coordinator, verbatim): "yeah sure."** Accepted residual: if the Pi hangs with its charge lines latched high and the other packs stop taking charge at that moment, one pack can be charged above its maximum for at most about 5 s, until the Pi's hardware watchdog resets the Pi and the lines drop:
- a dock pack (PR-CU-R567, 3.3 A max, 1.32 A standard): up to 7.64 A = 232 % of its maximum (579 % of its standard rate);
- an A pack (LF-H, 3.45 A max): up to 6.17 A = 179 % on the A-pair state (7.64 A, 222 %, on a dock-line state).
The 5 s needs the charge-loop process itself to kick the watchdog (bench test owed, R-020). Pack protection on file: both packs '7 A protection + 7 A polyswitch' (vendor pages, D-018 line 183; mixed_bank.md line 14); whether it acts on charge current, and how fast, is NOT ON FILE. PLAN exception 11 is marked accepted.

## D-079 (2026-12-04, PROPOSED, critic 2026-12-04_floorplan_viability H3 / H4): floorplan V18, scoped PV clearance, post S4 moved
- **Scoped D-054 (PENDING OWNER SIGNATURE):** 1.0 mm from PV copper to signal nets, connectors, test pads; 0.6 mm (IPC-2221B B2) to power-stage nets inside the charger; U101's pins exempt; metal 3 mm unchanged. Implemented in `scripts/pv_rule18.py`; logged in overnight/STATE.md round 32. The auto-mover that chased the old rule is retired.
- **Post S4 to (80.8, D-3.5)** in outline V9 (U101 37 mm from the clamp, was 1.7 / 6.6 mm). The enclosure must accept; no strain limit is written into SPEC (owner decision owed, critic H4).
- **Open for the owner:** D205 GND pad 8.1 mm from Q201's source (5 mm asked) and the clamp distances D110 to D112 (3.2 to 5.8 mm, 3 mm asked): accept in writing or allow more charger / PV area. Evidence: `state/placement/HANDOFF_V18.md`.

## D-080 (2026-12-05, OWNER-APPROVED shape; round 38): board outline V10, the solid U, with 8 posts
**Owner, 5 Dec 2026 (Adi, verbatim):** "im happy with the shape, ensure the pv in and the pi ethernet ports dont like overlap as theyre both big cables. can i put screws in the middle of the body like you proposed when they may get hot and stuff? just audit that. otherwise shape is great"
- **Approved:** `state/placement/outline_V10.json` (generated by `scripts/make_outline_v10.py` from V9; same frame, rules, neighbours, plug edges, lead points, height limits): band Xb -16..190 to the notch line D-8, tongue Xb 35.4..138.6 to D; legs Xb -16..20 and 147..190, Yb -60..0; Pi pocket Xb 20..147 below Yb 0 (right leg stops 27 mm short of the Pi USB / Ethernet mouths at Xb 47); PV plug notch Xb -16..2.6, Yb 0.5..24; AudioMoth lead notch Xb 174..190, Yb 22..39.5; lid / hinge notches kept. 21,689 mm2 at D 89.75 (V9 17,562).
- **Posts (8, mirror pairs about Xb 87):** S14 (-11.5, 77.25) / S15 (185.5, 77.25), S16 (-11.5, -55.5) / S17 (185.5, -55.5), S18 (15.5, -55.5) / S19 (158.5, -55.5), S20 (49.8, 21) / S13 (124.2, 21). V9's S3, S4, S8, S9 dropped. Fiducial FID2 to (-12, -48). No part moves.
- **The band now reaches beyond the V9 envelope strips (board_envelope_v5): THE ENCLOSURE MUST CONFIRM** the walls, the MC4 bulkheads (lower body Xb -16..-4, Yb 25.9..37.9 now over the board), the side / lid / wing-lock bosses (outside Xb -16 / 190 by 1.8 mm or more in the kitV model) and the posts.
- **Owner's two questions, audited (round 38):** heat at the posts `state/calcs/post_heat_V10.md`; PV vs Ethernet `state/calcs/cable_clash_V10.md`. Results and what the enclosure must do: `state/placement/HANDOFF_V18.md` round 38.
Status: shape and post set owner-approved; enclosure acceptance owed.

## D-081 (2026-12-05, round 39; owner asked for it: "only concern is just screw posts and stuff (refine those)"): post set kept, mounting holes specified
**Owner, 5 Dec 2026 (Adi, verbatim):** "it looks good. only concern is just screw posts and stuff (refine those) ... and create a handoff for the cad agent so they know all the exact details of the pcb floorplan."
- **Post positions: UNCHANGED** (the D-080 set). Evidence `state/calcs/post_options_V19.md` (`state/calcs/post_options_V19.py`): a search of every symmetric place on V19 finds only two free regions for a middle pair: the committed mid-body spot (on the kitV Ethernet line) and the band's side edges at Yb 43.5..53.5; nothing on the top edge or on the axis Xb 87 is free (V18's S4 place is now crossed by the lanes L_ntcP1_adc / L_switch_adc). Scored on keep-out, PV pads, cables, tunnel walls, heat and the plate model:
  | set | middle posts | worst push (mm, 0.5 limit) | worst pull (mm) | U101 (ue) | worst fitted MLCC (ue) | hottest middle post at 70 C air | Ethernet (6.1 mm) |
  |---|---|---|---|---|---|---|---|
  | **A (kept)** | S20 (49.8, 21) / S13 (124.2, 21) | 0.287 | 0.956 (J201) | 485 | 829 (C116) | 94.7 C | 0.7 mm as kitV models it; 7.5 mm on the re-route |
  | B | (-11.5, 47.5) / (185.5, 47.5) | 0.498 | 1.826 (J1201) | 522 | 980 (C1209) | 87.2 C | clear; but 1.6 mm (plan) under the PV+ lead |
  | C | none (6 posts) | 0.501 | 1.900 (J1201) | 526 | 972 (C1209) | - | - |
  The middle pair carries the battery / dock / Starlink header loads; moving it costs more than its two open points, which the enclosure closes instead: **S20 / S13 clamp on brass** and the **Ethernet re-route** (cable_clash_V10.md). The worst MLCC by the model, C132, is DNP (B01_charger.yaml); the worst fitted is C116 (829 ue at the 85 N bound, 678 in V18 37b): no strain limit is on file (owner decision owed, as D-079).
- **Mounting holes (all 8):** M3; finished hole 3.4 mm (the enclosure's figure, pack_checks11 round 34; = ISO 273 medium clearance for M3, not re-read); **plated, no net** (mega prompt 1.4 "plated, ground-tied only if the enclosure design wants it"; 16.2 "no unplated mounting holes near high-voltage nets"; state/BONDING_FLOATING_BOX.md: box metal joins nothing, the floating box has brass inserts in insulating ASA posts, so nothing wants the tie); 6.0 mm pad on top and bottom (MY figure: covers the 5.6 mm screw head of kit.py:415 and the post's bearing annulus), no inner annular ring, inner planes pulled back to a 5.0 mm circle (MY figure); 7.0 mm keep-out (enclosure figure) free of every other part, pad, outer track and via, i.e. 0.5 mm from the pad to other copper (checker `spacing`); coating keep-out 7.0 mm both sides (MY figure: coating under a clamp creeps). PV-voltage pads 12.7 mm or more from every head (3.0 asked).
- **Inserts and standoffs:** edge posts S14 to S19: M3 x 5.7 brass heat-set insert in the ASA post, hole 4.0 x 6.0 deep (enclosure MANUFACTURING.md:67, kit.py:485-486); board at the post 85 to 85.5 C at 70 C air, 6 to 7 K under ASA HDT 92 C at 1.8 MPa (post_heat_V10.md). **S20 / S13: brass standoff** carrying the clamp from the board underside to an M3 insert in the floor, the ASA post only a sleeve (board at the post 93.1 / 94.7 C at 70 C air, over the HDT). Floor at box-air temperature ASSUMED.
- **Screw:** M3 x 6, A4 stainless (MANUFACTURING.md:67 "A2 or A4"), button or pan head 6.0 mm or less, 2.0 mm or less high, no washer: 1.6 mm board + 4.4 mm into the 5.7 mm insert, 1.6 mm short of the 6.0 mm hole bottom. Allowed 5 to 6 mm (M3 x 5 gives 3.4 mm engagement); M3 x 8 bottoms out (6.4 mm under the board > 6.0 mm hole). Standoff posts: M3 x 6 into a standoff thread of 5 mm or more (ASSUMED; check the standoff's drawing).
- **Not changed:** layout V19 (sha256 08ad3c96...3e38), outline V10, rests R1 to R6. Checker V11 re-run on it: 43 PASS / 5 FAIL, identical (`out/V19_D89.75_check_r39.txt`); seeds 55 of 55 (`out/V19_seeded_faults_r39.txt`). No generator run.
- **Handoff to the enclosure:** `out/cad_V19/HANDOFF_TO_CAD.md` (with `board_model_V19.json`, the DXF, `height_grid_V19.txt` from `scripts/cad_package/make_cad_package.py`).
Status: agent's pick on the owner's request; the post set and the hole spec go to the owner and the enclosure for acceptance.

## D-082 (2026-12-06): dock / wing pack = BatterySpace product 266 (16 A PCM); the "PR-CU-R567" ratings were a different part
**Owner, 6 Dec 2026 (relayed by the enclosure session dome-cad-bf, not yet in Adi's own words here):** the 84 Wh packs go in the wings. The wing is built around, and only fits, the BatterySpace product-266 brick (140 x 56 x 65). A 210 x 72 x 28 bar cannot fit a wing.
- **Datasheet:** `state/datasheets/batteryspace_266.md` (vendor page, read 6 Dec 2026, verbatim quotes): 16 A PCM ("Over drain ( >16 Amp)"), max charge 6.6 A, cut-off 9.2 V, over-charge 15.6 V, charge 0 to 45 C, no NTC, no polyswitch on file, standard charge NOT FOUND.
- **Why the old figures were wrong:** D-018 / D-044 named the dock pack "PR-CU-R567" (in energy_v6.py, "PR-CU-R567 (product 266)"), but gave it the ratings of BatterySpace's 2X4S flat "7A rate" pack. Those ratings were 7 A protection + 7 A polyswitch, 1.32 / 3.3 A charge and an 8 V cut-off. Same cells and Ah, different PCM.
- **Changed:** F401 / F431 notes in `state/intent/B04_ports.yaml` (role text only; no net, pin, value or part changes). The calc scripts that read those notes now read the new wording: protection_coordination.py, trace_widths.py, thermal.py. protection_coordination.py also reads the wing charge maximum from the new datasheet file, replacing the LF-H 3.45 A record.
- **Not changed (follow-ups, logged in RISKS):**
  - charge_sense.py, d062_calcs.py and low_voltage.py still carry 1.32 / 3.3 A and 8 V. The board's dock charge (2.85 A) stays under the real 6.6 A maximum. The 9.2 V cut-off is above the 8 V the low-voltage corner assumed, so that corner is less severe, not more.
  - The wings have no NTC, and the board charges them with no temperature sensing against the pack's 0 to 45 C charge range.
Status: owner decision relayed by a peer session. Ratings come from the vendor page. **Adi to confirm in his words.**
- **Correction (same day):** "the board charges them with no temperature sensing" above is wrong. Each dock already has a wing NTC input (J402 / J432, `state/calcs/wing_ntc.md`). The gap is only the NTC itself: product 266 has none, so a 10 k bead is taped to each pack (enclosure confirms the fit, no CAD change). RISKS 6 Dec is corrected.
- **Dock fuse (owner, 6 Dec 2026, relayed by dome-cad-bf):** keep F401 / F431 at 10 A. Adi accepts the 10.3 to 10.7 A hold band against J401 / J431's 10 A derated rating (protection_coordination C2-n FAIL accepted by the owner, not waived by the agent). No part change.
- **Wing NTC: ON HOLD.** Adi first answered "firmware only", to a question that wrongly said the wings had no temperature input. The correction (the input exists; the cost is one taped 10 k bead per pack) has been put to him. The NTC line waits for his answer.
- **Re-opened (same day, critic C1 / H1):** the PCM trips at 90 to 110 A (spec sheet, `batteryspace_266.md` PCM section). The owner's 10 A dock-fuse acceptance was given on a band of 10.3 to 10.7 A that the board session understated; the real band reaches 12.6 to 13.1 A, and the wing side has no protection below 90 A. Re-asked through the enclosure session. Status: OPEN.
- **Owner answers, 6 Dec 2026 (relayed by dome-cad-bf, after the correction):**
  1. Wing NTC: **yes**, a 10 k bead taped to each pack's top end. Enclosure pin map corrected to 2+ / 2- / 2 NTC (dome_cad 4ac12e3). Board unchanged: J402 / J432 already take it.
  2. Inline fuse in each wing on the + lead at the pack: **yes**. Enclosure proposes Littelfuse 0251-class axial, 10 A. The rating needs a datasheet on file and a coordination run before it is confirmed.
  3. Dock fuses F401 / F431: **7.5 A** in place of 10 A.
- **Item 3 NOT applied (agent hold, reason stated to the owner):** with ideal-diode OR-ing, one wing can carry the station's design load of 7.4 A (dish 5 A + Pi / board 2.4 A). That is 101 % of a 7.5 A 0891 at 45 C and 106 % at 70 C. Ground truth 16.1 requires 80 % or less, and this is a normal operating state (`protection_coordination.md` section 4a; critic 2026-12-06 H1). Recommendation sent to the owner: keep F401 / F431 at 10 A (76 % at 45 C). The new in-wing fuse closes C1 (the wing side below 90 A). The 10 to 12.6 A band above the design load arises only with loads at their limiters (dish I2t 6.7 A + Pi buck limit 5.84 A, a fault state); re-type the dock copper / J401 checks to it. Waiting for the owner's answer.
- **Dock fuses: owner, 6 Dec 2026 (relayed by dome-cad-bf, re-asked with the 7.4 A one-wing load against a 7.5 A fuse):** F401 / F431 go **back to 10 A**, replacing the 7.5 A answer. The netlist is unchanged (they are 10 A 0891010 already). The in-wing fuse, at 10 A by load, is to be chosen and sourced by the board session. Enclosure envelope: axial, heat-shrunk on the + lead, 4 mm diameter x 16 mm or less (kit.py "pack fuse ... lead room" check). It must be reachable with the wing lid off. Owner and enclosure accept both fuses at 10 A (no selectivity). The Maxnetic "9 A per pin at 30 C rise, 7.2 A de-rated" (D-018 line 185) is to be re-sourced from the Mill-Max 878 / 879 datasheet.
- **In-wing fuse (agent's pick, 6 Dec 2026, on the owner's "yes" and the enclosure's 10 A): Littelfuse 0251010.MXL, PICO II 10 A, 125 V, 300 A at 125 VDC** (`state/datasheets/littelfuse_251_253.md`). Rejected: Bel MQ 10 (obsolete; 3.18 mm body plus shrink over 4 mm); Schurter 7010.7150.13 (discontinued; no DC rating at 10 A). The 80 % rule passes (75.5 % at 50 C). Littelfuse's own 25 % rule is on the line (101 %). Prospective pack short current NOT ON FILE: bench item. 12 A (0251012) is the alternative if the owner wants selectivity. It is an enclosure / wing-harness part, not a board netlist part.

## D-083 (2026-12-06): owner rulings on critic round 2 (Adi, in this session, answering the agent's questions)
1. **J401 / J431:** keep the 2-circuit Mini-Fit header (one circuit per pole). **Accepted** by the owner: 12.59 A in the limiter-fault band = 101 % of the 12.5 A full rating, 126 % of the 80 % rule (protection_coordination C2-band FAIL, derating J401 FAIL: owner-accepted, not waived by the agent).
2. **Hung Pi into a wing (critic H3):** the Pi's hardware watchdog only. No board change (R181 unchanged; the dock-line ceiling stays 7.04 / 7.34 / 7.64 A). Field-image item: enable the 5 s hardware watchdog and bench-test it (a hung Pi with a dock line high must reset).
3. **Maxnetic 2 pins per pole (critic H2):** accepted. The closed-box test puts thermocouples on both connector halves; revisit only if they run hot. +80 C rating UNVERIFIED (no file).
4. **PWR-010:** met on typical figures (837 uA); fails on datasheet maximums (1332 uA, standing_v7.md). The owner accepts typical; no circuit change.
Still open for the owner (not asked here): in-wing fuse band 10 to 20 A with no guaranteed open (critic round 2 M1); dock charge threshold 2.85 A vs up to 5.9 A; the A-pack "7 A" record (M7); thermal shared-copper case (M5, a model item for the board session).

## D-084 (2026-12-09, OWNER-APPROVED: Adi, in this session): schematic capture rulings, gates, speed
Adi: "your picks are good, as long as they don't make things too complex for me. do it, you can begin anything without my approval. in fact you don't need my approval for gates, I just want things to be done fast. that's the priority." Target: board ordered Sat 12 Dec 2026.
1. **Gates.** HUMAN GATES 2 and 3 are released by the owner: work proceeds without waiting for a signature. Placement may start before the schematic close-out is finished. The ORDER itself is still placed by Adi, never by the agent.
2. **Process.** No recursive critic / cold-read loops. Mechanical gates decide: ERC 0, netlist diff vs intent IDENTICAL, fields / pads PASS, DRC 0. At most one correctness-focused critic where it changes the board.
3. **Rulings (agent's picks, approved):**
   a. NTC lead protection (sheets 08 / 09, N-6): R141 / R149 fitted as a real series resistor instead of 0R, clamp diodes D105 / D106 / D108 / D109 fitted; trips re-centred for the added resistance; return wire sleeved (harness rule). BOM / value change only, footprints unchanged.
   b. Temperature window (PWR-006): trip points moved inward to 1.0 C / 44.0 C by resistor values, worst-case table re-issued.
   c. Surge margin: Q101 / Q102 / D101 / D102 / D103 and U101 SW1 / SW2 at 87 % in the 87.1 V clamp event, and the 35 V output polymers in a shorted-Q101 fault, ACCEPTED (PLAN exception 19 extended to them). Bench: SW1 overshoot at 53 V in and 7.6 A on board 1.
   d. R107 / R109 swapped to Vishay TNPW anti-sulfur (same 1206 footprint) after stock check.
   e. Pi 5 V path: no fallback and no OV cut, ACCEPTED (simple, no extras; D-083 spirit). FMEA row in RISKS.
   f. Pi harness end: keyed housing (polarising plug / clipped pin) plus a harness drawing with both cavity maps. No board change.
   g. U1201 BTG7016A (JLC stock 70): Adi buys at least 15 spares with the order. No bypass on the board.
Open calcs that may still change a part on the same footprint: U105 OUT below -0.3 V (sheet 10), D1201 SS54 leakage (sheet 17).
