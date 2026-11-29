# Phase 1 findings that change the design (running list for Gate 1)

Each item points at the datasheet file that holds the page numbers. "Proposal" lines are
PROPOSED only: nothing is swapped until Adi approves in DECISIONS.md (hard rule 6).

## F-01  CRITICAL  B7: TPS62933 cannot sit on the solar leg
VIN abs max 32 V, recommended 30 V (`datasheets/tps62933.md`). Vmp alone (36 V) is over abs max; the approved Voc limit is 46 V.
Proposal: a wide-input (>= 80 V rated) pre-regulator or buck on the solar leg, diode-ORed at a safe voltage, or one >= 80 V buck for the whole always-on rail. Candidates to be checked for stock and IQ in the next iteration.

## F-02  CRITICAL  B4: a single high-side switch cannot isolate a battery port
TPS1HB08 blocks one way only: with the switch OFF and the pack above the bus, current flows through the body diode, unlimited and unsensed (`datasheets/tps1hb08-q1.md`). The part is also not stocked at JLCPCB at all.
Proposal: per-port back-to-back N-FET pair with a controller (the LM74502 already used for B6 does exactly this, stock 11,779), plus port-side voltage sense and a per-port current limit/fuse element. Needs its own short-circuit answer, since LM74502 has no current limit.

## F-03  HIGH  B12 / B13: TPS1HB08 not stocked, TPS2HB16 stock 4
`state/stock/ic_stock_2026-11-28.md`. Infineon BTS7008-1EPP (1,150) and BTS7008-2EPA (2,896) are being extracted as candidates.

## F-04  HIGH  B2: LM74700 ANODE limit vs the PV surge clamp
ANODE abs max 65 V, recommended 60 V (`datasheets/lm74700-q1.md`). A TVS with a standoff above the 46 V Voc limit plus cold margin clamps above 65 V. The old design had already decided "PV parts >= 100 V" (D-004), which the LM74700 does not meet.
Proposal: an ideal-diode controller rated >= 100 V on the PV input, or a low-side reverse FET as the old design approved. To be resolved in `calcs/pv_input.md`.

## F-05  HIGH  B10: Pi rail margins
TPS56637 at 5 A is 83% of its 6 A rating, and the IC-only thermal estimate reaches about 138 C junction at 45 C ambient before copper is counted. TPS25947 at 5 A is 91% of its 5.5 A rating and drops up to 225 mV, so the Pi header can see 4.875 V before the harness (`datasheets/tps56637.md`, `tps25947.md`). Both break the 80% rule, and PWR-007 / MEC-001c (>= 5.0 V at the header) are at risk.
Proposal: evaluate a higher-rated buck (8 A class) and a lower-RON eFuse or ideal diode in Phase 2 calcs.

## F-06  HIGH  B12: LM5123-Q1 has no worked design example in its datasheet
Compensation values need TI's calculator or the EVM guide. Output is set by TRK divider (15.0 k + 15.0 k for 30 V), not an FB divider. The off-state body-diode pass-through is confirmed, so the upstream switch is mandatory, and there is no current limit while VOUT <= VIN.

## F-07  MEDIUM  Several enables float ON
TPS56637 EN and TPS62933 EN have internal pull-up current sources (floating = ON). LM74502, LM74700 float OFF only through microamp sinks. Every EN gets an external pull-down (MCU-008, FWH-003).

## F-08  MEDIUM  Stock margins
INA228AIDGSR 681 in stock (floor is 500). TPS22916 is only offered in a 0.7 x 0.7 mm DSBGA.
