# Gate 1 summary: Dome A box + magnetic B packs

28 Nov 2026. Everything here is block-level CAD and datasheet numbers. Nothing is printed or measured, and no shell has been modelled yet. I stop here until you answer the six decisions at the bottom.

## The one thing that shapes everything

The back of the Starlink Mini is not flat. Beside the kickstand recess it stands 13 to 21 mm proud. The battery (28 mm) and the Pi stack (31 mm) are both too tall to sit on that raised part and stay inside 37 mm, and the recess floor only has room for one of them. So there are two honest choices: a thin A that hangs below the dish, or an A that stays on the dish and is much thicker.

## Floorplans (drawings in `out/views/floorplan_*.png`, scores in `state/floorplans.md`)

| Plan | A size (mm) | Thickness behind the recess floor | Hangs below the dish | Kit width with both B packs |
|---|---|---|---|---|
| F1 / F3: one row on the dish | 294 x 132 | 56 | 0 | 542 |
| F2: two rows on the dish | 149 x 247 | 61 | 0 | 397 |
| **F4: battery in the recess, board on a shelf beside it, Pi in a row below the dish (recommended)** | **222 x 195** | **37.8** | **90** | **470** |
| F5: SSD moved off the Pi stack | 288 x 185 | 41 | 28 | 536 |
| F6: thin 57.6 Wh pack inside A | 217 x 195 | 38.3 | 82 | 465 |

F4 is the only one that reaches your 37 mm target with the parts you have. It costs 90 mm of hang (the TEDx build hung 43) and A sits 37 mm off-centre on the dish, because the board is on one side of the battery. The PCB session asked for the board on the left, next to the solar input, and I agreed.

The prompt's guess of 200 x 145 x 37 does not hold: the battery, the Pi and a 70 x 100 board (what the PCB session now needs) do not fit in 200 x 145 in one layer.

## Thickness levers (`state/calcs/stackup.md`)

| Lever | Saves in F4 |
|---|---|
| 1. No fan, heat plate in the lid | 0 mm (the USB sockets are taller than the fan), still needed for cooling |
| 2. Single NVMe Base, 7 mm standoffs | 0 mm (the battery sets 37.8) |
| 3. Right-angle plugs | already assumed |
| 4. 2.4 mm floor and lid | already assumed |
| 5. SSD off the stack | 0 mm; only cuts the hang, and makes A 288 wide. Not recommended |
| Extra: no adapter plate under the battery | about 1.3 mm (to 36.5), to check in Phase 3 |

## Battery

Keep the CU-K157 (84 Wh). The thin 57.6 Wh pack inside A saves no thickness, because the Pi and the board shelf set it, and loses 26 Wh (199 Wh kit against 173).

## Ports: the prompt's positions fail (`state/connector_audit.md`, views `out/views/ports_O*.png`)

With every port facing down on A's bottom face, the kit stands on its ports: all five connectors fail on a table, and the MC4 pair also fails on a tree. I built four alternatives. The one that passes standing and on a tree:

- The Pi row is the foot. Beside it, the bottom-left corner of A is an open bay 101 mm wide and 47 mm deep.
- Solar: two cable glands in the Pi row's side wall, facing sideways under the bay's roof, with 200 mm leads ending in MC4 plugs. You join the MC4s in free air with both hands.
- Button, M8 sensor socket and USB in the bay roof, facing down, 47 mm above the table.

What it costs: two glands and two MC4 cable ends instead of two panel MC4s (about the same price), a clip to park the leads, and the button, M8 and USB move from the bottom right to the bottom left.

## B packs and the dock

- Connector: Mill-Max Maxnetic, 6 position, 4 mm pitch, wired 3+ / 3-. 9 A per pin maximum, 7.2 A de-rated; the pack's limit is 7.3 A in total.
  - On B (always live): target half 879-20-006-00-011000, pads recessed 3.5 mm behind its shroud.
  - On A (dead until the board switches it on): spring-pin half 878-22-006-00-011101.
  - Body 38 x 8 mm. Magnet pull is 6 N on average, so a latch holds the pack, as the prompt says.
  - It is not sealed: the dock needs its own face gasket.
  - About 16 to 22 GBP per half at Digi-Key, in stock.
- The standard halves have solder cups. Both also come with PCB tails (-10 parts); a small carrier board made by the PCB fab would mean no soldering for you. I will ask the PCB session.
- B pack: BatterySpace CU-JAS351, 132 x 109 x 19, 520 g. Each B shell is about 124 x 139 x 26.
- With B packs on A's side walls the kit is 470 mm wide on a 260 mm dish, whatever A looks like.
- Because A is off-centre, the right pack laps the dish and needs its underside relieved by up to 3.4 mm; the left pack is in free air.
- The PCB session will drop to 2 board-side B ports if you agree.

## Decisions I need from you

1. **Floorplan:** F4 (37.8 mm thick, hangs 90 mm, off-centre) or stay on the dish (F1 at 56 mm thick and 294 wide, or F2 at 61 mm and 149 wide)?
2. **Ports:** the bay with solar on pigtails (O4), or keep panel-mount MC4s and accept that they cannot be plugged in while the kit stands?
3. **Battery in A:** CU-K157, as recommended?
4. **Standing on a table:** A in the recess means no kickstand; upright on the Pi row it tips at about 5 degrees. Do you want a fold-out foot on A, or a separate table stand for the science fair?
5. **B shell thickness:** minimum (26 mm, 12 mm step down from A's back) or flush with A (one slab)? I recommend flush on the outer face.
6. **B ports on the board:** 2 instead of 3?

Also still needed from you (prompt 2.4): the Pi stack height as you will ship it, one B pack and the CU-K157 measured with calipers, where their leads come out, and whether the Ethernet cable from the Pi to the dish stays (I assumed yes, from your 19 Nov note).

---

## Update, 29 Nov: what happened after "continue"

You wrote "continue" and "work recursively" without picking options, so I went ahead on my recommendations (F4, bay ports with solar on pigtails, CU-K157, B flush with A, 2 B ports, a separate table stand). Each one can still be changed until Gate 2. Nothing is printed or measured.

A now exists as real CAD (`out/step/dome_v2_A_base.step`, `dome_v2_A_lid.step`), built from `layout/layout.json` and checked on every build: 43 of 43 checks pass, and the closest it comes to Starlink's own dish model is 0.89 mm. Pictures: `out/views/a_plan_d33.png`, `a_plan_d12.png`, `a_section_*.png`.

Numbers that moved once the details went in:

| | Gate 1 block | Now | Why |
|---|---|---|---|
| A | 222 x 195 x 37.8 | 236 x 201 x 36.9 | A sealed lid needs an 8 mm band on every wall for the O-ring and its screws; the lid became 1.5 mm aluminium, which took 0.9 mm off |
| Hang below the dish | 90 | 96.5 | room for the lid screws under the Pi |
| Kit width | 470 | 492 | wider A, and each B pack needs 4 mm more for its connector |
| Lid screws | 6 (prompt) | 13 | with 6, the lid edge bows about 1 mm between screws and the seal leaks |

Things I changed that you should know about:

1. **Aluminium lid.** One laser-cut, black anodised 1.5 mm sheet instead of a printed lid with a plate in it. It is the heat sink for the board, it is stiffer on the seal, and it looks and feels better. Risk: the Pi's WiFi can then only leave through the plastic side walls. Needs a range test; a printed lid fits the same base.
2. **AudioMoth port.** The USB-C bulkhead with the moulded cable cannot be routed inside. I switched to the same bulkhead with a wire header (MP002443, size not yet verified).
3. **The two B docks are at different heights** (24.5 mm apart), so the pack on the far side clears the dish's raised back. The same pack still fits either side.
4. **Mill-Max connector on a small carrier board.** Without it each dock needs about 15 mm behind the wall instead of 4. It means two soldered wires per carrier, which the PCB prompt bans. The PCB session will not design it until you say yes.

New questions for you are 10 to 12 in `state/QUESTIONS.md` (Mill-Max drawings or a sample pair, soldering on the carrier, the battery's 18 AWG leads against a 15 A fuse).

Not modelled yet: the Starlink adapter and latch, the dock itself (latch, alignment pins, gasket), strap slot, drip edges, corner radii, the table stand. Then the full audits and Gate 2.
