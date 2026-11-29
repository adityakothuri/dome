# SN74LVC1G74 (Texas Instruments) : block B4, the latch that holds a pack port OFF after a hardware trip until the MCU re-arms it

Source: `refs/datasheets/sn74lvc1g74.pdf`, document SCES794G, October 2009, revised September 2021 (text: `refs/datasheets/txt/sn74lvc1g74.txt`)
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. **[calc]** marks my arithmetic.
The SN74LVC1G175 (`refs/datasheets/sn74lvc1g175.pdf`) was the other candidate; see the end of section 1.

Job, one per port: D = PORTn_EN, CLK = PORTn_ARM, CLR_N = overcurrent trip OR rail supervisor, Q drives the LM74502 EN/UVLO pin through a divider, Q-bar drives the LM74502 OV pin. Circuit and analysis: `state/calcs/port_switch.md` section 4.

## 1. Package and ordering
- Packages (p.1, p.4): SM8 (DCT) 2.95 x 2.80 mm; US8 / VSSOP (DCU) 2.30 x 2.00 mm; X2SON (DQE); UQFN (RSE). **DCT and DCU share one pinout; RSE is different** (p.4).
- Orderable (p.15): **SN74LVC1G74DCUR**, VSSOP (DCU) 8, reel 3000, MSL 1, -40 to 125 C, marking N74J / N74Q / N74R.
- JLCPCB assembly stock, live lookup 2026-11-29: SN74LVC1G74DCUR C70285, VSSOP-8, **7,691**. Others under 500 (RSER 101, DQER 244, DCTR 3).
- Why not the SN74LVC1G175 (C202238, 124,063 in stock, 6 pins): it has D, CLK, CLR and Q only, no Q-bar. Q-bar is what lets the trip reach the LM74502 through its OV pin, whose turn-off delay has a 1 us maximum; the EN pin's turn-off is 2 us typical with no maximum (`lm74502.md`, its p.6). If that microsecond is given up, the 1G175 is a simpler and far better stocked part with the same clear-dominant behaviour (not extracted here).

## 2. Pin table (every pin, no gaps): DCT / DCU (p.4, checked on the rendered page)
| Pin | Name | Type | Datasheet function (p.4) | Datasheet requirement | Planned connection on Dome A |
|---|---|---|---|---|---|
| 1 | CLK | I | Clock input; data is transferred on the positive-going edge (p.1) | Input edge rate 10 ns/V max at 3.3 V (p.6). Pulse width 2.7 ns min at 3.3 V (p.7) | PORTn_ARM from the MCU, 10 k to GND |
| 2 | D | I | Data input | Setup 1.3 ns, hold 1.2 ns at 3.3 V (p.7) | PORTn_EN from the MCU, 10 k to GND |
| 3 | Q-bar | O | Inverted output | | LM74502 OV pin, 1 M to GND |
| 4 | GND | - | Ground | | GND |
| 5 | Q | O | Output | | 100 k to LM74502 EN/UVLO (200 k from there to GND); 10 k to the PORTn_OC_N input |
| 6 | CLR (active low) | I | "Clear input - Pull low to set Q output low" | Pulse width 2.7 ns min; must be inactive 1.2 ns before a clock edge (p.7). Same edge-rate rule | Wire-OR of both TLV7022 outputs, 10 k pull-up to the TPS3840PL29 RESET_N output |
| 7 | PRE (active low) | I | "Preset input - Pull low to set Q output high" | "All unused inputs of the device must be held at VCC or GND" (p.6) | Tied directly to +3V3 (never low) |
| 8 | VCC | - | Supply | Bypass capacitor close to the pin, 0.1 uF typical (p.12) | +3V3 always-on, 0.1 uF |

## 3. Absolute maximum ratings (p.5)
VCC -0.5 to 6.5 V; input voltage -0.5 to 6.5 V; output in the high-impedance or power-off state -0.5 to 6.5 V; output high or low -0.5 V to VCC + 0.5 V; clamp currents -50 mA; continuous output +/-50 mA. ESD: HBM 2000 V, CDM 1000 V (p.5).

## 4. Recommended operating conditions (p.6)
- VCC 1.65 to 5.5 V operating, 1.5 V data retention.
- VIH: 0.65 x VCC (1.65 to 1.95 V), 1.7 V (2.3 to 2.7 V), **2 V (3 to 3.6 V)**. VIL: 0.35 x VCC, 0.7 V, **0.8 V**.
- Inputs 0 to 5.5 V regardless of VCC. Input transition rate 10 ns/V max at 3.3 V +/-0.3 V.
- DCT, DCU: -40 to 125 C.

## 5. Key electrical values we design with (p.7)
| Parameter | Min | Typ | Max | Page |
|---|---|---|---|---|
| VOH at -100 uA, VCC 1.65 to 5.5 V | VCC - 0.1 V | | | p.7 |
| VOL at 100 uA | | | 0.1 V | p.7 |
| Input current, 0 to 5.5 V | | | +/-5 uA | p.7 |
| Ioff (VCC = 0, pin at 5.5 V) | | | +/-10 uA | p.7 |
| **ICC**, inputs at VCC or GND, no load | | | **10 uA** | p.7 |
| Delta ICC, one input at VCC - 0.6 V | | | 500 uA | p.7 |
| Input capacitance | | 5 pF | | p.7 |
| **tpd, CLR low to Q or Q-bar**, 3.3 V, -40 to 85 C | 1.7 ns | | **5.9 ns** | p.7 |
| tpd, CLK to Q, 3.3 V, -40 to 85 C | 2.2 ns | | 5.9 ns | p.7 |

Function table (p.10):

| PRE | CLR | CLK | D | Q | Q-bar |
|---|---|---|---|---|---|
| L | H | X | X | H | L |
| **H** | **L** | **X** | **X** | **L** | **H** |
| L | L | X | X | H | H (not stable) |
| H | H | rising | H | H | L |
| H | H | rising | L | L | H |
| H | H | L | X | holds | holds |

"A low level at the preset (PRE) or clear (CLR) input sets or resets the outputs, regardless of the levels of the other inputs" (p.1). With PRE tied high, CLR low always gives Q low.

## 6. Default state at power-up
- **The datasheet states no power-up state for Q.** A D flip-flop comes up either way. The design therefore holds CLR low from a supervisor through the whole rail ramp, and divides Q so that the LM74502 cannot be enabled below 1.74 V of rail, which is above this part's 1.65 V minimum operating voltage (`calcs/port_switch.md` 4.1, 4.2).
- Powered down (VCC = 0): "The Ioff circuitry disables the outputs" (p.1, p.10); up to 10 uA may flow at 5.5 V (p.7). The EN divider's 200 k then holds EN/UVLO low.

## 7. I2C
None.

## 8. Reference schematic and design procedure
The datasheet's application is a push-button toggle (Figure 9-1, p.11); not relevant. Design use here is the function table.

## 9. Layout guidelines (p.12, p.13)
Bypass capacitor close to VCC (0.1 uF, optionally 1 uF in parallel). Unused inputs to VCC or GND.

## 10. Thermal (p.6)
DCU: RthetaJA 227 C/W. Dissipation negligible.

## 11. CONCERNS for Dome A
1. **Power-up state of Q is undefined in the datasheet.** Everything about "OFF with a blank MCU" depends on CLR being held low by the TPS3840 until the rail is valid, and on the EN divider. Both must be on the schematic review checklist and in the power-up bench test.
2. **CLR is released by a pull-up, slower than the 10 ns/V input edge rule** (p.6): 10 k with about 25 pF gives roughly 80 ns/V **[calc]**. This cannot set Q (that needs D high and a clock edge), but slow edges on CMOS inputs draw extra supply current while they cross the threshold and the datasheet does not describe the output during it. The trip (falling) edge is driven by the comparator in about 5 ns.
3. **An input sitting between the rails costs up to 500 uA** (delta ICC, p.7). D and CLK are held at ground by 10 k when the MCU pads are high-impedance; CLR is pulled to the supervisor's push-pull output; PRE is on the rail. None may be left to a weak or half-level source.
4. **Supply current has a maximum only (10 uA)**, no typical (p.7). The idle budget uses 10 uA per port.
5. **RSE package pinout differs** (p.4): PRE 1, CLR 2, Q 3, GND 4, Q-bar 5, D 6, CLK 7, VCC 8. Only DCU (or DCT) matches section 2.
6. **Clear and preset both low gives Q = Q-bar = high** (p.10). PRE is hard-wired to VCC so this state cannot occur.
7. Checked, no issue: VCC 3.3 V is 51 % of 6.5 V (p.5); inputs accept up to 5.5 V with VCC at 0 V (p.6), so the MCU or the comparators cannot back-power it; minimum CLR pulse 2.7 ns (p.7) against a trip that lasts microseconds; -40 to 125 C in DCU (p.6).

## 12. NOT FOUND
- Power-up state of Q and Q-bar.
- Typical ICC.
- Output behaviour for VCC between 0 and 1.65 V.
- DCU lead pitch in the text read (package drawing not extracted; the JLC listing says 0.5 mm, listing text only).
