# Build report: checkpoint 2 (2026-10-29)

Built with `make` (KiCad 10.0.7). Sources: `design/board.yaml`, `design/blocks/*.yaml`,
`design/breakout.yaml`. All KiCad files are generated.

## Gates

| Gate | Main board (dome_a) | Sensor breakout (dome_sensor) |
|---|---|---|
| ERC (`kicad-cli sch erc --severity-all`) | **0 errors, 0 warnings, 0 waivers** | **0 / 0 / 0** |
| Symbol pins vs footprint pads (`check_pins.py`) | **349 parts, 0 mismatches** | **10 parts, 0 mismatches** |
| KiCad netlist vs YAML (`check_netlist.py`) | **170 nets, 0 missing, 0 extra** | **4 nets, 0 / 0** |
| Placement feasibility (`feasibility.py`) | **FAIL: 132 % courtyard fill** (target below about 70 %) | not run (board size set at checkpoint 3) |

## Contents

| Sheet | Parts | Reference design |
|---|---|---|
| power_in: battery and B-bus inputs, polarity, INA226 #1, supervisor | 50 | LM74500-Q1 DS application, TPS3701 DS Fig. 22, INA226 DS |
| witty_out: Witty Pi supply output | 17 | Discrete P-FET switch (original glue) |
| mppt: LT8491 MPPT charger | 131 | LT8491 DS Rev 0 TA03 (p. 82) + DC2703A |
| starlink: LM5176 15 V / 5 A | 79 | LM5176 DS design procedure + LM5176EVM-HP |
| mcu: STM32G031, LM5169P aux supply, Pi interface, LED, Qwiic | 81 | ST DS, LM5169 DS design procedure, TCA9803/AXC4T774 DS |
| sensor_breakout (separate board) | 12 | SparkFun BME688 / SHTC3 Qwiic (CC BY-SA 4.0) |

Outputs:
- schematic PDFs: `out/dome_a_schematic.pdf`, `out/dome_sensor_schematic.pdf`;
- BOM drafts: `out/bom_draft_*.csv`;
- generated docs: `docs/pin_map.md`, `i2c_map.md`, `connector_table.md`, `block_diagram.md`, `feasibility.md`;
- written docs: `docs/power_tree.md`, `docs/calcs/*.md`, `docs/connectors.md`, `docs/library_audit.md`, `docs/review_checkpoint2.md`.

## Open before checkpoint 3

1. **Board area** (feasibility gate fails); see the decision list in the checkpoint
   summary.
2. Review H2: reversed-pack hot-plug onto a live bus.
3. Fuse family and the PV damping capacitor (review M2–M4), and M5 FET re-pick.
4. Unverified heights: the Mini-Fit Jr mated height (estimated 12.5–13 mm against the
   14 mm limit) and the VH mated height.
5. The LM5169P is down to 197 in stock; the LM5164 is the pin-compatible alternate.
