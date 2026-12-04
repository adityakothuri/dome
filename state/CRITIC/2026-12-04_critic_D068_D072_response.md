# Response to the review of D-068 to D-072 (`2026-12-04_critic_D068_D072.md`), 4 Dec 2026

Author: the design agent (not independent). Decisions D-073 to D-078 in `state/DECISIONS.md`. Placement delta `state/placement/NEW_PARTS_D073.md`.
Checks: `overnight/checks/intent_check_d073.txt` (PASS, 435 parts, 199 nets), `intent_rules_d073.txt` (33 findings, 33 tagged with their proposed PLAN
exception, none signed), `seed_faults_d073.txt`.

| ID | Sev | What was done | Evidence | Open |
|---|---|---|---|---|
| H1 | HIGH | Owner (4 Dec): "capacitor is not going to crack on the board", no added parts. Zero-cost fix: the EVM RC (R137 / C134, not in the datasheet figure) is no longer fitted; its footprints sit behind R181 for an EVM-bench option. The pin net is pin 9, R181, TP118. The no-firmware R4 row shorts every fitted capacitor on the network one at a time. | D-073; seed CR1 (RC fitted back on the pin) | EVM bench: charge-current regulation without the RC |
| M1 | MED | 1 M gate resistors R183 to R187 on every upper FET (Q110 to Q114). Any single drain-gate short: 2.33 A max with no Pi (was 5.70 A; 6.16 A into A2). The R4 scan shorts every FET drain-source and drain-gate one at a time. | D-074; seeds CR10, CR11, CR12 | - |
| M2 | MED | Hardware fix: PMEG10010ELRX clamps D110 / D111 / D112 on the VAC, ACP and ACN pin nets behind their 10 ohm. At 100 A negative common mode each pin net sits at about -0.57 V (was -1.7 V). Leakage-matched pair on ACP / ACN keeps the offset under 1 mV at 85 C (estimate). Exception 19 names all three pins and the remaining 0.27 V. | D-075; seeds M2e, M2f | Pin injection tolerance not in the datasheet |
| M3 | MED | Reading corrected: the MPP operating point is held by the charger's input-voltage loop, as for any MPPT charger; the R-L-C resonance is damped by the panel's own resistance. Damping-leg sizing computed: matching it with the cable alone needs about 4 x the input capacitance. **Not fitted**, against the coordinator's request: C136 (2.2 uF) does nothing at 1.4 kHz and a fitted one is another PV-side ceramic (R-021). Bench case 9. | D-077; `long_cable_stability.md` | Loop bandwidth not on file |
| M4 | MED | R4 value rows for R182 (4.7 to 22 ohm) and R203 (33 to 470 ohm). | D-076; seeds CR4, CR9 | - |
| M5 | MED | **Owner-accepted** 4 Dec ("yeah sure"): D-078 records the numbers (dock 7.64 A = 232 %, A pack 6.17 A = 179 %, at most about 5 s) and the pack-protection facts on file; exception 11 marked accepted. | D-078; PLAN 11 | Bench: the 5 s watchdog with the loop process as kicker |
| L1 | LOW | Start constants hard-coded in ARCHITECTURE_V7: 30 kHz / 50 %, 5 ms minimum off enforced by the start routine, no IS sample for 1 ms after off. | D-077 | RP1 drive strength (R-025) |
| L2 | LOW | Midpoint pads TP119 to TP121; BRINGUP table checks each FET of each pair, and each A enable alone. | D-076; `out/BRINGUP.md` | - |
| L3 | LOW | R182 drop note corrected to 0.24 V. | B01 CHG_VACP note | - |
| L4 | LOW | KILIM at 7.15 k and KICHG at 22.61 k noted as outside the tested values; EVM bench item. | D-077, PLAN bench | - |
| L5 | LOW | `pv_cable.py` re-run with 8 polymers and the GCJ ceramics: hot-plug peak 58.6 V. | `pv_cable.md` | - |
| L6 | LOW | Each FAIL line now carries '[PROPOSED: PLAN exception n, NOT SIGNED]'; a summary line counts them; result stays FAIL. | D-076; `intent_rules.py` | Owner signs PLAN |
