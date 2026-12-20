# Current state of the v2 kit (read 13 Dec 2026, before any change)

Source read: `scripts/kit.py` (1286 lines), `scripts/wing_mount.py`, `scripts/kit_refs.py`, `scripts/board_layout.py`, `state/kitV_checks.json` (95 checks, 6 Dec), `state/CRITIC_REPORT.md`, `MANUFACTURING.md`, `state/DECISIONS.md` (D19 to D23), and the board: `~/dome-a-pcb/state/placement/layout_V19_D89.75.json`, `out/cad_V19/board_model_V19.json`, and the routed KiCad file `kicad/dome-a-core/dome-a-core.kicad_pcb` (12 Dec, DRC 0).
Build command: `.venv/bin/python v2/scripts/kit.py --V --layout=~/dome-a-pcb/state/placement/layout_V19_D89.75.json`. A clean rebuild on 13 Dec, before any change: 95 of 95 checks pass in 5 min 42 s (`state/baseline_r0/`).

## 1. Parts

| Part | Qty | Size (mm) | Made | Material (current doc) |
| --- | --- | --- | --- | --- |
| A base (tub, dish rails, nose blocks, ports, 4 shoulder-screw pads) | 1 | 242.6 x 233.4 x 49.8 | print, dish side down | ASA (PETG fit test) |
| A lid | 1 | 231.3 x 231.6 x 2.0 | laser-cut 5052, black anodised | aluminium |
| A gasket | 1 (3 pieces: rim + 2 post washers) | 0.6 squeezed | die cut | silicone sponge |
| Latch plate (v41 adapter trimmed to A) | 1 | 227 x 160 x 4.2 | print | ASA / PA12 |
| Wing base | 2 (L/R mirror) | 83.8 x 154 x 70.3 | print, dish side down | ASA |
| Wing lid | 2 | 73.3 x 147.6 x 1.6 | print | ASA |
| Kickstand | 1 | 230.4 x 205.5 x 10 | print | ASA |
| Side cover (A used alone) | 2 | 23.7 x 154 x 59.5 | print | ASA |
| Wing catch slider | 4 | 11.6 x 21.9 x 3.4 | print | ASA |
| Catch clip | 4 | 9.4 x 21.5 x 2.0 | print | ASA |
| Dock pod | 2 | 43.6 x 25 x 12.6 | print | ASA |
| Desiccant clips | 2 | small | print, bonded to lid | ASA |
| Hinge spacers | 2 | 37.8 x 20 x 5 | cut aluminium | 6061 |
| Lid heat blocks | 4 | from the board file | machined 6061, bonded | aluminium |

Printed parts: 21 pieces in 12 designs. Bought assemblies inside: 2 x LF-H pack (A), 2 x product 266 (wings), Pi 5 + NVMe Base Duo + Witty-free stack, the board, 2 x Mill-Max Maxnetic 6-pin pairs.

## 2. How the parts join now

- **Lid to base:** flat 2.0 mm aluminium sheet on a 0.6 mm sponge gasket on the wall top. Bottom edge tilts in under a 45 degree printed lip (root 1.9, land 2.3). Six M3 countersunk screws into M3 x 5.7 inserts in wall bosses on 45 degree gussets (boss 9 x 8.4, 6.6 deep). Four M4 hinge screws through the hinge leaves, 5 mm spacers and the lid into M4 inserts in two 11 mm boss blocks on the top wall. **Nothing locates the lid in x before the screws go in**: the screws align it (counter to the brief).
- **Latch plate to base:** 4 x M3 countersunk from the dish side into inserts in floor pads.
- **Board:** 8 posts, S14 to S19 printed (r 3.5, M3 x 5.7 insert, 4.0 x 6.2 hole, wall 1.5), S20 / S13 brass 5 AF x 18 standoffs in printed hex sleeves; 6 rests (r 2.0) under the plug headers. 8 x M3 x 6.
- **Pi stack:** 4 printed posts r 3.4 with M2.5 x 4 inserts (wall 1.8).
- **Packs in A:** drop into a 1.6 mm floor pocket, 0.3 mm round the TEDx worst case; held down by four soft foam pads under the lid.
- **Kickstand:** 2 x Southco E6-10-224R-50; fixed leaves on 5 mm spacers through the lid into A (M4 into inserts); moving leaves into the plate with 4 mm thread-forming screws (3.4 pilots).
- **Dock pod to A:** 2 x M3 x 6 thread-forming screws from inside A into pilots in the pod's flange, RTV bead.

## 3. How a B pack (wing) attaches now (D23, 6 Dec)

- **Interlock:** two stainless shoulder screws per side (ISO 7379 class, shoulder 5 x 6, M4 thread, head 8 x 3.5; ASSUMED) in M4 x 6.4 inserts in printed pads (12 x 12, 5.5 proud) on A's side wall, at y -182 and -64 (118 apart), depth 30. The wing has two keyholes: put on 11.8 mm low, slide up 11.8 mm. Slot ends = the stop; heads behind 5.5 mm keyhole walls hold it on; slots hold depth. Load path: steel shank in bearing on printed slot walls.
- **Lock:** a printed spring catch (slider + stainless spring OD 3.8 x 22, ASSUMED + printed clip + one M2.5 x 6 thread-forming screw) in the wing's bottom end clicks over the lower screw head. Tab under the wing releases it. **No screw holds the wing on** (Adi chose that on 6 Dec), and the brief now asks for screws into brass inserts.
- **Magnets:** only the two inside the Maxnetic connector (its own; about 4.5 N pull, catalogue). No separate magnets.
- **Connector:** Maxnetic spring half potted rigidly in epoxy in the dock pod, facing down (-y); target bedded in RTV in the wing, facing up. Faces meet along the slide; target rim 0.2 mm short of the spring half at home, so the connector carries no load. **No float**: misalignment is taken only by the slot play (keyhole slot 5.4 on a 5.0 shank, +/- 0.2 in depth).
- **Wing contents:** product 266 on edge (140 x 56 x 65, 816 g), Littelfuse 0251010.MXL on its + lead, a taped 10 k NTC; lid on an MS-polymer bead plus 2 x M3 x 8 into inserts.
- Side covers for A alone use the same keyholes and catch.

## 4. Fastener and insert list (as modelled)

| Item | Qty | Where |
| --- | --- | --- |
| M3 countersunk ISO 10642 | 6 + 4 | lid; latch plate |
| M3 x 6 pan / button | 8 | board |
| M3 x 8 | 4 | wing lids |
| M3 x 6 thread-forming | 4 | dock pods |
| M2.5 x 6 thread-forming | 4 | catch clips |
| M2.5 (Pi) | 4 | Pi stack |
| M4 button | 4 | hinge fixed leaves |
| 4 mm thread-forming for plastic | 4 | hinge moving leaves |
| Shoulder screw M4 / 5 x 6 | 4 | wing mount |
| Brass standoff M3 5 AF x 18 | 2 | S20, S13 |
| M3 x 5.7 inserts | 6 lid + 6 board posts + 2 floor pedestals + 4 latch-plate + 4 wing lids = 22 | |
| M4 inserts | 4 hinge + 4 shoulder pads = 8 | |
| M2.5 x 4 inserts | 4 | Pi |
| Springs | 4 | catches |

**Nine screw types in three sizes, three insert types, four springs.** Screws in the wing lids, A's lid and the hinges are on the back (tree-side) face.

## 5. PCB interface (checked 13 Dec against the routed KiCad board)

The CAD is built to board V19 (5 Dec). The routed board of 12 Dec (`dome-a-core.kicad_pcb`, 460 footprints) was compared with it (KiCad x = 210 - Xb, y = 110 - Yb):
- Outline: Edge.Cuts 206.0 x 149.75, the same as outline V10 (Xb -16..190, Yb -60..89.75). Unchanged (board D-098..D-102 all say "outline unchanged").
- Mounting holes H13..H20: all 8 within 0.000 mm of S13..S20. MountingHole_M3_3.4_Pad6.0_KO7.0, so a post top may be at most 7.0 across.
- Connectors: all 14 (J101, J102, J201, J301, J321, J401, J402, J431, J432, J1001, J1201, J1401, J1402, J1701) at the V19 pin-1 positions (the GH headers' origins sit 0.6 mm from pin 1 as drawn, no move).
- Tallest parts: fuse holders F301 / F321 / F401 / F431 at 16.30 mm or more since board D-107 (19 Dec: XFCN XF-508P-B-B with a MINI fuse; 7.5 mm blades + 8.8 mm body, plus the holder's cavity floor, which no drawing gives; was 15.0); lid room over the board top 17.10 mm (0.80 or less to the lid). OPEN: measure one holder + fuse; if the top is over about 16.8 mm, the printed lid needs a relief pocket over the four holders (board RISKS R-035). The printed lid has no heat blocks, so nothing else comes lower. board_model_V19.json updated; kit.py's heights check reads it on the next build.
- New on the routed board, not in the V19 model: D403, D404, D433, D434 (SOD-323), R152, R153 (0603), net ties, fiducials. All under 1.2 mm, none under a lid heat block. No enclosure effect; noted in PCB_ISSUES.md.
- Plug-in access: 18 mm of plug travel for every header (board_audit); every plug mates after the board is screwed down; 14 plug rooms clear.

## 6. Weak spots I see (before any change)

1. **Wing lock is fiddly and has no screw.** 4 small printed parts and an assumed spring per wing; the slider's printed nose takes every knock that tries to slide the wing down. The brief's locked rule is magnets + screws into inserts.
2. **No float at the dock.** The spring half is potted rigid in epoxy; a 0.3 mm misalignment loads the pins sideways.
3. **Lid does not locate itself** in x before the screws go in; there is no step at the top or side seams, only the bottom lip. The lid's cut edge is exposed all round.
4. **Shell corners not uniform:** outer vertical corners R 1.5 with inner R 1.5, so the corner wall is about 3.7 next to 2.6 walls; A uses R 1.5 outside while the wings use R 3.5 (inconsistent radii).
5. **Sharp wall-to-floor inside corners** everywhere in A and the wings (no fillet or chamfer).
6. **Board post walls 1.5 mm** round a 4.0 insert hole (insert makers ask for about 2x the insert OD for the boss, about 9 mm); the posts are 30 mm tall free columns with no rib.
7. **Fastener sprawl:** nine screw types (section 4).
8. **Single source of truth:** `layout/layout.json` is stale (the old rounded box); kit.py's numbers live in the script and the board's come from the PCB session's JSON. Not the brief's "layout JSON drives everything".
9. **Visible screws on the back:** 6 lid screws, 4 hinge screws, 2 per wing lid (all flush or low heads; the kickstand covers most of the lid).
10. **Port layout:** MC4 pair on the right wall; USB-C, vent and button on the left wall. Grouped per side, flush, already fine.
