# Ceramic capacitors on battery-fed nets after D-053 (4 Dec 2026)

Answers critic 2026-12-04_overnight_2 C1 (a cracked MLCC on a battery net is a slow short that nothing on the board ends).
Count method: every fitted ceramic with one pin on a net a pack can feed with nothing current-limited in between (pack nodes, BAT_BANK,
VBAT_SYS, the LM74800 middle nodes, +5V_PI behind the Pi buck excluded: the buck limits it), other pin on GND. Listed from the intent netlist
(`intent_lib.load`), 4 Dec 2026.

## 1. Why not a bank eFuse
A crack that settles at 1 to 5 ohm on a 13.3 V bus draws 2.7 to 13 A (critic's figures). The design load is 12.6 A (dish 6.7 A + Pi buck 5.8 A):
any electronic breaker on VBAT_SYS must pass 12.6 A, so it cannot see a 3 to 6 A resistive fault, and it would not cover the pack nodes and
BAT_BANK upstream of it. It does not close C1; removing and softening the capacitors does.

## 2. What changed
| Net | Before (std termination) | After | How |
|---|---|---|---|
| BAT_BANK | C503 to C506 4 x 10 uF 1206 | none (C310 / C330 / C414 / C444 0.1 uF GCJ soft stay: LM74700 CATHODE >= 0.1 uF, lm74700-q1.md p.5) | removed: no datasheet asks for bank bulk; each load has its own input capacitors |
| PK_A1, PK_A2, P1_PK, P2_PK | C309 / C329 / C413 / C443 1 uF X5R 0603 | GCJ188R71H224KA01D 0.22 uF soft (C354388) | Dd ANODE >= 22 nF, LM74800 OUT >= 0.1 uF (lm7480.md p.23): 0.22 uF keeps >= 0.1 uF at 14.6 V bias |
| A1 / A2 charge pairs (new LM74800) | (C308 / C328 0.47 uF VCAP, std) | C308 / C328 / C312 / C332 0.1 uF GCJ soft | the LM74800 needs 0.1 uF CAP-VS and VS-GND (p.3) |
| VBAT_SYS | C1010 0.1 uF 0402 std | GCJ188R71H104KA12D 0603 soft | TPS56837 asks 0.1 uF across pins 8 / 9 (tps56837.md p.20) |
| VBAT_SYS | C1007 to C1009, C1015, C1016 5 x 10 uF 1206 std | **unchanged: OPEN** | TPS56837 needs "ceramic over 10 uF plus 0.1 uF" (p.20) and 2.5 A RMS ripple; the only stocked soft 10 uF 50 V found is TDK CNA6P1X7R1H106KT000A 1210 (C694544, 1,440, state/stock/parts_d046.md 4), whose suffix is not in TDK's catalogue: UNVERIFIED, no datasheet on file |
| PV side C113 | 1 uF 100 V 0805 std | GCJ31CR72A105KA01L 1206 soft (C354362) | stocked (not a battery net; PV-fed, closed while there) |

## 3. Count
- Battery-fed, standard termination, pin to GND: **5** (C1007, C1008, C1009, C1015, C1016), all at the Pi buck input. Before: 13 on these
  nets (4 BAT_BANK + 4 pack nodes + 5 VBAT_SYS) plus C1010.
- Not across the bus (a crack shorts a charge pump to its own anode, not the battery to GND): the eight LM74700 VCAP capacitors C306 / C307 /
  C326 / C327 / C410 / C411 / C440 / C441 (0.47 uF, no soft part at JLC). Still R26 OPEN.
- Charger-side only (fed by the charger, never by a pack: the barrier and the paths block): C122 to C125. R26 OPEN, PLAN exception 9.

## 4. What closes the last five
Owner's choice, one of: (a) TDK CNA soft 10 uF 1210 once its datasheet is on file (consigned or JLC); (b) series pairs at 90 degrees (10 more
parts, about 40 mm2); (c) accept with the placement rules (>= 5 mm from posts and board edge, long side parallel to the edge,
mlcc_soft_termination.md 5) that apply to them already. PLAN exception 9 carries it.
