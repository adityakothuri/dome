# USB Type-C sink termination Rd (USB 3.0 Promoter Group / USB-IF) : block B18, CC pull-downs R1801, R1802 at J1801

Sources (all fetched 2026-12-01, PDFs in `refs/datasheets/`, not committed):
- **TC** = `refs/datasheets/usb_type-c_spec_r2.0.pdf`, "Universal Serial Bus Type-C Cable and Connector Specification", Release 2.0, August 2019, 373 pages. From https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf (sha256 87d15160...dc9981). Text of the four pages cited: `refs/datasheets/txt/usb_type-c_spec_r2.0_pages.txt`. In this PDF the page index equals the printed page number.
- **AN** = `refs/datasheets/microchip_an1953.pdf`, Microchip AN1953 "Introduction to USB Type-C", DS00001953A, 2015, 20 pages. From https://ww1.microchip.com/downloads/en/AppNotes/00001953A.pdf (text: `refs/datasheets/txt/microchip_an1953.txt`). Second source only.
Every fact carries its page as (TC p.N) or (AN p.N). Nothing here is from memory. [calc] marks my arithmetic.
Not a part datasheet, so the template is cut down to what the two resistors need.

## 1. What a device-only (sink / UFP) receptacle must do
- "The Sink terminates both CC1 and CC2 to GND using pull-down resistors." (TC p.156, sink functional model, Figure 4-9)
- Unattached.SNK requirements: "Both CC1 and CC2 pins shall be independently terminated to ground through Rd." (TC p.170, section 4.5.2.2.3.1). Independently = one resistor per pin, never one resistor shared by the two pins.
- The same page: "The port shall not drive VBUS or VCONN." (TC p.170)
- The sink learns that a source is attached "by the presence of power on VBUS" (TC p.156). Dome A has no VBUS detect (B08 note at MCU_USB_VBUS): attach is seen by the USB data lines only.

## 2. The value (TC p.236, Table 4-25 "Sink CC Termination (Rd) Requirements")
| Rd implementation | Nominal value | Can detect power capability? | Max voltage on pin |
|---|---|---|---|
| +/-20 % voltage clamp | 1.1 V | No | 1.32 V |
| +/-20 % resistor to GND | 5.1 k | No | 2.18 V |
| **+/-10 % resistor to GND** | **5.1 k** | **Yes** | **2.04 V** |

- So Rd = 5.1 k to GND on each CC pin; +/-10 % or better is the row that also lets a sink read the source's current advertisement (TC p.236). A 1 % part is inside both resistor rows.
- AN1953 gives the same table (AN p.10, Table 7) and says "A 5.1k +/-10% is the only acceptable resistor if USB Type-C charging of 1.5A@5V or 3.0A@5V is to be used" (AN p.10). (Its sentence above the table says "a valid Rp pull-down": a misprint for Rd; the heading and table say Rd.)
- For comparison, the minimum impedance to ground for a port NOT to be detected is zOPEN = 126 k (TC p.236, Table 4-27): without the two resistors a C-to-C host sees nothing attached and never turns VBUS on.

## 3. Voltage and power on the resistor
- Highest voltage on the CC pin with a 5.1 k +/-10 % Rd: 2.04 V (TC p.236). Power at 2.04 V in 5.1 k: 0.8 mW [calc]. Any 0402 part carries it.
- The block gives the CC nets v = 5.5 (a VBUS-level allowance for a faulty cable): 5.5 V across 5.1 k is 5.9 mW [calc].

## 4. Proposed for Dome A
R1801 (CC1, J1801 pin A5) and R1802 (CC2, J1801 pin B5): **5.1 k, 1 %, 0402, each from its own CC pin to GND.** JLC lookup 2026-12-01: C25905, UNI-ROYAL 0402WGF5101TCE, 5.1 k 1 % 62.5 mW 0402, Basic, stock 4,611,219 (supplier listing, not a datasheet reading).

## 11. CONCERNS for Dome A
1. Release 2.0 (August 2019) is the copy on file. Later releases exist; the Rd table was not compared against them.
2. The board does not sense VBUS. The specification's sink model uses VBUS presence for attach (TC p.156). A data-only service port that enumerates when the host drives the bus works in practice with the RP2350 reference design (which also has no VBUS sense, `rp2350_minimal_design.md` 2.6), but it is not what the specification describes. Not a resistor question; noted so nobody thinks Rd closes it.
3. The board is battery powered and takes no current from VBUS, so the "detect power capability" column does not matter here; 1 % parts meet it anyway.
4. CC pins are not ESD protected in the block (D1801 covers D+, D- and VBUS only). The specification pages read say nothing about ESD parts.

## 12. NOT FOUND
- Any Rd statement in the HRO TYPE-C-31-M-12 drawing (`connectors.md` slot 8.1) or in the RP2350 hardware design guide (Micro-USB there).
- The specification's sink voltage thresholds (vRd ranges) were not read; not needed to pick the resistor.
