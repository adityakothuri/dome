# Order notes, Dome A core board (order Sat 12 Dec 2026)

## STATUS: ORDERABLE (12 Dec 2026, D-101)
kicad-cli DRC on the saved board: **0 errors, 0 unconnected, 0 schematic-parity issues** (with refill and with the stored fills). ERC: 0 errors plus 1 accepted warning (U502.15). Power-path gate: 0 splits. Evidence: `out/final/`. Adi places the order. The agent orders nothing and spends nothing.

### What to upload to JLCPCB
- Gerbers + drill: `out/fab/dome-a-core_gerbers_jlc.zip`, a copy of `kicad/dome-a-core/copper-out/fab/`. It holds 6 copper layers (F, In1-In4, B), F/B mask, F/B paste, F/B silk, Edge.Cuts, PTH + NPTH Excellon (mm) with drill maps, and the gbrjob. B.Paste / B.Silk are near-empty because every assembled part is on the top.
- Assembly: `out/fab/BOM_JLC.csv` (Comment, Designator, Footprint, LCSC Part #; 136 lines, 329 parts, every line has an LCSC number) and `out/fab/CPL_JLC.csv` (329 rows, all Top, the same refs as the BOM). DNP parts, hand-fit parts and test pads are not in either file.
- On the JLC placement preview, check the rotation of the ICs, SOT-23, SOD-123W and polarised parts before confirming (kicad-cli rotations; JLC sometimes needs a per-footprint offset).

### Board options to pick on the quote
- **6 layers, 1.6 mm, 2 oz finished outer copper** (inner as JLC's 6-layer build-up gives). Confirm 2 oz outer and its price on the 6-layer quote.
- **Via-in-pad: resin filled and copper capped (POFV) for all vias.** JLC lists it as the 6-layer default. Read the fee off the quote. Order remark: "Via-in-pad, resin filled and copper capped: all vias (0.2 and 0.3 mm drill)". The in-pad vias that need it:
  - power 0.85 / 0.3 in pads: U322.4, C120.1, C416.1, Q408.5, C311.1 (session 11); R182.2, U302.4, the Q305 drain tab (session 12); the D104 tab (2) and D107 tab (3) (D-099);
  - U101 exposed-pad / thermal vias (paste stays the 12-window pattern, D-090c);
  - every 0.4 / 0.2 via at a pad centre (D-093a list `out/routing/s19/d093_audit.json`, plus U105.11 / C147.1 and the session 10-11 in-pad 0.4 vias).
- Solder mask over all other vias (tented). Fiducials FID1-FID3 keep their 2 mm openings.
- Teardrops: optional (KiCad PCB editor, Edit > Add Teardrops, then re-run the DRC). Not done.

### Stock
The Copper MCP server was down, so **LCSC stock has NOT been checked by a tool**. Check stock and any "extended part" fees on the JLC BOM page before paying, and do not let JLC swap a part without checking it.

### Hand work after assembly
- Fuse holders F301 / F321 / F401 / F431 (Keystone 3557-2, DigiKey 36-3557-2-ND) and fuses (Littelfuse 0891010.NXS): buy from DigiKey / loose, fit by hand (table below).
- Connectors J201, J301, J321, J401, J431, J1001 (and the other J headers): hand-fit (D-014).
- DNP bypass strips JP103 / JP104 (CHG_BUS) and JP302 / JP322 / JP431 (BAT_BANK): if one is ever fitted, add a wire link from its bus-side pad to the bus. JP401 is also DNP.
- Spare BTG7016A (U1201): order 15+.
- Pack NTC spec, for every pack / wing lead: 10 k +/-1 %, B 3380-3435 +/-1 %.
- Harness colour tags and the keyed Pi harness: "Harness tags" below and out/HARNESS.md.

### Short bring-up (full steps in out/BRINGUP.md)
1. Visual check, then check for shorts on every rail and on PV / pack inputs to GND with a meter. No packs, no Pi.
2. First power-up from a **current-limited bench supply** (e.g. 12-15 V, 100-200 mA limit) on one input. Watch the current; stop at any jump.
3. Check the rails at their test points (TP list in BRINGUP) against the schematic values, then raise the limit.
4. Then the charger: check the U101 REGN / DRV_SUP, then enable charging (CE), first with a dummy load / one pack on a limited supply. Check the U105 OVP path (CHG_BUS) and the input-current reading (ACP / ACN).
5. Thermal check at full charge current (U101, the OVP FETs, the LM74800 / LM74700 paths).

---
Started 10 Dec 2026 with D-089. Adi places the order; nothing here is ordered by the agent.

## Hand-fit parts and loose items (not on the JLC assembly BOM)

| Line | Part | Where to buy | Qty | Notes |
|---|---|---|---|---|
| Fuse holder F301 / F321 / F401 / F431 | Keystone 3557-2, low-profile MINI holder, through-hole | DigiKey 36-3557-2-ND (248,790 in stock, $0.99 at 10, 10 Dec). LCSC C352820 / JLC: stock 0, pre-order only | 4 per board + 2 spare | Solder by hand after JLC assembly. Test-fit one 0891 fuse in one holder as soon as they arrive (Keystone says "897 series", Littelfuse calls it 0891: D-089i). |
| Fuse in each holder | Littelfuse 0891010.NXS, 10 A 58 V low-profile MINI | LCSC C3661987 (loose parts order, not assembly) | 4 per board + 4 spare | Separate BOM line from the holder. Pushed in by hand. |
| J201, J301, J321, J401, J431, J1001 | as on the schematic (Molex Mini-Fit Jr / Micro-Fit 3.0) | see each part's Sourcing field | per board | Already hand-fit (D-014). |
| U1201 spares | BTG7016A-1EPW | LCSC / JLC | 15 | D-084 g. |

Net ties NT301 to NT432 are copper only: no part, not in the BOM, not in the placement file.

## Harness tags (D-089k, audit B M4)

The pack and NTC headers are the same parts, so a plug fits the wrong socket. Every harness end gets a printed tag and a colour band, and the board has the same words in silk beside each header.

| Header | Tag on harness and silk | Colour |
|---|---|---|
| J301 (pack power) and J101 (NTC) | A1 PACK / A1 NTC | blue |
| J321 and J102 | A2 PACK / A2 NTC | yellow |
| J401 and J402 | DOCK R / DOCK R NTC | green |
| J431 and J432 | DOCK L / DOCK L NTC | white |

Rule: plug like to like, colour to colour. A swapped NTC lead gates a pack on the wrong temperature and nothing in hardware notices. BRINGUP and FIELD_SERVICE check the tags before power.

For the PCB session (silk): put the tag text above beside each of the eight headers, at least 1.0 mm text.

## Board build notes (D-090, 10 Dec 2026)
- (superseded by D-097: 6 layers) Stack-up: 4 layers, 1.6 mm, **2 oz finished outer copper** (F.Cu / B.Cu 0.070 mm in the board file, D-031, TI checklist L3), inner 1 oz / 0.5 oz as the JLC build-up offers; confirm the build-up at order.
- Vias: two sizes. Power nets 0.85 / 0.3 mm (D-031); signal and GND-stitching vias 0.6 / 0.3 mm (D-090a, JLC drilling rule "Via diameter should be 0.1mm(0.15mm preferred) larger than Via hole size").
- **Vias in pads (U101 exposed pad, 16 thermal vias): order "via in pad, filled and capped" (JLC Via-in-Pad process / epoxy filled + plated over).** If not taken, at least tent / plug them from the bottom. All other vias: tented (solder mask over vias).
- **D-093a: order the JLC Via-in-Pad process (resin / epoxy filled + copper capped, POFV) for the whole board.** Vias in SMD pads: U101 exposed pad (16), U101 thermal / EP vias, and 0.4 / 0.2 mm signal and GND vias at pad centres (list: `out/routing/s19/d093_audit.json`). JLC asks: "please leave a note or upload an image along with your design files to explain which vias should be filled" and "specify the plugging diameter in order remarks": remark "Via-in-pad, resin filled and capped: all vias (0.2 and 0.3 mm drill)". **Fee on 4 layers: NOT ON FILE** (JLC pages say only "default for 6-layer and above" / "free" for 6+ layers); read it off the quote before paying, and confirm 4-layer availability. Without POFV the 0.4 / 0.2 in-pad vias wick solder: do not order without it.
- U101 exposed-pad paste: 12 windowed apertures, 71.8 % coverage (TI guidance about 72 %), not 100 % over the vias (D-090c).
- Fiducials FID1-FID3: keep their 2.0 mm mask openings clear; no copper or silk added there (D-090).

## Session 9 notes (D-097 / D-098, 12 Dec 2026; at that time 25 connections were open, now closed)
- **Stack-up: 6 layers** (F / In1 GND / In2 sig / In3 sig / In4 GND / B), 1.6 mm. Outer copper 2 oz in the board file. Read the 2 oz option and its price off the 6-layer quote (JLC's page lists 1 / 2 oz for multilayer).
- **Via-in-pad POFV (resin filled, copper capped): order it for all vias.** On 6+ layers JLC says it is "the default" and resin filling "free". Check the fee on the quote. The board has 0.4 / 0.2 mm vias inside IC courtyards and pads (D-093a / D-098 a), plus 0.45 / 0.2, 0.6 / 0.3 and 0.85 / 0.3 vias.
- **U101 exposed-pad vias: filled and capped** (same POFV process). Paste stays the 12-window pattern.
- Fuse holders Keystone 3557-2 (DigiKey 36-3557-2-ND) and fuses Littelfuse 0891010.NXS: hand-fit, see the table above.
- **15+ spare BTG7016A** (U1201).
- **Pack NTC spec** (every pack / wing lead): 10 k +/-1 %, B 3380-3435 +/-1 %.
- Harness colour tags and the keyed Pi harness: see "Harness tags" above and out/HARNESS.md.
- **Fallback bypass strips JP302 / JP322 / JP401 / JP431 (DNP):** the BAT_BANK side of JP302 / JP322 / JP431 sits on a 0.4 mm path (D-098 e). If you fit one, add a short wire from its BAT_BANK pad to the BAT_BANK bus.
- **Copper MCP was unavailable in session 9.** The JLC pack will be built with kicad-cli (scripts/fab_pack_cli.sh). That path does not check LCSC stock: check stock on the JLC BOM page before paying.
- Teardrops: optional GUI step (KiCad PCB editor, Edit > Add Teardrops), then re-run the DRC.

## Added 12 Dec 2026 (D-099)
- Via-in-pad, resin filled and copper capped (JLC 6-layer POFV default): besides the D-093 0.4 mm vias, 0.85 / 0.3 power vias sit in the D104 tab (2) and the D107 tab (3). Name them in the order remarks with the others.
- DNP bypass strips JP103 / JP104: their CHG_BUS side reaches the CHG_BUS bus through 0.8 mm inner straps only. If one is ever fitted, add a wire from the strip's CHG_BUS pad to the CHG_BUS bus (same as JP302 / JP322 / JP431 on BAT_BANK).
- (Status then: 19 unconnected. Now closed, see the top.)
