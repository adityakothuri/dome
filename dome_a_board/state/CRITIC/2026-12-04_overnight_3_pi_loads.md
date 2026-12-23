FIT for schematic capture of area 3 (Pi and loads) with the listed fixes; NOT FIT to order. Findings: 0 critical, 1 high, 9 medium, 6 low.

# Critic, overnight audit 3 of 5: the Pi and the loads (B10, B12, B14, B17, Pi lines of B04 / B01)

Branch overnight/2026-12-01 at 34a55e6. Read: intent B10, B12, B14, B17, B04 (ADS1115, dock EN), B01 (CHG_VABS), _shared; ARCHITECTURE_V7; calcs pi_rail, pi_uv_cut, starlink_hss, starlink_direct (head), load_inrush_v7, i2c_map, gpio_map, thermal (Pi rows); datasheet notes tps56837, btg7016a-1epw, lm7480, lm74700-q1, tps2553, ads1115, bq25756, rpi5, raspberry_pi_5_power. PDF pages opened as images: BTG7016A Rev 1.11 p.77 (Figure 54); Molex SD-43045-001 rev H1 p.1. RP1 peripherals text p.34 to p.35 (pad register reset values). KiCad footprint file Molex_Micro-Fit_3.0_43045-2000_2x10_P3.00mm_Horizontal.kicad_mod. Nothing in the design was edited.

## Findings (most severe first)

### H1. The BQ25756 sits on the Pi's only I2C bus and is unpowered every night; whether it then loads the bus is not known.
- Evidence: `_shared.yaml` line 9, CHG_BUS "Dead at night"; the BQ25756 is powered from VAC (PV) or from its battery pins on CHG_BUS (`bq25756.md` line 239), both dead at night because the Dc ideal diodes and the LM74800 pairs only pass charger to pack. `_shared.yaml` line 21 and `i2c_map.md`: U101 (0x6B) is wired straight to GPIO2 / GPIO3 with the Pi's 1.8 k pull-ups (V7 removed the PCA9306, D-033). `i2c_map.md` "Pi on, no sun ... pin behaviour unpowered is NOT ON FILE; bench item". `refs/datasheets/txt/bq25756.txt`: no statement on unpowered SDA / SCL (searched "power down", "unpowered", "fail safe"); the only leakage row (1 uA, p.13) is for a powered part.
- Why it matters: if the unpowered SDA / SCL pins clamp through ESD structures to a dead internal rail, the bus sits near 0.6 V every night. The Pi then loses U501 (INA228, the only bank-voltage reading for the firmware 11.0 V / 12.0 V cuts), U465 (wing NTCs that gate dock charging) and U502. The hardware UV cut (10.44 V) is then the only shutdown, which is an unclean power cut of the Pi.
- Settle: before capture, power a BQ25756EVM off, hang it on a 3.3 V bus with 1.8 k pull-ups, measure SDA / SCL high level and leakage, or get TI's statement. Cheap insurance in the schematic regardless: a footprint for a bus switch / isolator in the BQ25756 branch only (e.g. the removed PCA9306 with a 0 ohm bypass pair), enabled from REGN or VAC-good, so the rest of bus A never sees the charger when it is dead.

### M1. Pi I2C low level at the BQ25756 has no margin once harness ground offset is counted.
- Evidence: BQ25756 SCL / SDA VIL 0.4 V max (`bq25756.md` line 295, p.13). RP1 VOL 0.4 V max (`rpi5.md` line 111). Ground offset Pi to board at 5 A: 6 GND circuits, each 22 AWG 100 mm at 60 C (6.1 mohm) + 35 mohm contacts = 41.1 mohm, /6 = 6.85 mohm, + 2 mohm board copper = 44 mV [my calc, same model as `pi_rail.md` 3a]. Pi GND sits above board GND, so the charger can see 0.444 V for a Pi "low".
- Why: corner case, but a VIL violation on the charger's bus gives intermittent NAKs or misread registers under Pi load, the worst time.
- Settle: datasheet VOL of RP1 at 1.83 mA (the 0.4 V is at rated drive), or measure on the bench at 5 A; else lower the charger branch's ground offset (buffer from H1 solves this too).

### M2. A starlink IS fault overdrives ADS1115 AIN2 and can corrupt the wing-NTC readings that gate dock charging.
- Evidence: IIS(FAULT) 4.4 to 10 mA, IIS(SAT) up to 15 mA (`btg7016a-1epw.md` 5, p.69, p.71). With RSENSE 1.00 k and RIS_PROT 4.7 k into the BAT54 clamp to PI_3V3: IS node 8.9 V at 10 mA, 13 V (VS-limited) at 15 mA; clamp current 1.1 to 2.0 mA [my calc]. AIN2 sits at 3.3 V + VF(BAT54, 0.32 to 0.40 V at 1 to 10 mA, `bat54ht1g.md` p.2), above the ADS1115 VDD + 0.3 V absolute row (`ads1115.md` section 3, p.4). TI: "Overdriving an input on the ADS1115 can affect conversions taking place on other inputs" (`ads1115.md` line 91, p.13). AIN0 / AIN1 are the wing NTCs (`B04_ports.yaml` lines 142, 162).
- Why: the device survives (current under 10 mA, p.4), but while the dish switch sits latched with IN high, every NTC conversion is suspect, and dock charging is gated on them.
- Settle: firmware rule (IN low and DEN low on any IS reading above 3.0 V before the next NTC read) written into ARCHITECTURE "what the Pi software must do"; or a lower-VF clamp / smaller RSENSE so the fault level stays under 3.6 V. Bench: IS fault with an NTC conversion running.

### M3. J1001 has no protection against a mis-pinned harness, and a left-right mirror puts +5 V on GPIO17 and on the Pi's 3.3 V rail.
- Evidence: footprint numbering checked: KiCad pins 1..10 on the peg row (y = 0, pegs at y = -4.32), 11..20 behind, pin 2 at +3 mm; Molex SD-43045-001 p.1 4- and 6-circuit layouts: circuit 1 bottom right, circuit 2 to its left on the peg row, last circuit top left. They agree. Mapping (B10 nets, `ARCHITECTURE_V7.md` table): +5 V on 10 / 20, GND on 9 / 19. Mirror k <-> 11-k: 10 -> 1 (P1_CHG_EN, GPIO17), 20 -> 11 (PI_3V3). At the Pi end, 5 V pins 2 / 4 sit one pitch from pin 1 (3V3) and pin 3 (SDA) (`rpi5.md` concern 9). `gpio_map.py` checks GPIO lines only, never where +5 V and GND land at the Pi.
- Why: a hand-crimped 2 x 20 Pi-end housing with 17 wires; one cavity error destroys the Pi (`rpi5.md` line 108, "aren't 5 V tolerant").
- Settle: a harness drawing with cavity maps for both ends, plus a written bring-up step: continuity-test the harness against the drawing and power the board into the harness with no Pi (measure 5.1 V only on Pi pins 2 / 4, 0 V on every GPIO pin) before the first mate. Optionally extend `gpio_map.py` to check the power circuits against the rpi5.md pin table.

### M4. The Pi 5 V margins (18 mV each side) do not include load-step undershoot or the ideal diode's behaviour on a fast load step.
- Evidence: `pi_rail.md` 3a pick: 4.880 V worst at 5 A, 5.232 V at no load; ripple included, load step "not on file" (line 141). LM74700 regulates the BSC014N04LS at 20 mV, so at light load the gate sits near threshold; a step must be met by the charge pump (about 250 uA at 5.1 V, `pi_rail.md` section 9) before RDS falls; meanwhile the drop rises toward the body diode. Carried from 2026-12-04_final_readiness M1; not closed.
- Why: a 2 to 3 A Pi step at a hot, low-bank corner can trip the Pi's under-voltage flag (throttle, log), at worst a brown-out reset.
- Settle: bench on board 1: Pi pins at 0 A, 5 A and a 0.5 to 4 A step (scope at the Pi header, not at TP1002), with ANODE-CATHODE captured. Keep the option of a TPS56837 set-point resistor change (R1020) in the bring-up plan.

### M5. Nothing ends a Pi-side overload between 5 A and 9.8 A: two harness circuits at up to 163 % and L1001 over its 125 C maximum, indefinitely (owner exception).
- Evidence: `B10_pi.yaml` J1001 note (4.9 A per +5 V circuit at the 9.8 A valley limit, "R18 fails J1001"); `thermal.md` line 48 (L1001 134 C against 125 C, "OVER MAXIMUM"); no fuse or eFuse on +5V_PI since the TPS25947 was dropped (`pi_rail.md` section 10).
- Why: a resistive fault (damaged USB cable, half-shorted NVMe, wet harness) heats the harness and inductor in a sealed box with no trip and no alarm; the firmware sees nothing (no current sense on +5V_PI).
- Settle: owner decision stays, but say so on the owner page: the cost of closing it is one PTC / fuse at J1001 or reading the bank current delta (INA228) in firmware with a Pi-rail ceiling. Bench short test at 7 A for 10 min.

### M6. Near an empty bank the Pi can power-cycle on the hardware cut, and each cycle is an unclean power loss.
- Evidence: cut 10.44 V typ (9.36 to 10.83 V), restart 11.85 V typ (`pi_uv_cut.md` section 2; recomputed: 11.846 / 10.440 V). A Pi 5 boots on power application (`raspberry_pi_5_power.md` 4 item 3). Pack rest voltage against state of charge: NOT ON FILE (`pi_uv_cut.md` section 1). An LFP bank that sagged to 10.4 V under load can rest above 11.85 V once the load goes.
- Why: boot, sag, cut, rest, boot: SD / NVMe corruption risk exactly when the firmware's own 11.0 V halt failed (e.g. H1 at night).
- Settle: discharge one real pack at the Pi + dish load to the cut and log the rebound; firmware must refuse loads and halt (with an alarm) when it boots under 12.0 V. No hardware change unless the bench shows cycling.

### M7. NX138BK gates on 4.7 k pull-downs (BTN_LED, CHG_VABS) can conduct while the Pi boots if the pad default is pull-up.
- Evidence: R1703 and R113 4.7 k; with the RP1 pull-up minimum 37 k from 3.465 V the gate sits at 0.39 V (`B17_ui.yaml` line 45, `B01_charger.yaml` line 85); NX138BK threshold about 0.33 V at 85 C (`nx138bk.md` p.9 Fig. 12, as cited there). RP1 pad pull reset is "varies" per pin (RP1 peripherals p.34, p.35, PUE / PDE); per-pin defaults NOT ON FILE (`rpi5.md` line 112).
- Why: CHG_VABS partly on moves the charger hold voltage toward 14.2 V during every Pi boot (a few tens of seconds, at 85 C); the LED glows (cosmetic).
- Settle: 2.2 k pull-downs on these two gates (0.19 V), or read the Pi 5 default pull for GPIO13 / GPIO24 on a Pi with `pinctrl get` before Linux claims them (bootloader state).

### M8. The button LED is unspecified and the button must be a momentary NO part: R1701 / R1702 are TBD.
- Evidence: `B17_ui.yaml` lines 24 to 30, 40, 41: E-Switch PV0, LED voltage, current and contact form NOT ON FILE.
- Why: the BOM cannot be closed; a latching variant holds J2 closed (hard shutdown); an LED variant above 3.3 V never lights.
- Settle: pick the exact PV0 part number (momentary, LED voltage at or under 3 V), file its datasheet, compute R1701.

### M9. The Pi has no independent way back on (owner exception, D-030 / V6d): a halt without a valid RTC alarm is dark until a site visit or a deep discharge.
- Evidence: `B10_pi.yaml` lines 104 to 107; `raspberry_pi_5_power.md` 5 and concern 1. The only automatic path back is the bank falling under the 10.44 V cut and recovering (M6).
- Why: one firmware bug or a missed alarm write takes the station off the air for days; the brief's "must work first time" is a field statement too.
- Settle: owner decision stands; record that it is a single point of failure, and require `kernel_watchdog_timeout`, `BOOT_WATCHDOG_TIMEOUT`, alarm read-back before every halt, and a bench test that halts with no alarm set to prove the recovery procedure.

### L1. `gpio_map.md` on disk is stale: it lists "19 +5V_PI" and omits 9 GND / 10 +5V_PI. Re-running `gpio_map.py` (scratch copy) gives "9 GND, 10 +5V_PI, 19 GND, 20 +5V_PI"; the stored file was not regenerated after D-038. Also the B10 J1001 note's "Table (V6c, D-030)" still reads "9 and 10 +5 V", and the netlist note on +5V_PI (line 144 of B10) is correct. A harness builder reading the wrong file wires +5 V to the wrong circuit. Settle: regenerate, and trim the history tables from the J1001 note.
### L2. USBLC6-2SC6 VBUS pin is on the switched AM_VBUS: with the port off, D+ / D- clamp about one diode drop above 0 V and back-feed AM_VBUS (bled by R1404). Harmless with nothing attached; note it for bring-up.
### L3. BTG7016A VS absolute maximum 28 V against the 26.0 V bus clamp (93 %), carried; and short-circuit protection only specified to VBAT(SC) 24 V (`btg7016a-1epw.md` concerns 2, 3).
### L4. J2 ESD footprints D1701 / D1704 not fitted; the button wires reach the Pi PMIC unprotected. The PESD5V0S1BL stands off 5 V and leaks 100 nA max; a J2 pad on any rail at or under 5 V will not see it. Measure J2 on day one and fit them.
### L5. Every Pi reboot (watchdog, update) drops IN and therefore the dish, and the dish needs a fresh CLS burst (`starlink_hss.md` 5); tCLS is 100 ms max (p.35) under Linux timing. Firmware item; bench the restart from a cold service.
### L6. BTN_LED (GPIO13) and SL_SW_EN (GPIO12) share RP1's single bank-0 PWM block (RP1 peripherals text line 2400); channels are independent, but the firmware must not reconfigure the block period for the LED while a CLS burst runs.

## What I verified and found correct
- Every pin of U1001 TPS56837 (10), U1002 LM74700 DBV (6, EN tied to ANODE, VCAP cap to ANODE, FET source on ANODE, drain on +5V_PI), U1201 BTG7016A (15; IDL and NC open allowed by p.7, p.8), U1401 TPS2553 DBV (6), U465 ADS1115 (10), D1401 USBLC6-2SC6 (6), Q1701 NX138BK (3), against the pin tables in the datasheet notes.
- BTG7016A network against Figure 54 p.77 (rendered): CVSGND from VS to the device-GND node, RGND to ground, RI2t / ROCT to the device GND node, RSENSE at IS to module ground, RIS_PROT then CSENSE / clamp at the ADC node.
- J1001 pin map against the rpi5.md 40-pin table: GPIO17 pin 11, GPIO2 pin 3, GPIO3 pin 5, GPIO27 pin 13, GPIO12 pin 32, GPIO24 pin 18, GPIO23 pin 16, GPIO13 pin 33, GPIO22 pin 15; 5 V pins 2 / 4; eight GND pins available for six circuits.
- KiCad 43045-2000 footprint numbering against Molex SD-43045-001 p.1 (circuit 1 on the peg row, circuit 2 beside it, k + 10 behind k).
- Buck set point: 0.6 x (1 + 75.959 k / 10 k) = 5.158 V nominal, 5.080 to 5.235 V on VFB alone. UV cut: start 11.846 V, stop 10.440 V typ, recomputed from TI Eq. 2 to 4 with R1023 97.6 k / R1007 10.7 k.
- Harness worst drop 5 V side 102.8 mV, GND side 34.3 mV at 5 A (same model as pi_rail 3a, total 191 mV with copper, link and FET).
- I2C addresses 0x10 / 0x40 / 0x48 / 0x6B distinct (from the notes' tables). RP1 pads reset with output disabled (OD = 1, RP1 peripherals p.34), so no Pi line can drive a load before software; every Pi-driven enable has a board pull-down that holds off against the 37 k pull-up bound.
- No board net back-drives a Pi pad with the Pi in STANDBY: every source on the harness signal lines is a pull-down, a gate, an open-drain pin, or a sub-25 uA input current (BTG7016A IN latch, 0.12 V on R1211).

## What I could not verify
- BQ25756 SDA / SCL behaviour unpowered (H1). RP1 VOL at 1.83 mA (M1). Pi 5 per-pin default pulls and anything the bootloader does to GPIO12 / 13 / 17 / 22 / 23 / 24 / 27.
- Pi 5 input capacitance, boot surge, load-step size; J2 pad voltages; RP1 pad injection limit.
- Dish input capacitance and start-up surge (B3), and therefore whether CLS start and the 30.1 k OCT survive a real dish.
- BTG7016A overcurrent response time; thermal path of the EP (VS) vias into a VBAT_SYS plane (layout).
- AudioMoth peak current against the 448 mA minimum limit; PV0 LED data.

## Checks of the checkers
- `gpio_map.py` re-run on a scratch copy: PASS, but output differs from the stored `gpio_map.md` (L1).
- Seeded R1211 4.7 k -> 47 k: caught ("SL_SW_EN: 4.40 V ... over the off level 0.8 V"). Seeded J1001.7 header pin 32 -> 31: caught ("header pin 31 is GP6"). The checker does not test where +5 V, GND or PI_3V3 land on the Pi (M3): a +5 V circuit moved onto a GPIO cavity would pass.
- `pi_uv_cut.py` re-run on a scratch copy: output identical to the stored file; numbers agree with my hand recompute.

## Scores
- Electrical correctness: 7/10. Pinouts and values hold; the night-time I2C state of the charger is unknown and the Pi rail margins are thin.
- Protection and safety: 6/10. Default-off design is sound; Pi-side overload has no trip; IS fault spills into the NTC ADC.
- Thermal: 7/10. Normal loads fine; L1001 over maximum in the unprotected overload band.
- Manufacturability: 7/10. Footprints checked; hand-built 17-wire harness with soldered J2 wires is the weak point.
- Testability and bring-up: 7/10. Test pads on every EN and rail; no harness-before-Pi procedure written.
- Documentation and traceability: 6/10. Stale gpio_map.md and history tables that contradict the current J1001 map.
- Schedule realism: 5/10. H1 needs a bench answer or a footprint before capture; several items need board 1.
