Verdict: WORKS (FIT for the JLC order in the battery / pack / dock domain). Findings: 0 BLOCKER, 0 HIGH, 2 MEDIUM, 4 LOW.

# Independent audit, battery / pack / dock domain (Dome A core board, D-107 state), 20 Dec 2026

Scope: sheets 07 (ICHG), 08 / 09 (A-pack temperature gates), 10 (charge OV barrier), 11 / 12 (packs A1 / A2), 13 / 14 (docks R / L), 15 (bank monitor), and the copper of every battery net. PV, charger power stage, Pi rail and Starlink are out of scope except where they touch these nets.
Inputs: `out/d107/netlist.xml`, `out/fab/BOM_JLC.csv`, `out/d107/dump/*` (board geometry), `out/d107/power_paths.txt`, `erc.json`, `drc_refill.json`, `intent_rules.txt`, `state/DECISIONS.md`, `state/calcs/*`, `out/HARNESS.md`, `out/BRINGUP.md`, `out/PI_SOFTWARE.md`. Datasheets: the PDFs and text extracts in `refs/datasheets/`. I did not re-run KiCad ERC/DRC, as instructed.

Already known and owner-accepted, so not re-raised: BAT-001 (reversed wing, D-104 c), BAT-002 (ORed discharge, D-083), BAT-003 (live dock contacts), CHG-001 / D-078 (hung Pi with a dock line high), 10 A dock fuse band (D-082), A packs hot in the box (D-058).

## Findings

### M1 (MEDIUM). The pack temperature gates also disconnect solar from the station load. With hot A packs and no Pi dock control, the station runs only on its batteries in full sun.
- **Evidence (netlist `out/d107/netlist.xml`):**
  - VBAT_SYS (Pi buck U1001.8, dish switch U1201.15) is fed only from BAT_BANK, through R501.
  - BAT_BANK is fed only by the eight discharge FETs Q305 / Q306 / Q325 / Q326 / Q403 / Q404 / Q433 / Q434, from the pack nodes.
  - CHG_BUS reaches a pack node only through the four LM74800 charge paths (U304, U324, U407, U437). JP104 (CHG_BUS to VBAT_SYS) and JP103 are DNP.
  - So charger current reaches any load only through an enabled charge path.
  - The A paths enable only when REGN is up and the pack NTC sits inside the U104 / U102 window. I computed that window independently as 2.3 to 2.9 C cold and 42.7 to 43.0 C hot, nominal, for B3380 to B3435. It matches `calcs/a_pack_temp_gate.md` at 2.15 / 42.87 C.
  - The dock paths enable only on Pi GPIO (P1_CHG_EN / P2_CHG_EN, pulled down by R429 / R459).
- **Context:**
  - `calcs/pack_temp_energy.md` (D-058) models the A packs at 40 to 68 C in the box.
  - `out/PI_SOFTWARE.md` line 6: "None of this exists as a software image yet".
- **Why it matters:**
  - D-058 says only that the A packs would not charge. The case it does not state: an A pack above about 43 C, with the wings absent, outside 0 to 45 C, or no Pi software driving the dock lines (day one, halted Pi, crashed loop).
  - In that case no charge path is on, and the Pi and the dish run from the packs in full sun.
  - The bank can reach the 10.44 V Pi cut in daylight. The station restarts only when an A pack cools below about 43 C, which on the modelled hot day is not before evening (A-pack minimum 43 C, `pack_temp_energy.md` table).
- **What would settle it:**
  - An owner decision, informed by this.
  - The R-011 closed-box sun test with a thermocouple on an A pack and the Pi + dish loaded.
  - Dock-control software must exist before deployment (see M2).
  - Do NOT fit JP104 as a fix. It creates a pack-to-pack path: pack, then its discharge pair, then BAT_BANK, R501, VBAT_SYS, JP104, CHG_BUS, then another pack's charge path.
  - A rev-B fix that keeps pack isolation: one ideal diode from CHG_BUS to VBAT_SYS. It blocks toward CHG_BUS, so the charger can feed the load whatever the pack gates say.

### M2 (MEDIUM). The Pi software deliverable does not contain the per-path charge-current loop, which is the only thing that holds each pack at its charge limit above the 2.2 A no-firmware ceiling.
- **Evidence:**
  - `out/PI_SOFTWARE.md` (read 20 Dec; another session edited sections 1 and 5 and added section 6 at 16:06 the same day; the loop is still absent) names the "charge-control loop" only as the thing that kicks the watchdog (line 13).
  - It does not give:
    - the U502 address (0x10, ADDRSEL to GND, pac195x p.36 table: "0 (GND) 0010 000");
    - the channel map (CH1 A1, CH2 A2, CH3 dock R, CH4 dock L, netlist U502 pins 11/12, 13/14, 8/7, 10/9, matching pac195x pin table p.13);
    - the scale (5 mohm, 100 mV FSR = 20 A, 1.50 uV LSB = 0.30 mA, pac195x p.6);
    - the thresholds (A 3.00 A, docks 2.85 A as read), the 2.80 A safe total, or the 100 ms period.
  - Those numbers exist only in `state/ARCHITECTURE_V7.md` line 60 and DECISIONS D-044 item 3.
- **Why it matters:**
  - With any dock line high, the hardware ceiling is 7.05 / 7.34 / 7.64 A. I verified this: KICHG 48 / 50 / 52 A·kohm (bq25756.txt l.498) over R181 6.81 k.
  - The wing maximum is 6.6 A (`datasheets/batteryspace_266.md`) and the LF-H maximum is 3.45 A.
  - The firmware author reads PI_SOFTWARE.md, not ARCHITECTURE_V7. Until the loop exists, the wings are never charged (day-one charging is A packs only, at 2.2 A total).
- **What would settle it:** move the loop specification, the U502 map and the scale into PI_SOFTWARE.md. Then run the BRINGUP "Kelvin taps" check (line 148) with the real loop.

### L1 (LOW). The power-path checker cannot fail on thin inner copper: it treats the 0.5 oz inner layers (15.2 um) like the 2 oz outer layers (70 um), and it reports a path width, not a current capacity.
- **Evidence:**
  - Stack-up in `kicad/dome-a-core/dome-a-core.kicad_pcb`: F.Cu / B.Cu 0.07 mm, In1 to In4 0.0152 mm.
  - `scripts/d102_power_paths.py` erodes every layer the same way.
- **Test I ran:** the same script restricted to F.Cu + B.Cu.
  - Every battery net gives the same bottleneck as the stored run, so the battery current really is carried on outer copper. That part is a pass.
  - But CHG_BUS and CHG_OUT come out disconnected (-1).
  - CHG_BUS reaches D107 (the clamp at 119.6, 28.9) only through 0.8 mm In2 / In3 straps (0.5 oz), yet the checker reports "CHG_BUS 0.80 PASS".
  - CHG_OUT's only inner-joined pad is D104, which is DNP.
- **Why it matters:** no effect on this board at normal currents. But the gate would pass a main battery path routed as a 0.8 mm 0.5-oz inner track, which carries about a quarter of the current of the same width on an outer layer. RISKS line 549 already says that JP103 / JP104 must not be fitted without a wire.
- **What would settle it:** scale the opening width by copper thickness, or add an outer-only pass plus a resistance solve to the gate.

### L2 (LOW). The pack-node copper from each fuse holder to its discharge FETs is the largest board resistance in each pack path: 4.6 to 6.9 mohm, against about 3 mohm for the FET pair. Not overstressed at design current.
- **Evidence:** my resistance solve on `out/d107/dump` (0.1 mm grid, 20 C copper, vias 0.3 mm drill with ASSUMED 20 um plating, all six layers at their real thickness):

| Path | R (mohm) | at 7.4 A: drop / copper loss | Peak current density (location, mm) |
|---|---|---|---|
| F431 -> Q433 / Q434 (P2_PK) | 6.93 | 51 mV / 0.38 W | 374 A/mm2 F.Cu (46.6, 56.4); 135 A/mm2 In2 (52.1, 53.2) |
| F301 -> Q305 / Q306 (PK_A1) | 5.94 | 44 mV / 0.33 W | 276 A/mm2 F.Cu (88.2, 52.3); 186 A/mm2 In2 (89.7, 46.0) |
| F321 -> Q325 / Q326 (PK_A2) | 4.97 | 37 mV / 0.27 W | 268 A/mm2 F.Cu (70.5, 50.0) |
| F401 -> Q403 / Q404 (P1_PK) | 4.61 | 34 mV / 0.25 W | 255 A/mm2 F.Cu (115.7, 42.1); 161 A/mm2 In2 (111.3, 42.7) |
| Q433 / Q434 -> R501 (BAT_BANK) | 3.61 | 27 mV / 0.20 W | 109 A/mm2 F.Cu (60.8, 38.1) |
| Q403 / Q404 -> R501 (BAT_BANK) | 1.93 | 14 mV / 0.11 W | 187 A/mm2 F.Cu (99.4, 35.3) |
| Q305 / Q306 -> R501 (BAT_BANK) | 0.67 | 5 mV / 0.04 W | 82 A/mm2 F.Cu (93.7, 35.1) |
| R501 -> U1201 (VBAT_SYS) at 5 A | 8.23 | 41 mV / 0.21 W | 110 A/mm2 F.Cu (106.5, 65.0), a 0.8 x 16 mm F.Cu strip |
| R501 -> U1001 (VBAT_SYS) at 2.6 A | 20.0 | 52 mV / 0.14 W | 44 A/mm2 B.Cu |
| F401 -> Q408 (dock R charge) at 7.34 A | 2.67 | 20 mV / 0.14 W | 113 A/mm2 |
| R423 -> Q405, Q109 -> R423, Q109 -> all four shunts | 1.33 / 0.90 / 0.64 | under 10 mV | 67 to 126 A/mm2 |

- **Why it matters:**
  - At 7.4 A this is under 0.4 W per node, spread over 150 to 300 mm2 of pour, so it is not overstressed.
  - In the 12.6 A limiter band that D-083 accepted, P2_PK reaches about 1.1 W and PK_A1 about 0.94 W, concentrated at the necks listed.
  - Add the fuse (7.42 mohm cold) and the holder (up to 2 x 5 mohm, XF-508P drawing), and each pack path dissipates about 1.5 W at 7.4 A within about 40 mm of the fuse holder, which sits 0.8 mm under the lid (D-107 c).
- **What would settle it:** put thermocouples at the four neck coordinates above during the 10 A, 1 h dock soak already in the plan (audit BAT-002). No copper change before the order.

### L3 (LOW). `out/PI_SOFTWARE.md` section 4 ("An open sensor reads about 0.60 V") gives the wrong ADC reading for an open wing NTC: it says about 0.60 V, but the circuit gives 0.464 V.
- **Evidence:**
  - Open NTC: 3.3 V x 187.7 k / (47 k + 187.7 k) = 2.64 V at P1_NTC, then x 33 k / 187.7 k = 0.464 V at U465 AIN0 (R416 to R419, netlist sheet 13). `state/calcs/wing_ntc.md` line 80 also says 464 mV.
  - Window at the pin: 0.073 V (45 C) to 0.223 V (0 C), B3435 [calc]. A short reads 0.026 V.
- **Why it matters:** a firmware open-sensor threshold placed at 0.55 V would misclassify an open lead as a pack below -40 C. It is still outside 0 to 45 C, so it is safe, but diagnostics would be wrong. With the PGA at +/-0.256 V the open reading saturates.
- **What would settle it:** a one-line document fix, giving the PGA range to use as well.

### L4 (LOW). The fuse blades are silver-plated and the holder clips are tin-plated.
- **Evidence:** Littelfuse MINI datasheet p.1: "MINI (Silver Plated)... 0297xxx.WXNV"; the tin version is 0297xxx.WXT, with a system level of -40 to +85 C. XFCN XF-508P drawing: "PCB Terminals: Tin Plated Cu Alloy". Already logged as D-107 g L3 / RISKS R-035.
- **Why it matters:** mixed-metal fretting at a 7 to 10 A contact in humid air, over months, raises the contact resistance, and the holder already allows up to 5 mohm per contact.
- **What would settle it:** an owner decision: keep it and inspect at service, or buy 0297010.WXT (not checked for stock).

## Answers to the five questions

**1. Ideal-diode and back-to-back stages: all correct against the datasheets.**

| Item | Datasheet | Design | Verdict |
|---|---|---|---|
| LM74700 discharge stages, 8 units (U302 / U303 / U322 / U323 / U405 / U406 / U435 / U436) | EN high 2.6 V max, EN abs max 65 V (SNOSD17G p.4, p.5) | EN from ANODE through 10 k; EN sink 3 to 5 uA, so about 50 mV drop | OK |
| | VCAP to ANODE at least 0.1 uF (p.5 recommended operating conditions) | 0.47 uF | OK |
| | ANODE capacitance at least 22 nF | 0.22 uF on each pack node | OK |
| | External FET VGS rating at least 15 V; VCAP to ANODE charge-pump turn-off 11.6 to 13.9 V | NTMFS5C670NL, +/-20 V | OK |
| LM74800 charge paths (U304 / U324 / U407 / U437) | VS / C / VSNS / SW tied to the common drain, CAP 0.1 uF to VS, 0.1 uF VS to GND (lm7480-q1 Table 6-1 p.3) | as specified | OK |
| | OV pin | tied to GND (no trip) | OK |
| | RTN | floating (netlist) | OK |
| | EN/UVLO rising threshold 1.267 V max | driven from REGN (5 V) or Pi GPIO (3.3 V) | OK |
| | Gate drive: DGATE 10 to 13 V, HGATE 10 to 14.5 V (p.5 to 6) | within the FETs' +/-20 V | OK |
| U105 OV barrier | V(OVR) 1.195 to 1.267 V, V(OVF) 1.091 to 1.159 V | R164 124 k / R165 10.0 k, ratio 13.4: trip 16.01 to 16.98 V, release 14.62 to 15.53 V | OK: release stays above the 14.31 V absorb maximum (`intent_rules.txt` R4 row) and the trip stays under the SMDJ16A VBR minimum of 17.8 V (Brightking table) |

- **Body diodes, walked net by net:**
  - Discharge FETs: S on the pack node, D on BAT_BANK. They conduct pack to bank only.
  - Charge pairs: common drain, so when EN is low they block both ways.
  - With JP103 / JP104 / JP302 / JP322 / JP401 / JP431 DNP, no pack can charge another.
  - The charger reaches every pack whose path is enabled. LM74800 V(AC_FWD) 150 to 200 mV (p.6) gives a float dead band of about 0.18 V. That is harmless for LiFePO4, and a load sag closes it.
- **BSC0805LS (Q108 / Q109), checked against the Infineon datasheet Rev 2.1 PDF pages 1 to 5 directly; LCSC C534374 = Infineon BSC0805LS, confirmed on lcsc.com:**
  - 100 V; VGS +/-20 V; RDS(on) 7.0 mohm max at 10 V and 8.5 mohm max at 4.5 V; VGS(th) 1.1 to 2.3 V; RthJA 50 K/W on 6 cm2; ID 14 A at TA 25 C on that board.
  - The design drives it at 10 V or more, where 7.0 mohm is guaranteed.
  - At the 7.8 A ceiling, with a hot factor of about 1.6 (ASSUMED, curve not read), dissipation is 0.68 W per FET, a rise of about 34 K: Tj about 95 C at 60 C board.
  - SOA: no linear-mode duty in normal use. DGATE regulation is 10.5 mV x I, which is milliwatts.
- **NTMFS5C670NL (pack paths; LCSC C179626 = onsemi NTMFS5C670NLT1G, confirmed):** 60 V, 6.1 mohm max at 10 V.
  - Discharge pair at a 7.4 A one-pack load: 0.13 W per FET if shared. If one LM74700 wins the 13 to 29 mV regulation spread and its FET carries everything: 0.50 W, a rise of about 21 K at 41 K/W.
  - Charge pair at 3.0 A: 0.17 W per pair. At the 7.34 A ceiling: 1.0 W per pair.

**2. Fuses.**
- 0297010.WXNV (LCSC C151094 = Littelfuse 0297010.WXNV, confirmed): 32 V DC, 1000 A interrupt, 7.42 mohm, I2t 93 A2s (datasheet p.1).
- The highest steady voltage on PK nets is 14.6 V (charger absorb maximum 14.31 V), or 15.6 V at the wing PCM over-charge. The OV-barrier fault maximum is 17.3 V and the TVS clamp is a 26 V transient. 32 V is adequate.
- Rerating from the curve on p.1: about 100 % at 25 C, 96 % at 50 C, 93 % at 70 C.
- One wing carrying the 7.4 A design load runs at 77 to 80 % of the rerated rating. That is inside the hold region (110 % holds for 360,000 s) and at the edge of an 80 % rule. Owner-accepted (D-082).
- Holder XF-508P-B-B (LCSC C19727305, confirmed MINI holder): 15 to 30 A, -40 to +125 C.
  - The two legs of each clip are 3.40 mm apart and the clips are 9.80 mm apart. The footprint gives the same pad number to the two legs of one clip (dump: F301 pads "1" at x 96.41, pads "2" at x 86.61). Correct.
  - The drawing asks for holes of at least 1.6 mm; the footprint has 1.8 mm.

**3. Temperature, low voltage, sense.**
- A-path windows: see M1 (inside 0 to 45 C).
- BQ25756 TS: R171 / R172 put it at 55.95 % of REGN (55.4 to 56.5 % with tolerance), inside VT3_RISE 46.55 % max to VT2_FALL 66.45 % min (bq25756.txt l.675, l.701). The charger never suspends.
- ICHG ceilings, recomputed: no line 2.12 / 2.21 / 2.30 A; dock line 7.05 / 7.34 / 7.64 A; A pair 5.69 / 5.92 / 6.16 A.
- The A chain (Q112 to Q114, Q117) needs both A enables, so a temperature-gated A pack drops the pair ceiling back in hardware. Verified in the netlist.
- PAC1954 scaling: 100 mV FSR = 20 A at 5 mohm, LSB 0.30 mA. 3.00 A = 15 mV = 9,830 counts unipolar.
  - At 7.66 A the differential is 38 mV, against the 500 mV absolute maximum.
  - SENSE pins up to 40 V are allowed with VDD = 0 (pac195x p.5 note).
  - The GPIO/ALERT2 default is input, with open-drain-only output options (p.13), so tying it to GND is harmless.
- INA237: 1 mohm shunt; LSB 5 or 1.25 uV, which is 5 or 1.25 mA.
- Charge voltages: hold 13.49 V and absorb 14.22 V nominal (R110 / R111 / R112 with VFB 1.536 V).
- Pi low-voltage cut: 11.85 V on / 10.44 V off, typical (`pi_uv_cut.md`; divider ratio rechecked).

**4. Copper and connectors.**
- Copper: L1, L2.
- Connectors (Molex PS-45750 p.9, wire-to-board):
  - 2-circuit, 16 AWG HCS: 12.5 A (J401 / J431).
  - 4-circuit dual row: 18 AWG 9.5 A, 20 AWG 8 A (J301 / J321).
  - The worst A-pack share at 7.4 A is 78 % (`mixed_bank.md`), which is 5.8 A = 61 to 72 % of rating.
- J301 / J321 pin map against HARNESS:
  - The EasyEDA footprint puts pins 1 and 2 in the row nearer the peg, with 1 and 3 in one column. The KiCad library 5569-02A2 footprint (J401) also puts pin 1 in the row nearer the peg. The two independent libraries agree.
  - Netlist: J301.1 GND, J301.3 BATA1_P; J401.1 GND, J401.2 P1_PORT. These match HARNESS "3: pack +, 1: pack -" and "2: +, 1: -".

**5. Day one.**
- No hardware item stops the packs from powering the board. Each pack's discharge pair is always on (EN from its own node), and the Pi buck starts at 11.6 to 12.9 V.
- Charging on day one is A packs only, at most 2.2 A total, and only while each A-pack NTC is plugged and reads 2 to 43 C. The wings charge only once the Pi software (M2) exists.
- In a hot box, see M1.

## What I verified and found correct
- The pack, dock, OV-barrier and bank netlist, pin by pin, against the LM74700 (SNOSD17G), LM7480x (SNOSD95C) and PAC195x pin tables.
- The isolation walk: no pack-to-pack path in the as-built state.
- LM74700 and LM74800 configuration against the recommended conditions; the U105 trip and release math.
- BSC0805LS Tables 2 to 7 against the design's use; the NTMFS5C670NL figures.
- LCSC identities on lcsc.com: C534374, C179626, C3215600 (LM74800QDRRRQ1), C2941042 (LM74700QDBVRQ1), C151094, C19727305, C3687526 (PAC1954T-E/4MX), C310106 (SMDJ16A, Brightking).
- MINI fuse ratings and rerating; holder pole mapping.
- KICHG ceilings; A-path NTC windows (my own calc against the design file, within 0.5 C); TS divider; PAC1954 address, channel map and scale; INA237 scale.
- Wing NTC ADC levels; HCS connector ratings; J301 / J401 pinout against HARNESS.
- Stored ERC: 1 warning (U502.15 pin_to_pin). Stored DRC (refill): 0 errors, 46 warnings, 0 unconnected, parity 0.

## What I could not verify
- The LF-H A-pack PCM levels (OC, UV, OV): no datasheet on file.
- The actual NTC part and its beta.
- The wing PCM's behaviour at 7.6 A of charge for 5 s.
- The BSC0805LS and NTMFS RDS(on) temperature factor: the curves were not read; I assumed 1.5 to 1.6.
- Via plating thickness: I assumed 20 um.
- The neck temperatures: a resistance solve is not a thermal solve.
- Contact resistance of the holder in service.
- The Molex SD-5569 pin-1 row: I relied on two libraries agreeing, not on the drawing.
- The BQ25756 start-up into a rail with no visible battery: bench only, `dawn_start.md`.
- Box and pack temperatures: model only.
- Whether the board order has been placed.

## Checks of the checkers
- **`scripts/d102_power_paths.py`:** re-run on `out/d107/dump`. The output is byte-identical to `out/d107/power_paths.txt`.
- **Seeded fault:** I removed the inner layers from the copper. The checker then failed CHG_BUS, CHG_OUT, PI_3V3, PWRBTN_A and PWRBTN_B (-1, disconnected). It can fail, but only on loss of connectivity. It cannot see copper weight (L1).
- **Independent resistance solver:** written for this audit and run on the same dump; table in L2.
- **Interference with other tools:** the Copper `render` tool wrote `kicad/dome-a-core/copper-out/render/pcb-top.png`, a tool output folder, overwriting any earlier file of that name. No design file was touched. My scratch files were in the session scratchpad and have been deleted.

## Scores (out of 10)
- **Electrical correctness: 8.** Every controller pin and configuration checks out. The only gap is architectural: the load sits behind the pack gates (M1).
- **Protection and safety: 7.** Fuses, crowbars and the OV barrier are sound. A reversed wing and per-pack blindness are accepted, not fixed.
- **Thermal: 6.** The A packs sit in a box modelled at 40 to 68 C. Pack-path heat concentrates near the fuse holders under a lid gap of 0.8 mm or less.
- **Manufacturability: 7.** Every part is a JLC part with a verified LCSC identity. The fuse-height margin is 0.8 mm. Plating is mixed at the fuse.
- **Testability and bring-up: 7.** There are good per-port T13 tests and test points. The charger-into-ideal-diodes topology has never run on a bench.
- **Documentation and traceability: 6.** The firmware deliverable is missing the charge loop (M2), the open-NTC figure is wrong (L3), and the fuse calcs still name 0891010.
- **Schedule realism: 4.** As of 20 Dec, deployment is 4 Jan. The dock-charging software does not exist, and the EVM / dawn bench is still owed.
