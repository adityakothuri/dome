p='out/sch/18_audiomoth_ui/notes18.py'
s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:70]
    s=s.replace(a,b)
rep('notes_ops.py. Round 1, 9 Dec 2026.','notes_ops.py. Round 1, 9 Dec 2026; round 2 (critic 2026-12-08_sch_18_audiomoth_ui_r1: M1, M4, L1, L8 drawing; design items stated).')
rep('"by Q1701 from BTN_LED (Pi GPIO13). One ESD diode per J1701 line. READ: this header, AT A GLANCE (top right), then NOTES 1 to 16",\n        "below, down each column, left to right."]},',
    '"by Q1701 from BTN_LED (Pi GPIO13). One ESD diode per J1701 line. READ: this header, AT A GLANCE and PROTECTIONS (top right),",\n        "then NOTES 1 to 16 below, down each column, left to right (the third column sits under the button block)."]},')
rep('"- NO PI: port OFF (R1402, AM_EN 0.39 V or less), LED OFF (R1703, gate 0.19 V or less). The button needs no firmware (J2) (notes 3, 12).",',
    '"- NO PI: port OFF (R1402, AM_EN 0.39 V or less), LED OFF (R1703, gate 0.19 V or less). The button needs no firmware (J2) (notes 3, 12).",\n        "- PI HALTED: port and LED OFF ONLY with Pi EEPROM POWER_OFF_ON_HALT=1 (STANDBY). Default 0 = WARM_STANDBY keeps 5 V and 3.3 V up,",\n        "  GPIO23 / GPIO13 state there NOT ON FILE (raspberry_pi_5_power.md l.29-41): Pi image checklist item, OPEN (notes 3, 11).",')
rep('"  J2 pad voltages (D1701 / D1704 fitted, D-057: bench check day one)."]},',
    '"  J2 pad voltages and pull-up (D1701 / D1704 fitted, D-057: day-one bench check, note 14, out/BRINGUP.md T18).",\n        "",\n        "PROTECTIONS: U1401 current limit, constant current, auto-retry (note 2, p.18); U1401 thermal shutdown 135 C min in current limit,",\n        "155 C min otherwise (p.7); U1401 reverse-voltage turn-off when VOUT exceeds VIN by 95 to 190 mV for 3 to 7 ms (p.7, p.15: slow,",\n        "not an ideal diode); U1401 UVLO 2.35 V typ (p.7, p.15); D1401 USB ESD at J1401 (note 8); D1701 to D1704 ESD at J1701 (note 14).",\n        "NOT PROTECTED: a sustained short on AM_VBUS is never ended by the board (FAULT is not read, note 7)."]},')
rep('so R1402 4.7 k holds the port OFF with the Pi off, halted, booting or unplugged.',
    'so R1402 4.7 k holds the port OFF with the Pi off, booting or unplugged, and when halted ONLY with Pi EEPROM POWER_OFF_ON_HALT=1 (default WARM_STANDBY keeps PI_3V3 up, GPIO23 state NOT ON FILE: raspberry_pi_5_power.md l.29-41; OPEN).')
rep('Charge at IOSmin: 150 uF x 5.3 V / 0.448 A = 1.8 ms, under the 3 ms minimum FAULT deglitch (p.7) [calc]. C1403 leakage 150 uA max flows only while U1401 is on.',
    "Inrush: U1401 charges C1403 in current limit, 150 uF x 5.3 V / 0.448 A = 1.8 ms at IOSmin [calc]: normal start-up, not a fault (FAULT is not read, note 9). C1403 leakage 150 uA max flows only while U1401 is on. C1403 life calc (2000 h at 105 C, p.1) NOT DONE: OPEN; keep C1403 off U1401's copper (layout).")
rep('C1402 10 uF local bulk for input transients (p.21; my addition, DC-bias curve NOT ON FILE).',
    "C1402 10 uF local bulk for input transients (p.21; my addition, DC-bias curve NOT ON FILE). C1401 alone (90 nF at -10 %) is under TI's 0.1 uF minimum (p.5): C1401 AND C1402 both at pin 1 (layout requirement).")
rep('the part cycles on its 135 C in-limit thermal shutdown (p.15, p.18) by design until the short goes or AM_EN drops.",',
    'the part cycles on its 135 C in-limit thermal shutdown (p.7, p.15, p.18) until the short goes or AM_EN drops. Nothing on the board ends a SUSTAINED short (water in the port): FAULT is not read, so U1401 keeps cycling, about (135 - 70) / 182.6 = 0.36 W average with 2.9 W peaks, in the sealed box [calc]. Firmware to drop AM_EN when the AudioMoth is absent from USB, bounded retry: OPEN (RISKS).",')
rep("the datasheet gives no do-not-float rule (p.4, p.6), but no explicit 'may be left open' either (UNVERIFIED wording).",
    "an open-drain output only sinks (p.4) and leaks 1 uA max when off (p.7), so left open it drives nothing; TI gives no do-not-float rule (and no explicit 'may be left open').")
rep('J1401.5: fifth circuit, unused, gives the header its own count (D-014).',
    'J1401.5: fifth circuit, unused, gives the header its own count (D-014); the IP67 bulkhead shell has no termination (J1401.5 could carry it to GND): OPEN.')
rep('Pin 1 on the top-entry footprint: CONFIRM.",',
    'Pin 1: footprint audit PASS for BM05B / 06B / 07B-GHS-TBT (state/footprints.md l.75-77: No. 1 at the right, signal pads at the top). PV0 terminal names per circuit: NOT ON FILE (no PV0 datasheet), harness-end map OPEN. J1701.2 (PWM LED cathode) sits beside J1701.3 (PWRBTN_A) in one cable: crosstalk into J2 not assessed (RISKS).",')
rep('(3.3 V - VF - VDS) / (R1701 + R1702): values TBD, the PV0 datasheet (LED VF / current) is NOT ON FILE (OPEN). Lit only while the Pi runs.",',
    '(3.3 V - VF - VDS) / (R1701 + R1702): values TBD, the PV0 datasheet (LED VF / current) is NOT ON FILE (OPEN; R1702 may be 0 ohm). If VF max is near 3.2 V, 3.3 V is not enough: anode from +5V_PI instead (RISKS). Lit while the Pi runs; OFF when halted ONLY with POWER_OFF_ON_HALT=1 (note 3). BTN_LED PWM frequency / duty: firmware settings, not fixed here. ONE colour on one GPIO: SPEC B17 says RGB, no D-entry yet (RISKS).",')
rep("The PV0 must be a MOMENTARY NO variant (latching = J2 held closed = hard shutdown): OPEN.\",",
    "The PV0 must be a MOMENTARY NO variant (latching = J2 held closed = hard shutdown): OPEN. Dry circuit on TIN GH contacts (jst_gh.txt l.106) and the PV0's default silver contacts: ground truth 16.1 asks gold, NOT MET (RISKS).\",")
rep('D1701 / D1704 on the J2 lines are FITTED (D-057): day one, measure both J2 pads to Pi GND; above 5.0 V on either -> remove D1701 / D1704.",',
    "D1701 / D1704 on the J2 lines are FITTED (D-057). Keep them ONLY if both day-one tests pass (out/BRINGUP.md T18; bench marks, not datasheet values): (a) VOLTAGE: each J2 pad to Pi GND, open circuit, 5.0 V or less (VBR 5.5 V min); (b) STIFFNESS: each pad's short-circuit current to Pi GND 100 uA or more (pull-up 50 k or less at 5 V), so 100 nA IRM at 25 C is 0.1 % of it, AND the pad reads within 2 % of its open value with D1701 / D1704 fitted and the board at 70 C (hot IRM NOT ON FILE, p.5 curve not read). 45 pF x 50 k = 2.3 us, far below a press [calc]. Either fails -> remove D1701 / D1704.\",")
rep('No ground pad on this sheet: probe ground at a GND pad of C1403 / C1404.",',
    'No ground pad on this sheet: probe ground at a GND pad of C1403 / C1404. No pad on PWRBTN_A / B, UI_LED_K, BTN_LED: probe J1701.3 / .4 (or D1701 / D1704 pin 1), R1702 pin 1, R1703 pin 1.",')
rep('(J1001.13 / .16 / .14 / .15); +5V_PI and PI_3V3 flagged on sheet 16, GND on sheet 11.',
    '(J1001.13 / .16 / .14 / .15; the J1001 header map is on sheet 16). +5V_PI (5 V buck and its ideal-diode FET) and PI_3V3 (the Pi\'s own 3.3 V, J1001.11) are made / brought in and flagged on sheet 16, GND on sheet 11.')
open(p,'w').write(s)
print("ok")
