# Low-profile, field-replaceable battery fuse options : block B3, F301 (main battery fuse under the 15.6 mm lid limit)

Follow-up to `connectors.md` slot 10, which found that a standing MINI blade fuse ends up 15.15 to 16.3 mm above the board.
Every fact carries its file and page as (file p.N). Nothing here is from memory. **[calc]** marks my arithmetic, **[curve]** a value read by eye from a rendered graph, **[drawing]** a value read from a rendered drawing.
Stock is the JLCPCB assembly lookup (`scripts/stock_q.py`) on 2026-11-29.

## 0. Sources
| Tag | File in `refs/datasheets/` | Document | Where it came from |
|---|---|---|---|
| LPM | `littelfuse_lpmini_0891.pdf` | Littelfuse "Low Profile MINI Blade Fuses Rated 58V", REV07272021, 2 pages | LCSC copy for C3661987 |
| M2 | `littelfuse_micro2_0327.pdf` | Littelfuse "MICRO2 Blade Fuses Rated 32V", 1 page, time-current chart marked "Preliminary ... July 2008" | farnell.com/datasheets/2229394.pdf |
| OB | `littelfuse_154_omniblok.pdf` | Littelfuse "154/154T/154L/154TL Series OMNI-BLOK Fuse and Holder Assembly", revised 06/15/17, 2 pages | LCSC copy for C206921 |
| F451 | `littelfuse_451_453.pdf` | Littelfuse NANO2 451/453 series, revised 06/15/17 (already in the repo) | |
| F32 | `littelfuse_mini_0297.pdf` | Littelfuse MINI 32 V (already in the repo; values quoted from `connectors.md` slot 10) | |
| K42 | `keystone_3568.pdf` | Keystone catalog page 42, '"MINI" automotive fuse clips & holders' (covers 3564, 3563, 3544, 3544-2, 3557-2, 3568, 3549, 3549-2) | LCSC copy for C5249699 |
| K46 | `keystone_5mm_clips_p46.pdf` | Keystone catalog page 46, "Fuse clips" (5 mm clips 3517, 3518P, 3512, 3520, 3519, 3521, 3561) | keyelco.com/userAssets/file/M65p46.pdf |
| F477 | `littelfuse_477_5x20.pdf` | Littelfuse 5x20 mm time-lag 477 series, revised 12/14/17 | LCSC copy for C187639 |
| F215 | `littelfuse_215_5x20.pdf` | Littelfuse 5x20 mm time-lag 215 series, revised 01/12/17 | LCSC copy for C142733 |
| F217 | `littelfuse_217_5x20.pdf` | Littelfuse 5x20 mm fast-acting 217 series, revised 05/08/17 | LCSC copy for C142780 |
Text copies are in `refs/datasheets/txt/` under the same names. The dimension drawings, re-rating curves and the Keystone pages were read from rendered pages, not from the text.

Littelfuse.com and mouser.com refuse scripted downloads, so the Littelfuse 153 "MINI PC" holder sheet and the stand-alone 155900 holder sheet were NOT obtained.

## 1. The need
- **Updated 2026-11-29 for D-015:** battery A is now the BatterySpace CU-JAS351 (20 AWG leads, 305 mm; 7.3 A maximum discharge, 7 A polyswitch, 12 A protection limit; charge up to 5.625 A; vendor-page figures). Only the lines that the pack change touches were revised; the fuse and holder data are unchanged.
- Lid limit above the board: 15.6 mm (given). Bus 9.2 to 14.6 V; 80 % voltage rule needs a fuse rated >= 18.25 V DC **[calc]**.
- Current: 7.3 A continuous worst case (pack maximum discharge), 7 A polyswitch, 12 A pack protection limit; charge up to 5.625 A.
- Design air 70 C, board 85 C (PHASE1_FINDINGS F-30).
- Must be changed in the field without soldering (SPEC 1.3, INT-005, CON-014).

## 2. Option A: Low Profile MINI blade fuse (Littelfuse 0891) in a Keystone 3557-2 holder
**Fuse (LPM p.1, p.2):**
| Item | Value |
|---|---|
| Voltage rating | 58 V DC (p.1) |
| Interrupting rating | 1000 A at 58 V DC (p.1) |
| Ratings available | 2, 5, 7.5, 10, 15, 20, 25, 30 A (p.1) |
| 10 A (0891010): typical drop / cold resistance / typical I2t | 97 mV / 7.59 mohm / 102 A2s (p.1; the I2t column is the 4th value of the list 3, 22, 53, 102, 198, 420, 613, 1100 against 2 to 30 A) |
| 15 A (0891015): same | 75 mV / 4.70 mohm / 198 A2s (p.1) |
| 7.5 A (089107.5, as printed in the Ratings table): same; test cable | 105 mV / 10.65 mohm / 53 A2s (p.1); test cable 0.75 mm2 (the 10 A part is tested on 1 mm2) (p.1). Added 3 Dec 2026 for the V6e fuse-rating check (`protection_coordination.md` section 4a) |
| Opening time min / max | 110 %: 360,000 s / no limit; 135 %: 0.75 / 120 s; 200 %: 0.15 / 5 s; 350 %: 0.08 / 0.25 s; 600 %: 0.03 / 0.1 s (p.1) |
| Temperature | "recommended environmental temperature" -40 to +125 C; silver plating allows 150 C at the interface (p.1) |
| Re-rating curve (p.2) **[curve]** | straight line, 110 % at -40 C, about 95 % at 60 C, about 85.5 % at 123 C. So about 93.5 % at 70 C and about 91 % at 85 C **[calc on the line]** |
| Size (p.2) **[drawing]** | 10.9 wide x 3.8 thick; body 7.6 tall; 8.4 overall, so the blades stand only about 0.8 mm proud of the body; blade 0.82 thick; "2 x 1.8" slot/blade feature; 10 over the blades |
| Terminal style | "designed to mate with tuning-fork terminals" that reach up inside the body (p.1). It does NOT fit ordinary MINI clips |
| Housing | PA66, UL 94 HB (p.1) |

**Holder: Keystone 3557-2 "Low profile MINI fuse holder" (K42) [drawing]:**
| Item | Value |
|---|---|
| For | "Littelfuse Low Profile Mini 897 series or equivalent" (see CONCERN 2: the Littelfuse sheet calls the part 0891 / 891) |
| Body | 19.8 x 6.8 mm, 7.4 mm tall above the board; pins 2.8 mm below |
| Mounting | through hole, 4 holes dia 1.60 on 13.5 x 3.4 mm |
| Contacts / insulator | 0.41 mm brass, tin-nickel plate; Nylon 4/6, UL 94V-0 |
| UL current rating | 30 A at 500 V AC |
| UL temperature rating | -50 to +145 C |
| "Fuse holder fully insulates clips to protect fuse from shorting"; "low insertion force"; "maintains position during wave soldering" | K42 |

**Seated height:** NOT stated by either document. Bounds **[calc]**: not less than 8.4 mm (fuse overall, blade tips on the board) and not more than 7.4 + 7.6 = 15.0 mm (fuse body standing wholly on top of the holder, which the catalog photo contradicts: the fuse sits down into the block). Both bounds are under 15.6 mm.
**Stock:** 0891010.NXS C3661987, 1,335. 0891015.NXS C427663, 4,906. Keystone 3557-2: NOT FOUND in the JLC lookup (hand-fitted through-hole part; distributor stock not checked).

## 3. Option B: standard MINI fuse laid flat in a Keystone horizontal-entry holder
**Fuse:** MINI 32 V 0297 series, values from `connectors.md` slot 10 (F32 p.1): 32 V DC, 1000 A at 32 V DC, 10 A = 7.42 mohm, 108 mV, I2t 93 A2s; 15 A = 4.58 mohm, I2t 270 A2s; body 10.9 x 3.8 x 8.8 mm, 16.3 mm overall; same re-rating line as section 2.
**Holders (K42, "Horizontal fuse entry", for Littelfuse Mini 297 or 997) [drawing]:**
| Item | 3549 (two bare clips, nickel plate) | 3549-2 (insulated block, tin plate) |
|---|---|---|
| UL current rating | 30 A at 500 V AC | 20 A at 500 V AC |
| Height above the board | clip 5.4 mm | block 5.8 mm |
| Footprint | clips 7.1 x 4.0 mm each, 10.2 mm apart; holes on 7.5 x 10.2 mm, dia 1.17 and 1.93 | block 17.8 x 10.0 mm; pins on 7.5 mm, 10.3 mm |
| Material | 0.30 mm brass; Nylon 6/6 94V-0 | same |
| UL temperature rating | -50 to +145 C | -50 to +145 C |

**Seated height:** not stated. The fuse lies on its 3.8 mm face. Upper bound **[calc]**: 5.8 + 3.8 = 9.6 mm (3549-2), 5.4 + 3.8 = 9.2 mm (3549). Under 15.6 mm.
**Board area:** the 8.8 mm fuse body overhangs the holder; the overhang is not dimensioned (NOT FOUND). Allow about 18 x 20 mm and a keep-out for fingers or a puller from the side.
**Stock:** 0297010.WXNV C151094, 7,632. Keystone 3549 and 3549-2: NOT FOUND in the JLC lookup (hand-fitted).

## 4. Option C: Littelfuse OMNI-BLOK 0154010.DR (SMD holder with a NANO2 453 fuse fitted)
**Assembly (OB p.1, p.2):**
| Item | Value |
|---|---|
| What it is | SMD holder shipped with a 453-series fuse fitted; "fuse replacement can be accomplished without exposing the PC board to ... solder heat" (p.1) |
| Ratings available | fast-acting 0.062 to **10 A maximum**; Slo-Blo 0.375 to 7 A (p.1). **There is no 15 A version** |
| 10 A part | 0154010. with fuse 0453010. (p.1). Replacement fuses: "either 451, 453 or 448 Series may be used" (p.1) |
| Holder rating | "155900 is UR recognized and rated 125V, 10A" (p.1). No temperature basis given |
| Operating temperature | -55 to +125 C (p.2) |
| Size (p.2) **[drawing]** | 9.73 mm long (ref), 5.03 mm wide, **3.81 mm tall** with the fuse in; pads 10.62 mm overall, 4.24 x 3.81 mm each, 2.13 mm gap |
| Reflow | 260 C capable holder (p.1, p.2) |

**Fuse inside it, 453/451 series 10 A (F451 p.2, p.3):**
| Item | 10 A | 15 A (for comparison; too big for the 10 A holder rating) |
|---|---|---|
| Voltage rating | 125 V | 65 V |
| Interrupting rating | 35 A at 125 V AC; 50 A at 125 V DC; **400 A at 32 V DC** | the 12 / 15 / 20 A rows share "150 A at 65 V DC, 100 A at 65 V AC, 400 A at 32 V DC" as printed |
| Cold resistance / melting I2t | 5.6 mohm / 26.46 A2s | 3.7 mohm / 97.82 A2s |
| Opening | 100 %: 4 h min; 200 %: 5 s max (to 10 A) (`connectors.md` 10.3) | |
| Re-rating (p.3) **[curve]** | about 108 % at -60 C, 100 % at 25 C, about 91 % at 125 C: about 96 % at 70 C, 94.5 % at 85 C. Note 1 on the page: "Rerating depicted in this curve is in addition to the standard derating of 25% for continuous operation" | same |

Continuous capacity of the 10 A fuse **[calc]**: 10 x 0.75 x 0.96 = 7.2 A at 70 C; 7.09 A at 85 C. The pack's maximum discharge is 7.3 A: **101 to 103 % of what Littelfuse allows continuously, so this option no longer meets the maker's own derating** (it was 97 to 99 % with the 7.0 A CU-K157).
**Stock:** 0154010.DR C206921, 3,751 (SMD, machine-placed). Spare fuses 0451010.MRL C44479, 17,600; 0453010.MR C178995, 933.

## 5. Option D: 5 x 20 mm cartridge fuse in low PCB clips
**Clips: Keystone 3517 (K46) [drawing]:** 5 mm PC clip, 0.51 mm brass, tin plate, **UL current rating 15 A**, 8.7 mm tall above the board, 6.3 x 6.8 mm, leg 3.6 mm; optional cover 3517C. Temperature rating: NOT FOUND on this page. The 3520 clip on the same page is only 6.3 A. Fuse (5.2 mm dia, F477 p.3) sits inside the clip ears: seated height about 8.7 mm.
**Fuses:**
| Series | DC rating at 10 A | Interrupting at 10 A | I2t, cold R (10 A) | Type | Verdict |
|---|---|---|---|---|---|
| 477 (0477010.MXP) | 400 V DC / 500 V AC (F477 p.2) | the 6.3 / 8 / 10 / 12 A rows share "100 A at 500 V AC, 500 A at 400 V DC" as printed (bracket position lost in the text; a 400 A at 400 V DC entry follows for 16 A) (p.2) | 509 A2s, 4.95 mohm (p.2) | time-lag, ceramic, -55 to +125 C (p.3). Carries 150 % for 30 minutes MINIMUM (8 to 16 A row, p.1) | usable on voltage and breaking capacity; very slow: 15 A for half an hour or more is "normal" to this fuse |
| 215 (0215010.MXP) | NOT stated for 10 A. Rated 250 V; the only DC figure is "4A to 6-3A have the IR ... 1000A@72VDC" (F215 p.2) | 1500 A at 250 V AC (AC only at 10 A) | 333.6 A2s, 6.6 mohm | time-lag | no DC rating at 10 A: not usable on this rule |
| 217 (0217010.MXP) | NOT stated | 100 A at 250 V AC (F217 p.2) | 130 A2s, 6.3 mohm | fast, glass | AC only, 100 A: rejected |
**Stock:** 0477010.MXP C187639, 717. 0215010.MXP C142733, 7,514. 0217010.MXP C142780, 1,044. Keystone 3517: NOT FOUND in the JLC lookup. The JLC search for "5x20 fuse clip / holder" returns no clip at all (only fuses and the OMNI-BLOK).

## 6. Option E: MICRO2 blade fuse (Littelfuse 0327)
| Item | Value (M2 p.1) |
|---|---|
| Voltage / interrupting rating | 32 V DC / 1000 A at 32 V DC |
| 10 A / 15 A: drop, cold R, I2t | 102 mV, 7.7 mohm, 89 A2s / 94 mV, 4.9 mohm, 189 A2s |
| Opening | 110 %: 100 h min; 135 %: 0.75 to 120 s; 160 %: 0.3 to 50 s; 200 %: 0.15 to 5 s; 350 %: 0.04 to 0.5 s; 600 %: 0.02 to 0.1 s |
| Temperature | silver: component -40 to +125 C, system to +105 C; tin: +105 / +85 C |
| Re-rating **[curve]** | same line as section 2 (110 % at -40 C, 95 % at 60 C, 85.5 % at 123 C) |
| Size **[drawing]** | 9.1 max wide x 3.8 thick; **15.3 mm overall**, of which 7.4 mm is blade; body 7.9 mm; blades 2.8 wide, 0.8 thick, on 2 x 2.5 mm from centre |
Standing height **[calc]**: at least 15.3 mm even if the blade tips touch the board, more in any real holder: 0.3 mm or less under the limit. No PCB holder datasheet was obtained (a search found only OptiFuse CNT-04 / CNT-06 clips, 15 A, not downloaded). JLC stock: 0327010 NOT FOUND, holder NOT FOUND. **Rejected.**

## 7. Recommendation table
Voltage rule: rating >= 14.6 / 0.8 = 18.25 V DC.
| Option | Seated height | Fits 15.6 mm | 80 % voltage rule at 14.6 V | Interrupt rating at bus voltage | Field replaceable | 7.3 A continuous at 70 C | Stock (JLC lookup 2026-11-29) |
|---|---|---|---|---|---|---|---|
| **A. LP MINI 0891010 (10 A) in Keystone 3557-2 (recommended)** | 8.4 to 15.0 mm (bounds; measure) | yes, at either bound | yes (58 V: 25 %) | 1000 A at 58 V DC | yes, by hand, common automotive part | 7.3 / (10 x 0.935) = 78 % (80 % at 85 C) | fuse 1,335 (15 A: 4,906); holder NOT FOUND, hand-fit |
| B. MINI 0297010 flat in Keystone 3549-2 or 3549 (fallback) | up to 9.6 / 9.2 mm (bound) | yes | yes (32 V: 46 %) | 1000 A at 32 V DC | yes, the most common blade fuse | 78 % | fuse 7,632; holders NOT FOUND, hand-fit |
| C. OMNI-BLOK 0154010.DR (10 A, NANO2) | 3.81 mm | yes | yes (125 V: 12 %) | 400 A at 32 V DC | yes, with tweezers; tiny loose part | **NO: 7.3 / 7.2 = 101 % of Littelfuse's own continuous limit** | 3,751, machine placed; spares 17,600 |
| D. 5x20 0477010 in Keystone 3517 clips | about 8.7 mm | yes | yes (400 V DC) | 500 A at 400 V DC (as printed, see section 5) | yes | re-rating curve not read; holds 150 % for >= 30 min | fuse 717; clips NOT FOUND, hand-fit |
| E. MICRO2 standing | >= 15.3 mm | no margin | yes (32 V) | 1000 A at 32 V DC | yes | 78 % | NOT FOUND |
| (reference) MINI standing, `connectors.md` 10.2 | 15.15 to 16.3 mm | no | yes | 1000 A | yes | 78 % | fuse 7,632, clips 6,818 |

**Recommendation: option A**, Littelfuse 0891010 (10 A; the 15 A 0891015 drops into the same holder if Adi keeps the SPEC's 15 A) in a hand-fitted Keystone 3557-2. Reasons: under the lid at either height bound; a purpose-made insulated holder rated 30 A and 145 C (meets PWR-024's "15 A fuse holder"); 1000 A interrupting; 19.8 x 6.8 mm of board. Option B is the fallback if the 3557-2 cannot be bought: it uses the fuse every vehicle shop stocks, at the cost of about 18 x 20 mm of board. Option C is the only one JLC can place by machine, but it cannot be 15 A, is now over its continuous allowance at 7.3 A (101 to 103 %), and interrupts 400 A, which cannot be shown to be enough (CONCERN 5). With the CU-JAS351 it is no longer a usable fallback.

## 8. CONCERNS
1. **Seated height of the LP MINI fuse in the 3557-2 is not on any drawing.** Bounds are 8.4 to 15.0 mm, both under 15.6 mm, but the real figure (likely near 9 to 10 mm from the photo) must be measured on bought parts before the lid clearance is signed off. Same for option B (bound 9.6 mm).
2. **Part-number mismatch to resolve:** Keystone says the 3557-2 fits "Littelfuse Low Profile Mini 897 series"; the Littelfuse sheet for the low-profile MINI names the part 0891 (marking "891" on the drawing). No document in hand ties the two together. Fit must be checked with real parts (or Keystone asked) before the footprint is frozen.
3. **None of the three Keystone holders (3557-2, 3549, 3549-2) nor the 3517 clips are in the JLC assembly lookup.** They are hand-fitted through-hole parts bought elsewhere; distributor stock was not checked. LCSC lists the sister part 3568 with zero stock.
4. **Keystone current ratings are "UL ... at 500 V AC"** with no temperature-rise figure and no DC statement. The holder does not interrupt anything (the fuse does), so the voltage figure is not the issue; the missing temperature rise at 7 A in 70 C air is. 7 A is 23 % of 30 A (3557-2) and 35 % of 20 A (3549-2).
5. **OMNI-BLOK / NANO2 interrupting rating is 400 A at 32 V DC.** With only the 20 AWG pack leads (2 x 305 mm, 20.3 mohm, physical constant, not a datasheet) and the fuse (5.6 mohm) in the loop, a pack with zero internal resistance would give about 563 A: the pack and contacts must contribute at least about 10.6 mohm for 400 A to be enough, and the pack's short-circuit current is NOT FOUND. The blade fuses (1000 A), 10 A and 15 A alike, are covered by the lead and fuse resistance alone: 523 to 584 A (`calcs/battery_side.md` section 1.3).
6. **OMNI-BLOK tops out at 10 A** and Littelfuse asks for a 25 % continuous derating on NANO2 fuses plus the temperature curve: 7.2 A allowed at 70 C (7.09 A at 85 C) against the pack's 7.3 A maximum discharge: over the limit. It also cannot satisfy the SPEC's 15 A fuse (PRT-003) or a 15 A holder (PWR-024).
7. **Blade-fuse sheets give no continuous-derating rule** beyond the temperature curve and the "110 %: 360,000 s minimum" row. A 10 A blade fuse at 7.3 A is at 78 % at 70 C and 80 % at 85 C: on this project's 80 % rule with no margin when the fuse sits in 85 C air. The pack can also deliver up to 12 A (its protection limit), which is 128 to 132 % of a hot 10 A fuse: inside the band where the fuse may open (`calcs/battery_side.md` section 1.1).
8. **The LP MINI housing is UL 94 HB** (not V-0); the holder is V-0.
9. **MICRO2 data is a 2008 preliminary sheet** (time-current chart so marked); the 2023 revision was not obtained. Moot, since the part is rejected on height.
10. **5x20 time-lag 477:** breaking capacity and voltage are fine, but it is an IEC-style fuse that carries 150 % for at least 30 minutes; it protects the board against a hard short, not the 20 AWG lead against overload. The clips' temperature rating is not on the page read.
11. CON-014 says "mini blade fuse holder": options A and B keep that wording's intent; C and D would need the requirement reviewed by Adi.

## 9. NOT FOUND
- Seated fuse height in any of the holders (3557-2, 3549, 3549-2, 3517).
- A document linking Keystone's "897 series" to Littelfuse 0891.
- Temperature rise or a DC rating for any Keystone holder; temperature rating of the 3517 clip.
- Overhang of a MINI fuse body beyond the 3549 / 3549-2 footprint.
- Littelfuse 153 "MINI PC" holder and 155900 stand-alone OMNI-BLOK holder datasheets (download refused).
- A PCB holder datasheet for MICRO2 fuses.
- 477-series re-rating curve values (page not read); a DC rating for 215 / 217 at 10 A.
- Battery pack short-circuit current or internal resistance (needed for concern 5).
- JLC or LCSC stock for every Keystone holder named here.
