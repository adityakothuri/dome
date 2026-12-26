# Dome

**An off-grid, satellite-connected wildlife monitoring station for the most remote ecosystems on Earth.**

Dome mounts on the back of a Starlink Mini dish and runs on sunlight alone. A Raspberry Pi 5 records wildlife audio
(AudioMoth) and environmental sensor data and sends it home over Starlink, from places with no power grid and no
cell signal. A custom solar charge and power board feeds LiFePO4 battery packs that clip onto the sides of the unit.

- **Presented at TEDxBoston** at MIT's Kresge Auditorium (November 2026).
- **Seven units are already deployed** in the field.
- **The final version deploys to the Amazon and the Congo Basin in mid-January 2027.**

Both halves of the hardware, the enclosure and the power board, are written as code, then rebuilt and checked
automatically after every change:

| Folder | What it is |
|---|---|
| [`dome_cad/`](dome_cad/) | The enclosure. CadQuery (Python) scripts generate every part; STEP / STL outputs, print plates and automated fit checks |
| [`dome_a_board/`](dome_a_board/) | The custom power board ("Dome A core", KiCad 10): MPPT solar charging, 15 V for the Starlink Mini, a switched 5 V supply for the Pi, battery protection. The design is written as YAML and checked against datasheets |

![Kit, exploded](dome_cad/v2/out/render/labeled/1_kit_exploded_labeled.png)

## Where things stand (25 Dec 2026)

| Milestone | Status |
|---|---|
| TEDxBoston talk and live demo, MIT Kresge Auditorium | Done, November 2026 |
| Field units | 7 deployed |
| Final design (v2 flat kit + Dome A core board) | Getting ready for the Amazon and Congo deployment, mid-January 2027 |

**The final design:**

- **Enclosure (v2 flat kit, "kitF"):** all 114 automated geometry checks pass. It is printed in UV-stable white ASA,
  and the battery packs dock onto the main box magnetically. Already printed: the Starlink adapter, the
  latch plate, the release key, and both battery packs with their lids. The main box base is sliced and next on the
  printer.
- **Power board (Dome A core):** a 363-part board with solar charging (MPPT), 15 V for the dish, switched power for
  the Pi and battery protection. It is fully routed and passes KiCad's electrical and layout checks with zero errors.
  All 131 part types are in stock at the assembler. Four independent design audits found no blockers, and the
  fabrication pack is ready to order.

Open engineering items are tracked in [`HANDOFF.md`](HANDOFF.md).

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
