# Schematic best practices from published checklists (digest, 8 Dec 2026)

Added on top of `state/SCHEMATIC_GUIDE.md` (the guide and mega prompt 18 still win on any conflict). These are rules from public review checklists that the guide does not state, or states only loosely. Authors draw to them; critics check them. Each rule names its source.

Sources read:
- [S1] azonenberg, PCB schematic checklist: https://github.com/azonenberg/pcb-checklist/blob/master/schematic-checklist.md
- [S2] Altium, Schematic design review checklist: https://resources.altium.com/p/schematic-review-checklist
- [S3] KiCad forum on PWR_FLAG placement and label scope: https://forum.kicad.info/t/power-pins/49244, https://forum.kicad.info/t/hierarchical-or-flat-schematic-design-what-is-best-for-me-how-to-deal-with-multi-page-schematics/16477/
- [S4] Practice notes on flow and labels: https://www.lcsc.com/blog/?p=4167, https://www.flux.ai/p/blog/pcb-schematic-best-practices, https://applied-ee.github.io/ee-notebook/docs/design-development/schematic-design/translating-blocks-into-schematics
- [S5] Junction convention (IEEE 315 / ANSI Y32.2 as cited): https://www.allaboutcircuits.com/textbook/reference/chpt-9/wires-and-connections/

## A. Drawing
1. Where the flow cannot run left to right (a feedback path, a sense pair coming back to the IC), make it a deliberate choice: use a net label rather than a long wire running back, and say so in a note. [S4]
2. Every T-junction has a dot. A crossing without a dot never connects. No 4-way junctions: split them into two T's. [S5]
3. Every global label shows where else the net goes (KiCad's inter-sheet reference, or a short "to sheet NN" text beside the label). A reader following a net across pages must not have to search. [S2 item 7, S3]
4. The root page shows the connections between sheets and works as a table of contents (page number, sheet title). [S2]
5. Twin blocks (packs A1 / A2, docks R / L) are drawn identically, with the same relative positions, so a difference stands out. Any intended difference gets a note. [S2, multi-channel]
6. Connectors: draw the pin order as the physical part has it, name the mating side, and give the pin-1 marker and the harness map (what the other end carries). Check that a cable is straight-through, not mirrored. [S1]
7. Polarised parts (diodes, TVS, FETs, polymer caps) show their polarity on the glyph and in the pin names. [S1]
8. PWR_FLAG only where power really enters the net (connector, source), one per net. Two flags on one net claim two sources. [S3]

## B. On the sheet (documentation)
9. Every part carries MPN and LCSC. One part number per value and size across the design; where two values can merge, say why they don't. [S2]
10. Passives show the ratings that matter: voltage for capacitors, power for resistors over 0.1 W, voltage for resistors on high-voltage nets (0603 and smaller are often only 50 to 75 V), and tolerance where it sets a threshold. [S1, S2]
11. For every high-power IC or discrete (charger FETs, inductor, buck, Starlink switch, shunts), put its power-loss estimate and temperature rise on the sheet, with the calc file. [S1]
12. Every divider shows its result and the equation with numbers on the sheet (Vout, threshold, hysteresis). The reviewer recomputes it from the drawn values. [S2]
13. Every exposed or thermal pad is drawn and labelled with its net. It is not always GND. [S1]
14. Test points on every rail and on every signal needed at bring-up, each with a label saying what it reads and its expected value. Put a ground test point near the analog test points. [S1, S2]
15. Every ERC warning is read and either fixed or explained. A warning that nobody looked at is an error. [S1, S2]
16. Mark DNP parts on the drawing and give the reason in a note. [guide 3.4, S2]

## C. Electrical review items the critic checks per sheet
17. Every gate, enable and reset input has a defined state at power-up from an external pull-up or pull-down. Each pulled line is pulled in exactly one place. [S2, UWARG template]
18. Every comparator and op-amp output that is open drain has its pull-up. Unused sections are tied off. [S1, S2]
19. A FET exposed to inductive or line transients has a clamp, and its gate is protected (gate-source clamp or resistor). [S2]
20. Ceramic capacitors are judged at their DC-bias derated value, not their nominal value. [S1]
21. Every power output that leaves the board is current-limited. Every line that leaves the enclosure has ESD protection. [S1, S2]
22. Current-sense resistors sit outside the switching loop, after the output capacitors, with Kelvin taps drawn to the IC. [S1]
23. Every connector I/O pin has a defined state when the cable is unplugged. [S2]
24. Logic levels: no input driven above its maximum rating, for example a 3.3 V pin from a 5 V or battery net. [S1, S2]

Scope note: items in [S1] / [S2] about FPGAs, high-speed links, crystals and JTAG do not apply to this board (no MCU; the Pi is off board) and are left out.
