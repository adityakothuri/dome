# Dome A power board: summary for the team

Date: 3 November 2026. Written for a non-engineer reader.

## What the board does

The Dome is a solar-powered wildlife station that mounts on the back of a Starlink Mini satellite dish. This board is its power centre. It does five jobs:

1. **Charges the batteries from solar panels.** It squeezes the most power out of the panels (this is called MPPT) and charges the lithium iron phosphate batteries safely.
2. **Powers the Raspberry Pi computer**, through a small add-on board called the Witty Pi, which handles the Pi's on/off and clock.
3. **Powers the Starlink Mini** at a steady 15 volts, even as the batteries run down.
4. **Protects everything.** It survives a battery plugged in backwards, cuts the loads before the batteries are drained too far, and has fuses on every output.
5. **Reads the environment.** A tiny separate sensor board measures temperature, humidity, pressure and air quality.

It replaces three off-the-shelf boxes used in Microsoft's SPARROW station: a Victron charge controller, a relay board and a sensor board.

The station runs on **three battery packs**: one inside the main unit and two that slide on the sides. Together they hold about 252 watt-hours.

## Where it stands today

| Step | Status |
|---|---|
| Circuit design (schematic) | **Done and checked.** Automated checks are clean, and two independent reviews went through every chip pin by pin. Nothing is miswired |
| Part placement on the board | **Done.** It fits the enclosure exactly (checked against the 3D enclosure model) |
| Fit in the P1 enclosure | **Checked twice**, the second time by measuring real distances, including plugs and cables. Re-checked after CAD revs 7 and 8. Nearest neighbour: the battery, 4.1 mm above the tallest part (FIT_CHECK.md) |
| Sensor board | **For TEDx: two off-the-shelf Qwiic boards** (BME688, SHTC3), about $40. Our own breakout comes later |
| Package for the routing house | **Ready:** `release/Dome_A_routing_handoff_2026-11-03.zip`, rebuilt 3 Nov from the final design. It passes the routing house's own acceptance check (0 errors, 0 mismatches) |
| Copper wiring between parts (routing) | **Not started. Being outsourced** |
| Ordering, building, testing | Waiting on routing |

This audit found and fixed:
- a wrong resistor part number;
- two parts that are out of stock;
- a capacitor that was too small;
- a charger setting that would have kept the batteries at full voltage all the time.

## Three things that must happen for the demo

1. **Buy the solar charger chip now.** Only one is left at the board maker (JLCPCB). Order about 6 from Analog Devices, Digi-Key or Mouser and send them to JLCPCB. This is the item most likely to delay everything.
2. **Program the charger chip once per board** on the bench before the demo. It takes about 15 minutes with a small USB adapter, and the steps are written down in BRINGUP.md. A new chip does not charge until this is done.
3. **Send the routing package** and agree a turnaround of 4 working days or less. The four design questions are settled:
   - charge current lowered to suit the packs;
   - the board now starts from batteries alone;
   - a surge protector goes in the Witty Pi cable;
   - the battery wake option is left for the field version.

## Timeline

| Step | Typical time | Running total |
|---|---|---|
| Questions answered, changes applied | done | day 0 |
| Outsourced routing | 3-7 days | day 4-8 |
| Our check of the routed board | 1 day | day 5-9 |
| JLCPCB 4-layer heavy copper boards + assembly | 6-10 days | day 11-19 |
| Express shipping | 3-5 days | day 14-24 |
| Bench bring-up and demo setup | 2-3 days | day 16-27 |

**The demo is about 20 days away. The fast end fits; the slow end does not.** So we recommend building a simple **backup power harness** now, from off-the-shelf parts (about $50-100, details in BRINGUP.md section 9). It runs the Pi and Starlink straight from the batteries. With it, the demo happens even if the board is late.

## Cost

These are estimates. Exact quotes come after routing.

| Item | Per board | Order of 5 boards |
|---|---|---|
| Parts (JLCPCB/LCSC prices, 1-piece) | about $88 | about $440 |
| JLCPCB one-time setup for about 125 non-standard parts ($3 each) | | about $375 |
| Bare boards, 4 layers, heavy copper, 94 x 66 mm (estimate, not quoted) | | about $100-200 |
| Assembly labour and shipping (estimate) | | about $100-200 |
| Sensor breakout boards (small, 2 layers) | | about $30-50 |
| **Total, 5 boards** | | **about $1,050-1,250** |

The charger chip is about $20 of each board's $88. Order 5 boards so that one damaged board does not stop the demo.

## Known limits of this prototype

- **No firmware yet** for the board's small control chip. Without it the board is still safe: the Pi and Starlink simply stay on whenever the batteries are healthy. But the Pi cannot switch Starlink off, and the board does not report battery data. Simple firmware can be added later over the Pi.
- **Runtime without sun:** about 5 hours with Starlink and the Pi both on, or about 28 hours with Starlink off. For the stage, a bench power supply plugged into the solar input keeps everything running and shows charging live.
- **Battery docking rule:** only connect a side pack when it is charged to about the same level as the others (all full is easiest). Docking an empty pack onto full ones can blow its fuse, and the fuse inside a side pack cannot be replaced without opening it.
- **Solar panels:** SPARROW's panels, wired two in series, give too much voltage on cold mornings for this board. For the field, wire them in parallel. Indoors at TEDx this does not matter.
- **Heat** has only been estimated, not measured. It is fine for an indoor demo; we will measure it at bring-up.

## What changes for the Congo field version

- **Firmware:** low-voltage cut-off for Starlink, Pi control of Starlink, battery telemetry in Victron format, and the charger settings stored by the board itself.
- **Batteries:** the custom 97 Wh packs (8 cells of 3.8 Ah) instead of the 84 Wh prototype packs. A charge-current resistor check goes with that.
- **Panels:** wired in parallel, or a lower-voltage panel, plus the external lightning arrester on the solar cable.
- **Protection:** decide on the battery "wake" circuit (Q4) after a bench test, and add precharge or soft-start for docking packs.
- **Environment:**
  - conformal coating for the rainforest humidity, with keep-out areas on the connectors and sensor openings;
  - a 24-hour soak test;
  - hot-box testing at 60 °C, since the gap pad in this enclosure is thicker than first planned.
- **Spec clean-up:** update the design spec to the real batteries, connectors and heat path.

## Where to find the details

| File | What's in it |
|---|---|
| `audit/AUDIT_REPORT.md` | Full engineering audit: verdict, requirements, every issue, changes made |
| `audit/POWER_BUDGET.md` | Power, runtime, charging, and the current in every connector and fuse |
| `audit/INTERFACE_SHEET.md` | How the board fits the enclosure: holes, connectors, heights, cables |
| `audit/BRINGUP.md` | Step-by-step first power-up, charger programming, demo setup, backup harness, travel |
| `audit/FIT_CHECK.md` | Measured fit of the board, its plugs and cables inside A |
| `audit/OPEN_QUESTIONS.md` | Decisions only Adi can make |
