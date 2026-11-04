# Dome P1: backup power path (if the custom board isn't ready)

This is the plan if the custom board (dome_a_board) isn't built and tested by about 18 Nov. Everything here is bought and goes into the space the custom board would use.

## Room inside A

The custom board's slot is the space you have to work with:
- **Footprint:** 94 x 66 mm on the aluminium plate, plus a 20 mm plug room in front of it.
- **Height:** 21.7 mm from the plate top to the bottom of A's battery. That leaves 18.7 mm if you keep the 3 mm spacers.

Anything taller than about 18 mm has to live outside the box.

## Charge controllers that work with this battery (4S LiFePO4, 12.8 V)

| Choice | Size (mm) | Fits inside A? | Charge | Input limit | Extras | Price / where | Notes |
|---|---|---|---|---|---|---|---|
| **1. Genasun / Sunforge GV-5-MOD-LFP** (bare board) | **83.2 x 47.8 x 12.2**, 28 g | **Yes**, in the board slot, about 6 mm under the battery | 5 A, 14.2 V CV for 4S LiFePO4 (pin selects 3S or 4S) | 0 to 27 V; panel Voc 22 V max | 5 A load output with low-voltage cut-off (off at 11.0 V, back on at 12.0 V); no thermistor needed; 85 °C rated, full power up to 50 °C | about $104 (Sunforge price list). Digi-Key lists GV-5-MOD variants | **Best choice.** Connects through a 24-pin 0.1" shrouded header, so you need a 2x12 ribbon or crimp housing. The datasheet says "bulk, multiples of 50" for OEM orders, so confirm a single unit when you order |
| 2. Genasun GV-5-Li-14.2V (cased) | 110 x 56 x 25 to 29, 80 g | **No**: too tall to go under the battery. Mount it outside (on the table, or zip-tied behind the dish) | same as 1 | same as 1 | same load output; screw terminals | about $85 to $110, solar retailers | Same electronics in a case. Use it if the bare board isn't available fast |
| 3. CN3722-based module (generic) | about 50 x 30 x 12 | Yes, easily | chip can do 5 A; most boards are sold as 2 to 3 A | 28 V max | no load cut-off; output voltage set by a trimmer or resistor | $5 to $15, Amazon (2 days) or AliExpress (1 to 3 weeks) | Cheapest. Quality varies. **Set and meter the output to 14.4 V before connecting any battery**, and only buy ones listed as 4S LiFePO4 capable |
| Does not fit: Victron SmartSolar 75/10 | 100 x 113 x 40, 0.5 kg | No | 10 A | 75 V | Bluetooth app | about $90 | Very robust and a good table-top option, but outside the box only |

Not suitable: the small solar managers from DFRobot, Waveshare and Adafruit (bq24074 and similar). They charge a single Li-ion cell, not a 12.8 V pack.

## Backup wiring (choice 1)

```
bench supply 20 V, 3 A limit
  -> PV gland -> GV-5-MOD  PV in
GV-5-MOD  BATT
  -> bus (lever connectors or a 4-way blade block)
       -> 15 A fuse -> A's battery
       -> 2 x 10 A fuses -> Powerpole sockets -> side packs
GV-5-MOD  LOAD (5 A, cuts off at 11.0 V)
  -> 5 A fuse -> Witty Pi 5 screw terminal (takes 6 to 30 V) -> Pi 5
Starlink Mini
  -> its own USB-C 100 W supply on mains power (indoors)
```

- **Witty Pi 5:** its screw terminal takes 6 to 30 V DC (UUGear), so no 5 V converter is needed.
- **Starlink Mini:** sellers quote 12 to 48 V DC input, but there is no official Starlink figure, and users report trouble near 12 V. A 12.8 V battery is marginal, which is why the custom board has a 15 V converter. On stage, run the Mini from its own mains supply.
- **What you lose against the custom board:** the board's battery monitoring and its Starlink on/off switching. To show live battery volts and amps on screen, add a Qwiic INA260 or INA228 breakout on the Pi's I2C (Adafruit, about $10, 2 days). The environment sensor plugs straight into the Pi's Qwiic port.
- **Mounting:** the GV-5-MOD's hole pattern is not in its datasheet (UNVERIFIED). Put a 1 mm insulating sheet on the aluminium plate and hold the module with VHB, or on nylon standoffs once you have it in hand. It fits inside the custom board's reserved space. That's a size comparison only; the module is not modelled in CAD.

## The one rule that matters: bench supply voltage

| Charger | Set the bench supply to | Why |
|---|---|---|
| Custom board (LT8491) | 30 to 36 V, 2 to 3 A limit (PCB team) | its design range is 18 V and up; it starts charging above 10 V |
| GV-5-MOD backup | **18 to 20 V**, 3 A limit | absolute maximum 27 V; 30 V destroys it |

Put a label on the supply showing which board is fitted. The real SPARROW panels in series (Voc up to 46 V) must never go into the GV-5-MOD. Use one panel with Voc of 22 V or less.

## Order now (cheap insurance)

| Item | Qty |
|---|---|
| GV-5-MOD-LFP | 1 |
| 2x12 0.1" IDC ribbon or crimp housing for its header | 1 |
| CN3722 4S LiFePO4 module (second backup) | 1 |
| 5 A blade fuse + inline holder (load line) | 1 |
| Wago 221 lever connectors (bus) | 5 |
| Adafruit INA260 (optional, battery readout) | 1 |

Total is about $140 to $170.

## Sources

- GV-5-MOD datasheet (2018): dimensions, 27 V maximum input, 22 V panel Voc, 5 A, load cut-off, connector.
- Sunforge price list ($104).
- GV-5 datasheet and retailer listings (cased size).
- CN3722 listings (Tokopedia, makerbazar) and the CN3722 datasheet.
- Victron 75/10 listings (100 x 113 x 40 mm).
- UUGear Witty Pi 5 product page (6 to 30 V input).
- Starlink Mini DC input: accessory sellers only (Trio Flat Mount, Outcamp, Reddit reports). No official figure found.
