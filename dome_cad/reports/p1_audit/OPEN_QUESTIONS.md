# Dome P1: open questions for Adi

Only you can answer these. Nothing in the CAD assumes an answer. Where the audit had to pick something to work with, it says so.

## Needed this week (they set the schedule)

1. **Has the BatterySpace order gone in?** Product 266 ships in 5 to 10 business days. Ordered on 4 Nov, it could arrive anywhere from 11 to 18 Nov. Three bricks are needed (A + 2 packs), and a fourth is a sensible spare. Pick the wire option too: CU-J394 (12 in, 14 AWG open ends) suits P1.
2. **When will the PCB be fabricated and assembled, and by whom?** The board is still in routing (checkpoint 4). JLCPCB-style 4-layer assembly plus DHL takes about 10 to 14 days. To have boards by about 18 Nov, the order has to go in by about 6 Nov. If that can't happen, do you want a backup demo power path built from bought modules? The audit lists one (HANDOFF.md, "If the PCB is late").
3. **Do you already have the Starlink Mini that goes on stage**, and what year is it? The 2024 and 2025 kickstand slots may differ. The adapter has never been tried on a real dish.
4. **Which printer, which material, and who prints?** The audit assumed a 256 x 256 x 256 mm bed (Bambu X1C / P1S class) and ASA. The largest part is the A shell, which needs 151 x 191 x 84 mm on the bed, so any printer with a bed of at least 200 x 200 mm works. ASA needs an enclosed printer. Without one, use PETG for the demo: the parts fit unchanged, but PETG must not sit in the sun.

## Needed before assembly

5. **Battery NTC.** The PCB's charger reads a thermistor on J302, and product 266 has no NTC lead. The PCB audit confirmed the charger will not charge without one. It needs a 10 k NTC with B 3380 (B 3435 is OK). OK to tape one to A's brick on a JST GH 2-pin lead?
6. **Pi load during the demo.** What will the Pi run on stage: just recording and streaming, or something heavy? It decides whether the passive heatsink is enough in a closed box (see AUDIT_REPORT, Thermal).
7. **Starlink on during the talk?** The Mini draws 25 to 40 W. With all three bricks, 253 Wh runs it for about 5 hours, which is plenty. It also adds about 1 to 2 W of converter heat inside A.
8. **How will you show charging indoors?** The recommendation is a current-limited bench supply set to 30 to 36 V and 2 to 3 A into the PV input. That is the PCB session's advice. Is there a supply, and an MC4-to-banana lead? A USB-C PD trigger is not recommended (see AUDIT_REPORT).
9. **The SPARROW solar panel model** (W, Voc, Vmp, Isc). Neither project has it on file.

15. **Load turn-on voltage.** The board switches the Pi and Starlink on only above about 13.37 V (worst case 13.95 V), so resting batteries alone may leave them off. The PCB team asks whether to lower it to about 13.05 V (one resistor change). The demo works either way if the bench supply is on first.

## Decisions you may want to revisit (the audit did not change them)

10. ~~Pack fuses sealed in~~: fixed in rev 6 (screwed lids). For the field version, do you want a gasket under the lid?
11. **Pack walls are 1.6 mm.** That is 4 print lines and passes the 1.2 mm print rule, but it is under the brief's 2 mm structural rule. Going to 2.0 widens the pack by 0.8 mm. Keep 1.6 for TEDx? (Proposed, not done.)
12. **Packs are mirror images (L and R).** One shared part is not possible: the dovetail lip and the Powerpole block are on the inboard side, so a single part would need a rail on both faces and a block at both corners. Accept two prints?
13. **Live Powerpole sockets in A.** With a pack off, A's corner sockets are live (fused at 10 A). The contacts are recessed inside the housings, 26 mm into the pocket. For carrying and flying, pull the two 10 A fuses from A's B-bus block, or fit printed pocket plugs. Which do you prefer?
14. **Kickstand.** The back panel holds any angle from 20 to 40 degrees (with cables plugged in the limit is about 43 degrees, because the rear ports face the table) on two Southco E6-10-220-50 hinges (about $15 to $25 each). OK to order them now? The audit recommends 35 degrees on stage. A flush, recessed panel is possible for the field version.
