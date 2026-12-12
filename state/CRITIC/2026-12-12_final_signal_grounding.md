NOT FIT to order. Findings: 1 BLOCKER, 2 MAJOR, 8 MINOR. (Domain: AUDIT_PACK 10.5, signal and grounding layout. Auditor's own geometry code on the 12 Dec board dump, cross-checked against the .kicad_pcb text. No DRC run, no design file changed.)

Coordinates are mm in the KiCad board frame (x right, y down). "Gap" is copper edge to copper edge. Scripts are in `/private/tmp/claude-501/-Users-sandhyakothuri-dome-a-board/fa51d829-b619-4cbe-b953-f02c4852bd4d/scratchpad/work/signal/`.

## 1. Findings

### S-01 BLOCKER: the board is filled and checked at 0.127 mm clearance, not 0.15 mm; 1,167 different-net gaps on the 2 oz outer layers are under JLC's 0.15 mm minimum

- Nets / refs: every net with a pour on F.Cu or B.Cu, plus 4 track / pad / via pairs.
- Measured (script `g_short.py`, all different-net copper pairs per layer; confirmed on the `filled_polygon` text of the .kicad_pcb with `rawcheck.py`):

| Layer (copper) | Pairs with gap under 0.149 mm | of which under 0.130 mm | Smallest |
|---|---|---|---|
| F.Cu (2 oz) | 1,089 (pad to pour 452, track to pour 333, via to pour 189, pour to pour 111, pad to track 2, pad to via 1, track to track 1) | 963 | 0.1271 |
| B.Cu (2 oz) | 78 (via to pour 57, track to pour 21) | 76 | 0.1275 |
| In1.Cu / In4.Cu (0.5 oz) | 625 each (via and PTH antipads in the GND plane) | 590 each | 0.1275 |
| In2.Cu (0.5 oz) | 1 (P1_SNS_P track to P1_DC_CAP via at (121.44, 50.89), 0.133) | 0 | 0.133 |

- Examples straight from the board file text: P1_PK pour to BAT_BANK pour 0.1271 at (110.60, 54.94) F; +5V_PI to GND 0.1271 at (43.96, 120.55) F; CHG_SW2 to CHG_OUT 0.1271 at (156.14, 48.04) F; GND to VBAT_SYS 0.1271 at (33.79, 129.46) F; CHG_LINK to CHG_BUS 0.1271 at (132.36, 42.41) F.
- Not pours (these need a manual move): CHG_LINK track (1.9 mm wide) to pad C147.2 (CHG_OVP_MID) 0.135 at (131.39, 44.42) F; PI_3V3 track to pad U501.7 (GND) 0.1375 at (102.87, 27.59) F; GND track to PI_3V3 track 0.1375 at (102.87, 27.73) F; pad Q108.2 (CHG_LINK, at (132.54, 52.52)) to the CHG_OVP_MID via at (132.45, 51.50) 0.146 F.
- Rule: JLCPCB capability page, read 12 Dec 2026 (https://jlcpcb.com/capabilities/pcb-capabilities): "Min. track width and spacing (2 oz) ... Multilayer: 0.15 / 0.15 mm (6 / 6 mil)". Same figure in `state/datasheets/jlcpcb_capabilities.md` line 13. The inner layers are fine (1 oz and lighter: 0.09 mm).
- Cause (inferred from the geometry, consistent with KiCad's "later rules take precedence" and with forum reports that a custom rule beats the Board Setup minimum: https://forum.kicad.info/t/why-do-my-custom-design-rules-override-the-minimum-clearance-from-the-constraints-section/58834): `kicad/dome-a-core/dome-a-core.kicad_dru` lines 27-28, `(rule "Copper jlc: copper clearance" (constraint clearance (min 0.127mm)))`, has no condition. It replaces the net-class clearances (Default / Power / Stage 0.15, PV 0.6), the board minimum 0.15 (`dome-a-core.kicad_pro` line 151) and the 0.2 mm written in every zone (`(connect_pads (clearance 0.2))`) for every pair that no later Dome rule names. The zone filler used 0.127 and so did the DRC.
- Why the checks did not see it: `out/final/drc_final.json` and `audit_data/drc_rerun_stored.json` hold 0 clearance violations while 1,167 outer-layer pairs measure under 0.149 mm. The DRC cannot fail between 0.127 and 0.15 mm. The claims "Default class track / clearance are already 0.15 / 0.15" (DRU comment, D-095a) and "0.15 used (board net-class minimum)" (D-088) are not true of the fabricated copper.
- What fails in practice: the Gerbers break the fab's published 2 oz limit at more than a thousand places. JLC either stops the order with an engineering question (the usual outcome; the fix then has to be made anyway, after the order date), or builds 70 um copper with 5 mil gaps outside its stated process window, where a bridge between two battery pours or a pour and a pad is a scrap board at e-test at best. One order, no second spin: do not send this as it is. I could not verify which of the two JLC would do.
- Suggested fix: add an unconditional rule after the `copper:end` marker and before the Dome rules, for example `(rule "Dome: 2 oz floor" (constraint clearance (min 0.15mm)))` (0.2 mm if the pours allow it; the zones already ask for 0.2). Do not edit inside the Copper block: it is overwritten. Refill all zones, run the DRC, move the 4 track / pad pairs listed above, then re-run gate.py and the neck checks because every pour edge moves by 0.02 to 0.07 mm. Fix S-02 in the same edit.

### S-02 MAJOR: PV-side copper sits 0.127 to 0.2 mm from GND and low-voltage copper on the outer layer in 21 places outside the U101 exception; the "PV class 0.6 mm baseline" of D-054 / D-079 is not in force

- Same cause as S-01: no DRU rule covers PV class against Power class (GND is Power class) or Stage class, so those pairs fall to the 0.127 mm rule. The PV net-class clearance of 0.6 mm (`dome-a-core.kicad_pro`) is overridden.
- Measured (script `e_pv2.py`; F.Cu, outside the U101_FANOUT area, pads of one footprint excluded; voltage is the PV string, 52 V cold open circuit and 87.1 V at the TVS clamp per `state/DECISIONS.md` lines 465-467):

| PV-side copper | Other copper | Gap mm | At |
|---|---|---|---|
| pad C117.1 (CHG_ACN) | GND pour | 0.127 | (180.23, 30.14) |
| pad C116.1 (CHG_ACP) | GND pour | 0.127 | (182.85, 30.48) |
| pad D111.1 (CHG_ACP) | GND pour | 0.127 | (180.55, 33.87) |
| pad R103.2 (CHG_ACP) | GND pour | 0.127 | (177.36, 37.08) |
| pad C132.1 (CHG_SNB1) | GND pour | 0.127 | (190.62, 43.85) |
| pad D110.1 (CHG_VACP) | GND pour | 0.127 | (177.50, 31.09) |
| pad R107.1 (CHG_VACP) | GND pour | 0.127 | (185.75, 40.74) |
| pad R182.2 (CHG_VACP) | GND pour | 0.127 | (181.13, 31.77) |
| CHG_VIN pour | pad C108.2 (GND) | 0.127 | (184.43, 63.72) |
| CHG_VIN pour | pad C112.2 (GND) | 0.127 | (186.31, 57.06) |
| PV_POS pour | pad D207.2 (GND) | 0.127 | (196.34, 96.90) |
| PV_POS pour | pad R109.1 (CHG_ACOV, about 1.2 V) | 0.137 | (184.19, 32.03) |
| CHG_ACN track, CHG_VACP track and via, CHG_ACP track | GND pour | 0.150 to 0.151 | (180.36, 29.83), (176.64, 30.21), (176.32, 29.64), (182.24, 31.48) |
| CHG_VIN pour, CHG_SW1 pour, PV_POS pour | GND pour | 0.150 to 0.155 | (185.14, 63.87), (195.22, 42.69), (180.19, 34.85) |
| CHG_ACN via, CHG_SW1 via | GND pour | 0.189, 0.196 | (182.61, 37.31), (189.52, 44.81) |

- Rule: the project's own basis. DRU comment: "PV class baseline 0.6 mm (IPC-2221B B2)"; D-054: 1.0 mm PV to signal. IPC-2221B Table 6-1, 51 to 100 V row, as reproduced at https://philipmcgaw.com/creepage-and-clearance/ (not checked against the IPC document itself): B2 external uncoated 0.6 mm, B4 external under permanent polymer coating 0.13 mm, A6 uncoated component termination 0.5 mm. Eleven of the 0.127 mm gaps have a solder pad on one side, which the mask does not cover, and 0.127 mm is under even the coated figure.
- What fails in practice: nothing at power-up; 52 V does not break down 0.127 mm of laminate. The risk is slow: flux residue plus condensation in a hot, humid, unattended box grows a leakage path between a PV-voltage pad and GND. The source behind it is a solar string that delivers about 6 A into a fault and cannot blow the 10 A fuse. That is the failure D-054 was written to prevent. The DRC reports 0 because the 0.6 mm rule does not exist for these pairs.
- Suggested fix: with the S-01 edit add `(rule "PV baseline 0.6" (constraint clearance (min 0.6mm)) (condition "A.hasNetclass('PV') && !B.hasNetclass('PV')"))` before the D-079 exemption rules (later rules win, so the exemptions still apply), refill, and clear the DRC errors that appear at the places above. If a place cannot reach 0.6 mm, record it as a named exception with its voltage, the way D-088 does.

### S-03 MAJOR: U1001 (TPS56837, Pi 5 V buck) gets its whole input current through one via and a 0.4 mm half-ounce inner track, has no capacitor on its VIN copper, and has no ground via at PGND

- Refs / nets: U1001.8 VIN (VBAT_SYS), U1001.9 PGND, U1001.3 AGND, C1010, C1007, C1008, C1009, C1015.
- Measured (scripts `a_decap.py`, `near.py`; the three segments and the via are confirmed in the .kicad_pcb text, lines 130007-130433 and 130340):
  - The F.Cu VBAT_SYS island that holds pad U1001.8 is 5.32 mm2, bounds x 30.47 to 33.66, y 127.74 to 130.48. It holds that pad and one via, (32.752, 128.911), 0.85 / 0.3. Nothing else.
  - From that via the only copper is In2.Cu, 0.4 mm wide, (32.752, 128.911) to (31.251, 127.41) to (29.063, 127.41): 4.31 mm, to the via at (29.063, 127.41). There the path splits: F.Cu 0.4 mm, 1.06 mm long, to C1010.1; and B.Cu 0.4 mm, 2.81 mm long, to the 3.2 mm B.Cu track at (27.0, 125.61), which reaches the 10 uF row through the 7 vias at (23.5 to 25.5, 119.5 to 121.5).
  - Route length from VIN pin to each capacitor: C1010 (0.1 uF) 6.58 mm with 2 vias; C1009 / C1008 / C1007 (10 uF each) 19.2 / 17.3 / 15.7 mm with 3 vias. The pad of C1010 is 0.83 mm from the pin, but C1010 is mounted the wrong way round for a direct joint: its VBAT_SYS pad (x 29.67 to 30.57) sits above the PGND pin (x 29.94 to 30.34) and its GND pad (x 31.22 to 32.12) sits above the VIN pin (x 31.10 to 32.15).
  - PGND pin 9 reaches the first GND via, (33.2, 130.0), after 5.77 mm of copper, the first 2.2 mm of it a 0.3 mm track, (30.139, 128.846) to (31.669, 127.316). AGND pin 3: 7.09 mm. The F.Cu GND patch under the IC (4.4 mm2, x 26.7 to 30.6, y 128.3 to 131.5) has no via. GND pads of C1007 / C1008 / C1009: 8.62 / 6.70 / 5.10 mm from the nearest GND via.
- Datasheet: TPS56837, SLVSGM3B. Page 3: VIN "Connect the input decoupling capacitors between VIN and PGND". Page 23, layout guidelines: 2 "Make VIN and PGND traces as wide as possible"; 3 "Put at least two vias for PGND pad"; 4 "Place the input capacitor ... as close to the device as possible"; 5 "Provide sufficient vias for the input capacitor and output capacitor"; 11 keep the FB node small (here 12.8 mm with 2 vias). Page 4: VIN absolute maximum 32 V, SW 35 V for under 10 ns.
- Numbers: In2 copper is 0.0152 mm thick (board stackup), so the neck is 0.4 x 0.0152 = 0.0061 mm2, 12.2 milliohm over 4.31 mm at 20 C. No capacitor sits on the pin side of the neck, so it carries the pulsed switch current, Iout x sqrt(D). At the SPEC load (5.1 V, 5 A, SPEC line 21) and 12.8 V in: 3.2 A rms, 520 A/mm2, 122 mW in a 1.7 mm2 inner trace; at 10.5 V in: 3.5 A rms, 148 mW (more when hot). One 0.3 mm via carries the same 3.2 to 3.5 A against the 1 to 2 A per via that the project's own checklist uses (ONLINE_CHECKLIST P-03). At a typical 1 to 2 A Pi load the loss is 5 to 20 mW. My estimate of the loop inductance from the pin to the 0.1 uF is 5 to 6 nH and to the 10 uF row 9 to 12 nH (a normal layout is 1 to 2 nH); with an assumed 1 A/ns edge that is a 5 to 6 V spike on VIN to PGND at each edge, on top of up to 14.6 V. This is inside the 32 V rating. The temperature rise and the edge rate are estimates, not measured.
- What fails in practice: probably nothing at a light Pi load. At the 5 A the SPEC asks for, the only feed of the Pi supply is a single via and an inner hairline running several times above normal current density, inside a hot enclosure, with strong ringing on VIN and SW, and the IC has no ground return to the plane next to it. It is the Pi's only supply, and it cannot be reworked on a built board (the neck is on an inner layer).
- Why the gate did not see it: `scripts/d099_power_paths.py` lines 27-31 treat only Q / F / J / L / NT / D parts and milliohm resistors as current-carrying pads. IC pins and capacitors are never tested, so `out/final/d099_power_paths.txt` ("nets split: 0 (WMIN 0.80 mm ...)") says nothing about U1001.8.
- Suggested fix: turn C1010 by 180 degrees so each pad joins the IC pin below it on F.Cu; bring the 3.2 mm B.Cu VBAT_SYS track under the VIN island and join it with 4 or more 0.85 / 0.3 vias (or re-pour VBAT_SYS on F.Cu from the 10 uF row to pin 8); put 2 or more GND vias at the PGND pad and one at each of C1007 / C1008 / C1009 / C1015 pad 2. Then add "U" pads to the d099 pad filter and re-run it.

### Minor findings

- **M-01 Floating copper beside U502.** Two CHG_BUS fill fragments on F.Cu touch no pad, via or track: 0.233 mm2 at x 88.65 to 89.11, y 26.16 to 26.88, 0.128 mm from the P2_SNS_N track; and 0.297 mm2 at x 88.55 to 89.14, y 28.93 to 29.70, 0.128 mm from pad U502.12 (A1_SNS_N). These are the two isolated_copper DRC warnings. They are floating copper, not unconnected fragments of a live pour. No electrical effect; on 2 oz copper at a 0.128 mm gap they are a place where an etch bridge can form at a sense pin. Delete them (zone keep-out or a fill that removes islands).
- **M-02 Clamps and filters that are not at the connector.** USB D- : D1401.3 is 14.7 mm of track from J1402.2 and 31.0 mm from J1401.2, on a side branch; D+ is 8.0 / 11.2 mm. Button / LED connector J1701: D1701 8.7 mm (good), D1703 15.3 mm through 2 vias, D1702 28.6 mm through 2 vias, D1704 55.9 mm through 2 vias. A-pack NTC leads: CHG_TS_LEAD is 178.6 mm of track (In2 126.1 mm) from J101.1 at (85.9, 98.5) to its 2.2 k / 10 k / zener network at (190 to 198, 30 to 41); CHG_TS2_LEAD is 151.9 mm from J102.1 to its network at (133 to 141, 22 to 29). Dock NTC clamps are right: D403 3.0, D404 5.1, D433 4.1, D434 6.7 mm, all on F.Cu, GND via within 0.8 mm. All the far ones are harnesses inside the box except the button. Move D1702 to D1704 next to J1701 if it costs nothing.
- **M-03 Kelvin pairs are not routed as pairs.** BQ25756 datasheet page 72: "run current sense traces as differential pairs, away from switching nodes". SRP: 4.5 mm on F; SRN: 16.1 mm, F then B then F. ACP / ACN run side by side for 6.3 mm of about 32 mm. PAC1954 pairs: mean plan separation 1.1 to 2.8 mm, enclosed plan area 24 to 96 mm2, and two pairs are on different layers with different reference planes (A2_SNS_P In2 / A2_SNS_N B; P2_SNS_P B / P2_SNS_N In2). INA237 pair 10 mm2. DC accuracy is not affected; switching-frequency pickup is. Each pair has its filter capacitor at the IC (C129, C115 at 1.6 to 2.2 mm; C501 at 3.3 to 5.6 mm; the PAC1954 has none). Bench: charge-current noise on all five monitors with the charger at full current, as RISKS already lists for ACP / ACN.
- **M-04 CHG_ACUV under a gate drive.** CHG_ACUV on In3 lies under CHG_LODRV1 on In2 for 2.2 mm around (173.0, 41.6), crosses it six times between (172.84, 41.97) and (173.37, 39.65), and passes 0.20 mm from the LODRV1 via for 1.4 mm at (173.4, 39.3); CHG_ACOV on B.Cu passes the same via at 0.20 mm. BQ25756 page 72 asks to keep the ACUV divider away from switching. The node is a 1 M / 130 k / 26.1 k divider with no capacitor. Estimated injection is tens of mV for about 0.2 us. Only matters if the input voltage sits at the ACUV threshold.
- **M-05 U101 fan-out, voltage.** 17 adjacent pairs inside the area carry more than 30 V (table in section 3 E). All are at 0.15 mm or more except pad D110.1 (CHG_VACP) to the GND pour, 0.127 mm at (176.30, 31.09), which is the S-02 defect at the edge of the area. Under solder mask 0.15 mm meets the 0.13 mm coated figure. The IC's own pads (BTST1 pin 26 to LODRV1 pin 25 at 0.20 mm with up to 57 V; ACP pin 30 and VAC pin 32 to the NC pin 31 at 0.20 mm) are bare by nature. For a humid site, conformal-coat the U101 area after test. No layout change needed beyond S-01 / S-02.
- **M-06 Shared and far ground vias on small parts.** C120 (REGN) and C121 (DRV_SUP) share one 0.6 / 0.3 GND via at (171.76, 41.60), 1.32 and 1.14 mm away. C113, C114, C116, C117 and D110 share the via at (179.01, 33.35): 0.81, 2.95, 4.16, 3.69, 1.81 mm. R140.2 is 9.4 mm from a GND via, R109.2 6.5 mm, R114.2 5.5 mm. Charger MLCC ground pads sit in F.Cu pours far from a via (C157.2 7.5 mm, C125.2 5.2 mm, C156.2 4.4 mm, C108.2 4.0 mm): the power-layout audit should judge those loops. Of 223 SMD ground pads the median is 1.17 mm, 28 are over 3 mm and 13 over 5 mm (9 of the 13 are the U1001 group of S-03).
- **M-07 Clean-up.** One free-ended GND track, F.Cu, 0.3 mm wide, 1.6 mm long, (93.89, 50.7) to (95.49, 50.7), by U304.7: inert, not an antenna. Ten places where a track is laid twice over itself (0 degree junction), e.g. In2 CHG_DRV_SUP at (162.895, 33.08) and (164.595, 34.78), F PI_3V3 at (92.205, 29.985) and (165.931, 23.975): harmless. Acute junctions outside any pad or pour: In2 PWRBTN_B 18.9 degrees at (42.622, 39.004); F CHG_TS1 24.5 degrees at (161.371, 26.894); F PI_3V3 45 degrees at (92.776, 29.985); F PV_Q_G 52.4 degrees at (218.14, 145.299); F GND 80.1 and 87.6 degrees at (92.15, 29.33) and (86.43, 23.39). Small etch traps on 2 oz copper; fix if cheap.
- **M-08 SL_IMON.** The 10 nF filter C1204 is 88.6 mm of track (4 vias) from ADS1115 pin 6; there is no capacitor at the pin. The reading is single-ended across about 75 mm of ground plane shared with the power returns: a few mV of offset at 10 A of plane current (my estimate from 0.57 milliohm per square for two 0.5 oz planes). Acceptable for a current monitor; note it in the firmware calibration.

## 2. What matters on this board, in one paragraph

This is a DC and low-speed power board: I2C at 100 to 400 kHz, one full-speed USB pair, two switchers at a few hundred kHz, no RF, no crystal. The two ground planes are whole. I found no short, no open and no hairline joint. The problems are (a) the rule file lets copper sit at 5 mil on 2 oz outer layers and at 5 mil from PV voltage, and nothing in the check chain can see it, and (b) one converter, U1001, whose input pin is fed through an inner-layer hairline. Everything else in this report is minor.

## 3. Coverage

### A. Decoupling, all 24 U refs

Pin functions and nets are from `audit_data/netlist.json` (same as `out/audit/netlist.xml`). "Pad gap" is pad edge to pad edge. "Route" is the shortest copper path from the IC pad to the capacitor pad (auditor's graph over tracks, pads, vias and fills). "GND via" is the copper distance from the capacitor's ground pad to the nearest GND via.

| IC | Pin (net) | Capacitor | Pad gap mm | Route | GND via at the capacitor | Verdict |
|---|---|---|---|---|---|---|
| U101 | 24 REGN (CHG_REGN) | C120 4.7 uF 0805 | 1.50 | 2.65 mm, F, 0 via | 1.32 mm to via (171.76, 41.60) 0.6/0.3 | PASS |
| U101 | 23 DRV_SUP (CHG_DRV_SUP) | C121 4.7 uF 0805 | 1.30 | 2.46 mm, F, 0 via | 1.14 mm to via (171.76, 41.60) 0.6/0.3 | PASS |
| U101 | 32 VAC (CHG_VACP) | C114 100 nF 0603 | 0.52 | 1.37 mm, F, 0 via | 2.95 mm to via (179.01, 33.35) 0.6/0.3 | PASS, far GND via (M-06) |
| U101 | 32 VAC (CHG_VACP) | C113 1 uF 1206 | 1.12 | 3.56 mm, F, 0 via | 0.81 mm to via (179.01, 33.35) 0.6/0.3 | PASS |
| U101 | 14 SRP (CHG_SRP) | C129 470 nF 0603 to CHG_SRN | 0.77 | 1.80 mm, F, 0 via | n/a (cap returns to CHG_SRN) | PASS |
| U101 | 14 SRP (CHG_SRP) | C130 100 nF 0603 | 2.57 | 4.50 mm, F, 0 via | 0.3 mm to via (167.21, 37.33) 0.6/0.3 | PASS |
| U101 | 13 SRN (CHG_SRN) | C129 470 nF 0603 to CHG_SRP | 0.77 | 1.79 mm, F, 0 via | n/a (cap returns to CHG_SRP) | PASS |
| U101 | 13 SRN (CHG_SRN) | C131 100 nF 0603 | 13.69 | 16.38 mm, F>B>F, 2 via | 0.2 mm to via (155.35, 41.67) 0.6/0.3 | PASS (second / bulk cap) |
| U101 | 30 ACP (CHG_ACP) | C115 470 nF 0603 to CHG_ACN | 0.55 | 1.57 mm, F, 0 via | n/a (cap returns to CHG_ACN) | PASS |
| U101 | 30 ACP (CHG_ACP) | C116 100 nF 0603 | 9.90 | 27.38 mm, F>In3>F, 2 via | 4.16 mm to via (179.01, 33.35) 0.6/0.3 | PASS, far GND via (M-06) |
| U101 | 29 ACN (CHG_ACN) | C115 470 nF 0603 to CHG_ACP | 1.23 | 2.15 mm, F, 0 via | n/a (cap returns to CHG_ACP) | PASS |
| U101 | 29 ACN (CHG_ACN) | C117 100 nF 0603 | 8.34 | 32.39 mm, F>In3>F>B>F, 4 via | 3.69 mm to via (179.01, 33.35) 0.6/0.3 | PASS, far GND via (M-06) |
| U102 | 8 VCC (CHG_REGN) | C139 100 nF 0402 | 1.65 | 2.25 mm, F, 0 via | 0.65 mm to via (148.88, 22.48) 0.6/0.3 | PASS |
| U104 | 8 VCC (CHG_REGN) | C152 100 nF 0402 | 1.65 | 3.41 mm, F, 0 via | 0.86 mm to via (158.65, 22.13) 0.6/0.3 | PASS |
| U106 | 1 VCCA (CHG_REGN) | C154 100 nF 0402 | 0.67 | 1.42 mm, F, 0 via | 0.8 mm to via (169.72, 25.21) 0.85/0.3 | PASS |
| U106 | 8 VCCB (PI_3V3) | C155 100 nF 0402 | 0.67 | 1.44 mm, F, 0 via | 0.97 mm to via (165.92, 26.01) 0.85/0.3 | PASS |
| U105 | 10 VS (CHG_OVP_MID) | C148 0.1 uF 0603 | 1.84 | 2.63 mm, F, 0 via | 1.51 mm to via (134.25, 43.53) 0.85/0.3 | PASS |
| U105 | 10 VS (CHG_OVP_MID) | C147 0.1 uF 0603 to CHG_OVP_CAP | 2.18 | 2.99 mm, F, 0 via | n/a (cap returns to CHG_OVP_CAP) | PASS |
| U105 | 11 CAP (CHG_OVP_CAP) | C147 0.1 uF 0603 to CHG_OVP_MID | 0.60 | 1.51 mm, F>In3>F, 2 via | n/a (cap returns to CHG_OVP_MID) | PASS |
| U105 | 2 A (CHG_LINK) | C149 0.1 uF 0603 | 6.34 | 8.87 mm, F, 0 via | 1.0 mm to via (134.25, 43.53) 0.85/0.3 | PASS (line filter, not a supply bypass) |
| U304 | 10 VS (A1_DC_MID) | C308 0.1 uF 0603 to A1_DC_CAP | 1.98 | 2.78 mm, F, 0 via | n/a (cap returns to A1_DC_CAP) | PASS |
| U304 | 10 VS (A1_DC_MID) | C312 0.1 uF 0603 | 3.32 | 4.07 mm, F, 0 via | 0.45 mm to via (93.23, 55.94) 0.4/0.2 | PASS |
| U304 | 11 CAP (A1_DC_CAP) | C308 0.1 uF 0603 to A1_DC_MID | 1.18 | 2.28 mm, F>In3>F, 2 via | n/a (cap returns to A1_DC_MID) | PASS |
| U304 | 2 A (A1_CHG_IN) | C311 0.1 uF 0603 | 4.10 | 15.12 mm, F>In3>F, 2 via | 1.0 mm to via (96.90, 59.38) 0.85/0.3 | PASS (line filter) |
| U324 | 10 VS (A2_DC_MID) | C328 0.1 uF 0603 to A2_DC_CAP | 1.98 | 2.78 mm, F, 0 via | n/a (cap returns to A2_DC_CAP) | PASS |
| U324 | 10 VS (A2_DC_MID) | C332 0.1 uF 0603 | 3.32 | 4.07 mm, F, 0 via | 1.0 mm to via (72.64, 57.09) 0.85/0.3 | PASS |
| U324 | 11 CAP (A2_DC_CAP) | C328 0.1 uF 0603 to A2_DC_MID | 1.18 | 2.21 mm, F>In3>F, 2 via | n/a (cap returns to A2_DC_MID) | PASS |
| U324 | 2 A (A2_CHG_IN) | C331 0.1 uF 0603 | 4.10 | 5.64 mm, F, 0 via | 1.0 mm to via (76.30, 59.08) 0.85/0.3 | PASS (line filter) |
| U407 | 10 VS (P1_DC_MID) | C412 0.1 uF 0603 to P1_DC_CAP | 1.98 | 2.78 mm, F, 0 via | n/a (cap returns to P1_DC_CAP) | PASS |
| U407 | 10 VS (P1_DC_MID) | C416 0.1 uF 0603 | 3.32 | 4.07 mm, F, 0 via | 1.0 mm to via (120.38, 53.89) 0.85/0.3 | PASS |
| U407 | 11 CAP (P1_DC_CAP) | C412 0.1 uF 0603 to P1_DC_MID | 1.18 | 2.21 mm, F>In3>F, 2 via | n/a (cap returns to P1_DC_MID) | PASS |
| U407 | 2 A (P1_CHG_IN) | C415 0.1 uF 0603 | 4.10 | 7.21 mm, F, 1 via | 1.1 mm to via (125.04, 57.17) 0.85/0.3 | PASS (line filter) |
| U437 | 10 VS (P2_DC_MID) | C442 0.1 uF 0603 to P2_DC_CAP | 1.98 | 2.78 mm, F, 0 via | n/a (cap returns to P2_DC_CAP) | PASS |
| U437 | 10 VS (P2_DC_MID) | C446 0.1 uF 0603 | 3.32 | 4.07 mm, F, 0 via | 1.0 mm to via (49.44, 57.34) 0.85/0.3 | PASS |
| U437 | 11 CAP (P2_DC_CAP) | C442 0.1 uF 0603 to P2_DC_MID | 1.18 | 2.21 mm, F>In3>F, 2 via | n/a (cap returns to P2_DC_MID) | PASS |
| U437 | 2 A (P2_CHG_IN) | C445 0.1 uF 0603 | 4.10 | 5.69 mm, F, 0 via | 1.0 mm to via (53.10, 59.33) 0.85/0.3 | PASS (line filter) |
| U302 | 1 VCAP (A1_DDA_VCAP) | C306 0.47 uF 0603 to PK_A1 | 0.51 | 1.67 mm, F, 0 via | n/a (cap returns to PK_A1) | PASS |
| U303 | 1 VCAP (A1_DDB_VCAP) | C307 0.47 uF 0603 to PK_A1 | 0.51 | 1.67 mm, F, 0 via | n/a (cap returns to PK_A1) | PASS |
| U322 | 1 VCAP (A2_DDA_VCAP) | C326 0.47 uF 0603 to PK_A2 | 0.50 | 1.67 mm, F, 0 via | n/a (cap returns to PK_A2) | PASS |
| U323 | 1 VCAP (A2_DDB_VCAP) | C327 0.47 uF 0603 to PK_A2 | 0.51 | 1.67 mm, F, 0 via | n/a (cap returns to PK_A2) | PASS |
| U405 | 1 VCAP (P1_DDA_VCAP) | C410 0.47 uF 0603 to P1_PK | 0.70 | 1.46 mm, F, 0 via | n/a (cap returns to P1_PK) | PASS |
| U406 | 1 VCAP (P1_DDB_VCAP) | C411 0.47 uF 0603 to P1_PK | 0.70 | 1.46 mm, F, 0 via | n/a (cap returns to P1_PK) | PASS |
| U435 | 1 VCAP (P2_DDA_VCAP) | C440 0.47 uF 0603 to P2_PK | 0.50 | 1.67 mm, F, 0 via | n/a (cap returns to P2_PK) | PASS |
| U436 | 1 VCAP (P2_DDB_VCAP) | C441 0.47 uF 0603 to P2_PK | 0.51 | 1.67 mm, F, 0 via | n/a (cap returns to P2_PK) | PASS |
| U1002 | 1 VCAP (PI_OR_VCAP) | C1013 0.1 uF 0603 to PI_5V_ANODE | 0.71 | 1.57 mm, F, 0 via | n/a (cap returns to PI_5V_ANODE) | PASS |
| U465 | 8 VDD (PI_3V3) | C469 0.1 uF 0402 | 0.43 | 1.68 mm, F, 0 via | 0.99 mm to via (95.23, 21.81) 0.85/0.3 | PASS |
| U501 | 6 VS (PI_3V3) | C502 0.1 uF 0402 | 1.31 | 1.98 mm, F, 0 via | 0.8 mm to via (101.70, 24.81) 0.85/0.3 | PASS |
| U501 | 8 Vbus (BAT_BANK) | C310 0.1 uF 0603 | 32.43 | 46.02 mm, F>In3>F>In3>B>F, 5 via | 1.11 mm to via (94.88, 61.76) 0.85/0.3 | PASS (sense input, no bypass needed) |
| U502 | 2 V_{DD} (PI_3V3) | C507 0.1 uF 0402 | 1.10 | 1.94 mm, F, 0 via | 1.68 mm to via (93.61, 25.85) 0.6/0.3 | PASS |
| U1001 | 8 VIN (VBAT_SYS) | C1010 0.1 uF 0603 | 0.83 | 6.58 mm, F>In2>F, 2 via | 3.01 mm to via (33.20, 130.00) 0.85/0.3 | FAIL (S-03) |
| U1001 | 8 VIN (VBAT_SYS) | C1007 10 uF 1206 | 6.81 | 15.69 mm, F>In2>B>F, 3 via | 8.62 mm to via (33.20, 130.00) 0.85/0.3 | FAIL (S-03) |
| U1001 | 8 VIN (VBAT_SYS) | C1008 10 uF 1206 | 5.50 | 17.32 mm, F>In2>B>F, 3 via | 6.7 mm to via (33.20, 130.00) 0.85/0.3 | FAIL (S-03) |
| U1001 | 8 VIN (VBAT_SYS) | C1009 10 uF 1206 | 4.93 | 19.23 mm, F>In2>B>F, 3 via | 5.1 mm to via (33.20, 130.00) 0.85/0.3 | FAIL (S-03) |
| U1001 | 5 SS (PI_SS) | C1012 47 nF 0402 | 7.48 | 10.24 mm, F>In2>F, 2 via | 0.8 mm to via (21.51, 133.58) 0.85/0.3 | PASS (minor: 10.2 mm, 2 vias, returns to plane not AGND) |
| U1201 | 15 VS (VBAT_SYS) | C1201 22 nF 0603 to SL_DGND | 1.20 | 2.69 mm, F, 0 via | n/a (cap returns to SL_DGND) | PASS |
| U1201 | 15 VS (VBAT_SYS) | C1202 100 nF 0603 | 2.62 | 4.01 mm, F, 0 via | 1.66 mm to via (108.28, 93.61) 0.85/0.3 | PASS |
| U1201 | 1 GND (SL_DGND) | C1201 22 nF 0603 to VBAT_SYS | 5.08 | 7.93 mm, F>In2>F, 2 via | n/a (cap returns to VBAT_SYS) | PASS (CVSGND, btg7016a p.78) |
| U1401 | 1 IN (+5V_PI) | C1401 100 nF 0402 | 0.41 | 1.37 mm, F, 0 via | 1.85 mm to via (41.49, 118.36) 0.6/0.3 | PASS |
| U1401 | 1 IN (+5V_PI) | C1402 10 uF 0805 | 4.52 | 6.51 mm, F, 0 via | 1.19 mm to via (52.19, 119.22) 0.6/0.3 | PASS (second / bulk cap) |
| U1401 | 6 OUT (AM_VBUS) | C1404 100 nF 0402 | 2.49 | 11.82 mm, F>In2>F, 2 via | 0.69 mm to via (52.19, 119.22) 0.6/0.3 | PASS (bulk C1403 sits 5.9 mm from J1401.1) |
| U1401 | 6 OUT (AM_VBUS) | C1403 150 uF | 12.64 | 30.92 mm, F>In2>F, 2 via | 2.49 mm to via (41.49, 118.36) 0.6/0.3 | PASS (second / bulk cap) |

IC ground pins to the nearest GND via (copper path): U101 pins 17 / 22 / EP 37: 1.14 / 1.03 / 0.62 mm; U102.4 2.78; U104.4 0.74; U106.4 1.48; U105.7 0.35; U304 / U324 / U407 / U437 pin 7: 1.90 / 0.70 / 1.56 / 0.35 and pin 5 (OV tied to GND) 0.35 each; LM74700 pin 2: U302 2.45, U303 2.45, U322 1.05, U323 0 (via in pad), U405 1.20, U406 1.20, U435 0, U436 0, U1002 0.99; U465 pins 1 / 3: 0.82 / 1.57; U501 pins 1 / 2 / 7: 1.11 / 1.61 / 2.18; U502 pins 1 / 3 / 6 / 15 / EP: 1.21 / 2.79 / 1.31 / 1.22 / 2.92; U1001 pins 3 / 9: 7.09 / 5.77 (S-03); U1401.2 0.35. U1201 pin 1 is the module ground SL_DGND, by design not on the plane.

Bootstrap and charge-pump capacitors: BTST1 pin 26 to R129 2.9 mm, R129 to C118 1.9 mm, C118 returns into the SW1 pour 6 mm from the IC (the IC's SW1 pin 28 has its own 0.5 mm Kelvin track on B.Cu to the Q101 source, laid beside HIDRV1 for all 14.8 mm). BTST2 pin 20 to R130 2.4 mm, R130 to C119 2.1 mm, same arrangement (HIDRV2 beside the SW2 return for all 19.4 mm, 0.49 mm apart). U1001 BOOT pin 7 to R1006 to C1011 to SW pin 6: 1.3 + 0.9 + 4.2 mm on F. PASS. The power-layout audit owns the judgement of the charger gate loops.

By IC: 23 PASS, 1 FAIL (U1001).

The three "thin decoupling" notes in `audit_data/copper_design_review.txt`:

| Note | Finding | Datasheet | Verdict |
|---|---|---|---|
| CHG_REGN at U102, U104, U106 "0 small caps" | False. C139 (100 nF) is 2.25 mm from U102.8, C152 (100 nF) 3.41 mm from U104.8, C154 (100 nF) 1.42 mm from U106.1; all on F.Cu, GND via within 0.9 mm. REGN itself has C120 4.7 uF at 2.65 mm. | TLV7022 p.24: 100 nF bypass recommended when supply traces are long. TCA9517A (SCPS245E) p.16: about 100 nF close to VCCA and VCCB. BQ25756 p.4: 4.7 uF REGN to power ground. | PASS (linter false positive) |
| PI_3V3 at U106, U465, U501, U502 "0 small caps" | False. C155 1.44 mm from U106.8, C469 1.68 mm from U465.8, C502 1.98 mm from U501.6, C507 1.94 mm from U502.2. All 0.1 uF, F.Cu only. The rail has no bulk capacitor on this board (0.4 uF total); loads are under 3 mA plus the LED. | ADS1115 p.3 and p.28: 0.1 uF at VDD. INA237 p.36: 0.1 uF as close as possible. PAC195x p.18: 100 nF near the pin. TCA9517A p.16. | PASS (linter false positive) |
| VBAT_SYS at U1001, U1201 "0 small caps" | U1201: false; C1202 100 nF at 4.0 mm and C1201 22 nF (VS to module ground) at 2.7 mm. U1001: C1010 0.1 uF exists but is not on the pin's copper (S-03). | BTG7016A p.78: CVS1 100 nF, CVSGND 22 nF. TPS56837 p.3, p.23. | U1201 PASS, U1001 FAIL (S-03) |

### B. Reference planes

| Check | Measured | Result |
|---|---|---|
| In1 and In4 GND fills | One piece each: 20,279 and 20,313 mm2. No split, no slot cut by a keep-out except the 8 mounting-post squares (5.0 mm on In1, 4.4 mm round on In4). | PASS |
| Voids longer than 3 mm | 64 on each plane. All are via-field antipads, PTH pins or mounting posts. Largest: 9.9 x 3.1 mm at (50.7, 36.6) (14 BAT_BANK vias + 2 signal vias); 9.0 x 4.1 at (23.3, 152.2) (20 +5V_PI vias); 7.6 x 4.9 at (77.3, 62.3) (BAT_BANK + CHG_BUS vias); 6.8 x 5.2 at (113.0, 89.1) (SL_VIN vias + J1201.1); 6.1 x 3.2 at (116.5, 33.4). The antipad ring is 0.127 mm (S-01), so 0.85 mm vias on a 1.0 mm pitch merge into one hole. | PASS (note) |
| Signal tracks over those voids (more than 0.5 mm of centreline) | Power nets cross their own via fields (not counted). Signals: CHG_VABS In2 2.07 mm at (75.97, 92.29); CHG_TS2_LEAD In2 1.56 mm at (127.13, 105.43); P1_CHG_EN In2 1.38 mm at (77.71, 94.31); PWRBTN_B In2 1.33 mm at (40.77, 126.26); I2C_A_SDA B 1.05 mm at (64.72, 90.62); PI_5V_EN F 0.75 mm at (28.57, 129.35); P2_SNS_N, P2_SNS_P, A1_SNS_N 0.55 mm each at (87.6, 28.0). No gate drive, no USB, no SCL. All DC or slow. | PASS |
| Any track length not over plane copper | Longest single run on a signal net 1.56 mm. 4 signal nets have a run over 1.2 mm (the first four above). | PASS |
| Layer changes that swap the reference plane (F / In2 to In3 / B), distance to the nearest GND via | Worst per net: CHG_TS2_LEAD 16.4 mm at (145.6, 105.4); ICHG_A_EN 13.3 mm at (149.3, 102.0); A2_SNS_N 7.6 mm at (84.7, 46.7); SL_IMON 7.2 mm at (84.0, 63.5); CHG_ACP 7.0 mm at (184.9, 29.6); P1_SNS_N 6.7 mm; CHG_ACN 6.4 mm; PI_FB 6.3 mm at (26.1, 127.4); CHG_TS 5.8 mm; I2C_A_SDA 3.7 mm at (110.8, 28.3); I2C_A_SCL 3.2 mm at (52.6, 64.3); CHG_SCL 4.2 mm; CHG_SDA 1.7 mm. Gate drives: HIDRV1 4.8 mm and HIDRV2 3.6 mm, but their return is the SW Kelvin track beside them, not GND; LODRV1 / LODRV2 stay on the In1 side (F and In2), no swap. USB: no via. | FAIL by the letter (minor: every net listed is DC or slow, and the planes are tied by 245 barrels) |
| In2 / In3 parallel overlap (offset under 0.2 mm, angle under 20 degrees) | 12 pairs, longest 3.7 mm: A1_SNS_P / BAT_BANK 3.7 mm at (93.7, 46.0); P1_CHG_EN / CHG_OVP_MID 3.6; P1_CHG_EN / CHG_OVP_EN 3.6; CHG_BST_A / CHG_ACUV 3.3 at (178.9, 38.9); A2_SNS_P / A1_DDB_G 2.5; CHG_LODRV1 / CHG_ACUV 2.2 at (173.0, 41.6) (M-04); P1_NTC_ADC / I2C_A_SDA 1.5; A1_SNS_P / A1_DC_HG 1.3; P2_PK / P2_DC_MID 1.2; I2C_A_SDA / A2_CHG_EN 1.0; CHG_TS2_INB / A2_CHG_EN 0.7; SL_DGND / SL_IN 0.6. Only one pair is noisy against sensitive. | PASS (M-04) |
| Sensitive track within 0.6 mm of switching copper, same layer | CHG_ACN beside the SW1 pour, 0.15 mm for 1.4 mm at (175.3, 37.9) (pins 28 / 29 are neighbours); PI_SS beside the PI_SW pour, 0.20 mm for 0.2 mm at (29.5, 132.0); ICHG_A_EN (B) 0.32 mm from the SW2 Kelvin track for 0.3 mm at (149.7, 44.2). | PASS |
| Tracks under switch-node copper or inductor bodies | None on F under L101. Under L1001 on F: +5V_PI 16.6 mm, PI_FORCE 1.3 mm. On inner layers with In1 solid in between (100 % under L101, 99.2 % under L1001, 98.0 % under all SW copper): CHG_DRV_SUP In2 17.3 mm, CHG_VIN In2 9.3, CHG_LODRV1 In2 7.9, PV_POS In2 6.9, PI_FORCE In2 11.2, PWRBTN_B In2 10.8, PI_3V3 In2 10.5, PI_5V_BUCK In3 10.2, VBAT_SYS B 11.1, ICHG_A_EN B 2.2. | PASS (shielded by In1) |

### C. Stitching, islands, stubs

| Check | Measured | Result |
|---|---|---|
| GND stitching | 229 GND vias + 16 GND through-hole pins on 20,279 mm2: 1.21 per cm2. On a 10 mm grid (207 points) the median distance to a GND barrel is 6.7 mm; 27 points are over 15 mm, 2 over 25 mm (worst 28.6 mm at (225.3, 115.6), board edge). F.Cu has 33 GND pour pieces, 494 mm2; one has no via (4.4 mm2 under U1001, S-03). B.Cu has one GND pour piece, 415 mm2, with vias. | PASS |
| Floating copper | The 2 CHG_BUS fragments of M-01. No other fill piece on any layer is without a pad, via or track of its net. | FAIL (minor, M-01) |
| Dangling track ends | 1: the GND tail at U304.7 (M-07). DRC reports the same one. | PASS (inert) |
| Dangling vias | 0. All 864 vias join copper on 2 or more layers (597 on 2, 244 on 3, 23 on 4). | PASS |
| Mounting posts H13 to H20 | No-net plated pads; inner-layer copper removed (`remove_unused_layers yes`), plane pulled back 0.5 mm from the hole. Not a short. | PASS |

### D. Specific circuits

| Circuit | Measured | Result |
|---|---|---|
| I2C bus A (Pi side): I2C_A_SCL / I2C_A_SDA | Members: J1001.3 / .2, U106.7 / .6 (TCA9517A B side), U465, U501, U502. No resistor on either net: no pull-up on this board. The pull-ups are the Pi 5's own fixed 1.8 k to its 3.3 V on GPIO2 / GPIO3 (Raspberry Pi documentation, https://www.raspberrypi.com/documentation/computers/raspberry-pi.html, read 12 Dec 2026; harness map `state/ARCHITECTURE_V7.md` lines 95-96; `state/calcs/i2c_map.md` lines 8-9). One set per bus. Track length: SCL 236.1 mm (B 100.3, In2 127.9, F 7.8; 9 vias), SDA 254.5 mm (B 107.3, In2 113.0, In3 20.5, F 13.7; 7 vias). With about 100 pF total (my estimate: 25 pF of track, harness, 5 device pins) the rise time on 1.8 k is about 150 ns, inside the 300 ns of fast mode. Sink current 1.83 mA. | PASS |
| I2C charger segment: CHG_SCL / CHG_SDA | R174 / R175, 10 k to CHG_REGN, at (173.05, 30.44) and (170.80, 29.94), next to U101 pins 1 / 2. One set. 14.8 / 12.1 mm, 3 / 2 vias. | PASS |
| U106 TCA9517A | A side (pins 2, 3) to the charger with VCCA = CHG_REGN; B side (pins 6, 7) to bus A with VCCB = EN = PI_3V3. Datasheet SCPS245E p.13: VCCA 0.9 to 5.5 V, VCCB 2.7 to 5.5 V, no order between them. p.16: "keeps the output drivers turned off until VCCB is above 2.5V and the VCCA is above 0.8V". p.1, p.11: I2C pins high impedance when either supply is 0 V. So with REGN off (no sun, charger idle) bus A is not held low, and with the Pi off the charger side is left alone. Every bus A device must pull under 0.45 V (p.14): 1.83 mA load, met by all four. | PASS |
| Bus with the Pi off or absent | PI_3V3 comes from the Pi (J1001.11). With no Pi there is no pull-up and U465 / U501 / U502 / U106 B side are unpowered: the bus is dead by design (no controller on the board since the MCU was cut). Bench work without a Pi needs 3.3 V on TP1003 and two external pull-ups. | PASS (by design) |
| Crystal (ABM8) | None on this board: no Y or X reference in the netlist or on the board (ref prefixes present: C D F FID H J JP L NT Q R TP U). The RP2350 and its crystal were cut on 2 Dec. | N/A |
| ADS1115 U465 inputs | AIN0: C409 100 nF 1.83 mm from pin 4. AIN1: C439 100 nF 3.13 mm from pin 5. AIN2 (SL_IMON): C1204 10 nF 88.6 mm away (M-08). AIN3 = PI_3V3. Routes: P1_NTC_ADC 122.8 mm, beside CHG_TS2_LEAD for 43 to 45 mm and I2C_A_SCL for 5 mm; P2_NTC_ADC 106 mm, beside P2_CHG_EN 8.6 mm and I2C_A_SCL 3.6 mm; SL_IMON 100.9 mm, beside I2C_A_SCL 2.0 mm. None within 0.6 mm of switching copper. The nodes hold 100 nF or 10 nF, so I2C edge coupling is microvolts. | PASS (M-08) |
| INA237 U501 inputs | R502 / R503 10 ohm, C501 0.1 uF 3.34 / 5.57 mm from pins 10 / 9. Pair not matched: 7.8 mm (F, B, F) against 10.3 mm (F, In2, F), 10 mm2 of loop. HUB_INN runs 0.133 and 0.146 mm from the two VBAT_SYS pour pieces at (96 to 102, 27 to 31) (S-01 gaps). | PASS (M-03) |
| PAC1954 U502 inputs | No filter parts (direct Kelvin from the net ties NT301 to NT432). Routes 31 to 52 mm, pairs not adjacent (M-03). Not near switching copper. | PASS (M-03) |
| USB D+ / D- (J1401, J1402, D1401) | All on F.Cu over In1, no via, 0.15 mm wide. J1401 to J1402: D+ 18.1 mm, D- 16.3 mm, skew 1.8 mm (about 12 ps). Not a coupled pair: 0.19 mm apart for 5.4 mm, otherwise 0.4 to 3.2 mm. D1401 on D+ hangs 0.6 mm off the through path plus 2.3 mm between its two pins; on D- it is on a 14.7 mm branch from J1402.2 (16.9 mm to its second pin). U1401 is the VBUS switch only. Fine for the AudioMoth's 12 Mbit/s; it would not be for 480 Mbit/s. Speed of the AudioMoth port not checked against its own documents. | PASS (M-02) |
| ESD / TVS at connectors | See table below. | FAIL (minor, M-02) |
| NTC / TS routing | A-pack leads CHG_TS_LEAD (J101) and CHG_TS2_LEAD (J102): 178.6 and 151.9 mm, mostly In2 and B; neighbours within 0.35 mm: ICHG_A_EN for 12.9 mm, P1_NTC_ADC for 45.1 mm; no switching copper within 0.6 mm; no In2 / In3 overlap with a noisy net. CHG_TS (U101.8, fixed divider R171 / R172): 45.3 mm, beside A1_CHG_EN 9.9 mm and under CHG_REGN 3.8 mm. Dock NTCs: P1_NTC (J402) 21.2 mm on F only; P2_NTC (J432) 15.0 mm with 3 vias; clamps within 3 to 7 mm of the connector pads. Comparator inputs CHG_TS1 60.4 mm, CHG_TS2 21.6 mm, quiet neighbours. | PASS |

Clamp positions (route from the connector pad to the clamp pad):

| Clamp | Net | Connector pin | Route mm | Layers, vias | Position on the path |
|---|---|---|---|---|---|
| D403 PESD24VL1BA | P1_NTC | J402.1 | 3.0 | F, 0 | 3.0 mm side branch |
| D404 PESD24VL1BA | P1_NTC_RTN | J402.2 | 5.1 | F, 0 | 4.8 mm side branch |
| D433 PESD24VL1BA | P2_NTC | J432.1 | 4.1 | F, 0 | 1.7 mm side branch |
| D434 PESD24VL1BA | P2_NTC_RTN | J432.2 | 6.7 | F, 0 | 6.7 mm side branch |
| D1204 TVS | SL_OUT | J1201.2 | 6.9 | F, 0 | 3.4 mm side branch |
| D1401 USBLC6-2 | AM_DP | J1401.3 / J1402.3 | 8.0 / 11.2 | F, 0 | 0.6 mm off the path |
| D1401 USBLC6-2 | AM_DM | J1401.2 / J1402.2 | 31.0 / 14.7 | F, 0 | 14.7 mm branch from J1402.2 |
| D1401 USBLC6-2 | AM_VBUS | J1401.1 | 12.8 | F, 0 | 12.8 mm branch (C1403 is 5.9 mm from the pin) |
| D1701 PESD5V0S1BL | PWRBTN_A | J1701.3 | 8.7 | F, 0 | 109.5 mm from J1001.14 |
| D1703 PESD5V0S1BL | UI_LED_A | J1701.1 | 15.3 | F, In3, F; 2 | in line |
| D1702 PESD5V0S1BL | UI_LED_K | J1701.2 | 28.6 | F, B, F; 2 | 8.6 mm side branch |
| D1704 PESD5V0S1BL | PWRBTN_B | J1701.4 | 55.9 | F, In2, F; 2 | 181.5 mm from J1001.15 |
| D201, D204 5.0SMDJ54CA | PV_POS to PV_NEG | J201.1 (PV_NEG) | 16.0 / 16.7 | F, 0 | on the PV pours |
| D205 5.0SMDJ54CA | PV_NEG to GND | J201.1 | 17.0 | B, F; 1 | on the PV pours |

PV, pack and port TVS parts (D206, D301, D306, D326, D401, D431) sit on pours behind the fuses; their placement is the power audit's. Surge levels are out of scope.

### E. U101 fan-out exception (D-088, D-098b)

- Fabricable? The 0.15 mm rule equals JLC's published 2 oz multilayer limit (0.15 / 0.15 mm), so it is buildable with no margin. But inside the area the copper is not at 0.15: the 25 smallest gaps are all 0.127 mm (examples: GND pour to CHG_SW2 pour at (169.27, 37.21); GND pour to pads on CHG_VACP (176.30, 31.09), CHG_FSW (174.38, 31.41), CHG_SRP (167.63, 36.35); GND pour to the CHG_SDA track (172.75, 31.38); CHG_SW2 pour to a CHG_BTST2_C pad (168.08, 39.34); via antipads on In1 / In4). The area holds 62 F.Cu and 21 B.Cu track segments at 0.15 mm width on 2 oz copper, also at the limit. Result: FAIL until S-01 is fixed; at 0.15 mm it is at the limit, not inside it.
- Safe at the pin voltages? Voltages: PV side (VAC, ACP, ACN, VIN) up to 52 V in service; SW1 0 to 52 V, BTST1 and HIDRV1 up to 57 V; battery side up to 14.6 V, SW2 / BTST2 / HIDRV2 up to 19.6 V; REGN, DRV_SUP, LODRV, logic up to 5.2 V; ACUV tap about 7 V at 52 V in (BQ25756 pin table p.3 to p.5, absolute maximum 85 V on VAC / ACP / ACN / SW per `state/datasheets/bq25756.md` lines 86-88; nets from the netlist). Pairs over 30 V inside the area:

| Layer | Net A | Net B | Largest difference V | Gap mm | At | Copper |
|---|---|---|---|---|---|---|
| F | CHG_VACP | GND | 52 | 0.127 | (176.30, 31.09) | pad D110.1 to pour |
| F | CHG_SW1 | GND | 57 | 0.150 | (173.84, 37.64) | pour to pour |
| F | CHG_HIDRV1 | CHG_SW1 | 57 (5 in fact: same driver) | 0.150 | (173.78, 38.64) | track to pour |
| F | CHG_ACN | CHG_SW1 | 52 | 0.150 | (174.89, 37.67) | track to pour |
| F | CHG_ACP | GND | 52 | 0.150 | (174.45, 37.09) | U101 pad to pour |
| F | CHG_ACN | GND | 52 | 0.150 | (174.45, 37.29) | U101 pad to pour |
| F | CHG_BTST1 | GND | 57 | 0.150 | (172.90, 37.84) | U101 pad to pour |
| F | CHG_HIDRV1 | GND | 57 | 0.150 | (173.40, 37.84) | U101 pad to pour |
| In1, In4 | CHG_SW1 | GND | 57 | 0.150 | (175.18, 38.40) | via to plane |
| F | CHG_BTST1 | CHG_HIDRV1 | 57 (5 in fact) | 0.189 | (174.00, 39.40) | track to track |
| F | CHG_ACUV | CHG_VACP | 45 | 0.199 | (175.71, 35.21) | track to via |
| F | CHG_BTST1 | CHG_LODRV1 | 57 | 0.200 | (172.70, 38.54) | U101 pads 26 / 25 |
| F | CHG_ACP | NC pin 31 | 52 | 0.200 | (174.45, 36.79) | U101 pads 30 / 31 |
| F | CHG_VACP | NC pin 31 | 52 | 0.200 | (174.80, 36.29) | U101 pad 31 to track |
| F | CHG_ACN | CHG_HIDRV1 | 52 | 0.275 | (175.68, 39.28) | pad to track |
| F | CHG_ACOV | CHG_VACP | 51 | 0.275 | (175.80, 33.45) | pad to track |

  At 0.15 mm under solder mask this meets the coated-conductor figure the decision quotes (0.13 mm, 51 to 100 V). The pad pairs are the package's own pitch. No breakdown risk at 57 V. Result: PASS, with the coating advice of M-05.

### F. Acid traps, slivers, squeezed tracks

| Check | Measured | Result |
|---|---|---|
| Tracks within 0.2 mm of an unrelated pad, via or track | 594 pairs (F: 203 to pads, 60 to vias, 73 to tracks; B: 6 / 74 / 21; In2: 7 / 73 / 23; In3: 0 / 50 / 4). 4 are under 0.15 mm (S-01). The 10 worst: In2 P1_SNS_P to P1_DC_CAP via 0.133 at (121.44, 50.89); F CHG_LINK to C147.2 0.135 at (131.39, 44.42); F PI_3V3 to U501.7 0.1375 at (102.87, 27.59); F GND to PI_3V3 track 0.1375 at (102.87, 27.73); F CHG_OVP_OV to C148.1 0.150 at (135.33, 46.29) and to C148.2 0.150 at (135.33, 44.74); F GND to U465.2 0.150 at (88.79, 23.03); In3 CHG_BUS (0.8 mm) to CHG_OVP_CAP vias 0.150 at (131.60, 46.52) and (131.60, 47.85); F A1_DC_MID to R317.2 0.155 at (96.73, 51.30). Histogram: 0.15 mm 12, 0.16 mm 148, 0.17 mm 106, 0.18 mm 73, 0.19 mm 131, 0.20 mm 120. | FAIL (S-01) |
| Copper slivers under 0.15 mm in the fills (erode 0.074, dilate 0.0745, every fill piece, every layer) | 0 pieces over 0.004 mm2. The fills keep their 0.25 mm minimum width. | PASS |
| Acute track junctions | 6 outside pads and pours (M-07), plus 10 places with doubled segments. | PASS (minor) |

### G. Connectivity and shorts, auditor's own code

Method: every pad, track, via and stored fill polygon of a net is a shape; two shapes on the same layer join if they intersect; a via or through-hole pad joins its layers. Not the helper's `net_copper`. All 209 nets with 2 or more pads were traced: every one is a single copper group, and the pad list of every net equals the netlist's. 28 nets drawn with `random.seed(20261212)` (7 power, 7 sense, 8 signal, 5 from the 15 nets with most vias, plus GND):

| # | Net | Kind | Pads | Layers used (segments + fill pieces) | Vias | Result |
|---|---|---|---|---|---|---|
| 1 | P2_PK | power | 21 (C440.2 C441.2 C443.1 D431.1 F431.2 JP431.1 Q433.1 Q433.2 ...) | F 29, In2 5 | 2 | PASS |
| 2 | PI_5V_ANODE | power | C1013.2 C1017.1 JP1002.2 Q1001.1-3 U1002.3 U1002.6 | F 1 | 0 | PASS |
| 3 | P2_PORT | power | F431.1 J431.2 TP431.1 | F 1 | 0 | PASS |
| 4 | CHG_LINK | power | C149.1 JP101.2 Q108.1-3 TP116.1 U105.2 | F 20, In2 6, B 10 | 28 | PASS |
| 5 | A2_DC_MID | power | C328.2 C332.1 Q327.5 Q328.5 U324.3 .4 .10 .12 | F 10, In3 4 | 2 | PASS |
| 6 | SL_OUT | power | C1209.1 D1204.1 J1201.2 JP1201.2 R1229.1 TP1205.1 | F 28 | 0 | PASS |
| 7 | PI_5V_BUCK | power | C1002.1 C1003.1 C1004.1 JP1002.1 L1001.2 R1004.1 R1008.2 TP1001.1 | F 6, In3 4 | 1 | PASS |
| 8 | P2_NTC_RTN | sense | D434.1 J432.2 R450.1 | F 7 | 0 | PASS |
| 9 | A2_SNS_P | sense | NT321.2 U502.13 | F 7, In2 2 | 2 | PASS |
| 10 | PI_FB | sense | C1001.2 R1003.1 R1020.2 U1001.2 | F 9, In3 5 | 2 | PASS |
| 11 | A2_SNS_N | sense | NT322.2 U502.14 | F 8, In2 1, B 4 | 4 | PASS |
| 12 | CHG_TS_COLD | sense | C144.1 R146.2 R147.1 R158.1 R176.1 | F 6, In2 6, B 3 | 3 | PASS |
| 13 | CHG_ACN | sense | C115.2 C117.1 D112.1 R104.2 U101.29 | F 11, In3 8, B 2 | 4 | PASS |
| 14 | CHG_BTST2 | sense | R130.1 U101.20 | F 11 | 0 | PASS |
| 15 | CHG_CE_N | signal | JP102.1 R122.1 | F 1 | 0 | PASS |
| 16 | A1_DDA_G | signal | Q305.4 U302.5 | F 2, In3 5 | 2 | PASS |
| 17 | SL_IN | signal | R1201.2 TP1203.1 U1201.2 | F 7, In3 3 | 2 | PASS |
| 18 | A2_DDB_VCAP | signal | C327.1 U323.1 | F 2 | 0 | PASS |
| 19 | CHG_ICHG_G1 | signal | Q110.1 R183.2 | F 2 | 0 | PASS |
| 20 | SL_I2T | signal | R1205.1 U1201.5 | F 5 | 0 | PASS |
| 21 | BTN_LED | signal | J1001.16 Q1701.1 R1703.1 | F 5, In3 6, B 3 | 4 | PASS |
| 22 | P1_DC_HG | signal | Q408.4 U407.8 | F 1, In3 2 | 2 | PASS |
| 23 | PI_3V3 | many vias | 17 (C155.1 C469.1 C502.1 C507.1 D1202.1 J1001.11 R1701.1 R416.1 ...) | F 75, In2 18 | 7 | PASS |
| 24 | I2C_A_SDA | many vias | J1001.2 U106.6 U465.9 U501.4 U502.5 | F 16, In2 9, In3 6, B 27 | 7 | PASS |
| 25 | SL_VIN | many vias | C1203.1 D1201.1 JP1201.1 TP1201.1 TP1202.1 U1201.8 .9 .10 .12 .13 .14 | F 27, B 11 | 10 | PASS |
| 26 | PK_A1 | many vias | 22 (C306.2 C307.2 C309.1 D306.1 F301.2 JP103.2 JP302.1 Q305.1 ...) | F 39, In2 5, B 23 | 22 | PASS |
| 27 | PV_NEG | many vias | D201.2 D204.2 D205.1 J201.1 Q201.5-8 TP202.1 | F 11, B 1 | 8 | PASS |
| 28 | GND | ground | 239 | F 345, In1 1, In3 2, In4 1, B 1 | 229 | PASS |

Other lines:
- Opens, all nets: 0 of 209. PASS.
- Hairline joints: connectivity repeated with every shape shrunk by 0.03 mm and by 0.06 mm. The only nets that split are the Kelvin footprints doing what they should (R501 sense pads overlap their power pads by 0.05 mm; R103.1; the 0.25 mm pad U324.2). No joint narrower than 0.12 mm carries current. PASS.
- Shorts: every different-net pair of shapes on every layer (F 4,300 candidate pairs, In1 730, In2 917, In3 237, In4 730, B 805). Overlaps above 1e-4 mm2: 0 between nets. The 16 overlaps found are the no-net mounting pads H13 to H20 against the planes, where the pad has no inner copper. Net-tie footprints NT301 to NT432 join their two nets inside the footprint as intended. PASS.

### Coverage count

78 items checked: 61 PASS, 13 FAIL, 0 UNVERIFIED, 4 N/A. By part: A 24 ICs (23 / 1 / 0 / 0) and 3 linter notes (2 / 1 / 0 / 0); B 8 (7 / 1 / 0 / 0); C 5 (4 / 1 / 0 / 0); D 11 (9 / 1 / 0 / 1); E 2 (1 / 1 / 0 / 0); F 3 (2 / 1 / 0 / 0); G 4 (4 / 0 / 0 / 0); online checklist 18 (9 / 6 / 0 / 3). Of the 13 FAIL, 5 belong to S-01 to S-03 (U1001 decoupling twice, fan-out fabricability, squeezed tracks, P-32); the other 8 are minor.

## Online checklist items

| ID | Result | Evidence |
|---|---|---|
| G-01 | PASS | In1 and In4 are single-piece GND planes (20,279 / 20,313 mm2); F and In2 sit on In1, In3 and B on In4; In2 / In3 face each other across 0.358 mm prepreg with only 12 short parallel overlaps (max 3.7 mm). |
| G-02 | PASS | No split or slot; 64 voids over 3 mm per plane are via fields, PTH pins and posts (largest 9.9 x 3.1 mm at (50.7, 36.6)); no gate drive or SCL crosses one; I2C_A_SDA crosses 1.05 mm at (64.72, 90.62). |
| G-03 | PASS | LODRV1 / 2 on In2 directly under In1; HIDRV1 / 2 run beside their SW Kelvin tracks for their whole B.Cu length (14.8 / 19.4 mm); one shared GND for power and sense, a few mV of offset on single-ended SL_IMON (M-08). |
| G-04 | FAIL | Plane-swapping signal vias up to 16.4 mm from a GND via (CHG_TS2_LEAD at (145.6, 105.4); I2C_A_SDA 3.7 mm, PI_FB 6.3 mm); all are DC or slow nets, so MINOR. |
| G-05 | FAIL | 223 SMD ground pads: median 1.17 mm to a GND via, 28 over 3 mm, 13 over 5 mm; U1001 PGND 5.77 mm and AGND 7.09 mm with no via (S-03). |
| G-06 | PASS | All 16 through-hole GND pins (pack, dock, Pi, Starlink connectors, TP pads) spoke into both planes (19 to 50 % of rim); 229 GND vias; the U1001 gap is counted under G-05. |
| G-07 | PASS | One GND net; no AGND / PGND split nets; SL_DGND (BTG7016A module ground) joins GND through its own network by design; U1001 AGND and PGND share one F.Cu patch. |
| G-08 | PASS | U465 / U501 / U502 at x 90 to 105, y 24 to 28: 45 mm or more from the charger bridge (x 150 to 197, y 41 to 65) and 100 mm from the Pi buck; comparators U102 / U104 15 mm north of the SW2 pour. |
| G-09 | FAIL | Inner-layer tracks run under SW copper and both inductors (CHG_DRV_SUP In2 17.3 mm, PWRBTN_B In2 10.8 mm, PI_3V3 In2 10.5 mm; +5V_PI on F 16.6 mm under L1001); In1 is 98 to 100 % solid between, so MINOR. |
| G-10 | PASS | Switching copper to the board edge: CHG_SW1 9.1 mm, CHG_SW2 10.6 mm, PI_SW 5.4 mm, HIDRV1 9.5 mm, HIDRV2 11.0 mm. |
| G-11 | PASS | Every signal track is over plane copper (longest uncovered run 1.56 mm); In2 / In3 parallel overlaps total 12 pairs, max 3.7 mm; I2C_A_SCL beside P2_CHG_EN for 63 mm is a slow pair over a plane. |
| G-12 | PASS | One free-ended track on the board: a 1.6 mm GND tail at (93.89 to 95.49, 50.7), inert; all 864 vias join 2 or more layers; no test-point or unused-pin stub on a fast net. |
| G-13 | N/A | No guard traces on the board. |
| G-14 | FAIL | Dock NTC clamps are 3 to 7 mm from J402 / J432 (good); but D1702 / D1703 / D1704 are 28.6 / 15.3 / 55.9 mm from J1701, the USB D- clamp is on a 14.7 mm branch, and the A-pack NTC leads run 152 to 179 mm to their R / zener networks (M-02); MINOR. |
| G-15 | N/A | No controlled-impedance net: USB is 16 to 18 mm at 12 Mbit/s, I2C at 400 kHz at most; none defined in the stackup or rules. |
| G-16 | FAIL | Two floating CHG_BUS fill pieces on F.Cu, 0.233 and 0.297 mm2, at (88.9, 26.5) and (88.85, 29.3), 0.128 mm from U502 sense copper (M-01); MINOR. |
| G-17 | N/A | No audio or AC-coupled low-level analog on this board; the ADC and monitor inputs are DC, averaged, behind 10 nF to 470 nF filters. |
| P-32 | FAIL | U1001: VIN reaches its capacitors through one shared via and 6.6 to 19.2 mm of track, and their ground pads are 3.0 to 8.6 mm from a GND via (S-03); C120 / C121 share one via; C113 / C114 / C116 / C117 share one via at up to 4.2 mm (M-06); the other 22 ICs have their bypass within 4.1 mm on F.Cu and, where it returns to GND, a GND via within 1.9 mm. |

## 5. What I could not verify

- How JLC will treat 0.127 mm gaps on 2 oz copper (hold, silent build, or reject). Only the published limit was checked.
- The exact KiCad mechanism behind S-01 / S-02. The geometry and the empty DRC prove the effect; the rule-precedence explanation is from KiCad's rule help text and forum reports, not from a seeded DRC run (DRC was off limits).
- IPC-2221B Table 6-1 values come from a secondary reproduction and from the project's own rule comments, not from the IPC document.
- Temperature rise of the U1001 In2 neck and via, and the TPS56837 edge rate. The 122 to 148 mW and the 5 to 6 V spike are calculations with stated assumptions; no simulation, no bench data.
- The real Pi load. SPEC says up to 5 A; at 1 to 2 A the S-03 neck is thermally harmless.
- The harness (J1001 circuits 2 / 3 to Pi GPIO2 / GPIO3) is off the board; taken from `state/ARCHITECTURE_V7.md`.
- The AudioMoth USB speed (assumed full speed).
- BQ25756 pin behaviour when unpowered with 3.3 V on SDA / SCL is behind the TCA9517A now, so it no longer matters for bus A; not checked further.
- Gerbers were not re-measured; the stored fills in the .kicad_pcb are what the plot uses. The fab-files audit should confirm one 0.127 mm gap on `F_Cu.gbr`.
- Thermal relief spoke current on the through-hole pack pins (4 spokes of 1.0 mm on each 0.5 oz plane, no GND copper on F or B at J301.1 / J321.1): my estimate is under 5 mW at 7.3 A, left to the power audit.
- Charger hot loops, the C116 / D111 24.5 mm ACP route as a power question, and creepage beyond the PV-to-GND pairs listed: power audit.

## 6. Checks of the checkers

- **kicad-cli DRC, clearance:** cannot fail between 0.127 and 0.15 mm on ordinary nets, or between 0.127 and 0.6 mm for PV against Power / Stage nets. Proof: 0 clearance items in `out/final/drc_final.json` against 1,167 measured outer-layer pairs under 0.149 mm and 21 PV pairs under 0.2 mm.
- **`scripts/d099_power_paths.py`:** `powerpad()` (lines 27-31) never selects U or C pads, so a converter's input pin cannot fail the 0.8 mm check. U1001.8 on a 0.4 mm In2 track passed.
- **Copper `design_review` thin_decoupling:** all three notes are false as worded (the 100 nF parts exist); the one real problem under them is a connection problem the linter does not measure.
- **My own scans:** seeded an open (one In2 segment of I2C_A_SDA removed in memory: 2 groups, caught), a short (0.15 mm bridge U465.9 to U465.10: caught as overlap with I2C_A_SCL) and a 0.10 mm gap (measured 0.100, caught). Zone gaps were re-measured from the `filled_polygon` text of the board file for 5 net pairs: all 0.1271 mm, equal to the dump.
- **Helper `boardlib.py`:** not used for any result.
- **Side effect to disclose:** the one Copper render I made (F.Cu crop at U1001) wrote `kicad/dome-a-core/copper-out/render/pcb-top.png`. The md5 of `dome-a-core.kicad_pcb`, `.kicad_pro`, `.kicad_dru` and `.kicad_sch` still match `audit_data/md5_before.txt`. I made no further renders.

## 7. Scores (this domain only)

- Electrical correctness: 7 / 10. No short, no open, sound grounding; one converter input badly fed.
- Protection and safety: 5 / 10. PV-to-GND spacing is 0.127 mm where the design believes 0.6 mm.
- Thermal: 6 / 10. Only the U1001 neck was in my scope; it is the weak point.
- Manufacturability: 3 / 10. Over a thousand gaps under the fab's 2 oz limit, unseen by DRC.
- Testability and bring-up: 7 / 10. Bus A needs a Pi or an external 3.3 V and pull-ups; otherwise test points are there.
- Documentation and traceability: 6 / 10. Decisions are traceable, but three of them state a clearance the copper does not have.
- Schedule realism: 4 / 10. S-01 / S-02 are a rule edit, a refill and a re-gate; S-03 is a small re-layout at U1001. A day, not an hour, if the pours neck after the refill.
