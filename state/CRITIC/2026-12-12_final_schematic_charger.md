NOT FIT to order as the fab pack stands: 1 BLOCKER, 1 MAJOR, 7 MINOR. The schematic of sheets 03 to 10 itself is electrically sound (no pin, polarity or programming error found); the BLOCKER and the MAJOR are both in `out/fab/BOM_JLC.csv` / `CPL_JLC.csv`, which leave out fitted parts.

# Final pre-order audit, schematic / electrical, sheets 03 to 10 (PV input, BQ25756 charger, TS gates, charge OVP)

Date: 12 Dec 2026. Auditor: independent, read-only. Inputs: `out/audit/netlist.xml` (as `netlist.json`), `refs/datasheets/*.pdf`, `state/intent_netlist.yaml`, `state/SPEC.md`, `state/calcs/`, `out/fab/BOM_JLC.csv`, `out/fab/CPL_JLC.csv`, `out/fab/bom_raw.csv`, `scripts/jlc_bom_cpl.py`, `scripts/fab_pack_cli.sh`, `out/ORDER_NOTES.md`, `out/BRINGUP.md`. No DRC, no KiCad write, no design file touched.

## 1. Findings

### B-1 (BLOCKER) The JLC BOM and CPL drop 16 fitted parts (12 on these sheets); as delivered the charger cannot charge

- **Refs on sheets 03 to 10:** JP102 (0R, CE link), JP101 (1 mohm charger output link), C108, C109, C110, C111, C156, C157, C158, C159 (the eight 2.2 uF 100 V input ceramics on CHG_VIN), D107 (CHG_BUS clamp), R138 (ILIM RC).
- **Same fault on other sheets (seen while checking, not my domain):** C1209 (sheet 17), JP1002 (sheet 16, 1 mohm link in the Pi 5 V path), JP1201 (sheet 17, 1 mohm link). JP1001 (2-pin header, sheet 16) is also dropped and is not in the hand-fit table.
- **Evidence.**
  - Schematic: none of these has the DNP flag (`netlist.json` props; board footprints `dnp = false`). Intent agrees: JP101 "FITTED by default (REL-006)", D107 role "CHG_BUS negative clamp". `out/BRINGUP.md` line 87 says "with JP101 fitted", line 121 "JP1002 as assembled (fitted)".
  - `grep -n -E "C108|C156|D107|JP101|JP102|R138" out/fab/BOM_JLC.csv out/fab/CPL_JLC.csv` returns nothing. `out/fab/pos.csv` has all of them (lines 9, 54, 127, 179, 180, 256), so the footprints are on the board.
  - Cause 1, `scripts/fab_pack_cli.sh` line 13: `--group-by 'Value,Footprint,LCSC'` puts fitted and DNP parts of the same value in one row, and the row's DNP column reads "DNP". `out/fab/bom_raw.csv` line 3: `"C108,C109,C110,C111,C136,C156,C157,C158,C159,C1209", ... ,"DNP"` (only C136 is DNP); line 35: `"D103,D104,D107", ... ,"DNP"` (D107 is fitted); line 97: `"R137,R138", ... ,"DNP"` (R138 is fitted). `scripts/jlc_bom_cpl.py` line 13 then skips the whole row.
  - Cause 2, `scripts/jlc_bom_cpl.py` line 7: `handfit = lambda ref: ref.startswith(("J", "TP", "NT"))`. "J" also matches every JP reference, so JP101, JP102, JP1002, JP1201 and JP1001 are treated as hand-fit connectors. `out/ORDER_NOTES.md` (lines 23 to 26, 41 to 48) does not list any of them as hand work.
  - Count check: 449 schematic parts, 20 DNP, 58 test pads, 8 net ties, 10 named hand-fit parts (F301, F321, F401, F431, J201, J301, J321, J401, J431, J1001) leave 353 parts to assemble. The BOM and CPL have 329. The 24 missing are the 16 above plus the 8 connectors of M-1.
  - The script's own check (`BOM refs = CPL refs`, "every line has an LCSC number") passes with these parts missing. I re-ran `jlc_bom_cpl.py` on copies of `bom_raw.csv` / `pos.csv` in the scratch folder: byte-identical to the stored BOM and CPL, so the stored files are this script's output.
- **What fails in practice.**
  - JP102 missing: CE pin (U101.7) is left on R142 1.00 M / R159 280 k from VBAT_SYS = 0.219 x VBAT_SYS = 3.19 V at 14.6 V, 2.01 V at 9.2 V, above VIH 1.3 V (bq25756.pdf p.13). CE high = charge disabled; REGN stays off (p.21), so the TS gates and the charger I2C pull-ups are dead as well. The charger never starts.
  - JP101 missing: CHG_BAT is not connected to CHG_LINK / U105. Even with CE low the charger output reaches no pack.
  - C108 to C111, C156 to C159 missing: the buck half-bridge (Q101 / Q102) has no input ceramic except C112 100 nF. TI: "Ceramic capacitors must be placed close to the switching half-bridge" (bq25756.pdf p.61). The four polymers C104 to C107 (40 mohm, 2.35 A ripple each, oscon_sxv_100sxv15m.pdf) carry the 250 kHz ripple, but the edge current loop closes through their lead inductance: overshoot on SW1 / CHG_VIN at up to 52 V input and 7.3 A, against 85 V on the SW1 pin (p.6) and 100 V FETs. Hand-fitting eight 1210 parts on 2 oz pours is slow and risky.
  - D107 missing: the clamp the design relies on for CHG_BUS going negative (`state/calcs/u105_out_negative.md`; U105 OUT abs min -0.3 V, lm7480-q1.pdf p.4) is not there.
  - R138 missing: C135 floats, no RC on ILIM_HIZ at RILIM 7.15 k (TI checklist: RC recommended above 5 k; `state/CRITIC/2026-12-10_ti_checklist_bq25756.md` row 5 was passed on the schematic).
  - JP1002 / JP1201 missing (other sheets): the Pi 5 V path and the Starlink path are open. Reported for the owner of those sheets.
- **Suggested fix (before ordering, about ten minutes).** In `fab_pack_cli.sh` add `${DNP}` to `--group-by` (or export ungrouped), and in `jlc_bom_cpl.py` replace the "J" prefix test by an explicit hand-fit list (or `re.match(r"J\d", ref)`). Regenerate. Then gate the pack on this test: every schematic reference without DNP, that is not TP*, NT* or in the named hand-fit list, must be in BOM and CPL; expected 353 with the M-1 connectors assembled, 345 if they stay hand-fit. Check the placement preview for C108 to C111, C156 to C159, D107, JP101, JP102, JP1002, JP1201, R138, C1209.

### M-1 (MAJOR) SMT signal connectors are neither assembled nor on the hand-fit buy list; J101 / J102 are needed before an A pack can charge

- **Refs:** J101, J102 (sheets 08, 09: JST BM02B-GHS-TBT, LCSC C161690). Same on other sheets: J402, J432 (C161690), J1401 (C189891), J1402 (C5305068), J1701 (C189892), J1201 (JST VH, C158007).
- **Evidence:** all have an LCSC number in the schematic and a row in `out/fab/pos.csv` (J101 line 165, J102 line 166); none is in `BOM_JLC.csv` / `CPL_JLC.csv` (the "J" prefix rule of B-1). The hand-fit table in `out/ORDER_NOTES.md` lines 43 to 48 names only J201, J301, J321, J401, J431, J1001 and the fuse holders; line 25 says "(and the other J headers): hand-fit" with no part number, quantity or source.
- **What fails in practice:** with J101 / J102 unfitted the NTC input reads open: CHG_TS1 / CHG_TS2 = 96 % of REGN, above the 72.9 % cold reference, so A1_CHG_EN / A2_CHG_EN stay low and both A-pack charge paths stay off. The parts are 1.25 mm pitch SMT with two mounting tabs: seven per board to solder by hand, and nobody has been told to buy them.
- **Suggested fix:** put the SMT GH connectors (and J1201 if JLC stocks it) on the JLC BOM / CPL with the B-1 fix, or add them to the hand-fit table with part number, quantity and source.

### N-1 (MINOR) ICHG and ILIM_HIZ run above 5 k with no RC; the ICHG spare footprints are not on the pin node

- **Refs:** U101.9 CHG_ICHG, R181 6.81 k, R114 15.8 k, R137 / C134 (DNP, on CHG_ICHG_N behind R181); U101.10, R117 7.15 k, R138 / C135 (R138 not assembled, B-1).
- **Evidence:** RICHG at the pin is 22.61 k / 8.45 k / 6.81 k in the three states. KICHG is specified only at 10 k, 5 k and 3.33 k (bq25756.pdf p.8). TI's checklist recommends 1.8 k + 100 nF at the pin when the resistor is above 5 k (quoted in `state/CRITIC/2026-12-10_ti_checklist_bq25756.md` rows 5, 24; EVM R201 / C201, R200 / C202). Owner decision D-073 removed the ICHG RC.
- **Risk the decision creates:** the no-firmware state (22.61 k, 2.2 A) is the state at every dawn before the Pi writes anything, and it is the one furthest outside TI's tested range. If the current loop hunts there, the only pads for an RC are behind R181, which is a different network from TI's. Not confirmed as a fault: UNVERIFIED until the bench.
- **Settles it:** bench at 22.6 k first (scope CHG_ICHG at TP118 and the charge current). Keep 1.8 k / 100 nF parts at hand; an RC can be tacked from TP118 to GND.

### N-2 (MINOR) ACOV has 0.7 V of margin over the design cold Voc, and the panel figures are still assumed

- **Refs:** R107 1 M, R108 130 k, R109 26.1 k (0.1 %), U101.34 / .35.
- **Calculation (bq25756.pdf p.20 eq. 1, 2; p.8):** ACOV rising 52.34 V min / 53.15 V typ / 53.52 V max (with 0.1 % parts), release 50.94 V typ. ACUV falling 8.11 to 8.19 V, release 8.52 V. Design cold Voc 51.64 V at -10 C from a 46.0 V string at 25 C and -0.35 %/C, both ASSUMED (`state/calcs/pv_cold_voc.md`).
- **What happens:** the charger only sees Voc when it is idle (dawn, or after charge done). A string with Voc above 52.3 V keeps it in VAC_OVP until the cells warm. A common 100 W panel has Voc 24.3 V: two in series reach 52.3 V at about 3 C. At the tropical site this cannot happen (49.8 V at 18 C); at a winter burn-in it can, and it clears itself once the panels warm in the sun.
- **Settles it:** check the real panel label against Voc(25 C) <= 46.0 V before buying panels. No change to the board.

### N-3 (MINOR) Clamp leakage on the NTC nodes is not on file at the working voltage

- **Refs:** D105 / D108 (BZT52C5V1, LCSC C19077401, maker listed as hongjiacheng), D106 / D109 (BAT54HT1G) on CHG_TS1 / CHG_TS2.
- **Evidence:** at the cold trip the node sits at 3.65 V (72.9 % of 5 V) with about 6.6 k source resistance. The stack in `state/calcs/a_pack_temp_gate.md` section 3 allows 4 uA total (-0.78 C) and ends at +0.12 C; the same file says zener leakage at 3.5 to 3.8 V is "NOT ON FILE". A 5.1 V zener has a soft knee; each extra 1 uA moves the cold trip about 0.18 C lower (my slope: 0.745 % of REGN per C).
- **What fails:** the cold cut-off can sit a little below 0 C. The error is on the unsafe side only for cold.
- **Settles it:** bench: measure CHG_TS1 with a 24.9 k resistor in J101 against the calculated 3.64 V at REGN 5.00 V (72.7 % of REGN); more than 25 mV low means the clamps leak more than the budget.

### N-4 (MINOR) No-firmware running: no MPPT, input held at 8.96 V in weak light, termination below the specified range

- **Evidence:** EN_MPPT resets to 0 (bq25756.pdf p.45); the hardware input-voltage floor is VACUV_DPM x divider = 8.96 V (p.10, p.29). A 36 V Vmp string held at 9 V gives about a quarter of its power when the panel cannot supply the demand (weak light). ITERM = 10 % of the ICHG pin = 0.22 A in the 22.6 k state, under the 0.25 A bottom of the range (p.9); EN_PFM resets to 1 although TI advises PFM off with termination under 2 A (p.22). REGN, and with it the charger I2C pull-ups (R174 / R175) and U106 VCCA, is up only while VAC is valid and charge is enabled (p.21): the Pi cannot reach 0x6B at night, and every dawn is a power-on reset.
- **What fails:** nothing is damaged. With the Pi down the bank still charges at 2.2 A in good sun. Firmware must treat a NACK from 0x6B as normal at night and rewrite the charger registers after every dawn.
- **Settles it:** firmware note; bench check of end-of-charge with no host.

### N-5 (MINOR) R182 10 ohm in series with the VAC pins is not in TI's circuit

- **Refs:** R182, U101.32 / .33, C113, D110.
- **Evidence:** TI Fig 7-1 (bq25756.pdf p.59) and the EVM (`state/datasheets/bq25756evm.md` lines 63, 64) tie VAC straight to the input. Pin 33 "is the input bias to power the IC" (p.5), so the REGN and gate-drive current (about 15 to 25 mA here) flows in R182: 0.15 to 0.25 V drop, which also shifts the ACUV / ACOV trip by the same amount at the connector. Harmless at these levels.
- **Settles it:** bench: REGN stays 4.8 to 5.2 V at full charge current at the lowest PV voltage.

### N-6 (MINOR) TVS clamp at rated current is above the BQ25756 pin rating (recorded exception)

- **Refs:** D201, D204, D206 (5.0SMDJ54CA / 54A), U101 VAC / ACP / ACN.
- **Evidence:** VC 87.1 V at 57.5 A (5.0smdj_brightking.pdf p.3) against 85 V abs max (bq25756.pdf p.6); stand-off 54 V is 1.05 x cold Voc against SPEC B2's 1.1. Recorded in `state/DECISIONS.md` (lines 90, 467, 524, 557). Surge margins are out of scope for this audit; listed because checklist item S-40 asks for it.

### N-7 (MINOR) Absorb to hold switch trips BAT_OVP by design

- **Refs:** Q105, R112, U101.12.
- **Calculation:** 14.207 V / 13.476 V = 105.4 % of the new target, against VBAT_OV 102.5 to 105.5 % (bq25756.pdf p.11). When the Pi drops CHG_VABS the converter stops and the 16 mA SRP load discharges CHG_BAT; Q108 keeps the packs off that node, so it recovers in a few ms. Firmware will see a BATOVP flag each time. No change needed.

## 2. What I verified and found correct

### 2.1 U101 BQ25756RRVR, every pin (bq25756.pdf Table 4-1, p.3 to p.5)

| Pin | Datasheet name | Net | Check |
|---|---|---|---|
| 1 | SCL | CHG_SCL | R174 10 k to REGN, U106.2 |
| 2 | SDA | CHG_SDA | R175 10 k to REGN, U106.3 |
| 3 | INT | open | open drain, unused: allowed |
| 4 | STAT1 | open | open drain, unused |
| 5 | STAT2 | open | open drain, unused |
| 6 | PG | open | open drain, unused |
| 7 | CE | CHG_CE_PIN | R122 4.7 k to GND through JP102; "must be pulled HIGH or LOW" met |
| 8 | TS | CHG_TS | R171 10 k / R172 12.7 k from REGN: 55.95 % |
| 9 | ICHG | CHG_ICHG | R181 then R114 and the switched legs |
| 10 | ILIM_HIZ | CHG_ILIM | R117 7.15 k; R138 + C135 |
| 11 | FBG | CHG_FBG | bottom of R111 |
| 12 | FB | CHG_FB | R110 / R111 / R112 |
| 13 | SRN | CHG_SRN | R106 10R from CHG_BAT |
| 14 | SRP | CHG_SRP | R105 10R from CHG_OUT |
| 15, 16 | NC | open | "leave floating, do not tie to PGND" met |
| 17 | PGND | GND | |
| 18 | SW2 | CHG_SW2 | L101.2, Q103 D, Q104 S, C119 |
| 19 | HIDRV2 | CHG_HIDRV2 | R134 to Q104 G |
| 20 | BTST2 | CHG_BTST2 | R130 to C119 / D102 K |
| 21 | LODRV2 | CHG_LODRV2 | R133 to Q103 G |
| 22 | PGND | GND | |
| 23 | DRV_SUP | CHG_DRV_SUP | C121 4.7 uF, R127 10R from REGN |
| 24 | REGN | CHG_REGN | C120 4.7 uF |
| 25 | LODRV1 | CHG_LODRV1 | R132 to Q102 G |
| 26 | BTST1 | CHG_BTST1 | R129 to C118 / D101 K |
| 27 | HIDRV1 | CHG_HIDRV1 | R131 to Q101 G |
| 28 | SW1 | CHG_SW1 | L101.1, Q101 S, Q102 D, C118 |
| 29 | ACN | CHG_ACN | R104 10R from CHG_VIN |
| 30 | ACP | CHG_ACP | R103 10R from PV_POS |
| 31 | NC | open | floating as required |
| 32, 33 | VAC | CHG_VACP | tied together, C113 1 uF + C114, top of the ACUV divider |
| 34 | ACUV | CHG_ACUV | R107 / R108 node |
| 35 | ACOV | CHG_ACOV | R108 / R109 node |
| 36 | FSW_SYNC | CHG_FSW | R118 133 k |
| 37 | thermal pad | GND | |

### 2.2 Programming network, recomputed (script in the scratch folder, values from the BOM)

| Function | Parts | Datasheet | Result |
|---|---|---|---|
| Input current limit | R117 7.15 k, R101 2 mohm | p.9, p.29: KILIM 48 / 50 / 52 | 6.71 / 6.99 / 7.27 A |
| Charge current, no line high | R181 + R114 = 22.61 k | p.8, p.24 | 2.12 / 2.21 / 2.30 A; precharge 0.44 A |
| Charge current, A pair (A1_CHG_EN and A2_CHG_EN and ICHG_A_EN) | R181 + (R114 par. R179) = 8.45 k | same | 5.68 / 5.92 / 6.15 A |
| Charge current, P1_CHG_EN or P2_CHG_EN high | R181 = 6.81 k | same | 7.04 / 7.34 / 7.63 A |
| Hold voltage (Q105 off, default) | R110 249 k, R111 32.0 k, RFBG 33 ohm | p.60 eq. 10 | 13.476 V (13.35 to 13.60 V with VFB 0.7 %, 0.1 % parts) |
| Absorb voltage (Q105 on) | plus R112 523 k | same | 14.207 V (14.07 to 14.34 V) |
| Switching frequency | R118 133 k | p.12; Table 6-2 p.22 | 212 / 250 / 288 kHz. The printed eq. 3 on p.22 does not reproduce Table 6-2 (it gives 160 kHz for 133 k); the table and the p.12 limits are used |
| Input window | R107 / R108 / R109 | p.20, p.8 | ACUV 8.15 V falling, 8.52 V rising; ACOV 53.15 V rising (52.34 min), 50.94 V falling |
| TS pin | R171 / R172 | p.10, p.11 | 55.95 % (55.45 to 56.44 %), inside T3 44.75 % to T2 68.25 %: normal band, full current, full voltage |
| A-pack temperature gates | R119 / R120 / R141 / R152, R146 / R147 / R148, R176 / R168, R167 / R169, U104 (and the A2 copies) | tlv7022.pdf p.4, p.16 | references 72.91 % / 44.65 % of REGN; my nominal trips 2.26 C / 43.05 C (B3380), stored calc 2.17 C / 42.99 C; open lead 96 % = cold = off; shorted lead 19.5 % = hot = off; hysteresis feedback has the right sign on both comparators |
| Charge OVP | R164 124 k, R165 10.0 k, U105 | lm7480-q1.pdf p.5 | trip 16.02 / 16.50 / 16.98 V, release 15.14 V |
| Inductor | L101 10 uH | p.7, p.61 | ripple 3.4 A at 36 V, 4.0 A at 52 V; worst peak about 10.6 A (212 kHz, L -20 %) under Isat 15.5 A |
| CE | R142, R159, R122, JP102 | p.13 | 0.067 V with JP102 (enabled); 2.0 to 3.2 V without (disabled) |

### 2.3 Other items checked and correct
- Power stage: Q101 to Q104 drain / source / gate assignment against the pin functions (p.4, p.5); bootstrap D101 / D102 from DRV_SUP, C118 / C119 to the switch nodes; no gate-source pull-downs on the high-side FETs.
- Sense filters on both shunts: 10R per leg, 100 nF per leg to GND, 470 nF differential (R103 / R104 / C115 / C116 / C117; R105 / R106 / C129 / C130 / C131). R102 is 5 mohm, R101 2 mohm.
- Capacitance as drawn: input 120 uF polymer plus eight 2.2 uF ceramics; output 156 uF polymer plus four 10 uF: above the 80 uF minimum each side (p.7). Bulk is split across each shunt as TI asks (p.61, p.62).
- PV input: Q201 in the negative lead, source on GND, drain on PV_NEG, gate from PV_POS through R201 with D202 12 V clamp and R202 1 M. Normal polarity: body diode conducts, gate enhances (7.7 V at 8.5 V PV, 12 V clamp above 13 V). Reversed string: gate at or below source, body diode reverse-biased, D205 and D201 / D204 below stand-off: no loop closes. D207 and D206 are reverse-biased in normal use.
- Charge OVP (sheet 10): Q108 / Q109 back-to-back, common drain; U105 A / C / VS / CAP / OUT / DGATE / HGATE as TI's common-drain application (lm7480-q1.pdf p.3, p.19); thermal pad floating as the datasheet demands; DGATE / HGATE drive 13 / 14.5 V max against 20 V VGS.
- U106: A side on the charger at REGN, B side (static offset side) on the Pi bus with only plain targets (U465, U501, U502) and the Pi; EN on VCCB. With REGN off the device keeps its drivers off (tca9517a.pdf p.16), so the Pi bus is not loaded at night. I2C address of U101 is 0x6B (bq25756.pdf p.34).
- Polymer capacitor polarity: symbol pin 1 = P on the positive net for C101 to C107, C160, C127, C128, C137, C138; in `libs/copper-lcsc.pretty/CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD.kicad_mod` pad 1 is on the chamfered, "+" marked side.
- Intent against schematic for the 208 parts of these sheets: 467 pin-to-net pairs, net sets per part, DNP flags, LCSC numbers: 0 differences.

## 3. Coverage checklist

### 3.1 Checks

| Check | Result | Evidence |
|---|---|---|
| K-01 U101 all 36 pins + EP against Table 4-1 | PASS | section 2.1 |
| K-02 U101 unused pins handled as required | PASS | INT / STAT1 / STAT2 / PG open drain left open; NC 15 / 16 / 31 floating (p.4, p.5) |
| K-03 I2C address and pull-ups, charger side | PASS | 0x6B (p.34); R174 / R175 10 k to REGN (p.3); live only with REGN up (N-4) |
| K-04 U106 supplies, EN, sides | PASS | tca9517a.pdf p.2, p.4, p.5, p.16 |
| K-05 CE default state, as drawn | PASS | 0.067 V, charging enabled with no firmware |
| K-06 CE default state, as assembled | FAIL | JP102 not in BOM / CPL: CE high, charger off (B-1) |
| K-07 ILIM_HIZ | PASS | 6.99 A typ, 7.15 k inside 0 to 50 k (p.7) |
| K-08 ICHG network, every state of Q110 to Q117 | PASS | 2.21 / 5.92 / 7.34 A; series FET pairs; all gates default low (R429 / R459 / R180 pull-downs, REGN-off = low) |
| K-09 RC on ICHG / ILIM_HIZ per TI checklist | FAIL | ICHG RC DNP (D-073); R138 dropped from the BOM (N-1, B-1) |
| K-10 KICHG accuracy and loop behaviour at 22.6 k | UNVERIFIED | outside the 3.33 to 10 k rows of p.8; bench |
| K-11 VREG / FB divider | PASS | 13.476 V / 14.207 V |
| K-12 Q105 FB switch | PASS | drain sits at VFB 1.5 V, gate default low through R113 2.2 k |
| K-13 FSW_SYNC | PASS | 250 kHz, 133 k inside 40 to 200 k |
| K-14 ACUV / ACOV window against the PV range | PASS | 8.15 V to 53.15 V covers Vmp 36 V and 51.64 V cold Voc; margin 0.7 V worst case (N-2) |
| K-15 TS pin network | PASS | fixed 55.95 %, normal band |
| K-16 TS comparator networks, sheets 08 / 09 | PASS | recomputed, agrees with `a_pack_temp_gate.md` within 0.1 C |
| K-17 NTC part (R25, beta) | UNVERIFIED | no NTC datasheet on file; calc assumes 10 k 1 %, B 3380 to 3435. A B3950 part gives 5.3 C / 40.3 C (narrower, safe side) |
| K-18 Clamp leakage on the TS nodes | UNVERIFIED | N-3 |
| K-19 MPPT pin use | N/A | the BQ25756 has no MPPT pin; MPPT is register REG1A, EN_MPPT default 0 (p.45) |
| K-20 DRV_SUP / REGN / BTST parts | PASS | C120, C121 4.7 uF; R127 10R; D101 / D102 Schottky; C118 / C119 100 nF |
| K-21 Sense resistors and filters | PASS | section 2.3 |
| K-22 Input / output capacitance, as drawn | PASS | section 2.3 |
| K-23 Input ceramics, as assembled | FAIL | C108 to C111, C156 to C159 not in BOM / CPL (B-1) |
| K-24 Inductor value, DCR, saturation | PASS | section 2.2 |
| K-25 Polarity of every diode and TVS (D101 to D112, D201 to D207) | PASS | per-part lines below; pin names from the netlist against each datasheet's pinning table |
| K-26 LEDs | N/A | none on sheets 03 to 10 |
| K-27 Q201 body-diode direction and gate drive | PASS | section 2.3 |
| K-28 Q108 / Q109 back-to-back | PASS | common drain on CHG_OVP_MID |
| K-29 U105 against the TI typical application, OV threshold | PASS | section 2.2, 2.3 |
| K-30 Polymer capacitor polarity | PASS | section 2.3 |
| K-31 Schematic against intent, sheets 03 to 10 | PASS | 0 differences in 467 pin-net pairs |
| K-32 DNP flags against the assembly BOM | FAIL | 12 fitted parts of these sheets dropped as DNP or as "J" (B-1); the 14 DNP parts are correctly absent |
| K-33 Default state with no firmware | PASS | EN_CHG = 1, EN_ICHG_PIN = 1, EN_ILIM_HIZ_PIN = 1, EN_TS = 1 (p.44, p.47); pins set 2.2 A, 13.48 V, 7 A in; notes in N-4 |
| K-34 Start into the empty output rail (trickle current against standing load) | UNVERIFIED | no trickle-current figure in the datasheet tables read (p.8, p.9); bench item already in the intent |
| K-35 Cold Voc against abs max of every input part | PASS | 51.64 V against 85 V (U101 p.6), 70 V recommended (p.7), 100 V (Q201, Q101 to Q104, D110 to D112, D207, C101 to C113), 54 V TVS stand-off, 125 V F201 |
| K-36 TLV7022 gates with REGN off | PASS | outputs pulled to a dead rail: both enables low, A paths off |

### 3.2 Parts (every reference on sheets 03 to 10)

**Sheet 03_pv_input**

| Ref | Part / value | Result | Evidence |
|---|---|---|---|
| D201 | 5.0SMDJ54CA/TR13 | PASS | bidirectional TVS PV_POS-PV_NEG, no polarity; VRWM 54 V > 51.64 V cold Voc (5.0smdj_brightking.pdf p.3) |
| D202 | BZT52C12 | PASS | BZT52C12: K(1)=PV_Q_G, A(2)=GND; clamps Q201 VGS to 11.4-12.7 V (bzt52c_jscj.pdf p.2) |
| D203 | BAS21,215 | PASS | BAS21: A(1)=PV_Q_G, K(3)=PV_Q_D>R203>PV_POS (bas21.pdf p.2); gate discharge path, reverse-biased 40 V at 52 V PV (VR 200 V) |
| D204 | 5.0SMDJ54CA/TR13 | PASS | as D201 |
| D205 | 5.0SMDJ54CA/TR13 | PASS | bidirectional TVS PV_NEG-GND (across Q201), no polarity; blocks +52 V of a reversed string |
| D206 | 5.0SMDJ54A/TR13 | PASS | unidirectional TVS: K(1)=PV_POS, A(2)=GND; reverse-biased at normal polarity |
| D207 | FSV12100V | PASS | FSV12100V: A(1,2)=GND, K(3)=PV_POS (fsv12100v.pdf p.1); reverse-biased in normal use, VR 100 V |
| F201 | 0451010.MRL | PASS | 0451010.MRL 10 A 125 V, 50 A at 125 VDC (littelfuse_451_453.pdf p.1-2); J201.3 > F201 > PV_POS, TVS after the fuse |
| J201 | Molex 39-30-1060 | PASS | Mini-Fit Jr 2x3: pin 1 = PV_NEG, pin 3 = PV_CONN_P, 2/4/5/6 NC (one empty position between + and -). Hand-fit, listed in ORDER_NOTES. Harness polarity mistake is covered by Q201 |
| Q201 | BSC070N10LS5ATMA1 | PASS | BSC070N10LS5: S(1-3)=GND, G(4)=PV_Q_G, D(5-8)=PV_NEG (bsc070n10ls5.pdf p.1). Body diode GND>PV_NEG: conducts in the normal direction, blocks a reversed string. VGS clamp D202 12 V < 20 V (p.3) |
| R201 | CRCW1206100KFKEAHP | PASS | nets match intent (1=PV_POS, 2=PV_Q_G); in BOM; rating: other auditor |
| R202 | 0603WAF1004T5E | PASS | nets match intent (1=PV_Q_G, 2=GND); in BOM; rating: other auditor |
| R203 | 0603WAF470JT5E | PASS | nets match intent (1=PV_Q_D, 2=PV_POS); in BOM; rating: other auditor |
| TP201 | TestPoint | PASS | pad only, net 1=PV_POS; matches intent |
| TP202 | TestPoint | PASS | pad only, net 1=PV_NEG; matches intent |
| TP203 | 2 bare solder pads for wire  | PASS | pad only, net 1=PV_POS, 2=GND; matches intent |

**Sheet 04_charger_input**

| Ref | Part / value | Result | Evidence |
|---|---|---|---|
| C101 | 100SXV15M | PASS | nets match intent (1=PV_POS, 2=GND); in BOM; rating: other auditor |
| C102 | 100SXV15M | PASS | nets match intent (1=PV_POS, 2=GND); in BOM; rating: other auditor |
| C103 | 100SXV15M | PASS | nets match intent (1=PV_POS, 2=GND); in BOM; rating: other auditor |
| C104 | 100SXV15M | PASS | nets match intent (1=CHG_VIN, 2=GND); in BOM; rating: other auditor |
| C105 | 100SXV15M | PASS | nets match intent (1=CHG_VIN, 2=GND); in BOM; rating: other auditor |
| C106 | 100SXV15M | PASS | nets match intent (1=CHG_VIN, 2=GND); in BOM; rating: other auditor |
| C107 | 100SXV15M | PASS | nets match intent (1=CHG_VIN, 2=GND); in BOM; rating: other auditor |
| C113 | GCJ31CR72A105KA01L | PASS | VAC 1 uF 100 V (p.5, p.7) |
| C114 | GCJ188R72A104KA01D | PASS | nets match intent (1=CHG_VACP, 2=GND); in BOM; rating: other auditor |
| C115 | CL10B474KO8NNNC | PASS | ACP-ACN 470 nF differential (p.5) |
| C116 | GCJ188R72A104KA01D | PASS | ACP 100 nF to GND |
| C117 | GCJ188R72A104KA01D | PASS | ACN 100 nF to GND |
| C136 | GCJ32DR72A225KA01L | PASS | DNP in schematic and intent, absent from BOM. Nets 1=CHG_VIN_DAMP, 2=GND |
| C160 | 100SXV15M | PASS | nets match intent (1=PV_POS, 2=GND); in BOM; rating: other auditor |
| D110 | PMEG10010ELRX | PASS | PMEG: K=CHG_VACP (VAC pins), A=GND; negative clamp, VR 100 V |
| D111 | PMEG10010ELRX | PASS | PMEG: K=CHG_ACP, A=GND |
| D112 | PMEG10010ELRX | PASS | PMEG: K=CHG_ACN, A=GND |
| R101 | WSL25122L000FEA | PASS | RAC_SNS 2 mohm between PV_POS and CHG_VIN (bq25756.pdf p.7, p.62) |
| R103 | TNPW060310R0BEEA | PASS | nets match intent (1=PV_POS, 2=CHG_ACP); in BOM; rating: other auditor |
| R104 | TNPW060310R0BEEA | PASS | nets match intent (1=CHG_VIN, 2=CHG_ACN); in BOM; rating: other auditor |
| R107 | TNPW12061M00BEEA | PASS | RAC1 1 M 0.1 % from the VAC pin node (p.5: divider must hang on pin 33) |
| R108 | TNPW0603130KBEEA | PASS | RAC2 130 k 0.1 % |
| R109 | RT0603BRD0726K1L | PASS | RAC3 26.1 k 0.1 %: ACOV 52.34-53.52 V, ACUV 8.11-8.19 V falling, VDPM 8.96 V |
| R139 | 10R 1% 1206 0.75 W | PASS | DNP in schematic and intent, absent from BOM. Nets 1=PV_POS, 2=CHG_VIN_DAMP |
| R182 | TNPW060310R0BEEA | PASS | 10R in series with VAC pins 32/33. Not in TI Fig 7-1 / EVM (VAC direct). Drop about 0.25 V at 25 mA REGN load: harmless. Note N-5 |
| TP101 | TestPoint | PASS | pad only, net 1=CHG_VIN; matches intent |
| U101 | BQ25756RRVR | PASS | BQ25756RRVR: all 36 pins + EP 37 match Table 4-1 (bq25756.pdf p.3-5); see section 3.1 |

**Sheet 05_charger_bridge**

| Ref | Part / value | Result | Evidence |
|---|---|---|---|
| C108 | GCJ32DR72A225KA01L | FAIL | Schematic PASS (CHG_VIN to GND, fitted, 100 V). NOT in BOM_JLC.csv / CPL_JLC.csv (grouped with DNP C136): finding B-1 |
| C109 | GCJ32DR72A225KA01L | FAIL | Schematic PASS (CHG_VIN to GND, fitted, 100 V). NOT in BOM_JLC.csv / CPL_JLC.csv (grouped with DNP C136): finding B-1 |
| C110 | GCJ32DR72A225KA01L | FAIL | Schematic PASS (CHG_VIN to GND, fitted, 100 V). NOT in BOM_JLC.csv / CPL_JLC.csv (grouped with DNP C136): finding B-1 |
| C111 | GCJ32DR72A225KA01L | FAIL | Schematic PASS (CHG_VIN to GND, fitted, 100 V). NOT in BOM_JLC.csv / CPL_JLC.csv (grouped with DNP C136): finding B-1 |
| C112 | GCJ188R72A104KA01D | PASS | nets match intent (1=CHG_VIN, 2=GND); in BOM; rating: other auditor |
| C118 | CC0603KRX7R9BB104 | PASS | BTST1 100 nF, BTST1_C to SW1 |
| C119 | CC0603KRX7R9BB104 | PASS | BTST2 100 nF, BTST2_C to SW2 |
| C120 | CL21B475KAFNNNE | PASS | REGN 4.7 uF (p.4, p.7) |
| C121 | CL21B475KAFNNNE | PASS | DRV_SUP 4.7 uF (p.4, p.7) |
| C132 | 33 pF 100 V C0G 0603, placeh | PASS | DNP in schematic and intent, absent from BOM. Nets 1=CHG_SNB1, 2=GND |
| C133 | 33 pF 100 V C0G 0603, placeh | PASS | DNP in schematic and intent, absent from BOM. Nets 1=CHG_SNB2, 2=GND |
| C156 | GCJ32DR72A225KA01L | FAIL | Schematic PASS (CHG_VIN to GND, fitted, 100 V). NOT in BOM_JLC.csv / CPL_JLC.csv (grouped with DNP C136): finding B-1 |
| C157 | GCJ32DR72A225KA01L | FAIL | Schematic PASS (CHG_VIN to GND, fitted, 100 V). NOT in BOM_JLC.csv / CPL_JLC.csv (grouped with DNP C136): finding B-1 |
| C158 | GCJ32DR72A225KA01L | FAIL | Schematic PASS (CHG_VIN to GND, fitted, 100 V). NOT in BOM_JLC.csv / CPL_JLC.csv (grouped with DNP C136): finding B-1 |
| C159 | GCJ32DR72A225KA01L | FAIL | Schematic PASS (CHG_VIN to GND, fitted, 100 V). NOT in BOM_JLC.csv / CPL_JLC.csv (grouped with DNP C136): finding B-1 |
| D101 | PMEG10010ELRX | PASS | PMEG10010ELR bootstrap: K(1)=BTST1_C, A(2)=BST_A<-DRV_SUP via R128 (pmeg10010elr.pdf p.2) |
| D102 | PMEG10010ELRX | PASS | bootstrap: K(1)=BTST2_C, A(2)=BST_A |
| D103 | FSV12100V | PASS | DNP. A=GND, K=SW1 (parallel to Q102 body diode); not in BOM, correct |
| D104 | FSV12100V | PASS | DNP. A=SW2, K=CHG_OUT (parallel to Q104 body diode); not in BOM, correct |
| L101 | SRP1265A-100M | PASS | SRP1265A-100M between SW1 and SW2; 10 uH in 2.2-15 uH, DCR 13.2/16.5 mohm in 1.75-60 mohm, L/DCR 0.61-0.76 uH/mohm in 0.05-1.26 (bq25756.pdf p.7, p.61; srp1265a.pdf p.1); peak 10.6 A worst < Isat 15.5 A |
| Q101 | BSC070N10LS5ATMA1 | PASS | buck HS: D=CHG_VIN, S=SW1, G<-HIDRV1 via R131 (bq25756.pdf p.4-5; bsc p.1) |
| Q102 | BSC070N10LS5ATMA1 | PASS | buck LS: D=SW1, S=GND, G<-LODRV1 via R132 |
| Q103 | BSC070N10LS5ATMA1 | PASS | boost LS: D=SW2, S=GND, G<-LODRV2 via R133 |
| Q104 | BSC070N10LS5ATMA1 | PASS | boost HS: D=CHG_OUT, S=SW2, G<-HIDRV2 via R134; body diode SW2>CHG_OUT blocks battery back-feed |
| R127 | 0603WAF100JT5E | PASS | 10R REGN > DRV_SUP as Fig 7-1 (p.59) |
| R128 | 0805W8F0000T5E | PASS | nets match intent (1=CHG_DRV_SUP, 2=CHG_BST_A); in BOM; rating: other auditor |
| R129 | 0603WAF0000T5E | PASS | nets match intent (1=CHG_BTST1, 2=CHG_BTST1_C); in BOM; rating: other auditor |
| R130 | 0603WAF0000T5E | PASS | nets match intent (1=CHG_BTST2, 2=CHG_BTST2_C); in BOM; rating: other auditor |
| R131 | 0603WAF0000T5E | PASS | nets match intent (1=CHG_HIDRV1, 2=CHG_Q101_G); in BOM; rating: other auditor |
| R132 | 0603WAF0000T5E | PASS | nets match intent (1=CHG_LODRV1, 2=CHG_Q102_G); in BOM; rating: other auditor |
| R133 | 0603WAF0000T5E | PASS | nets match intent (1=CHG_LODRV2, 2=CHG_Q103_G); in BOM; rating: other auditor |
| R134 | 0603WAF0000T5E | PASS | nets match intent (1=CHG_HIDRV2, 2=CHG_Q104_G); in BOM; rating: other auditor |
| R135 | 3.3R 0.75 W 1206, placeholde | PASS | DNP in schematic and intent, absent from BOM. Nets 1=CHG_SW1, 2=CHG_SNB1 |
| R136 | 3.3R 0.75 W 1206, placeholde | PASS | DNP in schematic and intent, absent from BOM. Nets 1=CHG_SW2, 2=CHG_SNB2 |
| TP102 | TestPoint | PASS | pad only, net 1=CHG_SW1; matches intent |
| TP103 | TestPoint | PASS | pad only, net 1=CHG_SW2; matches intent |
| TP105 | TestPoint | PASS | pad only, net 1=CHG_REGN; matches intent |
| TP107 | TestPoint | PASS | pad only, net 1=CHG_DRV_SUP; matches intent |
| TP110 | TestPoint | PASS | pad only, net 1=GND; matches intent |

**Sheet 06_charger_output**

| Ref | Part / value | Result | Evidence |
|---|---|---|---|
| C122 | CL31B106KBHNNNE | PASS | nets match intent (1=CHG_OUT, 2=GND); in BOM; rating: other auditor |
| C123 | CL31B106KBHNNNE | PASS | nets match intent (1=CHG_OUT, 2=GND); in BOM; rating: other auditor |
| C124 | CL31B106KBHNNNE | PASS | nets match intent (1=CHG_OUT, 2=GND); in BOM; rating: other auditor |
| C125 | CL31B106KBHNNNE | PASS | nets match intent (1=CHG_OUT, 2=GND); in BOM; rating: other auditor |
| C126 | GCJ188R72A104KA01D | PASS | nets match intent (1=CHG_OUT, 2=GND); in BOM; rating: other auditor |
| C127 | 35SVPF39M | PASS | nets match intent (1=CHG_OUT, 2=GND); in BOM; rating: other auditor |
| C128 | 35SVPF39M | PASS | nets match intent (1=CHG_BAT, 2=GND); in BOM; rating: other auditor |
| C129 | CL10B474KO8NNNC | PASS | SRP-SRN 470 nF differential (p.4) |
| C130 | CL10B104KC8NNNC | PASS | SRP 100 nF to GND |
| C131 | CL10B104KC8NNNC | PASS | SRN 100 nF to GND |
| C135 | CC0603KRX7R9BB104 | PASS | nets match intent (1=CHG_ILIM_RC, 2=GND); in BOM; rating: other auditor |
| C137 | 35SVPF39M | PASS | nets match intent (1=CHG_OUT, 2=GND); in BOM; rating: other auditor |
| C138 | 35SVPF39M | PASS | nets match intent (1=CHG_BAT, 2=GND); in BOM; rating: other auditor |
| C154 | CL05B104KO5NNNC | PASS | nets match intent (1=CHG_REGN, 2=GND); in BOM; rating: other auditor |
| C155 | CL05B104KO5NNNC | PASS | nets match intent (1=PI_3V3, 2=GND); in BOM; rating: other auditor |
| JP102 | 0603WAF0000T5E | FAIL | Schematic PASS (CE pin > R122 4.7 k to GND). NOT in BOM/CPL: CE sits at 0.219 x VBAT_SYS (3.19 V at 14.6 V) > VIH 1.3 V (bq25756.pdf p.13): charger disabled. Finding B-1 |
| Q105 | NX138BKVL | PASS | NX138BK 1 G=CHG_VABS, 2 S=GND, 3 D=CHG_FB_SW (nx138bk.pdf p.2); off = 13.48 V, on = 14.21 V |
| R102 | WSL25125L000FEA | PASS | RBAT_SNS 5 mohm between CHG_OUT and CHG_BAT, required value (p.24, p.62) |
| R105 | TNPW060310R0BEEA | PASS | nets match intent (1=CHG_OUT, 2=CHG_SRP); in BOM; rating: other auditor |
| R106 | TNPW060310R0BEEA | PASS | nets match intent (1=CHG_BAT, 2=CHG_SRN); in BOM; rating: other auditor |
| R110 | ARG05BTC2493 | PASS | FB top 249 k 0.1 % from CHG_BAT (battery side of R102) (p.60) |
| R111 | RT0603BRD0732KL | PASS | FB bottom 32.0 k 0.1 % to FBG pin 11: 13.476 V |
| R112 | 0603WAF5233T5E | PASS | absorb leg 523 k to Q105: 14.207 V |
| R113 | ERJ-UP3F2201V | PASS | nets match intent (1=CHG_VABS, 2=GND); in BOM; rating: other auditor |
| R117 | RT0603BRD077K15L | PASS | RILIM 7.15 k: 6.71/6.99/7.27 A, inside 0-50 k (p.7, p.29) |
| R118 | 0603WAF1333T5E | PASS | RFSW 133 k: 212/250/288 kHz (p.12, Table 6-2 p.22) |
| R122 | 0603WAF4701T5E | PASS | CE pull-down 4.7 k (through JP102) |
| R138 | 0603WAF1801T5E | FAIL | Schematic PASS (1.8 k, CHG_ILIM > C135). NOT in BOM/CPL (grouped with DNP R137): ILIM RC open. Finding B-1 |
| R142 | AF0603FR-071ML | PASS | CE pull-up leg 1.00 M from VBAT_SYS (only acts with JP102 out) |
| R159 | 0603WAF2803T5E | PASS | 280 k: CE = 0.219 x VBAT_SYS with JP102 out; 2.01 V at 9.2 V, 3.19 V at 14.6 V; abs max 6 V (p.6) |
| R171 | AF0603FR-0710KL | PASS | TS pin divider top 10 k from REGN |
| R172 | 0603WAF1272T5E | PASS | TS pin divider bottom 12.7 k: 55.95 % of REGN, between T3 44.75 % and T2 68.25 % (p.10-11) |
| R174 | 0402WGF1002TCE | PASS | SCL pull-up 10 k to REGN (p.3) |
| R175 | 0402WGF1002TCE | PASS | SDA pull-up 10 k to REGN (p.3) |
| TP104 | TestPoint | PASS | pad only, net 1=CHG_OUT; matches intent |
| TP106 | TestPoint | PASS | pad only, net 1=CHG_TS; matches intent |
| TP109 | TestPoint | PASS | pad only, net 1=CHG_ILIM; matches intent |
| TP114 | TestPoint | PASS | pad only, net 1=CHG_CE_PIN; matches intent |
| U106 | TCA9517ADGKR | PASS | TCA9517ADGKR: 1 VCCA=CHG_REGN, 2 SCLA, 3 SDAA, 4 GND, 5 EN=PI_3V3, 6 SDAB, 7 SCLB, 8 VCCB=PI_3V3 (tca9517a.pdf p.4); VCCA > VCCB allowed (p.5, rev C note p.18) |

**Sheet 07_charger_ichg**

| Ref | Part / value | Result | Evidence |
|---|---|---|---|
| C134 | CC0603KRX7R9BB104 | PASS | DNP by D-073. See finding N-1 |
| Q110 | NX138BKVL | PASS | NX138BK 1 G, 2 S, 3 D (nx138bk.pdf p.2): 1=CHG_ICHG_G1, 2=CHG_ICHG_D1, 3=CHG_ICHG_N; drain toward the ICHG node, in BOM |
| Q111 | NX138BKVL | PASS | NX138BK 1 G, 2 S, 3 D (nx138bk.pdf p.2): 1=CHG_ICHG_G2, 2=CHG_ICHG_D2, 3=CHG_ICHG_N; drain toward the ICHG node, in BOM |
| Q112 | NX138BKVL | PASS | NX138BK 1 G, 2 S, 3 D (nx138bk.pdf p.2): 1=CHG_ICHG_G3, 2=CHG_ICHG_A2, 3=CHG_ICHG_A1; drain toward the ICHG node, in BOM |
| Q113 | NX138BKVL | PASS | NX138BK 1 G, 2 S, 3 D (nx138bk.pdf p.2): 1=CHG_ICHG_G4, 2=CHG_ICHG_A3, 3=CHG_ICHG_A2; drain toward the ICHG node, in BOM |
| Q114 | NX138BKVL | PASS | NX138BK 1 G, 2 S, 3 D (nx138bk.pdf p.2): 1=CHG_ICHG_G5, 2=CHG_ICHG_A4, 3=CHG_ICHG_A3; drain toward the ICHG node, in BOM |
| Q115 | NX138BKVL | PASS | NX138BK 1 G, 2 S, 3 D (nx138bk.pdf p.2): 1=P1_CHG_EN, 2=GND, 3=CHG_ICHG_D1; drain toward the ICHG node, in BOM |
| Q116 | NX138BKVL | PASS | NX138BK 1 G, 2 S, 3 D (nx138bk.pdf p.2): 1=P2_CHG_EN, 2=GND, 3=CHG_ICHG_D2; drain toward the ICHG node, in BOM |
| Q117 | NX138BKVL | PASS | NX138BK 1 G, 2 S, 3 D (nx138bk.pdf p.2): 1=ICHG_A_EN, 2=GND, 3=CHG_ICHG_A4; drain toward the ICHG node, in BOM |
| R114 | RT0603BRD0715K8L | PASS | RICHG always-on leg 15.8 k |
| R137 | 0603WAF1801T5E | PASS | DNP by D-073. See finding N-1 (TI RC recommendation not met) |
| R179 | RT0603BRD071K82L | PASS | A-pair leg 1.82 k |
| R180 | AF0402FR-072K7L | PASS | nets match intent (1=ICHG_A_EN, 2=GND); in BOM; rating: other auditor |
| R181 | RT0603BRD076K81L | PASS | 6.81 k in series at pin 9: floor of every state |
| R183 | AF0603FR-071ML | PASS | nets match intent (1=P1_CHG_EN, 2=CHG_ICHG_G1); in BOM; rating: other auditor |
| R184 | AF0603FR-071ML | PASS | nets match intent (1=P2_CHG_EN, 2=CHG_ICHG_G2); in BOM; rating: other auditor |
| R185 | AF0603FR-071ML | PASS | nets match intent (1=A1_CHG_EN, 2=CHG_ICHG_G3); in BOM; rating: other auditor |
| R186 | AF0603FR-071ML | PASS | nets match intent (1=A2_CHG_EN, 2=CHG_ICHG_G4); in BOM; rating: other auditor |
| R187 | AF0603FR-071ML | PASS | nets match intent (1=ICHG_A_EN, 2=CHG_ICHG_G5); in BOM; rating: other auditor |
| TP108 | TestPoint | PASS | pad only, net 1=CHG_ICHG_N; matches intent |
| TP117 | TestPoint | PASS | pad only, net 1=ICHG_A_EN; matches intent |
| TP118 | TestPoint | PASS | pad only, net 1=CHG_ICHG; matches intent |
| TP119 | TestPoint | PASS | pad only, net 1=CHG_ICHG_D1; matches intent |
| TP120 | TestPoint | PASS | pad only, net 1=CHG_ICHG_D2; matches intent |
| TP121 | TestPoint | PASS | pad only, net 1=CHG_ICHG_A4; matches intent |

**Sheet 08_charger_ts_a1**

| Ref | Part / value | Result | Evidence |
|---|---|---|---|
| C144 | CL05B104KO5NNNC | PASS | nets match intent (1=CHG_TS_COLD, 2=GND); in BOM; rating: other auditor |
| C145 | CL05B104KO5NNNC | PASS | nets match intent (1=CHG_TS_HOT, 2=GND); in BOM; rating: other auditor |
| C150 | CL05B104KO5NNNC | PASS | nets match intent (1=CHG_TS1_INA, 2=GND); in BOM; rating: other auditor |
| C151 | CL05B104KO5NNNC | PASS | nets match intent (1=CHG_TS1_INB, 2=GND); in BOM; rating: other auditor |
| C152 | CL05B104KO5NNNC | PASS | nets match intent (1=CHG_REGN, 2=GND); in BOM; rating: other auditor |
| D105 | BZT52C5V1 | PASS | BZT52C5V1: K(1)=CHG_TS1, A(2)=GND. Leakage at 3.6 V not on file (UNVERIFIED, finding N-3) |
| D106 | BAT54HT1G | PASS | BAT54HT1G: K(1)=CHG_TS1, A(2)=GND (bat54ht1g.pdf p.1); negative clamp |
| J101 | BM02B-GHS-TBT | FAIL | Schematic PASS (1 = TS lead > R141, 2 = return > R152 22R; NTC is non-polar). SMT part with LCSC C161690 but NOT in BOM/CPL and NOT in the hand-fit table: finding B-1 |
| R119 | 0603WAF9091T5E | PASS | nets match intent (1=CHG_REGN, 2=CHG_TS1); in BOM; rating: other auditor |
| R120 | 0603WAF2263T5E | PASS | nets match intent (1=CHG_TS1, 2=GND); in BOM; rating: other auditor |
| R140 | 10k 1% 0603 | PASS | DNP in schematic and intent, absent from BOM. Nets 1=CHG_TS_LEAD, 2=GND |
| R141 | AF1206FR-072K2L | PASS | nets match intent (1=CHG_TS_LEAD, 2=CHG_TS1); in BOM; rating: other auditor |
| R146 | RT0603BRD0716K2L | PASS | nets match intent (1=CHG_REGN, 2=CHG_TS_COLD); in BOM; rating: other auditor |
| R147 | RT0603BRD0716K9L | PASS | nets match intent (1=CHG_TS_COLD, 2=CHG_TS_HOT); in BOM; rating: other auditor |
| R148 | RT0603BRD0726K7L | PASS | nets match intent (1=CHG_TS_HOT, 2=GND); in BOM; rating: other auditor |
| R152 | 0603WAF220JT5E | PASS | nets match intent (1=CHG_TS_RTN, 2=GND); in BOM; rating: other auditor |
| R166 | AF0603FR-0747KL | PASS | nets match intent (1=CHG_TS1, 2=CHG_TS1_INA); in BOM; rating: other auditor |
| R167 | AF0603FR-0747KL | PASS | nets match intent (1=CHG_TS1, 2=CHG_TS1_INB); in BOM; rating: other auditor |
| R168 | 0603WAF6804T5E | PASS | nets match intent (1=A1_CHG_EN, 2=CHG_TS1_COLDF); in BOM; rating: other auditor |
| R169 | 0603WAF6804T5E | PASS | nets match intent (1=A1_CHG_EN, 2=CHG_TS1_INB); in BOM; rating: other auditor |
| R176 | AF0603FR-0747KL | PASS | nets match intent (1=CHG_TS_COLD, 2=CHG_TS1_COLDF); in BOM; rating: other auditor |
| R177 | AF0603FR-07100KL | PASS | nets match intent (1=CHG_REGN, 2=A1_CHG_EN); in BOM; rating: other auditor |
| U104 | TLV7022DDFR | PASS | TLV7022DDFR open-drain: same pinout (tlv7022.pdf p.4); wired-AND on A1_CHG_EN with R177 |

**Sheet 09_charger_ts_a2**

| Ref | Part / value | Result | Evidence |
|---|---|---|---|
| C139 | CL05B104KO5NNNC | PASS | nets match intent (1=CHG_REGN, 2=GND); in BOM; rating: other auditor |
| C142 | CL05B104KO5NNNC | PASS | nets match intent (1=CHG_TS2_INA, 2=GND); in BOM; rating: other auditor |
| C143 | CL05B104KO5NNNC | PASS | nets match intent (1=CHG_TS2_INB, 2=GND); in BOM; rating: other auditor |
| D108 | BZT52C5V1 | PASS | as D105 on CHG_TS2 |
| D109 | BAT54HT1G | PASS | as D106 on CHG_TS2 |
| J102 | BM02B-GHS-TBT | FAIL | as J101 (A2 NTC): finding B-1 |
| R144 | 0603WAF9091T5E | PASS | nets match intent (1=CHG_REGN, 2=CHG_TS2); in BOM; rating: other auditor |
| R145 | 0603WAF1823T5E | PASS | nets match intent (1=CHG_TS2, 2=CHG_TS2_MID); in BOM; rating: other auditor |
| R149 | AF1206FR-072K2L | PASS | nets match intent (1=CHG_TS2_LEAD, 2=CHG_TS2); in BOM; rating: other auditor |
| R150 | AF0603FR-0747KL | PASS | nets match intent (1=CHG_TS2, 2=CHG_TS2_INA); in BOM; rating: other auditor |
| R151 | 10k 1% 0603 | PASS | DNP in schematic and intent, absent from BOM. Nets 1=CHG_TS2_LEAD, 2=GND |
| R153 | 0603WAF220JT5E | PASS | nets match intent (1=CHG_TS2_RTN, 2=GND); in BOM; rating: other auditor |
| R154 | 0603WAF4422T5E | PASS | nets match intent (1=CHG_TS2_MID, 2=GND); in BOM; rating: other auditor |
| R155 | AF0603FR-0747KL | PASS | nets match intent (1=CHG_TS2, 2=CHG_TS2_INB); in BOM; rating: other auditor |
| R156 | 0603WAF6804T5E | PASS | nets match intent (1=A2_CHG_EN, 2=CHG_TS_COLDF); in BOM; rating: other auditor |
| R157 | 0603WAF6804T5E | PASS | nets match intent (1=A2_CHG_EN, 2=CHG_TS2_INB); in BOM; rating: other auditor |
| R158 | AF0603FR-0747KL | PASS | nets match intent (1=CHG_TS_COLD, 2=CHG_TS_COLDF); in BOM; rating: other auditor |
| R178 | AF0603FR-07100KL | PASS | nets match intent (1=CHG_REGN, 2=A2_CHG_EN); in BOM; rating: other auditor |
| U102 | TLV7022DDFR | PASS | TLV7022DDFR open-drain: 1 OUTA, 2 INA-, 3 INA+, 4 VEE=GND, 5 INB+, 6 INB-, 7 OUTB, 8 VCC=REGN (tlv7022.pdf p.4); wired-AND on A2_CHG_EN with R178 |

**Sheet 10_charge_ovp**

| Ref | Part / value | Result | Evidence |
|---|---|---|---|
| C147 | GCJ188R71H104KA12D | PASS | CAP to VS 100 nF (lm7480-q1.pdf p.3) |
| C148 | GCJ188R72A104KA01D | PASS | VS to GND 100 nF (p.3) |
| C149 | GCJ188R72A104KA01D | PASS | A to GND 0.1 uF (p.4) |
| C153 | GCJ188R71H104KA12D | PASS | nets match intent (1=CHG_BUS, 2=GND); in BOM; rating: other auditor |
| D107 | FSV12100V | FAIL | Schematic PASS (A(1,2)=GND, K(3)=CHG_BUS, fitted). NOT in BOM_JLC.csv / CPL_JLC.csv: finding B-1 |
| JP101 | CSS2H-2512R-1L00F | FAIL | Schematic PASS (CHG_BAT > CHG_LINK, 1 mohm, value says FITTED). NOT in BOM/CPL, not in hand-fit list: charger output open. Finding B-1 |
| JP103 | CSS2H-2512R-1L00F | PASS | DNP fallback CHG_BUS > PK_A1; not in BOM, correct |
| JP104 | CSS2H-2512R-1L00F | PASS | DNP fallback CHG_BUS > VBAT_SYS; not in BOM, correct |
| Q108 | BSC070N10LS5ATMA1 | PASS | ideal-diode FET: S=CHG_LINK (U105 A), D=MID (U105 C), G=DGATE; body diode LINK>MID |
| Q109 | BSC070N10LS5ATMA1 | PASS | switch FET: D=MID, S=CHG_BUS (U105 OUT), G=HGATE; body diode BUS>MID: back-to-back with Q108, common drain (lm7480-q1.pdf p.19) |
| R143 | 0603WAF2202T5E | PASS | nets match intent (1=CHG_BUS, 2=GND); in BOM; rating: other auditor |
| R164 | RT0603BRD07124KL | PASS | OV ladder top 124 k from SW |
| R165 | TNPW060310K0BEEA | PASS | OV ladder bottom 10.0 k: trip 16.02/16.50/16.98 V, release 15.14 V (lm7480-q1.pdf p.5) |
| R173 | AF0603FR-07100KL | PASS | EN/UVLO 100 k to VS (MID): always on; 200 nA max x 100 k = 20 mV |
| TP111 | 2 bare solder pads for wire  | PASS | pad only, net 1=CHG_BAT, 2=GND; matches intent |
| TP112 | 2 bare solder pads for wire  | PASS | pad only, net 1=CHG_BUS, 2=GND; matches intent |
| TP113 | TestPoint | PASS | pad only, net 1=CHG_BUS; matches intent |
| TP115 | TestPoint | PASS | pad only, net 1=CHG_OVP_EN; matches intent |
| TP116 | TestPoint | PASS | pad only, net 1=CHG_LINK; matches intent |
| U105 | LM74800QDRRRQ1 | PASS | LM74800QDRRRQ1: 1 DGATE>Q108.G, 2 A=CHG_LINK, 3 VSNS=MID, 4 SW>R164, 5 OV, 6 EN/UVLO>R173, 7 GND, 8 HGATE>Q109.G, 9 OUT=CHG_BUS, 10 VS=MID, 11 CAP>C147>VS, 12 C=MID, pad 13 RTN floating (lm7480-q1.pdf p.3, p.19) |

## Online checklist items

| ID | Result | Evidence |
|---|---|---|
| S-12 | PASS | FB R110 / R111 / R112: 13.476 V (13.35 to 13.60), 14.207 V (14.07 to 14.34); ACUV / ACOV R107 / R108 / R109: 8.15 V, 53.15 V (52.34 min); TS R171 / R172 55.95 %; gate strings R146 / R147 / R148 72.91 / 44.65 %; OV R164 / R165 16.50 V; bq25756.pdf p.8, p.20, p.60, lm7480-q1.pdf p.5 |
| S-13 | PASS | U101.7 CE on R122 4.7 k to GND through JP102, R142 / R159 divider when JP102 is out: never floating (p.3). As assembled JP102 is missing and CE is high: B-1 |
| S-14 | PASS | R102 5 mohm SRP-SRN (WSL25125L000FEA); R101 2 mohm ACP-ACN (WSL25122L000FEA); bq25756.pdf p.7, p.62 |
| S-15 | PASS | R103 / R104 10R, C116 / C117 100 nF, C115 470 nF; R105 / R106 10R, C130 / C131 100 nF, C129 470 nF; p.4, p.5, Fig 7-1 p.59 |
| S-16 | PASS | R110 249 k 0.1 %; R111 32.0 k gives 13.476 V with RFBG 33 ohm; p.60 eq. 10 |
| S-17 | FAIL | Values in range (ICHG 6.81 to 22.61 k of 0 to 100 k; ILIM 7.15 k of 0 to 50 k, p.7) but both are above 5 k with no RC as built: R137 / C134 DNP (D-073), R138 missing from BOM_JLC.csv |
| S-18 | PASS | R118 133 k inside 40 to 200 k; 212 / 250 / 288 kHz (p.12); ripple 3.4 to 4.0 A, peak under Isat 15.5 A |
| S-19 | PASS | D101 / D102 PMEG10010ELR Schottky; C121 4.7 uF DRV_SUP; C118 / C119 100 nF; C120 4.7 uF REGN; C113 1 uF on VAC, pins 32 / 33 tied |
| S-20 | PASS | R131 to R134 0R on HIDRV1 / LODRV1 / LODRV2 / HIDRV2; R129 / R130 0R in the BTST pins; gate nets have two nodes each, no pull-down |
| S-21 | PASS | pins 15, 16, 31 unconnected; pins 17, 22 and pad 37 on GND |
| S-22 | PASS | TS pin fixed by R171 10 k / R172 12.7 k at 55.95 % of REGN (normal band, p.10, p.11); the pack NTCs act through U104 / U102 on the pack charge paths |
| S-23 | PASS | window 8.15 V to 53.15 V typ (52.34 V min) covers Vmp about 36 V and 51.64 V cold Voc; margin 0.7 V, panel data assumed (N-2) |
| S-24 | PASS | R102 after the CHG_OUT capacitors (C122 to C127, C137), C128 / C138 on the battery side; R101 between the PV_POS and CHG_VIN banks; both outside the hot loops |
| S-39 | PASS | cold Voc 51.64 V (state/calcs/pv_cold_voc.md, panel figures ASSUMED) against U101 85 V abs / 70 V recommended (p.6, p.7), 100 V FETs, capacitors and diodes, 54 V TVS stand-off; charger idle does not change this (Q104 and U105 block the battery side) |
| S-40 | FAIL | Reverse polarity Q201 + D205 and TVS D201 / D204 / D206 present; stand-off 54 V > 51.64 V; but VC 87.1 V at 57.5 A (5.0smdj_brightking.pdf p.3) > 85 V abs max of U101 VAC / ACP / ACN (p.6). Recorded exception, surge margin out of scope: MINOR (N-6) |

## 5. What I could not verify
- The NTC that goes on the A packs (no datasheet on file): R25 tolerance and beta are assumed in the temperature-gate calc.
- Leakage of this BZT52C5V1 (LCSC C19077401) at 3.5 to 3.8 V and of the BAT54HT1G above 25 C.
- BQ25756 behaviour at RICHG 22.6 k (accuracy, loop stability without the RC) and its trickle current into the empty output rail behind the ideal diode: bench only.
- Real panel Voc and temperature coefficient (R-002 still open).
- Footprint pad numbering of the local footprints (TDSON-8, SOD-323, WSON-12, TQFN-36) against the package drawings: the footprint auditor's job. I checked symbol pin to net only, plus pad nets on the board for U105, Q201, D105, D106, D206, D207, D203, J101, J201.
- Passive voltage / power ratings, MOSFET SOA, thermal: other auditors. Nothing wrong seen in passing except B-1.
- Sheets 11 to 18: that the pack-side ideal diodes keep the packs off CHG_BUS at night (my K-33 / N-4 reasoning for REGN, U105 quiescent current and the daily power-on reset rests on it).
- Pi GPIO mapping of P1_CHG_EN, P2_CHG_EN, ICHG_A_EN, CHG_VABS on J1001.

## 6. Checks of the checkers
- `scripts/jlc_bom_cpl.py`: re-run on copies of `bom_raw.csv` and `pos.csv` in the scratch folder. Output byte-identical to the stored `BOM_JLC.csv` and `CPL_JLC.csv`. Its self-check (BOM refs = CPL refs, LCSC present) cannot fail when a fitted part is dropped from both: it passed with 24 parts missing. An independent count from the schematic (353 expected, 329 present) catches it.
- `state/calcs/a_pack_temp_gate.md`: nominal trips recomputed with my own divider model: 2.26 C / 43.05 C against 2.17 C / 42.99 C stored (the stored model also solves the shared string loading). Agreement within 0.1 C.
- `state/calcs/ichg_hw_ceiling_d047.md` is stale (10.50 k and 6.84 k states); the intent notes for R114 / R179 / R181 carry the current D-068 values and those match the schematic and my numbers.
- Intent against schematic: my own diff script, not `scripts/intent_check.py`. No fault seeded into the project checkers (read-only rule).
- ERC / DRC were not re-run (forbidden for this audit); the coordinator's re-run shows 0 errors, 0 parity.

## 7. Scores (out of 10)
- Electrical correctness: 8. No pin, polarity or programming error on these sheets.
- Protection and safety: 7. Reverse polarity, OVP barrier, series-FET current ceiling are sound; margins on ACOV and on the cold cut-off are thin.
- Thermal: not scored (not in this domain).
- Manufacturability: 2. The assembly files leave out parts the board needs.
- Testability and bring-up: 8. Test pads on every programming node, isolation link, dummy-load pads.
- Documentation and traceability: 7. Intent and schematic agree; one stale calc file; hand-fit list incomplete.
- Schedule realism: 5. The BOM fix is minutes; ordering without it costs days of hand rework.

Totals: 259 items checked (208 parts, 36 checks, 15 online items): 233 PASS, 20 FAIL, 4 UNVERIFIED, 2 N/A.
