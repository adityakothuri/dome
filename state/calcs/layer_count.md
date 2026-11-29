# Layer-count justification (section 19.5; PLC-005)

Status: PROPOSED for Gate 1. Inputs: `calcs/trace_widths.md`, `state/floorplan.md`, `datasheets/bq25756evm.md`, `datasheets/rp2350b.md`, the stack-up stored in `kicad/dome-a-core/dome-a-core.kicad_pcb` (JLC04161H-7628 template: 0.035 mm outer copper, 0.2104 mm prepreg, 0.0152 mm inner copper, 1.065 mm core).

## Recommendation: 4 layers, 1.6 mm, with 2 oz outer copper to be priced; 6 layers is the fallback, not dismissed

| Layer | Carries | Why |
|---|---|---|
| Top (F.Cu) | All parts. Power stages as poured shapes: PV, switch nodes, VBAT bus, 30 V, 5 V. Short signal tracks | Hot loops stay on one layer with the parts, as TI's layouts do |
| Inner 1 | Solid ground, no splits, no tracks | Return path 0.21 mm under every switching loop and under the USB pair; shield between the top-layer switch nodes and everything below |
| Inner 2 | Low-current rails (3.3 V, 5 V feed to small loads), slow signals crossing the board, the load-bus feed to the Pi buck as a 5 mm shape | The inner copper is only 0.0152 mm thick: by `calcs/trace_widths.md` it cannot carry more than about 3 A in a reasonable width |
| Bottom (B.Cu) | Second copy of the high-current shapes (VBAT bus, port feeds, charger output) stitched to the top with vias, ground fill elsewhere, the coin-cell holder | Halves the bus resistance and spreads heat into the board; underside has 2.0 mm of part room guaranteed |

## What breaks with 2 layers (numbers)
1. **No continuous ground under the converters.** The charger and the boost each switch more than 10 A at 250 to 440 kHz. On 2 layers the bottom would have to be both the ground return and the second half of the 15 A bus, which `calcs/trace_widths.md` puts at 8.3 mm wide on one 1 oz layer (4.2 mm per layer if doubled). The bus shapes would cut the ground into islands exactly under the switch nodes.
2. **QFN-80 fan-out is not the argument.** Raspberry Pi's own minimal RP2350 boards are 2-layer with parts on top (`datasheets/rp2350b.md`, HW p.5), so the MCU alone does not force 4 layers. What it adds is 48 used GPIOs (`calcs/gpio_map.md`) leaving the chip in all four directions on the same board as the bus shapes of point 1; on 2 layers those tracks and the bus would compete for the bottom layer.
3. **Sense lines.** INA228 shunt Kelvin pair, charger ACP/ACN and SRP/SRN pairs, and the port current-sense pairs must run over unbroken ground away from switch nodes. There is no room for that next to 8 mm bus shapes on a 70 mm wide board.
4. **USB pair.** 90 ohm differential needs a reference plane at a known distance; on a 1.6 mm 2-layer board the pair would be about 1 mm wide per track to reach it (geometry not calculated here; JLCPCB's impedance calculator gives the number at layout).

## What 6 layers would add, honestly
- TI's own BQ25756 evaluation board is **6 layers, 2 oz, 112 x 84 mm** (`datasheets/bq25756evm.md`, F-16). Our whole board is 70 x 100 mm and carries that charger plus a 66 W boost and a 25 W buck. TI's thermal figures for the charger were taken on that 6-layer board, so a 4-layer copy runs hotter than the datasheet curves; how much is not calculated yet (thermal estimate is in the list below).
- 6 layers gives a second ground plane and two real power layers, so the VBAT bus could move inside and free the outer layers for heat spreading. It also makes the inner copper options (1 oz inner) standard.
- Cost and lead time: **NOT QUOTED.** I have no price from JLCPCB on disk and did not want to guess. The quote for 5 boards, 70 x 100 mm, at 4 layers 1 oz, 4 layers 2 oz outer, and 6 layers 1 oz and 2 oz, with assembly lead time, has to be read off JLCPCB's order page (no order is placed). This is needed before Gate 1 can close the question, because the order date (Dec 8) and the deploy date (Jan 4) leave little slack for a longer 6-layer build.

## The honest test before choosing 4
Three numbers decide it, and two of them do not exist yet:
1. Junction temperatures of the charger FETs, boost FETs and Pi buck on 4-layer copper at 45 C ambient under the spreader: `calcs/thermal.md` (to write, after the boost and Pi-rail calcs land).
2. Whether the VBAT bus fits on top + bottom at 20 C rise with 1 oz: yes by `calcs/trace_widths.md` (4.2 mm per layer at 15 A; the hub region is 20 mm wide).
3. JLCPCB's 2 oz design rules against the 0.4 mm pitch QFN-80 (minimum track and gap for 2 oz): not on disk.
If (1) fails on 4 layers, the answer is 6 layers and the schedule risk is reported the same day.

## Stack-up named
JLC04161H-7628, 1.6 mm, as created by the project template. USB pair impedance: 90 ohm differential on the top layer over inner 1; track width and gap from JLCPCB's impedance calculator for this stack at layout time (not from memory). The pair is short: Pi USB header to the AudioMoth USB-C socket, both in or beside the MCU region, and the RP2350's own pair to the service socket.
