# HUMAN GATE 1: Dome A core board (netlist V6b)

Rewritten 2 Dec 2026, late, branch `overnight/2026-12-01`, netlist V6b at HEAD 05d758f, D-030 at 3066ca2. Replaces the earlier text of 2 Dec, which described the MCU design (V5) and is now history.

## 1. Status

**NOT READY.** The circuit is ready for your rulings, but no floorplan passes yet (best 27 of 36 checks). D-029 and D-030 reached me relayed, not in your own words. D-030 is not in the netlist yet. And no independent review of V6b is on file.

You can still rule on section 4 today. Your rulings are what the remaining work needs. The gate is signed when the floorplan passes and the V6b review is back.

## 2. What the board is now

The Pi 5 is the only computer (D-029). The MCU and the always-on rail are gone.
- **Charger (B01):** BQ25756 solar MPPT charger. It runs safely with no software: 13.5 V hold, 2.2 A ceiling, and both A-pack temperature cut-offs in hardware.
- **PV input (B02):** panel fuse, surge clamp, reverse-polarity FET.
- **A packs (B03):** each pack has its own fuse, a crowbar TVS and ideal diodes, so packs cannot charge each other (D-026, D-028). It also holds the bank current monitor and the load disconnect.
- **Docks (B04):** the same fuse, crowbar and diodes per dock. A dock is charged only when the Pi turns on its charge diode. Also the wing temperature inputs and the ADC.
- **Pi supply (B10):** a 5 V buck that switches itself off below about 10.4 V and back on above 11.85 V in hardware. Also the 20-circuit Pi harness, the I2C isolator, and a recovery timer that power-cycles a hung or halted Pi after 1.8 to 4 h without a check-in.
- **Starlink (B12):** BTG7016A smart switch (latching trip plus overload curve), output TVS, JST VH header (no pack plug fits it).
- **AudioMoth (B14)** USB power switch, **SHT40 (B15)** box humidity, **panel button (B17)**: the button moves to the Pi's own power pads J2 so it can wake a halted Pi (D-030, in progress). The HAT EEPROM goes (D-030).
- **Size:** 398 parts (374 fitted) and 183 nets in V6b, about 390 after D-030. The V5 design had 699 parts and 346 nets. Board: frozen enclosure outline v5, a U around the Pi, 174 mm wide. The band is 96 mm deep (94 mm does not fit). 4 layers, parts on the top side only.
- **What the Pi software must do** (`ARCHITECTURE_V6.md`):
  - Set `POWER_OFF_ON_HALT=1` and an RTC wake alarm before every halt, with every halt at most about 104 min.
  - Touch I2C bus A at least every 1.77 h while awake, or the recovery timer cycles the Pi.
  - Write the charger settings. Turn on absorb charging.
  - Turn on dock charging only when a wing is present and it reads 0 to 45 C. Put the awake windows in daylight.
  - Start the dish only on a bank at 11.0 V or more. Reset a tripped Starlink switch.
  - Read both current monitors, the ADC and the SHT40.
  - Halt cleanly before the 10.4 V hardware cut.

## 3. Numbers

| Check | Result | File |
|---|---|---|
| Netlist structure | PASS | `scripts/intent_check.py` |
| Electrical rules | **30 findings, none hidden, none accepted yet**: 25 design, 5 missing data (section 4, item 12) | `overnight/checks/intent_rules_v6b.txt` |
| Seeded faults | **180 of 180 caught**. 11 known blind spots (layout, footprints, DC bias, part ratings) | `overnight/checks/intent_seed_faults_v6b.txt` |
| Independent review of V6 | Not fit for sign-off yet, fit as a ruling package. 0 critical, 6 high, 10 medium, 7 low. Grades: correctness MINOR, reuse PASS, readability / placement / field survival SEVERE | `state/CRITIC/2026-12-02_v6_netlist.md` |
| V6b fixes | 5 of the 6 high findings are answered in the netlist or put to you in section 4. Not yet re-reviewed | `state/CRITIC/2026-12-02_v6b_netlist.md`: **not on file yet** |
| Floorplan | **No pass.** Round 21: 27 of 36 checks at 96 mm, 24 of 36 at 94 mm. Round 22 is running on V6b, 27 of 36 so far. The failures are copper buses that have no room to pass (pack nodes, charger rail, Starlink and Pi feeds), not total area: the parts fill 54 % of the board | `state/placement/PACKING.md` |
| Requirements | 178 listed, **0 marked passing** (none has evidence yet). 34 still assume the MCU | `state/requirements.json` |

Calcs that are current for V6b: `energy_v6`, `reversed_pack_v6`, `pi_uv_cut`, `starlink_hss`, `wake_timer`, `charger_bq25756`, `pv_config`, `gpio_map`, `i2c_map`.

These still carry a STALE banner and need a re-run before Gate 2: `protection_coordination`, `thermal` (so heat, R-011, is still open), `trace_widths`, `layer_count`, `derating`, `idle_budget`, `low_voltage`, `battery_side`, `battery_input_stage`, `port_switch`, `mixed_bank`.

Energy (`energy_v6`): your original duty (Pi always on, dish on schedule) does not survive dull weather. With the Pi halting between wakes, every load case balances at 4.0 peak sun hours. If the Pi's wakes fall at night, though, only the A pair is charged: 92 Wh usable instead of 184.

## 4. Exceptions for you to sign (my recommendation in bold)

1. **D-029 and D-030 in your own words.** Both reached me relayed, and everything here rests on them. **Confirm.**
2. **The Pi's 5 V is on by default** whenever the bank is above the cut. This reverses MCU-008 and FWH-005. Cost: about 1 W while the Pi is halted unless the software sets the halt mode. **Accept.**
3. **Recovery timer** (TPL5010, 7 parts, about 72 mm²). Cost: every halt must be at most 104 min, about 1 Wh/day on a quiet day. It is the only automatic way back from a hung Pi without a site visit. **Yes.**
4. **The button goes to the Pi's J2 pads** (D-030, my pick). A Pi GPIO cannot wake a Pi 5. Cost: one more harness pair. J2's electrical details are not published, so it is a bench test. **Accept.**
5. **Docks charge only while the Pi is awake**, and the wing temperature limit is in software only. Cost: if the Pi wakes at night the docks never charge. **Accept, with the rule that the awake windows go in daylight.**
6. **A reversed pack** ends with its own fuse blown. On the way, its charge FET, the charge monitor U103, the charger's sense pins and the output capacitors go past their ratings for about 1 ms and may be damaged. The text to sign is `calcs/reversed_pack_v6.md` section 6. **Accept, and blow one sacrificial board on the bench.**
7. **BTG7016A: only 70 in stock at JLC** (REL-011 asks for 500). The fallback part has no overload curve and trips only at 57 A. **Pre-buy now (section 5).**
8. **Starlink slow overload.** The switch lets 8.3 A through indefinitely. 8.3 A for the dish plus about 2.4 A for the Pi is more than one hot 10 A pack fuse (9.35 A). Cost: a slow dish fault can blow the pack fuses one after another. **Accept, with a Pi software cut at a set current.**
9. **Starlink header is a JST VH** so a pack plug cannot fit (D-027, V6b line). Cost: 8.3 A is 104 % of its derated 8 A rating (rule R18), 16 AWG lead, tin contacts. **Accept.**
10. **Starlink force-on jumper dropped**: it could not start the dish. REL-009 is not met for the dish (the Pi rail jumper stays). **Accept.**
11. **Small protective parts added** (C1018 EN filter, R430 / R460, R160). **Accept.**
12. **Rule findings left failing:**
   - Absorb voltage worst case 14.10 to 14.31 V against 14.2 to 14.4 V (PWR-002), and the hold voltage edge.
   - Pi rail worst case 5.25 V against 5.1 V ±2 % (PWR-007, set high on purpose for the harness drop).
   - 18 input capacitors at 52 % and 87 % of their rating with panels in series.
   - The charger no longer feeds VBAT_SYS (R15, PWR-004 wording).
   - 5 missing data items (F201, J1001 / J201 LCSC numbers, button LED resistors).
   **Wire the panels in parallel (this clears the 87 % ones on paper, `pv_config.md`), reword PWR-002 / 004 / 007 to the designed values, and I close the data items before capture.**
13. **The 34 MCU requirements** get one DECISIONS entry that moves each to the Pi or drops it. **Approve that I write it.**
14. **Load disconnect U601** (8 parts, now always on, protects nothing). **Cut.**
15. **Standing current about 0.9 mA.** **Accept.**
16. **Schedule slip** (section 6). **Accept, or tell me what to cut.**

## 5. Bench tests owed, and parts to buy now

| Test | What it decides | Before |
|---|---|---|
| BQ25756EVM, one afternoon: charger on a rail with no battery behind it | whether the isolation diodes can sit behind the charger as drawn | schematic capture |
| Dish start-up on a BTG7016A eval board at 11 to 14.6 V | whether the switch starts the dish (start surge), and the trip settings | Gate 2 |
| Recovery timer: a 320 ms 5 V cut restarts a halted Pi 5 | timer timing, or stretch the cut | Gate 2 |
| J2 button wakes a halted Pi 5 and shuts down a running one, over the harness length | button wiring | Gate 2 |
| Two real packs at a known voltage difference | inrush and diode sizing | Gate 2 |
| J1201 VH header against real Mini-Fit pack plugs (test B7) | that no pack plug mates with it | Gate 3 |
| Reversed pack on a sacrificial board | what really dies (section 4, item 6) | before deployment |

**Buy now (I don't order anything; you buy):**
- BTG7016A-1EPW: 70 in stock. Enough for 5 assembled boards plus spares, at least 15, consigned to JLC or bought for hand-fitting.
- A BQ25756EVM.
- A BTG7016A evaluation board, if you want the dish test before the boards arrive.

## 6. After you sign: realistic plan from today, 2 Dec

| Day | Step |
|---|---|
| Dec 3 to 4 | D-030 netlisted, V6b/D-030 independent review, floorplan pass on the frozen outline (the bus fixes are known: wider entry lanes, a bottom trunk for the charger rail), stale calcs re-run. **Gate 1 sign: Dec 4** (was Dec 2) |
| Dec 5 to 7 | Schematic capture of about 390 parts in 9 blocks, ERC, pin-for-pin netlist diff, BOM with stock, review. **Gate 2: Dec 8** (was Dec 5) |
| Dec 8 to 10 | Placement to the approved floorplan, then review |
| Dec 10 to 12 | Routing and pours, DRC, DFM, fab pack, final review. **Gate 3 and order: Dec 13** (was Dec 8). You place the order |
| Dec 13 to 19 | JLCPCB 4-layer, assembled, with the BTG7016A consigned: about 5 to 6 working days to build. My assumption; JLC's quote decides |
| **Dec 21 to 23** | Boards arrive by DHL express, 3 to 4 days (was Dec 17 to 19). Headers and fuse holders fitted by hand |
| Dec 22 to Jan 1 | Bring-up and backyard burn-in: about 9 days instead of 14, over the holidays |
| Jan 2 / Jan 4 | Seal and pack, deploy. **Holds only if every gate lands on its day.** One more day of slip comes out of burn-in |

Each gate slips by as many days as your rulings take after Dec 3.

## 7. Signature (copy into `state/DECISIONS.md` under "HUMAN GATE 1")

```
HUMAN GATE 1 signed by Adi, date: ____________
D-029 and D-030 confirmed in my words: ____________________________
Exceptions accepted (section 4 numbers): ____________________________
Exceptions refused / changed: ____________________________
Panels: series / parallel. BTG7016A pre-buy: yes / no, quantity ___
```
