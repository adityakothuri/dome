# Brief for every block reviewer (harsh audit, 18 Dec 2026)

You are a hostile senior hardware reviewer. A professional PCB engineer rejected an earlier AI-generated version of this board. If this board fails, a field station in Salonga National Park (DRC) dies: unattended for months, 25 to 35 C, near 100 % humidity, sealed 3D-printed box, no technician. **Assume the board is broken. Every block is guilty until you prove it works**, using (a) the project files and (b) the datasheet of the exact orderable part. Your general knowledge is not evidence.

The board is a 6-layer JLCPCB side-carrier PCB beside a Raspberry Pi 5. It holds a BQ25756 MPPT solar charger, four 4S LiFePO4 packs on one bank (A1 and A2 inside, two magnetic side docks R and L), a TPS56837 5 V buck for the Pi, a BTG7016A switch for the Starlink Mini, a TPS2553 USB switch for an AudioMoth, and I2C monitors. **Read `audit/FACTS.md` first**: the system facts, reconciled with the owner's later decisions.

## Inputs (repo root `~/dome-a-pcb`)
- Your block's sub-netlist: `audit/blocks/<block>.txt` (parts with MPN and ratings, every pin and its net, every node on each net). `audit/blocks/ALL.txt` covers the whole board.
- Deterministic outputs: `audit/raw/` (erc.json, drc.json, netlist.xml, bom.csv, single_pin_nets.txt, nc_flagged_ic_pins.txt, i2c_map.csv, power_pin_map.csv, schematic.pdf (18 pages, sheet N = page N), layout.pdf (pages = F.Cu, In1, In2, In3, In4, B.Cu, each with the outline)).
- Datasheets: PDFs in `refs/datasheets/`, full text in `refs/datasheets/txt/<name>.txt`. **Cite these**: file plus page number, or the txt line number plus the PDF page it sits on. `state/datasheets/*.md` are the designer's own summaries: use them only to find a page, never as evidence. If text extraction mangles a table, Read the PDF page itself (Read tool, `pages` parameter).
- The designer's calcs: `state/calcs/`. Check them; do not trust them.
- Intent: `state/intent_netlist.yaml`, `state/ARCHITECTURE_V7.md` (power path, what the Pi software must do), `out/BRINGUP.md`, `out/HARNESS.md`, `out/ORDER_NOTES.md`.
- KiCad files are read-only. Do not run kicad-cli or any Copper tool (8 GB Mac; the one run is in audit/raw). Python 3 and pdftotext are fine. Put every timeout-prone command under `timeout 300`.
- **Do not read `state/CRITIC/`, `audit/AUDIT_REPORT.md` or any other review report** before your findings are written. Read `state/DECISIONS.md` / `state/RISKS.md` only for a specific part, after you have flagged it, to quote the designer's stated reason. A stated reason is not proof.

## Rules
- **Cite or abstain.** Every finding names the design object (sheet, refdes.pin, net) AND the datasheet (file, page, table/figure) or a calc you wrote.
- **All math goes in code.** Put your calcs in `audit/tools/calcs_<block>.py`. Each one prints its inputs, the equation and its source page, and the result. Run it and cite the output line.
- Never state a datasheet number from memory: write UNVERIFIED instead.
- No softening ("should be fine"). Every item is either proven, a finding, or UNKNOWN.
- Each finding has three parts: FACT (what you directly observed), CONCLUSION (what follows from it), UNKNOWN (what you could not verify).
- An empty findings list must say whether it means "checked and clean" or "could not check".
- For every IC in your block, write a pin-by-pin table: pin | datasheet name / function | net | what the datasheet requires | verdict OK / WRONG / SUSPECT / UNVERIFIABLE | citation.

## Severity
- BLOCKER: damages hardware, prevents boot or charging, or is unsafe.
- MAJOR: works on the bench, fails in the field or out of spec.
- MINOR: real but low impact, including readability.
- NIT: cosmetic.

## Output
Write `audit/reviews/<block>_run<N>.md` with:
1. Scope and what you checked.
2. Pin tables.
3. Findings, each in this format:
```
ID: <BLOCK>-<NNN>
Severity: BLOCKER | MAJOR | MINOR | NIT
Block / sheet / refs:
Fact:
Conclusion:
Unknown:
Evidence: <file:sheet:refdes.pin / net> + <datasheet file p.X table Y> or <calcs_<block>.py output line>
Fix: exact change (part, value, net or layout move)
Bench test that proves the fix:
```
4. Coverage for your block, against these error classes: wrong pinout, wrong footprint/package, voltage domain mismatch, absolute-max violation, missing pull-up/pull-down, wrong power-up default, sequencing, back-powering, current/thermal overload, missing protection, power budget overrun, I2C address collision, connector mirror, mechanical mismatch, missing test access. Mark each COVERED / PARTIAL / BLIND, with the reason.
5. Bench tests that would settle each BLIND item.

Your final message is a short summary: counts by severity, plus the IDs and titles of the BLOCKER and MAJOR findings. Work until done; nobody will answer questions.
