# VAL-SEC-T2-2X2+0-48DC-FM, item 1567353 (Phoenix Contact) : external DC surge arrester at the PV cable entry (candidate, not chosen)

Source: `refs/datasheets/phoenix_val_sec_t2_2x2_48dc.pdf`, Phoenix Contact online-catalogue data sheet for 1567353, generated Mar 19, 2025, 9 pages (PDF creator "Phoenix Contact GmbH & Co. KG"). Downloaded 4 Dec 2026 from the Digi-Key mirror https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7174/phoenixcontact1567353en.pdf because phoenixcontact.com refuses automated fetches (Access Denied). The document itself states it is generated from the online catalogue and that the complete data is in the user documentation (p.1). No text dump made.
Every fact below carries its page as (p.N). Nothing here is from memory. [calc] marks my arithmetic.

## 1. Package and ordering
- "Pluggable surge protective device, in accordance with Type 2/Class II, **for DC power sources with linear operating characteristics**, with remote indication contact" (p.1).
- DIN rail module, two-section, divisible; 2 positions (p.2). Width 49.2 mm, height 97.9 mm, depth 74.5 mm, 4 divisions (p.2).
- Item 1567353, packing unit 1 pc, origin DE (p.1).

## 2. Terminals
| Terminal | Datasheet | Planned connection |
|---|---|---|
| DC+ | circuit diagram (p.6) | PV+ at the cable entry |
| DC- | same | PV- at the cable entry |
| PE | same | box earth / earth electrode |
| 11 / 12 / 14 (FM) | remote fault changeover contact, 5 to 250 V AC, 125 V DC 200 mA, 1 A DC at 30 V DC (p.2) | optional |
Screw M5, 4.5 Nm, 2.5 to 16 mm2 flexible, 2.5 to 25 mm2 rigid, AWG 12 to 4 (p.2).

## 3. Ratings
| Parameter | Value |
|---|---|
| IEC test classification / EN type | II / T2 (p.2) |
| Nominal voltage UN | 48 V DC ... 60 V DC (p.2, p.3) |
| Max. continuous voltage UC | **75 V DC** (p.3) |
| Ucpv (separately named) | NOT IN DATASHEET |
| Mode of protection | **(DC+)-(DC-), (DC+)-PE, (DC-)-PE** (p.3) |
| Rated load current IL | 40 A (6 mm2 fork lug), 63 A (twin ferrule 2 x 10 mm2) (p.3) |
| Residual current IPE | <= 50 uA DC (p.3) |
| Nominal discharge current In (8/20 us) | **20 kA** (p.3) |
| Maximum discharge current Imax (8/20 us) | **65 kA** (p.3) |
| Impulse discharge current 10/350 us, peak Iimp | 5 kA; charge 2 As; specific energy 4 kJ/ohm (p.3, p.4) |
| Total discharge current Itotal | 100 kA (8/20), 10 kA (10/350) (p.4) |
| Short-circuit current rating ISCCR | 0.2 kA DC without backup fuse; 6 kA DC with 20 A gG/B backup fuse (p.4) |
| **Voltage protection level Up (DC+)-(DC-)** | **<= 0.9 kV** (p.4) |
| **Voltage protection level Up (DC+/DC-)-PE** | **<= 0.5 kV** (p.4) |
| Response time tA | **<= 25 ns** (p.4) |
| UL VPR (DC+)-(DC-) / (DC+)-G / (DC-)-G | 600 V / 400 V / 400 V; UL In 20 kA; UL SPD Type 1; nominal 60 V DC (p.4) |
| Max. backup fuse | 20 A DC gG/B (at ISCCR > 200 A) (p.4) |

## 4. Operating conditions
Ambient -40 to 80 C operation and storage; altitude <= 6000 m; humidity 5 to 95 %; **IP20** (p.4). Overvoltage category III, pollution degree 2 (p.2).

## 5. Values for the coordination calc
Up line to line <= 0.9 kV, line to PE <= 0.5 kV (p.4). Residual voltage at 1 kA / 5 kA, V-I curve: NOT IN DATASHEET. Leakage <= 50 uA at UC (p.3).

## 6-8. Not applicable.

## 9. Installation guidance
Standards listed: IEC 61643-11 (2011), EN 61643-11 (2012), IEC 61643-41 Ed.1 CDV, **IEC 61643-31 (2018)**, EN 61643-31 (2019) (p.5). Lead length and PE conductor size: NOT IN DATASHEET. Mounting: DIN rail (p.5). Fault indication: optical plus remote contact (p.2). cULus Listed, E330181 (p.7).

## 11. CONCERNS for Dome A
1. **"For DC power sources with linear operating characteristics" (p.1):** a PV string is not a linear source. The sheet also lists IEC 61643-31 (the PV standard, p.5); the two statements need Phoenix to confirm PV use on a floating string.
2. Line-to-line Up <= 0.9 kV (p.4) is about 10.6 x the 85 V charger abs max [calc].
3. IP20 (p.4): needs an enclosure.
4. UC 75 V (p.3) is 1.44 x the 52 V cold Voc [calc], above the 59.1 V hot-plug ring.
5. Only a catalogue-generated sheet was obtainable; Phoenix's "user documentation" (p.1) was not.

## 12. NOT IN DATASHEET
Ucpv as a named figure; residual voltage at 1 kA / 5 kA; V-I curve; lead length guidance; PE conductor size; floating-PV statement; price and stock (not checked).
