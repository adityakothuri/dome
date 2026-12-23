#!/usr/bin/env python3
"""Harsh audit, block L2: connector currents, DFM margins, coating leakage, swap consequences.
Run from the repo root:  timeout 300 python3 audit/tools/calcs_L2.py
Every line prints inputs, the equation and its source, and the result. IDs C-01.. are cited in the review.
"""

def line(cid, text):
    print(f"[{cid}] {text}")

HCS = "refs/datasheets/txt/molex_ps-45750-001-001_minifit_plus_hcs.txt p.9 (wire-to-board table)"
STD = "refs/datasheets/txt/molex_ps-5556-001-001_minifit.txt p.8 Table 3 (brass, W-W and W-B)"
UF3 = "refs/datasheets/txt/molex_ps-43045-001_microfit.txt p.8 4.3 (W-B)"
LPM = "refs/datasheets/littelfuse_lpmini_0891.pdf p.1 Ordering Information: 110 % -> 360,000 s min"

# ---------------- C-01..C-08 connector current per terminal ----------------
def pct(i, r):
    return 100.0 * i / r

# sustained current a 10 A LP-MINI fuse lets through without opening (110 % row: 360,000 s minimum = 100 h)
I_fuse_hold = 1.10 * 10.0
line("C-00", f"F301/F321/F401/F431 0891010: holds 110 % x 10 A = {I_fuse_hold:.1f} A for >= 100 h ({LPM})")

I_bank = 12.6   # FACTS F9 / ARCHITECTURE_V7 'Calcs on V7': bank worst case
I_lfh = 7.0     # FACTS F1: LF-H pack '7 A' (rating or trip: UNKNOWN)
I_pv = 7.32     # state/calcs/derating.md J201 row, from charger_bq25756.md section 3
I_sl = 5.0      # FACTS F9: Starlink path designed for 5 A
I_pi = 5.0      # FACTS F9: Pi rail 5 A
I_am = 0.562    # U1401 TPS2553 ILIM max as netlisted (ALL.txt U1401 'ILIM 448 / 502 / 562 mA')

rows = [
    # ref, case, I, rating, rating source
    ("J201 PV", "HCS 16 AWG, 6-ckt dual row W-B", I_pv, 10.0, HCS),
    ("J201 PV", "std 5556 brass 16 AWG, 4-6 ckt", I_pv, 8.0, STD),
    ("J301/J321 A pack", "HCS 18 AWG, 4-ckt W-B, I = LF-H 7 A", I_lfh, 9.5, HCS),
    ("J301/J321 A pack", "HCS 20 AWG, 4-ckt W-B, I = LF-H 7 A (HARNESS allows 20 AWG)", I_lfh, 8.0, HCS),
    ("J301/J321 A pack", "HCS 18 AWG, one pack carries the bank up to the fuse hold (ideal-diode OR)", min(I_bank, I_fuse_hold), 9.5, HCS),
    ("J301/J321 A pack", "std 5556 brass 18 AWG 4-6 ckt (enclosure BOM pre-crimped leads, terminal type UNVERIFIED), 7 A", I_lfh, 8.0, STD),
    ("J401/J431 dock", "HCS 16 AWG, 2-ckt W-B, I = bank 12.6 A (designer derating.md row)", I_bank, 12.5, HCS),
    ("J401/J431 dock", "HCS 16 AWG, 2-ckt W-B, I = fuse hold 11 A", I_fuse_hold, 12.5, HCS),
    ("J401/J431 dock", "std 5556 brass 16 AWG 2-3 ckt (enclosure BOM D6/D7), I = fuse hold 11 A", I_fuse_hold, 9.0, STD),
    ("J1201 Starlink", "JST VH 16 AWG standard header 10 A (jst_vh.txt p.1)", I_sl, 10.0, "refs/datasheets/txt/jst_vh.txt p.1 'Current rating: 10 A'"),
    ("J1001 +5V (2 circuits share 5 A)", "Micro-Fit 22 AWG 24-ckt column W-B (interpolated '*3.5')", I_pi / 2, 3.5, UF3),
    ("J1001 +5V one crimp open", "Micro-Fit 22 AWG, all 5 A on one circuit", I_pi, 3.5, UF3),
    ("J1001 GND (6 circuits share 5 A)", "Micro-Fit 22 AWG", I_pi / 6, 3.5, UF3),
    ("J1401 AM_VBUS", "JST GH 1.0 A at AWG 26 (jst_gh.txt p.1), I = TPS2553 ILIM max", I_am, 1.0, "refs/datasheets/txt/jst_gh.txt p.1"),
]
for i, (ref, case, I, R, src) in enumerate(rows, 1):
    p = pct(I, R)
    verdict = "PASS <= 80 %" if p <= 80 else ("MARGINAL 80-100 %" if p <= 100 else "OVER RATING")
    line(f"C-{i:02d}", f"{ref}: {case}: I = {I:.2f} A / rating {R:.1f} A = {p:.0f} % -> {verdict}  [rating: {src}; ratings are a 30 C rise over room ambient, no box-air derating given]")

# Box air: the rating is a 30 C rise over ambient (HCS p.9 note; Micro-Fit p.8 note 2). Contact temperature at rated current in box air:
for t_air in (45.0, 70.0):
    line("C-20", f"contact temperature at full rated current = box air {t_air:.0f} C + 30 C rise = {t_air + 30:.0f} C "
                 f"(housing limit 105 C: JST VH / GH p.1 '-40 to +105 C including temperature rise'; Mini-Fit limit UNVERIFIED in the files read)")

# ---------------- C-30 coating: uncoated test-pad leakage that would enable a dock charge path ----------------
V_pk = 14.6           # P2_PK at full pack (FACTS F1/F2 14.6 V peak)
V_th = 1.195          # LM74800 V(UVLOR) min, refs/datasheets/txt/lm7480-q1.txt p.5 line 337
R460, R459 = 33.2e3, 2.7e3   # ALL.txt R460, R459
for label, Rdown in (("Pi absent (R459 2.7 k holds P2_CHG_EN)", R460 + R459), ("Pi driving P2_CHG_EN low", R460)):
    R_leak = Rdown * (V_pk / V_th - 1)
    line("C-30", f"TP434 (P2_PK) to TP437 (P2_CHG_ENP, U437 EN) edge gap 1.0 mm, both bare by out/COATING.md: "
                 f"EN reaches V(UVLOR) {V_th} V when R_leak <= Rdown x (V/Vth - 1) = {Rdown/1e3:.1f} k x ({V_pk}/{V_th} - 1) = {R_leak/1e3:.0f} k ({label})")

# ---------------- C-40 DFM margins against JLCPCB (capabilities page read 18 Dec 2026) ----------------
dfm = [
    ("min track width, every copper layer", 0.150, 0.15, "2 oz multilayer track/space 0.15/0.15"),
    ("via 0.4/0.2: pad minus hole", 0.40 - 0.20, 0.10, "'Via diameter should be 0.1mm (0.15 preferred) larger than via hole'"),
    ("via 0.45/0.2: pad minus hole", 0.45 - 0.20, 0.10, "same"),
    ("J1001 PTH ring (1.50 pad, 1.02 hole) on 2 oz outer", (1.50 - 1.02) / 2, 0.254, "PTH annular ring 2 oz multilayer '0.254 mm or above'"),
    ("U106 smallest pad gap (different nets)", 0.150, 0.15, "SMD pad to pad clearance (different nets) 0.15 mm"),
    ("U106 pad gap for a mask dam on 2 oz", 0.150, 0.20, "2 oz any colour: min pad spacing 0.20 mm for a soldermask bridge"),
    ("U101/U1201/U465/U501 pad gap for a mask dam on 2 oz", 0.200, 0.20, "same"),
    ("smallest via hole-to-hole (DRC warnings)", 0.4152, 0.20, "Via hole-to-hole spacing 0.2 mm"),
    ("copper fill to routed edge (VBAT_SYS F/B.Cu, GND In1/In4)", 0.300, 0.20, "Copper clearance from routed board edges >= 0.2 mm"),
]
for name, have, need, rule in dfm:
    line("C-40", f"{name}: {have:.3f} mm vs JLC {need:.3f} mm ({rule}) -> {'OK' if have >= need - 1e-9 else 'BELOW'}{' (at the limit)' if abs(have-need) < 1e-6 else ''}")

# ---------------- C-50 paste coverage on exposed pads (layout_L2.py paste) ----------------
for ref, pad_area, paste_area, maker in (
        ("U101 EP 3.5 x 4.5", 3.5 * 4.5, 11.30, "bq25756.pdf p.82 example stencil: 72 % printed coverage"),
        ("U1201 EP 2.65 x 4.0", 2.65 * 4.0, 9.80, "btg7016a-1epw.pdf p.80 Figure 56: two 1.85 x 2.65 apertures = 9.81 mm2"),
        ("Q101..Q109, Q201 pad 8 4.56 x 4.00 (full paste)", 4.56 * 4.00, 4.56 * 4.00, "BSC070N10LS5 stencil NOT ON FILE")):
    line("C-50", f"{ref}: paste {paste_area:.2f} / pad {pad_area:.2f} mm2 = {100*paste_area/pad_area:.0f} % ({maker})")

# ---------------- C-60 swap consequences (identical headers) ----------------
swaps = [
    ("A1 power <-> A2 power (J301/J321, same 4-way part)", "pins identical (1 GND, 3 pack +): no electrical fault; each pack's charge window is then read from the OTHER pack's NTC (J101 gates the J301 path, J102 the J321 path); both packs are in the same box"),
    ("dock R <-> dock L power (J401/J431, same 2-way part)", "pins identical: no electrical fault; each wing is charged on the other wing's NTC reading (J402 -> U465 for the P1 path), and the U502 channel 3/4 labels swap; wings sit on opposite sides of the dish (sun / shade): a hot wing can be charged"),
    ("any NTC lead into any of J101/J102/J402/J432 (same 2-way GH, the four TEWA leads in the enclosure BOM D17 are identical 1.5 m parts)", "every combination reads as a plausible 10 k NTC: nothing in hardware or software can detect it (ORDER_NOTES section 7 says the same)"),
    ("dock 2-way plug into one column of J301 (4-way)", "right column = cells 1 (GND) / 3 (BATA1_P): correct polarity, the wing lands on the A1 path and is gated by A1's NTC; left column = cells 2 / 4 (no connection): nothing; whether the 2-way housing enters a 4-way header and latches is UNVERIFIED"),
    ("A-pack 4-way plug into J401 (2-way)", "the 9.6 mm wide 4-way receptacle (SD-5557 p.1 table: 4 ckt A = 9.60) cannot enter the 2-way shroud: impossible"),
    ("AudioMoth 5-way GH plug into J1701 (6-way)", "AM VBUS <- UI_LED_A, D- <- UI_LED_K, D+ <- PWRBTN_A, GND <- PWRBTN_B: the AudioMoth's ground is tied to a Pi J2 pad; can look like a button press; whether a 5-way GH enters a 6-way header is UNVERIFIED"),
]
for i, (what, effect) in enumerate(swaps, 1):
    line(f"C-6{i}", f"{what}: {effect}")
