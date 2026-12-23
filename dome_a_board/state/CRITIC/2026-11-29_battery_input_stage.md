# CRITIC 2026-11-29: battery A input stage (J301 to BAT_BANK)

Independent critic, artifacts only. Reviewed: `state/intent/B03_hub.yaml` (lines 7 to 66, 91 to 107, 124), `state/calcs/battery_input_stage.md` and `.py`, the datasheet notes `lm74502.md`, `sqja36ep.md`, `bsc014n06ns.md`, `bss84l.md`, `mmbt3904l.md`, `pmeg10010elr.md`, `tvs_bat_smdj16a.md`, `connectors.md`, `fuses_lowprofile.md`, PRT-009, D-015, D-017.
Checked against the datasheet text myself: `lm74502.txt` p.3 to 6, 10 to 15; `bss84l.txt` p.1, 2, 5; `mmbt3904l.txt` p.1, 2, 10; `pmeg10010elr.txt` p.1, 2. Rendered and read by eye: LM74502 p.4 (absolute maximum table), Molex SD-5569-002 sheet 1 (4-circuit numbering, notes).
Nothing was edited except this file. Nothing is measured.

Marking: [ds] = datasheet value with page, [calc] = my arithmetic, [est] = my estimate with no document in the repo behind it.

## 0. Node list (from the netlist, not from the calc)

| Node | Pins |
|---|---|
| BATA_P | J301.3, F301.1 |
| BATA_F | F301.2, Q301.D, U301.5 (VS), C301.2, C302.1, R303.2, R305.1, D304.K |
| HUB_RB_SRC | Q301.S, Q302.S, U301.8 (SRC), Q304.E, R310.2, D304.A |
| HUB_RB_G | U301.6 (GATE), Q301.G, Q302.G, R304.1, Q304.C |
| HUB_RB_DVDT | R304.2, C303.1 (C303.2 = GND) |
| HUB_RB_VCAP | U301.4, C301.1 |
| HUB_RB_CLB | Q304.B, R310.1, R311.1, C305.1 |
| HUB_RB_CLK | D303.K, R311.2, R312.1 (D303.A = GND) |
| HUB_RB_CLC | R312.2, C305.2 |
| HUB_BYP_G | Q303.G, R306.2, R307.1 (R307.2 = GND) |
| HUB_BYP_D | Q303.D, R303.1 |
| BAT_BANK | Q303.S, R306.1, Q302.D, D301.K, D302.K (+ B5) |
| HUB_PRES_A | R305.2, J301.2, JP301.1 |
| HUB_PRES_B | J301.4, R308.1, JP301.2 |
| HUB_RB_EN | R308.2, U301.1 (EN/UVLO), R309.1, C304.1 |
| GND | J301.1, U301.2, U301.7 (OV), C302.2, C303.2, C304.2, R307.2, R309.2, D301.A, D302.A, D303.A |

Body diodes: Q301 anode SRC, cathode BATA_F. Q302 anode SRC, cathode BAT_BANK. Q303 (P) anode HUB_BYP_D, cathode BAT_BANK. So with the FETs off SRC sits at the lower of the two drains plus a diode drop at leakage current.

## 1. Case table

| Case | What I computed | Verdict |
|---|---|---|
| A. Correct pack, dead bus, start-up | BATA_F 14.6 V. Q303 body diode + R303 trickle the bus at up to 3.1 mA (9.2 V/s into 337 uF, 1.7 to 6.7 V by the time EN trips). EN reaches threshold after 0.19 to 0.57 s at nominal C304 (0.14 to 0.73 s with C304 tolerance, finding 2). T(DRV_EN) 4.1 to 24 ms. Ramp: 60 uA x 337 uF / 22 nF = 0.61 / 0.92 / 1.18 A. Q301 blocks 14.6 V until then (37 % of 40 V). Clamp off: SRC >= 0, D303 reverse biased. Hot-plug overshoot of BATA_F not analysed (finding 3) | holds on paper; ramp and overshoot need bench (B6) |
| B. 7.3 A out, 5.6 A in | 2.69 mohm max 25 C, 4.15 mohm 125 C: 19.6 / 30.3 mV, 143 / 221 mW at 7.3 A; 15.1 / 23.3 mV at 5.625 A. Gate 10.3 to 13.9 V above SRC (p.5): RDS(on) is specified at 10 V, 0.3 V of margin at the pump minimum. No DC load on the gate (Q304 ICEX 50 nA max at 25 C). Conducts both ways when on (p.1) | holds |
| C. No plug, bus live 14.6 V | J301.1 = 0 V. J301.3 = 14.6 V behind 4.71 k: 3.1 mA into a short. J301.2 = 14.6 V behind 224.7 k: 65 uA. J301.4 = 0 V (440 k to GND). Finger or short 3 to 1: 3.1 mA. BUT (a) for up to 2.0 s after a plug is pulled pin 3 is the bus through 2.7 mohm, limited only by F301 (finding 2); (b) a bridge from pin 2 or 3 to pin 4 of less than 0.77 to 2.1 Mohm enables the stage and puts the bus on pin 3 (finding 9) | holds in steady state; fails in the window after unplug |
| D. Reversed pack, dead bus | Steady: BATA_F -14.6 V, SRC about -14.4 V, gate = SRC, Q302 blocks 14.4 V, Q303 VGS about 0 (off), VDS -14.4 V (29 %). EN -4.87 V, allowed while VS <= 0 (p.4). 0.17 mA from the pack. Bus -0.17 V typ at 25 C: taken from the calc's extrapolated typical curve, not re-read. SRC - VS: 0.21 V typ at 25 C, 0.35 V at -40 C against 0.3 V (calc admits). First milliseconds: clamp pulse 1.3 mA + C303 1.5 mA flow through D304 / Q301 body diode: SRC - VS about 0.38 V at 25 C for about 1 ms (finding 4). Removal of the pack: EN is left at -4.87 V on C304 while VS returns to 0 V (finding 1) | steady state: datasheet silent, needs bench (B1); removal: FAILS the EN rating |
| E. Reversed pack onto a live 14.6 V bus | Before: EN 0 V, U301 in shutdown, BATA_F +14.6 V via R303, gate = SRC, C303 at about +14.6 V. After: BATA_F -14.6 V. Q302 VDS 29.0 V static (49 %). Q303: VGS -8.76 V (44 % of 20 V), VDS -62 mV at 6.2 mA (5 % of 130 mA). R303 29.2 V, 6.2 mA, 181 mW (73 % of an ASSUMED 0.25 W). EN: 0 V falling to -4.87 V with 0.69 s; VS = -14.6 V so the limit is V(VS): inside. Q304: base-emitter FORWARD (base fed from GND through D303), no reverse stress; VCE about 0. D303 forward, D304 forward, D302 reverse 14.6 V. C305 charges to about 13.5 V. Gate bump from Q302 Qgd 1.1 to 1.8 V for the time Q304 needs (35 ns delay + 35 ns rise max, p.2) against VGS(th) 2.1 V min at 25 C. Not in the calc: BATA_F rings below -14.6 V at the plug edge (finding 3); EN after the pack is pulled again (finding 1); the three timing windows (finding 2) | static: holds on paper; edge and removal: fails / needs bench (B2) |
| F. Cut-off pack (floating), bus live | Q303 on above 1.5 to 3.3 V of bus. BATA_F = bus - 4.71 k x I. Shutdown: 23 uA, 0.11 V drop. EN threshold needs BATA_F >= 6.16 V worst. During pump start VS depends on what the pump takes FROM VS, which the datasheet does not give. With pump input = output (calc's assumption) VS = 6.0 V at a 9.2 V bus. VS stays above the 3.1 V POR only if input / output <= 2.0 at 600 uA (4.0 at 300 uA) at 9.2 V; <= 3.9 at 14.4 V (finding 5) | datasheet silent, needs bench (B4, which does not test 9.2 V) |
| G. Plug pulled at 7.3 A / at 5.6 A charge | The FETs stay ON for 1.0 s typ, up to 2.0 s (2.8 s from a 26 V bus). The plug contacts therefore always break the full current themselves (Molex: not to be unmated live, finding 10). Board side stays at bus voltage; no kick on BATA_F from the pull. Charge: if A is the only pack the charger output is unloaded with the FETs still on; BATA_F follows the bus up to the TVS (17.8 V min breakdown, 26.0 V clamp). U301 VS 26 V of 65 V, Q303 VGS -15.6 V (78 %), Q304 VCE 13.9 V, C304 0 V (loop open). What the BQ25756 does with its output open is in B1, not checked here; TVS steady rating 6.5 W | stage parts hold; contact wear and charger behaviour not covered |
| H. Bus at the 26.0 V clamp | With pack (FETs on): gate node 39.9 V on C303 = 80 % of 50 V (ceramic rule 50 %). Without pack: BATA_F 26 V on C302 = 52 %; Q303 VGS -15.6 V = 78 %; D303 / D302 reverse 26 V of 100 V; U301 pins inside 65 V. Reversed pack + clamp: Q302 40.6 V = 68 % | semiconductors hold; ceramics over the 50 % rule (finding 8) |
| I. Single-part failures | Table in finding 6. Eight single faults remove the reverse protection or the interlock with no symptom in normal use | FAILS (latent unsafe faults, no test detects them) |
| J. Mis-wired plug | Table in finding 7. None of the 11 wrong arrangements passes more than 66 uA through the pack or closes the FETs onto a reversed pack. Three take EN below its absolute minimum; three enable the FETs onto empty power pins; one drains the bus at 3.1 mA for ever | no high-current fault; FAILS the EN rating in 3 arrangements |
| Pin numbers and polarities | U301 1 EN/UVLO, 2 GND, 3 N.C, 4 VCAP, 5 VS, 6 GATE, 7 OV, 8 SRC (p.3): netlist agrees. C301 VCAP to VS (p.11). BSS84L 1 G, 2 S, 3 D (p.1, style 21 p.5), P-channel, source on the bus: agrees. MMBT3904L 1 B, 2 E, 3 C (p.1, style 6): agrees. PMEG10010ELR pin 1 = K (p.1): D302 / D303 K to bus / clamp, A to GND; D304 A = SRC, K = BATA_F, parallel to the Q301 body diode: agrees. Q301 / Q302 common source as Figure 9-1 (p.14). J301: circuits 1 and 3 are one column, 1 on the board side (SD-5569-002 sheet 1, 5569-04A2 view, rendered): agrees | holds |
| Voltage ratings (80 % / 50 %) | Semiconductors static: all inside. C303 57 % in normal use (finding 8). Hot-plug overshoot not counted anywhere (finding 3) | fails for C303; open for the plug edge |
| Timing claims | On: 0.19 to 0.57 s nominal, 0.14 to 0.73 s with C304 +/-10 % and X7R +/-15 %. Off: 1.61 s worst nominal, 2.0 s with tolerance. Claimed 0.2 to 0.6 s and 1.0 to 1.6 s | FAILS (optimistic on both ends, finding 2) |

## 2. Findings

### 1. HIGH. EN/UVLO is left 4.9 V below its absolute minimum every time a reversed pack is unplugged
- Where: `state/intent/B03_hub.yaml` line 31 to 32 (C304 note "-4.9 V with a reversed pack ... EN may follow VS negative"), line 97 (HUB_RB_EN note "allowed while VS <= 0"); `state/calcs/battery_input_stage.md` line 87 and the last row of 4.6.
- Evidence: LM74502 absolute maximum (p.4, rendered): EN/UVLO min -0.3 V when V(VS) > 0 V; min V(VS) when V(VS) <= 0 V. The steady state with the pack in (VS -14.6 V, EN -4.87 V) is inside. But C304 (4.7 uF) sits directly on pin 1 and holds -4.87 V; after 44 ms of reversed contact it is already below -0.3 V [calc]. When the reversed pack is pulled:
  - bus dead: VS returns to about 0 V in tens of ms (C302 0.1 uF against 100 to 150 uA I(REV), p.5). The limit becomes V(VS) = 0 V; EN is at -4.87 V and decays through R309 only: 2.9 s to reach -0.3 V [calc].
  - bus live: VS goes to +14.6 V through R303 within about 1 ms. The limit becomes -0.3 V; EN is at -4.87 V for 2.9 s.
  Unplugging is the only way out of cases D and E, so every reversed-pack event ends in this state. The source is a 4.7 uF ceramic with no series resistance (56 uJ). The text on p.12 ("can withstand ... as low as -65 V") does not carry the V(VS) condition; the table does, and the table is the rating.
- Same mechanism in three mis-wire arrangements (finding 7) and, marginally, a 2-circuit plug in the loop column.
- Smallest fix: one small Schottky from GND (anode) to HUB_RB_EN (cathode), so the node cannot go below about -0.3 V in any state (33 uA through it with a reversed pack). Check its forward voltage at 33 to 66 uA at -40 C against 0.3 V; if it does not fit, add 10 k between the C304 node and pin 1 as well. Then correct line 32 and line 97 and section 4.1 of the calc. Add "EN pin voltage after removing the reversed supply" to bench B1 and B2.

### 2. HIGH. The reversed-pack-on-live-bus case is not closed: three time windows remain, and the stated times are optimistic
- Where: intent line 31 (C304 "0.2 to 0.6 s ... 1.0 to 1.6 s"), line 7; calc lines 76 to 86, 190 (case 2 "Verdict: pass"); `DECISIONS.md` D-017 ("on 0.2 to 0.6 s ... off 1.0 to 1.6 s", "passes all eight cases").
- Evidence, recomputed with EN rising 1.16 / 1.32 V, falling 1.027 V, sink 0 to 5 uA with NO minimum (p.5):
  - On-delay at 14.6 V: 0.188 s with zero sink and nominal C304 [calc]. The script's "0.21 s at the least" uses the TYPICAL 3 uA sink for its fast corner (`battery_input_stage.py`, `t_on(vp, EN_SINK_TYP, EN_R[0])`), although the same file says no minimum is given. With C304 -10 % it is 0.167 s; with X7R -15 % over temperature as well, 0.144 s. DC-bias loss of an unchosen 0805 4.7 uF part comes on top and cannot be checked. Slow corner at 9.2 V: 0.575 s nominal, 0.73 s with +10 % +15 %.
  - Off-delay: 220 k x 4.7 uF x ln(4.867 / 1.027) = 1.61 s nominal; 1.77 s at +10 %; 2.03 s at +10 % +15 %; 2.2 to 2.8 s if the bus was at the TVS clamp when the plug left [calc].
  - Window (a): for up to 2.0 s after ANY plug is pulled from a live bus the FETs are enhanced and J301.3 is the bank through 2.7 mohm. A battery swap is exactly when a wrong plug is fitted. A reversed pack (or the loop wire of a mis-crimped plug across circuits 1 and 3) then sees 29.2 V across pack + harness + fuse; VS stays positive, so neither U301 nor Q304 acts; only F301 and the pack protection end it.
  - Window (b): loop pins mating first by more than 0.14 to 0.19 s (plus 4 to 24 ms pump start).
  - Window (c), not in the calc: power pin open while the loop stays closed (backed-out terminal, broken pack lead, half-pulled plug). EN is then held by the bus through the on FETs with no time limit.
- The calc lists (a) and (b) as "not covered" (section 6 item 6) but case 2, the intent status and D-017 read as a pass.
- Smallest fix: state the recomputed numbers (on 0.14 to 0.73 s, off up to 2.0 s) in the intent, the calc and D-017; write the remaining windows into the PRT-009 text as an explicit exception for Adi rather than "pass"; fix the script's fast corner to zero sink and add C304 tolerance; bench B2 and B7 to record the real times on the chosen capacitor. A shorter off-time cannot be had from this RC without losing the on-delay (both scale with C304), so it is a decision, not a value change.

### 3. MEDIUM. Hot-plug overshoot on BATA_F is not analysed; the 49 % figure for Q302 is the static value only
- Where: calc line 154 to 155, line 190 ("BATA_F goes to -14.6 V at once"); intent line 17, line 59 (C302).
- Evidence: BATA_F carries only C302 (0.1 uF ceramic) and has no clamp (D301 is on the bus side). A pack is a stiff source behind lead inductance. A step into an under-damped LC overshoots by up to the step height. Step in case E = 29.2 V, so BATA_F can swing toward -44 V; with about 0.3 uH and 0.12 ohm in the loop [est, no harness or pack impedance in the repo] about -41 V. Then Q302 VDS is about 55 V of 60 V (92 %, over the 80 % rule; V(BR)DSS is given at 25 C only), C302 sees 41 V of 50 V, and the larger swing raises the Qgd gate bump above the 1.8 V of calc 4.4. Case D: about -28 V. Normal first plug-in: about +28 V on C302 (56 %) and across Q301 (70 % of 40 V). Energy is small (C302 holds under 0.2 mJ; Q302 is avalanche rated, p.3), so damage is unlikely, but the rating claim is unsupported.
- Smallest fix: scope BATA_F and Q302 drain-source in B1 / B2 with a real pack lead length (a 0.1 A bench supply will not show it); if it rings, add a damped capacitor (for example 1 uF in series with 1 ohm) or a bidirectional TVS from BATA_F to GND, and raise C302 to 100 V.

### 4. MEDIUM. SRC exceeds V(VS) + 0.3 V during the clamp pulse, and in steady state when cold
- Where: calc line 136; intent line 55 (D304).
- Evidence: limit SRC <= V(VS) + 0.3 V for VS <= 0 (p.4). The calc checks 3.9 uA only. For the first millisecond the clamp's own currents (R312 / C305 1.3 mA, C303 through R304 1.5 to 2.9 mA) return to the pack through D304 and the Q301 body diode: PMEG10010ELR typ 0.35 V at 1 mA, 0.42 V at 10 mA at 25 C, 0.45 V at 1 mA at -40 C (pmeg10010elr.md, Fig. 4 p.6, curve). Body-diode drop of the SQJA36EP at milliamps: NOT FOUND. Steady state: 0.35 V at -40 C by the calc's own number, inside only above about -18 C.
- Smallest fix: measure V(SRC) - V(VS) on the edge as well as at rest in B1; if over, a lower-drop Schottky for D304 (40 V is enough: it sees 14.6 V, about 28 V with overshoot). State in D-017 that PRT-009 is not shown on paper below -18 C.

### 5. MEDIUM. Start-up of U301 through R303 rests on one optimistic assumption, and B4 does not test the worst bus voltage
- Where: calc lines 101 to 109; intent line 22 ("starts ... down to a 9.2 V bus (VS 6.0 V worst)"); bench B4 line 221.
- Evidence: the datasheet gives the pump OUTPUT current (162 / 300 / 600 uA at VCAP - VS = 7 V, p.5) and nothing on the VS current while it runs. A pump that lifts 12 V above a 3.2 V supply (p.5) cannot be 1:1. Budget at a 9.2 V bus: (9.2 - 3.1) / 4.71 k = 1.30 mA less 86 uA = 1.21 mA: VS falls through the 3.1 V POR if the pump takes more than 2.0 times its 600 uA output (4.0 times at 300 uA) [calc]. Result would be a hiccup, not damage. B4 raises the bus to 14.4 V and 12.0 V only.
- Smallest fix: add a 9.2 V run to B4 with VS on a scope; keep "lower R303" as the stated fallback (2.2 k gives 387 mW with a reversed pack, so it would need a 2512 or two parts).

### 6. MEDIUM. Eight single-part faults silently remove the protection (case I)

| Fault | Effect | Safe? |
|---|---|---|
| Q303 open, or gate-source short, R303 open, R306 short, R307 open | no bypass: cut-off pack not recovered | safe, visible |
| Q303 drain-source short | bypass no longer bus-gated: reversed pack on a dead bus draws 3.1 mA through D302, bus below -0.3 V (worse than the old 22 k) | UNSAFE, silent |
| R306 open or R307 short | VGS = -bus: -14.6 V (73 %), -26 V at the clamp (130 % of 20 V) | degrades, silent |
| R303 short | Q303 alone between the bus and a reversed pack: 29 V across 10 ohm, far over 130 mA | UNSAFE (rare mode) |
| Q304 open, base-emitter short, R310 short, D303 open | no clamp: gate held by C303 while SRC falls, 8.7 V (bus dead) to 17.5 V (bus live) gate-source by the calc's own 4.4, unless U301 holds it (datasheet silent) | UNSAFE, silent |
| R312 open or C305 open | only 2.9 uA of base drive: cannot carry the 1.5 to 2.9 mA from C303; FETs on for milliseconds on a reversed pack | UNSAFE, silent |
| R311 open | clamp for 0.5 ms only, then nothing holds the gate but U301 | unknown, silent |
| Q304 collector-emitter short, C304 short, R309 short, R305 or R308 open | FETs never on | safe, visible |
| D303 short | clamp still works; Q304 emitter-base then sees most of every SRC rise faster than 22 ms (470 k x 47 nF), over 6 V VEBO (p.1) at each turn-on | degrades, silent |
| D304 open | SRC - VS limit rests on the Q301 body diode (NOT FOUND) | unknown, silent |
| D304 short | Q301 bypassed: pack reaches the bus through the Q302 body diode with no inrush control | degrades, silent |
| D302 open | no clamp on a dead bus | silent |
| D302 short | bus shorted | visible |
| C304 open | no mating delay and no hold: U301 starts 4 to 24 ms after the loop pins touch | UNSAFE with loop-first mating, silent |
| R309 open | off only by the internal sink (3 uA typ, no minimum, p.5): FETs stay on 20 s or more after unplug | UNSAFE, silent |
| R305 or R308 short | EN 7.3 V, on-delay about 0.09 s | degrades, silent |

- Smallest fix: make B1 and B2 (current-limited reversed supply, bus dead and live) a per-board production test, not only a bring-up test, and add "pull the loop, time the FETs opening" (finds C304 / R309). Fit R309 as two resistors in parallel.

### 7. MEDIUM. Mis-wired plug (case J): no high-current fault, but three arrangements break the EN rating
Header as drawn (SD-5569-002 sheet 1): right column 1 (board side, GND) and 3 (BATA_P); left column 2 (HUB_PRES_A) and 4 (HUB_PRES_B). Loop wire = L. Six loop placements, two polarities each:

| L on | + / - on | Bus dead | Bus live | Verdict |
|---|---|---|---|---|
| 2, 4 | 3 / 1 | correct | correct | |
| 2, 4 | 1 / 3 | case D | case E | as D / E |
| 1, 3 | 4 / 2 | VS 0 V, EN +4.87 V, 22 uA | same; R303 feeds 3.1 mA into the loop wire for ever (45 mW, 74 mAh a day) | no damage; bus drain |
| 1, 3 | 2 / 4 | VS 0 V, EN -4.87 V: below V(VS) | same | EN RATING |
| 1, 2 | 3 / 4 | pack floats: VS +4.87 V (above POR), EN -4.87 V against -0.3 V | VS 14.3 V, EN about -0.16 V; R305 to GND 66 uA | EN RATING (bus dead) |
| 1, 2 | 4 / 3 | EN positive, VS slightly negative: allowed | EN 14.4 V, FETs ON onto pack - on the bus; C304 at 14.4 V of 25 V (58 %) | no damage |
| 3, 4 | 2 / 1 | BATA_F fed through 220 k, EN high, U301 browns out | EN 7.3 V, FETs on, empty power path | no damage, no function |
| 3, 4 | 1 / 2 | BATA_F slightly negative, EN >= VS | EN 7.0 V, FETs on | no damage |
| 1, 4 | 3 / 2 or 2 / 3 | EN tied to GND through R308: never on. Pack loaded by R305, 66 uA | same | safe, no function |
| 2, 3 | 4 / 1 | EN 7.3 V, VS 0 V: allowed | FETs on after about 0.1 s, empty power path | no damage |
| 2, 3 | 1 / 4 | EN -7.3 V, VS 0 V | EN -7.3 V with VS +14.6 V, 66 uA available | EN RATING |

- Also: connectors.md note A (line 606) says a 2-circuit receptacle may enter one end of a larger header. A dock-pack plug in the right column is correct polarity with no loop (stage stays off, 3.1 mA). Whether it can enter the left column turned over is NOT FOUND; if it can, EN sits at about -0.3 V with VS positive on a dead bus.
- Where: calc section 6 item 4 (line 209) names only one of these and leaves it "not covered".
- Smallest fix: the diode of finding 1 removes all three rating violations. Put the table (or a pointer to this one) in the calc; keep the continuity check of the plug in the build procedure.

### 8. MEDIUM. C303 is over the 50 % ceramic rule in normal operation
- Where: intent line 44: "Sees up to 28.5 V (gate node): 57 % of 50 V".
- Evidence: gate node = VS + 13.9 V max (p.15) = 28.5 V on a 50 V X7R: 57 %; 39.9 V = 80 % at the TVS clamp. The file states the figure and does not flag it. (C603 has the same note at 80 %.) Calc table 4.6 leaves C303 out.
- Smallest fix: 22 nF 100 V X7R 0603; add the row to 4.6.

### 9. MEDIUM. With no plug, under 1 Mohm of leakage onto the loop return enables the stage
- Evidence: EN reaches 1.16 to 1.32 V when anything at bus voltage reaches HUB_PRES_B through less than 2.1 Mohm (zero sink) / 0.77 Mohm (5 uA sink) in addition to the 440 k [calc]. J301.3 (14.6 V) is the neighbour of J301.4 at 4.2 mm; JP301 pads and TP303 are on the same nets. lm74502.md concern 3 already names a humid, contaminated board as the reason for a pull-down. The result is the old state: bus on an empty pin through 2.7 mohm.
- Smallest fix: none without more loop current; keep JP301 pads and the EN net away from BATA_F / BAT_BANK copper, coat the area, and note the figure in RISKS. A lower R309 with the same ratios costs standing current.

### 10. MEDIUM. The stage guarantees that the plug breaks full load current, against the maker's note
- Evidence: SD-5569-002 sheet 1 note 9: "CONNECTORS ARE NOT TO BE MATED AND UNMATED WHILE CIRCUITS ARE LIVE" (also connectors.md line 114). The FETs open 1 to 2 s after the loop opens, so the tin contacts of circuits 1 and 3 break up to 7.3 A DC at every unplug, on terminals already at 91 % of their 8 A table rating (intent line 12). Mating is fine (FETs close 0.14 s or more after the pins land).
- Smallest fix: procedure and silkscreen: loads off (or bus otherwise fed and pack idle) before unplugging battery A; record it with the INT-003 exception.

### 11. LOW. Q304 reverse base-emitter voltage is argued for DC only
- Calc line 135 bounds it at 1.3 V from the R310 / R311 divider. Dynamically the base is tied through C305 and R312 to the cathode of D303 (Cd 28 to 70 pF, pmeg p.5) and follows the emitter only through R310: about 33 us [calc]. An SRC rise of more than about 7 V faster than that exceeds VEBO 6.0 V (p.1) with roughly 1 nC behind it. The 5 ms inrush ramp is slow enough; a bus stepped up by a hot-plugged dock pack is not shown to be. Fix: small-signal diode across base-emitter (anode on the emitter), or show the fastest SRC edge.

### 12. LOW. Driver start delay range
- Intent line 36 and calc line 85 give 5.2 to 19 ms using 6.5 V typ only. With VCAP UVLO 5.7 to 7.5 V (p.6) and 162 to 600 uA (p.5): 4.5 to 21.8 ms; 4.1 to 24 ms with C301 +/-10 % [calc].

### 13. LOW. Gate bump margin is a 25 C figure
- 1.8 V max bump against VGS(th) 2.1 V min at 25 C (bsc014n06ns p.5). The threshold at 85 C (Diagram 10, p.9) was not read by the calc or by me; the bump grows with the overshoot of finding 3. Covered only by B2.

### 14. LOW. Stale or missing text
- Intent line 7 and line 12 still say the 4-circuit header "needs a DECISIONS entry": D-017 exists.
- R303 181 mW of an ASSUMED 0.25 W: no part, no derating curve; 73 % holds only up to the resistor's rated ambient.
- F301 at 7.3 A is 78 to 80 % of a hot 10 A blade fuse and the connector is at 91 % (fuses_lowprofile.md line 141, intent line 12): both already logged, both still need Adi's exception.
- With JP301 closed none of the interlock exists (stated in the intent).

## 3. What I could not check

- Anything the LM74502 does with VS negative beyond the table: gate state, SRC current, the blank SRC minimum, whether EN really clamps below the table limit. Datasheet silent.
- LM74502 VS current while the charge pump runs. Datasheet silent.
- Lead inductance and impedance of the CU-JAS351, its behaviour in cut-off and when reversed: no pack datasheet in the repo. Finding 3 rests on my estimate.
- PMEG10010ELR forward voltage below 0.1 mA and at temperature: I used the values in pmeg10010elr.md and the calc; I did not re-read Fig. 4 on the rendered page. The -0.17 V bus figure in case D is therefore the author's number, not mine.
- BSC014N06NS threshold against temperature (Diagram 10) and SOA; SQJA36EP body-diode drop at low current. Not read.
- -40 / 85 C behaviour in general: the datasheets give 25 C (and some 125 C) points only for Q303, Q304, Q302 leakage and thresholds; no 85 C or -40 C numbers exist to compute with.
- DC-bias and temperature behaviour of C304, C303, and the rating of R303: parts not chosen.
- Whether a 2-circuit Mini-Fit plug enters the left column of the 4-circuit header: needs real parts.
- BQ25756 behaviour when the pack is pulled during charge, the INA228 and loads on a bus at -0.2 V, the NTC lead with a reversed pack: outside this block.
- The KiCad schematic: this review is of the intent netlist only.
