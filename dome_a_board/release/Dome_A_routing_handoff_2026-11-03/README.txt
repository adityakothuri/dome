Dome A board: routing hand-off (2026-11-03)
==========================================

Start with ROUTING_GUIDE.pdf. It says what is finished, what to route, and the rules.

kicad/                 KiCad 10 project. Open kicad/dome_a.kicad_pro.
                       Placed, NOT routed. Net classes and DRC rules are already loaded
                       (Board Setup > Net Classes, and dome_a.kicad_dru for custom rules).
lib/                   Project symbols, footprints and 3D models (the project's lib tables point here).
ROUTING_GUIDE.pdf      The routing instructions, plus the generated net-class and power-pad tables.
dome_a_schematic.pdf   Full schematic.
netlist.net            KiCad netlist (for cross-checking).
bom_draft.csv          Draft BOM with LCSC numbers.
placement.png          Placement map with part outlines and references.
reference/             Placement notes per block, heat plan, calculations, logic review.

Rules in one line: do not move parts (send us a list instead), keep In1 a solid GND plane,
follow the Kelvin rules in section 6, and finish with
   kicad-cli pcb drc --schematic-parity --severity-all --refill-zones kicad/dome_a.kicad_pcb
giving 0 errors and 0 unconnected items. Expected warning: "DRU canary" on H1 (it proves the
custom rules loaded). The board as sent also shows about 420 silkscreen warnings and 2 on J502's
peg holes: please clean those up (guide section 9). They are not faults.

Send back (guide section 11): the .kicad_pcb with copper, polarity labels and clean silk; Gerbers,
drill files and CPL for JLCPCB; a list of any part you had to move; an IPC-2152 width check.
Target turnaround: 4 working days or less.

This package is for the main board only. Our BOM is bom_draft.csv (regenerated from the schematic).
