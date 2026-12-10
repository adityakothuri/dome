# U105 OUT (pin 9, CHG_BUS) below -0.3 V? (sheet 10; RISKS sheet 10 round 2 item 1)

9 Dec 2026, close-out. Hand calc, nothing applied. [calc] = arithmetic here.

## Verdict
**YES.** In the present design CHG_BUS, and with it U105 pin 9, goes below -0.3 V in one event: an A pack lands reversed while
its charge path is on (daylight, charger running, that pack's NTC inside 0.9 to 44.6 C). In normal running, at night, and with
the A path off it does not. The fix below is proposed, NOT applied.

## Rating
- LM74800-Q1 Abs Max (lm7480-q1.pdf p.4; txt lines 232-233): OUT to GND **-0.3 V min while V(A) > 0 V**; with V(A) <= 0 V the
  floor is V(A). No time allowance is given.
- U105 A = CHG_LINK (charger side), OUT = CHG_BUS (Q109 source), sheet 10.

## Why the back-to-back A path does not stop it
- U304 / U324 (LM74800, A = A1_CHG_IN behind R317, OUT = PK_A1; Q307 DGATE, Q308 HGATE; B03_hub.yaml lines 34-36). A reversed
  pack pulls PK_A1 negative, held at minus the forward drop of the crowbar D306 (SMDJ16A, forward 'about 1 V' and more at
  hundreds of amps; tvs_bat_smdj16a.md 6, p.2). Current then flows **forward**, CHG_BUS -> Q307 -> Q308 -> PK_A1.
- The LM74800 turns its FETs off only on EN/UVLO low, OV, or VS undervoltage (p.16); reverse-current blocking acts on
  OUT-to-A current only. A forward current is not blocked. EN stays high: A1_CHG_EN follows the NTC on its own lead (J101),
  not the power leads. VS (A1_DC_MID) leaves its 3 V operating minimum (p.5) only as CHG_BUS itself falls, and the gate-off
  time after VS collapse is not in the datasheet, so it is not credited.
- CHG_BUS (231 uF, pack_isolation_a1.md 3.2) is therefore discharged into the reversed pack and then pulled negative until
  D107 (FSV12100V, K = CHG_BUS, A = GND) and the charger's body diodes catch it: D107 VF 0.485 V typ at 5 A, 0.598 V typ /
  0.670 V max at 12 A (fsv12100v.pdf p.2); the event currents are 128 to 861 A (pack_isolation_a2.md 3.1), far above any
  figure on the sheet. Declared floor in the intent: -1.0 to -2.2 V (_shared.yaml CHG_BUS note).
- Duration below -0.3 V: 8 to 28 us (pack_isolation_a2.md 3.1, column 'CHG_BUS below -0.3 V'; that model had the D-017
  stage open the loop; with V7 nothing on the board opens it until F301 or the pack's protection acts, so this is a lower
  bound).
- Margin: -0.49 V (D107 at only 5 A) against -0.3 V = 0.19 V over the rating at the most favourable point [calc]; -1.0 to
  -2.2 V at the declared floor.
- The same holds for U502 SENSE1+..4+ (PAC1954, also on CHG_BUS) and for the dock paths when the Pi has P1 / P2_CHG_EN high.

## Smallest fix (proposed, NOT applied; owner + TI to confirm)
A Schottky to GND on CHG_BUS alone **cannot** do it: D107 already is that Schottky (TI's remedy, p.33 section 11.1), and no
Schottky holds 0.3 V at hundreds of amps. The smallest change that keeps pin 9 inside its rating is to separate the pin from
the rail:
- **R (new) 10.0 k 1 % 0603 in series from Q109 source / CHG_BUS to U105 pin 9, and a BAT54HT1G (LCSC C21107, already on the
  BOM as D1202) from GND (A) to pin 9 (K).** At the -2.2 V floor the pin current is (2.2 - 0.25) / 10 k = 0.2 mA [calc];
  BAT54HT1G VF 0.24 V max at 0.1 mA, 0.32 V max at 1 mA (bat54ht1g p.2) -> about 0.26 V at 0.2 mA, inside -0.3 V at 25 C
  [calc, log interpolation]. Below about 0 C the BAT54 VF rises (no cold maximum on file): bench check at the cold end.
- Cost to check before fitting: OUT carries the HGATE discharge (HGATE is tied to OUT internally when off, p.15); 10 k with
  Q109 Ciss 2.1 nF typ (bsc070n10ls5.md, p.4) slows the HGATE-OUT turn-off to about 21 us tau [calc]. The OUT pin bias
  current in normal running is not in the datasheet (only I(OUT) 1 uA max in reverse polarity, p.5): measure the drop. TI has not published this arrangement: get TI's written OK on a series resistor in OUT.
- Zero-part alternative already on file: the procedure 'unplug PV and wait 30 s before changing an A pack'
  (pack_isolation_a2.md 3.4) removes the event (REGN down -> A1_CHG_EN low -> U304 off; CHG_BUS bled by R143).
