# Common-mode surge on the PV input, floating box (D-062)

Hand-written analysis, 4 Dec 2026, for `CRITIC/2026-12-04_solar_audit_pre_floorplan_handoff.md` C1. [calc] = arithmetic here; ASSUMED = not on file.
Nothing is measured or simulated in a circuit simulator. **Owner, 4 Dec 2026: there is no earth at the site.** The box, the board and every cable float.

**Update 4 Dec 2026 (D-070, D-071, critic 2026-12-04_D062_D067 M3, H3):** D205 is now the bidirectional 5.0SMDJ54CA (same clamp, reversed string still
blocked, negative PV_NEG carried by Q201's body diode). Section 3b's negative case is replaced by `calcs/pv_negative_cm.md`: D207 (FSV12100V Schottky,
PV_POS to GND) takes the negative common mode, R182 limits the VAC pins' share and R203 the D203 leg. Section 3b below is kept as written before.

Part figures: D201 / D204 5.0SMDJ54CA, D205 / D206 5.0SMDJ54A: VRWM 54 V, VBR 60.0 to 66.3 V, VC 87.1 V at 57.5 A 10/1000 us, IFSM 300 A
forward (`datasheets/5.0smdj54a.md`, `5.0smdj54ca.md`); dynamic resistance (87.1 - 66.3) / 57.5 = 0.362 ohm (`pv_surge_board.md` 2). One part holds
85 V up to 52 A at 25 C, 41 A at 85 C (`pv_input.md` 2). Q201 BSC070N10LS5: V(BR)DSS 100 V min, EAS 55 mJ, IS pulse 318 A (`bsc070n10ls5.txt` lines 93,
141). BQ25756: VAC / ACP / ACN -0.3 to 85 V to PGND, ACP - ACN +/-0.3 V (`bq25756.txt` p.6).

## 1. What "common mode" means for a floating box
With no earth anywhere, a lightning-induced voltage on the PV cable drives current into the board **only** if another conductor that leaves the box sits
at a different potential during the event. On this board those are (net GND unless noted): the Starlink cable J1201 (GND and SL_OUT), the AudioMoth
leads J1401 / J1402, the dock contacts J401 / J431 on the wings, the panel button J1701, and the A pack leads (inside the box: not exposed).
The longest are the PV cable (20 to 80 m, in the trees) and the Starlink cable (to the dish, length NOT ON FILE). So the case to design for is: **the PV
pair is driven together against board GND, and the current leaves on the Starlink cable** (or the AudioMoth lead). Its size depends on the coupling of
the two cables to the strike, which is NOT ON FILE; the board's limit is stated in amps below.

## 2. Before D-062 (the audit's finding)
Between PV_NEG and GND there was only Q201; between PV_POS and GND only the input capacitors and the converter's body diodes.
- Positive event at night (Q201 off): PV_NEG rises until Q201 avalanches (100 V or more); PV_POS follows through D201 / D204 (60 to 87 V line to line):
  VAC to PGND up to about 100 + 87 V, over the 85 V absolute maximum.
- Negative event: PV_POS below GND through the Q101 / Q102 body diodes; VAC below -0.3 V.

## 3. With D205 (across Q201) and D206 (PV_POS to GND): where the current flows

### 3a. Positive (PV pair driven ABOVE board GND)
| Time | PV_NEG to GND | PV_POS to GND (= VAC to PGND) | Current path on the board |
|---|---|---|---|
| Daylight (Q201 on, gate at 12 V) | Q201 channel, 7 mohm (11.6 mohm hot): about 0 V | D206 directly, and D201 / D204 to PV_NEG then Q201: three TVS in parallel to GND | PV_NEG -> Q201 -> GND; PV_POS -> D206 -> GND and PV_POS -> D201 / D204 -> Q201 -> GND; out on the Starlink / AudioMoth GND |
| Night (Q201 off) | D205 clamps: 60 to 66.3 V breakdown, 87.1 V at 57.5 A, under Q201's 100 V | D206 alone (the D201 / D204 + D205 series path needs 120 V or more) | PV_NEG -> D205 -> GND; PV_POS -> input capacitors (first few mC), then D206 -> GND |

VAC to PGND [calc]: night, D206 alone: under 85 V up to 52 A (25 C) / 41 A (85 C), 87.1 V at 57.5 A (5 kW rating). Daylight, three parts sharing,
worst breakdown spread: about 140 A at 25 C before 85 V (two-part figure 98 A from `pv_surge_board.md` 2, plus D206's 52 A less the spread, rounded
down). The input capacitors (84 to 125 uF, `pv_negative_surge.md` 2) swallow a 10/1000 us surge of about 3 A peak whole at 36 V before any TVS
conducts; they do not change the clamp level of a larger one.

Q201 at night: D205 holds its drain at 87.1 V max (87 % of 100 V) for currents up to 57.5 A; avalanche energy is no longer relied on.

### 3b. Negative (PV pair driven BELOW board GND)
- PV_NEG: Q201 body diode and D205 forward (IFSM 300 A, 8.3 ms): about -1 V.
- PV_POS: D206 forward (IFSM 300 A) beside the Q101 / Q102 body-diode pair (two drops): about -0.8 to -1.2 V for the pulse.
- **VAC sits below its -0.3 V absolute minimum for the pulse.** No diode holds -0.3 V at amps (a Schottky is 0.5 V or more at tens of amps). D206 takes
  most of the current away from the converter FETs and the VAC pin's own structure; how much the pin takes is NOT IN THE DATASHEET. Residual (exception 19),
  the same as the negative line-to-line case of `pv_negative_surge.md`.

### 3c. What fails first, and how
- Above 57.5 A (10/1000 us) per part the TVS are past their rating; the 8/20 us rating of the Brightking parts is NOT IN THE DATASHEET.
- D206 failing short: PV_POS on GND. In sun the string drives up to its 6 A Isc through D206 and Q201; F201 (10 A) does not open. A dead short dissipates
  little; a resistive failure can take up to the string's power (RISKS R-021, exception 9). The charger stops (VAC under ACUV): the Pi sees no charge
  and raises the 'PV input fault: unplug the PV at the isolator' alarm (ARCHITECTURE_V7).
- D205 failing short: Q201 is bypassed: reverse-polarity protection lost, no heat in normal polarity. Bench / field check: TP202 to GND reads 0 ohm.
- D201 / D204 failing short: the string is shorted at 6 A (as before, `pv_input.md` 2).

### 3d. Placement consequences (`state/placement/NEW_PARTS_D061.md`)
- D205 within 5 mm of Q201's drain and source pads; D206 beside D201 / D204 with its anode on the same GND copper as Q201's source and the PV-side polymers.
- The common-mode current then leaves through the board's GND copper towards J1201 / J1401: keep the inner GND plane solid between the PV corner and
  those connectors (it already is in V17); do not route the surge through a narrow GND neck.

## 4. Why no earth terminal, GDT or bond (an option considered and withdrawn after the owner's ruling)
- There is no earth to connect it to.
- Had there been one: a GDT from board GND to earth fires at 420 to 780 V DC (Brightking 4532-601-LF, `refs/datasheets/gdt_4532_brightking.pdf`),
  after which the board's 60 to 87 V clamps sit in parallel with any arrester's 0.5 to 0.6 kV and would carry the surge; and a PV conductor faulted to
  earth in the trees could hold the GDT arc with the string's 52 V at up to 6 A (DC holdover voltage NOT IN THE DATA SHEET). A hard bond turns that same
  insulation fault into an undetected 6 A string short. A floating string with a floating board avoids both.

## 5. The arrester (D-055 pick) without an earth
The Bourns 1440-PV-48-D protects + and - to PE. With PE unconnected only its two elements in series act line to line, at about 1.2 kV
(`pv_spd_candidates.md` 3): far above the board TVS (60 to 87 V), so it never protects the charger and the board TVS take every surge first. It can
only spare the cable insulation and the board TVS from a direct kA hit, which the board would not survive anyway. **Not required; optional** (buy list).

## 6. Residual risk, stated plainly (PLAN exception 19)
- Common mode positive: VAC held under 85 V up to about 52 A at night / 140 A by day (25 C); beyond that the charger (single point of failure, no fallback,
  R-013) can be damaged.
- Common mode negative: VAC below -0.3 V for any surge that drives PV_POS under GND; damage threshold NOT IN THE DATASHEET.
- Line to line: as before, 98 A (25 C) / 77 A (85 C) with D201 + D204.
- The surge level the site will see is NOT ON FILE. Keeping the PV, Starlink and AudioMoth cables bundled on one route (`state/BONDING_FLOATING_BOX.md`)
  is what keeps the common-mode share small.
