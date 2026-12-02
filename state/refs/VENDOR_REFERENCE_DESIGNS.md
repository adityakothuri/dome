# Vendor reference designs against our intent netlist

Written 1 Dec 2026. Findings list only: nothing in `state/intent/`, `SPEC.md` or the netlist was changed.

**How this was made.** Each TI document was fetched as a PDF from ti.com, its text extracted, and its schematic page rendered and read as zoomed image crops. Our side is the pin-to-net map built from `state/intent/B*.yaml` on the same day.

**Marking.** (p.N) = page of the named document, read. **[calc]** = my arithmetic on document values. **[inference]** = my conclusion, not stated in the document. "not read" = the page or document was not opened.

**Scope.** RP2350 and community open-hardware designs are covered elsewhere. The BQ25756EVM guide (SLUUCT7D) and LM5123EVM are already in `state/datasheets/bq25756evm.md` and `lm5123evm.md` and are not repeated. The LM5123 boost is being removed (D-022), so it is not compared.

## 0. Documents

### Read

| Doc | Rev / date | Title | Pages read |
|---|---|---|---|
| SLUUCR5A | Dec 2022, rev. Jun 2023 | LM74900Q1EVM Evaluation Module for LM749x0-Q1 Ideal Diode Controller (ships with LM74910-Q1 fitted) | all 17; schematic p.3 as crops |
| SNOU192A | Dec 2021 | LM74502EVM: Evaluation Module for LM74502 and LM74502H | p.3 to p.18; schematic p.6 as crops |
| SLVUCE1A | Mar 2023, rev. Aug 2023 | TPS56837 Buck Converter Evaluation Module | p.1 to p.13; schematic p.10 as image |
| SNVU620A | Sep 2018, rev. Apr 2019 | LM5164-Q1 EVM User Guide (LM5164-Q1EVM-041). Sibling of our LM5163, not the same part | p.2 to p.13; schematic p.10 as image |
| SLUU339 | Dec 2008 | TPS2552/3 Power-Distribution Switch With Adjustable Current-Limit EVM | p.1 to p.10; schematic p.3 as image |
| SBOU241E | Apr 2020, rev. Aug 2022 | INA228, INA229, INA237, INA238, INA239 EVM User's Guide | p.22, p.23 (schematic as image); BOM lines on p.30 |
| SNOU153A | Oct 2017, rev. Feb 2019 | LM74700 Evaluation Module | text of all pages by keyword; schematic p.4 upper half only |
| SLUAB21 | May 2025 | How To Implement External P&O Feature On BQ2575X | p.1 to p.6 |
| SNOAA94 | Jun 2023 | Addressing Automotive Reverse Battery Protection Topologies with LM749x0-Q1 | p.1 to p.6 |
| SLVAES2 | Apr 2020 | Six System Architectures With Robust Reverse Battery Protection Using an Ideal Diode Controller (LM74800-Q1) | keyword scan of all 13 pages; p.4, p.7 lines only |
| SLVAE57B | Feb 2021, rev. Oct 2021 | Basics of Ideal Diodes | keyword scan of all 25 pages; p.17, p.18 in full |

### Found but not read

| Doc | What it is | Why not |
|---|---|---|
| SBOU198 | INA186EVM user's guide (Apr 2019) | fetched, file lost before reading; a second fetch returned no file |
| SLVUBI9A | TPS16630-32EVM user's guide (spares eFuse U1301, U1302) | found by search only |
| SLVUBQ5A | TPS2663-166EVM (PWP package boards) | found by search only |
| SSZTD04 | TI article on wide-VIN solar charging with BQ25756 and USB-C PD | found by search only |
| SLYY225 | TI paper mentioning the BQ25756 MPPT algorithm (Dec 2023) | found by search only |
| SSZT272, SLYT803B, TIDUEB2A | TI material on load sharing and discharging two batteries through LM74700 ideal diodes | found by search only |
| SLYT818 | TVS-less ideal diode design (LM74701 / LM74721) | found by search only |
| SLUUCU8 | LM74912Q1EVM | found by search only; different part |

### Not found

- An evaluation module for the **LM5163** itself. TI's LM5163 datasheet points to the LM5164-Q1EVM-041 guide (search result, not checked on the datasheet page).
- A TI solar reference design built on the BQ25756 / BQ25750 / BQ25758 beyond the EVM and SLUAB21.
- A TI application note dedicated to input TVS selection or hot-plug for 12 V battery systems. The guidance sits inside the ideal-diode datasheets and SLVAE57B section 7.
- A TI application note on paralleling battery packs through plain switches (our LM74502 stages). TI's material uses ideal-diode controllers.
- A vendor reference schematic for TLV7022, TLV8802, TPS3840, SN74LVC1G74, PCA9306, REF33xx, ADS1115, RV-3028, CAT24C32: not searched. No schematic-level gotcha is claimed for them here.

---

## 1. LM74910-Q1: Starlink input switch (B12, U1201)

Source: SLUUCR5A. The EVM's default device is the LM74910-Q1 (p.2), so the comparison is pin for pin.

### 1.1 The EVM circuit (schematic p.3, BOM p.14 to p.16)

| Pin | Name | EVM connection |
|---|---|---|
| 1 | DGATE | R9 0 ohm to Q3 gate (R25 0 ohm to the unfitted parallel FET Q1) |
| 2 | A | VIN rail = Q3 source, direct |
| 3 | SW | top of two ladders: R10 100 k to UVLO, R15 100 k to OV |
| 4 | UVLO | R10 100 k from SW, R16 11.5 k to GND, C13 22 nF across R16 |
| 5 | OV | R15 100 k from SW, R14 1.65 k to GND |
| 6 | EN | R11 10.0 k in series from jumper J5 (C node or GND) |
| 7 | SLEEP | R12 10.0 k in series from jumper J6 (C node or GND) |
| 8, 17, 21 | NC | open |
| 9 | TMR | J10 selects C9 68 nF ("1 ms"), C12 680 nF ("10 ms") or R17 100 k (latch-off) to GND |
| 10 | IMON | J12 selects R21 30.1 k (0.54 V/A) or R22 15.4 k (0.27 V/A) to GND; C7 330 pF not fitted |
| 11 | ILIM | J11 selects R18 0 ohm (no overcurrent protection), R19 120 k (5 A) or R20 60.4 k (10 A) to GND |
| 12 | FLT | R23 10.0 k and red LED D6 to VEXT or the C node (J13) |
| 13 | GND | GND |
| 14 | HGATE | R8 0 ohm to Q4 gate (R26 0 ohm to unfitted Q2); R6 100 ohm + C6 10 nF 100 V from HGATE to GND |
| 15 | OUT | R24 0 ohm to VOUT |
| 16 | SLEEP_OV | J8: VOUT (clamp) or C node (cut-off, default) |
| 18 | ISCP | R3 50 ohm from the common-drain node; **C3 3.3 nF from ISCP to CS-** |
| 19 | CS- | Q4-side end of R2 |
| 20 | CS+ | R4 50 ohm from the Q3-side end of R2; **C4 10 nF from CS+ to CS-** |
| 22 | VS | common-drain node through R13 0 ohm; C8 0.1 uF 100 V to GND |
| 23 | CAP | C1 0.1 uF 25 V to VS |
| 24 | C | common-drain node (Q3 drain) |
| 25 | RTN pad | no connection drawn |

Power path: Q3, Q4 = TQM050NB06CR 60 V, common drain. R2 = 1 mohm 1 % 1 W 1206 (WSLP1206). Input: D1 SMBJ33CA bidirectional TVS and C2 0.1 uF 100 V. Output: C5 2.2 uF 100 V, C10 100 uF 63 V electrolytic. Not fitted: output Schottky D2 (B170, 70 V 1 A), second TVS pair D3 / D4, input snubber R7 200 ohm + C15 1 uF, output filter L2 1 uH + C11 220 uF. PGND and GND join at net tie NT1.

### 1.2 Layout and copper

- Four copper layers: top, bottom, inner 1, inner 2 (Figures 6-3 to 6-6, p.12, p.13). Copper weight is not stated on the pages read.
- The guide gives no written layout rules. From the figures: power path on wide pours with via arrays, the controller in a small cluster between the two FETs. **[inference]**

### 1.3 Against the datasheet typical application

- Same topology as datasheet Figure 9-1 (our `lm74910-q1.md` section 8): common drain, sense resistor between the FETs, RSET and RISCP from the common-drain end.
- The EVM adds 0 ohm resistors in series with both gates, with VS and with OUT. These are places for a damping or filter part.
- The EVM **fits** both deglitch capacitors that the datasheet calls optional (our note: "CCS+, CISCP optional deglitch, 10 nF each", datasheet p.26). The EVM values are 10 nF on CS+ and 3.3 nF on ISCP.

### 1.4 Stated errata and lessons

- Revision A "Changed schematic" (p.17); no detail given.
- p.9: the 33 V input TVS has to be removed to test the 37 V overvoltage threshold, because the TVS breaks down first. Lesson: a TVS below the OV threshold masks the OV function.
- Table 4-1 (p.4) has a typo ("CLC Filte5").

### 1.5 Test data

- All tests at 12 V with a 10 A supply limit (p.6).
- Overcurrent: load stepped 4 A to 6 A at the 5 A setting; breaker opens after the TMR ramp, then auto-retry (Figures 5-7, 5-8, p.10). Scope scales were not read off.
- Output hot-short: Figure 5-9 (p.11), current trace at 40 A/div. The peak value was not read off.
- No efficiency or thermal data in the guide.

### 1.6 Cross-check of our equations with the EVM values [calc]

| Quantity | EVM parts | EVM states | Our equation gives | Agrees |
|---|---|---|---|---|
| Breaker level | RSET 50, RSNS 1 mohm, RILIM 120 k / 60.4 k | 5 A / 10 A (p.4) | 12 x RSET / (RSNS x RILIM) = 5.0 / 9.93 A | yes |
| IMON gain | RIMON 30.1 k / 15.4 k | 0.54 / 0.27 V/A (p.4) | 0.9 x RSNS x RIMON / RSET = 0.542 / 0.277 V/A | yes |
| Breaker time | CTMR 68 nF | 1 ms (p.4) | ours 68 nF: 0.99 ms typ | yes |
| UVLO | 100 k / 11.5 k | 5.8 V (p.2) | implies 0.598 V at the pin; ours 100 k / 6.34 k gives 10.0 V rising | yes |
| OV | 100 k / 1.65 k | 36.96 V (p.2) | implies 0.600 V at the pin | n/a (ours unused) |

### 1.7 Differences from B12

| # | Item | EVM | Ours (B12) | Verdict |
|---|---|---|---|---|
| 1 | Capacitor CS+ to CS- | C4 10 nF fitted | none | **CHECK: possible gap.** Our sense signal is 10 mV at 5 A (starlink_direct.md line 106) |
| 2 | Capacitor ISCP to CS- | C3 3.3 nF fitted | none | **CHECK: possible gap.** With RISCP 1 k (or 499R proposed) against the EVM's 50 ohm, the same capacitor gives 10 to 20 times the delay **[calc]**; choose the value with the fast-trip time in mind |
| 3 | RISCP | 50 ohm | R1203 1 k (499R proposed) | deliberate (boost_lm5123.md section 12; starlink_direct.md section 3) |
| 4 | RSENSE | 1 mohm 1 W 1206 | R1201 2 mohm 5 W 2512 | deliberate (same files) |
| 5 | RILIM, RIMON, CTMR | see 1.1 | 24.9 k (36.5 k proposed), 4.32 k (5.11 k proposed), 68 nF | deliberate; equations agree with the EVM (1.6) |
| 6 | Gate slew network | R6 100 ohm + C6 10 nF | R1209 1 k + C1206 33 nF | deliberate (calc section 13). The 1 k is our own choice; our file already asks for a short-circuit test |
| 7 | Gate series resistors | R8, R9 0 ohm | none; gates direct | CHECK: add 0 ohm positions if gate ringing must be fixable without a respin **[inference]** |
| 8 | VS series resistor | R13 0 ohm | none | EVM convenience; low value to us |
| 9 | CAP capacitor | 0.1 uF 25 V | C1203 0.47 uF 50 V | deliberate (>= 10 x Ciss, datasheet p.31) |
| 10 | Capacitor on pin A | none at the pin; C2 0.1 uF on the input rail | C1201 0.1 uF | same thing |
| 11 | OV pin | ladder from SW | pin 5 to GND | deliberate (datasheet p.24: unused OV to ground) |
| 12 | UVLO capacitor | 22 nF | C1207 0.1 uF | deliberate; slower response. R1208 is open in the proposal anyway |
| 13 | EN and SLEEP | 10 k series each | both direct on SL_SW_EN, R1211 4.7 k pull-down | deliberate tie (datasheet p.25). No series resistor between the MCU pad and the two pins: CHECK, low. EVM pins see up to 65 V rails; ours see a 3.3 V pad **[inference]** |
| 14 | SLEEP_OV | jumper to C or VOUT | open | deliberate (datasheet p.25) |
| 15 | Input TVS | SMBJ33CA bidirectional at the input terminal | none in B12; the bank TVS D301 (SMDJ16A) is in B3 | **CHECK.** When the breaker opens at up to 14.7 A, the copper between D301 and Q1201 kicks the A / VS side up. Confirm the path length at placement, or add a clamp position at Q1201 **[inference]** |
| 16 | Output negative clamp | D2 Schottky 70 V 1 A, not fitted | D1201 SS54 fitted | ours is stronger |
| 17 | Output bulk | 2.2 uF + 100 uF | changes with the boost removal | check that Cdvdt inrush is recomputed for what remains on SL_VIN plus the dish |
| 18 | RTN pad | unconnected | isolated island, no net | same |
| 19 | FETs | 60 V | SQJA36EP 40 V | deliberate (26 V bus clamp) |

SNOAA94 adds nothing that changes B12. It confirms the common-drain arrangement (Figure 2-1, p.3) and gives the unused-pin rule for a diode-only build: HGATE, TMR, SLEEP_OV floating; ILIM, OV, OUT to GND (p.5). That is not our configuration.

---

## 2. LM74502: battery stage (B3 U301), load disconnect (B6 U601), port switches (B4 U401, U431)

Source: SNOU192A. Channel 1 is an LM74502 (our part) driving back-to-back FETs; channel 2 is an LM74502H driving one FET as a load switch.

### 2.1 Channel 1 circuit (schematic p.6, BOM p.17, p.18)

| Pin | Name | EVM connection |
|---|---|---|
| 1 | EN/UVLO | to VIN through R6 0 ohm (R8 0 ohm to GND not fitted) |
| 2 | GND | signal ground SGND1, joined to PGND at net tie NT1 |
| 3 | NC | open |
| 4 | VCAP | C4 to VS (pin 5) |
| 5 | VS | VIN through R2 0 ohm 1206. Not fitted: C7 0.1 uF to GND, D7 56 V zener to GND |
| 6 | GATE | R16 0 ohm to both gates (Q3, Q4); R1 100 ohm + C1 10 nF 100 V from the gate node to SGND |
| 7 | OV | R7 100 k from J4 (VOUT = cut-off, VIN = clamp), R9 3.48 k to GND |
| 8 | SRC | common source of Q3, Q4 |

- FETs: common source, drains outward (Q3 drain on VIN, Q4 drain on VOUT), as in our stages.
- Not fitted: D13 18 V zener gate to source (DDZ18C-7); Q5 MMBT3904 + D1 BAT46W + R5 10 k (a gate pull-down helper); parallel FETs Q1, Q2.
- Input: C2 0.1 uF 100 V, D3 SMBJ33CA bidirectional. Not fitted: D2 SMBJ58A / D5 SMBJ24A stack.
- Output: C5 2.2 uF 100 V, C3 bulk. D4 Schottky B170 is listed with quantity 0 (p.18).

### 2.2 Layout and copper

- Only top and bottom routing figures exist (Figures 6-3, 6-4, p.15, p.16): two layers **[inference]**. Copper weight not stated. No written layout guidance.

### 2.3 Against the datasheet

- Same as datasheet Figure 9-1 (our `lm74502.md`), plus an OV divider selectable between input and output sense, and the R1 / C1 slew network (p.4, section 2.3).
- p.4, section 2.4: TI recommends the output Schottky "in conditions where output voltage can have negative transients that can exceed absolute maximum ratings of LM74502", and says it can be removed otherwise.
- p.3: gate drive 60 uA for the LM74502 against 11 mA peak for the LM74502H. The plain part limits inrush by itself.

### 2.4 Errata and lessons

- **The EVM guide disagrees with itself.** The schematic prints C4 = 220 nF, FETs SIJ186DP and C3 = 220 uF (p.6). The BOM lists C4, C13 = 0.1 uF 25 V, Q3 / Q4 / Q8 = SI7892BDP 30 V and C3 = 100 uF 80 V (p.17). Revision A "Updated the Bill of Materials" (p.18). Lesson: take the VCAP value from the datasheet rule, not from this guide.
- Abstract note (p.1): the EVM FETs are 30 V; higher voltages need other FETs.

### 2.5 Test data

- Figures only: start-up, start-up with 220 uF, OV cut-off at 37 V, reverse input (p.10 to p.12). No numbers in the text. Scope images were not read.

### 2.6 Differences

| # | Item | EVM | Ours | Verdict |
|---|---|---|---|---|
| 1 | VCAP capacitor | 220 nF (schematic) or 0.1 uF (BOM) | C301 0.47 uF; C601, C401, C431 0.22 uF | deliberate (10 x Ciss rule in our files). CHECK that the charge-pump start time with 0.47 uF is in the turn-on delay of `battery_input_stage.md` |
| 2 | VS bypass to GND | position present, not fitted | C302, C602, C402, C432 0.1 uF fitted | ours follows the datasheet; fine |
| 3 | VS feed | R2 0 ohm in series | direct | EVM convenience |
| 4 | Gate series resistor | R16 0 ohm | none in any of the four stages | CHECK: add a 0 ohm position per stage **[inference]** |
| 5 | Gate slew network | R1 100 ohm + C1 10 nF | hub: R304 10 k + C303 22 nF. Load: R603 1 k + C603. **Ports: none** | Hub and load are deliberate (datasheet Figure 8-2). Ports: CHECK that inrush into a wing pack's leads and the dock with only the 60 uA gate drive is covered in `port_switch.md`. A not-fitted R + C position costs nothing |
| 6 | Gate-to-source zener | D13 18 V, not fitted | none | The EVM FETs are 30 V parts; ours have +/-20 V gates (lm74502.md concern 9). Not needed; a not-fitted position is optional |
| 7 | Gate pull-down helper | Q5 NPN + D1 + R5, not fitted | hub has Q304 + D303 + R310 to R312 as a negative-source clamp | ours is a different, deliberate circuit (CRITIC 2026-11-29). EVM part is EVM-specific |
| 8 | EN/UVLO | tied to VIN | hub: presence loop + delay; load: MCU; ports: 100 k / 200 k divider | deliberate |
| 9 | OV pin | 100 k / 3.48 k divider | hub: GND. Ports: driven by the latch U404 / U434 with 1 M to GND | deliberate (port_switch.md). The OV pin as a logic-level trip input is not shown in any TI document read here: bench-check item |
| 10 | Input TVS | SMBJ33CA bidirectional | hub D301 SMDJ16A unidirectional + reverse path parts; ports D401 SMDJ15CA bidirectional | deliberate |
| 11 | Output Schottky | position, not fitted | hub D302 on BAT_BANK fitted; ports: none on the port side | Port side: `port_switch.md` section 5 handles the kick with the TVS and puts no IC input on the port node. Consistent with TI's "remove if no negative transient reaches the IC" **[inference]** |
| 12 | FET voltage | 30 V | 40 V / 60 V | deliberate |

### 2.7 Proposed second battery stage and paralleling (two_pack_a.md section 6)

- Fact (SNOU192A p.3; SLVAE57B p.14): the LM74502 is a back-to-back switch driver. It does not block reverse current once on.
- Fact (SLVAES2 p.4): the common-drain arrangement with a real ideal-diode controller is what TI uses for ORing with load disconnect.
- Consequence already written in `two_pack_a.md` line 76: with two LM74502 stages the fuller pack charges the emptier one. TI's own two-battery material (SSZT272, TIDUEB2A; not read) uses LM74700 ideal diodes, which stop that. No TI document read here supports paralleling packs through plain switches; none forbids it.

---

## 3. TPS56837: Pi 5 V buck (B10, U1001)

Source: SLVUCE1A. Same part and package (TPS56837RPAR), same 5 V output.

### 3.1 The EVM circuit (schematic p.10, BOM p.11, p.12)

| Pin | Name | EVM connection |
|---|---|---|
| 1 | EN | R1 169 k to VIN, R2 36.1 k to AGND, D1 5.1 V zener to AGND, J3 shunt to GND |
| 2 | FB | R6 73.2 k top, R7 10.0 k to AGND; C10 150 pF + R8 0 ohm across R6; R5 49.9 ohm between VOUT and the divider top (loop injection) |
| 3 | AGND | analog ground, joined to PGND at a net tie |
| 4 | PG | R9 100 k to an external pull-up point (TP6) |
| 5 | SS | C11 47 nF to AGND |
| 6 | SW | L1 3.3 uH (Wurth 744325330, 12 A, 5.9 mohm) |
| 7 | BOOT | R4 0 ohm + C4 0.1 uF 50 V to SW |
| 8 | VIN | C1, C2 10 uF 35 V X7R 1210; C3 0.1 uF 50 V 0603 |
| 9 | PGND | power ground |
| 10 | MODE | R3 30.1 k to AGND = 500 kHz, higher current limit (9.6 A typ, Table 3-2, p.3) |

Output: C5, C6 22 uF 25 V X7R 1210 fitted (same Murata part as ours); C7 to C9 not fitted.

### 3.2 Layout and copper (p.8)

- Four layers. Top: VIN, VOUT, ground, most signals, a large PGND area. Input capacitors C1 to C3 as close to the IC as possible.
- Middle 1, middle 2 and bottom are mostly PGND. An AGND area sits on middle layer 1 and joins PGND **at a single point** on that layer.
- The feedback trace runs on the bottom layer.
- Copper weight not stated in the text read.

### 3.3 Guide tables that bound our calc

- Table 3-1 (p.3), 500 kHz, 5 V: R6 73.2 k, R7 10 k, L1 3.3 uH, **COUT 35 uF typical, counted as effective capacitance under DC bias and temperature** (note 3), C10 150 pF.
- Table 2-1 (p.2): ripple 40 mV p-p at 24 V in, 8 A; best efficiency 94.96 % at 24 V in, 5 A. No figure at 12 to 14.6 V in. No thermal image.
- Start-up into 8 A and shutdown shown (Figures 4-3, 4-4, p.7).

### 3.4 Differences from B10

| # | Item | EVM | Ours | Verdict |
|---|---|---|---|---|
| 1 | MODE resistor | 30.1 k (9.6 A typ limit) | R1001 10 k (7.2 A typ limit) | deliberate (pi_rail.md section 1 and line 132: inductor saturation) |
| 2 | FB top | 73.2 k | R1002 75.0 k + R1020 1.00 k | deliberate (F-36: 5.16 V nominal **[calc]**) |
| 3 | Feed-forward, injection resistor, BOOT resistor, SS | 150 pF + 0 ohm; 49.9 ohm; 0 ohm; 47 nF | identical values | copied from the EVM |
| 4 | EN | divider from VIN + 5.1 V zener | MCU line, R1007 4.7 k down, R1022 2.2 k from the force-on jumper | deliberate. The EVM zener exists because its EN is fed from VIN. CHECK that the force-on jumper path cannot put more than the EN pin limit on the pin |
| 5 | Input capacitors | 2 x 10 uF 35 V 1210 + 0.1 uF | 5 x 10 uF 50 V 1206 + 0.1 uF 0402 | deliberate (F-36) |
| 6 | Output capacitors | 2 x 22 uF fitted | 3 x 22 uF at the inductor + 22 uF at the Pi connector | meets Table 3-1 only if the effective value at 5.2 V bias is >= 35 uF: CHECK against the Murata bias curve in `bulk_caps.md` |
| 7 | AGND | separate net, single-point tie | pins 3 and 9 both on GND | **CHECK: schematic-capture item.** Draw a local AGND net with a net tie, or a placement rule that returns R1003, C1012, R1001, R1007 to pin 3 before the plane |
| 8 | PG pull-up | 100 k to an external rail | R1008 100 k to +3V3_AON | same value |
| 9 | Inductor | Wurth 3.3 uH 12 A 5.9 mohm | MWSA1004S-3R3MT 11.8 mohm max | deliberate; the guide's efficiency does not transfer |

---

## 4. LM5163: always-on 3.3 V (B7, U701)

Source: SNVU620A, the LM5164-Q1 EVM: 1 A part, 12 V output, 300 kHz. **Not our part.** Same family, same 8-pin PowerPAD pinout as printed in the guide's Figure 1 (p.5). Values do not transfer; the structure does.

### 4.1 The EVM circuit (schematic p.10, BOM p.13)

| Pin | Name | EVM connection |
|---|---|---|
| 1, 9 | GND, pad | GND |
| 2 | VIN | C1 0.1 uF 100 V at the pin, C9, C10 2.2 uF 100 V, C8 33 uF 100 V electrolytic |
| 3 | EN/UVLO | R5 1.00 M to VIN, R7 332 k to GND (on at 6.0 V, off at 5.6 V, p.7); C14 10 nF not fitted |
| 4 | RON | R8 105 k to GND |
| 5 | FB | R6 453 k to VOUT, R9 49.9 k to GND; C11 56 pF from the ripple node |
| 6 | PGOOD | R10 100 k to VOUT |
| 7 | BST | C3 2.2 nF + R2 0 ohm to SW |
| 8 | SW | L1 68 uH; R4 453 k from SW to the ripple node; C4 3.3 nF from the ripple node to VOUT; snubber R1 + C2 not fitted |

Output: C6, C7 22 uF 25 V. Optional input filter: L2 15 uH, L3 ferrite, C16 to C20.

### 4.2 Layout and copper (p.11)

- Four layers, **2 oz top and bottom, 1 oz inner planes**, an array of thermal vias under the pad to all four layers. The pad must be soldered.

### 4.3 Lessons and data

- p.8: with long supply cables, add the damping capacitor C8 "to avoid oscillation between the cable parasitic inductance and the low-ESR input ceramic capacitors".
- p.7: type 3 ripple injection (RA, CA, CB) is the method chosen for ceramic output capacitors and low ripple.
- Table 2 (p.7), for the 12 V / 1 A EVM only: no-load input current 44 uA at 24 V with the UVLO divider; "as low as 24 uA" without the divider (p.6); efficiency 93.4 % at 24 V, 1 A. These do not bound our 3.3 V rail.

### 4.4 Differences from B7

| # | Item | EVM | Ours | Verdict |
|---|---|---|---|---|
| 1 | Ripple network | 453 k / 3.3 nF / 56 pF | R705 121 k / C705 3.3 nF / C706 100 pF | deliberate (always_on.md); other VOUT and frequency |
| 2 | BST | 2.2 nF + 0 ohm in series | C704 2.2 nF, no resistor | CHECK, low: a 0 ohm position allows slowing the switch edge |
| 3 | Snubber position | present, not fitted | none | CHECK, low: add a not-fitted RC position at SW |
| 4 | Capacitor at the VIN pin | C1 0.1 uF 100 V 0603 plus 2 x 2.2 uF | 3 x 2.2 uF 1210, no small capacitor | CHECK: add 0.1 uF 100 V 0603 at pins 2 / 1 **[inference: lower loop inductance than a 1210]** |
| 5 | Input damping | 33 uF electrolytic for long cables | none; input is the diode-OR of bus and PV, with TVS D703 | CHECK: the diodes D701 / D702 peak-charge C701 to C703 on any ringing of the bus or the PV lead. D703 (58 V) and the 100 V rating cover it; confirm the peak in `always_on.md` **[inference]** |
| 6 | UVLO divider | 1 M / 332 k | 499 k + 499 k / 249 k | deliberate |
| 7 | PGOOD | 100 k to VOUT | R709 100 k to +3V3_AON | same |
| 8 | Output capacitors | 2 x 22 uF | C707 22 uF fitted, C708 not fitted | deliberate |

---

## 5. TPS2553: AudioMoth VBUS (B14 U1401) and env port (B16 U1601)

Source: SLUU339. The -2 build is the TPS2553DBV, our part (Table 2, p.2).

### 5.1 The EVM circuit (schematic p.3, BOM p.10)

| DBV pin | Name | EVM connection |
|---|---|---|
| 1 | IN | C1 10 uF 10 V X7R 1206, C2 0.1 uF 16 V 0805 |
| 2 | GND | GND |
| 3 | EN | R1 10.0 k in series from slide switch S1 (IN or GND) |
| 4 | FAULT | R2 10.0 k pull-up to IN |
| 5 | ILIM | R3 20.0 k + R4 20.0 k in series to GND; jumper J2 shorts R4 |
| 6 | OUT | C3 0.1 uF, C4 150 uF 10 V tantalum (100 mohm) |

- Two layers (top and bottom layout figures, p.7, p.9) **[inference]**.
- Table 1 (p.2): short-circuit limit 0.28 / 0.47 / 0.61 A with 40 k; 0.70 / 1.02 / 1.24 A with 20 k. Input range 2.5 to 6.5 V.
- p.2: tested to IEC 61000-4-2 at 8 kV contact and 15 kV air on input and output, without damage, with the fitted capacitors.
- The 150 uF is the USB requirement ("components found in a typical USB application", p.1).

### 5.2 Differences

| # | Item | EVM | U1401 (AudioMoth) | U1601 (env port) | Verdict |
|---|---|---|---|---|---|
| 1 | IN capacitors | 10 uF + 0.1 uF | 10 uF + 100 nF | 10 uF + 100 nF | same |
| 2 | OUT capacitors | 0.1 uF + 150 uF | 100 nF + 150 uF | 1 uF | U1401 same. U1601 deliberate (not USB). Note: the EVM's ESD result was obtained with 150 uF on OUT; ours relies on D1601 (USBLC6) |
| 3 | RILIM | 20 k or 40 k | R1401 52.3 k | R1601 210 k | deliberate; both inside 15 k to 232 k (tps2553.md) |
| 4 | FAULT pull-up | 10 k to IN | R1403 10 k | shares AUX_FLT_N | same value. Shared line: firmware cannot tell which port faulted |
| 5 | EN | 10 k series | R1402 4.7 k pull-down | R1602 4.7 k pull-down | deliberate (MCU-008) |

No gap found.

---

## 6. INA228: battery monitor (B5, U501)

Source: SBOU241E, SENS063 board (p.22, p.23).

| Pin | Name | EVM connection |
|---|---|---|
| 1, 2 | A1, A0 | switches SW1, SW0 select GND, +3V3, SDA or SCL |
| 3 | ALERT | R8 4.7 k pull-up; LED D2 + R7 10 k |
| 4, 5 | SDA, SCL | R5, R6 4.7 k pull-ups |
| 6 | VS | **C1 1 uF + C2 0.1 uF** |
| 7 | GND | GND |
| 8 | VBUS | terminal J1 pin 2 |
| 9, 10 | IN-, IN+ | R3, R2 0 ohm from the shunt; C3 0.1 uF 100 V across the inputs not fitted |

p.22: C3, R2, R3 form an optional input filter. "When using input filtering, take into account the input bias current of the device."

| # | Item | EVM | Ours | Verdict |
|---|---|---|---|---|
| 1 | VS decoupling | 1 uF + 0.1 uF | C502 0.1 uF | CHECK, low: add 1 uF, or confirm the datasheet minimum in `ina228.md` |
| 2 | Input filter | 0 ohm, capacitor not fitted | R502, R503 10 ohm + C501 0.1 uF | deliberate; confirm the gain error from 10 ohm against the INA228 bias current is in the B5 error budget |
| 3 | Address pins | switches | both GND | deliberate (i2c_map.md) |
| 4 | ALERT pull-up | 4.7 k | R504 10 k | fine |

---

## 7. LM74700-Q1: Pi rail ideal diode (B10, U1002)

Source: SNOU153A. Only the upper half of the schematic (p.4) was read as an image; the BOM (p.11) was read as text.

- Read from the image: GATE (pin 5) directly to the FET gate, no resistor. CATHODE (pin 4) to VOUT. GND (pin 2) to signal ground. FET Q1 source on VIN, drain on VOUT. A parallel FET position Q2.
- Input: D1 SMBJ33CA bidirectional TVS; C4 + C5 0.33 uF 50 V **in series** across the input. Not fitted: D3 58 V + D4 24 V stack.
- Output: C2 2.2 uF 100 V, C3 220 uF 63 V.
- BOM: C1 1 uF 25 V 0603. Its connection (VCAP to ANODE is likely) was **not read** on the schematic.
- Two layers (Figures 10, 11) **[inference]**.

| # | Item | EVM | Ours | Verdict |
|---|---|---|---|---|
| 1 | VCAP capacitor | C1 1 uF (connection not read) | C1013 0.1 uF | CHECK, low: ours meets the datasheet rule quoted in B10; TI fitted ten times more. Confirm against `lm74700-q1.md` |
| 2 | Input TVS | SMBJ33CA | none; the anode is the 5 V buck output | EVM is a battery-input board: not applicable |
| 3 | Gate | direct | direct | same |
| 4 | FET on-resistance | not compared | below TI's window (pi_rail.md concern 7) | already recorded by the project |

---

## 8. INA186: port current sense (B4, U402, U432)

- SBOU198 (INA186EVM) was found but **not read**.
- From the search summary of the INA186 datasheet SBOS318B only (page numbers not read): the REF pin may be driven from 0 V to VS; TI advises buffering the reference that drives REF; filter or buffer the output before a SAR ADC.
- Ours: both REF pins on PS_VREF_1V25 from REF3312 (U461) with C462 1 uF. A series reference driving two REF pins directly is a low-impedance source. Open check for whoever reads SBOU198 or SBOS318B: the INA186 REF pin input impedance against the REF3312 output impedance.

---

## 9. BQ25756: anything beyond the EVM guide

Source: SLUAB21 (May 2025), external perturb-and-observe on the BQ2575x.

Facts:
- The built-in MPPT is a full panel sweep. During the sweep the operating point leaves the maximum and charge current drops (p.3). The shortest sweep interval is 3 minutes (p.3; register table p.5: 3, 10, 15, 20 min).
- For fast-changing light TI suggests that the host steps VAC_DPM (register 0x08, 4.2 to 65 V) in 20 mV steps and watches IBAT_ADC (register 0x2F, "with 5 mohm RBAT_SNS"), with a forced full sweep every 20 minutes as a re-anchor (p.4, p.5).
- The host needs I2C, the INT pin (it waits for INT low after forcing a sweep, flowchart p.5) and MPPT_STATUS (register 0x22).
- Validated on the BQ2575x EVM with an MSPM0L1306 LaunchPad (p.6). No efficiency figures on the pages read.

Against B1:
- R102 RBAT_SNS = 5 mohm: matches the ADC scaling the note assumes.
- CHG_INT_N (pin 3) has R123 10 k and leaves the block; I2C on bus A. Hardware supports the method.
- No hardware change follows. Firmware item: the built-in sweep is a 3-minute-minimum method; under moving shade, P&O from the RP2350 is TI's stated improvement.
- VAC_DPM tops out at 65 V. Our declared PV_POS maximum is 87.1 V (intent README example). CHECK that the cold open-circuit case in `pv_cold_voc.md` is handled by ACOV and the input stage, not by MPPT.

---

## 10. Application notes on protection topology

| Fact | Source | Bearing on us |
|---|---|---|
| Back-to-back FETs are needed where inrush limiting and load disconnect are wanted. Common drain gives an always-on tap at the mid point and allows ORing with disconnect | SLVAES2 p.4, p.5 | B12 uses common drain (LM74910). B3, B4, B6 use common source (LM74502), as TI's LM74502 EVM does |
| In the common-source arrangement the FET voltage rating must exceed the peak input surge; TI uses a two-TVS stack so the TVS does not conduct during the surge | SLVAES2 p.7 | automotive load dump: not our case. Our TVS-at-the-bus approach is the simpler form |
| "TVS, D1 is required" for transient suppression in the common-drain circuit | SLVAES2 p.4 | supports section 1.7 item 15 |
| "the input TVS is required to clamp the voltage from exceeding the absolute maximum ratings of LM74700-Q1 and MOSFET" | SLVAE57B p.17 | same point for every controller of the family |
| After a fast turn-off "input current rings due to the parasitic inductance in the supply path" | SLVAE57B p.18 | pack leads are 152 mm of 18 AWG: ringing at the stage after every trip; the bus TVS must be close |
| Every TI EVM of the family read here fits an SMBJ33CA **bidirectional** TVS at the input | SLUUCR5A p.14; SNOU192A p.17; SNOU153A p.11 | ours: SMDJ16A unidirectional on the bank with a separate reverse path (deliberate, B3 CRITIC notes); SMDJ15CA bidirectional on the ports |

---

## Things to check before schematic capture (most consequential first)

| # | Check | Source | Our block / ref |
|---|---|---|---|
| 1 | Add the current-sense deglitch capacitors TI fits on its own board: CS+ to CS- (EVM 10 nF) and ISCP to CS- (EVM 3.3 nF). Ours has neither. Size the ISCP one for our RISCP, which is 10 to 20 times the EVM's | SLUUCR5A p.3 (schematic), p.14 (BOM C3, C4) | B12: U1201 pins 18, 19, 20; R1202, R1203 |
| 2 | Decide how two A packs are paralleled before the second LM74502 stage is drawn. The LM74502 does not block reverse current; TI's two-battery designs use ideal-diode controllers | SNOU192A p.3; SLVAE57B p.14; SLVAES2 p.4 | B3: U301 and proposed U321 (two_pack_a.md section 6) |
| 3 | Give the TPS56837 a real analog ground: AGND as its own net with a single-point tie, as the EVM does. Ours puts pins 3 and 9 on one GND net | SLVUCE1A p.8 (layout text), p.10 (net tie) | B10: U1001 pins 3, 9; R1003, C1012, R1001, R1007 |
| 4 | Confirm a clamp close to the LM74910 input FET. Every TI board has a TVS at the controller's input; ours relies on the bank TVS in another block | SLUUCR5A p.3, p.14 (D1); SLVAES2 p.4; SLVAE57B p.17 | B12: Q1201 source / U1201 pin 2; B3: D301 |
| 5 | Port switches have no gate network at all. Add positions for a gate series resistor and a slew RC (TI: 0 ohm, 100 ohm + 10 nF), fitted or not | SNOU192A p.4 section 2.3, p.6 | B4: U401, U431 pin 6; Q401, Q402, Q431, Q432 |
| 6 | Add 0 ohm gate resistor positions on DGATE and HGATE of the LM74910, and on the GATE of the hub and load LM74502 stages | SLUUCR5A p.3 (R8, R9); SNOU192A p.6 (R16) | B12: Q1201, Q1202; B3: Q301, Q302; B6: Q601, Q602 |
| 7 | Pi buck output capacitance: Table 3-1 asks for 35 uF **effective** at 5 V. Check 3 x 22 uF 25 V X7R at 5.2 V bias and cold | SLVUCE1A p.3 (Table 3-1, note 3) | B10: C1002 to C1004 |
| 8 | LM5163: add a 0.1 uF 100 V 0603 at the VIN pin, a not-fitted snubber position at SW and a 0 ohm in series with the bootstrap capacitor, as the family EVM has | SNVU620A p.10 (C1, R1 / C2, R2) | B7: U701 pins 2, 7, 8; C704 |
| 9 | LM5163 input ringing: the OR diodes peak-charge the input ceramics. TI adds a damping electrolytic for long leads. Confirm the peak is inside D703 and the 100 V parts | SNVU620A p.8 | B7: D701, D702, C701 to C703, D703 |
| 10 | LM74502 VCAP value: the TI guide contradicts itself (220 nF on the schematic, 0.1 uF in the BOM). Keep ours on the datasheet rule and confirm the turn-on delay with 0.47 uF | SNOU192A p.6 against p.17 | B3: C301; B4: C401, C431; B6: C601 |
| 11 | The OV pin of the port LM74502s is used as a logic trip input from the latch. No TI document read here shows that use. First-board bench item: trip delay and threshold at 3.3 V logic levels | SNOU192A p.6 (OV used only with a divider) | B4: U401 / U431 pin 7; U404, U434 |
| 12 | INA228 VS decoupling: TI fits 1 uF + 0.1 uF; ours 0.1 uF. Also confirm the 10 ohm input filter error against bias current | SBOU241E p.22, p.23 | B5: U501 pin 6, C502; R502, R503 |
| 13 | LM74700 VCAP: TI's board has a 1 uF part against our 0.1 uF. Its connection on the EVM was not read; confirm against the datasheet | SNOU153A p.11 (BOM C1) | B10: U1002 pin 1, C1013 |
| 14 | No series resistor between the MCU pad and the LM74910 EN + SLEEP pins (EVM: 10 k each) | SLUUCR5A p.3 (R11, R12) | B12: U1201 pins 6, 7; R1211 |
| 15 | Recompute the LM74910 Cdvdt inrush for what is left on SL_VIN once the boost capacitors go | SLUUCR5A p.3 (R6, C6); starlink_direct.md section 6.1 | B12: R1209, C1206 |
| 16 | Firmware, not schematic: built-in MPPT sweeps at most every 3 minutes; TI's P&O method needs INT, I2C and the 5 mohm battery shunt, all of which B1 has | SLUAB21 p.3 to p.5 | B1: U101 pin 3, R102 |
| 17 | VAC_DPM range ends at 65 V; confirm the cold open-circuit PV case does not depend on it | SLUAB21 p.5 (Table 3-1) | B1 / B2: PV_POS |
| 18 | INA186 REF drive from the REF3312: read SBOU198 / SBOS318B for the REF pin impedance. Not verified here | not read | B4: U402, U432 pin 3; U461 |

## Not done

- SBOU198 (INA186EVM), SLVUBI9A (TPS16630-32EVM), SSZTD04, SLYY225, SSZT272, SLYT803B, TIDUEB2A, SLYT818: not read.
- Scope images in the EVM guides were not read for numbers (peak currents, times).
- Copper weight is known only for the LM5164-Q1 EVM (2 oz outer, 1 oz inner). The others do not state it on the pages read.
- EVM design files (Altium / Gerber downloads) were not fetched.
- The spares eFuses (B13, TPS16630) and the small logic, reference, supervisor, RTC, EEPROM and level-shifter parts were not compared with any reference design.
