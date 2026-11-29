# RISKS (open risks, severity, owner)

| ID | Severity | Risk | Safest assumption taken (ASSUMED) | Owner | Status |
|---|---|---|---|---|---|
| R-001 | HIGH | PCB envelope not available yet. The CAD session (dome-cad-c1) is building a new rounded-box Dome A and promises `dome_cad/v2/pcb_envelope/` by Dec 1 (D-007). Gate 1 is Dec 2, so the floorplan has one day. | Draft the floorplan as a rectangle of about 70 x 100 mm now and refit when the envelope lands. | CAD session | OPEN |
| R-002 | MEDIUM | Panel is "two 100 W 12 V-class in series" with an approved 46 V Voc limit (D-004), but no exact model number or temperature coefficient is recorded, so cold Voc is calculated from a typical coefficient. | Keep PV parts >= 100 V as already approved; use a conservative coefficient in the calc. | Agent | OPEN |
| R-003 | MEDIUM | Copper cannot add hierarchical sheet pins, but section 18.1 wants sheet pins named like their nets. | Use hierarchical sheets with global labels for inter-sheet nets, and add sheet pins with a small script if the human reviewer wants them. Ask at Gate 1. | Agent | OPEN |
| R-004 | LOW | Section 17 (boss's X post) is empty. | Sections 0 to 12 win on any conflict anyway. | Adi | OPEN |
| R-005 | HIGH | Schedule: Phases 0 and 1 are due Nov 30, Gate 1 Dec 2. Phase 0 finished Nov 28; Phase 1 datasheets in progress the same day. | On track. Flag at once on any slip. | Agent | OPEN |
| R-007 | MEDIUM | pdftotext loses min/typ/max column position on single-value rows (critic C-01..C-03). bq25756 (p.9 to 14) and lm5123-q1 (p.9 to 11) electrical tables have not had a rendered-page column check. | Before any calc uses a bq25756 or lm5123 limit as a min or max, check that row on the rendered page. The charger calc's constants (VFB, KICHG, KILIM, VREF_ACUV/ACOV) are three-column rows, so position is unambiguous. | Agent | OPEN |
