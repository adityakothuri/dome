# Dome A board: connector selection

Rev 1, 2026-10-29. Covers the D2 families (design review C6/D2), the D10/D23 current
limits, the D21 switch LED and the small connectors in spec Rev B.1 "CONNECTORS".
Edge zones are from `docs/plan.md` §3. The JLC stock figures come from
`scripts/jlc_search.sh` and the JLC API on 2026-10-29. Every part listed is
**Extended**: none of them is JLC Basic.

Tags: **[DS]** read in a manufacturer datasheet or drawing (source in §9).
**[Molex data]** read in Molex part-data sheets mirrored by RS, icgoo or chipdip
(molex.com timed out from here). **[model]** measured from the EasyEDA 3D model
pulled with easyeda2kicad (third-party, not a manufacturer model). **[JLC]** is the
JLC/LCSC listing. **[assumed]** means I could not read it anywhere, so check it.

## 1. Constraints applied

- Height: ≤ 14 mm above the board top **including the mated plug**. All picks are
  side-entry, so the wire leaves parallel to the board and there is no cable bend above
  the board.
- Field use: 60 °C ambient plus the contact's own temperature rise. Molex rates current
  at **30 °C rise**, so a contact at full rating reaches about 90 °C, under the 105 °C
  Molex limit. JST rates −25…+85 °C **including** rise, which leaves 25 °C of rise at
  60 °C ambient.
- Locking, polarized, and no plug can enter another function's header (D2). The Molex
  Mini-Fit Jr and Micro-Fit headers have one walled pocket per circuit (SD-5569 and
  SD-43650 front views), so a plug from a different family or pitch cannot enter
  [DS, drawing geometry; confirm with a physical try at bring-up].
- Flat underside, 0.5 mm above the tray. **THT tails and plastic pegs stick out about
  1.3–2 mm below a 1.6 mm board.** They must be trimmed flush after soldering (the
  spec allows trimming), or use SMT parts. I picked SMT wherever a stocked SMT part
  exists.

## 2. Family A: battery in + B-bus in (≥ 15 A, two pins per pole)

| | **Molex Mini-Fit Jr 5569, 2×2 R/A (chosen)** | Amass XT60PW-M | Amass MR30PW |
|---|---|---|---|
| Rating | HCS terminals, 16 AWG, 4-circuit dual-row, wire-to-board: **11.5 A per pin** at 30 °C rise; 600 V [DS PS-45750-001 §5.6, §5.1] | 30 A class [not read: LCSC PDF C98732 is image-only] | 15 A, DC 500 V [DS Amass] |
| Locking | Yes: positive latch | **No latch** (friction fit) | **No.** The datasheet's "带卡扣" (latch) option box is unticked; it holds by 1.8–4 kg friction only [DS] |
| Stock | C587487 (gold) 6809; C293510 (tin) 6906 | C98732 13 964 | C19268034 4011 |
| Verdict | **Chosen** | Rejected: not latching | Rejected: not latching |

TE Mini-Universal MATE-N-LOK, Würth WR-MPC4 and Micro-Fit+ were not checked (no
datasheet reached). WR-MPC4 is 4.2 mm pitch and probably intermates with Mini-Fit,
so it adds nothing here.

**Chosen: Molex 39-30-1042 (5569-04A2G-210), gold, UL94V-0, right-angle, 2×2.**

| Item | Value |
|---|---|
| Function | J1 battery A-pack in; J2 B-bus in (same part) |
| LCSC / JLC stock | **C587487**, 6809, Extended. Tin alternative 39-30-1040 = C293510 (6906) |
| Current | 11.5 A per pin with 16 AWG HCS, all 4 circuits loaded, 30 °C rise [DS PS-45750-001 C1 2010, wire-to-board table]. Two pins per pole: about 7.5 A per pin at 15 A, so the rise is about (7.5/11.5)² × 30 ≈ 13 °C [calc], about 73 °C at 60 °C ambient. Operating limit −40…+105 °C [Molex data]. **Caveats:** the drawing note 10 says "parts are not designed for current sharing", so keep both wires of a pole the same gauge and length, joined at the far end. PS-45750-001 §5.3 gives HCS a "field temperature of 65 °C" for a 10-year life, which we exceed at full current [DS] |
| Voltage | 600 V [DS] |
| Locking | Yes, latch on the receptacle over a ramp on the header |
| Height mated | Header top **11.4 mm** including the latch ramp; body 10.0 mm [model C293510]. The Molex drawing gives the 2×2 face as 9.6 mm wide, but the height is not dimensioned [DS 55690002-SD]. **Mated height not found: [assumed] about 12.5–13 mm** (the receptacle latch arm sits on the 11.4 mm ramp). It is the tallest connector and must be checked against a 5557 receptacle STEP or a sample |
| Mating housing | 39-01-2040 (5557-04R): LCSC **C277696**, stock 45 150 |
| Crimp terminal | Mini-Fit Plus HCS, 16 AWG, gold: **45750-3211**, C259788, 15 932. Tin: 45750-3111, C293561, 31 809. Match the plating to the header (gold header + gold terminal) to avoid fretting corrosion under vibration |
| Wire | 16 AWG stranded, insulation OD 1.80–3.10 mm [DS PS-45750-001 §5.2] |
| Footprint | `Connector_Molex:Molex_Mini-Fit_Jr_5569-04A2_2x02_P4.20mm_Horizontal` (THT, 2 plastic pegs). Pegs (2.9 mm) and tails (3.6 mm) must be trimmed flush |
| Pins | Pair the poles **by column**: **1 + 3 = NEG** (BAT−), **2 + 4 = POS** (BAT+). The column pairing holds whichever row is which, and gives one pour per pole entering from one side |

J1 and J2 can cross-mate. That is allowed by D2: they are the same 12 V bus, and each
input has its own fuse and polarity FET.

## 3. Family B: Starlink out + Witty Pi out (Micro-Fit 3.0, keyed by geometry)

| | **Molex Micro-Fit 3.0 (chosen)** | JST VH 2-pin vs 3-pin | Mini-Fit Jr 2×1 vs 1×3 |
|---|---|---|---|
| Rating | 18 AWG, wire-to-board: 8.5 A (2-circuit), 6.5 A (6-circuit), 30 °C rise; agency 600 V UL [DS PS-43045 rev P] | 10 A (AWG 16), 250 V [DS] | 9.5–10.5 A (18 AWG) [DS] |
| Keying between the two | 2×2 plug cannot enter a single-row 1×3 shroud, and the 1×3 plug (about 12.6 mm long) cannot enter the 2×2 shroud (about 10 mm wide). Per-circuit pockets [DS SD-43650-001] | VH headers are only partly shrouded, so a 2-pin plug can sit on two posts of a 3-pin header. **Fails D2 keying** | Works, but it is the same family as A, so a Starlink plug fits a battery header. **Fails D2** |
| Verdict | **Chosen** | Rejected | Rejected |

**Starlink out: Molex 43045-0409, Micro-Fit 3.0 R/A 2×2, SMT with solder tabs.**

| Item | Value |
|---|---|
| LCSC / stock | **C587569**, 1343, Extended (tin). THT alternative 43045-0400: C122413, 60 025 (needs its plastic peg trimmed) |
| Current | 2 pins per pole. The 4-circuit 18 AWG value lies between 8.5 A and 6.5 A; I use 6.5 A [DS]. At the 5.5 A limit that is 2.75 A per pin, about 5 °C rise [calc]. Fuse 6.3 A (D8) |
| Voltage | 600 V UL / 250 V IEC agency rating [DS PS-43045 §4.1] |
| Locking | Yes, positive latch |
| Height mated | **10.29 mm** ("Mated Height", Molex part data for the 43045 R/A dual-row 0408/0807/1000 parts, same housing) [Molex data]. Header alone 8.75 mm [model C122413] |
| Mating housing | 43025-0400: **C122417**, 9599 |
| Crimp terminal | 43030-0038, 18 AWG, tin: **C259772**, 100 570. 43030-0001 / -0007 are 20–24 AWG |
| Wire | 18 AWG, insulation OD ≤ 1.85 mm [DS PS-43045 §4.2]. The Starlink 5521 cable is 2-core, so split each conductor into two 18 AWG tails with a sealed splice inside the box. If you would rather avoid the splice, use **43045-0200** (2×1, C122431, 14 122, THT, footprint `Molex_Micro-Fit_3.0_43045-0200_2x01_P3.00mm_Horizontal`) at one pin per pole: 8.5 A per pin, about 13 °C rise at 5.5 A [calc]. It is still keyed against the 1×3 |
| Footprint | `Connector_Molex:Molex_Micro-Fit_3.0_43045-0410_2x02-1MP_P3.00mm_Horizontal`. Its description lists 43045-0409 as a compatible alternative; all pads are SMD, so the underside stays flat |
| Pins | **1 + 3 = GND**, **2 + 4 = +15V_SL** (column pairing, as for family A) |

**Witty Pi out: Molex 43650-0312, Micro-Fit 3.0 R/A 1×3, SMT with solder tabs.**

| Item | Value |
|---|---|
| LCSC / stock | **C114109**, 5469, Extended. THT alternative 43650-0300: C503478, 7594 |
| Current | 2 of 3 circuits loaded at 18 AWG: 8.5 A per pin, 2-circuit value from PS-43045 [DS]. The single-row PS-43650 was not read, so applying it here is [assumed]. The load is ≤ 2.9 A worst case, behind a 5 A fuse |
| Voltage | 600 V [Molex data] |
| Locking | Yes |
| Height mated | **6.98 mm** (Molex part data for 43650-0311, same R/A SMT housing family) [Molex data]. Header body 4.37 + 1.20 (latch) = 5.57 mm [DS SD-43650-001] |
| Mating housing | 43645-0300: **C259740**, 21 847 |
| Crimp terminal | 43030-0038, 18 AWG: C259772 |
| Wire | 18 AWG, ferrules at the Witty Pi KF350 end |
| Footprint | `Connector_Molex:Molex_Micro-Fit_3.0_43650-0312_1x03-1MP_P3.00mm_Horizontal` (official, all SMD) |
| Pins | **1 = WP_VIN+** (switched, fused bus), **2 = no contact** (leave the cavity empty, pad no-connect), **3 = GND**. The 6 mm spacing also widens creepage |

SD-43650-001 note 6: the header must sit **within 10.16 mm of the PCB edge**, or the
receptacle hits the board [DS]. Apply the same rule to every Micro-Fit position.

## 4. Family C: PV pigtail (10 A, ≤ 46 V + surge)

| | **JST VH S2P-VH (chosen)** | Phoenix MSTB 2,5/2-GF-5,08 + MSTB 2,5/2-STF-5,08 | Amass XT30 / MR30 |
|---|---|---|---|
| Rating | 10 A (AWG 16), 250 V AC/DC, 1500 VAC withstand, −25…+85 °C including rise [DS JST VH] | 12 A, 250 V; 320 V (III/2); 4 kV surge [DS Phoenix] | MR30: 15 A, 500 V DC [DS] |
| Locking | Yes, locking header + housing lock [DS] | Yes, screw flange (M3 screws into the header flange) | No (see §2) |
| Height | See below, about 11 mm [assumed] | **15 mm mated** (dashed plug outline on the header drawing) [DS 1776508 p4]. **Exceeds 14 mm** | n/a |
| Stock | C160355, 3764 | Header C480526 (2921); plug C480522 (653) | |
| Verdict | **Chosen** | Rejected only on height. Electrically it is the best choice (surge rating, screw terminals, no crimp tool in the field) | Rejected: no latch |

**Chosen: JST S2P-VH(LF)(SN), side entry with PCB stabilizer.**

| Item | Value |
|---|---|
| LCSC / stock | **C160355**, 3764, Extended |
| Current | 10 A per pin at AWG 16, within −25…+85 °C including rise [DS]. The PV current is Isc ≈ 6 A (2 panels in series), so at 60 °C ambient the needed rise is about (6/10)² of the rated rise [calc]. **There is no JST derating curve for 10 A at 60 °C**, so the full 10 A at 60 °C is [assumed]. JST also warns not to parallel contacts |
| Voltage | 250 V. Voc ≤ 46 V. There is no surge rating in the catalogue; the wall arrester and SMCJ48A take the surge |
| Locking | Yes |
| Height mated | Header top **8.6 mm** [model C160355]. VHR-2N cross-section is **10.5 mm including the lock** and 7.86 mm wide [DS JST p2]. **Mated height [assumed] about 10.5–11.5 mm**: the post height above the board is not dimensioned on the S2P-VH drawing |
| Mating housing | VHR-2N: C595405 (black), 28 464. Note 2 of the catalogue: VHR-2N is the only housing for the 2-pin shrouded header |
| Crimp terminal | **SVH-41T-P1.1** (20–16 AWG): **C160350**, 191 935. SVH-21T-P1.1 (22–18 AWG): C160349 |
| Wire | 16 AWG, insulation OD 1.7–3.0 mm [DS] |
| Footprint | `Connector_JST:JST_VH_S2P-VH_1x02_P3.96mm_Horizontal` (THT; trim the tails and the stabilizer) |
| Pins | **1 = PV+**, **2 = PV−** (to the low-side reverse FET) |

Cross-mating, checked by drawing geometry: a VH plug (a single 7.86 × 5.7 mm body)
cannot enter the per-circuit pockets of a Mini-Fit or Micro-Fit header. This blocks
the dangerous case (C6: PV into battery or into an output). Whether a Mini-Fit plug
could be forced onto the partly shrouded VH header is not verified. That direction
would put 13 V onto the PV input, which the reverse FET handles. Check it with a
sample.

## 5. Small connectors

| Function | Chosen | Rejected alternative (reason) |
|---|---|---|
| Battery NTC (2-pin) | **JST GH SM02B-GHS-TB**, SMT R/A, "secure locking" | JST PH S2B-PH-K: housing PHR-2 is listed "Non-Latching" [JLC] |
| Switch LED ring (2-pin, D21) | **JST PA S02B-PASK-2**, THT R/A, "secure locking device" | PH (non-latching). Using a different family from the NTC means the two 2-pin cables cannot be swapped |
| Qwiic sensor | **JST SH SM04B-SRSS-TB** (required by the spec) | None. SH is **not latching** (SHR-04V-S is listed "Non-Latching" [JLC]); fix the plug with an RTV dot or a tie-down |
| SWD | **Tag-Connect TC2030-IDC-NL pads**: zero height, no part | 2×5 1.27 mm SMD header: about 6 mm tall plus the cable, and a part to buy |
| Pi ribbon | **BOOMELE 2.54-2*20P Bent Header**, R/A shrouded box header with key slot | HCTL NJ-2.54-2*20PW (C2906134): 70 mm long with ejectors [model], too long. Würth 61204021621 (C7433390): only 51 in stock; orientation not checked |

| Item | NTC: SM02B-GHS-TB | LED: S02B-PASK-2 | Qwiic: SM04B-SRSS-TB | IDC: 2×20 R/A box |
|---|---|---|---|---|
| LCSC / stock | **C189893**, 26 770 | **C265094**, 4596 | **C160404**, 67 096 | **C9145**, 1914 |
| Current / voltage | 1 A (AWG 26), 50 V [DS] | 3 A (AWG 22), 250 V [DS] | 1 A (AWG 28), 50 V [DS] | 2.5 A, 250 V [DS BOOMELE] |
| Temp | −25…+85 °C incl. rise [DS] | same [DS] | same [DS] | −25…+85 °C [DS] |
| Locking | Yes | Yes | **No** | Shrouded and keyed; no latch |
| Height | Header 4.25 mm [DS]. Plug inside the header, so ≈ 4.3 mm mated [assumed] | Header 6.4 mm [model]; mated not read [assumed ≤ 8 mm] | Header 2.9 mm [DS]; mated ≈ 2.9 mm [assumed] | Header body 8.75 mm [DS]; ribbon socket sits inside the shroud and the ribbon leaves flat, so ≈ 8.8 mm [assumed] |
| Housing | GHR-02V-S (genuine not stocked at LCSC; clone A1257H-2P C339038) | PAP-02V-S: C161863, 37 886 | SHR-04V-S: C385125, 8217 (or ready-made Qwiic cables) | 2×20 IDC socket with key + 28 AWG ribbon (buy a ready-made keyed 40-pin GPIO cable; LCSC stock of 3M 89140-0101 is only 19) |
| Terminal | SSHL-002T-P0.2: C189897, 1 087 389 | SPHD-001T-P0.5 (22–26 AWG): C246755, 324 793 | SSH-003T-P0.2-H: C263995, 496 649 | n/a (IDC) |
| Wire | 26–30 AWG | 22–26 AWG | 28–32 AWG | 28 AWG flat ribbon |
| Footprint | `Connector_JST:JST_GH_SM02B-GHS-TB_1x02-1MP_P1.25mm_Horizontal` | **none official: import C265094** with easyeda2kicad | `Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` | `Connector_IDC:IDC-Header_2x20_P2.54mm_Horizontal` (check against the C9145 import before use) |
| Pins | 1 = NTC (to the LT8491 temperature input, via ESD + series R, M8), 2 = NTC_RTN (AGND) | 1 = LED+ (supply via resistor), 2 = LED− (N-FET drain) | 1 = GND, 2 = 3V3, 3 = SDA, 4 = SCL (Qwiic) | §6 |

SWD footprint: `Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical` (NPTH
alignment holes only). Pins: 1 = VTref 3V3, 2 = SWDIO, 3 = NRST, 4 = SWCLK,
5 = GND, 6 = SWO (NC on STM32G0). The pin numbering follows the usual TC2030 Cortex
pinout [assumed; check the Tag-Connect sheet].

## 6. 40-pin ribbon pin map (from board_definition §6)

| Pin | Net on this board | Pin | Net on this board |
|---|---|---|---|
| 1, 17 | PI_3V3 (buffer supply + Pi-alive sense) | 2, 4 | **NC** (Witty Pi 5 V) |
| 3 | PI_SDA (via isolating buffer, D7) | 5 | PI_SCL (via buffer) |
| 7 | GPIO4 → MCU NRST (D1, proposed) | 8 | GPIO14 TXD → MCU RX (VE.Direct) |
| 10 | GPIO15 RXD ← MCU TX | 11 | GPIO17 heartbeat in |
| 13 | GPIO27 alert out | 24 | GPIO8 Starlink request (active low) |
| 37 | GPIO26 → MCU BOOT0 (D1, proposed) | 27, 28 | **NC** (ID_SD/ID_SC) |
| 6, 9, 14, 20, 25, 30, 34, 39 | GND | all others | NC |

The Pi end plugs onto the Witty Pi's **unshrouded** stacking header, so that end
can go on reversed or offset. Mark pin 1 on the ribbon and on the Witty Pi.

## 7. Findings to carry into checkpoint 3 (placement)

1. **The x = 54 edge is over-subscribed.** A 2×20 R/A box header is **58.4 mm long**
   [model C9145]; M1's "about 56 mm" was unchecked. Plan §3 gives it and the Witty Pi
   output y 5–40 (35 mm). On x = 54 the total is: IDC 58.4 + two Mini-Fit (≈ 10 mm
   each) + Witty Pi (12.7 mm) ≈ 91 mm, more than 85 mm. Options:
   - move the Witty Pi output to the y = 0 edge. The y = 0 total would be Starlink 10.2
     + Witty Pi 12.7 + Qwiic 6 + GH 5.8 + PA 6 ≈ 41 mm of about 51 mm usable;
   - re-site battery/B-bus. If the IDC takes y ≈ 2–61, the Mini-Fits land at y 61–84,
     beside the fuse block and in the heat zone.

   This needs your decision.
2. **THT protrusions:** Mini-Fit (pegs + tails), VH, PA and IDC tails all exceed the
   0.5 mm tray gap. Either trim flush after soldering (a JLC THT post-op or by hand),
   or get tray cut-outs from the CAD side.
3. **3D models:** the installed KiCad 3D library has none of the Molex/JST models these
   footprints reference (only 89 files in `Connector_Molex.3dshapes`, all KK). The
   GitLab and Molex downloads were blocked from here. The spec requires manufacturer
   STEP, **including mating plugs**, for the envelope check. EasyEDA models (header
   only) are in the scratchpad as a stopgap.
4. **Tallest mated part:** Mini-Fit Jr at about 12.5–13 mm [assumed]. That is 1 mm
   of margin; verify it before layout freeze.

## 8. Summary table

| Connector | Chosen MPN | LCSC | KiCad footprint | Pins |
|---|---|---|---|---|
| J1 Battery A | Molex 39-30-1042 | C587487 | Connector_Molex:Molex_Mini-Fit_Jr_5569-04A2_2x02_P4.20mm_Horizontal | 4 (1,3 NEG; 2,4 POS) |
| J2 B-bus | Molex 39-30-1042 | C587487 | same | 4 (1,3 NEG; 2,4 POS) |
| J3 Starlink out | Molex 43045-0409 | C587569 | Connector_Molex:Molex_Micro-Fit_3.0_43045-0410_2x02-1MP_P3.00mm_Horizontal | 4 (1,3 GND; 2,4 +15 V) |
| J4 Witty Pi out | Molex 43650-0312 | C114109 | Connector_Molex:Molex_Micro-Fit_3.0_43650-0312_1x03-1MP_P3.00mm_Horizontal | 3 (1 +, 2 empty, 3 GND) |
| J5 PV pigtail | JST S2P-VH(LF)(SN) | C160355 | Connector_JST:JST_VH_S2P-VH_1x02_P3.96mm_Horizontal | 2 (1 PV+, 2 PV−) |
| J6 Battery NTC | JST SM02B-GHS-TB(LF)(SN) | C189893 | Connector_JST:JST_GH_SM02B-GHS-TB_1x02-1MP_P1.25mm_Horizontal | 2 |
| J7 Switch LED | JST S02B-PASK-2(LF)(SN) | C265094 | import C265094 (easyeda2kicad) | 2 |
| J8 Qwiic | JST SM04B-SRSS-TB(LF)(SN) | C160404 | Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal | 4 |
| J9 Pi ribbon | BOOMELE 2.54-2*20P Bent Header | C9145 | Connector_IDC:IDC-Header_2x20_P2.54mm_Horizontal (verify vs C9145) | 40 |
| J10 SWD | Tag-Connect TC2030-IDC-NL (pads) | n/a | Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical | 6 |

## 9. Sources (local copies in the session scratchpad `connectors/ds/`)

- Molex SD 55690002 (Mini-Fit Jr R/A header), via LCSC C293510 PDF.
- Molex PS-45750-001 rev C1 (HCS current table):
  https://static.chipdip.ru/lib/773/DOC033773860.pdf
- Molex PS-43045 rev P (Micro-Fit derating, agency ratings):
  https://cdn.eicom.ru/media/PDF/183992.pdf
- Molex SD-43650-001 (Micro-Fit single-row R/A):
  https://static.chipdip.ru/lib/955/DOC011956363.pdf
- Molex part data with "Mated Height":
  - 430450408: https://docs.rs-online.com/c2e2/A700000015100040.pdf
  - 430450807: https://docs.rs-online.com/e761/A700000014857188.pdf
  - 436500311: https://docs.rs-online.com/f233/A700000014857360.pdf
- JST VH, GH, PA, SH catalogues and BOOMELE box header: via the LCSC PDFs for C160355,
  C189893, C265094, C160404, C9145.
- Phoenix 1776508 and 1777989 catalogue extracts, via LCSC C480526 and C480522.
- Amass MR30PW, via LCSC C19268034. The XT60PW PDF (C98732) is image-only and was not
  read.
- **Not reachable:** molex.com (timeout), jst-mfg.com, te.com, digikey.com (403), and
  the KiCad 3D GitLab. Not found anywhere: Molex PS-5556-001 and the 5557 receptacle
  drawing.
