NOT FIT to order: 0 BLOCKER, 2 MAJOR, 12 MINOR. (89 items checked: 57 PASS, 27 FAIL, 3 UNVERIFIED, 2 N/A.)

# Final audit, converter layout half of 10.4 (12 Dec 2026)

Scope: BQ25756 power stage (U101, Q101-Q104, L101), TPS56837 Pi buck (U1001, L1001, Q1001 / U1002), PV creepage on every layer, GND planes under both stages.
Method: geometry from the coordinator's dump (`audit_data/*.json`) with shapely; every key number re-read in the `.kicad_pcb` text. No DRC, no refill, no kipython run. Coordinates are mm, KiCad frame (y down). Scripts: `scratchpad/work/power_converters/` (`clr.py`, `gaps.py`, `a1.py`-`a6.py`, `ctx.py`, `ctx2.py`, `slots.py`, `fem.py`, `fem2.py`, `pi1.py`-`pi5.py`).
Outside sources: JLCPCB capability page https://jlcpcb.com/capabilities/pcb-capabilities (read 12 Dec 2026); IPC-2221B Table 6-1 as reproduced by Altair PollEx https://help.altair.com/pollex/topics/pollex/verification/dfe_ipc_material_r.htm (I have not seen the standard itself); IPC-2221 current formula I = k dT^0.44 A^0.725, k 0.048 external / 0.024 internal (https://www.digikey.com/en/resources/conversion-calculators/conversion-calculator-pcb-trace-width, https://resources.altium.com/p/ipc-2221-calculator-pcb-trace-current-and-heating); KiCad forum reports that a custom clearance rule overrides the board minimum (https://forum.kicad.info/t/custom-design-rule-overrides-minimum-clearance/47286).

## Findings

### MAJOR-1. The clearance rule set does not enforce D-054 / D-079, the zone clearances or the 0.15 mm board minimum. Outer 2 oz copper has 1,167 different-net gaps at 0.1275 mm, and PV-voltage copper sits 0.1275 mm from GND.
- Cause 1: `dome-a-core.kicad_dru` rule "Copper jlc: copper clearance" is `(constraint clearance (min 0.127mm))` with no condition. It overrides the PV net-class 0.6 mm, the zone clearances (F.Cu GND zone `PWR_GND_F.Cu_15`: `(clearance 0.2)`; In1 / In4 GND zones: `(clearance 0.3)`) and the 0.15 mm board minimum for every pair that no later rule matches. PV against GND / Power / Stage nets is matched by no D-054 rule ("PV to signal" excludes Power and Stage; "PV to connector pad" needs A = PV and B = the pad).
- Cause 2 (inferred from the numbers, not read in KiCad source): rule "D-079 pads of one footprint exempt" uses `A.Parent == B.Parent`. Tracks, vias and zone fills all have the board as parent, so the rule gives 0.15 mm to any two of them when one is PV. Evidence: PV pad to zone 0.1275 mm, PV track / via / zone to zone 0.150 mm, PV+ fill to PV- fill 0.325 mm, all with DRC at 0 errors (`out/final/drc_final.json`: no clearance item).
- Proof in the board file: zone `PWR_GND_F.Cu_15` filled polygon vertices at x = 177.6275 beside pad D110.1 (CHG_VACP, bbox 176.30-177.50 x 31.085-32.285): gap 0.1275 mm.
- Measured, all layers (`gaps.py`): F.Cu 1,089 gaps of 0.1265-0.1485 mm (452 pad to pour, 333 track to pour, 189 via to pour, 111 pour to pour, 4 others); B.Cu 78; In1 and In4 625 each (0.5 oz, fabricable). 146 of the F.Cu gaps are in the charger area, 135 in the Pi buck area.
- The ten smallest gaps between a PV-voltage net and another net (all 0.1275 mm unless marked):
  | # | Layer | Nets | Objects | At (x, y) |
  |---|---|---|---|---|
  | 1 | F.Cu | CHG_VACP / GND | pad D110.1 / GND fill | (177.54, 31.03), (176.26, 31.03) |
  | 2 | F.Cu | CHG_VACP / GND | pads R182.2, C114.1, R107.1 / GND fill | (181.09, 31.72), (176.63, 35.73), (185.80, 40.78) |
  | 3 | F.Cu | CHG_ACP / GND | pads C116.1, D111.1, R103.2 / GND fill | (182.79, 30.48), (180.49, 33.87), (177.36, 37.02) |
  | 4 | F.Cu | CHG_ACN / GND | pad C117.1 / GND fill | (180.27, 30.18) |
  | 5 | F.Cu | CHG_VIN / GND | VIN fill / pads C108.2, C112.2 | (184.48, 63.67), (185.66, 63.45), (186.25, 57.06) |
  | 6 | F.Cu | PV_POS / GND | PV_POS fill / pad D207.2 | (196.34, 96.83), (197.17, 95.82) |
  | 7 | In1, In4 | PV_CONN_P / GND | PTH pad J201.3 / GND plane | (217.59, 127.40) |
  | 8 | In1, In4 | PV_POS / GND | PTH pad TP203.1 / GND plane | (200.65, 94.10) |
  | 9 | F.Cu | PV_Q_D / PV_Q_G | fill / pad R201.2 | (221.27, 139.97) |
  | 10 | F.Cu | PV_POS / CHG_ACOV, 0.137 mm | PV_POS fill / pad R109.1 | (184.26, 32.03) |
  Next: 0.150 mm SW1 fill to GND fill (173.78, 37.60); 0.150 mm VIN fill to GND fill (185.20, 63.82); 0.155 mm SW1 fill to GND fill under Q102's body (183.15, 54.0); 0.150 mm every PV via to the In1 / In4 planes (135 pairs). PV+ to PV-: PV_CONN_P fill to PV_NEG fill 0.325 mm on B.Cu (208.96, 139.29) and 0.369 mm on F.Cu (207.13, 138.43), against the D-054 rule of 1.0 mm. Lengths: CHG_VIN copper runs within 0.2 mm of GND copper for 11.3 mm, CHG_VACP for 9.3 mm, PV_POS for 6.7 mm, SW1 for 6.6 mm (`zz.py`).
- Limits: JLC, 2 oz multilayer: "0.15 / 0.15 mm (6 / 6 mil)" track / space; "2oz: Min. pad spacing: 0.20 mm" for a mask dam. IPC-2221B Table 6-1: 31-50 V: B1 0.1, B2 0.6, B4 0.13, A6 0.4 mm; 51-100 V: B1 0.1, B2 0.6, B4 0.13, A6 0.5 mm. PV voltage: 36 V Vmp / 44 V Voc assumed (SPEC line 19), ACOV 52.5-53.4 V, label 55 V.
- Judgement: inner layers pass B1 by 0.027 mm. Outer layers fail B2 and A6 (a soldered pad is an uncoated land) and are 0.0025 mm under B4; they fail D-079 (0.6 mm) by a factor 4.7 and D-054 (1.0 mm at J201 / TP203 pads on In1 / In4) by a factor 7.8.
- What fails in practice: (a) fab: 1,167 gaps are below JLC's published 2 oz minimum; expect an engineering query, a pour pull-back by their CAM, or shorts caught at E-test; a pad 0.1275 mm from a pour has no mask dam on 2 oz, so solder can bridge a pad to the pour. (b) field: 36-53 V DC across 0.13 mm of board surface in a hot, humid box is a dendrite path. A PV short does not blow F201 (panel Isc is below 10 A), so a carbonised path keeps burning.
- Fix: give the 0.127 rule a condition or raise it (0.15 mm minimum, 0.2 mm pad to pour on outer layers); restrict the same-footprint rule to `A.Type == 'Pad' && B.Type == 'Pad'`; add an explicit PV to GND / Power / Stage rule at the owner's figure; refill; re-run DRC and the gates; clear what appears. Until then "DRC 0 errors" proves nothing about PV spacing.

### MAJOR-2. TPS56837 Pi buck (U1001): the VIN and PGND power pins hang on 0.3-0.4 mm tracks, no input capacitor has a direct path to the pins, and PGND has no via. TI layout items 2, 3, 4, 5, 6, 12 fail (tps56837.pdf p.23) and the project's own "mandatory layout items" (`calcs/pi_rail.md` section 11) are not met.
- VIN, pin 8 (pad 31.10-32.15 x 128.40-130.48): F.Cu island of 5.3 mm2 with one 0.85 / 0.3 via at (32.75, 128.91). From there: In2 0.4 mm x 4.31 mm on 0.5 oz, (32.75, 128.91) -> (31.25, 127.41) -> (29.06, 127.41); via (29.06, 127.41); B.Cu 0.4 mm x 2.8 mm to (27.0, 125.61); then the B.Cu pour and seven vias at (23.5-25.5, 119.5-121.5) up to the F.Cu pour that holds C1007-C1009, C1015, C1016. Board file: `(segment (start 29.0627 127.41) (end 31.2508 127.41) (width 0.4) (layer "In2.Cu") (net "VBAT_SYS"))`. D-098 d moved the 3.2 mm B.Cu VBAT_SYS trunk from x 27 to x 39.4; it now feeds only JP1001.
- C1010 (0.1 uF) is mounted reversed to the pins: its VIN pad (30.12, 127.41) is over the PGND pin, its GND pad (31.67, 127.41) over the VIN pin. Its VIN pad reaches pin 8 only through the same two vias and the In2 track.
- PGND, pin 9 (pad 29.94-30.34 x 128.40-130.50): one F.Cu track 0.3 mm x 2.16 mm, (30.14, 128.85) -> (31.67, 127.32), to C1010.2, then 0.4 mm tracks to the 10 uF GND pads. No GND via within 2.5 mm of the pad; the 13-via field starts at x 33.2. Opening the GND island by 0.4 mm separates pin 9 from everything (`pi4.py`).
- SW, pin 6: all inductor current passes a copper channel 0.47 mm wide and about 0.5 mm long at x 31.0-31.5, y 130.61-131.08, between the VIN island and the BOOT pad; the lower channel is closed by the BOOT track (`pi5.py`).
- Numbers: at 5 A out and 12.8 V in, the pin-8 current is 5 x sqrt(0.41) = 3.2 A rms pulsed (3.6 A rms at 10 V), all of it through the 0.4 mm In2 track (12.2 mohm, 0.125 W; IPC-2221 internal figure for 10 C rise is 0.34 A; my heat-flow estimate is 20-40 C rise because the track is short and between planes, not verified). Hot-loop inductance to C1010 about 4-5 nH and about 10 nH to the 10 uF caps (estimate), against about 1 nH for the TI example.
- What fails in practice: (a) thermal: the HotRod package cools through pins 8, 9 and 6 (`tps56837.md` section 10). Pin 9's only copper is a 264 K/W track, pin 8 has 5.3 mm2, pin 6 a 39 K/W neck. The board is at or worse than the JEDEC 68.1 C/W case, which the calc already fails (137 C at 45 C ambient, 5 A). Thermal shutdown is 150 C min / 165 C typ (p.6). Expect shutdown and Pi resets at sustained high load in a 60-70 C box; 2-3 A loads run hot but work. (b) electrical: VIN-pin and SW ringing of roughly 10-15 V above VIN at full load (estimate) on a 32 V abs-max part (p.4), strong EMI, extra loss. It will start and regulate on the bench at light load.
- Fix: turn C1010 round; flood pin 8 into the F.Cu VBAT_SYS pour or tie its island to a B.Cu VBAT_SYS pour with 4 or more vias (put the trunk back); flood GND up from pin 9 with 2-4 vias at the pad; move the BOOT track so the SW pour is 1.5 mm or wider. Bench fallback if ordered as is: a 10 uF X7R soldered from the pin-8 island to the GND pour at about (33.5, 129), and a temperature check at 5 A before deployment.

### MINOR
- **m1. Both charger Kelvin taps are shorted by a same-net link at the sense via.** Input: via (193.61, 55.45) joins R101.2's inner edge (0.25 mm track along y 55.45) and also Q101 drain pad 8 through a 0.3 mm F.Cu track (193.61, 55.45) -> (192.21, 55.45). Output: via (149.95, 53.36) joins R102.1's inner edge and also the Q104 drain pour through a 0.4 mm track to (150.90, 53.55). 2D potential solve on the F.Cu copper (`fem.py`, `fem2.py`): the input via sits at 50-54 % of the 0.34 mohm copper drop from R101.2 to Q101, adding 0.16-0.17 mohm to the 2 mohm shunt: input current reads 8-9 % high (more when hot), so the 6.99 A limit acts at about 6.4 A. The output via adds 0.12-0.13 mohm to 5 mohm: charge current regulates 2.5 % low. Both taps also leave at the pad's inner-edge corner (x 194.51 / 149.19), not its centre. Fix: delete the two link tracks. Works as is.
- **m2. Bootstrap caps are not across the BTST / SW pins.** C118 and C119 are 6.4 / 6.9 mm from pins 26 / 20 through R129 / R130, but U101.28 and U101.18 are on separate F.Cu islands and join the switch nodes only at the FET sources through the B.Cu pin tracks. Cap SW pad to SW pin: about 37 mm (SW1) and 45 mm (SW2). Datasheet p.71: caps "as close as possible to the IC". Effect: 10-20 nH in the driver loop; fine at 250 kHz. Fix if cheap: a short link from each SW pin via to its cap pad.
- **m3. TI M2 still not met.** R107 (183.80, 39.94), R108 (172.05, 43.94), R109 (185.55, 32.19) are 9.4-11.0 mm from pins 34 / 35. ACUV: 21 mm, three vias, 3.7 mm of it on In3 directly under LODRV1 on In2 (no plane between In2 and In3). R108.2 is 0.77 mm from C118.1 (BTST1_C). ACOV: 29 mm. Effect: zero-mean spikes of a few hundred mV (estimate) on nodes whose thresholds are far away in normal operation (ACUV pin 4.9 V at 36 V against 1.1-1.2 V; ACOV has a 100 us deglitch). Bench: watch for ACOV trips at a cold-dawn start.
- **m4. TI M3 still not met.** R138 / C135 at (160.57, 40.9) / (159.11, 40.9), 11.8 / 13.0 mm from pin 10; CHG_ILIM copper 22.4 mm with 4 vias. Effect: none expected; R117 is 2.6 mm from the pin.
- **m5. TI L1 still not met, and the same on the input.** C131 (155.15, 40.9) is 14.9 mm from pin 13 on a 13.2 mm B.Cu track with two 0.4 / 0.2 vias. C116 and D111 hang on the 23.0 mm In3 route (24.5 mm with the F.Cu ends); C117 on 8.7 mm of B.Cu. The differential caps C115 and C129 are at the pins (1.35 / 1.6 mm). Effect: the common-mode caps stop working above about 4 MHz; nothing at 250 kHz. The ACP In3 route, x 178.61-184.86 at y 41.19, lies directly above the B.Cu HIDRV1 track (y 41.4) and 0.14 mm in plan from the SW1 pin track (y 40.65); In4 is solid between them (only the route's own via antipads are open), so coupling is small. No consequence for input-current regulation or MPPT found.
- **m6. SRP / SRN are not routed as a pair.** The In2 Kelvin traces from R102 run 3.5 mm apart for about 20 mm, under the SW2 pour and Q104 (In1 between). The ACP / ACN pair is 0.78 mm apart. Effect: some 250 kHz pick-up ahead of a 17 kHz filter; works.
- **m7. Single shared ground vias.** C120.2 + C121.2 (REGN and DRV_SUP caps): one 0.6 / 0.3 via at (171.76, 41.60). C113, C114, C116, C117, D110 GND pads: one via at (179.01, 33.35). C158.2, C159.2, C128.2, C138.2, C101-C103, C160: one via each. D205.2, D206.2 (TVS to GND): one via each. Add a second via where there is room.
- **m8. DRV_SUP is spread over the board.** 97.6 mm of In2 track: R127 sits at (142.32, 29.73), 30 mm from U101, and TP107 (189.81, 36.12) is fed by a loop of about 70 mm under L101, Q102 and Q101 and around the R101 sense vias. C121 is at the pin (2.4 mm of 0.2 mm track). Works; antenna on the gate supply.
- **m9. Switch nodes are large.** SW1 122.8 mm2 on F.Cu (bounds 173.8-196.8 x 37.5-54.1) including the DNP D103 pad and the spur to R135 / TP102; SW2 95.0 mm2. EMI only.
- **m10. Pi buck output side.** A 1.0 mm +5V_PI F.Cu track runs 13.6 mm under L1001's body between its pads; C1002-C1004 GND pads share 2 vias; the L1001 to JP1002 pour necks to 1.0-1.5 mm.
- **m11. D-079 input group.** PV_CONN_P is in the 0.15 mm group but is separated from PV_POS by fuse F201; with the fuse open the full PV voltage is across 0.150 mm at (205.02, 136.08) on F.Cu and B.Cu. The other members (PV_POS, CHG_VIN, CHG_ACP, CHG_ACN, CHG_VACP, CHG_VIN_DAMP) differ by millivolts.
- **m12. Seen in passing, outside my domain (not assessed):** Q201 source pins 1-3 (PV return, GND) each sit on a 1.3 mm2 island with one 0.85 / 0.3 via at (208.09, 145.65), (210.25, 146.65), (211.53, 146.65); the d099 gate skips GND.

## Coverage

### A. BQ25756 power stage
| Check | Result | Number |
|---|---|---|
| Input hot loop | PASS | Q101 / Q102 / C112 all F.Cu; C112.1 to Q101 drain 0.62 mm, C112.2 to Q102 source 1.62 mm; centre-line loop 47 mm2, 27 mm round; with C109 59 mm2; return on the F.Cu GND island (70 mm2, 12 vias) over In1 at 0.21 mm |
| Output hot loop | PASS | C126 0.53 / 0.51 mm from Q104 drain / Q103 source; loop 37 mm2 (C123: 45 mm2); F.Cu GND island 60 mm2, 13 vias |
| SW1 / SW2 copper, under and beside | PASS | In1 / In4 GND cover 121.2 of 122.8 mm2 (SW1) and 91.4 of 95.0 mm2 (SW2); under SW1 on In2: ACP / ACN Kelvin pair 6.9 / 9.3 mm, LODRV1 7.9 mm, DRV_SUP 6.3 mm; under SW2 on In2: DRV_SUP 11.1 mm, SRP / SRN taps 3.0 mm each; no FB, TS, I2C under either node |
| Bootstrap caps and diodes | FAIL | m2 |
| DRV_SUP / REGN caps | PASS | C121 2.4 mm (0.2 mm track), C120 2.8 mm (0.3 mm track) from pins 23 / 24 |
| HIDRV1 / HIDRV2 | PASS | HIDRV1 23 mm (4.3 mm at 0.2 mm, 14.8 mm at 0.5 mm on B.Cu, 2 vias) beside the SW1 pin track at 0.25 mm; HIDRV2 26 mm (19.4 mm at 0.5 mm on B.Cu) beside the SW2 pin track at 0.5 mm |
| LODRV1 / LODRV2 | PASS | 28 / 25 mm; 22.0 / 18.9 mm at 0.5 mm on In2 over In1 (0.3 mm); pin escapes 1.3 / 1.0 mm at 0.2-0.25 mm; return through the 12 / 13 source vias and In1 |
| ACP / ACN | FAIL | m1 |
| SRP / SRN | FAIL | m1, m6 |
| 24.5 mm ACP route on In3 | PASS | m5; over In1 / In4 fill for 21.9 of 23.0 mm, the rest its own antipads |
| PGND / AGND | PASS | one GND net; pins 17, 22 and the EP on one F.Cu island with 16 EP vias + 1; R117.2 via 0.36 mm away and 2.7 mm from an EP via; R118.2 2.1 mm; ICHG legs 10-35 mm through the planes (offset under 3 mV, estimate) |
| Inductor, under L101 | PASS | F.Cu: only the SW1 / SW2 pads; In1 / In4 solid (157.5 of 157.5 mm2); In2: DRV_SUP 12.6 mm, LODRV2 5.4 mm, LODRV1 4.9 mm |
| Thermal vias, U101 EP | PASS | 16 x 0.85 / 0.3 in the 3.5 x 4.5 mm pad |
| Thermal path, Q101-Q104 | UNVERIFIED | no via in any drain pad; F.Cu pours 95-158 mm2; no thermal calc run here |

### TI checklist layout rows (10 Dec report), judged on the final board
| Row | Result | Number |
|---|---|---|
| L1 buck loop | PASS | above |
| L2 boost loop | PASS | above |
| L3 current path | PASS | power path on F.Cu; R101.2 to Q101 link 1.6 mm wide, about 3 mm long, 0.34 mohm |
| L4 FET / inductor thermal | UNVERIFIED | above |
| L5 DRV_SUP / BTST caps | FAIL | m2 |
| L6 LODRV | PASS | fixed since 10 Dec |
| L7 HIDRV / SW pairs | PASS | fixed since 10 Dec |
| L8 HIDRV not beside LODRV | PASS | different layers with a plane between; 2.6 mm or more in plan |
| L9 programming resistors | PASS | above |
| L10 Kelvin | FAIL | m1 |
| L11 ACUV / FB dividers (TI M2) | FAIL | m3 |
| L12 smallest cap closest | PASS | C114 1.4 mm, C113 2.1 mm from pins 32 / 33 |
| L13 ILIM RC (TI M3) | FAIL | m4 |
| L14 C131 (TI L1) | FAIL | m5 |
| L15 analog ground | PASS | single plane, EP 16 vias |
| Row 40 routing complete | PASS | every query here found its copper; coordinator DRC 0 unconnected |

### Datasheet Table 9-1 (bq25756.pdf p.71-72)
| Guideline | Result | Number |
|---|---|---|
| Buck input loop | PASS | 47 mm2 |
| Boost output loop | PASS | 37 mm2 |
| Current path | PASS | F.Cu, no layer change |
| Power stage thermal | UNVERIFIED | no calc |
| DRV_SUP, BTST caps | FAIL | m2 |
| LODRV | PASS | 0.5 mm, In1 at 0.3 mm |
| HIDRV / SW | PASS | paired |
| Current-limit, FSW resistors | PASS | 2.7 mm, 4.5 mm to an EP via |
| Current sense | FAIL | m1, m6 |
| Voltage sense | FAIL | m3 |
| Bypass caps | FAIL | m5 |

### B. TPS56837 (tps56837.pdf p.23) and other regulators
| Item | Result | Number |
|---|---|---|
| 1 four layers, ground planes | PASS | In1 / In4 solid |
| 2 VIN and PGND wide | FAIL | 0.4 mm / 0.3 mm |
| 3 two or more PGND vias | FAIL | 0 within 2.5 mm |
| 4 input and output caps close | FAIL | every input cap behind 8.4 mm of 0.4 mm track and two single vias; C1010 reversed |
| 5 vias for the caps | FAIL | 0 GND vias within 2 mm of C1007-C1010, C1015; 2 for C1002-C1004 |
| 6 SW short and wide | FAIL | 0.47 mm neck; pour 39.1 mm2, 6.5 mm to L1001 |
| 7 no switching current under the device | PASS | In2 VIN track passes outside the body |
| 8 SS away from SW | PASS | SS on In2, 9 mm to C1012 |
| 9 separate VOUT path to the top FB resistor | PASS | In3 0.2 mm x 16.7 mm from TP1001.1 |
| 10 FB loop away from SW | PASS | PGND pad between the FB via and the SW pad |
| 11 FB node small | PASS | 12.8 mm, 2 vias; R1003 2.6 mm from pin 2 |
| 12 PGND wide from output caps to pin | FAIL | through the planes; pin 9 on a 0.3 mm track |
| 13 inner layer 1 ground | PASS | In1 |
| 14 inner layer 2 ground | PASS | In4 |
| Bootstrap | PASS | pin 7 to C1011 2.9 mm (0.15 mm track) |
| SW node, under it | PASS | In1 / In4 39.1 of 39.1 mm2; In2 PI_FORCE 3.5 mm; In3 VOUT sense 2.6 mm |
| Q1001 / U1002 ideal diode | PASS | C1013 1.5 mm from pin 1; gate 5.6 mm; drain 20 vias; sense offset under 1 mV |
| Any other switching or linear regulator | N/A | none: netlist U parts are U101, U1001, comparators, ideal-diode / hot-swap controllers, load switches, monitors; REGN is U101's own LDO; PI_3V3 comes from the Pi |

### C. PV creepage and clearance
| Check | Result | Number |
|---|---|---|
| D-054 / D-079 baseline enforced | FAIL | MAJOR-1 |
| D-079 input group on its merits | PASS | millivolts between members; PV_CONN_P exception m11 |
| D-079 SW1 group on its merits | PASS | BTST1, HIDRV1, Q101_G within 6 V of SW1; SNB1 floats (DNP) |
| D-088 / D-098b on their merits | PASS | real pairs above 30 V inside the area: SW1 fill to ACN track 0.150 mm (174.84, 37.72); VACP track to ACUV via 0.199 mm (175.64, 35.14); C113.1 to ACUV via 0.208 mm; BTST1 to LODRV1 tracks 0.235 mm (172.9, 38.75). Meets 2221B B4 (0.13 mm) with 0.02 mm margin; fails 2221C if mask-over-copper is 0.30 mm (pcb-toolkit transcription, not verified). The package itself puts 58 V (BTST1 to LODRV1, pins 26 / 25) and 46 V (VAC to ACUV, pins 33 / 34) across 0.2 mm bare pad gaps, so the rule adds little risk. Conformal coat or a wash is the real control |
| JLC can etch 0.15 mm on 2 oz | PASS | at the published minimum, no margin; after-etch foot of the gap about 0.09-0.12 mm (estimate) |
| F.Cu minimum PV gap | FAIL | 0.1275 mm |
| In1 minimum PV gap | FAIL | 0.1275 mm at J201.3, J201.1, TP203.1 (passes IPC B1, fails D-054) |
| In2 minimum PV gap | PASS | 0.603 mm (CHG_VIN via to DRV_SUP track, 194.34, 55.45) |
| In3 minimum PV gap | PASS | 0.640 mm (CHG_VIN via to ACUV track, 179.37, 38.75) |
| In4 minimum PV gap | FAIL | as In1 |
| B.Cu minimum PV gap | FAIL | 0.325 mm PV_CONN_P to PV_NEG fills against 1.0 mm; otherwise 0.414 mm |
| U101 pin-to-pin voltages | PASS | pins 25 / 26: 58 V; 33 / 34: 46 V; 28 / 29 (corner): 53 V; all rated 85 V (p.6); gaps 0.2 mm by package |

### D. Ground planes (one GND zone per layer, In1 20,279 mm2, In4 20,313 mm2)
| Check | Result | Number |
|---|---|---|
| In1 under U101 / FETs / L101 | PASS | 97.5 % cover in (144-200, 28-80), 98.6 % in the core; longest void 2.48 x 1.16 mm at (187.7-190.2, 44.7-46.1) (HIDRV1 + SW1 vias); no merged antipad fence |
| In4 under the same | PASS | identical |
| In1 under U1001 / L1001 | PASS | longest void beside the IC 3.50 x 1.21 mm at (26.6-29.8, 128.0-130.2) (five signal vias); via clusters merge into 3-4 mm notches at (22.9-26.0, 119.0-122.1) and (20.3-24.1, 137-141.5), not under the hot loop |
| In4 under the same | PASS | identical |

## Online checklist items

| ID | Result | Evidence |
|---|---|---|
| P-01 | PASS | Q101, Q102, C112 on F.Cu; C112 0.62 / 1.62 mm from drain / source; loop 47 mm2 |
| P-02 | PASS | Q103, Q104, C126 on F.Cu; 0.53 / 0.51 mm; loop 37 mm2 |
| P-05 | FAIL | C121 2.4 mm from pin 23; C118 / C119 reach the SW pins only through 37 / 45 mm of pour and pin track (m2) |
| P-06 | PASS | 0.5 mm for 22.0 / 18.9 mm on In2, In1 at 0.3 mm; total 28 / 25 mm, pin escapes 0.2-0.25 mm |
| P-07 | PASS | HIDRV1 / SW1 0.25 mm apart, HIDRV2 / SW2 0.5 mm apart on B.Cu at 0.5 mm; no LODRV on that layer |
| P-08 | PASS | SW pin tracks 22.7 mm (SW1) and 31.8 mm (SW2), 0.5 mm, paired with HIDRV; long because the FETs are 20-25 mm from U101 |
| P-09 | FAIL | C114 before C113 at VAC, but C116 / C117 / C131 (100 nF) are 13-29 mm from their pins (m5) |
| P-10 | PASS | no separate analog island; all returns to solid In1 / In4, tied at the EP by 16 vias |
| P-11 | PASS | LODRV on In2 next to In1; HIDRV with its SW return on B.Cu next to In4; loops 23-28 mm |
| P-12 | N/A | BSC070N10LS5 has no Kelvin source pin; the SW pin tracks land on a source pad of Q101 / Q104 |
| P-17 | FAIL | FB top on the R102.2 Kelvin island; ACUV / ACOV parts 9.4-11.0 mm from the pins, ACUV 3.7 mm under LODRV1 (m3) |
| P-18 | PASS | R117.2 via 0.36 mm away, 2.7 mm to an EP via; R118.2 2.1 mm; ICHG legs through the planes |
| P-30 | FAIL | rule set leaves PV copper 0.1275 mm from GND on F.Cu, In1, In4 (MAJOR-1) |
| P-31 | PASS | D201 / D204 16-24 mm from J201 behind F201 on wide PV_NEG pours; D205 / D206 GND pads one via each (m7) |

## Checks of the checkers
- DRC rule set: tested against the copper. It cannot fail for PV to GND spacing below 0.6 mm (MAJOR-1).
- `scripts/d099_power_paths.py`: `powerpad()` counts only Q / F / J / L / D / NT parts and milliohm resistors, and the script skips GND. It cannot see U1001.8 on a 0.4 mm track, U1001.9 on a 0.3 mm track, or any IC power pin. Its "nets split: 0" says nothing about MAJOR-2.
- My own measurement: the 0.1275 mm gap, the two Kelvin links, the In2 VBAT_SYS track and the 0.3 mm GND track were each re-read in the `.kicad_pcb` text. The gap script reproduces the rules that do work (PV fill to signal pads 1.000 mm; U101 pads to fill 0.150 mm).
- No fault was seeded in project files (read-only) and no DRC was run.

## What I could not verify
- KiCad's internal reason for the 0.150 mm track / via / zone gaps (the `A.Parent` reading is an inference).
- IPC-2221B and 2221C values against the standards themselves (two web transcriptions only).
- Ringing, overshoot and junction temperature of U1001: estimates from geometry; no simulation, no bench.
- Temperature rise of the 0.4 mm In2 VBAT_SYS track at 3.2-3.6 A rms.
- Capacitive pick-up on ACUV / ACOV (order-of-magnitude estimates).
- Thermal performance of Q101-Q104 and L101; REGN dissipation.
- The cold Voc figure (51.64 V) is taken from the 10 Dec TI checklist report, not re-derived.
- JLC's etch tolerance on 2 oz spacing (not on the page read).
- Whether the 6.0 mm mounting-hole pads H13-H20 carry copper on In1 / In4 (the plane stops 2.49 mm from the hole centre, inside the 3.0 mm pad radius); for the fab auditor.

## Scores
- Electrical correctness 6/10: charger stage sound; Pi buck feed and both Kelvin taps wrong.
- Protection and safety 4/10: PV spacing rules not in force.
- Thermal 4/10: U1001 has no copper on its power pins.
- Manufacturability 4/10: 1,167 gaps under the fab's 2 oz minimum.
- Testability and bring-up 7/10: SW, REGN, DRV_SUP, VIN test points present.
- Documentation and traceability 6/10: decisions cited, but two of them describe rules the file does not enforce.
- Schedule realism 5/10: both MAJOR fixes are local, but each needs a refill and a full re-check.
