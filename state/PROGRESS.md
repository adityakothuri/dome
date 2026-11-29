# PROGRESS (append-only)

## Iteration 1  (2026-11-28)
Target: Phase 0 setup (section 5, Phase 0; section 11 first actions 1 to 4)
Changed:
- New repo `~/dome-a-pcb` (git, branch main). Folder layout per section 3.
- Copper KiCad MCP 1.1.1 installed (`copper@copper`, user scope). `copper doctor`: ready. KiCad 10.0.7.
- `scripts/copper_call.py`: talks to the Copper server over stdio, because the plugin was installed after this Claude Code session started and its tools were not loaded.
- `state/TOOLS.md` + `state/tools_raw.json`: 31 tools discovered, quirks recorded (tool names differ from the mega prompt; Copper cannot add hierarchical sheet pins).
- `state/SPEC.md`: frozen copy of section 1.
- `state/requirements.json`: 172 requirements (82 seeds from section 9 verbatim + 90 expansion), all failing. `scripts/seed_requirements.py`, `scripts/req_summary.py`.
- KiCad project `kicad/dome-a-core/` created with `project_create(template='jlc-4layer', fab='jlcpcb')`. KiCad check: 0 ERC, 1 DRC (`invalid_outline`: expected, there is no outline yet).
- `CLAUDE.md` for this repo, `.gitignore`.
Evidence: `state/tools_raw.json`, `state/requirements.json`, `kicad/dome-a-core/*`
Critic: not required: setup only, no design content
Requirements: 0/172  (CRITICAL open: 38, HIGH open: 102)
Next: Phase 1, BQ25756 datasheet file first (highest-risk block), then every other IC; LCSC stock check.
