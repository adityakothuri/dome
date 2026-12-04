# External DC surge arrester (SPD) at the PV cable entry: candidates and coordination with D201

Written 4 Dec 2026 (research note, hand-written, no script). Feeds the open item in `calcs/pv_cable.md` section 3 and `calcs/pv_input.md` section 7 item 1 (D-004, RISKS R-016 / exception 19). **No product is chosen; nothing here is approved.** [calc] = arithmetic here; ASSUMED = not on file; [inference] = engineering reading, not a datasheet sentence.

## 1. What the arrester must do (from `pv_cable.md` 3, `pv_input.md` 2 and 3)
1. Suit a floating DC PV string (PV- is not earthed; the board has no earth): + to PE and - to PE, plus line to line.
2. Continuous operating voltage >= 1.1 x 52 V cold Voc = 57.2 V; also above the 59.1 V worst hot-plug ring (`pv_cable.md` 2).
3. Hold the line-to-line voltage low enough that D201 (5.0SMDJ54CA) carries no more than **41 A** (10/1000 us, 85 C) or **52 A** (25 C): that is the current at which D201's clamp reaches the charger's 85 V abs max.

Board numbers used (all from `datasheets/5.0smdj54ca.md` and `pv_input.md` 2): D201 VBR max 66.3 V at 25 C, 70.3 V at 85 C; dynamic resistance 0.36 ohm (two-point line, max-VBR part). Wiring from the arrester to J201: **ASSUMED** 0.3 m one way, about 0.3 uH loop inductance (0.54 to 1.46 uH/m, `pv_cable.md` 2) and 8 mohm loop resistance (16 AWG, ASSUMED). Field cable (20 to 80 m) is upstream of the arrester, so it does not decouple the arrester from the board.

The board limit as a voltage [calc]: D201 at 41 A and 85 C = 70.3 + 41 x (0.36 + 0.008) = **85.4 V**. Whatever the arrester does, **the line-to-line voltage at J201 during the surge must stay at or below about 85 V**, and the only thing that can hold it there is either D201 (up to 41 A) or the arrester itself.

## 2. Candidates (page-cited in each note)

| | Bourns 1440-PV-48-D | Phoenix VAL-SEC-T2-2X2+0-48DC-FM (1567353) | CITEL DS230S-48DC (390411) | DEHN DG SE DC 60 (972 110), x2 |
|---|---|---|---|---|
| Note | `datasheets/bourns_1440.md` | `datasheets/phoenix_val_sec_t2_2x2_48dc.md` | `datasheets/citel_ds230s_48dc.md` | `datasheets/dehn_dg_se_dc_60.md` |
| Standard | IEC/EN 61643-31 (PV), Class I+II | IEC 61643-11 and -31, T2; UL Type 1 | IEC 61643-11 Class II; UL 1449 Type 4CA | IEC 61643-11 type 2 |
| PV-coded / floating PV | PV application code; V config +/PE, -/PE; floating not stated | "for DC sources with **linear** characteristics"; floating not stated | not PV-rated; floating not stated | not PV-rated, single pole; floating not stated |
| Uc (Ucpv) | 85 V DC (Ucpv not named) | 75 V DC | 65 V DC (MCOV) | 60 V DC per pole |
| Uc / 57.2 V rule | pass (1.49) | pass (1.31) | pass (1.14) | pass (1.05), only 0.9 V over the 59.1 V hot-plug ring |
| In (8/20) | 20 kA | 20 kA | 10 kA (UL) / 15 kA (IEC sheet) | 12.5 kA |
| Imax / Iimp | 50 kA / 7.5 kA | 65 kA / 5 kA | 30 kA / not stated | not stated |
| Up to PE | <= 0.6 kV | <= 0.5 kV | MLV 540 / 560 V | <= 0.5 kV |
| Up line to line | not stated; ~1.2 kV (2 elements in series) [calc] | **<= 0.9 kV** | MLV 710 V [A]; Up 300 V at In, **230 V at 3 kA** [B, mode not stated] | not stated; ~1.0 kV (2 poles) [calc] |
| Lower-current residual / V-I curve | not stated | not stated | 230 V at 3 kA only | not stated |
| Response time | not stated | <= 25 ns | not stated | <= 25 ns |
| Temp / IP | -40..+85 C / IP 20 | -40..+80 C / IP20 | -40..+85 C / IP20 | -40..+80 C / IP 20, indoor |
| Indication | mechanical + remote contact | optical + remote contact | 2 mechanical + remote contact | green/red window |
| Lead length / PE size guidance | not stated | not stated | not stated | not stated |
| Price / stock | not checked | not checked | not checked | not checked |

Bourns (p.1) and CITEL ([A] p.1) state MOV technology; DEHN and Phoenix do not name theirs. The ratio column is Uc / 57.2 V. None publishes a V-I curve below 3 kA.

## 3. Coordination: how much reaches D201, and does the charger stay under 85 V?

**Mechanism.** The arrester and D201 are in parallel, joined by about 0.3 uH and 8 mohm (ASSUMED). D201 conducts from 60 to 70 V; an MOV arrester rated for Uc >= 57.2 V conducts almost nothing at that voltage (each sheet caps the leakage at its Uc: Bourns < 100 uA at 85 V, Phoenix <= 50 uA at 75 V). So the low-voltage part, D201, takes the surge first, and keeps taking it until the J201 voltage has risen to where the arrester starts to carry current. The wiring between them does not help: its time constant is 0.3 uH / 0.368 ohm = **0.8 us** [calc], against an 8/20 us surge, so D201 sees the near-DC share within a microsecond. The node voltage during the surge is set by the arrester's residual voltage at its share of the current, and D201's current is then I = (V_node - 70.3) / 0.368 [calc].

| Candidate | Line-to-line voltage at In (source) | D201 current at that node voltage [calc] | Charger pins at | Under 85 V? |
|---|---|---|---|---|
| Bourns 1440-PV-48-D | ~1200 V [calc, 2 x 0.6 kV] | ~3070 A | ~1.2 kV | **No** (14x) |
| Phoenix VAL-SEC-T2-2X2+0-48DC-FM | <= 900 V (p.4) | ~2260 A | ~0.9 kV | **No** (10.6x) |
| CITEL DS230S-48DC | 300 V at 15 kA [B]; 230 V at 3 kA [B]; 710 V MLV [A] | 624 A at 300 V; 434 A at 230 V; ~1740 A at 710 V | 0.23 to 0.71 kV | **No** (2.7x to 8.4x) |
| DEHN DG SE DC 60 x2 | ~1000 V [calc, 2 x 0.5 kV] | ~2530 A | ~1.0 kV | **No** (11.8x) |

These currents are upper-end figures (the real split depends on the arrester's V-I curve, which no sheet publishes); D201 would fail short long before they are reached (its 8/20 us rating is NOT IN DATASHEET), and the fuse F201 would then open. What is certain from the datasheets alone, without any curve:
- **Bourns:** at 85 V per element (170 V line to line [calc]) it carries only leakage (< 100 uA, p.1). So D201 takes the whole differential surge until J201 reaches at least 170 V, i.e. **at least (170 - 70.3) / 0.368 = 271 A** [calc] before the arrester takes any share. Charger exceeds 85 V at any differential surge over 41 A.
- **DEHN (two poles):** same argument with 2 x 60 V = 120 V: **at least 135 A** in D201 [calc] before the arrester shares; charger over 85 V above 41 A.
- **Phoenix, CITEL:** their line-to-line Uc (75 V, 65 V) is below 85.4 V, so the datasheets do not exclude some sharing near 85 V; but to protect the charger the arrester would have to carry every amp above 41 A while sitting at <= 85.4 V, i.e. at 1.14 x (Phoenix) or 1.31 x (CITEL) its own Uc. CITEL's only measured point is 230 V at 3 kA (3.5 x Uc); Phoenix's is 900 V at 20 kA. **Neither datasheet supports a clamp anywhere near 85 V at surge currents.**

**Answer: no product here can guarantee D201 <= 41 A or the charger <= 85 V in a differential surge of more than about 41 A.** An arrester at the cable entry does its real jobs: it holds both conductors within about 0.5 to 0.6 kV of earth in a common-mode surge (the board rides with the cable and has no earth, so D201 does not see common mode at all), and it diverts the kiloamps that would otherwise destroy D201 and the cable insulation. It does not hold the charger below 85 V.

**What the residual would have to be.** For the arrester alone to do it: line-to-line residual <= **85.4 V at the full surge current** (85 C), <= 85.4 V at 25 C as well (66.3 + 52 x 0.368) [calc]. That is about 1.5 x the 57.2 V Uc requirement. MOV and gas-tube arresters in these sheets sit at 3.5 to 20 x Uc at kA currents; no such product was found. Only a silicon (TVS-based) DC protector could approach it, and the low-voltage TVS-based DIN products seen in the search (Phoenix TERMITRAB / TTC series) are signal-class or have Uc 53 to 55.2 V (below the 57.2 V rule); none was downloaded or checked.

**What would make it coordinate (options for Adi, not proposals in the netlist):** a decoupling element between the arrester and J201, so that D201's current cannot rise past 41 A during the time the arrester is clamped above 70 V.
- Series resistance: R >= (V_res - 70.3) / 41 - 0.368 = **3.5 ohm** (CITEL at 3 kA) to **27 ohm** (Bourns L-L) [calc]. Not feasible: 3.5 ohm at 6 A Isc dissipates 126 W [calc].
- Series inductance: L >= (V_res - 70.3) x t / 41, with t = 20 us the time the arrester sits at its residual (ASSUMED, crude, 8/20 us half-value): **78 uH** (CITEL 230 V) to **550 uH** (Bourns ~1.2 kV) [calc]. It must carry 6 A DC continuously and not saturate below about 41 A; the stored energy it then hands to D201 is 0.5 x 78 uH x 41^2 = 0.07 J to 0.46 J [calc], small against D201's 10/1000 rating. Feasible in principle as a large power choke in the box, but it is a new block, needs its own datasheet, ringing check against the 84 to 146 uF input capacitance, and Adi's decision. The surge waveform at the site and the differential share of it are NOT ON FILE, so even this cannot be closed without an assumed surge level.

## 4. Pick (if one must be bought now)
**Bourns 1440-PV-48-D**, because it is the only candidate whose datasheet puts it in the PV standard (IEC 61643-31) with a PV application code, a V configuration that matches a floating string (+/PE and -/PE), a DC short-circuit rating for PV (Iscpv 25 kA) and the widest Uc margin (85 V: 1.63 x the cold Voc, well clear of the 59.1 V hot-plug ring). Its higher line-to-line level does not change the conclusion: none of the four coordinates with D201 on its own. If a decoupling choke (section 3) is adopted, the CITEL DS230S-48DC's lower residual (230 V at 3 kA) would need the smallest choke (78 uH against about 550 uH), but CITEL does not rate it for PV and its two sheets disagree on the protection level; that trade is for Adi.

## 5. NOT ON FILE / open
- V-I curve of any candidate below 3 kA; line-to-line Up for Bourns and DEHN; Ucpv for all four; lead-length and PE-size guidance (none of the four sheets gives it).
- Site surge exposure (8/20 us level, common vs differential share); arrester-to-J201 wiring length (ASSUMED 0.3 m); D201's 8/20 us rating.
- Price and stock: not checked for any candidate.
