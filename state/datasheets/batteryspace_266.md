# BatterySpace product 266: LiFePO4 26650 pack 12.8 V 6.6 Ah 84.48 Wh, 16 A rate (the dock / wing pack, D-082)

Source: vendor product page https://www.batteryspace.com/12.8V-6.6Ah-84Wh-16A-rate-for-Diving-light.aspx
(read 6 Dec 2026, HTTP 200, no redirect). This is a web product page, not a PDF datasheet: there are no page numbers. The quotes below are verbatim page text.
The same page was recorded independently by the enclosure project on 21 Nov 2026 (`~/dome/dome_cad/reports/rev10/audit/sources/datasheet_facts.md`, "BatterySpace product 266"). Both reads agree.

Title: "LiFePO4 26650 Battery: 12.8V 6.6Ah (84Wh, 16A rate, 26650-3300) - UN38.3 Passed". Product ID 266.
Wire options (part numbers):
- LFP-4S2P-14A: 6" 18 AWG open wires.
- CU-J394: 12" 14 AWG open wires.
- LFP-4S2P-14A-V1: 6" 14 AWG with Anderson connectors.

| Item | Page text | Value used |
|---|---|---|
| Nominal / peak / cut-off | "12.8V (Rate)", "14.6V ( peak)", "9.2V ( cut-off)" | 12.8 V / 14.6 V / 9.2 V |
| Capacity | "6.6 Ah or 84.48 wh" | 6.6 Ah, 84.48 Wh |
| Cells | "8pcs LFP-26650-3300 cells in 4S2P configuration" | 4S2P |
| Size, weight | "140mm(5.5") x 56mm(2.2") x 65mm(2.6")", "816 grams" | 140 x 56 x 65 mm, 816 g |
| Protection (PCM) | "1 x PCM (16A limited)"; "Over drain ( >16 Amp)" | **16 A** over-current |
| Over-charge | "Overcharge (> 15.6V)" | 15.6 V |
| Over-discharge | "Over discharge (<9.2 V)" | 9.2 V |
| Short circuit | "Short circuits" | listed, no threshold or delay given |
| Max discharge | "16A Max ( Load consumption should be less than 147.2W)" | 16 A |
| Max charge | "Max charging current 6.6A" | **6.6 A** |
| Standard charge | not on the page (the page recommends a separate 3.0 A charger, about 3.1 h) | NOT FOUND |
| Temperature | "Charge: 0 to 45°C; Discharge: -20 to 60°C; Storage: -10 to 35°C" | charge 0 to 45 C |
| NTC / thermistor | not on the page | **none** |
| Polyswitch | not on the page | none on file |
| UN38.3 | "UN38.3 Passed" in the title; no report number given | claimed, no certificate on file |

NOT ON FILE: the PCM's trip delay, the short-circuit trip threshold and delay, internal resistance. The PCM's own sheet (ProdID 5175) is read in the section below: its over-current trip is 90 to 110 A, not 16 A.

Supersedes the following board records for the dock packs. They came from a different BatterySpace 2X4S flat "7A rate" part, which was carried under the name "PR-CU-R567":
- 7 A protection + 7 A polyswitch
- 1.32 A standard / 3.3 A maximum charge
- 8 V cut-off

## The pack's PCM: BatterySpace product 5175, PCM-LFP12.8V16A (added 6 Dec 2026 after critic 2026-12-06_D082_dock_pack C1)
Source: spec sheet http://www.batteryspace.com/prod-specs/5175_1.pdf (one page, image; read by eye 6 Dec 2026; copy in `refs/datasheets/batteryspace_pcm_5175.pdf`), and the product page https://www.batteryspace.com/pcmprotectioncircuitmodulefor4cells128vlifepo4batterypackat16alimited.aspx.
Verbatim:
- "Apply for 4 Cells LiFePO4 Battery Pack with discharging current < 16A"
- "Adopt seiko S-8254 protection IC"
- "Overcharge protection voltage for single cell: 3.90±0.025V"
- "Overdischarge protection voltage for single cell: 2.3±0.08V" (pack: 8.88 to 9.52 V)
- "**Overcurrent detection protection: 90～110A**"
- "Maximal continuous discharging current: 16A"
- "Short circuit protection: Automatic Recovery"
- "Protection circuitry resistance (B+ TO P+): ≤50mΩ"
- Product page: balancing "after battery pack is fully charged"; "allow 30 minutes for pack to balance".

**Correction to the table above:** "16 A" is the pack's continuous RATING, not its trip. The PCM's over-current trip is **90 to 110 A**. Its delay and the short-circuit threshold and delay are NOT ON FILE (S-8254 settings are set by the module's own capacitors and are not given).
