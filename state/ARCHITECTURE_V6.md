# Dome A core board, netlist V6: what is left after the owner's cuts (D-029)

2 Dec 2026, overnight branch. PROPOSAL / UNVERIFIED: no part of the battery circuit is bench-tested, D-029 is relayed and still to be confirmed by Adi. Netlist: 699 parts / 346 nets (V5) -> **389 parts / 178 nets** (365 fitted). Built from `state/intent/B*.yaml`; B07 and B08 moved to `state/intent/removed/`.

## Blocks after the cuts

| Block | Parts (fitted) | What it does |
|---|---|---|
| B01 charger | 141 | BQ25756 solar MPPT charger onto the charger rail CHG_BUS; A1 NTC on TS, A2 NTC through a hardware window comparator (U102, on REGN); charge monitor INA228 U103; disable link JP102 (now pulled up from the bus) |
| B02 PV input | 11 | panel fuse, TVS, reverse FET |
| B03 A packs | 68 | per A pack: header -> fuse -> pack node with a crowbar TVS -> two discharge ideal diodes + one charge ideal diode (LM74700). Bank shunt + INA228. Load disconnect U601, now always on |
| B04 docks | 66 | per dock: header -> fuse -> pack node with a crowbar TVS -> the same isolation cell; the charge diode's EN is a Pi line (default off). Wing NTC inputs, ADS1115 |
| B10 Pi | 50 | TPS56837 5 V buck with a hardware low-voltage cut on EN (starts ~11.85 V, stops ~10.44 V), ideal diode, 20-circuit Pi harness, I2C isolator, HAT ID EEPROM |
| B12 Starlink | 26 | BTG7016A-1EPW smart high-side switch (latching trip 8.6 to 20 A, I2t curve), IN and DEN from the Pi, sense to the ADS1115; output TVS, link, header |
| B14 AudioMoth | 14 | TPS2553 USB power switch (EN from the Pi), USB data pass-through |
| B15 SHT40 | 2 | inside humidity / temperature |
| B17 button | 11 | panel button + LED on Pi GPIOs (put to the owner) |

Removed: B07 always-on 3.3 V (26 parts) and B08 MCU / RTC / service USB / debug (74) entirely; B03 162 -> 68 (both LM74502 stages, the a3 sense / stage-off / test loads); B04 161 -> 66 (port switches, trip, sense, references, port dividers, the a3 gated recovery bypass; +2 fuses, +2 pull-downs); B12 39 -> 26 (LM74910 and breaker out, BTG7016A and its Figure 54 parts in); B10 57 -> 50 (heartbeat / shutdown / 3.3 V-present circuits out, EN divider and PG test pad in). No always-on rail is needed: nothing the owner asked for has to run on 3.3 V with the Pi off (charging, both A NTC gates and the Pi buck run from the charger's REGN or the bus).

## With the Pi off (halted, `POWER_OFF_ON_HALT=1`)
- Pi 5 V is ON whenever the bus is above the cut (the RTC wake alarm needs it, `raspberry_pi_5_power.md` 3); the Pi's own 3.3 V is OFF, so every board I2C part and pull-up on it is unpowered.
- Solar charges both A packs with no host: CE held low by R122; hold voltage 13.5 V (absorb needs the Pi); 2.2 A pin ceiling (NOT VERIFIED at 22.6 k); both A NTC gates work (REGN).
- Docks: charge diodes OFF (pull-downs), so docks are **not charged** and empty dock pins are dead. Dock packs still feed the loads through their discharge diodes.
- Starlink OFF, AudioMoth OFF (pull-downs). Discharge diodes and load path stay enabled (standing current below).

## What the Pi must do in firmware, and what happens if it does not
| Duty | If it doesn't |
|---|---|
| Set `POWER_OFF_ON_HALT=1`, set an RTC wake alarm before every halt | halted Pi draws ~1 to 1.4 W (WARM_STANDBY); no alarm = station dark until a visit (see "Put to the owner") |
| Charger: write ICHG / limits, EN_MPPT, keep watchdog serviced or disabled knowingly; drive CHG_VABS for absorb | charger runs on POR defaults and pins: hold 13.5 V, pin-limited current; packs never fully charged |
| Enable a dock's charge diode only with a wing present (wing NTC reads a plausible temperature) and inside 0 to 45 C | docks not charged (safe), or an empty dock live at the charger voltage (PRT-004) if enabled blindly |
| Starlink: IN high with DEN high; read IS on ADS1115 AIN2; reset a latched trip by IN low 40 to 100 ms | dish off (safe); DEN low under ~1 A puts the switch in idle with protections off (btg7016a-1epw.md p.25) |
| Read INA228 x2, ADS1115, SHT40; halt cleanly before the hardware cut (~10.4 V) | the hardware cut drops the Pi without a clean shutdown |

## OPEN
J1001 43045-2001 LCSC number and the CAD envelope (+9 mm width); Pi GPIO default pulls after reset (pull-downs sized for pull-UP); Pi 3.3 V header load allowance (now ~25 mA incl. the button LED); BTG7016A against the dish start-up surge (bench); body-diode surge rating of the charge FETs (reversed pack, `calcs/reversed_pack_v6.md`); TPS56837 EN threshold extremes and Ip / Ih spread (`calcs/pi_uv_cut.md`); CVSGND orientation on BTG7016A p.77.

## Put to the owner
1. **Pi 5 V is now ON by default** (only the hardware low-voltage cut gates it) so the RTC alarm can wake the Pi; this reverses the old "Pi 5 V off by default" rule (MCU-008 / ground truth) for that one rail. Recommend: accept.
2. **Standing current:** with 5 V always on, the 8 discharge-diode controllers stay enabled: 664 to 1080 uA, the largest item on the board (`calcs/energy_v6.md`). Recommend: accept for now; the alternative (EN from a Pi line) would make the packs feed the loads only through body diodes at night.
3. **Nothing recovers a Pi that halts without a valid alarm** (`raspberry_pi_5_power.md` 5, 8). Option: a hardware wake timer that pulls the buck EN low for ~1 s every N hours unless the Pi has reset it (timer IC + FET + 3 passives, about 40 to 60 mm2, ESTIMATE; no timer part on file). Recommend: **yes**, it is the only way back without a site visit.
4. **Load disconnect U601 (B6, 8 parts)** has no controller left (always on). Recommend: cut it (VLOAD = VBAT_SYS) or make it a whole-load hardware cut.
5. **Panel button + LED (B17, 11 parts, 2 harness circuits)**: kept only because the old spec lists it. Recommend: cut unless wanted for the showcase.
6. **HAT ID EEPROM (B11, 6 parts, 2 harness circuits)**: config.txt can cover it (D-029 item 5). Recommend: cut. With 5 and 6 cut the harness goes back to 16 circuits.
7. **Harness J1001 grows from 14 to 20 circuits** (eight Pi lines replace the MCU). Recommend: accept, or cut 5 and 6.
8. **Charger absorb line CHG_VABS** needs a Pi GPIO; without it packs charge to 13.5 V only. Recommend: keep.
9. **Docks charge only while the Pi runs** (charge diode EN under Pi control, D-029 item 2). Recommend: accept (it is what makes empty docks dead).
10. **Reversed pack**: fuse opens or the pack's protection trips; the charge FET body diode and the charger sense pins are not shown safe (`calcs/reversed_pack_v6.md` section 6 is the text to sign). The old 30 s "unplug PV first" rule is withdrawn.
11. a3 / a2 additions kept, each because the owner asked for it: the eight-plus-four ideal diodes and their pull-downs / links (packs cannot charge each other); A2 NTC comparator U102 and its divider (temperature-safe charging of A2 with no host); charge monitor U103 (tells the Pi each pack's charge, the only charge reading left); C309 / C329 / D107 / R143 (isolation cell minimums and the rail clamp / bleed); TP112 / TP113 / JP103 / JP104 / JP302 / JP322 / JP401 / JP431 (fallbacks and test points, D-029 item 5). Removed as serving removed blocks: pack-node sense, stage-off, test loads, gated dock bypass, A2 ADC tap (it loaded the A2 gate with the Pi off), R121, R504, C146.
