# NX138BK (Nexperia, LCSC C551589 NX138BKVL / C551588 NX138BKR) : blocks B1, B10, B17, logic-level small N-FET proposed in place of the 2N7002

Source: `refs/datasheets/nx138bk.pdf`, "NX138BK 60 V, single N-channel Trench MOSFET", Product data sheet, 29 January 2016 (data sheet ID "NX138BK v.1", p.13), 16 pages (text: `refs/datasheets/txt/nx138bk.txt`). Downloaded 2026-11-29 from the LCSC datasheet link for C551589.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [curve] marks a value read by eye from a figure on a rendered page; [calc] marks my arithmetic. Table 7 (p.7) and the pin drawing (p.2) were checked on rendered pages, so the min / typ / max columns below are as printed.

Stock (JLC assembly lookup, 2026-11-29):
- `C551589 | NX138BKVL | Nexperia | TO-236AB | Extended | stock 9980 | 1+ $0.0368` (min order 10, attrition 5, 3 USD set-up fee for an Extended part)
- `C551588 | NX138BKR | Nexperia | SOT-23 | Extended | stock 2340 | 1+ $0.0489`
The datasheet's ordering table lists only the type number "NX138BK" (p.2); what the R and VL suffixes mean is NOT FOUND in this document (see section 12).

Why this file exists: `2n7002.md` concerns 1, 2, 5, 6, 7 and F-34. The gate drive is an RP2350 pin: VOH minimum 2.62 V at IOVDD = 3.3 V (`rp2350a.md` section 5, DS p.1337, p.1338; `rp2350b.md` section "single tables for both packages" points to it).

## 1. Package and ordering
- TO-236AB (SOT23), plastic surface-mounted package, 3 leads (p.2). Marking code "BX%" where % is the manufacturing site code (p.2).
- Outline (p.11, mm): length 2.8 to 3.0; width over leads 2.1 to 2.5; body width 1.2 to 1.4; height 0.9 to 1.1; lead width 0.38 to 0.48; pitch between pins 1 and 2 1.9; lead thickness 0.09 to 0.15.
- Reflow footprint, Fig. 19 (p.12): a drawing with solder land, resist and paste outlines; the numbers on it (3.3, 2.9, 1.9, 1.7, 0.7 (3x), 0.6 (3x), 0.5 (3x), 0.6 (3x), 3, 2, 1) could not be attributed to features from the text and the page was not rendered for this. Check the KiCad SOT-23 footprint against a rendered p.12 at the footprint audit.
- No exposed pad.

## 2. Pin table (every pin, no gaps)
Read from Table 2 and the "Simplified outline" drawing on the rendered p.2: pins 1 and 2 are the two leads on one long side, pin 3 is the single lead on the opposite side. Same order as the 2N7002 in `2n7002.md` (1 gate, 2 source, 3 drain), so the footprint and symbol mapping do not change.

| Pin | Name | Datasheet function (p.2) | Datasheet requirement | Planned connection on Dome A |
|---|---|---|---|---|
| 1 | G | gate. The graphic symbol shows a protection diode pair between gate and source (p.2) | VGS within -20 to +20 V (p.3) | MCU GPIO net with a 10 k pull-down: CHG_VABS (Q105), CHG_ICHG_HI (Q106), PI_SHDN_G (Q1002, behind 1 k R1015), BTN_LED (Q1701) |
| 2 | S | source; body diode anode (symbol, p.2) | none | GND in all four uses |
| 3 | D | drain; body diode cathode (symbol, p.2) | VDS <= 60 V (p.3) | CHG_FB_SW (Q105), CHG_ICHG_SW (Q106), PI_SHDN_H (Q1002), UI_LED_D (Q1701) |

## 3. Absolute maximum ratings ("Limiting values", p.3)
| Parameter | Conditions | Min | Max |
|---|---|---|---|
| VDS | Tj = 25 C | | 60 V |
| VGS | | -20 V | 20 V |
| ID | VGS = 10 V, Tamb = 25 C, drain pad 1 cm2 | | 265 mA |
| ID | VGS = 10 V, Tamb = 100 C, drain pad 1 cm2 | | 170 mA |
| ID | VGS = 10 V, Tsp = 25 C | | 330 mA |
| IDM | Tamb = 25 C, single pulse, tp <= 10 us | | 0.9 A |
| Ptot | Tamb = 25 C, standard footprint | | 310 mW |
| Ptot | Tamb = 25 C, drain pad 1 cm2 | | 400 mW |
| Ptot | Tsp = 25 C | | 1.67 W |
| Tj | | -55 C | 150 C |
| Tamb | | -55 C | 150 C |
| Tstg | | -65 C | 150 C |
| IS (source-drain diode) | Tamb = 25 C | | 200 mA |

ESD: "ElectroStatic Discharge (ESD) protection > 2 kV HBM" (p.1, features). No ESD row in the limiting values table, no CDM or machine-model figure.

## 4. Recommended operating conditions
No such table. The operating range is the Tamb limiting value, -55 to +150 C (p.3), which covers the board's -40 to +85 C.

## 5. Key electrical values we design with (Table 7, p.7; rendered)
| Parameter | Conditions | Min | Typ | Max |
|---|---|---|---|---|
| V(BR)DSS | ID = 250 uA, VGS = 0, Tj = 25 C | 60 V | | |
| **VGSth** | ID = 250 uA, VDS = VGS, Tj = 25 C | **0.5 V** | 1 V | **1.5 V** |
| **IDSS** drain leakage | VDS = 60 V, VGS = 0, Tj = 25 C | | | **1 uA** |
| IGSS gate leakage | VGS = +20 V / -20 V, VDS = 0, 25 C | | | 10 uA / -10 uA |
| IGSS | VGS = +10 V / -10 V | | | 1 uA / -1 uA |
| IGSS | VGS = +5 V / -5 V | | | 0.3 uA / -0.3 uA |
| RDSon | VGS = 10 V, ID = 200 mA, Tj = 25 C | | 2.1 ohm | 3.5 ohm |
| RDSon | VGS = 10 V, ID = 200 mA, Tj = 150 C | | 4.3 ohm | 7.2 ohm |
| RDSon | VGS = 5 V, ID = 200 mA, Tj = 25 C | | 2.2 ohm | 3.8 ohm |
| **RDSon** | **VGS = 2.5 V, ID = 75 mA, Tj = 25 C** | | 2.6 ohm | **5 ohm** |
| gfs | VDS = 10 V, ID = 200 mA | | 0.71 S | |
| QG(tot) / QGS / QGD | VDS = 30 V, ID = 200 mA, VGS = 4.5 V | | 0.49 / 0.12 / 0.12 nC | |
| Ciss / Coss / Crss | VDS = 30 V, f = 1 MHz, VGS = 0 | | 20.2 / 3.1 / 2 pF | |
| td(on) / tr / td(off) / tf | VDS = 30 V, ID = 200 mA, VGS = 4.5 V, RG(ext) = 6 ohm | | 7.9 / 8.4 / 12.5 / 5.1 ns | |
| VSD | IS = 200 mA, VGS = 0 | | 0.86 V | 1.2 V |

Temperature behaviour (figures, rendered p.8 and p.9) [curve]:
- Fig. 12 (p.9), threshold against Tj at 250 uA, with min / typ / max lines: max line about 1.65 V at -40 C, 1.5 V at 25 C, 1.33 V at 85 C; min line about 0.6 V at -40 C, 0.5 V at 25 C, 0.33 V at 85 C, 0.15 V at 150 C.
- Fig. 11 (p.9), RDSon normalised to 25 C (typical): about 0.7 at -40 C, about 1.4 to 1.45 at 85 C, 2.1 at 150 C.
- Fig. 7 (p.8), sub-threshold drain current at Tj = 25 C, VDS = 5 V, with min / typ / max lines: 1 uA is reached at VGS of about 0.17 V (min-threshold part), 0.7 V (typical), 1.2 V (max). The lines climb about one decade per 0.14 V.
- Fig. 6 (p.8), typical output curves at 25 C: the VGS = 2.5 V curve saturates near 0.67 A, 2.2 V near 0.42 A, 2.0 V near 0.26 A, 1.8 V near 0.13 A.
- Fig. 9 (p.8), typical RDSon against VGS at 0.2 A: flat at about 2.2 ohm (25 C) and 4.5 ohm (150 C) down to about VGS = 3 V, rising steeply below 2.5 V.
- **No leakage figure against temperature and no IDSS row above 25 C.** Hot leakage at VGS = 0 can only be estimated (concern 2).

## 6. Default state at power-up
Discrete FET: off with the gate at 0 V. All four uses have a 10 k gate pull-down (R113, R116, R1019, R1703), so it is off with a blank MCU. Gate leakage is 0.3 uA max at 5 V (p.7), which across 10 k is 3 mV [calc]: it does not lift the gate.

## 7. I2C
Not applicable.

## 8. Reference schematic
None in the datasheet.

## 9. Layout
None beyond the soldering footprints (p.12).

## 10. Thermal (p.5)
Rth(j-a) in free air: 350 typ / 400 max K/W on the standard footprint; 270 typ / 310 max K/W with a 1 cm2 drain pad. Rth(j-sp) 65 typ / 75 max K/W.
Worst use is the LED switch: 20 mA through 5 ohm x 1.45 (85 C factor, Fig. 11 [curve]) = 7.3 ohm, 0.145 V, 2.9 mW, 1.2 K rise at 400 K/W [calc].

## 11. CONCERNS for Dome A
1. **On-state is covered, with one exception (Q1002).** RDSon is 5 ohm max at VGS = 2.5 V (p.7) and the RP2350 VOH minimum is 2.62 V (`rp2350a.md` section 5), so the row applies to Q105, Q106 and Q1701, whose gates sit directly on the MCU net. The threshold is 1.5 V max at 25 C (p.7) and about 1.65 V at -40 C (Fig. 12, p.9 [curve]), leaving about 1 V of overdrive cold. **Q1002 is different:** R1015 (1 k) is in series and the pull-down R1019 (10 k) is on the gate side (`B10_pi.yaml` net PI_SHDN_G), so the gate sees 2.62 x 10 / 11 = 2.38 V minimum [calc], below the 2.5 V test condition. It only sinks 0.33 mA, and the typical 2.2 V output curve carries 0.42 A (Fig. 6, p.8 [curve]), so it will work, but no table row guarantees it. Fix: move R1019 to the MCU side of R1015 (net PI_SHDN_REQ), or raise it to 100 k (2.59 V [calc]).
2. **Off-state leakage hot is not specified, and the FB leg (Q105) is the sensitive one, not the ICHG leg.** IDSS is 1 uA max at 60 V, 25 C (p.7); nothing is given at 60 to 85 C or at our 1.5 to 2 V drain voltages. The low threshold is the cause: a min-threshold part passes 1 uA at VGS of about 0.17 V at 25 C (Fig. 7, p.8 [curve]) and the min threshold falls another 0.17 V by 85 C (Fig. 12 [curve]), so a worst-corner part could leak in the order of 1 uA at VGS = 0 and 85 C (my extrapolation from two figures, not a datasheet limit; a typical part is about five decades lower).
   - Q106 (ICHG): the pin sits at 2.0 V (`bq25756.md` 5.2, p.8) and the default resistor carries 2.0 V / 16.5 k = 121 uA. Leakage of 1 uA raises the 3.03 A default ceiling by 0.83 %, 25 mA [calc]. Even 5 uA gives 3.18 x 1.041 = 3.31 A worst case against the pack's 4.5 A standard charge. Not a problem.
   - **Q105 (FB): every 1 nA through the off FET raises the hold voltage by 1 nA x 249 k (RTOP) = 0.25 mV [calc]. 1 uA is +0.25 V (13.48 V becomes 13.73 V).** The 523 k series resistor caps the leak at 1.536 V / 523 k = 2.9 uA, which is simply the absorb level (14.2 V), so the battery is never taken above the absorb voltage by this fault; what is lost is the lower hold voltage when hot. `calcs/charger_bq25756.md` section 1 says the effect is "far below 0.1%": that needs leakage under 54 nA [calc], which this datasheet does not guarantee at any temperature (and the 2N7002's 80 nA at 60 V, 25 C did not either).
   - Options for Q105: (a) accept it and measure the hold voltage at 85 C on the first board; (b) use onsemi BSS138LT1G for Q105 only (threshold 0.85 V min, IDSS 0.1 uA max at 25 V, see the comparison below; the on-resistance does not matter behind 523 k); (c) keep the 2N7002 for Q105 only: its threshold floor is 1 V, but whether it is on at 2.62 V and -40 C is not specified (`2n7002.md` concern 1). Decision needed.
3. **LED switch (Q1701), about 20 mA:** inside the 75 mA test current of the 2.5 V row (p.7). Drop 0.1 V at 25 C max, about 0.145 V at 85 C [calc with Fig. 11]. The LED and resistor values are still open in `B17_ui.yaml`; with a 3.3 V supply every 0.1 V counts against the LED's forward voltage.
4. **Gate has an internal protection diode pair** (symbol p.2; ">2 kV HBM" p.1). Gate leakage is therefore microamps, not nanoamps (0.3 uA at 5 V, p.7). Irrelevant for an MCU-driven gate with a 10 k pull-down; it would matter if a gate were ever driven through a megohm-range resistor.
5. Ratings: VDS 60 V against at most 3.47 V on any drain here (6 %); VGS +/-20 V against 3.3 V; ID 265 mA against 20 mA. Operating ambient -55 to +150 C (p.3). All inside the 80 % rules.
6. **Extended part, stock 9,980 (VL) and 2,340 (R)** on 2026-11-29: above the 500 floor, but thousands, not millions like the Basic 2N7002. One 3 USD set-up fee. Re-check at order time.
7. Pin order 1 gate, 2 source, 3 drain (p.2): unchanged from the 2N7002, no symbol or footprint change.
8. All temperature figures above are typical or min/max lines on figures, not table rows; the only guaranteed values are at Tj = 25 C (plus RDSon at 10 V, 150 C).

## 12. NOT FOUND
- IDSS above 25 C, or at low VDS; any leakage-against-temperature figure.
- RDSon maximum below VGS = 2.5 V (only typical curves at 1.8, 2.0, 2.2 V, p.8).
- Meaning of the order-code suffixes R and VL (reel size / packing). The JLC lookup calls NX138BKVL "TO-236AB" and NX138BKR "SOT-23"; the datasheet uses both names for the same package (p.2).
- ESD: CDM figure, and any gate-source clamp voltage.
- AEC-Q101 statement (none in this document).
- Footprint dimensions attributed to features (drawing on p.12 not rendered).

## 13. Candidates compared and recommendation
Requirement set by the coordinator: SOT-23, VDS >= 30 V (60 V preferred), RDS(on) with a MAX at VGS <= 2.5 V, VGS(th) max <= 1.5 V, -40 to +85 C, JLC stock >= 500, Basic preferred. Gate drive 2.62 V minimum. All stock figures: `scripts/stock_q.py`, 2026-11-29. Each datasheet below was downloaded and read (text files in `refs/datasheets/txt/`); only NX138BK pages were rendered.

| Part (LCSC, class, stock) | VDS | VGS(th) min / max | RDS(on) max at low gate voltage | IDSS max | Gate / ESD | Temperature | Verdict |
|---|---|---|---|---|---|---|---|
| **NX138BKVL** Nexperia (C551589, Extended, 9,980) | 60 V (p.3) | 0.5 / 1.5 V at 250 uA (p.7) | 5 ohm at 2.5 V, 75 mA (p.7) | 1 uA at 60 V, 25 C; no hot row (p.7) | +/-20 V; >2 kV HBM (p.1) | Tamb -55 to 150 C (p.3) | **Meets every line except Basic class** |
| AO3400A Alpha & Omega (C20917, **Basic**, 1,265,662) `ao3400a.txt` | 30 V (p.1) | 0.65 / 1.45 V at 250 uA (p.2) | 48 mohm at 2.5 V, 3 A (p.2) | 1 uA at 30 V, 25 C; **5 uA at TJ = 55 C** (p.2) | +/-12 V (p.1); ESD rating NOT FOUND | TJ -55 to 150 C (p.1) | Meets every line incl. Basic, but only 30 V, and it is a 5.7 A power FET: Ciss 630 pF, Qg 6 nC typ (p.2), and the highest stated leakage of the set |
| RUC002N05T116 ROHM (C510014, Extended, 52,101) `ruc002n05.txt` | 50 V (p.1) | 0.3 / 1.0 V at 1 mA (p.2) | 2.4 ohm at 2.5 V; 2.7 at 1.8 V; 4.0 at 1.5 V; 7.2 at 1.2 V (p.2) | 1 uA at 50 V, 25 C; no hot row (p.2) | **+/-8 V** (p.1); IGSS 10 uA at 8 V (p.2); ESD figure NOT FOUND | Tj 150 C, range -55 to +150 C (p.1) | Best on-state figures (rows down to 1.2 V, which would cover Q1002's 2.38 V gate), but the threshold floor is 0.3 V at 1 mA with -1.4 mV/C (p.2): the worst off-state leakage risk hot, and only 8 V on the gate |
| BSS138LT1G onsemi (C82045, Extended, 287,362) `bss138l.txt` | 50 V (p.1) | 0.85 / 1.5 V at 1 mA (p.2) | 10 ohm at **2.75 V**, ID < 200 mA, stated for TA = -40 to +85 C (p.2) | 0.1 uA at 25 V, 0.5 uA at 50 V (25 C); 5 uA at 50 V, 150 C (p.2) | +/-20 V; **HBM Class 0A**, MM M1A, CDM IV (p.1) | TJ -55 to 150 C (p.1) | Best leakage data and the only row stated over temperature, but the row is at 2.75 V, above the 2.62 V drive: fails the 2.5 V line. Weak ESD class |
| DMN63D8L-7 Diodes (C338876, Extended, 22,184) `dmn63d8l.txt` | 30 V (p.2) | 0.8 / 1.5 V at 250 uA (p.2) | 13 ohm at 2.5 V, **10 mA** (p.2) | 1 uA at 30 V (p.2) | +/-20 V, "ESD Protected Gate", IGSS 10 uA at 20 V; AEC-Q101 (p.1, p.2) | TJ -55 to +150 C (p.2) | Passes on paper, but 13 ohm tested at 10 mA only: the 20 mA LED is outside the test current, and 30 V |
| BSS138P,215 Nexperia (C75547, Extended, 280,684) `bss138p.txt` | 60 V (p.2) | 0.9 / 1.5 V at 250 uA (p.6) | **none below 5 V** (2 ohm at 5 V, p.6) | 1 uA at 60 V, 25 C; 10 uA at 150 C (p.6) | +/-20 V; AEC-Q101 (p.1) | Tamb -55 to +150 C (p.3) | Fails the 2.5 V line |
| RK7002BMT116 ROHM (C157736, Extended, 48,731) `rk7002bm.txt` | 60 V (p.1) | 1.0 / **2.3 V** at 1 mA (p.2) | 12 ohm at 2.5 V, 10 mA (p.2) | 1 uA at 60 V (p.2) | +/-20 V; 2 kV HBM (p.1) | -55 to +150 C (p.1) | Fails the threshold line |

Recommendation: **NX138BKVL (C551589)** for Q106, Q1002 and Q1701, and for Q105 unless option (b) or (c) of concern 2 is chosen. It is the only candidate that is 60 V and has both a 1.5 V threshold ceiling and an RDS(on) maximum at 2.5 V. Second choice if a Basic part is wanted above all: AO3400A (C20917), accepting 30 V and 5 uA at 55 C. No candidate has a guaranteed leakage figure at 85 C; that gap is the same for all of them and only matters for the FB leg.
