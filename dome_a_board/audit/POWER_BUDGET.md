# Dome A power budget (TEDx P1 configuration)

Date: 2026-11-03. All numbers are worked out here, with their sources, so anyone can re-check them.

Assumptions (sources in `audit/evidence/evidence_external.md`):
- **Batteries:** 3 BatterySpace product 266 packs in parallel, 12.8 V nominal, 6.6 Ah, 84 Wh each, 252 Wh total. Maximum charge 6.6 A per pack. The pack's protection trips at 90-110 A (from its protection board datasheet).
- **Bus voltage under load:** about 12.8 V. The hardware supervisor cuts both loads below 11.57 V typical (11.19-11.96 V).
- **Starlink Mini:** 12-48 V input, 60 W rated, 25-40 W average (Starlink spec sheet). No official peak figure exists, so 60 W is used as the peak.
- **Pi 5 8 GB:** 3.2 W idle, 9.8 W stressed (Jeff Geerling's measurements; the official docs only give 800 mA typical). Samsung 980-class 1 TB SSD: up to 4.6 W active (datasheet). AudioMoth on USB: about 0.5 W (estimate).
- **Converter efficiency:** LM5176 about 95 % (`docs/calcs/starlink.md` §7: 0.6 W loss at 30 W, 3.8 W at 75 W). Witty Pi 5 buck (TPS54540): 90 % assumed, UNVERIFIED.

## 1. Loads

| Load | Voltage | Average W | Peak W | Regulator efficiency | Battery-side average W | Battery-side peak W |
|---|---|---|---|---|---|---|
| Starlink Mini | 15.0 V (LM5176) | 32.5 (25-40) | 60 | 0.95 typ / 0.93 worst | 34.2 | 64.5 |
| Pi 5 + NVMe Base + SSD + AudioMoth | 5.25 V (Witty Pi) | 7.0 | 15.0 (9.8 + 4.6 + 0.5) | 0.90 (assumed) | 7.8 | 16.7 |
| Witty Pi 5 itself | bus | 0.04 (3 mA) | 0.04 | | 0.04 | 0.04 |
| This board: MCU, monitors, aux supply, logic | bus | 0.1 | 0.2 | | 0.1 | 0.2 |
| Sensor breakout (from the Pi's 3.3 V) | 3.3 V | under 0.05 | under 0.05 | in the Pi figure | | |
| **Total** | | | | | **42.1 W** | **81.4 W** |

What this means: on average the station pulls about 42 W from the batteries. That is 3.3 A at 12.8 V. At the worst moment (Starlink boot spike while the Pi is busy) it pulls about 81 W. That is 6.4 A at 12.8 V, or 7.3 A just above the supervisor's cutoff at 11.2 V.

## 2. Runtime on 3 packs with no sun

Usable energy: 252 Wh × about 0.9 = **about 225 Wh**. The cells hold very little below about 11.6 V under load, and the wiring, protection board and fuses lose a little.

| Operating mode | Battery-side W | Runtime |
|---|---|---|
| Starlink + Pi on all the time | 42.1 | 225 / 42.1 = **about 5.3 hours** |
| Pi only, Starlink off | 7.9 | 225 / 7.9 = about 28 hours |
| SPARROW-like day: Pi always on, Starlink 4 h/day | 7.9 × 24 + 34.2 × 4 = 327 Wh/day | about 0.7 days |
| Everything off: board 0.34 mA + Witty Pi standby 3 mA, at 13 V | 0.043 | about 5,000 hours (7 months) |

**For TEDx:** with Starlink on all day and no charging, the packs last about 5 hours. If the booth runs longer, keep the bench supply connected to the PV input (section 3). Or switch Starlink off between demos, which needs firmware (AUDIT_REPORT M4).

## 3. Charging

| Item | Value | Notes |
|---|---|---|
| Output ceiling (battery + loads), R322 6 mΩ | 8.28 A typ (7.6-8.8 A) | LT8491 DS p.65-66 |
| Maximum charge power | 8.28 A × 14.4 V = **119 W** | Absorb voltage; less whatever the loads use |
| Input current limit, R303 6 mΩ | 8.42 A | Never the limit with series panels (Isc 5.2 A) |
| Two 100 W panels, real midday | about 140-160 W | Above the 119 W output ceiling, so the ceiling governs |
| Recharge 225 Wh, loads off | about 2 h of full sun | at about 110 W into the packs |
| Recharge 225 Wh, Pi + Starlink running | about 3.2 h of full sun | about 70 W net into the packs |
| If R322 changes to 8 mΩ (Q1) | 6.2 A, about 89 W | Recharge takes about 2.7 h (loads off) |

**Indoor demo with a bench supply on the PV input** (30-36 V, current limit 2-3 A):

| Bench setting | Power in | Power out (about 93 %) | After 42 W of loads |
|---|---|---|---|
| 36 V, 3 A | 108 W | about 100 W | about 58 W into the packs: runs all day and charges |
| 36 V, 2 A | 72 W | about 67 W | about 25 W into the packs: runs all day |

## 4. Worst-case current through every connector, fuse and power path

| Item | Rating | Worst real case | Headroom |
|---|---|---|---|
| J101 pins 4/8, A pack + (Mini-Fit Jr, 18 AWG, 2 pins) | about 14 A for the pair after multi-circuit derating (Molex chart, UNVERIFIED) | 8.8 A: charge ceiling at top tolerance into A alone | about 37 % |
| J101 pins 1/5, B-bus + | same | 7.7 A while a side pack docks (12.0 V into 13.6 V) | about 45 % |
| F101 / F102, Littelfuse 0451020 | 20 A, about 16 A hold at 60 °C | 8.8 A | about 45 % |
| R101 battery shunt, 2 mΩ 3 W | 3 W | 8.8 A → 0.15 W | large |
| J301 PV (JST VH, 1 pin per pole) | 10 A per pin (16 AWG; lower with 18 AWG, UNVERIFIED) | 5.2 A with series panels (Isc); 8.42 A if paralleled | 48 % / 16 % |
| F301, Littelfuse 0451010 | 10 A (75 % continuous rule: 7.5 A) | 5.2 A series / 8.42 A parallel | OK series; **over the 75 % rule if paralleled** (m8) |
| J401 pins 1/4, Starlink + (Micro-Fit 3.0, 2 pins) | about 5 A per pin, multi-circuit (UNVERIFIED) | 4.0 A peak (60 W at 15 V), 2 A per pin; current limit 7.1 A → 3.6 A per pin | about 30 % at the current limit |
| F401, Schurter UMT250 6.3 A T | 4.3 A continuous at 60 °C | 2.2 A average, 4.0 A for seconds at boot | about 50 % average |
| J401 pin 3, Witty Pi + | about 5 A | 16.7 W / 11.2 V = 1.5 A | about 70 % |
| F201, 0452005 5 A slow | 5 A | 1.5 A | about 70 % |
| J401 pins 2/5/6, GND | 3 pins | 4.0 + 1.5 = 5.5 A → 1.8 A per pin (current limit case 2.9 A per pin) | OK |
| L301 MPPT inductor (XAL1510-153) | Isat 23 A | 11.9 A peak at 10 A out | about 48 % |
| L401 Starlink inductor (SRP1265A-6R8) | 18 A | about 9 A peak at 75 W from 9.5 V (`docs/calcs/starlink.md`) | about 50 % |
| Off board: A pack inline fuse, 15 A ATO | 15 A | 8.8 A | about 40 % |
| Off board: 2 × 10 A B-bus blades and the 10 A fuse in each side pack | 10 A | 2.8 A normal (load split 3 ways); **11-17 A for tens of seconds when an empty pack docks onto full ones** | **may open while docking** (M3) |
| Off board: Powerpole PP15/45 pair | 30 or 45 A contacts (not settled in CAD) | 17 A while docking | OK if 30 A or 45 A contacts are fitted; 15 A contacts would be marginal |
| Off board: 18 AWG lead into J101 | about 16 A in chassis wiring | 8.8 A steady, 17 A briefly | OK |

Trace widths are the routing house's job. The targets they must meet are in `design/routing.yaml`:
- 15 A battery path: 4.2 mm on 2 oz outer copper, 20 K rise (IPC-2221);
- PV, MPPT and Starlink paths: 2.0 mm;
- Witty Pi path: 1.0 mm.

The IPC-2152 check is on their deliverable list (AUDIT_REPORT section 7).

## 5. Board losses and heat in P1

From `docs/heat_plan.md`:
- Midday with charging and Starlink running: about 5.3 W.
- Worst stacked case: about 9.4 W, which is not a real operating point.

In P1 the gap pad is 3.5 mm squeezed to 3.0 mm. That is twice the 1.5 mm the heat plan assumed, so the pad's share of each part's temperature rise doubles. The hottest part, Q302 (1.1 W), goes from about 86 °C to about 93 °C in a 60 °C box. Its limit is 150 °C. Indoors at about 25 °C for TEDx it is about 58 °C. Everything stays inside its rating.

## 6. Standby (night) current

From the review of `docs/power_tree.md`, re-summed from datasheet values:

| State | Board current | Daily drain |
|---|---|---|
| Firmware in low-power mode, Starlink off, Pi off | 0.34 mA typ, 0.54 mA worst | 0.105 Wh/day = 0.04 % of 252 Wh |
| No firmware (both INA226 converting) | about 1.1 mA | 0.34 Wh/day |
| Witty Pi 5, for comparison | 0.7 mA alone, 2.5-3 mA on a Pi | larger than the whole board |

Biggest contributors: the two LM74500s (160 µA, cannot be turned off), the 3.3 V rail (44 µA), the Starlink enable divider (45 µA) and the supervisor (35 µA).
