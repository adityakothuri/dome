FIT for the JLC PCBA order (no blocker in the board files). Findings: 0 critical, 1 high, 1 medium, 5 low. H1 (seated fuse height) must be settled on the enclosure side before the lid is printed.

# D-107 JLC fit check (critic, 2026-12-19)

Scope: the uncommitted D-107 change only (`git -C ~/dome-a-pcb diff HEAD`). F301 / F321 / F401 / F431 now use the XFCN XF-508P-B-B holder with a 0297010.WXNV fuse; J201 and J1001 move to JLC part numbers; the JLC BOM and CPL were rebuilt. This is not a re-audit of the whole board. Nothing in the design was edited.

## Blockers (wrong or unbuildable board)
None. The footprint, pad nets, copper, drill file, BOM and CPL for the six parts are correct (evidence below).

## Findings

### H1. The seated fuse height of 16.15 mm cannot be right. The real height is at least 16.30 mm, and the real lid margin is unknown.
- Evidence: the 0297 drawing (`refs/datasheets/littelfuse_mini_0297.pdf` p.1, Dimensions) gives a body of 8.8 mm and blades of 7.5 mm, so the fuse is 16.3 mm overall (`state/datasheets/connectors.md` slot 10.1 row "Size" agrees). The XF-508P drawing (`refs/datasheets/xfcn_xf-508p.pdf` p.1) gives a block of 7.35 mm above the seating plane and no insertion depth. A 7.5 mm blade cannot go fully into a 7.35 mm block: its tip would sit 0.15 mm below the board surface. So the fuse top is at least 7.5 + 8.8 = 16.30 mm above the board, plus the floor of the receptacle cavity, if it has one. `connectors.md` slot 10.2 already says "NEITHER drawing gives the seated fuse height (NOT FOUND)". D-107 c, ORDER_NOTES line 109, `out/cad_V19/board_model_V19.json` and the enclosure `refine/CURRENT_STATE.md` line 73 all carry 16.15 mm and a 0.95 mm margin.
- Why it matters: the margin to the 17.10 mm lid face is at most 0.80 mm before tolerances. The XF-508P drawing tolerances are ±0.15 on .XX dimensions, the fuse drawing gives none, and a printed lid has its own error. A lid that presses on four fuses loads the holders' solder joints and keeps pushing on the blades through thermal cycling.
- Not a board blocker: the lid is printed at home and can be relieved locally.
- What would settle it: measure one XF-508P with a 0297 fuse seated (both cost cents at LCSC), or give the lid at least 2 mm of local relief over the four holders. Then correct the 16.15 figure in D-107 c, ORDER_NOTES, the board model JSON and the enclosure state.

### M1. The fuse calculations were not re-run for the 0297, and their generators now stop.
- Evidence:
  - I ran a copy of `state/calcs/protection_coordination.py` with its output redirected to scratch. It halts with `STOP: F301 in the netlist and the 0891010 row of rules.yaml fuses` (line 78 check; rules.yaml F301 now says `part: "0297010"`).
  - `trace_widths.py` line 99 has the same check and reads the I2t from the 0891 row (line 345).
  - The stored `protection_coordination.md`, `trace_widths.md`, `battery_side.md`, `two_pack_a.md` and `derating.md` all still describe the 0891010.
- What actually changes, from the 0297 table (F32 p.1): the hold figures are the same (110 %: 360,000 s; 135 %: 0.75 s minimum). The worst-case opening times are longer: 135 % now opens within 600 s (was 120 s) and 350 % within 0.5 s (was 0.25 s). D-107 b says so but does not carry it into the calcs.
  - battery_side.md lines 66-68 and two_pack_a.md lines 127-129 still say "opens within 120 s" and "within 0.25 s".
  - For the rows that were already FAIL or accepted (C1: J301 / J321 at 9.5 A; C2-band: J401 / J431 at 12.5 A), a contact in the 13.5 to 20 A band can now be overloaded for up to 10 minutes instead of 2. A terminal reaches close to its steady temperature in that time.
- Voltage: `derating.md` row 188 rates the pack fuse against the 26 V bus TVS clamp (V80 rule). At 32 V that is 81 % (86 % hot, battery_side.md section 2): over the project's 80 % rule as written. D-107 b quotes 14.6 V (46 %) instead.
  - Physically, 32 V is adequate. The highest DC level on the bus is the OVP barrier trip, 17.01 V maximum (`calcs/charge_ovp_barrier.md` section 2), which is 53 %. A fuse does not interrupt during a microsecond clamp. The interrupt rating is unchanged: 1000 A at 32 V DC, against 723 A for the 0297 in battery_side.md line 99.
- What would settle it: change the fuse family in the calc scripts, re-run them, and annotate derating row 188 with the basis (DC at the OVP trip, or the clamp). No copper change is implied.

### L1. The holder hole is tight against the pin.
- Evidence: the XF-508P pin is 1.60 x 0.40 mm (XF p.1), so its diagonal is 1.65 mm nominal. The footprint drill is 1.8 mm. JLC's PTH tolerance is +0.13 / -0.08 mm ([JLC capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)), so the smallest finished hole is 1.72 mm. That leaves 0.07 mm on the diagonal, under the commonly quoted IPC-2222 level C allowance of maximum lead + 0.15 mm ([secondary source](https://www.pcb-3d.com/tutorials/how-to-calculate-pth-hole-and-pad-diameter-sizes-according-to-ipc-7251-ipc-2222-and-ipc-2221-standards/); the standard itself was not read). With the drawing's ±0.15 on .XX dimensions, a worst-case pin (1.75 x 0.55 mm, 1.83 mm diagonal) interferes.
- JLC's own EasyEDA footprint also uses 1.8 mm, so JLC has fitted this part on 1.8 mm holes before.
- What would settle it: accept this as JLC's own land pattern, or use 1.9 to 2.0 mm. A 2.6 mm pad still leaves a 0.30 mm ring, against JLC's 0.254 mm for 2 oz.

### L2. Some text still tells a reader to hand-fit a part or names the old parts.
- Sheet 03 note (J201): "Hand-fitted: no JLC listing".
- `state/intent_netlist.yaml` lines 1966-1969 and 1984-1987 (F301 / F321): "the Keystone 3557-2 holder is through-hole and HAND-FITTED ... 13.5 x 3.4 mm ... The LCSC number is the FUSE". Lines 2008 and 2029 (F401 / F431): "Holder hand-fitted, as F301". The D-107 text is appended after the old text instead of replacing it. The same old text is in `intent/B03_hub.yaml` lines 18 and 51.
- `intent/B04_ports.yaml` lines 18 and 82 (F401 / F431 notes): still give the 0891 data (58 V, 7.59 mΩ, 102 A2s, 350 %: 0.08 to 0.25 s). B03 F301 / F321 role: "low-profile MINI".
- ORDER_NOTES:
  - line 5: "J1001 is bought as Molex 43045-2002" (gold; D-106).
  - line 7: "The 6 hand-fit parts are unchanged."
  - line 67: "Hand-fit through-hole parts: section 5."
- Sheets 11 / 12: "J301 / J321 ... hand-fitted". This text predates D-107 and has been stale since D-102 l.
- Sheets 11 to 14: fuse loss and test-point drops still use the 0891 figures (7.59 mΩ, "up to 97 mV at 10 A"). The 0297 figures are 7.42 mΩ cold and 108 mV typical at 10 A (F32 p.1), so BRINGUP readers will expect about 10 % less drop than they will measure.
- What would settle it: a text pass. No netlist or copper change is needed.

### L3. The plating choices against the project's own rules are not recorded.
- 0297xxx.WXNV is the silver-plated MINI; the tin MINI Sn is .WXT (F32 p.1, ordering table). The XF-508P terminals are "Tin Plated Cu Alloy" (XF p.1). That is a silver-to-tin mating pair, and CON-010 says "Each mating pair uses one plating (gold or tin), never mixed".
- J1001 is now tin 43045-2000 (finish A, matte tin: `refs/datasheets/txt/molex_sd-43045_microfit_ra_header.txt` line 65 / chart line 74). It mates tin 43030-0007 (finish A hot tin dip, 20-24 AWG, loose: SD-43030 table lines 17 and 41). CON-010 is therefore met for J1001. Ground truth 16.1 ("gold-plated contacts") is not.
- RISKS.md has no D-107 entry. J1201's tin header has one (RISKS line 493).
- Durability is the same for tin and gold, 30 cycles (PS-43045 4.6).
- What would settle it: an owner line in DECISIONS / RISKS for both pairings, or a .WXT fuse if LCSC stocks it (not checked).

### L4. No thermal figure exists for the new holder.
- XF p.1 gives contact resistance ≤ 5 mΩ. With two contacts per fuse, that is up to 0.49 W at 7 A and 1.0 W at 10 A, on top of the fuse itself: 1.08 W at 10 A from the 108 mV typical drop (F32 p.1).
- A dock can carry about 10 A with nothing below F401 / F431 limiting it (sheet 13 note 5). No calc covers the holder, and none covered the Keystone either.
- What would settle it: a thermocouple on one dock holder during the closed-box heat soak already in BRINGUP "Before sealing".

### L5. Signal copper runs 0.225 mm from a holder pad on the wave-solder side.
- Evidence: my clearance dump (kipython, same board) measured P2_CHG_EN (B.Cu) at 0.225 mm from F431 pad 1 (P2_PORT) and BTN_LED (In3) at 0.225 mm. Both are above the 0.15 mm rule (`dome-a-core.kicad_dru` lines 62-63). The HEAD board was tighter, at 0.162 mm, so the detours made this better, not worse.
- The new point is that JLC solders these holders by wave (JLC part page: "wave soldering"). B.Cu is the side the solder touches, and the only thing in the gap is the solder-mask web (pad_to_mask_clearance 0).
- What would settle it: nothing required. Check the bottom side of board 1 for bridges under F431.

## What I verified and found correct
1. **Footprint against XF p.1.**
   - Four pads on 9.80 x 3.40 mm (±4.90, ±1.70). Body F.Fab 16.00 x 6.70 mm. Courtyard ±8.25 x ±3.60 mm.
   - Drill 1.8 mm, pad 2.6 mm, ring 0.40 mm.
   - Pin to pole: the top view shows one blade cavity at each end, each held by two clip halves whose pins sit 3.40 mm apart (end view). So the two pins at the same x are one pole: pads 1, 1 at one end and 2, 2 at the other, as drawn.
   - Part code B-B = MINI ("B = small") and black, per the drawing's ordering key.
   - The board footprint matches the library file: DRC lib_footprint_mismatch flags only U101.
2. **Pad nets are the same as on the old footprint**, by a kipython dump of HEAD and of the working board. Pad 1 is the pack side and pad 2 the node side, on both pins of each pole:

| Holder | Pad 1 (pack side) | Pad 2 (node side) |
|---|---|---|
| F301 | BATA1_P | PK_A1 |
| F321 | BATA2_P | PK_A2 |
| F401 | P1_PORT | P1_PK |
| F431 | P2_PORT | P2_PK |

   Same centre and angle as before. No other footprint moved or changed.
3. **CPL.** I placed JLC's EasyEDA footprints (C19727305, C114098, C485576) at the CPL position and rotation, counter-clockwise, CPL y up, with my own code. The same code reproduces the accepted J401 and J1201 rows with 0.000 mm error. The worst pad error per part:

| Part | CPL rotation | Worst pad error | Pads matched by number | Peg holes |
|---|---|---|---|---|
| F301 / F321 / F401 / F431 | 180 | 0.000 mm | yes | — |
| J201 | 180 | 0.000 mm | all 6 | match |
| J1001 | 90 | 0.010 mm | all 20 | match (0.01 mm) |

   The peg holes fix which way the mating face points, so J201 and J1001 cannot be placed turned round. The holder is symmetric and not polarised.
4. **DRC.** I ran `kicad-cli pcb drc --refill-zones --schematic-parity` on a scratch copy: 0 errors, 0 unconnected, 0 parity, 46 warnings. These are exactly the set in `out/d107/drc_refill.json`, and the `out/final/drc_final.json` set minus the F301 / F321 silk overlap. There is no new track_dangling or isolated_copper.
5. **ERC** re-run: 1 warning (pin_to_pin), the same as `out/d107/erc.json`.
6. **Track changes.** A full diff of tracks and vias between HEAD and the working board:
   - Only SL_IMON, P1_CHG_EN, I2C_A_SCL, P2_CHG_EN, PWRBTN_B and BTN_LED changed, plus one GND track and its via at F321. The via moved 0.85 mm, not the 0.5 mm D-107 says.
   - No power-net segment changed. Widths are kept. Bend angles are 90 or 135 degrees, none acute. Zone outlines are unchanged.
   - Nothing sits under any holder body: no via and no foreign pad.
7. **Power paths.** I re-ran `d102_dump_board.py` and `d102_power_paths.py`. The output is byte-identical to `out/d107/power_paths.txt`, which is identical to `out/d104/power_paths.txt`: BATA1_P / BATA2_P / P1_PORT / P2_PORT ≥ 3.00 mm, and the accepted necks are unchanged.
   - The fuse nets' pour connection is solid (connect_pads yes) on F.Cu.
8. **Netlist.** `out/d107/netlist.xml` and `out/d105/netlist.xml` have the same 240 nets with identical node sets. Only the fields of F301 to F431, J201 and J1001 differ.
9. **Gerbers.** The drill file in `out/fab/dome-a-core_gerbers_jlc.zip` has 1.8 mm holes at the new holder positions and none at the old ones. The 34 holes of 1.8 mm add up: 16 holder + 6 J201 + 8 J301 / J321 + 4 J401 / J431.
10. **BOM and CPL rebuild.** I re-ran `scripts/jlc_bom_cpl.py` in scratch on `out/fab` bom_raw / pos and `out/d107/netlist.xml`. BOM_JLC and CPL_JLC came out byte-identical, with the gate PASS and 0 hand-fit. All 363 parts are on the top side, so JLC can wave solder.
11. **Part numbers, from the LCSC pages:**
    - C485576 = Molex 430452000, tin, 2x10, right angle.
    - C114098 = Molex 39301060, 2x3, right angle, tin.
    - C151094 = Littelfuse 0297010.WXNV, 10 A, 32 V DC.
    - C19727305 is a JLC Extended part, assembled by wave soldering ([JLC part page](https://jlcpcb.com/partdetail/XF-508P-B-B/C19727305)).
12. **Terminals.** 43030-0007 is finish A tin, 20-24 AWG, loose (SD-43030). HARNESS.md line 51 and BOM_FLAT D13 now name it. HARNESS, COATING and FIELD_SERVICE no longer tell anyone to hand-solder the six parts.
13. **Fuse voltage.** 32 V DC against the bus: 14.6 V full charge is 46 %, and the 17.01 V OVP trip maximum is 53 %. Interrupt rating: 1000 A at 32 V DC.

## What I could not verify
- The real seated height of a 0297 fuse in an XF-508P (H1). No drawing gives it.
- JLC's live stock for the three new lines: the LCSC and JLC pages showed no quantity. The figures 51,438 / 4,686 / 745 are the author's.
- JLC's placement preview. My CPL check uses the same assumptions as the existing method: EasyEDA origin, counter-clockwise rotation.
- Whether the two clip halves in one XF-508P cavity are one metal part. It does not matter here, because both pins of a pole are joined in copper.
- The IPC-2222 hole allowance, from the standard itself.
- The thermal rise of the holder (L4).
- Whether LCSC stocks the tin 0297010.WXT.

## Checks of the checkers
- **d102_power_paths.py:** I moved F301 pad 1 (both pins) by 20 mm in a copy of the board dump. BATA1_P went to FAIL (bottleneck -1.00, exit 1). The unmodified dump gives PASS ≥ 3.00. The checker sees a broken fuse connection.
- **jlc_bom_cpl.py gate:** I deleted the F301 row from a copy of pos.csv. The gate reported FAIL ("BOM parts without a position row: F301", 362 != 363).
- **My own CPL fit:** I seeded J1001 at 270 degrees, J201 at 0 degrees and F301 shifted 0.3 mm. The errors reported were 11.6 mm, 20.1 mm and 0.30 mm.
- **protection_coordination.py:** re-run as a scratch copy, it halts on its own fuse-family self-check (M1). That shows the check works and that the stored output is stale.
- **Re-runs:** DRC, ERC, power paths and BOM/CPL all reproduce the stored outputs exactly.

## Scores
- Electrical correctness: 9/10. Footprint, nets, CPL and copper are right for the six parts.
- Protection and safety: 7/10. The fuse is adequate at the bus voltage, but the coordination and derating calcs were not re-run (M1).
- Thermal: 6/10. There is no figure for the holder contact plus a 10 A dock fuse (L4).
- Manufacturability: 8/10. The CPL is exact and the parts are stocked, but the 1.8 mm hole is tight (L1) and wave soldering runs next to a 0.225 mm gap (L5).
- Testability and bring-up: 7/10. The test-point drop figures are stale by about 10 % (L2).
- Documentation and traceability: 5/10. The height claim is impossible as stated (H1), the old notes were appended to rather than replaced, the calcs halt, and RISKS has no D-107 entry.
- Schedule realism: 8/10. Nothing here needs copper. H1 is a lid check, the rest is text and calc re-runs.

Note: the Copper render call I used wrote `kicad/dome-a-core/copper-out/render/pcb-top.png`, an untracked tool output that was overwritten. No design file was touched. The scratch files under `out/tmp/critic/` were deleted.
