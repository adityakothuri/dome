# BTG7016A DEN driven by a peak hold of the IN line (D-068, critic 2026-12-04_D062_D067 H1)

Hand-written, 4 Dec 2026. [calc] = arithmetic here. Datasheet: `refs/datasheets/txt/btg7016a-1epw.txt` (Rev. 1.11). Circuit (B12): Pi GPIO12 ->
SL_SW_EN (R1211 4.7 k to GND) -> R1201 4.7 k -> IN; and SL_SW_EN -> D1205 BAT54HT1G -> SL_DEN_HOLD (C1212 22 nF, R1213 22 k to GND) -> R1202 4.7 k -> DEN.

## 1. Why DEN may not see the start-up PWM
- CLS start: PWM on IN at 22 to 38 kHz, 30 to 70 % duty, up to tCLS 100 ms (p.35; `starlink_hss.md` 4). Low times 7.9 to 31.8 us at the corners.
- Sequential diagnosis (p.59 to p.60): a DEN low pulse of tDEN(SD_AC) 25 / 50 / 75 us advances the IS address (current sense -> I2t setting -> ...); a pulse
  shorter than tDEN(SD_AH) 0 / 5 / 10 us holds it; DEN low longer than tDEN(SD_TO) 150 us min resets it to #1 (Table 17, txt lines 4058 to 4066). The CLS
  low times fall between hold and change: undefined. So DEN must not follow the PWM.

## 2. The hold (values from the parts' sheets) [calc]
| Item | Value | Source |
|---|---|---|
| Pi line high | VOH min 2.9 V | `rpi5.md` line 111 (RP1 table) |
| D1205 VF | 0.32 V max at 1 mA, 0.40 V max at 10 mA | `bat54ht1g.md` p.2 |
| Hold node high | at least 2.9 - 0.40 = 2.50 V | |
| DEN input current | IDEN(H) 1 / 10 / 25 uA INTO the pin at 2 V; IDEN(L) the same at 0.8 V | txt lines 1084 to 1086 (PRQ-931, -932) |
| DEN threshold | VDI(TH) 0.8 / 1.3 / 2.0 V | p.19 |
| tau | 22 k x 22 nF = 0.484 ms | |

- **Charge in the first high pulse:** 22 nF to 2.5 V = 55 nC. The firmware's CLS PWM is 30 kHz at 50 % (16.7 us high): 3.3 mA average from the Pi pin.
  Drive strength of RP1 pads is NOT ON FILE: firmware sets GPIO12 to its strongest drive (as GPIO2 / GPIO3, ARCHITECTURE_V7). At the datasheet's worst
  corner (38 kHz, 30 %, 7.9 us high) it needs 7 mA: the firmware does not use that corner.
- **Droop in the longest low pulse of the datasheet window** (31.8 us at 22 kHz, 30 %): bleed 2.5 x (1 - exp(-31.8 / 484)) = 0.16 V, plus the DEN pin's
  25 uA x 31.8 us / 22 nF = 0.04 V: 0.20 V. Node stays at or above 2.30 V; DEN (behind 4.7 k at 25 uA, 0.12 V) at or above 2.18 V > VDI(TH) max 2.0 V.
  **DEN therefore makes one rising edge at the start and no low pulse until the dish is switched off: the address stays at #1 (current sense).**
- At the firmware's 30 kHz / 50 %: droop 0.09 V.
- **Off:** the node falls from 2.5 V under 0.8 V in tau x ln(2.5 / 0.8) = 0.55 ms (faster with IDEN), then stays there: the address resets once DEN has
  been low 150 us more. Firmware: SL_SW_EN low for at least 5 ms before any new start (normal off times are much longer; after a fault the latch reset
  already needs IN low for tDELAY(LR) 40 to 100 ms, p.42, p.47).
- **Latch reset:** by IN low for tDELAY(LR), unchanged. A forced reset by DEN needs a DEN pulse that starts and ends while IN is low (p.42): the hold
  gives a DEN fall after IN falls, never a rise while IN is low, so it cannot force a reset; it cannot block one either.
- **Pi off:** SL_SW_EN at 0.44 V max (R1211 against the 93.6 uA pad bound, rules R2); the node is at most 0.44 V less one diode drop, and R1213 holds it
  down: DEN off. Rule R2 holds DEN under 0.8 V even with 25 uA assumed OUT of DEN: (22 k + 4.7 k) x 25 uA = 0.67 V.
- **Idle-mode gap (p.25, p.38):** DEN is high whenever the dish is on, so overcurrent, I2t and temperature protection stay active: what the firmware
  wanted when it held DEN high by hand.
- Given up against the old separate DEN line: open-load-in-OFF diagnosis (DEN high with IN low), never used.

## 3. Bench (dawn_start.md 5)
CLS start into the dish at 30 kHz / 50 %: scope DEN and IS; read IS against a known load after the start; DEN must show one rising edge and no dip
below 2.0 V.
