# Field service (started 4 Dec 2026; the full non-engineer guide is a Phase 7 deliverable, mega prompt 16.6)

## Disconnecting the solar panels (D-066)
Never plug or unplug the solar cable (the MC4 plugs or the board plug J201) while the panels are in light: a DC spark damages the contacts.
1. Switch the **PV isolator** on the side of the box to **OFF**. Wait 10 seconds.
2. Now unplug what you need to.
3. To reconnect: plug everything in first, then switch the PV isolator **ON**.
4. If there is no isolator: only unplug at dusk or night, or with both panels completely covered.

When the station shows **'PV input fault: switch the PV isolator OFF'**: do step 1 at once and leave it OFF. Something on the solar input has
failed; the board must be checked or swapped before the isolator goes back ON.

## Harness tags (D-089k, 10 Dec 2026)
The A1 / A2 pack and NTC plugs, and the two dock plugs, fit each other's sockets. Plug like to like by the tag and colour band (A1 blue, A2 yellow, DOCK R green, DOCK L white), matching the silk beside each header. Never plug an untagged harness. A dock must never be enabled without its wing seated: an enabled empty dock has live contacts (D-089g).
