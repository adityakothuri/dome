# rev14 product concept (final): checks

62 checks, 0 failures.

| group | item | result | detail |
| --- | --- | --- | --- |
| valid single solid | A:cable_dc | PASS | swept cable, 2.4 cm3 |
| valid single solid | A:cable_eth | PASS | swept cable, 0.6 cm3 |
| valid single solid | A_body | PASS | 1 solid(s) built, 227.6 cm3 |
| valid single solid | A_panel | PASS | 1 solid(s) built, 121.8 cm3 |
| valid single solid | adapter | PASS | 1 solid(s) built, 72.3 cm3 |
| valid single solid | module_R_base | PASS | 1 solid(s) built, 59.1 cm3 |
| valid single solid | module_R_panel | PASS | 1 solid(s) built, 24.7 cm3 |
| valid single solid | module_L_base | PASS | 1 solid(s) built, 59.1 cm3 |
| valid single solid | module_L_panel | PASS | 1 solid(s) built, 24.7 cm3 |
| component vs component | 43 parts | PASS | worst 0.000 mm3 |
| component vs housing | every non-port part vs its shell, panel, adapter | PASS |  |
| component inside its housing | every part within the outer envelope of A / its module | PASS |  |
| component vs dish (heightfield) | A:starlink_well | PASS | bottom 0.0, dish 0.0 |
| component vs dish (heightfield) | A:gland_dc_M12 | PASS | bottom 12.3, dish 0.0 |
| component vs dish (heightfield) | A:gland_eth_M16 | PASS | bottom 12.3, dish 0.0 |
| component vs dish (heightfield) | A:starlink_cable_bay | PASS | bottom 29.6, dish 0.0 |
| component vs dish (heightfield) | A:battery_K157 | PASS | bottom 25.4, dish 20.2 |
| component vs dish (heightfield) | A:K157_leads | PASS | bottom 31.4, dish 0.0 |
| component vs dish (heightfield) | A:harness_mid | PASS | bottom 30.0, dish 0.0 |
| component vs dish (heightfield) | A:harness_cross | PASS | bottom 30.0, dish 0.0 |
| component vs dish (heightfield) | A:harness_top | PASS | bottom 30.0, dish 21.5 |
| component vs dish (heightfield) | A:pi_plug_room | PASS | bottom 7.5, dish 0.0 |
| component vs dish (heightfield) | A:pi_stack | PASS | bottom 7.5, dish 0.0 |
| component vs dish (heightfield) | A:mppt_gv5 | PASS | bottom 25.6, dish 20.3 |
| component vs dish (heightfield) | A:mppt_header_room | PASS | bottom 25.6, dish 0.0 |
| component vs dish (heightfield) | A:boost_24V | PASS | bottom 17.8, dish 0.0 |
| component vs dish (heightfield) | A:relay_3click | PASS | bottom 17.8, dish 12.6 |
| component vs dish (heightfield) | A:bus_fuses | PASS | bottom 14.6, dish 8.7 |
| component vs dish (heightfield) | A:harness_R | PASS | bottom 38.4, dish 2.9 |
| component vs dish (heightfield) | A:desiccant | PASS | bottom 14.0, dish 8.5 |
| component vs dish (heightfield) | A:bme688 | PASS | bottom 40.0, dish 0.0 |
| component vs dish (heightfield) | A:powerpole_A_R | PASS | bottom 26.0, dish 5.3 |
| component vs dish (heightfield) | A:powerpole_A_L | PASS | bottom 26.0, dish 5.3 |
| component vs dish (heightfield) | A:acc_pp_A_R_leads | PASS | bottom 26.0, dish 7.4 |
| component vs dish (heightfield) | A:acc_pp_A_L_leads | PASS | bottom 26.0, dish 7.4 |
| component vs dish (heightfield) | A:acc_witty_vin | PASS | bottom 42.0, dish 0.0 |
| component vs dish (heightfield) | A:acc_bme_stemma | PASS | bottom 40.0, dish 0.0 |
| component vs dish (heightfield) | A:acc_relay_terminals | PASS | bottom 43.3, dish 12.6 |
| component vs dish (heightfield) | A:acc_boost_terminals | PASS | bottom 45.9, dish 0.0 |
| component vs dish (heightfield) | A:acc_bus_fuses | PASS | bottom 38.7, dish 8.7 |
| component vs dish (heightfield) | A:port_pv | PASS | bottom 26.5, dish 0.0 |
| component vs dish (heightfield) | A:port_rpsma | PASS | bottom 26.5, dish 0.0 |
| component vs dish (heightfield) | A:port_pushbutton | PASS | bottom 26.5, dish 1.2 |
| component vs dish (heightfield) | A:port_usbc | PASS | bottom 10.0, dish 0.0 |
| component vs dish (heightfield) | A:port_vent | PASS | bottom 10.0, dish 0.0 |
| component vs dish (heightfield) | A:port_status_led | PASS | bottom 10.0, dish 0.0 |
| component vs dish (heightfield) | B:battery_LF-H | PASS | bottom 2.3, dish 0.0 |
| component vs dish (heightfield) | B:LFH_leads | PASS | bottom 28.3, dish 0.0 |
| component vs dish (heightfield) | B:fuse_10A | PASS | bottom 2.3, dish 0.0 |
| component vs dish (heightfield) | B:harness_B | PASS | bottom 41.9, dish 0.0 |
| component vs dish (heightfield) | B:powerpole_B | PASS | bottom 26.0, dish 0.0 |
| component vs dish (heightfield) | B:acc_fuse_B | PASS | bottom 15.4, dish 0.0 |
| component vs dish (heightfield) | B:acc_pp_B_leads | PASS | bottom 26.0, dish 0.0 |
| Starlink cable bay clear | column over the plug well, f 29.6 to the panel | PASS | only the two cables |
| cable bend radius | cable_eth | PASS | R 15.5 mm for 3.8 mm OD = 4.1 x OD (cable's minimum 4 x OD) |
| cable bend radius | cable_dc | PASS | R 18.0 mm for 5.0 mm OD = 3.6 x OD (cable's minimum 3 x OD) |
| module vs A | module_R_base | PASS | 0.000 mm3 |
| module vs A | module_R_panel | PASS | 0.000 mm3 |
| module vs A | module_L_base | PASS | 0.000 mm3 |
| module vs A | module_L_panel | PASS | 0.000 mm3 |
| real battery model (cells, wrap, PCM, lead stubs) | battery_K157 | PASS | housing 0.000 mm3; no part or zone touched |
| real battery model (cells, wrap, PCM, lead stubs) | battery_LFH_R | PASS | housing 0.000 mm3; no part or zone touched |
