# What the Pi software must do for the board (15 Dec 2026)

The board has no microcontroller (D-030 cut it), so the Raspberry Pi 5 is the only computer. With the Pi off, blank or halted, the hardware is safe on its own:
- the charger holds 13.48 V at a 2.21 A ceiling;
- the A packs charge only inside their NTC window;
- the docks, Starlink, the AudioMoth and the absorb leg are all off.

Everything beyond that, including dock charging, MPPT, the low-voltage policy and recovering a halted Pi, is the Pi's job. Source: `state/CRITIC/2026-12-15_field_operation.md` (findings M1, M3, M6 and m1 to m6, each with its datasheet page). None of this exists as a software image yet. It must exist and be tested in bring-up before a box is sealed.

## 1. Pi configuration (EEPROM and config.txt)
- `POWER_OFF_ON_HALT=1`. The default of 0 halts into WARM_STANDBY with all power rails on and nothing watching the board's enable lines (field audit M6).
- Never set `WAIT_FOR_POWER_BUTTON`.
- Hardware watchdog on, with a timeout of 5 s or less (D-078 / D-083 accept at most about 5 s with a dock line high and no watchdog), kicked by the charge-control loop itself, not by a separate keep-alive. Also set `BOOT_WATCHDOG_TIMEOUT`.
- `usb_max_current_enable=1` (D-030: there is no HAT EEPROM).
- EEPROM `PSU_MAX_CURRENT=5000`: the board's 5 V supply is not USB-PD, so without this the Pi 5 assumes a 3 A supply and limits its USB ports (critic 2026-12-20 loads L2).

## 2. Never halt without a way back (field audit M1)
Nothing on the board can power-cycle a halted Pi: the wake timer was removed (D-030 V6d). A halted Pi draws about 3 mA, so the bus never drops to the 10.44 V cut and the 5 V stays on.
- Halt only after setting an RTC wake alarm and reading it back. Otherwise reboot, never halt.
- Before any halt or reboot, drive all six control lines low: P1_CHG_EN, P2_CHG_EN, ICHG_A_EN, CHG_VABS, SL_SW_EN and AM_EN.
- The panel button works only if a header is soldered onto the Pi's J2 pads (HARNESS.md).

## 3. Charger set-up at every charger reset (POR), at any hour, not only at dawn (BQ25756 datasheet; pages in the field audit)
- Write `ICHG_REG` before raising any ICHG or dock line.
- Set EN_TERM, VBAT_LOWV = 01, EN_MPPT = 1 and VAC_DPM. Without MPPT, weak light pulls the panel string down to about 9 V and wastes about 70 % of the power (m1).
- Set CHG_TMR to 24 h. The 12 h default can stop charging late on a long bright day, and with CE strapped only a POR or the watchdog clears it (m6).
- Never set EN_HIZ, never clear EN_CHG or EN_TS, never set EN_REV.

## 4. Docks (wing packs)
- Read the wing NTC through U465 before raising a dock line. An open sensor reads about 0.464 V at the ADC and a shorted one about 0.026 V (`state/calcs/wing_ntc.md` line 80; critic 2026-12-20 battery L3). Treat both as "no pack / unsafe".
- Drop a dock line while its NTC is open. Raise it only with ICHG_REG already at 2.8 A or less: any dock line high sets a hardware ceiling of 7.05 to 7.64 A, and the wing's maximum charge is 6.6 A (m5).
- Docks charge only when the Pi enables them. After a flat bank, the A packs alone restart the station (M2), so keep both A packs and their NTC plugs connected.

## 4b. Per-pack charge-current loop (D-044, D-047, D-065; full text `state/ARCHITECTURE_V7.md` "Charge-current loop"; critic 2026-12-20 battery M2)
This loop is the only thing that keeps each pack under its charge limit above the 2.2 A no-firmware ceiling. With a dock line high the hardware ceiling is 7.05 to 7.64 A, while an LF-H A pack takes at most 3.45 A and a wing 6.6 A. **No loop, no dock line.**
- Current monitor U502 (PAC1954) at I2C **0x10**: channel 1 = A1, 2 = A2, 3 = dock P1 (R), 4 = dock P2 (L) (as the BRINGUP T13 tests use them). 5 mohm shunts, 20 A full scale.
- **Every 100 ms:** REFRESH_V, read VSENSE1..4. Thresholds **A packs 3.00 A, docks 2.85 A**. Start, and fall back on any read failure, at ICHG_REG = **2.80 A**.
- Step up 0.05 A only when every path has 0.15 A to spare (ICHG_REG max 7.50 A). Over a threshold: ICHG_REG -= (excess + 0.10 A); straight to 2.80 A if a path stays over for 1 s.
- **ICHG_A_EN (GPIO22):** low at start-up until ICHG_REG is written and read back, and before a halt. High only while the loop runs and both A paths read open. Drop it when an A path reads under 0.30 A while the other A path is at its threshold.
- Do not move ICHG_REG while MPPT_STAT shows a sweep, and suspend every near-zero rule during a sweep and for 2 s after (all paths read zero then).
- Charger fault: any path over its threshold for 2 s with ICHG_REG at 2.80 A, or CHG_BUS dead in daylight while the charger reports VBAT high. Then turn both dock lines on (inside their temperature window) and raise the PV-input-fault alarm (FIELD_SERVICE).

## 5. Low-voltage policy (field audit M3)
- The hardware cut is hard: 5 V off at 10.44 V on the bus (9.5 to 10.8 V) and back on at 11.85 V, with no warning to the Pi.
- Read bank voltage and current from U501 (INA237). Halt cleanly, with a wake alarm, well above the cut. This avoids the NVMe losing power mid-write and the Pi cycling on and off as the packs recover at night.
- **Boot under 12.0 V bank (INA237): refuse loads** (no dish, no AudioMoth), set the RTC alarm for daylight and halt. Halt cleanly before 11.0 V. This stops boot-cycling near empty (ARCHITECTURE_V7, critic overnight_3 M6; critic 2026-12-20 loads M2).
- **No dish start below about 11 V bank**: a dish surge on a low bank can pull the bus under the 10.44 V cut and drop the Pi mid-write (critic 2026-12-20 loads M2).
- Drop CHG_VABS after absorb. Run a periodic balance absorb (m2): the packs' balancing threshold is not on file, so check it on the bench.

## 6. Starlink start (BTG7016A U1201 on SL_SW_EN / GPIO12; D-056, D-068, D-077; `state/calcs/starlink_hss.md` 5, `state/ARCHITECTURE_V7.md`)
A plain GPIO-high start does **not** start the dish: at normal turn-on (0.16 to 0.39 V/us) any dish input capacitance above about 22 uF trips the switch's overcurrent latch (8.6 A min). The dish must be started in the switch's current-limited start mode (CLS), which needs a PWM burst from the Pi every time.
- **Start:** SL_SW_EN must have been low for at least 5 ms (a constant; resets the DEN address). Then drive GPIO12 with PWM at **exactly 30 kHz, 50 % duty** (constants, not a range; GPIO12 at its strongest drive) until the dish's input is charged, then hold GPIO12 high. Do not reconfigure the bank-0 PWM period (the LED's) while a burst runs.
- **Check before leaving CLS:** read IS on ADS1115 AIN2 (+/-1.024 V range, 26.9 mV per amp). Hold PWM until it shows a steady load current (not a charging spike), then go to steady high (btg7016a p.31-32).
- **Fault:** AIN2 > 0.70 V = fault (D-056). Drop SL_SW_EN before the next NTC conversion. Ignore AIN2 for 1 ms after SL_SW_EN goes low (it shows the OFF-state diagnosis then, not the load).
- **Latch reset:** SL_SW_EN low for at least **100 ms** (tDELAY(LR) max, btg7016a p.42, p.47), then a fresh CLS start. A fresh CLS burst is also needed after every Pi reboot.
- **Bank limits:** no dish start below about 11 V bank (section 5). With the 1 m dish cable the dish falls under its 12.0 V minimum while the bank is still about 12.2 to 12.8 V, so expect dish dropouts there (critic 2026-12-20 loads L3).
- **Acceptance test (before a box is sealed):** cold-start the real Starlink Mini from a 13 V bench supply through the board ten times in a row, and once at 11.5 V. Record the AIN2 trace of the first 100 ms. If CLS does not start it (dish capacitance above about 780 uF), stop and report it: there is no hardware fallback (`starlink_hss.md` 5).

