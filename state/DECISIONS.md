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

## HUMAN GATE 1  (target Dec 2)
Status: NOT REACHED
## HUMAN GATE 2  (target Dec 5)
Status: NOT REACHED
## HUMAN GATE 3  (target Dec 8)
Status: NOT REACHED
