# SHT40 (Sensirion) : block B15, humidity and temperature of the air inside the sealed enclosure

Sources (all fetched from sensirion.com, see URLs at the end):
- `refs/datasheets/sht4x.pdf`, "Datasheet - SHT4x", Version 7.3, June 2026, 25 pages (text: `refs/datasheets/txt/sht4x.txt`). Cited as (p.N).
- `refs/datasheets/sht4x_design_guide.pdf`, "Design Guide for Humidity and Temperature Sensors", Version 2, March 2024, 21 pages (text: `refs/datasheets/txt/sht4x_design_guide.txt`). Cited as (DG p.N).
- `refs/datasheets/sht4x_handling.pdf`, "Handling Instructions" for SHTxx humidity sensors, Version 9, June 2025, 12 pages (text: `refs/datasheets/txt/sht4x_handling.txt`). Cited as (HI p.N).

Every fact below carries its page. Nothing here is from memory. Lines marked **[calc]** are my arithmetic on datasheet and SPEC numbers. Pages 3, 15, 16 and 17 of the datasheet were rendered and read as images because the figures do not survive text extraction.

## 1. Package and ordering

- Package: open-cavity dual flat no-lead (DFN), 4 pins, humidity opening centred on the top face (p.15). Body 1.5 +/-0.1 mm x 1.5 +/-0.1 mm, height 0.54 +/-0.05 mm, pin pitch 0.8 mm, pin width 0.3 +/-0.05 mm, pin length 0.3 +/-0.1 mm, sensor opening about 0.6 mm diameter (p.15, Figure 15). With the membrane the height is 0.63 +/-0.1 mm (p.16, Figure 16).
- There IS a central die pad on the bottom (drawn 0.4 +/-0.1 mm x 1 +/-0.1 mm, p.15). "The die pad is not directly connected to any pin" (p.17). Sensirion does NOT recommend soldering it or putting exposed copper under it, "due to it acting as a heat sink which prevents the heater from functioning according to its specifications" (p.16). "There shall be no copper under the sensor other than at the pin pads" (p.16, Figure 17 caption).
- Bottom contacts are Ni/Pd/Au, side walls bare copper (p.15). Side faces may oxidise, so a solder fillet is not guaranteed (HI p.5).
- MSL 1; "process the sensors within one year after date of delivery" (p.15).
- Recommended land pattern, Figure 17 (p.16, read from the rendered page): four pads, each drawn 0.5 mm long x 0.3 mm wide, 0.8 mm pitch between the two pads on a side, 1.4 mm across the pattern with each pad reaching (0.2) mm past that line. "Details can vary and depend on used PCBs and solder processes." Check the KiCad footprint against this figure by eye; do not use a footprint that has a centre pad.

### Variants (nomenclature, p.21, Table 11)
Part number is SHT4`a`-`b`D`c``d`-R`e`:
- `a` accuracy class: 0 base, 1 intermediate, 5 best, 3 ISO17025 certified (p.21).
- `b` I2C address: **A = 0x44, B = 0x45, C = 0x46** (p.21).
- `c`: 1 = reserved, C = 3-point calibrated and certified (p.21).
- `d` package option: B = blank package, F = integrated polyimide membrane, P = removable protective cover (p.21).
- `e`: 2 = 2,500 pieces, 3 = 10,000 pieces (p.21).

### Orderable SHT40 parts (p.22, Table 12)
| Manufacturer part number | Sensirion orderable no. | I2C address | Option | Reel |
|---|---|---|---|---|
| SHT40-AD1B-R2 | 3.000.465 | 0x44 | blank | 2,500 |
| SHT40-AD1B-R3 | 3.000.353 | 0x44 | blank | 10,000 |
| SHT40-AD1F-R2 | 3.000.820 | 0x44 | polyimide membrane | 2,500 |
| SHT40-AD1P-R2 | 3.001.048 | 0x44 | removable protective cover | 2,500 |
| SHT40-BD1B-R2 | 3.000.492 | 0x45 | blank | 2,500 |
| SHT40-BD1F-R2 | 3.000.887 | 0x45 | (listed only as "base RH&T acc., 0x45"; the F suffix means membrane per p.21) | 2,500 |
| SHT40-BD1B-R3 | 3.000.610 | 0x45 | blank | 10,000 |
| SHT40-CD1B-R3 | 3.000.691 | 0x46 | blank | 10,000 only |

Other family members in the same table: SHT41-AD1B-R2/-R3, SHT41-AD1F-R2, SHT41-AD1P-R2, SHT43-ADCB-R2/-R3, SHT43-BDCB-R3 (0x45), SHT45-AD1B-R2/-R3, SHT45-AD1F-R2; all 0x44 except SHT43-BDCB (p.22). The address is fixed by the part number; there is no address pin (4 pins only, p.17).

Temperature grade: operating range -40 to 125 C (p.10, Table 6). Meets the SPEC's -40 to +85 C requirement.

**Recommended for Dome A: SHT40-AD1B (0x44) if the board is not conformal coated; SHT40-AD1P-R2 (0x44, protective cover) if it is coated.** Reason for 0x44: it is the address every option (B, F, P) is offered in. See CONCERNS 2 and 4.

## 2. Pin table (every pin, no gaps)
Pin numbers and names from the table in section 5.4 (p.17). Positions from Figure 18 (p.17, rendered): "transparent top view", pin 1 top-left next to the dot in the laser marking, pin 2 bottom-left, pin 3 bottom-right, pin 4 top-right.

| Pin | Name | Type | Datasheet function (short, p.N) | Datasheet requirement (cap / resistor / pull / "do not float" / NC rule) | Planned connection on Dome A |
|---|---|---|---|---|---|
| 1 | SDA | Digital I/O (open drain) | "Serial data, bidirectional" (p.17) | External pull-up to VDD. Typical circuit shows 10 kOhm (p.3, Figure 1). Minimum pull-up 390 Ohm at VDD >= 1.62 V (p.9). Abs max VDD + 0.3 V (p.10) | MCU I2C bus SDA (RP2350A). Bus pull-ups must go to the same always-on 3.3 V rail that powers this part |
| 2 | SCL | Digital input | "Serial clock, unidirectional input" (p.17) | External pull-up to VDD, 10 kOhm in the typical circuit (p.3). Sensor does not clock-stretch (p.11). Abs max VDD + 0.3 V (p.10) | MCU I2C bus SCL |
| 3 | VDD | Power | "Supply voltage" (p.17), 1.08 to 3.6 V (p.9) | 100 nF from VDD to GND in the typical circuit (p.3, Figure 1). Supply slew rate max 20 V/ms; faster "may lead to a reset" (p.9) | Always-on 3.3 V rail (B7) + 100 nF at the pin, through a thin trace |
| 4 | VSS | Ground | "Ground" (p.17) | none stated beyond the circuit | Ground, through a thin trace (not a pour; see section 9) |
| Die pad | (no name) | none | "The die pad is not directly connected to any pin" (p.17) | Do not solder; no copper under the sensor other than the pin pads (p.16) | **No pad, no copper, no vias under the body on any layer near the surface** |

## 3. Absolute maximum ratings (p.10, Table 6)
| Parameter | Rating |
|---|---|
| Max voltage on any pin | VSS - 0.3 V to VDD + 0.3 V |
| Operating temperature range | -40 C to 125 C |
| Storage temperature range | -40 C to 150 C |
| ESD HBM | 2 kV |
| ESD CDM | 500 V |
| Latch-up, JESD78 Class II, 125 C | 100 mA |

"Ratings are only tested each at a time" (p.10). Note there is no separate absolute maximum for VDD itself in this table; the only supply limit given is the 3.6 V operating maximum (p.9).

## 4. Recommended operating conditions
- Supply VDD: 1.08 V min, 3.3 V typ, 3.6 V max (p.9, Table 4).
- Power-up/down level VPOR: 0.6 V min, 1.08 V max (p.9).
- Best performance in the "recommended normal" range 5 to 60 C and 20 to 80 %RH (p.7). Long exposure outside it, "especially at high relative humidity, may temporarily offset the RH signal (e.g. +3 %RH after 60 h at >80 %RH)"; it recovers by itself after returning to the normal range; "prolonged exposure to extreme conditions may accelerate ageing" (p.7).
- Specified range: 0 to 100 %RH (p.4), -40 to +125 C (p.6). "Fully functional in a condensing environment" (p.1).

## 5. Key electrical values we design with
All from Table 4 (p.9) unless noted.

| Parameter | Min | Typ | Max | Note |
|---|---|---|---|---|
| Idle current, heater off, 25 C | | 0.08 uA | 1.0 uA | |
| Idle current, heater off, 125 C | | | 3.4 uA | No value given for 45 or 85 C |
| Power-up current | | 50 uA | | |
| Current while measuring | | 320 uA | 500 uA | |
| Average current, 1 measurement/s, high repeatability | | 2.2 uA | | |
| Average current, 1 measurement/s, medium | | 1.2 uA | | |
| Average current, 1 measurement/s, low | | 0.4 uA | | |
| Heater on, "200 mW" | | 60 mA | 100 mA | Heater powers are typical at VDD = 3.3 V (p.12, p.13) |
| Heater on, "110 mW" | | 33 mA | 55 mA | |
| Heater on, "20 mW" | | 6 mA | 10 mA | |
| VIL | 0 | | 0.3 x VDD | |
| VIH | 0.7 x VDD | | VDD | |
| VOL at VDD > 2.0 V, Rpullup > 390 Ohm | | | 0.4 V | |
| Pull-up resistor Rp, VDD >= 1.62 V | 390 Ohm | | | |
| Capacitive bus load, fast mode, Rp <= 820 Ohm | | | 400 pF | Cb < trise / (0.8473 x Rp), trise = 300 ns fast mode, 120 ns fast mode plus |

Timing (p.10, Table 5; max values at -40 C and 1.08 V):
- Power-up time: 0.3 ms typ, 1 ms max. Soft reset time: 1 ms max.
- Measurement duration: low repeatability 1.3 ms typ / 1.6 ms max; medium 3.7 / 4.5 ms; high 6.9 / 8.3 ms.
- Heater pulse: long 0.9 / 1 / 1.1 s; short 0.09 / 0.1 / 0.11 s; then it switches off automatically.

Accuracy of the SHT40 (base class):
- RH accuracy 1.8 %RH typ at 25 C; maximum given only as a curve, Figure 2 (p.4, p.5). Over 0 to 80 C the typical RH tolerance map is Figure 6, with bands labelled 1.8, 2 and 3 %RH (p.5).
- Temperature accuracy 0.2 C typ; maximum only as a curve, Figure 10 (p.6, p.7).
- RH repeatability 0.08 / 0.15 / 0.25 %RH (high / medium / low), resolution 0.01 %RH, hysteresis 0.8 %RH at 25 C, response time tau63 4 s, long-term drift < 0.2 %RH/year typ (p.4).
- Temperature repeatability 0.04 / 0.07 / 0.1 C, resolution 0.01 C, response time tau63 2 s, drift < 0.03 C/year typ (p.6).

## 6. Default state at power-up / with enable low or floating
- No enable pin. After VDD passes VPOR and the 1 ms max power-up time "the sensor is ready for I2C communication" and is in the idle state (p.3, p.10).
- Heater is off unless a heater command is sent; each heater command runs for at most 1 s and then the heater turns off by itself, "there is no dedicated command to turn off the heater" (p.13). So the heater cannot stay on with the MCU blank.
- Reset: soft reset command 0x94, I2C general call reset (0x06 to address 0x00), or power down "incl. pulling SCL and SDA low" (p.13).

## 7. I2C
- 7-bit address fixed by part number: **0x44 for SHT40-AD1B / -AD1F / -AD1P, 0x45 for SHT40-BD1B / -BD1F, 0x46 for SHT40-CD1B** (p.21, p.22).
- Standard, fast and fast mode plus supported (p.11). **No clock stretching** (p.11). If a read header arrives while it is still measuring or heating it returns NACK (p.11). Data can be read only once (p.11).
- Each 16-bit word is followed by a CRC-8: polynomial 0x31, init 0xFF, no reflection, final XOR 0x00, CRC(0xBEEF) = 0x92 (p.11, Table 7).
- Commands (p.12, Table 8): 0xFD measure high repeatability; 0xF6 medium; 0xE0 low; 0x89 read serial number; 0x94 soft reset; heater 200 mW 1 s = 0x39, 0.1 s = 0x32; 110 mW 1 s = 0x2F, 0.1 s = 0x24; 20 mW 1 s = 0x1E, 0.1 s = 0x15. Measurement responses are 6 bytes: T MSB, T LSB, CRC, RH MSB, RH LSB, CRC (p.11, p.12).
- Conversion: RH = -6 + 125 x S_RH / (2^16 - 1) %RH; T = -45 + 175 x S_T / (2^16 - 1) C; crop RH to 0..100 (p.12, p.13).

## 8. Reference schematic and design procedure
- Typical application circuit: Figure 1 (p.3). MCU as I2C master, SDA and SCL each pulled up to VDD with 10 kOhm, 100 nF between VDD and GND at the sensor. Nothing else.
- Example sequence from the same figure: write 0xFD to 0x44, wait 10 ms, read 6 bytes (p.3).
- "The above-mentioned specifications hold for the stand-alone sensing element. To achieve the best performance please consult the Design-in guide SHT" (p.8).

## 9. Layout and design-in guidance (in the maker's order)

### Thermal isolation (DG p.8 to p.11, datasheet p.16)
1. Why it matters: "at 90 %RH, a deviation of 1 C will result in a deviation of the humidity signal of 5 %RH" (DG p.8).
2. "Heat conduction from nearby heat sources (power electronics, microprocessors, displays, etc.) is the more severe and most common source of temperature deviations. Mostly it occurs through the PCB and can be mitigated by sufficient distances and removal of unnecessary metal around the sensor (e.g. trough milling or etching slits as shown in Figure 8)" (DG p.8).
3. "keep metal connections on the PCB as thin as possible" (DG p.8). Figure 8 caption: thin metal connections plus distance is good; milled slits around the sensor decrease conduction through the PCB; "unnecessary metal, such as thick metal connections will increase heat transfer"; heat sources close by heat the sensor excessively (DG p.8).
4. Convection: keep heat sources "as far away from the sensor as possible" and consider airflow direction; "the sensor should not be exposed to heated air from other electronic components"; shielding walls are recommended (DG p.8, Figure 9 on DG p.9).
5. Conclusion: "Thermal coupling to the environment is desired while thermal coupling to the rest of the device should be avoided... the sensor should be implemented as isolated as possible and as exposed to the environment as possible" (DG p.11). Figure 11: decouple by small PCB connections or a flex (DG p.11).
6. Residual self-heating can be compensated in software, and the RH must then be re-computed too because RH depends on temperature (DG p.10). Equation for that: RH2 = RH1 x exp(m x Tn x (T1 - T2) / ((Tn + T1)(Tn + T2))), m = 17.62, Tn = 243.21 C (DG p.3).
7. No copper under the sensor other than the pin pads; do not solder the die pad (datasheet p.16).
8. No number is given anywhere for slot width, slot length, keep-out distance or trace width. See NOT FOUND.

### Conformal coating and protective covers (datasheet p.18, HI p.5 to p.7, p.10)
1. "If conformal coating is applied, the top surface of the sensor must remain free of coating" (HI p.6, Instruction 5). "the sensor opening must remain uncovered and free of any coating" (HI p.5).
2. If coating without a cover: "use high viscous conformal coatings or potting materials to avoid flowing into the sensor opening and covering the sensing element, rendering the humidity sensor inoperable. Alternatively use the Sensirion solution with protective cover" (HI p.5).
3. "Do not apply spray to unprotected sensors" (HI p.6, Instruction 6). For spray coating Sensirion recommends the SHT4x with the removable protective cover (HI p.7).
4. Protective cover option (suffix P): delivered with the cover sealing the opening, which "enables cost-effective brush-over and spray-over application procedures of conformal coating material"; afterwards the polyimide foil is pulled off with tweezers at its non-sticking flap (p.18). "After processing and before operation the protective cover must be removed" (DG p.16). The cover is slightly larger than the sensor (DG p.16). Removing it may leave adhesive residue that does not affect function (HI p.10).
5. Membrane option (suffix F): polyimide membrane, nominal 40 um, protects against particles and liquid ("according to IP68" on datasheet p.18; the design guide says IP67, DG p.16), response time unaltered (p.18). It is a particle and liquid barrier; the documents do not say it makes spray coating safe.
6. Tapes that may be used to mask the sensor instead of the cover: 3M Kapton Electrical Tape 92, 3M Tissue Tape, Nitto DAF Tape EM-310, Tesa HAF 58470; "other tapes could contaminate the sensors" (HI p.7, Table 3 and Instruction 7).
7. Coatings Sensirion lists as compatible when fully cured with good ventilation: Humiseal 1B51NSLU, Dowsil 1-2620, Dowsil 1-2577, Chemtronics UR-101, Loctite 3900 (HI p.6, Table 2). "Tack-free state of the coating is not an indication of full curing" (HI p.6). Solvent vapour from curing pollutes the sensor; ventilate with fresh air (HI p.6).
8. Why coat at all: "To protect electronic assemblies, including soldered contacts of sensors, in corrosive environments such as condensed water or corrosive gases, a passivation layer should be applied" (HI p.5); "the contacts must be well-protected (passivated) in corrosive environments" (HI p.9).

### Assembly and chemicals (HI p.4, p.5, p.8)
1. **"Do not apply board wash"** (HI p.5, Instruction 4). Use "no clean" type 3 or finer solder paste (HI p.5).
2. Reflow per IPC/JEDEC J-STD-020, peak 260 C for up to 30 s (HI p.4). Maximum 3 solder cycles per sensor; if the board goes through several, assemble the sensor in the last one (HI p.5). Manual soldering not recommended; rework limited to 5 s at up to 350 C (HI p.5). Vapour-phase soldering "may not be recommended" (HI p.4).
3. Stand-off height target 50 to 75 um (HI p.5).
4. After reflow the sensor may read -1 to -2 %RH low for one to three days (HI p.5).
5. Avoid volatile organics: ethanol, isopropanol, methanol, acetone, toluene, ketenes; acids and bases; cleaning agents; strong air blasts from an air pistol (HI p.4).
6. Epoxies, glues, adhesives and plastics outgas during baking and curing and can affect the sensor (HI p.4). Place the sensor only after all other chemicals are fully cured (HI p.8). Compatible adhesives are listed in HI p.7, Table 4.
7. "hot melts, common 3D printing materials and in general moisture absorbing materials should be used prudently" because they absorb moisture and slow the response (HI p.8).
8. Reconditioning after contamination: bake 100 to 105 C at < 5 %RH for 10 h, then re-hydrate 20 to 30 C at about 75 %RH for 12 h (HI p.9).
9. ESD protection is mandatory in handling; once installed, "make sure that the sensor cannot be reached by hand" (DG p.12).

### Housing (DG p.14, p.15)
Small dead volume, large aperture and airflow over the sensor give fast response (DG p.14). Mounting the sensor on any PCB already slows temperature response because of the added thermal mass (DG p.15). For Dome A the sensor measures the air inside a sealed box, so speed is not the issue; representativeness and heat are.

## 10. Thermal (p.17, Table 10)
Typical, simulated values. Sensirion recommends the "die pad not soldered" columns.

| Symbol | Heater off, pad soldered | Heater on (200 mW), pad soldered | Heater off, pad not soldered | Heater on (200 mW), pad not soldered |
|---|---|---|---|---|
| RthJA (K/W) | 246 | 308 | **297** | **357** |
| RthJC (K/W) | 189 | 255 | **191** | **257** |
| RthJB (K/W) | 159 | 225 | **193** | **258** |
| PsiJB (K/W) | 159 | 223 | **191** | **254** |
| PsiJT (K/W) | 38 | 105 | **44** | **112** |

- **[calc]** Self-heating with the heater off is negligible: 500 uA max while measuring x 3.3 V = 1.65 mW for at most 8.3 ms; average at 1 measurement/s (high repeatability) 2.2 uA x 3.3 V = 7.3 uW; x 297 K/W = 0.002 K.
- Heater rules: maximum duty cycle 10% of the sensor's lifetime; specifications not valid while heating; sensor temperature must not exceed 125 C; "the heater shall only be operated in ambient temperatures below 65 C"; it draws "up to ~75 mA in the highest power setting" and the supply "must be strong enough to avoid large voltage drops that could provoke a sensor reset" (p.14). (Table 4 on p.9 gives 100 mA max for the same setting; design to 100 mA.)

## 11. CONCERNS for Dome A

1. **Heat from the rest of the board will corrupt the one number this part is here for.** Sensirion: 1 C of error at 90 %RH is 5 %RH of error (DG p.8). This board carries an 8 A buck-boost charger, a ~60 W boost and a 25 W buck in the same sealed box. A sensor that sits even 2 C above the box air reads about 10 %RH low at high humidity **[calc from the 5 %RH per C figure]**, which hides exactly the "seal is failing" trend B15 exists to catch. The design guide gives the remedy only qualitatively (distance, milled slits, thin traces, no extra metal: DG p.8, p.11) and gives **no dimensions**. The SPEC's "milled slots, thin copper" wording matches the guide, but the keep-out distance and slot geometry will be our own choice and must be recorded as such, not attributed to Sensirion.
2. **Board wash is forbidden** (HI p.5, Instruction 4) and no-clean paste is required. Whether the assembler (JLCPCB) washes boards is not something these documents can answer. If the board is washed or cleaned with IPA after hand rework, the sensor can drift, "irreversibly in some cases" (HI p.4). This needs an explicit assembly note and a rule for whoever reworks the board.
3. **No copper and no soldered pad under the body** (p.16). A generic "DFN-4 with exposed pad" footprint would violate this. Also no ground pour under it, which conflicts with a default 4-layer board that floods GND everywhere: the footprint needs a keep-out on the top layer at minimum. The datasheet says "no copper under the sensor"; it does not say whether that applies to inner layers. Unclear, see NOT FOUND.
4. **Conformal coating versus this sensor.** A board going into a rainforest is a strong candidate for coating, and Sensirion itself says soldered contacts should be passivated where there is condensed water (HI p.5, p.9). But the sensor top must stay free of coating (HI p.6) and unprotected sensors must not be sprayed (HI p.6). If the board is coated, the part must be **SHT40-AD1P-R2** (protective cover, 0x44, 2,500-piece reel, p.22) or be masked with one of the four listed tapes (HI p.7), and someone must remember to peel the cover: "before operation the protective cover must be removed" (DG p.16). A cover left on gives a sensor that reads but never sees the box air. The SPEC does not say whether the board is coated; this decides the part number. LCSC stock of the -AD1P variant is not verified here.
5. **Expected operating point is outside the "recommended normal" range.** Normal range is 20 to 80 %RH and 5 to 60 C (p.7). A leaking box in a rainforest will sit above 80 %RH for far longer than 60 h, and the datasheet says that gives a temporary offset ("e.g. +3 %RH after 60 h at >80 %RH") and that prolonged exposure "may accelerate ageing" (p.7). The offset is in the alarming direction (reads high), so it does not hide a leak, but absolute readings near saturation should not be trusted to better than several %RH. The built-in heater is Sensirion's answer to creep (DG p.6), see concern 6.
6. **Heater current versus the always-on rail.** Heater modes draw 10 mA max (20 mW), 55 mA max (110 mW) and 100 mA max (200 mW) for 0.1 or 1 s (p.9, p.10). That is 10x to 100x the SPEC's 1 mA whole-board idle budget while a pulse runs, and the datasheet warns the supply must not sag or the sensor resets (p.14). **[calc]** One 1 s pulse at the 200 mW setting per hour averages 100 mA / 3600 = 28 uA worst case at 3.3 V, which fits the budget; the rail (TPS62933) must simply be able to deliver the 100 mA step. If the heater is never used, this concern disappears; firmware must then never send 0x39/0x32/0x2F/0x24/0x1E/0x15.
7. **Pin voltage limit is VDD + 0.3 V** (p.10). SDA and SCL are pulled up on the shared MCU bus. If this sensor's VDD were ever switched off while the bus stays at 3.3 V, both pins would exceed the absolute maximum. It must be powered from the same always-on 3.3 V rail as the bus pull-ups, never behind its own load switch. The same bus leaves the board on the B16 outside-sensor port; a fault on that cable drags this sensor's bus down too (not a rating issue, a system one).
8. **I2C address map.** SHT40-AD1B/-AD1P is 0x44 (p.22). Other devices whose addresses I could confirm from files in this repo: INA228 0x40 with A0 = A1 = GND (`state/datasheets/ina228.md`), BQ25756 0x6B (`refs/datasheets/txt/bq25756.txt`, p.34 and p.35), RV-3028-C7 0x52 (`state/datasheets/rv-3028-c7.md`). No collision among those. **Not checked:** the off-board BME688 and SHTC3 on the B16 port, because their datasheets are not in `refs/datasheets/`. If either can sit at 0x44, order the SHT40-BD1B (0x45), which exists in a 2,500-piece reel (p.22). The 0x46 part (SHT40-CD1B-R3) is listed only as a 10,000-piece reel (p.22).
9. **Supply slew rate limit: 20 V/ms max** between VDD,min and VDD,max; faster "may lead to a reset" (p.9). **[calc]** 3.3 V must therefore take longer than 0.165 ms to rise. A buck converter's soft start is normally slower than that, but this must be checked against the TPS62933 soft-start time in its own datasheet file, and it rules out hot-switching VDD with a fast load switch.
10. **Outgassing from the enclosure itself.** Sensirion warns that plastics, adhesives, glues and epoxies outgas and can cause drift, in some cases irreversible (HI p.4), and names "common 3D printing materials" as moisture absorbers that slow the response (HI p.8). Dome A's shell is a printed plastic part and is sealed, so vapours cannot escape. This cannot be resolved from the datasheet; it means the first weeks of RH data in a freshly sealed unit are suspect and any sealant used inside the box should be on Sensirion's compatible list (HI p.7, Table 4) or tested.
11. **Maximum accuracy is given only as curves.** The SHT40's guaranteed (max) RH and T error are Figure 2 and Figure 10, not numbers in a table (p.4 to p.7). Typical 1.8 %RH / 0.2 C is all the text gives. Fine for trend-watching, not for a calibrated claim.
12. **Idle current at our temperature is not specified.** 1.0 uA max at 25 C and 3.4 uA max at 125 C (p.9); nothing at 45 C. Even 3.4 uA is 0.34% of the 1 mA budget, so no risk, just noting the gap.
13. **Reflow order.** Max 3 solder cycles and "assemble in the last solder cycle" (HI p.5). If the board is assembled on both sides, the sensor must be on the side reflowed last.

## 12. NOT FOUND
- Any numeric layout rule for thermal isolation: slot width, slot length, distance from heat sources, maximum trace width. The design guide is qualitative only (DG p.8 to p.11).
- Whether "no copper under the sensor" (p.16) includes inner layers and the opposite side of the board.
- A solder-paste stencil recommendation. The handling instructions say the datasheet gives one (HI p.5); this datasheet revision shows only the land pattern (p.16).
- An absolute maximum rating for VDD (only the 3.6 V operating maximum is given, p.9; Table 6 on p.10 has no VDD row).
- Idle current at 45 C or 85 C.
- Numeric maximum accuracy for the SHT40 (curves only).
- Any statement that the membrane (F) option may be spray coated without the cover.
- RthJA-based junction limits or a junction temperature maximum distinct from the 125 C operating limit.
- "Layout guidelines" as a datasheet section: the datasheet has none; section 9 above comes from the design guide and handling instructions.
- Internal pull-ups on SDA/SCL: none are mentioned.

## Source URLs
- https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf
- https://sensirion.com/media/documents/FC5BED84/662B494D/Sensirion_Humidity_Temperature_Design_Guide.pdf
- https://sensirion.com/media/documents/6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf
