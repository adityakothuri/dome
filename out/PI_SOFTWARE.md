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
- Read the wing NTC through U465 before raising a dock line. An open sensor reads about 0.60 V at the ADC and a shorted one about 0.03 V. Treat both as "no pack / unsafe".
- Drop a dock line while its NTC is open. Raise it only with ICHG_REG already at 2.8 A or less: any dock line high sets a hardware ceiling of 7.05 to 7.64 A, and the wing's maximum charge is 6.6 A (m5).
- Docks charge only when the Pi enables them. After a flat bank, the A packs alone restart the station (M2), so keep both A packs and their NTC plugs connected.

## 5. Low-voltage policy (field audit M3)
- The hardware cut is hard: 5 V off at 10.44 V on the bus (9.5 to 10.8 V) and back on at 11.85 V, with no warning to the Pi.
- Read bank voltage and current from U501 (INA237). Halt cleanly, with a wake alarm, well above the cut. This avoids the NVMe losing power mid-write and the Pi cycling on and off as the packs recover at night.
- Drop CHG_VABS after absorb. Run a periodic balance absorb (m2): the packs' balancing threshold is not on file, so check it on the bench.
