# Dome A core board: schematic for your review

Hi, thanks for looking at this. The board goes to JLC on Saturday 12 Dec, so anything you can send by **Friday 11 Dec, 6 pm** makes this order. After that it waits for rev B.

**What it is.** The power board inside the Dome A box, a solar field station. A BQ25756 MPPT charger takes the PV panels (in parallel, 52 V max cold) and charges four LiFePO4 packs: two A packs inside the box and two wing packs on magnetic docks. Each pack has its own charge path and can't charge another pack (D-026 / D-028). The loads are a Pi 5 (5.16 V buck behind an ideal diode), a Starlink switch (BTG7016A) and an AudioMoth USB switch. There's no MCU: the Pi is the only computer (D-029). With no Pi the hardware still charges the A packs and powers the Pi above 11.85 V. Everything else defaults off.

**Version.** Commit 299e2f8, 10 Dec 2026. The netlist matches my intent netlist exactly (449 parts, 209 nets). ERC shows 0 errors and 1 warning: U502 pin 15 strapped to GND next to a PWR_FLAG. That strap is on purpose (D-085.4). Layout is still being routed, so this review is the schematic only.

**How to read it.** Page 1 is the block diagram and contents, page 2 the power tree, then one function per page. Each page carries its own notes. They're dense, so the files below explain the D-0xx, RISKS and PLAN references:
- `out/schematic/dome-a-core.pdf` (18 pages)
- `out/sch/whole/net.xml` and `erc.json` (use these, not the older `d085/` folder)
- `state/DECISIONS.md`, `state/RISKS.md`, `state/PLAN.md` (the exceptions list) and `state/calcs/`

**Not fitted (DNP), on purpose.**
- JP103 / JP104 / JP302 / JP322 / JP401 / JP431: fallback links
- R135 / R136, C132 / C133, R137 / C134: charger snubbers and ICHG RC, sized at bring-up
- R139 / C136: input damping leg
- D103 / D104: bridge Schottkys
- R140 / R151: bench NTC stand-ins
- C1211 / R1229: dish-lead damping placeholders

**Risks I've accepted (you should see them, not find them).**
- Pi 5 V feed limited only by the buck, with no OV cut and no fallback (PLAN exception 10, D-084 e)
- J401 / J431 at 101 % in the dock fault band (D-083.1)
- Shorted Q101 overstresses the 35 V output polymers (D-084 c)
- An empty dock is live if firmware enables it; only firmware stops that (D-089g)
- PWR-007 against the Pi floor (D-038); no Starlink force-on (REL-009)
- BTG7016A thin stock, 15 spares bought (D-084 g); tin GH / Mini-Fit contacts; TVS at 91 % of stand-off
- R501 over rating only in a double fault (D-089f)

**Questions for you.**
1. **REGN during the MPPT sweep.** The datasheet says each full sweep briefly goes HIZ to read VOC (p.29), and forced HIZ turns REGN off (p.22). REGN feeds my I2C buffer, the A-pack temperature comparators and the A charge-path enables. My plan is to keep ADC_EN = 1 so the ADC holds REGN up (p.31). Is that enough, or have you seen REGN drop anyway? I'll scope it at bring-up.
2. **D1201 (SS54 on the Starlink output).** My calc says worst-case leakage can run away at 85 to 100 C. Replace it now, or keep it and test hot parts on the bench?
3. **U101 surge margin.** I first wrote 87 %, but that was wrong. At the 87.1 V TVS clamp, U101's switch and VAC pins are at 102.5 % of their 85 V max. They stay under 85 V only up to about 98 A (77 A hot) of 10/1000 µs surge, and there's no earth at the site. Do you accept that, or do I need more clamp?
4. **The Pi feed.** It's limited only by the buck's 6.7 to 9.5 A valley limit, against a 2 × 3.5 A harness. Is an ideal diode with no OV cut OK for a Pi fed from a 14.6 V bus?
5. **The A-pack temperature window** (pages 08 / 09). It uses two TLV7022 comparators on a shared string, with 2.2 k in the lead and now 22 Ω in the return. The trip points are 2.2 / 43.0 °C nominal and 0.1 / 44.9 °C worst case. Is the approach sound?
6. **PV side** (pages 03 to 05). Anything outside creepage or surge practice? PV nets get 1.0 mm to signals and 0.6 mm between PV nets.

**Not done yet.**
- Routing (in progress) and its DRC
- Per-IC pin tables (the pin checks are in the per-sheet critic reports)
- No simulation
- Harness drawing with cavity maps
- Bench items: BQ25756 EVM, dish capacitance, D1201 hot leakage, REGN through a sweep, the Pi J2 pads

If something needs a board change, please mark it that way. Firmware and bench items can wait for bring-up.

Adi
