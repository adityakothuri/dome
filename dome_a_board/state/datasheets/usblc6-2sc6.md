# USBLC6-2SC6 (STMicroelectronics, LCSC C7519) : blocks B8, B14, B16, ESD array D1801 (MCU USB), D1401 (AudioMoth USB), D1601 (env sensor I2C)

Source: `refs/datasheets/usblc6-2.pdf`, STMicroelectronics "USBLC6-2 Very low capacitance ESD protection", Doc ID 11265 Rev 5, October 2011, 14 pages (text: `refs/datasheets/txt/usblc6-2.txt`). Downloaded 2026-11-29 from the LCSC datasheet link for C7519; st.com refused the direct download (connection failed twice), so **this may not be ST's latest revision**.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic. The pinout figure was confirmed on a rendered image of p.1.

Stock (JLC assembly lookup, 2026-11-29): `C7519 | USBLC6-2SC6 | STMicroelectronics | SOT-23-6L | Extended | stock 46590 | 1+ $0.1524`. The same lookup lists same-named parts from other makers (TECH PUBLIC, UMW, GOODWORK, HXY, Slkor, ElecSuper) and ST's USBLC6-2SC6Y (C2969755): none of those is covered by this datasheet.

## 1. Package and ordering
- USBLC6-2SC6 = SOT23-6L; USBLC6-2P6 = SOT-666 (p.1, p.10). Order code USBLC6-2SC6, marking "UL26", 16.7 mg, 3000 per tape and reel (p.13).
- SOT23-6L dimensions, mm, min / max (Table 4, p.12): **A (height) 0.90 / 1.45**; A1 0 / 0.10; A2 0.90 / 1.30; b 0.35 / 0.50; c 0.09 / 0.20; D 2.80 / 3.05; E 1.50 / 1.75; e 0.95 typ; H 2.60 / 3.00; L 0.10 / 0.60.
- SOT23-6L footprint (Figure 22, p.12), dimensions printed in mm: 0.60, 1.20, 0.95, 3.50, 2.30, 1.10. From their positions in the figure: 0.95 is the pitch, 0.60 the pad width, 3.50 the overall span across the two rows and 2.30 the inner gap; 1.20 and 1.10 are pad-length values (the figure was not rendered: confirm on the drawing before the footprint is made).
- Epoxy UL94 V0, lead-free (p.11).

## 2. Pin table (Figure 1 "Functional diagram (top view)", p.1; confirmed on the rendered page)
| Pin | Name | Datasheet function (p.1) | Planned connection: USB uses (D1801, D1401) | Planned connection: I2C use (D1601) |
|---|---|---|---|---|
| 1 | I/O1 | Data line 1; drawn joined inside the package to pin 6 | D+ or D- (one line), connector side or through-routed | ENV_SDA or ENV_SCL |
| 2 | GND | Ground; anode of the clamp (transil) and of the two lower steering diodes | GND | GND |
| 3 | I/O2 | Data line 2; drawn joined inside the package to pin 4 | the other data line | the other I2C line |
| 4 | I/O2 | Same node as pin 3 | same net as pin 3 | same net as pin 3 |
| 5 | VBUS | Cathode of the clamp (transil) and of the two upper steering diodes | USB VBUS (USB_VBUS / AM_VBUS) | ENV_3V3 |
| 6 | I/O1 | Same node as pin 1 | same net as pin 1 | same net as pin 1 |

**Pin order as drawn, left column top to bottom 1 = I/O1, 2 = GND, 3 = I/O2; right column bottom to top 4 = I/O2, 5 = VBUS, 6 = I/O1.** Pins 1 and 6 are the two ends of channel 1, pins 3 and 4 the two ends of channel 2 (the IO1_A / IO1_B and IO2_A / IO2_B of the intent files). The datasheet does not say in words that both pins of a channel must be used; the diagram shows them as one node.

## 3. Absolute ratings (Table 1, p.2)
| Parameter | Value |
|---|---|
| Peak pulse voltage, IEC 61000-4-2 air discharge | 15 kV |
| Peak pulse voltage, IEC 61000-4-2 contact discharge | 15 kV (Table 1; the front page says "8 kV (contact discharge)" for level 4 compliance, p.1) |
| Peak pulse voltage, MIL STD883G Method 3015-7 | 25 kV |
| Storage temperature | -55 to +150 C |
| **Operating junction temperature** | **-40 to +125 C** |
| Lead solder temperature, 10 s | 260 C |

No maximum continuous voltage on VBUS or the I/O pins is given as an absolute rating.

## 4. Recommended operating conditions
Not given as a table. The leakage is specified at VRM = 5.25 V "as specified in USB standard" (p.2, revision note p.13).

## 5. Key electrical values we design with (Table 2, p.2, Tamb = 25 C)
| Parameter | Conditions | Min | Typ | Max |
|---|---|---|---|---|
| Leakage current IRM | VRM = 5.25 V | | 10 nA | **150 nA** |
| Breakdown voltage VBUS to GND, VBR | IR = 1 mA | **6 V** | | |
| Forward voltage VF | IF = 10 mA | | | 1.1 V |
| Clamping voltage VCL, any I/O pin to GND | IPP = 1 A, 8/20 us | | | **12 V** |
| Clamping voltage VCL, any I/O pin to GND | IPP = 5 A, 8/20 us | | | **17 V** |
| Capacitance I/O to GND | VR = 1.65 V | | 2.5 pF | **3.5 pF** |
| Matching, I/O to GND | | | 0.015 pF | |
| Capacitance I/O to I/O | VR = 1.65 V | | 1.2 pF | 1.7 pF |
| Matching, I/O to I/O | | | 0.04 pF | |

How it clamps (section 2.1, p.4): rail-to-rail topology. Positive surge: VCL+ = VTRANSIL + VF, with VTRANSIL = VBR + Rd_TRANSIL x Ip. Negative surge: VCL- = -VF. ST's worked example with Rd = 0.5 ohm, VT = 1.1 V, VBR = 6.1 V at 24 A (8 kV contact): VCL+ = +31.2 V, VCL- = -13 V, before parasitic inductance (p.4).

Figures (p.3): Figure 2, capacitance against line voltage, typical: I/O to GND about 2.5 pF falling toward about 2 pF at 5 V; Figure 4, leakage relative to 25 C against junction temperature on a log scale from 1 to 100 (rises steeply with temperature; exact factor at 85 C not read: the figure was only partly rendered).

## 6. Default state at power-up
Passive. With VBUS (pin 5) unpowered, the upper steering diodes connect each I/O line to the VBUS pin through one forward drop (functional diagram, p.1): see concern 2.

## 7. I2C
Not an I2C device. Adds at most 3.5 pF per line to GND (p.2).

## 8. Reference schematic
Figure 14 (p.8): USB 2.0 port, the two data lines through the I/O pins, pin VBUS to the connector's VBUS, GND to ground. Figure 18 (p.9): PCB layout example.

## 9. Layout (pp.4 to 6)
- Tracks from the data lines to the I/O pins, from VCC to the VBUS pin and from the ground plane to the GND pin "must be as short as possible" (p.6). ST's example: 10 mm x 0.5 mm tracks are about 6 nH each and add 144 V each at 24 A/ns, turning a 31.2 V clamp into 319 V (p.4).
- "Put the protection device as close as possible to the disturbance source (generally the connector)" (p.6).

## 10. Thermal
Not given (no RthJA, no power rating).

## 11. CONCERNS for Dome A
1. **The clamp level is set by the 6 V (minimum) internal transil, not by the rail on pin 5.** A positive strike on any I/O is clamped to at most 12 V at 1 A and 17 V at 5 A (8/20 us, p.2), and to about 31 V at an 8 kV contact discharge before layout inductance (p.4). For D1601 on the 3.3 V I2C lines this is far above the 3.63 V-class pin limits of the parts behind it: the array limits the energy, it does not hold the line at 3.3 V. The series resistors and the downstream parts' own clamps take the rest. The datasheet gives no clamp figure for a 3.3 V system specifically.
2. **Back-feeding through the upper steering diodes.** Each I/O is tied to the VBUS pin by a diode (p.1). If a data line is high while pin 5 is unpowered (ENV_3V3 switched off with pull-ups on another rail; or D+ / D- driven while VBUS is absent), current flows from the line into the pin-5 net through one forward drop (max 1.1 V at 10 mA, p.2). For D1601 this means the I2C pull-ups must be on the same switched rail as pin 5, or pin 5 must not be tied to a rail that can be off while the lines are high.
3. **Pin 5 on a 3.3 V rail (D1601):** allowed by the electrical table in the sense that leakage is specified at 5.25 V and breakdown is 6 V minimum (p.2); leakage at 3.3 V is not specified separately (it will be at or below the 150 nA maximum at 5.25 V, 25 C).
4. **Leakage rises steeply with temperature** (Figure 4, p.3): 150 nA max is a 25 C figure. On USB VBUS nets this is irrelevant (not battery powered). On ENV_3V3 it only flows when that rail is on.
5. **Pin numbers (p.1): 1 = I/O1, 2 = GND, 3 = I/O2, 4 = I/O2, 5 = VBUS, 6 = I/O1.** The intent files give function names only (IO1_A, IO1_B, IO2_A, IO2_B, VBUS, GND): IO1 = pins 1 and 6, IO2 = pins 3 and 4, GND = 2, VBUS = 5. In the top-view diagram pins 1 and 6 face each other across the package at one end and pins 3 and 4 face each other at the other end, so each data line can run straight through under the part.
6. **Operating junction range starts at exactly -40 C (p.2).** Meets -40 to +85 C with no cold margin.
7. Line capacitance 3.5 pF max to ground (p.2): negligible for I2C and within what the datasheet claims for USB 2.0 high speed (p.1).
8. The IEC contact-discharge figure is 15 kV in the absolute ratings table (p.2) but 8 kV in the standards list (p.1); design to 8 kV.
9. **Datasheet revision:** Rev 5 of October 2011 from LCSC. ST's current revision was not obtainable in this session. Pin numbering of a part this old is unlikely to have changed, but that is an inference, not a datasheet fact.
10. Many same-named clones are in the JLC catalogue; the BOM must carry C7519 (ST), since the clones' capacitance and clamp figures are not covered here.
11. Height 1.45 mm max (p.12). Stock 46590 on 2026-11-29.

## 12. NOT FOUND
- Maximum continuous working voltage on VBUS / I/O as an absolute rating.
- Clamp voltage with pin 5 at 3.3 V; clamp voltage for IEC 61000-4-2 as a guaranteed figure (only a worked example).
- Leakage at 85 C as a number; leakage at 3.3 V.
- Thermal resistance, peak pulse power, peak pulse current rating.
- A statement on whether both pins of a channel must be connected.
- ST's latest datasheet revision.
