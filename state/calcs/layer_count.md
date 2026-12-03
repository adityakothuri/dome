# Layer-count justification (section 19.5; PLC-005)

**Re-issued 3 Dec 2026 for netlist V6g and floorplan V11_D96 (critic `state/CRITIC/2026-12-03_plan_freeze.md` M5, M6, fixes 1 and 3). The STALE banner of 2 Dec is removed: this section is current; everything under "History" below is the text of 29 Nov and 2 Dec, kept as it was.** Written by hand (no generator script). [calc] = my arithmetic from numbers in the named file. NOT ON FILE = no file in the repo gives it; nothing is filled in from memory. Status: PROPOSED for Gate 1, PLC-005 not marked.

## V6g. Stack-up: 4 layers, 1.6 mm, 2 oz outer, 1 oz inner (DECISIONS D-031, agent's pick, needs Adi)

| Item | Choice | Source |
|---|---|---|
| Layers, thickness | 4, 1.6 mm FR4 | D-022 item 4 (4 layers; 6 ruled out by the owner); JLC thickness list (`datasheets/jlcpcb_capabilities.md`) |
| Outer copper | **2 oz** finished | JLC multilayer "1 oz / 2 oz"; SPEC 1.4 asks 2 oz; critic fix 1 |
| Inner copper | **1 oz** (JLC default is 0.5 oz) | JLC inner "0.5 oz / 1 oz / 2 oz", "0.5oz by default" |
| Named JLC stack-up | **NOT ON FILE**: JLC's impedance page lists 4-layer stack-ups with 1 oz outer / 0.5 oz inner only; confirm the 2 / 1 oz build-up with JLC at order | `datasheets/jlcpcb_capabilities.md` |
| Price and lead time against 1 oz / 0.5 oz | **NOT ON FILE** (no quote taken; no spend) | same |
| 2 oz design rules that bind | track / space 0.15 / 0.15 mm (multilayer 2 oz); PTH annular ring 0.254 mm or more at 2 oz | same |

Thicknesses used in the calcs: outer 0.070 mm, inner 0.0304 mm ASSUMED (2 x JLC's listed 0.0152 mm for 0.5 oz). The board file's stack-up block (0.035 / 0.0152) is changed at schematic capture, not here.

### What each layer carries (V6g)
| Layer | Carries | Does not carry |
|---|---|---|
| Top, 2 oz | Every part (one-sided assembly, D-022 item 3). Power pours: bank and load bus, pack nodes and leads, charger rail and outputs, PV, Starlink feed, Pi 5 V rail. Short signal tracks | - |
| **Inner 1, 1 oz** | **GND only, one solid plane.** The return path 0.21 mm under every switch node (BQ25756, TPS56837) and under every power pour | **No track, no pour and no pad of any other net; no signal.** Only antipads of non-GND vias and THT pins cross it |
| Inner 2, 1 oz | Slow signals between blocks (I2C bus A, enables, NTC and sense lines), the Pi 3.3 V (PI_3V3) distribution | **No power net of 1 A or more.** VLOAD_PI (5.9 A, `trace_widths.md` 1) goes on the outer layers (1.1 mm at 2 oz; it would need 6.8 mm on 1 oz inner) |
| Bottom, 2 oz | Second copies of the high-current pours, stitched to the top; GND fill elsewhere, stitched to inner 1 | No parts |

Widths at 2 oz (`trace_widths.md` section 1, re-run on V6g): bank / load bus / pack nodes 12.6 A 3.2 mm on one layer; bank copper rule 2.0 mm per side, top and bottom, via-stitched (set by the four-fuse I2t, section 2.5); CHG_BUS 8.5 A 1.9 mm (the review's H1 window of 7.78 mm takes two such stubs); Pi rail 9.8 A 2.3 mm.

### Plane rules (fix 3; replace the floorplan checker's strip-return model for GND)
1. **Inner 1 is GND only.** At capture this becomes a KiCad custom rule on In1.Cu (no track, zone or via pad of a net other than GND) run with every DRC. The floorplan checker's `returns` strips are a model artefact on a plane board (critic table, row `returns`); an inner-1 GND-only check in the checker is owed (the checker scripts are outside this task and were not touched).
2. **Via fields of non-GND nets through inner 1: pitch 1.3 mm or more, unused inner pads removed.** A 0.3 mm via of another net needs 0.2 mm hole-to-copper on an inner layer (JLC "Inner layer via hole to copper clearance: 0.2mm"), so its antipad on inner 1 is 0.3 + 2 x 0.2 = **0.7 mm** with the unused inner pad removed, or 0.6 + 2 x 0.2 = 1.0 mm with a 0.6 mm pad kept [calc]. At 1.3 mm pitch the plane keeps a **0.6 mm web** between antipads (0.3 mm if the pads were kept); at the 1.0 mm pitch of the V11_D96 layout the web is 0.3 mm with pads removed and none with pads kept: a row of 9 such vias is a 9 mm slot (critic M5). Rule: pitch >= 1.3 mm in both directions, unused inner pads removed on inner 1 (KiCad via setting "remove unused layers"), and no straight row of non-GND vias longer than the field needs. GND vias connect to inner 1 and make no slot.
3. **Vias per power pad and per layer change.** One 0.3 mm via, 18 um average plating (JLC), barrel 0.0170 mm2 = 26.3 mil2: **0.96 A at 20 K rise** by the IPC-2221 internal-layer formula (the conservative one for a buried barrel; `trace_widths.py` formula) [calc]. Count = current / 0.96, rounded up:

| Pad or layer change | Current (A, netlist `i`) | Vias |
|---|---|---|
| Charger PGND to inner 1; CHG_BUS / CHG_OUT layer changes | 8.5 | 9 |
| Pi buck PGND to inner 1; PI_SW, +5V_PI layer changes | 9.8 | 11 |
| Bank, load bus, pack node, where the whole current changes layer | 12.6 | 14 |
| Pack lead / dock lead | 11.1 | 12 |
| PV input | 7.4 | 8 |
| Starlink feed and output | 6.7 | 7 |
| Doubled pours (top + bottom carrying in parallel): stitching | - | a 1.3 mm grid field at each end and every 10 mm along (rule of thumb, ASSUMED; no source on file) |

   Exposed pads (BQ25756, TPS56837, BTG7016A, the diode FETs) take their datasheet's thermal via pattern (ground truth 5.6) on top of this.
   **Via size at 2 oz: 0.3 mm drill with a 0.85 mm pad** (annular ring 0.275 mm >= JLC's 0.254 mm for 2 oz multilayer PTH; whether JLC applies the PTH ring to vias is NOT ON FILE, so the larger pad is taken). Ground truth 5.6 says "Vias 0.3 / 0.6 mm default": that default does not meet the 2 oz ring; D-031 asks Adi to accept 0.3 / 0.85.
4. **High-current through-hole ground pins tie to the plane solid on inner 1.** The pack and dock minus pins (J301.1, J321.1, J401.1, J431.1, up to 11.1 A each) and the dish minus (J1201.1, 6.7 A): a four-spoke relief on 1 oz inner would need spokes of 2.4 mm each for 11.1 A at 20 K [calc, IPC-2221 internal], wider than the spokes can be around a Mini-Fit pin, so the inner-1 connection is **solid**. On the 2 oz outer layers a four-spoke relief with spokes of **0.5 mm or more** each carries 12.6 A (0.48 mm needed at 20 K [calc]) and keeps hand-soldering possible. J1001 GND pins (2.45 A each at the buck limit) take the standard relief. Other-net THT pins keep JLC's 0.3 mm inner PTH hole-to-copper antipad. Bench item: hand-fitting a Mini-Fit on a solid inner-1 pin with 2 oz outer copper (iron power, time) on the first board; ASSUMED workable.
5. **Plane capacity [calc].** 12.6 A at 20 K needs a 19.5 mm band of 1 oz inner copper (IPC-2221 internal; 39 mm at 0.5 oz). Return current enters and leaves the plane only at the minus pins, the J1001 GND pins and the charger / Pi buck PGND (critic table, row `returns`); the plane between them is wider than that wherever no via field slots it (rule 2). The bottom GND fill, stitched to inner 1, adds to it.

### What changed against the 2 Dec text (R0 to R5 below)
- 2 oz outer is decided (D-031) instead of "to be priced"; inner copper 1 oz instead of 0.5 oz; the price is still NOT ON FILE.
- The netlist is V6g (pack isolation V4: CHG_BUS, PK_A1, PK_A2, P1_PK, P2_PK and the twelve DFN-5 diode FETs; four-pack bank at 12.6 A typed, `trace_widths.md` 2.2). These nets are all outer-layer pours by the table above; none needs an inner layer.
- The layout counted in R2 (V6_D96) is replaced by V11_D96, in which inner 1 carries GND corridors only (critic, "what I verified": 3 of 76 corridors, all GND). The strip-return model those corridors come from is replaced by the plane rules above.
- The case for 4 layers is unchanged in kind (R3 item 1: an unbroken ground plane under the switching stages, which three makers' datasheets ask for in writing) and 6 layers stays ruled out by the owner.

## History (29 Nov and 2 Dec texts, not current where the V6g section above differs)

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

## Revision 2026-12-02: without the Starlink boost

Status: PROPOSED for Gate 1; PLC-005 is not marked. Written by hand in the overnight session of 1 to 2 Dec 2026 (this file has no generator script; `git log` shows two hand-written commits, 7eff52e and 4ff3b14). Asked for by `state/CRITIC/2026-12-01_whole_design.md` M3 ("`layer_count.md` argues 4 layers partly from the boost"). Everything above this heading is the text of 29 Nov and is kept as history; where the two disagree, this section is the current one. [calc] = my arithmetic from numbers in the named file. NOT ON FILE = no file in this repo gives the number; nothing is filled in from memory.

Files used: `state/DECISIONS.md` D-022, D-026; `state/intent/_shared.yaml`; `state/intent/B12_starlink.yaml` (as revised in commit 9f6831b); `state/calcs/trace_widths.md`; `out/V6_D96_check.txt` (written 1 Dec 22:14); `state/datasheets/bq25756.md`, `bq25756evm.md`, `tps56837.md`, `lm5163.md`, `rp2350a.md`, `rp2350b.md`; `state/calcs/charger_bq25756.md`, `pi_rail.md`, `always_on.md`, `boost_lm5123.md`, `gpio_map.md`; `state/calcs/thermal.md` as re-run without the boost on 1 Dec (commit 90a2005; lines 297, 314, 393 to 405); `kicad/dome-a-core/dome-a-core.kicad_pcb` (stack-up).

### R0. What has changed since the text above

| Then (29 Nov) | Now | Source |
|---|---|---|
| Three converters: charger, 66 W boost, Pi buck | The boost is removed; the dish runs from the switched battery bus. The boost "may be added" back only if a passing floorplan has room | D-022 item 1; D-026 item 1; `B12_starlink.yaml` |
| "6 layers is the fallback, not dismissed" | 6 layers is ruled out by the owner. That sentence, the whole section "What 6 layers would add", and "if (1) fails on 4 layers, the answer is 6 layers" are void | D-022 item 4 |
| Parts could go under the board (coin-cell holder on the bottom) | One-sided assembly: every part on top, "underside boxes 0 mm2" | D-022 item 3; `V6_D96_check.txt` line "fill" |
| Board 70 x 100 mm | Outline V6: band 174 x 96 mm plus legs round the Pi, 22,358 mm2 | `V6_D96_check.txt` line 2 |
| "48 used GPIOs" | 46 used, 2 spare | `gpio_map.md` (re-run 1 Dec) |
| No layout to count | One layout candidate with every bus and signal lane drawn per layer: `layout_V6_D96.json`. **It is not an approved floorplan: its check ends "RESULT V6_D96: FAIL (corridors, shared nets)".** It has two battery inputs (not in the netlist yet) and no pack-isolation parts (D-026 item 2) | `V6_D96_check.txt` last lines; `state/PROGRESS.md` line 146 |
| "on a 1.6 mm 2-layer board the pair would be about 1 mm wide per track" | Withdrawn: that figure has no source on file (R3 item 6) | - |
| "4.2 mm per layer at 15 A" | `trace_widths.md` says about 3 mm on each of two layers (its formula is not linear in current); in V6_D96 the 15 A lane is drawn 8.30 mm on one layer | `trace_widths.md` "What this says"; `V6_D96_check.txt` "module power lanes" |

### R1. What switches and what carries current on the board as it now is

| Item | Current | Switching frequency | Source |
|---|---|---|---|
| Charger BQ25756, four-FET buck-boost: switch nodes and inductor | 13.2 A (required saturation current; worst peak 10.6 A) | 250 kHz (212 to 288) | `trace_widths.md` row 5; `charger_bq25756.md` lines 128, 142 |
| Pi buck TPS56837 | 5 A out; valley limit 6 / 7.2 / 8.5 A | 500 kHz | `_shared.yaml` +5V_PI; `pi_rail.md` line 37 |
| Always-on LM5163 | 0.15 A rail | 301 kHz | `_shared.yaml` +3V3_AON; `always_on.md` line 61 |
| RP2350 core regulator | NOT ON FILE in these calcs | NOT ON FILE in these calcs | named as switch node MCU_VREG_LX in `V6_D96_check.txt` |
| **Gone:** LM5123 boost | 7.5 A input, 2.2 A at 30 V out | 434.6 kHz | `trace_widths.md` rows 7 and 10 (stale rows, that file is not re-run here); `boost_lm5123.md` line 74 |
| DC buses | GND 15 A, BAT_BANK 15 A, VBAT_SYS 15 A, VLOAD 12 A, PV_POS 7.3 A, +5V_PI 5 A | - | `_shared.yaml` |
| Starlink path, now DC at bus voltage | 8.0 A declared on SL_CD, SL_SNS, SL_VIN, SL_OUT; the layout candidate sizes these for 6.0 A | - | `B12_starlink.yaml` nets; `V6_D96_check.txt` rows VLOAD_SL, SL_VIN |

The switch nodes the checker finds are AON_SW, CHG_SW1, CHG_SW2, MCU_VREG_LX and PI_SW (`V6_D96_check.txt`, "switch nodes found"). Point 1 of the old text ("the charger and the boost each switch more than 10 A at 250 to 440 kHz") is now true of the charger only. The board still has two converters of 5 A or more (charger, Pi buck) and a QFN-80 microcontroller, which is the case the ground truth names in section 19.5.

### R2. What each layer carries

Stack as stored in the board file (`dome-a-core.kicad_pcb`, stack-up block): F.Cu 0.035 mm; prepreg 0.2104 mm; In1.Cu 0.0152 mm; core 1.065 mm; In2.Cu 0.0152 mm; prepreg 0.2104 mm; B.Cu 0.035 mm. The name JLC04161H-7628 is the old text's; it is not written in the board file.

Counted from the "bus paths" list of `V6_D96_check.txt` (75 corridors; one line each with layer, needed width, narrowest width, length, current). Areas are narrowest width x length, summed [calc]; the file's own figure for the top is 1,791 mm2, mine 1,790.

| Layer | Corridors | Of them 1 A or more | Small-signal lanes | Drawn area, share of 22,358 mm2 [calc] | What is on it |
|---|---|---|---|---|---|
| Top, 0.035 mm | 16 | 15, 307.4 mm in all | 1, 8.8 mm | 1,790 mm2, 8.0 % | Every part (boxes 13,130 mm2 = 58.7 % of the board; 66.7 % with the corridors). PV_POS 7.3 A, 7.00 mm wide. Bank to port feeds 12 A, 6.25 and 6.75 mm. Battery leads 7 A, 3.0 to 3.5 mm. Inside the modules: bank lane 15 A, 8.30 mm; load lane 12 A, 6.10 mm |
| Inner 1, 0.0152 mm | 6 | 6, 254.8 mm | 0 | 3,869 mm2, 17.3 % | Ground only. The six entries are return strips: GND_VBAT_SYS 8 A (25.0 mm drawn, 20.8 needed), GND_PV_CONN_P 7.3 A (20.0 / 18.3), GND_BAT_BANK_P2 6 A (18.5 / 14.0), GND_5V_PI 5 A (20.0 / 10.9), GND_PI_DOWN 2.7 A (9.0 / 4.6), GND_VLOAD_PI 2.7 A (4.75 / 4.6). No other net appears on this layer anywhere in the list |
| Inner 2, 0.0152 mm | 26 | 1: VLOAD_PI, 2.7 A, 4.75 mm x 73.5 mm (17.51 mohm, 47.3 mV) | 25, 1,936.1 mm | 1,717 mm2, 7.7 % | Signals and the 3.3 V distribution: 25 of the 35 small-signal lanes, 75 % of their length (1,936 of 2,577 mm [calc]). One power bus, the Pi buck's feed. "no inner-2 copper under the Pi buck" (row "under bus") |
| Bottom, 0.035 mm | 27 | 18, 470.3 mm | 9, 631.8 mm | 3,639 mm2, 16.3 % | VBAT_SYS 8 A, 14.00 mm x 64.5 mm (its only copy). SL_VIN 6 A, 8.00 mm x 70.8 mm (its only copy). Second copies of PV_CONN_P and 5V_PI. 12 of the 20 ground-return strips. Ground fill elsewhere, "in one piece on a 1 mm grid" (row "returns"). No parts |

On top of the lanes, 34 signal nets between modules are routed on a 2 mm channel grid ("channel capacity" table). At the busiest cut (Xb = 80) 24 nets cross: 11 on inner 2, 13 on the bottom. Over all 26 cuts the most routed on one layer is 2 on top, 15 on inner 2, 13 on the bottom.

Against the layer table of 29 Nov: top and inner 1 are as described there. Inner 2 is as described (small rails, slow signals, the Pi feed at about 5 mm). The bottom is not "a second copy of the high-current shapes": in this candidate it holds the only copy of two buses and most of the ground returns.

### R3. What would break on 2 layers, item by item

Each item ends with one of: BREAKS, DOES NOT BREAK, NOT CHECKED, NOT ON FILE.

1. **A ground plane close under the switching stages. BREAKS the makers' guidance; by how much in volts or dB is NOT ON FILE.**
   - Distance from the top copper to the nearest plane: 0.2104 mm on this stack (prepreg). On a 2-layer board of the same thickness the nearest other copper is the bottom, 0.2104 + 0.0152 + 1.065 + 0.0152 + 0.2104 = 1.516 mm away [calc], 7.2 times further. (JLCPCB's own 2-layer stack-up: NOT ON FILE.)
   - BQ25756 datasheet layout list (`bq25756.md` section 9, p.71, p.72): item 6, low-side gate drive, "a ground plane close to the low side gate drive traces is recommended"; under the figures (p.72), "Connect all analog grounds to a dedicated low-impedance copper plane, which is tied to the power ground underneath the IC exposed pad"; pin table (p.5), thermal pad vias "star-connecting to PGND and ground plane". The datasheet's layout example gives no layer count (`bq25756.md` section 9, last bullet).
   - TI's evaluation board for this charger: layer 2 is "a continuous ground plane over the whole board", no slots, "including directly under the two half-bridges and the inductor" (`bq25756evm.md` section 7, Figure 3-3, p.19); 6 layers, 2 oz, 112 x 84 mm (Table 2-2, p.6).
   - TPS56837 datasheet layout list (`tps56837.md` section 9, p.23): item 1, "Four-layer PCB with maximum ground plane for thermal performance"; items 13 and 14, inner layer 1 is PGND and AGND, inner layer 2 is PGND for heat.
   - LM5163 datasheet layout list (`lm5163.md` section 9, p.24, p.25): item 5, "Use a ground plane in one of the middle layers for shielding and heat".
   - On 2 layers the bottom would have to be that plane and also carry everything the bottom and inner 2 carry now: 27 + 26 = 53 corridors, 470.3 + 631.8 + 73.5 + 1,936.1 = 3,112 mm of them [calc], plus the six return strips of inner 1 (254.8 mm) and the 34 channel-routed nets. Each is a slot in the only ground layer. On 4 layers inner 1 has none.
   - What is NOT ON FILE: any loop-inductance, ringing or emissions figure for either stack. No calc in `state/calcs/` computes one. So this item rests on three makers' written guidance and on the distance ratio, not on a computed EMI number. A reviewer who wants the number will not find it here.
2. **Ground returns for the buses. DOES NOT BREAK on area; whether the ground stays in one piece is NOT CHECKED.** The six inner-1 return strips need 3,869 mm2 as drawn on 0.0152 mm copper. On an outer 0.035 mm layer the same currents need 0.8 to 3.5 mm of width by the formula of `trace_widths.py` (2.7 A 0.8 mm; 5 A 1.8 mm; 6 A 2.3 mm; 7.3 A 3.1 mm; 8 A 3.5 mm), about 510 mm2 for the same lengths [calc]. The bottom would then hold 3,639 (its own) + 510 (returns) + 57 (VLOAD_PI at 0.8 mm) + 1,368 (inner 2's signal lanes as drawn) = about 5,575 mm2, 24.9 % of the board [calc]. There is room. The checker has never been run with the inner layers forbidden, so "bottom ground in one piece" and "no bus under a FET or a controller" (rows "returns", "under bus") are not shown for that case.
3. **Current capacity. DOES NOT BREAK.** Every bus of 6 A or more in V6_D96 is already on the top or the bottom; the inner layers carry one 2.7 A bus and returns. `trace_widths.md` says why: 7 A needs about 17 mm on the 0.0152 mm inner copper. A 2-layer board has the same two outer layers. Point 1 of the old text used the 8.3 mm bus width as a 2-layer argument; the width is the same on either board, and what it costs on 2 layers is ground continuity, which is item 1.
4. **Number of signals. DOES NOT BREAK on capacity; fit is NOT CHECKED.** At the cuts that any net crosses, the bottom alone has room for 102 to 414 tracks at 0.15 / 0.15 mm, against at most 24 nets ("channel capacity" table). But the same table reports 229 grid edges already used to capacity, the ones it lists all on the bottom, and the candidate already fails "shared nets" on 4 layers (4 nets "must have a lane and have none"). With inner 2 gone, its 25 lanes and up to 15 crossings per cut move to the bottom.
5. **Microcontroller fan-out. DOES NOT BREAK.** Raspberry Pi's two minimal RP2350 boards are 2-layer with parts on top only (`rp2350b.md` section 4, HW p.5). Unchanged from the old text.
6. **USB pair at 90 ohm. NOT ON FILE for either board.** The only geometry on file is Raspberry Pi's: 0.8 mm tracks with a 0.15 mm gap on a 1 mm 2-layer board (`rp2350a.md` layout item 12, HW p.16), with the note that it does not transfer to our stack. A geometry for a 1.6 mm 2-layer board and one for this 4-layer stack are both not calculated. In V6_D96 the USB corridor is on the bottom, 1.00 mm wide, 80.5 mm long.
7. **Heat. DOES NOT DECIDE for the FETs; NOT ON FILE for the Pi buck.** `thermal.md` (line 297) models FET heat spreading as 6.5 K/W with all four layers stitched and 9.4 K/W on the two outer layers only (geometry ASSUMED there), uses the outer-only figure in its worst column, and says "the stack's 0.0152 mm inner layers are close to useless for heat". So its worst column already is the 2-layer case for the FETs. For the TPS56837 the datasheet's 30 C/W is "Effective junction-to-ambient thermal resistance (4-layer TI EVM)", 76 x 76 mm, 2-1-1-2 oz (`tps56837.md` sections 9 and 10, p.5, p.23), which gives a 32 C rise at 1.06 W (same file; 1.06 W is also the worst-column loss in `thermal.md` line 314, whose junction figure for this part is 97 / 103 C on board copper). No 2-layer figure exists for it; the JEDEC figure of 68.1 C/W "without GND thermal vias" (p.5) would give 72 C [calc] and is not a 2-layer figure either.
8. **Cost and lead time. NOT ON FILE.** No JLCPCB price or lead time for a 2-layer or a 4-layer board of this outline is in the repo (the old text says NOT QUOTED; `PHASE1_FINDINGS.md` line 552 lists "JLC price for 6 layers and two-sided assembly" as not on file, and no other price is recorded). What 2 layers would save cannot be stated.

### R4. Is 2 layers now a real option?

**Not for this spin, and not shown impossible.** Nothing on file proves a 2-layer board fails; nothing on file shows one that works.

What the removal of the boost changed: one of three converters is gone, and with it the only other stage above 10 A, its 434.6 kHz switch node, and a 1,648 mm2 block (`shrink_options.md` section 4). The old argument "two converters above 10 A over one ground" no longer holds. What is left is one 13.2 A buck-boost at 250 kHz, one 5 A buck at 500 kHz and two small regulators.

For 2 layers, from R3: current capacity (item 3), signal count (item 4), microcontroller fan-out (item 5) and FET heat on the model on file (item 7) do not need the inner layers. The inner copper carries one 2.7 A bus. One-sided assembly leaves the whole bottom free of parts. The owner wants "a very simple board" (D-022).

Against 2 layers:
1. Item 1 of R3. Three of the four switching parts' datasheets ask in writing for a ground plane that a 2-layer board can only give 7.2 times further away and cut by every bus and signal on the bottom; the charger's evaluation board has that plane unbroken under the whole power stage.
2. No 2-layer layout exists. The only candidate uses inner 1 for nothing but ground and inner 2 for 75 % of the signal lane length, and still fails 2 checks on lanes.
3. There is one board spin (ground truth 0.1: "copy proven reference designs instead of being clever"). A 2-layer charger layout is further from TI's 6-layer reference than the 4-layer one already is (`bq25756evm.md` concern 1).
4. The saving is unknown (item 8).
5. D-022 item 4 records 4 layers. D-026 item 1 allows the boost back if it fits, which would bring back a second high-current converter.

What would make 2 layers a real option. None of these exists today:
1. A run of the packing checker on outline V6 with the inner layers forbidden: every corridor placed, bottom ground in one piece, no slot under CHG_SW1, CHG_SW2 or PI_SW.
2. Hot-loop and gate-loop inductance of the charger with the return 1.516 mm away against 0.2104 mm, and what that does to the switch-node overshoot against the FET rating.
3. A junction temperature for the TPS56837 at 5 A on 2-layer copper.
4. A 90 ohm geometry for the USB pair on the 2-layer stack.
5. A JLCPCB quote for 2 and 4 layers on this outline, assembled, with lead time.

**Recommendation: stay at 4 layers on the stack in the board file, as D-022 item 4 has it.** Inner 1 solid ground with no tracks. Inner 2 signals, the 3.3 V distribution and the Pi buck's feed. Every bus of 6 A or more on the outer layers.

Weak points of the 4-layer case that a reviewer should know:
- The inner layers are not there for current or for FET heat (R3 items 3 and 7). They buy an unbroken reference plane 0.21 mm under the power stages and about 1.9 m of signal lanes kept off the ground layer. If item 1 of R3 is not accepted as a reason, the case for 4 layers on file is weak.
- 2 oz outer copper (SPEC 1.4, `thermal.md` section 6 recommendation): its price and JLCPCB's 2 oz track and gap rules against the 0.4 mm pitch QFN-80 are NOT ON FILE.
- Widths are from the IPC-2221 formula; the IPC-2152 check the requirement names is not done (`trace_widths.md` header). `trace_widths.md` still has the two boost rows and has no 6 A or 8 A Starlink row.
- The block file declares 8.0 A on the Starlink nets and asks for copper sized for it; the layout candidate sizes them for 6.0 A. The long runs are 8.00 mm wide, above the 3.5 mm that 8 A needs. The module lane "slout" at J1201 is 2.50 mm wide and 6.4 mm long, under 3.5 mm. That is a layout item, not a layer-count item; listed so it is not lost.
- The candidate layout is not an approved floorplan, has a second battery input that is not in the netlist, and has no pack-isolation parts. The counts in R2 will move when those land.

If the boost comes back (D-026 item 1): R1 regains a 434.6 kHz converter with 7.5 A at its input, point 1 of the old text applies again, and the case against 2 layers gets stronger. No floorplan with the boost has been checked on outline V6.

### R5. NOT ON FILE and ASSUMED inputs that this section's conclusion rests on

| Input | Status | Where it would decide |
|---|---|---|
| Loop inductance, ringing or emissions of the charger on a 2-layer against a 4-layer stack | NOT ON FILE | R3 item 1, the only item that speaks against 2 layers on technical grounds |
| A 2-layer run of the packing checker | does not exist | R3 items 2 and 4 |
| JLCPCB price and lead time, 2 against 4 layers; 2 oz outer copper price and design rules | NOT ON FILE | R3 item 8; the 2 oz recommendation |
| JLCPCB 2-layer stack-up (board and copper thickness) | NOT ON FILE; same 1.6 mm thickness taken for the 1.516 mm figure | R3 item 1 |
| USB 90 ohm geometry on either stack | NOT ON FILE | R3 item 6 |
| TPS56837 thermal resistance on 2-layer copper | NOT ON FILE | R3 item 7 |
| FET heat-spreading geometry (3 mm to 15 mm radius) behind the 6.5 and 9.4 K/W | ASSUMED in `thermal.md` | R3 item 7 |
| Module-internal copper widths in V6_D96 | ASSUMED in the check file (its "ASSUMED" rows) | R2 areas inside the module boxes are not counted here at all |
| The stack-up name JLC04161H-7628 | from the old text; the board file stores the thicknesses, not the name | R2 |
| Widths by IPC-2221, not IPC-2152 | stated in `trace_widths.md` | every "needed" width in R2 and R3 item 2 |
