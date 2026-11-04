# Block 4 calculations: MCU, cold-start aux supply, Pi interface, LED ring

Sheet `mcu` (refs 5xx), source `design/blocks/mcu.yaml`. 2026-10-29.

Tags: **[checked]** read in the datasheet this session; **[calc]** my arithmetic;
**[assumed]** not read in a primary source, verify before order/bring-up.

Sources read this session:

| Doc | Where | Used for |
|---|---|---|
| LM5169/LM5168 SNVSBS7B (Dec 2024) | scratchpad `audit_newblocks/lm5169/lm5169.txt` | Aux buck: §6.5, §7.3, §8.3 (Fig 8-14 buck example) |
| STM32G031 DS12992 Rev 4 (RS mirror) | `audit_primary/stm32g031_rs/ds.txt` | Pinout Fig 6, AF Tables 13–15, Fig 13 supply, Table 29 Stop 1, Table 56 / Fig 24 NRST |
| AN2606 Rev 61 (mirror) | `audit_primary/an2606_kolegite/an.txt` | §41 Table 89 (G03x bootloader pins), Table 90 (versions), Table 2 Pattern 11 |
| TCA9803 SCPS267B | `audit_newblocks/tca9803/tca9803.txt` | Pin table, §7.5, §9.3.4–9.3.6, Fig 20 |
| SN74AXC4T774 SCES898C | `audit_newblocks/sn74axc4t774/` | §7.3.3–7.3.9, Table 7-1, ICC table |
| SN74LVC2T45 | `audit_newblocks/sn74lvc2t45/` | Function table (DIR L = B→A), VCC isolation, Ioff, ICC |
| SN74LVC1G07 SCES296AG, SN74LVC1G17 SCES351Y (Oct 2025) | fetched from ti.com this session into scratchpad `dl_1g07/`, `dl_1g17/` | Ioff, 5.5 V-tolerant inputs at VCC = 0, ICC 10 µA max |
| BAV23A/C/S DS30042 Rev 23-2 (Diodes, Nov 2023) | fetched from diodes.com into `dl_bav23/` | Pinout (C = common cathode, pin 3), 250 V, IR, IFSM |
| JLC parts API | `scripts/jlc_search.sh`, 2026-10-29 | Stock, inductor/PTC/diode attributes |

Reference designs followed: LM5169 DS Fig 8-14 (LM5168P 5 V buck with Type-3 ripple
network), STM32G031 DS Fig 13 (supply decoupling) and Fig 24 (NRST), TCA9803 DS Fig 20
(level-shifting buffer). ST AN5096 and the Nucleo-G031K8 schematic are still **not
assessed** (st.com unreachable, same as the audit); the MCU core circuit uses only the
datasheet figures above.

---

## 1. Cold-start aux supply (LM5169P → +3V3)

### 1.1 Requirements

| Item | Value | Source |
|---|---|---|
| Inputs | PV_POS 0–46 V (Voc limit), SMCJ48A clamp 77.4 V; VBUS 10–14.6 V (bus TVS 26 V clamp) | spec block 1/2, design review C4 |
| Output | 3.3 V, budget 150 mA (contract `+3V3`) | `board.yaml` |
| Real load | about 3 mA day, about 0.08 mA night (§6) | [calc] |
| Night | lowest possible Iq; PFM part | spec block 4 |

### 1.2 Diode-OR and input network

- **D501 BAV23C** (dual, common cathode, SOT-23): pin 1 A = PV_POS, pin 2 A = VBUS, pin 3 K =
  common [checked, Diodes DS p.1 diagram]. V(BR)R ≥ 250 V, IR ≤ 100 nA at 200 V/25 °C,
  IFSM 9 A/1 µs, 3 A/100 µs, 1.7 A/10 ms; continuous 400 mA (both in parallel), 200 mA for
  one diode [checked].
  - Worst reverse voltage: VBUS diode with PV clamped at 77.4 V and bus at 0 V = 77 V;
    PV diode with reversed PV (46 V + clamp) and bus at 14.6 V ≈ 92 V. Both ≪ 250 V [calc].
  - Worst forward current: 150 mA × 3.3 V / (9.3 V × 0.85) ≈ 63 mA [calc] ≪ 200 mA.
  - A switching diode was picked over a 100 V Schottky for leakage: at night the PV diode
    is reverse biased by the bus all night; Schottky leakage at 60 °C is µA-class, BAV23C
    is nA-class [checked at 25 °C; 60 °C value not in DS → assumed < 1 µA].
- **R501 10 Ω 1206** in series after the OR: limits the plug-in and surge current into
  CIN. τ = 10 Ω × 4.4 µF = 44 µs. PV hot-plug at 46 V: 4.6 A peak decaying in 44 µs
  (inside the BAV23C 9 A/1 µs, 3 A/100 µs ratings); 4.7 mJ in R501 [calc]. Clamp step
  46 → 77 V: 3.1 A peak. Drop at the 63 mA maximum = 0.63 V, 40 mW [calc]. Deviation
  from the DS example (which has no series R): added because PV_POS carries lightning
  surges (C4) and the RC also damps input ringing (DS §8.4).
- **CIN = C501 + C502, 2 × 2.2 µF 100 V X7R 1210** (CL32B225KCJSNNE) + C503 100 nF 100 V
  0603 at the pins. DS §8.3.2.6: ≥ 2.2 µF effective, rated preferably 2 × VIN(max)
  [checked]. 100 V ≥ 2 × 46 V. DC-bias derating at 46 V taken as about 50 % [assumed]
  → about 2.2 µF effective. IRMS ≈ IOUT/2 = 75 mA at full budget (Eq 35) [calc].

### 1.3 Switching frequency and minimum on-time (Eq 1, 2, 24, 25)

DS §7.3.4: tON = RT / (2.5 × VIN) µs (RT in kΩ; the extracted text garbles the fraction,
confirmed against EC table: VIN 12 V, RT 25 kΩ → 830 ns) and RT = 2500 × VOUT / FSW(kHz)
[checked]. tON(min) = 50 ns typ, tOFF(min) = 50 ns, forced to 250 ns when tON < 300 ns
[checked §6.5, §7.3.6].

Max FSW so that tON ≥ tON(min) (Eq 25 rearranged, FSW = VOUT / (VIN × tON)) [calc]:

| VIN | FSW for tON = 50 ns | FSW for tON = 100 ns (2× margin) |
|---|---|---|
| 46 V (Voc limit) | 1.43 MHz (device max 1 MHz) | 717 kHz |
| 77.4 V (SMCJ48A clamp) | 853 kHz | 426 kHz |

**Chosen FSW = 400 kHz: RT = 2500 × 3.3 / 400 = 20.6 kΩ → R504 = 20.5 kΩ 1 %, FSW = 402 kHz.**
tON = 178 ns at 46 V, 106 ns at 77.4 V (≥ 2 × tON(min) even at the clamp), 882 ns at
9.3 V; tOFF at 9.3 V = 1.6 µs ≫ 250 ns [calc]. Lower than the DS example (500 kHz) so the
on-time keeps 2× margin at the TVS clamp, not only at 46 V.

### 1.4 Inductor (Eq 26–28)

ΔIL = VOUT / (FSW × L) × (1 − VOUT/VIN). With L = 47 µH, VOUT/(FSW L) = 174.7 mA [calc]:

| VIN | 9.3 V | 12.4 V | 24 V | 46 V | 77.4 V |
|---|---|---|---|---|---|
| ΔIL | 113 mA | 128 mA | 151 mA | 162 mA | 167 mA |

- Sizing rating: 0.3 A (2 × the 150 mA contract budget). ΔIL = 151 mA at 24 V = 50 % of
  0.3 A, the top of the DS 30–50 % window [calc]. Peak at 150 mA: 150 + 162/2 = 231 mA;
  at 0.3 A: 384 mA (Eq 28) [calc].
- **L501 = Sunlord SWPA4030S470MT, 47 µH, Isat 950 mA, Irms 720 mA, DCR 0.58 Ω**, 4×4×3 mm
  [checked: JLC attributes]. DS §8.3.2.2: "the saturation current rating ... at least as
  large as the peak current limit" — LM5169 IHS_PK(OC) max = 0.94 A [checked], Isat 0.95 A
  ≥ 0.94 A. A 100 µH 4030 (Isat 0.6 A) would meet the ripple guideline at 150 mA but not
  the saturation rule, so 47 µH was chosen.
- Our real load (≤ 20 mA) is far below ΔIL/2, so the converter always runs in DEM/PFM
  (DS §7.4.2 item 2), which is what gives the 10 µA sleep Iq.

### 1.5 Output voltage (Eq 29)

RFBT = RFBB × (VOUT/VREF − 1). RFBB = 205 kΩ, RFBT = 357 kΩ → VOUT = 1.2 × (1 + 357/205) =
**3.290 V** [calc]. With VFB 1.181–1.218 V [checked]: 3.24–3.34 V, plus the Type-3 DC
offset (below, about +25 mV) → ≤ 3.37 V < 3.6 V (MCU, TCA9803, AXC limits) [calc].
RFBB ≤ 1 MΩ per DS §8.3.2.3; chosen high (205 k) for night current: divider draws 5.9 µA.

### 1.6 Type-3 ripple network (Eq 30–32)

- CA ≥ 10 / (FSW × (RFBB ∥ RFBT)) = 10 / (402 k × 130.2 k) = 191 pF → **C505 = 3.3 nF**
  (same as the DS example, keeps RA practical) [calc].
- RA = (VIN − VOUT) × VOUT / (0.02 × VIN × FSW × CA) at the nominal night input 12.4 V
  (bus 13 V − diode) = 90.9 kΩ → **R505 = 91 kΩ, 0805** (sees the SW node, up to 77 V;
  0805 = 150 V rating) [calc]. FB ripple (VIN − VOUT) VOUT / (VIN FSW RA CA):

  | VIN | 9.3 V | 12.4 V | 36 V | 46 V | 77.4 V |
  |---|---|---|---|---|---|
  | Ripple | 17.6 mV | 20.0 mV | 24.8 mV | 25.3 mV | 26.1 mV |

  DS: 20 mV nominal, ≥ 12 mV at minimum VIN [checked] — met [calc]. RA dissipation
  1.4 mW at 46 V, 2.6 mW at 77 V [calc].
- CB ≥ TR / (3 RFBT) = 50 µs / (3 × 357 k) = 46.7 pF, DS minimum 47 pF → **C506 = 56 pF
  C0G** [calc].

### 1.7 Output capacitor (Eq 33, 34)

COUT > L (ΔIOUT + ΔIL/2)² / (2 ΔV VOUT) with a 150 mA step and ΔV = 50 mV:
47 µ × (0.15 + 0.081)² / 0.33 = 7.6 µF [calc]. **C507 + C508 = 2 × 10 µF 16 V X7R 0805**;
about 12 µF effective at 3.3 V [assumed bias derating] > 7.6 µF and > 2.2 µF DS minimum.
Switching ripple ΔIL / (8 FSW COUT) = 4.2 mV [calc]. MCU local 4.7 µF + 100 nF add to it.

### 1.8 CBST, PGOOD, EN/UVLO

- **C504 = 2.2 nF X7R** (DS: 2.2 nF required, never > 2.5 nF) [checked].
- PGOOD tied to GND (DS pin table: "Connect to GND if the PGOOD feature is not needed")
  [checked]. The rail feeds the MCU itself, so there is nobody to read it.
- UVLO (Eq 3, 4): RUV1 = R502 = 3.3 MΩ (0805, sees up to 63 V), RUV2 = 3.3 M × 1.5 /
  (8 − 1.5) = 762 k → **R503 = 768 kΩ**. VON = 1.5 × (1 + 3300/768) = 7.95 V (7.68–8.21 V
  over VEN(R) 1.45–1.55 V); VOFF = 1.4 × 5.297 = 7.42 V (7.15–7.63 V) [calc].
  EN at the 77.4 V clamp = 14.6 V (EN abs max 120 V) [calc]. Divider current 3.2 µA at
  13 V. Referred to the bus/PV (diode + R501): starts at about 8.6 V.
  Why a UVLO at all: without it the part starts at about 4.5 V (DS §7.3.8) and would
  limp along from a collapsed bus. 8 V is below every real bus value (≥ 10 V) and far
  below PV Vmp.
- Cold start from weak PV: if PV cannot hold 8 V under the 3 ms soft-start load the part
  hiccups between VOFF and VON until the light rises. Benign; the MCU BOR keeps the
  firmware out of a half-powered state. **Bring-up test (C3).**

### 1.9 Loss estimate

| Case | Output | Loss |
|---|---|---|
| Night, Pi off | 81 µA × 3.29 V = 0.27 mW | Iq 10 µA × 12.4 V + UVLO 3.2 µA × 13 V ≈ 0.17 mW + conversion ≈ 0.4 mW total |
| Day typical | 3 mA × 3.29 V ≈ 10 mW | ≈ 5 mW (PFM, η ≈ 70 % [assumed]) |
| Contract maximum, 150 mA from 46 V | 0.49 W | ≈ 0.16 W (η ≈ 75 % [assumed]) + D501 11 mW + R501 2 mW → **≤ 0.18 W** |

Junction rise at 0.16 W: 0.16 × 38.9 °C/W = 6 °C [calc, RθJA checked]. Not a heat-edge part.

---

## 2. MCU (STM32G031G8U6, UFQFPN28)

- Decoupling per DS Fig 13 [checked]: VDD/VDDA pin 3 → **C509 100 nF + C510 4.7 µF**,
  VSS/VSSA pin 4 to GND. No separate VDDA/VREF+ pins on this package.
- NRST: internal 25–55 kΩ pull-up [checked Table 56]; **C511 100 nF** to GND per Fig 24
  (value from the usual ST recommendation [assumed, figure text not legible]). Driven by
  U506 (Pi), J503 (SWD) and the internal reset, all open drain.
- No crystal: HSI16 (±1 %) is enough for 19200 baud; LSI for the RTC wakeup timer.
  VE.Direct H20/H22 day boundaries come from the Pi's clock.
- Option bytes at the first SWD flash: **nBOOT_SEL = 0**, nBOOT1 = 1, BOOT_LOCK = 0, BOR
  on (level ≥ 2.8 V suggested), IWDG in hardware mode, RDP level 0 (§3).

### 2.1 Pin assignment (all 28 pins)

| Pin | Port | Function (AF) | Net | Dir | Reset / bootloader state | Notes |
|---|---|---|---|---|---|---|
| 1 | PC14 | GPIO, EXTI14 | MCU_PI_ALIVE | in | analog | 100 k / 1 M from Pi 3V3 → 3.0 V when the Pi is on |
| 2 | PC15 | GPIO, EXTI15 | SL_PGOOD | in | analog | 1 M pull-up (R512) |
| 3 | VDD/VDDA | supply | +3V3 | — | — | C509, C510 |
| 4 | VSS/VSSA | ground | GND | — | — | |
| 5 | PF2-NRST | NRST | MCU_NRST | in/od | reset | C511; U506, J503 |
| 6 | PA0 | GPIO, EXTI0 (ADC_IN0 spare) | MCU_SUP_OK | in | analog | from U507 buffer |
| 7 | PA1 | GPIO, EXTI1 | MPPT_STATUS | in | analog | 1 M pull-down (R514) |
| 8 | PA2 | **USART2_TX (AF1)** | MCU_UART_TX | out | **bootloader drives high** (TX) | → U505 → Pi GPIO15 (pin 10); R519 idle-high |
| 9 | PA3 | **USART2_RX (AF1)** | MCU_UART_RX | in | bootloader input + pull-up | ← U504 ← Pi GPIO14 (pin 8) |
| 10 | PA4 | GPIO, EXTI4 | MCU_SL_REQ | in | analog | Pi GPIO8 (pin 24), active low |
| 11 | PA5 | GPIO, EXTI5 / TIM2_CH1_ETR (AF2) | MCU_HB | in | analog | Pi GPIO17 (pin 11) heartbeat; ETR can count edges |
| 12 | PA6 | **TIM3_CH1 (AF1)** PWM | MPPT_TRIM | out | analog | trim network DNP on mppt sheet |
| 13 | PA7 | spare (TIM3_CH2/ADC_IN7) | — | — | analog | NC |
| 14 | PB0 | GPIO | SL_OFF | out | **analog = Hi-Z** | R412 100 k pull-down on starlink sheet → Starlink ON |
| 15 | PB1 | GPIO | WP_OFF | out | **analog = Hi-Z** | pull-down on witty_out → Witty Pi ON |
| 16 | PA8 | TIM1_CH1 (AF2) or LPTIM2_OUT (AF5) | MCU_LED_PWM | out | analog | R525 keeps the LED off; LPTIM can blink in Stop |
| 17 | PC6 | GPIO | MCU_PI_ALERT | out | analog | → U505 → Pi GPIO27 (pin 13), **active high**; R520 pull-down |
| 18 | PA11 [PA9] | **I2C2_SCL (AF6)**, default mapping | I2C_SCL | od | bootloader: USART1_TX push-pull high (harmless, §3.4) | private bus master |
| 19 | PA12 [PA10] | **I2C2_SDA (AF6)** | I2C_SDA | od | bootloader: USART1_RX input | |
| 20 | PA13 | SWDIO (AF0) | MCU_SWDIO | — | SWD, pull-up | J503 |
| 21 | PA14-BOOT0 | SWCLK (AF0) / BOOT0 | MCU_SWCLK | in | SWD, pull-down; **sampled as BOOT0 at reset** | J503; R518 from U504 B4 (§3) |
| 22 | PA15 | GPIO | LT_I2C_EN | out | analog | R513 DNP: TCA9801 EN internal pull-up → buffer enabled while PA15 is Hi-Z (see §3.4) |
| 23 | PB3 | GPIO, EXTI3 | INA1_ALERT | in | analog | R510 100 k pull-up |
| 24 | PB4 | spare | — | — | analog | NC |
| 25 | PB5 | spare | — | — | analog | NC |
| 26 | PB6 | **I2C1_SCL (AF6)** | MCU_I2C1_SCL | od | bootloader: I2C1 target 0x56 | → U503 SCLB; **no pull-up; internal pull-ups off in firmware** |
| 27 | PB7 | **I2C1_SDA (AF6)** | MCU_I2C1_SDA | od | bootloader: I2C1 target | → U503 SDAB |
| 28 | PB8 | GPIO, EXTI8 | INA2_ALERT | in | analog | R511 100 k pull-up |

AF numbers from DS Tables 13–15 [checked]. Reset state "analog" for all GPIOs except
PA13/PA14 (SWD) is the G0 default [checked: DS note 5 for PA13/PA14; analog default for
the rest per RM0444, assumed].

**Pin count:** 25 signal/supply pins used, 3 spare (PA7, PB4, PB5). EXTI lines are all
distinct (0, 1, 3, 4, 5, 8, 14, 15), which matters because EXTI lines are shared by pin
number across ports [calc]. The package is enough.

### 2.2 Why USART2 and not USART1 for VE.Direct (deviation from the brief)

AN2606 Table 89 [checked]: the G03x/G04x ROM bootloader runs **both** USART1 (PA9/PA10,
remapped on PA11/PA12 pads 18/19 in UFQFN28) **and** USART2 (PA2/PA3), plus I2C1 (PB6/PB7)
and I2C2 (PB10/PB11, not bonded on 28 pins). On UFQFN28, pads 18/19 are also the **only**
place I2C2 exists (PA11/PA12 AF6; PB10/PB11/PB13/PB14 not bonded) [checked Fig 6,
Tables 13–14]. Putting VE.Direct on USART1 would leave a single I2C peripheral for both
the Pi target and the private master, which D7/D17 forbid. So:

- VE.Direct + remote flash = **USART2 on PA2/PA3** (pins 8/9). Same ROM bootloader, same
  `/dev/ttyAMA0` on the Pi. Brief intent met; pin choice differs.
- Private master = I2C2 on pads 18/19. Pi target = I2C1 on PB6/PB7 (I2C1 is the instance
  with wakeup from Stop [DS feature list says one I2C has it; that it is I2C1 is
  assumed from RM0444]).
- Bonus: the I2C1 bootloader (target 0x56) is reachable from the Pi through the TCA9803.
  0x56 does not clash with 0x51/0x70/0x76/0x77/0x2A [calc].
- AN2606 Table 90 [checked]: bootloader **V5.2** hangs in USART2 detection if PA3 is held
  low. PA3 is only low (AXC 71 k pull-down) when the Pi is off, and BOOT0 can only be
  asserted by a running Pi, so the bootloader never starts with PA3 low. Fixed in V5.3;
  the version on our silicon is unknown [assumed].

---

## 3. Remote firmware update: NRST, BOOT0 and SWD (D1)

### 3.1 Facts

- Pattern 11 for G03x [checked AN2606 Table 2]: system memory boots when
  `Boot0(pin) = 1, nBOOT1 = 1, BOOT_LOCK = 0, nBOOT_SEL = 0`; also when the main flash is
  empty (`nBOOT_SEL = 1, nBOOT0 = 1`, or `BOOT0 pin = 0, nBOOT_SEL = 0`).
- PA14 is shared BOOT0/SWCLK; at reset it is in SWD mode with its internal pull-down on
  [checked DS Table 12 note 5].
- **Unverified:** the factory value of nBOOT_SEL (believed 1, i.e. BOOT0 pin ignored, so
  GPIO26 would do nothing until it is changed) and the exact BOOT0 sampling point
  (believed: on exit from reset, before user code). RM0444 was not opened (st.com
  unreachable). Both are bring-up checks.

### 3.2 Circuit

- **NRST:** Pi GPIO4 (pin 7) → U506 SN74LVC1G07 (open drain) → MCU_NRST. U506 is powered
  from Pi 3V3: when the Pi is off, VCC = 0 and Ioff disables the output (±10 µA)
  [checked 1G07 DS §5.5, §7], so NRST stays on its internal pull-up. R521 10 k to Pi 3V3
  holds GPIO4 high while the Pi boots, overriding a weak internal pull-down if Pi 5 defaults
  differ [Pi 5 default pulls: assumed BCM-like, GPIO0–8 up, 9–27 down].
- **BOOT0:** Pi GPIO26 (pin 37) → U504 channel 4 (A→B) → R518 2.2 k → PA14.
  - Pi off: U504 Hi-Z (VCC isolation) and its 71 k B-port pull-down plus PA14's internal
    pull-down keep BOOT0 = 0 [checked AXC §7.3.4, §7.3.9].
  - Pi on, GPIO26 low (default pull-down, plus U504's A-port 71 k pull-down): U504 drives
    0 V through 2.2 k.
  - SWD: the probe connects at the MCU side (J503 pin 4 / TP508) and overdrives the 2.2 k:
    1.5 mA, V(high) ≥ 3.0 V with a ≤ 220 Ω probe driver [calc]. SWD works with the Pi on or
    off.
  - Pi asserting BOOT0: U504 drives 3.3 V through 2.2 k into the 25–55 kΩ pull-down →
    ≥ 3.1 V at PA14 [calc].
- Firmware must leave PA14 as SWCLK (never reassign it) so SWD stays available.

### 3.3 Update sequence (for the firmware/Pi doc)

1. Pi: GPIO26 = 1, then GPIO4 = 0 for ≥ 1 ms, then release GPIO4 (input or 1).
2. MCU samples BOOT0 = 1 → ROM bootloader. Pi runs `stm32flash` on `/dev/ttyAMA0`
   (8E1, autobaud 0x7F; AN2606 Table 89 [checked]) or on I2C address 0x56.
3. Pi: GPIO26 = 0, pulse GPIO4 → application.
4. Secondary path with no hardware: an I2C/UART command makes healthy firmware jump to
   0x1FFF0000.

### 3.4 What the bootloader does to the other pins (safety check)

Only PA2/PA3 (USART2), pads 18/19 (USART1), PB6/PB7 (I2C1) and the SysTick are touched
[checked Table 89]. SL_OFF (PB0), WP_OFF (PB1), LT_I2C_EN (PA15), LED (PA8) stay in reset
state, so the external pull-downs keep **Starlink ON, Witty Pi ON (the Pi that is
flashing stays powered), LED off**. R513 is DNP (it would leave the TCA9801 EN mid-threshold),
so the TCA9801 EN internal pull-up **enables** the LT8491 segment while PA15 is Hi-Z
(corrected 2026-11-02, logic review). Pad 18 (I2C_SCL) is driven high push-pull as
USART1_TX. USART1 TX only transmits after the bootloader receives 0x7F on pad 19
(I2C_SDA = USART1_RX); nothing on the private bus drives SDA unaddressed and R508 holds it
high, so USART1 never activates and SCL just sits high. No device on the bus drives SCL
outside a transaction (no START is ever generated: SDA never falls), so nothing fights it
[calc]. Bench check: hold the MCU in the UART bootloader and confirm the LT8491 still
answers on I2C afterwards. PB6/PB7 internal pull-ups (~82 µA at 0 V) are
inside the TCA9803 B-side allowance IEXT-I ≤ 100 µA [checked §7.5].
If the MCU were ever stuck in the bootloader it would look exactly like "MCU dead": the
hardware fail-safe states apply and the Pi can reset it.

---

## 4. Pi interface (40-pin ribbon, J501)

J501 = `Conn_02x20_Odd_Even`, pin n = Pi header pin n. Footprint TBD (step 2.3).

| Pin | Pi signal | Net | Path | Pi-off state (board side) |
|---|---|---|---|---|
| 1, 17 | 3V3 | MCU_PI_3V3 | VCCA of U503/U504/U505, VCC of U506, Pi-alive divider | 0 V |
| 3 | GPIO2 SDA1 | MCU_PI_SDA | U503 SDAA (A side, Hi-Z when unpowered) | Hi-Z |
| 5 | GPIO3 SCL1 | MCU_PI_SCL | U503 SCLA | Hi-Z |
| 7 | GPIO4 | MCU_PI_GPIO4 | U506 → NRST | U506 Hi-Z, NRST high |
| 8 | GPIO14 TXD0 | MCU_PI_TXD | U504 A3 → B3 → PA3 | B3 low (71 k) |
| 10 | GPIO15 RXD0 | MCU_PI_RXD | PA2 → U505 B1 → A1 | A1 Hi-Z |
| 11 | GPIO17 | MCU_PI_GPIO17 | U504 A2 → B2 → PA5 | low = no heartbeat |
| 13 | GPIO27 | MCU_PI_GPIO27 | PC6 → U505 B2 → A2 | A2 Hi-Z |
| 24 | GPIO8 | MCU_PI_GPIO8 | U504 A1 → B1 → PA4 | low (= "ON" request; ignored without heartbeat, D12) |
| 37 | GPIO26 | MCU_PI_GPIO26 | U504 A4 → B4 → R518 → PA14 | low = normal boot |
| 6, 9, 14, 20, 25, 30, 34, 39 | GND | GND | all 8 connected (A9) | — |
| 2, 4 | 5 V | — | **NC** (Witty Pi 5 V) | — |
| 27, 28 | ID_SD/ID_SC | — | **NC** (Witty Pi HAT+ EEPROM) | — |
| others | — | — | NC | — |

### 4.1 No back-powering of an unpowered Pi

Every Pi-facing pin connects only to: an A-port of a translator whose VCCA is the Pi's own
3V3 (U503 A side: "powered-off high impedance ... back-power protection" [checked §9.3.5,
9.3.6]; U504/U505: VCC isolation + Ioff [checked]), U506 (Ioff), or resistors to the Pi's
own 3V3/GND (R516/R517 DNP, R521, R522). No path from +3V3 to any ribbon pin [calc].
Reverse case (our +3V3 dead, Pi on): translators isolate; R522 limits injection into the
MCU's PC14 clamp to 33 µA [calc].

### 4.2 I2C to the Pi (U503 TCA9803, D7)

- A side = Pi (VCCA = Pi 3V3, EN tied to VCCA; internal 250 k pull-up as well) [checked
  pin table]. B side = MCU I2C1 PB6/PB7 at VCCB = +3V3, **no B pull-ups** (DS: "Do NOT
  connect to VCCB through a pull-up resistor") [checked]. Firmware must disable the PB6/PB7
  internal pull-ups.
- A-side pull-ups: the Pi has 1.8 kΩ on GPIO2/3 [assumed, Pi docs not opened this
  session], so R516/R517 (4.7 k) are DNP footprints.
- B-side rise: ICS 3.3 mA ±25 % into ≈ 30 pF (MCU pin + short trace) → ≪ 300 ns at 400 kHz
  [calc]. MCU must sink up to 3.3 mA + its own pull-down: G0 I2C VOL is fine at that current
  [assumed, I2C FM VOL spec 0.4 V at 3 mA].
- Decoupling per DS §10.2 note: 1 µF + 0.1 µF on each supply (C513–C516) [checked].
- **Night current:** the B current sources stay on while VCCB is up, even with VCCA off
  [checked §9.3.5]. ICCB = 52 µA typ, 90 µA max (both channels high) [checked §7.5]. This is
  the largest night load (§6). A future option: switch VCCB from a spare GPIO when the Pi
  is alive.

### 4.3 GPIO translators

- **U504 SN74AXC4T774** (Pi → MCU, 4 channels): DIR1–4 = VCCA (high = A→B) [checked §7.4
  text: "A high on DIR allows data transmission from A to B"], OE = GND. All data I/Os have
  71 kΩ internal pull-downs [checked §7.3.9], which define every line low when the Pi is
  off: no external pulls needed (and an external pull-up would have to be ≤ 7 kΩ to win,
  so none is fitted). Pi-boot nuance: GPIO8's default pull-up fights the 71 k pull-down
  (≈ 1.9 V, undefined) until SPARROW drives it; harmless because the MCU follows GPIO8
  only with a heartbeat present (D12).
- **U505 SN74LVC2T45** (MCU → Pi, 2 channels): DIR = GND (B→A) [checked function table].
  Its B inputs are driven by the MCU; while the MCU is in reset they would float, so
  R519 (100 k pull-up, UART idle) and R520 (100 k pull-down, alert inactive) define them.
  ALERT is **active high** for that reason.
- U504 B3 → PA3 is low when the Pi is off: the firmware disables USART2 RX while
  MCU_PI_ALIVE is low.
- Supplies: U504 VCCA 0.65–3.6 V, U505 1.65–5.5 V, both fine at 3.3 V [checked].

### 4.4 Pi-alive sense

R522 100 k from Pi 3V3 to PC14, R523 1 M to GND → 3.0 V when the Pi is on; MCU VIH ≥
0.7 × VDD = 2.30 V [checked DS I/O VIH] [calc]. Draws 3 µA from the Pi only.

---

## 5. Private bus and status lines

| Net | Part | Value | Reasoning |
|---|---|---|---|
| I2C_SDA, I2C_SCL | R508, R509 | 4.7 kΩ to +3V3 | 100 kHz Standard mode, tr ≤ 1000 ns → R ≤ 1000 ns / (0.847 × Cb); with Cb ≤ 150 pF, R ≤ 7.9 k [calc]. Sink 0.7 mA ≪ 3 mA. Zero current when idle. Contract: only pull-ups on this bus |
| INA1_ALERT, INA2_ALERT | R510, R511 | 100 kΩ | Open drain, falling edge is the event; 33 µA only while asserted |
| SL_PGOOD | R512 | 1 MΩ | PGOOD may sit low all night with Starlink off: 3.3 µA instead of 330 µA with 10 k [calc]. Status only, sampled in firmware |
| LT_I2C_EN | R513 | 100 kΩ pull-down, **DNP** | Not fitted: it fights the TCA9801 EN internal 150–450 k pull-up. With PA15 Hi-Z (reset, bootloader) the buffer is enabled; harmless (§3.4) |
| MPPT_STATUS | R514 | 1 MΩ pull-down | Defined level when the LT8491 is unpowered at night; weak enough not to load the mppt sheet's driver (≥ 3.0 V with a ≤ 100 k pull-up) |
| SUP_OK | R515 10 k + R526 1 M + U507 SN74LVC1G17 | — | Contract (updated 2026-10-29): SUP_OK is a **push-pull 0/5 V** output (LVC1G17 on a 5 V LDO from VBUS on power_in), high = bus OK. U507 inputs accept 5.5 V at any VCC including 0 V (Ioff ±10 µA) [checked 1G17 DS], so the MCU pin never sees more than +3V3 and an unpowered MCU is not back-powered (≤ 10 µA into U507, nothing into the MCU). R515 (≥ 10 k as asked) limits current on faults. R526 1 M pull-down: if the power_in 5 V rail is dead its 1G17 output goes Hi-Z (Ioff), and U507 must then read low = "bus not OK" (correct: the bus is collapsed). Load on SUP_OK high: 5 µA. Schmitt input for slow edges. Chosen over a resistor divider because a buffer gives a clean 3.3 V CMOS level with no static divider current and no dependence on the 5 V tolerance [calc] |
| SL_OFF, WP_OFF, MPPT_TRIM | direct | — | Pull-downs on the owning sheets; MCU pins Hi-Z in reset and in the bootloader |

---

## 6. Night current on +3V3 (Pi off, Starlink off, MCU in Stop 1)

| Load | Typ | Max | Source |
|---|---|---|---|
| STM32G031 Stop 1, RTC on, 3 V | 3.7 µA at 25 °C, ≈ 10 µA at 50 °C | 26 µA at 85 °C (typ column) | DS Table 29 [checked]; 50 °C value [calc, interpolated] |
| INA226 × 2, power-down (other sheets) | 1 µA | 4 µA | design review L5 [checked there] |
| TCA9803 ICCB (B sources on) | 52 µA | 90 µA | [checked §7.5; VCCA = 0 case assumed same] |
| SN74AXC4T774 ICCB, VCCA = 0 | 10 µA | 18 µA | [checked ICC table] |
| SN74LVC2T45 ICCB, VCCA = 0 | — | 2 µA | [checked] |
| SN74LVC1G17 | 0.1 µA | 10 µA | [checked max] |
| R526 (SUP_OK high only when the bus is OK; draws from the power_in 5 V rail, not +3V3) | 0 | 0 | [calc] |
| FB divider R506 + R507 | 5.9 µA | 5.9 µA | [calc] |
| Pull-ups/downs (all idle) | 0 | 0 | firmware keeps TX high or analog, LED off |
| **Total on +3V3** | **≈ 81 µA** | **≈ 156 µA** | [calc] |

Referred to VBUS at 13 V (VIN 12.4 V after D501), PFM efficiency ≈ 70 % [assumed]:
3.29 × 81 µA / (12.4 × 0.7) = 31 µA + LM5169 sleep Iq 10 µA (25 max) [checked] + UVLO
3.2 µA → **≈ 44 µA typical, ≈ 90 µA worst** (≈ 0.014 Wh/day) [calc]. Target "well under
1 mA" met with 10× margin. Not included: other sheets' +3V3 loads (LT8491 buffer etc.),
SL_PGOOD low (+3.3 µA), an asserted INA alert (+33 µA), and the LED ring if blinking
(≈ 20 mA × duty; 50 ms every 5 s ≈ 0.2 mA from VBUS: keep it off or sparse at night).

Day (Pi on, MCU running at 16 MHz): MCU ≈ 1.5–2.1 mA [checked Table 25], INA226 × 2
≈ 0.7 mA, translator pull-down currents ≈ 0.15 mA → **≈ 3 mA**,
peaks ≈ 10 mA during I2C lows [calc]. 150 mA budget is ample.

---

## 7. Switch LED ring (D21)

**Assumption [assumed]:** a "12 V" vandal-switch LED ring with a built-in series
resistor, ≈ 10–20 mA at 12 V, common anode/cathode leads isolated from the switch
contacts (the contacts go to the Witty Pi). Brightness tracks the bus (10–14.6 V); no
regulation needed for a status light.

- **F501 PTC SMD1206P005TF**: hold 50 mA, trip 150 mA, 60 V, 10 A max fault, 1206
  [checked JLC attributes]. VBUS → F501 → J502 pin 1 (anode). A shorted lead to GND
  trips the PTC and it holds the fault at low power; no series resistor (one would have to
  dissipate ≈ 1 W before the PTC trips). 60 V ≥ bus TVS clamp 26 V. Hold derates at 60 °C
  to roughly 35 mA [assumed typical PTC curve], still above the ring's 20 mA.
- **Q501 AO3400A** (30 V, SOT-23, pin 1 G, 2 S, 3 D = KiCad symbol order): J502 pin 2
  (cathode) → drain. 30 V ≥ 26 V clamp. Vgs = 3.3 V gives full enhancement for 20 mA
  (AO3400A Vgs(th) ≤ 1.45 V [assumed from AOS DS, not opened]).
- R524 100 Ω gate resistor; R525 100 k gate pull-down (LED off while the MCU is in reset).
- PA8 can PWM-dim (TIM1_CH1) or blink in Stop mode (LPTIM2_OUT).
- Not added: an ESD diode on J502. The anode is on the bus capacitance and the drain has
  the FET body diode for negative strikes; positive ESD on the drain relies on the FET
  (open item, M8).

---

## 8. SWD (J503)

Tag-Connect TC2030-NL footprint (no part fitted, `dnp: true`): 1 +3V3, 2 SWDIO, 3 NRST,
4 SWCLK (MCU side of R518), 5 GND, 6 SWO NC (Cortex-M0+ has none). No height, nothing on
the underside except the three NPTH alignment holes; plan.md puts SWD mid-edge on x = 0.
Mask it from conformal coat. TP507/TP508 duplicate NRST and SWCLK for clip-on probes.

---

## 9. Parts, stock (JLC API 2026-10-29) and alternates

| Ref | Part | LCSC | Stock | Alternate |
|---|---|---|---|---|
| U501 | STM32G031G8U6 | C432211 | 1,198 | STM32G031G8U6TR C5270180 (4,559), identical |
| U502 | LM5169PDDAR | C5439798 | **197** (audit saw 2,034) | LM5164DDAR C477928 (1,405): pin-compatible per LM5169 DS §1, 100 V rating (≥ 77 V clamp), RT/ripple equations to recheck; LM5168PDDAR C5751958 (171), same equations, 0.3 A |
| U503 | TCA9803DGKR | C2687966 | 5,986 | TCA9801DGKR C2677616 (112), same pinout, 1.1 mA source |
| U504 | SN74AXC4T774PWR | C1849453 | 3,834 | none with the same pinout in stock; fallback = 2 × SN74LVC2T45 (needs a layout change) |
| U505 | SN74LVC2T45DCUR | C15741 | 100,664 | — (very high stock) |
| U506 | SN74LVC1G07DCKR | C7830 | 1,881 | UMW C7394033 (5,511) [Ioff not checked on UMW] |
| U507 | SN74LVC1G17DCKR | C10425 | 49,342 | SOT-353 C19829631 (20,590) |
| D501 | BAV23C (CJ) | C68977 | 15,229 | Diodes BAV23C-7-F C150732 (5,505), same pinout |
| L501 | SWPA4030S470MT | C54731 | 13,232 | APV APSWPA4030S470MTF C5363795 (0) / Changjiang FNR4030S 47 µH [not searched] |
| Q501 | AO3400A | C20917 (Basic) | 1,147,245 | C344010 / C347475 |
| F501 | SMD1206P005TF (Ruilon) | C20797 | 143,148 | BSMD1206-005-60V C883115 (49,612) |
| C501–502 | CL32B225KCJSNNE | C55151 | 19,001 | GRM32ER72A225KA35L C86054 (25,729) |
| C503 | CC0603KRX7R0BB104 | C113803 | 138,801 | TCC0603X7R104K101CT C696916 |
| C507–508 | CL21B106KOQNNNE | C95841 | 292,255 | — |
| C510 | C2012X7R1A475KT000N | C76639 | 4,669 | CGA0805X7R475K100MT C53282212 |
| C513, C515 | TCC0402X7R105K160AT | C49210445 | 28,892 | — |
| C504 / C505 / C506 | CL05B222KB5NNNC / CL05B332KB5NNNC / 0402CG560J500NT | C84703 / C26404 / C1572 | 133k / 127k / 506k | FCC0402 equivalents |
| R502 / R505 | 3.3 M / 91 k 0805 1 % | C34154 / C17866 | 10,718 / 61,997 | — |
| R503 / R504 / R506 / R507 | 768 k / 20.5 k / 357 k / 205 k 0402 1 % | C27017 / C57105 / C27005 / C26997 | 8–35 k each | — |
| R501 | 1206W4F100JT5E (10 Ω 5 %) | C17903 (Basic) | 1.2 M | — |
| others | 0402 100 nF / 4.7 k / 10 k / 100 k / 1 M / 2.2 k / 100 Ω | C1525 / C25900 / C25744 / C25741 / C26083 / C25879 / C25076 (Basic) | millions | — |

All active parts are rated −40 °C to ≥ 105 °C or ≥ 125 °C Tj (LM5169 150 °C, TCA9803
TA 125 °C, AXC/LVC −40…125 °C [assumed for AXC/LVC; TCA9803 checked]). PTC is rated to
85 °C [checked JLC attribute]: OK at 60 °C ambient.

---

## 10. Open items and assumptions

1. **nBOOT_SEL** factory default and BOOT0 sampling point: RM0444 not opened. Bring-up:
   program nBOOT_SEL = 0 and test GPIO26 + GPIO4 entry. Bootloader version (V5.2 PA3 bug).
2. Pi 5 (RP1) default pulls on GPIO4/8/17/26 [assumed]. **The Pi must not enable the
   1-Wire overlay (w1-gpio defaults to GPIO4)** — it would reset the MCU. Add to the SPARROW
   change list.
3. TCA9803 VCCB current with VCCA = 0 assumed equal to the 52 µA spec'd with VCCA on.
4. LED ring electrical data unknown (12 V with built-in resistor assumed).
5. LM5169P stock dropped to 197; LM5164 alternate needs its own RT/ripple check.
6. STM32 internal I2C pull-ups must stay off on PB6/PB7 (TCA9803 B side), and PA14 must
   stay SWCLK in firmware.
7. AN5096 / Nucleo-G031K8 still not assessed (st.com unreachable).
