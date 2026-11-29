# RISKS (open risks, severity, owner)

| ID | Severity | Risk | Safest assumption taken (ASSUMED) | Owner | Status |
|---|---|---|---|---|---|
| R-001 | HIGH | No CAD exists for the mega prompt's Dome A shell, so there is no real `refs/pcb_envelope/` (checked the old repo, see D-005). | Derive a first envelope by script from the dish, Pi-stack and battery numbers in `~/dome/dome_cad` for the Gate 1 floorplan; do not freeze the outline until the CAD agent's envelope exists. | Agent, then CAD agent | OPEN |
| R-002 | MEDIUM | Panel is "two 100 W 12 V-class in series" with an approved 46 V Voc limit (D-004), but no exact model number or temperature coefficient is recorded, so cold Voc is calculated from a typical coefficient. | Keep PV parts >= 100 V as already approved; use a conservative coefficient in the calc. | Agent | OPEN |
| R-003 | MEDIUM | Copper cannot add hierarchical sheet pins, but section 18.1 wants sheet pins named like their nets. | Use hierarchical sheets with global labels for inter-sheet nets, and add sheet pins with a small script if the human reviewer wants them. Ask at Gate 1. | Agent | OPEN |
| R-004 | LOW | Section 17 (boss's X post) is empty. | Sections 0 to 12 win on any conflict anyway. | Adi | OPEN |
| R-005 | HIGH | Schedule: Phases 0 and 1 are due Nov 30, Gate 1 Dec 2. Phase 0 finished Nov 28; Phase 1 datasheets in progress the same day. | On track. Flag at once on any slip. | Agent | OPEN |
