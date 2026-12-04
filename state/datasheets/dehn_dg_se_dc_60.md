# DEHNguard SE DC 60, DG SE DC 60, part no. 972 110 (DEHN) : external DC surge arrester at the PV cable entry (candidate, not chosen)

Source: `refs/datasheets/dehn_dg_se_dc_60.pdf`, DEHN "Product Data Sheet: DEHNguard SE DC ... (FM), DG SE DC 60 (972 110)", 1 page, PDF created 15 Feb 2016 (Apache FOP). Downloaded 4 Dec 2026 from a distributor's copy, https://www.stagobel.be/pdf/_Technisches_Fiches_2016/Dehn/972110_en.pdf; DEHN's own store and two newer (2025) German copies refused automated fetch. A web search on 4 Dec 2026 showed retailers still listing 972 110; that is not a datasheet fact. No text dump made.
Every fact below is from p.1. Nothing here is from memory. [calc] marks my arithmetic.

## 1. Package and ordering
- "Modular single-pole surge arrester for d.c. applications", base part plus plug-in protection module; "powerful d.c. switching device DCD"; "can be used without additional backup fuse" (p.1).
- **Single pole: a floating PV string needs two (one on PV+ to PE, one on PV- to PE).** 1.5 modules per pole, DIN 43880; 138 g; GTIN 4013364158504 (p.1). Remote-signalling variant "(FM)" exists per the title; its part number: NOT IN DATASHEET.

## 2. Terminals
One protected conductor terminal and one PE terminal per pole (basic circuit diagram, p.1; drawing not readable in text). Conductor 1.5 mm2 min, 35 mm2 stranded / 25 mm2 flexible max (p.1).

## 3. Ratings (p.1)
| Parameter | Value |
|---|---|
| SPD class, EN/IEC 61643-11 | type 2 / class II |
| Nominal voltage UN (d.c.) | 48 V |
| Max. continuous operating voltage UC (d.c.) | **60 V** |
| Ucpv | NOT IN DATASHEET |
| Nominal discharge current In (8/20 us) | **12.5 kA** |
| Imax, Iimp | NOT IN DATASHEET |
| Voltage protection level Up | **<= 0.5 kV** (per pole) |
| Response time tA | **<= 25 ns** |
| ISCCR without backup fuse (d.c.) | 300 A |
| ISCCR with max. mains-side protection (d.c.) | 25 kA, with 35 A gG |
| TOV d.c. | 70 V / 5 s withstand; 120 V (2 x UC) / 120 min safe failure |
| d.c. and a.c. operation | no |

## 4. Operating conditions (p.1)
-40 to +80 C; **indoor installation; IP 20**; green / red operating-state indicator.

## 5. Values for the coordination calc
Up <= 0.5 kV per pole (p.1). Line to line with two poles in series: up to about 1.0 kV [calc, not a datasheet figure]. Residual voltage at lower currents, V-I curve, leakage: NOT IN DATASHEET. Uc 60 V per pole: two poles in series do not conduct (beyond leakage) at 120 V line to line [calc from UC].

## 6-8. Not applicable.

## 9. Installation guidance
Lead length, PE conductor size: NOT IN DATASHEET. Mounting on 35 mm DIN rail per EN 60715 (p.1).

## 11. CONCERNS for Dome A
1. **Not a PV-rated product:** classified to IEC 61643-11 only (p.1); no IEC 61643-31 / Ucpv statement. Floating PV use: NOT IN DATASHEET.
2. **UC 60 V is only 1.15 x the 52 V cold Voc** [calc] and 0.9 V above the 59.1 V hot-plug ring peak (`calcs/pv_cable.md` 2). TOV withstand 70 V for 5 s (p.1) covers the ring (microseconds), but the margin is the smallest of the candidates.
3. Up <= 0.5 kV per pole (p.1), about 1.0 kV line to line [calc].
4. 2016 sheet: the current DEHN revision was not obtainable.
5. IP 20, indoor (p.1).

## 12. NOT IN DATASHEET
Ucpv; Imax; Iimp; leakage; residual voltage at 1 kA / 5 kA; V-I curve; line-to-line level; lead length; PE conductor size; PV / floating-string statement; price and stock (not checked).
