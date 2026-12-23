## 6. ERC / DRC disposition

Source: `audit/raw/erc.json` and `audit/raw/drc.json`, from kicad-cli 10.0.7. The commands are in `audit/raw/COMMANDS.txt`.
- ERC: 0 errors, 1 warning.
- DRC (`--schematic-parity --all-track-errors --refill-zones`): 0 errors, 0 unconnected, 0 parity issues, 47 warnings.

Every row below is dispositioned. Nothing is waived, and no rule was changed.

| # | Type | Objects | Class | Reason / action |
|---|---|---|---|---|
| D1 | track_dangling | GND F.Cu stub 1.6 mm at (93.89, 50.70) | real, harmless | Delete it in rev B. |
| D2, D3 | isolated_copper | CHG_BUS F.Cu fill islands at (89.08, 26.54) and (91.10, 26.13) | real, harmless | Set the zone to remove islands and refill. |
| D4 to D12 | hole_to_hole (9) | Via pairs 0.415 to 0.499 mm apart, edge to edge, all on low-voltage signal nets (L2 table) | acceptable | The project rule is 0.5 mm; JLC's capability page gives 0.2 mm. |
| D13 | lib_footprint_mismatch | U101 TQFN-36 | acceptable | The board copy was edited for paste. 72 % paste, which equals TI's example stencil (bq25756.pdf p.82). |
| D14 | silk_overlap | F321 / F301 | cosmetic | The holder bodies are 0.8 mm apart. |
| D15 | silk_overlap | U106 / C154 | cosmetic, check | Confirm U106 pin 1 in JLC's placement preview. |
| D16 to D47 | silk_over_copper (32) | Outlines of the polymer caps C101 to C107 and C160 | cosmetic | The fab clips silk at the mask openings. Polarity comes from the CPL rotation; check it in JLC's preview. |
| E1 | pin_to_pin | U502 pin 15 on GND, #FLG1101 | false positive | Pin 15 defaults to GPIO input (pac195x.txt line 1101). The tie to GND is intended. This is the owner-known warning D-085.4. |

A clean DRC does NOT mean clean copper. DRC checks clearances, not current or thermal limits. Layout findings LAY-001, LAY-002, SL-002 and CHG-003 all pass DRC.

## 7. BQ25756 checklist

**SOURCE BLIND.** TI's own checklist page (E2E FAQ thread 1357460) returned an HTTP 403 captcha on both tries. The rows below are rebuilt from:
- bq25756.pdf section 7 (p.59 to 65), section 9 (p.71 to 72), the pin table (p.3 to 5) and the recommended operating conditions (p.7);
- the EVM guide and SLUAAT5.

They come from `audit/reviews/B2_charger_run1.md` 3.2 and were cross-checked by run 2.

| Row | Requirement | Design | Verdict |
|---|---|---|---|
| 1 | CVAC >= 1 uF at VAC (p.7) | C113 1 uF 100 V X7R 1206 + C114 100 nF | PASS on nominal. Effective capacitance at 36 to 52 V is UNVERIFIED: no DC-bias curve on file. |
| 2 | ACUV/ACOV divider referenced to pin 33 (p.4) | R107 from CHG_VACP | PASS (note 6 wording is stale: B1-011) |
| 3 | RAC_SNS 2 or 5 mohm (p.7, p.62) | R101 2 mohm | PASS |
| 4 | ACP/ACN 10 ohm + 470 nF differential + 100 nF common-mode (p.4, p.59) | R103/R104, C115, C116/C117 | PASS |
| 5 | RBAT_SNS 5 mohm (p.24) | R102 5 mohm | PASS |
| 6 | SRP/SRN filter (p.4) | R105/R106, C129 to C131 | PASS |
| 7 | Kelvin sense from the pad centres, pairs away from SW (p.72) | ACN is tied to the Q101 drain feed, so the input current reads about 10 % high; ACP feeds R182 | FAIL, MINOR (PV-003) |
| 8 | FB divider 0.1 % | R110/R111 0.1 % | PASS |
| 9 | Divider top at the regulation point (p.72) | Taken at CHG_BAT, 64.8 mohm before pack A1 (L1-010) | PARTIAL |
| 10 | ICHG pull-down, not floating (p.4) | R181 + ladder | PASS |
| 11 | RC on ICHG/ILIM when > 5 k (E2E 1451199, EVM) | ILIM yes; ICHG no | **FAIL, MAJOR (CHG-002)** |
| 12 | FSW resistor | R118 133 k | PASS |
| 13 | TS divider with the NTC on the pack (p.27; SLUAAT5 p.4) | Fixed divider, per-path comparators | DEVIATION, by design (D-050) |
| 14 | CE driven (p.4) | Strap via JP102 | PASS |
| 15 | NC pins left open | Open | PASS |
| 16 | REGN / DRV_SUP 4.7 uF, 10 ohm link (p.7) | C120, C121, R127 | PASS |
| 17 | BTST caps close to the IC (p.71) | 8.9 mm away | PARTIAL |
| 18 | L 2.2 to 15 uH, DCR window (p.60) | 10 uH, 13.2/16.5 mohm | PASS |
| 19 | Isat >= IL + dI/2 (eq. 11) | 11.49 vs 15.5 A | PASS. Ripple is 45 to 81 %, against TI's 20 to 40 % (B2r2-010, MINOR). |
| 20 | CIN, COUT >= 80 uF after derating (p.7) | 105 / 140 uF | PASS |
| 21 | Bulk on both sides of each shunt (p.61) | 4+4 / 2+2 polymers | PASS |
| 22 | CSW < 160/VIN nF (p.63) | 0.88 nF | PASS |
| 23 | FET losses / thermal (p.62 to 64) | BSC070N10LS5; Q101 Tj 118 to 156 C at 45 C ambient | **FAIL, MAJOR (CHG-003)** |
| 24 | Gate drive >= 20 mil, short (p.71) | 19 to 25 mm, 0.2 to 0.5 mm, 2 vias each | **FAIL, MAJOR (LAY-002)** |
| 25 | Hot loops tight, same side (p.71) | Buck input 43 mm2 through C112; In1 GND under 97 to 99 % | PASS, marginal (L1-004) |
| 26 | Thermal pad: vias to GND, filled (p.82) | 16 vias, 72 % paste, POFV | PASS |
| 27 | Programming resistors with short ground (p.72) | 4.1 to 5.6 mm | PARTIAL |
| 28 | I2C pull-ups (p.3) | 10 k to REGN | PASS, but see I2C-001 |
| 29 | Snubber placeholders (EVM) | DNP footprints | PASS |
| 30 | LiFePO4 registers VRECHG / VBAT_LOWV (SLUAAT5 p.3) | Written by firmware only; the PORs stay with no Pi | PARTIAL |
| 31 | System load parallel to the battery for MPPT (p.30) | Loads are on VBAT_SYS behind the packs | INFO |

## 8. Power budget

Sources:
- FACTS F9 (ARCHITECTURE_V7)
- `audit/tools/calcs_L1_layout_power_out.txt` [C-05 to C-09]
- `audit/reviews/B4_pi_5v_run1.md` section 3
- `audit/reviews/B7_i2c_usb_ui_run1.md` section 2
- `state/calcs/standing_v7.md`
- the Starlink Mini spec sheet (`audit/datasheets/starlink_mini_spec_sheet.txt` p.3)

### 8.1 Loads

| Load | Rail | Typical | Worst / limit | Basis |
|---|---|---|---|---|
| Raspberry Pi 5 + NVMe + USB | +5V_PI | NOT ON FILE (3 A assumed by L1) | 5.0 A (Pi PSU rating) | rpi5_product_brief l.90 |
| AudioMoth | AM_VBUS from +5V_PI | NOT ON FILE | 0.448 to 0.562 A (U1401 limit) | tps2553 Eq.1 |
| +5V_PI buck output | from VBAT_SYS | | 5.56 A design; 6.58 to 9.8 A valley limit | B4-005 |
| Starlink Mini | SL_OUT from VBAT_SYS | 25 to 40 W (1.95 to 3.12 A at 12.8 V) | 60 W = 5.0 A at 12.0 V; more below 12 V, which is outside the dish's spec | Starlink spec sheet p.3; starlink_direct.md |
| PI_3V3 loads (U106 B side, U465, U501, U502, LED, NTC feeds) | PI_3V3 from the Pi | 21.1 mA | 41.7 mA (J1701.1 shorted) | B7 C36/C37 |
| CHG_REGN loads (gate drive, comparators, U106 A side, pull-ups) | REGN LDO | 4.0 mA static + 12.7 mA gate | 29.4 mA vs 70 mA limit; LDO 0.81 W vs TI 1 W | B7 C48 to C52 |

### 8.2 Bank and standby

| Item | Typical | Worst | Basis |
|---|---|---|---|
| Bank current, all loads | 5.5 A | 12.6 A (design) | FACTS F9 |
| Bank standby, Pi off, PV dark | 837 uA | 1332 uA (datasheet maximums) | standing_v7.md. PWR-010 is met on the typical figure only (D-083.4, owner accepts typical). |

### 8.3 Board dissipation

| Item | Typical | Worst | Basis |
|---|---|---|---|
| Board loss, noon | | 11.8 W (charger stage 5.30 W + charge path 4.68 W + Pi + dish) | L1 C-05, C-06, C-09 |
| Board loss, night | 1.5 W | 9.7 W (12.6 A from one pack) | L1 C-07, C-08 |
| Board mean rise over box air | 6 K | 27 to 45 K (h 10 to 6 W/m2K, ASSUMED) | L1 C-09. The box air temperature is NOT ON FILE. |

### 8.4 Margin verdict

- The 5 V rail and REGN are in budget.
- The bank-side copper and connectors run at 101 to 126 % in the 12.6 A single-pack case (BAT-002, LAY-001). The 10 A pack fuse, not the copper, sets the sustained ceiling at about 10 to 11 A.
- The thermal budget of the sealed box is UNKNOWN. This is CHG-003, and it needs the closed-box soak test.

## 10. Decisions log summary

Full log: `audit/DECISIONS_LOG.md`.

- **A-01:** the audit target is `~/dome-a-pcb` at HEAD e4f14ca. Outputs go in `~/dome-a-pcb/audit/`. The old Nov 3 LT8491 audit in `dome_a_board/audit/` was left alone.
- **A-02:** no git commit. The prompt forbids commits to shared branches; the audit files are left untracked for the owner.
- **A-03:** the prompt's system facts were reconciled with the repo (FACTS.md). The repo wins where it is newer and owner-approved; conflicts are listed in the open questions.
- **A-04:** datasheets are cited from the PDF and txt layers directly, with no separate extraction pass.
- **A-05:** two runs for the three highest-risk blocks (PV entry, charger, packs/docks), one run for the rest, one critic, at most three rounds. This follows the owner's recorded "no endless audit loops" rule instead of the prompt's 3 runs x 5 rounds.
- **A-06:** reviewers parsed the board with Python. Only one kicad-cli pass was run, because of the Mac's 8 GB memory.
- **A-07:** reviewers did not read the designer's critic reports (`state/CRITIC/`), so they stayed independent. The critic may use those reports only as a source of leads.
- **A-08:** owner-accepted risks keep their severity in this report, tagged with the decision ID. An acceptance is a decision, not a fix.
- **A-09:** FACTS F2 was corrected. The wing pack is BatterySpace 266 (16 A PCM, 6.6 A max charge), not PR-CU-R567. Both B3 runs flagged the error.

## 12. What a human must still check

These are things no file in the repo can settle. Each needs a person, a part in hand or a bench:

1. **Closed-box thermal soak (CHG-003, SL-002, LAY-001, BAT-002).**
   - Conditions: assembled board in the sealed v2 enclosure, 45 C ambient, PV simulator at Vmp with the charger at 7.5 A, and at the same time Pi 5 A and dish 5 A, for 2 h.
   - Thermocouples on: Q101, Q104, U1201, D1201, F301/F431 and their necks, J401, R501, L101 and the box air.
   - Pass: every part under its derated limit, and board copper under 65 C.
2. **Starlink Mini below 12 V (SL-001).**
   - Feed a real dish from a bench supply. Step the voltage down from 12.8 V while it is online.
   - Record its current, and the voltage at which it reboots or stops.
   - This sets the firmware cut level. No document gives it.
3. **The Pi 5 header voltage under real load (PI-002).**
   - Use the real harness, Pi 5, NVMe and USB loads.
   - Scope the header 5 V during boot and stress. Log `vcgencmd get_throttled`.
4. **Pi-end harness (PI-004, MECH-001).**
   - Confirm the Pi-end housing is keyed or clipped as D-084f says.
   - Confirm the series of the pre-crimped Molex 215341 leads (HCS or standard 5556). Their current rating depends on it.
5. **Wing PCM undervoltage behaviour (PI-001).**
   - Discharge a real product-266 wing through the board at the Pi + dish load and log the voltage.
   - Pass: the Pi shuts down cleanly before the wing PCM opens.
6. **TI's own BQ25756 checklist (section 7).** It could not be fetched. Download it in a browser and compare it with section 7.
7. **Surge level of the site (PV-002).** Not on file. Only the owner can say if 98 A at 25 C, 10/1000 us, is enough.
8. **PV string data (B1-007, B2r1-010).** Every PV margin rests on an ASSUMED 52 V cold Voc. Read the real panel datasheet and the coldest site temperature.
9. **LF-H A-pack datasheet (BAT-002).** Its "7 A protection" is a record, not a datasheet. Confirm its OC and UV levels.
10. **Hot leakage of D1201 SS54 from the JLC lot (SL-004).** Use the hot-plate test already in BRINGUP.md.
11. **USB ESD (USB-001).** Look at D1401 routing in the KiCad 3D/2D view. If the clamp is on a stub, accept or re-route it.
12. **JLC DFM preview.** Check the polymer polarity, U106 pin 1 and the U101 paste.
