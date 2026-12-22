# Rev12 clearances: every pair

Least distance between every bought part, connector body and layout zone (CAD, BRepExtrema), and the overlap volume if any. 0.00 mm with 0 mm3 means the two touch by design (a part on its mounting face, a wire lane ending at its part). Wiring vs wiring pairs are not listed (lanes share space).

## Against the housing

| Part or zone | Nearest housing part | Clearance mm | Overlap mm3 |
|---|---|---|---|
| brick_A | a_shell | 0.00 | 0.0 |
| pi_stack | a_shell | 0.00 | 0.0 |
| boost thermal pad | heat_plate | 0.00 | 0.0 |
| GV-5-MOD (reserved) | heat_plate | 0.00 | 0.0 |
| BME688 breakout | a_cover | 0.00 | 0.0 |
| bus + fuses | a_cover | 0.00 | 0.0 |
| port: breather vent M12 | a_shell | 0.00 | 0.0 |
| port: PV gland M12 | a_shell | 0.00 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | a_shell | 0.00 | 0.0 |
| port: power switch 12 mm IP67 LED | a_shell | 0.00 | 0.0 |
| port: AudioMoth USB-C 12 mm | a_shell | 0.00 | 0.0 |
| port: sensor vent M12 (inside) | a_cover | 0.00 | 0.0 |
| powerpole_a_R | a_shell | 0.00 | 0.0 |
| powerpole_a_L | a_shell | 0.00 | 0.0 |
| powerpole_b_R | b_side_r | 0.00 | 0.0 |
| powerpole_b_L | b_side_l | 0.00 | 0.0 |
| friction_hinge_R | stand_bar | 0.00 | 0.0 |
| friction_hinge_L | stand_bar | 0.00 | 0.0 |
| A brick | a_shell | 0.00 | 0.0 |
| Pi stack | a_shell | 0.00 | 0.0 |
| boost 12 to 24 V | heat_plate | 0.00 | 0.0 |
| boost output pins + leads | heat_plate | 0.00 | 0.0 |
| GV-5-MOD MPPT (reserved) | heat_plate | 0.00 | 0.0 |
| GV-5 header + ribbon room | heat_plate | 0.00 | 0.0 |
| relay (Starlink on/off) | a_cover | 0.00 | 0.0 |
| BME688 sensor | a_cover | 0.00 | 0.0 |
| Starlink DC lead + glands | a_shell | 0.00 | 0.0 |
| brick lead gap L | a_shell | 0.00 | 0.0 |
| boost output lane | heat_plate | 0.00 | 0.0 |
| Pi plug room | a_shell | 0.20 | 0.0 |
| brick_R | b_side_r | 0.30 | 0.0 |
| brick_L | b_side_l | 0.30 | 0.0 |
| channel L | a_cover | 0.30 | 0.0 |
| channel R | a_cover | 0.30 | 0.0 |
| riser L | a_shell | 0.30 | 0.0 |
| riser R | a_shell | 0.30 | 0.0 |
| boost RSDW60F-24 | heat_plate | 0.50 | 0.0 |
| Starlink DC cable bend (into A) | well_cover | 0.50 | 0.0 |
| tip cross lane | a_cover | 0.50 | 0.0 |
| tail lane | heat_plate | 0.50 | 0.0 |
| Relay 3 Click | a_cover | 1.00 | 0.0 |
| USB WiFi adapter (optional) | a_shell | 1.00 | 0.0 |
| Starlink DC plug body (in the well) | a_shell | 1.00 | 0.0 |
| sensor chamber (in the cover) | a_shell | 1.46 | 0.0 |
| Pi SSD (under the NVMe Base) | a_shell | 2.20 | 0.0 |
| boost input pins + leads | a_shell | 9.06 | 0.0 |

## Between parts and zones

| A | B | Clearance mm | Overlap mm3 |
|---|---|---|---|
| pi_stack | Pi plug room | 0.00 | 0.0 |
| pi_stack | Pi SSD (under the NVMe Base) | 0.00 | 0.0 |
| boost RSDW60F-24 | boost thermal pad | 0.00 | 0.0 |
| boost thermal pad | boost output pins + leads | 0.00 | 0.0 |
| bus + fuses | tip cross lane | 0.00 | 4255.0 |
| port: breather vent M12 | port: PV gland M12 | 0.00 | 0.0 |
| port: power switch 12 mm IP67 LED | port: AudioMoth USB-C 12 mm | 0.00 | 0.0 |
| Pi stack | Pi plug room | 0.00 | 0.0 |
| Pi stack | Pi SSD (under the NVMe Base) | 0.00 | 0.0 |
| boost 12 to 24 V | boost input pins + leads | 0.00 | 0.0 |
| boost 12 to 24 V | boost output pins + leads | 0.00 | 0.0 |
| boost output pins + leads | boost output lane | 0.00 | 200.0 |
| GV-5-MOD MPPT (reserved) | GV-5 header + ribbon room | 0.00 | 0.0 |
| Starlink DC lead + glands | Starlink DC cable bend (into A) | 0.00 | 0.0 |
| port: PV gland M12 | port: RP-SMA bulkhead (camera WiFi) | 0.10 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | port: power switch 12 mm IP67 LED | 0.10 | 0.0 |
| brick_A | brick lead gap L | 0.35 | 0.0 |
| A brick | brick lead gap L | 0.35 | 0.0 |
| pi_stack | port: breather vent M12 | 0.50 | 0.0 |
| pi_stack | port: PV gland M12 | 0.50 | 0.0 |
| pi_stack | port: power switch 12 mm IP67 LED | 0.50 | 0.0 |
| pi_stack | port: AudioMoth USB-C 12 mm | 0.50 | 0.0 |
| boost RSDW60F-24 | boost output lane | 0.50 | 0.0 |
| boost thermal pad | boost output lane | 0.50 | 0.0 |
| bus + fuses | boost input pins + leads | 0.50 | 0.0 |
| port: breather vent M12 | Pi stack | 0.50 | 0.0 |
| port: PV gland M12 | Pi stack | 0.50 | 0.0 |
| port: power switch 12 mm IP67 LED | Pi stack | 0.50 | 0.0 |
| port: AudioMoth USB-C 12 mm | Pi stack | 0.50 | 0.0 |
| Pi plug room | riser R | 0.50 | 0.0 |
| boost 12 to 24 V | boost output lane | 0.50 | 0.0 |
| boost input pins + leads | tip cross lane | 0.50 | 0.0 |
| brick_A | pi_stack | 0.50 | 0.0 |
| brick_A | Pi stack | 0.50 | 0.0 |
| brick_A | Pi plug room | 0.50 | 0.0 |
| pi_stack | A brick | 0.50 | 0.0 |
| A brick | Pi stack | 0.50 | 0.0 |
| A brick | Pi plug room | 0.50 | 0.0 |
| relay (Starlink on/off) | tail lane | 0.60 | 0.0 |
| bus + fuses | Starlink DC lead + glands | 1.00 | 0.0 |
| boost output pins + leads | channel L | 1.00 | 0.0 |
| Relay 3 Click | tail lane | 1.08 | 0.0 |
| boost input pins + leads | boost output lane | 1.12 | 0.0 |
| GV-5-MOD (reserved) | channel R | 1.30 | 0.0 |
| GV-5-MOD MPPT (reserved) | channel R | 1.30 | 0.0 |
| GV-5 header + ribbon room | channel R | 1.30 | 0.0 |
| Pi plug room | Pi SSD (under the NVMe Base) | 1.50 | 0.0 |
| powerpole_a_R | riser R | 1.90 | 0.0 |
| powerpole_a_L | riser L | 1.90 | 0.0 |
| pi_stack | USB WiFi adapter (optional) | 2.00 | 0.0 |
| bus + fuses | sensor chamber (in the cover) | 2.00 | 0.0 |
| Pi stack | USB WiFi adapter (optional) | 2.00 | 0.0 |
| brick_A | tail lane | 2.08 | 0.0 |
| A brick | tail lane | 2.08 | 0.0 |
| Starlink DC plug body (in the well) | Starlink DC cable bend (into A) | 2.55 | 0.0 |
| BME688 breakout | port: sensor vent M12 (inside) | 3.00 | 0.0 |
| port: sensor vent M12 (inside) | BME688 sensor | 3.00 | 0.0 |
| GV-5 header + ribbon room | tail lane | 3.00 | 0.0 |
| brick_A | riser L | 3.20 | 0.0 |
| brick_A | riser R | 3.20 | 0.0 |
| boost RSDW60F-24 | bus + fuses | 3.20 | 0.0 |
| boost RSDW60F-24 | tip cross lane | 3.20 | 0.0 |
| boost thermal pad | bus + fuses | 3.20 | 0.0 |
| boost thermal pad | tip cross lane | 3.20 | 0.0 |
| bus + fuses | boost 12 to 24 V | 3.20 | 0.0 |
| A brick | riser L | 3.20 | 0.0 |
| A brick | riser R | 3.20 | 0.0 |
| boost 12 to 24 V | tip cross lane | 3.20 | 0.0 |
| pi_stack | riser L | 3.50 | 0.0 |
| Pi stack | riser L | 3.50 | 0.0 |
| USB WiFi adapter (optional) | Pi SSD (under the NVMe Base) | 3.50 | 0.0 |
| pi_stack | port: RP-SMA bulkhead (camera WiFi) | 3.60 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | Pi stack | 3.60 | 0.0 |
| brick_A | boost input pins + leads | 3.70 | 0.0 |
| brick_A | boost output pins + leads | 3.70 | 0.0 |
| A brick | boost input pins + leads | 3.70 | 0.0 |
| A brick | boost output pins + leads | 3.70 | 0.0 |
| brick_A | bus + fuses | 4.50 | 0.0 |
| bus + fuses | A brick | 4.50 | 0.0 |
| port: AudioMoth USB-C 12 mm | Pi plug room | 4.59 | 0.0 |
| GV-5 header + ribbon room | riser R | 5.00 | 0.0 |
| Starlink DC lead + glands | Starlink DC plug body (in the well) | 5.00 | 0.0 |
| USB WiFi adapter (optional) | riser L | 5.00 | 0.0 |
| brick_L | brick lead gap L | 5.15 | 0.0 |
| brick_A | GV-5-MOD MPPT (reserved) | 5.70 | 0.0 |
| brick_A | channel L | 5.70 | 0.0 |
| brick_A | channel R | 5.70 | 0.0 |
| A brick | GV-5-MOD MPPT (reserved) | 5.70 | 0.0 |
| A brick | channel L | 5.70 | 0.0 |
| A brick | channel R | 5.70 | 0.0 |
| boost RSDW60F-24 | channel L | 6.50 | 0.0 |
| boost thermal pad | channel L | 6.50 | 0.0 |
| boost 12 to 24 V | channel L | 6.50 | 0.0 |
| boost input pins + leads | channel L | 6.50 | 0.0 |
| bus + fuses | friction_hinge_L | 6.93 | 0.0 |
| brick_L | USB WiFi adapter (optional) | 7.00 | 0.0 |
| BME688 breakout | bus + fuses | 7.00 | 0.0 |
| bus + fuses | BME688 sensor | 7.00 | 0.0 |
| Starlink DC lead + glands | sensor chamber (in the cover) | 7.00 | 0.0 |
| brick_A | tip cross lane | 7.26 | 0.0 |
| A brick | tip cross lane | 7.26 | 0.0 |
| brick_A | relay (Starlink on/off) | 7.32 | 0.0 |
| A brick | relay (Starlink on/off) | 7.32 | 0.0 |
| brick_A | GV-5-MOD (reserved) | 7.40 | 0.0 |
| GV-5-MOD (reserved) | A brick | 7.40 | 0.0 |
| friction_hinge_R | tip cross lane | 7.42 | 0.0 |
| friction_hinge_L | tip cross lane | 7.42 | 0.0 |
| brick_A | GV-5 header + ribbon room | 7.70 | 0.0 |
| A brick | GV-5 header + ribbon room | 7.70 | 0.0 |
| brick_A | brick_R | 8.20 | 0.0 |
| brick_A | brick_L | 8.20 | 0.0 |
| brick_R | A brick | 8.20 | 0.0 |
| brick_L | A brick | 8.20 | 0.0 |
| GV-5-MOD (reserved) | bus + fuses | 8.20 | 0.0 |
| GV-5-MOD (reserved) | tip cross lane | 8.20 | 0.0 |
| bus + fuses | GV-5-MOD MPPT (reserved) | 8.20 | 0.0 |
| GV-5-MOD MPPT (reserved) | tip cross lane | 8.20 | 0.0 |
| GV-5 header + ribbon room | relay (Starlink on/off) | 8.60 | 0.0 |
| boost RSDW60F-24 | GV-5-MOD MPPT (reserved) | 8.60 | 0.0 |
| boost thermal pad | GV-5-MOD MPPT (reserved) | 8.60 | 0.0 |
| GV-5-MOD (reserved) | boost output pins + leads | 8.60 | 0.0 |
| boost 12 to 24 V | GV-5-MOD MPPT (reserved) | 8.60 | 0.0 |
| boost output pins + leads | GV-5-MOD MPPT (reserved) | 8.60 | 0.0 |
| boost output pins + leads | GV-5 header + ribbon room | 8.60 | 0.0 |
| Relay 3 Click | GV-5 header + ribbon room | 8.61 | 0.0 |
| brick_A | boost RSDW60F-24 | 8.70 | 0.0 |
| boost RSDW60F-24 | A brick | 8.70 | 0.0 |
| boost RSDW60F-24 | GV-5-MOD (reserved) | 8.77 | 0.0 |
| GV-5-MOD (reserved) | boost 12 to 24 V | 8.77 | 0.0 |
| boost RSDW60F-24 | GV-5 header + ribbon room | 8.83 | 0.0 |
| boost thermal pad | GV-5 header + ribbon room | 8.83 | 0.0 |
| boost 12 to 24 V | GV-5 header + ribbon room | 8.83 | 0.0 |
| GV-5-MOD (reserved) | boost input pins + leads | 8.88 | 0.0 |
| boost input pins + leads | GV-5-MOD MPPT (reserved) | 8.88 | 0.0 |
| friction_hinge_R | channel R | 9.10 | 0.0 |
| friction_hinge_L | channel L | 9.10 | 0.0 |
| friction_hinge_R | sensor chamber (in the cover) | 9.50 | 0.0 |
| friction_hinge_L | boost output lane | 9.75 | 0.0 |
| boost thermal pad | friction_hinge_L | 9.80 | 0.0 |
| friction_hinge_L | boost 12 to 24 V | 9.80 | 0.0 |
| Pi SSD (under the NVMe Base) | riser L | 9.81 | 0.0 |
| brick_R | powerpole_a_R | 10.20 | 0.0 |
| brick_R | powerpole_b_R | 10.20 | 0.0 |
| brick_L | powerpole_a_L | 10.20 | 0.0 |
| brick_L | powerpole_b_L | 10.20 | 0.0 |
| boost RSDW60F-24 | friction_hinge_L | 10.30 | 0.0 |
| boost thermal pad | boost input pins + leads | 10.50 | 0.0 |
| bus + fuses | port: sensor vent M12 (inside) | 10.50 | 0.0 |
| port: sensor vent M12 (inside) | friction_hinge_R | 10.51 | 0.0 |
| brick_A | boost 12 to 24 V | 10.70 | 0.0 |
| A brick | boost 12 to 24 V | 10.70 | 0.0 |
| brick_R | channel R | 10.90 | 0.0 |
| brick_L | channel L | 10.90 | 0.0 |
| port: PV gland M12 | port: power switch 12 mm IP67 LED | 11.00 | 0.0 |
| tip cross lane | sensor chamber (in the cover) | 11.00 | 0.0 |
| friction_hinge_R | GV-5-MOD MPPT (reserved) | 11.06 | 0.0 |
| friction_hinge_L | GV-5-MOD MPPT (reserved) | 11.06 | 0.0 |
| boost output pins + leads | brick lead gap L | 11.52 | 0.0 |
| brick_A | boost output lane | 11.70 | 0.0 |
| A brick | boost output lane | 11.70 | 0.0 |
| GV-5-MOD (reserved) | friction_hinge_R | 12.23 | 0.0 |
| bus + fuses | boost output lane | 12.50 | 0.0 |
| port: power switch 12 mm IP67 LED | relay (Starlink on/off) | 12.50 | 0.0 |
| port: AudioMoth USB-C 12 mm | relay (Starlink on/off) | 12.50 | 0.0 |
| boost output pins + leads | tail lane | 13.00 | 0.0 |
| port: breather vent M12 | USB WiFi adapter (optional) | 13.11 | 0.0 |
| powerpole_a_R | channel R | 13.90 | 0.0 |
| powerpole_a_L | channel L | 13.90 | 0.0 |
| brick_A | Relay 3 Click | 14.13 | 0.0 |
| Relay 3 Click | A brick | 14.13 | 0.0 |
| brick_R | riser R | 14.50 | 0.0 |
| brick_L | riser L | 14.50 | 0.0 |
| pi_stack | riser R | 14.50 | 0.0 |
| Pi stack | riser R | 14.50 | 0.0 |
| boost thermal pad | GV-5-MOD (reserved) | 14.93 | 0.0 |
| brick_A | powerpole_a_R | 14.99 | 0.0 |
| brick_A | powerpole_a_L | 14.99 | 0.0 |
| powerpole_a_R | A brick | 14.99 | 0.0 |
| powerpole_a_L | A brick | 14.99 | 0.0 |
| GV-5-MOD MPPT (reserved) | tail lane | 15.00 | 0.0 |
| GV-5-MOD (reserved) | tail lane | 15.00 | 0.0 |
| boost output pins + leads | riser L | 15.00 | 0.0 |
| Relay 3 Click | port: power switch 12 mm IP67 LED | 15.02 | 0.0 |
| boost RSDW60F-24 | brick lead gap L | 15.48 | 0.0 |
| boost 12 to 24 V | brick lead gap L | 15.48 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | relay (Starlink on/off) | 15.72 | 0.0 |
| powerpole_a_R | GV-5 header + ribbon room | 15.90 | 0.0 |
| brick_R | tip cross lane | 16.00 | 0.0 |
| brick_L | tip cross lane | 16.00 | 0.0 |
| pi_stack | tail lane | 16.00 | 0.0 |
| Pi stack | tail lane | 16.00 | 0.0 |
| Pi plug room | tail lane | 16.00 | 0.0 |
| Relay 3 Click | port: AudioMoth USB-C 12 mm | 16.51 | 0.0 |
| powerpole_a_R | tail lane | 16.86 | 0.0 |
| powerpole_a_L | tail lane | 16.86 | 0.0 |
| brick_L | boost output pins + leads | 17.00 | 0.0 |
| brick_L | boost output lane | 17.00 | 0.0 |
| pi_stack | relay (Starlink on/off) | 17.00 | 0.0 |
| boost RSDW60F-24 | tail lane | 17.00 | 0.0 |
| boost thermal pad | tail lane | 17.00 | 0.0 |
| GV-5-MOD (reserved) | riser R | 17.00 | 0.0 |
| Pi stack | relay (Starlink on/off) | 17.00 | 0.0 |
| boost 12 to 24 V | tail lane | 17.00 | 0.0 |
| GV-5-MOD MPPT (reserved) | riser R | 17.00 | 0.0 |
| port: breather vent M12 | port: RP-SMA bulkhead (camera WiFi) | 17.10 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | port: AudioMoth USB-C 12 mm | 17.10 | 0.0 |
| brick_A | USB WiFi adapter (optional) | 17.20 | 0.0 |
| BME688 breakout | tip cross lane | 17.20 | 0.0 |
| A brick | USB WiFi adapter (optional) | 17.20 | 0.0 |
| BME688 sensor | tip cross lane | 17.20 | 0.0 |
| brick_R | GV-5-MOD (reserved) | 17.30 | 0.0 |
| brick_R | GV-5-MOD MPPT (reserved) | 17.30 | 0.0 |
| brick_R | GV-5 header + ribbon room | 17.30 | 0.0 |
| port: sensor vent M12 (inside) | tip cross lane | 17.50 | 0.0 |
| Pi SSD (under the NVMe Base) | riser R | 18.09 | 0.0 |
| bus + fuses | friction_hinge_R | 18.36 | 0.0 |
| bus + fuses | channel L | 18.50 | 0.0 |
| port: PV gland M12 | relay (Starlink on/off) | 18.50 | 0.0 |
| boost output pins + leads | relay (Starlink on/off) | 18.71 | 0.0 |
| Relay 3 Click | boost output pins + leads | 18.71 | 0.0 |
| Relay 3 Click | port: RP-SMA bulkhead (camera WiFi) | 18.77 | 0.0 |
| BME688 breakout | friction_hinge_R | 18.97 | 0.0 |
| friction_hinge_R | BME688 sensor | 18.97 | 0.0 |
| boost RSDW60F-24 | riser L | 19.00 | 0.0 |
| boost thermal pad | riser L | 19.00 | 0.0 |
| powerpole_b_R | riser R | 19.00 | 0.0 |
| powerpole_b_L | riser L | 19.00 | 0.0 |
| boost 12 to 24 V | riser L | 19.00 | 0.0 |
| brick_A | Pi SSD (under the NVMe Base) | 19.00 | 0.0 |
| A brick | Pi SSD (under the NVMe Base) | 19.00 | 0.0 |
| port: power switch 12 mm IP67 LED | Pi plug room | 19.49 | 0.0 |
| powerpole_a_R | Pi plug room | 20.14 | 0.0 |
| powerpole_b_R | Pi plug room | 20.14 | 0.0 |
| brick_A | sensor chamber (in the cover) | 20.50 | 0.0 |
| A brick | sensor chamber (in the cover) | 20.50 | 0.0 |
| GV-5-MOD (reserved) | relay (Starlink on/off) | 20.60 | 0.0 |
| GV-5-MOD MPPT (reserved) | relay (Starlink on/off) | 20.60 | 0.0 |
| Relay 3 Click | GV-5-MOD MPPT (reserved) | 20.60 | 0.0 |
| friction_hinge_L | boost input pins + leads | 20.75 | 0.0 |
| Pi plug room | relay (Starlink on/off) | 20.75 | 0.0 |
| Relay 3 Click | port: PV gland M12 | 20.87 | 0.0 |
| pi_stack | Relay 3 Click | 21.10 | 0.0 |
| Relay 3 Click | Pi stack | 21.10 | 0.0 |
| brick_A | boost thermal pad | 21.20 | 0.0 |
| boost thermal pad | A brick | 21.20 | 0.0 |
| GV-5-MOD (reserved) | Relay 3 Click | 21.33 | 0.0 |
| boost thermal pad | brick lead gap L | 21.33 | 0.0 |
| powerpole_a_L | USB WiFi adapter (optional) | 21.40 | 0.0 |
| powerpole_b_L | USB WiFi adapter (optional) | 21.40 | 0.0 |
| Pi plug room | channel R | 21.54 | 0.0 |
| USB WiFi adapter (optional) | tail lane | 21.57 | 0.0 |
| pi_stack | boost output pins + leads | 21.80 | 0.0 |
| Pi stack | boost output pins + leads | 21.80 | 0.0 |
| pi_stack | GV-5 header + ribbon room | 22.12 | 0.0 |
| Pi stack | GV-5 header + ribbon room | 22.12 | 0.0 |
| Pi plug room | GV-5 header + ribbon room | 22.12 | 0.0 |
| brick_R | friction_hinge_R | 22.23 | 0.0 |
| brick_L | friction_hinge_L | 22.23 | 0.0 |
| Relay 3 Click | riser L | 22.40 | 0.0 |
| relay (Starlink on/off) | riser L | 22.40 | 0.0 |
| brick_L | boost RSDW60F-24 | 22.50 | 0.0 |
| brick_L | boost thermal pad | 22.50 | 0.0 |
| brick_L | boost 12 to 24 V | 22.50 | 0.0 |
| brick_L | boost input pins + leads | 22.50 | 0.0 |
| port: breather vent M12 | relay (Starlink on/off) | 22.50 | 0.0 |
| port: breather vent M12 | powerpole_b_L | 22.51 | 0.0 |
| port: AudioMoth USB-C 12 mm | powerpole_b_R | 22.51 | 0.0 |
| boost RSDW60F-24 | relay (Starlink on/off) | 22.69 | 0.0 |
| boost thermal pad | relay (Starlink on/off) | 22.69 | 0.0 |
| boost 12 to 24 V | relay (Starlink on/off) | 22.69 | 0.0 |
| boost thermal pad | Relay 3 Click | 22.69 | 0.0 |
| Relay 3 Click | boost 12 to 24 V | 22.69 | 0.0 |
| boost RSDW60F-24 | Relay 3 Click | 22.71 | 0.0 |
| pi_stack | powerpole_a_L | 23.02 | 0.0 |
| pi_stack | powerpole_b_L | 23.02 | 0.0 |
| powerpole_a_L | Pi stack | 23.02 | 0.0 |
| powerpole_b_L | Pi stack | 23.02 | 0.0 |
| GV-5-MOD (reserved) | friction_hinge_L | 23.16 | 0.0 |
| port: AudioMoth USB-C 12 mm | powerpole_a_R | 23.30 | 0.0 |
| brick_R | Pi plug room | 24.00 | 0.0 |
| BME688 breakout | Starlink DC lead + glands | 24.00 | 0.0 |
| BME688 sensor | Starlink DC lead + glands | 24.00 | 0.0 |
| GV-5-MOD (reserved) | sensor chamber (in the cover) | 24.20 | 0.0 |
| GV-5-MOD MPPT (reserved) | sensor chamber (in the cover) | 24.20 | 0.0 |
| Starlink DC lead + glands | tip cross lane | 24.21 | 0.0 |
| brick_A | Starlink DC lead + glands | 24.50 | 0.0 |
| A brick | Starlink DC lead + glands | 24.50 | 0.0 |
| pi_stack | GV-5-MOD MPPT (reserved) | 24.59 | 0.0 |
| Pi stack | GV-5-MOD MPPT (reserved) | 24.59 | 0.0 |
| Pi plug room | GV-5-MOD MPPT (reserved) | 24.59 | 0.0 |
| friction_hinge_L | sensor chamber (in the cover) | 24.88 | 0.0 |
| pi_stack | channel L | 25.00 | 0.0 |
| Pi stack | channel L | 25.00 | 0.0 |
| Relay 3 Click | port: breather vent M12 | 25.36 | 0.0 |
| boost input pins + leads | brick lead gap L | 25.61 | 0.0 |
| powerpole_a_L | boost output pins + leads | 25.90 | 0.0 |
| powerpole_a_L | boost output lane | 25.90 | 0.0 |
| pi_stack | GV-5-MOD (reserved) | 25.99 | 0.0 |
| GV-5-MOD (reserved) | Pi stack | 25.99 | 0.0 |
| GV-5-MOD (reserved) | Pi plug room | 25.99 | 0.0 |
| channel R | sensor chamber (in the cover) | 26.00 | 0.0 |
| Relay 3 Click | riser R | 26.40 | 0.0 |
| relay (Starlink on/off) | riser R | 26.40 | 0.0 |
| boost input pins + leads | Starlink DC lead + glands | 26.64 | 0.0 |
| pi_stack | powerpole_a_R | 27.44 | 0.0 |
| pi_stack | powerpole_b_R | 27.44 | 0.0 |
| powerpole_a_R | Pi stack | 27.44 | 0.0 |
| powerpole_b_R | Pi stack | 27.44 | 0.0 |
| port: breather vent M12 | powerpole_a_L | 27.62 | 0.0 |
| USB WiFi adapter (optional) | channel L | 27.80 | 0.0 |
| powerpole_a_R | GV-5-MOD MPPT (reserved) | 27.90 | 0.0 |
| GV-5-MOD (reserved) | powerpole_a_R | 27.90 | 0.0 |
| port: breather vent M12 | port: power switch 12 mm IP67 LED | 28.00 | 0.0 |
| port: PV gland M12 | port: AudioMoth USB-C 12 mm | 28.00 | 0.0 |
| relay (Starlink on/off) | USB WiFi adapter (optional) | 28.25 | 0.0 |
| brick_A | Starlink DC cable bend (into A) | 28.50 | 0.0 |
| A brick | Starlink DC cable bend (into A) | 28.50 | 0.0 |
| port: PV gland M12 | USB WiFi adapter (optional) | 28.70 | 0.0 |
| brick_A | BME688 breakout | 28.76 | 0.0 |
| brick_A | BME688 sensor | 28.76 | 0.0 |
| BME688 breakout | A brick | 28.76 | 0.0 |
| A brick | BME688 sensor | 28.76 | 0.0 |
| powerpole_b_R | tail lane | 29.10 | 0.0 |
| powerpole_b_L | tail lane | 29.10 | 0.0 |
| Relay 3 Click | Pi plug room | 29.14 | 0.0 |
| pi_stack | boost RSDW60F-24 | 29.39 | 0.0 |
| boost RSDW60F-24 | Pi stack | 29.39 | 0.0 |
| GV-5 header + ribbon room | riser L | 29.43 | 0.0 |
| pi_stack | channel R | 29.73 | 0.0 |
| Pi stack | channel R | 29.73 | 0.0 |
| pi_stack | boost 12 to 24 V | 29.84 | 0.0 |
| Pi stack | boost 12 to 24 V | 29.84 | 0.0 |
| pi_stack | boost output lane | 30.14 | 0.0 |
| Pi stack | boost output lane | 30.14 | 0.0 |
| boost RSDW60F-24 | powerpole_a_L | 30.15 | 0.0 |
| powerpole_a_L | boost 12 to 24 V | 30.15 | 0.0 |
| boost thermal pad | powerpole_a_L | 30.15 | 0.0 |
| BME688 breakout | GV-5-MOD MPPT (reserved) | 30.40 | 0.0 |
| GV-5-MOD MPPT (reserved) | BME688 sensor | 30.40 | 0.0 |
| GV-5-MOD (reserved) | BME688 breakout | 30.45 | 0.0 |
| GV-5-MOD (reserved) | BME688 sensor | 30.45 | 0.0 |
| port: sensor vent M12 (inside) | GV-5-MOD MPPT (reserved) | 30.70 | 0.0 |
| brick_L | pi_stack | 31.00 | 0.0 |
| brick_L | Pi stack | 31.00 | 0.0 |
| bus + fuses | Starlink DC cable bend (into A) | 31.00 | 0.0 |
| powerpole_b_R | channel R | 31.00 | 0.0 |
| powerpole_b_L | channel L | 31.00 | 0.0 |
| powerpole_a_R | relay (Starlink on/off) | 31.30 | 0.0 |
| powerpole_a_L | relay (Starlink on/off) | 31.30 | 0.0 |
| powerpole_b_R | relay (Starlink on/off) | 31.30 | 0.0 |
| powerpole_b_L | relay (Starlink on/off) | 31.30 | 0.0 |
| Relay 3 Click | powerpole_a_R | 31.32 | 0.0 |
| Relay 3 Click | powerpole_a_L | 31.32 | 0.0 |
| Relay 3 Click | powerpole_b_R | 31.32 | 0.0 |
| Relay 3 Click | powerpole_b_L | 31.32 | 0.0 |
| brick_A | friction_hinge_R | 31.54 | 0.0 |
| brick_A | friction_hinge_L | 31.54 | 0.0 |
| friction_hinge_R | A brick | 31.54 | 0.0 |
| friction_hinge_L | A brick | 31.54 | 0.0 |
| brick_A | powerpole_b_R | 31.61 | 0.0 |
| brick_A | powerpole_b_L | 31.61 | 0.0 |
| powerpole_b_R | A brick | 31.61 | 0.0 |
| powerpole_b_L | A brick | 31.61 | 0.0 |
| port: sensor vent M12 (inside) | Starlink DC lead + glands | 32.00 | 0.0 |
| pi_stack | brick lead gap L | 32.85 | 0.0 |
| Pi stack | brick lead gap L | 32.85 | 0.0 |
| powerpole_b_R | GV-5 header + ribbon room | 33.00 | 0.0 |
| GV-5-MOD (reserved) | port: sensor vent M12 (inside) | 33.22 | 0.0 |
| boost RSDW60F-24 | Starlink DC lead + glands | 33.39 | 0.0 |
| boost 12 to 24 V | Starlink DC lead + glands | 33.39 | 0.0 |
| brick_R | tail lane | 33.50 | 0.0 |
| brick_L | tail lane | 33.50 | 0.0 |
| relay (Starlink on/off) | boost output lane | 33.53 | 0.0 |
| Relay 3 Click | boost output lane | 33.53 | 0.0 |
| GV-5-MOD (reserved) | riser L | 33.62 | 0.0 |
| GV-5-MOD MPPT (reserved) | riser L | 33.62 | 0.0 |
| BME688 breakout | friction_hinge_L | 33.82 | 0.0 |
| friction_hinge_L | BME688 sensor | 33.82 | 0.0 |
| GV-5-MOD MPPT (reserved) | Starlink DC lead + glands | 34.00 | 0.0 |
| brick_L | bus + fuses | 34.50 | 0.0 |
| GV-5-MOD MPPT (reserved) | boost output lane | 34.50 | 0.0 |
| GV-5 header + ribbon room | boost output lane | 34.50 | 0.0 |
| Relay 3 Click | channel L | 34.54 | 0.0 |
| Relay 3 Click | channel R | 34.54 | 0.0 |
| relay (Starlink on/off) | channel L | 34.54 | 0.0 |
| relay (Starlink on/off) | channel R | 34.54 | 0.0 |
| GV-5-MOD (reserved) | boost output lane | 34.61 | 0.0 |
| brick_A | port: sensor vent M12 (inside) | 34.64 | 0.0 |
| port: sensor vent M12 (inside) | A brick | 34.64 | 0.0 |
| brick_L | Pi SSD (under the NVMe Base) | 34.68 | 0.0 |
| port: sensor vent M12 (inside) | friction_hinge_L | 34.88 | 0.0 |
| GV-5-MOD (reserved) | Starlink DC lead + glands | 34.98 | 0.0 |
| boost output pins + leads | USB WiFi adapter (optional) | 35.23 | 0.0 |
| Relay 3 Click | USB WiFi adapter (optional) | 35.46 | 0.0 |
| BME688 breakout | channel R | 35.73 | 0.0 |
| BME688 sensor | channel R | 35.73 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | Pi plug room | 36.09 | 0.0 |
| port: AudioMoth USB-C 12 mm | riser R | 36.14 | 0.0 |
| bus + fuses | Starlink DC plug body (in the well) | 36.23 | 0.0 |
| brick_R | sensor chamber (in the cover) | 36.50 | 0.0 |
| powerpole_a_L | brick lead gap L | 36.97 | 0.0 |
| friction_hinge_L | brick lead gap L | 37.38 | 0.0 |
| port: power switch 12 mm IP67 LED | Pi SSD (under the NVMe Base) | 37.81 | 0.0 |
| port: AudioMoth USB-C 12 mm | Pi SSD (under the NVMe Base) | 37.81 | 0.0 |
| bus + fuses | brick lead gap L | 37.94 | 0.0 |
| brick_R | pi_stack | 38.00 | 0.0 |
| brick_R | Pi stack | 38.00 | 0.0 |
| friction_hinge_R | friction_hinge_L | 38.00 | 0.0 |
| boost input pins + leads | sensor chamber (in the cover) | 38.33 | 0.0 |
| port: PV gland M12 | Pi SSD (under the NVMe Base) | 38.42 | 0.0 |
| port: power switch 12 mm IP67 LED | tail lane | 38.50 | 0.0 |
| port: AudioMoth USB-C 12 mm | tail lane | 38.50 | 0.0 |
| Starlink DC cable bend (into A) | sensor chamber (in the cover) | 38.60 | 0.0 |
| port: PV gland M12 | powerpole_b_L | 38.76 | 0.0 |
| port: power switch 12 mm IP67 LED | powerpole_b_R | 38.76 | 0.0 |
| pi_stack | boost thermal pad | 39.06 | 0.0 |
| boost thermal pad | Pi stack | 39.06 | 0.0 |
| port: power switch 12 mm IP67 LED | powerpole_a_R | 39.32 | 0.0 |
| port: breather vent M12 | Pi SSD (under the NVMe Base) | 39.34 | 0.0 |
| brick_R | port: AudioMoth USB-C 12 mm | 39.42 | 0.0 |
| boost RSDW60F-24 | sensor chamber (in the cover) | 39.57 | 0.0 |
| boost thermal pad | sensor chamber (in the cover) | 39.57 | 0.0 |
| boost 12 to 24 V | sensor chamber (in the cover) | 39.57 | 0.0 |
| USB WiFi adapter (optional) | brick lead gap L | 40.00 | 0.0 |
| USB WiFi adapter (optional) | boost output lane | 40.31 | 0.0 |
| GV-5-MOD (reserved) | channel L | 40.50 | 0.0 |
| GV-5-MOD MPPT (reserved) | channel L | 40.50 | 0.0 |
| GV-5 header + ribbon room | channel L | 40.50 | 0.0 |
| brick_A | Starlink DC plug body (in the well) | 40.55 | 0.0 |
| A brick | Starlink DC plug body (in the well) | 40.55 | 0.0 |
| port: PV gland M12 | powerpole_a_L | 40.67 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | Pi SSD (under the NVMe Base) | 40.79 | 0.0 |
| powerpole_a_L | GV-5 header + ribbon room | 41.10 | 0.0 |
| GV-5 header + ribbon room | USB WiFi adapter (optional) | 41.15 | 0.0 |
| brick_R | Pi SSD (under the NVMe Base) | 41.31 | 0.0 |
| brick_L | port: breather vent M12 | 41.43 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | tail lane | 41.53 | 0.0 |
| Starlink DC lead + glands | boost output lane | 41.56 | 0.0 |
| boost thermal pad | Starlink DC lead + glands | 41.58 | 0.0 |
| Starlink DC lead + glands | channel L | 42.63 | 0.0 |
| Starlink DC lead + glands | channel R | 42.63 | 0.0 |
| boost RSDW60F-24 | USB WiFi adapter (optional) | 42.64 | 0.0 |
| boost 12 to 24 V | USB WiFi adapter (optional) | 42.64 | 0.0 |
| Starlink DC plug body (in the well) | sensor chamber (in the cover) | 42.76 | 0.0 |
| powerpole_b_L | boost output pins + leads | 43.00 | 0.0 |
| powerpole_b_L | boost output lane | 43.00 | 0.0 |
| port: sensor vent M12 (inside) | channel R | 43.30 | 0.0 |
| brick_R | BME688 breakout | 44.00 | 0.0 |
| brick_R | BME688 sensor | 44.00 | 0.0 |
| port: breather vent M12 | riser L | 44.11 | 0.0 |
| port: PV gland M12 | tail lane | 44.50 | 0.0 |
| brick_A | port: power switch 12 mm IP67 LED | 44.70 | 0.0 |
| brick_A | port: AudioMoth USB-C 12 mm | 44.70 | 0.0 |
| port: power switch 12 mm IP67 LED | A brick | 44.70 | 0.0 |
| port: AudioMoth USB-C 12 mm | A brick | 44.70 | 0.0 |
| powerpole_b_R | GV-5-MOD MPPT (reserved) | 45.00 | 0.0 |
| GV-5-MOD (reserved) | powerpole_b_R | 45.00 | 0.0 |
| port: breather vent M12 | port: AudioMoth USB-C 12 mm | 45.00 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | USB WiFi adapter (optional) | 45.31 | 0.0 |
| BME688 breakout | boost input pins + leads | 45.64 | 0.0 |
| boost input pins + leads | BME688 sensor | 45.64 | 0.0 |
| port: power switch 12 mm IP67 LED | riser R | 46.17 | 0.0 |
| port: PV gland M12 | Pi plug room | 46.74 | 0.0 |
| port: power switch 12 mm IP67 LED | GV-5 header + ribbon room | 46.75 | 0.0 |
| port: AudioMoth USB-C 12 mm | GV-5 header + ribbon room | 46.75 | 0.0 |
| GV-5-MOD MPPT (reserved) | USB WiFi adapter (optional) | 46.92 | 0.0 |
| boost RSDW60F-24 | BME688 breakout | 47.05 | 0.0 |
| boost RSDW60F-24 | BME688 sensor | 47.05 | 0.0 |
| BME688 breakout | boost 12 to 24 V | 47.05 | 0.0 |
| boost 12 to 24 V | BME688 sensor | 47.05 | 0.0 |
| GV-5-MOD (reserved) | powerpole_a_L | 47.06 | 0.0 |
| powerpole_a_L | GV-5-MOD MPPT (reserved) | 47.06 | 0.0 |
| boost RSDW60F-24 | powerpole_b_L | 47.16 | 0.0 |
| powerpole_b_L | boost 12 to 24 V | 47.16 | 0.0 |
| boost thermal pad | powerpole_b_L | 47.16 | 0.0 |
| boost thermal pad | BME688 breakout | 47.37 | 0.0 |
| boost thermal pad | BME688 sensor | 47.37 | 0.0 |
| friction_hinge_R | Starlink DC lead + glands | 47.54 | 0.0 |
| friction_hinge_L | Starlink DC lead + glands | 47.54 | 0.0 |
| brick_A | port: RP-SMA bulkhead (camera WiFi) | 47.70 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | A brick | 47.70 | 0.0 |
| GV-5-MOD (reserved) | USB WiFi adapter (optional) | 47.74 | 0.0 |
| boost input pins + leads | boost output pins + leads | 48.00 | 0.0 |
| port: PV gland M12 | riser L | 48.08 | 0.0 |
| brick_R | Starlink DC lead + glands | 48.50 | 0.0 |
| brick_L | Starlink DC lead + glands | 48.50 | 0.0 |
| port: breather vent M12 | tail lane | 48.50 | 0.0 |
| GV-5-MOD MPPT (reserved) | brick lead gap L | 48.65 | 0.0 |
| GV-5-MOD (reserved) | brick lead gap L | 48.68 | 0.0 |
| brick_R | port: sensor vent M12 (inside) | 49.25 | 0.0 |
| GV-5 header + ribbon room | brick lead gap L | 49.52 | 0.0 |
| friction_hinge_L | boost output pins + leads | 49.60 | 0.0 |
| brick_R | Relay 3 Click | 49.90 | 0.0 |
| brick_R | relay (Starlink on/off) | 49.90 | 0.0 |
| brick_L | Relay 3 Click | 49.90 | 0.0 |
| brick_L | relay (Starlink on/off) | 49.90 | 0.0 |
| boost thermal pad | USB WiFi adapter (optional) | 49.95 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | GV-5 header + ribbon room | 50.08 | 0.0 |
| powerpole_b_L | GV-5 header + ribbon room | 50.25 | 0.0 |
| boost thermal pad | friction_hinge_R | 50.56 | 0.0 |
| friction_hinge_R | boost 12 to 24 V | 50.56 | 0.0 |
| boost RSDW60F-24 | friction_hinge_R | 50.66 | 0.0 |
| brick_A | port: PV gland M12 | 50.70 | 0.0 |
| port: PV gland M12 | A brick | 50.70 | 0.0 |
| boost input pins + leads | GV-5 header + ribbon room | 50.73 | 0.0 |
| port: AudioMoth USB-C 12 mm | channel R | 51.12 | 0.0 |
| relay (Starlink on/off) | brick lead gap L | 51.42 | 0.0 |
| friction_hinge_R | GV-5 header + ribbon room | 51.54 | 0.0 |
| friction_hinge_L | GV-5 header + ribbon room | 51.54 | 0.0 |
| Pi SSD (under the NVMe Base) | brick lead gap L | 52.11 | 0.0 |
| Starlink DC cable bend (into A) | tip cross lane | 52.55 | 0.0 |
| port: PV gland M12 | GV-5 header + ribbon room | 52.72 | 0.0 |
| port: sensor vent M12 (inside) | boost input pins + leads | 53.11 | 0.0 |
| boost thermal pad | port: sensor vent M12 (inside) | 53.40 | 0.0 |
| port: sensor vent M12 (inside) | boost 12 to 24 V | 53.40 | 0.0 |
| boost RSDW60F-24 | port: sensor vent M12 (inside) | 53.41 | 0.0 |
| Relay 3 Click | brick lead gap L | 53.73 | 0.0 |
| friction_hinge_R | boost input pins + leads | 53.77 | 0.0 |
| bus + fuses | boost output pins + leads | 54.00 | 0.0 |
| boost output pins + leads | tip cross lane | 54.00 | 0.0 |
| relay (Starlink on/off) | Pi SSD (under the NVMe Base) | 54.00 | 0.0 |
| powerpole_b_L | brick lead gap L | 54.05 | 0.0 |
| Pi SSD (under the NVMe Base) | tail lane | 54.52 | 0.0 |
| brick_A | port: breather vent M12 | 54.70 | 0.0 |
| port: breather vent M12 | A brick | 54.70 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | powerpole_b_R | 55.40 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | powerpole_b_L | 55.40 | 0.0 |
| boost input pins + leads | Starlink DC cable bend (into A) | 55.85 | 0.0 |
| port: power switch 12 mm IP67 LED | USB WiFi adapter (optional) | 55.97 | 0.0 |
| bus + fuses | GV-5 header + ribbon room | 56.00 | 0.0 |
| GV-5 header + ribbon room | tip cross lane | 56.00 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | powerpole_a_R | 56.12 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | powerpole_a_L | 56.12 | 0.0 |
| BME688 breakout | Starlink DC cable bend (into A) | 56.32 | 0.0 |
| BME688 sensor | Starlink DC cable bend (into A) | 56.32 | 0.0 |
| brick_R | port: power switch 12 mm IP67 LED | 56.39 | 0.0 |
| brick_L | GV-5-MOD (reserved) | 56.50 | 0.0 |
| brick_L | GV-5-MOD MPPT (reserved) | 56.50 | 0.0 |
| brick_L | GV-5 header + ribbon room | 56.50 | 0.0 |
| port: breather vent M12 | GV-5 header + ribbon room | 57.01 | 0.0 |
| brick_L | port: PV gland M12 | 57.03 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | riser L | 57.79 | 0.0 |
| powerpole_a_L | Pi SSD (under the NVMe Base) | 58.09 | 0.0 |
| powerpole_b_L | Pi SSD (under the NVMe Base) | 58.09 | 0.0 |
| Relay 3 Click | Pi SSD (under the NVMe Base) | 58.10 | 0.0 |
| port: power switch 12 mm IP67 LED | GV-5-MOD MPPT (reserved) | 58.57 | 0.0 |
| port: AudioMoth USB-C 12 mm | GV-5-MOD MPPT (reserved) | 58.57 | 0.0 |
| GV-5-MOD MPPT (reserved) | Starlink DC cable bend (into A) | 58.63 | 0.0 |
| GV-5-MOD (reserved) | port: power switch 12 mm IP67 LED | 58.67 | 0.0 |
| GV-5-MOD (reserved) | port: AudioMoth USB-C 12 mm | 58.67 | 0.0 |
| GV-5-MOD (reserved) | powerpole_b_L | 58.83 | 0.0 |
| powerpole_b_L | GV-5-MOD MPPT (reserved) | 58.83 | 0.0 |
| port: breather vent M12 | channel L | 60.03 | 0.0 |
| GV-5-MOD (reserved) | Starlink DC cable bend (into A) | 60.06 | 0.0 |
| powerpole_a_R | Pi SSD (under the NVMe Base) | 60.15 | 0.0 |
| powerpole_b_R | Pi SSD (under the NVMe Base) | 60.15 | 0.0 |
| BME688 breakout | Starlink DC plug body (in the well) | 60.42 | 0.0 |
| BME688 sensor | Starlink DC plug body (in the well) | 60.42 | 0.0 |
| bus + fuses | channel R | 60.50 | 0.0 |
| port: power switch 12 mm IP67 LED | channel R | 60.87 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | riser R | 61.00 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | GV-5-MOD MPPT (reserved) | 61.75 | 0.0 |
| GV-5-MOD (reserved) | port: RP-SMA bulkhead (camera WiFi) | 61.93 | 0.0 |
| Starlink DC lead + glands | brick lead gap L | 62.14 | 0.0 |
| Pi SSD (under the NVMe Base) | channel L | 62.25 | 0.0 |
| Starlink DC plug body (in the well) | tip cross lane | 62.29 | 0.0 |
| GV-5 header + ribbon room | Pi SSD (under the NVMe Base) | 62.56 | 0.0 |
| boost output lane | sensor chamber (in the cover) | 62.58 | 0.0 |
| boost RSDW60F-24 | Starlink DC cable bend (into A) | 62.90 | 0.0 |
| boost 12 to 24 V | Starlink DC cable bend (into A) | 62.97 | 0.0 |
| boost output pins + leads | Pi SSD (under the NVMe Base) | 63.04 | 0.0 |
| port: PV gland M12 | boost output pins + leads | 63.41 | 0.0 |
| port: breather vent M12 | Pi plug room | 63.56 | 0.0 |
| brick_L | Starlink DC plug body (in the well) | 64.02 | 0.0 |
| Pi SSD (under the NVMe Base) | channel R | 64.46 | 0.0 |
| port: PV gland M12 | GV-5-MOD MPPT (reserved) | 64.56 | 0.0 |
| GV-5-MOD (reserved) | port: PV gland M12 | 64.66 | 0.0 |
| boost input pins + leads | tail lane | 65.00 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | boost output pins + leads | 65.13 | 0.0 |
| boost input pins + leads | Starlink DC plug body (in the well) | 65.22 | 0.0 |
| port: PV gland M12 | channel L | 65.38 | 0.0 |
| port: power switch 12 mm IP67 LED | riser L | 65.44 | 0.0 |
| brick_L | Starlink DC cable bend (into A) | 65.63 | 0.0 |
| port: sensor vent M12 (inside) | Starlink DC cable bend (into A) | 65.75 | 0.0 |
| GV-5-MOD MPPT (reserved) | Pi SSD (under the NVMe Base) | 65.76 | 0.0 |
| port: PV gland M12 | powerpole_b_R | 66.24 | 0.0 |
| port: power switch 12 mm IP67 LED | powerpole_b_L | 66.24 | 0.0 |
| friction_hinge_R | tail lane | 66.26 | 0.0 |
| friction_hinge_L | tail lane | 66.26 | 0.0 |
| port: breather vent M12 | boost output pins + leads | 66.50 | 0.0 |
| port: power switch 12 mm IP67 LED | powerpole_a_L | 66.70 | 0.0 |
| pi_stack | boost input pins + leads | 66.77 | 0.0 |
| Pi stack | boost input pins + leads | 66.77 | 0.0 |
| boost input pins + leads | riser L | 67.00 | 0.0 |
| GV-5-MOD (reserved) | Pi SSD (under the NVMe Base) | 67.24 | 0.0 |
| port: PV gland M12 | powerpole_a_R | 67.50 | 0.0 |
| friction_hinge_R | riser R | 67.68 | 0.0 |
| friction_hinge_L | riser L | 67.68 | 0.0 |
| port: power switch 12 mm IP67 LED | boost output pins + leads | 67.70 | 0.0 |
| boost RSDW60F-24 | port: PV gland M12 | 68.14 | 0.0 |
| port: PV gland M12 | boost 12 to 24 V | 68.14 | 0.0 |
| channel L | sensor chamber (in the cover) | 68.40 | 0.0 |
| port: breather vent M12 | GV-5-MOD MPPT (reserved) | 68.76 | 0.0 |
| GV-5-MOD (reserved) | port: breather vent M12 | 68.89 | 0.0 |
| BME688 breakout | boost output lane | 69.16 | 0.0 |
| BME688 sensor | boost output lane | 69.16 | 0.0 |
| port: sensor vent M12 (inside) | Starlink DC plug body (in the well) | 69.75 | 0.0 |
| GV-5-MOD MPPT (reserved) | Starlink DC plug body (in the well) | 69.81 | 0.0 |
| boost RSDW60F-24 | port: RP-SMA bulkhead (camera WiFi) | 69.86 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | boost 12 to 24 V | 69.86 | 0.0 |
| friction_hinge_R | boost output pins + leads | 70.15 | 0.0 |
| port: breather vent M12 | boost output lane | 70.19 | 0.0 |
| pi_stack | bus + fuses | 70.33 | 0.0 |
| bus + fuses | Pi stack | 70.33 | 0.0 |
| boost RSDW60F-24 | Pi SSD (under the NVMe Base) | 70.39 | 0.0 |
| boost thermal pad | port: PV gland M12 | 70.39 | 0.0 |
| boost input pins + leads | relay (Starlink on/off) | 70.63 | 0.0 |
| Pi SSD (under the NVMe Base) | boost output lane | 70.91 | 0.0 |
| boost RSDW60F-24 | port: breather vent M12 | 70.93 | 0.0 |
| port: breather vent M12 | boost 12 to 24 V | 70.93 | 0.0 |
| bus + fuses | tail lane | 71.00 | 0.0 |
| boost 12 to 24 V | Pi SSD (under the NVMe Base) | 71.10 | 0.0 |
| GV-5-MOD (reserved) | Starlink DC plug body (in the well) | 71.14 | 0.0 |
| friction_hinge_R | relay (Starlink on/off) | 71.16 | 0.0 |
| friction_hinge_L | relay (Starlink on/off) | 71.16 | 0.0 |
| Relay 3 Click | boost input pins + leads | 71.23 | 0.0 |
| Relay 3 Click | friction_hinge_R | 71.31 | 0.0 |
| Relay 3 Click | friction_hinge_L | 71.31 | 0.0 |
| port: PV gland M12 | riser R | 71.96 | 0.0 |
| GV-5 header + ribbon room | sensor chamber (in the cover) | 72.00 | 0.0 |
| boost RSDW60F-24 | port: power switch 12 mm IP67 LED | 72.08 | 0.0 |
| port: power switch 12 mm IP67 LED | boost 12 to 24 V | 72.08 | 0.0 |
| boost thermal pad | Starlink DC cable bend (into A) | 72.18 | 0.0 |
| boost RSDW60F-24 | Starlink DC plug body (in the well) | 72.35 | 0.0 |
| boost 12 to 24 V | Starlink DC plug body (in the well) | 72.35 | 0.0 |
| boost thermal pad | port: RP-SMA bulkhead (camera WiFi) | 72.55 | 0.0 |
| port: AudioMoth USB-C 12 mm | USB WiFi adapter (optional) | 72.76 | 0.0 |
| boost thermal pad | port: breather vent M12 | 72.84 | 0.0 |
| port: PV gland M12 | boost output lane | 72.92 | 0.0 |
| pi_stack | tip cross lane | 73.09 | 0.0 |
| Pi stack | tip cross lane | 73.09 | 0.0 |
| Pi plug room | tip cross lane | 73.09 | 0.0 |
| bus + fuses | riser L | 73.33 | 0.0 |
| brick_R | port: RP-SMA bulkhead (camera WiFi) | 73.35 | 0.0 |
| brick_L | port: RP-SMA bulkhead (camera WiFi) | 73.35 | 0.0 |
| Starlink DC cable bend (into A) | channel L | 73.67 | 0.0 |
| Starlink DC cable bend (into A) | boost output lane | 74.12 | 0.0 |
| Pi plug room | boost output pins + leads | 74.37 | 0.0 |
| boost thermal pad | port: power switch 12 mm IP67 LED | 74.62 | 0.0 |
| BME688 breakout | channel L | 74.87 | 0.0 |
| BME688 sensor | channel L | 74.87 | 0.0 |
| port: sensor vent M12 (inside) | boost output lane | 74.97 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | channel L | 75.02 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | channel R | 75.02 | 0.0 |
| boost output pins + leads | Starlink DC lead + glands | 75.93 | 0.0 |
| friction_hinge_R | boost output lane | 76.13 | 0.0 |
| brick_R | bus + fuses | 76.50 | 0.0 |
| Relay 3 Click | bus + fuses | 76.60 | 0.0 |
| Relay 3 Click | tip cross lane | 76.60 | 0.0 |
| bus + fuses | relay (Starlink on/off) | 76.60 | 0.0 |
| relay (Starlink on/off) | tip cross lane | 76.60 | 0.0 |
| boost RSDW60F-24 | Pi plug room | 77.11 | 0.0 |
| Pi plug room | boost 12 to 24 V | 77.11 | 0.0 |
| Starlink DC cable bend (into A) | brick lead gap L | 77.75 | 0.0 |
| friction_hinge_L | Starlink DC cable bend (into A) | 77.96 | 0.0 |
| powerpole_a_L | boost input pins + leads | 78.00 | 0.0 |
| boost output pins + leads | sensor chamber (in the cover) | 78.08 | 0.0 |
| port: AudioMoth USB-C 12 mm | boost output pins + leads | 78.19 | 0.0 |
| BME688 breakout | GV-5 header + ribbon room | 78.20 | 0.0 |
| GV-5 header + ribbon room | BME688 sensor | 78.20 | 0.0 |
| port: sensor vent M12 (inside) | GV-5 header + ribbon room | 78.50 | 0.0 |
| GV-5 header + ribbon room | Starlink DC lead + glands | 78.85 | 0.0 |
| powerpole_a_R | friction_hinge_R | 79.03 | 0.0 |
| powerpole_a_L | friction_hinge_L | 79.03 | 0.0 |
| Starlink DC plug body (in the well) | channel L | 79.86 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | boost output lane | 80.08 | 0.0 |
| bus + fuses | Pi plug room | 80.18 | 0.0 |
| pi_stack | friction_hinge_R | 80.40 | 0.0 |
| pi_stack | friction_hinge_L | 80.40 | 0.0 |
| friction_hinge_R | Pi stack | 80.40 | 0.0 |
| friction_hinge_L | Pi stack | 80.40 | 0.0 |
| friction_hinge_R | Pi plug room | 80.40 | 0.0 |
| boost thermal pad | Pi SSD (under the NVMe Base) | 80.42 | 0.0 |
| port: sensor vent M12 (inside) | channel L | 80.57 | 0.0 |
| port: AudioMoth USB-C 12 mm | riser L | 80.64 | 0.0 |
| Starlink DC plug body (in the well) | boost output lane | 80.87 | 0.0 |
| boost thermal pad | Pi plug room | 81.12 | 0.0 |
| boost thermal pad | Starlink DC plug body (in the well) | 81.14 | 0.0 |
| friction_hinge_R | channel L | 81.82 | 0.0 |
| friction_hinge_L | channel R | 81.82 | 0.0 |
| friction_hinge_R | Starlink DC cable bend (into A) | 81.96 | 0.0 |
| boost RSDW60F-24 | port: AudioMoth USB-C 12 mm | 82.06 | 0.0 |
| port: AudioMoth USB-C 12 mm | boost 12 to 24 V | 82.06 | 0.0 |
| port: power switch 12 mm IP67 LED | channel L | 82.18 | 0.0 |
| brick_L | sensor chamber (in the cover) | 82.50 | 0.0 |
| port: breather vent M12 | powerpole_b_R | 83.08 | 0.0 |
| port: AudioMoth USB-C 12 mm | powerpole_b_L | 83.08 | 0.0 |
| boost input pins + leads | USB WiFi adapter (optional) | 83.43 | 0.0 |
| port: AudioMoth USB-C 12 mm | powerpole_a_L | 83.51 | 0.0 |
| port: breather vent M12 | brick lead gap L | 83.64 | 0.0 |
| brick_R | Starlink DC plug body (in the well) | 83.66 | 0.0 |
| powerpole_a_R | tip cross lane | 83.90 | 0.0 |
| powerpole_a_L | tip cross lane | 83.90 | 0.0 |
| brick_L | port: power switch 12 mm IP67 LED | 84.36 | 0.0 |
| boost thermal pad | port: AudioMoth USB-C 12 mm | 84.41 | 0.0 |
| friction_hinge_L | Starlink DC plug body (in the well) | 84.50 | 0.0 |
| brick_R | port: PV gland M12 | 84.79 | 0.0 |
| port: breather vent M12 | powerpole_a_R | 84.82 | 0.0 |
| Starlink DC plug body (in the well) | brick lead gap L | 84.96 | 0.0 |
| bus + fuses | powerpole_a_L | 85.39 | 0.0 |
| port: PV gland M12 | channel R | 85.58 | 0.0 |
| brick_R | Starlink DC cable bend (into A) | 85.60 | 0.0 |
| port: power switch 12 mm IP67 LED | boost output lane | 85.61 | 0.0 |
| BME688 breakout | boost output pins + leads | 85.88 | 0.0 |
| boost output pins + leads | BME688 sensor | 85.88 | 0.0 |
| brick lead gap L | sensor chamber (in the cover) | 86.15 | 0.0 |
| pi_stack | sensor chamber (in the cover) | 86.67 | 0.0 |
| Pi stack | sensor chamber (in the cover) | 86.67 | 0.0 |
| Pi plug room | sensor chamber (in the cover) | 86.67 | 0.0 |
| boost output pins + leads | riser R | 86.90 | 0.0 |
| tail lane | sensor chamber (in the cover) | 87.00 | 0.0 |
| bus + fuses | USB WiFi adapter (optional) | 87.27 | 0.0 |
| brick_L | BME688 breakout | 87.50 | 0.0 |
| brick_L | BME688 sensor | 87.50 | 0.0 |
| friction_hinge_R | Starlink DC plug body (in the well) | 87.53 | 0.0 |
| boost RSDW60F-24 | riser R | 87.68 | 0.0 |
| boost thermal pad | riser R | 87.68 | 0.0 |
| boost 12 to 24 V | riser R | 87.68 | 0.0 |
| port: PV gland M12 | brick lead gap L | 88.03 | 0.0 |
| Starlink DC cable bend (into A) | channel R | 88.36 | 0.0 |
| port: breather vent M12 | riser R | 88.65 | 0.0 |
| USB WiFi adapter (optional) | tip cross lane | 89.74 | 0.0 |
| riser R | sensor chamber (in the cover) | 89.94 | 0.0 |
| Pi plug room | USB WiFi adapter (optional) | 90.00 | 0.0 |
| bus + fuses | riser R | 90.21 | 0.0 |
| pi_stack | Starlink DC lead + glands | 90.30 | 0.0 |
| Pi stack | Starlink DC lead + glands | 90.30 | 0.0 |
| Pi plug room | Starlink DC lead + glands | 90.91 | 0.0 |
| port: sensor vent M12 (inside) | boost output pins + leads | 90.94 | 0.0 |
| brick_L | port: sensor vent M12 (inside) | 91.15 | 0.0 |
| Pi plug room | riser L | 91.50 | 0.0 |
| Starlink DC lead + glands | tail lane | 92.23 | 0.0 |
| Relay 3 Click | sensor chamber (in the cover) | 92.60 | 0.0 |
| relay (Starlink on/off) | sensor chamber (in the cover) | 92.60 | 0.0 |
| boost output pins + leads | Starlink DC cable bend (into A) | 92.75 | 0.0 |
| Starlink DC plug body (in the well) | channel R | 92.94 | 0.0 |
| boost RSDW60F-24 | channel R | 93.10 | 0.0 |
| boost thermal pad | channel R | 93.10 | 0.0 |
| boost 12 to 24 V | channel R | 93.10 | 0.0 |
| boost input pins + leads | channel R | 93.10 | 0.0 |
| boost output pins + leads | channel R | 93.10 | 0.0 |
| BME688 breakout | tail lane | 93.20 | 0.0 |
| BME688 sensor | tail lane | 93.20 | 0.0 |
| port: sensor vent M12 (inside) | tail lane | 93.50 | 0.0 |
| BME688 breakout | brick lead gap L | 93.75 | 0.0 |
| BME688 sensor | brick lead gap L | 93.75 | 0.0 |
| powerpole_a_R | boost output pins + leads | 94.13 | 0.0 |
| pi_stack | Starlink DC cable bend (into A) | 94.30 | 0.0 |
| Pi stack | Starlink DC cable bend (into A) | 94.30 | 0.0 |
| GV-5 header + ribbon room | Starlink DC cable bend (into A) | 94.87 | 0.0 |
| powerpole_b_L | boost input pins + leads | 95.08 | 0.0 |
| boost RSDW60F-24 | powerpole_a_R | 95.31 | 0.0 |
| powerpole_a_R | boost 12 to 24 V | 95.31 | 0.0 |
| boost thermal pad | powerpole_a_R | 95.31 | 0.0 |
| Starlink DC lead + glands | riser L | 95.34 | 0.0 |
| friction_hinge_L | USB WiFi adapter (optional) | 95.39 | 0.0 |
| pi_stack | BME688 breakout | 95.82 | 0.0 |
| pi_stack | BME688 sensor | 95.82 | 0.0 |
| BME688 breakout | Pi stack | 95.82 | 0.0 |
| Pi stack | BME688 sensor | 95.82 | 0.0 |
| powerpole_b_R | friction_hinge_R | 95.89 | 0.0 |
| powerpole_b_L | friction_hinge_L | 95.89 | 0.0 |
| BME688 breakout | Pi plug room | 96.01 | 0.0 |
| Pi plug room | BME688 sensor | 96.01 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | brick lead gap L | 96.06 | 0.0 |
| friction_hinge_R | brick lead gap L | 96.17 | 0.0 |
| Starlink DC lead + glands | riser R | 96.30 | 0.0 |
| port: AudioMoth USB-C 12 mm | channel L | 96.78 | 0.0 |
| bus + fuses | Pi SSD (under the NVMe Base) | 96.99 | 0.0 |
| friction_hinge_R | riser L | 97.37 | 0.0 |
| BME688 breakout | riser R | 97.38 | 0.0 |
| BME688 sensor | riser R | 97.38 | 0.0 |
| Pi plug room | boost input pins + leads | 97.54 | 0.0 |
| brick_R | friction_hinge_L | 97.66 | 0.0 |
| brick_L | friction_hinge_R | 97.66 | 0.0 |
| relay (Starlink on/off) | Starlink DC lead + glands | 97.92 | 0.0 |
| port: AudioMoth USB-C 12 mm | boost output lane | 98.71 | 0.0 |
| BME688 breakout | relay (Starlink on/off) | 98.80 | 0.0 |
| relay (Starlink on/off) | BME688 sensor | 98.80 | 0.0 |
| Relay 3 Click | BME688 breakout | 99.01 | 0.0 |
| Relay 3 Click | BME688 sensor | 99.01 | 0.0 |
| Relay 3 Click | port: sensor vent M12 (inside) | 99.10 | 0.0 |
| port: sensor vent M12 (inside) | relay (Starlink on/off) | 99.10 | 0.0 |
| boost input pins + leads | Pi SSD (under the NVMe Base) | 99.40 | 0.0 |
| pi_stack | port: sensor vent M12 (inside) | 99.54 | 0.0 |
| port: sensor vent M12 (inside) | Pi stack | 99.54 | 0.0 |
| friction_hinge_L | Pi plug room | 100.02 | 0.0 |
| powerpole_b_R | boost output pins + leads | 100.20 | 0.0 |
| friction_hinge_L | riser R | 100.28 | 0.0 |
| Relay 3 Click | Starlink DC lead + glands | 100.37 | 0.0 |
| port: sensor vent M12 (inside) | riser R | 100.92 | 0.0 |
| powerpole_b_R | tip cross lane | 101.00 | 0.0 |
| powerpole_b_L | tip cross lane | 101.00 | 0.0 |
| Pi plug room | boost output lane | 101.17 | 0.0 |
| port: sensor vent M12 (inside) | brick lead gap L | 101.23 | 0.0 |
| port: sensor vent M12 (inside) | Pi plug room | 101.27 | 0.0 |
| brick_L | port: AudioMoth USB-C 12 mm | 101.35 | 0.0 |
| powerpole_a_R | sensor chamber (in the cover) | 101.49 | 0.0 |
| port: breather vent M12 | channel R | 101.77 | 0.0 |
| bus + fuses | powerpole_a_R | 101.94 | 0.0 |
| boost RSDW60F-24 | powerpole_b_R | 101.98 | 0.0 |
| powerpole_b_R | boost 12 to 24 V | 101.98 | 0.0 |
| boost thermal pad | powerpole_b_R | 101.98 | 0.0 |
| port: power switch 12 mm IP67 LED | brick lead gap L | 101.98 | 0.0 |
| brick_R | port: breather vent M12 | 102.14 | 0.0 |
| bus + fuses | powerpole_b_L | 102.24 | 0.0 |
| powerpole_a_L | Pi plug room | 102.26 | 0.0 |
| powerpole_b_L | Pi plug room | 102.26 | 0.0 |
| Starlink DC cable bend (into A) | riser L | 104.18 | 0.0 |
| USB WiFi adapter (optional) | riser R | 104.62 | 0.0 |
| riser L | sensor chamber (in the cover) | 104.62 | 0.0 |
| Pi plug room | channel L | 104.92 | 0.0 |
| boost output pins + leads | Starlink DC plug body (in the well) | 105.01 | 0.0 |
| Starlink DC cable bend (into A) | tail lane | 105.12 | 0.0 |
| Pi SSD (under the NVMe Base) | tip cross lane | 105.52 | 0.0 |
| Pi plug room | Starlink DC cable bend (into A) | 105.59 | 0.0 |
| pi_stack | Starlink DC plug body (in the well) | 106.35 | 0.0 |
| Pi stack | Starlink DC plug body (in the well) | 106.35 | 0.0 |
| GV-5 header + ribbon room | Starlink DC plug body (in the well) | 107.75 | 0.0 |
| boost input pins + leads | riser R | 108.70 | 0.0 |
| Starlink DC lead + glands | USB WiFi adapter (optional) | 108.76 | 0.0 |
| Starlink DC lead + glands | Pi SSD (under the NVMe Base) | 109.09 | 0.0 |
| BME688 breakout | powerpole_a_R | 109.10 | 0.0 |
| powerpole_a_R | BME688 sensor | 109.10 | 0.0 |
| brick_R | boost RSDW60F-24 | 109.10 | 0.0 |
| brick_R | boost thermal pad | 109.10 | 0.0 |
| brick_R | boost 12 to 24 V | 109.10 | 0.0 |
| brick_R | boost input pins + leads | 109.10 | 0.0 |
| brick_R | boost output pins + leads | 109.10 | 0.0 |
| powerpole_a_R | Starlink DC lead + glands | 109.67 | 0.0 |
| powerpole_a_L | Starlink DC lead + glands | 109.67 | 0.0 |
| relay (Starlink on/off) | Starlink DC cable bend (into A) | 110.62 | 0.0 |
| powerpole_a_R | riser L | 110.92 | 0.0 |
| powerpole_a_R | USB WiFi adapter (optional) | 111.47 | 0.0 |
| powerpole_b_R | USB WiFi adapter (optional) | 111.47 | 0.0 |
| powerpole_a_R | friction_hinge_L | 111.64 | 0.0 |
| powerpole_a_L | friction_hinge_R | 111.64 | 0.0 |
| powerpole_b_R | riser L | 112.52 | 0.0 |
| BME688 breakout | riser L | 112.53 | 0.0 |
| BME688 sensor | riser L | 112.53 | 0.0 |
| Starlink DC cable bend (into A) | Pi SSD (under the NVMe Base) | 112.80 | 0.0 |
| port: sensor vent M12 (inside) | powerpole_a_R | 112.81 | 0.0 |
| port: AudioMoth USB-C 12 mm | friction_hinge_R | 112.93 | 0.0 |
| port: power switch 12 mm IP67 LED | friction_hinge_R | 113.02 | 0.0 |
| Pi plug room | brick lead gap L | 113.57 | 0.0 |
| Pi SSD (under the NVMe Base) | sensor chamber (in the cover) | 114.05 | 0.0 |
| port: power switch 12 mm IP67 LED | tip cross lane | 114.53 | 0.0 |
| port: AudioMoth USB-C 12 mm | tip cross lane | 114.53 | 0.0 |
| Starlink DC plug body (in the well) | riser L | 114.55 | 0.0 |
| bus + fuses | port: power switch 12 mm IP67 LED | 114.56 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | boost input pins + leads | 114.60 | 0.0 |
| port: power switch 12 mm IP67 LED | boost input pins + leads | 114.73 | 0.0 |
| powerpole_a_L | riser R | 114.92 | 0.0 |
| port: PV gland M12 | boost input pins + leads | 115.00 | 0.0 |
| Starlink DC cable bend (into A) | riser R | 115.12 | 0.0 |
| port: AudioMoth USB-C 12 mm | brick lead gap L | 115.28 | 0.0 |
| Relay 3 Click | Starlink DC cable bend (into A) | 115.28 | 0.0 |
| Pi plug room | Starlink DC plug body (in the well) | 115.28 | 0.0 |
| USB WiFi adapter (optional) | channel R | 115.40 | 0.0 |
| bus + fuses | port: AudioMoth USB-C 12 mm | 116.37 | 0.0 |
| bus + fuses | powerpole_b_R | 116.42 | 0.0 |
| powerpole_b_L | riser R | 116.46 | 0.0 |
| USB WiFi adapter (optional) | sensor chamber (in the cover) | 116.50 | 0.0 |
| port: power switch 12 mm IP67 LED | friction_hinge_L | 116.82 | 0.0 |
| USB WiFi adapter (optional) | Starlink DC cable bend (into A) | 116.85 | 0.0 |
| friction_hinge_R | USB WiFi adapter (optional) | 117.44 | 0.0 |
| bus + fuses | port: RP-SMA bulkhead (camera WiFi) | 117.50 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | tip cross lane | 117.63 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | friction_hinge_R | 117.95 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | friction_hinge_L | 117.95 | 0.0 |
| port: sensor vent M12 (inside) | riser L | 117.99 | 0.0 |
| Starlink DC plug body (in the well) | tail lane | 118.15 | 0.0 |
| powerpole_b_R | sensor chamber (in the cover) | 118.36 | 0.0 |
| port: breather vent M12 | boost input pins + leads | 118.50 | 0.0 |
| powerpole_a_L | sensor chamber (in the cover) | 118.59 | 0.0 |
| friction_hinge_R | Pi SSD (under the NVMe Base) | 118.65 | 0.0 |
| friction_hinge_L | Pi SSD (under the NVMe Base) | 118.65 | 0.0 |
| port: PV gland M12 | friction_hinge_L | 118.79 | 0.0 |
| brick_L | Pi plug room | 119.00 | 0.0 |
| powerpole_a_R | boost output lane | 119.25 | 0.0 |
| powerpole_a_R | boost input pins + leads | 119.41 | 0.0 |
| powerpole_a_R | powerpole_a_L | 119.80 | 0.0 |
| powerpole_a_R | powerpole_b_L | 119.80 | 0.0 |
| powerpole_a_L | powerpole_b_R | 119.80 | 0.0 |
| powerpole_b_R | powerpole_b_L | 119.80 | 0.0 |
| bus + fuses | port: PV gland M12 | 120.50 | 0.0 |
| port: PV gland M12 | tip cross lane | 120.53 | 0.0 |
| port: AudioMoth USB-C 12 mm | boost input pins + leads | 121.22 | 0.0 |
| port: AudioMoth USB-C 12 mm | friction_hinge_L | 121.90 | 0.0 |
| port: PV gland M12 | friction_hinge_R | 122.41 | 0.0 |
| port: breather vent M12 | friction_hinge_L | 122.57 | 0.0 |
| powerpole_a_R | channel L | 123.19 | 0.0 |
| powerpole_a_L | channel R | 123.19 | 0.0 |
| relay (Starlink on/off) | Starlink DC plug body (in the well) | 123.66 | 0.0 |
| Starlink DC plug body (in the well) | riser R | 124.00 | 0.0 |
| powerpole_b_R | boost output lane | 124.09 | 0.0 |
| powerpole_b_R | friction_hinge_L | 124.15 | 0.0 |
| powerpole_b_L | friction_hinge_R | 124.15 | 0.0 |
| bus + fuses | port: breather vent M12 | 124.50 | 0.0 |
| port: breather vent M12 | tip cross lane | 124.53 | 0.0 |
| Starlink DC plug body (in the well) | Pi SSD (under the NVMe Base) | 124.85 | 0.0 |
| BME688 breakout | powerpole_b_R | 125.79 | 0.0 |
| powerpole_b_R | BME688 sensor | 125.79 | 0.0 |
| powerpole_b_R | Starlink DC lead + glands | 125.99 | 0.0 |
| powerpole_b_L | Starlink DC lead + glands | 125.99 | 0.0 |
| powerpole_b_R | channel L | 126.26 | 0.0 |
| powerpole_b_L | channel R | 126.26 | 0.0 |
| BME688 breakout | powerpole_a_L | 126.51 | 0.0 |
| powerpole_a_L | BME688 sensor | 126.51 | 0.0 |
| BME688 breakout | USB WiFi adapter (optional) | 126.79 | 0.0 |
| BME688 sensor | USB WiFi adapter (optional) | 126.79 | 0.0 |
| BME688 breakout | Pi SSD (under the NVMe Base) | 127.14 | 0.0 |
| BME688 sensor | Pi SSD (under the NVMe Base) | 127.14 | 0.0 |
| powerpole_a_L | Starlink DC cable bend (into A) | 127.22 | 0.0 |
| USB WiFi adapter (optional) | Starlink DC plug body (in the well) | 127.53 | 0.0 |
| brick_R | USB WiFi adapter (optional) | 128.00 | 0.0 |
| Relay 3 Click | Starlink DC plug body (in the well) | 128.26 | 0.0 |
| port: sensor vent M12 (inside) | powerpole_b_R | 129.12 | 0.0 |
| brick_R | riser L | 129.50 | 0.0 |
| port: power switch 12 mm IP67 LED | sensor chamber (in the cover) | 130.50 | 0.0 |
| port: AudioMoth USB-C 12 mm | sensor chamber (in the cover) | 130.50 | 0.0 |
| port: breather vent M12 | friction_hinge_R | 130.87 | 0.0 |
| powerpole_b_R | boost input pins + leads | 131.21 | 0.0 |
| port: sensor vent M12 (inside) | powerpole_a_L | 132.03 | 0.0 |
| port: sensor vent M12 (inside) | Pi SSD (under the NVMe Base) | 133.10 | 0.0 |
| powerpole_b_L | sensor chamber (in the cover) | 133.31 | 0.0 |
| brick_L | riser R | 133.50 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | sensor chamber (in the cover) | 133.50 | 0.0 |
| port: sensor vent M12 (inside) | USB WiFi adapter (optional) | 134.44 | 0.0 |
| port: power switch 12 mm IP67 LED | Starlink DC lead + glands | 134.50 | 0.0 |
| port: AudioMoth USB-C 12 mm | Starlink DC lead + glands | 134.50 | 0.0 |
| brick_R | boost output lane | 135.00 | 0.0 |
| powerpole_a_R | brick lead gap L | 135.66 | 0.0 |
| powerpole_a_R | Starlink DC cable bend (into A) | 135.87 | 0.0 |
| port: PV gland M12 | sensor chamber (in the cover) | 136.85 | 0.0 |
| BME688 breakout | port: power switch 12 mm IP67 LED | 136.92 | 0.0 |
| BME688 breakout | port: AudioMoth USB-C 12 mm | 136.92 | 0.0 |
| port: power switch 12 mm IP67 LED | BME688 sensor | 136.92 | 0.0 |
| port: AudioMoth USB-C 12 mm | BME688 sensor | 136.92 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | Starlink DC lead + glands | 137.52 | 0.0 |
| brick_R | powerpole_a_L | 138.40 | 0.0 |
| brick_R | powerpole_b_L | 138.40 | 0.0 |
| brick_L | powerpole_a_R | 138.40 | 0.0 |
| brick_L | powerpole_b_R | 138.40 | 0.0 |
| port: power switch 12 mm IP67 LED | port: sensor vent M12 (inside) | 138.40 | 0.0 |
| powerpole_a_L | Starlink DC plug body (in the well) | 138.44 | 0.0 |
| port: AudioMoth USB-C 12 mm | port: sensor vent M12 (inside) | 138.53 | 0.0 |
| BME688 breakout | port: RP-SMA bulkhead (camera WiFi) | 140.30 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | BME688 sensor | 140.30 | 0.0 |
| port: PV gland M12 | Starlink DC lead + glands | 140.50 | 0.0 |
| brick_R | channel L | 141.00 | 0.0 |
| brick_L | channel R | 141.00 | 0.0 |
| BME688 breakout | powerpole_b_L | 141.16 | 0.0 |
| powerpole_b_L | BME688 sensor | 141.16 | 0.0 |
| powerpole_b_R | brick lead gap L | 141.28 | 0.0 |
| powerpole_b_L | Starlink DC cable bend (into A) | 142.01 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | port: sensor vent M12 (inside) | 142.87 | 0.0 |
| port: power switch 12 mm IP67 LED | Starlink DC cable bend (into A) | 142.91 | 0.0 |
| port: breather vent M12 | sensor chamber (in the cover) | 143.03 | 0.0 |
| BME688 breakout | port: PV gland M12 | 144.07 | 0.0 |
| port: PV gland M12 | BME688 sensor | 144.07 | 0.0 |
| port: breather vent M12 | Starlink DC lead + glands | 144.50 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | Starlink DC cable bend (into A) | 145.35 | 0.0 |
| port: AudioMoth USB-C 12 mm | Starlink DC cable bend (into A) | 145.79 | 0.0 |
| powerpole_a_R | Starlink DC plug body (in the well) | 146.02 | 0.0 |
| port: sensor vent M12 (inside) | powerpole_b_L | 146.32 | 0.0 |
| port: PV gland M12 | port: sensor vent M12 (inside) | 147.31 | 0.0 |
| port: PV gland M12 | Starlink DC cable bend (into A) | 147.54 | 0.0 |
| brick_R | brick lead gap L | 149.15 | 0.0 |
| powerpole_b_R | Starlink DC cable bend (into A) | 149.81 | 0.0 |
| BME688 breakout | port: breather vent M12 | 150.79 | 0.0 |
| port: breather vent M12 | BME688 sensor | 150.79 | 0.0 |
| port: breather vent M12 | Starlink DC cable bend (into A) | 152.31 | 0.0 |
| powerpole_b_L | Starlink DC plug body (in the well) | 153.50 | 0.0 |
| port: breather vent M12 | port: sensor vent M12 (inside) | 155.05 | 0.0 |
| port: power switch 12 mm IP67 LED | Starlink DC plug body (in the well) | 155.37 | 0.0 |
| brick_R | brick_L | 157.00 | 0.0 |
| port: AudioMoth USB-C 12 mm | Starlink DC plug body (in the well) | 157.79 | 0.0 |
| port: RP-SMA bulkhead (camera WiFi) | Starlink DC plug body (in the well) | 158.13 | 0.0 |
| powerpole_b_R | Starlink DC plug body (in the well) | 160.37 | 0.0 |
| port: PV gland M12 | Starlink DC plug body (in the well) | 160.37 | 0.0 |
| port: breather vent M12 | Starlink DC plug body (in the well) | 164.84 | 0.0 |
