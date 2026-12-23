# Brief for datasheet extraction (Phase 1)

You are extracting facts from component datasheets for a real board that will be
manufactured once and deployed unattended in a rainforest. A previous AI-made version of
this board was rejected partly because of expected hidden mistakes. The number one killer
of AI-designed boards is a pin number or rating written from memory. So:

## Rules
1. **Only write what the datasheet text in front of you says.** Every pin number, name,
   rating, threshold and address carries its page as `(p.N)`, where N is the number in the
   `=== PAGE N ===` marker above that text. If you cannot find a fact, write it under
   "NOT FOUND". Never fill a gap from memory, and never guess.
2. The text files come from `pdftotext -layout`. Tables are reliable; pinout **figures**
   come out scrambled. Take pin numbers from the "Pin Functions" table. If a table is
   ambiguous (merged rows, a pin number you cannot attribute), render that page and look at
   it: `pdftoppm -r 110 -f N -l N -png refs/datasheets/<file>.pdf <your scratch dir>/pN`
   then Read the PNG. Use a scratch dir under `/tmp`, not the repo.
3. Where a datasheet covers several package or device variants, list them, and fill the pin
   table for the variant named in your task. If no variant is named, do the table for each
   plausible one and say which you recommend for Dome A and why.
4. Follow `state/datasheets/_TEMPLATE.md` section by section. The pin table must cover
   100% of pins, including NC pins and the exposed pad.
5. Write one file per part: `state/datasheets/<part>.md`. Do not edit any other file in the
   repo. Do not commit.
6. The "CONCERNS" section matters most. Check each rating against the system numbers
   below and say plainly, with numbers, where our use is close to or over a limit, or where
   the part cannot do the job the SPEC gives it. Do not soften.
7. Read `state/SPEC.md` sections 1.1, 1.2 and 1.5 first so "Planned connection on Dome A"
   is right for the part's block.

## System numbers (from state/SPEC.md; "assumed" ones are marked there)
- Battery bus (VBAT): 4S LiFePO4, 9.2 V to 14.6 V, 12.8 V nominal. Up to 15 A on battery-side copper.
- PV input: two panels in series. Assumed Vmp about 36 V, Imp about 5.5 A, Voc about 44 V at
  25 C. Cold Voc is not yet calculated; use 50 V as a working worst case and say so. A TVS
  clamp will sit above that.
- Charger: 8 A hard ceiling into the battery, 5 mOhm battery sense resistor.
- Pi rail: 5.1 V at up to 5 A, made from VBAT.
- Starlink rail: 30 V at >= 2.2 A (about 60 W peak), boosted from VBAT as low as 10.5 V
  (so about 6.5 to 7 A input current).
- Always-on rail: 3.3 V, whole-board idle budget under 1 mA from the battery, fed by a
  diode-OR of battery and solar.
- Logic: 3.3 V. MCU is an RP2350A. One I2C bus mastered by the MCU.
- Ambient inside the sealed box: up to 45 C (design), parts must be rated -40 to +85 C or better.
- Derating rules: ICs and other parts at <= 80% of voltage rating; connectors, inductors,
  FETs, fuses at <= 80% of current rating; junctions >= 20 C below max at 45 C ambient.
- Every load must be OFF at power-up with the MCU blank: so the default state of every
  enable pin (and any internal pull) matters a lot. Find it and cite it.

## What to return to me
A short message: the files you wrote, and the numbered CONCERNS from each (one line each,
with the numbers). Nothing else.
