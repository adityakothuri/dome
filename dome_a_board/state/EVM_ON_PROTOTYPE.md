# BQ25756 on the existing prototype (TEDx Dome): test plan (5 Dec 2026)

**Goal.** Run the same charger chip as the V2 board, on TI's evaluation board (BQ25756EVM), in the existing prototype with the real series panels and packs. It proves the charger, the settings and the Pi firmware while V2 is being drawn.

**Sources:**
- EVM user guide SLUUCT7D (`refs/datasheets/bq25756evm_ug.pdf`), cited as UG plus page;
- BQ25756 datasheet notes (`state/datasheets/bq25756.md`);
- prototype design (`~/dome/dome_cad/TEDX_DESIGN.md` section 7).

## 1. What the EVM is out of the box (UG Table 2-1, 2-4, 2-5)
- **Battery voltage: 29.4 V (7-cell Li-ion), set by JP1.** This MUST be changed before it touches a 12.8 V LiFePO4 pack.
- **Charge current: 10 A** (JP4). Input current limit 8 A (JP10). ACUV 10 V, ACOV 55 V.
- **Ratings:** input 4.2 to 55 V max and output up to 55 V, 10 A, 400 W. Board 112 x 84 mm, open, 5 mm tall.
- **No fuse, no reverse-polarity protection, no surge protection, no isolation** (UG p.3 to 5).
- Input sense resistor 5 mΩ on current boards (V2 uses 2 mΩ).
- **Control:** I2C on J5 (EV2400) / J4 (USB2ANY) / J8 (3.3 V pull-ups generated on board by JP16). Chip address 0x6B.

## 2. Changes before first power-up
| What | How | Result |
|---|---|---|
| Charge voltage | **Swap one resistor: R64 (13.7 kΩ 0.1 %, 0805, the bottom of the feedback divider) for 30.1 kΩ 0.1 % 0805.** Keep JP1 fitted. The top resistor R28 (249 kΩ) stays. Schematic: UG Figure 3-1, p.15. | VBAT_REG = 1.536 x (1 + 249/30.1) = **14.24 V**. The VFB_REG register trims 13.94 to 14.52 V. The LF-H limit is 14.6 V. |
| Charge current | **No resistor.** The Pi writes ICHG_REG (for example 4.5 A) at every start-up and disables the watchdog. Until the Pi writes, the jumper default of 10 A applies, so keep **all 4 packs connected**: 10 A shared by 4 is 2.5 A each, under the LF-H 3.45 A max. | The 10.5 kΩ JP3 option is still there for a hardware ceiling if wanted. |
| Input limit | Leave JP10 (8 A); the panels' Isc is about 6 A. | |
| TS (temperature) | The EVM ties TS to "normal" (JP5 / JP6), so it does **no** temperature cut. | The Pi must stop charging above 45 °C at the packs (section 5). |
| CE | JP13 fitted = charging allowed. Pull it to stop the charger by hand. | |

**First check, with no packs connected:**
1. Connect a current-limited bench supply (20 V, 1 A) to J1 as the input.
2. Connect a bench supply set to 13.0 V on J3 as a stand-in battery, or measure the EVM output with nothing on it.
3. Read VBAT_REG over I2C and confirm it reads about 14.24 V before any pack is connected.

## 3. Wiring in the prototype
```
panels (series) -- MC4 --[10 A PV fuse, MC4 inline]--[2-pole DC isolator]-- J1 VIN / PGND (EVM)
EVM J3 VBAT --[10 A ATO fuse, spare FHAC0001ZXJ]-- prototype +BUS (packs F1 to F4, Witty Pi, Starlink relay)
EVM J3 PGND -- prototype -BUS (GND)
EVM J8 I2C SDA / SCL / GND -- Pi pins 3 / 5 / 6 (GPIO2 / GPIO3), short leads
```
- **Polarity:** check the panel polarity with a meter **before** connecting. The EVM has no reverse protection.
- **Hot-plug:** the long cable plus the EVM's input caps can ring above the EVM's 55 V rating. The V2 calc gives 59 V peak. Make the first connection in low light or with the panels covered, with the isolator already open, then close it.
- **Grounds:** PV− becomes the bus ground through the EVM (PGND is common). That is fine on the prototype, which has no earth.
- **Placement:** the EVM is open and gets hot (UG: thermal camera above 5 A). Keep it **outside the sealed box**, in a ventilated tray or on the bench, never unattended while powered (UG p.4).
- **Leads:** the battery-side leads match the 10 A fuses (16 AWG is fine at under 5 A). The PV side uses the panel cable. Check the J1 / J3 terminal blocks' wire range on the EVM.

## 4. Pi software (the same register work V2 needs)
- `sudo raspi-config` → enable I2C. `i2cdetect -y 1` must show **0x6B**, and no other device may sit at 0x6B (the Witty Pi has its own addresses).
- **Watchdog:**
  - At power-on the chip starts in default mode with the watchdog expired (datasheet p.37).
  - The first register write starts it (40 s default, REG0x15).
  - Either write to the chip every < 40 s, or set WATCHDOG = disabled for the test.
  - On expiry every register resets: MPPT turns off and the current falls back to the 4.76 A pin ceiling. That is a safe fallback.
- **Init list:** from `state/ARCHITECTURE_V7.md`, including:
  - VFB_REG, the ICHG_REG ≤ pin ceiling, and VAC_DPM (V2 uses 8.84 V; the EVM's ACUV is 10 V, so the floor is set by ACUV here);
  - **EN_MPPT = 1** (MPPT is off at power-up);
  - the ADC enabled for logging;
  - EN_JEITA cleared (TS is fixed anyway).
- **Logging:** every 10 s, log VAC, IAC, VBAT, IBAT, the charge state and the MPPT status from the chip's ADC. Check them against the inline meter once.
- **Full-charge rule** (the loads keep IBAT above termination, so the chip may never terminate):
  - when VBAT ≥ 14.2 V for 30 min, set EN_CHG = 0;
  - re-enable below 13.3 V;
  - or drop VFB_REG to its minimum (13.94 V) as a hold.
- **Temperature rule:** stop charging (EN_CHG = 0) if the probe on an inside pack reads ≥ 45 °C; resume at ≤ 40 °C.

## 5. Tests to run (each one de-risks V2)
1. **Dawn start:**
   - panels from dark to light;
   - the charger starts by itself, with no Pi writes;
   - then the Pi enables MPPT.
2. **MPPT on the real string:**
   - harvest against the panels' rating at midday;
   - VAC sits near Vmp (about 36 V);
   - a full sweep every 10 min (MPPT_STAT).
3. **One panel shaded:** cover one panel. Does it keep charging at about half power? This checks V2's shading fix (D-064). On the EVM the floor is its 10 V ACUV, a little higher than V2's 8.1 V.
4. **Long cable:** the real 10 AWG length (up to 80 m).
   - Check for input ringing (scope across J1 if available; at least VAC readings that don't jump).
   - Check stability.
5. **Current ceilings:** confirm 4.76 A with 10.5 kΩ, then 7.3 A with 6.84 kΩ. These resistor values are outside TI's tested set (D-077).
6. **Full charge and restart:**
   - termination with and without loads;
   - the EN_CHG hysteresis rule;
   - the watchdog lapse leaving a safe state.
7. **Heat:** EVM hot spots at full current (IR thermometer). Pack temperature in the box in the sun: this feeds the A-pack heat decision.
8. **Night:** no current drawn back from the packs into the EVM or the panels (IBAT ≈ 0, bus current unchanged).

## 6. What this test does NOT cover in V2
- the per-pack charge paths and current sensing;
- the over-voltage cut-off;
- the I2C isolator;
- V2's surge clamps;
- the 2 mΩ input sense resistor.

Those are proved on the first V2 board.
