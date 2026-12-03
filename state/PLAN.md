# Dome A board: the plan (3 Dec 2026, netlist V7)

**Status: netlist V7 (simplified). Floorplan still sized for V6 (`state/placement/BLOCK_SIZES_V7.md` has the new part sums). Waiting for your Gate 1 signature, with the exceptions below.**
Branch `overnight/2026-12-01` in `~/dome-a-pcb`. Nothing pushed, merged or ordered.

## The board in plain words
One 4-layer board shaped like a U around the Pi 5. Solar comes in on the right leg, the Pi connects on the left leg, and every battery and output plug sits along the lower edge. The Pi 5 is the only computer: it switches everything on and off, and with the Pi off everything except the Pi's own 5 V stays off.

| Block | What it does |
|---|---|
| Solar input + MPPT charger (BQ25756) | 2 x 100 W panels charge the packs; safe with no software (about 2.2 A, 13.5 V) |
| 2 A packs | each: plug, 10 A fuse, crowbar diode, ideal diodes so **no pack can charge another**; charged whenever the sun is up |
| 2 docks | the same, and the dock's charge switch (LM74800) is **really off unless the Pi turns it on**, only inside the wing's temperature window |
| Battery monitor | shunt + INA228 on the battery bus (the charger reports its own charge current) |
| Pi 5 V supply (TPS56837) | on by itself above 11.85 V, off below 10.44 V (hardware), so the Pi's alarm can wake it |
| Starlink switch (BTG7016A) | dish on / off from the Pi, trips on a fault, never holds more than 6.7 A |
| AudioMoth USB port | power switch from the Pi + USB data |
| Power button + LED ring | wired to the Pi's own power pads: press to wake, press to shut down |

**363 parts, 339 fitted** (V6: 390 / 364; first draft 699). 4 layers, 1.6 mm, 2 oz outer copper.
V7 cut: load disconnect, second current monitor, I2C isolator, five unread pull-ups, humidity sensor, 8 A charge-current switch. V7 fixed: the dock charge switch now blocks when off (it did not).

## What the Pi software must do
Set `POWER_OFF_ON_HALT=1` and an RTC wake alarm before every halt; write the charger settings each wake (8 A only by register, never more); read charge current and status from the charger's registers; turn a dock's charge line on only with that wing's NTC in 0 to 45 C, and wake in daylight so the docks charge; start the dish only on a bank above 11 V; shut down cleanly before 10.4 V. Details: `state/ARCHITECTURE_V7.md`.

## Exceptions to sign (my pick in brackets)
1. Your cuts (D-029, D-030) reached me relayed; my picks D-031 to D-035 (stack-up, dock switch, V7 cuts incl. the isolator you had kept, Pi 5 V set point, parts) are mine. **[confirm]**
2. Pi 5 V is on whenever the battery is above 11.85 V. **[accept]**
3. A Pi that halts without setting its alarm stays off until someone presses the button. **[accept]**
4. Dock packs charge only while the Pi is awake; their temperature limit is the Pi software reading the wing NTC (works now: the switch blocks when off). A Pi hung with the line high keeps charging. **[accept]**
5. A reversed pack blows its fuse (site visit). Parts at risk on the way: an A pack's charge FET and the charger's sense pins; a dock's LM74800 OUT pin (`calcs/reversed_pack_v6.md` 3b, 6). **[accept]**
6. A dish fault of 10 to 17 A can blow a pack fuse before the Starlink switch trips. **[accept]**
7. The battery and dock plugs (9.5 A and 10 A derated contacts) are below what the 10 A fuse holds; the pack's own 7 A protection covers it. **[accept]**
8. Nothing limits current between the fuses and the loads (V7: no load disconnect either): a partial short there is not caught below the fuse rating. **[accept]**
9. 34 capacitors on battery nets stay standard (no crack-resistant part in stock); placed 5 mm from posts and edges. **[accept]**
10. The Pi supply's inductor runs hot (134 C vs 125 C) only if the Pi overloads its supply. **[accept]**
11. Charging above 2.2 A needs the Pi's register write (no hardware 8 A option any more); a software bug could push 20 A on the 8.5 A rail: never set above 8 A. **[accept]**
12. Pi harness: 2.5 A per 5 V contact in normal use (rated 3 A), 4.9 A only at the supply's overload limit. **[accept]**
13. One A pack too hot, too cold or unplugged pauses charging for all packs. **[accept]**
14. Standby draw about 0.66 to 1.04 mA (V7: about 45 uA less, `calcs/pack_isolation_v7.md` 4). **[accept]**
15. With the Pi always on and the dish on the spec's schedule, the station does not survive dull days: the Pi and dish must run on a schedule. **[accept]**
16. Pi 5 V is set inside your +/-2 % (5.02 to 5.19 V); in the worst corner at a full 5 A the Pi may flag under-voltage (4.83 V at its pins). Alternative: 5.16 V, inside the Pi's limits but 47 mV over your +/-2 %. **[accept the +/-2 %]**
17. Charger voltage is +/-0.7 % (chip +/-0.5 % plus resistors), not the +/-0.5 % of PWR-002: hold 13.38 to 13.57 V, absorb 14.10 to 14.31 V. **[accept]**
18. Solar-side capacitors sit at 87 % of rating during a surge clamp (polymers) and 52 % at cold open-circuit voltage (ceramics), over the 80 % / 50 % rules; the surge clamp also tops the charger's 85 V rating at full pulse. **[accept]**
19. The LED-ring resistors R1701 / R1702 wait for the PV0 button datasheet (footprints drawn, values at bring-up). **[accept]**
20. 31 rule findings stay open, each one of the items above: charger voltage 2 (17), solar capacitors 18 (18), LED values 2 (19), plug ratings 3 (7, 12), standard capacitors 6 groups (9). **[accept]**

## Buy now (you place every order)
- **Infineon BTG7016A-1EPW, at least 15** (only 70 in stock at JLC).
- **Yageo RT0603BRD0724K6L (24.6 k 0.1 %, LCSC C861250): only 15 in stock**; 5 boards need 5: buy now or consign.
- **TI BQ25756EVM**, for one bench afternoon: does the charger start a flat bank with no software.
- **Raspberry Pi RTC battery** for the Pi's J5.
- Check the panel button (E-Switch PV0) is the **momentary** version.
- Hand-fit (no JLC listing): Pi harness header J1001 (Molex 43045-2001), PV header J201 (39-30-1060), the Mini-Fit battery and dock headers, the fuse holders.

## Bench tests owed
Charger start on a flat bank (EVM); dock switch off: header dead at 14.4 V on the charger rail; dish start-up through the BTG7016A; button through the harness to the Pi's J2 pads; a pack plug cannot fit the Starlink header; one sacrificial board with a reversed pack; two real packs at different charge on the bus.

## Schedule to Dec 5
| Day | Step |
|---|---|
| Dec 3 | V7 netlist done; you sign this page |
| Dec 4 | floorplan shrunk to V7 sizes; schematic capture (one sheet per block, checked pin for pin) |
| Dec 5 | placement and routing (power first), design-rule check clean, JLCPCB files ready for your order |

**Slip:** V7 took Dec 3; capture moves to Dec 4 and placement + routing share Dec 5. That holds only if each step passes first time. The calc checks for trace widths, thermal and protection coordination still name V6 parts and must be re-run first thing Dec 4.

## Signature (copy into `state/DECISIONS.md`)
`Gate 1 signed by Adi, ____ Dec 2026. Exceptions accepted: 1 to 20 / except: ____`
