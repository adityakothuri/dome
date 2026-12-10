# Order notes, Dome A core board (order Sat 12 Dec 2026)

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
