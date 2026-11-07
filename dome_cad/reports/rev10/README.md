# Dome P1 rev10: start here

Rev10 drops the custom PCB. Off-the-shelf modules replace it, wired with jumpers and lever connectors, inside the unchanged rev9 shell.

| Deliverable | File |
|---|---|
| 1. Calculation report (plain English) | `CALCULATIONS.md` (numbers: `calc_tables.md`, `calc_numbers.json`) |
| 2. Layout, single source of truth | `rev10/layout.json` |
| 3. CadQuery build from the layout | `scripts/build_rev10_cq.py` (loader `scripts/rev10_layout.py`, bought parts `scripts/rev10_parts.py`) |
| 4. Full assembly + one STEP per part | `step/rev10/Dome_P1_rev10_full_assembly.step` (on the stand, ground Z 0, same pose as rev9), `step/rev10/dome_p1r10_assembly.step` (dish frame), `step/rev10/dome_p1r10_<part>.step` |
| 5. STL print set | `stl/print/rev10/` and `print_list_rev10.md` |
| 6. Drawings | `img/01_plan_interior.png`, `02_section_adapter.png`, `03_exploded.png`, `04_section_thermal.png`, `05_wiring.png`, `06_overlay_rev9.png` |
| 7. Validation report | `VALIDATION.md` (checks: `validation_checks.md`, every pair: `clearances_rev10.md`) |
| 8. Bill of materials | `bom/Dome_P1_BOM.pdf` (authoritative, rev11) |
| Rev9 audit (step 1) | `rev9_input_audit.md` |
| Datasheet research with sources | `components_research.md` |
| What changed per part | `CAD_CHANGES.md` |

To rebuild everything, run these in order:

```
.venv/bin/python scripts/audit_rev9_input.py <rev9 STEP>
.venv/bin/python scripts/build_rev10_cq.py      # about 1 min
.venv/bin/python scripts/audit_rev10.py         # about 3 min
.venv/bin/python scripts/calc_rev10.py
.venv/bin/python scripts/assemble_rev10.py
.venv/bin/python scripts/draw_rev10.py
```
