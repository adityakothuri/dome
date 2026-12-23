# BTG7016A-1EPW (Infineon) : block B12, the single smart high-side switch for the Starlink Mini (D-029 item 4; replaces LM74910-Q1 + Q1201 / Q1202 / R1201 + breaker parts)

Source: `refs/datasheets/btg7016a-1epw.pdf`, "BTG7016A-1EPW Datasheet", PROFET Wire Guard smart power high-side switch, Rev. 1.11, 2025-04-30, 83 pages (text: `refs/datasheets/txt/btg7016a-1epw.txt`). Downloaded 2026-12-02 from the LCSC datasheet link of C22394341 (https://datasheet.lcsc.com/datasheet/pdf/9b3829743f2bb73bbf4fe9bf88d66e26.pdf); the PDF's own title and footer name Infineon Rev. 1.11.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. Lines marked **[calc]** are my arithmetic. "Planned connection" entries are proposals: this part is NOT approved and `state/intent/` is not touched. Design values: `state/calcs/starlink_hss.md`.

Pages rendered and checked by eye: p.77 (application diagram), p.79 (package outline). Everything else from the text.

## 0. Why this part: the comparison (D-029 item 4)

Requirements taken from the repo: bus 10.0 to 14.6 V (`two_pack_a.md` section 0), surge clamp on the bus 26.0 V (SMDJ16A at full pulse, `tvs_bat_smdj16a.md`, `starlink_direct.md` 6.2); dish 5.00 A design (60 W at 12 V) and 6.00 A bound (60 W at 10 V) (`starlink_direct.md` sections 0, 2); dish start-up surge and input capacitance **NOT ON FILE** (`starlink_direct.md` 6.1, `starlink_kick.md`); limit to sit under J1201 10.5 A and coordinate with the 10 A pack fuse (`protection_coordination.md`); box air 70 C, board 85 C design-to (`thermal.md` 3.3); active-high 3.3 V enable from a Pi GPIO, default OFF with a pull-down; sense or fault readable by the ADS1115 or a GPIO; LCSC / JLC stock. Reverse battery and load dump: not required beyond the bus TVS.

Stock and price: live JLC assembly stock via Copper `parts_get` / `parts_search` on 2026-12-02 (LCSC provider). Every electrical figure from each part's own datasheet; files and pages named.

| Part (datasheet on disk) | Current limit / trip (min / typ / max) | Behaviour | RDS(on) max at 150 C | Thermal | Package | Sense accuracy near 5 A | Capacitive-load guidance | LCSC, JLC stock, price (1+) |
|---|---|---|---|---|---|---|---|---|
| **BTG7016A-1EPW** (this file) | OCT adjustable by resistor: lowest 4.0 / 6.5 / 9.0 A at 150 C, highest 31 / 36 / 41 A at 150 C (p.47, p.48); **plus I2t wire-protection curves, IDC 4.0 to 8.3 A, tau 7 to 13 s** (p.55) | trip, latch, reset by IN or DEN (p.42); I2t trips overloads below the OCT level (p.50) | 33 mohm (18 typ at 25 C) (p.35, p.36) | RthJA 34.8, RthJC 3.7 / 6.3 K/W (p.12) | PG-TSDSO-14, 4.9 x 3.9 mm, 0.65 mm, EP = VS (p.7, p.79) | kILIS 6900 +/-7 % at 3 and 5 A (p.73) | **Yes: "Capacitive load switching mode" (p.1), slew 0.007 to 0.032 V/us, limit raised to IL(HOCT), auto-restart (p.31, p.35)** | C22394341, **70**, $2.21 |
| BTS7008-1EPP (`bts7008-1epp.md`) | fixed overload trip 57 / 67 / 85 A at 150 C, 67 / 77.5 / 95 A at 25 C (p.40) | trip, latch (p.34) | 16 mohm (p.27) | RthJA 33.7 K/W (p.10) | PG-TSDSO-14, same footprint and pins 1 to 4, 8 to 14 (p.5, p.6, p.52) | kILIS 14800 +/-4.7 % at 5.5 A (p.49) | none; slew 0.16 to 0.39 V/us only (p.27) | C534828, 1,094, $1.71 |
| BTS7004-1EPP (`refs/datasheets/txt/bts7004-1epp.txt`) | fixed overload trip 88 / 101 / 114 A at 150 C, 103 / 117.5 / 132 A at 25 C (p.40) | trip, latch | 8 mohm (p.27) | RthJA 31.8, RthJC 1.4 / 2.4 K/W (p.10) | PG-TSDSO-14 | kILIS 20000 +/-5.4 % at 5.5 A (p.49) | "capacitive loads" named (p.1); no guidance; slew 0.16 to 0.39 V/us (p.27) | C534825, 20,890, $1.63 |
| VN7010AJ (ST, `refs/datasheets/txt/vn7010aj.txt`) | current limitation ILIMH 65 / 91 / 130 A; 30 A during thermal cycling (p.11) | regulates (limits), power limitation, configurable latch-off (p.1, p.11) | 20 mohm at 5 A (p.8) | Rthj-amb 21.2 K/W, JESD51-7 (p.8) | PowerSSO-16 | K2 +/-10 % at 6 A (p.12) | "capacitive loads" named (p.1); no figure | C2149959, 2,319, $0.95 |
| TPS1HB08A-Q1 (TI, `tps1hb08-q1.md`) | resistor-set trip 4.7 / 6.4 / 8.1 A (25 k) to 27.2 / 32 / 36.8 A (5 k) (p.8) | trip, then latch or retry after 1 to 3 ms (p.21) | 16 mohm (p.7) | RthetaJA 32.6 C/W (p.7) | HTSSOP-16, 5.0 x 4.4 mm | -5 / +5.3 % at 3 and 10 A (p.8) | none for versions A / B (p.24, p.44) | C3019223 / C3230073, **0** |
| TPS1HC04-Q1 (TI, `refs/datasheets/txt/tps1hc04-q1.txt`) | regulating limit 15 to 45 A adjustable, KCL 607.5 / 750 / 952.5 A.kohm (p.1, p.7) | limits, with thermal regulation "useful when charging large capacitors" (p.16, p.23) | 8 mohm (p.1) | RthetaJA 42.7 C/W (p.6) | VQFN-11 2.2 x 3.6 (LCSC listing) | not read | **yes** (p.16) | C53283918, **0**, $8.60 |

Also looked at and set aside: the TI TPS1HC family has single-channel parts with lower ranges (TPS1HC16-Q1 7 to 17 A, TPS1HC08-Q1 10 to 25 A; device table, TPS1HC04-Q1 p.3); neither has an LCSC listing in stock (Copper search, 2 Dec). Infineon BTG7007A-1EPW (8 mohm, same Wire Guard family) is listed at LCSC with **0** stock.

**Pick: BTG7016A-1EPW**, because it is the only part on file that does all three things the dish path needs: (1) a fast trip that can be set near the dish's real current (8.6 to 20 A with 30.1 k, `starlink_hss.md` section 2) where every in-stock alternative trips or limits at 57 to 132 A (the VN7010AJ drops to 30 A only once it is thermally cycling), far above J1201 (10.5 A) and the 10 A pack fuse; (2) a built-in I2t curve (6.8 to 8.3 A continuous) that cuts any lasting overload of the header and lead within seconds, with curve 1 also selected if its resistor opens (p.17); (3) a documented capacitive start-up mode for a load whose input capacitance is not known. Heat at 5 A is 0.83 W worst (Tj about 99 C in 70 C air, `starlink_hss.md` section 7). Same footprint and the same pins 1 to 4 and 8 to 14 as BTS7008-1EPP, so the in-stock BTS7008-1EPP is a no-board-change fallback (its pins 5 to 7 are n.c., so the I2t and OCT resistors do no harm).

**Against it, stated plainly:** (a) **JLC stock 70, under REL-011's 500.** Ten boards need 10 parts plus attrition: enough today, not guaranteed on order day; re-check on the order date, or consign parts, or ship on the BTS7008-1EPP fallback (which loses the I2t and the low trip; the dish path is then protected only by the 57 A trip, thermal shutdown and Pi firmware). (b) 18 mohm is twice the BTS7008's. (c) Normal (non-CLS) turn-on trips on more than about 22 uF of dish capacitance, so every dish start needs a 30 kHz PWM burst from the Pi (`starlink_hss.md` section 5): firmware dependence, and the force-on jumper of D-027 no longer starts the dish by itself.

## 1. Package and ordering
- PG-TSDSO-14 (thin (slim) dual small outline, 14 pins) (p.79). From the rendered outline: body 4.9 +/-0.1 x 3.9 +/-0.1 mm, lead span 6 +/-0.2 mm, pitch 0.65 mm, lead width 0.25 +/-0.05 mm, height 1.15 mm max, standoff 0.05 +/-0.05 mm, exposed pad 4 +/-0.1 x 2.65 +/-0.1 mm (p.79). Land pattern and stencil: p.80.
- Exposed pad = VS (p.7). Same outline numbers as BTS7008-1EPP (`bts7008-1epp.md` section 1, its p.52).
- AEC-Q100 Grade 1 (p.1). TJ -40 to 150 C (p.10, p.12).
- Orderable code: the datasheet names only "BTG7016A-1EPW" (p.1); LCSC lists "BTG7016A1EPWXUMA1", C22394341 (listing, not datasheet).

## 2. Pin table (every pin, no gaps) (p.7, p.8)

| Pin | Name | Type | Datasheet function (short, p.N) | Datasheet requirement | Planned connection on Dome A |
|---|---|---|---|---|---|
| 1 | GND | G | "Ground connection for the internal logic" (p.7) | RGND 47 ohm to module ground and CVSGND 22 nF (Figure 54, p.77, p.78) | RGND 47 ohm to GND; CVSGND 22 nF |
| 2 | IN | I | "Digital signal to switch ON the channel ('high' active)" (p.7); latched input with internal pull-up current while DEN low (p.15) | "If not used: connect with a 10 kOhm resistor either to GND pin or to module ground" (p.7); RIN 4.7 k (p.77) | Pi GPIO (hardware PWM capable: GPIO12, header pin 32) -> 10 k to GND at the GPIO side -> RIN 4.7 k -> IN (`starlink_hss.md` section 4) |
| 3 | DEN | I | "Digital signal to enable device diagnosis ('high' active) and to clear the protection latch" (p.7) | same unused rule (p.7); RDEN 4.7 k (p.77) | Pi GPIO -> 10 k to GND -> RDEN 4.7 k -> DEN |
| 4 | IS | O | "Analog/digital signal for diagnosis" (p.7) | RSENSE above 820 ohm, typical 1.2 k (p.57); "If not used: left open" (p.7) | RSENSE 1.00 k to GND; RIS_PROT 4.7 k to the ADS1115 input with 10 nF and a BAT54 clamp |
| 5 | I2t | AI | "Selectable I2t protection curve" (p.7) | RI2t to the GND pin; open = curve 1 (p.7, p.17) | RI2t 9.76 k 1 % to device GND (curve 1) |
| 6 | IDL | DO | "Idle mode open drain output" (p.7) | "If not used: left open" (p.7) | open |
| 7 | OCT | AI | "Adjustable overcurrent threshold" (p.8) | ROCT to the GND pin; open = highest threshold (p.8, p.18) | ROCT 30.1 k 1 % to device GND |
| 8, 9, 10, 12, 13, 14 | OUT | P | "Protected high-side power output channel" (p.8) | "All output pins of the channel must be connected together on the PCB" (p.8, note 1) | SL_OUT -> JP1201 -> J1201; COUT 100 nF |
| 11 | NC | - | "Not connected, internally not bonded" (p.8) | - | no connection |
| EP | VS | P | "Supply voltage, battery voltage" (p.7) | CVS1 100 nF (p.78) | switched load bus (VLOAD); thermal vias to the inner plane |

Counts: 6 OUT, 1 NC, GND, IN, DEN, IS, I2t, IDL, OCT, EP. 14 + pad, no gaps.

## 3. Absolute maximum ratings (p.9 to p.11)
- VS -0.3 to 28 V; load dump VBAT(LD) 35 V (suppressed, ISO 16750-2, Ri = 2 ohm); supply for short-circuit protection VBAT(SC) 0 to 24 V; reverse polarity -18 V for 5 min or less at 25 C (p.9).
- GND pin current -50 to 50 mA (p.9). IN, DEN current -1 to 2 mA (p.9). I2t, OCT current -2 to 1 mA (p.9). IDL -0.3 to 5.5 V (p.10). IS -1.5 V to VS (p.10).
- Load current up to IL(HOCT) max (p.11). EAS 26 mJ single pulse (2 x IL(NOM), TJ(0) 150 C, 28 V); EAR 7.3 mJ, 1 M cycles (p.11).
- TJ -40 to 150 C; storage -55 to 150 C (p.10). ESD HBM 2 kV all pins, 4 kV OUT (p.10).
- **No absolute maximum is given for the OUT pin as such** (NOT FOUND).

## 4. Recommended operating conditions (functional range, p.12)
- Normal operation VS 5 to 20 V (typ 13.5 V); extended low 2.75 to 5 V and extended high 20 to 28 V "parameter deviations possible", protections still operative (p.12).
- Undervoltage shutdown VS(UV) 2.0 / 2.4 / 2.75 V; minimum operating VS(OP) 2.2 / 3.1 / 4.1 V (p.26, p.27).

## 5. Key electrical values we design with
- RDS(ON) 18 mohm typ at 25 C (p.35); 33 mohm max at 150 C; 37.5 mohm max in cranking or idle mode at 150 C (p.36). Nominal load current 6.8 A at TA 85 C (p.36). Output leakage off 0.03 / 0.2 uA at TJ 85 C or below; 5 uA max at 150 C (p.36, p.37).
- Clamp VDS(CLAMP) 35 / 38 / 44 V at TJ 25 C and above (p.34).
- Timing: tON(DELAY) 10 / 50 / 90 us; tON 40 / 100 / 160 us; tOFF 50 / 120 / 190 us; slew on 0.16 / 0.27 / 0.39 V/us (p.34, p.35). CLS: delay 150 / 500 / 850 us, tON_CLS 350 / 1075 / 1800 us, slew 0.007 / 0.018 / 0.032 V/us, input 22 / 30 / 38 kHz at 30 to 70 % duty, tCLS 100 ms max, 50 k activations max, dynamic thermal shutdown 30 K in CLS (p.34, p.35).
- Supply currents: sleep 0.03 / 0.2 uA (TJ 85 C or below), 0.25 / 5 uA at 150 C; inactive with diagnosis 1.5 / 2.3 mA; I2t with diagnosis (ON) 5 / 7.4 mA; idle (ON, DEN low, IL under IL(IDLE)) 50 / 60 uA (p.28). IL(IDLE) 0.9 / 1.3 / 1.7 A (p.28).
- **Overcurrent threshold (OCT), equations 2 and 3 (p.40):** IL(OCT) = [(IOCT - 7.5 uA) x kOCT + IL(LOCT)_-40] x [1 - (TJ + 40 C) x kTJ x 1e-3]; IOCT = VOCT / ROCT. VOCT 0.46 / 0.50 / 0.54 V (p.21). kOCT 0.729 / 0.835 / 0.941 (p.48). kTJ 0.947 / 0.857 / 0.731 (p.48). IOCT 6.5 to 55.6 uA; short above 83.3 uA, open below 3.8 uA, both give IL(HOCT) (p.48, p.18). IL(LOCT) 5.0 / 7.5 / 10.0 A at -40 C, 4.0 / 6.5 / 9.0 A at 150 C (p.48). IL(HOCT) 36 / 43 / 50 A at -40 C, 34 / 40.5 / 47 A at 25 C, 31 / 36 / 41 A at 150 C (p.47). Above IOCT 30 uA typical the threshold also falls with VDS (VDS(LOCT) 13.5 / 15 / 16.5 V, VDS(HOCT) 18 / 20 / 22 V) and with VS above VS(JS) 20.5 / 22.5 / 24.5 V (p.41, p.46, p.47); below 30 uA it does not (p.40, p.41).
- **I2t (p.50, p.51, p.55, p.56):** trigger time eq. 4: t = tau x ln[(IL^2 - IL(I2t_x)^2 x SI2t_A) / (IL^2 - IL(I2t_x)^2)] for IL above IL(I2t_x); status pre-load SI2t_I = IL(I2t_I)^2 / IL(I2t_x)^2 (eq. 6); reset time eq. 7. tau 7 / 10 / 13 s; IL(I2t_I) 1.4 / 1.7 / 2.0 A; hysteresis 0.08 / 0.1 / 0.12 A. Curves (RI2t window; IDC min / typ / max): 1 (9.31 to 10.20 k; 6.8 / 7.5 / 8.3 A), 2 (14.06 to 15.30 k; 6.1 / 6.8 / 7.4 A), 3 (20.74 to 22.46 k; 5.5 / 6.1 / 6.7 A), 4 (30.91 to 33.66 k; 4.9 / 5.5 / 6.0 A), 5 (44.39 to 48.09 k; 4.4 / 4.9 / 5.4 A), 6 (65.38 to 70.82 k; 4.0 / 4.4 / 4.9 A). IDC "specified for times longer than 200 s" (p.56). RI2t short below 6 k, open above 130 k: curve 1 (p.17, p.55).
- Thermal shutdown TJ(ABS) 150 / 175 / 200 C, hysteresis 30 K; dynamic TJ(DYN) 80 K (p.46).
- Latch reset: tDELAY(LR) 40 / 70 / 100 ms with IN low; DEN pulse longer than tDEN(LR) 50 / 100 / 150 us with IN low (p.42, p.47).
- **Sense (p.57, p.69 to p.76):** IIS = IL / kILIS. kILIS 6900: +/-60 % at 30 mA (8750 typ), +/-21 % at 150 mA, +/-12 % at 300 mA, +/-10 % at 1.5 A, +/-7 % at 3 A and 5 A, +/-6 % at 7.5 A (p.73); after a 25 C calibration at 5 A, +/-3 % over 3 to 7.5 A (p.74). IIS(FAULT) 4.4 / 5.5 / 10 mA (IN high); IIS(DEVOFF) 4.4 / 6.1 / 10 mA, IIS(I2tOFF) 2.56 / 3.20 / 3.84 mA (IN low) (p.69). IIS(SAT) 4.4 to 15 mA (p.71). IS leakage with DEN low 0.01 / 0.5 uA (p.71). Settling 5 / 40 us after DEN rises, nominal load (p.69). Sequential diagnosis addresses #1 to #5 by DEN low pulses of 25 to 75 us; reset to #1 by DEN low for 150 us or more (p.59, p.60, p.71). Readbacks: I2t setting curve 1 2.57 / 2.83 / 3.09 mA; OCT setting LOCT 0.33 / 0.43 / 0.52 mA, HOCT 2.45 / 2.72 / 2.99 mA (p.74, p.75).
- Logic: VDI(TH) 0.8 / 1.3 / 2.0 V; IN hysteresis 0.30 / 0.45 V; IN current 1 / 10 / 25 uA at 2 V with DEN high; **-25 / -8 / -1 uA at 1.4 V with DEN low (the latch pull-up)** (p.19, p.20). "The input circuitry is compatible with 3.3 V and 5 V microcontrollers" (p.15).

## 6. Default state at power-up / with enable low or floating
- IN and DEN low: sleep mode, output OFF, 0.03 / 0.2 uA; "No overtemperature or overcurrent protection mechanism is active when the device is in sleep mode" (p.24, p.28).
- **IN floating is not a defined OFF:** the latched input keeps IN high once it has been high, while DEN is low (p.15). The external 10 k pull-down (plus 4.7 k series) holds IN at 0.37 V or less against the 25 uA latch current [calc, `starlink_hss.md` 4]: OFF.
- **Idle-mode gap:** with IN high, DEN low and IL below IL(IDLE) (0.9 to 1.7 A), the device enters idle mode and "the overcurrent threshold protection, the I2t protection, the temperature protection, and the sequential diagnosis function are not active" (p.25, p.38). Firmware holds DEN high whenever IN is high.

## 7. I2C
None.

## 8. Reference schematic and design procedure
Figure 54 "PROFET Wire Guard - application diagram" (p.77) with Table "External components" (p.77, p.78): RIN 4.7 k; RDEN 4.7 k; RI2t 10 to 68 k; ROCT 10 to 68 k; RIDL 4.7 k; RIDLPU 47 k; RPD 47 k (output pull-down for open-load-off diagnosis); ROL 1.5 k and T1 BC807 (open-load-in-OFF pull-up, optional); COUT 10 nF (100 nF when CLS mode is used, note 1); CVS1 100 nF; CVS2 at the battery connector; CVSGND 22 nF (optional); DZ2 33 V suppressor (optional); RSENSE 1.2 k; RIS_PROT 4.7 k; DZ1 7 V (optional); RAD 4.7 k; CSENSE 220 pF, "(RAD + RIS_PROT) x CSENSE longer than 1 us is recommended"; RGND 47 ohm (p.77, p.78). Topology as rendered (p.77): RSENSE at the IS pin to ground, then RIS_PROT, then the ADC node with DZ1 and CSENSE to ground, then RAD to the ADC; RI2t, ROCT and RGND to the device GND pin.
Design equations: section 5 (eq. 2 to 8). Dome A values: `state/calcs/starlink_hss.md` section 8.

## 9. Layout guidelines
The datasheet gives no layout list. What it does say: all OUT pins joined, traces sized for the maximum current (p.8); RIN, RDEN close to the pins "to optimize the EMC performance" (p.78, note 2); thermal figures assume a thermal via array under the exposed pad into the first inner copper layer (p.12, p.13). NOT FOUND: a recommended via count or copper area.

## 10. Thermal (p.12 to p.14)
RthJA 34.8 K/W (JEDEC 2s2p, 76.2 x 114.3 x 1.5 mm, 70 / 35 um copper, vias under the pad, simulated at TA 105 C, 1 W); RthJC 3.7 typ / 6.3 max K/W; PsiJTOP 3.8 / 6.4 K/W (p.12). Dome A operating points: `starlink_hss.md` section 7 (0.83 W at 5 A with the 150 C maximum RDS(on): Tj about 99 C in 70 C air [calc]).

## 11. CONCERNS for Dome A
1. **Stock 70 at JLC assembly (2 Dec 2026), under the 500 of REL-011.** Fallback on the same footprint: BTS7008-1EPP (1,094) with ROCT and RI2t left fitted (its pins 5 to 7 are n.c.). The fallback loses the low trip and the I2t.
2. **Bus surge against VS.** The bus TVS clamps at 26.0 V at full pulse (`tvs_bat_smdj16a.md`): 93 % of the 28 V VS maximum (p.9), over the 80 % rule for a steady voltage; inside the 35 V suppressed load-dump rating (p.9). Same position as the BTS7008-1EPP before it. The derating table must say which rating it judges a transient against.
3. **Short-circuit protection is specified only up to VBAT(SC) 24 V** (p.9). The bus is 14.6 V; a surge during a short is not covered.
4. **Capacitive start-up depends on firmware** (section 0 (c); `starlink_hss.md` section 5). Unknown dish capacitance; bench B3.
5. **Idle mode switches protection off** (section 6). DEN must be high while the dish is on (5 / 7.4 mA, p.28).
6. **Coordination with the 10 A pack fuse is not complete in the slow corner** for dish faults between about 11 A and the cold OCT maximum with the Pi running (`starlink_hss.md` section 3). Much better than the LM74910 breaker; not closed on paper.
7. **Overcurrent response time** (IL reaching IL(OCT) to output off) is not given as a number in the text read (figures only, p.38, p.43). Needed for the far-end short of `starlink_kick.md`; bench.
8. **The kTJ coefficients are named MAX / TYP / MIN without saying which threshold corner each belongs to** (p.48). `starlink_hss.md` section 1 uses the pairing that reproduces the 150 C table rows.
9. **Not production tested:** IL(HOCT) and IL(LOCT) are "functional test only"; I2t levels, tau, kOCT, kTJ, RDS(ON)_25 and IL(NOM) are "specified by design" (p.35, p.47, p.48, p.55).

## 12. NOT FOUND
- Absolute maximum for the OUT pin (above VS, below GND).
- Overcurrent and I2t detection-to-off delay as numbers.
- Zth(t) values (Figure only, p.14 not read) and any rating for repeated capacitive charging in CLS.
- Maximum load capacitance.
- PCB layout recommendations beyond the thermal test board.
- Orderable part number and reel quantity (LCSC listing only).
