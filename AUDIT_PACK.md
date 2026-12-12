# Dome A core board: audit pack (12 Dec 2026, D-101)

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
