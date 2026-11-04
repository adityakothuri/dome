# Block 1: MPPT solar charger (LT8491): calculations

Sheet `design/blocks/mppt.yaml` (refs 3xx). 2026-10-29.

## Sources

| Tag | Meaning |
|---|---|
| [checked] | Read in the primary document this session |
| [calc] | My arithmetic (scripts in the session scratchpad `mppt_calc/`) |
| [assumed] | Not read in a datasheet; needs checking |

- **LT8491 DS Rev 0 (01/20).** Text in `refs/lt8491.txt`. The PDF came from the rlocman mirror (`https://www.rlocman.ru/i/File/2020/03/25/LT8491.pdf`, 82 pages). I viewed the p.82 typical application **TA03** ("14.2 V flooded lead-acid charger", 10 A, VOC < 53 V) and Fig. 28 as images [checked].
- **DC2703A demo manual Rev 0**, schematic DC2703A rev 4 (pp. 9–10, viewed as images) [checked].
- **TCA9803 SCPS267B** and **TCA9801 SCPS265B** (fetched from ti.com this session) [checked].
- **BSC070N10NS5** Rev 2.3 [checked].
- **XAL1510** Coilcraft datasheet, via the URL in the KiCad footprint [checked].
- **SLVAE57B §4.4 / Fig. 4-8** and **SLVA139 Fig. 2** [checked].
- **Checkpoint 3 re-picks (2026-10-30)**, datasheets fetched as the LCSC/JLC copies: Littelfuse 451/453 (rev 06/15/17), Infineon BSC014N04LS Rev 2.7 and BSC026N04LS Rev 2.3, JST VH and GH catalogues, Panasonic FK and ZC, MA series (MA25V100M6x6) Rev 2.0, Honorcap RVT [checked]. Page/table cited at each use.
- **Not obtained: the LT8705 data sheet.** The LT8491 refers to it for the power-stage equations (inductor, RSENSE, compensation, gate drive), but analog.com times out and the LCSC copy is gated. The power stage therefore **copies TA03**: same output voltage class, the same 10 A, and a near-identical input (TA03 VOC < 53 V, ours ≤ 46 V). I did not recompute it from LT8705 equations. This is the main open item.

**Reference followed:** TA03 for every value it defines. DC2703A for the parts TA03 lacks (Schottkys, snubber, CSP/CSN differential cap, EXTVCC and FB disconnect transistors).

## 1. PV input and protection

| Ref | Value | Basis |
|---|---|---|
| J301 | **JST B2P-VH vertical** (checkpoint 3; was S2P-VH right-angle) | MC4 bulkhead + pigtail (spec; D2). See §1a |
| F301 | 10 A Nano2 0451010.MRL | Spec fuse table. **125 V AC/DC** [checked Littelfuse 451/453 DS rev 06/15/17 p.2; the 65 V rating applies only to 12–20 A]. Interrupting 50 A @ 125 VDC, 400 A @ 32 VDC [checked]. 60 °C: 10 × 0.75 × 0.97 = 7.3 A usable [checked p.3 curve + calc] > ~6 A Isc [assumed] and 3.3 A design. The only high-current fault source on this path is a battery backfeed through a failed converter (≤ 26 V bus clamp), inside the 400 A @ 32 VDC rating |
| D301 | SMCJ48CA, **bidirectional** | A7: on a reversed panel a unidirectional TVS ahead of the low-side FET would conduct. VR 48 V > VOC 46 V; VC 77.4 V at 19.4 A [checked LCSC/Littelfuse]. **LT8491 VIN/SW abs max is 80/81 V** [checked p.4], so this leaves only 2.6 V of margin at full Ipp; the external arrester carries the real surge |
| Q301 | BSC070N10NS5 | Low-side N-FET in the PV− return (SLVAE57B Fig. 4-8) [checked]. 100 V; 7.0 mΩ max at 10 V, 10.2 mΩ max at 6 V [checked]. Loss 3.3² × 8.4 mΩ ≈ 0.09 W |
| R301 | 100 k, 0805 | Gate feed from PV_POS: (46 − 12)/100 k = 0.34 mA; 12 mW. 0805 for its 150 V working voltage |
| D302 | BZT52C12 | VGS clamp 12 V (< 20 V max). On a reversed panel it forward-clamps VGS to −0.7 V, so the FET stays off |
| R302 | 1 M | Defined gate-off with no panel. At VIN = 6 V, VGS = 5.45 V: the FET is on but resistive while the MPPT scans that low (low current there) |

### 1a. Connector J301 (checkpoint 3) [checked JST VH DS, LCSC C160315 copy]

- **B2P-VH(LF)(SN)**, LCSC **C160315**, stock 247,089 (alt C20571196 B2P-VH, 3,004). Footprint `Connector_JST:JST_VH_B2P-VH_1x02_P3.96mm_Vertical`, pin 1 = PV+, pin 2 = PV−, same as before.
- Rating 10 A at 16 AWG, 250 V AC/DC (DS p.1).
- **THT, single row, post 1.14 mm square:** put it in the rear strip with both leads over the rear pocket (x 5–89, y 5–11). The lead field is 1.14 mm deep in y.
- **Height:** post top is 7.7 + 3.2 = 10.9 mm above the board (DS p.3 top-entry drawing; the EasyEDA C160315 model gives 10.3 mm). The VHR-2N housing is 13.3 mm tall (DS p.2). Mated top is about 3.2 + 13.3 = 16.5 mm [calc from DS]. Add the 16 AWG exit bend (OD ≤ 3.0 mm, inner radius about 1 × OD) for about **25.5 mm**, under the 28 mm rear-strip limit [assumed bend radius].
- **Terminal correction:** 16 AWG needs **SVH-41T-P1.1** (20–16 AWG, insulation 1.7–3.0 mm). The old note said SVH-21T-P1.1, which only takes 22–18 AWG (DS p.2).

How reversal is handled: the panel return can only close through Q301 (body diode reverse-biased, channel off), so nothing on the board sees a negative voltage. **Install rule: PV− must never be bonded to ground, chassis or battery−** (A7).

## 2. Input sense, VIN networks

- **RSENSE1** = 0.0505/IIN(MAX) (DS p.65) [checked].
  - Panel Isc is about 6 A [assumed; 2 × 100 W 12 V-class in series]. The DS asks for 20–30 % margin, so IIN(MAX) should be ≥ 7.8 A.
  - **6 mΩ → 8.4 A** [calc]. It stays below 25 mΩ (DS limit).
  - Loss at 3.3 A: 65 mW. Part: Yageo PA2512 6 mΩ 3 W.
- **CSPIN/CSNIN filter** (DS Fig. 17): 10 Ω + 470 nF, plus CC1 = 10 nF 100 V [checked].
- **VINR** = 196 k / 8.06 k (fixed by DS Fig. 12) [checked].
- **SHDN** = 110 k / **21.5 k** (review L9, checkpoint 3; was 35.7 k).
  - The old divider started at 1.234 × 145.7/35.7 = 5.04 V, below the 6 V VIN minimum [checked EC table, `refs/lt8491.txt` l.266], so the part could cycle at dawn.
  - V_on = 1.234 × (110 + 21.5)/21.5 = **7.55 V typ** [calc]. SHDN threshold 1.184–1.284 V [checked EC table] gives **7.24–7.85 V**; 1 % resistors add about ±0.1 V.
  - V_off = (1.234 − 0.050 hysteresis) × 6.116 = **7.24 V typ** [calc, hysteresis checked EC table].
  - SHDN bias current is 11 µA typ at VSHDN = 12 V [checked]. At the start point (1.23 V) it is about 0, so it shifts nothing. Divider current at 46 V is 0.35 mA.
  - SHDN abs max is 30 V [checked]: at 80 V (TVS clamp) SHDN = 13.1 V.
  - 7.5 V is still far below Vmp (≈ 36 V), so harvest is unaffected. At dawn the panel passes 7.5 V open-circuit at very low light, where no power could be harvested anyway.
  - R308 = 0402WGF2152TCE, LCSC C25872 (stock 340,080).
  - PV dark gives SHDN low and VIN Iq = 0–1 µA [checked EC table].
- **Input FB network** (DS p.61 eqs, Fig. 11). VMAX = 50 V (46 V VOC plus margin):
  - RFBIN1 = 97.7 k, RDACI2 = 6.11 k, RFBIN2 = 3.60 k, RDACI1 = 1.22 k, CDACI = 819 nF [calc].
  - Standard values chosen with the VX1/VX2 check equations: **95.3 k / 3.48 k / 5.90 k / 1.18 k / 1 µF**. Result: VX1 = 6.00 V, VX2 = 50.42 V [calc].
  - 95.3 k, 196 k and 110 k are 0805 because they see PV_POS.
- **Input capacitance:**
  - Low-power mode (kept on: weak light under canopy) needs about **55 µF** at VBAT 14.4 V (DS Fig. 28, read from the plot) [checked].
  - TA03 uses 33 µF × 3 electrolytic; spec says no electrolytics.
  - Fitted: **7 × 10 µF 100 V X7S 1210** (GRM32EC72A106KE05L), 4 on the panel side and 3 at the M1 drain (hot loop), plus **2.2 µF** at the VIN pin.
  - X7S at 10–14 V bias keeps about 75–80 % [assumed, typical Murata curve], about 55 µF effective. **Bench-check low-power-mode behaviour.**

### 2a. PV damping capacitor C343 (review M4, checkpoint 3)

- **Part:** Panasonic **EEE-FK2A330P**, 33 µF 100 V aluminium electrolytic, V-chip size G 10 × 10.2 mm (10.5 mm max), 105 °C / 2000 h. Impedance 0.70 Ω max at 100 kHz / 20 °C; ripple 200 mA (100 kHz, 105 °C); leakage 0.01 CV [checked Panasonic FK DS, LCSC C178571 copy, characteristics list]. Footprint `Capacitor_SMD:CP_Elec_10x10`.
- **Stock:** C178571 has 249 (low; enough for prototypes). Alternate: Honorcap RVT2A330M1010, C45162 (9,936). Its DS gives tan δ 0.14 and 105 °C/2000 h, but **no 100 kHz ESR**, so its damping is not verified. No 100 V hybrid polymer in 33–47 µF was found at JLC: Panasonic ZA/ZC stop at 80 V, below the ≥ 100 V PV rule.
- **Net:** PV_POS to **GND**, the same return as C301–C304. Q301 (low side) bonds PV− to GND when the panel is the right way round. On a reversed panel Q301 is off and GND floats relative to PV−. PV_POS can then sit at most about two body diodes below GND (M2 and M1 body diodes), so the reverse bias on C343 stays ≲ 1.4 V and lasts only until the fault is found [calc; reverse-voltage tolerance of the FK series not stated, assumed acceptable briefly].
- **Damping estimate [calc, with assumed cable L]:**
  - Ceramic C ≈ 55 µF effective. PV cable plus pigtail about 2 m of loop gives L ≈ 1.5 µH [assumed]. Z0 = √(L/C) ≈ 0.17 Ω; f0 ≈ 17 kHz.
  - A parallel R–C damper with n = Cd/C = 33/55 = 0.6 has an optimum R = Z0 × √((2+n)(4+3n)/(2n²(4+n))) ≈ 0.17 × 2.2 ≈ **0.37 Ω** (Erickson, *Fundamentals of Power Electronics* §10.4, input-filter damping) [calc].
  - The FK's 0.70 Ω max at 20 °C, lower when warm, is within a factor of 2 of the optimum. The peak Q drops from ≫ 10 (ceramic only) to about 2–3, so a hot-plug overshoot stays well under 2 × Voc. **Hot-plug test with the real cable still required** (M4).
- **Area/height:** 10 × 10 mm, 10.5 mm tall (≤ 14 mm). Place it next to C301–C304 on the PV side of R303, no hot-loop requirement.

## 3. Power stage (TA03 copy, with deviations)

| Item | TA03 | Ours | Why |
|---|---|---|---|
| M1, M2 | BSC028N06NS (60 V) | **BSC070N10NS5 (100 V)** | C4: PV side ≥ 100 V |
| M3, M4 | BSC042N03LSG (30 V) | **BSC026N04LS (40 V, 2.6 mΩ max @ 10 V)**, checkpoint 3 (review M5; was BSC014N04LS) | Bus clamps at 26 V (SMBJ16A); 30 V too tight. M4 conducts 100 % in buck. See §3a |
| L1 | 15 µH SER2915H (≈ 15 mm tall) | **15 µH XAL1510-153**: 15.4 × 16.4 × **10.0 mm**, DCR 9.17/12.4 mΩ, Isat 23 A, Irms 13 A (20 °C rise) / 18 A (40 °C) [checked] | ≤ 12 mm height rule |
| f | 175 kHz (RT 249 k) | same | Keep TA03's validated L/RSENSE/compensation set. f ≈ 43.6e9/RT from DS EC table (365 k→120 k, 215 k→202 k, 124 k→350 k) [calc] |
| RSENSE (inductor) | 5 mΩ | 5 mΩ 2 W (RLM25FEER005) | TA03 at 10 A, same L and f. LT8705 current-limit threshold **not read** [assumed OK by similarity] |
| CSP/CSN | 10 Ω + 3.3 nF each | same, plus 1 nF differential (DC2703A C15) | |
| VC | 8.45 k + 10 nF, 220 pF | same | Copied; **bench-verify the loop** (different output caps, below) |
| Gate R | 2 Ω (two) | 1 Ω TG1/TG2, 0 Ω BG1/BG2 | DC2703A values; tuning positions |
| DB1, DB2 | CMMR1U-02 | same | |
| Schottkys | none | DFLS1100 across M2 and M3 (DC2703A D6/D7) | Dead-time conduction; avoids body-diode recovery |
| Snubber SW1 | none | 1.2 Ω + 1 nF (DC2703A R4/C13) | R as **2512 1 W**: C·V²·f = 0.23 W at 36 V, 0.37 W at 46 V. SW2 snubber DNP (DC2703A OPT) |
| MODE | to INTVCC (DCM) | same | Audit: DCM, positive current only |
| COUT | 10 µF ×2 + 10 µF ×2 + 150 µF electrolytic | 10 µF 50 V ×3 before and ×2 after RSENSE2, **100 µF 25 V hybrid polymer C324** (EEHZC1E101XP, 30 mΩ, 125 °C/4000 h; see §3b) | No electrolytics; the polymer gives ESR damping like TA03's bulk |

### 3a. M3/M4 re-pick (review M5) [checked Infineon DS]

| | BSC014N04LS (old) Rev 2.7 | **BSC026N04LS (new)** Rev 2.3 |
|---|---|---|
| RDS(on) max @ 10 V / 4.5 V | 1.4 / 1.9 mΩ | 2.6 / 3.6 mΩ |
| Qg typ (max) 0–10 V | 61 (85) nC | **32 (45) nC** |
| Qg typ (max) 0–4.5 V | 31 (44) nC | **16 (22) nC** |
| Qgd typ | 9.8 nC | 5.2 nC |
| Ciss typ | 4300 pF | 2300 pF |
| VGS(th) | 1.2–2.0 V | 1.2–2.0 V |
| Package | PG-TDSON-8, S1–S3 / G4 / D5–8 | same footprint and pinout |
| LCSC | C2760081 (6,017) | **C3039672 (25,333)** |

(DS p.1 key table, p.3 static, p.4 dynamic/gate charge.)

- **Qg at our 6.35 V gate drive** (INTVCC): interpolated between the 4.5 V and 10 V points, ≈ 16 + (32 − 16) × (6.35 − 4.5)/5.5 ≈ **21 nC typ, ≈ 30 nC max** [calc; was ≈ 42 nC typ for BSC014N04LS].
- **Conduction cost:** M4 carries the full output in buck (100 % on). RDS(on) at 6.35 V ≈ 3.0 mΩ max at 25 °C, ×1.4 hot ≈ 4.2 mΩ [calc; the Tj factor is assumed from the DS RDS(on)(Tj) curve shape]. At 8 A: 64.9 A² × 4.2 mΩ = **0.27 W** (was 0.14 W). That is +0.13 W at full charge, in exchange for about 7 mA less INTVCC in buck-boost (§5). Accepted: M4 sits on the heat edge with copper.
- **Dead time / edges:** Qgd halves, so TG2/BG2 edges are faster than with BSC014N04LS and closer to TA03's BSC042N03LSG. The LT8705 dead-time data is still not read (§13 item 1).

### 3b. C324 leakage (review L4, checkpoint 3)

- The old part, **MA25V100M6x6** (LCSC C46550465), specifies leakage **I ≤ 0.2 CV or 500 µA, whichever is greater** → 500 µA at 25 V [checked MA series DS Rev 2.0 p.1]. No figure at 13 V is given. The limit is 10× the 50 µA night budget allowance, so it was swapped.
- New: **Panasonic EEH-ZC1E101XP**, conductive-polymer hybrid, 25 V 100 µF, size D8 6.3 × 7.7 mm (7.8 mm max), ESR 30 mΩ at 100 kHz, ripple 1400 mA, 125 °C / 4000 h, **leakage I < 0.01 CV or 3 µA = 25 µA max at 25 V after 2 min** [checked Panasonic ZC DS, LCSC C178640 copy, specifications + standard products list]. At 13 V it is at most 25 µA and in practice lower. Same ESR, so the output damping (§3) is unchanged.
- Footprint goes from CP_Elec_6.3x5.8 to **CP_Elec_6.3x7.7** (same 6.3 mm land class, 1.9 mm taller).
- LCSC C178640, stock 4,419. Alternate EEH-ZA1E101XP C264047 (1,426), same 0.01 CV leakage and 30 mΩ.

**Ripple** [calc]: ΔIL = VOUT(1 − VOUT/VIN)/(L·f).

| VIN | ΔIL | Peak at 8 A | Peak at 10 A |
|---|---|---|---|
| 36 V | 3.26 A | 9.6 A | |
| 46 V | 3.77 A | | 11.9 A |

All well below Isat 23 A.

**Night backfeed:** with all switches off, M4's body diode points toward VOUT and M3's toward SW2. There is no DC path from the bus to VIN [checked against TA03 topology]. EXTVCC and the FB divider are switched off (below). **The CSPOUT/CSNOUT bias current in shutdown is not specified: measure it.**

## 4. Output current limit (D14) and feedback

- **RSENSE2** = 0.0497/IOUT(MAX) (DS p.66) [checked].
  - **Audit Q1 (2026-11-03): R322 is now 8 mΩ (PMR100HZPFU8L00, C509729, same part as R420) → IOUT(MAX) = 6.21 A typ, 0.31 W.** 8.3 A was 1.25C into one 6.6 Ah pack. RIMON_OUT 97.6 k now gives a 1.55 A trickle limit, still ≥ 20 % of 6.21 A. The text below is the original 6 mΩ design.
  - 6.2 mΩ is not stocked at JLC, so I used **6 mΩ → IOUT(MAX) = 8.28 A**.
  - It caps battery + load (A1).
  - Loss 0.41 W. Part: Yageo PA2512 6 mΩ 3 W.
  - Alternative: 7 mΩ → 7.1 A. **Contract note: D14 says "8 A"; this gives 8.3 A.**
- **RIMON_OUT** = 1208/(IOUT(MAXS0) × RSENSE2): **97.6 k** → trickle IOUT(MAXS0) = 2.06 A. That is ≥ 20 % of IOUT(MAX), as the DS requires.
  - **RIOW** = 24.3 k × 97.6 k/(97.6 k − 24.3 k) = 32.36 k → **32.4 k**.
  - **RIOR** = 3.01 k; CIMON_OUT = 4.7 nF.
  - These match TA03 exactly [checked].
- **RIMON_IN** = 21 k (DS-required); CIMON_IN = 8.2 nF (TA03).
- **CSPOUT/CSNOUT**: 10 Ω + 470 nF + CC2 10 nF.
- **VS2 (Stage 2 / absorb) = 14.4 V.** DS p.64 eqs with RFBOUT2 = 22.1 k [calc]:
  - Ideal values: RFBOUT1 263.3 k, RDACO2 119 k, RDACO1 23.8 k.
  - E96 search with RFBOUT1 as two series resistors: **RFBOUT1 = 261 k + 2.43 k, RFBOUT2 = 22.1 k, RDACO2 = 121 k, RDACO1 = 22.6 k, all 0.1 %** (DS recommends 0.1 %). CDACO = 1/(500 × 22.6 k) = 88 nF → **82 nF** (TA03 rounding practice).
  - Check: VX3 = **14.400 V**, N1 = 1.219 (target 1.22), N2 = 0.806 (target 0.806) [calc].
  - **Tolerance:** FBOUT reference is 1.193–1.222 V over temperature [checked], so VS2 = 14.23–14.58 V before resistor tolerance. The upper end sits right at the 14.6 V maximum. Measure at bring-up. If it is high, lower VS2 by changing R333 (the 2.43 k trim).
  - The divider draws 50 µA, only while charging.
- **FB-divider disconnect** (A4; DS Fig. 30, DC2703A Q2/Q4):
  - BSS84 (M5) is in series with the divider top. MMBT3904 is driven from SWENO, with RLIM3 = 26.1 k.
  - VGS = 100 k × 2.6 V/26.1 k ≈ 10 V [calc, DS eq.].
  - SWENO pull-down 200 k (required, DS pin 49). SWEN is tied to SWENO.

## 5. EXTVCC and bias decision (A4, C3)

**Decision: feed EXTVCC from the charger output (VOUT1), switched by ECON (DS Fig. 32).**

- **Why feed it.** INTVCC (6.35 V) is otherwise regulated from VIN.
  - Load is gate charge plus quiescent: (Qg M1 + M2 ≈ 2 × 26 nC at 6 V [BSC070N10NS5 Qg(sync) 26 nC at 10 V, checked]) × 175 kHz + 2.65 mA ≈ **12 mA** [calc].
  - From VIN that costs (36 − 6.35) × 12 mA = **0.36 W** at 36 V and 0.48 W at 46 V. From EXTVCC at 14.4 V it is 0.10 W.
  - The saving is 0.26–0.38 W inside the IC. At θJA 34 °C/W [checked p.4] the die runs about 9–13 °C cooler, which matters in a 60 °C box.
- **INTVCC load in boost / buck-boost (review M5, checkpoint 3)** [calc]. Near VIN ≈ VOUT (dawn, dusk, low light) all four switches run:
  - M1 + M2: 2 × 26 nC; M3 + M4 (BSC026N04LS at 6.35 V, §3a): 2 × 21 nC typ (2 × 30 nC max).
  - I_INTVCC = (52 + 42) nC × 175 kHz + 2.65 mA = **19.1 mA typ**; (52 + 60) × 175 k + 4.2 mA = **23.8 mA max**.
  - With BSC014N04LS it was (52 + 84) × 175 k + 2.65 = 26.5 mA typ, about 30 mA with max Qg (the review's 27–30 mA).
  - Buck region (the normal 36 V case): only M1/M2 switch, so ≈ 12 mA as above.
  - Dissipation: in buck-boost VIN is about 12–18 V. From VIN at 18 V: (18 − 6.35) × 19.1 mA = **0.22 W** (was 0.31 W). Above ≈ 1.3 A output ECON moves INTVCC to EXTVCC at 14.4 V: 0.15 W.
  - The INTVCC regulator current limit is in the LT8705 DS, which was not read. TA03 runs a heavier 4-FET set at the same 175 kHz, so 19–24 mA is below what the reference already demands [assumed by similarity].
- **Night drain (A4).**
  - The DS warns of a 305 kΩ internal load on EXTVCC [checked], and with MODE high (DCM) the automatic EXTVCC disconnect is not active [checked p.68].
  - So M6 (BSS84) is in series. It is driven by ECON through Q307 (VGS ≈ 10 V) and pulled down by 200 k.
  - ECON goes high above about 195 mV on IMON_OUT (≈ 1.3 A output) and low below 122 mV, at shutdown and when CHRG_EN = 0 [checked].
  - At night the LT8491 is in shutdown (SHDN low), ECON is low, and M6 is off. Night drain from EXTVCC is leakage only.
- **Cold start from PV alone (C3).** With a dead bus, EXTVCC < 6.4 V, so INTVCC is taken from VIN automatically [checked pin 40]. EXTVCC is only an efficiency path and is never needed to start. The LT8491 therefore needs **no bias from the aux supply**: C3's "LT8491 bias" via the aux 3.3 V regulator is not used and is not possible (EXTVCC needs > 6.4 V).
- **Other bias parts:**
  - INTVCC = GATEVCC = MODE node, 2 × 4.7 µF 25 V.
  - 3.9 Ω (TA03 4 Ω) to GATEVCC′, which feeds the bootstrap diodes.
  - LDO33 = VDD = AVDD, with 4.7 µF + 1 µF.

## 6. Battery NTC (mandatory)

- **Circuit** (DS Fig. 18) [checked]: 18.2 k 1 % from AVDD to TEMPSENSE, NTC to GND, 100 nF. Plus an ESD9B3.3 clamp for the off-board lead. A 10 k DNP footprint allows bench operation without the NTC.
- **The divider is fixed by the chip.** The LT8491 converts TEMPSENSE assuming 10 k / β 3380 and 18.2 k. The **window is set by registers, not by resistors.**
  - A B3435 part reads within 0.4 °C [calc]. The spec's "B3435 class" is fine, but B3380 is the exact match.

| T | NTC (B3380) | TEMPSENSE / AVDD | B3435 reads as |
|---|---|---|---|
| 0 °C | 28.2 k | 0.608 (2.01 V) | −0.37 °C |
| 5 °C | 22.6 k | 0.554 | 4.70 °C |
| 40 °C | 5.81 k | 0.242 | 40.26 °C |
| 45 °C | 4.90 k | 0.212 (0.70 V) | 45.35 °C |

- **TBAT registers:**
  - **CFG_TBAT_MIN = 0x00 (0 °C):** fault at ≤ 0 °C, clears at about 5 °C.
  - **CFG_TBAT_MAX = 0x2D (45 °C):** fault at ≥ 45 °C, clears at about 40 °C (5 °C hysteresis) [checked p.50].
- **Fail-safe:**
  - Open NTC: TEMPSENSE > 96 % AVDD, battery-disconnect fault, no charging.
  - Shorted NTC: reads > 65 °C, over-temperature fault.
  - Both stop charging.
- **Connector J302 (checkpoint 3):** JST GH **BM02B-GHS-TBT(LF)(SN)**, vertical SMD, LCSC **C161690** (stock 68,872). Footprint `Connector_JST:JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.25mm_Vertical`; pin 1 = TEMPSENSE, pin 2 = GND as before. SMD, so it needs no pocket. Header 4.05 + 0.15 = 4.2 mm, GHR-02V-S housing 5.7 mm (JST GH DS p.3); mated ≤ 9.9 mm plus a 26 AWG exit bend ≈ 12 mm, inside the 14 mm limit anywhere on the board [calc, upper bound]. Rated 1 A, 50 V (DS p.1).
- **MCU reads it** through TELE_TBAT (0x00, °C × 10). A second ADC on the node is not used (K5).

## 7. I2C isolation (D17, A3) and address

- **Address 0x10 confirmed:** CA = 100 k pull-up to AVDD (DS Table 24) [checked]. No clash with INA226 0x40/0x41. board.yaml is correct.
- **Buffer orientation.** The TCA980x A side goes high-Z when **either VCCA or VCCB** is below UVLO. The B side uses an internal current source and **must have no external pull-ups** [checked SCPS267B §9.3.5, pin table]. So:
  - **A = MCU bus** (VCCA = +3V3, I2C_SDA/SCL, 4.7 k pull-ups on the mcu sheet).
  - **B = LT8491** (VCCB = LT8491 LDO33, no pull-ups).
  - At night LDO33 is off, VCCB is below UVLO (1.2–1.6 V), and the A side is high-Z: the MCU bus is unaffected by the unpowered LT8491. EN = LT_I2C_EN adds a firmware isolate.
- **Part: TCA9801, not TCA9803.**
  - LDO33 current limit is 12 mA min; VDD + AVDD draw up to 6.5 mA [checked].
  - TCA9803 VCCB with both lines low draws up to 7.9 mA, total 14.4 mA > 12 mA. A held-low bus could collapse LDO33 and reset the LT8491.
  - TCA9801 draws 2.9 mA max in the same case [checked SCPS265B], about 9.6 mA total.
  - Same pinout and family. TCA9801DGKR has 112 in stock; TCA9803DGKR (5,986) is the drop-in alternate if the LDO33 budget is accepted.
- **Levels** [checked]:
  - LT8491 VIL 0.65 V vs. TCA B VOL 0.26 V.
  - LT8491 VOL 0.4 V at 3 mA (133 Ω) vs. RILC 150 Ω.
  - LT8491 VIH 2.25 V; B side pulls to VCCB = 3.3 V.
  - 100 kHz maximum with clock stretching: the MCU I2C2 must allow stretching.
- **STATUS → MPPT_STATUS:** push-pull at VDD level (VOH ≥ 2.7 V at 5 mA) [checked], so it is already 3.3 V-safe. Path is a 10 k series R into the MCU input, with a 1 M pull-down on the mcu sheet (2.97 V high).
  - Pulse codes per DS Table 25: 1 pulse/2 s = Stage 0, 2 = Stage 2, 3 = Stage 3, steady = done.

## 8. IMON_OUT trim (DNP, D14)

- Network: MPPT_TRIM PWM → 10 k / 1 µF (fc 16 Hz) → 47 k → 1N4148WS → IMON_OUT.
- **The diode means it can only inject.** A low or dead MCU pin cannot pull IMON_OUT down, which would otherwise *raise* the limit (24.3 k ∥ 57 k → 11 A).
- At 100 % duty it injects (3.3 − 0.5 − 1.208)/57 k ≈ 28 µA of the 49.7 µA regulation current. The limit drops from 8.3 A to about 3.6 A [calc].
- **Side effects:**
  - TELE_IOUT reads high by the injected share.
  - C/10, C/5 and ECON thresholds shift.
  - The firmware must compensate.
- Not a datasheet circuit: bench only.

## 9. One-time EEPROM programming table (A2)

Write with the LT8491 powered from PV or a bench supply on VIN (I2C needs VDD). Procedure [checked pp.17–26, 39–41]:

1. Write CTRL_CHRG_EN (0x23) = 0x00. Poll STAT_CHARGER (0x12) until CHRG_LOGIC_ON = 0 and STAT_SYSTEM (0x13) SYSTEM_BUSY = 00b.
2. Byte-write every register below (words little-endian: LSB at the even address).
3. Read all of them back.
4. CTRL_EE_WRT_EN (0x21) = 0xCC, then CTRL_WRT_TO_BOOT (0x20) = 0x30. Wait about 200 ms; poll 0x20 until BUSY_RDY = 0 and check WRITE_SUCCESS = 1. Then write 0x21 = 0x00.
5. Verify the boot copy at address + 0x60 (0x88–0xBD).
6. Restart: write CTRL_RESTART_CHIP (0x24) = 0x99 and confirm charging auto-starts.

| Reg | Name | Value | Meaning |
|---|---|---|---|
| 0x28 | CFG_RSENSE1 | 0x0258 | 6.00 mΩ (mΩ × 100) |
| 0x2A | CFG_RIMON_OUT | 0x2620 | 97.6 kΩ (kΩ × 100) |
| 0x2C | CFG_RSENSE2 | 0x0320 | 8.00 mΩ (audit Q1: R322 is now 8 mΩ) |
| 0x2E | CFG_RDACO | 0x3818 | 22.6 k + 121 k = 143.6 kΩ |
| 0x30 | CFG_RFBOUT1 | 0x0A4A | 263.4 kΩ (kΩ × 10) |
| 0x32 | CFG_RFBOUT2 | 0x08A2 | 22.1 kΩ |
| 0x34 | CFG_RDACI | 0x02C4 | 1.18 k + 5.90 k = 7.08 kΩ |
| 0x36 | CFG_RFBIN2 | 0x015C | 3.48 kΩ |
| 0x38 | CFG_RFBIN1 | 0x03B9 | 95.3 kΩ (kΩ × 10) |
| 0x3A | CFG_INIT_CHRG_EN | 0x01 | Auto-start charging at power-up (cold start, C3) |
| 0x3B | CFG_VS3_25C | 0x58 | 93.8 % of VS2 = **13.51 V float** (1000 × 0.9375 − 850 = 87.5 → 88) |
| 0x3C | CFG_UV_S0 | 0x00 | No minimum VBAT to start: charges into a BMS-opened pack (DS p.47/71) |
| 0x3D | CFG_S0_UV | 0x00 | No low-VBAT fault |
| 0x3E | CFG_S0_S1 | 0x8C | 70 % = 10.08 V: trickle (2.06 A) below 2.5 V/cell (default) |
| 0x3F | CFG_S1_S0 | 0x84 | 66 % = 9.50 V (default; ≥ 4 % above UV_S0) |
| 0x40 | CFG_TBAT_MIN | 0x00 | 0 °C |
| 0x41 | CFG_TBAT_MAX | 0x2D | 45 °C |
| 0x42–0x45 | CFG_TMR_S0..S3 | 0x00 | No timers (disabled when solar-powered anyway) |
| 0x46 | CFG_RSTRT_IN_FLT | 0x20 | Default: all NO_RSTRT/NO_RESUME bits 0, so it resumes by itself after TBAT, disconnect and low-VBAT faults (unattended site) |
| 0x47 | CFG_RSTRT_IN_DONEA | 0x00 | Done state is not used (C/10 leads to Stage 3, not Done) |
| 0x48 | CFG_RSTRT_IN_DONEB | 0x04 | Default (unused) |
| 0x49 | CFG_RSTRT_IN_S3 | 0x01 | Leave Stage 3 if IOUT > C/5 or VBAT < 96 % VS3 |
| 0x4A | CFG_TERMINATE | 0x30 | PS_S2_C10_TERM_EN = 1 and SOLAR_S2_C10_TERM_EN = 1, timer bits 0. With PS_S3/SOLAR_S3 = 1 (0x4D) the charger moves Stage 2 → Stage 3 (float) at C/10 instead of terminating [DS CFG_TERMINATE 0x4A]. Audit 2026-11-03: was 0x00, which holds 14.4 V indefinitely and never floats |
| 0x4B | CFG_SCAN_RATE_LP | 0x1F | Default, 8.5 min |
| 0x4C | CFG_SCAN_RATE | 0x0B | Default, 3 min (partial-shade canopy; raise to 0x24 = 10 min if scans cost too much) |
| 0x4D | CFG_CHRG_MISC | 0x0E | USE_VS3_IN_STAGE2 = 0, LPMODE_EN = 1, PS_S3 = 1, SOLAR_S3 = 1, TC_ENABLE = 0 (no temperature compensation, lithium) |
| 0x4E–0x59 | CFG_TC3/2/1 | defaults | Unused (TC off) |
| 0x5A | CFG_USER_CODE | 0x0A01 | Board rev A, config v1 (any) |

**Firmware note (in-situ charging).**

- C/10 is measured on the charger output: 0.83 A, battery + loads.
- With the Pi and Starlink on, output current never falls below C/10, so the charger can hold **14.4 V absorb all day.**
- Suggested firmware rule: when INA226 #1 shows battery current < 0.4 A at ≥ 14.3 V for 10 min:
  1. CTRL_CHRG_EN = 0;
  2. set USE_VS3_IN_STAGE2 (0x4D = 0x1E, then 0x0E is restored at the next start of day);
  3. CTRL_CHRG_EN = 1.
- This is RAM only, not EEPROM, so a dead MCU falls back to the safe default above.

## 10. Loss estimate: 8 A out, 14 V, 36 V in, 175 kHz [calc]

POUT = 112 W, D = 0.39, ΔIL = 3.26 A, IL,rms² = 64.9 A².

| Part | Basis | Loss (W) |
|---|---|---|
| M1 Q302 conduction | 0.39 × 64.9 × 11.4 mΩ (7.6 typ at 6 V × 1.5 hot) | 0.30 |
| M1 switching | ½·36·6.4 A·25 ns + ½·36·9.6 A·7 ns at 175 kHz; Qsw 11 nC, gate current about 0.45 A on / 1.6 A off [assumed driver strength] | 0.71 |
| M1 + M2 Coss | about 70 nC × 36 V × ½ × 175 kHz | 0.22 |
| M2 Q303 conduction | 0.61 × 64.9 × 11.4 mΩ | 0.44 |
| D305 dead time | 0.8 V × 8 A × 2 × 40 ns × 175 kHz [assumed dead time] | 0.09 |
| M4 Q305 conduction | 64.9 × 4.2 mΩ (BSC026N04LS, 3.0 at 6.35 V × 1.4 hot, §3a) | 0.27 |
| L301 copper | 64.9 × 11 mΩ (9.17 typ × 1.2 hot) | 0.71 |
| L301 core | [assumed] | 0.15 |
| R313 RSENSE | 0.61 × 64.9 × 5 mΩ | 0.20 |
| R322 RSENSE2 | 64 × 6 mΩ | 0.38 |
| R303 RSENSE1 | 3.3² × 6 mΩ | 0.07 |
| R318 snubber | 1 nF × 36² × 175 kHz | 0.23 |
| Q301 PV FET | 3.3² × 8.4 mΩ | 0.09 |
| F301 fuse | 3.3² × about 6 mΩ [assumed] | 0.07 |
| U301 bias (via EXTVCC) | 12 mA × 14.4 V | 0.17 |
| Caps, gate drive misc. | | 0.05 |
| **Total** | | **≈ 4.1 W (η ≈ 96.5 %)** |

- Sanity check: the DC2703A measured 96.1 % at 36 V in, 15 A out [checked p.2]. The design review's H3 figure was about 4.5 W at 10 A.
- At 46 V in, switching and snubber add about 0.35 W.
- Biggest single items: M1 switching and inductor copper.

## 11. Hot parts (heat edge, y = 85)

| Part | Loss at 8 A | Notes |
|---|---|---|
| L301 | 0.86 W | Tallest part, 10.0 mm |
| Q302 (M1) | about 1.1 W | Plus Coss share |
| Q303 (M2) | about 0.55 W | |
| R322 | 0.38 W | |
| R318 | 0.23–0.37 W | |
| R313 | 0.20 W | |
| U301 | 0.17 W | Keep close to FETs; thermal vias on its EP |
| Q305 (M4) | 0.27 W | BSC026N04LS (§3a) |
| Q301 | 0.09 W | |
| D305, D306 | | |
| R303 | 0.07 W | |
| Q304 (M3) | | About 0 in buck |

Hot loops: input loop C305–C307 → Q302 → Q303 → R313; output loop Q305 → Q304 → C319–C321. Copy the DC2703A layout where the outline allows.

## 12. Parts and stock (JLC API, 2026-10-29)

| Ref | MPN | LCSC | Stock | Alternate |
|---|---|---|---|---|
| U301 | LT8491EUKJ#PBF | C3682882 | 4 (consign, D15) | LT8491IUKJ (same package) |
| U302 | TCA9801DGKR | C2677616 | 112 | TCA9803DGKR C2687966 (5,986), pin-compatible; see §7 |
| Q301, Q302, Q303 | BSC070N10NS5 | C534364 | 18,186 | BSC040N10NS5 C534334 (35,965), same TDSON-8 |
| Q304, Q305 | **BSC026N04LS** (checkpoint 3) | C3039672 | 25,333 | BSC016N04LS G C534294 (4,697), same TDSON-8 |
| L301 | XAL1510-153MED | C3911455 | **137** | Würth/others ≤ 12 mm, 15 µH ≥ 15 A Isat to be found; MDA1870-150M (C2847589, 358), but height not checked |
| R303, R322 | PA2512FKF7T0R006E | C728325 | 6,852 | MSH2512N2W0R006F C475780 (1,316) |
| R313 | RLM25FEER005 | C185817 | 67,366 | LR2512-22R005F4 C108931 |
| F301 | 0451010.MRL | C44479 | 24,440 | 2410FA-10A C2838934 |
| J301 | B2P-VH(LF)(SN) | C160315 | 247,089 | B2P-VH C20571196 (3,004) |
| J302 | BM02B-GHS-TBT(LF)(SN) | C161690 | 68,872 | |
| C343 | EEEFK2A330P (100 V 33 µF) | C178571 | **249** | RVT2A330M1010 C45162 (9,936), ESR not specified |
| R308 | 0402WGF2152TCE 21.5 k | C25872 | 340,080 | |
| D301 | SMCJ48CA (Littelfuse) | C151287 | 4,602 | C408370 (MDD) |
| D303, D304 | CMMR1U-02 | C5354735 | 6,559 | |
| D305, D306 | DFLS1100-7 | C107674 | 15,975 | |
| D302 | BZT52C12 | C173429 | 297,916 | |
| D307 | ESD9B3.3ST5G | C96512 | 79,554 | |
| Q306, Q308 | BSS84LT1G | C82079 | 127,413 | |
| Q307, Q309 | MMBT3904 | C20526 | 2.4 M | |
| C301–C307 | GRM32EC72A106KE05L | C576517 | 76,100 | FS32X106K101EGG C5156756 |
| C308 | GRM32ER72A225KA35L | C86054 | 25,729 | |
| C319–C323 | GRM32ER71H106KA12L | C77102 | 152,361 | |
| C324 | **EEHZC1E101XP** (hybrid, checkpoint 3) | C178640 | 4,419 | EEHZA1E101XP C264047 (1,426) |
| R332–R336 | 0.1 % FB set (RT0603BRD07261KL, PTFR0603B2K43P9, PTFR0603B22K1P9, RT0603BRD07121KL, PTFR0603B22K6N9) | see yaml | 2,020–5,719 | |
| Others | UNI-ROYAL / Samsung / FH passives | see yaml | All > 100 | |

## 13. Open items and assumptions

1. **LT8705 DS not read.** RSENSE (5 mΩ), compensation and gate-drive strength are copied from TA03. Bench work is needed: loop step response, inductor current limit, SW ringing.
2. **XAL1510-153 stock is 137.** Fine for 2 boards; buy with the LT8491.
3. **VS2 worst case is 14.58 V** from the reference tolerance. Trim R333 at bring-up if needed.
4. **The 8 A ceiling becomes 8.3 A** with the stocked 6 mΩ.
5. **LP-mode input capacitance** (about 55 µF effective) and **night leakage** (CSPOUT/CSNOUT in shutdown, TCA9801 A-side leakage) must be measured.
6. ~~Fuse DC rating is from the LCSC listing only.~~ Checked against the Littelfuse DS at checkpoint 3 (§1).
8. **C343 damping** relies on an assumed 1.5 µH cable inductance; hot-plug test with the real PV lead.
7. **Absorb-hold with loads** (§9) needs firmware.
