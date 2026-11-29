# Open risks (enclosure v2)

| ID | Risk | Owner | Mitigation |
|---|---|---|---|
| R1 | Every bought-part size is still a datasheet or assumed figure; nothing measured (prompt 2.4) | Adi | QUESTIONS.md list; layout marks them `assumed` |
| R2 | The dish is only known from Starlink's STEP; slot geometry differs between 2024 and 2025 dishes | Adi | The TEDx adapter was printed: ask Adi whether it clicked into the real Mini |
| R3 | Mill-Max solder-cup terminals need soldering; Adi does not solder | Adi | Harness shop or a helper; look for pre-wired or PCB-tail variants (parts research) |
| R4 | A hanging 90 mm below the dish puts a 2.9 kg kit's centre of mass about 95 mm below the latch (2.7 N m) | me | Backup strap slot; latch load calc before Gate 2 |
| R5 | PCB size is an estimate until the PCB session's Gate 1 (2 Dec) | PCB session | Envelope v1 leaves 3 mm spare round the board |
| R6 | Schedule: prompt wants Gate 1 on 29 to 30 Nov. Floorplan study is done 28 Nov; the connector usability audit needs the vendor drawings first | me | Report any slip in PROGRESS.md the same day |
| R7 | Maxnetic contact resistance up to 25 mohm per pin: up to about 17 mohm in the dock loop, 0.12 V and 0.9 W at 7.3 A worst case, inside a plastic wall | me / PCB | Thermally open backing behind the dock (metal clip or the carrier's copper); PCB session budgets the drop in its port logic |
| R8 | MC4 contacts start at 2.5 mm2 (14 AWG); an unbroken pigtail to the board's PV header needs a header that takes 14 AWG | PCB session | Told 28 Nov; header choice is theirs |

| R9 | 29 Nov | Aluminium lid (D15) and the dish in front leave only A's plastic side walls for the Pi's WiFi (camera-trap hotspot). Range may drop | Adi (test) | Test with the printed lid against the aluminium one before ordering more than one plate; fallback is the printed lid with an inset plate, or an external antenna port |
| R10 | 29 Nov | MP002443 (USB-C bulkhead with a wire header) is assumed to share MP002445's housing; not verified | me | Read its drawing before the port hole is frozen; fallback is an M8 socket for the AudioMoth |
| R11 | 29 Nov | Board connectors: Mini-Fit Jr does not fit the lid room (15.6) or any edge; 14 AWG PV has no Micro-Fit. PCB session is working out a connector table | PCB session, me | Give one edge more room if its table needs it |
| R12 | 29 Nov | Heat (PCB session's estimate, +/- 15 C, `~/dome-a-pcb/state/calcs/thermal.md`): 9 to 12 W inside on a typical day, 35 to 40 W worst. With the lid as the only radiator, a 45 C day gives about 72 C air inside and 88 C on the board: over the battery's 45 C charge limit and near the dock connector's 80 C limit. A Pi held at 25 W cannot be cooled in this box | Adi (system), me, PCB session | Light-coloured lid; pedestal over the charger and boost; Pi SoC to the lid as well; an insulating rib between the battery and the board; shade the kit; firmware cuts charging when the battery is hot. To check in the 2 h sun test |
