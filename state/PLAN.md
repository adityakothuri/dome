# Dome A board: the plan (3 Dec 2026, netlist V7)

**Status: netlist V7 (simplified), calcs re-run on V7 (3 Dec: trace widths, thermal, protection coordination, charger, Pi rail). Bus widths for the floorplan: `state/calcs/bus_widths_v7.md`. Waiting for your Gate 1 signature, with the exceptions below.**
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

**364 parts, 340 fitted** (V6: 390 / 364; first draft 699; +1 for the R109 pair, D-036). 4 layers, 1.6 mm, 2 oz outer copper.
V7 cut: load disconnect, second current monitor, I2C isolator, five unread pull-ups, humidity sensor, 8 A charge-current switch. V7 fixed: the dock charge switch now blocks when off (it did not).

## What the Pi software must do
Set `POWER_OFF_ON_HALT=1` and an RTC wake alarm before every halt; write the charger settings each wake (8 A only by register, never more); read charge current and status from the charger's registers; turn a dock's charge line on only with that wing's NTC in 0 to 45 C, and wake in daylight so the docks charge; start the dish only on a bank above 11 V; shut down cleanly before 10.4 V. Details: `state/ARCHITECTURE_V7.md`.

## Exceptions to sign (re-checked 3 Dec 2026 on netlist V7 with the calcs re-run; my pick in brackets)
Each line: what stays, the number, and why it is not designed out simply.
1. **My picks, not yours:** D-031 to D-038 (stack-up, dock switch, V7 cuts incl. the isolator you had kept, Pi set point and harness re-pin, parts, R109 pair). Your cuts D-029 / D-030 reached me relayed. Only you can sign them. **[confirm]**
2. **Pi 5 V is on whenever the bank is above 11.85 V** (off below 10.44 V). The Pi's RTC alarm can only wake a powered Pi; switching it off needs a second controller (cut in D-029). **[accept]**
3. **A Pi that halts without setting its alarm stays off until the button is pressed.** The fix is a hardware wake timer, a new block you cut. **[accept]**
4. **Docks charge only while the Pi is awake; their 0 to 45 C limit is Pi software** reading the wing NTC (the switch now really blocks when off). A Pi hung with the line high keeps charging. A hardware temperature gate per dock is a new comparator block. **[accept]**
5. **A reversed pack blows its 10 A fuse** (site visit). On the way it can damage an A pack's charge FET, the charger's sense pins, or a dock LM74800 OUT pin (-7.3 V against -0.3 V). Blocking it needs a reverse FET per pack: four more power stages. **[accept]**
6. **A dish fault of 12 to 17 A (45 C air; 10 to 17 A at 70 C) can blow an A pack fuse before the Starlink switch trips** (fuse minimum 0.75 s against the switch's 2 to 7.5 s). A faster trip needs a lower switch threshold, and the dish start-up current is not on file. **[accept]**
7. **Pack plugs below the fuse:** the A pack headers carry 9.5 A, the 10 A fuse holds 10.7 A at 45 C; the dock headers hold it (12.5 A) but run 111 % of their 80 % figure. The pack's own 7 A protection covers it. A 7.5 A fuse would carry the pack's 7 A limit at 96 % of its 45 C rating (rule: 80 %); bigger pins mean new pack leads. **[accept]**
8. **Nothing limits current between the fuses and the loads:** a partial short on the bank copper can draw up to 44 A at night (52 A in sun) without opening a fuse. The cure is a current limiter (eFuse) in the bus: a new power stage (V7 cut even the load disconnect, which never limited current). **[accept]**
9. **34 capacitors on battery nets stay standard termination:** no crack-resistant part in those values at JLC. Placed 5 mm from posts and edges. **[accept]**
10. **The Pi inductor L1001 reaches 134 C (limit 125 C) only if the Pi holds its supply just under the 9.8 A limit.** Sunlord's own figures give 98 to 112 C; I keep the pessimistic number. No stocked 3.3 uH part one size up exists (searched 3 Dec: MWSA1205S 85 in stock; SRP1265A, IHLP5050 not listed). **[accept]**
11. **Charging above 2.2 A needs the Pi's register write; a software bug can command 20 A** into an 8.5 A rail and through one dock's FET pair (12 A rated). A hardware 8 A ceiling is the part you cut (D-033). Rule: never set ICHG above 8 A. **[accept]**
12. **Pi harness 5 V contacts:** 2.5 A each at 5 A (rated 3.5 A at the board, 3 A at the Pi end), 4.9 A each only if the Pi overloads its supply. The Pi has two 5 V pins, so more circuits cannot help. **[accept]**
13. **One A pack too hot, too cold or unplugged pauses charging for all packs.** The charger has one temperature input. **[accept]**
14. **Standby draw about 0.66 to 1.04 mA** (mostly the eight discharge-diode controllers). They are the pack isolation. **[accept]**
15. **With the Pi always on and the dish on the spec's schedule the station does not survive dull days:** the Pi and dish must run on a schedule. That is energy, not circuitry. **[accept]**
16. **Charger voltage is +/-0.7 % (chip +/-0.5 % plus resistors), not PWR-002's +/-0.5 %:** hold 13.38 to 13.57 V, absorb 14.11 to 14.32 V. No resistor gets under the chip's own +/-0.5 %. **[accept]**
17. **Solar-side capacitors at 87 % of rating in a full 57.5 A surge clamp (polymers) and 52 % at the 52 V cold open-circuit voltage (ceramics)**, over the 80 % / 50 % rules; the full pulse also tops the charger's 85 V rating. Inside 80 % up to a 38 A surge (`calcs/pv_input.md` 2). The clamp cannot go lower: the TVS must stand off the 52 V cold Voc. **[accept]**
18. **LED-ring resistors R1701 / R1702 wait for the PV0 button datasheet** (footprints drawn, values at bring-up). **[accept]**
19. **31 rule findings stay open, each one of the items above:** charger voltage 2 (16), solar capacitors 18 (17), LED values 2 (18), plug ratings 3 (7, 12), standard capacitors 6 groups (9). (The 32nd, the Pi divider against PWR-007, is the requirement conflict below.) **[accept]**

Removed in this check: the Pi under-voltage exception (fixed, D-038: 4.880 V worst at 5 A, 5.232 V max, 18 mV each side). Changed: 6 (now 12 to 17 A, from the re-run), 7 (dock headers hold the fuse), 10 (replacement searched). **19 exceptions.**

## Requirement conflict for you to rule (not an exception)
**PWR-007 (5.1 V +/-2 % at the buck) cannot hold together with the Pi's own 4.86 V floor:** the harness drops up to 0.19 V, so 4.998 V at the buck is 4.81 V at the Pi. The Pi's limits govern (PWR-018 already allows the raise). Proposed text in DECISIONS D-038: "at the Pi's header pins, at least 4.86 V at 5 A and at most 5.25 V at no load, worst case; buck band within +/-2 % of its set point". **[approve the new PWR-007 text]**

## Buy now (you place every order)
- **Infineon BTG7016A-1EPW, at least 15** (only 70 in stock at JLC).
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

**Slip:** V7 took Dec 3; capture moves to Dec 4 and placement + routing share Dec 5. That holds only if each step passes first time. The trace-width, thermal and protection-coordination calcs are re-run on V7 (done 3 Dec).

## Signature (copy into `state/DECISIONS.md`)
`Gate 1 signed by Adi, ____ Dec 2026. Exceptions accepted: 1 to 20 / except: ____`
