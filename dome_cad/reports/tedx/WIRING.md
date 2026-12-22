# TEDx wiring: routed in CAD

28 wires routed through the free space of the real shells and component envelopes (2 mm grid). 0 with no path, 2 longer than the lead the part comes with.
Cut length = routed length + 10 % + 25 mm for the two stripped ends, rounded up to 10 mm. Terminal positions are from datasheet envelopes (a few mm).

Each route was then checked every 0.5 mm against the exact STEP solids and every other component: 1 wires touch something.

| # | Where | Wire | From | To | Gauge | Colour | Routed mm | Cut mm | Supplied lead mm | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | A | +BUS link | front + WAGO | rear + WAGO | 14 | red | 45 | 80 |  |  |
| 2 | A | -BUS link | front - WAGO | rear - WAGO | 14 | black | 46 | 80 |  |  |
| 3 | A | F1 to +BUS | F1 holder lead (top end) | front + WAGO | 16 | red | 55 | - | 90 |  |
| 4 | A | F2 to +BUS | F2 holder lead (top end) | front + WAGO | 16 | red | 88 | - | 90 | **lead too short: extend with a butt splice**  |
| 5 | A | F5 to +BUS | F5 holder lead (bottom end) | front + WAGO | 16 | red | 56 | - | 90 |  |
| 6 | A | F6 to +BUS | F6 holder lead (top end) | front + WAGO | 16 | red | 61 | - | 90 |  |
| 7 | A | pack R + to F1 | pack R red lead | F1 holder lead (bottom end), butt splice | 18 | red | 16 | - | 152 |  |
| 8 | A | pack L + to F2 | pack L red lead | F2 holder lead (bottom end), butt splice | 18 | red | 16 | - | 152 |  |
| 9 | A | pack R - to -BUS | pack R black lead | front - WAGO | 18 | black | 31 | - | 152 |  |
| 10 | A | pack L - to -BUS | pack L black lead | front - WAGO | 18 | black | 67 | - | 152 |  |
| 11 | A | F5 to relay COM | F5 holder lead (top end) + 18 AWG pigtail | relay 1 COM | 18 | red | 112 | 150 |  | holder lead is 90 mm: butt-splice an 18 AWG pigtail, pre-bent into the relay terminal |
| 12 | A | relay NC to Starlink + | relay 1 NC | Starlink cable + (butt splice) | 18 | red | 87 | 130 |  |  |
| 13 | A | Starlink - to -BUS | Starlink cable - | front - WAGO | 18 | black | 43 | 80 |  | the cable's own wire if it reaches, else splice 16 AWG |
| 14 | A | F6 to Witty VIN + | F6 holder lead (bottom end) | Witty Pi VIN + | 16 | red | 77 | - | 90 | **lead too short: extend with a butt splice**  |
| 15 | A | Witty VIN - to -BUS | Witty Pi VIN - | rear - WAGO | 16 | black | 54 | 90 |  |  |
| 16 | A | ear R + to +BUS | right ear Powerpole red | rear + WAGO | 14 | red | 133 | 180 |  |  |
| 17 | A | ear R - to -BUS | right ear Powerpole black | rear - WAGO | 14 | black | 136 | 180 |  |  |
| 18 | A | ear L + to +BUS | left ear Powerpole red | rear + WAGO | 14 | red | 121 | 160 |  |  |
| 19 | A | ear L - to -BUS | left ear Powerpole black | rear - WAGO | 14 | black | 121 | 160 |  |  |
| 20 | A | relay 5 V jumper | relay header relay 5 V | Witty Pi header | 26 | red | 61 | 100 |  |  |
| 21 | A | relay GND jumper | relay header relay GND | Witty Pi header | 26 | black | 65 | 100 |  |  |
| 22 | A | relay IN1 (GPIO 8) jumper | relay header relay IN1 (GPIO 8) | Witty Pi header | 26 | yellow | 73 | 110 |  |  |
| 23 | A | BME688 STEMMA cable | BME688 STEMMA QT | Witty Pi header pins 1 / 3 / 5 / 9 | 26 | blue | 70 | 110 |  | 4-wire cable |
| 24 | A | button pair | power button lugs (solder) | Witty Pi SWITCH + GND pads | 24 | white | 38 | 70 |  | 2 wires |
| 25 | A | USB cable | USB-C panel socket (0.3 m cable) | USB-A plug in the Pi (through the USB-C female to USB-A male cable) | cable | grey | 183 | - | 450 | OD 4.8; spare length coils in the bottom strip |
| 26 | wing | wing Powerpole + to F3 / F4 | wing Powerpole red (14 AWG pigtail) | F3 / F4 holder lead, butt splice | 14 | red | 20 | 50 |  |  |
| 27 | wing | F3 / F4 to pack + | F3 / F4 holder's other lead | wing pack red lead, butt splice | 18 | red | 81 | - | 152 |  |
| 28 | wing | wing Powerpole - to pack - | wing Powerpole black (14 AWG pigtail) | wing pack black lead, butt splice | 14 | black | 25 | 60 |  |  |
