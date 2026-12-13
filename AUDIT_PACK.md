# Dome A core board: audit pack (12 Dec 2026, D-101)

> **Update 12 Dec 2026, evening (D-102).** The audit in Part 2 was run (`state/CRITIC/2026-12-12_final_SUMMARY.md`: FIX FIRST, 3 BLOCKER, 6 MAJOR) and the fixes were applied and independently verified (`state/CRITIC/2026-12-12_fix_verification.md`: FIT to order, 0 BLOCKER, 0 MAJOR). Sections 1, 3, 5, 6 and 7 below describe the board BEFORE those fixes. Current state: `out/ORDER_NOTES.md`, `state/DECISIONS.md` D-102, `out/final/` (DRC 0 / 0 / 0 at 0.15 mm clearance and the PV clearances; `d102_power_paths.txt` replaces the d099 / gate.py results, which could not fail), fab pack `out/fab/` (146 lines, 351 parts). Placement rationale for a reviewer: `out/review/PLACEMENT_RATIONALE.md`.

This pack is for Adi's own independent deep audit before ordering. Every claim below points to a file. The agent built it; none of it has been checked by a second person yet.

Board: `kicad/dome-a-core/dome-a-core.kicad_pcb` (6 layers: F / In1 GND / In2 / In3 / In4 GND / B, 1.6 mm, 2 oz outer). Schematic: `kicad/dome-a-core/dome-a-core.kicad_sch` (unchanged since 9 Dec). Rules: `dome-a-core.kicad_pro` plus `dome-a-core.kicad_dru`.

## 1. Final check results (saved files)
| Check | Result | File |
|---|---|---|
| kicad-cli `pcb drc --refill-zones --schematic-parity --severity-all` | 0 errors, 0 unconnected, 0 parity | `out/final/drc_final.json` |
| same DRC on the stored fills (no refill) | 0 / 0 / 0 (the stored fills are current) | `out/final/drc_final_stored_fills.json` |
| kicad-cli `sch erc` | 0 errors, 1 warning: U502.15 (GPIO) on a PWR_FLAG net, accepted earlier | `out/final/erc_final.json` |
| gate.py (DRC + neck per zone / per net vs baseline + d099 power paths) | PASS, 0 power splits | `out/final/gate_final.txt` |
| d099 power-path check (`scripts/d099_power_paths.py --erode 0.4`) | `nets split: 0` (0.8 mm, 0.3 mm for the listed sense nets) | `out/final/d099_power_paths.txt` |

The DRC warnings left are not errors. They are listed in D-101f: 9 hole_to_hole between different-net small vias at 0.415-0.499 mm against the 0.5 mm project rule, silk_over_copper / silk_overlap, 2 isolated CHG_BUS fill islands near (89-91, 26), 1 lib_footprint_mismatch and 1 dangling 1.6 mm GND stub at U304.7. **Please judge the hole_to_hole ones against JLC's drilling rules.**

## 2. Schematic and netlist
- Schematic PDF: `out/schematic/dome-a-core.pdf`
- Netlist: `out/sch/whole/net.xml`. Schematic ERC as built on 10 Dec: `out/sch/whole/erc.json`
- Netlist intent (ground truth, not edited): `state/intent_netlist.yaml`, `state/SPEC.md`

## 3. Fab pack
- Gerbers + drill zip: `out/fab/dome-a-core_gerbers_jlc.zip` (18 files: 6 Cu, F/B mask, F/B paste, F/B silk, Edge.Cuts, PTH / NPTH .drl, 2 drill maps, gbrjob)
- JLC BOM: `out/fab/BOM_JLC.csv` (136 lines, 329 parts, all with an LCSC number). JLC CPL: `out/fab/CPL_JLC.csv` (329 rows, all Top, the same refs as the BOM)
- Raw exports: `out/fab/bom_raw.csv`, `out/fab/pos.csv`. Build script: `scripts/fab_pack_cli.sh` + `scripts/jlc_bom_cpl.py`
- Order options, POFV via list, hand-fit list, bring-up: `out/ORDER_NOTES.md`. Full bring-up: `out/BRINGUP.md`

## 4. Decisions and reviews to read
- `state/DECISIONS.md` D-084 to D-101. These cover the gates released (D-084), the routing method, the 6-layer change (D-097), the floorplan authority (D-098), the power-path gate (D-099), the gate-script fix (D-100b) and session 12 (D-101).
- `state/RISKS.md`, the "Updates" sections of 10-12 Dec at the end
- Critic reports: `state/CRITIC/` (87 files; the latest schematic audits are `2026-12-10_sch_audit_A/B/C.md`)
- TI BQ25756 layout checklist: `state/CRITIC/2026-12-10_ti_checklist_bq25756.md`

## 5. Rule exceptions to check (all in the DRU, none waived in DRC)
- **D-079:** scoped PV clearance. PV class baseline 0.6 mm, 1.0 mm PV to signal / connectors / PV-, 0.15 mm inside the low-differential PV input group (PV_CONN_P, PV_POS, CHG_VIN, CHG_ACP, CHG_ACN, CHG_VACP, CHG_VIN_DAMP) and the SW1 group, and between pads of one footprint.
- **D-088:** U101 fan-out zone. 0.15 mm between the charger's own nets inside the U101_FANOUT area (IPC-2221B Table 6-1 B4 basis).
- **D-098b:** CHG_ACUV / CHG_ACOV added to the D-088 list (U101 pins 33 / 34 at 0.5 mm pitch).
- **D-093a:** 0.4 / 0.2 vias allowed only inside a courtyard and only at a pad of their own net. These need POFV.
- **D-100b, gate-script fix:** the neck and power-path checks now Unfracture() fills before eroding. Before the fix, KiCad's zero-width fracture slits opened and fake "islands" appeared. The fix makes the check correct and relaxes no rule. Please confirm by reading `scripts/d095d_neck.py` and `scripts/d099_power_paths.py`.

## 6. Part moves (all in `state/placement_plan.json` "moves", with reasons)
| Decision | Part | Move | Why |
|---|---|---|---|
| D-087 | U101 escape nudge | see D-087 | U101 bottom-row escape |
| D-098 | C113 +0.1 mm; Q108 / Q109 -0.5 mm | | routing channels |
| D-100a | C129 / R106 / R105 -0.25 mm x | | U101 FB / SRN column |
| D-101a | C148 +1.29 mm x, C147 -0.15 mm x | | U105.9 (OUT, CHG_BUS) had no exit; its 0.85 via sits where C148.1 was |

Distances that got worse (RISKS, D-101): C148.1 to U105.10 is 2.63 mm centre to centre (was 1.66); C147 is reached by two 0.4 vias + 1.3 mm In3; C116 / D111 sit on a 24.5 mm In3 route from the ACP node; U302.4 cathode sense goes via In3 from the Q305 drain tab.

## 7. What is still not met or not checked
- **LCSC stock:** not checked by a tool (Copper MCP down). Check it on the JLC BOM page.
- **Independent review of the routed board:** no critic subagent or human has reviewed the session 9-12 routing yet. That is this audit.
- **Copper verify / design_review:** not run (MCP down). Only the kicad-cli checks above were run.
- **Teardrops:** not added (optional).
- **JLC rotation offsets in the CPL:** check on JLC's placement preview.
- **Requirements:** none marked passing in `state/requirements.json` without an evidence path. Updating that file from this evidence is part of the audit.
- **9 hole_to_hole warnings** (section 1).

## 8. Bench checks to do at bring-up (from RISKS)
- Current-limited first power-up, rails at their test points, then the charger enable (`out/BRINGUP.md`).
- U105 OVP: VS ripple / switching with C148 at its new spot; CHG_BUS reaches U105.9.
- Input-current (ACP / ACN) reading noise at charge (the C116 route).
- U407 VS to Q408 source < 10 mV at charge current (D-100 15 mm DC_MID link).
- Thermal check at full charge current: U101, the OVP FETs, the LM74800 / LM74700 paths, the CHG_LINK via fields.
- Harness tags and NTC leads like to like before any pack is plugged in (ORDER_NOTES "Harness tags").

---

# PART 2: AUDIT INSTRUCTIONS FOR THE AUDITING AGENT

You are auditing this board before its one and only order at JLCPCB (fab and PCBA). There is no second spin. Assume errors exist, and hunt for them. You have no stake in the design. Judge the files, not the notes that defend them.

## 9. Rules for the audit
- **Read-only on the design.**
  - Write your reports to `state/CRITIC/2026-12-12_final_<domain>.md`, and nowhere else.
  - Do not edit `kicad/`, `state/intent_netlist.yaml`, `state/SPEC.md` or `out/fab/`.
- **8 GB Mac.**
  - Do not run Freerouting or zone refills.
  - Run at most one `kicad-cli pcb drc` or `kipython` process at a time, and never two heavy jobs in parallel. Sub-agents must not run them at the same time.
  - The .kicad_pcb file is S-expression text, so parse it with python3.
  - `kipython` (KiCad's Python, which can `import pcbnew`) is fine for read-only geometry queries: load the board once per script, then exit.
- **Evidence.**
  - Every finding needs: the ref, pin and net; coordinates or file:line; the datasheet page or calculation; and what fails in practice.
  - Never quote a pin number or rating from memory. Read the PDF in `refs/datasheets/` (use the Read tool with `pages=`) or the note in `state/datasheets/`.
  - Mark anything you cannot confirm as UNVERIFIED rather than asserting it.
- **Severity.**
  - BLOCKER: the board will not work, cannot be built, or will damage itself or something attached.
  - MAJOR: a likely failure or costly rework.
  - MINOR: worth fixing if cheap.
  - Skip rare-event margins (surge, lightning), cosmetic issues and style opinions.
- **Exceptions and architecture.**
  - The recorded exceptions (section 5) and decisions (`state/DECISIONS.md`) must be judged on their merits; a recorded exception is not automatically right.
  - Architecture fixed in `state/SPEC.md` is not re-litigated unless it is electrically wrong.
- **Coverage.**
  - Every report ends with a checklist of every item checked: PASS / FAIL / UNVERIFIED, with evidence.
  - Work through every line of section 11 (the online best-practice checklist) and of the domain lists in section 10. Nothing is skipped silently: an item that does not apply is marked N/A, with the reason.
- **Inputs prepared for you:**
  - netlist export: `out/audit/netlist.xml`;
  - Gerbers unpacked: `out/audit/gerbers/`;
  - datasheet PDFs: `refs/datasheets/`;
  - enclosure: `~/dome/dome_cad/v2/pcb_envelope/` (`board_envelope_v6.json`, `bosses.json`, `height_limits.json`, `openings.json`).

## 10. Audit domains (run each as its own independent pass; sub-agents are fine if they don't run heavy jobs at once)

### 10.1 Schematic / electrical
- Every IC, transistor, diode and connector in `out/audit/netlist.xml`, checked against its datasheet PDF:
  - every pin's net matches its datasheet function, with no swapped pins;
  - all power and ground pins and exposed pads are connected;
  - every unused pin is handled as the datasheet requires (tied, pulled or left floating).
- Control pins: enable, strap and config pins; I2C addresses and pull-ups; reset and default states.
- BQ25756 programming network, recomputed from the datasheet equations against the BOM values: ILIM, ICHG, VREG feedback divider, switching frequency, ACUV/ACOV, the TS network.
- Every passive with voltage on it:
  - MLCC voltage rating and DC-bias derating;
  - resistor power;
  - capacitor ripple current where it matters.
- MOSFETs: Vds and Vgs ratings against the rails and the gate-drive voltages; body-diode orientation in back-to-back pairs; SOA during inrush.
- Polarity of TVS diodes, diodes and LEDs.
- The netlist against `state/intent_netlist.yaml`, net by net. Report every difference.
- The open ERC warning (U502.15).

### 10.2 Footprints and library (the classic first-spin killer)
- For every distinct footprint (`kicad/dome-a-core/libs/` and the board), check pad numbering against the datasheet pinout and package drawing. Watch for:
  - top view vs bottom view, and mirrored footprints;
  - SOT-23 pin order across makers;
  - PowerPAK / TDSON / SuperSO8 drain-tab pads.
- Symbol pin → footprint pad: compare each pin's net in the netlist with the pad's net on the board.
- Pad geometry against the recommended land pattern: pad size, pitch, exposed-pad size, paste on exposed pads (windowed for large EPs), thermal vias.
- The package must match the exact LCSC/MPN ordered in `out/fab/BOM_JLC.csv`: QFN body size, 0402 vs 0603, SMA vs SMB, and so on.
- Pin-1 mark and courtyard on every footprint.
- Output: every footprint listed with PASS / FAIL / UNVERIFIED.

### 10.3 BOM, CPL and assembly
- Every placed part appears in `out/fab/BOM_JLC.csv` with the right value, rating, tolerance and package, and an LCSC number that really is that part. Check each LCSC number on lcsc.com or jlcpcb.com/parts. Also check:
  - no duplicate or missing refs;
  - DNP parts excluded;
  - each line's quantity equals its ref count;
  - stock and Basic/Extended status.
- `out/fab/CPL_JLC.csv`:
  - every BOM ref is present;
  - coordinates match the footprint positions;
  - origin and side are correct;
  - rotations follow JLC conventions.

  For every SOT-23, SOT-223, SOIC, QFN, DPAK, PowerPAK, diode, LED, polarised cap and connector, state the expected pin-1 location so it can be checked in JLC's placement preview.
- Hand-fit parts (fuse holders, connectors, TPs) are listed in `out/ORDER_NOTES.md` with a buy source. Nothing needed may be missing from both the BOM and the hand-fit list.
- Assembly checks:
  - tall parts and shadowing;
  - nozzle spacing;
  - tombstoning risk (0402/0603 with unequal copper or solid joints to pours);
  - parts that will need hand soldering because of big copper;
  - fiducials and tooling holes;
  - board-edge clearance for the assembly rails.
- `out/ORDER_NOTES.md` is correct and complete against every option JLC asks for when ordering.

### 10.4 Power and thermal layout
- For every high-current path (packs, docks and PV in → fuses → MOSFETs → sense resistors → charger → system rails), using the currents in `state/SPEC.md` and `state/calcs/`, check on every layer:
  - the narrowest copper;
  - the via count and drill at each layer change, against IPC-2152 (2 oz outer; inner weight from the stackup);
  - necks;
  - thermal relief vs solid connection on the power pads.
- For each power FET: dissipation, and the copper area and thermal vias under it.
- Sense resistors: Kelvin routing (pad inner edges, routed as a pair, away from switching nodes).
- The BQ25756 buck-boost against the TI datasheet layout guidelines and the EVM (`state/datasheets/bq25756*.md`, `state/CRITIC/2026-12-10_ti_checklist_bq25756.md`):
  - input and output capacitor hot loops;
  - switching-node area;
  - bootstrap caps;
  - gate-drive length and return;
  - SRP-SRN and ACP-ACN routing, including the 24.5 mm ACP route on In3;
  - PGND/AGND;
  - inductor placement.
- The same checks for every other buck converter (TPS56A37 and the rest) and LDO.
- Creepage and clearance on PV / high-voltage nets on every layer (D-054: 1.0 mm), and the D-079 scoped exception.
- Ground-plane continuity under the power stages (In1/In4).
- Independently re-verify the d099 power-path result (`scripts/d099_power_paths.py`, `out/final/d099_power_paths.txt`). Do not trust it.

### 10.5 Signal and grounding layout
- Decoupling for every IC: caps at the right pins, close, with a direct via to ground and no long shared vias.
- Every signal on In2/In3/F/B has a continuous reference plane. Look for:
  - slots, splits and antipad fences in In1/In4 under traces;
  - layer changes without a ground via nearby.
- Ground stitching density; isolated islands (2 DRC warnings); antennas and dangling stubs (1 warning).
- Specific circuits:
  - I2C: one set of pull-ups per bus, and bus length;
  - the crystal (ABM8): guard ring, load caps, and nothing routed under it;
  - ADC inputs (ADS1115): filters at the pins and a quiet route;
  - ESD/TVS parts right at the connectors;
  - NTC routing.
- The U101 fan-out exception at 0.15 mm (D-088, D-098b): is it fabricable, and is it safe at those pin voltages?
- Acid traps, slivers, and tracks squeezed against pads.
- The DRC says 0 unconnected. Spot-check at least 20 random nets by tracing pad-to-pad connectivity in the board file yourself.

### 10.6 Fab files and mechanical
- Gerbers (`out/audit/gerbers/`):
  - all 6 copper layers, with the right order in the .gbrjob;
  - mask, paste, silk, Edge_Cuts, and PTH/NPTH drill files;
  - the same origin, units and format across all files;
  - drill hits land on the copper pads;
  - the outline is closed.
- The .gbrjob stackup against a real JLC 6-layer 1.6 mm stackup with 2 oz outer copper (look it up).
- JLC 6-layer capabilities (look them up):
  - minimum track/space, annular ring, via drill;
  - POFV;
  - hole-to-hole, including the 9 warnings at 0.415–0.499 mm;
  - copper-to-edge;
  - mask expansion and slivers;
  - silk on exposed copper.

  Would JLC reject or query anything?
- Every via inside an SMD pad must appear in the POFV list in `out/ORDER_NOTES.md`. List any that are missing.
- Mechanical:
  - outline and mounting holes against the enclosure envelope (positions, diameters, screw-head keep-outs);
  - component heights against `height_limits.json`;
  - connectors facing their openings, with the right orientation;
  - bottom-side parts.
- Markings: revision, connector polarity labels, pin-1 marks.

### 10.7 Bring-up and test
- Test points on every rail and key signal; current-limited first power-up feasible; `out/BRINGUP.md` steps match the actual refs and nets.
- Protection order: reverse polarity, fuses, inrush; what happens if a pack, PV or harness is plugged in wrong (harness tags and NTC pairs).
- DNP bypass strips (JP103/JP104/JP302/JP322/JP431): the board works with them unfitted, and fitting one does what ORDER_NOTES says.

## 11. Online best-practice checklist
See `out/audit/ONLINE_CHECKLIST.md`, compiled from published AI-PCB review tools, fab/PCBA DFM guides, IPC summaries, TI app notes and first-spin post-mortems, with a source for every item. Go through every line of it against this board, mark each PASS / FAIL / N/A / UNVERIFIED with evidence, and write the result to `state/CRITIC/2026-12-12_final_online_checklist.md`.

The checklist has 232 items, from T-01 to the end. The research behind it flagged four things to settle on this board:
- **Stackup.** JLC's 6-layer 1.6 mm options and copper weights are limited:
  - their impedance tool models only 1 oz outer copper;
  - 2 oz inner copper comes only with the 3313 stackup.

  Confirm that the .gbrjob / board stackup (2 oz outer, inner weight as set) is a combination JLC really offers, and that nothing in the trace-width calcs assumes an inner weight JLC won't build.
- **Rotation offsets.** JLC publishes no rotation-offset table, and the community tables disagree. Only JLC's own placement preview is authoritative, so list every part whose rotation must be checked there.
- **Via-in-pad.** Epoxy-filled and capped vias are free and the default on 6+ layer boards for 0.15–0.5 mm holes. Check that every in-pad via drill is in that range. Vias within 0.35 mm of a mask opening cannot be ink-plugged.
- **Conflicting JLC pages** (the via-in-pad layer range, and V-cut clearances): use the stricter value.

## 12. Final output of the audit
Write `state/CRITIC/2026-12-12_final_SUMMARY.md`:
- all BLOCKER and MAJOR findings, ranked, each with its evidence and suggested fix;
- the coverage counts per domain (checked, PASS, FAIL, UNVERIFIED);
- a clear verdict: ORDER / FIX FIRST (with the list).
