# Dome A board: the plan (3 Dec 2026)

**Status: netlist frozen, floorplan frozen. Ready for your Gate 1 signature, with the exceptions below.**
Branch `overnight/2026-12-01` in `~/dome-a-pcb`. Nothing pushed, merged or ordered.

## The board in plain words
One 4-layer board shaped like a U around the Pi 5. Solar comes in on the right leg, the Pi connects on the left leg, and every battery and output plug sits along the lower edge. The Pi 5 is the only computer: it switches everything on and off, and with the Pi off everything except the Pi's own 5 V stays off.

| Block | What it does |
|---|---|
| Solar input + MPPT charger (BQ25756) | 2 x 100 W panels charge all four packs; safe with no software (about 2.2 A, 13.5 V) |
| 4 battery inputs (2 A packs, 2 docks) | each: plug, 10 A fuse, crowbar diode, ideal diodes so **no pack can charge another** |
| Battery monitor | shunt + INA228 on the battery bus, a second INA228 on the charge current |
| Pi 5 V supply (TPS56837) | on by itself above 11.85 V, off below 10.44 V (hardware), so the Pi's alarm can wake it |
| Starlink switch (BTG7016A) | dish on / off from the Pi, trips on a fault, never holds more than 6.7 A |
| AudioMoth USB port | power switch from the Pi + USB data |
| Power button + LED ring | wired to the Pi's own power pads: press to wake, press to shut down |
| Inside humidity sensor | SHT40 |

**390 parts** (was 699). 4 layers, 1.6 mm, 2 oz outer copper.

## Floorplan
![floorplan](../out/FINAL_floorplan.png)

- **Band depth 95 mm.** Enclosure A grows 1 mm (A = 238.6 mm long). 94 mm does not fit: one screw post collides with the battery monitor block.
- Every part, plug, screw post and enclosure boss fits (all placement checks pass, 32 of 36 overall). Four posts move by under 5 mm.
- The 4 open checks are copper-routing items, solved when the board is routed (inner layer 1 is solid ground): Starlink feed and Pi 5 V a bit long, two signal lanes not drawn.
- Full positions for the enclosure: `state/placement/FINAL_HANDOFF.md`.

## What the Pi software must do
Set `POWER_OFF_ON_HALT=1` and an RTC wake alarm before every halt; write the charger settings each wake; wake in daylight so the docks charge; start the dish only on a bank above 11 V; shut down cleanly before 10.4 V. Details: `state/ARCHITECTURE_V6.md`.

## Exceptions to sign (my pick in brackets)
1. Your cuts (D-029: no second computer, no port switches, fuse + crowbar, one Starlink switch) and D-030 (keep the button, drop the HAT chip) reached me relayed. **[confirm]**
2. Pi 5 V is on whenever the battery is above 11.85 V. **[accept]**
3. A Pi that halts without setting its alarm stays off until someone presses the button. **[accept]**
4. Dock packs charge only while the Pi is awake; their temperature limit is in software. **[accept]**
5. A reversed pack blows its fuse (site visit); parts at risk listed in `state/calcs/reversed_pack_v6.md` section 6. **[accept]**
6. A dish fault of 10 to 17 A can blow a pack fuse before the Starlink switch trips. **[accept]**
7. The battery plugs (9.5 A contacts) are below what the 10 A fuse holds; the pack's own 7 A protection covers it. **[accept]**
8. Nothing limits current between the fuses and the loads: a partial short in that copper is not caught below the fuse rating. **[accept]**
9. 36 capacitors on battery nets stay standard (no crack-resistant part in stock); placed 5 mm from posts and edges. **[accept]**
10. The Pi supply's inductor runs hot (134 C vs 125 C) only if the Pi overloads its supply. **[accept]**
11. A charger software bug could push 20 A on its 8.5 A rail: the Pi software must never set it above 8 A. **[accept]**
12. Pi harness: 2.5 A per 5 V contact in normal use (rated 3 A), 4.9 A only at the supply's overload limit. **[accept]**
13. One A pack too hot, too cold or unplugged pauses charging for all packs. **[accept]**
14. Standby draw 0.7 to 1.1 mA (isolation controllers). **[accept]**
15. With the Pi always on and the dish on the spec's schedule, the station does not survive dull days (589 Wh/day): the Pi and dish must run on a schedule. **[accept]**
16. 38 rule findings stay open; each is one of the items above or a missing datasheet figure. **[accept]**

## Buy now (you place every order)
- **Infineon BTG7016A-1EPW, at least 15** (only 70 in stock at JLC).
- **TI BQ25756EVM**, for one bench afternoon: does the charger start a flat bank with no software.
- **Raspberry Pi RTC battery** for the Pi's J5 (keeps the clock through power cuts).
- Check the panel button (E-Switch PV0) is the **momentary** version.

## Bench tests owed (before or right after boards arrive)
Charger start on a flat bank (EVM); dish start-up through the BTG7016A; button through the harness to the Pi's J2 pads; a pack plug cannot fit the Starlink header; one sacrificial board with a reversed pack; two real packs at different charge on the bus.

## Schedule to Dec 5
| Day | Step |
|---|---|
| Dec 3 | you sign this page; schematic capture starts (from the frozen netlist, one sheet per block, checked pin for pin) |
| Dec 4 | schematic done and checked; parts placed in KiCad from this floorplan |
| Dec 5 | routing (power first), design-rule check clean, JLCPCB files ready for your order |

This is tight: it holds only if each step passes first time. If a step slips, I tell you the same day with the cut that saves it.

## Signature (copy into `state/DECISIONS.md`)
`Gate 1 signed by Adi, ____ Dec 2026. Exceptions accepted: 1 to 16 / except: ____`
