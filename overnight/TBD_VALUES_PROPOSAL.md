# TBD values: proposal for the coordinator (2026-12-01, overnight run)

Closes or narrows the "data" findings of `overnight/checks/intent_rules_loop6.txt` (R8: F201, J201, R1701, R1702, R1801, R1802, R802) and the two R6a lines for C801, C803. No block file, script, rule, SPEC or requirement was touched. Every value below has a source opened in this session; where there is none the item stays TBD and says what is missing.
Page numbers: DS = `refs/datasheets/rp2350_datasheet.pdf`, HW = `refs/datasheets/rp2350_hw_design.pdf`, both by PDF page index (printed footer is one less), as in `rp2350b.md`. [calc] = my arithmetic.
New source files (PDFs are git-ignored): `refs/datasheets/usb_type-c_spec_r2.0.pdf`, `microchip_an1953.pdf`, `pico-2-datasheet.pdf`, `cl05a475mp5nrn_samsung_weblib.html`, with text copies in `refs/datasheets/txt/`. New notes: `state/datasheets/usb_type_c_rd.md`, `state/datasheets/cl05a475mp5nrnc.md`. Regenerated: `state/calcs/trace_widths.md`.
Stock figures: Copper `parts_search` / `parts_get`, live JLC assembly stock, 2026-12-01.

## 1. R1801, R1802: USB Type-C CC pull-downs (Rd)

**Finding.** A sink must terminate CC1 and CC2 to ground, each through its own Rd. Rd as a resistor is 5.1 k; the +/-10 % row is the one that also allows reading the source's current advertisement. Without them (anything above 126 k to ground) a C-to-C host does not see the port.
**Source.** USB Type-C Cable and Connector Specification Release 2.0, August 2019: p.236 Table 4-25 (5.1 k, +/-20 % or +/-10 %), p.170 section 4.5.2.2.3.1 ("Both CC1 and CC2 pins shall be independently terminated to ground through Rd"), p.156, p.236 Table 4-27 (zOPEN 126 k). Second source: Microchip AN1953 (DS00001953A) p.10 Table 7, same values. Note: `state/datasheets/usb_type_c_rd.md`. The RP2350 guide and the Pico 2 use Micro-USB: nothing there.
**Proposed block lines (B08_mcu.yaml):**
```yaml
  R1801: {role: "CC1 pull-down (Rd) for a device-only receptacle", value: "5.1k 1% 0402", pins: [1, 2], note: "Rd = 5.1 k to GND, one resistor per CC pin; +/-10 % or better (USB Type-C spec R2.0 p.236 Table 4-25, p.170; usb_type_c_rd.md). 0.8 mW at the 2.04 V pin maximum [calc]. JLC C25905 (Basic, stock 4,611,219 on 2026-12-01)"}
  R1802: {role: "CC2 pull-down (Rd) for a device-only receptacle", value: "5.1k 1% 0402", pins: [1, 2], note: "as R1801 (usb_type_c_rd.md)"}
```
Also to update by the coordinator: the QUESTION comment above R1801, the `status:` line ("CC pull-down value (no source in the repo)") and `connectors.md` slot 8.1 ("not downloaded for this task").
**Unverified.** Release 2.0 is the copy on file; later releases not compared. The board has no VBUS sense (not a resistor matter). CC pins have no ESD part.

## 2. R802: ADC_AVDD series filter resistor

**Finding.** Neither the RP2350 datasheet nor the hardware design guide gives a filter value: the datasheet says only "RP2350 separates the ADC supply out on its own pin to allow noise filtering" (DS p.970) and "decoupled with a 100nF capacitor close to the chip's ADC_AVDD pin" (DS p.402); both minimal boards tie the pin straight to +3V3 (HW p.21, p.23). The maker's own value is on the Pico 2: "an R-C filter (201 ohm into 2.2 uF)", that is 200 ohm (R7) plus 1 ohm (R9) (Pico 2 datasheet, release 5, build 03/07/2026, PDF p.15, section 5.3).
- ADC supply current: 142 uA typical in `hello_adc` (DS p.1345, Table 1693, column printed "ADC_IOVDD"), 1 uA idle; temperature sensor bias adds about 40 uA (DS p.970). Pico 2 sheet: "about 150 uA ... varies from chip to chip", about +20 uA while sampling (p.15). No maximum is given anywhere.
- Drop across 200 ohm [calc]: 28 mV at 142 uA; 36 mV at 182 uA (with the temperature sensor). The Pico 2 sheet states the same effect: "an inherent offset of about ... ~30 mV" (p.15).
- ADC_AVDD at the pin, rail at its 3.135 V minimum: 3.135 - 0.036 = 3.099 V [calc], above the 2.97 V below which ADC performance is compromised (DS p.402; Table 1688, DS p.1341 to p.1342). Room for 825 uA before 2.97 V is reached [calc].
- Corner frequency with the capacitor already in the block (C817, 100 nF): 1 / (2 pi x 200 x 100 nF) = 7.96 kHz [calc]. The Pico 2 has 2.2 uF there: 360 Hz [calc]. With only 100 nF the filter does little below about 8 kHz.
**Proposed block line (B08_mcu.yaml):**
```yaml
  R802: {role: "ADC_AVDD series filter resistor, +3V3_AON to pin 59", value: "200R 1% 0402", pins: [1, 2], note: "Pico 2 value: 'R-C filter (201 ohm into 2.2 uF)' (pico-2-datasheet.pdf p.15); no value in the RP2350 datasheet or guide (DS p.970, p.402). Drop 28 mV at 142 uA typ (DS p.1345), 36 mV with the temperature sensor on (DS p.970): 3.099 V at the pin with the rail at 3.135 V, limit 2.97 V (DS p.402) [calc]. Corner 7.96 kHz with C817 100 nF alone [calc]. The ADC reference sits about 1 % under the rail and moves with ADC current: calibrate in firmware. JLC C25087 (Basic, stock 1,329,742)"}
```
**Recommended with it (a block change, coordinator / owner to decide):** a second capacitor on MCU_ADC_AVDD beside C817 so the corner matches the source: 2.2 uF as on the Pico 2, or the block's own 4.7 uF 10 V 0402 (C23733; about 1.73 uF left at 3.3 V typical, `cl05a475mp5nrnc.md`), which gives about 435 Hz with 200 ohm [calc] and no new BOM line. Also update the comment block above R802 and the `MCU_ADC_AVDD` note ("i is an allowance": now 142 uA typ + 40 uA).
**Unverified.** No maximum ADC supply current exists in the datasheet (typical only). The Pico 2 feeds its filter from a 3.3 V buck like ours, but its ripple is not ours: the value is the maker's, not a calculation against our rail's ripple (AON ripple at the ADC not measured). The 1 % reference offset affects all eight analogue readings.

## 3. R1701, R1702: panel-button LED ring resistors

**Finding. Cannot be closed from the repo.** B17 names no LED: the panel button with LED ring is not chosen, and no datasheet for it is on file (B17 `status`; `OPEN_PARTS.md` line 416; the only button in `~/dome/dome_cad/bom/bom.json` is the E-Switch PV0H240SS, "not illuminated"; the enclosure session has only assumed a 16 or 19 mm lit button, `dome_cad/v2/state/PROGRESS.md`). Forward voltage, colour, current and whether the ring has its own resistor are unknown. If the ring is a blue / white LED or a 5 V / 12 V type, 3.3 V will not light it and the block itself must change (B17 header says so).
**What can be given now: a bench value sized on the one LED that has a note, KT-0603R (red), as a stand-in.**
- LED figures: VF 1.8 to 2.4 V at 20 mA, IF 25 mA max at 25 C (`kt-0603r.md`, p.3); typical VF about 1.93 V at 5 mA and derating to about 6.5 mA at 85 C, both read from curves (p.5).
- FET Q1701 (NX138BKVL): RDSon 2.6 typ / 5 ohm max at 2.5 V gate, x1.45 at 85 C; ID 170 mA at 100 C (`nx138bk.md`, p.7, p.9, p.3). The LED current goes through the FET, not through an MCU pin, so no GPIO limit applies; the gate takes no DC current.
- Target: the largest E24 current that stays under the LED's 6.5 mA at 85 C in the worst case.

| R1701 + R1702 | Typical: 3.3 V, VF 1.93 V, FET 2.6 ohm | Highest: 3.47 V, VF 1.65 V (min, extrapolated), FET 0 | Lowest: 3.135 V, VF 2.4 V, FET 7.25 ohm | Short of pin 1 to GND |
|---|---|---|---|---|
| 270 ohm (E24) / 267 ohm (E96) | 5.0 mA | 6.7 mA: over 6.5 mA | 2.7 mA | 12.9 mA, 45 mW |
| **330 ohm (E24) / 332 ohm (E96)** | **4.1 mA** | **5.5 mA** | **2.2 mA** | **10.5 mA, 36 mW** |
| 470 ohm (E24) / 475 ohm (E96) | 2.9 mA | 3.9 mA | 1.5 mA | 7.4 mA, 26 mW |

All [calc]: I = (Vrail - VF) / (R + RFET). 5.5 mA is 3 % of the FET's 170 mA and 3.7 % of the 0.15 A always-on rail allowance (`_shared.yaml`); 36 mW in a short is inside the 100 mW of the 0603 part (supplier listing for C23138, not a datasheet reading).
**Proposed block lines (B17_ui.yaml), PROVISIONAL, only if the coordinator wants a bench value in the footprint; the R8 finding should stay open until the button is chosen:**
```yaml
  R1701: {role: "LED anode feed resistor from +3V3_AON; also limits a harness short on pin 1", value: "330R 1% 0603", pins: [1, 2], note: "PROVISIONAL, stand-in LED: sized on KT-0603R (red, VF 1.8 to 2.4 V, kt-0603r.md p.3, p.5) because the panel button and its ring LED are NOT chosen and have no datasheet. 4.1 mA typical, 2.2 to 5.5 mA over 3.135 to 3.47 V [calc], under the 6.5 mA the stand-in allows at 85 C; a short of pin 1 to GND draws 10.5 mA, 36 mW [calc]. Re-calculate from the button's datasheet. JLC C23138 (Basic)"}
  R1702: {role: "LED series resistor footprint, cathode to FET drain", value: "0R 0603", pins: [1, 2], note: "PROVISIONAL: all of the LED resistance is in R1701 so that it also limits a harness short; this footprint takes part of it if the button's LED needs a different split. JLC C21189 (Basic)"}
```
**Unverified / needed.** The button part number and its datasheet (LED VF, rated current, built-in resistor or not, pinout). The minimum VF at low current (the sheet gives limits at 20 mA only; 1.65 V is my extrapolation). A resistor datasheet for the 0603 power rating.

## 4. F201: PV fuse

**What is open** (block note, `connectors.md` 10.3, `pv_input.md` section 6): (a) a soldered fuse, not field replaceable, "must be a conscious decision"; (b) interrupting rating 50 A at 125 V DC; (c) the dimensions page was not read. No DECISIONS.md entry settles it.
**Candidates on file:**

| Part | Type | Voltage rating; 52 V cold; 87.1 V clamp | Interrupting, DC | Continuous at 7.3 A | Size / fit | Stock | Source |
|---|---|---|---|---|---|---|---|
| **Littelfuse 0451010.MRL, 10 A** | SMD, very fast | 125 V; 42 %; 70 % | 50 A at 125 V DC, 400 A at 32 V DC | 73 % of 10 A; but 101 % of the maker's allowance at 70 C (10 A x 0.75 x 0.96 = 7.2 A); 83 % at the 6 A string Isc | 6.10 x 2.69 x 2.69 mm; machine placed | C44479, Extended, 16,199 | F451 p.2, p.3, p.4; `fuses_lowprofile.md` section 4 |
| Littelfuse 0451012.MRL, 12 A | SMD | 65 V; 80 %; **134 %** | 150 A at 65 V DC (as printed for the 12 to 20 A rows) | 84 % of 8.64 A | same body | C99549, 968 (snapshot, not in the live JLC lookup) | F451 p.2 |
| Littelfuse 0997010 MINI 58 V, 10 A | blade in holder | 58 V; **90 %**; 150 % | 1000 A at 58 V DC | 78 % at 70 C | stands 15.15 to 16.3 mm against the 15.6 mm lid | C207026, 4,070 (2026-11-29) | `connectors.md` 10.1, 10.2 |
| Littelfuse 0891010 LP MINI 58 V, 10 A | blade in Keystone 3557-2 | 58 V; **90 %**; 150 % | 1000 A at 58 V DC | 78 % | 8.4 to 15.0 mm; holder hand-fitted | C3661987, 1,335 | `fuses_lowprofile.md` section 2 |
| Littelfuse 0477010.MXP 5x20, 10 A | time-lag cartridge in Keystone 3517 clips | 400 V DC; 13 %; 22 % | 500 A at 400 V DC (as printed) | re-rating curve not read; carries 150 % for 30 min or more | about 8.7 mm; clips hand-fitted, not in the JLC lookup | C187639, 717 | `fuses_lowprofile.md` section 5 |
| Littelfuse 0456 series | SMD | 125 V | 300 A at 100 V DC | no 10 A part: starts at 20 A | | | `connectors.md` 10.3 |

**Recommendation: keep 0451010.MRL.** It is the only candidate on file that meets the 80 % voltage rule (rating >= 65 V) with margin, stays inside its voltage rating at the 87.1 V clamp, is machine-placed, and has its whole datasheet on file. The two blade fuses fail the voltage rule; the 12 A NANO2 is at exactly 80 % and under its rating at the clamp; the 5x20 is the only field-replaceable part that passes on voltage, at the cost of hand-fitted clips and a very slow characteristic.
Three things the owner must accept with it, stated plainly:
1. Soldered: a blown PV fuse is a board repair.
2. **At 7.3 A it is 1 % over Littelfuse's own continuous allowance at 70 C** (25 % standard derating plus the re-rating curve, F451 p.3; the same arithmetic that rejected this fuse for the battery in `fuses_lowprofile.md` section 4). The string cannot deliver more than about 6 A (D-004), which is 83 % of that allowance; 7.3 A is the charger's input-limit maximum, not a current the string reaches. The block note's "7.3 A is 73 % of 10 A" is true against the project's 80 % rule only.
3. A 10 A fuse is never opened by a 6 A string (block note), so with a shorted TVS the fuse does not clear the fault from the PV side (`pv_input.md` section 6 says it does). It only opens on current from the battery side, a path `pv_input.md` section 4 argues is blocked. A back-feed fault would be at battery voltage (14.6 V at most), where this fuse interrupts 400 A, not 50 A [inference from the two rating rows, F451 p.2].
**Proposed block line (B02_pv_input.yaml), to apply only with a DECISIONS.md entry; until then the "STILL OPEN FOR DECISION" text and the R8 finding should stay:**
```yaml
  F201: {role: "PV fuse 10 A, DC rating >= 65 V", part: 0451010.MRL, lcsc: C44479, value: "10 A, 125 V, NANO2 451 series, SMD, 5.6 mohm cold", pins: [1, 2], ds: state/datasheets/connectors.md,
         note: "DECIDED <D-0xx, date> (was F-31, open): connectors.md slot 10.3 (F451 p.1, p.2). Soldered: not field replaceable, accepted. 125 V: 52 V is 42 %, the 87.1 V clamp 70 %. Interrupting 50 A at 125 V DC, 400 A at 32 V DC (F451 p.2). Continuous: 7.3 A is 73 % of 10 A but 101 % of Littelfuse's allowance at 70 C (10 x 0.75 x 0.96 = 7.2 A, F451 p.3; fuses_lowprofile.md section 4); the 6 A string (D-004) is 83 % of it: accepted on the string current. A 10 A fuse is never opened by the 6 A string itself. Body 6.10 +/-0.20 x 2.69 +/-0.25 x 2.69 +/-0.25 mm, end caps 1.45 mm; recommended pads 1.96 x 3.15 mm, 2.95 mm apart, 6.86 mm over the pads (F451 p.4, read on the rendered page 2026-12-01). JLC Extended, stock 16,199 (2026-12-01)"}
```
**Unverified.** The pad drawing: 6.86 and 3.15 were read on a 300 dpi crop; 1.96 (pad length) and 2.95 (gap) from the text layer and a low-resolution render, cross-checked by 2 x 1.96 + 2.95 = 6.87 [calc]: re-read on a full render before the footprint is drawn. The 96 % re-rating at 70 C is a curve reading from `fuses_lowprofile.md`, not re-read. 477-series re-rating curve never read. No datasheet is missing for the recommended part.

## 5. J201: Molex 39-30-1060, `lcsc: TBD`

**Finding. No supplier number exists in the repo and none was found live.** `connectors.md` section 15 ("no LCSC code or stock figure found"), `OPEN_PARTS.md` lines 200 and 401 (NOT FOUND under five spellings), `state/stock/` (no entry). Live on 2026-12-01 with Copper `parts_search` (JLC assembly stock + jlcsearch), `in_stock=false`: "39-30-1060", "39301060", "0039301060", "Molex 5569-06A2 Mini-Fit Jr 2x3 right angle header": no match. LCSC's own retail search refused a scripted query (Access Denied): NOT CHECKED there.
So JLC cannot assemble it from its own stock: hand-fitted, or bought elsewhere and consigned. The 2- and 4-circuit parts of the family have LCSC numbers (C240832, C293510) but are not in the JLC assembly lookup either (`OPEN_PARTS.md` line 201).
**Proposed block line:** no change that the data supports. `lcsc: TBD` can only become a number if someone finds one by hand on lcsc.com. If the coordinator and owner accept "confirmed absent" as the answer (the checker fails only on the literal `TBD`), the field would read:
```yaml
  J201: {..., lcsc: "none: hand-fitted, bought from a distributor (not in the JLC assembly lookup or jlcsearch, 2026-12-01; LCSC retail not checked)", ...}
```
That is a wording decision about rule R8, not a data fix: I do not recommend it without the owner's word (CON-013 is about exactly this).
**Unverified.** LCSC retail catalogue; distributor stock (Mouser / Digi-Key) never checked.

## 6. C801, C803: 4.7 uF 0402 6.3 V X5R at 3.47 V (55 %)

**What the maker requires.**
- VREG_VIN (C801 = HW C6): "A 4.7 uF capacitor should be connected between VREG_VIN and ground close to the chip's VREG_VIN pin" (DS p.402); "CIN should be at least 4.7 uF and have a maximum parasitic resistance of 50 mohm" (DS p.413).
- VREG_AVDD (C803 = HW C9): "an RC filter of 33 ohm and 4.7 uF is adequate" (HW p.8); "must be RC filtered as per Figure 25" (DS p.412).
- Parts list: "C6, C7, and C9 - 4.7 uF (0402, 1005 metric)" (HW p.8); schematic values 4.7 uF 0402 6.3 V X5R 20 % (HW p.21, p.23, `rp2350_minimal_design.md` 2.2). No minimum effective capacitance, no DC-bias figure and no manufacturer part number is given in either document. (For C802, not failing: "COUT must be 4.7 uF +/-20 %", 250 mohm, 6 nH maximum, DS p.413.)
**Part available.** Samsung CL05A475MP5NRNC, 4.7 uF 10 V X5R 20 % 0402: JLC C23733, **Basic, assembly stock 4,589,610** (live 2026-12-01). `OPEN_PARTS.md` line 272 already maps C801, C802, C803, C806 to this number; only the block text still says 6.3 V. Other 10 V 0402 X5R parts in stock: Murata GRM155R61A475KEAAD C77004 (123,250), TDK C1005X5R1A475KTJ00E C342983 (95,271). 0603 16 V X7R: Murata GRM188Z71C475KE21D C389010 (83,036, Extended; already used at C1216).
**Voltage rule.** 3.47 V / 10 V = 34.7 % [calc]: passes the 50 % rule.
**DC bias of the proposed part** (Samsung web datasheet, DCBias curve, typical, 25 C, 1 kHz, 1.0 V signal; `cl05a475mp5nrnc.md`): -63.2 % at 3.30 V and -65.3 % at 3.47 V, so **1.73 uF and 1.63 uF remain of 4.7 uF** [calc], 1.3 to 1.4 uF with the -20 % tolerance. At 1.1 V (C802, C806): -17.3 %, 3.89 uF. ESR about 5 mohm at 1 to 3 MHz (typical). DC bias of the 0603 16 V X7R alternative: NOT ON FILE.
**Recommendation: change the part, no exception needed for the voltage rule.** Same footprint and value as the reference design, Basic part, so the "exactly the HW reference" layout stays.
```yaml
  C801: {role: "VREG_VIN input capacitor (HW C6)", value: "4.7 uF 0402 10 V X5R 20%", part: CL05A475MP5NRNC, lcsc: C23733, pins: [1, 2], ds: state/datasheets/cl05a475mp5nrnc.md, note: "10 V instead of the guide's 6.3 V (HW p.21, p.23) for the 50 % rule: 3.47 V = 34.7 %. DS p.402, p.413: CIN at least 4.7 uF, 50 mohm max. Typical capacitance left at 3.3 V: 1.73 uF (-63.2 %, Samsung DC-bias curve; cl05a475mp5nrnc.md concern 1): the guide gives no effective minimum. JLC Basic, stock 4,589,610 (2026-12-01)"}
  C803: {role: "VREG_AVDD filter capacitor (HW C9)", value: "4.7 uF 0402 10 V X5R 20%", part: CL05A475MP5NRNC, lcsc: C23733, pins: [1, 2], ds: state/datasheets/cl05a475mp5nrnc.md, note: "as C801. HW p.8: 33 ohm and 4.7 uF. With 1.73 uF left at 3.3 V the R801 / C803 corner is about 2.8 kHz instead of 1.0 kHz nominal [calc]"}
```
C802 and C806 (same value, on 1.1 V, not failing) should take the same part so the BOM keeps one 4.7 uF line; whether passives in the blocks carry `part` / `lcsc` / `ds` fields is the coordinator's format choice (the other capacitors carry only `value`).
**For the owner, not a blocker for the rule:** the real capacitance at VREG_VIN is about a third of the "at least 4.7 uF" the datasheet asks, if that figure means effective capacitance. The reference boards use the same class of part, so copying them is the maker's own practice, but nothing on file proves the regulator's margin with it. A second 4.7 uF at VREG_VIN, or leaning on C818 (10 uF 0805 16 V) placed close, would be the cautious answer; it changes the copied layout, so it is a decision.
**Unverified.** The curve is typical, 25 C; no guaranteed minimum under bias; ESL not given; X5R ends at 85 C. The bias curve of the 6.3 V part the guide uses is not on file.

## 7. `state/calcs/trace_widths.py` -> `.md` (edited and re-run)

Removed: "Starlink boost input 7.5 A" and "Starlink 30 V rail 2.2 A" (D-022). Added: the Starlink path at 5.00 A continuous and at the 10.4 A breaker maximum, the 12 A load bus (VLOAD, HUB_LD_SRC), and a row for every `i` in `_shared.yaml` and the block nets that had none (10, 8.5, 8.2, 7.3 battery lead, 7.0 ports, 6.3, 3.7, 0.57, 0.5, 0.3, 0.2, 0.16, 0.07, <= 0.01). The 15 A row was there and now names its nets. Formula untouched (IPC-2221B, 20 C rise); the header says it is still IPC-2221 and the IPC-2152 check is owed. Widths under 1 mm now print to 0.01 mm (they printed as "0.0 mm").

| Net class | Current | Outer 1 oz | Outer 2 oz | Inner 0.0152 mm |
|---|---|---|---|---|
| VBAT bus: VBAT_SYS, BAT_BANK, GND | 15 A | 8.3 mm | 4.1 mm | 50 mm |
| Load bus: VLOAD, HUB_LD_SRC | 12 A | 6.1 mm | 3.0 mm | 36 mm |
| Battery A lead to hub (old row) | 7 A | 2.9 mm | 1.4 mm | 17 mm |
| Battery A lead: BATA_P | 7.3 A | 3.1 mm | 1.5 mm | 18 mm |
| Battery A after the fuse: BATA_F, HUB_RB_SRC | 10 A | 4.7 mm | 2.4 mm | 28 mm |
| B port, each (earlier upper bound) | 12 A | 6.1 mm | 3.0 mm | 36 mm |
| B port, each: P1 / P2 nets | 7 A | 2.9 mm | 1.4 mm | 17 mm |
| Charger output to hub (SPEC ceiling) | 8 A | 3.5 mm | 1.7 mm | 21 mm |
| Charger output: CHG_OUT, CHG_BAT | 8.5 A | 3.8 mm | 1.9 mm | 23 mm |
| Charger switch nodes (rms) | 8.2 A | 3.6 mm | 1.8 mm | 22 mm |
| Charger switch nodes and inductor (saturation) | 13.2 A | 6.9 mm | 3.5 mm | 41 mm |
| PV input | 7.3 A | 3.1 mm | 1.5 mm | 18 mm |
| **Starlink path, continuous** | **5 A** | **1.8 mm** | **0.91 mm** | **11 mm** |
| **Starlink path, breaker maximum** | **10.4 A** | **5.0 mm** | **2.5 mm** | **30 mm** |
| Load bus to Pi buck | 2.7 A | 0.78 mm | 0.39 mm | 4.6 mm |
| Pi buck switch node (peak) | 6.3 A | 2.5 mm | 1.2 mm | 15 mm |
| Pi 5.1 V rail | 5 A | 1.8 mm | 0.91 mm | 11 mm |
| Spare output, each (old 3.4 A / block 3.7 A) | 3.4 / 3.7 A | 1.1 / 1.2 mm | 0.53 / 0.60 mm | 6.4 / 7.2 mm |
| AM_VBUS | 0.57 A | 0.09 mm | 0.05 mm | 0.54 mm |
| AON_SW | 0.5 A | 0.08 mm | 0.04 mm | 0.45 mm |
| CHG_VIN_DAMP | 0.3 A | 0.04 mm | 0.02 mm | 0.22 mm |
| MCU_DVDD, MCU_VREG_LX | 0.2 A | 0.02 mm | 0.01 mm | 0.13 mm |
| ENV_3V3 | 0.16 A | 0.02 mm | 0.01 mm | 0.09 mm |
| +3V3_AON | 0.15 A | 0.01 mm | 0.01 mm | 0.09 mm |
| CHG_REGN, CHG_DRV_SUP, AON_VIN, AON_PV_K | 0.07 A | 0.01 mm | 0.00 mm | 0.03 mm |

**Open.** IPC-2152 check still owed. Three rows are kept from the earlier revision next to the block figure that supersedes them (battery A 7 A, B port 12 A, spare 3.4 A, charger 8 A): the owner of the calc should delete them once nothing cites them. VLOAD's 12 A is "not re-derived" for the Starlink let-through (`_shared.yaml` note): 10.4 A plus the 2.7 A Pi buck input is 13.1 A [calc], above the 12 A row. The 14.6 A / 1.61 ms fast-trip case has no row (not steady state). `B02_pv_input.yaml` TP203 cites "the PV input 7.3 A row": still there, 3.1 mm.
