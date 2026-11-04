# Dome A board

Custom solar charger + power board for the Dome wildlife station: MPPT charging of LiFePO4 packs, a 15 V
supply for a Starlink Mini, a switched supply for a Raspberry Pi (Witty Pi 5), and battery protection.
Built for a TEDx demo in the Dome P1 enclosure, about 23 Nov 2026.

## Start here

| Read this | What it is |
|---|---|
| [`handoff/Dome_A_project_summary.pdf`](handoff/Dome_A_project_summary.pdf) | Plain-language summary: what the board does, where it stands, timeline, cost, limits |
| [`handoff/ROUTING_GUIDE.pdf`](handoff/ROUTING_GUIDE.pdf) | Instructions for whoever routes the copper |
| [`handoff/Dome_A_routing_handoff_2026-11-03.zip`](handoff/Dome_A_routing_handoff_2026-11-03.zip) | The complete package for the routing house: KiCad project, libraries, BOM, schematic, guide |
| [`handoff/Dome_A_audit_report.pdf`](handoff/Dome_A_audit_report.pdf) | Pre-fab engineering audit: verdict, requirements trace, every issue, change log |
| [`handoff/Dome_A_fit_check.pdf`](handoff/Dome_A_fit_check.pdf) | Measured fit of the board, plugs and cables in the P1 enclosure |
| [`audit/`](audit/) | The same docs as Markdown, plus `POWER_BUDGET.md`, `INTERFACE_SHEET.md`, `BRINGUP.md`, `OPEN_QUESTIONS.md` and evidence |

**Status (3 Nov 2026):** schematic and placement are done and checked, and the board fits the enclosure.
Routing is being outsourced. Before the demo:
- buy LT8491 charger chips (JLCPCB has 1 left);
- program each charger once on the bench (`audit/BRINGUP.md` §4);
- build the backup power harness (`audit/BRINGUP.md` §9).

**How the repo works:** every KiCad file under `kicad/` is generated from `design/board.yaml` and
`design/blocks/*.yaml`. Change the YAML and run `make`; never hand-edit the KiCad files. The enclosure CAD
lives in a separate project (`dome_cad`), not in this repo.

Spec: `design/prompt.md` (Rev B; original Rev A in `design/prompt.pdf`).
Current status and open questions: `design/design_review.md`.

## Pinned toolchain

- KiCad **10.0.7** (`kicad-cli version`), macOS arm64
- KiCad Python (pcbnew): Python 3.9.13 bundled in `/Applications/KiCad/KiCad.app`
- Project venv: Python 3.15.0, easyeda2kicad 1.0.1, kicad-skip 0.2.5, sexpdata 1.0.2
