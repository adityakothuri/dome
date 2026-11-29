# RISKS (open risks, severity, owner)

| ID | Severity | Risk | Safest assumption taken (ASSUMED) | Owner | Status |
|---|---|---|---|---|---|
| R-001 | CRITICAL | `refs/pcb_envelope/` does not exist. Board outline, connector edges, height limits and the floorplan all depend on it (Appendix A must be run through the CAD agent). Gate 1 on Dec 2 needs the floorplan. | None possible for the outline. Electrical work (Phases 1, 2 minus floorplan) goes ahead. | Adi | OPEN |
| R-002 | HIGH | Solar panel values are assumed (2 x 100 W, Vmp 36 V, Voc 44 V string). Cold Voc, TVS, ACOV, FET ratings and the always-on supply's solar leg all hang on the real datasheet. | Design for a 50 V cold Voc working figure until the real panel is known; keep every PV-side part at or above 80 V rating. | Adi | OPEN |
| R-003 | MEDIUM | Copper cannot add hierarchical sheet pins, but section 18.1 wants sheet pins named like their nets. | Use hierarchical sheets with global labels for inter-sheet nets, and add sheet pins with a small script if the human reviewer wants them. Ask at Gate 1. | Agent | OPEN |
| R-004 | LOW | Section 17 (boss's X post) is empty. | Sections 0 to 12 win on any conflict anyway. | Adi | OPEN |
| R-005 | HIGH | Schedule: Phases 0 and 1 are due Nov 30, Gate 1 Dec 2. Phase 0 finished Nov 28. Gate 1 cannot be complete without R-001 (envelope) and the Gate 1 decisions (panel model, B-port count, side connector, QR URL). | Prepare everything else; flag at once if the envelope is not in by Nov 30. | Adi | OPEN |
| R-006 | HIGH | No qualified human hardware engineer is named yet for Gates 2 and 3 (section 20.8). The design cannot be ordered without that sign-off. | None. | Adi | OPEN |
