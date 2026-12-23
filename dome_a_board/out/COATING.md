# Conformal coating plan (15 Dec 2026, field audit M4 / M6)

The box will condense. Some charger spacings near U101 are 0.15 mm at up to about 52 V (D-088), and D-088 counts on a coating there. An uncoated board can leak or grow dendrites in months. Coat every board before it is sealed. Mega prompt 16.2; requirements MEC-011, PRT-016.

## When
After the board passes `out/BRINGUP.md`, including "Before sealing" (D-107: no part is hand-fitted any more). Coat last, because a coated board is hard to probe.

## What
- An acrylic conformal coating (type AR, to IPC-CC-830), applied by aerosol or brush. Acrylic, because a solvent removes it locally if a part must be reworked.
- Two thin coats, about 25 to 75 um dry in total, on both sides. Pick one with a UV tracer if you can, so coverage can be checked under a UV torch.
- Cure as the maker says before the box is closed.
- Hand coating at home is fine, and keeps the coat after bring-up, so it stays the plan (D-107 would allow JLC's coating option, but the board would then be coated before it is tested).

## Mask first (do NOT coat these)
Use Kapton tape or a peel-off masking compound, and remove it before the coating cures fully.
- **Every connector socket**, the inside and the mating face: J101, J102, J201, J301, J321, J401, J402, J431, J432, J1001, J1201, J1401, J1402, J1701, and the JP1001 header. Coating in a contact gives an open circuit.
- **The four fuse holders' clips** (F301, F321, F401, F431), so a spare fuse still makes contact.
- **The 58 test points (TP\*)**, so a meter can still read them in the field.
- **The mounting holes, 7.0 mm around each, on both sides** (D-081), so the screw clamps on bare metal and does not creep.
- **The pads under the lid's thermal blocks** (the rectangles on the User.2 layer), so the gap pads touch copper.

## Must be covered
- The PV input and charger area on both sides: J201 to U101, and the U101 pin field in particular.
- The pack and dock paths, and everything else not listed above.

## Check
Look under a UV torch, or at a low angle under a bright light, for bare spots. The U101 pin field and the PV input are the two that matter most.
