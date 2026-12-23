## 9. Open questions for the owner

These were not asked during the run; the audit took the conservative choice for each (see `audit/DECISIONS_LOG.md`). Only Adi can settle them:

1. **PV-001.** Fix in copper (P-01 option A: a disconnect on PV- at J201.1), or accept R-021 in writing with "no isolator, no clearing device, branches a, b and c"?
2. **BAT-001.** Can the dock pin map become palindromic (+ - NTC NTC - +) in the carrier? Is the map in `dock_carrier.json` final? It is marked "proposal" and is not committed.
3. **Has the 12 Dec fab pack been ordered?** Nothing in the repo says so. If it has, every copper item in PATCHES becomes rev B, and the no-copper items still apply.
4. **Harness terminals (MECH-001).** HCS-terminated leads, or the bought 215341 standard leads? The BOM and HARNESS.md disagree.
5. **Dish earthing (PV-001 branch c).** Will the Starlink mount or mast be earthed, and is the dish DC minus bonded to it?
6. **Facts this audit's prompt gave that the repo contradicts.** The repo was used in each case (A-03):
   - F1: pack A is 2 x LF-H 57.6 Wh, not CU-K157 84 Wh.
   - F2: the wings are BatterySpace 266, not PR-CU-R567 or 57.6 Wh B packs.
   - F3: there is no Witty Pi.
   - F5: the Starlink runs direct, with no boost.
   - F6: there are no relays.
   - F7: there is no env-sensor port.
   - F12: 6 layers, not 4. L1 justifies them: 96 unmergeable overlaps on 4 layers.
   If any prompt fact is the newer intent, the design is out of date.
7. **Missing data that only the owner can get:**
   - the panel datasheet (Voc, Isc) and coldest site temperature;
   - the LF-H pack datasheet (PCM over-current and under-voltage levels);
   - the Starlink Mini lead and plug.
