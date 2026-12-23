## 11. Bench bring-up plan (for a first-timer)

Rules for the whole plan:
- One board, one step at a time, with a current-limited bench supply. Stop at the first step that fails.
- Never connect a real pack, the Pi, the dish or a PV string until the step for it says so.
- Connector names and cavities come from `out/HARNESS.md`. Go by the cavity numbers moulded on the housings. The board silkscreen has no + / - marks (L2-014).

Tools:
- a 0 to 60 V / 10 A bench supply with a current limit
- a DMM
- a 2-channel scope
- an electronic load (5 to 10 A)
- a thermocouple meter
- a USB-I2C adapter or a spare Pi with `i2cdetect`
- an insulated mat
- safety glasses: the polymers and the TVS can fail open-air

### Step 0. Unpowered checks

1. Inspect under a loupe.
   - Polymer cap polarity: C101 to C107, C160, C127/C128/C137/C138.
   - Pin 1 of U101, U106, U1001, U1201, U502.
   - Fuse holders seated.
2. Measure resistance to GND.
   - Nets: VBAT_SYS, BAT_BANK, CHG_BUS, CHG_VIN, PV_POS, +5V_PI, PI_3V3, CHG_REGN.
   - Each must be well above 100 ohm, apart from the expected loads. A few ohms means a short: stop.
3. Run the existing unpowered checks in `out/BRINGUP.md`:
   - ICHG pin resistance
   - each ICHG FET pair (TP119/TP120/TP121)
   - ICHG enable pull-downs

### Step 1. Bank side, no Pi, no dish

1. Set the bench supply to 12.8 V, 0.5 A limit. Connect it in place of pack A1 at J301, per the HARNESS cavity map (+ and - only).
2. Expect: a few mA, then nothing else.
   - VBAT_SYS should sit at about 12.8 V minus one ideal-diode drop.
   - The Pi buck must stay OFF: its enable threshold is 11.59 to 12.94 V rising (B4).
3. Raise the supply to 13.2 V. The Pi buck should start.
   - +5V_PI at TP1001/TP1002: 5.07 to 5.25 V with no load.
   - PG at TP1004 high.
4. Lower the supply slowly. Log the voltage at which +5V_PI turns off. Expect 9.36 to 10.83 V (PI-001).
5. Repeat steps 1 to 4 with the supply at J321 (A2). Then repeat them at J401 and J431 with a wing NTC fitted (dock R / L).
   - The bank must come up from each port.
   - A port's own charge path must stay off: its *_CHG_EN line is low with no Pi.
6. Reverse polarity: **do NOT test it on this board**. BAT-001 says it damages the LM74800, so test it only on a sacrificial board, if at all.

### Step 2. The Pi 5 V rail under load (no Pi yet)

1. Supply at 12.8 V with a 6 A limit. Put the e-load on the Pi end of the J1001 harness, between the 5 V and GND cavities, per HARNESS.md.
2. Step the load 0, 1, 3 and 5 A.
   - At each step log: the 5 V at the harness Pi end, the bank current, and the U1001 / L1001 temperatures.
   - Pass: at least 4.9 V at 5 A at the harness end (PI-002). If it reads 4.88 V, the design worst case has come true; record it.
3. Run a 0 to 4 A load step and scope the dip at the harness end.
4. Only then connect a Pi 5. Boot it and run `vcgencmd get_throttled`; the result must be 0x0.
   - Run `i2cdetect -y 1`. Expect 0x10 (PAC1954), 0x40 (INA237) and 0x48 (ADS1115). 0x6B (BQ25756) appears only once REGN is up.

### Step 3. AudioMoth and Starlink switches (Pi running)

1. AudioMoth: set AM_EN high and check AM_VBUS at TP1401.
   - Short AM_VBUS through a 1 ohm resistor. The current must fold back to 0.45 to 0.56 A, and U1401 must cycle without heating the board.
2. Starlink with an e-load first, never the dish first.
   - Load SL_OUT at 2, 5 and 6.7 A. Log the U1201 case temperature over 30 min at 5 A (SL-002).
   - Read SL_IMON on ADS1115 AIN2 and compare it with the e-load current.
3. Start the dish with the Pi's CLS burst (B5-011). Log the bank voltage and the dish current.
   - Step the bench supply down (SL-001) and log where the dish drops out.

### Step 4. Charger, PV simulator (most dangerous step)

1. Run the U105 barrier test from BRINGUP.md first, before any PV.
2. Set up the PV simulator, or a bench supply with a 2 ohm series resistor, at 36 V with a 3 A limit, on J201 per the HARNESS map. The bank side must be on a bench supply sinking load, or a real A pack through its fuse.
3. With no Pi, the charger must start on its own and hold at 2.12 to 2.30 A (the no-Pi ceiling).
   - Log REGN at TP105, CHG_VIN at TP101 and the battery current.
4. Raise the input to 44 V and 6 A. With the Pi, set ICHG per PI_SOFTWARE.
   - Scope SW1/SW2 and the Q102 VGS at full load (LAY-002).
   - Log the temperatures of Q101 and L101 over 30 min (CHG-003).
5. Raise the input to 53.0 V. ACOV must trip at 52.34 to 53.52 V (B2r1-010).
6. Pull PV while charging. CHG_BUS must not back-feed PV_POS.

### Step 5. Closed-box soak

Run the soak in section 12, item 1, before any field use.
