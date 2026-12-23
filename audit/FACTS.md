# System facts for the harsh audit (reconciled 18 Dec 2026)

The audit prompt's section 1 gives "system facts from the owner". Many of them are out of date: the owner changed them later and the repo records it. The audit prompt says a contradiction between its facts and the project files is a finding, so each one below is checked against the repo. The design is reviewed against **what the owner last decided**, as recorded in the repo. Every contradiction is listed in the report under Open questions, so the owner can confirm it.

| # | Audit prompt says | Repo says (source) | Used for this audit |
|---|---|---|---|
| F1 | Pack A = BatterySpace CU-K157, 12.8 V 6.6 Ah 84 Wh | Two LF-H1P6S4R2WRH-V1 packs (A1, A2) inside A, 57.6 Wh each, 4.5 Ah, 7 A, charge 2.25 A standard / 3.45 A max (state/DECISIONS.md D-021; memory 3 Dec: "A = 2 x 57.6 Wh LF-H") | Repo |
| F2 | Up to 3 B packs, 57.6 Wh, 7 A, hot-plugged through magnetic pogo connectors | Two side docks (R, L), each a wing pack, BatterySpace product 266: 12.8 V 6.6 Ah 84 Wh 4S2P 26650, PCM 16 A, overcharge 15.6 V, over-discharge 9.2 V, max charge 6.6 A, charge 0 to 45 C, no NTC (state/datasheets/batteryspace_266.md, web page read 6 Dec, D-082; supersedes the PR-CU-R567 figures of D-018). Mates through Mill-Max Maxnetic magnetic connectors; a fuse at the wing + lead and a taped 10 k NTC bead (dome_cad commit 0ca4210) | Repo (corrected 03:20 after reviewers B3 run1 B3-004 and run2 flagged the PR-CU-R567 figures as stale) |
| F3 | Witty Pi 5: on this board or separate? | Removed. No Witty Pi and no supervisor MCU: the Pi 5 is the only computer, using its own RTC, wake alarm and watchdog (DECISIONS line 322, 2 Dec) | Repo |
| F4 | Charger TI BQ25756, PV from two panels | Same. Panels: two 100 W "12 V" panels in SERIES, owner's round figures, ASSUMED (no panel datasheet on file): Vmp ~36 V, Voc ~44 V, cold-Voc design 52 V, Isc ~6 A, long 10 AWG cable up to 80 m (D-045, calcs/pv_cold_voc.md, pv_cable.md) | Repo, ASSUMED values |
| F5 | Starlink Mini: from the bus directly or through a boost? | Direct from the battery bus (VBAT_SYS) through a BTG7016A smart high-side switch. The 30 V boost was removed (D-022 item 1). Dish DC input 12 to 48 V (calcs/starlink_direct.md line 11) | Repo |
| F6 | Relays: part numbers, loads | No relays on the board. The switched loads are the Starlink (BTG7016A), the AudioMoth USB power (TPS2553) and the dock charge paths (LM74800 + FET pairs, EN from the Pi) | Repo: "relay" block = switched outputs |
| F7 | Outside environmental sensor: part, cable | No env-sensor port on this board (SHT40 and env port removed; the owner moved the env sensor to USB in the AudioMoth casing, DECISIONS line 314) | Repo; checked by grep of the netlist |
| F8 | RTC | The Pi 5's own RTC (backup battery on the Pi's J5, not on this board) | Repo |
| F9 | Whole-system max draw about 5.5 A | Design bank current 12.6 A worst case (ARCHITECTURE_V7 "Calcs on V7": net currents, bank 12.6 A); the Pi rail is designed for 5 A at 5.1 V, the Starlink path for 5 A | Both: 5.5 A typical, 12.6 A worst case |
| F10 | Mechanical layout JSON / STEP | Board side: state/placement_plan.json, out/cad_V19/; enclosure side: ~/dome/dome_cad/v2/state (BOARD_V19_REPLY.md, BOARD_AUDIT_2026-12-06.md) | Repo |
| F11 | Fab target | JLCPCB, 6 layers, 2 oz outer / 0.5 oz inner, ENIG, POFV via fill, 206.05 x 149.8 mm, 5 assembled + 5 bare (out/ORDER_NOTES.md) | Repo |
| F12 | Layer count 4 | 6 layers (D-097, owner-approved 11 Dec, after 4-layer routing stalled at 89 unconnected) | Repo; still to be justified (prompt section 6) |

Pack and panel limits used by the reviewers (each must still be confirmed from the file named):
- LF-H pack: state/datasheets/batteryspace_266.md and refs/datasheets/batteryspace_pcm_5175.pdf
- PR-CU-R567 wing pack: DECISIONS D-018 item list (no datasheet PDF on file: UNVERIFIED)
- Starlink Mini: ~/dome/dome_cad/v2/refs/connectors/PARTS.md section 11
- Pi 5 power: state/datasheets/raspberry_pi_5_power.md, refs/web/rpi/*.txt
