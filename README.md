# Dome

A solar-powered wildlife monitoring station that mounts on the back of a Starlink Mini dish. A Raspberry Pi 5 with
an SSD records audio (AudioMoth) and environmental sensor data and sends it over Starlink. Power comes from a solar
panel through a custom charge and power board into LiFePO4 battery packs.

The repo holds the two halves of the hardware, both designed in code:

| Folder | What it is |
|---|---|
| [`dome_cad/`](dome_cad/) | The enclosure. CadQuery (Python) scripts generate every part; STEP / STL outputs, print plates and automated fit checks |
| [`dome_a_board/`](dome_a_board/) | The custom power board ("Dome A core", KiCad 10): MPPT solar charging, 15 V for the Starlink Mini, a switched 5 V supply for the Pi, battery protection. The design is written as YAML and checked against datasheets |

![Kit, exploded](dome_cad/v2/out/render/labeled/1_kit_exploded_labeled.png)

## Where things stand (25 Dec 2026)

- **Enclosure (v2 flat kit, "kitF"):** designed and checked (114 of 114 automated geometry checks pass). Printed in
  white ASA: Starlink adapter, latch plate, release key, both side battery packs and lids. The main box base is
  sliced and next to print. Open items are listed in [`HANDOFF.md`](HANDOFF.md).
- **Power board:** schematic, placement and routing are done: KiCad ERC / DRC clean, schematic and board match,
  every one of the 131 parts in stock at the assembler. Four independent design audits passed with no blockers.
  The fabrication pack is ready to order; the board has not yet been built or powered up.

## Start here

| To see | Open |
|---|---|
| Pictures of the design | [`dome_cad/v2/out/render/labeled/`](dome_cad/v2/out/render/labeled/) (labeled kit, battery modules, board), [`renders/`](renders/) (earlier TEDx prototype, incl. a short film) |
| The board, in one document | [`dome_a_board/out/handoff_2026-12-22/SPEC_SHEET.pdf`](dome_a_board/out/handoff_2026-12-22/SPEC_SHEET.pdf) and [`dome-a-core_schematic.pdf`](dome_a_board/out/handoff_2026-12-22/dome-a-core_schematic.pdf) |
| How the enclosure is built | [`dome_cad/v2/refine/BUILD_GUIDE_FLAT.md`](dome_cad/v2/refine/BUILD_GUIDE_FLAT.md) |
| Parts list and cost | [`dome_cad/v2/refine/BOM_FLAT.md`](dome_cad/v2/refine/BOM_FLAT.md) (whole kit, board included) |
| Why it is designed this way | [`dome_cad/v2/state/DECISIONS.md`](dome_cad/v2/state/DECISIONS.md) (enclosure), [`dome_a_board/state/DECISIONS.md`](dome_a_board/state/DECISIONS.md) (board) |
| Verification evidence | [`dome_cad/v2/state/kitF_checks.json`](dome_cad/v2/state/kitF_checks.json), [`dome_cad/v2/state/FIT_VERIFY_19DEC.md`](dome_cad/v2/state/FIT_VERIFY_19DEC.md), [`dome_a_board/state/CRITIC/`](dome_a_board/state/CRITIC/) (board audits) |
| Bring-up, field service, Pi software plan | [`dome_a_board/out/BRINGUP.md`](dome_a_board/out/BRINGUP.md), [`FIELD_SERVICE.md`](dome_a_board/out/FIELD_SERVICE.md), [`PI_SOFTWARE.md`](dome_a_board/out/PI_SOFTWARE.md) |
| Status and how to continue the work | [`HANDOFF.md`](HANDOFF.md) |

## Files you can open directly

| What | Where | Opens in |
|---|---|---|
| Enclosure parts (CAD) | [`dome_cad/v2/out/step/kitF/`](dome_cad/v2/out/step/kitF/) | Any CAD tool (Fusion, Onshape, FreeCAD) |
| Ready-to-print plates | [`dome_cad/v2/print_kitF_P1S_ASA/`](dome_cad/v2/print_kitF_P1S_ASA/) | Bambu Studio / OrcaSlicer (Bambu P1S, ASA) |
| Board KiCad project | [`dome_a_board/out/handoff_2026-12-22/dome-a-core_kicad.zip`](dome_a_board/out/handoff_2026-12-22/) | KiCad 10 |
| Board fabrication pack (Gerbers, BOM, placement) | [`dome_a_board/out/handoff_2026-12-22/fab/`](dome_a_board/out/handoff_2026-12-22/fab/) | JLCPCB |
| 3D model (TEDx prototype) | [`renders/dome.glb`](renders/dome.glb) | Any glTF viewer |

## Repository layout

```
dome/
├── README.md            this page
├── HANDOFF.md           current status, setup, open items
├── setup.ps1, setup.sh  one-time setup (Python env and tools), then check_setup.py
├── renders/             renders and film of the earlier TEDx prototype
├── print/P1_rev9/       print set of the earlier P1 prototype
├── dome_cad/            enclosure
│   ├── v2/              ← current design (flat kit "kitF")
│   │   ├── scripts/     kit.py builds every part; audits, slicing, stress analysis
│   │   ├── layout/      design parameters
│   │   ├── out/         STEP, STL, renders
│   │   ├── print_kitF_P1S_ASA/  sliced plates
│   │   ├── refine/      build guide, parts list
│   │   └── state/       decisions, progress log, check results
│   ├── bom/, reports/, step/, stl/, rev10–rev14/, tedx/, print_*  earlier designs (history)
│   └── references/      reference models used for interface checks
└── dome_a_board/        power board
    ├── design/          the design brief the board is checked against
    ├── kicad/           the KiCad project
    ├── scripts/         generators and checks
    ├── state/           requirements, decisions, risks, progress log, audits
    ├── refs/datasheets/ every datasheet a value was taken from
    └── out/             fabrication pack, hand-off pack, bring-up and service docs
```

## How it was made

Both halves are generated and checked by scripts rather than drawn by hand, so every change is rebuilt and
re-verified: the enclosure from CadQuery with geometric fit checks against the board, the batteries and the dish; the
board from a written specification with KiCad ERC / DRC, datasheet-sourced values and independent review rounds. The
progress logs (`state/PROGRESS.md` in each project) record every session and its evidence.

## Rebuilding

See [`HANDOFF.md`](HANDOFF.md) for setup on Windows, macOS or Linux and the exact commands. In short, from `dome_cad/`:

```
.venv/bin/python v2/scripts/kit.py --V --flat --layout=v2/pcb_inputs/state/placement/layout_V19_D89.75.json
```

`dome_cad/references/Starlink_G4_Mini_Dish.stp` is Starlink's published model of the dish, used only for the
interface checks.
