# Bring-up notes (started 4 Dec 2026; the full block-by-block procedure is a Phase 7 deliverable, mega prompt 16.6)

These are the notes on file so far; `state/PLAN.md` 'Bring-up notes (day one)' and 'Bench tests owed' are the fuller lists.

## PV input (B02)
- **TP202 is PV- (PV_NEG, the drain of Q201), NOT ground.** There is NO silk text beside it (the 12 Dec audit found the 'PV-, NOT GND' text of D-066 was never placed): mark the pad by hand before bring-up. A scope or meter ground clipped to TP202
  shorts Q201 and removes the reverse-polarity protection; with a supply on J201 it can also take the supply's current through the scope ground. Clip
  probe grounds to a GND test point only. Measure PV- with a differential probe or a floating meter.
- TP201 = PV+ after F201. TP201 to GND reads the string voltage only while Q201 is on (string above about 2 V).
- Plug J201 only with the supply off or the PV isolator OFF (`state/PV_ISOLATOR.md`).
- D205 / D206 check (new, D-062): with the board unpowered, TP202 to GND and TP201 to GND must not read as a short (a failed D205 / D206 does).

## Charger input (sheet 04, B1; added 8 Dec 2026, critic 2026-12-08_sch_04_charger_input_r3 L11)
- **Bench supply up current-limited and ramped, never hot-plugged at full voltage.** The rush / surge current in each of the eight
  100SXV15M input polymers (C101 to C107, C160) against the maker's rapid-charge limit (10 x 2.35 A = 23.5 A) is not analysed yet
  (RISKS, critic 2026-12-08_sch_04_charger_input_r3 H1). Until it is, set the supply current limit low and raise the voltage from 0 V.
- **Input ring check (R139 / C136 stay DNP, D-077):** one panel stand-in (22 V, 2.5 ohm) through 117 uH, VAC ramped 9 to 15 V at 4 A out
  (`state/PLAN.md` 'Bench tests owed', long cable; `calcs/long_cable_stability.md`; `calcs/dawn_start.md` 5 case 9). Watch PV_POS
  (TP201) and CHG_VIN (TP101) against GND (TP110, never TP202). Fit R139 / C136 only if a ring shows: C136 2.2 uF and
  R139 = sqrt(L / C) of the MEASURED ring.

## Charger power stage (sheet 05, B1; added 8 Dec 2026, critic 2026-12-08_sch_05_charger_bridge_r1 H1, M3, M4, L7, L11)
Bench items only; none of them closes the design findings in RISKS (sheet 05 round 2), they are what the owner asked to measure.
- **Before first power: inspect U101 (QFN) gate pins.** No gate-source resistor is fitted on Q101 to Q104 (TI Figure 7-1 and the EVM
  fit none), so an open HIDRV1 / LODRV1 joint would leave a gate floating with CHG_VIN up. AOI or X-ray of U101 pins 19, 21, 25, 27,
  then an unpowered ohmmeter check: each FET gate to source through its 0 ohm R131 to R134 and the driver (not open).
- **REGN / DRV_SUP:** TP105 4.8 to 5.2 V (p.11), TP107 about 0.1 V below it (R127 10 ohm), with the converter switching at 52 V in.
- **Switch-node ring (snubber decision, R135 / C132, R136 / C133 DNP):** 53 V in, 7.6 A out. Probe TP102 (SW1) and TP103 (SW2) with
  a short ground spring. TP110 (GND) is at the IC, not within spring reach of the switch-node pads: use the Q102 / Q103 source pads
  (GND) next to them. Record SW1 overshoot against U101's 85 V absolute maximum (p.6) and the FETs' 100 V; size the snubber from
  the measured ring frequency only if needed.
- **L101 current, hot:** current probe on the L101 lead at 7.6 A out, 53 V in, after a 30 min soak; check the peak (10.8 A
  expected at L -20 %, sheet 05 note 4) has no saturation knee.
- **Input ceramics C-V:** measure one GCJ32DR72A225KA01L at 0 / 36 / 52 V DC bias (the maker's DC-bias curve is not on file).

## ICHG pin resistance check (D-068, critic 2026-12-04_D062_D067 M2): board UNPOWERED, before any battery or PV
| Measure | Lines | Expect | If not |
|---|---|---|---|
| TP118 (pin 9) to GND | all Pi lines low (no Pi) | 22.61 k +/- 0.2 % (R181 6.81 k + R114 15.8 k) | a short at the pin or R181 open: the hardware charge limit is not there. Do not power |
| TP108 (CHG_ICHG_N) to GND | all lines low | 15.8 k | a bridge on CHG_ICHG_N or a shorted switch PAIR |
| TP118 to GND | 3.3 V through 1 k on P1_CHG_EN (dock 1 line, J1001.1), then P2_CHG_EN | 6.81 k each | a dock pair open |
| TP118 to GND | TP117 at 3.3 V, TP310 and TP330 both driven (A-ENABLE DRIVE below) | 8.44 k (TP108 to GND 1.63 k) | the A chain open |
| TP118 to GND | TP117 at 3.3 V only, TP310 / TP330 undriven | 22.61 k | Q112 and Q113 both shorted |
| Each switch pair alone | gate one FET of a pair at a time is not possible (shared gate): instead, with the line low, any reading under 22.6 k at TP118 means a pair is fully shorted | | |

## Starlink DEN hold (D-068)
With the Pi driving the dish start (CLS PWM 30 kHz, 50 %): scope TP1204 (DEN): one rising edge, never under 2.0 V until SL_SW_EN goes low; under 0.8 V
within 1 ms after it does. Then read IS at a known load: it must read load current (address #1).

## Each FET of each ICHG switch pair (D-076, midpoint pads TP119 / TP120 / TP121), board unpowered, all lines low
| Measure | Expect | A short means |
|---|---|---|
| TP119 to GND | open (> 1 M) | Q115 (lower, dock 1) shorted |
| TP108 to TP119 | open (> 1 M) | Q110 (upper, dock 1) shorted |
| TP120 to GND / TP108 to TP120 | open / open | Q116 / Q111 shorted |
| TP121 to GND | open | Q117 (lower, A pair) shorted |
| TP118 to GND: TP117 at 3.3 V, TP330 driven, TP310 clipped to GND (A-ENABLE DRIVE below) | 22.61 k | 8.44 k = Q112 (A1 window FET) shorted |
| TP118 to GND: TP117 at 3.3 V, TP310 driven, TP330 clipped to GND | 22.61 k | 8.44 k = Q113 (A2 window FET) shorted |
| TP108 to TP121: TP310 and TP330 driven, TP117 clipped to GND | open (> 1 M) | about 1.82 k = Q114 (upper, A pair; drain on CHG_ICHG_A3, no pad) shorted. TP108 to TP121 with every line low does NOT test Q114 (Q112 / Q113 off in between) |

A-ENABLE DRIVE (sheet 07 note 10, critic 2026-12-08 sch_07 r2 M1; replaces the 5 V-through-100 k drive, which back-feeds CHG_REGN through R177 / R178 and lets U104 / U102 (TLV7022, VCC on CHG_REGN, 1.6 V min, tlv7022.md section 4) pull the line low with no NTC fitted): plug a 10 k 1 % resistor into J101 and J102 (a 10 k NTC at 25 C, inside the 2.2 to 42.9 C window, calcs/a_pack_temp_gate.md (D-085)); drive a pad (TP310 = A1_CHG_EN, TP330 = A2_CHG_EN) STRAIGHT from a bench supply at 5.0 V with a 1 mA current limit, no series resistor; the driven pad must read within 0.1 V of the supply, else something sinks it (stop, find it). Allowed: TLV7022 open-drain output abs max 7 V whatever VCC (tlv7022.md section 3, p.5); LM74800 EN/UVLO withstands 65 V, 200 nA max (lm7480.md section 3, p.5, p.16). Load per driven pad about 40 uA (R177 / R178 100 k into the dead CHG_REGN, about 1.2 V with both driven [calc]). TP117 (ICHG_A_EN) at 3.3 V straight from a supply (R180 2.7 k: 1.2 mA). No PV, no pack, no Pi.

TP118 is U101 pin 9 itself: resistance checks on the UNPOWERED board only. Never probe or clip it with the charger powered (a slip to GND disables the hardware limit, bq25756 p.7 note 2, with ICHG_REG at its 20 A POR); take powered readings at TP108: V_pin = V_TP108 x (6.81 k + R_leg) / R_leg, every line low: V_pin = V_TP108 x 22.61 / 15.8 (sheet 07 note 10, critic r2 L1).

## ICHG enable pull-downs present (sheet 07 note 10, critic 2026-12-08 sch_07 r1 M2): board UNPOWERED, Pi unplugged
| Measure | Expect | If not |
|---|---|---|
| TP117 (ICHG_A_EN) to GND | 2.70 k (R180) | R180 missing: with the Pi booting under its assumed default pull-up the A chain can turn on with no firmware (6.17 A ceiling). Do not power |
| J1001.1 (P1_CHG_EN) to GND | 2.5 to 2.7 k (R429, R430 33.2 k to the dead U407 EN in parallel) | R429 missing: dock 1 leg and dock 1 path can turn on during Pi boot (7.64 A ceiling). Do not power |
| J1001.6 (P2_CHG_EN) to GND | 2.5 to 2.7 k (R459) | R459 missing, as above for dock 2 |
Note: midpoint readings include the FET's off leakage (nA): any reading under 1 M is a fault.

## A2 temperature window (sheet 09 note 11, critic 2026-12-08 sch_09 r1 M1; added 9 Dec 2026): every board, acceptance
Charger running so that CHG_REGN reads 4.8 to 5.2 V (U101 pin 24, sheet 05; REGN is up only while the charger runs, sheet 08 note 6). No pack NTC in J102: plug a 1 % resistor (on a GHR-02V-S lead) into J102 in place of the NTC, wait 1 s each time (4.7 ms input filters), read TP330 (A2_CHG_EN, sheet 12) to GND. Expected values are nominal; D-085 (9 Dec 2026) node levels with R149 = 2.2 k and D108 / D109 fitted, trips 2.2 / 42.9 C nominal (calcs/a_pack_temp_gate.md 2, 4).

| J102 | CHG_TS2 at REGN 5.0 V (R144 / R145 pads) | TP330 | a wrong reading means |
|---|---|---|---|
| 10 k (NTC at 25 C) | 2.80 V | about 4.9 V (high) | an output stuck low or the line loaded: U102, R178 open, a short on A2_CHG_EN, a wrong tap (sheet 08) |
| 33 k (about -3 C) | 3.85 V | under 0.3 V | cold cut missing: C142 shorted, R158 open, R150 open, U102A |
| 4.3 k (about 49 C) | 2.05 V | under 0.3 V | hot cut missing: R155 open, U102B, CHG_TS_HOT tap (sheet 08) |
| open (nothing plugged) | 4.81 V | under 0.3 V | open-lead cut missing (as the 33 k row) |
| short (pin 1 to pin 2) | 0.97 V (R149 2.2 k to GND) | under 0.3 V | shorted-lead cut missing (as the 4.3 k row) |

Then plug 33 k and go back to 10 k: TP330 must return high (the trip releases; R158 open latches it low after a hot trip, sheet 09 critic M1). The same five rows with J101 and TP310 test the A1 window (sheet 08). The 33 k and 4.3 k values are about 5 / 6 C outside the D-085 trips; worst-case stack 0.1 / 44.8 C in calcs/a_pack_temp_gate.md 3 (closes RISKS sheet 08 round 2 item 1). Same rows with D105 / D108 lifted on board 1 only: the 10 k row must read the same within 10 mV (zener leakage below the knee, ts_lead_protection.md 4).

## OV barrier U105 (sheet 10 note 8; added 9 Dec 2026, schematic round 1): every board, before the first PV connection. PROPOSED, owner to confirm
PV unplugged, no packs. Bench supply (current limit 0.1 A) into TP111 pad 1 (CHG_BAT) / pad 2 (GND) with JP101 fitted; 1 k load on TP112 pad 1 (CHG_BUS) / pad 2 (GND). The supply also reaches the BQ25756 output side (SRP / SRN / FB, 85 V parts, calcs/charge_ovp_barrier.md 4); its polymers are 35 V parts, so never go above 18 V.
- Ramp 12 V to 18 V slowly: TP113 follows TP116 (minus a few mV at 12 mA) and drops to 0 V when the supply passes the trip, expected 15.98 to 17.01 V (16.50 V typ; 15.96 to 17.03 V with the 200 nA OV pin current x R164). No trip by 18 V = an open R164 or a missing R164 / R165 path (OV held low): the barrier would never trip; reject the board (critic 2026-12-08 sheet 10 r1 M3).
- Ramp back down: TP113 returns when the supply falls under the release, expected 14.59 to 15.56 V (15.14 V typ; from 14.57 V with the OV pin current). A release under 14.59 V would latch the barrier open in absorb (R164 / R165 wrong).
- At 13 V clip TP115 to GND: TP113 must fall to 0 V (both gates off); unclip: TP113 returns.
- Swap supply and load (13 V into TP112, 1 k on TP111): TP111 must stay under 0.5 V (Q108 blocks CHG_BUS -> CHG_LINK; LM74800 zero DC reverse current, lm7480-q1.pdf p.12, p.14; the 0.5 V figure is a bench pass mark, not a datasheet value).

## Test T13, pack A1 port (sheet 11 note 9; added 9 Dec 2026, critic 2026-12-08 sch_11 r1 H2): every board, before the first pack. PROPOSED, owner to confirm
Defined in calcs/pack_isolation_a2.md 2.2 and 5 ("each controller switched off in turn at its EN pad under current; drop across the position; thermocouple"). A clip from an EN pad to GND stops that LM74700's gate drive only: forward current goes on through the FET's body diode (lm74700-q1.pdf p.15). Two body diodes carrying the pack current are far past 175 C (7 A x 0.75 to 0.79 V = 5.2 to 5.5 W; a body diode stays under 175 C only up to 3.0 to 3.6 A on 60 K/W, pack_isolation_a2.md 2.1), so this test never uses a pack.
No packs, PV unplugged. Bench supply 13.0 V, CURRENT LIMIT 3.0 A, + to J301 circuit 3, - to J301 circuit 1 (a 5557 4 circuit plug with HCS terminals, or clips on the header pins at the solder side). Electronic load 3.0 A from the BAT_BANK pad of R501 (sheet 15) to GND. Volt meter TP307 (PK_A1) to TP302 (BAT_BANK); thermocouple on Q305 and Q306. Probe return: the C309 GND pad.
- Both pads free, 3.0 A (gates up 10.4 ms after power, note 4): drop TP307 to TP302 well under 0.1 V (both FETs on; note 6 gives 20 to 29 mV at 7 A). A drop of 0.5 V or more = both gate drives dead (body diodes): reject.
- Clip TP308 to GND (U302 off): the drop stays under 0.1 V (Q306 alone; 61 mV at 7 A by note 6). Hold 5 min; Q306 case reading recorded. Unclip. A drop of 0.5 V or more = U303 / Q306 not driving: reject.
- Clip TP309 to GND (U303 off): the same with Q305. Unclip.
- Both together ONLY with the load at 1.0 A or less (NEVER above 2 A): the drop rises to a body-diode drop, 0.5 to 1.2 V (VSD 1.2 V max, ntmfs5c670nl p.2). This proves step 1 measured gate drive and not body diodes. At most 30 s, then unclip both.
- TP310 (U304, charge path): with the charger running into a pack in A1 (after the sheet 07 / 10 tests), clip TP310 to GND: the U502 channel 1 reading falls to zero (both U304 gates off; the back-to-back pair blocks both ways, so there is no body-diode path here). Unclip: charge returns.
The pass marks (0.1 V, 0.5 V) are bench marks, not datasheet values.

## Test T13-A2, pack A2 port (sheet 12 note 9; added 9 Dec 2026 with sheet 12 round 1): every board, before the first pack. PROPOSED, owner to confirm
Test T13 above, step for step, on the twin port (sheet 12, references + 20): bench supply 13.0 V, CURRENT LIMIT 3.0 A, + to J321 circuit 3, - to J321 circuit 1; volt meter TP327 (PK_A2) to TP302 (BAT_BANK); thermocouple on Q325 and Q326; probe return the C329 GND pad. Clip TP328 (U322 off), then TP329 (U323 off), one at a time; both together ONLY at 1.0 A or less, NEVER above 2 A, at most 30 s. TP330 (U324): with the charger running into a pack in A2, clip TP330 to GND: the U502 channel 2 reading falls to zero. Same pass marks as T13.
Q327 DGATE drive (added 9 Dec 2026, sheet 12 round 2, critic 2026-12-08 sch_12 r1 N8): with TP330 unclipped and 2 to 3 A of charge flowing (U502 channel 2), read the C331 pad (A2_CHG_IN) to the C332 pad (A2_DC_MID): under 0.1 V = DGATE drives Q327 (about 18 to 26 mV at 3 A from 6.1 mohm x 1.0 to 1.4 [calc]); about 0.6 to 0.8 V = Q327 is on its body diode (DGATE open: about 2.25 W, far past 175 C on 60 K/W, calcs/pack_isolation_a2.md 2.1): stop at once. U502 reads a normal current either way, so only this step finds it. Bench mark, not a datasheet value. The same step on the A1 port (C311 to C312, sheet 11) is not yet in T13 (RISKS sheet 12 round 2).

## Test T13-P1, dock R / port 1 (sheet 13 notes 7 and 8; added 9 Dec 2026, sheet 13 round 2, critic 2026-12-08 sch_13_dock_r r1 M2): every board, before the first wing, and again after any reversed-wing event. PROPOSED, owner to confirm
Test T13 above, step for step, on the dock port (sheet 13): no wings, no packs, PV unplugged. Bench supply 13.0 V, CURRENT LIMIT 3.0 A, + to J401 circuit 2, - to J401 circuit 1 (a 39-01-2020 receptacle with HCS terminals, or clips on the header pins at the solder side). Electronic load 3.0 A from the BAT_BANK pad of R501 (sheet 15) to GND. Volt meter TP404 (P1_PK) to TP302 (BAT_BANK); thermocouple on Q403 and Q404; probe return the C413 GND pad.
- Both pads free, 3.0 A (gate drive up 10.4 to 19.2 ms after power: 0.47 uF x 6.6 V / 300 to 162 uA + 75 us, lm74700-q1.pdf p.7, p.13 [calc]): drop TP404 to TP302 well under 0.1 V. 0.5 V or more = both gate drives dead: reject.
- Clip TP405 to GND (U405 off): drop stays under 0.1 V (Q404 alone). Hold 5 min, record the Q404 case reading, unclip. Then TP406 (U406 off) the same with Q403. ONE pad at a time.
- Both together ONLY with the load at 1.0 A or less (NEVER above 2 A), at most 30 s: the drop rises to a body-diode drop, 0.5 to 1.2 V (VSD 1.2 V max, ntmfs5c670nl p.2).
- TP407 (U407, charge path): with the charger running into a wing on J401 (after the sheet 07 / 10 tests), clip TP407 to GND: the U502 channel 3 reading falls to zero (both U407 gates off). Unclip: charge returns.
- Q405 DGATE drive: TP407 unclipped and 2 to 3 A of charge flowing (U502 channel 3): read the C415 pad (P1_CHG_IN) to the C416 pad (P1_DC_MID): under 0.1 V = DGATE drives Q405 (about 18 to 26 mV at 3 A, 6.1 mohm x 1.0 to 1.4 [calc]); about 0.6 to 0.8 V = Q405 on its body diode (about 2.1 W at 2.85 A [calc], far past 175 C on 60 K/W): stop at once. U502 reads a normal current either way, so only this step finds it.
Same pass marks as T13 (bench marks, not datasheet values).

## Test T13-P2, dock L / port 2 (sheet 14; added 9 Dec 2026 with sheet 13 round 2): every board, before the first wing. PROPOSED, owner to confirm
T13-P1 on the twin port, references + 30 (intent B04): + to J431 circuit 2, - to J431 circuit 1; volt meter TP434 (P2_PK) to TP302; thermocouple on Q433 and Q434; clip TP435, then TP436, one at a time; TP437 (U437): U502 channel 4 falls to zero; Q435 DGATE drive: C445 pad (P2_CHG_IN) to C446 pad (P2_DC_MID) under 0.1 V at 2 to 3 A. References confirmed against the drawn sheet 14 (round 1, 9 Dec 2026: `out/sch/14_dock_l/net.xml`, intent B04): J431, TP434, Q433, Q434, TP435, TP436, TP437 / U437, C445 (P2_CHG_IN), C446 (P2_DC_MID); U502 channel 4 = SENSE4 pins 9 / 10 (pac1954.md).

## Test T16, Pi 5 V supply (sheet 16 notes 4, 6, 10; added 9 Dec 2026, sheet 16 round 3, critic 2026-12-08 sch_16_pi_supply r2 H1 minimum and M1): every board, before a Pi is EVER connected. PROPOSED, owner to confirm
Why: nothing on the board cuts +5V_PI on overvoltage. One open joint in the FB top leg (R1004, R1002, R1020), a shorted R1003 or a shorted U1001 high-side FET drives the rail toward VBAT_SYS, and U1001's OVP sees the output only through FB (TPS p.15 6.3.6, Table 4-1 p.3). The Pi 5's input maximum is NOT ON FILE (rpi5.md 2). Owner decision on an OV cut is open (RISKS sheet 16 round 3).
1. Pi harness UNPLUGGED at J1001 (no Pi anywhere on +5V_PI). JP1002 as assembled (fitted): with the harness off, the Pi side has only C1006 / C1005 on it.
2. Bench supply on VBAT_SYS (TP501, sheet 15; ground TP305; a test pad, so low current only), current limit 1 A, start at 0 V. Ramp slowly: the buck starts at 11.59 to 12.94 V (TP1005 then reads 1.16 to 1.28 V); ramp down: it stops at 9.36 to 10.83 V (sheet 16 EN caption). Set 12.8 V.
3. Dummy load on TP1001 (+ = PI_5V_BUCK, - = GND), 0.1 A first: TP1001 must read 5.071 to 5.245 V. ANY reading above 5.245 V: stop, power off, remove JP1002, find the FB fault; never connect a Pi to this board until it passes. TP1004 (PG) = PI_5V_BUCK.
4. Move the bench supply to a pack port connector (sheets 11-14, the path a real pack uses; about 2.2 A in at 12.8 V), limit 4 A, load 5 A: TP1001 still 5.071 to 5.245 V; TP1002 (+5V_PI) = TP1001 minus 13 to 29 mV; 0.7 V across JP1002.2 to TP1002 means the body diode (Q1001 not enhanced): stop within 10 s (pi_rail.md 9).
5. Record VCAP to ANODE across C1013 at a 5.0 V anode (LM74700 p.7 has no row at 5 V; the gate driver needs it above the 7.7 V UVLO release max). Record U1001 and Q1001 temperatures after 10 min at 5 A (thermocouple).
6. Only then: power off, plug the Pi harness, power on; Pi header pins 2 / 4 read 4.880 to 5.232 V (pi_rail.md 3a).
References checked against the drawn sheet 16 (round 3, `out/sch/16_pi_supply/net.xml`): TP1001, TP1002, TP1004, TP1005, JP1002, C1013, Q1001, U1001, J1001.

## Test T18, J2 button lines and the D1701 / D1704 decision (sheet 18 note 14; added 9 Dec 2026, sheet 18 round 2, critic 2026-12-08_sch_18_audiomoth_ui_r1 M4; intent B17 header, D-057): the first board, before the button harness is used in the field. PROPOSED, owner to confirm
Why: the Pi 5 J2 pad voltage, pull-up and ground pad are NOT PUBLISHED (raspberry_pi_5_power.md section 9, rpi5.md concern 12). D1701 / D1704 (PESD5V0S1BL: VBR 5.5 V min, IRM 100 nA max at 5 V and 25 C, hot value NOT ON FILE, Cd 45 pF max; pesd5v0s1bl.pdf p.4) sit on PWRBTN_A / PWRBTN_B and must neither conduct nor look like a press.
1. Pi powered and running, harness to J2 soldered, J1701 plug OUT (button not connected). D1701 / D1704 REMOVED on the first board for steps 2-3.
2. VOLTAGE: each J2 pad (probe J1701.3 = PWRBTN_A, J1701.4 = PWRBTN_B, or D1701 / D1704 pin 1) to Pi GND, high-impedance meter: record V_OC. Pass: 5.0 V or less on both.
3. STIFFNESS: from each pad to Pi GND through a micro-ammeter (this IS a press: the Pi starts a shutdown; do it with the Pi halted if it reacts): record I_SC. Pass: 100 uA or more (pull-up 50 k or less at 5 V; 100 nA is then 0.1 %).
4. Fit D1701 / D1704. Pi running; read each pad again at 25 C and with the board held at 70 C (oven or hot air on the TVS, thermocouple): pass = within 2 % of the step-2 value at both temperatures, and no spurious shutdown in 10 min at 70 C.
5. Press the panel button through the full harness: a short press shuts a running Pi down cleanly; a press wakes a halted Pi; press and hold = hard shutdown (power-button.txt l.12-23).
Any of steps 2-4 failing: remove D1701 / D1704 on every board (the J2 lines stay inside the box, D-057). The pass marks (5.0 V, 100 uA, 2 %, 70 C) are bench marks, not datasheet values. References checked against the drawn sheet 18 (round 2, `out/sch/18_audiomoth_ui/net.xml`): J1701.3 / .4, D1701 (PWRBTN_A), D1704 (PWRBTN_B).

## D-085 items (added 9 Dec 2026, owner rulings D-084, agent decisions D-085). PROPOSED, owner to confirm
- **Harness continuity / polarity, every A-pack harness, before it is first plugged (U105 OUT below -0.3 V, `state/calcs/u105_out_negative.md`):** with the harness off the board, ohm-meter: pack + terminal to the Mini-Fit cavity that lands on the board's pack + pin, pack - to the - cavity, under 0.5 ohm each; + to - open; + cavity to the - pin of the board header: open. Then, harness on the pack and off the board, DC meter across the Mini-Fit: the reading must be POSITIVE on the + cavity (9.2 to 14.6 V). A negative reading = reversed harness: do not plug. The keyed Mini-Fit prevents a reversed A pack only if the harness is wired to the cavity map; this check is the protection, no part is added. The unplug-PV rule stays: PV off before any pack is plugged or unplugged.
- **NTC lead, every A-pack harness:** the NTC is 10 k +/-1 % at 25 C, B 3380 to 3435 +/-1 % (calcs/a_pack_temp_gate.md 3, the rows the worst case rests on; a looser part needs the table re-run). Return wire (J101.2 / J102.2) sleeved along its whole length (D-084 a). Ohm-meter at the GH plug at room temperature: 8 to 12 k.
- **D1201 SS54 hot leakage, board 1 (`state/calcs/d1201_leakage.md`; SS510 swap not made, its datasheet is not on file):** test a loose SS54 from the same JLC lot (ask JLC for 5 spare pieces with the order), not D1201 in circuit (SL_VIN back-feeds U1201 OUT and the rest of the board). Bench supply 14.6 V, 100 mA limit, + to the cathode (band), - to the anode, through a uA / mA meter. Diode soldered on a copper coupon on the hot plate, thermocouple on the diode body, step 25 / 70 / 85 / 100 C, 10 min dwell each: record IR. Pass: IR at 100 C under 10 mA and steady over the dwell (not rising at constant temperature); fail or a rising reading = runaway risk, report before field use.

## D-089 items (added 10 Dec 2026, schematic audits A / B / C). PROPOSED, owner to confirm
- **Harness tags first.** Before any pack or wing goes on: every plug's tag and colour matches the silk beside its header (A1 blue, A2 yellow, DOCK R green, DOCK L white; out/ORDER_NOTES.md).
- **NTC return limiter R152 / R153.** Meter J101.2 / J102.2 to GND: 22 ohm (+ meter leads). A reading of open means the part has fused: replace it and find why the return wire saw pack +.
- **Wing NTC ESD D403 / D404 / D433 / D434.** With them fitted, repeat the wing_ntc.md section 6 check (fixed 4.99 k in J402 / J432 at 25 C and 70 C): the U465 reading must not move by more than 1 %.
- **REGN through the MPPT sweep (D-089l).** On the EVM or board 1, PV on, Pi running: scope REGN (U101.24), U106.1 and TP310 while writing FORCE_SWEEP, once with ADC_EN = 0 and once with ADC_EN = 1 (continuous). Record whether REGN drops and for how long. If it drops with ADC_EN = 1, tell the mentor and keep the firmware I2C retry rule.
- **Kelvin taps (D-089a).** Charge A1, A2 and one dock at the same time; at 2 A on each path read U502 channels against a clamp meter on each pack lead. Each channel within 3 %.
- **LED ring.** With the PV0 fitted, BTN_LED high: ring visibly lit in daylight. If dim (white / green ring), change R1701 100R to 47R.

## Before sealing (added 15 Dec 2026, field audits `state/CRITIC/2026-12-15_field_operation.md` and `_field_integration.md`). Every board, in this order
1. **Pi harness orientation (field audit M2): Pi unpowered, board end of the harness unplugged.** Fit the Pi-end housing on the Pi's 40-pin header. With a meter on beep, check the free board-end plug:
   - each GND cavity (4, 5, 8, 9, 18, 19) beeps to the Pi's USB-A shell;
   - the +5 V cavities (10, 20) do NOT beep to the shell.

   A harness on rotated or shifted by a row fails one of these two checks. Fix it before anything is powered.
2. **Charger start in this board's topology (field audit M5): first board, before any other board is trusted.**
   - The charger output reaches the packs only through the U105 OV barrier and the per-pack LM74800 paths. The BQ25756 sets its loop compensation at start-up (datasheet p.21), and this topology has never run on a bench.
   - Set-up: a bench supply set to 36 V with a 3 A limit in place of the panels on J201, one A pack with its NTC on J301 / J101, and no Pi.
   - Check: the charger starts, CHG_BUS settles near 13.5 V, and current flows into the pack without the inductor singing or the input oscillating.
   - Then switch the supply off and on 10 times (a dawn every time). Repeat with the pack low, about 12.0 V.
   - If it fails, stop and keep the board out of the field: this is the station's only charger.
3. **Closed-box heat soak (field audit M5; RISKS R-011, CRITICAL, open).**
   - Set-up: the board in the closed box with the lid thermal blocks fitted. The bench supply at full charge current, the Pi under heavy CPU + NVMe load, Starlink on. Run at least 2 h, until the temperatures stop rising.
   - Thermocouples or a thermal camera on: U1201 (Starlink switch), Q101 to Q104 and L101 (charger), U101, U1001 (Pi buck), Q108 / Q109 and the four pack paths. Log the box air temperature.
   - Pass: Starlink never drops out (no thermal-shutdown cycling of U1201), and every part stays at least 20 C under its maximum after adding (45 C minus the measured box air) to its reading. Fail: a part needs more copper or air, and that is a rework decision before deployment.
4. **Pi software (`out/PI_SOFTWARE.md`).**
   - Kill the control loop: the Pi must reset within 5 s, and the six control lines must read low meanwhile.
   - Halt with an RTC alarm 5 min out: the Pi must come back by itself.
   - Pull the bench supply down through 10.4 V: the Pi must halt cleanly before the hard cut.
5. **Coat (`out/COATING.md`), then seal.**
