# Littelfuse PICO II 251 series, very fast-acting: 0251010.MXL, 10 A (in-wing pack fuse, D-082)

Datasheet: "251/253 Series PICO II Very Fast-Acting Fuse", revised GD.03/28/24. LCSC-hosted copy https://atta.szlcsc.com/upload/public/pdf/source/20241025/393E8D4F3672314E81EC8D7D4B7AE36E.pdf, local copy `refs/datasheets/littelfuse_251_253.pdf` (gitignored). littelfuse.com blocks scripted fetches. Read 6 Dec 2026: text checked by the board session with pdftotext; the curve readings (~) are by the research agent.

| Item | Datasheet | Page |
|---|---|---|
| Part | amp code 010., catalogue 251010.; order code 0251010.MXL (M 1000 pcs, X loose, L RoHS + halogen-free) | p.2, p.3 |
| Body | 7.11 (.280") long, 2.80 (.11") max diameter; leads 0.64 (.025") for 0.062 to 10 A, 27.78 mm each side | p.3 |
| Voltage | 125 V (10.0 A row) | p.2 |
| Interrupting | "300 A @ 125VDC / 50A@125VAC", one merged cell covering 0.062 to 10.0 A (the 12 A row has its own "300A@32VDC") | p.2 |
| Opening | 100 %: "4 Hours, Min."; 200 % (10 A): "3 Seconds, Max."; no tabulated point between 100 % and 200 % for 10 A | p.1 |
| Re-rating | curve only, ~98 % at 50 C; "Re-rating depicted in this curve is in addition to the standard derating of 25% for continuous operation." | p.2 |
| Cold R / drop / I2t | 0.0072 ohm / 0.1 V / 25.5 A2s melting | p.2 |
| Temperature | -55 to +125 C ("Consider re-rating") | p.3 |
| Approvals | cULus E10480, CSA 29862, CE, UKCA | p.1, p.2 |
| Stock (6 Dec) | LCSC C142862: 5 pcs; Newark about 948 / 830, RS 495 (Findchips) | live |

Checks against the one-wing design load of 7.4 A [calc], wing air up to 50 C (ASSUMED):
- **Project rule (ground truth 16.1, 80 %):** 7.4 / (10 x 0.98) = **75.5 % PASS**.
- **Littelfuse's own 25 % continuous derating:** 10 x 0.75 x 0.98 = 7.35 A, so 7.4 A is **101 %** of it. On the line; noted.
- **Interrupting:** 300 A DC at 125 V covers the 14.6 V pack voltage. The pack's prospective short-circuit current is NOT ON FILE (no cell internal resistance). The PCM's own short-circuit protection acts in series. Bench item: short a real pack through the fuse and measure the peak.
- **Leads:** 0.64 mm solid, thinner than 18 AWG; a lap splice under heat-shrink. Envelope 2.8 mm + shrink fits the enclosure's 4 x 16 mm.
- **No selectivity** with the 10 A board fuse F401 / F431 (accepted by the owner and the enclosure, D-082). Alternative 0251012 (12 A, 32 V, 300 A at 32 VDC, 0.81 mm leads, 200 % in 10 s max) would give selectivity and margin on Littelfuse's own rule, but no guaranteed opening below 24 A on the wing side.
