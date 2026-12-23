# Dome A core: power paths and Kelvin sense pairs (routing session, 10 Dec 2026)

Board `kicad/dome-a-core/dome-a-core.kicad_pcb`, 4 layers, 2 oz outer / 1 oz inner (D-031), placement of commit 9184200 unchanged
(435 parts, all locked). Gates released by the owner (D-084). Widths and currents: `state/calcs/trace_widths.md` section 1
(2 oz outer column, netlist `i`), via rule there (section 3): at least one 0.3 mm via per ampere on a layer change.

## How it was built (reproducible: `scripts/route_power_all.sh HEAD-board OUT-board`)

1. **Kelvin pairs first** (`scripts/route_astar.py`, jobs `out/routing/kelvin_jobs.json`, result `kelvin_result.jsonl`):
   each shunt's sense track leaves its pad at the **inner edge** (pad-to-pad gap side), 0.25 mm, F.Cu stub to a via
   outside the shunt footprint, then In2.Cu (signal layer, GND plane In1 above it) as a pair to the sense input.
   U502 (PAC1954, 0.5 mm QFN) pins fan out on F.Cu to their own via (1.0 mm pitch column) first, so the four
   CHG_BUS SENSE+ lines never touch each other. Pairs: R101 -> R103 / R104 (ACP / ACN filters), R102 -> R105 / R106
   (SRP / SRN filters), R317 -> U502.11 / .12, R337 -> U502.13 / .14, R423 -> U502.8 / .7, R453 -> U502.10 / .9,
   R501 (4-terminal CSS2H) sense pads -> R502 / R503 (INA237 filters). The pours of the shunt nets are cut back from
   every Kelvin track (0.6 mm) and from the gap plus the inner 40 % of each shunt pad, so the current enters the
   outer part of the pad and the sense track sees only the pad.
2. **Pours** (`scripts/power_zones.py`): every power net of trace_widths.md section 1 gets F.Cu zones made of its own
   pads joined along their minimum spanning tree by strips of the net's 2 oz width (edges <= 10 mm), plus the
   floorplan's power corridors (`state/placement/layout_V19_D89.75.json`, amps >= 1 A, top / bottom, the plan
   transform X = 210 - Xb, Y = 110 - Yb) and its via-field squares on both outer layers with the planned via counts
   (17 fields, all at their planned count: e.g. BAT_BANK 2 x 14, CHG_BUS 4 x 9, CHG_LINK 2 x 9, +5V_PI 11,
   VBAT_SYS 2 x 7, PV_CONN_P 9, PV_NEG 8, GND 9 / 9 / 11 / 8). Switch nodes and hot loops are poured on F.Cu only
   (SW1, SW2, PI_SW: no vias, TI layout items 1-4: same side, short and wide); GND on F.Cu inside the charger and Pi
   buck stages (loop returns on the top side) and **In1.Cu one solid GND plane** over the whole outline (layer_count.md
   V6g plane rule 1). In2.Cu carries signals only (Kelvin pairs, feeds). Pads connect solid (FULL) to the pours
   (thermal spokes starved on 2 oz: KiCad starved_thermal errors).
3. **Islands** (`scripts/connect_islands.py`): KiCad's connectivity splits each power net into islands; they are
   joined along a minimum spanning tree by a grid A* that keeps KiCad's clearances (net classes + the D-054 / D-079
   DRU rules). MAIN links (both islands carry current) at the net's width, wide on B.Cu with 1.0 mm on the crowded top
   if needed, never below 1.0 mm except a neck under 3 mm long; every MAIN layer change is reinforced to ceil(I) vias.
   FEED links (an IC pin, a decoupling cap, an EN / sense feed) at 0.4 mm. Other nets' pours are walls first; a link
   through a pour is kept only if no pour splits (checked with KiCad connectivity after the refill).
4. **GND dog-bones** (`scripts/connect_power.py --gnd-only`): every open SMD GND pad gets a short stub to a via into
   the In1 plane; vias of one net closer than 1.0 mm merged (`scripts/dedupe_vias.py`).
5. **Switching-loop small nets** (`connect_islands.py --small`): gate drive HIDRV / LODRV / Qx_G 0.5 mm (TI item 6/7:
   20 mil), bootstrap BTST1 / BTST2, DRV_SUP / REGN decoupling, snubbers, Pi buck boot, F.Cu or In2.Cu.

Copper 1.1.1's own router was tried first and is not usable here (TOOLS.md, routing session): it reads the 1.0 mm
D-054 rule as every class's clearance, necks power to 0.15 mm and cannot leave a 0.5 mm pitch pad.

## Drop and via figures (method)
Sheet resistance 2 oz = 0.246 mohm / square (rho 1.72e-8, 0.070 mm). Drop of a routed link = I x 0.246 x L / w
(the whole design current through that one link: upper bound). One 0.3 mm via, 1.6 mm board, 25 um plating
(ASSUMED: JLC finished plating NOT ON FILE) = 1.2 mohm; ceil(I) vias per layer change. Pours: no drop computed
(width >= the strip width everywhere the fill is whole; KiCad min fill width 0.25 mm). IPC-2152 check still OWED
(trace_widths.md header).

## Result (board after this session; DRC by kicad-cli `drc/s13_final.json` and Copper verify agree)

- **DRC: 0 errors**, 0 parity; warnings 400 = 381 unconnected (KiCad connectivity count; kicad-cli lists them),
  199 silk_over_copper + 199 silk_overlap + 7 silk_edge_clearance (pre-existing silk, placement session),
  3 isolated_copper (pour fragments without a pad; harmless, removed by island removal at the next refill or left).
- **Unconnected: 381 of the 921 the placed board started with** (all nets). Power nets: 16 open islands left, all feeds or
  not-fitted pads except the Dc-pair cap / pin sides listed below; GND: 41 SMD GND pads still without a plane via (dense IC pins).
- Renders looked at: F.Cu / B.Cu / In1.Cu / In2.Cu (Copper render, this session). In1 is one unbroken GND plane
  under both switching stages (via clearances only). In2 carries the Kelvin pairs and a few feeds.

### Per power net
| Net | I (A) | width req. (mm, 2 oz) | pour F.Cu / B.Cu (mm2) | tracks: n, min w, length (mm) | vias | routed links: narrowest, worst drop at I | open islands |
|---|---|---|---|---|---|---|---|
| CHG_SW1 | 8.2 | 1.8 | 122 / 0 | 0, 0.00, 0 (+0 Kelvin) | 0 | - | 0 |
| CHG_SW2 | 8.2 | 1.8 | 98 / 0 | 2, 0.40, 4 (+0 Kelvin) | 0 | 0.40 mm; feeds only | 0 |
| PI_SW | 9.8 | 2.3 | 39 / 0 | 0, 0.00, 0 (+0 Kelvin) | 0 | - | 0 |
| CHG_VIN | 7.4 | 1.6 | 159 / 0 | 4, 1.60, 6 (+5 Kelvin) | 2 | 1.60 mm; 4 mV | 0 |
| PV_POS | 7.4 | 1.6 | 394 / 0 | 42, 0.40, 94 (+6 Kelvin) | 20 | 0.40 mm; 19 mV | 1 |
| PV_CONN_P | 7.4 | 1.6 | 44 / 141 | 0, 0.00, 0 (+0 Kelvin) | 9 | - | 0 |
| PV_NEG | 7.4 | 1.6 | 156 / 115 | 8, 0.40, 20 (+0 Kelvin) | 8 | 0.40 mm; feeds only | 0 |
| PV_Q_D | 7.4 | 1.6 | 9 / 0 | 0, 0.00, 0 (+0 Kelvin) | 0 | - | 0 |
| CHG_OUT | 8.5 | 1.9 | 138 / 0 | 1, 1.90, 2 (+5 Kelvin) | 2 | 1.90 mm; 2 mV | 0 |
| CHG_BAT | 8.5 | 1.9 | 67 / 0 | 7, 1.90, 28 (+8 Kelvin) | 2 | 1.90 mm; 20 mV | 0 |
| CHG_LINK | 8.5 | 1.9 | 93 / 256 | 24, 0.40, 33 (+0 Kelvin) | 28 | 0.40 mm; 1 mV | 0 |
| CHG_OVP_MID | 8.5 | 1.9 | 65 / 0 | 19, 0.30, 30 (+0 Kelvin) | 2 | 0.30 mm; feeds only | 2 |
| A1_DC_MID | 8.5 | 1.9 | 69 / 0 | 3, 0.30, 1 (+0 Kelvin) | 0 | 0.30 mm; feeds only | 0 |
| A2_DC_MID | 8.5 | 1.9 | 69 / 0 | 0, 0.00, 0 (+0 Kelvin) | 0 | - | 1 |
| P1_DC_MID | 8.5 | 1.9 | 69 / 0 | 4, 0.40, 3 (+0 Kelvin) | 0 | 0.40 mm; feeds only | 0 |
| P2_DC_MID | 8.5 | 1.9 | 69 / 0 | 0, 0.00, 0 (+0 Kelvin) | 0 | - | 1 |
| A1_CHG_IN | 8.5 | 1.9 | 25 / 0 | 3, 1.90, 3 (+10 Kelvin) | 4 | 1.90 mm; 3 mV | 2 |
| A2_CHG_IN | 8.5 | 1.9 | 26 / 0 | 9, 0.30, 6 (+11 Kelvin) | 4 | 0.30 mm; 3 mV | 0 |
| P1_CHG_IN | 8.5 | 1.9 | 29 / 0 | 6, 0.30, 10 (+9 Kelvin) | 2 | 0.30 mm; feeds only | 1 |
| P2_CHG_IN | 8.5 | 1.9 | 30 / 0 | 6, 0.30, 3 (+8 Kelvin) | 2 | 0.30 mm; feeds only | 0 |
| PK_A1 | 12.6 | 3.2 | 289 / 0 | 35, 0.80, 79 (+0 Kelvin) | 18 | 3.20 mm; 26 mV | 1 |
| PK_A2 | 12.6 | 3.2 | 303 / 0 | 12, 0.30, 12 (+0 Kelvin) | 0 | 0.30 mm; 6 mV | 0 |
| P1_PK | 12.6 | 3.2 | 235 / 0 | 4, 3.20, 7 (+0 Kelvin) | 0 | 3.20 mm; 4 mV | 1 |
| P2_PK | 12.6 | 3.2 | 304 / 0 | 3, 3.20, 5 (+0 Kelvin) | 0 | 3.20 mm; 5 mV | 1 |
| BATA1_P | 11.1 | 2.7 | 48 / 0 | 0, 0.00, 0 (+0 Kelvin) | 0 | - | 0 |
| BATA2_P | 11.1 | 2.7 | 50 / 0 | 0, 0.00, 0 (+0 Kelvin) | 0 | - | 0 |
| P1_PORT | 12.6 | 3.2 | 71 / 0 | 0, 0.00, 0 (+0 Kelvin) | 0 | - | 0 |
| P2_PORT | 12.6 | 3.2 | 112 / 0 | 0, 0.00, 0 (+0 Kelvin) | 0 | - | 0 |
| CHG_BUS | 8.5 | 1.9 | 244 / 994 | 40, 0.40, 84 (+36 Kelvin) | 60 | 0.40 mm; 33 mV | 1 |
| BAT_BANK | 12.6 | 3.2 | 546 / 400 | 108, 0.40, 237 (+7 Kelvin) | 69 | 0.40 mm; 53 mV | 3 |
| VBAT_SYS | 12.6 | 3.2 | 473 / 291 | 15, 0.40, 115 (+7 Kelvin) | 18 | 0.40 mm; 26 mV | 0 |
| SL_VIN | 6.7 | 1.4 | 95 / 0 | 31, 0.40, 50 (+0 Kelvin) | 10 | 0.40 mm; 11 mV | 0 |
| SL_OUT | 6.7 | 1.4 | 54 / 0 | 11, 0.40, 9 (+0 Kelvin) | 0 | 0.40 mm; 6 mV | 0 |
| PI_5V_BUCK | 9.8 | 2.3 | 91 / 0 | 0, 0.00, 0 (+0 Kelvin) | 0 | - | 1 |
| PI_5V_ANODE | 9.8 | 2.3 | 36 / 0 | 0, 0.00, 0 (+0 Kelvin) | 0 | - | 0 |
| +5V_PI | 9.8 | 2.3 | 126 / 174 | 50, 0.30, 97 (+0 Kelvin) | 29 | 0.40 mm; 69 mV | 0 |

open islands on the power nets (sum): 16
board unconnected (KiCad connectivity, all nets): 381

Notes on the table: "tracks" are the joining links (the pours carry the rest); "worst drop" is the longest MAIN link at
the full design current through it alone (upper bound). Widths under the requirement are FEED links (an IC pin, a
cap, a sense / EN feed: mA) or necks under 3 mm between two pours; no MAIN path is a thin track longer than 3 mm.
CHG_SW1 / CHG_SW2 / PI_SW: pours only, no vias, the switching loops stay on F.Cu.

### What is still open on the power nets (out/routing/open_power_islands.txt)
```
PV_POS 1 open:
    MAIN C160.1 R139.1
CHG_OVP_MID 2 open:
    feed U105.3
    feed U105.12
A2_DC_MID 1 open:
    MAIN Q327.5 Q328.5 U324.3 U324.4
P2_DC_MID 1 open:
    MAIN Q435.5 Q438.5 U437.3 U437.4
A1_CHG_IN 2 open:
    feed C311.1
    feed U304.2
P1_CHG_IN 1 open:
    feed U407.2
PK_A1 1 open:
    feed U304.9
P1_PK 1 open:
    feed U407.9
P2_PK 1 open:
    feed U437.9
CHG_BUS 1 open:
    feed U105.9
BAT_BANK 3 open:
    feed C310.1 U303.4
    feed U322.4
    feed C444.1
PI_5V_BUCK 1 open:
    feed R1004.1 R1008.2
CHG_HIDRV1 1 open:
    feed R131.1
CHG_HIDRV2 1 open:
    feed R134.1
CHG_LODRV1 1 open:
    feed R132.1
CHG_LODRV2 1 open:
    feed R133.1
CHG_Q104_G 1 open:
    feed R134.2
CHG_BTST1 1 open:
    feed R129.1
CHG_BTST2 1 open:
    feed R130.1
CHG_DRV_SUP 2 open:
    feed U101.23
    feed C121.1
CHG_REGN 2 open:
    feed U101.24
    feed C120.1
GND 41 open:
    feed C132.2 D103.1 D103.2 D105.2 D106.2 D111.2 D112.2 R109.2
    feed C113.2 C114.2 C116.2 C117.2 D110.2 R117.2 R118.2
    feed C120.2 C121.2 U101.17 U101.22 U101.37
    feed C1002.2 C1003.2 C1004.2
    feed R1007.2 U1001.3 U1001.9
    feed C1005.2 C1018.2
    feed C1401.2 C1403.2
    feed R1401.2
    feed U1401.2
    feed C133.2
    feed C1012.2
    feed R1001.2
    feed C106.2
    feed C130.2
    feed Q115.2
    feed C131.2
    feed C135.2
    feed U1002.2
    feed C107.2
    feed C1017.2
    feed C158.2
    feed C127.2
    feed C137.2
    feed C105.2
    feed C1006.2
    feed C104.2
    feed U407.5
    feed U407.7
    feed C312.2
    feed U323.2
    feed U105.7
    feed U322.2
    feed C502.2
    feed U437.5
    feed U437.7
    feed U436.2
    feed U435.2
    feed U324.5
    feed C329.2
    feed U304.5
    feed U304.7
```
On a current path (must be closed before order):
1. **PV_POS**: the PV entry (fuse F201.2 / TVS D201.1 / R201 / R203) is now joined to the charger side by a
   1.6 mm link on B.Cu under the PV_NEG strip (13.9 mm, 2 layer changes, 8 vias each: ceil(7.4 A)), pass 3. Still
   open: C160.1 / R139.1 (one 15 uF input bulk cap and the 10 ohm damper of the input RC): a short feed, next session.
2. **A2_DC_MID, P2_DC_MID**: the drains of the Dc pair (Q327 / Q328, Q435 / Q438) are joined; their LM74800 pins
   U324.3/.4, U437.3/.4 are in the open island with them: what is open is the cap / pin side (feed). Low current.
3. **BAT_BANK**: JP431.2 is the pad of a NOT FITTED link (no current) with U436.4 (LM74700 cathode pin, feed).
   A second-pass BAT_BANK link in the dock L cell split the P2_PK strip; it was taken out again (26 items) and the
   reinforcement vias are now checked for pour splits too (`connect_islands.py keep_or_revert`).
All other open items are feeds: LM74800 / LM74700 supply pins (U304.2 / .9, U324.2, U407.2 / .9, U437.2 / .9,
U105.3 / .12 / .9, U303.4, U322.4, U436.4), node caps (C311, C310, C414, C444), R173, R1004 / R1008 (Pi buck PG / FB
pull-ups), and the switching-loop small nets (gate drive HIDRV1/2, LODRV1/2, Q104_G, bootstrap BTST1/2 (+_C),
DRV_SUP, REGN: 24 of 51 links routed at 0.5 / 0.4 mm on F.Cu / In2; the rest boxed in by the U101 pin field and
the gate-drive part links the placement plan already flagged (R132-R134, plan_check 'part links' FAIL)).

### Kelvin sense pairs (out/routing/kelvin_result.jsonl)
| Job | Net | length mm | vias | result |
|---|---|---|---|---|
| F_U502.8 | CHG_BUS | 5.03 | 1 | ok |
| F_U502.7 | P1_CHG_IN | 4.94 | 1 | ok |
| F_U502.9 | P2_CHG_IN | 2.12 | 1 | ok |
| F_U502.10 | CHG_BUS | 1.92 | 1 | ok |
| F_U502.11 | CHG_BUS | - | - | FAILED in the pipeline, re-run as out/routing/kelvin_fix_u502_11.json: ok |
| F_U502.12 | A1_CHG_IN | 2.1 | 1 | ok |
| F_U502.13 | CHG_BUS | 1.72 | 1 | ok |
| F_U502.14 | A2_CHG_IN | 2.09 | 1 | ok |
| K_R423.2 | P1_CHG_IN | 49.31 | 1 | ok |
| K_R423.1 | CHG_BUS | 50.7 | 1 | ok |
| K_R453.2 | P2_CHG_IN | 43.38 | 1 | ok |
| K_R453.1 | CHG_BUS | 44.29 | 1 | ok |
| K_R317.1 | CHG_BUS | 34.26 | 1 | ok |
| K_R317.2 | A1_CHG_IN | 29.67 | 3 | ok |
| K_R337.1 | CHG_BUS | 33.03 | 3 | ok |
| K_R337.2 | A2_CHG_IN | 28.53 | 3 | ok |
| K_R102.1 | CHG_OUT | 25.52 | 2 | ok |
| K_R102.2 | CHG_BAT | 31.05 | 2 | ok |
| K_R101.2 | CHG_VIN | 25.64 | 2 | ok |
| K_R101.1 | PV_POS | 25.53 | 2 | ok |
| K_R501.1 | BAT_BANK | 9.88 | 2 | ok |
| K_R501.2 | VBAT_SYS | 15.07 | 2 | ok |

### Vias against the rule (ceil(I) per layer change)
Floorplan via fields all at their planned counts (17 fields, 162 vias). MAIN links that change layer were reinforced
to ceil(I) where 1.0 mm-pitch spots exist within 2.5 mm (`extra_vias` in islands*.jsonl); where fewer fit the link is
listed there with its via count (e.g. the CHG_BUS rail link: 1 + 8 = 9 for 8.5 A, met).

## Not done here (next session)
- Close the feed list above (C160 / R139 first); the remaining 41 GND pads; then low-speed signals (auto-route only
  after this power copper is locked: every track and via here is locked).
- IPC-2152 width check (owed since trace_widths.md V6g); via plating thickness from JLC (NOT ON FILE).
- No critic run (D-084: no review loops).
