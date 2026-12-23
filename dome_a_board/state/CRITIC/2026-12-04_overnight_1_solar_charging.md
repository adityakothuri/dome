NOT FIT for schematic capture of the solar / charging blocks (B01, B02, the charge paths of B03 / B04). Findings: 0 CRITICAL, 7 HIGH, 6 MEDIUM, 6 LOW.

# Independent pre-schematic audit, area 1 of 5: solar input and charging

Reviewer: independent critic subagent, 3 Dec 2026 (file dated per brief). Branch `overnight/2026-12-01`, head 34a55e6 (D-045) over 0e45888 (D-044). Read-only on the design.
Sources read: `state/intent/B01_charger.yaml`, `B02_pv_input.yaml`, `B03_hub.yaml` (charge-path and U502 lines), `_shared.yaml`; `ARCHITECTURE_V7.md`; `PLAN.md`; `DECISIONS.md` D-024..D-045; `RISKS.md`; calcs `charge_sense.md`, `charger_bq25756.md`, `pv_input.md`, `pv_cold_voc.md`, `pv_cable.md`, `energy_v6.md`, `thermal.md`; datasheet notes `bq25756.md`, `pac1954.md`, `bsc070n10ls5.md`, `srp1265a.md`, `lm7480.md`, `lm74700-q1.md`; datasheet text `refs/datasheets/txt/bq25756.txt` (SLUSEN5A) and `pac195x.txt` (DS20006539D). Mega prompt sections 1, 7, 8, 12, 16.

Severity: CRITICAL = board will not work, is damaged, or a battery is harmed in normal operation; HIGH = likely field failure, battery stress under a credible single fault, or forces a respin; MEDIUM; LOW.

---

## HIGH

### H1. A single shorted buck high-side FET (Q101) or a stuck HIDRV1 puts the PV string straight onto the pack nodes, and nothing on the board can stop it.
- Evidence: power path PV_POS -> R101 -> Q101 -> SW1 -> L101 -> SW2 -> Q104 (on in buck mode) -> CHG_OUT -> R102 -> CHG_BAT -> JP101 -> CHG_BUS -> shunts -> Dc FETs -> PK_A1 / PK_A2 / docks (`B01_charger.yaml` nets CHG_VIN..CHG_BUS, lines 273-328; `ARCHITECTURE_V7.md` line 23). The Dc controllers' EN is fed from CHG_BUS itself (`B03_hub.yaml` line 37, R316 "on whenever the charger rail is up"), and with EN low the LM74700 FET body diode still conducts (`lm74700-q1.md` line 34, CONCERN 4). Q201 cannot disconnect either: in normal polarity the string current flows source to drain, the body diode's forward direction (`pv_input.md` line 49, "Below about 13 V the body diode still carries the return current"). F201 is 10 A against a 6 A Isc and never opens (`B02_pv_input.yaml` line 19). The Pi has no CE line (CE strap is R122 to GND, `B01_charger.yaml` line 117) and an I2C EN_CHG / HIZ write does nothing to a shorted FET.
- What happens: up to the string Isc (about 6 A, ASSUMED) goes unregulated into the lowest pack, 174 % of an LF-H's 3.45 A maximum, ignoring ICHG_REG and the D-044 loop (the loop sees the over-reading, writes 2.80 A, and nothing changes). As each pack's BMS opens on cell over-voltage, CHG_BUS rises toward Voc (44 V nominal, 52 V cold): U502 PAC1954 SENSE pins are 40 V absolute maximum (`pac1954.md` section 3, p.5); C127 / C137 / C128 / C138 are 35 V polymers (`B01_charger.yaml` lines 194-199); C122-C125 are 50 V ceramics. Battery protection then rests entirely on four pack BMS boards whose datasheets are not on file.
- Why it matters: a 100 V FET on a 52 V tree-cable input with an 87.1 V TVS clamp (87 % of VDS) is the most likely part on the board to fail short after a surge. This is the classic solar-charger single fault.
- Settle it: add a second, independent over-voltage path. Cheapest that works with a current-source input: an OV comparator on CHG_BUS (trip about 15.3 V, above the 14.6 V absorb maximum of `charger_bq25756.md` section 1) that latches a 100 V N-FET crowbar across PV_POS-GND after F201. Shorting a PV string is benign (6 A x 7 mohm = 0.25 W); it resets at dusk. Alternatives: a back-to-back FET pair in the PV return driven by the same comparator. Owner decision plus a calc of the crowbar FET and comparator.

### H2. The firmware contract (ARCHITECTURE_V7 / PLAN) omits the BQ25756 register writes the hardware depends on, and the chip loses every host setting at each dawn.
- Evidence:
  - The V7 firmware list (`ARCHITECTURE_V7.md` lines 41-47, `PLAN.md` lines 35-49) writes only ICHG_REG, EN_ICHG_PIN, WD_RST / WATCHDOG. It does not write EN_TERM, ITERM, IPRECHG, VBAT_LOWV, EN_CHG_TMR, EN_PFM or EN_MPPT. Those writes were listed in `pack_isolation_a3.md` line 172 and `pack_isolation_a1.md` line 251 but were not carried into V7.
  - EN_TERM POR = 1, not reset by watchdog; ITERM POR 2000 mA, "Actual termination current is the lower of ITERM and ICHG pin if both functions enabled" (bq25756.txt lines 2702-2707, p.42). Once firmware clears EN_ICHG_PIN, termination is at 2.0 A of total output.
  - IPRECHG POR 4000 mA, "lower of IPRECHG and ICHG pin" (bq25756.txt lines 2671-2674, p.41). With the pin disabled, precharge is 4 A (inference: the pin no longer bounds it; confirm with TI or on the EVM). ICHG_REG does not set precharge current. Precharge runs while VFB < VBAT_LOWV, POR 71.4 % (9.6 V at hold, 10.1 V at absorb; `bq25756.md` 5.3, p.42).
  - EN_MPPT POR = 0 (bq25756.txt line 2968, p.45). Without it the input is held only at the ACUV-pin floor, 1.21 V x 1088 k / 88 k = 14.96 V (recomputed), far below the 36 V Vmp.
  - CHG_BUS is bled to 0 V every night by R143 22 k (`B01_charger.yaml` line 235; `_shared.yaml` line 9, "Dead at night"). VAC is 0 at night too. "A POR occurs when one of these supplies rises above its corresponding VOK level, while the other supply is below" (bq25756.txt line 1313, p.20): every dawn is a POR, and every register returns to default. The loop re-initialises only "at start" (`charge_sense.md` line 67); nothing detects the daily POR.
- What happens:
  1. With the loop running (EN_ICHG_PIN = 0), the charger terminates whenever total output falls under 2 A in CV: every afternoon, and whenever the Pi is halted at noon (`PLAN.md` line 42 leaves EN_ICHG_PIN = 0 through the halt). After termination the charger cannot see the packs (Dc blocks). CHG_BUS bleeds at about 4.6 V/s [calc: (14.2/22 k + 14.2/281 k)/150 uF], so it crosses VRECHG (97.6 %) in about 70 ms and restarts. The result is a continuous terminate / restart cycle, which `pack_isolation_a2.md` line 520 itself calls unverified ("relies on the restart cycle being harmless").
  2. A deeply discharged pack (CHG_BUS under 9.6 / 10.1 V, e.g. a flat dock pack plugged in while the Pi runs) gets 4 A precharge: 116 % of the LF-H maximum, 121 % of the PR-CU-R567 maximum. The loop's 2.80 A "safe total" does not limit it.
  3. After the dawn POR, EN_ICHG_PIN is back to 1 and EN_MPPT to 0. If the loop does not notice, the station runs all day at the 2.2 A pin ceiling with no MPPT. Whenever demand exceeds the panel, the string sits at the 15 V floor: about 40 % of the available power (`charger_bq25756.md` line 98). With a 7.5 A ceiling that is most of the day (7.5 A x 14 V = 105 W against about 170 W derated array at full sun only).
- Settle it: write the full init set into ARCHITECTURE_V7 / PLAN as a firmware requirement: on every PG rising edge and every read of WD_STAT / a POR marker, write EN_TERM = 0, IPRECHG <= 2.8 A, VBAT_LOWV = 55 %, EN_CHG_TMR = 0 (or a deliberate value), EN_PFM = 0, EN_MPPT = 1, then ICHG_REG, then EN_ICHG_PIN = 0. Read them back each loop. Add the restart-cycle and precharge cases to the EVM bench list.

### H3. A Pi hang drops both dock charge paths at 16 s while ICHG_REG stays at up to 7.5 A until 40 s: the whole charger output steps onto the two A packs for about 24 s.
- Evidence: Pi watchdog at most 16 s, after which "the 2.7 k pull-downs drop both dock charge lines" (`ARCHITECTURE_V7.md` line 44). Charger watchdog 40 s (bq25756.txt lines 2751-2757, p.42); only then are ICHG_REG and EN_ICHG_PIN reset (lines 2554, 2863-2867, p.39, p.44). ICHG_REG up to 7.50 A, top 7.80 A (`charge_sense.md` line 60). Exception 11 (`PLAN.md` line 61; `charge_sense.md` line 76) says only "a coincident load trip or pack unplug" can push one path toward the total. That is wrong: the Pi reset itself switches the docks off, every time, inside the 40 s window.
- Numbers [calc]: about 24 s with 7.8 A shared by A1 / A2. Equal split = 3.9 A each, 113 % of 3.45 A. With A2 near full, in CV, too hot or with its BMS open, up to 7.8 A into one LF-H = 226 % of its maximum (about 1.7 C on 4.5 Ah). This repeats on every Pi hang, kernel panic or forced watchdog reset in daylight.
- Second, smaller ordering fault: "The charge service drives P1_CHG_EN / P2_CHG_EN low first on start" (`ARCHITECTURE_V7.md` line 44; `PLAN.md` line 47) and only then writes 2.80 A (`charge_sense.md` line 67). If the service restarts with the charger still in host mode at 7.5 A, dropping the docks first makes the same step for the time between the two writes.
- Why it matters: this breaks the owner's 90 % per-pack rule (D-044) by more than 2x in a predictable failure mode, not a corner case.
- Settle it: (a) reverse the start order: write ICHG_REG = 2.80 A, read it back, then drop the dock lines. (b) Hardware limit that follows the Pi within milliseconds: keep EN_ICHG_PIN = 1 always, and raise the pin ceiling with a FET-switched resistor in parallel with R114 (the removed Q106 arrangement), driven through a retriggerable monostable from a loop heartbeat GPIO. A hung or reset Pi then drops the hardware ceiling to 2.2 A at once. Keeping the pin enabled also keeps ITERM / IPRECHG at 10 % / 20 % of the pin (fixes part of H2). (c) Or cap ICHG_REG at 2 x 3.00 A whenever any dock is on and accept the one-pack case. Owner decision; whichever is chosen, rework exception 11.

### H4. The board's central operating mode has never been run: a BQ25756 charging into a rail that has no battery on it, behind ideal diodes, starting from 0 V every dawn.
- Evidence: "Status: the battery circuit stays UNVERIFIED until the BQ25756EVM bench afternoon" (`DECISIONS.md` D-028, line 300). `ARCHITECTURE_V7.md` line 3: "no bench test of the battery circuit". The bench list is still owed (`PLAN.md` lines 105-113). No bench result exists in `state/` or `out/` (searched). TI's only guidance on file for battery-absent operation is two E2E forum replies (`pack_isolation_a3.md` lines 163-165), and both say EN_TERM = 0 and EN_PRECHG = 0 are needed, which V7 does not write (H2). KICHG at 22.6 k is not specified; TI tests 10 k, 5 k and 3.33 k only (`bq25756.md` 5.2, p.8). The pin's ITERM at 22.6 k is 0.22 A [calc], under the 0.25 A register minimum, with +/-50 % accuracy at 0.25 A (bq25756.txt lines 539-543, p.9).
- Why it matters: one spin, no fallback charger (H5). If the converter is unstable or hiccups with this output arrangement, the board cannot charge, and the fix is a topology change.
- Settle it: run the EVM afternoon before capture, not after. Cases: an LM74700 + FET between the EVM output and one, then two packs; dawn start from 0 V with R143; EN_TERM default vs 0; pin-only mode at 22.6 k (measure ceiling, ITERM, IPRECHG); ICHG_REG step response time; MPPT on with a current-limited output.

### H5. Two single points of failure stop all solar charging with no field remedy: one broken NTC wire, and no usable external-charger fallback.
- Evidence: an open A1 NTC (J101, one JST GH 2-wire lead taped to the pack) reads cold and suspends all charging. Firmware may never clear EN_TS (`DECISIONS.md` D-040 item 3, line 382; `PLAN.md` line 46, exception 13 "needs a field visit"). The external-charger fallback demanded by mega prompt 16.4 has no working answer: the GV-5 cannot take the series string (`RISKS.md` R-013, lines 38-39). TP112 / TP203 carry STOP notes (`B01_charger.yaml` line 228, `B02_pv_input.yaml` line 39). Exception 13 and D-040 are agent's picks, not signed by the owner.
- Why it matters: mega prompt 7 item 13c: "if this part is dead on arrival, can the board still deploy? If no, flag HIGH". A pulled or chafed NTC lead in a sealed remote box ends the station in about one to two days of load. A dead BQ25756 stage at bring-up ends deployment.
- Settle it: (a) let firmware fall back on TS open. For example, allow EN_TS = 0 with ICHG_REG <= 2.80 A only when the TS ADC (REG0x37) reads above the open-circuit level AND a second temperature source on the same pack agrees. That needs A2's tap (CHG_TS2_MID) or a second A1 sensor on an ADC; today it has no reader. (b) Pick a fallback charger rated for a 60 V string with a common-negative topology, put its manual on file, and draw the pads for it, or record the owner's explicit acceptance of no fallback.

### H6. In the enclosure as modelled, the pack spends the sunny hours above the 45 °C charge cut-off, and the energy budget does not count this.
- Evidence: `RISKS.md` R-011 (CRITICAL, OPEN, lines 22-23): "inside air about 72 C on a typical 45 C day, battery A above its 45 C charge limit most of the time". TS divider: hot suspend at 45.2 °C for A1 (`charger_bq25756.md` line 161; recomputed 44.9 °C with B = 3435). U102 for A2: about 43.8 °C [calc from R146-R148 and R144 / R145+R154]. Either one stops all charging, docks included (exception 13). `energy_v6.md` line 40 harvest model: "half-sine irradiance ... clipped at ceiling x 13.5 V". It has no temperature-suspend hours and no warm-band derating (M1). The 646 Wh/day of D-044 assumes charging at the hottest hours.
- Why it matters: the hours of strongest sun are the hours the box is hottest. If the pack crosses 45 °C at midday, the 7.5 A ceiling is worthless and the station runs on morning / evening harvest only.
- Settle it: measure pack temperature in a heated mock-up or the real shell in sun (R-011 already asks for this, a one-day test). Re-run `energy_v6.py` with suspend hours from that measurement. If it bites, the fixes are mechanical (pack placement, shading, venting), not on this board.

### H7. PV surge protection is incomplete for a long tree cable: no arrester chosen, the common-mode path not analysed, and the board TVS exceeds the charger's absolute maximum at its full rated pulse.
- Evidence: D201 5.0SMDJ54CA clamps 87.1 V at 57.5 A against the 85 V absolute maximum of VAC / ACP / ACN / SW1 (`pv_input.md` lines 29, 34; `bq25756.md` section 3, p.6). It holds 85 V only to 52 A at 25 °C and 41 A at 85 °C. The external arrester is required but not chosen, and the coordination is "an open item, not a pass" (`pv_cable.md` lines 43-48; `RISKS.md` R-016, lines 55-56; PLAN exception 19). D201 is line-to-line only. PV- is tied to board GND through Q201's channel / body diode, and the board has no earth (`pv_cable.md` line 48). So a common-mode surge on both conductors lifts the whole board, battery bus and Pi against the enclosure, the Starlink cable and anything earthed. Nothing on file analyses that path.
- Why it matters: lightning-induced surge on a long cable through trees is the most likely way this charger dies in the field. H1 is what follows a Q101 short.
- Settle it: pick the arrester (type for floating DC PV, Uc >= 57.2 V, Up and V-I curve on file). Compute the line-to-line coordination with the real lead length. Write the common-mode case: where the arrester's earth goes, what insulation and clearance the board-to-enclosure path has, and whether a board-side Y-capacitor or clamp to a chassis point is wanted.

---

## MEDIUM

### M1. The JEITA warm band starts at 32 °C, so in Salonga the charge voltage is cut to 97.6 % most of the day, and the design files contradict each other on what firmware should do.
- Evidence: T3 warm = 44.75 % of REGN = 32.4 °C (`charger_bq25756.md` line 160; recomputed 32.2 °C). JEITA_VSET POR = 10b = 97.6 % of VFB_REG (bq25756.txt lines 3024-3029, p.46). Hold becomes 13.15 V and absorb 13.86 V [calc]. `charger_bq25756.md` line 163: "Firmware should clear EN_JEITA". `PLAN.md` line 46 / D-040: "Leave the TS thresholds and JEITA at their power-on values".
- Why it matters: a 13.15 V no-firmware hold barely charges LiFePO4. Absorb never reaches 14.2 V when warm.
- Settle it: one rule. Either clear EN_JEITA (T1 / T5 suspend stays, p.27), or write JEITA_VSET = 11b (100 %) on each init (H2 list). Then delete the contradicting line.

### M2. The MPPT full sweep and the 100 ms ICHG loop interfere, and the outcome is untested.
- Evidence: the sweep "measures charge current output at each setting" and writes VAC_MPP (`bq25756.md` 5.6, p.29-30). The D-044 loop changes ICHG_REG every 100 ms (`charge_sense.md` lines 66-71). When output is capped by ICHG_REG, the measured current is flat over a range of input voltages. The sweep may then hold VAC_MPP below Vmp, and when the loop later raises ICHG_REG the input stays regulated at that low VAC_MPP until the next sweep (3 to 20 min). `bq25756.md` concern 9 lists the sweep behaviour as unclear.
- Settle it: freeze ICHG_REG while MPPT_STAT = 10 (sweep running). Set VAC_DPM to a sane floor (e.g. 26 V for the series string) so a bad VAC_MPP cannot fall far. Bench it on the EVM with a PV simulator.

### M3. The 646 Wh/day harvest figure assumes the diode-OR bank accepts 7.5 A; nothing shows it does.
- Evidence: CHG_BUS sits one path drop above the LOWEST pack. A pack only takes current once CHG_BUS exceeds its own voltage plus drop. The loop caps the lowest pack's path at 3.00 A (`charge_sense.md` line 61, "With all four packs taking charge"). LiFePO4 packs at different charge sit within tens of mV of each other on the plateau, so the split depends on pack resistance, which is NOT ON FILE (`charge_sense.md` line 96). `energy_v6.md` line 40 clips only at the ceiling. It has no acceptance limit when packs are full, no warm-band voltage cut (M1) and no suspend hours (H6).
- Settle it: bench "two real packs at different charge" is already listed (`PLAN.md` line 109). Run it before trusting D-044's harvest. Until then carry the 3.0 to 6.0 A range in the energy table.

### M4. No rule ends absorb, and the SPEC's termination method no longer exists.
- Evidence: SPEC 1.5 "EN_TERM = 0 (MCU ends charge using INA228)" (`SPEC.md` line 141). The INA228 shunt R501 is between BAT_BANK and VBAT_SYS and sees load current only (`B01_charger.yaml` line 230 TP112 note; `_shared.yaml` line 5). CHG_VABS is "high = absorb" (`_shared.yaml` line 30). No document says when firmware drops it.
- Why it matters: a firmware that leaves VABS high keeps four packs at 14.2 V (3.55 V/cell) all day, every day. Ageing, and stress on any imbalanced cell.
- Settle it: a written absorb-exit rule on the PAC1954 path currents (e.g. all active paths under C/20 for 10 min, or a time cap), plus a re-entry rule. Record PWR-002 / SPEC wording for the owner.

### M5. The ACOV window sits 0.6 V above an assumed cold Voc, and the "60 V MAX" label contradicts it.
- Evidence: ACOV 52.37 V minimum (IC spread), 52.26 V with 0.1 % resistors (recomputed from 1.184 V x 1088 k / 24.6 k). Design cold Voc 51.64 V rests on a 46.0 V Voc and an ASSUMED -0.35 %/°C (`pv_cold_voc.md` lines 3-10). The panel datasheet is not on file (`RISKS.md` R-002, R-016.4). D-045 item 6 / R-016.2: the label "PV SERIES STRING, 60 V MAX" exceeds ACOV and D201's 57.9 V cold breakdown.
- Why it matters: a panel with a slightly worse coefficient locks the charger out on cold dawns at the Dallas burn-in. The label invites a string the board cannot use.
- Settle it: get the panel datasheet. Re-run `pv_cold_voc.py`. Change the label to the design value (about 55 V) with the owner.

### M6. L101 runs at 135 °C worst case, inside the 20 °C margin mega prompt 16.5 requires, and next to 105 °C-class polymer capacitors.
- Evidence: `thermal.md` line 30: L101 SRP1265A at the Pi ceiling, 36 V in, 113 / 135 °C against a 150 °C maximum, verdict "ok". The FET rows on the same table carry "150 (limit 130)" (lines 26-28); the inductor row does not apply the limit. 16.5: "Junction temperatures must stay >= 20 °C below each part's maximum". The SVPF ripple rating is given for <= 105 °C (`bulk_caps.md` line 33).
- Settle it: apply the 130 °C limit to the inductor row. Re-run at the 7.80 A ceiling. Either lower the ceiling, pick a lower-DCR inductor inside the L/DCR window (0.05 to 1.26 uH/mohm, `bq25756.md` concern 15), or keep a minimum spacing to C127 / C137.

---

## LOW

- **L1. Absorb-to-hold step trips BAT_OVP.** 14.205 / 13.476 = +5.4 % against the 102.5 to 105.5 % OVP band (`bq25756.md` concern 7, p.11). The converter stops and the 16 mA IBAT_LOAD sinks from SRN until CHG_BUS bleeds down. Harmless but it raises a fault flag and INT. Firmware should expect it or step VFB_REG down first.
- **L2. U102 hysteresis depends on A1's temperature.** R156 / R157 feed back from CHG_TS, which carries A1's NTC divider, not a rail (`B01_charger.yaml` lines 258-259). Hysteresis computed [calc] about 16 mV to 51 mV depending on A1. Own circuit; bench as the note says.
- **L3. The BQ25756 is fully unpowered on I2C bus A every night** (VAC = 0, SRN = 0). Whether its SDA / SCL load the bus with no supply is not stated; the 1 uA leakage row is for a powered part (`bq25756.md` 5.12, p.13). Night reads of U501 / U465 depend on it. Bench: bus levels at night with the Pi on.
- **L4. REGN gate-drive budget at a 52 V cold dawn** is 1.08 to 1.12 W against the 1 W SOA basis (bq25756.txt line 1391; `RISKS.md` R-016.3). It counts four switching FETs; in buck mode only Q101 / Q102 switch, so the real figure is likely about half. Bench REGN current at 52 V.
- **L5. Dock charge at 2.85 A is 2.16 x the PR-CU-R567 standard 1.32 A** (`charge_sense.md` line 53). Inside the owner's 90 % of maximum; cycle life at that rate NOT FOUND. Firmware constant; the owner may want the standard rate.
- **L6. Checker message misattributes a fault.** Seeding U101.33 (VAC) onto CHG_VIN makes R1 report "U101.29 / U101.30 reach the wrong ends of R101" (an ACP / ACN swap). The real fault, a moved VAC pin, shows only in the R4 divider lines. Caught, but a reader would fix the wrong thing. Also outside this area but in B01: C101-C107 are 12 mm tall against the 8 mm limit (`B01_charger.yaml` line 149), still open with CAD.

---

## What I verified and found correct

- U101 pin map, all 37 pins, against bq25756.txt Table 4-1 (lines 143-321): pin numbers and functions in `B01_charger.yaml` nets match. Gate mapping Q101 HIDRV1 (27), Q102 LODRV1 (25), Q103 LODRV2 (21), Q104 HIDRV2 (19) is correct. NC pins 15, 16, 31 left floating as required. CE strapped (never floats). ICHG, ILIM_HIZ and FSW_SYNC have resistors to PGND. ACUV / ACOV divider is referenced to pin 33. FB bottom returns to FBG. EP to PGND. INT / STAT / PG left open: acceptable for open-drain outputs (no do-not-float rule in the table).
- U502 PAC1954 pin map against pac195x.txt Table 3-1 (lines 1077-1120): all 17 pins as `pac1954.md` states. SENSE+ on the CHG_BUS (supply) end, SENSE- on the FET (load) end, for all four channels. ADDRSEL to GND = 0010 000 = 0x10 (Table 6-1, line 2135). SLOW and GPIO/ALERT2 default to inputs, so tying them to GND is legal. PWRDN to PI_3V3.
- Recomputed: hold 13.476 V, absorb 14.205 V (R110 / R111 / R112 with RFBG 33 ohm). ACOV 53.07 V typ, 52.37 V min. ACUV 13.60 V. Input floor 14.96 V. ICHG pin 2.10 / 2.21 / 2.32 A. Pin ITERM 0.22 A, IPRECHG 0.44 A. A1 TS window 0.6 / 44.9 °C, warm band 32.2 °C (B = 3435 assumed). A2 comparator window 0.9 / 43.8 °C. Inductor ripple 5.0 A p-p at 53.45 V / 14.6 V / 212 kHz. All agree with the calc files to within rounding.
- Watchdog behaviour: ICHG_REG and EN_ICHG_PIN are reset by WATCHDOG (lines 2554, 2863-2867). EN_TERM, ITERM, IPRECHG, EN_MPPT and JEITA_VSET are not.
- Night isolation: with CHG_BUS dead, the Dc body diodes (source on CHG_BUS, drain on the pack) block pack-to-CHG_BUS current. EN_REV POR 0 and reset by watchdog. No battery backfeed path to PV found in the netlist.
- Reverse PV polarity: Q201 off, D201 (bidirectional, 54 V) not conducting at 52 V. Consistent with `pv_input.md` section 3.

## What I could not verify

- Any bench behaviour: battery-absent regulation, the dawn start from 0 V, the terminate / restart cycle, KICHG at 22.6 k, ICHG_REG response time, MPPT sweep with a capped output (H2, H4, M2).
- Whether IPRECHG is bounded by ICHG_REG when EN_ICHG_PIN = 0 (datasheet silent; inference in H2).
- Pack BMS behaviour (charge OCP, OVP, response time) for LF-H1P6S4R2WRH-V1 and PR-CU-R567: no datasheet on file. Pack internal resistance, so the real charge split.
- Panel datasheet (Voc, Isc, temperature coefficient); cable length and geometry; arrester product.
- Pi 5 GPIO reset state per pin and the real kernel watchdog period (taken from `raspberry_pi_5_power.md` as written).
- PAC1954 gain error over temperature (typical only, p.6).
- BQ25756 SDA / SCL behaviour unpowered.
- Enclosure pack temperature in sun (R-011).
- Datasheets of the 0.1 % resistors (R107-R111, R146-R148, R161): working voltage and TCR not on file.

## Checks of the checkers

- Re-ran `scripts/intent_rules.py -q` on the design as committed: 32 failures {R4 3, R6 18, R8 2, R18 3, R26 6}, identical to the stored `overnight/checks/intent_rules_d045.txt`.
- Seeded five faults in a scratch copy of `state/intent/` (deleted afterwards). Each was caught:
  1. SENSE1+ / SENSE1- of U502 swapped on R317: R1, 2 lines.
  2. U502 ADDRSEL moved to PI_3V3: R3 reports 0x1F against 0x10.
  3. R114 22.6 k changed to 6.19 k (8 A pin ceiling): R4 window fail.
  4. R113 4.7 k changed to 47 k: R2 enable-net fail.
  5. U101.33 moved from PV_POS to CHG_VIN: caught by R1 and R4, with a misleading R1 text (L6).
- Not seedable by any checker on file: the firmware register contract (H2, H3), termination / precharge behaviour, MPPT interaction, and the missing over-voltage path (H1). These are topology and firmware properties outside the netlist rules. Nothing in `rules.yaml` asks "what limits CHG_BUS voltage if the converter fails short", so the rule set cannot fail on H1.

## Scores (out of 10)

- Electrical correctness: 6. Pin maps and divider maths are right. The register contract and the battery-absent mode are not.
- Protection and safety: 4. No second over-voltage path after a buck FET short (H1). Surge coordination open (H7). A per-pack limit that a Pi reset defeats (H3).
- Thermal: 5. Parts inside their maximum at 70 °C, but L101 is inside the 20 °C margin. The pack-temperature problem (R-011) is unresolved and decides the harvest.
- Manufacturability: 6. Parts in stock, but U502 stock is exactly 500, J201 is hand-fitted, and C101-C107 are over the height limit.
- Testability and bring-up: 6. Good test points and the R140 / R151 stand-ins. The EVM bench that gates the topology has not been run.
- Documentation and traceability: 7. Dense, sourced and honest about gaps, but the V7 firmware list contradicts the charger calc (M1) and dropped the init writes (H2).
- Schedule realism: 3. Capture should not start before the EVM bench (H4), the H1 / H3 hardware decisions and the H2 firmware contract. Gate 2 was 5 Dec.
