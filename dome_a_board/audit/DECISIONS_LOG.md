# Audit decisions log (judgment calls made without the owner)

| # | Decision | Reason |
|---|---|---|
| A-01 | The audited design is `~/dome-a-pcb/kicad/dome-a-core` (branch overnight/2026-12-01, HEAD e4f14ca, board file unmodified vs HEAD). Audit files go in `~/dome-a-pcb/audit/`. | `dome_a_board/CLAUDE.md` names the mega prompt as ground truth; that board lives in ~/dome-a-pcb. `dome_a_board/audit/` holds the Nov 3 audit of the older LT8491 Rev B board, so it is left untouched. |
| A-02 | No git commit. | The audit prompt's rule 8 (write only in audit/, do not commit to shared branches) is stricter than the repo's commit-every-iteration rule; the stricter rule wins for a read-only audit. |
| A-03 | The "system facts" of the audit prompt are reconciled against the repo in `audit/FACTS.md`. Where they conflict, the owner's later recorded decision is used, and the conflict is listed under Open questions. | The audit prompt says a conflict is a finding; the repo records the owner's later decisions (D-018, D-021, D-022, D-045 ...). Designing the review around facts the owner withdrew would produce false findings. |
| A-04 | Datasheet grounding: reviewers cite the datasheet PDF, or its full-text extract in `refs/datasheets/txt/`, directly (page or line). The repo's own summaries in `state/datasheets/*.md` count only as leads. So there is no separate extraction step and no Extraction Critic pass. | Full-text extracts of all 223 PDFs already exist. Citing the source text directly removes the extraction-error risk that the Extraction Critic exists to catch. If a table is mangled, the reviewer reads the PDF page as an image. |
| A-05 | Reviewer runs: 2 independent runs for the three highest-risk blocks (BQ25756 charger, battery / pack / dock ports, PV entry), 1 run for the others, instead of 3 runs per block. One critic. Round 2 runs reviewers only on the critic's new leads. At most 3 rounds. | The owner's standing feedback (memory, 9 to 10 Dec): recursive audit loops burned about 12 M tokens for little gain. The board has had about 10 independent audits since 10 Dec (state/CRITIC). Single-run findings are checked against the evidence by me before they are kept, as the prompt's merge rule requires. Logged so the owner can see the deviation. |
| A-06 | Reviewers do not run kicad-cli or Copper. They use `audit/raw/` (one ERC / DRC / netlist run, 18 Dec) and the per-block sub-netlists in `audit/blocks/`. | This Mac has 8 GB of RAM: one heavy KiCad job at a time. One deterministic run is the evidence base for everyone. |
| A-07 | Reviewers do not read `state/CRITIC/` or earlier audit reports before writing their findings. | Independence: an earlier verdict would anchor them. After merging, I compare each finding with RISKS.md and DECISIONS.md, so findings the owner already accepted are marked ACCEPTED-BY-OWNER rather than dropped. |
| A-08 | Severity of findings the owner has already accepted in DECISIONS.md is kept as the reviewer rated it (not softened), with the decision ID quoted. | The audit prompt forbids softening. The owner's acceptance is a fact to report, not a reason to lower severity. |
| A-09 | FACTS F2 corrected at 03:20: the wing pack is BatterySpace product 266 (16 A PCM, 6.6 A max charge), not PR-CU-R567 7 A. | Both B3 reviewers found the newer record (state/datasheets/batteryspace_266.md, D-082). Findings that used 7 A wing protection are re-checked at merge. |

## A-10 (04:55): critic round 1 verdicts adopted
The critic's verdicts on severity are adopted as the merged severities. Changes:
- SL-001 goes from BLOCKER to MAJOR. Out of spec, but it damages nothing and blocks neither boot nor charging.
- CHG-002, PI-001, USB-001, LAY-001 and SCH-001 go to MINOR, each for the critic's cited reason.
- SL-005 is REJECTED: out/PI_SOFTWARE.md l.11 and l.19 already set the halt rules.
- BAT-001 is split: BLOCKER for the field-mated docks P1/P2, MAJOR for the shop-wired A1/A2 packs.
- New findings CRIT-001 (MAJOR) and CRIT-002 to CRIT-004 (MINOR) are kept.
Reason: the critic re-opened every cited source, and its corrections carry their own citations. This is the conservative choice, because it keeps both BLOCKERs that have physical damage or safety mechanisms.

## A-11 (04:55): round 2 scope
- Round 2 runs two reviewers on the critic's 12 leads:
  - R2_electrical: leads 1, 4, 5, 6, 7, 9 and 10.
  - R2_mech_doc: leads 2, 11 and 12, plus fab pack currency and lid thermal blocks.
- Leads 3 (LF-H PCM datasheet) and 8 (dish lead resistance) cannot be settled from files. They are marked UNKNOWN and listed in the open questions and human checks.
- Round 3 is a short critic pass on the round-2 findings only. Per A-05, there is no round 4.

## A-12 (06:10): stop after round 3
- Round 3 (`audit/critic/2026-12-18_round3.md`) found no new BLOCKER or MAJOR root cause. R2E-001 and R2E-002 join PV-001, R2E-003 joins I2C-001, and R2M-001 joins BAT-002. R2M-004 goes to MINOR.
- A-05 caps the audit at 3 rounds, so the loop stops here, with one clean round instead of the prompt's two.
- PATCHES P-01 was rewritten per CRIT3-001. The only single copper fix that opens all three PV-fed branches is a disconnect on PV- at J201.1.

## A-13 (19 Dec 2026, owner): BAT-001 accepted
Adi: "the reversed wing will never happen." BAT-001 (reversed wing at a dock damages its LM74800) is owner-accepted, so it no longer blocks. Do not reverse-polarity test on the bench. PV-001 is the only open blocker, and it matters for the field, not the bench.
