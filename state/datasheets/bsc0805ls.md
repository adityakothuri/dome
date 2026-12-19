# BSC0805LS (Infineon): replaces BSC070N10LS5ATMA1 on Q101-Q104, Q108, Q109, Q201 (D-105, 19 Dec 2026)

Source: `refs/datasheets/bsc0805ls.pdf`, Infineon "Final Data Sheet Rev. 2.1, 2021-12-06" (infineon.com, infineon-bsc0805ls-datasheet-en.pdf). Compared against `bsc070n10ls5.md` (Rev. 2.2, 2023-03-08). Read from the PDF pages; nothing from memory.
Stock: LCSC C534374, JLC Extended, assembly stock 2707 (Copper parts_get, 19 Dec 2026). BSC070N10LS5ATMA1 (C3278731) had 3.

## Same as BSC070N10LS5 (every value identical)
- OptiMOS 5, 100 V, N-channel, logic level, 100 % avalanche tested, JEDEC qualified (p.1). PG-TDSON-8 (SuperSO8).
- Pins: 1-3 source, 4 gate, 5-8 drain (p.1).
- Table 2 (p.3): ID 79 / 61 / 14 A; ID pulse 318 A; EAS 55 mJ (50 A, 25 ohm); VGS +/-20 V; Ptot 83 / 2.5 W; Tj -55 to 150 C.
- Table 3 (p.3): RthJA 50 C/W on 6 cm2 (RthJC 0.9 typ / 1.5 max).
- Table 4 (p.4): V(BR)DSS 100 V; VGS(th) 1.1 / 1.7 / 2.3 V; IDSS 0.1 / 1 uA (25 C), 10 / 100 uA (125 C); RDS(on) 6.0 / 7.0 mohm at 10 V, **7.7 / 8.5 mohm at 4.5 V**; RG 1.0 / 1.5 ohm.
- Table 5 (p.4): Ciss 2100 / 2700, Coss 340 / 440, Crss 16 / 28 pF.
- Table 6 (p.4): Qgs 7, Qg(th) 4, Qgd 6 / 8, Qsw 9, **Qg 16 / 20 nC (0 to 4.5 V)**, plateau 3.2 V, Qg(sync) 26 nC, Qoss 41 / 54 nC.
- Table 7 (p.5): IS 70 A, VSD 0.9 / 1.1 V, trr 21 / 42 ns, Qrr 12 / 24 nC.
- Recommended board pads (Figure 2, p.11): same drawing and numbers as BSC070N10LS5 p.11. The board footprint `Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm` is kept.
So every calc that uses BSC070N10LS5 numbers (thermal.md, charger_bq25756.md, gate-drive budget, Q201 / Q108 / Q109 rows) holds unchanged.

## Differences
- Outline drawing (Figure 1, p.10) is the older Z8B00003332 rev 04 drawing: A (height) 0.90 to **1.10** mm (BSC070: 0.90 to 1.20), D 5.15 to 5.49, E 5.95 to 6.35 mm. Body fits inside the footprint courtyard (5.95 x 7.49 mm). Height range sits inside the range the lid heat blocks and gap pads were designed for.
- JLC library footprint (EasyEDA, C534374): JLC->KiCad turn 0 degrees, worst signal-pad error 0.005 mm, origin offset 0.15 mm (BSC070 / C3278731: 0 degrees, 0.20 mm). CPL unchanged.
