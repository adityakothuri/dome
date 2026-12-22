# TEDx port and connector audit

64 checks, 0 failures. Swept through the STEP solids in `step/tedx/`.

| Group | Check | Result | Detail |
| --- | --- | --- | --- |
| rear port: pv_plug | hole | PASS | wanted 12.2, measured 12.20-12.20 round, open right through |
| rear port: pv_plug | panel thickness | PASS | 2.55 mm, flat both sides all round (outer face y [np.float64(-179.9)], inner [np.float64(-177.35)]); part takes 1.0-8.0 |
| rear port: pv_plug | outside flange seat | PASS | flange 17.3 dia + 0.3 on the seat face, 0.00 mm3 into the shell |
| rear port: pv_plug | inside nut turns | PASS | spare vent nut M12 x 1.5, 17 AF: 19.6 across corners x 5.0, 0.00 mm3 into the shell |
| rear port: pv_plug | body behind the panel | PASS | 8.0 mm deep: shell 0.00 mm3, parts hit: none |
| rear port: pv_plug | reach to the nut with the lid off | PASS | drop column at x -13.7 from the open back, then 6.3 mm sideways at nut level: shell 0.00 mm3, parts none |
| rear port: pv_plug | outside plug / finger room | PASS | 18 dia x 20 out from the wall, 0.00 mm3 into A, wings or the folded stand |
| rear port: vent_1 | hole | PASS | wanted 12.2, measured 12.20-12.20 round, open right through |
| rear port: vent_1 | panel thickness | PASS | 2.55 mm, flat both sides all round (outer face y [np.float64(-179.9)], inner [np.float64(-177.35)]); part takes 2.0-3.5 |
| rear port: vent_1 | outside flange seat | PASS | flange 17.0 dia + 0.3 on the seat face, 0.00 mm3 into the shell |
| rear port: vent_1 | inside nut turns | PASS | vent nut, 17 AF: 19.6 across corners x 5.0, 0.00 mm3 into the shell |
| rear port: vent_1 | body behind the panel | PASS | 8.0 mm deep: shell 0.00 mm3, parts hit: none |
| rear port: vent_1 | reach to the nut with the lid off | PASS | drop column at x 0.0 from the open back, then 0.0 mm sideways at nut level: shell 0.00 mm3, parts none |
| rear port: vent_1 | outside plug / finger room | PASS | 18 dia x 12 out from the wall, 0.00 mm3 into A, wings or the folded stand |
| rear port: pushbutton | hole | PASS | wanted 12.1, measured 12.12-12.12 round, open right through |
| rear port: pushbutton | panel thickness | PASS | 2.55 mm, flat both sides all round (outer face y [np.float64(-179.9)], inner [np.float64(-177.35)]); part takes 1.0-6.0 |
| rear port: pushbutton | outside flange seat | PASS | flange 14.0 dia + 0.3 on the seat face, 0.00 mm3 into the shell |
| rear port: pushbutton | inside nut turns | PASS | M12 x 0.75 nut, 14 AF: 16.2 across corners x 3.0, 0.00 mm3 into the shell |
| rear port: pushbutton | body behind the panel | PASS | 24.0 mm deep: shell 0.00 mm3, parts hit: none |
| rear port: pushbutton | reach to the nut with the lid off | PASS | drop column at x 15.4 from the open back, then 4.6 mm sideways at nut level: shell 0.00 mm3, parts none |
| rear port: pushbutton | outside plug / finger room | PASS | 18 dia x 25 out from the wall, 0.00 mm3 into A, wings or the folded stand |
| rear port: usbc | hole | PASS | wanted 12.2, measured 12.20-12.20 round, open right through |
| rear port: usbc | panel thickness | PASS | 2.55 mm, flat both sides all round (outer face y [np.float64(-179.9)], inner [np.float64(-177.35)]); part takes 1.0-6.0 |
| rear port: usbc | outside flange seat | PASS | flange 15.0 dia + 0.3 on the seat face, 0.00 mm3 into the shell |
| rear port: usbc | inside nut turns | PASS | panel nut, 17 AF (assumed): 19.6 across corners x 4.0, 0.00 mm3 into the shell |
| rear port: usbc | body behind the panel | PASS | 24.0 mm deep: shell 0.00 mm3, parts hit: none |
| rear port: usbc | reach to the nut with the lid off | PASS | drop column at x -13.7 from the open back, then 6.3 mm sideways at nut level: shell 0.00 mm3, parts none; fit this one BEFORE the pv_plug above it |
| rear port: usbc | outside plug / finger room | PASS | 18 dia x 35 out from the wall, 0.00 mm3 into A, wings or the folded stand |
| rear port: vent_2 | hole | PASS | wanted 12.2, measured 12.20-12.20 round, open right through |
| rear port: vent_2 | panel thickness | PASS | 2.55 mm, flat both sides all round (outer face y [np.float64(-179.9)], inner [np.float64(-177.35)]); part takes 2.0-3.5 |
| rear port: vent_2 | outside flange seat | PASS | flange 17.0 dia + 0.3 on the seat face, 0.00 mm3 into the shell |
| rear port: vent_2 | inside nut turns | PASS | vent nut, 17 AF: 19.6 across corners x 5.0, 0.00 mm3 into the shell |
| rear port: vent_2 | body behind the panel | PASS | 8.0 mm deep: shell 0.00 mm3, parts hit: none |
| rear port: vent_2 | reach to the nut with the lid off | PASS | drop column at x 0.0 from the open back, then 0.0 mm sideways at nut level: shell 0.00 mm3, parts none; fit this one BEFORE the vent_1 above it |
| rear port: vent_2 | outside plug / finger room | PASS | 18 dia x 12 out from the wall, 0.00 mm3 into A, wings or the folded stand |
| rear ports | neighbours | PASS | closest centres 19.5 mm: 17 AF nuts (19.6 across corners) pass flat to flat; flanges 17.3 max |
| Starlink DC | plug 13.5 dia x 34.5, round DC jack (x +10.5) | PASS | 0.000 mm3 into A base, adapter, cap or lid |
| Starlink DC | plug 13.5 dia x 34.5, Ethernet side (x -10.5), if the plug were there | PASS | 0.000 mm3 into A base, adapter, cap or lid |
| Starlink DC | A slides 25 mm onto the dish with the plug already in | PASS | worst 0.000 mm3 over 11 positions |
| Starlink DC | cable up through the cap's slot | PASS | 4.5 mm cable column f 6-30: shell 0.00 mm3, parts none |
| Starlink DC | room under the cap | PASS | 51 x 33.5 x 9.7 clear above the floor (plus the 5 mm deep well): the cable's S-bend from x +10.5 to the slot at x -10 has R 8-12 |
| Starlink DC | plug size | info | Adi, 13 Nov: the bought cable's plug is the same as Starlink's own (34.45 long). 5.5 x 2.1 vs 2.5 pin: try it in the Mini before wiring |
| Powerpole, A ear | housing pair 8.4 x 15.8 x 24.6 in the window | PASS | 0.00 mm3 into the A base |
| Powerpole, A ear | window fit | PASS | gap to the window: x 0.2 / 0.2, height 0.2 / 0.2 mm (glued; 0.1-0.5 wanted) |
| Powerpole, A ear | wires from the ear into A | PASS | 9.0 mm free behind the housing; open passage into A's cavity at y -12.4, f 22.1 |
| Powerpole, wing_base | housing pair in the notch window | PASS | 0.00 mm3 into the wing base |
| Powerpole, wing_base | wire room behind the housing | PASS | 20.5 mm straight behind a 24.6 housing before the next wall or part |
| Powerpole, wing_L_base | housing pair in the notch window | PASS | 0.00 mm3 into the wing base |
| Powerpole, wing_L_base | wire room behind the housing | PASS | 20.5 mm straight behind a 24.6 housing before the next wall or part |
| Powerpole | mating depth | info | housings are glued in place while mated (guide step 11), so engagement is set on the real parts, not by the print |
| Powerpole | contacts | info | 30 A contacts take 12-16 AWG. Both halves are on 14 AWG pigtails (guide), never on the packs' 18 AWG leads directly |
| wing slide | wing_base | PASS | worst 0.000 mm3 against A over the 12.0 mm slide |
| wing slide | wing_L_base | PASS | worst 0.000 mm3 against A over the 12.0 mm slide |
| inside A | pi_plug_room | PASS | reserved: straight USB-A plug (CableCreation 15 cm, USB-A male) in the: shell 0.00 mm3, parts none |
| inside A | acc_gpio_jumpers | PASS | Dupont jumpers (relay) and the STEMMA cable on the Witty Pi's stacking: shell 0.00 mm3, parts none |
| inside A | acc_witty_vin | PASS | Witty Pi 5 KF350 VIN screw terminal + P2 switch pins at the PCIe end: : shell 0.00 mm3, parts none |
| inside A | acc_wago | PASS | WAGO levers + wire entry both ways (11 strip + bend): shell 0.00 mm3, parts none |
| inside A | acc_wago_rear | PASS | rear WAGO pair: wire entry from -y: shell 0.00 mm3, parts none |
| inside A | acc_relay_terminals | PASS | screwdriver column over the relay's screw terminals: shell 0.00 mm3, parts none |
| inside A | acc_bme_stemma | PASS | BME688 STEMMA QT plug (short edge): shell 0.00 mm3, parts none |
| inside A | relay_jumper_room | PASS | reserved: 22 mm under the relay board for its header pins and the thre: shell 0.00 mm3, parts none |
| inside A | usb_cable_run | PASS | reserved: the bulkhead's 0.3 m cable leaves the USB-C body, bends (R 1: shell 0.00 mm3, parts none |
| inside A | starlink_cable_bay | PASS | reserved: Starlink DC cable rises here (only it may enter): shell 0.00 mm3, parts none |
| inside the wing | acc_fuse_B | PASS | pull the fuse with the wing lid off: shell 0.00 mm3 |
| inside the wing | acc_pp_B_leads | PASS | Powerpole crimps and leads: shell 0.00 mm3 |
| inside the wing | leads_B | PASS | reserved: pack leads out of its top end at the PCM (inner) corner, top: shell 0.00 mm3 |
| inside A | USB-A plug lines up with the Pi | PASS | plug room y -53.5..-13.5 starts at the Pi's port edge y -53.5; x 11.0..25.5 covers the USB stack at x +19 |
