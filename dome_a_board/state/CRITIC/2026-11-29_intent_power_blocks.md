# Critic report: intent netlist, power blocks (B01, B02, B03, B04, B07)

Date: 2026-11-29. Reviewer: independent critic, artifacts only.
Audited: `state/intent/B01_charger.yaml`, `B02_pv_input.yaml`, `B03_hub.yaml`, `B04_ports.yaml`, `B07_always_on.yaml`, `_shared.yaml`.
Ground truth: `refs/datasheets/txt/*.txt` (page markers) and three rendered PDF pages (bq25756 p.59, lm74502 p.4 and p.14).
Project summaries (`state/datasheets/*.md`, `state/calcs/*.md`) were used only to find pages and to see what the designer already knows.

## Result in one paragraph

All 155 IC pins were checked against the datasheet pin tables for the ordered package. **No pin number or pin name is wrong, no IC pin is on the wrong net, and every pin is on exactly one net or in `nc`** (also confirmed by script over every component in the five files). Comparator polarity, flip-flop levels, sense-amplifier direction, all FET drain/source orientations, all diode and TVS orientations, and the four charger FETs against their gate pins and switch nodes are correct. The findings are at circuit level: 1 CRITICAL, 2 HIGH, 5 MEDIUM, 8 LOW.

Pins audited: 155 (BQ25756 37, LM74502 4 x 8, INA228 10, INA186 2 x 8, TLV7022 2 x 8, SN74LVC1G74 2 x 8, REF3312 3, REF3325 3, TPS3840 5, TLV8802 8, LM5163 9).

---

## Pin tables

"F-n" in the verdict column points to the numbered finding below. A pin can be numbered correctly and still carry a finding about the net.

### U101 BQ25756RRVR (VQFN-36 + pad 37), datasheet Table 4-1 p.3 to p.5, ratings p.6

| Pin | Datasheet name | Net in file | Verdict | Page |
|---|---|---|---|---|
| 1 | SCL | I2C_A_SCL | OK (pull-up in B8) | 3 |
| 2 | SDA | I2C_A_SDA | OK | 3 |
| 3 | INT | CHG_INT_N, 10k to +3V3_AON | OK (abs max 6 V) | 3, 6 |
| 4 | STAT1 | CHG_STAT1, 10k to +3V3_AON | OK | 3 |
| 5 | STAT2 | CHG_STAT2, 10k to +3V3_AON | OK | 3 |
| 6 | PG | CHG_PG_N, 10k to +3V3_AON | OK (abs max 40 V) | 3, 6 |
| 7 | CE | CHG_CE_N, R122 10k to GND fitted, R121 DNP | FINDING F-3 (default ON) | 3 |
| 8 | TS | CHG_TS: R119 9.09k to REGN, R120 226k to GND, J101 NTC | OK electrically; F-6 | 4, 27 |
| 9 | ICHG | CHG_ICHG: 16.5k to GND, 10k via Q106, 1.8k + 100 nF | OK (3.03 A / 8.03 A with K = 50 A·kΩ, p.8; R within 0 to 100k, p.7) | 4, 7, 8 |
| 10 | ILIM_HIZ | CHG_ILIM: 2.87k to GND, 1.8k + 100 nF | OK (K = 20 A·kΩ at 5 mΩ, p.29: 6.97 A; no pull-up) | 4, 29 |
| 11 | FBG | CHG_FBG (R111 bottom) | OK; F-11 (declared voltage) | 4 |
| 12 | FB | CHG_FB: 249k top from VBAT_SYS, 32.0k to FBG, 523k via Q105 to GND | OK (13.49 V / 14.22 V); F-11 | 4, 60 |
| 13 | SRN | CHG_SRN, 10 Ω from battery side of R102 | OK | 4, 59 |
| 14 | SRP | CHG_SRP, 10 Ω from converter side of R102 | OK (470 nF across, 100 nF each to GND) | 4, 59 |
| 15 | NC | nc | OK ("leave floating, do not tie to PGND") | 4 |
| 16 | NC | nc | OK | 4 |
| 17 | PGND | GND | OK | 4 |
| 18 | SW2 | CHG_SW2 (Q104.S, Q103.D, L101.2, C119.2) | OK | 4 |
| 19 | HIDRV2 | CHG_HIDRV2 -> Q104.G (boost HS) | OK | 4 |
| 20 | BTST2 | CHG_BTST2 -> 0R -> C119 100 nF to SW2, D102 from DRV_SUP | OK | 4, 59 |
| 21 | LODRV2 | CHG_LODRV2 -> Q103.G (boost LS) | OK | 4 |
| 22 | PGND | GND | OK | 4 |
| 23 | DRV_SUP | CHG_DRV_SUP, 4.7 µF, 10 Ω from REGN | OK | 4, 59 |
| 24 | REGN | CHG_REGN, 4.7 µF, TS divider top | OK | 4 |
| 25 | LODRV1 | CHG_LODRV1 -> Q102.G (buck LS) | OK | 4 |
| 26 | BTST1 | CHG_BTST1 -> 0R -> C118 100 nF to SW1, D101 from DRV_SUP | OK; D101/D102 rating unverified (F-8) | 4, 59 |
| 27 | HIDRV1 | CHG_HIDRV1 -> Q101.G (buck HS) | OK | 4 |
| 28 | SW1 | CHG_SW1 (Q101.S, Q102.D, L101.1, C118.2), net v: 87.1 | FINDING F-2 (abs max 85 V) | 5, 6 |
| 29 | ACN | CHG_ACN, 10 Ω from converter side of R101, v: 87.1 | FINDING F-2, F-5 | 5, 6 |
| 30 | ACP | CHG_ACP, 10 Ω from PV side of R101, v: 87.1 | FINDING F-2, F-5 | 5, 6 |
| 31 | NC | nc | OK | 5 |
| 32 | VAC | PV_POS, 1 µF + 100 nF, v: 87.1 | FINDING F-2, F-5 | 5, 6 |
| 33 | VAC | PV_POS, divider top R107 here | FINDING F-2, F-5 | 5, 6 |
| 34 | ACUV | CHG_ACUV (1M / 64.9k / 22.6k) | OK (UV 13.67 V, 7.0 V at the clamp) | 5, 20 |
| 35 | ACOV | CHG_ACOV | OK (OV 57.7 V) | 5, 20 |
| 36 | FSW_SYNC | CHG_FSW, 133k to GND | OK (250 kHz, Table 6-2) | 5, 22 |
| 37 | Thermal pad | GND | OK | 5 |

Power stage: Q101 D = CHG_VIN, S = SW1; Q102 D = SW1, S = GND; Q103 D = SW2, S = GND; Q104 D = CHG_OUT, S = SW2. Matches pins 27/25/21/19 and Figure 7-1 (p.59). Body diodes of Q101 (SW1 -> VIN) and Q104 (SW2 -> OUT) block battery -> PV when the converter is off. D103 (K = SW1, A = GND) and D104 (A = SW2, K = CHG_OUT) are parallel to the right body diodes. D101/D102 anode on the DRV_SUP side, cathode on the BTST capacitor: correct. ACP on the panel side, ACN on the converter side, SRP on the converter side, SRN on the battery side, VAC from the panel side of RAC_SNS, FB top from the battery node: all as Figure 7-1.

### LM74502DDFR (SOT-23-8), datasheet Table 5-1 p.3, ratings p.4

U301 reverse-battery block, U601 load disconnect:

| Pin | Name | U301 net | U601 net | Verdict | Page |
|---|---|---|---|---|---|
| 1 | EN/UVLO | BATA_F (= VS) | LOAD_EN, 10k to GND, 1k + JP601 to 3V3 | OK ("connect to VS for always ON"); U301: F-1; U601: F-13 | 3, 12 |
| 2 | GND | GND | GND | OK | 3 |
| 3 | N.C | nc | nc | OK | 3 |
| 4 | VCAP | 0.22 µF to VS | 0.22 µF to VS | OK (>= 0.1 µF, p.4) | 3, 4 |
| 5 | VS | BATA_F, 0.1 µF | VBAT_SYS, 0.1 µF | U301: FINDING F-1; U601 OK | 3, 11 |
| 6 | GATE | Q301.G, Q302.G | Q601.G, Q602.G | OK | 3 |
| 7 | OV | GND | GND | OK ("connect OV to ground when not used") | 3, 13 |
| 8 | SRC | Q301.S, Q302.S | Q601.S, Q602.S | OK (common source, drains outward as Fig 9-1) | 3, 14 |

U401 port 1, U431 port 2:

| Pin | Name | U401 net | U431 net | Verdict | Page |
|---|---|---|---|---|---|
| 1 | EN/UVLO | P1_EN_UVLO (Q via 100k, 200k to GND) | P2_EN_UVLO | OK (2.0 V > 1.32 V max rising; 0 V with Q low) | 3, 5 |
| 2 | GND | GND | GND | OK | 3 |
| 3 | N.C | nc | nc | OK | 3 |
| 4 | VCAP | C401 to VS | C431 to VS | OK; rating not given (F-14) | 3 |
| 5 | VS | P1_SH (FET end of shunt = Q401 drain) | P2_SH | OK (SRC cannot exceed VS, p.4) | 3, 4 |
| 6 | GATE | Q401.G, Q402.G | Q431.G, Q432.G | OK | 3 |
| 7 | OV | P1_OV = Q-bar, 1M to GND | P2_OV | OK (3.3 V > 1.333 V max; off in 1 µs max, p.6) | 3, 6, 13 |
| 8 | SRC | Q401.S, Q402.S | Q431.S, Q432.S | OK | 3 |

### U501 INA228AIDGSR (VSSOP-10), Table 5-1 p.3

| Pin | Name | Net | Verdict | Page |
|---|---|---|---|---|
| 1 | A1 | GND | OK | 3 |
| 2 | A0 | GND | OK | 3 |
| 3 | ALERT | INA_ALERT_N, one 10k pull-up to +3V3_AON | OK | 3 |
| 4 | SDA | I2C_A_SDA | OK | 3 |
| 5 | SCL | I2C_A_SCL | OK | 3 |
| 6 | VS | +3V3_AON, 0.1 µF | OK (2.7 to 5.5 V) | 3 |
| 7 | GND | GND | OK | 3 |
| 8 | VBUS | BAT_BANK | OK (85 V abs max vs 26 V clamp) | 3 |
| 9 | IN- | HUB_INN, 10 Ω from VBAT_SYS side of R501 | OK | 3, 35 |
| 10 | IN+ | HUB_INP, 10 Ω from BAT_BANK side of R501 | OK (positive = bank discharging; filter R < 100 Ω, p.35) | 3, 35 |

### INA186A2IDDFR (SOT-23-8), Table 5-1 p.3 (DDF column)

| Pin | Name | U402 net | U432 net | Verdict | Page |
|---|---|---|---|---|---|
| 1 | VS | +3V3_AON, 0.1 µF | same | OK | 3 |
| 2 | ENABLE | +3V3_AON | same | OK ("connected to VS if not used") | 3 |
| 3 | REF | PS_VREF_1V25 | same | OK (GND to VS) | 3, 4 |
| 4 | GND | GND | GND | OK | 3 |
| 5 | OUT | P1_CS_OUT | P2_CS_OUT | OK (load is comparator inputs + 1k in front of 100 nF, under 1 nF limit p.5); F-4 | 3, 5 |
| 6 | NC | GND | GND | OK ("floating, grounded or supply") | 3 |
| 7 | IN+ | P1_INP, 10 Ω from bus end of R401 | P2_INP | OK (bus -> pack reads positive) | 3 |
| 8 | IN- | P1_INN, 10 Ω from FET end of R401 | P2_INN | OK (42 V abs max vs 26 V) | 3, 4 |

### TLV7022DDFR (SOT-23-8), pin table p.4

| Pin | Name | U403 net | U433 net | Verdict | Page |
|---|---|---|---|---|---|
| 1 | OUTA | P1_CLR_N | P2_CLR_N | OK (open drain, wire-OR) | 4 |
| 2 | INA- | P1_CS_OUT | P2_CS_OUT | OK (A low when OUT > VTH_HI) | 4 |
| 3 | INA+ | PS_VTH_HI | PS_VTH_HI | OK | 4 |
| 4 | VEE | GND | GND | OK | 4 |
| 5 | INB+ | P1_CS_OUT | P2_CS_OUT | OK (B low when OUT < VTH_LO) | 4 |
| 6 | INB- | PS_VTH_LO | PS_VTH_LO | OK | 4 |
| 7 | OUTB | P1_CLR_N | P2_CLR_N | OK | 4 |
| 8 | VCC | +3V3_AON, 100 nF | same | OK | 4 |

### SN74LVC1G74DCUR (VSSOP-8), pin table p.4, function table p.10 (Table 8-1)

| Pin | Name | U404 net | U434 net | Verdict | Page |
|---|---|---|---|---|---|
| 1 | CLK | PORT1_ARM, 10k to GND | PORT2_ARM | OK | 4 |
| 2 | D | PORT1_EN, 10k to GND | PORT2_EN | OK | 4 |
| 3 | Q-bar | P1_OV | P2_OV | OK | 4 |
| 4 | GND | GND | GND | OK | 4 |
| 5 | Q | P1_Q | P2_Q | OK | 4 |
| 6 | CLR-bar | P1_CLR_N, 10k to supervisor output | P2_CLR_N | Level OK; FINDING F-7 (edge rate) | 4, 6 |
| 7 | PRE-bar | +3V3_AON | +3V3_AON | OK (PRE H, CLR L -> Q L, Q-bar H) | 4, 10 |
| 8 | VCC | +3V3_AON, 0.1 µF | same | OK | 4 |

### U461 REF3312AIDBZR, U462 REF3325AIDBZR (SOT-23-3), Table 5-1 p.4

| Pin | Name | U461 net | U462 net | Verdict | Page |
|---|---|---|---|---|---|
| 1 | IN | +3V3_AON, 1 µF | +3V3_AON, 1 µF | OK (REF3325 needs >= 2.7 V, p.5; supervisor trips at 2.86 V min) | 4, 5 |
| 2 | OUT | PS_VREF_1V25, 1 µF | PS_VREF_2V5, 1 µF | OK (0.1 to 10 µF, p.7) | 4, 7 |
| 3 | GND | GND | GND | OK | 4 |

### U463 TPS3840PL29DBVR (SOT-23-5), Table 5-1 p.4 (PL column)

| Pin | Name | Net | Verdict | Page |
|---|---|---|---|---|
| 1 | RESET-bar (push-pull, active low) | PS_SUP_RST_N -> R405, R435 | OK | 4 |
| 2 | VDD | +3V3_AON, 0.1 µF | OK | 4 |
| 3 | GND | GND | OK | 4 |
| 4 | MR-bar | nc | OK ("can be left floating", 100k internal pull-up p.6) | 4, 6 |
| 5 | CT | nc | OK ("leave floating for the smallest delay") | 4 |

### U464 TLV8802DGKR (VSSOP-8), pin table p.3

| Pin | Name | Net | Verdict | Page |
|---|---|---|---|---|
| 1 | OUT A | P1_VBUF | OK | 3 |
| 2 | -IN A | P1_VBUF | OK (follower) | 3 |
| 3 | +IN A | P1_VDIV | OK (1.955 V at 14.6 V; range to V+ - 0.9 V, p.5; -34 µA with a reversed pack vs 10 mA, p.4) | 3, 4, 5 |
| 4 | V- | GND | OK | 3 |
| 5 | +IN B | P2_VDIV | OK | 3 |
| 6 | -IN B | P2_VBUF | OK | 3 |
| 7 | OUT B | P2_VBUF | OK | 3 |
| 8 | V+ | +3V3_AON, 0.1 µF | OK | 3 |

### U701 LM5163DDAR (SO PowerPAD-8 + EP), Table 4-1 p.3, ratings p.4

| Pin | Name | Net | Verdict | Page |
|---|---|---|---|---|
| 1 | GND | GND | OK | 3 |
| 2 | VIN | AON_VIN (OR node), 3 x 2.2 µF, v: 79.8 | OK (100 V abs max; 6 V min, UVLO on 7.51 V) | 3, 4 |
| 3 | EN/UVLO | AON_UVLO, 998k / 249k | OK (on 7.51 V, off 7.01 V, Eq 13/14 p.14; 16 V at the clamp vs 100 V) | 3, 14 |
| 4 | RON | 27.4k to GND | OK (301 kHz, Eq 12 p.12; tON 137 ns at 80 V > 50 ns) | 3, 12 |
| 5 | FB | 357k / 204k, CB 100 pF | OK (3.300 V, Eq 10 p.12) | 3, 12 |
| 6 | PGOOD | 100k to +3V3_AON | OK (10k to 100k, <= 14 V) | 3, 14 |
| 7 | BST | C704 2.2 nF to SW only | OK (abs max 1.5 to 2.5 nF, p.4) | 3, 4 |
| 8 | SW | L701.1, C704.2, RA | OK | 3 |
| 9 | EP | GND | OK ("solder the EP to the GND pin") | 3 |

Type 3 network: RA from SW, CA to VOUT, CB to FB as Table 6-1 (p.11). CA 3.3 nF >= 10 / (FSW x RFB1||RFB2) = 256 pF. Ripple 20.1 mV at 12.4 V, 16.9 mV at 8.6 V (datasheet p.19: 20 mV typical, 12 mV minimum at minimum VIN): passes, see F-10.

---

## Default state with the MCU absent (all GPIO floating)

| Enable | Path | State | Verdict |
|---|---|---|---|
| Always-on 3.3 V (U701 EN/UVLO) | divider from the OR node only | ON above 7.51 V | OK (meant to be on) |
| Reverse-battery block (U301 EN) | tied to VS | ON above 3.9 V at the pack | OK (meant to be on); see F-1 |
| Load disconnect (U601 EN) | LOAD_EN, R601 10k to GND, JP601 open | OFF | OK |
| Port 1 / 2 (U401 / U431 EN, OV) | D and CLK 10k to GND, CLR held low by U463 through power-up, Q low, Q-bar high | OFF | OK |
| Charger absorb leg (Q105) | R113 10k to GND | OFF = 13.5 V | OK |
| Charger 8 A leg (Q106) | R116 10k to GND | OFF = 3 A | OK |
| **Charger enable (U101 CE-bar)** | **R122 10k to GND fitted, R121 DNP; EN_CHG register default 1 (p.44)** | **ON** | **FINDING F-3** |

## Fault traces

**Reversed battery on J301.** BATA_F = -14.6 V. U301: VS -14.6 V (abs -65 V), EN/UVLO = VS (allowed range VS to 65 + VS), OV at 0 V (inside VS to 65 + VS), GATE tied to SRC internally (p.12). Q301 body diode pulls SRC to about VS + its drop at leakage current; Q302 blocks BAT_BANK. C301, C302, F301, TP301, R301 see -14.6 V: no polarised part. D301 is behind the block, so not forward biased. Nothing on BAT_BANK or VBAT_SYS goes negative. Residual points: F-12 (Q302 margin if the bus is at its TVS clamp), F-15 (SRC vs the "VS + 0.3 V" line).

**Reversed PV on J201.** PV_NEG is the positive lead. Q201 gate sits at or below GND (R201 to PV_POS, zener forward to GND), channel off, body diode (GND -> PV_NEG) reverse biased: Q201 holds +Voc, up to the TVS clamp 87.1 V against 100 V. D201 is bidirectional so it does not conduct. D702 is reverse biased. PV_POS is pulled slightly below GND by Q201's leakage current returning through R201 + D202, the Q102/Q101 body diodes, the polymer capacitors and the VAC pin itself: see F-5.

**Reversed pack on a port (port off).** P1_PORT = -14.6 V. Q402 body diode pulls P1_SRC to about -13.9 V: allowed -(70 - VS) = -55.4 V (p.4). GATE follows SRC, both FETs off. Q401 holds 28.5 V. D401 is bidirectional, 15 V stand-off: not conducting. Divider puts -34 µA into U464 +IN (10 mA limit, p.4). No IC pin outside absolute maximum.

**Port shorted while on.** Current rises in the shunt, U402 output crosses VTH_HI, U403 pulls CLR_N low, U404 Q low / Q-bar high, U401 OV high: gate off within 1 µs max (p.6). VS is the drain of Q401, so SRC stays within I x RDS of VS while on: the gate-source zener the datasheet asks for on p.18 (single-FET case, SRC = VOUT) is not needed here. After turn-off the port node goes negative to the TVS clamp (about -24.5 V), SRC follows: inside -44 V (VS at 26 V). The voltage on Q401 and the trip delay are the weak points: F-4, F-8.

---

## Findings

### CRITICAL

**F-1. The reverse-battery block locks out a pack whose BMS has cut off: the charger can never reach it again.**
- Evidence: `B03_hub.yaml` line 51 (`BATA_F: [F301.2, Q301.D, U301.5, U301.1, ...]`): U301 takes both its supply (pin 5 VS) and its enable (pin 1) from the pack side. Lines 52, 55: Q301 and Q302 common source, drains outward.
- Datasheet: lm74502 p.11, gate driver needs "The VS voltage must be greater than VS POR rising threshold" (3.9 V, p.5); p.12 "If the above conditions are not achieved, then the GATE pin is internally connected to the SRC pin, assuring that the external MOSFET is disabled."
- Circuit: with the FETs off, charge current BAT_BANK -> pack must pass Q302 from drain to source, against its body diode. Blocked. So when the pack terminal is at 0 V, U301 has no supply, the FETs stay off, and the charger output (on VBAT_SYS / BAT_BANK) cannot raise the pack terminal to wake the BMS.
- The project's own assumption is that this state exists: `calcs/port_switch.md` line 228 "A pack in BMS cut-off reads 0 V". SPEC 1.1 gives the cut-off as 9.2 V.
- The board will take the pack there by itself: the always-on rail only switches off at 7.01 V at the OR node (`B07_always_on.yaml` line 26), which is below the 9.2 V BMS cut-off, so the always-on load keeps draining until the BMS opens.
- Against SPEC 1.2: B3 "Charger output lands on the battery side of the load disconnect so it can ALWAYS charge"; B7 "sunlight alone can wake the MCU after a dead battery". The MCU does wake, the charger runs, and the energy cannot get into pack A. D-013 does not discuss this case.
- Should be: U301 must be able to turn on from the bus side as well (for example VS and EN fed from a diode-OR of pack and bus, still blocking a reversed pack), or another defined wake path for a 0 V pack.
- Not verified: the real BMS terminal behaviour in cut-off (no pack datasheet in the repo). If the BMS holds more than 3.9 V at about 0.4 mA on its terminals while cut off, this does not bite.

### HIGH

**F-2. PV surge clamp 87.1 V is above the BQ25756 absolute maximum 85 V on five pins.**
- Evidence: `_shared.yaml` `PV_POS: v: 87.1`; `B01_charger.yaml` line 177 (U101.32, U101.33 on PV_POS), lines 182, 183 (CHG_ACP, CHG_ACN `v: 87.1`), line 193 (`CHG_SW1 ... v: 87.1 ... note: "abs max 85 V"`). `B02_pv_input.yaml` line 8: 5.0SMDJ54CA.
- Datasheet: bq25756 p.6 "VAC, ACUV, ACOV, ACP, ACN, SRP, SRN, FB, FBG  -0.3  85 V" and "SW1, SW2  -2  85 V"; recommended VAC maximum 70 V (p.7). 5.0smdj_brightking p.3: 5.0SMDJ54CA clamp 87.1 V at 57.5 A.
- SPEC 1.2 B2: "clamp voltage <= BQ25756 VAC abs max. Show the calculation". The calculation (`calcs/pv_input.md` lines 22 to 35) shows it is not met and asks for acceptance (85 V reached at 52 A at 25 C, 41 A with the TVS at 85 C). The intent file carries the over-limit value as a normal net voltage.
- Should be: clamp at or under 85 V at the surge level the board is specified for, or a defined external arrester plus a stated surge level. No surge level is defined anywhere (pv_input.md line 82), so this cannot be shown safe.

**F-3. The charger is enabled with the MCU absent.**
- Evidence: `B01_charger.yaml` lines 77 to 80 and 262: R122 (CE-bar to GND) is the fitted strap, R121 (to +3V3_AON) is DNP.
- Datasheet: bq25756 p.3 "Battery charging is enabled when EN_CHG bit is 1 and CE pin is LOW"; EN_CHG resets to 1 (p.44); p.37 "After power-on-reset, the device starts in default mode".
- Rule audited against: every enable OFF with all GPIO floating, except the always-on regulator and the reverse-battery block. The charger is the one exception found. The file says Gate 1 decides; as drawn it fails the rule.
- Should be: R121 fitted and R122 DNP if the rule stands. (Note the opposite risk: with CE-bar pulled high a hung or blank MCU means no charging at all. That is a decision for the owner, but the file must not present ON as the default silently.)

### MEDIUM

**F-4. The port short-circuit trip time rests on a typical-only amplifier figure.**
- Evidence: `B04_ports.yaml` lines 27, 137 (INA186A2 output straight to the window comparator).
- Datasheet: ina186 p.5: bandwidth 37 kHz (A2), slew rate 0.3 V/µs typical at VS = 5 V, settling 30 µs. No minimum is given, and none at 3.3 V.
- `calcs/port_switch.md` lines 138 to 145 use 1.5 to 4.7 µs to trip and reach 126 to 199 A and 98 to 107 % of a 40 V FET. Peak current scales directly with this delay. If the amplifier is at its small-signal speed (time constant about 4.3 µs) instead of slewing, the delay and the peak roughly double.
- Should be: either a comparator directly on the shunt for the fast trip, or the FET and TVS sized for the slow case. The port FET is still `TBD` (lines 16, 18).

**F-5. PV_POS can go below GND; VAC, ACP and ACN are rated -0.3 V.**
- Evidence: `B02_pv_input.yaml` line 8 (bidirectional TVS), lines 10 to 13 (Q201 gate from PV_POS, about 0.45 ms gate time constant from 5 nF class gate and 100k); `B01_charger.yaml` line 177.
- Datasheet: bq25756 p.6, minimum -0.3 V on VAC, ACP, ACN.
- Case a, negative-going surge on the PV pair while Q201 is on: the bidirectional TVS does nothing until about -60 V, so once the input capacitors are discharged the current flows GND -> Q102 body diode -> Q101 body diode -> R101 -> PV_POS, and the VAC pins sit about two diode drops below GND until the gate has bled off.
- Case b, reversed string, steady state: PV_POS rests below GND at Q201's leakage current (up to 100 µA at 125 C at 100 V, bsc070n10ls5 p.4) through the same paths, including the VAC pins.
- Should be: a clamp from GND to PV_POS sized for case a (a Schottky across the charger input, cathode to PV_POS, is the usual answer and is harmless with a reversed string because Q201 blocks), or a stated argument why not. I could not quantify case a: no surge definition exists.

**F-6. Default charge behaviour above about 32 C, and a single open or short on the NTC lead stops charging.**
- Evidence: `B01_charger.yaml` lines 73, 74, 250 (R119 9.09k, R120 226k, NTC on J101).
- Datasheet: bq25756 p.10 T3 falling threshold 44.75 % of REGN; p.46 JEITA_VSET reset value 10b = 97.6 % x VFB_REG, EN_JEITA reset value 1; p.37 registers return to default on watchdog expiry.
- With these two resistors and a 10k B3380 NTC, 44.75 % is about 32 C. Whenever the MCU has not just written the register (blank MCU, hung MCU, after any watchdog reset) the charge voltage drops to 13.17 V in normal tropical afternoon temperatures. `calcs/charger_bq25756.md` line 117 knows this; the intent has no hardware answer.
- NTC lead open: TS = 226 / 235.1 = 96 % of REGN, above the cold threshold (73.25 %): charge suspended. NTC lead shorted: 0 %, hot: suspended. One connector on a taped-on lead (RISKS R-010) can end charging for the deployment.
- Should be: owner decision recorded; at least a firmware-independent statement of what happens.

**F-7. CLR-bar of both latches rises slower than the flip-flop allows.**
- Evidence: `B04_ports.yaml` lines 37, 83, 140, 168: CLR_N is an open-drain wire-OR with a 10k pull-up.
- Datasheet: sn74lvc1g74 p.6 "Input transition rise or fall rate, VCC = 3.3 V: 10 ns/V" maximum. 10k with about 20 to 25 pF gives about 80 ns/V.
- Known to the designer (port_switch.md concern 10, "accepted"). It is still a recommended-operating-condition violation on the pin that holds the port safe state. Should be: a lower pull-up (1k costs 3.3 mA only while tripped) or a Schmitt buffer.

**F-8. Parts whose rating decides survival have no datasheet behind them.**
- Evidence: `ds: MISSING` on D101, D102 (bootstrap diodes, block the PV voltage: `B01_charger.yaml` lines 31 to 33, "100 V rating MUST be confirmed"), Q105, Q106, D103, D104, R101, R102; D201, D202, F201, J201 (`B02`); F301, J301, R501 (`B03`); Q401, Q402, Q431, Q432 as `TBD: 60 V N-FET`, J401, J431 (`B04`); D701, D702, D703, L701, R701, C704 (`B07`).
- I could not audit the orientation-to-pin mapping or the ratings of any of these. For D201, D701 to D703 and L701 the PDFs are in `refs/` and the values quoted in the files match them where I checked (5.0SMDJ54CA 87.1 V; SMDJ15CA 24.4 V; SMDJ16A 26.0 V; PMEG10010ELR 100 V).

### LOW

**F-9. Capacitors rated 25 V on nets declared at 26.0 V.** `B01_charger.yaml` lines 138 to 145 (C122 to C125 25 V X7R, C127, C128 25 V polymer) on CHG_OUT (`v: 26.0`, line 225) and VBAT_SYS (26.0 V in `_shared.yaml`). Transient only (battery TVS clamp), but the file's own numbers exceed the rating.

**F-10. LM5163 ripple network has no tolerance margin at the nominal point.** 20.1 mV against the 20 mV recommendation (lm5163 p.10, p.19) with 1 % RA and an untoleranced CA; 16.9 mV at 8.6 V against the 12 mV minimum is fine. `B07_always_on.yaml` line 48 already carries the 60.4k fallback.

**F-11. Declared voltages on the FB nets are wrong.** `B01_charger.yaml` lines 233 to 235: CHG_FB, CHG_FBG, CHG_FB_SW `v: 1.6`. Datasheet p.4: FBG "is high-impedance" when the input is outside the ACUV/ACOV window. Then FB and FBG float up to the battery voltage through R110 (pins rated 85 V, so no damage), and Q105's drain sees it. With CHG_VABS high and no PV, FB sits at about 9.9 V and the leg draws about 18 µA from the battery through 249k + 523k. Net voltages should say 14.6 V (26 V clamp).

**F-12. Reversed pack with the bus at its TVS clamp puts 40.6 V on a 40 V FET.** `B03_hub.yaml` line 15 (Q302 SQJA36EP, 40 V, sqja36ep p.1) between BAT_BANK (26.0 V clamp) and SRC (about -14.3 V). Needs both faults at once.

**F-13. The force-on jumper does not force.** `B03_hub.yaml` lines 40, 41, 69, 70: JP601 feeds LOAD_EN through 1k. A GPIO driving low wins (3.3 mA). It only works when the MCU pin is high-impedance. Fine for a blank MCU; say so in the role text.

**F-14. Port capacitors carry no voltage rating.** `B04_ports.yaml` lines 22, 23, 68, 69 (C401, C402, C431, C432 on a 26 V net, VCAP 13.9 V above it), and lines 30 to 36 generally. The B03 twins say 50 V. The status line admits it.

**F-15. Could not confirm the SRC limit with a reversed pack.** lm74502 p.4: "SRC to GND, V(VS) <= 0 V: max V(VS) + 0.3". With a reversed pack SRC sits one Q301 body-diode drop above VS at whatever leakage flows. This is TI's own Figure 9-1 circuit and Figure 9-2 shows it at -12 V, so it is very likely fine; the datasheet gives no current to check it with.

**F-16. Charge voltage is regulated at VBAT_SYS, not at the pack.** `B01_charger.yaml` line 228 (R110.1 on VBAT_SYS). Between that node and pack A sit R501, Q302, Q301, F301 and the harness. Only matters during constant current; noted so the 14.2 V / 13.5 V set points are not read as pack-terminal values.

---

## What I could not check, and why

- **Pack behaviour** (BMS cut-off terminal voltage, separate charge/discharge ports, RISKS R-008): no pack datasheet in the repo. F-1 depends on it.
- **Every part marked `ds: MISSING` or `TBD`** (list in F-8): connectors and fuses have no pin numbering to audit; the port FETs are not chosen; bootstrap diode and 2N7002 ratings are unconfirmed.
- **Surge behaviour** (F-2, F-5): no surge level is defined for the board, so only the TVS's rated point could be compared.
- **Timing claims** in `calcs/port_switch.md` (trip delay, peak currents, power-up ramp): arithmetic not re-run; only the datasheet figures they rest on were checked.
- **LCSC numbers, stock and exact orderable suffixes**: no network lookups done.
- **`state/datasheets/*.md` summaries**: not compared line by line. Where I crossed them (lm74502.md ratings table, bq25756 pin rows quoted in comments) they agreed with the datasheet. No disagreement found, but this was not a full check.
- **Layout-dependent items** (Kelvin taps drawn as the same net as the power node, single GND net, RON and FB stray capacitance): not visible in a netlist.
- **Pinout figures**: read from the pin tables (reliable in text). Only the BQ25756 application figure and the LM74502 ratings table and Figure 9-1 were rendered and read as images.
