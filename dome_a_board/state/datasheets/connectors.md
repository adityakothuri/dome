# Board connectors and fuse holders (Molex, JST and others) : blocks B2, B3, B4, B9, B10, B12 to B18, every wire that leaves the board

Every fact below carries the page of a document that was downloaded and read as (file p.N). Nothing here is from memory.
Where a drawing's text layer was scrambled the page was rendered and read as an image; those are marked "(image)".

## 0. Sources (all in `refs/datasheets/`, text in `refs/datasheets/txt/`)

| Short name | File | Document, revision, date |
|---|---|---|
| MF-PS | `molex_ps-5556-001-001_minifit.pdf` | Molex PS-5556-001 Mini-Fit Jr product specification, rev H2, 2026/06/22, 23 sheets |
| HCS-PS | `molex_ps-45750-001-001_minifit_plus_hcs.pdf` | Molex PS-45750-001 Mini-Fit Plus HCS product specification, rev D2, 2026/03/24, 26 sheets |
| MF-RA | `molex_sd-5569-002_minifit_ra_header.pdf` | Molex 55690002-SD "Mini-Fit Jr right angle header assemblies with mounting pegs", rev A, 2018/02/22, 4 sheets (LCSC's datasheet for C293510 / C240832) |
| MF-REC | `molex_sd-5557_minifit_receptacle.pdf` | Molex 5557 dual row receptacle housing 2-24 ckt sales drawing (fetched as 039012060_sd.pdf), 2 sheets |
| MF-TERM | `molex_sd-5556_minifit_terminal.pdf` | Molex 55560000-SD Mini-Fit Jr overall tin female crimp terminal, rev A3, 2021/04/14, 2 sheets |
| HCS-TERM | `molex_sd-45750_hcs_terminal.pdf` | Molex 45750 Mini-Fit Plus HCS female crimp terminal sales drawing (fetched as 457501111_sd.pdf), 2 sheets |
| MF-AS | `molex_as-5557-001-001.pdf` | Molex AS-5557-001 (1 page) |
| MF-FAM | `molex_minifit_family_overview.pdf` | Molex Mini-Fit family overview brochure, 11 pages |
| UF3-PS | `molex_ps-43045-001_microfit.pdf` | Molex PS-43045-001 Micro-Fit 3.0 product specification, rev R, 2025-11-14, 24 sheets |
| UF3-RA | `molex_sd-43045_microfit_ra_header.pdf` | Molex SD-43045-001 Micro-Fit 3.0 dual row right angle thru hole header, rev H1, 2024/09/27, 2 sheets |
| UF3-V | `molex_sd-43045_microfit_vert_header.pdf` | Molex 43045 vertical header drawing (fetched as 430450212_sd.pdf), 1 sheet |
| UF3-REC | `molex_sd-43025_microfit_receptacle.pdf` | Molex 43025 Micro-Fit 3.0 receptacle housing drawing (fetched as 430250400_sd.pdf), 1 sheet |
| UF3-TERM | `molex_sd-43030_microfit_terminal.pdf` | Molex 43030 Micro-Fit 3.0 female crimp terminal drawing (fetched as 430300001_sd.pdf), 1 sheet |
| MEGA-PS | `molex_ps-76823-100-001_megafit.pdf` | Molex PS-76823-100 Mega-Fit product specification, rev E, 2025/9/30, 25 sheets |
| MEGA-RA | `molex_sd-76825-0100_megafit_ra_header.pdf` | Molex SD-76825-0100 Mega-Fit right angle header 2-12 ckt, rev F4, 2026/03/25, 4 sheets |
| MEGA-V | `molex_sd-76829-0100_megafit_vert_header.pdf` | Molex SD-76829-0100 Mega-Fit vertical header 2-12 ckt top latch, rev E3, 2025/11/25, 4 sheets |
| MEGA-REC | `molex_sd-170001_megafit_receptacle.pdf` | Molex 170001 Mega-Fit receptacle housing drawing (fetched as 1700010102_sd.pdf), 4 sheets |
| MEGA-AS | `molex_as-76823-100-001_megafit.pdf` | Molex AS-76823-100 Mega-Fit application specification, 7 sheets |
| GH | `jst_gh.pdf` | JST GH connector catalogue sheet (eGH.pdf), 6 pages |
| VH | `jst_vh.pdf` | JST VH connector catalogue sheet (eVH.pdf), 6 pages |
| USBC-RA | `usbc_type-c-31-m-12.pdf` | HRO (Korean Hroparts) TYPE-C-31-M-12 drawing, rev A, 2020.12.08, 1 sheet |
| USBC-V | `usbc_shouhan_16p_lth6.8.pdf` | SHOU HAN "TYPE-C 16P LTH6.8" drawing, ver A, 07/19'21, 7 pages (only sheet 1 read) |
| COIN | `myoung_bs-08-b2aa002.pdf` | MYOUNG BS-08-B2AA002 (BS-2032-8K SMT) drawing, rev A/0, 2017-06-28, 1 sheet |
| F456 | `littelfuse_456.pdf` | Littelfuse NANO2 456 series datasheet, revised 04/27/16, 4 pages |
| F451 | `littelfuse_451_453.pdf` | Littelfuse NANO2 451/453 series datasheet, revised 06/15/17, 5 pages |
| F58 | `littelfuse_mini_0997.pdf` | Littelfuse "MINI blade fuses rated 58V" (0997 series) datasheet, 2 pages |
| F32 | `littelfuse_mini_0297.pdf` | Littelfuse "MINI blade fuses rated 32V" (0297 series) datasheet, 2 pages |
| CLIP | `keystone_3557.pdf` | Keystone 3557 "low profile universal PC auto fuse clip" drawing, rev C, 1 sheet |
| XF | `xfcn_xf-508p.pdf` | XFCN XF-508P-B-B "mini auto fuse holder" drawing, rev A1, 2023.11.25 |
| ATS-0900 | `molex_ats-638190900.pdf` | Molex ATS-638190900 hand crimp tool spec sheet, 01-24-08, 9 pages |
| ATS-1000 | `molex_ats-638191000.pdf` | Molex ATS-638191000 hand crimp tool spec sheet, 12-07-07, 8 pages |
| ATS-0000 | `molex_ats-638190000.pdf` | Molex ATS-638190000 hand crimp tool spec sheet, 10-11-07, 8 pages |

Stock sources, all queried 2026-11-29:
- "stock_q" = `python3 scripts/stock_q.py` (Copper parts provider, live JLC assembly catalogue).
- "jlcsearch" = public mirror of the JLCPCB parts catalogue (jlcsearch.tscircuit.com), a snapshot, can lag by days.
- "LCSC" = LCSC product API stock figure (LCSC warehouse, not the JLC assembly library).
- IMPORTANT: `stock_q` returned NOT FOUND for every Molex part number and LCSC code tried (39301060, 39301020, 39301040, 768250002, 430450200, 430450400, 430451400, C293510, C240832, C586017, C122413, C122431, C277677, C587604). The same parts do appear in jlcsearch and on LCSC. Treat every Molex through-hole header as "LCSC stock yes, JLC assembly availability unconfirmed" until someone checks the JLC parts page by hand (CON-013).

## 0.1 Mechanical limits used for every verdict (from the coordinator, 2026-11-29)

| Limit | Value |
|---|---|
| Height above the board, everywhere | 15.6 mm usable (16.1 mm to the lid) |
| Room past the board edge for mated plug + wire, bottom edge | 19.0 mm |
| Same, top edge | 22.2 mm |
| Same, battery-side long edge | 3.5 mm |
| Same, wall-side long edge | 8.8 mm |

"Wire bend" below: Molex gives no bend radius in the documents read. The only maker number found is the minimum free (undressed) wire length "T" behind a Mini-Fit receptacle: 12.7 mm for 2 to 6 circuit dual row housings (HCS-PS p.21). That number is used as the wire allowance for Mini-Fit; for other families the allowance is stated as an assumption each time.

---

## Slot 1. Battery A input: Mini-Fit Jr 2x3 (6 circuit) right-angle header

Use: pack has six leads: discharge pair 18 AWG (7 A max), charge pair 18 AWG (3.4 A max), fuel-gauge pair 26 AWG. One lead per circuit, no paralleling.

### 1.1 Parts and ordering
| Item | Part | Evidence |
|---|---|---|
| Board header, right angle, pegs, tin, 94V-2 natural, 6 ckt | Molex 39-30-1060 (eng. no. 5569-06A2) | MF-RA p.2 chart |
| Same, 94V-0 | 39-30-0060 (5569-06A2-210) | MF-RA p.2 |
| Same, 30 u" select gold | 39-30-1061 (94V-2), 39-30-1062 (94V-0) | MF-RA p.2 |
| Mating receptacle housing, dual row 6 ckt | Molex 5557 series, 39-01-2060 (LCSC C234184, LCSC stock 11,110) | MF-REC p.1 (series, dims); part number from the LCSC listing |
| Terminal for the four 18 AWG leads | 5556 brass tin, 18-24 AWG, insulation dia 1.3-3.1 mm: 39-00-0038 (chain, 5556T), 39-00-0039 (loose, 5556TL) | MF-TERM p.2 (image) |
| Terminal for the two 26 AWG leads | 5556 brass tin, 22-28 AWG, insulation dia 0.9-1.8 mm: 39-00-0046 (chain, 5556T2), 39-00-0047 (loose, 5556T2L) | MF-TERM p.2 (image) |
| Phosphor bronze versions | 18-24: 39-00-0059 / -0060; 22-28: 39-00-0065 / -0066 | MF-TERM p.2 (image) |
| Higher-current terminal (Mini-Fit Plus HCS), 18-20 AWG tin | 45750-1111 (chain), 45750-1112 (loose). HCS has NO 26 or 28 AWG terminal: range is 16 to 24 AWG only | HCS-TERM p.1, HCS-PS p.6, p.8 |

Header through-hole, right angle. Pitch 4.20 mm both ways (MF-RA p.1 image). Housing nylon PA66, terminal brass, tin over nickel (MF-RA p.1 notes 1, 2).

### 1.2 Pin numbering as drawn (MF-RA p.1 image, MF-REC p.1 image)
- Header, viewed into the mating face with the board at the bottom: circuit 1 is the bottom-row (board-side) pin at the RIGHT end; numbers run right to left along the bottom row (1, 2, 3), then the top row starts again at the right (4, 5, 6). "LAST CKT" is top-left. The latch rib is on top (away from the board).
- Hole pattern viewed from the component side: the row of holes nearest the mounting pegs (nearest the mating face) holds circuits 1..3; the row 5.50 mm further back holds circuits 4..6 (drawn as "CKT #1" on the front row and "CKT #6" on the back row of the 10-circuit example).
- Receptacle (wire side housing) has the circuit numbers moulded on it: 1..N/2 on the row away from the latch, N/2+1..N on the latch row (MF-REC p.1 image, 10 ckt shown: 1-5 and 6-10).

| Ckt | Row | Planned use on Dome A | Wire |
|---|---|---|---|
| 1 | bottom (board side) | PACK- discharge return | 18 AWG |
| 2 | bottom | PACK- charge return | 18 AWG |
| 3 | bottom | fuel gauge - | 26 AWG |
| 4 | top (latch side) | PACK+ discharge | 18 AWG |
| 5 | top | PACK+ charge | 18 AWG |
| 6 | top | fuel gauge + | 26 AWG |
(The assignment is a proposal; only the numbering scheme is from the drawing.)

### 1.3 Ratings
| Item | Value | Source |
|---|---|---|
| Voltage | 600 V AC RMS or 600 V DC max (UL 1977 basis) | MF-PS p.7 |
| Current, brass terminal, 18 AWG, 4-6 circuit housing | 8 A | MF-PS p.8 Table 3 |
| Current, brass, 18 AWG, 2 and 3 circuit | 9 A | MF-PS p.8 |
| Current, brass, 26 AWG, 4-6 circuit | 2 A | MF-PS p.8 |
| Current, phosphor bronze, 18 AWG, 4-6 circuit | 7 A | MF-PS p.8 |
| Current, HCS terminal, wire-to-board, 18 AWG, dual row 6 or 8 circuit | 8.5 A | HCS-PS p.9 |
| Basis of all the above | 30 C rise over ambient, all circuits powered, "guideline"; de-rate for ambient, PCB copper, nearby heat | MF-PS p.8, HCS-PS p.9 |
| Operating temperature, "formed brass" terminal type | -40 to +80 C, INCLUDING the 30 C rise at rated current | MF-PS p.9 |
| Operating temperature, "solid brass" and phosphor bronze | -40 to +105 C including the 30 C rise | MF-PS p.9 |
| Operating temperature, HCS, tin, standard nylon housing | -40 to +105 C including 30 C rise | HCS-PS p.12 |
| Field life basis | 65 C for 3 years (Mini-Fit Jr); 65 C for 10 years (HCS) | MF-PS p.9, HCS-PS p.12 |
| Durability, HCS | tin 100 cycles, gold 250 cycles | HCS-PS p.12 |
| Contact resistance | 10 milliohms initial | MF-PS p.10 |
| Wave solder | headers with mounting pegs: 240 C max for every plating type | MF-PS p.20 (section 9.2) |
| Current sharing | "PARTS ARE NOT DESIGNED FOR CURRENT SHARING" (header) and "PART IS NOT DESIGNED FOR CURRENT SHARING" (receptacle) | MF-RA p.1 note 10, MF-REC p.1 note 7 |
| Hot plugging | "Connectors are not to be mated and unmated while circuits are live" | MF-RA p.1 note 9, MF-REC p.1 note 8 |

80% rule at 18 AWG, 6 circuit housing:
- standard brass 5556: 8 A x 0.8 = 6.4 A. Discharge circuit at 7 A = 87.5% of rating: OVER the 80% rule. Charge circuit 3.4 A = 42%: fine. 26 AWG at 2 A x 0.8 = 1.6 A: fine for a fuel-gauge signal.
- HCS 45750 on the four 18 AWG circuits: 8.5 A x 0.8 = 6.8 A. Discharge at 7 A = 82%: still 0.2 A over the rule. HCS cannot crimp the 26 AWG pair, so circuits 3 and 6 would use standard 5556 22-28 AWG terminals in the same housing (the 5557 housing accepts both: MF-REC p.1 note 6).
- Which header pins are "formed" and which "solid" is not stated on MF-RA for 39-30-1060: so the +80 C limit must be assumed. At 45 C ambient plus the 30 C rise at full rating that is 75 C, 5 C under the limit.

Note on the old 4-circuit plan (kept for the record): 39-30-1040 with 2 pins per pole at 15 A total means 7.5 A per pin against 8 A (brass, 16 or 18 AWG, 4-6 ckt) = 94%, and the maker says twice that the parts are not designed for current sharing. That plan fails on both counts.

### 1.4 Mechanical (MF-RA p.1 image, MF-REC p.1 image)
| Item | Value |
|---|---|
| Header body height above board | 9.6 mm (.38), plus a 0.40 mm (.016) step drawn at the board line |
| Header body depth (front face to back) | 12.8 mm (.50) |
| Header width, 6 circuit ("A") | 13.8 mm; hole span "B" 8.4 mm |
| Holes | pins dia 1.80 +/-0.05 on 4.20 pitch, rows 5.50 +/-0.10 apart; front pin row 7.30 +/-0.08 behind the peg line; 2 pegs dia 3.00 +/-0.05; board 1.78 mm max thick |
| Tail length below seating plane | 3.6 +/-0.76 mm |
| Receptacle overall length | 19.6 mm (.77), of which the body behind the nose is 10.7 mm (.42) and latch arm 8.5 + 6.3 mm |
| Receptacle section | 9.6 mm (.38) tall body, 11.6 mm (.46) across including the latch flange |
| Mated length | NOT dimensioned on either drawing. Derived: the 8.9 mm nose (19.6 - 10.7) enters the header, so about 10.7 mm of receptacle stays in front of the header face |
| Wire allowance | 12.7 mm free wire "T" min for 2-6 circuit dual row (HCS-PS p.21) |

Verdicts:
- Height unmated 9.6 mm (10.0 with the step): fits 15.6 mm. Mated, the receptacle's largest section is 11.6 mm: fits.
- Right angle, length needed in front of the header mating face: about 10.7 mm receptacle body + 12.7 mm free wire = about 23.4 mm. That is MORE than the 19.0 mm (bottom edge) and 22.2 mm (top edge) allowances if the header face is flush with the board edge. It fits only if the header is set back from the edge by at least 4.4 mm (bottom) or 1.2 mm (top). It cannot go on either long edge (3.5 / 8.8 mm).
- The enclosure side's "about 32 mm past the edge" is the header depth plus the full receptacle (12.8 + 19.6 = 32.4 mm) measured from the BACK of the header, not from the board edge. From the header face the drawings give about 23.4 mm including wire.
- Vertical Mini-Fit Jr: the vertical header (series 5566) drawing was not obtained (NOT FOUND). Independent of its exact height, the receptacle alone leaves 10.7 mm above the header top plus wire, so with a header of about the same 12.8 mm mating depth the mated stack is at least 23.5 mm before any wire bend: does NOT fit 15.6 mm. The enclosure side's conclusion (vertical does not fit) is confirmed; their two numbers (12.8 and 19.6) match the right-angle header depth and receptacle length on the drawings read.

### 1.5 Stock (2026-11-29)
39-30-1060: stock_q NOT FOUND, jlcsearch NOT FOUND by part number. 39-30-1040 (C293510): LCSC 3,140. 39-30-1020 (C240832): LCSC 6,510. Receptacle 39-01-2060 C234184: LCSC 11,110. Terminals 39-00-0038 C164166: LCSC 399,250. HCS 45750-1111 C293560: LCSC 30,930; 45750-3111 C293561: jlcsearch 30,015.
The 6-circuit header's LCSC code and stock: NOT FOUND (see section "Stock still to confirm").

---

## Slot 2. Two B-pack (dock) ports: Mini-Fit Jr 2 circuit right-angle header with HCS terminals

Use: about 7.3 A continuous, 12 A hardware trip, 16 AWG harness, VBAT 9.2-14.6 V.

| Item | Part | Evidence |
|---|---|---|
| Board header, right angle, pegs, tin, 2 ckt | Molex 39-30-1020 (5569-02A2), LCSC C240832; 94V-0: 39-30-0020; gold: 39-30-1021 / -1022 | MF-RA p.2 |
| Receptacle housing 2 ckt | Molex 5557 series 39-01-2020 (jlcsearch C277599, 169,168) | MF-REC p.1; part number from the listing |
| Terminal, 16 AWG, HCS, tin | 45750-3111 (chain), 45750-3112 (loose); gold 45750-3211 / -3212 | HCS-TERM p.1 |
| Terminal, 16 AWG, standard brass tin | 39-00-0077 (chain), 39-00-0078 (loose), insulation dia 3.1 mm max | MF-TERM p.2 (image) |

Numbering (MF-RA p.1 image, 5569-02A2 view): the two circuits are stacked vertically. Circuit 1 is the BOTTOM pin (nearest the board), circuit 2 the top. In the hole pattern from the component side, circuit 1 is the hole nearer the single mounting peg (7.30 mm from it), circuit 2 is 5.50 mm further back. One peg only, dia 3.00.

| Ckt | Planned use | Wire |
|---|---|---|
| 1 (bottom) | PORT- (GND return through the shunt) | 16 AWG |
| 2 (top) | PORT+ (switched side of the port high-side switch) | 16 AWG |

Ratings:
| Item | Value | Source |
|---|---|---|
| Standard brass 5556, 16 AWG, 2 circuit | 9 A | MF-PS p.8 |
| HCS 45750 wire-to-board, 16 AWG, dual row 2 circuit | 12.5 A | HCS-PS p.9 |
| HCS wire-to-board, 18 AWG, 2 circuit | 10.5 A | HCS-PS p.9 |
| HCS is listed for use with right angle header series 5569 | yes | HCS-PS p.7 series table |
| HCS wire insulation dia, 16 AWG | 1.80 to 3.15 mm | HCS-PS p.8 |

80% rule: standard brass 9 x 0.8 = 7.2 A, which is 0.1 A UNDER the 7.3 A continuous need: not acceptable. HCS 12.5 x 0.8 = 10.0 A: 7.3 A continuous is 58%. The 12 A trip level is 96% of the HCS rating and 133% of the standard rating: acceptable only as a short fault level, never as a continuous level.

Mechanical: same body as slot 1 except width 5.4 mm (.21) and one peg (MF-RA p.1 image). Height 9.6 mm, depth 12.8 mm, about 23.4 mm needed in front of the header face (10.7 + 12.7). Same edge verdict as slot 1: bottom or top edge with set-back, not the long edges.

Mix-up: the two dock ports are the same part on purpose (interchangeable, same function). They differ from the battery header by circuit count (2 vs 6).

---

## Slot 3. PV input (up to 52 V cold Voc, 7.3 A, wants 14 AWG)

### 3.1 Which families take 14 AWG (from the documents read)
| Family | Wire range | Source | Takes 14 AWG |
|---|---|---|---|
| Mini-Fit Jr 5556 | 16 to 28 AWG | MF-PS p.5, p.7 | NO |
| Mini-Fit Plus HCS 45750 | 16 to 24 AWG | HCS-PS p.6, p.8 | NO |
| Micro-Fit 3.0 43030 | 18 to 30 AWG, 18 AWG insulation 1.85 mm max | UF3-PS p.5, p.7 | NO |
| JST VH | AWG 22 to 16 | VH p.1 | NO |
| Mega-Fit 76823 / 172063 | 16, 14, 12 AWG (14 AWG insulation 3.66 mm max) | MEGA-PS p.6 | YES |

Only Mega-Fit accepts 14 AWG among the families read.

### 3.2 Mega-Fit 2 circuit right-angle header, Molex 76825-0002
| Item | Value | Source |
|---|---|---|
| Part | 76825-0002, 2 ckt, tin, right angle, through hole. Dim A 8.35 mm, C 9.35 mm, D 3.60 mm | MEGA-RA p.4 chart, p.1 title |
| Correction to the lead | 76825 is the RIGHT-ANGLE header and 76829 is the VERTICAL header (the lead had them the other way round) | MEGA-RA p.1 title, MEGA-V p.1 title |
| Mates with | black header: receptacle series 170001 and 171692; non-black: 224983 | MEGA-RA p.1 note 5 |
| Receptacle | Molex 170001-0102 (2 ckt) | MEGA-REC (file fetched under that part number); jlcsearch C277680 |
| Terminal | series 76823 / 172063 female crimp terminal; exact order numbers per gauge NOT FOUND in the documents read | MEGA-AS p.1 |
| Pitch | 5.70 mm | MEGA-RA p.1 (image) |
| Voltage | 600 V AC RMS or 600 V DC max | MEGA-PS p.6 |
| Current, wire-to-board, 2 circuit, tinned wire | 12 AWG 23 A, 14 AWG 21 A, 16 AWG 17 A | MEGA-PS p.7 |
| Same, bare copper wire | 12 AWG 21 A, 14 AWG 19 A, 16 AWG 15 A | MEGA-PS p.7 |
| Temperature, tin | -40 to 105 C including T-rise | MEGA-PS p.10 |
| Durability | tin 25 mating cycles, gold 200 | MEGA-PS p.10 |
| Current interruption (170001 only) | 48 V AC/DC at 23 A, 250 cycles tested: so NOT rated to be unplugged live at 52 V | MEGA-PS p.10 |
| Contact resistance | 2 mOhm max initial | MEGA-PS p.11 |
| Polarisation | colour-coded polarisation variants exist (black, natural, red, blue, yellow) | MEGA-RA p.3 chart heading |

Numbering (MEGA-RA p.1 image, 76825-0006 shown): viewed into the mating face with the board at the bottom, CKT1 is bottom-right, the bottom row counts right to left, CKT4 is top-right (start of the top row). A "first circuit indicator" is moulded on the side of the housing and a "last circuit indicator" on top. For the 2-circuit part: one column, circuit 1 at the bottom (board side), circuit 2 on top (same scheme; the 2-ckt view itself is on sheet 2 as a hole pattern only).

Holes (MEGA-RA p.2 image): contact holes dia 1.80 +/-0.05, 5.50 mm between the two contact rows, peg holes dia 3.00 +/-0.05, keep-out zones drawn around the pegs. Board 1.58 to 2.36 mm thick. Exact x/y of every hole for the 2-ckt part must be taken from sheet 2 when the footprint is drawn (the 2CKT view carries 2.85, 4.18, 4.67, 7.30, 8.60, 22.80 mm dimensions).

Mechanical (MEGA-RA p.1 image):
| Item | Value |
|---|---|
| Header height unmated | 14.53 +/-0.50 mm (so up to 15.03 mm) |
| Header depth | 14.80 +/-0.50 mm, 21.94 mm REF including the tail bend |
| MATED height to the top of the board | 16.78 mm REF (no TPA), 16.81 mm REF (TPA-capable) |
| Mated length | 28.80 mm REF (30.40 mm REF with TPA) |
| Placement rule | header within 15.1 mm max of the PCB edge for 2 circuit (20.6 mm for 4 to 12) to avoid the receptacle hitting the board | MEGA-RA p.1 note 8 |
| Free wire "T" | 12.7 mm min for 2 circuit | MEGA-AS p.5 |

Verdict: unmated 14.53 mm (max 15.03) fits under 15.6 mm. MATED it is 16.78 mm: 1.18 mm OVER the 15.6 mm limit and 0.68 mm over the 16.1 mm lid distance. It does not fit unless the lid has a local relief above the latch. In front of the header face it needs 28.80 - 14.80 = 14.0 mm of receptacle + 12.7 mm wire = 26.7 mm: more than 19.0 or 22.2 mm, so the header would need a 7.7 mm (bottom) or 4.5 mm (top) set-back, which is inside the 15.1 mm rule.

Vertical Mega-Fit 76829-0002 (MEGA-V p.1 image): header 14.80 mm tall, 12.48 mm deep, mated 30.40 mm REF without TPA, 32.90 mm with. Does NOT fit.

80% rule with 14 AWG tinned: 21 A x 0.8 = 16.8 A against 7.3 A: 35% used. Voltage 600 V DC against 52 V: 9% used. Electrically generous; the only problem is 1.18 mm of height.

### 3.3 Fallback that fits: Mini-Fit Jr 4 circuit right-angle (39-30-1040) with HCS 16 AWG terminals
- Takes 16 AWG only (the SPEC's own table says the MC4 inner leads are 16 AWG; the 14 AWG requirement came with the brief).
- HCS wire-to-board, 16 AWG, dual row 4 circuit: 11.5 A (HCS-PS p.9). x 0.8 = 9.2 A against 7.3 A: 79% of the derated figure, 63% of the rating.
- 600 V DC rating (HCS-PS p.8): 52 V is 9%.
- Use circuits 1 and 3 (one column) or a diagonal for PV+ / PV-, leave two empty, so the plug has 4 positions and cannot be confused by count with the 2-circuit dock plug or the 6-circuit battery plug. See the mix-up matrix for the remaining risk.
- Height 9.6 mm, same edge verdict as slot 1.
- Not designed for current sharing (MF-RA p.1 note 10): one terminal per pole only.

### 3.4 Stock
76825-0002: jlcsearch C586017 1,165; LCSC 1,165. 76829-0002: jlcsearch C588521 5,582. 170001-0102: jlcsearch C277680 1,724. 76825-0004: C564181 1,950. stock_q: NOT FOUND for all.

---

## Slot 4. Starlink output (30 V, 2.2 A): Micro-Fit 3.0 4 circuit right-angle, Molex 43045-0400

**Correction, 2026-12-01 (slot text below not rewritten):** "+30 V, 2.2 A" is the plan before `state/DECISIONS.md` D-022 item 1; the output is now the switched battery bus (9.2 to 14.6 V) at a design current of 5.00 A, and one 20 AWG contact per pole is then 114 % of this header's derated 4.40 A (OVER): see `state/calcs/starlink_direct.md` section 4 and `state/intent/B12_starlink.yaml` J1201 (part not changed, rating OPEN).

**Correction, 2026-12-02 (V6b, slot text below not rewritten):** J1201 is now a JST VH B2PS-VH (section 12 row VH; DECISIONS D-027 line V6b, agent's pick, needs Adi): a family no pack plug on the board belongs to (critic 2026-12-02_v6_netlist H2). The Mini-Fit Jr 39-30-1020 of D-027 is withdrawn.

| Item | Value | Source |
|---|---|---|
| Part | 43045-0400: dual row right angle through-hole header, 4 ckt, finish A (tin), LCP 94V-0 black, brass terminals | UF3-RA p.1 chart and notes (image) |
| Gold options | 43045-0401 (15 u" select gold), 43045-0402 (30 u") | UF3-RA p.1 |
| Receptacle | 43025-0400 | UF3-REC p.1 |
| Terminal | 43030 series, phosphor bronze. Tin: 20-24 AWG 43030-0001 (chain) / -0007 (loose); 26-30 AWG 43030-0004 / -0010; 18 AWG 43030-0038 (chain). Gold 15 u": -0002 / -0008 / -0005 / -0011 / -0039 | UF3-TERM p.1 |
| 18 AWG terminal limits | for 18 AWG UL1061-style wire, 1.85 mm max insulation; cannot be used in TPA receptacles 171850 / 172952 | UF3-TERM p.1 notes 5, 10 |
| Pitch | 3.00 mm both ways | UF3-RA p.1 |
| Voltage | 600 V (UL, CSA, IEC) | UF3-PS p.7 |
| Current, wire-to-board, tin, all circuits powered (reference only, 30 C rise) | 2 circuit: 18 AWG 8.5 A, 20 AWG 7 A, 22 AWG 6 A, 24 AWG 5.5 A. 6 circuit: 18 AWG 6.5, 20 AWG 5.5, 22 AWG 4.5. 12 circuit: 18 AWG 5.5, 20 AWG 5, 22 AWG 4. 24 circuit: 18 AWG 5, 20 AWG 4.5, 22 AWG 3.5 | UF3-PS p.8 |
| Agency single-circuit rating | 43045 and 43025: 8 A UL, 8 A CSA, 5 A IEC | UF3-PS p.7 |
| Temperature | -40 C min; max 105 C for tin (header or non-glow-wire housings), including 30 C rise | UF3-PS p.11 |
| Field life | 65 C for 10 years | UF3-PS p.11 |
| Current sharing statement | NOT FOUND in UF3-PS, UF3-RA, UF3-REC or UF3-TERM | |

Numbering (UF3-RA p.1 image): viewed into the mating face with the board at the bottom, CIRCUIT 1 is the bottom-row pin at the right end, CIRCUIT 2 is next to it in the bottom row, the last circuit is top-left. "Circuit 1 identified on this surface" marks the side wall. Hole pattern from the component side: the row nearest the two 3.00 mm pegs is the circuit 1 row; for the 4-circuit part CIRCUIT 1 and CIRCUIT 2 are in the front row and CIRCUIT 4 is in the back row.

| Ckt | Planned use |
|---|---|
| 1 (bottom right) | GND |
| 2 (bottom left) | +30 V |
| 3 (top right, above 1) | GND |
| 4 (top left, above 2) | +30 V |
(Wired by column, not by row, for the reason given in the mix-up section, proposal 3. That 3 sits above 1 follows the Mini-Fit and Mega-Fit drawings' scheme and the "last circuit top-left" mark here; confirm on the footprint. Two wires per pole is optional: 2.2 A on one 20 AWG circuit is 2.2 / 5.5 = 40% of the 6-circuit figure. If both are fitted, do not count on sharing.)

Mechanical (UF3-RA p.1 image, UF3-REC p.1 image):
| Item | Value |
|---|---|
| Header height | 7.37 mm body, 8.77 mm over the latch ramp (7.37 + 1.40) |
| Header depth | 9.91 mm body, 12.24 mm over the tails |
| Tail below the seating plane | 3.18 mm (2-place dimension, general tolerance +/-0.25): 1.6 mm past a 1.57 mm board, 1.86 mm at most; the board peg is drawn about as long | SD-43045-001 rev H1 sheet 1, side view (`refs/datasheets/molex_sd-43045_microfit_ra_header.pdf`); read 30 Nov 2026, round 9 |
| Width "A" | 2 ckt 6.65, 4 ckt 9.65, 6 ckt 12.65, 14 ckt 24.65 mm |
| Holes | pins dia 1.02 +/-0.05, 3.00 pitch, rows 3.00 apart; front row 4.32 +/-0.08 from the peg line; pegs dia 3.00 +/-0.05: two pegs "C" apart from 8 circuits up (C = 13.70 mm for 14 ckt), a single peg on the 2, 4 and 6 circuit layouts (drawn with a 1.50 +/-0.05 offset on the 4-circuit layout); recommended board 1.57 mm |
| Placement rule | header within 10.16 mm max of the PCB edge so the receptacle clears the board | UF3-RA note 7 |
| Receptacle length | 14.00 mm | 
| MATED, right angle | 10.81 mm high, 17.56 mm long (header + receptacle); "11.0 for latching" clearance shown above the board |
| MATED, vertical | 17.56 mm above the board |
| Free wire "T" | 12.7 mm min for 2 to 8 circuits, 19.1 mm for 10 to 16 | UF3-PS p.21 |

Verdicts:
- Right angle: 8.77 mm unmated, 10.81 mm mated (11.0 to work the latch): fits 15.6 mm. The enclosure side's "10.3 mm high" is not on the drawing: the drawing says 8.77 unmated and 10.81 mated. Their "14.0 mm receptacle" is correct.
- Right angle length in front of the header face: 17.56 - 9.91 = 7.65 mm + 12.7 mm wire = 20.35 mm. Top edge (22.2 mm): fits flush. Bottom edge (19.0 mm): needs a 1.35 mm set-back. Long edges: no.
- Vertical (43045-0412 etc., UF3-V image: header 9.91 mm tall, 7.37 mm deep): mated 17.56 mm, 1.96 mm OVER 15.6 mm before any wire. Does not fit. The enclosure side's 17.6 mm is confirmed.

Stock: 43045-0400 jlcsearch C122413 44,494, LCSC 44,130. 43025-0400 C122417 42,667. 43030-0001 C259786 2,071,075. stock_q NOT FOUND.

---

## Slot 5. Two spare switched outputs (VBAT, 3.4 A): Micro-Fit 3.0 2 circuit right-angle, Molex 43045-0200

Same family and documents as slot 4. Part 43045-0200 (tin), 43045-0201 / -0202 gold (UF3-RA p.1). Receptacle 43025-0200 (UF3-REC p.1). Width 6.65 mm.

Numbering (UF3-RA p.1 image, "2 CKT HEADER" layout): two holes in a line with one peg; CIRCUIT 1 is the hole nearer the peg (front, board-side pin), CIRCUIT 2 the hole behind it (top pin).

| Ckt | Planned use |
|---|---|
| 1 | GND |
| 2 | switched VBAT |

Rating: 2 circuit, wire-to-board: 20 AWG 7 A, 18 AWG 8.5 A (UF3-PS p.8). 80%: 5.6 A (20 AWG) against 3.4 A = 61% of the derated figure. Fine.
Mechanical and edge verdict: as slot 4.
Stock: 43045-0200 jlcsearch C122431 43,459. 43025-0200 C293523 21,873.

---

## Slot 6. Pi harness (5.1 V 5 A + I2C + sense + signals, about 14 circuits): Micro-Fit 3.0 14 circuit right-angle, Molex 43045-1400 (tin) or 43045-1401 (gold)

| Item | Value | Source |
|---|---|---|
| Parts | 43045-1400 finish A tin; 43045-1401 finish B 15 u" select gold; 43045-1402 30 u" gold | UF3-RA p.1 chart |
| Receptacle | 43025-1400 | UF3-REC p.1 |
| Width A / hole span B / peg span C | 24.65 / 18.00 / 13.70 mm | UF3-RA p.1 |
| Current per circuit, wire-to-board, 12 circuit column | 18 AWG 5.5 A, 20 AWG 5 A, 22 AWG 4 A | UF3-PS p.8 |
| Same, 24 circuit column | 18 AWG 5 A, 20 AWG 4.5 A, 22 AWG 3.5 A | UF3-PS p.8 |
| No 14-circuit column exists | use the 24-circuit column as the safe figure | UF3-PS p.8 |

How many pins for 5 A at 80%:
- 20 AWG, 24-circuit figure 4.5 A x 0.8 = 3.6 A per pin: one pin is not enough for 5 A; TWO pins give 2.5 A each = 56% of rating.
- 18 AWG, 5 A x 0.8 = 4.0 A per pin: still two pins (2.5 A each = 50%).
- 22 AWG, 3.5 x 0.8 = 2.8 A: two pins would sit at 2.5 A = 71% of rating: allowed but with little margin; three would be 1.67 A.
- So: 2 pins for +5.1 V and at least 2 for the return; CON-006 already asks for GND on >= 3. Molex does not say Micro-Fit may or may not share current (NOT FOUND); design so that either wire alone at 5 A (100 to 111% of rating, 30 C rise class) is not destructive, and keep the two 5 V wires the same length.
- The table is for ALL circuits powered; here only 5 of 14 carry real current, which is on the safe side.

Numbering for 14 circuits (UF3-RA p.1 image): bottom row (board side) 1 to 7 from the right end as seen into the mating face; top row 8 to 14 from the right end; last circuit (14) top-left. Hole pattern from the component side: front row (nearest the pegs) = circuits 1 to 7, back row = 8 to 14.

Proposed use (14 circuits; proposal only):
| Ckt | Use | Ckt | Use |
|---|---|---|---|
| 1 | GND | 8 | +5V1 |
| 2 | GND | 9 | +5V1 |
| 3 | GND | 10 | 3V3 sense from the Pi |
| 4 | SDA | 11 | ID_SD |
| 5 | SCL | 12 | ID_SC |
| 6 | Pi heartbeat | 13 | shutdown request |
| 7 | power button | 14 | spare / GND |

Plating: the Pi 40-pin header pins are gold; this connector pair is separate, so tin header + tin terminals (43045-1400 + 43030-0001) or gold + gold (43045-1401 + 43030-0002) are both self-consistent (CON-010). Low-level signals (I2C, sense) argue for the gold pair.

Mechanical: as slot 4 except width 24.65 mm and free wire T = 19.1 mm (10 to 16 circuits, UF3-PS p.21): 7.65 + 19.1 = 26.75 mm in front of the header face. Top edge 22.2 mm: needs a 4.55 mm set-back; bottom edge 19.0 mm: 7.75 mm set-back; both are inside the 10.16 mm placement rule. Height 8.77 unmated, 10.81 mated: fits.

Stock: 43045-1400 jlcsearch C277677 297 (LCSC API showed 197 earlier the same day: LOW). 43045-1401 C587604 845. 43025-1400 C293526 2,753. Vertical 43045-1412 C293738 1,887 (does not fit by height).

---

## Slot 7. Sensor / button / AudioMoth / USB-data connectors: JST GH 4 pin side entry, SM04B-GHS-TB

| Item | Value | Source |
|---|---|---|
| Part | SM04B-GHS-TB, side entry (right angle) SMT header, 4 circuits. Top entry is BM04B-GHS-TBT | GH p.3 |
| Label | product carries "(LF)(SN)" on the label | GH p.3 note 1 |
| Housing (wire side) | GHR-04V-S, PBT natural white; A 3.75 mm, B 6.25 mm | GH p.3 |
| Contact | SSHL-002T-P0.2, AWG 30 to 26, copper alloy tin plated. SSHL-003( )-P0.2 cannot be used with GH | GH p.2 |
| Pitch | 1.25 mm | GH p.1 |
| Current | 1.0 A AC/DC (AWG 26) | GH p.1 |
| Voltage | 50 V AC/DC | GH p.1 |
| Temperature | -40 to +105 C including temperature rise | GH p.1 |
| Contact resistance | 30 mOhm max initial, 50 mOhm after test | GH p.1 |
| Wire | AWG 30 to 26, insulation 0.76 to 1.0 mm | GH p.1 |
| Header size, side entry | dimension A 3.75 mm (pin 1 to pin 4), B 8.25 mm (overall width); 4.05 mm high, 4.25 mm deep | GH p.3 |
| Header size, top entry | 4.25 mm high, 4.05 mm deep | GH p.3 |
| Mated, side entry | (4.35) mm high, (7.15) mm long, reference | GH p.2 (image) |
| Mated, top entry | (7.3) mm high, reference | GH p.2 (image) |
| Land pattern, side entry | 4 signal pads 0.6 +/-0.05 wide on 1.25 +/-0.05 pitch; 2 reinforcement pads 1.0 +/-0.1 wide; pad rows span 2.7 / 3.7 / 5.4 +/-0.1 mm as drawn; viewed from the mounting surface | GH p.2 (image) |
| Lock | "secure lock mechanism", "large outer latch for positive lock", "housings designed to prevent incorrect mating" | GH p.1 |

Pin 1 (GH p.2, p.3 images): "No. 1 circuit" is marked at one END of the row. In the side-entry land pattern, viewed from the mounting surface with the signal pads at the top and the mating opening at the bottom, No. 1 is the LEFT-most signal pad. Pins count 1 to 4 along the row.

Planned connections (the JST sheet does not define functions; the Qwiic order is NOT in any document read and must be taken from the Qwiic standard before the schematic is drawn):
| Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 |
|---|---|---|---|---|
| Env sensor (CON-007) | per Qwiic | per Qwiic | per Qwiic | per Qwiic |
| AudioMoth (new: VBUS, D-, D+, GND) | VBUS | D- | D+ | GND |
| Button + LED (CON-008) | to be assigned | | | |
| USB data in from the Pi (CON-009) | to be assigned | | | |

Verdict: 4.05 mm unmated, 4.35 mm mated: fits. Length past the header: the (7.15) mm mated length is from the back of the header; 7.15 - 4.25 = about 2.9 mm of plug in front of the header face plus the wire. With 26 to 30 AWG wire it fits all four edges if the header is set back a few mm on the 3.5 mm battery-side edge; JST gives no free-wire length (NOT FOUND).
AudioMoth VBUS on a GH pin: GH is rated 1.0 A at AWG 26. 80% = 0.8 A. Any plan to pass more than 0.8 A to an AudioMoth through this connector breaks the rule (the old 3 A USB-C figure does not carry over).
Stock: stock_q C189895 SM04B-GHS-TB(LF)(SN) JST, Extended, 50,705. A clone XY-SM04B-GHS-TB (XYECONN) C51940118 82,248 also appears: do not substitute silently.

---

## Slot 8. USB-C service receptacle (one only)

### 8.1 Right-angle option: HRO TYPE-C-31-M-12 (LCSC C165948), 16 pin, SMD + 4 through-hole shell legs
| Item | Value (USBC-RA p.1 image) |
|---|---|
| Current rating | 5 A |
| Voltage rating | 20 V |
| Operating temperature | -30 C to +80 C |
| Durability | 10,000 cycles |
| Insulation resistance / withstand | 100 MOhm min / 100 V AC 1 minute |
| Body | 8.94 mm wide, 7.35 mm deep, 3.26 mm high over the board (shell 3.16) |
| Opening | 8.34 x 2.56 mm |
| Pads | 16 pads, 0.30 mm wide (8 places) and 0.60 mm wide (4 places at the ends), on a 0.50 mm grid; 2 locating holes dia 0.60 (0.50 pegs); 4 shell slots; a "PCB EDGE" line is drawn on the recommended layout in front of the shell slots: the part is meant to sit at the board edge |

Pin table (USBC-RA p.1 signal table, image):
| Pin | Signal | Planned connection (service port, USB 2.0 device for RP2350 flashing) |
|---|---|---|
| A1 | GND | GND |
| A4 | VBUS | VBUS_SERVICE through protection (sense only, or back-feed-blocked supply) |
| A5 | CC1 | Rd to GND (value per the USB Type-C spec, see below) |
| A6 | DP1 | USB_DP (tie to B6) |
| A7 | DN1 | USB_DM (tie to B7) |
| A8 | SBU1 | no connect |
| A9 | VBUS | VBUS_SERVICE |
| A12 | GND | GND |
| B1 | GND | GND |
| B4 | VBUS | VBUS_SERVICE |
| B5 | CC2 | separate Rd to GND |
| B6 | DP2 | USB_DP |
| B7 | DN2 | USB_DM |
| B8 | SBU2 | no connect |
| B9 | VBUS | VBUS_SERVICE |
| B12 | GND | GND |
| Shell (4 legs) | not in the table | chassis / GND per layout decision |
Pad order along the row as drawn, left to right in the top view: A1/B12, A4/B9, B8, A5, B7, A6, A7, B6, A8, B5, B4/A9, B1/A12 (the four end pads are shared GND and VBUS pads).

CC resistor requirement "as the datasheet states it": the drawing states NOTHING about CC resistors (NOT FOUND). The 5.1 k value must come from the USB Type-C specification, which was not downloaded for this task.

### 8.2 Vertical option: SHOU HAN "TYPE-C 16P LTH6.8" (LCSC C5187468), 16 pin, SMD vertical
| Item | Value (USBC-V p.1 image) |
|---|---|
| Current rating | 3 A max |
| Voltage rating | 20 V max |
| Operating temperature | -30 C to +80 C |
| Durability | 10,000 cycles |
| Contact resistance | 40 mOhm max |
| Height above board | 6.80 +/-0.15 mm |
| Body | 8.94 mm x 3.16 mm; opening 8.34 x 2.56 mm |
| Pads | 16 leads 1.05 +/-0.15 long in two rows, 0.50 pitch; 4 shell legs; 2 pegs dia 0.40 |
| Pin names | A1, A12, B1, B12 corner marks are on sheet 1. The full pad-to-signal table is on sheets 2 to 3, which were NOT read: pin table NOT FOUND here |
Mated height for the vertical part: the plug overmould stands above the 6.80 mm receptacle; the plug length is not on the drawing (NOT FOUND), and a USB-C plug body plus cable bend will not stay under 15.6 mm (only 8.8 mm is left above the receptacle). A vertical service port only works with the lid off.

Verdict: right angle 3.26 mm high: fits; the cable leaves past the board edge and the plug body length is not on the drawing (NOT FOUND), so it can only be used with the lid off or on the 19.0 / 22.2 mm edges after checking a real plug. Both parts are rated -30 to +80 C, short of the -40 to +85 C target; the port is unused in the field, so this is a storage-temperature question only.
Stock (stock_q): TYPE-C-31-M-12 C165948 Extended 387,721 (LCSC API 370,145). TYPE-C 16P LTH6.8 C5187468 Extended 62,181. Six-pin power-only parts (for example SHOU HAN TYPE-C 6P C456012, 996,976) have no D+/D- and cannot be the flashing port.

---

## Slot 9. CR2032 holder (RTC backup): MYOUNG BS-08-B2AA002 (LCSC C964790), SMT

| Item | Value (COIN p.1 image) |
|---|---|
| Type | "BS-2032-8K SMT", "SMT 180 degree type", horizontal coin slot |
| Height | 5.30 mm (4.70 mm at the low end) |
| Footprint | body 24.10 x 15.70 mm (13.00 mm across the clip end); cell circle dia 20.30, housing arc dia 22.30 |
| Pads | negative pad 4.3 x 2.8 mm, positive pad 3.5 x 3.8 mm; pad centres 10.95 mm and 14.75 mm either side of the cell centre line (25.7 mm apart); "-" marked on the left pad and "+" on the right pad in the top view |
| Contacts | phosphor bronze 0.20 mm, gold over nickel (ordering code A = Au 1 u") |
| Housing | PPA, brown |
| Contact resistance | 30 mOhm max |
| Operating temperature | -25 C to +85 C |
| Retention | the cell slides under the positive spring clip at one end; no separate retention clip or cover is shown |

| Terminal | Planned connection |
|---|---|
| + (right pad) | RV-3028 VBACKUP through the series element the RTC datasheet asks for |
| - (left pad) | GND |

Verdict: 5.30 mm: fits. Two shortfalls: -25 C minimum against the -40 C target, and CON-012 asks for a retention clip, which this drawing does not show as a separate part.
Stock (stock_q): C964790 707, C964791 (-R, reel) 355: LOW. Alternative with stock: Q&J CR2032-BS-6-1 C70377 47,411, but its datasheet could not be downloaded (NOT FOUND: height, temperature, retention).

---

## Slot 10. Fuses and fuse holders

### 10.1 Blade MINI fuses (field replaceable)
| Item | MINI 32 V (0297 series) | MINI 58 V (0997 series) | Source |
|---|---|---|---|
| Voltage rating | 32 V DC | 58 V DC | F32 p.1, F58 p.1 |
| Interrupting rating | 1000 A at 32 V DC | 1000 A at 58 V DC | F32 p.1, F58 p.1 |
| Current ratings | 2 to 30 A | 2 to 30 A | both p.1 |
| 10 A part | 0297010 (red in the chart), cold resistance 7.42 mOhm, drop 108 mV, I2t 93 A2s | 0997010, 7.42 mOhm, 108 mV | both p.1 |
| 15 A part | 0297015, 4.58 mOhm, 98 mV, I2t 270 A2s | 0997015, 4.58 mOhm | both p.1 |
| 20 A part | 0297020, 3.21 mOhm, 96 mV, I2t 380 A2s | 0997020, 3.21 mOhm | both p.1 |
| Opening time | 110%: 360,000 s min; 135%: 0.75 to 600 s; 200%: 0.15 to 5 s; 350%: 0.08 to 0.5 s; 600%: 0.03 to 0.1 s | same characteristic as the 32 V MINI | F32 p.1, F58 p.1 |
| Temperature | component -40 to +125 C, system -40 to +105 C (silver plated); tin "MINI Sn": -40 to +105 / +85 C | component -40 to +125 C, system -40 to +105 C | both p.1 |
| Size | body 10.9 wide x 3.8 thick x 8.8 tall, blades 7.5 long, 2.8 wide, 0.825 thick: 16.3 mm overall | same drawing | F58 p.1 (image) |
| Special | | "rejection feature to prevent fuses with lower voltage rating from being wrongfully inserted": a 58 V socket feature; fits standard MINI sockets | F58 p.1 |
| Re-rating | curve from about 110% at -40 C to about 85% at 125 C; about 97% at 45 C read off the graph | F58 p.1 (image) |

Battery fuse (VBAT 14.6 V max): a 32 V MINI is at 46% of its voltage rating: fine. 1000 A interrupt rating at 32 V: the pack's short-circuit current is not in any document read (NOT FOUND) but two small LiFePO4 packs behind a BMS and 18 AWG leads will not exceed it.
- 10 A fuse (0297010): 7 A discharge is 70% of rating, about 72% after the 45 C re-rating: inside the 80% rule. Opens between 0.75 and 600 s at 13.5 A.
- 15 A fuse (0297015): 7 A is 47%. It will not protect an 18 AWG pack lead as tightly; use only if the 10 A nuisance-blows.
- 20 A fuse: no longer matches a 7 A pack; listed only because the brief asked.

PV fuse with a MINI 58 V (0997010): 52 V is 90% of the 58 V rating. That FAILS the 80% voltage rule (58 x 0.8 = 46.4 V; 52 V needs a rating of at least 65 V). Plainly: a 58 V MINI is rated above 52 V, so it is not outside its rating, but it does not meet this project's derating rule, and there is only 6 V between cold Voc and the fuse rating.

### 10.2 PCB holders for MINI blade fuses
| Item | Keystone 3557 (LCSC C2680614) | XFCN XF-508P-B-B (LCSC C19727305) |
|---|---|---|
| What it is | "low profile universal PC auto fuse clip", one clip per blade, two per fuse | "MINI auto fuse holder", one moulded block for one fuse |
| Mounting | through hole, 2 legs per clip on 3.40 mm; hole dia 1.60 (4 places); clip spacing L = 9.73 mm for MINI fuses, 13.46 mm for standard and low-profile fuses | through hole, 4 pins, 9.80 x 3.40 mm pattern, holes dia 1.6 min |
| Height above board | 10.16 mm overall less 3.81 mm leg = 6.35 mm | 7.35 mm body (2.85 mm pins) |
| Footprint | clip 3.81 x 4.70 mm each | 16.00 x 6.70 mm |
| Material | 0.40 mm brass, tin-nickel plate | PET / PA66 94V-0 block, tin plated copper alloy terminals |
| Current rating | NOT FOUND on the drawing | "Rated current: from 15 to 30 A" |
| Voltage rating | NOT FOUND | "Rated voltage: 500 V" (as printed; not credible as a DC interrupting figure, the fuse sets that) |
| Contact resistance | NOT FOUND | <= 5 mOhm |
| Temperature | NOT FOUND | -40 to 125 C |
| Source | CLIP p.1 (image) | XF p.1 (image) |

Height with a fuse fitted: NEITHER drawing gives the seated fuse height (NOT FOUND). Bounds from the two drawings:
- Keystone 3557: if the fuse body rests on top of the 6.35 mm clip: 6.35 + 8.8 = 15.15 mm (0.45 mm under the limit). If the 7.5 mm blades bottom on the board first: 7.5 + 8.8 = 16.3 mm (0.7 mm OVER). The blade (7.5 mm) is longer than the clip (6.35 mm), so the worse case is the likely one unless the clip stops the fuse shoulder.
- XF-508P-B-B: if the fuse body sits on the 7.35 mm block: 16.15 mm (0.55 mm OVER). If the fuse recesses into the block, less; not stated.
- So a standing MINI fuse is within about half a millimetre of the 15.6 mm limit either way and must be measured on real parts before the layout is frozen. A fuse laid flat (right-angle holder) was not found in stock.

### 10.3 Soldered SMD fuses (not field replaceable)
| Item | Littelfuse 0451010.MRL (NANO2 451 series, 10 A) | Littelfuse 0456020.ER (NANO2 456 series, 20 A) |
|---|---|---|
| Max voltage rating | 125 V | 125 V |
| Interrupting rating | 35 A at 125 V AC; 50 A at 125 V DC; 400 A at 32 V DC | 100 A at 125 V AC; 300 A at 65 V AC; 300 A at 100 V DC; 500 A at 72 V DC; 1000 A at 32 V DC |
| Cold resistance | 0.0056 Ohm | 0.00230 Ohm |
| Melting I2t | 26.46 A2s | 18 A2s (stated for 1 ms opening) |
| Opening | 100%: 4 h min; 200%: 5 s max (ratings up to 10 A) | 100%: 4 h min; 200%: 60 s max |
| Series range | 0.062 to 20 A | 20, 25, 30, 40 A only: there is NO 10 A 456 part |
| Size | 2410 package per the stock listing; dimensions page not read | "10.1 x 3.1 mm" per the stock listing; dimensions page not read |
| Continuous derating | (not read for 451) | re-rating curve is "in addition to the standard derating of 25% for continuous operation" |
| Source | F451 p.1, p.2 | F456 p.1, p.2 |

PV fuse recommendation: 0451010.MRL. 125 V DC rating: 52 V is 42% (meets the >= 65 V need with margin). 10 A against 7.3 A: 73% (under 80%; note Littelfuse's own 25% continuous derating on the sister 456 series would ask for <= 7.5 A, which 7.3 A just meets). Interrupt rating at this voltage is only 50 A (125 V DC row): adequate for the PV string (source limited to about 6 A Isc) but NOT for a battery back-feed fault into the PV side unless the ideal-diode stage blocks it; at 32 V DC the same fuse interrupts 400 A.
It is soldered, so the PV fuse is not field replaceable. The SPEC only demands field replacement for the battery fuse (section 1.3), so this is consistent, but it must be a conscious decision.
A 456-series part cannot be the PV fuse at 10 A (series starts at 20 A), and a 20 A fuse on a 6 A source never opens.

### 10.4 Stock (stock_q, 2026-11-29)
0297010.WXNV C151094 7,632. 0997010.WXN C207026 4,070. 0997015.WXN C207027 8,286. 0451010.MRL C44479 17,600. 0453010.MR C178995 933. 0456020.ER C99552 1,095. Keystone 3557 C2680614 6,818 (LCSC API 2,665). XFCN XF-508P-B-B C19727305 60,931. Keystone 3568: NOT FOUND. Low-profile MINI fuses (searched "0891010", "low profile mini fuse"): NOT FOUND.

---

## Slot 11. Crimp terminals and tools (part numbers only; nothing to be bought by the agent)

| Family | Terminal (tin) | Wire | Molex / JST hand tool | Source |
|---|---|---|---|---|
| Mini-Fit Jr 5556, 18-24 AWG | 39-00-0038 (reel), 39-00-0039 (loose) | 18 AWG battery leads | Molex 63819-0900 (16 to 24 AWG, type 4D ratchet hand tool) | MF-TERM p.2; ATS-0900 p.1 |
| Mini-Fit Jr 5556, 16 AWG | 39-00-0077 (reel), 39-00-0078 (loose) | 16 AWG | Molex 63819-0900 | ATS-0900 p.1 |
| Mini-Fit Jr 5556, 22-28 AWG | 39-00-0046 (reel), 39-00-0047 (loose) | 26 AWG fuel-gauge leads | Molex 63819-1000 (22 to 28 AWG) | MF-TERM p.2; ATS-1000 p.1 |
| Mini-Fit Plus HCS 45750, 16 AWG | 45750-3111 (reel), 45750-3112 (loose) | 16 AWG dock / PV | Molex 63819-0900 (45750-3111/-3112/-3211/-3212 and 45750-1111/-1112 are in its terminal table) | HCS-TERM p.1; ATS-0900 p.1 |
| Mini-Fit Plus HCS 45750, 18-20 AWG | 45750-1111 (reel), 45750-1112 (loose) | 18 AWG | Molex 63819-0900 | same |
| Micro-Fit 3.0 43030, 20-24 AWG | 43030-0001 (reel), 43030-0007 (loose) | 20 to 24 AWG | Molex 63819-0000 (20 to 30 AWG) | UF3-TERM p.1; ATS-0000 p.1 |
| Micro-Fit 3.0 43030, 26-30 AWG | 43030-0004 (reel), 43030-0010 (loose) | signals | Molex 63819-0000 | same |
| Micro-Fit 3.0 43030, 18 AWG | 43030-0038 (reel) | 18 AWG | NOT FOUND: 63819-0000 covers 20 to 30 AWG only | UF3-TERM p.1; ATS-0000 p.1 |
| Mega-Fit 76823 / 172063 | order numbers NOT FOUND | 12 to 16 AWG | hand tool NOT FOUND ("see application tooling section on Molex.com"); extraction tool 63824-0800 | MEGA-AS p.1, p.2, p.4 |
| JST GH | SSHL-002T-P0.2 | AWG 30 to 26 | JST lists only machine tooling: crimping machine AP-K2N with applicator MKS-L-10-3; hand tool NOT FOUND | GH p.2 |
| JST VH (alternative only) | SVH-21T-P1.1 (AWG 22 to 18), SVH-41T-P1.1 (AWG 20 to 16) | | applicator dies APLMK SVH21-11 / SVH41-11; hand tool NOT FOUND | VH p.2 |
Battery-powered tool that takes the same dies: Molex 63816-0200 (110 V) (ATS-0900 p.1). Mini-Fit extraction tool: NOT FOUND in the documents read.
Minimum set for hand-built harnesses with the recommended parts: 63819-0900, 63819-1000, 63819-0000, plus a JST GH solution (pre-crimped GH leads or a harness shop).

---

## 12. Alternatives looked at for the power slots (only families in JLC stock with a datasheet read)

| Family | In JLC catalogue | Datasheet read | Facts | Verdict |
|---|---|---|---|---|
| JST VH, side entry S2P-VH (with stopper) / B2PS-VH | yes: S2P-VH(LF)(SN) C160355 8,690; B2PS-VH C158007 44,448; top entry B2P-VH C160315 140,373 (jlcsearch) | VH | 3.96 mm pitch, single row; 10 A AC/DC "when using AWG 16 with the standard type header" / "AWG 18 with the shrouded type header"; 250 V; -40 to +105 C including rise; wire AWG 22 to 16; side entry header 8.5 mm high, 10.9 mm deep (+4.5 mm stopper); top entry "mounting height 16.5 mm, depth 10.5 mm" mated (VH p.1, p.3 image) | Lower than Mini-Fit (8.5 vs 9.6 mm) but a lower rating: 10 x 0.8 = 8 A. Dock 7.3 A fits (91% of the derated figure); the 12 A trip is 120% of the rating. No 14 AWG. No per-circuit-count derating table. Top entry (16.5 mm) does not fit. Not better than Mini-Fit + HCS for this board |
| Molex Mega-Fit | yes (section 3.4) | yes | see slot 3 | only family for 14 AWG; mated 16.78 mm, 1.18 mm too tall |
| Molex Ultra-Fit, Nano-Fit, Micro-Fit+ | not found by family-name search in jlcsearch; stock_q NOT FOUND | no | | not evaluated: no stock hit, no datasheet read |
| TE Power Triple Lock, Wurth WR-MPC | not found by name search | no | | not evaluated |
| Low-profile screwless terminal | not searched in depth | no | | not evaluated; SPEC 1.3 bans lever nuts and screw-terminal splices inside the box, so this would need a decision first |

---

## 13. Height and edge summary (every slot)

Limits: 15.6 mm above the board; past the board edge: bottom 19.0, top 22.2, battery-side 3.5, wall-side 8.8 mm.
"Front" = distance needed in front of the header's mating face: receptacle left outside the header + the maker's minimum free wire length T (12.7 mm, or 19.1 mm for the 14-circuit Micro-Fit).

| Slot | Part | Mount | Unmated height | Mated height | Front needed | Bottom edge 19.0 | Top edge 22.2 | Long edges 3.5 / 8.8 | Vertical version |
|---|---|---|---|---|---|---|---|---|---|
| 1 Battery | Mini-Fit Jr 39-30-1060 RA | TH | 9.6 mm | about 11.6 mm (receptacle section) | 10.7 + 12.7 = 23.4 mm | set back >= 4.4 mm | set back >= 1.2 mm | no | no: >= 23.5 mm mated |
| 2 Dock x2 | Mini-Fit Jr 39-30-1020 RA | TH | 9.6 mm | about 11.6 mm | 23.4 mm | set back >= 4.4 mm | set back >= 1.2 mm | no | no |
| 3 PV (14 AWG) | Mega-Fit 76825-0002 RA | TH | 14.53 +/-0.5 mm | 16.78 mm: OVER by 1.18 mm | 14.0 + 12.7 = 26.7 mm | set back >= 7.7 mm | set back >= 4.5 mm | no | no: 30.40 mm |
| 3 PV (16 AWG fallback) | Mini-Fit Jr 39-30-1040 RA | TH | 9.6 mm | about 11.6 mm | 23.4 mm | set back >= 4.4 mm | set back >= 1.2 mm | no | no |
| 4 Starlink | Micro-Fit 43045-0400 RA | TH | 8.77 mm | 10.81 mm (11.0 to unlatch) | 7.65 + 12.7 = 20.35 mm | set back >= 1.35 mm | fits flush | no | no: 17.56 mm |
| 5 Spares x2 | Micro-Fit 43045-0200 RA | TH | 8.77 mm | 10.81 mm | 20.35 mm | set back >= 1.35 mm | fits flush | no | no: 17.56 mm |
| 6 Pi harness | Micro-Fit 43045-1400 / -1401 RA | TH | 8.77 mm | 10.81 mm | 7.65 + 19.1 = 26.75 mm | set back >= 7.75 mm | set back >= 4.55 mm | no | no: 17.56 mm |
| 7 GH x4 | JST SM04B-GHS-TB side entry | SMD | 4.05 mm | 4.35 mm | about 2.9 mm + wire | yes | yes | wall side yes; battery side only with set-back | top entry 7.3 mm mated: fits |
| 8 USB-C | TYPE-C-31-M-12 RA | SMD + TH legs | 3.26 mm | plug not dimensioned | plug not dimensioned | lid-off use | lid-off use | no | vertical 6.80 mm, plug will not fit under lid |
| 9 Coin cell | BS-08-B2AA002 | SMD | 5.30 mm | 5.30 mm | none (cell slides in from the side: leave about 20 mm clear on the open side) | n/a | n/a | n/a | n/a |
| 10 Battery fuse | MINI blade in Keystone 3557 clips | TH | 6.35 mm clips | 15.15 to 16.3 mm with fuse | none; needs finger / puller access from above | n/a | n/a | n/a | n/a |
| 10 PV fuse | 0451010.MRL | SMD | not read (2410 class) | same | none | n/a | n/a | n/a | n/a |

Set-back limits from the makers: Micro-Fit right angle header must sit within 10.16 mm of the board edge (UF3-RA note 7); Mega-Fit 2-circuit within 15.1 mm (MEGA-RA note 8); Mini-Fit Jr: no rule on the drawing read (NOT FOUND), so the receptacle's lower face against the board surface must be checked on a model before setting back 4.4 mm.
No right-angle wire-to-board power connector fits either long edge (3.5 mm / 8.8 mm): all power connectors must go on the bottom or top edge.

---

## 14. Mix-up matrix (every pair that shares a family)

| Pair | Family | Circuits | Told apart by | Harm if swapped | Verdict |
|---|---|---|---|---|---|
| Battery vs dock port | Mini-Fit Jr | 6 vs 2 | circuit count | pack on an unswitched/ wrong net | count differs, BUT see note A |
| Battery vs PV (16 AWG fallback) | Mini-Fit Jr | 6 vs 4 | circuit count | 52 V onto the battery input or pack leads | count differs, BUT see note A |
| Dock port vs PV (16 AWG fallback) | Mini-Fit Jr | 2 vs 4 | circuit count | 52 V onto a dock port / pack into the PV input | count differs, BUT see note A |
| Dock port 1 vs dock port 2 | Mini-Fit Jr | 2 vs 2 | not told apart | none: same function, each behind its own switch | accepted on purpose |
| PV (14 AWG) vs anything | Mega-Fit | 2 | different family, 5.70 mm pitch | n/a | no conflict |
| Starlink vs spare | Micro-Fit 3.0 | 4 vs 2 | circuit count | 30 V onto a 12 V load, or 12 V to the Starlink (harmless) | count differs, BUT see note A |
| Spare 1 vs spare 2 | Micro-Fit 3.0 | 2 vs 2 | not told apart | none if both are the same switched VBAT output; harmful only if the two loads differ in current limit | accept, or label |
| Pi harness vs Starlink / spare | Micro-Fit 3.0 | 14 vs 4 / 2 | circuit count | 30 V or VBAT onto Pi signal pins | count differs, BUT see note A |
| Env sensor vs button/LED vs AudioMoth vs USB data in | JST GH | 4 vs 4 vs 4 vs 4 | NOT told apart | 5 V VBUS (AudioMoth pin 1) onto a 3.3 V sensor line or MCU pin; USB data onto I2C | CONFLICT: four identical 4-pin GH headers |

Note A: none of the Molex documents read states that a smaller receptacle is mechanically rejected by a larger header of the same family. HCS-PS p.22 to 25 shows that the pocket shapes (square / chamfered) follow a fixed pattern per position, which means a 2-circuit receptacle may enter one end of a 4- or 6-circuit header even though its latch cannot engage. Treat "different circuit count" as protection against a FULL mating only. NOT FOUND: any maker statement that partial mating is blocked. This must be tried with real parts.

Proposed changes:
1. JST GH: give each function its own circuit count. Example: env sensor stays 4 (CON-007 fixes it), AudioMoth 5 (SM05B-GHS-TB, one spare or shield pin), button + LED 6 (SM06B-GHS-TB: gives separate LED lines), USB data in 3 or 7. SM02B to SM15B all exist on the same sheet (GH p.3). Needs a decision because CON-008 and CON-009 say "4-pin".
2. PV: prefer a different FAMILY from the battery and dock connectors. Mega-Fit does that but is 1.18 mm too tall mated. If the lid cannot give 1.2 mm of local relief, use Mini-Fit Jr 4-circuit for PV and assign the pins so that a partially inserted dock or battery plug cannot land a pack on PV+ against the wrong polarity (final pin choice needs note A resolved on real parts), or move PV to Micro-Fit is NOT possible (18 AWG max, 8.5 A).
3. Starlink (4) vs spares (2) in Micro-Fit: a 2-circuit plug is one column (two pins stacked). If the Starlink header is wired by ROW (bottom row GND, top row +30 V), every column offers GND + 30 V to a partially inserted spare plug. If it is wired by COLUMN (circuits 1 and 3 = GND, circuits 2 and 4 = +30 V), a 2-circuit plug in either column sees GND + GND or 30 V + 30 V and no voltage across the load. So wire the Starlink header by column, and do the same on the Pi header where possible (keep +5V1 and GND out of the same column). This only reduces the harm; note A still has to be resolved on real parts. Needs a decision.

---

## 15. Stock still to confirm by hand
- Every Molex part: `stock_q` returns NOT FOUND; jlcsearch and LCSC show stock. Confirm on the JLCPCB parts page whether each is assemblable (through-hole, likely hand-solder / "standard PCBA" only) or must be hand-fitted (CON-013).
- 39-30-1060 (6-circuit Mini-Fit Jr right-angle header): no LCSC code or stock figure found.
- 43045-1400: 197 to 297 pieces only. 43045-1401 (gold): 845.
- BS-08-B2AA002: 707.
- Mega-Fit terminals: no part number, no stock.

## 16. CONCERNS for Dome A

1. Battery discharge circuit: 7 A on one 18 AWG Mini-Fit Jr circuit in a 6-circuit housing is 87.5% of the 8 A rating (limit by the 80% rule: 6.4 A). With HCS terminals it is 82% of 8.5 A (limit 6.8 A). Both are over. No terminal in the documents read brings an 18 AWG circuit in a 6-circuit Mini-Fit under 80% at 7 A.
2. Molex states on both the header and the receptacle drawing that Mini-Fit Jr is "not designed for current sharing". The old 2+/2- battery plan (7.5 A per pin, 94% of 8 A) is ruled out twice over. CON-001 as written ("Mini-Fit Jr 4-pin with 2 circuits per polarity") can no longer pass.
3. Mini-Fit Jr "formed brass" terminals are rated only -40 to +80 C including the 30 C rise at rated current, not +85 C or +105 C. At 45 C ambient and full rated current that is 75 C: 5 C of margin. The drawing does not say whether 39-30-10xx header pins are "formed" or "solid".
4. HCS terminals do not exist for 26 AWG (range 16 to 24 AWG). The fuel-gauge pair needs standard 5556 22-28 AWG terminals (39-00-0046 / -0047) and a second crimp tool (63819-1000).
5. Dock ports: standard Mini-Fit terminals give 9 A x 0.8 = 7.2 A, 0.1 A short of 7.3 A continuous. HCS 16 AWG terminals (45750-3111) are required (12.5 A, 10.0 A derated). The 12 A hardware trip is 96% of the HCS rating: acceptable only because it is a trip level, not a running level; the trip must not be set to allow 12 A continuously.
6. PV on 14 AWG: only Mega-Fit takes 14 AWG. Its right-angle header mates at 16.78 mm above the board: 1.18 mm over the 15.6 mm limit and 0.68 mm over the 16.1 mm lid distance. Vertical is 30.40 mm. It does not fit without a lid relief. Every family that fits tops out at 16 AWG.
7. Mega-Fit lead was wrong way round: 76825 is right angle, 76829 is vertical.
8. Mega-Fit current interruption is rated 48 V at 23 A only; PV can be 52 V. Never unplug the PV connector under load (Mini-Fit says the same outright: not to be mated or unmated live).
9. No right-angle power connector fits flush on any edge except Micro-Fit 2/4-circuit on the top edge. Needed in front of the header face: Mini-Fit 23.4 mm, Micro-Fit 2/4 ckt 20.35 mm, Micro-Fit 14 ckt 26.75 mm, Mega-Fit 26.7 mm, against 19.0 mm (bottom) and 22.2 mm (top). Set-backs of 1.2 to 7.75 mm are needed. Nothing fits the 3.5 mm or 8.8 mm long edges.
10. The enclosure side's numbers: vertical Micro-Fit 17.6 mm mated is confirmed (17.56). Right-angle Micro-Fit is 8.77 mm unmated and 10.81 mm mated, not 10.3. Micro-Fit receptacle 14.0 mm is confirmed. Mini-Fit receptacle 19.6 mm is confirmed; "32 mm past the edge" is measured from the back of the header, from the mating face it is about 23.4 mm including wire. The vertical Mini-Fit header drawing was not obtained; vertical still cannot fit (at least 23.5 mm mated).
11. Vertical connectors: none of the power families fits mated under 15.6 mm (Micro-Fit 17.56, Mini-Fit >= 23.5, Mega-Fit 30.40, JST VH 16.5).
12. Battery fuse height: a MINI blade fuse (16.3 mm overall) standing in a PCB holder ends up between 15.15 and 16.3 mm above the board in Keystone 3557 clips and about 16.15 mm on the XFCN block: within +/-0.7 mm of the 15.6 mm limit, and neither drawing gives the seated height. Must be measured before layout.
13. Keystone 3557 clips carry no current rating on their drawing. The XFCN holder says "15 to 30 A", which reads oddly for a 10 A fuse and has no temperature-rise basis.
14. PV fuse voltage: a MINI 58 V fuse at 52 V is at 90% of its voltage rating: fails the 80% rule (needs >= 65 V). The Littelfuse 456 series has no 10 A part (20 A minimum). The part that meets the rule is the soldered 0451010.MRL: 125 V, but only 50 A interrupting at 125 V DC (400 A at 32 V DC), and not field replaceable. 7.3 A through it is 73% of 10 A.
15. A 10 A PV fuse can never be opened by the PV string itself (6 A Isc). It only does a job against current from the battery side, where the 50 A interrupt rating at high voltage may be too low unless the ideal diode blocks that path.
16. Pi harness: 5 A needs two +5 V pins and two or more GND pins at any gauge from 18 to 22 AWG (one pin is at 111 to 143% of the 24-circuit figure). Molex gives no statement on current sharing for Micro-Fit. 43045-1400 stock is only 197 to 297.
17. Micro-Fit 18 AWG terminals need wire with insulation <= 1.85 mm (UL1061 style) and are outside the 63819-0000 hand tool's 20 to 30 AWG range.
18. JST GH is 1.0 A at AWG 26 (0.8 A derated). AudioMoth power through a GH pin is limited to that; the earlier 3 A figure cannot be met on GH.
19. Four identical JST GH 4-pin headers (sensor, button/LED, AudioMoth, USB data) can accept each other's plug; AudioMoth VBUS (5 V) would land on a 3.3 V line. This breaks the "no harmful mix-up" rule as specified by CON-007/008/009.
20. Same-family, different-count pairs (Mini-Fit 2/4/6, Micro-Fit 2/4/14) are only protected against full mating. No document read says a smaller plug cannot be partially inserted into a larger header.
21. USB-C: both in-stock parts are rated -30 to +80 C, not -40 to +85 C. Neither drawing states the CC resistor requirement. The vertical part's pin table was not read. A mated plug is not dimensioned on either drawing.
22. CR2032 holder BS-08-B2AA002: -25 C minimum (target -40 C), no separate retention clip shown (CON-012), stock 707.
23. Mini-Fit Jr field-life basis is 65 C for 3 years (HCS and Micro-Fit: 10 years). Tin durability: Mega-Fit 25 cycles, HCS 100 cycles.
24. JLC assembly availability of every Molex header is unconfirmed: the live Copper stock lookup finds none of them.
25. Wave solder limit for the pegged Mini-Fit headers is 240 C (MF-PS p.20): tell whoever hand-fits or wave-solders them.

## 17. NOT FOUND
- Mated length and mated height of Mini-Fit Jr right-angle header + receptacle (derived from separate drawings only).
- Mini-Fit Jr vertical header (5566) drawing; which 5569 pins are "formed" vs "solid" brass.
- LCSC code and stock of 39-30-1060.
- Mega-Fit terminal order numbers, hand crimp tool, and the 2-circuit header's complete hole coordinates (sheet 2 seen only as extracted text).
- Any maker statement on current sharing for Micro-Fit 3.0 or Mega-Fit.
- Any maker statement that partial mating of a smaller receptacle in a larger header is blocked.
- Minimum bend radius for any wire: makers give only the free length T.
- Qwiic pin order (not in the JST sheet).
- JST GH and VH hand crimp tools; JST free-wire length; GH mated dimensions are reference values in brackets only.
- USB-C CC resistor requirement; mated plug length; vertical part pin table; shell pin numbering.
- CR2032-BS-6-1 (Q&J) datasheet.
- Seated height of a MINI fuse in either holder; current rating of Keystone 3557; dimensions pages of the 451 and 456 fuses; 451-series continuous derating statement.
- Battery pack short-circuit current (needed to judge the fuse interrupt ratings).
- Ultra-Fit, Nano-Fit, Micro-Fit+, TE Power Triple Lock, Wurth WR-MPC: no JLC stock hit by name and no datasheet read.
- Template sections 6 (power-up default), 7 (I2C), 8 (reference schematic), 9 (layout guidelines), 10 (thermal): not applicable to passive connectors, except the makers' notes that PCB trace design strongly affects connector temperature rise (MF-PS p.8, HCS-PS p.9, UF3-PS p.8, MEGA-PS p.7).
