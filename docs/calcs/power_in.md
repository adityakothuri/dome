# Calculations: `power_in` (block 2) and `witty_out` (block 3)

Checkpoint 2 draft, 2026-10-29. Sources: `design/blocks/power_in.yaml`, `design/blocks/witty_out.yaml`.

Tags: **[checked]** read in the datasheet this session (section/page given); **[calc]** my arithmetic
(the script is `scratchpad/pwrin_calc/sup2.py`, results copied here); **[assumed]** no data, stated assumption.

Datasheets used:

| Part | Document | Where it came from |
|---|---|---|
| LM74500-Q1 | TI SNOSDB7, Dec 2020 | session scratchpad `audit_primary/lm74500_ti/ds.pdf` (ti.com) |
| TPS3701 | TI SBVS240C, rev. Feb 2019 | scratchpad `audit_newblocks/tps3701/` (ti.com) |
| INA226 | TI SBOS547C, rev. Aug 2026 | scratchpad `agent_protect/ina226/ds.pdf` (ti.com) |
| TPS709 (TPS70950) | TI SBVS186H, rev. Jul 2021 | fetched this session from ti.com/lit/ds/symlink/tps709.pdf |
| SN74LVC1G17 | TI SCES351Y | fetched this session from ti.com/lit/ds/symlink/sn74lvc1g17.pdf |
| BSC014N06NS | Infineon datasheet Rev 2.5, 2022-08-09 | chipdip mirror static.chipdip.ru/lib/290/DOC030290216.pdf (infineon.com download returned HTML). Rev 2.6 (2024-05) exists on Mouser; not read |
| SiS443DN | Vishay doc 63253, S13-1708 Rev C, 05-Aug-13 | fetched from vishay.com/docs/63253/sis443dn.pdf |
| SMBJ16A | Bourns SMBJ series | scratchpad `agent_protect/bourns_smbj/ds.pdf` |
| Witty Pi 5 | UUGear manual rev 1.03 | scratchpad `wp5/manual/manual.txt` |

---

## 1. Block 2: battery and B-bus inputs

### 1.1 Topology (reference: LM74500-Q1 DS Fig. 9-4 / 9-5, §9.3)

Per input: connector → 15 A fuse → LM74500-Q1 + N-FET in the positive lead (FET source = input,
drain = VBAT) → VBAT. GND is the battery negative directly (no low-side element).

- Reverse current is **not** blocked: "The LM74500-Q1 does not have reverse current blocking"
  (DS §3) [checked]. Once the gate is enhanced, the channel conducts in both directions, so the
  LT8491 charge current flows back into the packs (C1) [checked §8.4.2: "GATE pin is internally
  connected to the VCAP pin"].
- Reversed pack: SOURCE goes negative, the gate driver stays off (POR/UV conditions, §8.3.3), and the
  body diode (anode = input) is reverse biased. SOURCE/EN withstand −65 V (§6.1) [checked].
- EN tied to SOURCE: "This allows for the EN pin to be connected directly to the SOURCE pin if enable
  functionality is not needed" (§8.3.4) [checked]. Same as the TI 12 V example.

**Deviations from Fig. 9-5:**

| Fig. 9-5 | Ours | Why |
|---|---|---|
| SMBJ33CA bidirectional TVS at each input | One SMBJ16A on VBUS, downstream of both FETs (D11) | D11 limits the bus to 26 V for the Witty Pi's 30 V input. A unidirectional TVS ahead of the FET would be forward-biased by a reversed pack (audit A7); on VBUS a reversed pack only sees the reverse-biased body diode. The inputs are short in-box leads, not an ISO 7637 car harness |
| COUT 220 µF | 2 × 10 µF X7R on VBAT + the bus capacitance on the mppt/starlink sheets | No electrolytics (M7). The bus is stiff (it is the battery) |
| DMT6007LFG (60 V, 8.5 mΩ) | BSC014N06NS (60 V, 1.45 mΩ) | 15 A continuous at 60 °C (below) |

### 1.2 N-FET Q101/Q102: BSC014N06NS

Requirements (DS §9.3.1.2.2) [checked]: VDS(max) ≤ 60 V class (SOURCE pin 65 V), VGS rating ≥ 15 V
(LM74500 drives up to ~13–15 V), ID > max load, body diode survives start-up inrush.

BSC014N06NS [checked, Infineon Rev 2.5 Tables 2–7]: V(BR)DSS 60 V; VGS ±20 V; RDS(on) 1.2 typ /
1.45 max mΩ @ 10 V; 1.6/2.2 mΩ @ 6 V; Ciss 6.5 nF typ / 8.125 nF max; Qg 89 nC; VSD 0.8 V @ 50 A;
RthJA 50 K/W (6 cm² drain copper); Tj max 150 °C.

- **Gate drive [checked LM74500 §6.5]:** VCAP−SOURCE regulates 11.6–12.4 V typ (10.3–13.9 V limits),
  so VGS ≈ 12 V, ≥ 10 V spec point. Vgs never exceeds 15 V < 20 V rating, no zener needed.
- **Worst-case voltage [calc]:** pack A reversed (−14.6 V) while VBAT is held at a clamped surge of
  26 V by the bus TVS → VDS = 40.6 V < 60 V.
- **15 A at 60 °C [calc]:** RDS(on) at Tj ≈ 100 °C ≈ 1.45 mΩ × 1.4 (Diagram 9 slope) ≈ 2.0 mΩ.
  P = 15² × 2.0 mΩ = **0.45 W**; ΔT = 0.45 × 50 K/W = 23 K → Tj ≈ 83 °C at 60 °C ambient (consistent
  with the 100 °C assumption). Design-case 11 A: 0.24 W. Typical 3 A: 18 mW.
- 4-layer, 2 oz board (D6): give each drain ≥ 6 cm² of copper (the RthJA test condition).

### 1.3 VCAP C101/C103 = 220 nF 50 V X7R

DS §9.3.1.2.3 [checked]: "VCAP: Minimum 0.1 µF … recommended value of VCAP (µF) ≥ 10 × CISS(MOSFET) (µF)".
10 × 8.125 nF = 81 nF → 220 nF (X7R, ~−10 % at 12 V on 50 V 0603 → ≈ 0.2 µF) [calc].
Gate-on delay (Eq. 1) [checked/calc]: T = 75 µs + C × 6.5 V / 300 µA = 75 µs + 4.8 ms ≈ **4.9 ms**
(min 162 µA charge-pump current → 8.9 ms). Until then the body diode carries the load (start-up
only). Qg 89 nC from 0.22 µF drops VCAP by ~0.4 V when the gate connects; the UVLO falling limit is
5.4 V, so no chatter [calc].

### 1.4 CIN C102/C104 = 100 nF 50 V

DS §9.3.1.2.3 "CIN: Typical input capacitor of 0.1 µF" and §10 "> 22 nF" if the source is more than
a few inches away [checked]. Ceramic, so a reversed pack is harmless.

### 1.5 Fuses F101/F102: 15 A, Littelfuse 0451015.MRL (2410, fast)

- Spec table: battery 15 A, B-bus 15 A; D10 (on-board last resort), D23 (10 A per B port off board).
- Worst-case continuous current 11 A discharge / 8 A charge (board_definition §4) = 73 % of rating.
- **[assumed]** Littelfuse 451 series 65 V rating at 15 A, temperature rerating at 60 °C and cold
  resistance (~4 mΩ). The Littelfuse PDF could not be downloaded this session (site returns HTML).
  Check before ordering: at 60 °C rerating, 11 A may be close to the 75 % guideline.
- **Footprint:** KiCad has no 2410 land pattern. The YAML uses `Fuse_2512_6332Metric` as a placeholder
  (body 6.1 × 2.69 mm vs 6.3 × 3.2 mm). The Littelfuse 2410 land pattern must be imported before
  layout (library task, checkpoint 3).
- Hot-plug inrush into the bus ceramics flows through the body diode and the fuse; I²t of a few
  hundred µF at 14.6 V is small [calc, not compared with the fuse I²t: assumed OK].

### 1.6 Behaviour notes (read these)

- **Unplugged input is live.** With pack A unplugged and the B-bus present, Q101 stays enhanced: the
  LM74500 is powered from its own SOURCE, which the channel holds at VBAT. J101 pin 1 is therefore at
  VBAT (behind F101). This is inherent to "conducts both ways" (C1). A short at the empty connector
  blows F101.
- **Hot-plugging a reversed pack onto a live bus** (another pack connected) is **not** protected: the
  channel is already on, so the reversed pack is shorted through the FET until F101 (and the inline
  lead fuse) opens. The LM74500 has no reverse-current comparator. Protected cases: a reversed pack
  connected when that input is dead (the original prototyping failure), and any reversed input at
  power-up. Mitigation is mechanical (keyed connectors, D2) plus the fuses. See report.
- **Quiescent:** 80 µA typ / 130 µA max per LM74500 (DS §6.5) [checked] → 160–260 µA for two. They
  cannot be disabled at night: with EN low the load runs through the body diode (§8.4.1).

### 1.7 Bus TVS D101: SMBJ16A on VBUS

Bourns SMBJ [checked]: SMBJ16A VRWM 16 V, VBR 17.8 V min / 19.7 V max @ 1 mA, VC 26.0 V @ IPP 23.1 A,
600 W 10/1000 µs, TJ to 150 °C.
- VRWM 16 V > 14.6 V absorption max: no conduction in normal service.
- 26 V clamp < Witty Pi 30 V, < INA226 36 V bus range, < TPS3701 VDD 36 V, < TPS70950 VIN 30 V
  (32 V abs max), < SiS443DN 40 V.
- Placement (A7): on VBUS, after both polarity FETs and the shunt. A reversed pack can never forward-
  bias it. VBUS rather than VBAT because VBUS is where the LT8491 output lands, so the TVS also guards
  the "battery disconnected with PV present" case. The 2 mΩ shunt between them is negligible for
  surge purposes.

---

## 2. INA226 #1 (reference: SBOS547C Fig. 6-3)

- Address 0x40: A0 = A1 = GND (Table 6-2: "GND GND 1000000") [checked].
- **Shunt R101 = 2 mΩ [calc]:** full scale ±81.92 mV (§5.5) [checked] → ±40.96 A (requirement ≥ ±20 A).
  LSB 2.5 µV / 2 mΩ = 1.25 mA. 4 mΩ would give only ±20.48 A with no margin, so 2 mΩ.
  Loss: 11 A → 0.24 W; 15 A → 0.45 W. LR2512-23R002F4 (2512) [assumed: 2–3 W rating per the
  Uniroyal "-23" suffix; any ≥ 1 W 2512 at 60 °C is sufficient].
- Sign: IN+ = VBAT, IN− = VBUS → **positive current = discharge** (battery → bus); charge is negative.
  Firmware must apply this sign for VE.Direct `I`.
- Vbus pin → VBAT (pack voltage for SoC/VE.Direct `V`). Bus range 0–36 V; the 26 V TVS keeps it inside.
- Filter R102/R103 = 10 Ω, C107 = 100 nF differential: "Filter using the lowest possible series
  resistance (typically 10Ω or less) … between 0.1μF and 1μF" and "10Ω resistors in series with each
  input … protects the inputs against this dV/dt failure" (§ Input Filtering) [checked]. Error: IB is
  0.1 nA typ [checked] → negligible.
- VS = +3V3 (mcu sheet), C108 100 nF (Fig. 6-3 CBYPASS 0.1 µF) [checked].
- ALERT → INA1_ALERT, open drain; pull-up on the mcu sheet (contract).
- **Night note:** the Vbus pin is 830 kΩ (§5.5) [checked] → ~16 µA from VBAT while converting.
  Firmware should use triggered mode / power-down between reads (0.5 µA leakage).
- Layout: Kelvin traces from the inner pad edges of R101 to R102/R103, routed as a pair.

---

## 3. Hardware critical-voltage supervisor (TPS3701)

Requirement (D3, C2, A8): SUP_OK low below ~11.5 V, high again above ~12.8 V, independent of the MCU
and of +3V3, low quiescent current, plus a turn-on delay (D18).

### 3.1 Circuit

```
VBUS ─ R104 1M ─┬─ INA (U105)        OUTA ─┬─ R108 100k ─ V5 (TPS70950 from VBUS)
                ├─ R105 33k ─ GND           ├─ R107+R106 2×2.2M ─ back to INA   (positive feedback)
                └─ C112 1n ─ GND            └─ R109 220k ─┬─ C113 4.7µ ─ GND
                                                          └─ SN74LVC1G17 (VCC = V5) ─ SUP_OK
INB = GND (comparator B unused, OUTB stays high-Z), VDD = VBUS
```

Reference: TPS3701 DS Fig. 22 (monitoring a voltage with a divider) and §8.1.1 Eq. 1–4 for the
divider [checked]. The built-in hysteresis is only 5.5 mV typ (2–12 mV) at INA (§6.5) [checked] =
0.16 V at the bus, so it is **extended with positive feedback** from OUTA to INA. That part is not
in the datasheet (original glue).

Why a regulated 5 V pull-up: the feedback current depends on the OUTA high level. Pulling OUTA to
VBUS would make the hysteresis VBUS-dependent and OUTA would see up to 26 V; pulling it to +3V3 is
forbidden by the contract. The TPS70950 (2.7–30 V in, 32 V abs max, IGND 1.4 µA typ / 2.25 µA max,
stable with ≥ 2.0 µF effective COUT) [checked SBVS186H §6.1/6.3/6.5/8.1.1] gives a ±2 % rail for
~1.4 µA.

### 3.2 Threshold equations [calc]

Let R1 = R104, R2 = R105, Rh = R106 + R107, Rp = R108, V5 = 5.0 V,
VIT− = 400 mV, VIT+ = 405.5 mV (typ, §6.5) [checked].

Rising (OUTA low, so Rh is grounded at VOL ≈ 0):

  VON = VIT+ + R1 · (VIT+/R2 + VIT+/Rh)

Falling (OUTA high-Z; OUTA node VFB set by Rp and Rh):

  VFB = (V5/Rp + VIT−/Rh) / (1/Rp + 1/Rh)
  VOFF = VIT− + R1 · (VIT−/R2 − (VFB − VIT−)/Rh)

Solving for exactly 11.5 / 12.8 V with R1 = 1 MΩ, Rp = 100 kΩ gives R2 = 32.96 kΩ, Rh = 4.347 MΩ.
Chosen standard values: **R1 = 1.0 MΩ, R2 = 33.0 kΩ, Rh = 2 × 2.2 MΩ = 4.4 MΩ, Rp = 100 kΩ**:

| | Typical |
|---|---|
| VFB (OUTA high) | 4.90 V |
| **VOFF (falling)** | **11.50 V** |
| **VON (rising)** | **12.79 V** |
| Hysteresis | 1.29 V |

R1 = 1 MΩ (not higher) keeps Rh at 4.4 MΩ, split into two 0402s, so leakage under conformal coat and
humidity matters less. Divider current 100× IIN (25 nA max) → ≥ 2.5 µA needed; actual 12 µA [calc].

**Worst case** (all resistors ±1 %, V5 ±2 %, VIT− 397–403 mV, internal hysteresis 2–12 mV):
VOFF 11.08–11.79 V, VON 12.27–13.20 V. Minimum hysteresis ≈ 0.5 V. Using 0.1 % parts for
R104/R105 would narrow this; not done (most of the spread is VIT and V5).

**Loading of OUTA:** only R107 (feedback), R108 (pull-up) and R109 (delay RC, no DC current once C113
is charged; the buffer input is CMOS). So the thresholds do not depend on what other sheets hang on
SUP_OK. Just after release, R109 charging C113 pulls VFB down to ~3.4 V for ~1 s; the falling
threshold is then 11.84 V, still below 12.8 V, so the latch holds [calc].

INA pin at a 26 V surge: 26 × 33/1033 = 0.83 V < 6.5 V rec. max [calc/checked]. OUTA ≤ 5 V < 25 V.
Power-up: below VDD UVLO (1.3–1.7 V) "OUTA [is] driven low" (§6.5 note 2) [checked], so SUP_OK
starts low.

### 3.2a Revision at integration (review finding H3, 2026-10-29) [calc]

The independent review found that a 12.8 V turn-on lets a nearly empty LiFePO4 pack, resting at
12.8–13 V, re-enable the loads with a dead MCU. It then sags below 11.5 V and cycles every few
seconds until the BMS trips. The turn-on threshold is raised to about 13.3 V, so loads come back
only once the charger has put real charge in. The equations above are unchanged; the solution for
11.5 / 13.3 V is R2 = 31.8 kΩ, Rh = 3.01 MΩ. **Fitted: R105 = 31.6 kΩ, R106 = R107 = 1.5 MΩ
(Rh = 3.0 MΩ).**

| | Typical | Worst case (same tolerances as above) |
|---|---|---|
| VOFF (falling) | 11.57 V | 11.19–11.96 V |
| VON (rising) | 13.37 V | 12.91–13.95 V (below the 14.4 V absorb voltage, so charging always re-enables) |
| Falling threshold during the 1 s delay (VFB ≈ 3.4 V) | 12.06 V | below VON, so the latch holds |

The values in §3.1–3.2 above (33 kΩ, 2 × 2.2 MΩ, 12.79 V) are superseded.

### 3.3 Turn-on delay and deglitch (D18 / A5) [calc]

C113 = 4.7 µF 25 V X7R 0805 [assumed ~4.0 µF effective at 5 V bias]. SN74LVC1G17 thresholds at
VCC = 4.5–5.5 V (Table 5-1) [checked]: VT+ 2.19–3.33 V, VT− 1.51–2.40 V; at 5.0 V ≈ VT+ 2.4–3.0 V,
VT− 1.7–2.2 V [interpolated].

- Rising: τ = (Rp + R109) · C ≈ 320 k × 4.0 µF = 1.28 s; t = τ ln(4.9/(4.9 − VT+)) ≈ **0.87–1.24 s**.
- Falling: τ = R109 · C = 0.88 s; t = τ ln(4.9/VT−) ≈ **0.71–0.93 s**.
- The rising delay lets the MCU boot from the aux supply and assert WP_OFF (D18) before the Witty Pi
  output can turn on, and gives a BMS time to close (A5). If the MCU is dead, the supervisor alone
  decides (spec).
- The falling delay is a deglitch: a Starlink boot spike that sags the bus below 11.5 V for < ~0.7 s
  does not cut the loads. The supervisor protects against slow discharge, so ~1 s does not matter.
- Buffer input current ±5 µA max (§5.5) [checked] × 220 kΩ = 1.1 V worst-case error: the node still
  reaches 3.8 V (> VT+ max) and 1.1 V (< VT− min). Typical leakage is nA.

### 3.4 SUP_OK output

SN74LVC1G17 push-pull at 5 V (V5 rail), ICC ≤ 10 µA (§5.5) [checked], Ioff: high-Z when unpowered
[checked]. R110 1 MΩ holds SUP_OK low if V5 is absent. **This is a deliberate change from the
contract's "open drain"** (see the report): the pull-up-plus-RC version of an open-drain SUP_OK had a
source impedance of hundreds of kΩ, which (a) lets the LM5176 EN/UVLO hysteresis current (3.15 µA
typ, LM5176 DS §6.5 [checked]) push SUP_OK above 5.5 V and (b) makes the threshold depend on loads
on other sheets. Push-pull 0/5 V meets the contract's "consumers must tolerate up to 5.5 V".

Consumers: Witty switch (this design, below), LM5176 EN/UVLO (starlink sheet: 0.4 V shutdown /
1.22 V run, 55 V max), MCU input (mcu sheet: FT pin or divider; note it must not back-power the
MCU through the input when +3V3 is down; a series resistor ≥ 10 kΩ does it).

### 3.5 Quiescent current of the supervisor [calc]

| Item | Typ | Max |
|---|---|---|
| TPS3701 IDD | 8 µA | 11 µA |
| Divider R104/R105 at 13.2 V | 12.4 µA | |
| TPS70950 IGND | 1.4 µA | 2.25 µA |
| SN74LVC1G17 ICC | ~0.1 µA | 10 µA |
| SUP_OK loads on this board (R110 1 M, R203+R204 1.1 M) | 9.5 µA | |
| R108 pull-up, only while tripped | (50 µA) | |
| **Total, bus OK** | **≈ 32 µA** | ≈ 45 µA |

---

## 4. Block 3: Witty Pi output (`witty_out`)

### 4.1 Topology

```
VBUS ─ Q201 SiS443DN (S→D) ─ F201 5 A slow ─ J201 → Witty Pi VIN (KF350)
         gate: R201 470k to VBUS, R202 220k to Q202 drain, C201 10n gate→drain (Miller soft start)
Q202 BSS138: gate = WPOUT_EN = SUP_OK via R203 100k, R204 1M to GND
Q203 BSS138: gate = WP_OFF (R205 100k pull-down), drain = WPOUT_EN → forces OFF
```

Output ON ⇔ SUP_OK high AND WP_OFF low. MCU unpowered/in reset → WP_OFF pulled low → ON (D4).
Reference: the textbook discrete P-FET high-side load switch with an N-FET level shifter (gate
pull-up to the source, N-FET pull-down through a divider) and a gate-drain Miller cap for slew
control. I found no vendor reference design for this exact glue, so it is original glue logic and
needs the bench checks in §4.3.

### 4.2 Q201 SiS443DN [checked, Vishay 63253 Rev C]

VDS −40 V; VGS ±20 V; RDS(on) 9.7/11.7 mΩ @ −10 V, 12.8/16.0 mΩ @ −4.5 V; VGS(th) −1 to −2.3 V;
Ciss 4.37 nF; Crss 285 pF; RthJA 81 °C/W steady state (1"×1" FR4); TJ 150 °C.

- VGS when ON [calc]: −VBUS × R201/(R201 + R202) = −VBUS × 0.681 → −6.8 V @ 10 V, −9.9 V @ 14.6 V,
  −17.7 V @ a 26 V clamp (< 20 V, no zener needed).
- RDS(on) at −6.8 V ≈ 14 mΩ (between the −4.5 V and −10 V max values) × 1.3 hot ≈ 18 mΩ [calc].
- Loss: 2.9 A (Pi 26 W @ 10 V, design_review W2) → 0.15 W, ΔT 12 K; typical 0.6–0.9 A → ≤ 15 mW.
- VDS max: 26 V clamp < 40 V.

### 4.3 Soft start [calc]

Q202 on: the gate is pulled through R202 toward GND; the Miller plateau sits ~2.5 V below VBUS.
Gate current into C201: (VBUS − 2.5)/R202 − 2.5/R201 = 46.8 − 5.3 = 41.5 µA @ 12.8 V.
dV/dt = 41.5 µA / (10 nF + Crss 0.285 nF) ≈ **4.0 V/ms** → 0 to 12.8 V in ~3.2 ms.
Inrush into the Witty Pi input capacitance C_WP: I = C_WP × dV/dt. **[assumed] C_WP ≤ 220 µF** (the
manual does not state it) → ≤ 0.9 A, well inside the 5 A slow-blow fuse and the FET.
Turn-on delay before the ramp: gate falls from VBUS to VGS(th) through R201‖R202 (150 kΩ) into
Ciss + C201 ≈ 14 nF → τ ≈ 2 ms.
Turn-off (Q202 off): only R201 discharges the Miller cap: 2.5 V/470 kΩ = 5.3 µA → ~0.5 V/ms, so the
output falls over ~20 ms. With the Witty Pi still drawing ≤ 3 A until its own input stops (it is a
buck, ~6 V UVLO [assumed]) the FET sees ~10 W for ~10 ms ≈ 0.1 J. A slow turn-off is acceptable here
(it happens only at the supervisor trip or an MCU last-resort cycle); confirm on the bench.

### 4.3a Gate-source capacitor C203 (review finding H1) [calc]

Without it, a fast rise on VBUS (battery hot-plug, surge) is coupled through C201 (gate-drain, drain
near 0 V), which holds the gate down while the source rises. Q201 then conducts with SUP_OK low.
C203 = 470 nF from source (VBUS) to gate makes the gate follow the source: ΔVGS = ΔVBUS × C201 /
(C201 + C203 + Ciss) ≈ 26 V × 10 / 484 ≈ 0.54 V, below the 1.0 V minimum VGS(th). Effects: turn-on
delay to the Miller plateau becomes ~150 kΩ × 484 nF ≈ 70 ms (harmless after the ~1 s supervisor
delay); the Miller slew rate and inrush (§4.3) are unchanged; turn-off is slower before the plateau
(~0.2 s through R201), then the same ~20 ms ramp.

### 4.4 Control pull-downs and logic thresholds

- R205 100 kΩ WP_OFF pull-down (contract). MCU drive current 33 µA when high.
- Q203 BSS138 VGS(th) 0.8–1.5 V [assumed from onsemi BSS138 family; not read this session] < 3.3 V:
  it sinks the ≤ 50 µA from R203 with margin.
- WPOUT_EN = 5 V × 1 M/(1 M + 100 k) = 4.55 V when SUP_OK is high → Q202 fully on.
- R204 keeps Q202 off if SUP_OK floats (board half-assembled, V5 missing).
- Gate-driver Iq when ON: VBUS/(R201 + R202) = 19 µA @ 13.2 V; plus 4.5 µA SUP_OK→R203/R204.
  OFF: ~0 (IDSS ≤ 1 µA [checked]).

### 4.5 F201: 5 A slow-blow, Bourns SF-1206S500-2

D16. Max load 2.9 A (W2) = 58 % of rating. **[assumed]** 1206 slow-blow, ≥ 32 V DC rating and
60 °C rerating; datasheet not read this session.

### 4.6 Witty Pi side [checked, manual rev 1.03]

VIN 6–30 V on a KF350-2P (manual §specs, line 266); VIN and VUSB are isolated by "two ideal
diodes" (p. 5, line 100; §power, lines 299–311), so the Witty Pi cannot back-feed our output.

---

## 5. Loss estimate (both sheets) [calc]

| Element | Typical (3 A discharge, Pi 0.8 A) | Worst (11 A design case, Pi 2.9 A) |
|---|---|---|
| Q101 or Q102 (one input carrying all) | 0.02 W | 0.24 W |
| F101/F102 (cold R ~4 mΩ [assumed]) | 0.04 W | 0.48 W |
| R101 shunt 2 mΩ | 0.02 W | 0.24 W |
| Q201 | 0.01 W | 0.15 W |
| F201 (~15 mΩ [assumed]) | 0.01 W | 0.13 W |
| Supervisor + LM74500 bias (~0.25 mA × 13 V) | 0.003 W | 0.003 W |
| **Total** | **≈ 0.1 W** | **≈ 1.2 W** |

At 15 A (fuse rating, not a design case) the input path alone is ~1.4 W. None of these parts need the
heat edge; keep them near the battery connectors (x = 54, y 40–65) with large copper.

## 6. Night (quiescent) budget for these two sheets [calc]

| Item | Typ | Max |
|---|---|---|
| LM74500 × 2 | 160 µA | 260 µA |
| Supervisor (§3.5) | 32 µA | 45 µA |
| INA226 Vbus pin if left converting | 16 µA | |
| Witty switch gate divider (output ON) | 19 µA | |
| **Total** | **≈ 0.23 mA** | ≈ 0.34 mA |

The LM74500s dominate. This is inside the 1–2 mA board target, but it is the largest single item on
the bus side.

---

## 7. Parts, stock and alternates (JLC API, 2026-10-29)

| Ref | Part | LCSC | Stock seen | Alternate (LCSC, stock) |
|---|---|---|---|---|
| U101, U102 | LM74500QDDFRQ1 | C5219210 | **1** | No pin-compatible alternate; plan B SLVA139 P-FET (different footprint, D15). Buy/consign now |
| Q101, Q102 | BSC014N06NS | C113391 | 29,828 | BSC016N06NS C454269 (9,998), same TDSON-8 FL pinout |
| F101, F102 | Littelfuse 0451015.MRL (2410) | C44480 | 25,121 | none checked in 2410; 1206 F1206HC15A0TM C310991 (8,043) not recommended at 15 A |
| R101 | LR2512-23R002F4 2 mΩ | C154685 | 27,983 | RLP25FEER002 C160590 (49,435) |
| U103 | INA226AIDGSR | C49851 | 43,820 | INA226AIDGST C2653870 (835) |
| D101 | SMBJ16A | C133672 | 9,689 | SMBJ16A C151923 (7,859) |
| U104 | TPS70950DBVR | C96028 | 6,813 | TPS70950QDBVRQ1 C485909 (11,590), same pinout |
| U105 | TPS3701DDCR | C132788 | 25,703 | TPS3701DDCT C132027 (193) |
| U106 | SN74LVC1G17DBVR | C7836 | 34,048 | 74LVC1G17GV C19829593 (3,804) |
| Q201 | SIS443DN-T1-GE3 | C142539 | 11,337 | SIS443DN (TOKMAS) C48586476 (116); DMP4015SPSQ-13 C384564 (1,184, PowerDI5060 footprint) |
| F201 | Bourns SF-1206S500-2 | C913282 | 5,056 | Littelfuse 0437005.WR C99541 (2,135) [series type not checked] |
| Q202, Q203 | BSS138LT1G | C82045 | 608,524 | BSS138 C52895 (80,376) |
| C101, C103 | CL10B224KB8NNNC 220n 50V | C64705 | 292,680 | |
| C105, C106 | GRM32ER71H106KA12L 10µ 50V 1210 | C77102 | 152,213 | |
| C110, C113 | CL21B475KAFNNNE 4.7µ 25V 0805 | C98195 | 228,111 | |
| others | UniOhm 0402WGF 1 % resistors, Samsung/Yageo X7R | basic/extended | > 18k each | |

Symbols borrowed for pinout only (value/MPN set to the real part): `Transistor_FET:BSC070N10NS5`
(TDSON-8 S,S,S,G,D) for BSC014N06NS; `Regulator_Linear:TPS76350` (DBV IN, GND, EN, NC, OUT) for the
TPS70950. Pin orders checked against each datasheet's pin table this session.
