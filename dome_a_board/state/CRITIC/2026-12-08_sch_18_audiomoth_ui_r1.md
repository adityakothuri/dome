FIT for closing schematic capture of sheet 18_audiomoth_ui round 1 (no CRITICAL, no HIGH). Findings: CRITICAL 0, HIGH 0, MEDIUM 6, LOW 12 (4 MEDIUM/LOW of them carried from RISKS). This is not a sign-off of the B14 / B17 design: five MEDIUM items need owner rulings or sheet text before Gate 2.

# Critic: schematic sheet 18_audiomoth_ui (B14 AudioMoth switch, B17 button / LED), round 1, 9 Dec 2026

Artifacts used: `out/schematic/18_audiomoth_ui.pdf`, `kicad/dome-a-core/18_audiomoth_ui.kicad_sch` (render at 2400 px, own netlist export), `state/intent/B14_audiomoth.yaml`, `state/intent/B17_ui.yaml`, `state/schematic/sheet_assignment.yaml`, `state/SPEC.md`, `state/DECISIONS.md`, `state/RISKS.md`, `state/footprints.md`, `state/OPEN_PARTS.md`, `state/datasheets/{tps2553,usblc6-2sc6,nx138bk,pesd5v0s1bl,10tpb150ml,rpi5,raspberry_pi_5_power,connectors}.md`, PDFs `refs/datasheets/{tps2553,usblc6-2,nx138bk,pesd5v0s1bl,10tpb150ml}.pdf`, `refs/datasheets/txt/jst_gh.txt`. Author's reasoning not read.

## ERC and netlist diff (re-run)

- `kicad-cli sch erc --severity-all` on the root: 1 violation in the whole project, on `/15_bank_monitor/` (pin_to_pin U502.15 / #FLG1101, carried in RISKS sheet 15 round 2 item 10). **Sheet 18: 0 errors, 0 warnings.** Copper `verify(erc)`: 0 / 1, same item. The two tools agree.
- PENDING items for undrawn sheets (01, 02): **none.** All four globals (AM_EN, BTN_LED, PWRBTN_A, PWRBTN_B) resolve on sheet 16 (`sheet_assignment.yaml` lines 812-815, 832-835 and the 18_audiomoth_ui `global:` block); +5V_PI / PI_3V3 flags are on sheet 16 and GND on sheet 11 (`pwr_flag_needed`), all drawn. Unexpected ERC items: 0.
- `kicad-cli sch export netlist` + `scripts/netlist_diff.py state/intent <xml> --refs 18_audiomoth_ui`: differences 0; exit 1 "INCOMPLETE" without `--allow-unchecked-pads` (C1403 pad order). With the flag (guide 4 usage): IDENTICAL, as the stored `out/sch/18_audiomoth_ui/netlist_diff.txt`. The flag is legitimate here: the 20.2 footprint audit for C1403 is on file (`state/footprints.md` line 186, PASS) and I checked the pad order by hand (below).
- `out/sch/18_audiomoth_ui/fields_pads_check.py` on my export: PASS. `scripts/sch_style_check.py`: 0 findings.

## Pin-by-pin check (my export vs intent vs datasheet)

| Part | Check | Result |
|---|---|---|
| U1401 TPS2553DBVR | symbol pins 1 IN, 2 GND, 3 EN, 4 /FAULT, 5 ILIM, 6 OUT vs tps2553.pdf p.4 Fig 5-1 / Table 5-1 (DBV) | match; EN active high for TPS2553 (p.4) |
| D1401 USBLC6-2SC6 | 1 I/O1, 2 GND, 3 I/O2, 4 I/O2, 5 VBUS, 6 I/O1 vs usblc6-2.pdf p.1 Fig 1 | match; AM_DP on 1+6, AM_DM on 3+4, VBUS pin on AM_VBUS |
| Q1701 NX138BKVL | Q_NMOS_GSD: 1 G, 2 S, 3 D vs nx138bk.pdf p.2 Table 2 | match |
| D1701-D1704 PESD5V0S1BL | bidirectional, SOD882 footprint vs pesd5v0s1bl.pdf p.1-2 (DFN1006-2 / SOD882) | match |
| C1403 10TPB150ML | symbol pin 1 = P; footprint CP_EIA-7343-31_Kemet-D pad 1 at x -3.12 inside the silk bracket at x -4.415 (the + end) | + on AM_VBUS, correct |
| Nets | every pin of the 23 refs on its intent net (my XML dump) | match, 7 NC pins as intent `nc:` |

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | Fix / what settles it |
|---|---|---|---|---|---|---|
| M1 | MEDIUM | drawing | no | The sheet states the AudioMoth port and LED ring are OFF when the Pi is **halted**; that holds only with Pi EEPROM `POWER_OFF_ON_HALT=1`. With the default (0) the Pi halts into WARM_STANDBY with 5 V and 3.3 V up, and GPIO23 / GPIO13 state there is not on file. | Sheet note 3 ("holds the port OFF with the Pi off, halted, booting or unplugged"), note 11 ("Lit only while the Pi runs"), AT A GLANCE "NO PI"; `raspberry_pi_5_power.md` section 1 ([HAT] p.5 "WARM_STANDBY ... all of the power rails are still enabled"), section 2 (default `POWER_OFF_ON_HALT=0` for Pi 5); B10 J1001 note: "With POWER_OFF_ON_HALT=1 ... every enable reads low". Sheet 17 already carries the same condition (RISKS sheet 17 item 18). | State the condition in notes 3 and 11 as sheet 17 does. Owner: put `POWER_OFF_ON_HALT=1` in the Pi image checklist, or bench-measure GPIO23 / GPIO13 in WARM_STANDBY. |
| M2 | MEDIUM | design | no | A sustained short or water ingress on the outside USB port is never detected or ended: /FAULT is open, nothing reads it, and U1401 thermal-cycles at its 135 C in-limit shutdown for as long as AM_EN stays high, in a sealed box. | /FAULT nc (B14 `nc:` U1401.4); tps2553.pdf p.16 "continue to cycle off and on until the fault is removed", p.7 TSD in current limit 135 C min; average dissipation bounded by (135 - 70) / 182.6 C/W = 0.36 W with 2.9 W peaks (note 7). C1403 is rated to 105 C (10tpb150ml.pdf p.1) and sits on the same net. | Firmware requirement: if the AudioMoth is absent from USB for N s with AM_EN high, drop AM_EN and retry at a bounded rate (numbers in a requirement). Layout requirement: C1403 kept off U1401's copper. Or owner accepts in DECISIONS. |
| M3 | MEDIUM | design | no | The two J2 power-button lines are dry circuits (uA) carried on tin GH contacts and, by default, the PV0's silver switch contacts; ground truth 16.1 requires gold, and no exception covers it. | `refs/datasheets/txt/jst_gh.txt` line 106 "Copper alloy, tin-plated", note 1 "contact JST regarding gold-plated contacts"; E-Switch PV0 product page: contact material silver, gold offered as option code G (https://www.e-switch.com/product/pv0-series-illuminated-anti-vandal-switch/); mega prompt 16.1 "Connectors: gold-plated contacts". No GH plating entry found in DECISIONS / PLAN exceptions (grep "tin" + "GH"). | Owner: order the PV0 gold-contact option and ask JST for gold GH terminals for J1701 / J1001 J2 tails, or add a PLAN exception with the field risk (intermittent wake / shutdown) written in. |
| M4 | MEDIUM | drawing | no | Note 14 says to keep D1701 / D1704 if both J2 pads are at or under 5.0 V. The B17 intent also needs J2's pull-up to be stiff enough that the TVS leakage and 45 pF cannot look like a press. The sheet leaves that second test out. | Note 14 vs `B17_ui.yaml` header ("... and a pull-up stiff enough that 100 nA (more when hot) is far from a press"); pesd5v0s1bl.pdf p.4: VBR 5.5 V min, IRM 100 nA max at 5 V / 25 C, IRM(Tj = 85 C) curve higher; Cd 45 pF max. | Add the second criterion with a number (e.g. measured short-circuit current at the pad >= 100 x the hot IRM) to note 14 and to out/BRINGUP.md. |
| M5 | MEDIUM | design | no | SPEC B17 asks for an **RGB** status LED; the design drives a single-channel lit ring from one GPIO, and no DECISIONS entry records the change. | `state/SPEC.md` line 48 "Power button + RGB status LED via JST-GH 4-pin"; `B17_ui.yaml` J1701.5 nc note "Free for a second LED line if an RGB ring is chosen"; grep "RGB" in DECISIONS / RISKS / PLAN: no hit. Mega prompt 7 item 16 (spec drift). | Owner D-entry: single-colour ring accepted (status codes by blink pattern), or an RGB ring and two more drive lines. |
| M6 | MEDIUM | design | yes (RISKS 508) | R1701 / R1702 are still TBD with no MPN / LCSC (not orderable). The LED may not light properly from 3.3 V: E-Switch lists a 2.8 V base LED voltage for one PV0 configuration, which leaves about 0.35 V for the resistors and the FET. | Sheet R1701 "TBD (PV0)", R1702 "TBD (0 R?)"; E-Switch PV0 page (PV0H240SS-331: "illumination voltage is 2.8VDC", URL above); 3.3 - 2.8 - 0.145 (NX138BK at 85 C, B17 Q1701 note) = 0.355 V, so 20 mA needs about 18 ohm total and the current is then set by VF spread, not R. PV0 datasheet still not in refs. AudioMoth peak current and J2 pad voltages also still open (same RISKS item). | Pick the PV0 part number (contact form momentary NO, LED colour / voltage code, gold option), file its datasheet, compute R1701 + R1702 with the VF max / min, add MPN / LCSC. If VF max is near 3.2 V, feed the anode from +5V_PI with the series R (still short-protected). |
| L1 | LOW | drawing | no | Note 10 still says "Pin 1 on the top-entry footprint: CONFIRM", but the footprint audit already passed it. | `state/footprints.md` lines 75-77 (BM05B / BM06B / BM07B-GHS-TBT PASS: "No. 1 circuit at the right with the signal pads at the top"). Cold reader listed it as unclear. | Replace with the footprints.md citation. |
| L2 | LOW | design | no | No test pad on PWRBTN_A / PWRBTN_B, which the day-one J2 measurement in note 14 needs; the only metal there is the SOD882 TVS pads (1.0 x 0.6 mm). BTN_LED and UI_LED_K also have no pad for the LED current check. | Intent B14 / B17 TP list (TP1401-TP1403 only); mega prompt 16.3; best practices B14. | Intent: add 1.0 mm pads on PWRBTN_A, PWRBTN_B and UI_LED_K (D-entry), or name the probe point (J1701 pin) in BRINGUP. |
| L3 | LOW | design | no | J1701 puts the PWM-switched LED cathode (pin 2) next to J2 line PWRBTN_A (pin 3) in the same button cable. J2's input impedance is unpublished, so coupling into it is unbounded. | `B17_ui.yaml` J1701 role (1 LED A, 2 LED K, 3 / 4 contacts); B10 J1001 note flags the same neighbour issue on J1001 (circuits 15 / 16) as a bench item, J1701 is not mentioned. | Use pins 5 / 6 as spacers (e.g. contacts on 4 / 6) or add J1701 to the existing bench item. |
| L4 | LOW | design | no | Intent prose contradicts itself. B17 status and the D1701 note say D1701 / D1704 are "not fitted", while their roles say FITTED (D-057). B14 status says "AM_EN pull-down 8.2 k (M1)" against R1402 4.7 k. The B14 comments still say FAULT is "wire-ORed with U1601" and has a "pull-up to PI_3V3". The J1401 note mentions "J1402's 4-circuit plug". | `B17_ui.yaml` status line and D1701 note; `B14_audiomoth.yaml` status, header lines 13-14, nets comment above AM_DP, J1401 note. DECISIONS D-057. | Intent owner rewords by D-entry; no net or value change. |
| L5 | LOW | design | no | Ground truth 16.1 allows polymer bulk only with a lifetime calc. None exists for C1403. | 10tpb150ml.pdf p.1: endurance 2000 h at 105 C at rated voltage, no life formula; B14 C1403 note "no life formula in the sheet". Same class as sheet 06 L14 (RISKS line 256). | Calc owner: life at 53 % VR and the placed case temperature, from the maker's derating guidance. |
| L6 | LOW | design | no | C1401 alone does not meet TI's 0.1 uF minimum input capacitance: 100 nF -10 % is 90 nF before DC bias at 5.16 V on a 16 V 0402. The minimum holds only because C1402 sits on the same pin. | tps2553.pdf p.5 ROC "Input de-coupling capacitance, IN to GND 0.1 uF min"; p.4 IN row "0.1uF or greater ... as close to the IC as possible"; C1401 CL05B104KO5NNNC; DC-bias curve not on file (note 5 says so for C1402). | Layout requirement: C1401 and C1402 both at pin 1, or a larger C1401 (0.22 uF 0402 / 0603). |
| L7 | LOW | design | no | The IP67 USB bulkhead's metal shell has no defined termination. ESD to the shell has to arc onto the inner contacts before D1401 can clamp it. | J1401.5 nc "unless a cable shield is later assigned" (B14 `nc:`); mega prompt 16.2. | Owner: tie the shell to J1401.5 and through it to GND (via a 1 nF / 1 M network, or directly), or accept. |
| L8 | LOW | drawing | no | Small drawing problems. The PI_3V3 power symbol is drawn sideways (pointing left) at R1701 instead of up. R1702's visible spec reads "TBD (0 R?)". The J1701 caption gives no PV0 terminal marking per circuit, so the harness end is not mapped (best practices A6). | Render of the sheet (x about 285, y about 140 mm); R1702 Spec field; note 10. | Rotate the symbol to point up; write "TBD, may be 0 ohm"; add the PV0 terminal names once the datasheet is filed. |
| L9 | LOW | design | yes (RISKS 505) | No GND test point on sheet 18. | RISKS sheet 18 item 1; note 15. | As logged. |
| L10 | LOW | design | yes (RISKS 506) | With the port off, D1401's upper diodes can back-feed AM_VBUS from the data lines. Not measured. | RISKS sheet 18 item 2; usblc6-2.pdf p.2 VF 1.1 V at 10 mA. | Bench as logged. |
| L11 | LOW | design | yes (RISKS 507) | SPEC B14 still names a USB-A receptacle and a 4-pin header. The design uses GH 5 / 7 (D-014 still waiting for approval). | SPEC line 45; note 16. | Owner ruling on D-014 point 4. |
| L12 | LOW | design | yes (sheet 16 item 20 / sheet 17 item 13 class) | Several Value fields hold prose, which lands in the BOM Value column: Q1701 ("60 V logic-level N-FET, VGSth 1.5 V max, ..."), C1403, J1401, J1402, J1701. Q1701's Rating field "60 V 1.5 V 2.5 V" is also meaningless. | My netlist export, `<value>` of those refs. | Design-wide D-entry: short Value + Description field. |

## Cold-read grades

| Q | Grade | Why / what misled |
|---|---|---|
| q1 what and I/O | correct | Matches B14 / B17 intent: U1401 +5V_PI to AM_VBUS, D+/D- pass-through J1402 to J1401, J1701 contacts to J1001.14/.15, GPIO23 / GPIO13 on J1001.13 / .16, J1402.1 to TP1402 only. |
| q2 power path | correct | Limits 448 / 502 / 562 mA, rDS(on) 0.135 ohm, 43 mW, 2.9 W short, LED path and formula all match the intent and tps2553.pdf p.6, p.21. "AudioMoth peak current NOT MEASURED" is right. |
| q3 power-up | correct | 0.39 V on EN and 0.19 V on the gate both match my recomputation. The "LED lit only while the Pi runs" claim the reader repeated comes from note 11 and is conditional (M1). |
| q4 protections | correct | All listed protections are on the sheet. Two small issues: (a) item 3, the FAULT-deglitch margin, is not a protection because FAULT is unconnected; note 4 led the reader to list it. (b) The reader missed U1401's own reverse-voltage / reverse-current block (tps2553.pdf p.7: trip at 95-190 mV, IREV 1 uA), because the sheet never mentions it. |
| q5 unusual | correct | J2 TVS with the bench escape, Pi port VBUS unused, 150 uF plus bleed: all as the intent intends. |
| unclear list (12 items) | unclear | Ten are genuine OPEN design items that the sheet states honestly (M6, L9, L11, AudioMoth current, J2 pads, LCSC PROPOSED, DC bias, PWM frequency, upstream sheets). Two can be fixed on the drawing: the pin-1 "CONFIRM" is stale (L1), and the /FAULT "may be left open" wording could cite the datasheet's own open-drain off-state leakage spec (p.7). By guide 4 every unclear is a defect, so this sheet will not pass a clean cold read until M6 / L1 close. |

## What I verified and found correct

- TPS2553 DBV pinout, EN polarity, abs max 7 V, ROC 2.5-6.5 V, VIL / VIH 0.66 / 1.1 V, rDS(on) 135 mohm max, RthJA 182.6 C/W, TSD 135 / 155 C (tps2553.pdf p.4-7, p.16). ILIM equations and the 52.3 k row 448.3 / 501.6 / 562.4 mA (p.16-17, p.21 Table 9-2).
- Note 7 arithmetic: 0.135 x 0.562^2 = 42.6 mW, x 182.6 = 7.8 C. Note 6: 150 uF x 4.7 k = 0.705 s. Note 3: 3.465 x 4.7 / 41.7 = 0.39 V. Note 12: 3.465 x 2.2 / 39.2 = 0.194 V. Note 4: 150 uF x 5.3 / 0.448 = 1.77 ms.
- USBLC6-2SC6 pinout and ratings (usblc6-2.pdf p.1-2). NX138BK pinout and VGSth 0.5 / 1.5 V (nx138bk.pdf p.2, nx138bk.md line 54). PESD5V0S1BL package, VRWM, VBR, IRM, Cd, VCL 14 V at 12 A (pesd5v0s1bl.pdf p.1-4).
- 10TPB150ML: D3L 7.3 x 4.3 x 2.8 mm, -55 to +105 C, 10 V class (10tpb150ml.pdf p.1). C1403 polarity from symbol to footprint pad 1.
- GPIO23 = header pin 16, GPIO13 = pin 33; RP1 pull-up 37 k min, VOH 2.9 V min (rpi5.md lines 70, 87, 111).
- GH temperature range -40 to +105 C (jst_gh.txt line 11). All 23 refs carry the intent's value, footprint, LCSC and MPN (fields_pads_check PASS on my export).

## What I could not verify

- PV0 datasheet (LED VF min / max, whether a resistor is built in, contact rating at signal level). I used only the E-Switch product page for one configuration. The Mouser datasheet fetch timed out.
- Pi 5 J2 pad voltage, pull-up and press threshold (not published).
- AudioMoth peak USB current, and whether an AudioMoth with AA cells fitted resets at all when VBUS is cycled. If its battery and VBUS are diode-ORed, the power-cycle feature needs the cells removed in the field.
- The (N) suffix on the only stocked J1401 listing (C189891); LCSC stock as of today.
- DC-bias curves for C1401 / C1402 / C1404.
- Whether GPIO23 / GPIO13 are driven or high-Z in WARM_STANDBY.

## Checks of the checkers

- netlist_diff, seed 1 (C1403 P / N swapped in a copy of the XML): caught (MISSING 2 / EXTRA 2, DIFFERENT). fields_pads_check also caught it (pad 1 P on GND).
- netlist_diff, seed 2 (Q1701 G / D swapped): caught (PAD 2, MISSING 3, EXTRA 3).
- netlist_diff, seed 3 (R1401 value 52.3k -> 53.6k): caught (VALUE).
- netlist_diff, seed 4 (C1403 LCSC C347536 -> C999999): **NOT caught**: IDENTICAL, exit 0, so guide 4's "Empty diff (pins, nets, values, LCSC)" overstates the tool. fields_pads_check did catch it (MISMATCH LCSC). This gap is already known: the script header says "NOT a replacement for fixing netlist_diff.py (owner item, RISKS 8 Dec)".
- sch_style_check FIELDS checks LCSC / MPN only "where the intent has them" (line 12), so R1701 / R1702 with no part number pass silently. Best practices B9 is therefore not checked for TBD parts.
- Re-ran ERC with both tools: they agree. The stored `erc.json` has the same single sheet-15 warning.
- Seeds were run on copies under `out/tmp/critic/` (deleted afterwards). No KiCad, intent or checker file was edited. Copper `render` wrote its PNG to `kicad/dome-a-core/copper-out/render/`, the tool's existing output folder.

## Scores

- Electrical correctness: 8/10. Every net and pin matches the intent and the datasheets. Two resistor values are still TBD.
- Protection and safety: 6/10. Current limit, ESD and default-off pulls are in place. A short is undetected and runs unbounded (M2), the J2 TVS criterion is incomplete (M4), and the bulkhead shell has no termination.
- Thermal: 7/10. The loss calc is correct for normal load. Short-circuit cycling in a sealed box is not bounded by any requirement.
- Manufacturability: 6/10. Five Extended / PROPOSED part numbers, two parts with no part number, an unexplained (N) suffix, and tin / silver contacts against 16.1.
- Testability and bring-up: 5/10. Three test pads only; no pad on the J2 lines, the LED drive or GND.
- Documentation and traceability: 7/10. Dense but accurate notes, and the cold reader got all five answers right. The halted claim, a stale CONFIRM and contradictory intent prose remain.
- Schedule realism: 3/10. Today is 9 Dec. Gate 2 (5 Dec) and Gate 3 (8 Dec) have passed, the title block shows Gate 2 still open, and sheets 01 / 02 are not drawn.
