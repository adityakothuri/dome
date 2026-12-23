VERDICT: WORKS (solar input + charger hardware). FIT to build. No hardware change needed in this domain. Findings: 0 BLOCKER, 1 HIGH (firmware dependency, not a board defect), 3 MEDIUM, 5 LOW.

# Independent audit: solar input, OVP barrier and BQ25756 charger (2026-12-20)

Scope: sheets 03 (PV input), 04 to 07 (charger), 08 / 09 (A-pack temperature gates), 10 (charge OV barrier), and the A-pack charge path on sheet 11, as far as it decides whether charge reaches a pack.
Inputs: `out/d107/netlist.xml` (all values and connections below come from it), `out/fab/BOM_JLC.csv`, BQ25756 datasheet SLUSEN5A (`refs/datasheets/txt/bq25756.txt`), BQ25756EVM guide SLUUCT7D, the BSC0805LS datasheet (rendered page 4), state datasheet extracts, `state/calcs`, `state/DECISIONS.md`, `state/RISKS.md`, `out/BRINGUP.md`, `out/HARNESS.md`, `out/PI_SOFTWARE.md`.
The schematic files 03 and 11 to 14 are newer (23:21) than the netlist (22:46, 19 Dec). D-107 (commit e9fe854) says the netlist is unchanged. I did not re-export it.
Nothing in the design was edited.

## Answers to the four questions

### 1. Panel compatibility

Thresholds come from the netlist (R107 1 M, R108 130 k, R109 26.1 k, all 0.1 %) and from SLUSEN5A p.8 and p.10:
- ACOV trip (stops charging): 52.45 / 53.15 / 53.42 V across the IC reference spread. Including resistor tolerance it is 52.34 to 53.52 V. Release: 50.2 to 51.3 V.
- ACUV stop: 8.11 to 8.19 V. Restart: 8.47 to 8.58 V.
- Input-regulation floor with no firmware (VACUV_DPM 1.198 to 1.222 V): 8.87 to 9.05 V.
- VAC: abs max 85 V (p.6), recommended max 70 V (p.7).
- PV TVS 5.0SMDJ54CA / 54A: VRWM 54 V, VBR 60.0 to 66.3 V, IR 2 uA at VRWM (`state/datasheets/5.0smdj54ca.md`, maker p.3).
- Hardware input-current limit: KILIM / R117 = 48 to 52 A·kΩ / 7.15 kΩ = 6.71 to 7.27 A (p.9, specified at RAC_SNS = 2 mΩ; R101 is 2 mΩ).

Panel data:
- Renogy RNG-100D-SS V2.1, read from the maker PDF: Voc 22.3 V, Vmp 18.6 V, Isc 5.86 A. Coefficients: Voc -0.28 %/C, Pmax -0.37 %/C, Isc +0.048 %/C. NOCT 47 C. Max series fuse 15 A.
- ECO-WORTHY 100 W: three variants are sold. These figures come from retail and blog listings, not a maker datasheet, and are NOT VERIFIED:
  - US-L02M100-B-1: Voc 24.5 V, Vmp 20.2 V, Isc 5.20 A.
  - L02M100-1 manual: Voc 22.7 V, Isc 5.55 A.
  - Older listing: Voc 21.6 V, Isc 6.11 A.
  - The only Voc coefficient found is -0.38 %/C (AU listing). I used it for every ECO-WORTHY row.

Temperatures used:
- Kisangani in January has an average low of 19 to 22 C and a record January low of 10 C (1950).
- The coldest realistic cell temperature at dawn is 15 C. 10 C is the record bound.
- Hot cell: 65 C (NOCT 47 C, scaled to 1000 W/m² and a 32 C ambient).

| Case | 2S Voc at 25 C | 2S Voc at 15 C / 10 C | Charger starts? | ACOV trips? | TVS conducts? | Abs max on PV path | Hot Vmp (65 C) vs input floor 9 V |
|---|---|---|---|---|---|---|---|
| Design assumption (22 V, -0.35 %/C) | 44.0 V | 45.5 / 46.3 V | yes, restarts at 8.5 V | no (52.3 V min) | no (54 V stand-off) | all inside (highest stress: 100 V FET / cap at 46 %) | 29.5 V string, well above |
| Renogy RNG-100D-SS ×2 series | 44.6 V | 45.9 / 46.5 V | yes | no; would need -37 C | no | inside | 31.0 V |
| ECO-WORTHY 24.5 V variant ×2 series | 49.0 V | 50.9 / 51.8 V | yes | no at DRC dawns; trips only below about 7 C cell | no (51.8 < 54) | inside (52 % of 100 V) | 32.3 V |
| ONE panel only (any of the above) | 21.6 to 24.5 V | up to 25.9 V | yes | no | no | inside | 14.4 to 16.2 V: above the 9 V floor. Near a full battery (14.2 to 14.5 V) the BQ25756 runs in buck-boost (p.21). Works at about half power |
| Two panels in PARALLEL by mistake | 21.6 to 24.5 V | up to 25.9 V | yes | no | no | inside | Same voltages as one panel. Isc 10.8 to 12.7 A at 65 C, but the charger draws at most 6.71 to 7.27 A (ILIM): F201 runs at 73 % of 10 A and J201 pin 3 at 73 % of 10 A. Works |
| Reversed string | n/a | n/a | no; nothing flows, by design | n/a | no | inside (see below) | n/a |

Reversed string, traced through the netlist:
- PV_NEG goes to about +Voc. The Q201 body diode (source GND, drain PV_NEG) is reverse biased.
- D205 (54 V bidirectional, VBR at least 60 V) blocks.
- The Q201 gate is held at about -0.7 V by D202 conducting forward, so Q201 stays off.
- D207 and D206 clamp PV_POS to -0.7 V against GND.
- D201 and D204 are bidirectional and see 52 V at most, under their 54 V stand-off.
- Q201 VDS is 51 V against 100 V. VAC, ACP and ACN are held at -0.7 V by D110, D111 and D112 (abs min -0.3 V, but these Schottkys carry only leakage here).
- Result: no current flows and no part is overstressed.

Input regulation below the hot Vmp:
- The hardware floor (8.87 to 9.05 V) is far below every hot Vmp, so it never sits above the MPP.
- With firmware, EN_MPPT sweeps down to the VAC_DPM register value (p.29).
- Without firmware, MPPT is off and the floor is the only input regulation (see M3).

### 2. Charger configuration (numbers from the netlist, rules from SLUSEN5A)

| Item | Value | Datasheet | Result |
|---|---|---|---|
| Pin map U101 | all 37 pins | Table 4-1 p.3 to p.5 | matches. NC pins 15, 16 and 31 float, as required. Pin 37 (thermal pad) is PGND. VAC pins 32 and 33 are tied, with the divider on pin 33 |
| Footprint TQFN-36 L6.0-W5.0 | pads 1 to 10 along the 6 mm side, numbered counter-clockwise, EP = 37 | Fig 4-1 p.3 | consistent (orientation rotated 90°) |
| Charge voltage, Q105 off (no firmware) | 1.536 × (1 + 249/32.0) = 13.49 V. Range 13.21 to 13.75 V over the VFB register range | VFB_NOM 1.536 V, ±0.5 % (p.8) | under 14.6 V |
| Charge voltage, Q105 on (Pi CHG_VABS) | 14.22 V. Register maximum 14.50 V; +0.7 % gives 14.60 V | p.8, register 0x00 (p.39) | cannot exceed about 14.6 V by hardware. Hardware is good for LiFePO4 4S |
| ICHG pin, no firmware | R181 6.81 k + R114 15.8 k = 22.61 k: 2.12 / 2.21 / 2.30 A | KICHG 48 / 50 / 52 A·kΩ (p.8), 5 mΩ R102 present | under the A-pack maximum of 3.45 A even if all of it goes into one pack. 102 % of the 2.25 A standard rate |
| ICHG, both A packs + ICHG_A_EN | 6.81 + (15.8 ∥ 1.82) = 8.44 k: 5.69 to 6.16 A | same | needs the Pi loop (D-044 / D-065, accepted) |
| ICHG, any dock line | 6.81 k: 7.05 to 7.64 A | same | needs the Pi loop. Pi-hang residual is accepted (D-065, R-020) |
| Input current limit | 7.15 k: 6.71 to 7.27 A | KILIM p.9; RILIM ≤ 50 k (p.7) | above the string Isc. ILIM pin RC (R138 / C135) follows the EVM |
| fSW | 133 k: 212 / 250 / 288 kHz | p.12 | inside 200 to 600 kHz |
| TS (charger) | 12.7/(10+12.7) = 55.9 % of REGN, fixed | JEITA normal band T2 (68.25 %) to T3 (44.75 %), p.10 | always "normal"; pack temperature is handled by U102 / U104 per pack |
| CE | JP102 0R fitted: CE = 14.6 × 4.62 k / 1.005 M = 0.07 V | VIL 0.4 V (p.13) | charging enabled with no host. With JP102 removed, CE ≤ 3.2 V (abs max 6 V) |
| Sense | RAC 2 mΩ (R101), RBAT 5 mΩ (R102); 10 Ω + 470 nF + 2 × 100 nF filters | p.5, p.7; EVM R5 / R6 10 Ω, C34 470 nF | as specified. 0.11 W and 0.29 W at maximum current |
| Inductor L101 | SRP1265A-100M. LCSC C840531 is listed as SRP1265A-100M. 10 µH ±20 %, DCR 13.2 / 16.5 mΩ, Isat 15.5 A, Irms 10 A | L 2.2 to 15 µH, RDCR 1.75 to 60 mΩ (p.7) | inside. Buck ripple at 52 V in, 14.5 V out, 212 kHz, 8 µH = 6.2 A p-p. Peak 7.64 + 3.1 = 10.7 A (69 % of Isat). Irms about 7.8 A (78 %) |
| FETs Q101 to Q104 | BSC0805LS (C534374 confirmed as BSC0805LS). 100 V, RDS(on) 8.5 mΩ max at 4.5 V, Qg 20 nC max (0 to 4.5 V) | maker datasheet p.4 (rendered) | VDS: 52 V cold Voc = 52 %. Logic level for the 5 V REGN drive (DRV_SUP = REGN through 10 Ω, as on the EVM) |
| Gate-drive power from REGN | (VAC - 5) × Qg × fSW. Buck mode switches two FETs: 47 V × 40 nC × 288 kHz = 0.54 W | 1 W SOA (p.21) | inside (the calc's 4-FET figure of 1.08 W is conservative) |
| Bootstrap | D101 / D102 PMEG10010 from DRV_SUP, 100 nF | EVM uses external V1FM10 boot diodes | matches the EVM |
| CIN | Polymer 8 × 15 µF × 0.8 = 96 µF minimum, plus about 8 µF of biased 100 V MLCC | ≥ 80 µF after derating (p.7) | pass. Polymer ripple 2.35 A rms each (SXV table), four or more in parallel against 3.7 A rms |
| COUT | 4 × 39 µF × 0.8 polymer + 4 × 3.8 µF MLCC = 140 µF (two of the polymers sit behind 5 mΩ) | ≥ 80 µF (p.7) | pass |
| Cap voltage ratings | PV side: 100 V parts at 52 V (52 %). Output side: 35 V polymer / 50 V MLCC at 14.6 V (42 % / 29 %). ACP-ACN and SRP-SRN 16 V caps see ≤ 0.3 V | 16.1 rule | inside, except the logged 52 % ceramic exception (PLAN exception 19, not new) |
| Compensation | internal and automatic (p.21) | none to check on paper | see M2 |

### 3. OV barrier, reverse polarity and fuse path (J201 to charger to packs)

- J201 pin 3 is PV+ and pin 1 is PV-. These match `out/HARNESS.md` (cavity 3 red, cavity 1 black).
- F201 is a 0451010.MRL (LCSC C44479), 10 A, 125 V, 5.6 mΩ: 0.2 W at 6 A.
- Q201 is a low-side N-FET in the return. Gate = PV+ through 100 k / 1 M, clamped by a 12 V zener (VGS rating ±20 V). Conduction loss at 6 A is about 0.25 to 0.4 W. Reverse case: see 1.
- The OV barrier U105 (LM74800-Q1) uses a common-drain pair Q108 / Q109.
  - OV trip = VOVR × (124 + 10)/10 = 16.01 / 16.50 / 16.98 V; release at 15.14 V. That is 1.5 V above the highest possible charge voltage (14.50 V), so it never blocks normal charging.
  - EN = VS through 100 k, so the barrier is on whenever the charger output is up.
  - RTN is left floating, as `lm7480-q1.md` (p.3) requires.
  - Gate drive is 10 V minimum, against the BSC0805LS ±20 V gate rating.
- Per-pack path A1 (U304):
  - EN comes from A1_CHG_EN: the TLV7022 open-drain wired-AND, pulled up to REGN through 100 k.
  - OV is tied to GND (disabled). SW, VSNS, C and VS are on the middle node. The DGATE FET has its source at A1_CHG_IN, so current flows bus to pack only.
- A2 mirrors A1. The dock paths are enabled only by the Pi lines P1_CHG_EN / P2_CHG_EN, with 2.7 k pull-downs.
- Nothing in this chain blocks normal charging if the pack NTC is plugged in and reads 2.2 to 42.9 C nominal (`calcs/a_pack_temp_gate.md` via BRINGUP).

### 4. What stops charging on day one

1. No Pi charge service: only the A packs charge, at 2.12 to 2.30 A in total, held at 13.49 V, with no MPPT. The docks get 0 A (H1).
2. An A-pack NTC lead not plugged into J101 / J102: that pack never charges. This is fail-safe and is stated in HARNESS line 48.
3. Pack fuses not pushed into F301 / F321 (the holders are fitted, the fuses are bought separately).
4. A charger-start problem in this untested output topology (M2): the only one with no paper answer.

No resistor value, pin, rating or threshold in this domain stops charging.

## Findings

### H1 (HIGH, a firmware dependency; not a board defect): with no Pi charge service, the docks never charge and the A packs get about 30 W
- Evidence:
  - P1_CHG_EN and P2_CHG_EN connect only to J1001.1 and J1001.6 (Pi), with R429 / R459 2.7 k to GND (netlist). U407 and U437 EN/UVLO are therefore below 0.3 V with no Pi.
  - The ICHG pin sees 22.61 k: 2.12 to 2.30 A.
  - CHG_VABS is pulled down by R113 2.2 k: the hold is 13.49 V.
  - EN_MPPT resets to 0 (register 0x1A, p.45) at every POR. Every dawn is a POR, because CHG_BAT bleeds to 0 V behind the U105 ideal diode overnight (p.20; `calcs/dawn_start.md` item 1).
  - `state/RISKS.md` line 578: "OPEN, HIGH, Pi software does not exist."
- Why it matters: 168 Wh of the 283 Wh bank (the two docks) gets no charge. The A packs get at most about 30 W even in full sun.
- What would settle it:
  - The Pi charge service of `out/PI_SOFTWARE.md` section 3, running and bench-tested on board 1 before the box is sealed: re-initialise after every charger POR, enable the docks, run the 100 ms loop, set CHG_VABS.
  - Or an owner decision to deploy A-only charging until it exists.

### M1 (MEDIUM): A-pack charging stops at 42.9 C nominal pack temperature; the v2 box temperature in sun is not on file
- Evidence:
  - U104 / U102 window: REGN ratios 0.729 (cold) and 0.4465 (hot) from R146 / R147 / R148. My recalculation with a 10 k B3435 NTC and 2.2 k + 22 Ω in series, ∥ 226 k, under 9.09 k gives 2.9 C and 42.1 C.
  - BRINGUP lines 74 to 84 quote 2.2 / 42.9 C nominal, with a worst-case stack of 0.1 / 44.8 C (`calcs/a_pack_temp_gate.md`).
  - The only box model on file is `calcs/thermal.md` section 3: 64 C box air at 45 C outside, which is +19 K, for an older enclosure.
  - Kisangani January highs are about 31 C. The same +19 K gives about 50 C box air.
- Why it matters: if the packs sit above about 43 C from late morning, A-pack charge stops through the best solar hours. This is correct protection, but it costs energy.
- What would settle it: log one A-pack case temperature in the v2 box in direct sun for a full day before deployment. If it exceeds 40 C, decide on shading or venting, or accept morning-only A charging.

### M2 (MEDIUM): the charger has never run into this output topology; every dawn it starts with 0 V on its output
- Evidence:
  - The BQ25756 output reaches the packs only through JP101, U105 (ideal diode + switch) and a per-pack LM74800 (netlist, sheets 10 and 11).
  - The datasheet says that at start-up "the device toggles the SW node for about 40ms to determine the correct compensation values for a given set of passives. If the battery is above VBAT_LOWV, then SW2 is toggled. SW1 is toggled otherwise" (p.21).
  - Here CHG_BAT is always 0 V at dawn, so the loop is always tuned on about 140 µF of output capacitors with no battery, and then runs into a battery through two ideal diodes.
  - After termination with no firmware, the output is cut off from the packs. CHG_BAT then decays about 0.32 V in about 65 ms, and the charger restarts in a loop (`calcs/dawn_start.md` section 3).
  - The datasheet says nothing about either case.
  - BRINGUP "Before sealing" item 2 already makes this the first-board test.
- Why it matters: this is the station's only charger. Unstable compensation or a restart loop that trips the U105 OV barrier would stop all charging.
- What would settle it: run BRINGUP "Before sealing" 2 on board 1 and pass it before any other board is trusted:
  - 36 V and 12 V input (buck and boost);
  - one A pack, then two;
  - scope CHG_BAT and SW1 / SW2 through start-up, CC to CV, termination and restart.

### M3 (MEDIUM, known; firmware): with no firmware the input regulates at 9 V, so in dim light the string is pulled to 9 V and delivers about 27 % of what is available
- Evidence:
  - VAC_DPM POR value 4.2 V, so the ACUV pin rules (p.29, register 0x08 p.40). The ACUV pin gives 8.87 to 9.05 V.
  - Charger demand with no firmware is about 2.21 A × 13.5 V / 0.93 ≈ 32 W. When the string can give less than that (about 16 % sun), the operating point falls to the 9 V floor.
  - There P ≈ 9 V × Isc, against about 33 V × 0.92 Isc at the MPP: 27 %.
  - Already stated in `out/PI_SOFTWARE.md` line 24.
- Why it matters: it costs energy in overcast mornings and rain. It is self-limiting in bright sun, because the 2.2 A ceiling caps the demand. D-064 set the 9 V floor so that one shaded panel at 80 m still charges, which is a fair trade.
- What would settle it: the firmware rewrites EN_MPPT and VAC_DPM after every POR (H1). Run the bench case 6 of `dawn_start.md`.

### L1 (LOW): a 24.5 V-Voc "100 W" panel leaves the smallest ACOV margin, and would lock out a cold Dallas burn-in
- Evidence:
  - ECO-WORTHY US-L02M100-B-1 ×2: 49.0 V at 25 C. At -0.38 %/C that is 51.8 V at a 10 C cell, against an ACOV minimum of 52.34 V. ACOV trips below about 7 C cell.
  - At -10 C (the Dallas case in `calcs/pv_cold_voc.md`) it reaches 55.5 V. ACOV holds the charger off until the panels warm, and the string is over the 54 V TVS stand-off but under VBR 60 V minimum (no conduction, BQ25756 VAC still under 70 V).
  - Renogy RNG-100D-SS has a large margin (it would need -37 C).
- Why it matters: no effect in the DRC. A cold-morning burn-in in Texas could show "charger not starting" until about mid-morning.
- What would settle it: put the actual panel's label Voc and coefficient in `state/` (R-002 is still open) before buying. With a Voc above 23 V, burn in above about 7 C cell, or accept the dawn lock-out.

### L2 (LOW): the 13.49 V no-firmware hold may never reach the pack BMS balancing threshold
- Evidence: the hold is 13.49 V, which is 3.37 V per cell (netlist R110 / R111). The pack BMS balance-start voltage is not on file. Balancing in common 4S LiFePO4 BMSs starts higher, but that is not verified for these packs.
- Why it matters: months of A-pack cycling with no balancing lets cell imbalance grow, and capacity drops.
- What would settle it: get the balance-start voltage from the pack vendors. Have the firmware raise CHG_VABS (14.22 V) on a schedule.

### L3 (LOW, traceability): the stored gate output `out/d107/intent_rules.txt` was run on the intent YAML, not on the KiCad netlist
- Evidence:
  - The stored file's header says "source: intent block files"; it has 31 FAIL lines.
  - `scripts/intent_rules.py --kicad-netlist out/d107/netlist.xml` gives 55 FAIL lines.
  - In this domain the extra lines are: R22 "D206 ... its voltage is not checked against the pin it protects" (D201, D204 and D205 are not flagged either), and four R23 "table self-test ... gives no new FAIL line" (the pack-isolation rule is inert on the netlist).
  - No charger value differs between the two runs.
- What would settle it: store the netlist run as the gate. Add D201, D204, D205 and D206 to `rules.yaml` zener_clamps against VAC 85 V.

### L4 (LOW, doc): `calcs/thermal.md` uses a no-firmware ceiling of 3.32 A (R114 alone)
- Evidence: line 71 of thermal.md, against the netlist's 2.12 to 2.30 A (R181 + R114).
- Why it matters: it is conservative, so there is no risk; the doc is stale.
- What would settle it: re-run thermal.py on the netlist values.

### L5 (LOW): the no-firmware charge ceiling is extrapolated
- Evidence: KICHG is specified only at RICHG 10 k, 5 k and 3.33 k (p.8); the netlist uses 22.61 k. BRINGUP's ICHG check is a resistance check (unpowered).
- What would settle it: on board 1 with one A pack and no Pi, measure the charge current (U502 channel 1, or a clamp meter). The expected range is 2.12 to 2.30 A. Above 3.0 A, stop.

## What I verified and found correct
- U101 pinout against Table 4-1, and footprint pad order and exposed pad.
- Every programming resistor in the netlist against SLUSEN5A equations 1 to 4, KILIM, KICHG, the RFSW table and the VFB range. My numbers match `charger_bq25756.md` section 4d.
- LCSC identities: C840531 = SRP1265A-100M, C534374 = BSC0805LS, C44479 = 0451010.MRL (search results quoting the LCSC / JLC listings; the LCSC pages could not be fetched directly).
- The BSC0805LS RDS(on), Qg and VGS(th) values, read from the rendered maker page 4.
- The inductor's L / DCR window, peak current, Isat margin, and CIN / COUT against the recommended operating conditions (p.7).
- U105 OV trip and release against the highest charge voltage, and every per-pack charge-path connection (U105, U304) against the LM7480-Q1 pin rules.
- The reversed-string, one-panel and parallel-panel cases, traced through the netlist.
- Cap and FET voltage use in normal operation.
- The EVM topology matches: 10 Ω ACP / ACN / SRP / SRN filters, 470 nF differential caps, external boot Schottkys, REGN → DRV_SUP through 10 Ω, 133 k RFSW, 249 k FB top.
- Default-mode behaviour: EN_MPPT and VAC_DPM are reset only by REG_RESET / POR. ICHG_REG, EN_ICHG_PIN and EN_CHG are reset by the watchdog (p.39 to p.45), so a hung host falls back to the 2.2 A pin ceiling.

## What I could not verify
- The real panel model (R-002 still open). ECO-WORTHY figures come from retail listings, not a maker datasheet.
- Start-up compensation and termination behaviour in this topology (M2). Only a bench test can settle it.
- Layout: hot-loop area, the CHG_SW1 0.50 mm neck accepted in D-102 e, Kelvin routing, thermal vias. I did not render or measure the PCB.
- FET and inductor junction temperatures. `calcs/thermal.md` gives 113 C worst for Q101 at the Pi ceiling; I only checked the loss order of magnitude (about 1.4 to 2.5 W).
- REGN during MPPT HIZ sweeps (the TCA9517A link and the A-path EN drop). This is a bench item, D-089l.
- KICHG at 22.6 kΩ, Isat at temperature, and the pack BMS charge-temperature limits and balance voltage.
- The v2 enclosure's thermal behaviour.

## Checks of the checkers
- Re-ran `scripts/intent_rules.py` on `out/d107/netlist.xml`: 55 FAIL lines against 31 in the stored file (L3). The charger R4 lines are identical: hold 13.48 V and absorb 14.21 V, both nominal inside the window and worst case outside, as stored.
- Seeded four value faults in copies of the netlist and re-ran. Each one was caught by R4 with the right recalculated numbers:
  - R111 32.0 k → 28.0 k: hold 15.18 V, NOMINAL outside.
  - R109 26.1 k → 20.0 k: ACOV 69 V, ACUV 8.43 V, floor 9.28 V.
  - R117 7.15 k → 3.00 k: ILIM 16.67 A.
  - R181 6.81 k → 1.00 k: dock ceiling 50 A, A-pair 19 A.
- Not seeded: pin-swap or topology faults (for example ACP / ACN reversed, FB top on the wrong net). I checked those by hand against the netlist instead.

## Scores
- Electrical correctness: 8/10. Every value in this domain is consistent with the datasheet. The remaining risk is the untested output topology (M2).
- Protection and safety: 8/10. The reverse string is inert, the OV barrier sits 1.5 V clear of the charge voltage, and the no-firmware ceiling is under the pack maximum. Pack-current safety above 2.3 A is firmware-dependent, which the owner accepted.
- Thermal: 6/10. Calculations only, nothing measured. The A-pack hot cut-off against the real box is unknown.
- Manufacturability: 7/10. Parts are confirmed in stock and identity. Layout was not reviewed here.
- Testability and bring-up: 7/10. Good test points and a first-board charger test is written; the powered ICHG current check is missing.
- Documentation and traceability: 6/10. The stored gate output is not the netlist run, thermal.md is stale, and the charger calc's history layers make it hard to read.
- Schedule realism: 5/10. The hardware is ready; the Pi charge service the docks depend on does not exist (H1).

## Sources (outside facts)
- Renogy RNG-100D-SS datasheet V2.1: https://uk.renogy.com/cdn/shop/files/RNG-100D-SS_V2.1.pdf
- ECO-WORTHY 100 W listings (retail, not maker datasheets): https://eco-worthy.com/products/100w-12v-monocrystalline-solar-panel , https://au.eco-worthy.com/blogs/for-beginners/100w-mono-solar-panel-specification , https://manuals.plus/asin/B00V4844F4
- Kisangani January climate: https://www.weather2travel.com/climate-guides/congo-kinshasa/kisangani.php , https://www.weatherandclimate.eu/climate/64040
- LCSC identities: https://www.lcsc.com/product-detail/C840531.html , https://www.lcsc.com/product-detail/C534374.html , https://www.lcsc.com/product-detail/C44479.html
- TI BQ25756 datasheet SLUSEN5A and BQ25756EVM guide SLUUCT7D (local copies in `refs/datasheets/`).
