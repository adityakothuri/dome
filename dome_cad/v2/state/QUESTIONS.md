# Questions and contradictions for Adi (enclosure v2)

Opened 28 Nov 2026. Each item says what I am assuming until you answer.

## Contradictions between the prompt and the repo / the dish

| # | Prompt says | Repo / measurement says | What I am doing |
|---|---|---|---|
| C1 | A box about 200 x 145 x 37 with a 5,800 mm2 board | The PCB session now asks for a 70 x 100 rectangle (6,500 to 7,500 mm2). Battery 139 x 112 + Pi 62 x 92 + board 70 x 100 do not fit in 200 x 145 | Floorplans use the real boxes; see `floorplans.md` |
| C2 | A is a box hanging over the bottom half of the dish back, 37 mm thick | The dish back is a pyramid with the recess cut in it. Beside the recess it stands 13 to 21 mm proud. A 30 mm battery and a 31 mm Pi stack both need the recess floor (or free air below the dish) to stay inside 37 mm, and the recess only holds one of them | **Gate 1 decision 1**: thin and hanging below the dish, or on the dish and thicker |
| C3 | Starlink Mini 298.5 x 259 | The STEP is 260 across (x, where the B packs go) by 299 along the slide direction (y) | Using the STEP. B packs on A's sides add to the 260 direction |
| C4 | Ports: only the Starlink power cable goes up into the recess | CLAUDE.md, 19 Nov: the Pi hosts the camera traps' hotspot, so Ethernet from the Pi to the Mini is back | Reserving an RJ45 patch cable from the Pi to the dish next to the DC cable. Confirm |
| C5 | Pi stack about 28 mm | You have the Pimoroni NVMe Base **Duo** with 12 mm standoffs (CLAUDE.md 18 Nov, not measured): 1.6 + 12 + 1.6 + 16 (USB stack) = 31.2 mm. The single NVMe Base (7 mm standoffs) would be 26.2 | Using 31.2 (assumed). Lever 2 = buy the single Base |
| C6 | New work on branch `enclosure-v2-box-magnetic` | Done. The branch was cut from `p1-rev10` with all the uncommitted TEDx work still in the tree; I only commit files under `dome_cad/v2/` | |
| C7 | PCB project at `dome/dome-a-pcb` | It is at `~/dome-a-pcb` (own repo). `dome/dome_a_board` is the old Rev B board | Working with the session there |
| C8 | Baseline: run the current build once | The TEDx STEP / STL files on disk are the as-printed ones, put back after later builds. An in-place build would overwrite them | Baseline is run in a scratch copy only (see `REPO_MAP.md`) |

## Numbers I need from you (prompt section 2.4). Until then they are `assumed`

1. Pi stack height at its tallest point, as you will ship it (which NVMe Base, which standoffs, no active cooler).
2. One B pack: L x W x T, and where the leads come out (face, distance from the corner).
3. CU-K157: L x W x T, mass (brief says 880 g, vendor 751 g), and where its three lead pairs come out.
4. Do you already own the CU-K157 and the B packs, or are they still to order?
5. The solar panels' real datasheet (the PCB session needs Voc / Vmp; I need the cable diameter for the MC4 bend radius).

## Added 28 Nov, from the PCB session's reply to the Gate 1 package

6. **Dock carrier board (new scope, needs your approval).** A small board (about 45 x 15) per dock carrying the PCB-tail Maxnetic half and a Mini-Fit Jr 2-circuit right-angle header, so nobody solders wire into cups and each dock harness is a plain 2-wire jumper. 4 pieces (2 in A, 2 in the B packs). The PCB session can put it on its 8 Dec order if it has my outline, holes, the Maxnetic footprint and the height behind the wall by 3 Dec.
7. **Who solders the Maxnetic onto the carrier?** It is a through-hole Mill-Max part that JLCPCB does not stock. Either JLCPCB sources it (lead-time risk for 8 Dec) or the bare carriers and the Mill-Max parts go to whoever builds the harnesses. One row of joints per board either way.
8. **Maxnetic is rated -55 to +80 C**; the PCB project's rule is +85 C for every part. The dock wall will not reach 80 C, but it needs a written exception from you.
9. **Fuse in B.** The prompt (4.1) asks for a fuse on B's positive lead. The PCB session would leave it off the carrier because the pack has its own 7.3 A polyswitch and BMS. I keep the prompt's inline sealed fuse (Littelfuse FHM, 7.5 A) inside B unless you say otherwise.

## Added 29 Nov

10. **Mill-Max drawings.** The data sheets on file give pitch, heights and the 1.22 mm tail hole, but no overall length and no board hole pattern (the 38 mm body length is my sum from a chain dimension). The STEP models and footprints sit behind a Mill-Max login. Please download the STEP for 878-22-006-10-011101 and 879-20-006-10-011000 (mill-max.com, free account) into `v2/refs/connectors/millmax_maxnetic/`, or order one pair so it can be measured. The dock wall is drawn from the 38 x 8 figure until then.
11. **Soldering on the dock carrier.** Only 4.1 mm exists behind A's wall, and no latching 7 A header is that low, so the carrier's two wires would be soldered to pads (by the board house or whoever builds the harness). The PCB prompt bans soldered pigtails. Options: allow it here; or give each dock about 12 mm behind the wall (A grows to about 243 wide, kit about 500) for a real header.
12. **CU-K157 leads.** The vendor page says open-ended 18 AWG leads, 203 mm. The PCB prompt fuses the battery at 15 A, which 18 AWG does not carry by its rules, and the pack is rated 7 A. The PCB session will propose a fuse value; a connector has to be crimped onto the pack's leads either way.
