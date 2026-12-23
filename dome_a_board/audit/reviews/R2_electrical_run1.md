# R2 electrical review, run 1 (18 Dec 2026)

Reviewer: round-2 electrical, read-only. Sources are the netlist dump `audit/blocks/ALL.txt` (from `audit/raw/netlist.xml`, kicad-cli 10.0.7), the datasheets in `refs/datasheets/` and `refs/web/rpi/`, and the calc `audit/tools/calcs_R2_electrical_run1.py`. Its stored output is `audit/tools/calcs_R2_electrical_run1.out.txt`, cited below as "calc L<n>". No KiCad tool was run. I read no other review and no critic file. I read `state/DECISIONS.md` and `state/RISKS.md` only after flagging, to quote the designer's stated reason, and `state/calcs/*` only to check them.

## 1. Scope

There are seven leads. Each one ends in a finding, a CLEAN line or a BLIND line.

| Lead | Subject | Result |
|---|---|---|
| L1 | Pi 5 / RP1 GPIO default state on the J1001 enables, at power-up, boot, reboot and halt | CLEAN for every static state; BLIND for firmware activity during boot (no doc on file) |
| L2 | Ripple current in the polymers: 100SXV15M input group and 35SVPF39M C127 / C128 / C137 / C138 | CLEAN |
| L3 | BQ25756 with every charge path off: hiccup, HIZ or REGN toggling | R2E-003 (MAJOR), R2E-004 (MINOR) |
| L4 | D1401 USBLC6 VBUS pin on AM_VBUS: back-feed with AM_EN low | R2E-006 (MINOR) |
| L5 | U1201 IS fault current into ADS1115 AIN2; does D1202 back-power PI_3V3? | R2E-005 (MINOR); back-power with the Pi off is CLEAN |
| L6 | Earth loop around Q201 / F201 | R2E-002 (MAJOR) |
| L7 | PV TVS failed at 0.1 to 1 ohm with a 6 A string | R2E-001 (BLOCKER) |

How each GPIO maps to its J1001 circuit comes from `state/calcs/gpio_map.md`. I checked it against the netlist: every J1001 circuit-to-net pair in that table matches `ALL.txt` lines 816 to 835.

| J1001 | Net | Pi GPIO | What it drives (netlist) |
|---|---|---|---|
| 1 | P1_CHG_EN | GPIO17 | Q115 gate; Q110 gate through R183 1 M; U407 EN/UVLO through R430 33.2 k; R429 2.7 k to GND |
| 6 | P2_CHG_EN | GPIO27 | Q116; Q111 through R184; U437 EN/UVLO through R460; R459 2.7 k |
| 7 | SL_SW_EN | GPIO12 | U1201 IN through R1201 4.7 k; DEN hold through D1205; R1211 4.7 k |
| 12 | CHG_VABS | GPIO24 | Q105 gate; R113 2.2 k |
| 13 | AM_EN | GPIO23 | U1401 EN; R1402 4.7 k |
| 16 | BTN_LED | GPIO13 | Q1701 gate; R1703 2.2 k |
| 17 | ICHG_A_EN | GPIO22 | Q117 gate; Q114 through R187 1 M; R180 2.7 k |

None of these nets carries a capacitor, so there is no RC on any of them (netlist net lines 1830 to 1862).

## 2. Pin tables (only the pins these leads touch)

**U1201 BTG7016A-1EPW** (btg7016a-1epw.txt lines 370 to 408, p.8 pin table)

| Pin | DS name | Net | DS requirement | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | GND | SL_DGND, through R1206 47 R to GND | module GND, through RGND | OK | l.370 |
| 2 | IN | SL_IN, through R1201 4.7 k from SL_SW_EN; R1211 4.7 k to GND | VDI(TH) 0.8 to 2 V; latched input sources 1 to 25 µA with DEN low | OK (calc L1: 0.61 V worst) | l.1043, l.1078 p.19 to 20 |
| 3 | DEN | SL_DENP, through R1202 4.7 k from SL_DEN_HOLD | same thresholds | OK | l.1043 |
| 4 | IS | SL_IS: R1207 1.00 k to GND, R1208 4.7 k to SL_IMON | RSENSE > 820 Ω; IIS ≤ IIS(SAT); VIS ≤ VS | OK, but see R2E-005 | l.3212, l.494 to 496 |
| 15 | VS (EP) | VBAT_SYS | supply | OK | |

**U465 ADS1115IDGSR** (ads1115.txt l.156 to 159, l.186 to 188 p.4)

| Pin | DS name | Net | DS requirement | Verdict |
|---|---|---|---|---|
| 6 | AIN2 | SL_IMON (R1208, C1204 10 nF, D1202 anode) | GND − 0.3 to VDD + 0.3 V; ±10 mA | SUSPECT: R2E-005 |
| 7 | AIN3 | PI_3V3 | ≤ VDD + 0.3 | OK (same node as VDD) |
| 8 | VDD | PI_3V3 | | OK |

**D1401 USBLC6-2SC6** (usblc6-2.txt l.14 to 20, Figure 1)

| Pin | DS name | Net | Verdict |
|---|---|---|---|
| 1, 6 | I/O1 | AM_DP | OK |
| 2 | GND | GND | OK |
| 3, 4 | I/O2 | AM_DM | OK |
| 5 | VBUS | AM_VBUS (switched by U1401) | SUSPECT: R2E-006 |

**U101 BQ25756** (only the pins this review touches): pin 24 REGN is on CHG_REGN. That net also feeds U102.8 / U104.8 (TLV7022 VCC), U106.1 (TCA9517A VCCA), the R177 / R178 100 k pull-ups of A1_CHG_EN / A2_CHG_EN, R174 / R175 (charger-side I2C pull-ups), R127 to DRV_SUP and the TS dividers (ALL.txt net CHG_REGN). Pin 36 FSW_SYNC goes to R118 133 k, which gives fSW 212 / 250 / 288 kHz (bq25756.txt l.804, p.12). Both OK.

**Q201 BSC070N10LS5**: pins 1 to 3 S = GND; pins 5 to 8 D = PV_NEG; pin 4 G = PV_Q_G (R201 100 k from PV_POS, R202 1 M to GND, D202 12 V zener). OK as a reverse-polarity FET. Its role in faults: R2E-001 and R2E-002.

## 3. Findings

### L1: CLEAN (static), BLIND (dynamic)
- **Pull state.** The RP1 pad register resets with OD (output disable) = 1 and PUE / PDE = "varies" (rpi5_rp1_peripherals.txt l.2231 to 2257, p.33 to 34). So after reset the header pins do not drive; at most a pull is on. The per-pin reset pull for RP1 is not on file: the Pi page points at the BCM2835 table (gpio-on-raspberry-pi.txt l.363). I therefore assumed the worst case: the pull-up is on, at the RP1 minimum of 37 kΩ (same file, RP1 table, RPU 37 / 55 / 86 kΩ).
- **Static levels.** At an ASSUMED 3.465 V VDDIO, every line still sits below the threshold of the part it drives (calc L1):

  | Line | Worst level | Threshold it must stay under | Margin |
  |---|---|---|---|
  | P1 / P2_CHG_EN | 0.236 V | 0.3 V (LM74800 V(ENF) min) | 64 mV |
  | P1 / P2_CHG_EN | 0.236 V | 1.195 V (V(UVLOR) min, gate turn-on) | 0.96 V |
  | ICHG_A_EN | 0.236 V | 0.5 V (NX138BK VGSth min) | |
  | CHG_VABS, BTN_LED | 0.194 V | 0.5 V | |
  | AM_EN | 0.391 V | 0.66 V (TPS2553 VIL) | |
  | SL_SW_EN / BTG7016A IN | 0.612 V | 0.8 V (VDI(TH) min) | 0.19 V |

  The SL_SW_EN figure includes the IN latch's 25 µA source current. With the Pi pad at high-Z the latch cannot hold IN high: 25 µA × 9.4 k = 0.235 V.
- **States.** Pi off: PI_3V3 is 0, and the RP1 pads are fault-tolerant (l.904), so every line sits at 0 V on its pull-down. Halt with POWER_OFF_ON_HALT = 1: the PMIC turns all outputs off (docs_raspberry-pi_eeprom-bootloader.txt l.63 to 69), so the same holds. Halt with the default value of 0: the bootloader "sleeps" with the rails on (bootflow-eeprom l.38 to 44). That relies on out/PI_SOFTWARE.md §1 / §2, which tells software to set POWER_OFF_ON_HALT = 1 and to drive all six lines low first. Reboot: lines driven high by Linux fall to the pull-down level when the RP1 resets. That fails safe: the docks, Starlink and AudioMoth go off.
- **No glitch path in hardware.** No enable net has an RC to stretch a pulse, so the only way to get a high glitch is for Pi firmware to actively drive a header GPIO during boot.
- **BLIND.** No Pi document on file states whether the Pi 5 bootloader or firmware drives any of GPIO12 / 13 / 17 / 22 / 23 / 24 / 27 during boot, or what RP1 pads do while RP1 is in reset with VDDIO up. Bench test: record all seven lines on a logic analyser through 20 cold boots, 20 reboots, 20 watchdog resets and a halt with each POWER_OFF_ON_HALT value. Pass = no line above 0.3 V for more than 1 µs.

### L2: CLEAN
Calc L2 checks every operating point against the ratings on file: 100SXV15M 2.35 A rms at Tx ≤ 105 C, 40 mΩ (oscon_sxv_100sxv15m.txt l.99, p.2); 35SVPF39M 2.8 A rms at 105 C, 30 mΩ (oscon_svpf_35svpf39m.txt l.95, p.2); correction factor 1.0 at 100 to 500 kHz in both. Inputs: L101 10 µH −20 %, fSW min 212 kHz, BQ25756 eq. 12 / 13 / 14 (p.61), 7.80 A top-of-tolerance ceiling.

| Case | Current per polymer | Share of rating |
|---|---|---|
| Input, worst buck (D = 0.5) | 4.00 A rms total, so 1.00 A if only C104 to C107 carry it | 43 % |
| Input, buck at 52 V | 3.63 A total, so 0.91 A per cap | 39 % |
| Output, buck at 53.45 V | 1.81 A total, so 0.90 A if only C127 / C137 carry it | 32 % |
| Output, boost at the 8.86 V hardware floor | 2.93 A total, so 1.47 A on C127 / C137 alone | 52 % |
| Near VIN ≈ VOUT (13 to 15 V), output, impedance-shared | 1.53 A | 55 % |
| Near VIN ≈ VOUT, input, C104 to C107 alone | 1.54 A | 66 % |

- **Buck at 52 V.** Per-cap self-heating is 33 mW.
- **Boost at 8.86 V.** The output is limited by input power at the ASSUMED 6 A Isc.
- **Near VIN ≈ VOUT.** TI does not publish the buck-boost duty pattern (only "alternates a SW1 pulse with a SW2 pulse", p.21). I bounded it with a simultaneous 4-switch converter at D = 0.5 (cap rms = Iout). Iout is physically capped by the string: 6 A × VIN / 14.6, which gives 5.3 to 6.2 A, not 7.6 A. In that band 7.6 A out would need 8 A in, above the ASSUMED Isc.
- **Unphysical extreme.** Only the case where all of that bound flows in C127 / C137 alone and none in C128 / C138 exceeds the rating (103 to 110 %). C128 / C138 sit only R102's 5 mΩ away.
- **UNKNOWN.** The actual buck-boost waveform, and the effect of ESL and layout on sharing. Bench test: Rogowski or current probe on the C127 lead at VIN 14 V, 5.5 A out.

### R2E-001
ID: R2E-001
Severity: BLOCKER
Block / sheet / refs: B1 PV entry, sheet 03. D201 / D204 (5.0SMDJ54CA, PV_POS to PV_NEG), D206 (5.0SMDJ54A, PV_POS to GND), F201 0451010.MRL, Q201
Fact:
- The three PV TVS sit downstream of F201, across the string. D201.1 / D204.1 / D206.1 are on PV_POS; D201.2 / D204.2 are on PV_NEG; D206.2 is on GND. F201 is the only series element in PV+.
- The TVS family's "typical failure mode is short from over-specified voltage or current" (smdj_littelfuse.txt l.29).
- The thermal data on file: PM(AV) 6.5 W at TA = 50 C, RθJA 75 C/W, RθJL 15 C/W, TJ max 150 C (5.0smdj_brightking.txt l.45 to 51, p.1).
- F201 opens only after 4 h minimum at 100 % of its 10 A rating (littelfuse_451_453.txt l.43 to 46).
- The string Isc is ASSUMED to be 6 A (FACTS F4).
Conclusion:
- A TVS partly shorted at R carries the full Isc, because 6 A × R ≤ 6 V, far below Vmp. That gives P = 3.6 W at 0.1 Ω and 36 W at 1 Ω (calc L7).
- Every case above 43 mΩ puts Tj over 150 C at RθJA 75 C/W and 35 C ambient. At 0.18 Ω the dissipation already equals the steady-state rating, and at 1 Ω it is 554 % of it.
- F201 never opens: 6 A is 60 % of its rating.
- Q201 cannot interrupt the loop. For D201 / D204 the loop does not pass through Q201. For D206 the current flows source to drain, which is the body-diode direction. Below about 0.4 Ω, Q201's gate (0.91 × 6 A × R) is under VGS(th), so Q201 adds up to 6.6 W of body-diode loss (calc L7, bsc070n10ls5.txt l.142, l.211).
- Nothing on the board stops this. VAC falls below ACUV, the charger stops, and the Pi can only raise an alarm (the D-063 "PV input heater check"). The site is unattended, so the hot spot of several to tens of watts returns every sunny day inside a sealed 3D-printed box. A single component fault leads to an unsafe state.
Unknown: The real panel Isc (no panel datasheet on file). How likely a TVS is to rest at 0.05 to several ohms rather than a hard short. The real RθJA on this 6-layer board.
Evidence: ALL.txt nets PV_POS, /03_pv_input/PV_NEG, GND (D201, D204, D206); 5.0smdj_brightking.txt l.45 to 51 p.1; smdj_littelfuse.txt l.29; littelfuse_451_453.txt l.43 to 46; calcs_R2_electrical_run1.out.txt section L7.
Fix: Give each TVS branch an element that a partial short opens and a surge does not. Options:
- (a) A slow-blow fuse in series with each TVS. It must be rated at or under Isc / 2 so 6 A opens it within minutes, with I²t above the TVS 10/1000 µs pulse. Part to be selected; the I²t figures are UNVERIFIED.
- (b) A one-shot thermal cutoff in PV+, in thermal contact with the D201 / D204 / D206 / Q201 group.
- (c) A real series disconnect in PV+ that a hardware overtemperature or "VAC low in daylight" detector can open.

Record the choice in DECISIONS. Accepting it in RISKS (R-021) does not make the hazard go away.
Bench test: Fit a 0.3 Ω 10 W resistor in place of D201 and run 6 A from a current-limited supply into J201 for 30 min. Pass = the chosen element opens before any part on the board exceeds 125 C (thermocouple and IR camera), and the board then survives a 10/1000 µs surge at the TVS rating.

### R2E-002
ID: R2E-002
Severity: MAJOR
Block / sheet / refs: B1 PV entry (sheet 03) and B12 Starlink (sheet 17). Q201, F201, J201, J1201.1, J1401.4
Fact:
- Board GND leaves the board on J1201.1 (Starlink cable minus), J1401.4 (AudioMoth lead), J1402.4 and J1001 (Pi), and the pack and dock connectors.
- PV_NEG reaches GND only through Q201 (S = GND, D = PV_NEG) and D205 (60 V minimum breakdown).
- `state/BONDING_FLOATING_BOX.md` states: no site earth (owner ruling); "On file there is NO statement of whether the Starlink Mini's DC minus is bonded to its housing or mount". It also requires the dish mount to be insulated.
- I found no PV-frame earthing fact on file.
- Q201 VSD max 1.1 V (bsc070n10ls5.txt l.211); RthJA 50 C/W (l.113); Tj max 150 C (l.99).
Conclusion:
- Take a PV+ conductor fault to earth (80 m of cable in the trees) or a PV+ to frame fault, together with a dish whose minus reaches its mount and the same earth or metal mast. That closes a loop: string+ → earth → dish → Starlink cable minus → J1201.1 → board GND → Q201 → PV_NEG → string−.
- F201 is not in this loop, and could not open at 6 A anyway.
- The loop carries Isc, up to 6 A ASSUMED, through the dish cable's minus conductor and J1201.1 every sunny day. All solar input is lost.
- If the loop resistance is under about 0.6 Ω (a metallic path), PV_POS stays under about 3 V. Q201's gate then stays near or below threshold and Q201 conducts on its body diode: up to 6.6 W, about 330 K rise at RthJA 50 C/W (calc L6). That destroys Q201.
- Above about 1 Ω, Q201 turns fully on (0.3 W). The loss of all charging remains, and the loop is undetected except by the D-063 software alarm.
- Only an independent second contact (dish to earth) defeats the floating design's tolerance of a single fault, and that contact rests on a fact nobody has checked.
Unknown: Starlink Mini DC minus to housing / mount resistance (not on file). Dish cable conductor gauge and length (not on file). PV frame earthing, and whether the panels and the dish share a metal pole (not on file). Real Isc.
Evidence: ALL.txt GND net (J1201.1, J1401.4, J1001.4/5/8/9/18/19, Q201.1-3), /03_pv_input/PV_NEG; state/BONDING_FLOATING_BOX.md "What the owner must make sure of" item 1; calcs_R2_electrical_run1.out.txt section L6.
Fix:
- Make it a deployment gate, not advice: measure DC− to dish housing on the actual unit and record the value in the repo.
- If it is bonded, put the dish on an insulated bracket, or add an isolating element in the Starlink minus. A low-side switch inside the BTG7016A path is not available; the option is the dish's own isolated supply, a part to be chosen.
- Add a board-level check to PI_SOFTWARE.md: "VAC under ACUV in daylight while J1201 current is near zero" means an earth fault, so alarm.
Bench test: On board 1, tie J1201.1 to a PV+ lead through 0.1 Ω with the string simulator at 6 A. Thermocouple on Q201. Pass = documented; the expected result is fail, which confirms the need for the gate. Field: meter reading DC− to dish metal, open circuit required.

### R2E-003
ID: R2E-003
Severity: MAJOR
Block / sheet / refs: B01 charger (sheets 05 / 06 / 08 / 09). U101.24 REGN on CHG_REGN, which feeds U102.8 / U104.8 (TLV7022 VCC), U106.1 (TCA9517A VCCA), R177 / R178 (A1_CHG_EN / A2_CHG_EN pull-ups), R174 / R175 and R127 to DRV_SUP
Fact:
- "Before running a full panel sweep, the device momentarily enters HIZ mode" (bq25756.txt l.1935 to 1937, p.29).
- HIZ "disables switching and disables the REGN LDO" (l.1476 to 1478, p.22).
- "enabling the ADC automatically powers up REGN" when in HIZ (p.31, l.2017 to 2019).
- Sweeps repeat every 8.5 to 11.5 min with FULL_SWEEP_TMR 10 min (l.935, p.12). That is 72 times per 12 h of daylight (calc L3).
- A1_CHG_EN / A2_CHG_EN are pulled up only to CHG_REGN (R177 / R178 100 k) and pulled down by REGN-powered open-drain comparators. They drive U304.6 / U324.6 EN/UVLO.
- The designer's mitigation (DECISIONS D-089l, RISKS l.535) is "ADC_EN = 1, continuous, whenever EN_MPPT = 1". It appears in neither the software hand-off `out/PI_SOFTWARE.md` (36 lines; no ADC_EN) nor the init list in `state/ARCHITECTURE_V7.md` (steps 1 to 11). PI_SOFTWARE §3 tells software to set EN_MPPT = 1.
Conclusion: Software written from PI_SOFTWARE.md enables MPPT without the ADC. REGN may then drop at every sweep, up to 72 times a day. Each drop:
- (1) disables both A charge paths, because U304 / U324 EN/UVLO falls below V(UVLOF) as R177 / R178 lose their supply;
- (2) cuts U106's A side, so the Pi's charger I2C gets NACKs and triggers the "first ACK after a NACK" full re-init. That sets ICHG_REG back to 2.80 A each time;
- (3) re-enables U106 with no bus-idle check, which can hang bus A (RISKS l.252 item c). If bus A hangs, the Pi loses INA237, PAC1954 and ADS1115 and with them the charge-control loop.

The datasheet does not say how long "momentarily" is.
Unknown: Duration of the HIZ step. Whether REGN actually drops with ADC_EN = 0. Whether ADC_EN = 1 really holds it (p.31 speaks of "system load powered from the battery").
Evidence: bq25756.txt l.1476 to 1479 p.22, l.1935 to 1937 p.29, p.31 l.2017 to 2019, l.935 p.12; ALL.txt nets CHG_REGN, A1_CHG_EN, A2_CHG_EN; out/PI_SOFTWARE.md §3; state/ARCHITECTURE_V7.md lines 44 to 56; out/BRINGUP.md l.147 (bench item exists, firmware rule does not).
Fix:
- Add to out/PI_SOFTWARE.md §3 and the ARCHITECTURE init list: "REG ADC control: ADC_EN = 1, continuous, written before EN_MPPT = 1."
- Add the I2C rule: after any NACK, 9 clocks + STOP, then retry before re-init.
- Add: suspend A-path and dock-line rules for 2 s after MPPT_STAT leaves 10b.
- If bring-up shows that REGN still drops, drive U106 VCCA, R177 / R178 and the TLV7022 VCC from a rail that HIZ does not drop, for example a small LDO from CHG_BUS or VBAT_SYS. That is a netlist change.
Bench test: BRINGUP l.147 as written. Also log bus A for 2 h of daylight with the final software. Pass = no NACK burst, no stuck SDA, and TP310 / TP330 never low while their NTC is in window.

### R2E-004
ID: R2E-004
Severity: MINOR
Block / sheet / refs: B01 charger; out/PI_SOFTWARE.md vs state/ARCHITECTURE_V7.md
Fact:
- With every charge path off, the charger output sees only about 1.07 mA of load: R143 22 k on CHG_BUS through U105, the R110 / R111 FB divider and U105 Iq (lm7480-q1.txt l.328). It sees about 172 µF: C127 / C128 / C137 / C138, plus C122 to C125 at their effective value.
- Termination: "After the charging cycle is completed, the buck converter turns off" (bq25756.txt p.26). Recharge starts below VRECHG, after tTERM_DGL 220 ms and tRECHG_DGL 200 ms (l.924 to 927, p.12).
- REGN is enabled while "VAC above VVAC_OK and charge is enabled in forward mode" (l.1379 to 1381, p.21). Neither termination nor BAT_OVP clears EN_CHG, and BAT_OVP "stops switching ... until FB falls below VBAT_OVZ" (p.33).
- PI_SOFTWARE §3 says "Set EN_TERM". ARCHITECTURE init step 3 says "EN_TERM = 0".
Conclusion:
- With EN_TERM = 1 (POR, Pi off, or software that follows PI_SOFTWARE), the converter cycles terminate / recharge at about 2 Hz: 0.47 s period at 97.6 % VRECHG, 0.57 s at 93 % (calc L3).
- By the REGN enable rule, REGN stays up through this. That is an inference: the datasheet states no REGN change at termination. So there is no REGN toggling and no hardware harm, just a stop-start converter.
- With EN_TERM = 0 the charger holds CV at no load.
- BAT_OVP happens once at the absorb-to-hold step. IBAT_LOAD (16 mA, l.801) then discharges the caps; that is one event, not a repeating hiccup.
- The real defect is the contradictory instruction. "Set EN_TERM" read as 1 also ends absorb by termination, against the CHG_VABS scheme.
Unknown: Whether termination drops REGN in silicon. Whether each recharge restart repeats the 40 ms compensation probe (p.21).
Evidence: ALL.txt CHG_OUT, CHG_BAT, CHG_BUS, /10_charge_ovp nets; bq25756.txt p.21 l.1379, p.26, p.33 l.2141 to 2147, l.924 to 927; calc L3.
Fix: Change PI_SOFTWARE §3 to "EN_TERM = 0 (REG0x14), as ARCHITECTURE_V7 init step 3".
Bench test: Charger on the bench with JP101 open (no load), Pi absent. Scope SW2 and REGN for 10 s. Expect about 2 Hz bursts with REGN steady; REGN dipping below 4.8 V fails.

### R2E-005
ID: R2E-005
Severity: MINOR
Block / sheet / refs: B12 Starlink (sheet 17). U1201.4 IS, R1207 1.00 k, R1208 4.7 k, D1202 BAT54HT1G (K on PI_3V3), C1204, U465.6 AIN2
Fact:
- IIS(FAULT) is 4.4 / 5.5 / 10 mA and IIS(SAT) up to 15 mA (btg7016a-1epw.txt l.3950 p.69, l.4077 p.70).
- IS is high-impedance with DEN low: IIS(OFF) 0.5 µA max (l.3210, l.4080).
- ADS1115 analog input abs max is VDD + 0.3 V, 10 mA continuous (ads1115.txt l.186 to 188, p.4).
- BAT54HT1G VF at 1 mA is 0.32 V max (bat54ht1g.txt l.83).
Conclusion:
- Pi on, DEN high, latched fault at 10 mA: SL_IS is 8.88 V. 1.12 mA flows through R1208 into the clamp, and AIN2 sits at PI_3V3 + up to 0.32 V. That is 20 mV over the 0.3 V abs max at 25 C, at the current-limited level (calc L5). Current (≤ 2 mA even at IIS(SAT)) stays well inside 10 mA.
- R1207 dissipates 79 mW against 100 mW for AF0603 (yageo_af_antisulfur.txt l.338). That is OK at 70 C or below. It reaches 169 mW only during the IIS(SAT) transient before the trip.
- Pi off: DEN follows SL_SW_EN, which is at 0 V, through the hold network. The hold lasts 0.64 ms after SL_SW_EN falls (C1212 22 nF, R1213 22 k). After that IS is high-Z, so the D1202 back-feed into PI_3V3 is limited to a sub-millisecond pulse of about 1.7 mA. There is no steady back-power: CLEAN for that sub-question.
Unknown: Whether TI treats a current-limited input at VDD + 0.32 V as damaging (only the abs-max line is on file). BAT54 VF at the board's real temperature.
Evidence: ALL.txt nets /17_starlink/SL_IS, SL_IMON, PI_3V3, /17_starlink/SL_DEN_HOLD; datasheet lines above; calcs_R2_electrical_run1.out.txt section L5.
Fix: Raise R1208 from 4.7 k to 10 k 1 % (clamp current about 0.5 mA, VF at about 0.27 V by the 0.1 / 1 mA rows, interpolated: UNVERIFIED). Re-check the IS-to-ADC settling with C1204: 100 µs time constant. The alternative is a lower-VF clamp chosen from a datasheet on file.
Bench test: Force a latched fault (short SL_OUT through a 30 A-rated link, DEN high). Measure AIN2 minus PI_3V3 with a differential probe at 25 C and 60 C. Pass is under 0.25 V.

### R2E-006
ID: R2E-006
Severity: MINOR
Block / sheet / refs: B14 AudioMoth (sheet 18). D1401.5 VBUS on AM_VBUS (U1401 OUT), D1401.1/6 AM_DP, D1401.3/4 AM_DM, R1404 4.7 k, C1403 150 µF
Fact:
- D1401's VBUS pin connects to the switched AM_VBUS, not to an always-on rail. USBLC6 has steering diodes from each I/O to VBUS: VF 1.1 V max at 10 mA (usblc6-2.txt l.81, p.2). The datasheet gives no continuous I/O-to-VBUS current rating.
- With AM_EN low, U1401 is off. TPS2553 reverse leakage is ≤ 1 µA, and the reverse comparator works only against IN (tps2553.txt l.348 to 366).
- R1404 4.7 k bleeds AM_VBUS.
Conclusion:
- Whatever drives D+ or D− high back-feeds AM_VBUS through D1401.
- The Pi host drives only during packets while a device is attached. SOF-only traffic averages about 0.18 mA, which holds AM_VBUS near 0.8 V on R1404: not enough to keep an AudioMoth alive (calc L4, ASSUMED driver values).
- A continuous 3.6 V source would hold AM_VBUS at about 3.0 V and 0.64 mA. That is within every rating on file, so there is no damage case.
- The open case is a self-powered AudioMoth whose 1.5 k D+ pull-up stays alive. That would hold AM_VBUS at about 2.05 V and drain 0.44 mA continuously from the AudioMoth, and the board's "power-cycle the AudioMoth" function would not reliably reset it.
Unknown: AudioMoth USB pull-up supply and its own battery arrangement (not on file). USB 2.0 FS driver VOH / impedance (USB 2.0 spec not on file: UNVERIFIED).
Evidence: ALL.txt nets /18_audiomoth_ui/AM_VBUS, AM_DP, AM_DM; usblc6-2.txt l.14 to 20, l.77 to 81; tps2553.txt l.348 to 366; calc L4.
Fix: Move D1401.5 to +5V_PI. The steering diodes are then reverse-biased whenever the host can drive, and with the Pi off the host is dead. Add a single-line ESD clamp on AM_VBUS at J1401.1 (for example PESD5V0S1BL, datasheet on file; check its rating) to keep VBUS ESD coverage.
Bench test: AM_EN low, AudioMoth attached and running on its own cells, Pi enumerating. Measure AM_VBUS and the current into J1401.1. Pass = under 0.3 V and under 10 µA.

## 4. Coverage (for these seven leads)

| Error class | Status | Reason |
|---|---|---|
| Wrong pinout | COVERED | U1201, U465, D1401 and Q201 pins checked against the DS tables |
| Wrong footprint / package | BLIND | not in these leads |
| Voltage domain mismatch | COVERED | L1 levels; L5 AIN2 vs VDD |
| Absolute-max violation | COVERED | L5 (R2E-005); L7 TVS Tj (R2E-001); L2 ripple ratings |
| Missing pull-up / pull-down | COVERED | L1 |
| Wrong power-up default | PARTIAL | L1 static levels covered; firmware boot activity BLIND |
| Sequencing | PARTIAL | L3 REGN through the sweep; the HIZ duration is UNKNOWN |
| Back-powering | COVERED | L4 (R2E-006), L5 (CLEAN with the Pi off) |
| Current / thermal overload | COVERED | L2, L6, L7 |
| Missing protection | COVERED | L7 (no element opens a PV-sourced fault), L6 |
| Power budget overrun | BLIND | not in scope |
| I2C address collision | BLIND | not in scope; the I2C effect of R2E-003 is covered |
| Connector mirror | BLIND | not in scope |
| Mechanical mismatch | BLIND | not in scope |
| Missing test access | PARTIAL | TP310 / TP330 / TP105 exist for R2E-003; there is no test point on SL_IMON (C1204 pad only) |

## 5. Bench tests for the BLIND / UNKNOWN items
1. **L1:** logic-analyser capture of the seven J1001 enables through cold boot, reboot, watchdog reset and both halt modes (pass: none above 0.3 V for more than 1 µs).
2. **L2:** current probe on C127 and C104 at VIN 14 V / 5.5 A out and at VIN 52 V / 7.8 A out (pass: under 2.8 A / 2.35 A rms).
3. **L3:** BRINGUP l.147 (REGN through FORCE_SWEEP, ADC_EN 0 and 1), plus the no-load termination scope test in R2E-004.
4. **L6:** meter on the actual Starlink Mini, DC− to housing and mount (open circuit required). Record the dish cable gauge.
5. **L7:** the resistor-for-TVS test in R2E-001.

Severity counts: BLOCKER 1, MAJOR 2, MINOR 3, NIT 0
