# Dome A board: the plan (2026-10-29)

Built on `docs/board_definition.md` (what the board is), `design/audit_report.md` (what
was checked) and `design/design_review.md` (decisions). The owner delegated Q1–Q4 and
D1–D20 on 2026-10-29 ("these questions you can answer yourself; use the CAD for
question 1"). This file records those answers and how they were reached, and splits the
remaining work into concrete steps.

Tags: **[CAD]** measured in `../dome_cad` (v41 base STEP + layout table) this session;
**[calc]** my arithmetic; **[web]** secondary web source; **[assumed]** no data, stated
assumption.

---

## 1. Open questions, answered

### Q1. Heat edge: the **short edge on the bottom wall**, not x = 0 or x = 54

Source: `dome_cad/reports/dome_A_layout_v41.json` puts the PCB at dish x 17 to 71,
y −146 to −61, h 29.5 to 43.5 (status "assumed"). I sampled gaps from each board edge
to `step/dome_A_v41_base.step` at h 29.6, 36 and 43.4 with OCC distance and
point-in-solid tests (script in the session scratchpad, `heat/edge2.py`).

**Board frame (fixed now, goes into `board.yaml`):** KiCad top view, with the top of the
screen toward the Starlink ports. KiCad x = 71 − dish x, KiCad y = −61 − dish y. This is
a 180° rotation about z, so the board's top side faces the lid. [calc]

| Board edge (KiCad) | Faces | Gap to housing [CAD] |
|---|---|---|
| **y = 85** (54 mm) | **Bottom wall** (inner face at dish y −146) | **0.0 mm along the whole edge**: flush |
| x = 0 (85 mm) | Right diagonal wall | **Inside the wall at the (0,0) corner** (wall inner x = 70.85 at y −61; overlap 0.43 mm³). 2–7 mm at y 5–35 (the M3 boss at dish (77,−87) is the 2.1 mm point), 11–25 mm at y 40–60, then closing to 0 at the bottom wall |
| x = 54 (85 mm) | Centre bay: fuse block at KiCad y 67–85, free bay above it, Pi stack beyond | 17–34 mm (fuse block touches at the bottom) |
| y = 0 (54 mm) | Harness band (dish y −61 to −47), then the plug well and Starlink glands | 8–32 mm, in-wall at the x = 0 corner |

**Answer:** neither long edge. The only edge with a wall along its full length is
**KiCad y = 85**, the 54 mm edge flush against the bottom wall. All converter hot parts
go there (MPPT FETs, inductor and sense resistors; LM5176 FETs and inductor).

**Honest thermal note [calc]:** the wall is 3 mm printed ASA (k ≈ 0.17 W/m·K). A board
edge pressed on it through a gap pad gives tens of K/W, so it is **not a real
heatsink**. The real heat path is the copper (4 layers, 2 oz outer, D6) spreading into
the box air and the whole shell. The bottom-wall edge is still the best choice because:

- it is the only wall contact;
- it is furthest from the Pi;
- the PV gland enters that wall at dish x +85, 14 mm past the board's x = 0 corner, so
  the PV path is shortest;
- the bottom edge hangs down on a tree, so it is usually shaded.

The loss budget stays the main lever (efficient parts, D6). The enclosure's own
thermal test (`dome_cad/CLAUDE.md` §14 item 7) should run with this board powered.

**Two mechanical fixes found while measuring** (the CAD repo is not ours to edit, so
these are requests to the CAD side):

1. **Corner clash:** chamfer the board's KiCad (0,0) corner, 3 mm at 45°. With fix 2,
   the chamfer clears the wall by 1.1 to 2.6 mm [calc]. The M3 hole at (4,4) stays: its
   centre is 3.5 mm from the chamfer, and the screw head radius is 2.75 mm.
2. **No assembly clearance at the bottom wall:** move the PCB zone (and its tray
   standoffs) 0.5 mm toward the ports (dish y −145.5 to −60.5). Fill the 0.5 mm with a
   1 mm gap pad strip, compressed.

Also seen: the reserved USB WiFi dongle (dish x 17–45, y −146 to −126, from h 44.5) sits
directly over the hot edge, 1 mm above our 14 mm envelope. That fits, but it will run
warm.

### Q2. A-pack datasheet: **not available, so design to stated assumptions**

The pack part number is still open (`dome_cad/CLAUDE.md` §14, "Battery part number and
its real size"). **[assumed]** values:

- 4S2P 21700 LiFePO4, about 7.5–7.7 Ah (99 Wh / 12.8 V);
- cell maximum charge current 1 C, standard charge 0.5 C;
- BMS charge over-current trip at 10 A or more, auto-recovering. We design as if it
  could latch anyway: the solar cold start (C3) and LT8491 BMS wake (A2) cover that.

**Decision D14 (final):**

- **RSENSE2 = 8 A total output** (0.0497 / 8 = 6.2 mΩ [calc]), the hardware ceiling.
- Why 8 A: it matches the enclosure's "cap at 8 A" note and the 10 A magnetic B-port
  rating. It is about 1 C into a lone A pack with all loads off.
- In daytime the Pi (and usually Starlink) draw 3–5 A of that 8 A, so the battery
  typically sees 3–5 A.
- Firmware-changeable: the charge voltages, the temperature window and charge enable
  (LT8491 registers).
- **Not** firmware-changeable on rev 1: the current ceiling. Changing it means swapping
  one resistor, with no respin. The IMON_OUT trim footprint stays on the board, not
  fitted, for bench evaluation.
- This replaces the "0.5 C ≈ 4 A default, changeable in firmware" wording, which the
  LT8491 cannot do (audit A1).
- **When a pack is chosen:** if its datasheet says the maximum charge is under 1 C,
  change RSENSE2 before assembly.

### Q3. Starlink Mini DC input: **5.5 × 2.1 mm barrel (5521), centre positive, 12–48 V**

- [web, secondary only] The Mini's DC input is a 5521 barrel jack, centre positive,
  rated 12–48 V. That size and range appear consistently in vendor cable listings
  ([trioflatmount](https://www.trioflatmount.com/products/mini12vpowercable),
  [outcamp](https://outcamp.com.au/products/starlink-mini-hardwire-power-cable-3-0m),
  [techsupplyshed](https://techsupplyshed.co.nz/products/high-current-connector-to-dc-cable-suitable-for-starlink%C2%AE-mini-3m)).
  One listing says 12–24 V, which conflicts; our 15 V output is inside both ranges.
- **Measure the real jack before ordering cables.** A 2.5 mm pin would be loose.
- **Cable:** a molded right-angle 5521 plug at the dish end. The bare end goes inward
  through the M12 collar gland at dish (−13, −22), so the plug never has to pass
  through the gland. The board end gets a crimp housing in the Starlink/Witty Pi
  connector family (D2).
- This fits the existing "DC plug" keep-out box in the enclosure layout.

### Q4. Order the LT8491 and LM74500 now: **yes**

- Last check: LCSC had 4 LT8491 and 0–1 LM74500.
- **I cannot place orders.** You need to buy them, consigned to JLC or kept for hand
  assembly:
  - LT8491EUKJ ×3 (2 boards + 1 spare);
  - LM74500QDDFRQ1 ×6 (2 per board × 2 + 2 spare).
- Recheck stock on the day you order.
- If the LM74500 is unobtainable, plan B is the SLVA139 P-FET circuit. Its footprint
  differs, so the choice must be made before layout (checkpoint 3).

---

## 2. Decisions, final

D1–D13 and D15–D20 are **accepted at my original pick**, as delegated; the table in
`design_review.md` is now marked final. Changes and additions:

| # | Decision | Final | Reason |
|---|---|---|---|
| D14 | Charge current | **8 A ceiling by RSENSE2; trim footprint not fitted** (see Q2) | Matches the enclosure and B-port ratings; no pack datasheet exists yet |
| D21 | LED ring on the enclosure's vandal switch (CAD §6.3 lists "switch with LED ring") | The switch contacts go to the Witty Pi SWITCH pads (spec). **The LED ring is driven by our MCU** through one small N-FET, on a 2-pin connector: blink codes for charging, low battery and Starlink off | A status light you can read without opening the box; one FET and one GPIO |
| D22 | Board outline | 54 × 85 with a **3 mm 45° chamfer at KiCad (0,0)**; holes unchanged | The board corner sits 0.15 mm inside the right wall [CAD] |
| D23 | B-port fuses (the enclosure's 3-way block, off this board) | **10 A per port**; on this board the B-bus input fuse stays 15 A (D10) | Each magnetic port is 2 pins × 5 A = 10 A, so a 15 A fuse would not protect it |
| D24 | B-port soft-start switches (CAD §8 "recommended option") | **Not on rev 1** | Adds 3 high-current switches and sensing; the spec keeps B packs dumb. Rule: charge packs full before docking |

---

## 3. Placement frame (feeds `board.yaml`; confirmed at checkpoint 3)

This is decided now because it fixes connector orientation (right-angle vs vertical)
and the height check.

| Edge zone (KiCad) | What goes there | Why [CAD] |
|---|---|---|
| y 70–85, whole width | MPPT power stage, LM5176 power stage, sense resistors, edge copper bar + gap pad | Heat edge (Q1) |
| x 0–12, y 70–85 corner | PV pigtail connector (right-angle) | PV gland is on the bottom wall just past this corner |
| x = 54 edge, y 40–65 | Battery and B-bus connectors (right-angle, facing the bay) | Battery leads come up through the tray cut beside the fuse block (KiCad y 67–85 is blocked by the fuse block itself) |
| x = 54 edge, y 5–40 | Witty Pi output, 40-pin IDC (right-angle, ribbon toward the Pi) | Pi stack is across the bay |
| y = 0 edge | Starlink output (cable along the harness band to the collar gland), Qwiic sensor (to the vent on the left wall), battery NTC, switch LED | 8–32 mm of harness room |
| x = 0 edge | No connectors; low parts only near y 0–35 (2 mm gap at the boss); SWD pads mid-edge | Diagonal wall closes in |
| Interior | MCU, aux supply, buffers, INA226s, supervisor, Witty Pi switch | |

Envelope: all parts on the top side, ≤ 14 mm including mated plugs. Board underside is
0.5 mm above the tray, which sits on the battery. Keep hot parts at the edge rather
than over the pack: the pack NTC stops charging at 45 °C.

---

## 4. Work plan

Rules for every step: rebuild from `design/board.yaml`, never hand-edit generated files.
Run the gates and commit on every passing build. Run `--help` before any new
`kicad-cli` flag. Stop at each checkpoint for the owner's OK.

### Checkpoint 2: block diagram, power tree, full schematic (ERC clean)

| Step | Work | Output | Done when |
|---|---|---|---|
| 2.1 | **Scaffold.** `Makefile` + `scripts/build.py`: YAML→JSON (for kipython), generators, gates, exports, `out/build_report.md`. Empty project that passes ERC | `scripts/`, `kicad/dome_a.kicad_pro`, `lib/` | `make` runs end to end on an empty schematic |
| 2.2 | **Calculations** (`docs/calcs.md`), each with its datasheet equation and page | LT8491: RSENSE1/2, dividers for 14.4/13.6 V and the 18 V input floor, NTC network for 0–45 °C, EEPROM values. LM5176: 15 V divider, RSENSE, inductor, compensation, soft-start, EN/UVLO. INA226 shunts (20 A and 6 A). TPS3701 11.5/12.8 V dividers. LM5169P aux. Fuses, trace widths at 15 A, loss budget | Every value traceable; losses summed against the thermal note |
| 2.3 | **Part selection + sourcing**: every BOM line with MPN, LCSC number, stock, alternate, temperature rating ≥ 85 °C. Connector families (D2) checked for ≤ 14 mm mated height and current | `board.yaml` parts section, `docs/bom_draft.csv` | No line without stock or an alternate; LT8491 and LM74500 marked "consigned" |
| 2.4 | **Libraries**: official KiCad libs first, easyeda2kicad for the rest; audit each symbol, footprint and 3D model against its datasheet | `lib/`, `docs/library_audit.md` | Every part audited; 3D models present |
| 2.5 | **Schematic generator** (direct S-expression writer, sexpdata): hierarchical, one sheet per block. Build and run ERC **after each sheet**, committing each passing build: (a) power input + protection + supervisor; (b) MPPT; (c) aux supply + MCU + buffers + Pi interface; (d) Witty Pi output; (e) Starlink output; (f) LED/NTC/Qwiic/SWD | `kicad/*.kicad_sch` | ERC zero errors, waivers listed with reasons |
| 2.6 | **Sensor breakout** (SparkFun-based, CC BY-SA attribution) as its own small project through the same gates | `kicad/sensor_breakout/` | ERC clean |
| 2.7 | **Generated docs from `board.yaml`**: block diagram, power tree with currents and losses, pin map, I2C table, connector table | `docs/*.md` (+ SVG diagram) | Matches the schematic netlist (scripted check) |
| 2.8 | **Placement feasibility estimate**: sum of courtyard areas per zone against the usable board area, plus a height list | `docs/feasibility.md` | Under about 70 % fill, or a list of what has to change |
| 2.9 | Review pass: re-audit the schematic against `audit_report.md` §5 traceability; update the reuse log | Updated `audit_report.md` | Every requirement has a schematic location |
| **Stop** | Owner reviews the schematic PDF, power tree and feasibility | | |

### Checkpoint 3: placement, no routing

- Outline with the D22 chamfer.
- Holes, footprints placed from `board.yaml` zones, power zones.
- Top-view render, STEP, and the keep-out envelope STEP for the CAD side.
- Scripted clearance check against the `dome_cad` v41 base STEP, so the board is
  checked in the real enclosure, not just its box.
- Heat-edge plan with the loss per part.

### Checkpoint 4: routing and exports

- Install Freerouting.
- Power paths scripted as zones and wide tracks; Freerouting for signals only.
- DRC against a JLC `.kicad_dru` file.
- All exports, coating-mask drawing, BOM/CPL, build report.
- Then the firmware outline, the SPARROW change list and the bring-up test plan
  (spec deliverables 11 and 12).

---

## 5. What you need to do (outside the repo)

1. Buy the LT8491 ×3 and LM74500-Q1 ×6 now (Q4).
2. Measure the Mini's DC jack pin (2.1 vs 2.5 mm) before buying the cable (Q3).
3. When a battery is picked, send me its datasheet. It may change one resistor (Q2).
4. Pass these to the enclosure CAD:
   - 3 mm board chamfer and a 0.5 mm shift off the bottom wall (Q1, D22);
   - 10 A B-port fuses (D23);
   - §8 of `dome_cad/CLAUDE.md` is stale against spec Rev B: it still lists a USB-C Pi
     buck, a DS3231 RTC, "replaces Witty Pi", and a 12 V high-side Starlink switch. The
     Witty Pi stays, and Starlink gets a regulated 15 V output.

## 6. Risks carried into checkpoint 2

| Risk | Mitigation |
|---|---|
| LT8491 / LM74500 stock disappears | Buy now; P-FET plan B decided before layout |
| Board area at 54 × 85 with two power stages, top side only | Feasibility estimate at 2.8, before any layout |
| Box heat (60 °C) blocks charging via the pack NTC at 45 °C | Hot parts at the wall edge, away from the pack; loss budget in 2.2; enclosure thermal test |
| Untested original circuits (IMON trim, LED driver, Pi-side buffers) | Trim not fitted; others are datasheet application circuits |
| Pack unknown | 8 A ceiling, one-resistor change; cold-start path handles a latched BMS |
