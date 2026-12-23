# Final pre-order audit, 12 Dec 2026: shared brief for every auditor

The Dome A core board goes to JLCPCB (fab plus PCBA) once. There is no second spin. Your job is to find anything that would stop the board from working, from being fabricated, or from being assembled. You have no stake in the design. Assume errors exist and hunt for them.

## Artifacts (all under ~/dome-a-pcb)
- Board: kicad/dome-a-core/dome-a-core.kicad_pcb. It is S-expression text: 6 layers, 1.6 mm thick, 2 oz outer copper.
- Project files: dome-a-core.kicad_pro and dome-a-core.kicad_dru.
- Schematic: kicad/dome-a-core/*.kicad_sch (18 sheets).
- Netlist export: out/audit/netlist.xml.
- Libraries: kicad/dome-a-core/libs/ (symbols and footprints).
- Design intent:
  - state/intent_netlist.yaml (intended connectivity, the source of truth);
  - state/SPEC.md and state/requirements.json;
  - state/calcs/ (calculations).
- Datasheets:
  - notes in state/datasheets/*.md;
  - PDFs in refs/datasheets/*.pdf (read them with the Read tool, using pages=).
- Fab pack:
  - out/fab/dome-a-core_gerbers_jlc.zip, already unpacked in out/audit/gerbers/;
  - out/fab/BOM_JLC.csv, out/fab/CPL_JLC.csv, out/fab/pos.csv, out/fab/bom_raw.csv;
  - out/ORDER_NOTES.md.
- Final check outputs, in out/final/:
  - drc_final.json: 0 errors, 179 warnings;
  - erc_final.json;
  - gate_final.txt;
  - d099_power_paths.txt.
- Enclosure: ~/dome/dome_cad/v2/pcb_envelope/board_envelope_v6.json, height_limits.json, openings.json, bosses.json.
- Recorded rule exceptions and decisions: state/DECISIONS.md. Judge each exception on its merits; a recorded exception is not automatically right.
- Placement intent: state/placement_plan.json and state/floorplan.md.

## Rules for you
- **Read-only on the design.** Never modify anything under kicad/, state/ (except your report), or out/fab/.
- **8 GB Mac.**
  - Do NOT run `kicad-cli pcb drc`, zone refills, Freerouting, or anything heavy.
  - Parse the .kicad_pcb text with python3. `kipython` (KiCad's Python, which can `import pcbnew`) is allowed for read-only geometry queries; load the board once per script and exit.
  - Do not start more than one kipython process at a time.
- **Evidence.**
  - Every finding needs: the ref/pin/net, coordinates or file:line, the datasheet page or calculation, and what fails in practice.
  - Never quote a pin number or rating from memory. Check it in the PDF.
  - If you cannot confirm something, mark it UNVERIFIED rather than asserting it.
- **Severity.**
  - BLOCKER: the board will not work, cannot be built, or will be damaged or damage something.
  - MAJOR: likely to cause a failure or a costly rework.
  - MINOR: worth fixing if cheap.
  - Skip rare-event margins such as lightning or surge levels. Skip cosmetic issues and style opinions.
- **Do not re-litigate** architecture choices that are recorded in SPEC.md, unless they are electrically wrong.
- **Report.**
  - Write your full report to state/CRITIC/2026-12-12_final_<your-domain>.md, including a checklist of every item you checked and its result (PASS / FAIL / UNVERIFIED), so that coverage is visible.
  - Your final reply is ONLY: the BLOCKER and MAJOR findings (ref, problem, evidence, suggested fix), plus a one-line count of the items checked.
