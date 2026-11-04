# Dome A board: bring-up, demo and failsafe plan

Date: 2026-11-03. Applies to the board as of commit 6a49f97.
Test point names are in `design/blocks/*.yaml`. All test points are bare pads on the bottom side.

## 0. What you need

- Two bench supplies with current limit, 0-60 V / 0-5 A. Supply A plays "battery"; supply B plays "solar panel".
- One real BatterySpace 266 pack with its 15 A inline fuse, plus a 10k B3380 NTC on a JST GH 2-pin lead.
- DMM, a clamp meter or a series ammeter (10 A range), thermocouple or IR thermometer.
- Electronic load: 15 V, 5 A. Or a 3 Ω 100 W resistor, which draws 75 W at 15 V; use it briefly.
- A 3.3 V USB-to-I2C adapter: Adafruit FT232H, CP2112, ADI DC1613A, or a spare Raspberry Pi with jumper leads.
- ST-Link V3 + Tag-Connect TC2030-NL cable. Only needed once firmware exists.
- Harnesses from INTERFACE_SHEET.md §3.

## 1. Before any power

1. Inspect the board under a magnifier: U301 (QFN-64), U401, U501, and the polarity of every diode and electrolytic.
2. Check the parts this audit changed:
   - R102/R103 read 10 Ω, not 1 Ω;
   - C329 is 10 µF;
   - U502 is marked as the LM5169P(-Q1).
3. Resistance to GND, unpowered. Expect more than 1 kΩ on each of these; anything near 0 Ω means a short, so stop:
   - VBUS (TP102);
   - VBAT (TP101);
   - PV_POS (TP301);
   - +3V3 (TP501);
   - SL_OUT (TP402);
   - WPOUT (J401 pin 3).
4. Plug the NTC into J302. Without it the charger will not charge. For bench-only tests you can fit R345 (10k, DNP) instead; never ship it fitted.

## 2. Battery side, rail by rail

Supply A goes to J101 pins 4/8 (+) and 3/7 (-), with the current limit at **100 mA**.

| Step | Do | Expect | If not |
|---|---|---|---|
| 2.1 | Set 12.0 V | Supply current about 1-2 mA. VBAT ≈ VBUS ≈ 12.0 V (TP101/TP102). +3V3 = 3.30 V (TP501). V5SUP ≈ 5.0 V (TP107). SUP_OK (TP104) = 0 V. Starlink and Witty Pi outputs at 0 V | Over 20 mA means a short: switch off. No +3V3: check U502 and D501 |
| 2.2 | Raise slowly to 13.6 V | About 1 s after VBUS passes about 13.06 V (12.60-13.62 V), SUP_OK goes to 5 V. Witty out (TP201 or J401 pin 3) ≈ 13.6 V. SL_VOUT (TP401) = 15.0 V (14.54-15.56 V). Current about 20-40 mA, no load | Note the exact turn-on voltage (AUDIT_REPORT M5) |
| 2.3 | Lower slowly to 11.3 V | Below about 11.57 V (11.19-11.96 V), both outputs switch off within about 1 s | Note the cut-off voltage |
| 2.4 | Reverse polarity: swap the leads at 13 V, 100 mA limit | Supply current near 0. Nothing gets warm. Swap back: 2.1 still passes | Board damage. Stop |
| 2.5 | Repeat 2.1 and 2.4 on the B-bus pins (1/5 +, 2/6 -) | Same | |

## 3. Solar side, before programming

Keep supply A at 13.2 V. Supply B goes to J301 (pin 1 +, pin 2 -), 20 V, limit **0.5 A**.

| Step | Do | Expect |
|---|---|---|
| 3.1 | Turn on supply B | PV_POS (TP301) = 20 V. U301 wakes at 7.55 V: INTVCC (TP304) about 6.3 V, LDO33 (TP305) 3.3 V. **No charging yet** (a factory-new LT8491 does not auto-start). That is expected |
| 3.2 | Reverse PV: swap supply B leads, 20 V | Current near 0, nothing warm |
| 3.3 | Turn supply A off, leave supply B at 20 V (PV-only cold start) | +3V3 stays up through D501. U301 stays awake. VBUS stays near 0 V until the charger is programmed |

## 4. Program the LT8491 (one time per board; required)

The LT8491 can only be reached through the board's private I2C bus. The MCU normally owns that bus, and there is no firmware yet, so program it from the bench:

1. Supply B on J301 at 20-36 V, limit 0.5 A (U301 needs VIN above 7.55 V). Supply A at 13.2 V on J101.
2. Hold the MCU in reset: tie TP507 (NRST) to TP504 (GND). The LT8491 buffer enable then floats high, so the bus is connected (R513 is DNP).
3. Connect the 3.3 V I2C adapter to TP505 (SDA), TP506 (SCL) and TP504 (GND), at 100 kHz or less. The adapter must support clock stretching.
4. Check `i2cdetect` shows 0x10 (LT8491), 0x40 and 0x41 (INA226 #1 and #2).
5. Write the register table in `docs/calcs/mppt.md` §9 (CFG_TERMINATE is now 0x30), and read every register back.
6. Copy to EEPROM: write 0x21 = 0xCC, then 0x20 = 0x30. Wait 200 ms and poll 0x20 until it reports done with WRITE_SUCCESS = 1. Then write 0x21 = 0x00.
7. Restart the chip: write 0x24 = 0x99. Within seconds the STATUS LED / MPPT_STATUS should start pulsing, and the charger starts on its own after every power-up from now on.
8. R322 is 8 mΩ, so CFG_RSENSE2 (0x2C) = 0x0320. It is already in the table. If R322 is ever changed, change 0x2C to match (mΩ × 100).

Demo-only shortcut: write 0x23 = 0x01. This starts charging until the next power cycle, but the factory limits (50 °C, no float) apply. Use the full table instead.

## 5. Charging test (real pack, not a bench supply)

A bench supply cannot absorb charge current, so use the real pack here.

1. Connect the pack, through its 15 A fuse, to J101 pins 4/8 and 3/7, with the NTC taped to it. Supply A is off.
2. Supply B on J301: 36 V with a 2 A current limit, then 3 A.
3. Expect:
   - About 4.9 A (2 A limit) or about 7.3 A (3 A limit) into the pack (clamp meter on the pack lead).
   - VBUS rises toward 14.4 V and then holds there.
   - Once the current falls below about 0.8 A (C/10), the charger moves to the 13.5 V float stage.
4. After 15 minutes at full current, take temperatures on Q302, L301, Q303 and R322. Expect less than 40 K above room temperature.
5. NTC check: unplug J302. Charging should stop. Plug it back in and charging resumes.
6. If the charger only sweeps without settling (CC-limited supplies are not documented by ADI, UNVERIFIED), raise the current limit to 3-4 A or use a real panel.

## 6. Output tests

| Step | Do | Expect |
|---|---|---|
| 6.1 | Electronic load on J401 pins 1,4 / 2,5 at 15 V: 2 A, then 4 A for 10 minutes. Bus from the pack, or from supply A at 12.8 V with a 10 A limit | SL_VOUT 15.0 V ±0.5 V. Q401 and L401 under 40 K rise at room temperature |
| 6.2 | Bus at 11.0-12.0 V, load 4 A | Still regulates 15 V. Supply current about 5.3 A at 12 V |
| 6.3 | Real Starlink Mini on its cable | Boots and connects. Note the peak current (expected under 4.5 A at 15 V) |
| 6.4 | Witty Pi 5 + Pi 5 on J401 pin 3 / 6 | Pi boots. Witty Pi reads VIN about 13 V (`wittypi` utility) |
| 6.5 | Docking: pack 2 at a similar voltage (within 0.5 V) onto the B-bus with loads off | Clamp meter on the B lead: under 6 A, settling in seconds |

## 7. Software and configuration

**Pi `config.txt`:**
- `dtparam=uart0=on`: UART0 on GPIO 14/15, for VE.Direct once firmware exists.
- Leave SPI0 off. GPIO 8 is SPI0 CE0, and the board uses it for Starlink control.
- `usb_max_current_enable=1` only if the Pi reports a 3 A supply and USB devices brown out. The Witty Pi 5 is a "Mode 1 Power HAT+" and should report 5 A (manual, UNVERIFIED in practice).

**I2C check on the Pi:** `i2cdetect -y 1` should show:
- 0x51 (Witty Pi);
- 0x70 (SHTC3);
- 0x77 (BME688);
- 0x2A (board MCU), but only once firmware exists.

**Sensor read:** SPARROW auto-detects the BME688 at 0x77 and the SHTC3 at 0x70. For a quick test, use the Pimoroni `bme680` Python package or `sensirion-i2c-shtc3`.

**Starlink control:**
- With **no MCU firmware** (today): Starlink is ON whenever the bus is healthy. The Pi cannot switch it.
- With firmware: the Pi drives GPIO 8 LOW for ON and HIGH for OFF (active low, SPARROW convention), and toggles GPIO 17 as a heartbeat. Without a heartbeat, the MCU forces Starlink ON (fail-safe).
- Example: `pinctrl set 8 op dl` (Starlink on) and `pinctrl set 8 op dh` (off).
- SPARROW `starlink_sleep_schedule.py`: change the 20.0 V threshold to about 12.6 V (12 V system).

**Witty Pi 5 settings** (use the `wittypi` utility or SPARROW's setup):
- power source priority = VIN;
- `LOW_VOLTAGE` = 12.0 V and `RECOVERY_VOLTAGE` = 12.8 V;
- watchdog on;
- default-on with delay 0 (SPARROW writes this);
- over-temperature shutdown about 75 °C.
- Demo schedule: always on (no schedule script).

**First MCU flash** (when firmware exists): use SWD through J503 with the board out of the box. Do not do the first flash from the Pi. A blank STM32G0 boots into its ROM bootloader; set the option bytes (nBOOT_SEL) over SWD first. After that, the Pi can update the MCU over UART using GPIO 26 (BOOT0) and GPIO 4 (NRST).

## 8. TEDx stage: showing charging indoors

- **Use a bench supply on the PV input:** 30-36 V, current limit 2-3 A. It acts like a solar panel's knee, so the charger tracks it. It is well above the charger's 10 V start and below the 46 V design limit.
  - At 36 V and 3 A the station runs Starlink and the Pi and still puts about 58 W into the packs.
  - Bring a short VH-to-banana lead for J301, or use the MC4 pigtail with MC4-to-banana adapters.
- **Do not use a USB-C PD trigger at 20 V.** It works electrically, but the tracking algorithm can push a PD source into its overcurrent shutdown. The bench supply is safer.
- **Arm the loads:** with batteries alone the loads may not switch on (AUDIT_REPORT M5). Turn the bench supply on first. Once the bus passes about 13.4 V, the Pi and Starlink switch on and stay on until the bus falls below about 11.6 V.

## 9. Failsafe bypass harness (build this now, in parallel)

If the board is late or fails, this harness powers the Pi and Starlink safely with no custom electronics. Every part is off the shelf.

```
A pack + side packs (Powerpoles, existing fuses)
   └─ 15 A inline ATO fuse ─ master switch ─┬─ 5 A inline fuse ─────────────── Witty Pi 5 VIN (KF350, 6-30 V OK)
                                            └─ 7.5 A inline fuse ─ DC-DC boost 12 V -> 24 V, >= 100 W
                                                                  ─ 5.5 mm barrel (measure 2.1 vs 2.5) ─ Starlink Mini
```

- **Starlink:**
  - A 12-to-24 V boost (100 W or more) keeps the Mini above its 12 V minimum as the packs sag.
  - Simpler but less robust: a 12 V-input USB-C PD 100 W car charger plus Starlink's USB-C cable (needs 20 V / 5 A).
  - Simplest: connect the Mini straight to fully charged packs (13.2-13.4 V). It drops out if the bus sags below 12 V.
- **Pi:** the Witty Pi accepts the bus voltage directly, from 6 to 30 V.
- **Sensor:** plug the breakout's Qwiic cable straight into the Pi: 3.3 V on pin 1, SDA pin 3, SCL pin 5, GND pin 6.
- **Charging:** charge the packs beforehand with a LiFePO4 charger (BatterySpace sells a 3 A charger for this pack). For a live charging demo, use an off-the-shelf 12 V LiFePO4 MPPT controller (for example a Victron SmartSolar 75/15 set to LiFePO4) from the bench supply.
- **What is lost:** the low-voltage disconnect. Watch the voltage, or use the Witty Pi's low-voltage shutdown for the Pi. You also lose the board's telemetry.

## 10. Travel with three packs

- Each pack is 84 Wh, under 100 Wh. On most airlines, lithium-ion batteries of 100 Wh or less go in **carry-on only**, with no airline approval needed. Check your airline's own rules before flying; this audit did not verify them.
- Carry the BatterySpace UN38.3 test summary. The vendor states UN38.3 is passed; ask BatterySpace for the document.
- **Pull the 15 A inline fuse on A's pack and the B-bus blades for the flight.** The board and the Witty Pi then draw nothing, and no live terminal is exposed.
- Side packs travel detached. Cover their Powerpole faces (caps or tape) so they cannot short.
- The board itself adds nothing to the battery rules. Keep the PV pigtail and loose harnesses bagged so security can see what they are.
- Label each pack "12.8 V, 6.6 Ah, 84 Wh".
