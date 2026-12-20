# Order notes, Dome A core board (rewritten 12 Dec 2026, D-102, after the pre-order audit)

> **19 Dec 2026, later (D-106):** J1001 is bought as Molex 43045-2002 (see section 5). Everything to buy, board and kit, is in one list: `~/dome/dome_cad/v2/refine/BOM_FLAT.md` section 1b (board) and sections 2 to 4 (harness and enclosure).
>
> **19 Dec 2026 (D-104, D-105):** BSC070N10LS5ATMA1 dropped to 3 in JLC stock (7 needed per board). Q101-Q104, Q108, Q109 and Q201 are now Infineon **BSC0805LS (C534374)**, which has the same datasheet values, pinout and land pattern (`state/datasheets/bsc0805ls.md`). Live JLC assembly stock checked for all 131 BOM part numbers on 19 Dec: every one covers 5 boards (`out/d105/jlc_stock_19dec.json`). U1201 heat copper added (D-104). Upload the files in `out/fab/` as before. The 6 hand-fit parts are unchanged.

Adi places the order. The agent orders nothing and spends nothing.

## Status
- Saved board, kicad-cli 10.0.7: **DRC 0 errors, 0 unconnected, 0 schematic-parity issues** (with refill and on the stored fills), now checked at 0.15 mm copper clearance and the PV clearances (0.6 / 1.0 mm). ERC 0 errors, 1 known warning (U502.15). Copper's verify agrees. Evidence: `out/final/`.
- The audit's blockers B1 (BOM / CPL), B2 (U101 paste) and B3 (clearance rules) and its findings M1 to M6 are fixed in the files (`state/DECISIONS.md` D-102).
- Six power nets are narrower than the project's 0.8 mm floor at short necks and are accepted with their numbers (`out/final/d102_power_paths.txt`, D-102 e). Read that list before paying.
- CPL rotations carry derived offsets and are **not confirmed until JLC's placement preview** (section 4).

## 1. Files to upload
| What | File |
|---|---|
| Gerbers + drill (13 layer files, PTH and NPTH Excellon) | `out/fab/dome-a-core_gerbers_jlc.zip` |
| BOM (150 lines, 357 parts, every line has an LCSC number) | `out/fab/BOM_JLC.csv` |
| CPL (357 rows, all Top) | `out/fab/CPL_JLC.csv` |
| Assembly drawing, every reference (send with the order; 184 references have no room on the silkscreen and are hidden there) | `out/fab/assembly_top.png` / `.svg` |

Rebuild after any board change with `bash scripts/fab_pack_cli.sh`. It fails if a fitted schematic part is missing from the BOM or CPL.

## 2. PCB order form
| Field | Pick |
|---|---|
| Base material | FR-4 |
| Layers | 6 |
| Dimensions | 206.05 x 149.8 mm, single board |
| PCB quantity | 10 (5 assembled, 5 bare spares) |
| Thickness | 1.6 mm |
| Mask colour | purple (brand colour); black if purple adds more than 2 days |
| Silkscreen | white |
| Surface finish | **ENIG** (HASL is not offered on 6 layers; the board file now says ENIG) |
| Outer copper | **2 oz** |
| Inner copper | 0.5 oz (JLC default; the board file assumes it) |
| Stack-up / impedance control | no requirement, impedance control: no |
| Via covering | **epoxy filled and capped (POFV)**, see the remark below |
| Min via hole / diameter | 0.2 mm hole, 0.4 mm pad (the dearer tier; 90 vias are 0.4 / 0.2) |
| Outline tolerance | regular (+/- 0.2 mm) |
| Confirm production file | **yes** |
| Order number on the board | JLC's choice of position, or "remove" (cosmetic) |
| Electrical test | flying probe, full |
| Gold fingers, castellated holes, edge plating | no |

**Order remark (copy this, by hole size, name no pads):**
"Epoxy filled and capped (POFV) for ALL holes of 0.20 mm and 0.30 mm on the whole board: 257 x 0.20 mm and 627 x 0.30 mm (621 vias + 6 thermal holes in the U1201 pad). None is a component hole. Do not fill holes of 1.0 mm and larger. Solder mask dams narrower than your limit at U106, U101, U465, U501, U1201 may be opened as windows. If you add assembly rails, join them with mouse bites, not V-cut."

124 vias sit in or touch SMD pads, so the board must not be built without POFV.

## 3. PCBA order form
| Field | Pick |
|---|---|
| Assembly side | top only |
| PCBA quantity | 5 |
| PCBA type | Economic if the form allows it for 6 layers / 2 oz / POFV, otherwise Standard |
| Edge rails, tooling holes, fiducials | "added by JLCPCB" (24 parts sit under 2.5 mm from the edge; FID1 to FID3 are on the board) |
| Confirm parts placement | **yes** |
| Parts JLC proposes to swap | accept none without checking the datasheet |
| Bake | ask for it: C1403 (C347536), U1201 (C22394341) and U502 (C3687526) are MSL 3 |

### Not placed by JLC
- **DNP (20 parts, by design):** C132, C133, C134, C136, C1211, D103, D104, JP103, JP104, JP302, JP322, JP401, JP431, R135, R136, R137, R139, R140, R151, R1229. Their pads still get paste; that is harmless.
- **Hand-fit through-hole parts:** section 5.
- **Copper only, no part:** test pads TP*, net ties NT301 to NT432, fiducials, mounting holes.

**Re-read 19 Dec 2026 (`out/d105/jlc_stock_19dec.json`), thin lines:** C1403 10TPB150ML (C347536) **11** (was 51 a week ago), R113 (C1870059) **13**, U1201 (C22394341) 70, D206 (C522700) 152, U502 (C3687526) 425. Each needs 1 per board, 5 in all. These can sell out within days: order soon, and check them on the BOM page before paying.

### Stock (live JLC assembly stock, read 12 Dec 2026; `state/stock/jlc_stock_2026-12-12.tsv`)
All 146 lines are in stock for 5 boards. Thin lines: R113 ERJ-UP3F2201V (C1870059) **13**, C1403 10TPB150ML (C347536) 51, U1201 BTG7016A (C22394341) 70, D206 (C522700) 152, U502 PAC1954 (C3687526) 466. 121 of the 146 lines are Extended parts (a feeder fee per line). Re-check on the BOM page before paying.

## 4. Rotations: check every one of these in JLC's placement preview
The CPL adds an angle to KiCad's rotation for the footprints whose JLC library part is drawn turned (`scripts/jlc_bom_cpl.py`, from the audit's comparison with JLC's own library footprints). Two independent derivations agree (`out/audit_fix/rotation_rederive.txt`), but it is still a prediction, not JLC's word.

| Footprint | Parts | Angle added |
|---|---|---|
| SOT-23-6 (KiCad) | U302, U303, U322, U323, U405, U406, U435, U436, U1002, D1401 | +270 |
| TSSOP-10 | U465, U501 | +270 |
| VSSOP-8 | U106 | +270 |
| PG-TSDSO-14 | U1201 | +270 |
| TO-277A | D207, D107 (the CPL position is also moved 0.735 mm toward the two small leads, because JLC's origin is not KiCad's: check the leads sit on the two small pads) | +90 |
| SOT-23 (KiCad) | D203, D402, D432 | +180 |
| JST GH headers | J101, J102, J402, J432, J1401, J1402, J1701 | +180 |
| Mini-Fit Jr 2-way (KiCad footprint) | J401, J431 (CPL position also moved to the middle of the two pins) | +180 |
| JST VH | J1201 (CPL position moved to the middle of the two pins) | 0 |
| 2-pin header | JP1001 (CPL position moved to the middle of the two pins) | +270 |

For every polarised or multi-pin part, the pin-1 position to hold against the preview is in `state/CRITIC/2026-12-12_final_bom_cpl_assembly.md`, table E1 (129 parts). Two parts moved since that table: R153 is now at (81.55, 106.34) vertical, C1010 is turned 180 degrees (neither is polarised).

## 5. Through-hole parts, and what is still hand-fit
JLC now fits the through-hole sockets it stocks: J301, J321 (C293510), J401, J431 (C240832), J1201 (C158007) and JP1001 (C492401). They are in the BOM and CPL. On the PCBA form, allow through-hole assembly (JLC: wave or hand soldering, about USD 3.5 plus a small fee per joint, one extra day).

Not in JLC's stock, so not in the BOM:

| Ref | Part | Source | Per board | For 5 boards |
|---|---|---|---|---|
| F301, F321, F401, F431 | Keystone 3557-2 fuse holder | DigiKey 36-3557-2-ND (236,884 in stock, 19 Dec) | 4 | 22 |
| J201 | Molex 39-30-1060, Mini-Fit Jr 6-way right-angle | DigiKey WM1353-ND (11,190 in stock, 19 Dec) | 1 | 6 |
| J1001 | Molex **43045-2002**, Micro-Fit 3.0 2x10 right-angle, 30 u" gold (D-106: 43045-2001 had 0 at DigiKey on 19 Dec; same drawing SD-43045 and footprint, thicker gold; -2001 also fits) | DigiKey 23-0430452002-ND (999 in stock, 19 Dec) | 1 | 6 |
| fuses | Littelfuse 0891010.NXS, 10 A low-profile MINI (push-in, no tools) | LCSC C3661987 | 4 | 28 |
| U1201 spares | BTG7016A-1EPW | LCSC C22394341 | 0 | 15 (D-084 g) |
| Pi J2 button header (on each Pi 5, not on this board) | Adafruit 5938, solderless press-fit 2.54 mm male header, break-apart strip of 36 pins; 2 pins per Pi, pressed into the Pi's J2 holes with pliers. Stock 15 Dec: out at Adafruit, Core Electronics and SB Components; Opencircuit (NL) 10 to 12 days; Jameco 12-week lead. Plan B: the helper solders 2 pins of an ordinary 2.54 mm header into J2 | adafruit.com/product/5938, opencircuit.shop | 2 pins per Pi | 2 strips (72 pins: 10 needed + practice) |

**Decided (Adi, 12 Dec):** order now; buy the first three lines from DigiKey with the boards; a helper solders these six large through-hole parts when the boards arrive (about 15 minutes). JLC Global Sourcing was not taken because it adds 9 to 15 days and puts the Jan 4 deployment at risk.

- The fuse-holder holes are 1.8 mm.
- Cables: `out/HARNESS.md` (every plug, terminal, cavity and tag).
- Pi J2 button header (15 Dec 2026, D-103 e): the panel button reaches the Pi through J1001 cavities 14 / 15 and a 2-way 2.54 mm crimp plug onto two press-fit pins in the Pi's J2. Raspberry Pi's documentation: J2 is the only way to wake a halted Pi 5; GPIO3 wake does not apply to the Pi 5. Fitting: `out/HARNESS.md`.
- Pack NTC for every pack and wing lead: 10 k +/- 1 %, B 3380 to 3435 +/- 1 %.

## 6. DNP bypass strips: add a wire if you ever fit one
- JP302, JP322, **JP401**, JP431 (pack / dock to BAT_BANK): the BAT_BANK side of each sits on a 0.4 mm track. If you fit one, add a wire from its BAT_BANK pad to the BAT_BANK bus, or the track opens.
- JP103, JP104 (CHG_BUS): their CHG_BUS side reaches the bus through 0.8 mm inner straps only. Same rule: add a wire.

## 7. Harness tags
The pack and NTC headers are the same parts, so a plug fits the wrong socket. Every harness end gets a printed tag and a colour band. The silk beside each header carries the tag text (the colour is on the harness only).

| Header | Silk text | Harness tag | Colour band |
|---|---|---|---|
| J301 (pack A1 power) | A1 PACK | A1 PACK | blue |
| J101 (pack A1 NTC) | A1 NTC | A1 NTC | blue |
| J321 (pack A2 power) | A2 PACK | A2 PACK | yellow |
| J102 (pack A2 NTC) | A2 NTC (vertical, right of the header) | A2 NTC | yellow |
| J401 (dock R power) | DOCK R | DOCK R | green |
| J402 (dock R NTC) | DR NTC | DOCK R NTC | green |
| J431 (dock L power) | DOCK L | DOCK L | white |
| J432 (dock L NTC) | DL NTC | DOCK L NTC | white |

Other silk tags: PV IN with PV+ / PV- at J201; STARLINK with SL+ at J1201; PI at J1001; AUDIOMOTH at J1401; PI USB at J1402; BUTTON at J1701; 10A at each fuse; board name, revision and date.

Rule: plug like to like, colour to colour. A swapped NTC lead gates a pack on the wrong temperature and nothing in hardware notices. Plugs, terminals and cavities for every harness: `out/HARNESS.md`.

## 8. Questions JLC may ask, with the answer
1. "Which holes do we fill?" Every 0.20 and 0.30 mm hole, including the six in the U1201 pad.
2. "Mask bridge too narrow at U106 / U101 / U465 / U501 / U1201 on 2 oz: open as a window?" Yes.
3. "Track / space 0.15 mm on 2 oz?" The board is at 0.15 / 0.15 mm, JLC's stated 2 oz multilayer limit. One JLC article says 0.16 mm; if they object, ask them to accept 0.15 mm in writing before paying.
4. "Edge rails: V-cut?" No, mouse bites.
5. "Paste on pads with no part" (the 20 DNP parts): intended.
6. "J1001 ring 0.24 mm, under your 2 oz PTH row of 0.254 mm": accept.

## 9. Short bring-up (full steps in `out/BRINGUP.md`)
1. Visual check, then a meter check for shorts on every rail and on the PV / pack inputs to GND. No packs, no Pi.
2. First power-up from a current-limited bench supply (12 to 15 V, 100 to 200 mA) on one input. Watch the current; stop at any jump.
3. Check the rails at their test points against the schematic values, then raise the limit.
4. Charger: check U101 REGN / DRV_SUP, then enable charging (JP102 is fitted, so CE is enabled by the pull-down), first with a dummy load or one pack on a limited supply. Check the U105 OVP path and the input-current reading.
5. Thermal check at full charge current: U101, the OVP FETs, the LM74800 / LM74700 paths, the Q108 source vias, and U1001 at full Pi load.
