# Mill-Max Maxnetic 4 mm, 6 position: 878-22-006-10-011101 (spring half, in A) / 879-20-006-10-011000 (target half, in the wing)

Read 6 Dec 2026 by a research agent from Mill-Max's own documents. mill-max.com refuses scripted PDF downloads; the 878 datasheet is the Mill-Max-generated copy hosted by Farnell. Verbatim.

| Item | Text | Source |
|---|---|---|
| Connector current | "7.2 amp per pin current rating" with "*Current rating is a de-rated value based on an individual pin in free air." No temperature rise or ambient stated | series page https://www.mill-max.com/products/new/maxneticr-spring-loaded-connectors ; PR706 rev 9/13/23 p.1; PR710 (2024) p.1 |
| Pin inside (spring half) | "Loose Pin Used = 0858" (-10) / "0868" (-00); "Spring 62 ... Maximum Current = 9A @ 30˚ C Temp. Rise"; "20% De-rated Maximum Current = 7.20A"; "Contact Resistance = 25mΩ Max"; "Maximum Operating Temp @ Max Current = 150˚ C" | part table https://www.mill-max.com/products/detail/list/878-XX-XXX-10-011101 |
| Derating curve | spring #62: base flat at 9 A, derated flat at about 7.2 A, from 0 to about 150 C ambient (read off the plot); "Max. current values are @ 30°C temperature rise" | Internal Spring Selection & Performance Guide rev 3.0 (Aug 2026), PDF p.10 and p.16 |
| Conflict | brochure p.4: "Current ratings from 2A to 9A at a low 10°C temperature rise" (30 C elsewhere) | spring-load brochure (2026-08) p.4 |
| Target half (879) | no current rating found; target pin 1969: "Maximum Current: Application Specific" | 1969 product page |
| Contact resistance | 20 to 25 mohm initial; after life NOT FOUND | series page, PR706, part table |
| Temperature | **connector "-55/+80° C"** (binding); pins -55/+125 C | 878 datasheet (Farnell copy https://www.farnell.com/datasheets/3766127.pdf) p.2 |
| Voltage | "100 VRMS/150 VDC" (878 only; 879 NOT FOUND) | same, p.2 |
| Durability | "100,000 to 1,000,000 Cycles @ Mid-Stroke" | same, p.2 |

Use on Dome: pin map 2+ / 2- / 2 NTC (enclosure dome_cad 4ac12e3; D-082). Per pole: 2 x 7.2 A = 14.4 A derated with both pins making contact.
- **One pin open:** 7.2 A. The one-wing design load of 7.4 A is **103 %** of that [calc].
- **At the 10 A fuse's 135 % hot point** (12.6 A), each of the 2 pins carries 6.3 A (88 %) [calc].
- The target half has no published current rating.

**Traceability (critic round 2 M6):** the local PDF copies saved by the research agent are error pages (49 bytes), so no Mill-Max PDF is on file. The 7.2 A / 9 A figures were re-confirmed on the Mill-Max web pages by the critic. **The connector's "-55/+80° C" comes only from the Farnell-hosted copy (https://www.farnell.com/datasheets/3766127.pdf p.2) and is NOT ON FILE.** Treat +80 C as UNVERIFIED until a copy is saved.
