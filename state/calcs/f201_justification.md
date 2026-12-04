# F201 (PV fuse): what it is for, and why it stays soldered (D-066, audit M7)

Hand-written, 4 Dec 2026. [calc] = arithmetic here. F201 = Littelfuse 0451010.MRL, 10 A, 125 V, 5.6 mohm cold, melting I2t 26.46 A2s, interrupting
50 A at 125 V DC / 400 A at 32 V DC (`refs/datasheets/txt/littelfuse_451_453.txt` lines 125 to 127). PRT-007 asks for a fuse on the PV input.

## 1. What it cannot do
- Open on the string: the string cannot drive more than its Isc, about 6 A (ASSUMED, D-045) = 60 % of 10 A. A shorted D201 / D204 / D206, a shorted
  input capacitor or a dead short on PV_POS is held at 6 A, and F201 holds. That fault is a heater, not a fuse event (RISKS R-021, PLAN exception 9).
- Protect against a surge: TVS current passes through it.

## 2. What it is for (the reason to keep it)
A fault fed by a source **above** the string's 6 A, on the PV side of the board:
1. **A second source on PV_POS:** an external charger landed on TP203 (the fallback pad pair, under a STOP note), or a bench supply on J201 during
   bring-up (the bench list hot-plugs supplies into J201): F201 is the only part that opens if one of them meets a shorted D201 / D204 / D206 or input
   capacitor. A bench supply set to 10 A or more, or a car battery used as a field 'test source', is the realistic case.
2. **A wiring fault that puts the bank on the PV side:** a miswired harness at the bulkhead (bank + onto the PV cable). The board's two ideal-diode stages
   block back-feed through the charger (`pv_input.md` 4), but a bank on J201 itself meets the PV clamps directly: 12 to 14.6 V is under every TVS
   breakdown, so nothing conducts unless a part has failed; with a failed part the bank's fault current (hundreds of amps) is what F201 interrupts (400 A
   at 32 V DC is inside its rating).
3. **PRT-007** requires a fuse; removing it is a requirement change only the owner can make.

## 3. Surge ageing [calc]
- A 98 A 10/1000 us line-to-line pulse (the most the two TVS hold under 85 V): I2t = I^2 x tau / 2 with tau = 1000 us / ln 2 = 1.443 ms -> 6.9 A2s =
  26 % of 26.46 A2s, every time (the audit's figure, reproduced). A 57.5 A pulse: 2.4 A2s (9 %).
- The pulse-cycle derating chart is NOT ON FILE; Littelfuse's general guidance (not on file) is that repeated pulses well under the melting I2t are
  survivable in large numbers. **Risk: a site with frequent large surges can age F201 open.** An open F201 = no charging, the station runs down.

## 4. Decision
- **Keep F201, soldered** (no fuse holder: a 10 A holder at the PV corner costs area and adds two contacts in the PV path, and 0451 is SMD only).
- Field fallback if it opens: the board is swapped (FIELD_SERVICE), or a 10 A 0451010.MRL is soldered on (two pads, 2410 size): listed in the spares kit.
- Bring-up / field check: TP201 (PV+ after F201) against J201.3: 0 V drop in sun = F201 intact.
- Alternative for the owner (not taken): a 15 A part (0451015.MRL: 65 V rating, 97.82 A2s, `littelfuse_451_453.txt` line 130) would age 3.7 x slower
  but its 65 V rating is only 1.25 x the 51.64 V cold Voc and under the 87.1 V clamp: rejected.
