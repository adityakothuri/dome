# Toolchain report (checkpoint 1)

Date: 2026-10-28. Everything below was run in this session unless marked
**not checked**. Test files lived in the session scratchpad; nothing was written
to the repo except this report.

## Summary

| Tool | Status | Notes |
|---|---|---|
| kicad-cli | **Works.** 10.0.7 release build, arm64 | Meets the spec's "KiCad 9 or newer". **Pinned project version: 10.0.7.** |
| kipython + pcbnew | **Works.** Python 3.9.13, pcbnew 10.0.7 | Headless board build, zone fill, save, DSN export all ran. Harmless wxApp assert on stderr. |
| .venv Python | **Works.** Python 3.15.0 | Packages: easyeda2kicad 1.0.1, kicad-skip 0.2.5, sexpdata 1.0.2 |
| kicad-skip | **Imports.** 0.2.5 | Usable for reading and editing; see limits below |
| easyeda2kicad | **Works.** 1.0.1 | T1 fixed 2026-10-28 (venv recreated) |
| PyYAML | **Installed** in .venv: 6.0.3 | T2 fixed. kipython reads a JSON export (see T2) |
| PDF tools | **poppler 26.10.0** (Homebrew): pdftotext, pdftoppm | T3 fixed. Spec renamed to `design/prompt.pdf` |
| Java | openjdk 17.0.8 | Enough to run Freerouting |
| Freerouting | **Not installed** (not in /Applications, Homebrew or Spotlight). I'd pin a release jar under `tools/` with your OK. | Only needed if we autoroute low-speed signals (checkpoint 4) |

Paths:

- `kicad-cli` → `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` (symlink in `~/.local/bin`)
- `kipython` → `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`
- `pcbnew.py` → `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/lib/python3.9/site-packages/pcbnew.py`

## Problems found

### T1. easyeda2kicad launcher had a stale path: FIXED

**Fixed 2026-10-28:** recreated with `python3.15 -m venv --clear .venv`; the pinned packages plus PyYAML are listed in `requirements.txt`. Original finding:

`.venv` was created at `/Users/sandhyakothuri/dome-a-board/.venv` and later moved.
Every launcher script in `.venv/bin` (`easyeda2kicad`, `pip`) still has that old
path in its shebang, so `.venv/bin/easyeda2kicad` fails with "bad interpreter".
`.venv/bin/python` itself is a symlink and works.

- **Workaround (used):** `.venv/bin/python -m easyeda2kicad ...`. Checked: it
  fetched LCSC C49851 (INA226AIDGSR) and wrote symbol, footprint, and WRL + STEP
  models.
- **Proper fix (needs your OK):** recreate the venv in place:
  `python3.15 -m venv --clear .venv` and reinstall the three pinned packages.

### T2. No YAML parser in either Python: FIXED (option 1)

**Fixed 2026-10-28:** PyYAML is in `.venv`. The build converts `board.yaml` into `build/board.json` for the kipython scripts, so the KiCad bundle stays untouched. Original finding:

The spec wants `design/board.yaml` as the source of truth. Neither
`.venv/bin/python` nor `kipython` has PyYAML, and the layout generator must run in
kipython (only it has pcbnew).

Options (your call):

1. Install PyYAML in `.venv` only, and have a build step write
   `build/board.json` that the kipython scripts read (json is in the standard
   library). kipython stays untouched. **Recommended.**
2. Also `kipython -m pip install pyyaml` (pip 22.0.4 is present in kipython). This
   modifies the KiCad.app bundle; a KiCad update would wipe it.
3. Use `design/board.json` as the source of truth (the spec allows "board.yaml or
   JSON"). No installs, but JSON is harder to hand-edit and can't hold comments.

### T3. `design/prompt.md` was a PDF: FIXED

**Fixed 2026-10-28:** renamed to `design/prompt.pdf` (CLAUDE.md and README updated); poppler installed, so `pdftotext -layout` gives clean text. Original finding:

The file is a PDF printed from Chrome (`file` says "PDF document, version 1.4";
PDFKit sees 10 pages) with a `.md` extension. I extracted its text with macOS
PDFKit through `osascript -l JavaScript`. Nothing was installed. The extracted
text has broken words (e.g. "pro ject") and a few garbled spots: block 3's
"5.1 V, 5 A" and the mounting-hole list in build gate 5. I read both against the
mechanical section, which states them cleanly.

**Suggestion:** save the original Markdown as `design/prompt.md`, or rename this
file to `design/prompt.pdf` and update CLAUDE.md.

### T4. easyeda2kicad 3D models are silently dropped from STEP

easyeda2kicad points each footprint at the **.wrl** model by **absolute path**.
`kicad-cli pcb export step` then prints "Cannot use VRML models when exporting to
non-mesh formats" and leaves the part out of the STEP. In my test the STEP held
1 solid without the fix and 15 with it.

- `--subst-models` substitutes the same-named `.step` file. It fixed my test.
  **The STEP gate will always pass `--subst-models`.**
- The importer script will also rewrite model paths to
  `${KIPRJMOD}/../lib/...step` so the repo is self-contained and doesn't depend on
  absolute paths.
- The STEP gate will count solids per footprint, so a missing model fails the
  build instead of vanishing.

## kicad-cli: commands confirmed with `--help` (10.0.7)

Top level: `fp`, `jobset`, `pcb`, `sch`, `sym`, `version`.

| Build gate | Command and flags confirmed |
|---|---|
| ERC | `sch erc --format json --severity-all --exit-code-violations -o FILE` |
| DRC + parity | `pcb drc --schematic-parity --refill-zones --format json --severity-all --exit-code-violations -o FILE` |
| Schematic PDF | `sch export pdf` |
| BOM | `sch export bom --fields ... --labels ... --group-by ... --exclude-dnp` (any field, including LCSC) |
| Netlist | `sch export netlist` |
| Gerbers | `pcb export gerbers -l ... --subtract-soldermask --check-zones --board-plot-params` |
| Drill | `pcb export drill --format excellon --excellon-separate-th --generate-map --map-format pdf` |
| Pick-and-place | `pcb export pos --format csv --units mm --side front --exclude-dnp` |
| STEP | `pcb export step -f --subst-models --no-dnp --include-tracks --include-pads --include-zones` |
| Envelope check | `pcb export stl` (same model options as STEP). Output is ASCII STL, so a plain-Python bounding box works. |
| Coating mask | `pcb export pdf` / `pcb export svg` with a `User.*` layer list |
| Render | `pcb render --side top --quality high --rotate X,Y,Z -w -h` |
| Stats | `pcb export stats --format json` |
| Library checks | `sym export svg`, `fp export svg --layers ...` (checked on the easyeda2kicad output) |
| Board import | `pcb import --format auto\|pads\|altium\|eagle\|cadstar\|fabmaster\|pcad\|solidworks` |
| Jobs | `jobset run` (not needed; we use a Makefile) |

### What kicad-cli cannot do

- Draw schematics or place parts. It only checks and exports.
- **Import schematics.** `sch` has only `erc`, `export` and `upgrade`. Only
  *boards* can be imported from Eagle/Altium. An Eagle reference schematic must be
  read from its PDF, or opened in the KiCad GUI. If that's ever needed I'll stop
  and give you click steps.
- Specctra DSN export / SES import. pcbnew Python does both (below).
- Autorouting. Freerouting (Java) would do it.

## pcbnew Python: smoke test (run this session, scratchpad only)

Built a 54 x 85 mm Edge.Cuts outline with four `MountingHole_3.2mm_M3` at
(4,4) (50,4) (4,81) (50,81). Then:

1. Loaded the easyeda2kicad INA226 footprint with `FootprintLoad`.
2. Added a GND net and a F.Cu zone, and filled it with `ZONE_FILLER` (filled: true).
3. Added a 3 mm track.
4. Ran `SaveBoard` and `ExportSpecctraDSN` (returned true).

On that file:

- `kicad-cli pcb drc` gave JSON with 4 violations and 0 unconnected, as expected
  for a dummy board.
- STEP, STL and a top render (PNG) all exported.

Also present in the module: `ImportSpecctraSES`, `PCB_VIA`, `FP_3DMODEL`,
`BOARD_DESIGN_SETTINGS`.

**Conclusion:** the whole layout flow can be scripted without the GUI: outline,
holes, placement, zones, tracks, DSN out, SES in, save.

## Schematic authoring method (proposal)

**kicad-skip 0.2.5** can find, clone and edit symbols, wires and labels in an
*existing* schematic. It has no call to create a schematic from scratch, pull a
symbol from a library into `lib_symbols`, or create hierarchical sheets. (Source:
the earlier session read its module list; I only confirmed the import this
session.) Generating schematics with it would mean cloning from hand-made seed
files, which breaks "never hand-edit generated files".

**Proposal: direct S-expression writing** in `.venv` Python with sexpdata:

1. Read the design source file.
2. Copy symbol definitions from the official `.kicad_sym` libraries and
   `lib/dome.kicad_sym`.
3. Write one hierarchical sheet per block. Pins connect through short wire stubs
   with net labels.
4. Write the root sheet with sheet symbols.

Checks: `sch erc`, plus a netlist round-trip (`sch export netlist`, then compare
with the source file).

- **Can:** produce real, openable, ERC-checked hierarchical schematics.
- **Cannot:** look hand-drawn. Sheets will be "symbol plus labelled stubs", not a
  drawn signal flow.

## Official libraries (checked)

There are 223 symbol libraries and 155 footprint libraries.

| In the official libraries | **Not** in the official libraries |
|---|---|
| INA226 (Sensor_Energy) | BME688 |
| DS3231M (Timer_RTC) | LT8491 |
| SHTC3 (Sensor_Humidity) | LM74610 |
| BME680 (Sensor); same LGA-8 family as BME688, pinout not yet compared | LM74800 |
| LM74700, LTC4359 (Power_Management) | LM5177, LT8390, TPS55289 |
| LM5176 (Regulator_Switching) | TPS25750 |
| STM32G031K*, STM32G071* (MCU_ST_STM32G0) | LM61495, LMR33650 |
| RP2040, RP2350 (MCU_RaspberryPi) | |

The parts not in the official libraries come from easyeda2kicad (then audited:
pins, pads, 3D alignment) or get drawn into `lib/`.

## Things that need the GUI

None so far. The one known gap is reading an Eagle/Altium *schematic* from a
reference design (see "What kicad-cli cannot do").
