# Pin-by-pin audit: `mppt` (block 1, U301 LT8491) and `power_in` (block 2)

Date 2026-11-03. Repo state: working tree at 9b9f5d8 + uncommitted routing changes (schematic sources unchanged by them).
Read-only review. Nothing in the repo was edited or built.

Sources used:
- `design/prompt.md` (Rev B.1), `design/blocks/mppt.yaml`, `design/blocks/power_in.yaml`, `design/blocks/mcu.yaml` (interfaces only)
- `build/netlist.net` (every connection below was confirmed in the netlist with a parser, `scratchpad/scripts/nl.py`)
- `docs/calcs/mppt.md`, `docs/calcs/power_in.md`, `docs/review_logic_2026-11-02.md`, `docs/review_checkpoint2.md`, `design/audit_report.md`, `design/reuse_log.md`, `docs/board_definition.md`
- `refs/lt8491.txt` (LT8491 DS Rev 0), `refs/dc2703a.txt` (DC2703A demo manual)
- TI datasheets downloaded this session from ti.com/lit/ds/symlink/: tps3701.pdf (SBVS240), lm74500-q1.pdf (SNOSDB7), ina226.pdf, sn74lvc1g17.pdf, tps709.pdf (copies + text in `scratchpad/ds/`)
- LCSC part pages for C25086 and C154685; BatterySpace pack listing (URLs at the end)
- Calculations: `scratchpad/scripts/calc.py` (numbers below are its output)

Tags: **[DS p.N]** read in that datasheet page; **[netlist]** confirmed in build/netlist.net; **[calc]** my arithmetic; **UNVERIFIED** = could not be proven.

---

## 0. Summary of findings

| # | Class | Ref | Finding | Smallest fix |
|---|---|---|---|---|
| B1 | **BLOCKER** | U301 | **A factory-fresh LT8491 does not charge.** BOOT_INIT_CHRG_EN = 0x00 "Don't start charging automatically after startup" [DS p.29]. CTRL_CHRG_EN is reloaded from it at every power-up [DS p.18-19, Fig 6], so after each night (PV < 7.24 V turns U301 off) the charger stays off until someone writes I2C. No MCU firmware exists, so the board will not charge out of the box. | Program the EEPROM before any demo (procedure in §2.6). |
| B2 | **BLOCKER (conditional, UNVERIFIED pack behaviour)** | U101/Q101, U102/Q102 | **A pack whose PCM has opened (over-discharge) can never be recharged by this board.** With the PCM open, the pack terminal collapses under the LM74500's 80-130 µA, so SOURCE stays below the 3.9 V POR [LM74500 DS §6.5]. The gate stays off, and the body diode (anode = pack) blocks VBUS → pack. The LT8491 lifts VBUS (cold start works) but no current can reach the pack. The "C3 BMS-wake path" in `audit_report.md` A2 does not exist in hardware. Whether the BatterySpace PCM self-releases without a charger is not stated (UNVERIFIED). | Bench-test the real pack first: trip its PCM, remove the load, measure the terminal voltage. If it stays near 0 V, add a DNP-able wake path per input: about 2.2 kΩ 2512 in series with a diode from VBAT to PWRIN_A_IN (and to PWRIN_B_IN). It lifts SOURCE above 3.9 V; the LM74500 then enhances the FET. Check the reversed-pack case with it fitted (§4.1). |
| M1 | MAJOR | U301 EEPROM table (calcs/mppt.md §9) | The planned table sets CFG_TERMINATE = 0x00, with SOLAR_S3_ENABLE = 1. Stage 2 → Stage 3 at C/10 happens only when SOLAR_S2_C10_TERM_EN = 1 *and* SOLAR_S3_ENABLE = 1 [DS p.55]. With 0x00 the LT8491 "will charge ... to the desired Stage 2 voltage limit, maintaining that limit indefinitely" [DS p.71]. **Float 13.51 V is never used; the pack sits at 14.4 V all day.** | Write CFG_TERMINATE = 0x10 (SOLAR_S2_C10_TERM_EN). Keep CHRG_MISC = 0x0E. C/10 is still battery + load (0.83 A), so the firmware rule in calcs §9 is still needed when loads run. |
| M2 | MAJOR | R322 (RSENSE2) | The ceiling is 8.28 A typ (7.6-8.8 A over the IMON_OUT gain tolerance). For the identified 6.6 Ah BatterySpace pack that is **1.25-1.33 C into a lone A pack**, not "about 1 C" (spec block 1). BatterySpace lists a 3 A charger for this pack (UNVERIFIED as a max-charge spec). The spec rule "if the pack's maximum charge is under 1 C, change RSENSE2" now applies. | R322 → 7.5 mΩ (6.6 A) or 10 mΩ (5.0 A), per the pack datasheet. Recheck the trickle current (stays ≥ 20 % of IOUT(MAX)) and the CFG_RSENSE2 value. |
| M3 | MAJOR | U105 + R105 | **Battery-only power-up leaves the Pi and Starlink off.** SUP_OK needs VBUS > 13.37 V typ (12.91-13.95 V). A resting LiFePO4 pack sits at about 13.0-13.3 V over most of its SoC. With no PV (night pack swap, indoor demo without a supply), the Witty Pi output and Starlink stay off until the charger lifts the bus. This conflicts with the spec bring-up test "battery-only startup" (prompt.md l.517). It is the intended result of decision H3, but the side effect is not written down. | Decide and document. Either accept it, or move VON down: R105 = 32.4 kΩ gives 13.05 V on / 11.26 V off typ [calc]. |
| M4 | MAJOR (BOM error) | R102, R103 | Value is "10R 1%", but MPN 0402WGF100KTCE / LCSC C25086 is **1 Ω** (LCSC page). The UniOhm code K = ×0.01; R304/R320 use the correct 10 Ω code ...100JTCE, C25077. JLC fits by LCSC number, so 1 Ω would be placed. The INA226 filter fc becomes about 800 kHz, and TI's 10 Ω dV/dt protection [INA226 DS §Input Filtering] is lost on a board whose packs are hot-plugged. | Change both to 0402WGF100JTCE, C25077. A script check of every UniOhm MPN against its value on all sheets found no other mismatch. |
| M5 | MAJOR (operational) | J101 / off-board fuses | **Docking an empty side pack (12.0 V) into full packs (13.6 V)** puts 12-17 A into the docking pack for tens of seconds: 1.9-2.6 C per cell. Its 10 A blade fuse runs at 120-175 % and may open; the PCM charge over-current threshold is unknown (UNVERIFIED). Board parts carry 5.6-7.7 A and survive. At 0.5 V difference: 3.8-5.4 A, no issue. Numbers in §4.5. | Field procedure: dock only packs within about 0.5 V of the bus, or dock through a precharge lead (for example 1 Ω for 10 s). Get the PCM charge-OCP from BatterySpace. |
| m1-m12 | MINOR | various | See §6. | |

No pin is miswired. Every IC pin in both sheets is connected per its datasheet, or left NC where the datasheet allows it (§1).

---

## 1. Pin-by-pin (netlist-confirmed)

### 1.1 U301 LT8491EUKJ (QFN-64, DS pinout p.4)

Netlist pin numbers match the DS pin map, including the absent HV-spacing pins 26/30/34/39/43/47 [DS p.4, netlist].

| Pin | Net | DS requirement | Verdict |
|---|---|---|---|
| 1 FBIR | MPPT_FBIN | "Connects to FBIN pin" [DS p.10] | PASS |
| 2 CA | MPPT_CA → R346 100 k to LDO33 | Table 24: 100 k pull-up = **0x10** [DS p.69] | PASS (no clash: INA226 #1 0x40, #2 0x41 [netlist U402 A0 = +3V3]) |
| 3 TEMPSENSE | J302 NTC to GND, R344 18.2 k to LDO33, C339 100 n, D307 ESD | Fig 18: 10 k B3380 + 18.2 k 1 % to AVDD [DS p.67] | PASS |
| 4 VDD, 14 LDO33, 58 AVDD | MPPT_LDO33; C329 4.7 µ/10 V 0603, C330 1 µ, C341 100 n | LDO33 "minimum 4.7 µF ceramic" [DS p.10] | PASS with m6 (effective C at 3.3 V bias is below 4.7 µF on the 0603 part) |
| 5 FBOW | R336 22.6 k → C332 82 n → R335 121 k → FBOUT | Fig 14 RCR [DS p.63] | PASS |
| 6 FBIW | R312 1.18 k → C311 1 µ → R311 5.90 k → FBIN | Fig 11 [DS p.61] | PASS |
| 7 INTVCC, 24 GATEVCC, 9 MODE | MPPT_INTVCC; C327 + C328 4.7 µ/25 V 0805 | GATEVCC to INTVCC, min 4.7 µF [DS p.10-11]; MODE = INTVCC → DCM | PASS (about 7 µF effective at 6.35 V) |
| 8 SWEN, 49 SWENO | MPPT_SWEN, R331 200 k to GND, Q309 base | "Tie to SWENO"; "200k pull-down is required" [DS p.11] | PASS |
| 10 IMON_IN, 53 IIR | R337 21 k, C333 8.2 n | RIMON_IN = 21 k [DS p.65] | PASS |
| 11 SHDN | R307 110 k / R308 21.5 k from PV_POS | Fig 19 divider, do not float [DS p.67] | PASS (7.55 V on) |
| 12 CSN, 13 CSP | R321 10 Ω from GND / R320 10 Ω from RSNS; C316, C317 3.3 n; C318 1 n diff | TA03 | PASS on topology. **UNVERIFIED:** CSP-to-RSNS / CSN-to-GND polarity could not be read from the text-extracted TA03 drawing. Confirm against the TA03 or DC2703A schematic image before routing (m10) |
| 15 FBIN | R309 95.3 k / R310 3.48 k | Fig 11 | PASS (VX2 50.42 V, VX1 6.00 V) |
| 16 FBOUT, 57 FBOR | R332 261 k + R333 2.43 k from FBTOP (Q308 from VBUS), R334 22.1 k to GND | Fig 14/30 | PASS (VS2 14.400 V) |
| 17 IMON_OUT, 50 IOW, 64 IOR | R338 97.6 k, R339 32.4 k to IOW, R340 3.01 k to IOR, C334 4.7 n | DS p.66 equations | PASS |
| 18 VC | R341 8.45 k + C335 10 n, C336 220 p | TA03 | PASS (copied; loop is a bench item) |
| 19 SS | C337 100 n | "Place 100nF" [DS p.10] | PASS |
| 20 CLKOUT, 56 CLKDET | R343 53.6 k, C338 68 n | TA03 | PASS |
| 21 SYNC | GND | "<0.5V reverts to internal clock" [DS p.11] | PASS |
| 22 RT | R342 249 k | 43.6e9/249 k ≈ 175 kHz [calc from EC table] | PASS |
| 23/25 BG1/BG2, 32/28 TG1/TG2 | 0 Ω / 0 Ω / 1 Ω / 1 Ω to Q303/Q304/Q302/Q305 gates | | PASS |
| 33/27 BOOST1/2, 31/29 SW1/2 | C312/C313 220 n 50 V; D303/D304 CMMR1U-02 (A = GVCCB via R324 3.9 Ω, K = BST) | | PASS (diode orientation confirmed in netlist) |
| 35-38 SRVO_* | NC | "unused ... can be floated" [DS p.11] | PASS |
| 40 EXTVCC | R328 10 Ω ← Q306 BSS84 (S = VOUT1) gated by ECON via Q307; C331 1 µ | Fig 32 | PASS |
| 41 CSNOUT, 42 CSPOUT | R323 10 Ω from VBUS / VOUT1; C325 470 n diff; C326 10 n CM | Fig 17 | PASS (DS recommends 22 Ω / 100 nF; TA03/DC2703A values used: m7) |
| 44 CSNIN, 45 CSPIN | R304 10 Ω from VIN1 / PV_POS; C309 470 n; C310 10 n 100 V | Fig 17 | PASS |
| 46 VIN | PV_POS; C308 2.2 µ 100 V + C301-C304 | "Must be bypassed" | PASS |
| 48 ECON | Q307 base, R327 200 k pull-down | Fig 32 | PASS |
| 51 STATUS | R347 10 k → MPPT_STATUS (MCU PA1, R514 1 M pull-down) | push-pull, VOH ≥ 2.7 V | PASS |
| 52, 60 NC | NC | "Not connected" | PASS |
| 54 VINR | R305 196 k / R306 8.06 k | Fig 12, fixed values [DS p.62] | PASS (solar mode) |
| 61 SDA, 63 SCL | U302 TCA9801 B side, no pull-ups | DS / TCA980x | PASS |
| 55, 59, 62, 65 GND | GND | | PASS |

### 1.2 U101/U102 LM74500-Q1 (SOT-23-8 DDF; pinout DS Fig 5-1: 1 EN, 2 GND, 3 NC, 4 VCAP, 5 SOURCE, 6 GATE, 7-8 NC)

| Pin | Net (U101 / U102) | Verdict |
|---|---|---|
| 1 EN | PWRIN_A_IN / PWRIN_B_IN (= SOURCE) | PASS: "EN pin connected directly to SOURCE if enable not needed" (§8.3.4, as cited in calcs; consistent with DS abs max table EN vs V(SOURCE) ≤ 0) |
| 2 GND | GND | PASS |
| 4 VCAP | C101/C103 220 n 50 V to SOURCE | PASS: DS min 0.1 µF and ≥ 10 × Ciss (8.1 nF max) = 81 nF |
| 5 SOURCE | Q101/Q102 S (input side) | PASS |
| 6 GATE | Q101/Q102 G | PASS |
| 3, 7, 8 NC | NC | PASS |
| CIN | C102/C104 100 n 50 V on input | PASS (DS 0.1 µF typ) |
| COUT | C105/C106 2 × 10 µ 50 V on VBAT | PASS |

Q101/Q102 BSC014N06NS: S = input, D = VBAT [netlist], so the body diode anode is on the input side and a reversed pack only reverse-biases it. PASS. VGS = VCAP − SOURCE 10.3-13.9 V < 20 V. PASS.

### 1.3 U103 INA226 #1 (MSOP-10)

| Pin | Net | Verdict |
|---|---|---|
| 1 A1, 2 A0 | GND, GND | PASS: 0x40 (DS Table 6-2) |
| 3 ALERT | INA1_ALERT → R510 pull-up (mcu sheet), MCU PB3 | PASS |
| 4 SDA, 5 SCL | I2C_SDA/SCL (MCU private bus, R508/R509 to +3V3) | PASS |
| 6 VS | +3V3, C108 100 n | PASS |
| 8 VBUS | VBAT | PASS: 0-36 V [DS], clamp 26 V |
| 9 IN−, 10 IN+ | R103 → VBUS, R102 → VBAT; C107 100 n diff | Topology PASS; **R102/R103 are 1 Ω in the BOM (M4)** |

Shunt R101 2 mΩ LR2512-23R002F4 = 3 W (LCSC C154685). 20 A → 0.80 W (27 % of rating). ±81.92 mV / 2 mΩ = ±40.96 A full scale. PASS.

### 1.4 U104 TPS70950 (the 5 V LDO; DBV: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT [TPS709 DS p.3])

IN = VBUS (C109 100 n), OUT = PWRIN_V5 (C110 4.7 µ/25 V 0805, about 3.5 µF at 5 V ≥ 2.2 µF). EN open: "can be left floating to enable the device" [TPS709 DS p.3]. VIN 30 V recommended, 32 V abs max [p.4]; the bus clamps at 26 V. PASS. (DS suggests 0.1-1 µF input "good practice"; 0.1 µF is fitted. PASS.)

### 1.5 U105 TPS3701 (SOT-23-6: 1 OUTA, 2 GND, 3 INA, 4 INB, 5 VDD, 6 OUTB)

- **Polarity of comparator A confirmed:** "When the voltage at this terminal drops below VIT−(INA), OUTA is driven low ... goes high when the sense voltage rises above VIT+(INA)" [TPS3701 DS p.3 pin table]. So positive feedback OUTA → INA is correct (adds hysteresis), and OUTA high = bus OK. PASS.
- VDD = VBUS (1.8-36 V), C111 100 n. INB = GND gives OUTB high-Z (INB > VIT+ would assert it), so OUTB NC is fine. OUTA pulled to 5 V (≤ 25 V rec, 28 V abs). INA ≤ 0.83 V at a 26 V surge (6.5 V rec max). PASS.
- Below UVLO (1.3-1.7 V) "OUTA is driven low" [DS p.4 note 2], so SUP_OK starts low. PASS.

### 1.6 U106 SN74LVC1G17 (DBV: 1 NC, 2 A, 3 GND, 4 Y, 5 VCC)

A = PWRIN_SUP_DLY, Y = SUP_OK, VCC = PWRIN_V5, C114 100 n, pin 1 NC (DS pinout). R110 1 M holds SUP_OK low without V5; Ioff ±10 µA at 5.5 V [DS]. PASS.

### 1.7 Power discretes

| Ref | Part | Netlist pins | Rating vs worst case | Verdict |
|---|---|---|---|---|
| Q301 | BSC070N10NS5 100 V | D = PV_CONN_N, S = GND, G via R301 100 k from PV_POS, D302 12 V zener, R302 1 M | 46 V Voc; VGS 6.9 V at 7.55 V start, 12 V clamp above. Reverse panel: body diode reverse-biased, D302 forward-clamps the gate at −0.7 V | PASS |
| Q302, Q303 (M1, M2) | BSC070N10NS5 100 V | M1 D = VIN1, S = SW1; M2 D = SW1, S = RSNS | ≥ 100 V rule met | PASS |
| Q304, Q305 (M3, M4) | BSC026N04LS 40 V | M3 D = SW2, S = RSNS; M4 D = VOUT1, S = SW2 | Bus clamp 26 V; M4 body diode points to VOUT1 (blocks backfeed) | PASS |
| Q306, Q308 | BSS84 −50 V | body diodes point *into* VOUT1/VBUS (D → S), so no leakage from the bus | VGS 7.7-8.8 V < 20 V | PASS |
| Q307, Q309 | MMBT3904 40 V | bus side only | | PASS |
| D301 | SMCJ48CA bidirectional | PV_POS ↔ PV_CONN_N (ahead of Q301) | VRWM 48 V > 46 V Voc; VC 77.4 V @ 19.4 A vs LT8491 VIN 80 V abs | PASS with m1 (2.6 V margin, waiver D27) |
| D101 | SMBJ16A unidirectional | K = VBUS, A = GND | VRWM 16 V > 14.58 V max VS2; VC 26 V @ 23.1 A < Witty Pi 30 V, TPS709 30/32 V, INA226 36 V, TPS3701 36 V, C324 35 V, M3/M4 40 V | PASS |
| D303, D304 | CMMR1U-02 200 V | | > VIN + GATEVCC | PASS |
| D305, D306 | DFLS1100 100 V | K = SW1/SW2, A = GND | | PASS |
| L301 | XAL1510-153, Isat 23 A, Irms 13 A | | Peak 11.9 A at 10 A / 46 V [calc] | PASS (current-limit vs Isat UNVERIFIED, m9) |
| F301 | 0451010.MRL 10 A 125 V, 50 A @ 125 VDC | | 7.3 A usable at 60 °C > about 6 A Isc [assumed] | PASS |
| F101, F102 | 0451020.MRL 20 A 65 V, 400 A @ 32 VDC | | 14.6 A usable at 60 °C > 11 A design | PASS (spec says 15 A; the 20 A is the documented M3 decision; pack shorts rely on the off-board fuses + BMS, D10) |
| R303, R322 | 6 mΩ 3 W | | 0.46 W at 8.8 A | PASS |
| R313 | 5 mΩ 2 W | | 0.2 W | PASS |
| R318 | 1.2 Ω 1 W | | 1 nF × 46² × 175 kHz = 0.37 W | PASS |

### 1.8 Capacitor voltage ratings

| Caps | Rating | Max applied | Verdict |
|---|---|---|---|
| C301-C307 10 µ X7S 1210 | 100 V | 46 V (77 V TVS clamp transient) | PASS; DC-bias derating at 36-46 V is about 35-45 % of nominal (m3, UNVERIFIED) |
| C308 2.2 µ, C310 10 n, C314 1 n | 100 V | 46 V + SW1 ring | PASS |
| C343 33 µ electrolytic | 100 V | 46 V | PASS (ripple share m4) |
| C319-C323 10 µ X7R | 50 V | 14.6 V (26 V clamp) | PASS |
| C324 47 µ hybrid | 35 V | 26 V clamp | PASS |
| C102/C104/C105/C106/C109/C111 | 50 V | 14.6 V; 26 V clamp | PASS |
| C101/C103 VCAP | 50 V | VCAP − SOURCE ≤ 15 V | PASS |
| C309/C325 470 n | 16 V | differential mV across shunts | PASS |
| C312/C313 BOOST | 50 V | 6.35 V across | PASS |

---

## 2. LT8491 recomputation

### 2.1 Charge voltage (DS p.64)

X = 1.211 × (1 + 143.6/22.1 + 143.6/263.43) = 9.740.
VX3 = (263.43/143.6) × (X − 1.89) = **14.400 V**. N1 = 1.219 (target 1.22), N2 = 0.806 (target 0.806). PASS.

- FBOUT reference 1.193-1.222 V [DS EC] gives VS2 = 14.23-14.58 V. That is inside 14.6 V, but 0.02 V from it (known item, bench trim via R333).
- **Float:** CFG_VS3_25C = 0x58 gives (88 + 850)/1000 = 93.8 % × 14.4 = **13.51 V** [DS p.46 formula]. In spec (13.5-13.6), at the bottom edge; over tolerance 13.35-13.68 V.
  - **But Stage 3 is never entered with the planned CFG_TERMINATE = 0x00 (M1).**
  - Factory default 0x6B = 95.7 % = 13.78 V, with Stage 3 disabled by default.
- Temperature compensation: BOOT_CHRG_MISC default 0x08 = TC disabled; the planned 0x0E also has TC_ENABLE = 0. PASS.

### 2.2 Current limits (DS p.65-66)

- RSENSE1 = 0.0505/IIN(MAX) → 6 mΩ = **8.42 A input limit**. Panel Isc ≈ 6 A [assumed] + 30 % = 7.8 A. PASS.
- RSENSE2 = 0.0497/IOUT(MAX) → 6 mΩ = **8.28 A typ**. IMON_OUT gain 47-54.25 µA per 50 mV [DS EC] gives **7.6-8.8 A**. Battery + load (A1). See M2 (1.25-1.33 C for 6.6 Ah).
- RIMON_OUT 97.6 k → trickle 1208/(97.6 k × 6 mΩ) = **2.06 A** (25 % of IOUT(MAX), ≥ 20 % rule). RIOW = 24.3 k × 97.6/(97.6 − 24.3) = 32.36 k → 32.4 k. RIOR 3.01 k. PASS.
- C/10 threshold = 5 mV/6 mΩ = 0.83 A (battery + load).

### 2.3 Input dividers, PV start, bench-supply demo

| Threshold | Equation | Value |
|---|---|---|
| U301 wakes (SHDN) | 1.234 × (110 + 21.5)/21.5 | **7.55 V** (7.24-7.85 V); off 7.24 V |
| Charging allowed, LP mode on (default and planned) | VINR 395 mV (380-410) × 204.06/8.06 [DS EC p.5] | **10.0 V** (9.62-10.38 V) |
| Same, LP mode off | 225 mV × 25.32 | 5.70 V |
| FBIN MPPT range | VX1/VX2 [DS p.61] | 6.00 V to 50.42 V |
| Abs-max checks | VINR at 46 V = 1.82 V (< VDD + 0.5); SHDN at 80 V = 13.1 V (< 30 V); FBIN at 46 V = 1.62 V (< 30 V) | PASS |

**Bench demo with a 30-36 V supply, 2-3 A CC:**
- VINR is wired for solar mode (no power-supply-mode pull-down), so U301 treats the supply as a panel.
- A CV/CC supply has a rectangular I-V curve. The maximum-power point is the CV/CC corner (36 V × 2-3 A = 72-108 W). The MPPT scan and the FBIN input-voltage loop should settle there.
- Expected output ≈ 0.95 × 72-108 W / 14 V ≈ **4.9-7.3 A**. That is below the 8.28 A ceiling, and the 2-3 A input is below the 8.42 A input limit.
- Input caps fine; the supply's own CC loop limits the hot-plug inrush.
- Verdict: **expected to work, UNVERIFIED** (no datasheet statement for CC supplies in solar mode; DC2703A uses power-supply mode for its DC input [DC2703A p.3 step 5]). Bench-check that the MPPT settles at the corner without hunting.
- **Prerequisites, or it will not charge:**
  1. EEPROM programmed, or CTRL_CHRG_EN = 1 written after every power-up (B1).
  2. An NTC on J302, or R345 (10 k, DNP) fitted. Open TEMPSENSE (> 96 % AVDD) = battery-disconnect fault [DS p.67].
  3. A battery present with VBAT above UV_S0. The factory UV_S0 of 35 % × 14.4 = 5.04 V is fine for a real pack.
  4. The supply's negative must stay floating from battery negative. Q301 sits in PV−; an earthed supply plus an earthed scope on battery− only bypasses Q301, which is harmless at correct polarity.
  - Also expect the loads to stay off until VBUS > 13.37 V (M3).

### 2.4 NTC network (DS p.67, Fig 18) [calc]

| T | NTC (10 k, B3380) | TEMPSENSE/AVDD |
|---|---|---|
| 0 °C | 28.2 k | 0.608 |
| 25 °C | 10.0 k | 0.355 |
| 45 °C | 4.90 k | 0.212 |
| 60 °C (box max) | 3.04 k | 0.143 (fault, no charge) |

- 18.2 k pull-up is the value the LT8491 math assumes [DS p.67]. PASS.
- Window 0-45 °C only after the EEPROM write (CFG_TBAT_MAX = 0x2D). The factory default is 0-50 °C [DS p.29].
- NTC open → TEMPSENSE > 96 % AVDD → battery-disconnect fault, charging stops. It auto-restarts when it clears (BOOT_RSTRT_IN_FLT default 0x20: NO_RSTRT_ON_DISCON_FLT = 0) [DS p.29]. NTC shorted → reads hot → over-temperature fault. Fail-safe in both cases. PASS.
- D307 ESD9B3.3: leakage ≤ 100 nA × 18.2 k = 1.8 mV error. PASS.

### 2.5 EEPROM / factory-fresh behaviour (BLOCKER B1)

From the I2C register map, boot (EEPROM) region, factory defaults [DS p.29]:

| Register | Factory value | Effect on this board |
|---|---|---|
| BOOT_INIT_CHRG_EN | 0x00 | **Charger never starts by itself.** CTRL_CHRG_EN is reloaded from it at every power-up (every dawn) [DS p.18-19 Fig 6] |
| BOOT_RSENSE1 … RFBIN1 | 0x0000 "Must be configured by user" | Telemetry only (TELE_IIN/IOUT/POUT read 0xFFFF); "does not affect charging in any way" [DS p.42-44] |
| BOOT_UV_S0 | 0x46 = 35 % VS2 = 5.04 V | Won't charge into a 0 V bus or a BMS-open pack (cold-start C3 needs 0x00) |
| BOOT_TBAT_MIN/MAX | 0 °C / 50 °C | Spec needs 45 °C |
| BOOT_CHRG_MISC | 0x08 | LP mode on, Stage 3 off, TC off |
| BOOT_TERMINATE | 0x08 | Timer termination only, and timers are off in solar mode → holds Stage 2 indefinitely |

Behaviour of an unprogrammed board with PV and battery present:
- U301 wakes at 7.55 V and passes its CRC checks; I2C is live at 0x10.
- STATUS is "OFF (CTRL_CHRG_EN = 0)" [DS Table 25]. No switching, no charge.
- The battery and the loads behave as if there were no charger.

The design documents this as a mandatory bring-up step (audit A2, review M7), but nothing on the board performs it today.

### 2.6 How to program it without firmware (smallest fix for B1)

- **Hardware path:** U302's A side is on the MCU's private bus I2C_SDA/SCL. Pull-ups R508/R509 go to +3V3, and the bus has test pads TP505 (SDA) and TP506 (SCL) [netlist].
- **Power:** PV/bench supply on J301 (> 7.55 V wakes U301 and LDO33/VCCB). +3V3 comes from the aux supply (D501 diode-OR from PV_POS/VBUS).
- **MCU:** hold U501 NRST low during the session. A blank STM32G031 may run its system bootloader, and its USART1 shares U501 pins 18/19 (PA9/PA11, PA10/PA12) with I2C_SDA/SCL (reuse_log MCU row; UNVERIFIED pin states).
- **Isolator enable:** LT_I2C_EN then floats; TCA9801's internal EN pull-up enables it (R513 is DNP).
- **Adapter:** a 3.3 V USB-I2C master (DC1613A, FT232H, CP2112, or a Pi on a jumper) at ≤ 100 kHz with clock-stretch support, clipped onto TP505/TP506/GND.
- **Sequence:** run the calcs/mppt.md §9 sequence, **with CFG_TERMINATE = 0x10 (M1)** and RSENSE2 per M2. Then:
  1. Write 0x21 = 0xCC, then 0x20 = 0x30.
  2. Poll until done.
  3. Write 0x24 = 0x99.
  4. Confirm STATUS pulses.
- **RAM-only demo alternative:** write 0x23 = 0x01 after every power-up. It is lost at the next power cycle, and the factory UV_S0 / TBAT 50 °C still apply.

### 2.7 Power stage at 46 V Voc

- M1/M2 100 V, D305 100 V, SW1 snubber 100 V, bootstrap diodes 200 V. PASS.
- M3/M4 40 V on the bus side (26 V clamp). PASS.
- L301 15 µH: ΔIL 3.26 A at 36 V, 3.77 A at 46 V; peak 11.9 A at 10 A < Isat 23 A. PASS.
- INTVCC load 19-24 mA in buck-boost. LT8705 current-limit data not read (UNVERIFIED, carried from calcs §13).

---

## 3. Supervisor TPS3701 (U105) [calc, TPS3701 DS p.3-5]

Rising (OUTA low, Rh grounded): VON = VIT+ × (1 + R104/R105 + R104/Rh) = 0.4055 × (1 + 31.65 + 0.333) = **13.37 V**.
Falling (OUTA high): VFB = (5/100 k + 0.4/3 M)/(1/100 k + 1/3 M) = 4.85 V; VOFF = 0.400 + 1 M × (0.4/31.6 k − (4.85 − 0.4)/3 M) = **11.57 V**.
Hysteresis 1.80 V. Worst case (1 % R, V5 ±2 %, VIT− 397-403 mV, internal hysteresis 2-12 mV, all corners): **VON 12.91-13.95 V, VOFF 11.19-11.96 V**. This matches calcs §3.2a. PASS on math.

- Delay (C113 4.7 µ, about 4 µF effective; LVC1G17 thresholds at 5 V):
  - Rising τ = 320 k × 4 µF → **0.87-1.24 s**.
  - Falling τ = 220 k × 4 µF → **0.71-0.93 s** deglitch.
- Divider current 12 µA ≫ 100 × 25 nA IIN. PASS.
- **SUP_OK drives** [netlist]:
  - R203 → Witty Pi switch Q202 (output ON ⇔ SUP_OK high AND WP_OFF low);
  - D404 cathode → Starlink LM5176 EN (pull-down only, overrides fail-safe ON per spec);
  - R515 → MCU PA0 (MCU_SUP_OK).
  - SN74LVC1G17 push-pull 0/5 V.
- See M3 (13.37 V on vs LiFePO4 rest voltage) and m11 (VON max 13.95 V > float 13.51 V; acceptable because any trip restarts the charger through Stage 2 at 14.4 V).

---

## 4. Protection behaviour with numbers

### 4.1 Reverse polarity, J101 (A pack and B-bus)

- **Reversed pack on a dead input** (the prototyping failure). SOURCE = −14.6 V, so the LM74500 is below POR and the gate stays at SOURCE. The body diode (anode = input) is reverse-biased.
  - Q101 VDS = VBAT − (−14.6) ≤ 40.6 V even with VBUS at the 26 V clamp, < 60 V.
  - SOURCE/EN are rated to −65 V. C102 is ceramic. D101 sits on VBUS behind the FETs, so it is never forward-biased. **PASS.**
- **Reversed pack hot-plugged onto a live input** (other pack present, gate already on): shorted through Q101 until F101/the inline fuse opens. Known and waived (H2/PI-SF3, D26: keyed housings).
- Reversed side pack at the Anderson block: the short is entirely off-board (fuse block). It never reaches J101.
- If the B2 wake resistor is added: a reversed pack with a live bus drives (13 + 14.6)/2.2 k = 12.5 mA (0.35 W) through it. With no other source it pulls VBUS to about −0.6 V (D101 forward) at about 6 mA; INA226/VBUS abs max is −0.3 V. Use a series Schottky and check this on the bench before fitting.

### 4.2 Reverse PV on J301

- The panel's + lands on PV_CONN_N, which goes to Q301's drain. Q301's body diode (S = GND anode) is reverse-biased and the gate is forward-clamped at −0.7 V by D302.
- No current loop exists through the board. D301 is bidirectional (48 V standoff > 46 V), so it does not conduct.
- **PASS.** (Install rule: PV− never bonded to ground.)

### 4.3 PV backfeed at night

- U301 off (SHDN < 7.24 V).
- **Paths from the bus to the PV side:**
  - M4 body diode points into VOUT1; M3 body diode is GND → SW2. No path from the bus back to SW1/VIN.
  - Q306 and Q308 are off (pull-downs R327/R331), and their body diodes point into VOUT1/VBUS.
  - D501 is a common-cathode OR (blocks VBUS → PV_POS).
- **PASS** by topology.
- CSPOUT/CSNOUT bias current in shutdown is not specified: **UNVERIFIED**, measure it.

### 4.4 Battery disconnected with PV present; cold start from PV with bus at 0 V

- If the NTC stays connected, U301 regulates VBUS at VS2 (14.23-14.58 V). With the NTC unplugged it faults and stops.
- **Overshoot when the pack drops out during an 8 A charge** [calc]: about 8 A × 50-100 µs loop delay into about 100-150 µF of bus capacitance gives +3-7 V. VBUS would reach 17.5-21 V, so D101 starts conducting (VBR ≥ 17.8 V) and clamps far below 26 V. Energy ≈ 8 A × 20 V × 100 µs = 16 mJ ≪ 600 W TVS rating. Witty Pi (30 V) and TPS709 (30 V) are safe.
  - **PASS, loop speed UNVERIFIED.** MODE = DCM, so the charger cannot sink current; the TVS is the only clamp.
- Loads with no battery: the DS says the LT8491 "is not designed to provide power directly to a load without the presence of a battery" [DS p.70]. Above 8.3 A of load, or with weak PV, VBUS sags, the supervisor trips (11.57 V) and recovers (13.37 V). It hiccups with about 1 s timers. Known (MPPT-4, M6/D18), not damaging.
- **Cold start, bus 0 V:**
  - **What works:** U301 starts from PV alone (INTVCC from VIN; EXTVCC is not needed) [DS p.11 pin 40]. It needs UV_S0 = 0x00 (programmed, not factory) to charge into 0 V. The aux 3.3 V runs from PV through D501, so the MCU is up.
  - **What does not:** the pack behind the LM74500 cannot be reached if its PCM is open (B2).

### 4.5 Hot-docking side packs (3 × BatterySpace 12.8 V 6.6 Ah 4S2P, 16 A PCM)

Model and assumptions [calc, `calc.py`]:
- Cell DCIR 15-25 mΩ [assumed per brief] → 4S2P = 2 × DCIR = 30-50 mΩ.
- PCM FETs + sense 5-10 mΩ [assumed]; nickel 4 mΩ; 6" 18 AWG pack leads 6.3 mΩ. **R_pack = 45-70 mΩ.**
- A path extra: 2 × 18 AWG per pole, 0.3 m (6.3 mΩ), inline 15 A blade about 5 mΩ, Mini-Fit contacts about 2 mΩ, F101 2.44 mΩ, Q101 1.45 mΩ → 17 mΩ.
- Side port: Anderson 1 mΩ + 10 A blade fuse about 8 mΩ [assumed cold R] + 5 mΩ wiring → 14 mΩ.
- B trunk to VBAT: 2 × 18 AWG 0.3 m + contacts + F102 + Q102 → 12 mΩ.
- Pack-to-pack current between side packs flows only through the off-board block, not the board. Initial current = ΔOCV / loop R. It then decays as the low pack's OCV rises; for a pack at 12.0 V the steep low-SoC knee is crossed after a few % SoC, so roughly tens of seconds to about a minute at these currents [estimate].

| Case | ΔV | Initial current into docking pack | Through board parts | PCM (16 A discharge) on source packs | 10 A blade fuse | Board parts |
|---|---|---|---|---|---|---|
| Side pack docks, 13.0 V into 13.5 V bus | 0.5 V | **3.8-5.4 A** | 1.8-2.4 A | no trip (≤ 3 A each) | holds | OK |
| Side pack docks, 12.0 V into 13.6 V (just after charge) | 1.6 V | **12.3-17.3 A** (1.9-2.6 C per cell) | 5.6-7.7 A (A pack's share via F101/Q101/Q102/F102) | no trip (each source ≤ about 9.6 A) | 120-175 % for tens of s: **may open** (ATO-class: 135 % ≈ 0.75 s-30 min, 200 % ≈ 0.15-5 s; UNVERIFIED curve) | OK: F101/F102 20 A, Q 1.45 mΩ (≤ 0.12 W), R101 not in this path |
| A pack docks, 13.0 V into two side packs at 13.5 V | 0.5 V | 3.5-4.8 A | all of it | no trip | n/a (inline 15 A holds) | OK |
| A pack docks, 12.0 V into two side packs at 13.6 V | 1.6 V | **11.3-15.3 A** | all of it | sources about 6-8 A each, no trip | side fuses about 6-8 A, hold | OK: F101 20 A (14.6 A usable at 60 °C) for < 1 min; Q101 15² × 2 mΩ = 0.45 W |

- The PCM charge over-current threshold of the docking pack is not published on the BatterySpace page (UNVERIFIED). If it equals the 16 A rating, it does not trip; if it is lower (many PCMs: about 1 C), it may.
- When the docking input is dead, the LM74500 enhances the FET 5-9 ms after SOURCE rises above 3.9 V. Before that the body diode conducts only if the new pack is *higher* than the bus. Either way the channel then carries the equalising current in either direction (no reverse comparator, DS §3). PASS.
- First pack onto a dead board: bus ceramics/hybrid charge through the body diode. About 0.06 Ω loop / 0.5 µH lead gives ζ ≈ 0.5, so overshoot ≈ 16 % → 15.8 V < 17.8 V TVS VBR. Peak about 100-200 A for tens of µs; I²t ≪ 154 A²s (F101). PASS.

---

## 5. Reused reference designs and changes (cross-checked with design/reuse_log.md)

| Block | Reference | Changes made (and verdict here) |
|---|---|---|
| MPPT controller + power stage | LT8491 DS Rev 0 TA03 p.82 (14.2 V, 10 A, 15 µH, 175 kHz) | 100 V M1/M2 (BSC070N10NS5); 40 V M3/M4 (BSC026N04LS); XAL1510 10 mm inductor; ceramic CIN + 33 µF damping electrolytic instead of 3 × 33 µF; ceramic + 47 µF hybrid COUT instead of 150 µF; VS2 network for 14.4 V; RSENSE1/2 6 mΩ; SHDN 7.55 V. Recomputed above: PASS, except M1/M2 |
| MPPT extras | DC2703A Rev 4 schematic | Schottkys D305/D306, SW1 snubber, 1 nF CSP-CSN, Fig 30/32 SWENO and ECON disconnects (BSS84 + MMBT3904), TCA9801 isolator (original glue). PASS |
| PV reverse | TI SLVAE57B §4.4 Fig 4-8 / SLVA139 Fig 2 | Low-side BSC070N10NS5 + BZT52C12 + 100 k/1 M; bidirectional TVS. PASS |
| Battery / B-bus polarity | LM74500-Q1 DS Fig 9-4/9-5 | 1.45 mΩ BSC014N06NS; no per-input TVS (single SMBJ16A on VBUS); 2 × 10 µF COUT; EN = SOURCE. PASS; B2 is a system-level gap, not a deviation from the reference |
| Bus monitor | INA226 DS Fig 6-3 | 2 mΩ 3 W shunt, 10 Ω + 100 nF filter (but BOM has 1 Ω: M4) |
| Supervisor | TPS3701 DS Fig 22 + original positive-feedback hysteresis, TPS70950 5 V rail, RC + SN74LVC1G17 delay | Original glue, math verified (§3); M3 is a threshold policy point |
| Layout | LT8705 layout checklist / Fig 13a; DC2703A top photo | Not in scope of this schematic audit |

---

## 6. Minor findings and UNVERIFIED items

| # | Ref | Finding | Fix |
|---|---|---|---|
| m1 | D301 / U301 | 77.4 V clamp at 19.4 A vs 80 V VIN/CSPIN abs max (2.6 V margin; higher surge currents exceed it). Waiver D27 relies on the external arrester. | Keep the arrester mandatory; hot-plug test |
| m2 | U301 | VS2 up to 14.58 V from the FBOUT reference spread. | Bench trim R333 |
| m3 | C301-C307 | X7S 1210 at 36-46 V keeps roughly 35-45 % (UNVERIFIED; calcs only cover 10-14 V). LP-mode minimum (about 55 µF at about 10 V) is still met; buck ripple (3.9 A rms at 8 A out) is OK across 3 hot-loop parts. | None; note in calcs |
| m4 | C343 | ESR 0.7 Ω vs about 0.03 Ω of ceramics at 175 kHz → about 0.1-0.2 A rms ripple share vs 200 mA rating (UNVERIFIED). | Measure ripple/temperature at full power |
| m5 | Pack data | Spec says the A pack is 96-99 Wh (≈ 7.6 Ah); the BatterySpace part is 84 Wh (6.6 Ah). The listing found has a 12 A PCM, not 16 A (listings disagree). | Fix the pack spec, then M2 |
| m6 | C329 | LDO33 4.7 µF 10 V 0603 gives about 3 µF at 3.3 V; with C330/C341 about 4 µF, below the DS minimum of 4.7 µF. | 10 µF 0805, or 4.7 µF 0805 25 V |
| m7 | R304/R323, C310/C326 | 10 Ω / 10 nF (TA03 / DC2703A) vs DS text "recommended 22 Ω ... 100 nF work well". | None (reference values) |
| m8 | J101 | Mini-Fit Jr with 18 AWG, 2 circuits per pole for 15 A: per-circuit derating not verified (UNVERIFIED). Mini-Fit is not rated for hot-plug under load. | Check the Molex derating chart; dock with loads off |
| m9 | R313 / L301 | Inductor peak current limit (5 mΩ × LT8705 threshold) vs 23 A Isat not computed (LT8705 DS not read). | Read the LT8705 DS, or bench-check the short-circuit peak |
| m10 | R320/R321 | CSP/CSN orientation (CSP to M2/M3 sources, CSN to GND) could not be verified from the text-extracted TA03. | Visual check of TA03/DC2703A before routing |
| m11 | U105 | VON max 13.95 V > VS3 13.51 V. Benign: a trip restarts charging through Stage 2. | Note only |
| m12 | D101 | Second fault (M1 short) puts PV through L301 onto the bus. D101 dissipates about 20 V × 6 A, fails short, and the battery fuses open. Acceptable, not a design case. | Note only |
| U1 | U301 | CSPOUT/CSNOUT bias in shutdown (night drain) not specified. | Measure |
| U2 | U301 | Bench-supply (CC-limited) operation in solar mode not documented by ADI. | Bench test |
| U3 | Off-board | 10 A blade fuse curve and PCM charge-OCP values. | Get the datasheets |

**Missing parts / test points:** none blocking.
- Rails present: PV_POS (TP301), PV− (TP302), VOUT1 (TP303), INTVCC (TP304), LDO33 (TP305), VBAT (TP101), VBUS (TP102), V5SUP (TP107), GND (TP103, TP315). Signal pads: SENSE, SUP_FB, SUP_OK, both FET gates, TEMPSENSE, IMON_IN/OUT, SWENO, VC, ECON, STATUS, LT8491-side SDA/SCL.
- No pad on PWRIN_A_IN / PWRIN_B_IN (FET sources). Useful for B2 debugging; add if routing allows.
- I2C addresses: LT8491 0x10 (CA 100 k pull-up), INA226 #1 0x40, INA226 #2 0x41. No clash.
- Unused pins all datasheet-legal.

---

## 7. Key numbers

| Item | Value |
|---|---|
| Absorb VS2 | 14.400 V typ (14.23-14.58 V) |
| Float VS3 (0x58) | 13.51 V (13.35-13.68 V); **not reached with CFG_TERMINATE = 0x00 (M1)** |
| Input current limit | 8.42 A (6 mΩ) |
| Output (battery + load) ceiling | 8.28 A typ, 7.6-8.8 A; trickle 2.06 A; C/10 0.83 A |
| U301 wake / off | 7.55 V / 7.24 V (SHDN) |
| Charging start (LP mode) | PV > 10.0 V (9.6-10.4 V) via VINR; MPPT range 6-50.4 V |
| Bench 36 V, 2-3 A CC | about 4.9-7.3 A into the battery, expected to work (UNVERIFIED), once U301 is programmed and an NTC/10 k is on J302 |
| NTC | 0 °C 0.608, 45 °C 0.212 of AVDD; open → disconnect fault, no charge |
| Supervisor | off 11.57 V (11.19-11.96), on 13.37 V (12.91-13.95), delay 0.87-1.24 s up / 0.71-0.93 s down |
| Hot-dock 0.5 V | 3.5-5.4 A: no PCM trip, no fuse, board fine |
| Hot-dock 12.0 → 13.6 V | 11.3-17.3 A: PCM discharge side OK; side 10 A blade may open; board fine |
| Factory-fresh LT8491 | **does not charge** (BOOT_INIT_CHRG_EN = 0; also UV_S0 5.04 V, TBAT_MAX 50 °C, no Stage 3, telemetry resistor registers 0) |

Sources (web):
- TI datasheets: https://www.ti.com/lit/ds/symlink/tps3701.pdf (pin table p.3, EC p.4-5), https://www.ti.com/lit/ds/symlink/lm74500-q1.pdf (§6.5 POR 3.9 V), https://www.ti.com/lit/ds/symlink/ina226.pdf, https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf, https://www.ti.com/lit/ds/symlink/tps709.pdf (p.3 EN floating, p.4 VIN 32 V abs)
- LCSC C25086 (0402WGF100KTCE = 1 Ω): https://www.lcsc.com/product-detail/C25086.html
- LCSC C154685 (LR2512-23R002F4, 2 mΩ 3 W): https://www.lcsc.com/product-detail/C154685.html
- BatterySpace 12.8 V 6.6 Ah 26650 pack (3 A recommended charger, PCM listing): https://www.batteryspace.com/custom-lfp-26650-battery-12-8v-6-6ah-84wh-16a-rate-pcm-7-92.aspx
