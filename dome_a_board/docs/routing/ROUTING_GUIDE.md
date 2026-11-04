# Dome A board: routing guide (hand-off)

**Who this is for:** whoever routes the copper. That is the board's designer, or an outside layout house.
**What is finished:** the schematic, the parts, and the placement. All checks pass, and the placement was
reviewed against the chip makers' own layouts.
**What is left:** the copper (tracks, pours, vias), then a clean DRC and the factory files.

Rev 2026-11-03, after an independent pre-routing review (3 blockers and 9 should-fix items, all applied). Rules source: `design/routing.yaml`. The tables in `net_classes.md` and `power_pads.md`
are generated from it. If this guide and the YAML disagree, the YAML wins; please tell us.

---

## 1. The board in one paragraph

This is a 94 × 66 mm, 4-layer board for a solar wildlife station. Parts are on the top side only. There is a
20 × 5 mm tab on the rear edge for the battery connector. The board does five things:

1. Takes up to 46 V from solar panels and charges a 12.8 V LiFePO4 battery. This is the MPPT block: an
   LT8491 driving a 4-FET buck-boost.
2. Joins battery A and the B-bus through reverse-polarity protection onto one bus, VBUS (10–14.6 V).
3. Makes 15 V / up to 5 A for a Starlink Mini. This is an LM5176 4-FET buck-boost.
4. Switches a fused supply out to a Witty Pi 5 / Raspberry Pi.
5. Runs a small STM32 supervisor with its own 3.3 V buck (LM5169P).

The board bottom presses on an insulating gap pad over an aluminium plate. That pad is the main heat path.

## 2. Files you need

| File | What it is |
|---|---|
| `kicad/dome_a.kicad_pro` / `.kicad_pcb` / `.kicad_sch` | The KiCad 10 project, placed and unrouted. Net classes and DRC rules are already loaded. |
| `kicad/dome_a.kicad_dru` | Custom rules: factory limits, PV high-voltage spacing, through-hole pockets, fine-pitch exceptions. |
| `out/dome_a_schematic.pdf` | The schematic. |
| `docs/routing/net_classes.md` | Width, clearance and via size for every net class (generated). |
| `docs/routing/power_pads.md` | Pad coordinates of every power part (generated). |
| `docs/placement/*.md` | Why each part sits where it does, with the intended routing per block. Read the one for the block you are routing. |
| `docs/heat_plan.md` | Loss per part and the rules that follow from it. |
| `docs/calcs/*.md` | The current and voltage numbers behind the classes. |

**Coordinates.** All coordinates in our docs are board mm: origin at the rear-left corner, x to the right,
y down, y0 = rear edge. The KiCad file draws the board at page offset (100, 100), and the grid origin is set
to the board corner.

## 3. Ground rules (please read before touching anything)

1. **Do not move parts.** Placement was matched to the vendor reference layouts, the enclosure, the plate
   pockets and the heights. If a move is truly needed, send us a list (ref, from, to, why). We apply it in the
   source YAML and send back a new board.
   - Rotations matter too: several FETs are turned so their gate pins face their driver.
2. **Top side only for parts.** The bottom has only bare test-point pads.
3. **Through-hole leads only over the plate pockets.** This is a custom DRC rule, already in the file.
   Do not add through-hole parts.
4. **No unnamed copper.** Every pour belongs to a net.
5. **Hand back the `.kicad_pcb`** with the copper. Do not change parts, values or footprints in it. Our build
   re-imports your tracks, vias and zones onto the generated board, then re-runs every gate.

## 4. Stackup and layer use

JLCPCB 4-layer, 1.6 mm (JLC04161H-7628 type). Outer layers 2 oz, inner layers 1 oz.

```
F.Cu   2 oz  ─┐ 0.21 mm prepreg  → F.Cu loops return on In1
In1.Cu 1 oz  ─┘
              ~1.07 mm core
In2.Cu 1 oz  ─┐ 0.21 mm prepreg  → In2 routes return on the B.Cu GND pour
B.Cu   2 oz  ─┘
```

| Layer | Use |
|---|---|
| **F.Cu** (top, 2 oz) | Parts, the hot loops, the power pours, and short signals. |
| **In1.Cu** | **Solid GND plane. No tracks.** It is the return path directly under every hot loop and gate trace. A slot here under a converter breaks the layout. |
| **In2.Cu** | Power pours (VBUS, VBAT, SL_VOUT) and own-net heat islands under FET tabs. Also the gate-drive and signal routing layer. **Its reference plane is B.Cu** (0.21 mm away), not In1 (1.07 mm away). |
| **B.Cu** (bottom, 2 oz) | GND pour over the whole gap pad (x 2.5–91.5, y 11–57), with test-point pads. It is the reference for every In2 route, so keep it solid. No tracks under the hot parts (section 8) or under gate routes. |

## 5. Net classes (summary; full table in `net_classes.md`)

Widths are IPC-2221 at a 20 K rise on 2 oz outer copper, rounded up. Worst-case currents come from `docs/calcs`.

| Class | Worst case | Default width | Notes |
|---|---|---|---|
| PWR_BAT (VBAT, VBUS, battery inputs) | 15 A (spec), 11 A worst load | 4.2 mm | Use pours. Where F.Cu necks below 4.2 mm, add the same net on In2 with vias. 1 oz In2 alone would need ~14 mm, so it only supplements. |
| PWR_PV (PV_POS, PV−, MPPT_VIN1, MPPT_SW1) | 8.4 A, up to 46 V (77 V surge clamp) | 2.0 mm | High-voltage group (see below). |
| HV_SIG (MPPT_TG1, G1, BST1, SNB1, CSNIN; aux supply MCU_AUX_OR/VIN/SW/BST) | ≤ 0.6 A | 0.5 mm | Small nets at PV potential, or riding on SW1. High-voltage group. |
| PWR_MPPT (MPPT_SW2, MPPT_RSNS, MPPT_VOUT1) | 8.4 A | 2.0 mm | |
| PWR_SL (Starlink switch nodes, RS, output) | 8.6 A rms in L401 | 2.0 mm | |
| PWR_WP (Witty Pi output) | 3 A | 1.0 mm | |
| GATE | 1–2 A pulses | 0.4 mm | Short. Each gate runs next to its source/return (section 7). |
| SUPPLY | ≤ 0.5 A | 0.4 mm | +3V3, LDO and bias supplies. |
| SENSE | µA | 0.2 mm | Kelvin pairs (section 6). |
| Default | signals | 0.2 mm | I2C at 100 kHz, GPIO, dividers. Nothing fast on this board. |

**High-voltage group (PWR_PV + HV_SIG).** These nets need **0.5 mm** to any net outside the group, for tracks, pours,
vias, and pads against tracks and pours. Pad-to-pad gaps are set by placement and the library land patterns and
are excluded. This is a DRC rule in `dome_a.kicad_dru`.

**Vias.**
- Power vias are 0.8/0.4 mm. Plan for 1 A per via, so 12 vias where VBUS changes layer and 9 for PV.
- Signal vias are 0.6/0.3 mm.
- Factory minimums: 0.2 mm track/space on the outer layers (2 oz), 0.3 mm drill, 0.5 mm hole to hole.

## 6. Current-sense (Kelvin) connections, the most common mistake

Each shunt is measured by a separate pair of thin tracks. **Each sense track starts on the inner edge of its
shunt pad, as its own track, and must not touch the power pour anywhere else.**
- If the sense track joins the pour even a few mm away, the reading includes the pour's resistance and the
  current limit shifts.
- Run each pair side by side to its filter part, away from the switch nodes and the inductors.

| Shunt | Value | Tap: shunt pad → ends at | Feeds |
|---|---|---|---|
| R303 | 6 mΩ PV input | R303.1 → C309.1 → U301 pin 45 (one dedicated track; pin 46 and C308 may share it); R303.2 → R304.1 | LT8491 CSPIN (pin 45) / CSNIN |
| R313 | 5 mΩ switch current | R313.1 → R320.1; R313.2 → R321.1 | LT8491 CSP/CSN (pins 13/12) |
| R322 | 6 mΩ charger output | R322.1 → U301 pin 42; R322.2 → R323.1 | LT8491 CSPOUT/CSNOUT |
| R101 | 2 mΩ battery bus | R101.1 → R102.1; R101.2 → R103.1 | INA226 #1 (U103) |
| R404 | Starlink switch current | R404.1 → R418.1; R404.2 → R419.1 | LM5176 CS/CSG (pins 16/15). The R404 GND pad is also the LM5176 AGND/PGND star. |
| R420 | 8 mΩ Starlink output | R420.1 → R421.1 and R423.1; R420.2 → R422.1 and R424.1 | LM5176 ISNSP/N and INA226 #2 (U402) |

**Which edge.** The tap leaves the edge of the pad where no current flows in. For most shunts that is the
inner edge, facing the other pad, if the pours feed each pad from its outer side. Check each one against the
way your pour actually reaches the pad. **R313** is the likely exception: it stands upright between M3 and M2,
so if the RSNS pour reaches its RSNS pad from above, under the body, its taps must leave the **outer** edges
(RSNS bottom, GND top), with the GND tap leaving through a pour-free channel and a via.

**Pour keep-out.** The filter-resistor pads above sit on the power net in the schematic, so a pour would
otherwise swallow them. Give each one a small zone keep-out of the power net, so only its sense track reaches it.
**This includes GND.** R313.2 → R321.1 and R404.2 → R419.1 end on GND pads:
- no GND pour may touch R321.1 or R419.1, or their sense tracks;
- no via on those tracks may connect to In1 or B.Cu. Put a pour keep-out around each such via on every GND layer.

The other PV_POS loads (the dividers R305/R307/R309, D501 and C343) feed from the PV_POS pour, not from the
R303 → U301.45 sense track.

## 7. Block by block

### 7.1 MPPT (LT8491), x 44–94, y 0–44. Follow this one most closely.

Reference: LT8705 datasheet "Circuit Board Layout Checklist" and Fig. 13a. The LT8491 datasheet points to it.
The DC2703A demo board photo was also used. The details are in `docs/placement/mppt.md`.

- **Power row on F.Cu at y ≈ 13–19:** `COUT | M4 Q305 | M3 Q304 | R313 | M2 Q303 | M1 Q302 | CIN`.
  - Connect it as solid copper on F.Cu along the row:
    - CIN (C305–C307) VIN1 pads → M1 drain (MPPT_VIN1);
    - M1 source / M2 drain → SW1;
    - M2 and M3 sources → R313 bottom pad (MPPT_RSNS);
    - M3 drain / M4 source → SW2;
    - M4 drain → COUT (C319–C321) (MPPT_VOUT1).
  - R313 stands upright: its **RSNS pad is the bottom one** (65.8, 18.6) and its **GND pad is the top one** (65.8, 12.6).
    The R313 GND pad and the CIN/COUT GND pads go to In1 GND **right at the pads**, with at least 6 vias each.
- **Switch nodes (SW1, SW2):** as small as they can be.
  - Each runs about 4 mm down from the FET tab to its L301 pad (SW1 to L301.1 at (71.1, 28.1), SW2 to L301.2
    at (60.5, 28.1)).
  - Also reach the Schottkys D305 (SW1) and D306 (SW2), and the snubbers R318/C314 and R319/C315.
  - Thin (0.4 mm) branches also go to U301 pins 31 (SW1) and 29 (SW2), and to the boot caps C312.2 (SW1) and
    C313.2 (SW2).
  - No other net on F.Cu inside the SW copper. **No vias on SW copper:** SW stays on F.Cu only.
- **Gates:**
  - U301 pins TG1/BG1/TG2/BG2 → gate resistors R314–R317 → FET gates.
  - Each gate runs on F.Cu where there is room, otherwise on **In2** over a solid B.Cu GND, with no B.Cu tracks
    under it. It runs beside its return.
  - High-side gates (TG1, TG2) run beside their own SW node.
  - The M3/M4 gate pins face the rear, so their gate traces are the long ones (about 36 mm).
  - The U301 exposed pad gets a via array to In1 and B.Cu.
- **Kelvin:** R313, R303 and R322 per section 6. Run the CSP/CSN pair on In2, away from the L301 footprint,
  into the filter at U301's right side.
- **PV input (rear strip):** J301 → F301 → PV_POS, with D301 (TVS) and C301–C303. PV− (PV_CONN_N) goes
  J301.2 → Q301 drain.
  - **PV_CONN_N is not GND.** Keep it a separate pour. GND starts at the Q301 sources.
  - Give F301, Q301 and R303 each a ≥ 2 cm² pour of their own net on F.Cu and In2. They sit off the gap pad
    and cool through copper.
- **Charger output:** MPPT_VOUT1 → R322 → VBUS at the left edge of the block (x ≈ 44, y 23–29), then into the
  VBUS spine (7.2).
- **PV_POS also feeds** C343 (bottom left, 50.5, 38.4), U301 pins 45/46 (through C308/C309), the divider
  R305/R307/R309 and D501 (aux supply). The heavy current is only J301 → R303. The rest carry mA and can use
  thin tracks (keep the 0.5 mm spacing).

### 7.2 Battery bus (power_in), x 0–44, y 0–20

- **J101** is on the rear tab, right angle. Pins: 1/5 B+, 4/8 A+, 2/3/6/7 GND; pad table in `power_pads.md`.
  - Every J101 pin needs a ≥ 3 mm pour connection.
  - Use thermal spokes on J101 pins, 4 spokes at 0.8 mm minimum, so they can be soldered on 2 oz copper.
- **A path:** J101 A+ → F101 → Q101 sources → Q101 drain = VBAT → R101 top pad.
  **B path:** J101 B+ → F102 → Q102 → VBAT.
  - These are 15 A pours on F.Cu (≥ 4.2 mm), with In2 copper of the same net where they narrow.
  - F101 and Q101 sit off the gap pad, so give them ≥ 2 cm² of own-net copper.
- **R101** (2 mΩ) is the only path from VBAT to VBUS. Kelvin to U103 per section 6.
- **VBUS spine:** from the R101 bottom pad (33.5, 19.0), VBUS must reach three places:
  - (a) the Starlink input caps C413/C415 just below (x 24–33, y 21–25);
  - (b) the charger output at x ≈ 44, y 23–29;
  - (c) Q201 (Witty switch) at (6.4, 45–47).
  - Use an F.Cu pour where there is room. **Mirror it on In2 along y 14–22 from x 6 to x 47**, because U103
    and D101 take the top layer there. Stitch with ≥ 12 vias at each end.
  - The thin VBUS branches are fine as 0.4 mm tracks: the supervisor divider, TP102, D501 (aux), and F501
    (LED ring feed).
- **Gates:** each LM74500 (U101/U102) gate goes to its FET pin 4 (Q101 at (32.1, 4.9), Q102). Run it on In2
  next to the source.

### 7.3 Starlink 15 V (LM5176), x 0–44, y 20–66

Reference: LM5176 datasheet (SNVSAI1D) section 10, Fig. 10-1. Details in `docs/placement/starlink.md`.

- **FET column at x 19.8:** Q401 (QH1) / Q402 (QL1) / Q404 (QL2) / Q403 (QH2), top to bottom.
  - The SW nodes face L401 (left, x 9.5). VIN, RS and VOUT face right.
  - Buck loop: C413–C417 → Q401 → SW1 → Q402 → R404. Boost loop: Q404 → R404 → GND → C420–C423 → Q403.
  - Keep both loops on F.Cu inside x 17–31, as placed. Put GND vias to In1 at every CIN/COUT GND pad and at
    the R404 GND pad.
- **SW1/SW2 power copper:** Q401 source pins and the Q402 tab (x 16.5–21) → L401.1 (9.5, 31.15); Q403 source pins
  and the Q404 tab → L401.2 (9.5, 42.25). The area between the FETs and L401 (x 11–17) holds no other net.
  - Thin branches go to U401 pins 28 (SW1) and 18 (SW2), and to the boot caps C405.2 (SW1) and C406.2 (SW2).
  - No vias on SW copper.
- **High-side gates HO1/HO2 are long** (HO1 about 35 mm, from R414 at (34.2, 41.85) to Q401 pin 4 at (16.9, 25.1)).
  Route each one on In2 over solid B.Cu GND, paired with its own SW return.
- **Output:** SL_VOUT (Q403 drain, C420–C425) → R420 → SL_VLOAD (C427/C428) → F401 → SL_OUT → J401 pins 1/4.
  Use PWR_SL width; D405 sits on SL_OUT. J401 pin 3 is the Witty Pi output, from F201.
- **Exposed pad:** U401's footprint already carries 19 vias in its exposed pad. Add none.

### 7.4 Witty Pi output (witty_out), x 0–44, y 40–66

VBUS → Q201 (P-FET) → WPOUT_SW → F201 → WPOUT_VOUT → J401 pin 3. 1.0 mm is enough (3 A). Q201 needs a
drain pour of ≥ 1 cm².

**VBUS reaches Q201 at (6.4, 45–47) down the left edge.** Run it on In2 as a ≥ 2 mm strip at x 0.5–4, from the
VBUS spine (y ≈ 20) to y 47. On F.Cu, L401 and C418 block the edge. C418 (VBUS, DNP bulk) sits on the way.

### 7.5 MCU and aux supply (mcu), x 44–94, y 44–66

- **LM5169P (U502) buck:** keep the C503 → U502 VIN/GND loop tight. The SW node (U502.8 → L501, with C504)
  should be tiny. FB is taken from the output side of L501, away from SW. U502's GND pad gets vias to In1.
- **MCU, buffers, connectors:** ordinary 0.2 mm routing. I2C at 100 kHz and slow GPIO; no length matching.
  Keep the Pi-link lines (J501) away from L501.
- **Exits** to the other blocks are listed in `docs/placement/mcu.md` ("Cross-region exits").

## 8. Heat and the bottom layer

From `docs/heat_plan.md`:
- **Vias only ever join copper of the same net.**
- **GND exposed pads** (U301 pin 65, U502 pin 9): via array to In1 and B.Cu. U401 already has 19 vias in its
  footprint.
- **DC-net FET tabs** (Q302 VIN1, Q305 VOUT1, Q401 VBUS, Q403 SL_VOUT, Q101/Q102 VBAT, Q201 WPOUT_SW): 0.3 mm vias at
  1 mm pitch into an **own-net In2 island** under the part. In2 sits 0.21 mm above the B.Cu GND pour, so the heat
  crosses that thin prepreg into B.Cu and the gap pad. Tent them or plug them, so solder does not wick into them.
- **Switch-node copper gets no vias:** Q303, Q304, Q402, Q404 tabs and the L301/L401 pads. They cool through F.Cu
  spreading. Q303 (0.55 W) is the warmest, at about +25 K.
- **GND entry points need their own copper:**
  - J101 GND pins 2/3/6/7: F.Cu GND pour with ≥ 15 vias (15 A).
  - Q301 sources: GND pour with ≥ 9 vias (8.4 A PV return).
  - J401 GND pins: ≥ 9 vias.
- **Sense resistors with real loss:** R322 (0.38 W), R101, R313, R404, R420. Give each pad ≥ 1 cm² of own-net copper.
- **B.Cu stays a flat GND pour under the hot parts.** No B.Cu tracks under Q302–Q305, L301, R313, R322, R318,
  Q401–Q404, L401, R404, R420, U301 or U401. Elsewhere under the gap pad, short B.Cu jumps are OK, but the
  fewer the better.
- Test points on B.Cu sit inside the GND pour with normal clearance.

## 9. Done means

1. `kicad-cli pcb drc --schematic-parity --severity-all` gives **0 errors, 0 warnings that are not explained,
   0 unconnected items, and 0 parity issues**. One warning is expected: "DRU canary" on H1. It proves the
   custom rules loaded, because KiCad silently ignores the whole rule file if one rule is malformed.
   **The board as we send it also shows these warnings. They are not faults; please clear them as part of the job:**
   - **About 420 silkscreen warnings** (overlap, over copper, clipped by the edge). These are reference designators
     on a dense board. Move, shrink or hide them. Keep J101, J301, J302, J401, J501, J502, J504, the test points
     and pin-1 marks readable.
   - **2 padstack warnings on J502**: its two plastic-peg holes are drawn as plated pads with no copper. Make
     them non-plated (NPTH), same size and position.
   - **499 unconnected items**: that is the routing itself.
2. Every Kelvin tap in section 6 meets its rule: own track, from the pad edge where no current flows in, no other contact with the pour.
3. In1 has no tracks and no slots under the two converters.
4. No B.Cu track under the parts listed in section 8.
5. Power copper meets each net's class width, or is a pour at least that wide, along the main current path.
6. Our build re-runs its own gates: `make` (ERC, pins, netlist parity, placement, 3D heights), plus the routing
   audit `scripts/check_route.py` (Kelvin, keep-outs, In1 clean, B.Cu keep-outs, class widths, via counts).

## 10. Questions we expect

- **"Can I move this cap 1 mm?"** Probably yes, but tell us and we change it in the source. Do not do it only in
  the `.kicad_pcb`.
- **"There is no room for the 4.2 mm VBUS pour."** Use In2 in parallel with enough vias. That is the plan in 7.2.
- **"Why 0.5 mm around PV?"** PV is up to 46 V, with surges clamped at 77 V, in a humid tropical forest. The
  IPC minimum under solder mask is 0.13 mm; we keep margin.

## 11. What to send back

1. `kicad/dome_a.kicad_pcb` with your copper (tracks, vias, zones), the silkscreen cleaned up, and the J502
   peg holes made NPTH.
2. **Polarity labels on the silkscreen** next to the power connectors:
   - J101: `B+` at pins 1/5, `GND` at 2/6/3/7, `BAT+` at 4/8;
   - J301: `PV+` at pin 1, `PV-` at pin 2;
   - J401: `SL 15V` at 1/4, `WITTY+` at 3;
   - J302: `NTC`.
3. **Factory files from the routed board, for JLCPCB:**
   - Gerbers;
   - drill files;
   - the pick-and-place (CPL) file, top side only;
   - no BOM: we generate it from the schematic;
   - JLC settings: 4 layers, 1.6 mm, 2 oz outer / 1 oz inner, JLC04161H-7628, via tenting or plugging as in section 8.
4. **A short list** of any part you had to move (ref, from, to, why), and any rule you could not meet.
5. **An IPC-2152 check** (any calculator is fine) for the battery, PV, MPPT-out and Starlink paths, at the widths
   you used.

We re-run our own gates on what you send (section 9, item 6) before we pay or order. **Target turnaround: 4 working
days or less.** The board has to be built and tested before a demo on about 23 Nov 2026.
