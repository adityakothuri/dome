# Handoff: Dome enclosure, 22 Dec 2026

For whoever (person or agent) continues on another computer. Read this first; it says what is current. Owner: Adi.

## Set up

Branch: **`enclosure-v2-box-magnetic`** (`main` is older; it has none of the v2 work).

| System | Run once, in this folder |
|---|---|
| Windows | `powershell -ExecutionPolicy Bypass -File setup.ps1`, then open a new terminal |
| macOS / Linux | `./setup.sh` |

It installs `uv`, Python 3.12 and the pinned packages, then runs `check_setup.py`, which lists anything missing.
Install by hand: OrcaSlicer 2.4.2 (slicing), Chrome or Edge (PDF guides). Optional: Blender (renders), Autodesk Fusion, KiCad 10.
If a program is not found, set `ORCA`, `ORCA_PROFILES` or `CHROME` to its path. Windows setup verified on 23 Dec 2026 (Windows 11): `check_setup.py` all ok, the `kit.py` rebuild gives 114 of 114 checks with the same part volumes as the Mac, `plate_audit_p1s.py` 16 of 16 OK. Rebuilt STEP files differ from the Mac's only in their entity numbering.

Docs write `.venv/bin/python`; on Windows that is `.venv\Scripts\python.exe`.

## What is current

**The Dome v2 flat kit, "kitF"**: flat box A, two side packs (wings / "B packs"), Starlink adapter, latch plate, stand. All printed in white ASA on a borrowed Bambu P1S.
The TEDx kit, P1, rev10 to rev14 and v41 to v53 are history, though `dome_cad/CLAUDE.md` still opens with them.

| What | Where (under `dome_cad/`) |
|---|---|
| Plates to print | `v2/print_kitF_P1S_ASA/` |
| Build guide | `v2/refine/BUILD_GUIDE_FLAT.md` |
| Parts list; what is left to buy; TEDx list | `v2/refine/BOM_FLAT.md`; `v2/refine/BOM_FLAT_vs_TEDx.md`; `bom/BOM_TEDx.md` |
| Main script, parameters | `v2/scripts/kit.py`, `v2/layout/kit_refine.json` |
| CAD parts, check results | `v2/out/step/kitF/`, `v2/state/kitF_checks.json` |
| Decisions, history, fit report | `v2/state/DECISIONS.md`, `v2/state/PROGRESS.md`, `v2/state/FIT_VERIFY_19DEC.md` |

## Commands (from `dome_cad/`)

```
.venv/bin/python v2/scripts/kit.py --V --flat --layout=v2/pcb_inputs/state/placement/layout_V19_D89.75.json     # rebuild; add --no-render to skip pictures
DOME_KIT=kitF .venv/bin/python v2/scripts/kit_print_audit.py --stl-only      # refresh print meshes: kit.py does NOT do this
DOME_KIT=kitF .venv/bin/python v2/scripts/slice_p1s_asa.py [part ...]        # slice, writes the plates
.venv/bin/python v2/scripts/plate_audit_p1s.py                               # check the plates
```
PowerShell sets the variable separately: `$env:DOME_KIT = "kitF"`. The adapter fails the `--stl-only` export.
Stress analysis (`kit_fea.py`, `seat_fea.py`) also needs the public text-to-cad tool (github.com/earthtojake/text-to-cad, commit `1cfd73c`) in `tools/text-to-cad` with its own Python 3.14 environment, and `source tools/cad_env.sh`. The setup scripts do not install it.

## Print status

| Part | Status |
|---|---|
| Adapter, latch plate, release key (`01`, `02`, `13`) | printed (Adi, 23 Dec: "the full adapter setup") |
| A base (`03`), 16 h 31 min, 304 g | **not printed**. New plate 24 Dec: own brim, tunnel roof held up by support (the old plate bridged its 54 mm in the air), solid floor (7 bottom layers), first layer 30 mm/s. Start it on a full spool |
| Both B pack bases, both lids (`04`-`07`) | printed (Adi, 23 Dec) |
| Stand (`08`) | printed once, **to be reprinted**: one end came out rough on top (end lifted, no brim). New plate 23 Dec: logo 196 mm wide (was 120), 8 mm brim, top faces ironed at Adi's request; 6 h 46 min, 126 g, unprinted |
| Dock pods, solder jig, A lid, side covers | no report of printing |

12 plates were re-sliced on 22 Dec after rough surfaces on the printed B pack (gentler fan changes, slower bridges, denser support roofs, solid A lid). `plate_audit_p1s.py`: 16 of 16 OK then; on 24 Dec it gained a check for long bridges with no support under them, and `04`-`07` (already printed) and the side covers `11`, `12` (not printed) fail it. **Nothing has been printed with the new settings, so the better surface is unproven.** Print `09_dock_pod` (28 min) first. Old plates: `v2/out/plates_before_22dec/`.

## Open

1. **Wire tunnel leak (design miss):** the B pack's tunnel is open through the sloped end wall and the lid would not cover it. Seal it with RTV after wiring. Not fixed in CAD.
2. Check on the printed B pack: flex the split line 3 mm under the rim, and push a wire through the tunnel.
3. `BUILD_GUIDE_FLAT.md` still has the old print times and settings and the B pack lid steps, and does not mention item 1.
4. The circuit board had not been ordered as of the 20 Dec parts list.

B pack wiring: leads leave at the slotted end, through the covered tunnel, to the pocket behind the magnetic connector on the side facing A. Cups from the lid end: `+ + NTC NTC - -`. 10 A fuse on the red lead at the pack.

## Standing decisions

- Whole enclosure is printed: no machined or laser-cut aluminium. White ASA; never PETG for field units.
- Buildable at home by one person: bought parts, screws into heat-set inserts, no loose nuts, no supports a tool cannot reach.
- Keep depth behind the dish small; report any change to it.
- The Mill-Max Maxnetic connector stays (RoPD rejected). Side packs hang on shoulder screws and magnets, locked by one screw.
- Visible parts 0.16 mm layers, hidden parts 0.20. No slow "quality" slices; ironing only on the stand's logo face (Adi, 23 Dec).
- Never cut the adapter's latch arms (y -48.5 to -42).
- Model bought parts with their real bumps and flanges, from the datasheet.
- Work style: choose sensible defaults and keep going; short, plain answers; say what is untested; no repeated audit loops. Never place orders.

## Circuit board

`dome_a_board/` is the circuit board project. It was the separate repo `dome-a-pcb` (branch `overnight/2026-12-01`) and was merged in on 23 Dec 2026 with its full history; that repo is no longer worked on. Read `dome_a_board/CLAUDE.md` first. Many board scripts use the path `~/dome-a-pcb`: the setup scripts make that a link to `dome_a_board/` when nothing is there. `dome_cad/v2/pcb_inputs/` keeps the copies the enclosure build reads. The old November board is in git history before the merge.

## Not in this repo

- Dome Studio, the TEDx software (`tedx-software-showcase`): also separate.
- Python environments and the text-to-cad clone: rebuilt or fetched on the new computer.

`dome_cad/scripts/fusion/fmcp.py` swaps the Mac path inside the Fusion scripts for this computer's when it sends them.
