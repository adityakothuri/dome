# Block 5: Starlink 15 V output (LM5176), calculations

Sheet `starlink` (refs 4xx), source `design/blocks/starlink.yaml`. Spec block 5;
decisions C2, D8, D12, D19, H6.

Tags: **[checked]** read in the datasheet this session; **[calc]** my arithmetic;
**[assumed]** not read in a primary source, verify.

Sources read this session:

- LM5176 datasheet SNVSAI1D (Aug 2021), `refs/lm5176.txt` plus `pdftotext -layout` of
  the PDF for the equations. "DS Eq. n" below means that datasheet's equation n.
- LM5176EVM-HP user guide SNVU547 (May 2017): schematic Fig. 22 (rendered page 10),
  BOM Table 3. "EVM Rn" means that board's reference designator.
- BSC059N04LS6 datasheet Rev 2.1 (2020-07-22, infineon.com).
- Bourns SRP1265A datasheet (bourns.com).
- INA226 SBOS547C (ti.com).
- CSD18532Q5B / CSD17573Q5B / CSD17577Q5A (ti.com), for the FET comparison only.

## 1. Requirements

| Item | Value | Source |
|---|---|---|
| Input | VBUS 10–14.6 V normal; bus TVS clamps surges at about 26 V | spec block 2/5 |
| Output | 15 V, 5 A (75 W); Starlink Mini needs 12–48 V and draws 25–40 W, with boot spikes above 40 W | D8, spec block 5 |
| Output current limit | about 5.5 A | D8 |
| Fuse | 6.3 A slow-blow | D8 |
| Enable | ON = SUP_OK high AND SL_OFF low; fail-safe ON if the MCU is dead | spec block 5, C2, D12 |
| Inductor height | ≤ 12 mm | brief |
| Parts | ≥ 30 V on the bus side; ≥ 105 °C or justified; no wet electrolytics | brief |

Design range: full 75 W from 9.5 V up. Regulation is held up to a 26 V surge.
UVLO turn-off is about 8.95 V.

## 2. Reference and deviations

The reference is the LM5176EVM-HP (6–36 V in, 12 V / 12 A out, 250 kHz) and DS Fig. 8-1
(6–50 V in, 12 V / 6 A out, 300 kHz). Topology, pin strapping and filters follow the EVM.

| # | Deviation from the EVM | Reason |
|---|---|---|
| 1 | Vout 15.04 V (178k/10k) instead of 12 V (280k/20k) | D8 |
| 2 | L = 6.8 µH SRP1265A (13.5×12.5×6.2 mm) instead of 4.7 µH XAL1510 | Lower ripple, so more headroom under the peak current limit. ≤ 12 mm tall; 18 A soft-saturation powder core |
| 3 | RSENSE 10 mΩ instead of 4 mΩ | 5 A out instead of 12 A |
| 4 | All four FETs are BSC059N04LS6 (40 V, 5.9 mΩ, Qg 9.4 nC) instead of CSD18532Q5B (60 V) + CSD17573Q5B (30 V) | At an 8 A inductor current, a low Qg beats a very low Rds(on). Gate drive is 0.05 W instead of about 0.35 W from BIAS. 40 V is above the 26 V clamp. One part type to stock |
| 5 | Output average-current shunt is 8 mΩ and also serves INA226 #2 (EVM R1 is 4 mΩ, and the EVM has no INA) | One shunt, one loss, one Kelvin site. See §6 |
| 6 | CIN: 4×10 µF/50 V 1210 + 100 nF. The 82 µF polymer is **DNP** (EVM C1: 100 µF/63 V polymer, fitted) | Board area. The bus already has the battery, the MPPT output caps and short leads. The damping check is in §5.8. The footprint stays for bench use |
| 7 | COUT: 6×10 µF/50 V ceramic before the shunt + 2×100 µF/25 V OS-CON after it (EVM: 6×22 µF/25 V + 2×330 µF/16 V OS-CON) | Scaled to 5 A. The ceramics are rated 50 V for DC-bias margin |
| 8 | CSS 220 nF (35 ms) instead of 100 nF | Gentler inrush into the Starlink input (§5.10) |
| 9 | Compensation 6.49k / 33 nF / 820 pF (EVM 6.19k / 33 nF / 1 nF) | Recomputed (§5.9); close to the EVM |
| 10 | EN/UVLO driven by a divider + 2N7002 + Schottky (EVM: slide switch S2) | Enable logic (§3) |
| 11 | MODE fixed at 93.1k (hiccup); dither off via a 0 Ω resistor, CDITH DNP (EVM: switches S1/S3) | No switches in the field |
| 12 | Boot diodes BAS316 (same as EVM D4/D5); VIN diode B5819W 40 V (EVM D3 PMEG6010 60 V) | JLC basic part; 40 V > 26 V |
| 13 | No SYNC input (EVM C20/TP7) | Not needed |
| 14 | Added the INA226, a 6.3 A fuse, an SMBJ16A output TVS and the J401 connector | Spec block 5 |

Kept from the EVM: VIN RC (10 Ω / 100 nF) behind a Schottky; VISNS 2 kΩ; BIAS fed from
VOUT with 0.22 µF; VOSNS 100 pF; CS/CSG filter 100 Ω / 47 pF; ISNS filter 100 Ω / 100 Ω /
0.33 µF; boot caps 0.22 µF; VCC 4.7 µF; 0 Ω gate resistors; 10 Ω loop-injection resistor
in the FB top leg; RMODE 93.1k.

## 3. Enable logic and truth table

```
VBUS ──R411 316k──┬── SL_EN ── LM5176 EN/UVLO (pin 1)
                  ├── R413 41.2k ── GND
                  ├── C412 1 nF ── GND
                  ├── Q405 2N7002 drain (gate = SL_OFF, R412 100k pull-down, source GND)
                  └── D404 BAT54WS anode → cathode = SUP_OK (push-pull 0/5 V, SN74LVC1G17 on a 5 V LDO, power_in)
```

The pull-downs form a wired-AND. If any of them is low, EN is below 0.4 V and the part
shuts down (VEN(STBY) is 0.55 V min; below it the part is in shutdown, VCC off and 2.6 µA
[checked DS 6.5, 7.4.1]). With all pull-downs released, the divider sets the UVLO.

| SUP_OK (bus > 11.26 V, 13.06 V typ to recover) | MCU | SL_OFF | VBUS vs UVLO | EN/UVLO | **Starlink** |
|---|---|---|---|---|---|
| Low | any | any | any | ≈ 0.15–0.25 V (Schottky Vf at 46 µA + LVC1G17 V_OL) [calc] | **OFF** (supervisor override, C2) |
| High | unpowered / reset / Hi-Z pin | Low (R412 pull-down) | > 9.95 V rising | divider (1.8 V at 14.6 V) | **ON** (fail-safe) |
| High | running, wants ON | Low | > 9.95 V | divider | **ON** |
| High | running, LVD or Pi GPIO 8 HIGH with heartbeat | High (3.3 V) | any | ≈ 0 V (Q405 on) | **OFF** |
| High | any | Low | < 8.95 V falling | < 1.22 V | **OFF** (UVLO backup) |

The firmware rules (D12: follow GPIO 8 only while the heartbeat and Pi 3.3 V are present;
LVD 12.2 V, D3) live in the MCU and set SL_OFF. This sheet only guarantees the hardware
rows.

Notes:

- **SUP_OK contract (updated 2026-10-29):** push-pull 0/5 V from an SN74LVC1G17 on a
  5 V LDO from VBUS. High = bus OK, with about 1 s turn-on delay. Do not load it below
  about 10 kΩ.
- **D404 orientation.** It only sinks EN current into SUP_OK when SUP_OK is low: at most
  VBUS/R411 = 46 µA at 14.6 V (82 µA at a 26 V surge). That is an equivalent load of
  316 kΩ, well above the 10 kΩ limit [calc]. When SUP_OK is high (5 V), D404 is reverse
  biased because EN is ≤ 3.1 V even at 26 V. So SUP_OK is not loaded and the 5 V never
  reaches EN, and the UVLO divider stays accurate. Reverse leakage of a BAT54 at about
  2–3 V reverse is µA-level and flows into EN, toward ON, so it is harmless [assumed].
- **If the power_in 5 V LDO is unpowered** (bus collapsed), the LVC1G17 output is high-Z
  (Ioff) [assumed, not read for that part]. D404 then does not hold EN low, but the bus
  is then far below the 8.95 V UVLO, so the LM5176 is off anyway. During the 1 s SUP_OK
  delay on bus recovery, SUP_OK is driven low, so Starlink stays OFF.
- **Q405.** 2N7002, VGS(th) ≤ 2.5 V [assumed, standard 2N7002]. It sinks ≤ 46 µA at 3.3 V
  gate drive, so V_EN is in the mV range [calc]. A 60 V drain is above the 26 V clamp.
  The 100k pull-down (raised from 10k at integration) costs 33 µA from the MCU pin only while SL_OFF is high.
- Why keep a UVLO when there is a supervisor? It backs the supervisor up. It covers the
  bus rising from 0 V while the supervisor's 5 V rail and buffer are not yet valid. It also stops the
  converter from running at an input where the inductor current would exceed the peak
  limit (§5.4).

## 4. Part choices

**Controller:** LM5176PWPR (HTSSOP-28): RθJB 8.2 °C/W, against 6.3 °C/W for the QFN
[checked DS 6.4]. Chosen for JLC stock (5,137 against 991 for the RHFR), easier
inspection and rework, and the EVM uses it. IC dissipation is small (§7).

**FETs:** BSC059N04LS6 [checked DS Rev 2.1]:

- 40 V; RDS(on) 4.7 / 5.9 mΩ typ / max at VGS = 10 V, and 6.8 / 8.4 mΩ at 4.5 V; I use
  about 5.5 mΩ typ at the 7.35 V VCC [calc, interpolated];
- Qg 9.4 nC (10 V); Qgd 1.4 nC; Qoss 10.2 nC; Qrr 22 nC; RG 2.2 Ω; VGS(th) 1.3–2.3 V;
  RthJA 50 °C/W (6 cm²); Tj 175 °C;
- PG-TDSON-8 FL, which is the KiCad `TDSON-8-1` land (pads 1-3 S, 4 G, 5 D);
- Gate plateau below the minimum VIN, as DS 8.2.2.12 requires.

**Inductor:** Bourns SRP1265A-6R8M [checked]: 6.8 µH ±20 %; Isat 18 A (−20 % L); Irms
11.5 A (ΔT 40 °C); DCR 9.5 / 11.5 mΩ typ / max; 13.5×12.5×6.2 mm; −55 to +150 °C;
carbonyl powder. The recommended land (14.2 mm overall, 8.0 mm gap, 5.0 mm pads) is
identical to KiCad `L_Bourns_SRP1245A` (pads ±5.55 mm, 3.1×5.0 mm) [checked].

## 5. Component values

### 5.1 Frequency (R403)

- DS Eq. 5: RT = (1/Fsw − 190 ns) / 116 pF.
- I picked 33.2 kΩ, the same as EVM R20.
- So Fsw = 1/(33.2k·116p + 190n) = **247 kHz** [calc]. The spec spread is about ±12 %
  (200 kHz ± 25 kHz at RT = 40k [checked DS 6.5]).

Why 247 kHz:

- Switching plus Coss loss at 75 W is about 0.19 W (§7), so higher frequency buys little.
- RHP zero / 3 ≈ 9.4 kHz and fsw / 20 ≈ 12 kHz both allow the 4 kHz loop.
- 6.8 µH in a 6.2 mm-tall part already meets the ripple target.
- Going lower would need a bigger L, which means a taller part or a bigger footprint on
  the tight heat edge.

### 5.2 Output voltage (R408, R409, R410)

- DS Eq. 12: RFB2 = (VOUT − 0.8)/0.8 · RFB1. With RFB1 = 10.0k, 15 V needs 177.5k, so
  I use 178k.
- VOUT = 0.8 × (1 + 178/10) = **15.04 V** [calc].
- With VREF 0.788–0.812 V [checked], VOUT is 14.81–15.27 V. Add ±1 % for the resistors.
- Divider current is 80 µA.
- R409 (10 Ω) is the loop-injection point, as EVM R11. TP407 is on its upper node.
- OVP at FB +10 % gives 16.5 V. PGOOD is low outside −9 %/+10 % (13.7 V / 16.5 V)
  [checked DS 6.5, 7.3.11, 7.3.12].

### 5.3 Inductor (L401)

- DS Eq. 14 (boost, 30 % ripple, VIN(MIN) = 9.5 V): L = 9.5² × (15 − 9.5) /
  (0.3 × 5 × 247k × 15²) = **5.95 µH** [calc].
- DS Eq. 13 (buck, 40 % ripple, VIN(MAX) = 26 V): **12.8 µH** [calc]. Buck mode only
  happens during bus surges above 15 V, so I let the ripple rise there.
- I picked 6.8 µH.

| VIN | Mode | ΔIL p-p [calc] |
|---|---|---|
| 9.5 V | boost, D = 0.367 | 2.08 A |
| 13.3 V | boost, D = 0.116 | 0.92 A |
| 26 V | buck, D = 0.577 | 3.78 A |

- DS Eq. 15 (η = 0.90): IL(MAX) = 75/(0.9 × 9.5) = 8.77 A.
- DS Eq. 16: IL(PEAK) = 8.77 + 1.04 = **9.81 A** (9.37 A at η = 0.95).
- DS Eq. 17: peak current in boost current limit = 120 mV/10 mΩ = 12 A typ, **14 A max**
  (140 mV).
- DS Eq. 18: buck current limit = 80 mV/10 mΩ + 3.78 × 15/26 … DS form:
  8.0 + 3.78 = 11.8 A typ, **13.2 A max** (94 mV valley).
- Isat is 18 A, so the inductor stays out of saturation at the worst current limit.
  Worst-case RMS is about 8.6 A against 11.5 A Irms, so ΔT ≈ 40 × (8.6/11.5)² ≈ 22 °C
  [calc].

### 5.4 Current sense resistor (R404) and peak limit

- DS Eq. 23: RSENSE(BUCK) = 80 mV/5 A = 16 mΩ.
- DS Eq. 24: RSENSE(BOOST) = 120 mV/IL(PEAK). I used the **minimum** threshold of
  100 mV [checked, HTSSOP] instead of TI's typical value: 100 mV/9.81 A = 10.2 mΩ, so
  **10 mΩ**.

Limits with 10 mΩ [calc]:

| Mode | Limit | Values |
|---|---|---|
| Boost | Peak | 10 / 12 / 14 A |
| Buck | Valley | 6.6 / 8.0 / 9.4 A, so ≥ 6.6 A out in buck mode |

- At 9.5 V and 75 W the peak is 9.4–9.8 A against the 10 A minimum limit. That is
  tight, but the average loop (§5.5) limits first at ≥ 10 V. Below about 9.5 V a 75 W
  load may trip the peak limit and enter hiccup. That is acceptable: the supervisor has
  already cut Starlink below 11.5 V.
- DS Eq. 25 (power at the limit, 9.5 V): (120 mV/R)² × R × (1 − 9.5/15) = 0.53 W typ,
  0.72 W at 14 A. The part is a ROHM PMR100HZPFU10L0, 2 W, ±100 ppm/°C (low TCR so the
  limit does not drift hot; a 1500 ppm thick-film part would lose 9 % at +60 °C).
- CS/CSG filter: 100 Ω + 100 Ω + 47 pF (DS 8.2.2.7: ≤ 100 Ω; EVM R6/R8/C15). R419
  connects CSG to the R404 **ground pad** (Kelvin).

### 5.5 Output current limit (R420, ISNS)

- DS Eq. 4: ICL = 50 mV/RSNS. VSNS is 43 / 50 / 57 mV [checked].
- With RSNS = 8 mΩ: **5.4 / 6.25 / 7.1 A** [calc].

Why 8 mΩ and not 9.1 mΩ (5.5 A typ): with 9.1 mΩ the low end is 4.7 A, which would fail
the 5 A rating. 8 mΩ is the smallest common value whose **minimum** limit still clears
5 A plus margin. The "about 5.5 A" target in D8 is therefore met as a minimum (5.4 A),
not a typical value. 7.1 A × 15 V = 107 W is the worst-case continuous overload, which
the converter survives:

- inductor current at 9.5 V is about 12.5 A, which hits the 10–14 A peak limit, so it
  hiccups;
- at 13 V it is about 9.0 A, with FET losses of about 1.5 W;
- the fuse does not blow at 7.1 A. See §5.13.

Other details:

- ISNS filter: 100 Ω / 100 Ω / 0.33 µF (EVM R16/R21/C24), fc ≈ 2.4 kHz [calc].
- The output capacitance is split across R420 (ceramics before it, polymer after it), as
  DS 10.1 asks.
- R420 is a ROHM PMR100HZPFU8L00, 2 W. Its loss is 0.2 W at 5 A.
- How the soft-start pin behaves under CC limiting: the SS capacitor is discharged by a
  1 mS gm amplifier [checked DS 7.3.6].

### 5.6 Output capacitors

- DS Eq. 19: ICOUT(RMS) = 5 × √(15/9.5 − 1) = **3.8 A** at 9.5 V. It is shared by six
  1210 ceramics.
- CL32B106KBJNNNE (10 µF, 50 V, X7R): I assume about 50 % capacitance left at 15 V
  [assumed, no DC-bias curve read], so about 30 µF total.
- DS Eq. 21 ripple on the ceramic node: 5 × (1 − 9.5/15)/(30 µF × 247 kHz) = 0.25 V p-p
  worst case. The polymer pair takes part of the current through the 8 mΩ shunt, so I
  expect about 0.15 V. At the 13.3 V nominal bus: 5 × 0.11/(7.4) = 0.07 V [calc].
- The ESR term is small: ceramic ESR is a few mΩ.
- Bulk: 2 × 25SVPF100M OS-CON (100 µF, 25 V, 8×6.9 mm) on the load side. ESR is about
  25 mΩ each [assumed]. The 25 V rating sits below the 26 V TVS clamp at full IPP. I
  accept that because the polymer surge rating is about 1.15 × VR [assumed], and real
  output-side surges are small (an indoor cable to the Mini).
- Justification for polymer (brief: "no electrolytics unless polymer and justified"):
  - it gives load-step hold-up for Starlink boot spikes (2.5 A step: about
    2.5/(2π × 4 kHz × 230 µF) ≈ 0.43 V dip [calc]; the Mini accepts 12–48 V);
  - solid polymer has no wear-out by electrolyte dry-out;
  - 105 °C rated [assumed].

### 5.7 Input capacitors

- Boost mode (normal): the input sees only the triangular ripple, ΔIL/√12 = 0.6 A rms at
  9.5 V.
- Buck mode (surges), DS Eq. 22: 5 × √(0.577 × 0.423) = 2.5 A rms at 26 V, for a short
  time.
- 4 × 10 µF/50 V 1210 (about 28 µF at 13 V [assumed]) + 100 nF at the QH1 drain and the
  R404 ground.
- 50 V ceramics: ≥ 30 V on the bus side.

### 5.8 Input damping check (why the bulk cap is DNP)

Assumed lead inductance is 0.3 µH (about 30 cm of battery lead) [assumed]. With about
28 µF of ceramic:

- f0 = 1/(2π√(0.3µ × 28µ)) ≈ 55 kHz and Z0 = √(L/C) ≈ 0.10 Ω.
- Series resistance (fuses, LM74500 FET, 2 mΩ shunt, copper) is about 30 mΩ
  [assumed], so Q ≈ 3.4 and the peak output impedance is ≈ 0.35 Ω.
- The converter's negative input resistance at 9.5 V, 75 W is V²/P = 1.2 Ω.
- Middlebrook ratio ≈ 3.4, so marginal but stable. The MPPT output capacitance on the
  same bus adds margin.

C418 (35SVPF82M) is footprinted, DNP, in case the bench shows ringing.

### 5.9 Slope and compensation (C408, R407, C410, C411)

**Slope.** DS Eq. 26: CSLOPE = gmSLOPE × L/(RSENSE × ACS) = 2 µS × 6.8 µH/(10 mΩ × 5)
= 272 pF, so **270 pF** C0G. gmSLOPE is 2 µS [checked]; ACS = 5 (DS Fig. 7.2 block
diagram) [checked].

**COMP range check** (DS Eq. 7 and Eq. 9; the extracted equations are garbled, so the
term signs are my reading of the layout text [calc]):

- Buck, no load, 26 V: VCOMP ≈ 1.6 − 0.09 − 0.18 = 1.33 V, above the 0.3 V floor.
- Boost, 9 V, 5.5 A: VCOMP ≈ 1.6 + 0.51 + 0.10 = 2.21 V, below the 3 V ceiling.
- The same reading reproduces TI's example (0.53 V at 50 V), which supports it.

**Compensation, boost worst case (VIN 9.5 V, DMAX 0.367, ROUT 3 Ω, COUT ≈ 230 µF
effective)** [calc]:

| Quantity | Equation | Result |
|---|---|---|
| fp1(boost) | DS Eq. 38: 2/(2π ROUT COUT) | 461 Hz |
| fp1(buck) | DS Eq. 41 | 231 Hz |
| fRHP | DS Eq. 40: 3 × 0.633²/(2π × 6.8 µH) | 28 kHz |
| fz(ESR) | DS Eq. 39, polymer pair | ≈ 64 kHz [assumed ESR] |
| fbw | min(fRHP/3 = 9.4 kHz, fsw/20 = 12 kHz), with margin | **4 kHz** (same as the DS example) |
| fzc | DS Eq. 43: 1.5 × fp1 | 692 Hz |
| Rc1 | DS Eq. 44: 2π fbw × (RFB1+RFB2)/RFB1 × ACS × RSENSE × COUT/(gmEA × (1 − DMAX)) = 2π·4k × 18.8 × 0.05 × 230µ/(1.31m × 0.633) | 6.55 kΩ → **6.49 kΩ** |
| Cc1 | DS Eq. 45: 1/(2π fzc Rc1) | 35.4 nF → **33 nF** (fz = 743 Hz) |
| Cc2 | DS Eq. 46, fpc2 = 7.5 × fbw = 30 kHz | 817 pF → **820 pF** |

- gmEA is 1.31 mS [checked].
- I verified that Eq. 44 uses 2π fbw: with TI's example values it returns their 9.49 kΩ
  for a COUT of 410 µF, which matches their BOM.
- This has to be tuned on the bench (DS 8.2.2.14). The injection point is R409/TP407.
- The result is close to the EVM's 6.19k / 33 nF / 1 nF.

### 5.10 Soft-start (C409)

- DS Eq. 3: tss = CSS × VREF/ISS = 220 nF × 0.8/5 µA = **35 ms**. With ISS 3.75–6.35 µA
  [checked], that is 28–47 ms.
- Inrush into our 230 µF: 230 µF × 15 V/35 ms = 0.1 A.
- A 1,000 µF load input (Mini, unknown [assumed]) would add 0.43 A.
- The SS cap is discharged in UVLO, in hiccup and in thermal shutdown [checked DS 7.3.4],
  so every restart is soft.

### 5.11 UVLO (R411, R413)

- DS Eq. 2: ΔV = ΔIHYS × RUV2. A 1.0 V hysteresis needs 1.0/3.15 µA = 317k, so
  **316k**.
- DS Eq. 27, rising threshold 10.0 V: RUV1 = 316k × 1.22/(10.0 + 2 µA × 316k − 1.22)
  = 41.0k, so **41.2k**.
- DS Eq. 1 check: 1.22 × (1 + 316/41.2) − 2 µ × 316k = **9.95 V rising**; falling is
  9.95 − 3.15 µ × 316k = **8.95 V** [calc].
- Spread [calc]:
  - VEN(OP) 1.17–1.29 V and IEN(STBY) 1–3 µA [checked] give a rise of about 9.2–10.8 V;
  - ΔIHYS 2.15–4.25 µA gives a hysteresis of 0.68–1.34 V.
- Both thresholds stay below the supervisor's 11.5 V, so UVLO is only a backup.
- EN voltage: 1.80 V at a 14.6 V bus; 3.1 V at a 26 V surge (60 V abs max).
- Divider current is 41 µA at 14.6 V, and 46 µA when Q405 or D404 holds EN low. This
  goes into the night quiescent budget (§8).

### 5.12 Other pins

| Pin | Part | Value / reason |
|---|---|---|
| MODE | R405 | 93.1k: CCM, hiccup on (128 cycles in limit → off for 4,000 cycles = 16 ms → soft restart) [checked DS 7.3.5, 7.4.2]. It protects against a shorted Starlink cable |
| DITH | R406 / C407 | R406 = 0 Ω to AGND, dither off (as DS 8.2.2.11). C407 22 nF DNP gives FMOD = 10 µA/(22 nF × 0.24 V) ≈ 1.9 kHz if enabled (DS Eq. 6) |
| VCC | C402 | 4.7 µF/25 V X7R 0805 (DS: 1–4.7 µF, ≥ 16 V) [checked] |
| BIAS | C403 | Tied to VOUT (15 V > 8 V switchover; abs max 40 V) + 0.22 µF/50 V [checked DS 7.3.2] |
| VIN | D401 + R401 + C401 | D401 is required because BIAS is used (DS 10.1) [checked] |
| BOOT | C405, C406 | 0.22 µF/25 V (DS: 0.1–0.22 µF, ≥ 16 V) |
| BOOT | D402, D403 | BAS316 from VCC, as EVM D4/D5. DS 7.3.14 suggests Schottky diodes; the EVM uses BAS316 |
| VISNS | R402 | 2 kΩ, as EVM R15. The DS requires it only above 40 V; it is harmless and keeps parity with the EVM |
| VOSNS | C404 | 100 pF |
| PGOOD | — | Goes straight to SL_PGOOD (open drain, ≤ 8 V pull-up allowed [checked DS 7.3.12]; the MCU sheet pulls it up to 3.3 V) |

PGOOD caveat: the PGOOD state in shutdown (VCC off) is not stated in the DS
[assumed: high-impedance]. With the MCU's pull-up, SL_PGOOD may read **high while the
converter is off**. Firmware must qualify it with its own SL_OFF state and the INA226 bus
voltage.

### 5.13 Fuse (F401)

- SETsafe SCT1032T6.3A250V: 6.3 A, "Slow Break", 250 V, 10.3 × 3.3 mm, −55 to +125 °C
  (from the LCSC listing only; the datasheet would not download) [assumed].
- **Corrected (logic review, 2026-11-02):** with the same method as F201 (75 % continuous
  rule × ≈ 0.9 at 60 °C [assumed]), 6.3 A gives **≈ 4.3 A continuous** (65 W at 15 V). 5 A
  (75 W) is a short-peak figure, not a continuous rating. The SCT1032 family stops at 6.3 A,
  so the fuse stays and the rating is restated. Typical Starlink current is 2–2.7 A. In a
  sustained current-limit fault (5.4–7.1 A, hiccup mode) the fuse is the backstop as intended.
- Role: a backstop for a converter fault (for example QH1 + QH2 shorted, which passes
  VBUS ≤ 14.6 V straight through; the Mini tolerates that), or a short downstream of the
  shunt if the CC loop fails. The CC loop (≤ 7.1 A) and hiccup handle normal overloads
  before the fuse.
- Cold resistance is about 12 mΩ [assumed] → 0.3 W at 5 A.
- Footprint: `Fuse:Fuse_Schurter_UMT250` (3 × 10.1 mm body). The 10.3 × 3.3 mm body
  needs checking in the library audit.
- Alternate: Littelfuse 046406.3DR (NANO2 464, 12.1 × 4.5 mm, 1,032 stock); this needs a
  new footprint.

- Checkpoint 3: the SCT1032 datasheet was obtained this time (LCSC C19712567 copy, p.1): body
  L 10.3 ± 0.3, W 3.3 ± 0.2, **H 3.3 ± 0.2 mm** → height_mm 3.5 [checked]. Ratings not re-read.

### 5.13a Connector J401 (checkpoint 3 check)

- 43045-0609 stays. **Its pins are SMD, not THT**: the LCSC listing for C587578 says "Surface
  Mount, Right Angle" with "Auxiliary Solder Pin" (solder tabs), and both the KiCad footprint
  (`Molex_Micro-Fit_3.0_43045-0610_2x03-1MP`, whose description lists 0609 as compatible) and the
  EasyEDA C587578 footprint have only SMD pads (6 signal + 2 tabs) [checked footprints; the Molex
  43045 drawing was **not** opened, JLC/LCSC has no datasheet link for C587578]. So J401 does not
  need the front pocket and has no leads to trim.
- Height 8.77 mm from the LCSC listing [assumed]; mated ≈ 10.5 mm (horizontal 43025 plug, cable
  leaves sideways) [assumed]. Stock 3,353.

### 5.14 Output TVS (D405)

- SMBJ16A, unidirectional, same part as the bus TVS.
- JEDEC values: VRWM 16 V, VBR 17.8–19.7 V, VC 26 V at IPP 23 A [assumed; the Bourns
  table did not extract legibly].
- VRWM 16 V is above the maximum normal VOUT of 15.3 V. VBR min 17.8 V is above OVP at
  16.5 V, so it never conducts in normal operation.
- 26 V clamp against downstream ratings: INA226 inputs 40 V [checked], LM5176 VOSNS 60 V
  and BIAS 40 V [checked], FETs 40 V, ceramics 50 V, polymer 25 V (see §5.6).
- Symbol: `Device:D_Zener` (pin 1 = K to SL_OUT).

### 5.15 INA226 #2 (U402)

- Address 0x41: A1 = GND, A0 = VS (Table 6-2, "1000001") [checked].
- VS = +3V3 with 100 nF.
- IN+ and IN− go through 10 Ω each. INA226 DS §6.4 recommends this for an output short
  with no bulk capacitance [checked]. A 100 nF differential cap gives fc = 80 kHz.
- VBUS pin goes to SL_OUT (after the fuse), so firmware can detect a blown fuse: current
  0 and VBUS 0 while PGOOD is high.
- Calibration: Current_LSB = 0.25 mA (≥ 7.13 A/32768); CAL = 0.00512/(0.25 mA × 8 mΩ)
  = **2560**. Shunt full scale is 81.92 mV/8 mΩ = 10.24 A [calc].
- Iq is 330 µA typ / 420 µA max operating, 0.5 / 2 µA in power-down [checked].
  **Firmware should put U402 in power-down while Starlink is off.**
- INA226 accuracy on a shared shunt: the ISNS pin bias (3 µA [checked]) flows in the
  ISNS filter resistors, not in the INA's Kelvin pair. The two pairs must be routed
  separately from the R420 pads.

## 6. Shared shunt: rationale

The spec asks for the INA226 #2 shunt on the 15 V output. The LM5176 average current loop
also needs an output shunt. Using two shunts in series would add 0.2–0.25 W and a second
2512 on the heat edge. Both sense inputs are high impedance, so one 8 mΩ shunt with two
separate Kelvin pairs serves both. Earlier docs said "10 mΩ" for INA226 #2 (board
definition §3); this is now **8 mΩ**.

## 7. Loss estimate

Script: `scratchpad/sl/loss.py` [calc].

Inputs:

- FET Rds is 5.5 mΩ × 1.3 for typical cases, and 7.0 mΩ × 1.5 hot for worst cases;
- tr + tf is 10 ns [assumed];
- inductor core loss is 0.15 W [assumed];
- fuse is 12 mΩ [assumed].

| Case | QH1 | QH2 | QL2 (cond + sw) | Other FET (Coss, Qrr, dead time, gate) | L (DCR + core) | R404 | R420 | F401 | IC | **Total** | η |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Typical: 13.3 V, 30 W | 0.04 | 0.04 | 0.05 | 0.15 | 0.21 | 0.01 | 0.03 | 0.05 | 0.03 | **0.61 W** | 98.0 % |
| Boot: 12.8 V, 40 W | 0.08 | 0.07 | 0.07 | 0.18 | 0.27 | 0.02 | 0.06 | 0.09 | 0.03 | **0.85 W** | 97.9 % |
| Worst: 10 V, 75 W, hot | 0.66 | 0.44 | 0.37 | 0.30 | 1.02 | 0.21 | 0.20 | 0.30 | 0.03 | **3.5 W** | 95.5 % |
| 9.5 V, 75 W, hot | 0.73 | 0.46 | 0.43 | 0.31 | 1.11 | 0.26 | 0.20 | 0.30 | 0.03 | **3.8 W** | 95.2 % |

- Design review H3 budgeted about 3.8 W for this converter. The typical figure is now
  about 0.6–0.9 W. The worst case matches the old budget, and it only happens with a
  nearly empty bus, and the supervisor cuts Starlink at 11.5 V anyway.
- Near 14.4 V (absorption charging) the LM5176 runs in its buck-boost transition mode. All
  four FETs switch, so switching loss roughly doubles: expect about +0.1–0.2 W [assumed].
- Hottest part at worst case: QH1 at 0.7 W. With 50 °C/W on 6 cm² that is a 35 °C rise
  over the local board. The inductor rise is about 22 °C.
- Hot parts for the y = 85 heat edge: Q401–Q404, L401, R404, R420 (and F401 nearby).
- Lower-risk option if bench temperatures are high: fit CSD18532Q5B (2.5 mΩ, 60 V, same
  5×6 land) as QH1 only. QH1 never switches in boost mode, so its high Qg costs little.

## 8. Quiescent current with Starlink off (night)

| Item | Current |
|---|---|
| R411 into Q405 or D404 | 46 µA at 14.6 V, 42 µA at 13.3 V [calc] |
| LM5176 shutdown | 2.6 µA typ, 10 µA max [checked] |
| INA226, power-down | 0.5 µA typ, 2 µA max [checked]; 330 µA if firmware leaves it on |
| R412 (SL_OFF high) | 33 µA from the MCU pin (100k; was 330 µA with 10k) |

R412 is the largest item. If the MCU budget is tight, firmware can instead release
SL_OFF and let SUP_OK hold the converter off. (R412 is already 100k.)

Without the R412 term, the block total is about **50 µA** (+ 330 µA if the INA226 is
left on).

## 9. Parts, stock (JLC search 2026-10-29) and alternates

| Ref | Part | LCSC | Stock | Alternate |
|---|---|---|---|---|
| U401 | LM5176PWPR | C442493 | 5,137 | LM5176QPWPRQ1 C2860809 (2,525), same pinout; LM5176RHFR C1850330 (991), QFN, different footprint |
| Q401–Q404 | BSC059N04LS6 | C534356 | 1,744 | BSC059N04LS6 (TOKMAS) C48586465 (3,685); BSC059N04LSG C151526 (1,009); NTMFS5C442NT1G C464094 (2,582, 40 V 2.8 mΩ, same land; datasheet not read) |
| L401 | SRP1265A-6R8M | C2041326 | 318 | MWSA1206S-6R8MT C408523 (965, 13.5×12.6; Isat not read); MDA1365-6R8M C2847582 (629) |
| R404 | PMR100HZPFU10L0 | C509727 | 2,728 | YLR12-2-10F-W C469376 (7,736) |
| R420 | PMR100HZPFU8L00 | C509729 | 1,968 | YLR12-2-8F-W C469375 (1,825) |
| U402 | INA226AIDGSR | C49851 | 43,820 | — (second source: none pin-compatible checked) |
| F401 | SCT1032T6.3A250V | C19712567 | 2,118 | Littelfuse 046406.3DR C187586 (1,032), different footprint |
| D405 | SMBJ16A-TR | C133672 | 9,689 | SMBJ16A C151923 (7,859) |
| C427, C428 | 25SVPF100M | C136279 | 1,617 | — |
| C418 (DNP) | 35SVPF82M | C188358 | 965 | — |
| C413–C416, C420–C425 | CL32B106KBJNNNE | C138687 | 108,693 | — |
| D401 | B5819W SL | C8598 | 573,529 (basic) | — |
| D402, D403 | BAS316,115 | C109218 | 284,489 | 1N4148WS C2128 (basic) |
| D404 | BAT54WS-7-F | C124205 | 108,151 | BAT54WS C22629 |
| Q405 | 2N7002 | C8545 | 3.09 M (basic) | — |
| Passives | See YAML (Uniroyal 0402WGF…, Samsung / FH caps); all ≥ 10k stock except 178k C26995 (2,452) and 820 pF C307452 (13,801) | — | — | — |

## 10. Open items / assumptions to verify

1. Fuse SCT1032 datasheet (time-lag curve, cold resistance, land pattern) not obtained;
   the footprint fit to UMT250 is unverified.
2. OS-CON ESR, surge rating and temperature rating are assumed (Panasonic SVPF series,
   not read).
3. CL32B106KBJNNNE DC-bias derating is assumed at 50 % at 15 V.
4. SMBJ16A VBR/VC are standard JEDEC values; the Bourns table was illegible in the
   extraction.
5. The LM5176 PGOOD state in shutdown is not documented. Firmware must qualify it.
6. Loop compensation must be measured on the bench (injection at R409).
7. Starlink Mini input capacitance and boot profile are unknown. The 35 ms soft-start
   and CC limit assume < 1 mF.
