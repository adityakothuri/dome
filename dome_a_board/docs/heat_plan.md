# Heat plan (checkpoint 3)

Placement as of the v53 update (2026-11-01); the MPPT power stage was re-placed on 2026-11-02 (inline row per LT8705 Fig. 13a / DC2703A, docs/placement/mppt.md). Every MPPT power part is still fully over the gap pad: Q302-Q305, L301, R313, R322, R318, D305/D306, U301 at 100 % (build/place_geom.json); Q301, F301 and R303 are unchanged at 0 / 0 / 40 %. The four FETs now sit side by side in one row (0.2 mm courtyard gaps), so neighbours share spreading copper (as M1/M2 and M3/M4 already did in the old two-row layout). The per-part rise estimates below assume separate spread areas; the bench thermocouple check covers the difference. The losses come from docs/calcs (mppt §10–11, starlink §7, power_in §5, mcu).
The over-pad fraction is each part's courtyard box measured against the gap pad (board x 2.5–91.5, y 11–57; widened from x 9.5–85.5, CAD v53),
taken from build/place_geom.json.

## Heat path

Top-side part → pads and copper → thermal vias → bottom copper → 1.5 mm gap pad → anodised 6061 insert
(land x 2–92, y 2.5–65) → Dome shell.
- No part sits on the bottom except the test points, which are bare pads. Test points under the pad lose
  contact pressure locally and nothing else.
- Outside the pad (the rear strip and the boss corners) the heat path is the board copper plus the
  1.5–3 mm air gap to the insert. Only low-loss parts are there.

Assumptions [assumed, to confirm on the bench]:
- gap pad k ≈ 3 W/m·K (the part is not chosen yet; CAD sets 1.5 mm);
- insert ≈ ambient + 5 °C;
- ambient 60 °C (prompt: 0–60 °C in the box);
- θ(board, via array under a 5×6 FET land, ~15 × 0.3 mm vias) ≈ 12 K/W;
- θ(pad, local spread area ≈ 2× footprint) ≈ 6 K/W for a 5×6 part and ≈ 1 K/W for L301.

## Board total

| Case | mppt | starlink | power_in + witty | mcu | Total |
|---|---|---|---|---|---|
| Day, charging 8 A, Starlink typical 30–40 W | 4.1 | 0.6–0.85 | ≈ 0.4 | 0.05 | **≈ 5.3 W** |
| Day, 46 V panel | 4.45 | 0.85 | 0.4 | 0.05 | ≈ 5.8 W |
| Worst stacked (not a real operating point: the Starlink worst case needs a near-empty bus) | 4.45 | 3.8 | 1.0 | 0.18 | ≈ 9.4 W |

Bulk rise across the pad (3,496 mm²) is about 0.14 K/W, so 1.3 K at 9.4 W. The local spots below matter more.

## Per part

| Part | Sheet | Loss (W) | Case | Over pad | Est. rise over insert | Est. Tj / body at 60 °C ambient | Rating |
|---|---|---|---|---|---|---|---|
| Q302 (M1) | mppt | 1.1 | charge 8 A | 100 % | ≈ 20 K | ≈ 86 °C | 150 °C |
| L301 | mppt | 0.86 | charge 8 A | 100 % | ≈ 8 K | ≈ 75 °C (+ self-heating, part spec ΔT 40 K at Irms) | 125 °C |
| Q401 (QH1) | starlink | 0.73 worst / 0.08 typ | 9.5 V, 75 W | 100 % | ≈ 13 K worst | ≈ 79 °C | 150 °C |
| L401 | starlink | 1.11 worst / 0.27 typ | 9.5 V, 75 W | ≈ 98 % | ≈ 10 K worst | ≈ 77 °C worst | 125 °C |
| Q303 (M2) | mppt | 0.55 | charge | 100 % | ≈ 10 K | ≈ 76 °C | 150 °C |
| Q402 / Q403 / Q404 | starlink | 0.46 / 0.43 / ≈ 0.3 worst | 9.5 V, 75 W | 100 % | ≤ 9 K | ≤ 75 °C | 150 °C |
| R322 | mppt | 0.38 | charge | 100 % | ≈ 11 K | ≈ 76 °C | 2512 2 W, derate from 70 °C: ≥ 1.4 W at 76 °C |
| R318 (snubber) | mppt | 0.23–0.37 | 36–46 V | 100 % | ≈ 10 K | ≈ 75 °C | 2512 1 W |
| F101 / F102 | power_in | 0.30 worst | 11 A | F101 **0 %**, F102 100 % | F101 ≈ 15 K on copper | ≈ 80 °C | 0451 20 A at 60 °C: derated ≈ 16 A hold, 11 A design |
| F401 | starlink | 0.30 worst | 75 W | 100 % | ≈ 9 K | ≈ 74 °C | UMT250 6.3 A derate OK at 5 A |
| Q305 (M4) | mppt | 0.27 | charge | 100 % | ≈ 5 K | ≈ 70 °C | 150 °C |
| Q101 | power_in | 0.24 worst | 11 A | **5 %** | ≈ 14 K on copper | ≈ 80 °C | 150 °C |
| R101 | power_in | 0.24 worst | 11 A | 100 % | ≈ 7 K | ≈ 72 °C | 2512 2–3 W |
| R404 / R420 | starlink | 0.26 / 0.20 worst | 75 W | 100 % | ≈ 8 K | ≈ 73 °C | 2 W |
| R313 | mppt | 0.20 | charge | 100 % | ≈ 7 K | ≈ 72 °C | 2 W |
| U301 | mppt | 0.17 | EXTVCC | 100 % | EP vias ≈ 6 K | ≈ 71 °C | 125 °C (E grade) |
| U501 | mcu | ≤ 0.16 | 46 V, 150 mA | 100 % | ≈ 6 K | ≈ 71 °C | 125 °C |
| Q201 | witty_out | 0.15 worst | Pi 2.9 A | 11 % | ≈ 12 K | ≈ 77 °C | 150 °C |
| F201 | witty_out | 0.11 worst | Pi 2.9 A | 100 % | small | | |
| Q301, F301, R303 | mppt | 0.09 / 0.07 / 0.07 | charge | 0 / 0 / 40 % | ≤ 6 K on copper | ≤ 71 °C | |
| U401 | starlink | 0.03 | | 100 % | small | | |

The rest (passives, MCU, I²C, gate resistors) are each below 0.05 W.

## Verdict and actions

1. Every part stays below its rating at 60 °C ambient with these assumptions. The hottest is Q302 at about 86 °C.
2. L401 and R313 were only 50 % and 68 % over the pad at x 9.5–85.5. CAD widened the pad to x 2.5–91.5 (v53), so both now sit on it.
3. The rear-strip parts (F101, Q101, Q301, F301, R303) sit off the pad. Each loses ≤ 0.3 W and is cooled by
   copper. Routing (checkpoint 4) must give each one a solid pour of ≥ 2 cm² on its own net, on top and
   on an inner layer.
4. Routing rules for checkpoint 4:
   - put a via array under every power-FET drain/source tab and under the U301/U401 exposed pads, and
     at both L301/L401 pads;
   - keep the bottom copper solid GND under the pad area (no bottom traces under the hot parts), so the pad
     sees a flat plane.
5. The bench check at first power-up: a thermocouple on Q302, L301, L401 and Q401 at 8 A charge, and on Q401
   and L401 at a 75 W load from 10 V.

## Deferred review items (closed in checkpoint 3)

The re-picks are logged in docs/review_checkpoint2.md, "Checkpoint 3 re-picks".
- M2/M3: fuses F101/F102 → 0451020 (20 A), F201 → 0452005.
- M4: PV damping C343, 33 µF 100 V.
- M5: FETs Q304/Q305 → BSC026N04LS; Q201 kept (SOA OK).
- Connector heights: J101 is 27 mm mated and J301 is 25.5 mm, both in the rear strip; see docs/heights.md.
