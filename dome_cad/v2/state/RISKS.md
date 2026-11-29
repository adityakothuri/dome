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
