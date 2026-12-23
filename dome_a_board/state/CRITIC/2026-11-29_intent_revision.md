# CRITIC 2026-11-29: intent netlist revision (a8d8287 -> 41a404a)

Independent review, artifacts only. Files: `state/intent/` B01, B02, B03, B10, B12, B13, B14, B16, B17 and J1801 in B08.
Facts are cited to `state/datasheets/*.md` (and the page those files give) or to `refs/datasheets/txt/`.
Derating rule applied: SPEC.md itself states only the connector rule ("<= 80% of the terminal's rated current at 45 C",
SPEC 1.3). The voltage rules come from REL-002 in `requirements.json` ("derating per 16.1") and mega prompt 16.1:
"ceramic caps used at <= 50% of rated voltage after DC-bias derating; all other parts <= 80% of their voltage rating at
worst case". Those two sentences are what is applied below.

## 1. What was checked

| Check | Count | Result |
|---|---|---|
| Connectors, circuit by circuit against connectors.md | 12 connectors, 68 circuits (J101, J201, J301, J1001, J1201, J1301, J1302, J1401, J1402, J1601, J1701, J1801) | numbering matches connectors.md on all; 4 findings (H4, M4, M6, M8) |
| Micro-Fit numbering re-read by me on the rendered drawing (SD-43045-001 p.1) | 3 layouts (2, 4, 6 circuit) | confirmed: 4-circuit has 1 front-right, 2 front-left, 4 back-left, so 3 is above 1. J1201 by-column wiring is right |
| Molex HCS current figures re-read in the text (HCS-PS p.9) | 2 | 16 AWG 6-circuit 10 A and 20 AWG 2-circuit 9 A both correct |
| Changed / added parts, pins and polarity | NX138BK x4, PMEG10010ELR x3, TLV8802 x1, LM74502 gate networks x2, 35SVPF39M x5, fuses x2, GH headers x5, USB-C x1 | pins and polarity all agree with the datasheet files; 2 findings on the networks (H1, H2), 1 on D1801 (M8) |
| Isolation links, bypass link, jumpers | 6 (JP101, JP1002, JP1201, JP1202, JP601, JP1001) | feedback is on the regulator side of all three isolation links: no open-loop case found. 1 HIGH (H3), 2 MEDIUM (M3, M10) |
| Enable / default states with all GPIO high-impedance | 17 enable or control pins | all 17 give the SPEC 1.5 default (loads OFF; charger ON at 13.5 V / 3 A by R122, a declared Gate 1 choice). 1 MEDIUM on pull-down value (M1) |
| Voltage ratings, capacitors / diodes / FETs with a stated rating | every such part on 26 power and gate nets of the nine blocks | 2 findings (M2, M5). Parts with `part: TBD` could not be rated (section 4) |
| TLV8802 buffer in B13 | range, load, both supply cases | 1 MEDIUM (M7) |

Findings: 0 CRITICAL, 4 HIGH, 10 MEDIUM, 5 LOW.

## 2. Findings

### H1 (HIGH) The reverse-battery block is already closed when pack A is plugged into a live bus
File: `B03_hub.yaml` line 16 (R303), line 60 (U301.1 EN/UVLO and U301.5 VS both on BATA_F), line 9 (J301).
Evidence: R303 22 k joins BAT_BANK to BATA_F. With no pack on J301 and the bus live (a B pack on a port, or the charger
running from PV), BATA_F is lifted to the bus through R303; the drop is only about 22 k x 70 uA = 1.5 V [calc from IQ 65 uA
max + EN sink 5 uA max, lm74502.md section 5, p.5], so VS is far above the 3.9 V POR (p.5), EN is tied to VS, and U301
turns Q301 / Q302 on. That is what R303 was added for. Consequences:
1. J301's pins are live at bus voltage with nothing plugged in.
2. A reversed pack plugged in at that moment lands on two fully enhanced 1.24 mohm FETs. The LM74502 "does not have
   reverse current blocking" (lm74502.md section 8, p.1) and has no current sense (concern 1); it only lets go when VS
   falls under the POR falling threshold 2.2 to 3.1 V (p.5), i.e. after the pack has dragged the whole bus (337 uF, the
   charger output, any B pack) down to about 3 V. Only F301 and the pack's own protection limit the current.
The R303 role text "a reversed pack keeps BATA_F negative and U301 off" is true only when the bus is dead beforehand.
PRT-009 is marked open in the file, but for the -0.34 V clamp level, not for this case.
Smallest fix: write this case into the PRT-009 analysis and decide between (a) a logged exception (keyed Mini-Fit, pack
harness polarity test in the build procedure, A pack fitted first), or (b) a controller with reverse-current blocking in
this position (the LM74910 / LM7480 files are already in the repo). Do not mark PRT-009 passing on the present circuit.

### H2 (HIGH) Inrush capacitor to GND on the reverse-battery stage is outside what the datasheet shows
File: `B03_hub.yaml` lines 23 to 25 (R304, C303), line 62 (HUB_RB_G).
Evidence: `refs/datasheets/txt/lm74502.txt` section 8.3.3.1 and Figure 8-2 (p.12) draw the RG + Cdvdt network on a single
FET "Q1" as a load switch. Nothing in the datasheet or in lm74502.md shows it on the back-to-back pair of Figure 9-1 in a
reverse-polarity application, and neither states what the GATE pin does when VS is negative (lm74502.md section 6 says
only that GATE is tied to SRC "whenever the enable conditions are not met", p.11, p.12, and gives the 0.4 to 2 ohm switch
for the EN high-to-low case, p.5). With a reversed pack on a dead bus the common-source node is pulled to about -14 V
through the Q301 body diode while C303 (22 nF, at 0 V) holds the gate side through 1 k. If the internal GATE-to-SRC
switch is not active with VS negative, the gates get about 14.6 x 22 / (22 + 13.2) = 9 V [calc, Ciss 2 x 6.6 nF from
line 18] and both FETs turn on: the reversed pack is connected to the bus. If it is active, 1 k against 2 ohm keeps VGS
near zero and nothing happens. The datasheet does not say which.
Smallest fix: make R304 / C303 DNP on U301 (keep them on U601, where there is no reversed-supply case), or keep them and
make "reversed, current-limited bench supply on J301, scope VGS of Q302" a bring-up test that must pass before any pack
is connected. Note that R303 already pre-charges the bus.

### H3 (HIGH) JP1201 and JP1202 fitted together: circulating current with no protection that sees it
File: `B12_starlink.yaml` lines 129, 131, 214 to 215.
Evidence: both links fitted ties SL_30V to SL_VIN, so the boost output is its own input. Once SL_BOOST_EN is high the
LM5123 sees VOUT far below 30 V and drives full duty; the inductor gets VIN during the on-time and almost nothing to reset
it in the off-time, so the current climbs to the peak limit, 10.69 / 12.00 / 13.33 A with R1212 (line 71), and
lm5123-q1.md section 6 quotes p.26: "boost converters cannot provide the peak current limit protection when the output
voltage is close to or less than the input supply voltage". The current circulates SL_VIN -> R1212 -> L1201 -> Q1204 ->
JP1201 -> JP1202 -> SL_VIN. It does not pass R1201, so the LM74910 breaker never sees it; the battery only supplies the
losses. JP1201 is specified for 2.75 A (line 129) and L1201 for 11.5 A rms (line 75). SL_PG stays low, the dish gets
battery voltage. With the boost never enabled the two links are harmless. The only safeguard is a note and silkscreen.
Smallest fix: make it mechanically impossible: one shared footprint (common pad on SL_OUT, the two parts overlapping so
only one body fits), or one 3-pin link position. Then delete "never fit both".

### H4 (HIGH) J1001: +5 V sits directly above ID_SD and ID_SC, and PI_3V3 sits above GND
File: `B10_pi.yaml` lines 88 to 93 (table), 175, 178, 181, 182.
Evidence: columns are (1,8) (2,9) (3,10) (4,11) (5,12) (6,13) (7,14) (connectors.md slot 6; my reading of SD-43045-001
p.1). As drawn: column 6/13 = ID_SD under +5 V, column 7/14 = ID_SC under +5 V, column 1/8 = GND under PI_3V3.
- The statement "no column holds +5 V and GND" is true, but column 1/8 holds a supply (the Pi's 3.3 V, an input from the
  Pi) and ground, so "no column carries both a supply and ground" fails.
- rpi5.md line 108: Pi GPIO "aren't 5 V tolerant ... can cause permanent damage"; rpi5.md concern 9: "a 5 V to signal
  short ... is fatal to the Pi". ID_SD / ID_SC are GPIO0 / GPIO1 with nothing but 3.9 k on them (hat_plus.md p.6).
- A 2-circuit spare-load plug is one column (connectors.md section 14 item 3 and note A). Partly inserted in column 6/13
  or 7/14 it puts a load between +5 V and an ID pin, i.e. 5 V on GPIO0 or GPIO1 through the load.
The two unused circuits (11, 12) are over SDA / SCL, where they protect nothing.
Smallest fix (same part, same counts): keep +5 V on 13, 14 and leave 6, 7 empty beneath them; ID_SD / ID_SC to 11, 12;
move PI_3V3 off circuit 8 so that the three ground columns carry only heartbeat, shutdown request and one more 3.3 V
signal above them (for example 8 = heartbeat, 9 = shutdown, 10 = SDA, 4 = SCL, 5 = PI_3V3). Re-issue the F1 table for
board and harness together.

### M1 (MEDIUM) Every enable pull-down is 10 k; the repo's own RP2350 file asks for 8.2 k or less
Files: B01 lines 75, 80; B03 line 52; B10 lines 58, 115; B12 lines 53, 54; B13 lines 65, 67; B14 R1402; B16 R1602; B17 R1703.
Evidence: rp2350a.md 6a (DS p.1359, p.1360): on stepping A2 a pad with the input buffer on sources "typically around
120 uA" and "8.2 k or less will overcome" it; rp2350b.md concern 3: "external pull-down of 8.2 k or less on every enable
line". 120 uA x 10 k = 1.2 V [calc]: above the LM74502 EN rising minimum 1.16 V (lm74502.md p.5), above the TPS2553 VIH
1.1 V (B14 header), above the 0.8 V OFF level of the TPS16630 SHDN (tps1663.md p.9) and above the NX138BK threshold
(0.5 V min). After a reset the buffer is off, so the blank-MCU default holds; the exposure is any firmware state that
turns the input buffer on, and whatever the boot ROM does (not in the repo). Smallest fix: 8.2 k or 4.7 k on every EN net.

### M2 (MEDIUM) Four ceramic capacitors run above 50 % of rating in normal operation
`B03` line 24 C303 (50 V at 28.5 V = 57 %), line 50 C603 (50 V at 14.6 + 13.9 = 28.5 V normal, 40 V in the file's own
surge case = 80 %); `B12` line 43 C1206 (50 V at up to 29.1 V = 58 %), line 48 C1203 (25 V at up to 14.1 V = 56 %; the
same job in B3 uses a 50 V part). Evidence: voltages are the files' own net values. Fix: 100 V for the three gate
capacitors, 50 V for C1203.

### M3 (MEDIUM) Bypass configuration (JP1202 in, JP1201 out) is not rated end to end
`B12` lines 123, 127, 131. (a) The dish on the battery bus draws about 5 A at 12 V and more at 10.5 V for 60 W [calc];
one 20 AWG circuit of J1201 is 5.5 A, 4.4 A at 80 % (line 123), and the breaker does not act below 9.5 A (line 28). The
file says "the load must stay inside that" but nothing enforces it. (b) D1204 (stand-off >= 36 V, clamp < 60 V) is the
only clamp on the cable in this mode; the ideal diode Q1201 blocks the way back to the battery TVS, so a cable surge
reaches C1213 (35 V) and Q1202 (40 V). Fix: make two wires per pole (or 18 AWG) mandatory in the harness table, and
either a second TVS footprint for the bypass case or an explicit "bench fallback only, no outdoor cable" limit.

### M4 (MEDIUM) Battery A header is the same part as the dock headers, and is over the 80 % rule
`B03` lines 9 to 10, 58. J301 = 39-30-1020 "same as the dock ports" (connectors.md slot 2): the A-pack plug mates fully
with a dock header and a B-pack harness with J301, against SPEC 1.3 "every board connector is a different size or key";
connectors.md section 14 still assumes a 6-circuit battery header. BATA_P is declared 7.3 A; 20 AWG HCS in a 2-circuit
housing is 9 A (HCS-PS p.9, verified): 81 %, not the "78 %" in the note, before any 45 C allowance, and the 10 A fuse
allows 111 %. CON-001 (4-pin, 2 per pole) and PWR-024 (15 A) are both departed from. Fix: log both in DECISIONS for Adi;
choose a different circuit count or family for one of the two.

### M5 (MEDIUM) PV-side nets are declared at 87.1 V against 85 V pin limits and 100 V parts
`B01` lines 207 to 224; `B02` line 19. bq25756.md section 3 (p.6): VAC, ACP, ACN, SW1 85 V absolute maximum.
5.0smdj54ca.md concern 2 says the same. Q101, Q102, Q201, D101, D102, D103, C101 to C107 are at 87 % of 100 V in a surge;
the 100 V ceramics C108 to C114, C116, C117 are at 52 % at the 52 V cold Voc, in normal use. SPEC B2 ("clamp <= VAC abs
max") is not met. This is logged (D-011, pv_input.md) and waits for Adi; it must not be shown as passing.

### M6 (MEDIUM) J1402 still mates with the env header J1601
`B14` J1402 (SM04B-GHS-TB, 4 circuits) and `B16` J1601 (BM04B-GHS-TBT, 4 circuits) take the same GHR-04V-S plug
(connectors.md slot 7). The file's own QUESTION states the result: Pi VBUS on J1601 pin 1 = GND. D-014's purpose is not
met until J1402 gets its own count (3 or 7 per connectors.md section 14 proposal 1).

### M7 (MEDIUM) TLV8802 buffer: thin input-range margin and an unproven ADC drive
`B13` lines 43, 54, 57. (a) Range: tlv8802.md section 5 (p.5) gives V+ - 0.9 V, stated at 5 V only (its NOT FOUND list
says no 3.3 V figure). At the 3.2 V rail the file assumes that is 2.30 V against 2.19 V worst case in current limit:
0.11 V; the minimum of +3V3_AON is not stated in these blocks, and at 3.135 V the margin is 45 mV [calc]. Above the range
the reading is wrong, not damaging. (b) Load: no capacitor at the pad and 1 k in series satisfies the 50 pF rule (p.13).
But the "-1.0 %" figure treats the op-amp as a zero-ohm source; its open-loop output impedance is 90 k and bandwidth
6 kHz (p.5), against an ADC that is "over 100 k" and samples in 2 us (rp2350b.md line 221). Whether the pad settles
depends on how long the mux rests on the channel: not shown anywhere. (c) Supply cases: rail up, 12 V bus off: IMON is
0 V through 20 k, the output sits within 10 mV + 4.5 mV of ground (p.5), read as up to about 26 mA [calc at 0.558 V/A].
Bus up, rail down (only with a failed 3.3 V regulator): up to (5 - 0.3) / 10 k = 0.47 mA flows through the input diode
into the dead rail; the output state is "NOT FOUND" in tlv8802.md section 12. Fix: lower R1302 / R1312 one step (18 k)
for range margin, and add a firmware rule (select channel, wait >= 1 ms, convert) with a bench check.

### M8 (MEDIUM) D1801 has four pin names for a six-pin part; stale `ds: MISSING` fields
`B08` line 110: pins [IO1, IO2, VBUS, GND], but usblc6-2sc6.md section 2 gives six pins (1 and 6 = I/O1, 3 and 4 = I/O2,
2 GND, 5 VBUS) and B14 / B16 use six names for the same part. Two pads would be unassigned at capture. The datasheet
files exist for USBLC6-2SC6, PESD5V0S1BL, BZT52C12 and the WSL2512 shunt while D1401, D1601, D1801, D1701 to D1703, D202,
R101, R102 still say `ds: MISSING`. R1801 / R1802 (CC pull-downs) have no value: the port is not usable from a C-to-C
host until that is sourced.

### M9 (MEDIUM) Parts that decide a rating are still `TBD`
JP101, JP1002, JP1201, JP1202 (current-rated links), D1204, D1201, D1202, D1203, D1301, D1302, R1201, R1212, C1403. None
can be checked for voltage, current, leakage or pin order. D1204's pin order is left open in the file itself.

### M10 (MEDIUM) Dummy-load points are test points
`B01` line 200 (TP111, up to 3 A at the default ceiling), `B10` line 127 (TP1001, up to 5 A), `B12` TP1202. A probe pad is
not a load terminal. Fix: a pair of solder pads or a 2-pin footprint beside each isolation link.

### L1 (LOW) `B01` line 72: R110 role still says "VBAT_SYS to FB"; the net is CHG_BAT (line 260). Correct connection, stale text.
### L2 (LOW) `B13` line 94 comment says "J1301 pin 1" for the output; the net uses J1301.2 (correct per slot 5). `B10` line 127 "ANODE side" for a point on the buck side of JP1002.
### L3 (LOW) REL-009 is met for the load disconnect and the Pi rail only (JP601, JP1001); Starlink, spares, AudioMoth and env port have no force-on. Declared open (D-016 F9).
### L4 (LOW) TS pin (U101.8) unprotected against a reversed pack through the NTC lead: the file's own QUESTION at J101, still open. Needs closing before Gate 1.
### L5 (LOW) J201 39-30-1060 has no LCSC number; J101, J1401, J1601, J1701 likewise. The top-entry GH pin 1 position and the Qwiic order are unverified, as the files say.

## 3. Checks that passed (short)
- J1201: circuits 1, 3 = GND and 2, 4 = +30 V are true columns (verified on the drawing). Row neighbours 1-2 and 3-4 are
  GND next to +30 V; unavoidable in a 2x2.
- J201: PV- on 1, PV+ on 3, 2 / 4 / 5 / 6 empty: no column and no row neighbour pair carries both poles.
- J1301 / J1302: circuit 1 GND, circuit 2 output, as slot 5. One column, so supply above return, unavoidable.
- J1801: all 16 names match the slot 8.1 table; A8, B8 in nc.
- NX138BK: 1 G, 2 S, 3 D; sources to GND, drains at <= 3.47 V against 60 V. PMEG10010ELR: pin 1 = K; D101 / D102 anode on
  the DRV_SUP side, D302 anode on GND. TLV8802 pins 1 to 8 as the DGK table. 35SVPF39M: P on the positive net on all five.
- Links: R110 and R106 on CHG_BAT, R1004 on PI_5V_BUCK, R1226 and U1202.3 on SL_30V: each regulator stays closed-loop with
  its link out. C1017 keeps the LM74700 ANODE capacitor with JP1002 out.
- Defaults: LOAD_EN, PI_5V_EN, PI_SHDN_REQ, SL_SW_EN (+SLEEP), SL_BOOST_EN, SP1_EN, SP2_EN, AM_EN, ENV_EN, BTN_LED,
  CHG_VABS, CHG_ICHG_HI all pulled low; PCA9306 enables follow the switched rails; JP601 gives 3.15 V and JP1001 2.84 V
  [calc], both above threshold.

## 4. What I could not check, and why
- Mini-Fit, GH, USB-C and coin-cell drawings: connectors.md read them as images and the text layers carry no usable
  positions. I re-read only the Micro-Fit right-angle drawing. Circuit 1 on every footprint still has to be confirmed.
- NX138BK, PMEG, TLV8802, LM74502 pin numbers: checked against the `.md` files (which say they were checked on rendered
  pages), not re-rendered by me.
- LM74502 gate behaviour with VS negative (H2), LM5123 behaviour with VOUT tied to VIN (H3): not in the datasheets; the
  conclusions are circuit reasoning and need a bench test.
- 35SVPF39M: which pad carries the polarity mark, and any reverse or surge voltage rating (bulk_caps.md NOT FOUND list).
- Parts listed in M9; the Qwiic order; USB Type-C Rd value; the boot ROM's pad settings; the +3V3_AON minimum.
- The calcs (`state/calcs/`) were used only where a finding needed a number; they were not re-run. B04, B07, B15 and the
  rest of B08 were not reviewed.
