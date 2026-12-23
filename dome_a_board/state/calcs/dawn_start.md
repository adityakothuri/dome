# Dawn start into a diode-OR'd rail, from the datasheet (D-049, 4 Dec 2026)

Answers critic 2026-12-04_overnight_1 H4 (and H2 item 1). Page numbers are `refs/datasheets/txt/bq25756.txt` (SLUSEN5A) unless named.
[calc] = my arithmetic. Nothing here is measured: **the BQ25756EVM bench afternoon stays a must-do before the order** (PLAN, bench list).

## 1. What the charger sees at its output
- The charger regulates FB / SRN on CHG_BAT. Its output capacitors (C122 to C125, C126, C127 / C137, C128 / C138: 113 uF after the -20 %
  endurance allowance, B01 output-capacitor comment) sit on the charger side of EVERY ideal diode: of the OV barrier U105 (D-046) and of the
  four pack paths. "COUT, buck output capacitance (minimum value after derating) 80 uF" (p.7). So the converter always has its datasheet
  minimum output capacitance whether zero, one or four packs accept current. That is the arrangement of an EVM driving an electronic load,
  which the bench can reproduce exactly.
- No battery-detection routine is described in the datasheet (searched 'absent', 'battery detect', 'no battery', 'without battery': the only
  hits are the VAC_OK rows 'no battery', p.9). The charger treats its output capacitance as the battery.

## 2. The dawn sequence
1. Night: VAC 0, CHG_BAT bled to 0 (FB divider 281 k, the barrier's LM74800 and ladder while EN is high), CHG_BUS bled by R143 22 k. "A POR occurs when
   one of these supplies rises above its corresponding VOK level, while the other supply is below" (p.20): every dawn is a POR, every register
   at its default (the firmware re-init of ARCHITECTURE_V7 section 'Charger init' answers that).
2. VAC passes VVAC_OK (4.2 V rising, no battery, p.9); the converter waits for VAC inside the ACUV / ACOV window (13.54 to 13.67 V floor,
   charger_bq25756.md 4b) and charge enabled (CE strapped low, p.20, p.23). Then REGN comes up (p.21), and with it the TS fixed divider, the two
   A-pack window comparators (U104 / U102, outputs valid 20 us after VCC > 1.6 V, tlv7022.md p.8) and the A side of the I2C buffer U106.
3. Compensation detection: "the device toggles the SW node for about 40ms ... If the battery is above VBAT_LOWV, then SW2 is toggled. SW1 is
   toggled otherwise" (p.21). With CHG_BAT near 0, SW1.
4. Charge phases from 0 V (p.23 to p.25): trickle while VSRN < VBAT_SHORT (2.8 to 3.2 V, p.9; trickle current NOT IN DATASHEET), pre-charge
   while VFB < VBAT_LOWV (POR 71.4 % of VFB_REG = 9.6 V on hold) at the lower of IPRECHG (POR 4 A) and 20 % of the ICHG pin = **0.42 to 0.46 A**
   with no dock line high (D-047; at dawn the docks are off unless the Pi is up and has switched them), then fast charge.
5. At 0.44 A into 113 uF the output rises about 3.9 V per ms [calc]: from 3 V to a pack's 13 V in about 3 ms.
6. The OV barrier U105 starts with its VS above 3 V (lm7480.md section 5) and EN/UVLO above 1.267 V (EN fed from VS through R173). Until HGATE
   has charged Q109 nothing passes to CHG_BUS (Q109's body diode points the other way). HGATE source 39 to 75 uA (p.6 of lm7480-q1) into
   Q109's 2.1 to 2.7 nF Ciss (bsc070n10ls5.md p.4) to 10 V plus 6 to 8 nC Qgd: about 0.4 to 0.9 ms [calc], after the charge pump is up
   (pump current NOT IN the note: bench). On the bench list.
7. Possible first termination: if the charger reaches VFB_REG with no load before the barrier and a pack path conduct, the POR settings
   (EN_TERM = 1, ITERM = the lower of 2 A and 10 % of the pin = 0.21 to 0.23 A, p.25, p.42) end the cycle and "the buck converter turns off" (p.26).
   CHG_BAT then bleeds through the FB divider (50 uA) and the barrier (LM74800 397 uA typ, ladder 0.11 mA while on) at about 0.56 mA / 113 uF =
   5 V/s [calc] to the recharge level (97.6 %, 0.32 V down, p.43) in about 65 ms, and the cycle restarts, by now into the packs. Harmless:
   one extra start at dawn. With firmware up, EN_TERM = 0 removes it.
8. The A packs' paths open when their comparator releases (pack in 0.2 to 44.8 C, a_pack_temp_gate.md); the docks only when the Pi switches them.

## 3. End of charge with no firmware (the restart cycle of overnight_1 H2 item 1)
- With EN_TERM at its POR value 1 and every accepting pack full, the charger terminates when output current falls under 0.21 to 0.23 A in CV,
  restarts when CHG_BAT falls 2.4 % (about 65 ms at 0.56 mA, item 7), re-runs the 40 ms detection, and so on: a repeating cycle of roughly
  0.1 s while the sun is up and no firmware writes EN_TERM = 0. Each restart is a CC / CV start into full packs, whose current is set by the
  packs (CV at hold). Bench item: confirm the cycle is clean (no overshoot past BAT_OVP, no OV barrier trip: the barrier releases above
  14.59 V, charge_ovp_barrier.md 2).
- With firmware: EN_TERM = 0 on every init; absorb is ended by CHG_VABS (ARCHITECTURE_V7, absorb-exit rule), not by termination.

## 4. Hardware added for this (D-049)
- C153 0.1 uF (soft GCJ) on CHG_BUS: the LM74800 OUT minimum (lm7480.md section 4, p.23) and the only capacitance on the rail the four paths
  start from. Nothing larger: a big CHG_BUS bulk would be charged by the packs through nothing (the paths block that) and would only slow R143.
- The OV barrier (D-046) separates the charger's output capacitance from the CHG_BUS bleed R143: the charger side now bleeds slowly (item 7),
  the rail side fast (R143 22 k, 3.3 V/s from 0.6 mA into the 0.5 uF on CHG_BUS) [calc].
- No load resistor on CHG_BUS beyond R143: a load at ITERM level (0.22 A at 13.5 V = 3 W) to avoid termination is not worth it; EN_TERM = 0
  does it for free once the Pi is up, and the no-firmware cycle above is benign on paper.

## 5. EVM bench cases (must run before ordering)
1. EVM output behind an LM74800 + two FETs (or the A-path copy) into one LF-H pack, then two; dawn start from 0 V on a PV simulator ramp.
2. Same with no pack (output open): log the terminate / restart cycle with EN_TERM default, then EN_TERM = 0.
3. Pin-only mode at 22.6 k, 10.50 k and 6.84 k: measure ceiling, ITERM and precharge (KICHG not specified at 22.6 k / 10.5 k).
4. ICHG_REG step response; MPPT sweep with ICHG_REG capped (freeze rule of ARCHITECTURE_V7).
5. Unpowered charger on a 3.3 V bus with 1.8 k pull-ups, through a TCA9517A: bus levels (D-051).
6. **(D-064 / D-065, solar audit H1 / M2, added 4 Dec 2026)** ACUV and the floor with the new divider (130 k / 26.1 k): ramp VAC down from 36 V to 7 V with a 14 V battery load; the charger must regulate at the 8.86 to 9.07 V floor (boost mode) and stop under 8.10 to 8.21 V; restart at 8.47 to 8.58 V. With VAC_DPM = 8.84 V and EN_MPPT = 1, a full sweep must find a peak at 10 V (supply with a series resistor standing in for one shaded panel on 80 m).
7. **(M2)** Loop with MPPT sweeps: log MPPT_STAT and the four path readings at 10 ms through a full sweep (expect every path near zero during the HIZ step, p.29 to p.30); confirm that the firmware's dock-line and ICHG_A_EN rules hold through it. Loop with a dish-like 4 A load drawn through one dock node: ICHG_REG must settle without limit cycling.
8. **(D-065)** ICHG pin ceilings in each state: 22.6 k alone, R114 || 9.76 k (any dock), R114 || 13.5 k (A pair): KICHG at 8.45 k and 6.82 k.
9. **(D-077, long cable)** One-panel stand-in (22 V supply with 2.5 ohm in series) through 117 uH (80 m, wide spacing), VAC ramped 9 to 15 V at 4 A out, MPPT on and off: watch VAC for oscillation at about 1.4 kHz and above. R139 / C136 stay DNP unless a higher-frequency ring shows (`long_cable_stability.md`).
