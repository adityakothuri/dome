# DS230S-48DC, part number 390411 (CITEL) : external DC surge arrester at the PV cable entry (candidate, not chosen)

Sources (two PDFs, both CITEL documents):
- [A] `refs/datasheets/citel_ds230s_48dc.pdf`: CITEL Inc. (Miramar FL) one-page sheet "DS230S-48DC", footer "20240521 - Document subject to change without notice", 1/1. Downloaded 4 Dec 2026 from a distributor mirror https://cdn.eicom.ru/media/PDF24/1109479.pdf (Mouser's copy and citel.us refused automated fetch).
- [B] `refs/datasheets/citel_ds2x0_dc_series.pdf`: CITEL (Sevres, France) "Data Sheet DC power surge protector DS2x0-xxDC series", document F101101E, 12 pages; pages 1 to 2 cover the DS230-48DC. **This copy carries a Vietnamese distributor's overprint (ple.vn) in the footer**; downloaded 4 Dec 2026 from https://www.ple.vn/images/virtuemart/datasheet-2/citel-ds240-dc-cate.pdf. The technical text matches a CITEL layout but the copy is not from CITEL's own site.
Every fact below carries [A] or [B] and its page. Nothing here is from memory. [calc] marks my arithmetic.

## 1. Package and ordering
- DIN rail, MOV technology, thermoplastic UL94-V0, weight 0.30 lb, part number 390411 [A p.1]. Pluggable module, symmetrical rail, 2 mechanical disconnection indicators; "S" = remote signalling changeover contact [B p.2]. DS230-48DC without S is part number 390401 [B p.2].
- Spare part listed as **"DSM220-12DC"** [A p.1]; the series sheet names replacement modules "DSM2x0-xxDC" [B p.2]. A 12 V module would be wrong for a 48 V unit: probable error in [A], must be confirmed with CITEL.
- Dimensions: "see diagram" [A p.1]; 18 mm wide, 90 mm tall, 67 mm deep [B p.1, read from the drawing].

## 2. Terminals
+, -, ground, and remote contact 11 / 12 / 14 [B p.1 diagram]. Network configuration 2W+G [A p.1]. Wire: screw terminal 8 to 12 AWG, terminal blocks 6 AWG [A p.1]; 1.5 to 10 mm2 active wires, 2.5 to 25 mm2 ground [B p.2].

## 3. Ratings
| Parameter | [A] DS230S-48DC (UL style) | [B] DS230-48DC (IEC style) |
|---|---|---|
| Nominal voltage | 48 V DC | Un 48 Vdc |
| Max. continuous voltage | **MCOV 65 / 65 / 65 V** (modes DC+-DC-, DC+-G, DC--G) | **Uc 65 Vdc**; 50 Vac |
| Ucpv | NOT IN DATASHEET | NOT IN DATASHEET (the 75 V and higher models list Ucpv [B p.3 on], the 48 V model does not) |
| Protection modes | **DC+ to DC-, DC+ to G, DC- to G**; "Common mode / Differential mode" | diagram: varistors, thermal fuses [B p.1] |
| Nominal discharge current In | 10 kA (15 impulses 8/20 us, UL) | 15 kA |
| Imax 8/20 us | 30 kA | 30 kA |
| Iimp | NOT IN DATASHEET | NOT IN DATASHEET |
| Protection level | **MLV DC 710 / 540 / 560 V** (DC+-DC- / DC+-G / DC--G; test current not stated) | **Up 300 V at In**; **residual voltage 230 V at 3 kA**; mode not stated |
| Response time | NOT IN DATASHEET | NOT IN DATASHEET |
| SCCR / backup fuse | SCCR n/a; fail-safe "disconnection via fuse-link" | 20 A gG "if necessary"; internal thermal disconnectors |
| Standards | UL1449 5th ed. Type 4CA, UL Recognized E326289; IEC 61643-11 | IEC/EN 61643-11 Test Class II; UL1449 3rd ed. Type 4, Type 2 location |

## 4. Operating conditions
Ambient -40 to +85 C [A p.1, B p.2]. NEMA 2 (IP20) [A p.1]; IP 20 [B p.2]. Warranty 10 years [A p.1].

## 5. Values for the coordination calc
The only candidate with a residual voltage below In: 230 V at 3 kA and 300 V at 15 kA [B p.2] (mode not stated; for the US sheet the line-to-line MLV is 710 V [A p.1]). The two sheets disagree by more than 2x for the line-to-line figure; the conservative reading for Dome A is 710 V line to line. V-I curve below 3 kA: NOT IN DATASHEET. Leakage for the 48 V model: NOT IN DATASHEET.

## 6-8. Not applicable.

## 9. Installation guidance
Lead length, PE conductor size: NOT IN DATASHEET.

## 11. CONCERNS for Dome A
1. **Not PV-rated:** IEC 61643-11 and UL 1449 Type 4CA only; no IEC 61643-31 or Ucpv for the 48 V model. The fail-safe is a fuse link and a thermal disconnector; whether it can break a PV string's DC current is NOT IN DATASHEET.
2. Line-to-line protection level 300 V at In [B] or 710 V MLV [A]: 3.5 to 8.4 x the 85 V charger abs max [calc].
3. Spare-part code "DSM220-12DC" [A] looks wrong for a 48 V unit.
4. Series sheet [B] is a distributor-overprinted copy.
5. UC 65 V is 1.25 x the 52 V cold Voc [calc], above the 59.1 V hot-plug ring.

## 12. NOT IN DATASHEET
Ucpv; Iimp; response time; leakage; V-I curve below 3 kA; floating-PV statement; lead length; PE conductor size; price and stock (not checked).
