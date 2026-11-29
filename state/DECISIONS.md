# DECISIONS

Every choice that deviates from SPEC, every part swap, every human gate sign-off.
Status values: PROPOSED (waiting for Adi), APPROVED (who, date), REJECTED.

## D-001  Repo location: `~/dome-a-pcb`, separate from `~/dome`
Status: DONE 2026-11-28 (reversible; say if you want it moved)
The mega prompt asks for an empty git repo. `~/dome/dome_a_board` holds the older Rev B design (different charger, Witty Pi kept), so the new board starts clean here. The old folder is untouched.

## D-002  Requirement categories extended
Status: DONE 2026-11-28
The schema in section 3 lists nine categories. The seed list in section 9 also has reliability, showcase, readability, placement, audit and schedule items, so those six categories (plus documentation) were added. No requirement text was changed: the 82 seeds are verbatim.

## D-003  Copper tools reached through a script in this session
Status: DONE 2026-11-28
See `state/TOOLS.md`. Same server, same tools; only the transport differs. A session started after the install uses the tools natively.

## HUMAN GATE 1  (target Dec 2)
Status: NOT REACHED
## HUMAN GATE 2  (target Dec 5)
Status: NOT REACHED
## HUMAN GATE 3  (target Dec 8)
Status: NOT REACHED
