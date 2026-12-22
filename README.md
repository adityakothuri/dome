# Dome

> **Continuing the work? Start at [`HANDOFF.md`](HANDOFF.md)** (22 Dec 2026). The rest of this page describes the November prototype.

A solar-powered wildlife station that mounts on the back of a Starlink Mini dish. It has a Raspberry Pi 5 with
an SSD and an AudioMoth, environmental sensors, three LiFePO4 battery packs and a custom power board. The
prototype (Dome P1) is being built for a TEDx demo around 23 Nov 2026.

This repo has two projects:

| Folder | What it is |
|---|---|
| [`dome_a_board/`](dome_a_board/) | The custom power board, KiCad 10:<br>- MPPT solar charging;<br>- 15 V for the Starlink Mini;<br>- a switched supply for the Pi (Witty Pi 5);<br>- battery protection.<br>The KiCad files are generated from YAML. Full git history is kept |
| [`dome_cad/`](dome_cad/) | The enclosure CAD, CadQuery scripts and STEP/STL outputs:<br>- Dome A, the main unit on the dish, holding the board, the Pi and one battery;<br>- the two slide-on battery packs;<br>- the stand |

## Start here

| Read this | What it is |
|---|---|
| [`dome_a_board/handoff/Dome_A_project_summary.pdf`](dome_a_board/handoff/Dome_A_project_summary.pdf) | **Plain-language summary of the board:** what it does, where it stands, timeline, cost, limits |
| [`dome_a_board/handoff/ROUTING_GUIDE.pdf`](dome_a_board/handoff/ROUTING_GUIDE.pdf) | The routing guide for whoever lays out the copper |
| [`dome_a_board/handoff/Dome_A_routing_handoff_2026-11-03.zip`](dome_a_board/handoff/Dome_A_routing_handoff_2026-11-03.zip) | The complete package for the routing house |
| [`dome_a_board/handoff/Dome_A_audit_report.pdf`](dome_a_board/handoff/Dome_A_audit_report.pdf) | Pre-fabrication engineering audit of the board |
| [`dome_a_board/handoff/Dome_A_fit_check.pdf`](dome_a_board/handoff/Dome_A_fit_check.pdf) | Measured fit of the board, plugs and cables in the P1 enclosure |
| [`dome_cad/reports/Dome_P1_prototype.pdf`](dome_cad/reports/Dome_P1_prototype.pdf) | **Enclosure build guide (7 pages, P1 rev 9).** Status, how it works, kickstand and ports, print list, BOM with lead times, assembly, electrical rules, what is verified, first tests, demo-day card, schedule |
| [`print/P1_rev9/`](print/P1_rev9/) | **Print set.** STLs already oriented on the bed, print list, print order, and the full assembly as one STEP (`dome_p1_full_assembly_on_stand.step`) |
| [`dome_cad/reports/p1_audit/`](dome_cad/reports/p1_audit/) | Enclosure audit, interface sheet, build hand-off, backup power plan |

## Status (3 Nov 2026)

- **Board:** the schematic and placement are done and checked, and the board fits the enclosure. Copper routing is being outsourced.
- **Enclosure:** P1 rev 9 is designed and audited: 228 automated checks pass, nothing tested physically yet. Rev 9 raised the rear ports so plugs and cables clear the table on the stand.
  - Ready for prototype prints. Print the dish adapter first and test it on a real Mini.
  - Print the kickstand panel and hinge bar only after measuring the real Southco E6-10-220-50 hinges.
- **Before the demo:**
  - buy LT8491 charger chips (JLCPCB has 1 left);
  - program each charger once on the bench;
  - build the backup power harness.

  Details are in `dome_a_board/audit/BRINGUP.md`.

## Working in this repo

- **Board:** change `dome_a_board/design/*.yaml` and run `make` in `dome_a_board/`. Never hand-edit the generated KiCad files. See `dome_a_board/CLAUDE.md` and `dome_a_board/README.md`.
- **CAD:** run the scripts with `dome_cad/.venv/bin/python` (Python 3.12, CadQuery 2.8). The pipeline is in `dome_cad/CLAUDE.md`. The `.venv` folders are not in git; recreate them locally.
- `dome_cad/references/Starlink_G4_Mini_Dish.stp` is Starlink's published dish model, kept for the interface checks. Keep this repo private.
