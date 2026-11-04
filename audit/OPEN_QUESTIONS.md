# Open questions for Adi

Date: 2026-11-03. Only you can answer these. I have not assumed any answer.

**Answered 3 Nov (Adi: apply the recommended options):**
- Q1 (a), R322 8 mΩ;
- Q2 (a), R105 32.4k;
- Q3: TVS in the harness at the Witty Pi terminal, because there is no board room (AUDIT_REPORT C9);
- Q4 (b), skipped for TEDx;
- Q14 (a), router work parked on the branch `router/freerouting-wip`;
- Q15 (a), off-the-shelf sensor boards for TEDx.

Q5 to Q13 remain open but don't block routing.

**Q1. Charge current ceiling (R322).**
- Today the charger can push 8.3 A in total, battery plus loads.
- The BatterySpace pack allows 6.6 A, and BatterySpace sells a 3 A charger for it.
- With all three packs docked that is only 2.8 A per pack, which is fine. With A's pack alone it is 1.25C.

Options:
- **(a)** 8 mΩ: 6.2 A, about 89 W of charging. The part is already on the board as R420. **Recommended.**
- **(b)** 10 mΩ: 5.0 A, about 72 W.
- **(c)** Keep 8.3 A and never run A's pack alone.

**Q2. Battery-only startup (supervisor turn-on).**
- The Pi and Starlink switch on only above about 13.37 V. Worst case that is 13.95 V.
- A full LiFePO4 pack resting with no charger sits at about 13.3 V, so with batteries alone they may never turn on.

Options:
- **(a)** Change R105 to 32.4k: on at about 13.05 V, off at about 11.26 V. This is a one-resistor change. **Recommended.** It matches the spec's battery-only startup test.
- **(b)** Keep it, and always arm with solar or a bench supply.

**Q3. TVS on the Witty Pi output.** Add an SMBJ16A (the same part as the bus and Starlink TVS) from WPOUT to GND. It is a new footprint, so the routing house places it.
- Recommended: yes.

**Q4. Pack wake path.**
- If a pack's protection circuit cuts out after a deep discharge and its terminal falls to near 0 V, this board may never recharge it.
- Whether this happens is unknown until tested.

Options:
- **(a)** Add footprints for a 2.2 kΩ + diode wake path on each battery input, fitted only if a bench test shows it is needed. **Recommended for the field version.**
- **(b)** Skip it for TEDx. The packs will never be that empty at the demo.

**Q5. Solar panels for the field (not TEDx).**
- The SPARROW panel (ECO-WORTHY 100 W, Voc 24.5 V) gives 49 V with two in series, and 55.5 V on a cold morning. That is above this board's 46 V design limit.

Options:
- **(a)** Wire the two panels in **parallel**: Voc 24.5 V, plenty above the 10 V charge start. **Recommended.** The F301 fuse rating then needs a check.
- **(b)** Pick a lower-Voc panel.

Please confirm the exact panel model printed on the label. The vendor pages disagree: 24.5 V vs 22.7 V Voc.

**Q6. Starlink at power-up.**
- The spec says fail-safe ON: Starlink stays on whenever the Pi is off, crashed or unplugged, so remote access is never lost. The board does this today.
- Your audit brief asked whether it should start OFF until the Pi says ON.

Which do you want?
- Keeping ON needs no change.
- Switching to OFF is a pull-up instead of a pull-down on SL_OFF. It also means a crashed Pi loses Starlink.

**Q7. Firmware for the demo.** There is no MCU firmware.
- With none, the board is safe: everything comes on when the batteries are healthy. But the Pi cannot switch Starlink, and there is no telemetry or VE.Direct.

Is the demo OK with "Starlink always on"? Or should a minimal firmware (follow GPIO 8 with the heartbeat, plus the overcurrent cutoff) be written in the next two weeks? Who writes it?

**Q8. Starlink Mini cable barrel size.** Starlink's own drawing says 5.5 x 2.5 mm; SPARROW and sellers say 5.5 x 2.1 mm. Please measure the real cable or Mini before the harness is made.

**Q9. Routing house and fab.**
- Which routing house, and how fast? The 3-week plan only works if routing takes 4 days or less.
- Is JLCPCB the fab and assembler?
- Recommended order: 5 boards, assembled 3 to 5. A damaged board is not a dead demo, and 4-layer 2 oz has little price step from 2 to 5.

**Q10. LT8491 supply.** JLCPCB has 1 left. Who buys 6 from Analog Devices, Digi-Key or Mouser today, and ships them to JLCPCB as consigned parts? Their stock is not checked yet.

**Q11. Pack questions for BatterySpace** (send them an email):
- Maximum charge current?
- Is it OK to connect three packs in parallel?
- How does the protection board release after an over-discharge cut? Does the terminal go to 0 V? This decides Q4.
- What is the charge over-current trip?
- Can we have the UN38.3 test summary?

**Q12. Pi load.** Which SSD, and which NVMe adapter (Pimoroni NVMe Base or the official M.2 HAT+)? A Samsung 980 1 TB pulls up to 4.6 W. That is fine for the power budget, but tell me if it is a different drive.

**Q13. Spec clean-up after TEDx.**

The spec still says:
- packs of 96-99 Wh (TEDx packs are 84 Wh);
- magnetic pogo B connectors (P1 uses Powerpole);
- a 1.5 mm gap pad with a machined insert (P1 uses a 3 mm pad on a flat plate).

Should I update `design/prompt.md` and `board.yaml` comments to the P1 reality, or keep them as the field target?

**Q14. The local router session's uncommitted work (added 3 Nov, fit pass).**
- Main's working tree holds a stopped Freerouting attempt: 8 zones in `kicad/dome_a.kicad_pcb`, `design/routing/`, and changes to the Makefile, `build.py`, `check_route.py` and `routing.yaml`.
- Since routing is outsourced, should it be **(a)** kept on its own branch and main reset to the placed board (recommended), or **(b)** reviewed and committed?
- Until this is settled, the corrected board stays on the branch `audit/pcb-field-sync`, and the hand-off package can't be rebuilt safely.

**Q15. Sensor breakout for TEDx.** There is no board layout yet.

Options:
- **(a)** Buy off-the-shelf Qwiic boards (a BME688 and an SHTC3, daisy-chained) for TEDx, and lay out our own breakout later. **Recommended:** nothing to design or order from JLCPCB.
- **(b)** Place our breakout now, and send it with the main board to the routing house.
