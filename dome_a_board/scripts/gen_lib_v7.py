#!/usr/bin/env python3
"""Generate the hand-drawn V7 library parts of dome-a-core (state/LIBRARY_V7.md, state/footprints.md section 2).

Every dimension below is read from the maker's drawing; the comment on each block names document and page.
Writes:
  kicad/dome-a-core/libs/dome-a-local.pretty/Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias.kicad_mod
  kicad/dome-a-core/libs/dome-a-local.pretty/TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm.kicad_mod
  kicad/dome-a-core/libs/dome-a-local.pretty/D_SOD-323_onsemi_477-02.kicad_mod
  kicad/dome-a-core/libs/dome-a-local.kicad_sym   (BTG7016A-1EPW, LM74800_DRR)
Run: python3 scripts/gen_lib_v7.py   (plain Python 3, no pcbnew)
"""
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "kicad", "dome-a-core", "libs")


def u():
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "dome-a-lib-v7-%d" % next(_ctr)))


def _counter():
    i = 0
    while True:
        i += 1
        yield i


_ctr = _counter()


def f(x):
    s = ("%.4f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ---------------------------------------------------------------- footprints
def fp_text(kind, text, x, y, layer, hide=False, size=1.0):
    return (f'\t(property "{kind}" "{text}"\n\t\t(at {f(x)} {f(y)} 0)\n\t\t(layer "{layer}")\n'
            + ('\t\t(hide yes)\n' if hide else '')
            + f'\t\t(uuid "{u()}")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {f(size)} {f(size)})\n\t\t\t\t(thickness {f(size*0.15)})\n\t\t\t)\n\t\t)\n\t)\n')


def line(x1, y1, x2, y2, layer, w):
    return (f'\t(fp_line\n\t\t(start {f(x1)} {f(y1)})\n\t\t(end {f(x2)} {f(y2)})\n\t\t(stroke\n\t\t\t(width {f(w)})\n'
            f'\t\t\t(type solid)\n\t\t)\n\t\t(layer "{layer}")\n\t\t(uuid "{u()}")\n\t)\n')


def rect(x1, y1, x2, y2, layer, w):
    return (line(x1, y1, x2, y1, layer, w) + line(x2, y1, x2, y2, layer, w)
            + line(x2, y2, x1, y2, layer, w) + line(x1, y2, x1, y1, layer, w))


def circle(cx, cy, r, layer, w, fill=False):
    return (f'\t(fp_circle\n\t\t(center {f(cx)} {f(cy)})\n\t\t(end {f(cx+r)} {f(cy)})\n\t\t(stroke\n\t\t\t(width {f(w)})\n'
            f'\t\t\t(type solid)\n\t\t)\n\t\t(fill {"yes" if fill else "no"})\n\t\t(layer "{layer}")\n\t\t(uuid "{u()}")\n\t)\n')


def smd(num, x, y, w, h, layers, shape="rect", rr=None, extra=""):
    s = f'\t(pad "{num}" smd {shape}\n\t\t(at {f(x)} {f(y)})\n\t\t(size {f(w)} {f(h)})\n\t\t(layers {layers})\n'
    if rr is not None:
        s += f'\t\t(roundrect_rratio {f(rr)})\n'
    s += extra
    s += f'\t\t(uuid "{u()}")\n\t)\n'
    return s


def via(num, x, y, drill, dia):
    return (f'\t(pad "{num}" thru_hole circle\n\t\t(at {f(x)} {f(y)})\n\t\t(size {f(dia)} {f(dia)})\n\t\t(drill {f(drill)})\n'
            f'\t\t(layers "*.Cu")\n\t\t(remove_unused_layers no)\n\t\t(zone_connect 2)\n\t\t(uuid "{u()}")\n\t)\n')


def note_text(txt, x, y):
    """Final fixes (D-041): a fab note on Cmts.User (not plotted on copper, mask or silk)."""
    return (f'\t(fp_text user "{txt}"\n\t\t(at {f(x)} {f(y)} 0)\n\t\t(layer "Cmts.User")\n\t\t(uuid "{uuid.uuid5(uuid.NAMESPACE_URL, 'dome-a-lib-v7-note-' + txt)}")\n'
            f'\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 0.5 0.5)\n\t\t\t\t(thickness 0.08)\n\t\t\t)\n\t\t)\n\t)\n')


def fp_wrap(name, descr, tags, body, ref_y, val_y):
    return (f'(footprint "{name}"\n\t(version 20241229)\n\t(generator "dome-a-gen_lib_v7")\n\t(generator_version "1.0")\n'
            f'\t(layer "F.Cu")\n\t(descr "{descr}")\n\t(tags "{tags}")\n'
            + fp_text("Reference", "REF**", 0, ref_y, "F.SilkS")
            + fp_text("Value", name, 0, val_y, "F.Fab")
            + fp_text("Datasheet", "", 0, 0, "F.Fab", hide=True)
            + fp_text("Description", "", 0, 0, "F.Fab", hide=True)
            + '\t(attr smd)\n' + body
            + '\t(embedded_fonts no)\n)\n')


def tsdso14():
    """Infineon PG-TSDSO-14 with exposed pad (BTG7016A-1EPW datasheet Rev. 1.11).
    Fig. 56 p.80 (pads and stencil): 14 lands 0.45 x 1.31 on 0.65 pitch, land centre lines 2.85 from the
      package centre; EP copper 4 x 2.65; stencil: leads = land, EP two windows 1.85 x 2.65 at +/-1.075.
    Fig. 55 p.79 (outline): body 4.9 +/-0.1 x 3.9 +/-0.1, span 6 +/-0.2, EP 4 +/-0.1 x 2.65 +/-0.1,
      pin 1 at the index corner, 1..7 on one side, 8..14 back on the other (top view), counter-clockwise.
    Fig. 7 p.13 (thermal test board): 6 vias in 2 x 3 under the EP (count and arrangement only; drill,
      pad and pitch are NOT dimensioned: 0.30 / 0.60 on 1.2 x 1.3 mm was our choice, JLC 0.3 mm via).
    Final fixes (3 Dec 2026, CRITIC 2026-12-04_final_readiness M3, DECISIONS D-041): vias resized to the project via at 2 oz, 0.30 drill / 0.85 pad
      (state/calcs/layer_count.md V6g rule 3; JLC 2 oz multilayer PTH ring 0.254 mm, datasheets/jlcpcb_capabilities.md), same 2 x 3 grid
      (0.35 mm between pads across, 0.45 mm along; outermost pad edge 1.025 / 1.725 mm from centre, inside the 1.325 / 2.0 mm EP half-sizes).
      They sit under the EP paste, so they are ordered FILLED AND CAPPED (JLC via-in-pad, resin filled and plated over, "POFV"): a note on
      Cmts.User and in the descr carries that to the fab drawing. Rejected: tented from the bottom (solder still wicks from the top into an open
      barrel; LM7480-Q1 SNOSD95C p.44 note 5 asks for filled or tented vias under paste, and filled is the one that keeps the paste on the pad).
    Orientation: KiCad/IPC (pin 1 top left, column 1..7 at x = -2.85)."""
    pitch = 0.65
    b = ""
    # fab body 3.9 x 4.9
    b += rect(-1.95, -2.45, 1.95, 2.45, "F.Fab", 0.1)
    b += line(-1.95, -1.45, -0.95, -2.45, "F.Fab", 0.1)  # pin-1 bevel
    # courtyard: land outer edge 2.85 + 0.655 = 3.505, + 0.25 ; body 2.45 (+0.1 tol) + 0.25
    b += rect(-3.76, -2.80, 3.76, 2.80, "F.CrtYd", 0.05)
    # silkscreen: top / bottom edges outside the lands, pin-1 tick
    b += line(-2.06, -2.56, 2.06, -2.56, "F.SilkS", 0.12)
    b += line(-2.06, 2.56, 2.06, 2.56, "F.SilkS", 0.12)
    b += line(-3.5, -2.56, -2.06, -2.56, "F.SilkS", 0.12)
    b += circle(-3.3, -2.95, 0.12, "F.SilkS", 0.12, fill=True)
    L = '"F.Cu" "F.Mask" "F.Paste"'
    for i in range(7):
        b += smd(str(i + 1), -2.85, -1.95 + i * pitch, 1.31, 0.45, L)
    for i in range(7):
        b += smd(str(8 + i), 2.85, 1.95 - i * pitch, 1.31, 0.45, L)
    # exposed pad = VS, numbered 15 (intent B12: U1201 pins 15)
    b += smd("15", 0, 0, 2.65, 4.0, '"F.Cu" "F.Mask"')
    for y in (-1.075, 1.075):
        b += smd("", 0, y, 2.65, 1.85, '"F.Paste"')
    for x in (-0.6, 0.6):
        for y in (-1.3, 0.0, 1.3):
            b += via("15", x, y, 0.30, 0.85)
    b += note_text("VIA-IN-PAD: 6x 0.3/0.85 FILLED+CAPPED (JLC POFV)", 0, -4.4)
    return fp_wrap("Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias",
                   "Infineon PG-TSDSO-14 exposed pad (BTG7016A-1EPW, BTS7008-1EPP). Lands and stencil: BTG7016A-1EPW datasheet Rev 1.11 Fig. 56 p.80; outline Fig. 55 p.79; 6 thermal vias as Fig. 7 p.13, drill 0.3 / pad 0.85 (project via at 2 oz, layer_count.md rule 3). VIA-IN-PAD: order the vias FILLED AND CAPPED (JLC via-in-pad / POFV), D-041. EP = pad 15 = VS",
                   "Infineon TSDSO-14 PG-TSDSO-14 BTG7016A BTS7008 exposed pad thermal vias", b, -3.6, 3.6)


def drr12():
    """TI DRR0012E WSON-12 3 x 3 mm (LM7480-Q1 SNOSD95C p.43 to p.45; LM7480 SNOSDD8 p.40 to p.42, same drawing 4224874/C).
    p.44 land pattern: 12 lands 0.62 x 0.25 (R0.05) on 0.5 pitch, columns 2.78 apart (+/-1.39), rows +/-1.25;
      thermal land 1.3 x 2.5; non-solder-mask-defined preferred, 0.07 max mask clearance; vias optional (note 5).
    p.45 stencil (0.125 mm): leads = land; thermal pad 2 windows 1.21 x 1.1 at +/-0.65 (82 % coverage).
    p.43 outline: body 2.9 to 3.1 square, 0.8 max; EP 1.2 to 1.4 x 2.4 to 2.6; pin 1 bottom-left in the
      bottom view = top-left from the top; 1..6 down the left side, 7..12 up the right.
    Pad 13 = RTN: 'Leave exposed pad floating. Do Not connect to GND plane' (SNOSD95C p.3) - so NO vias here."""
    b = ""
    b += rect(-1.5, -1.5, 1.5, 1.5, "F.Fab", 0.1)
    b += line(-1.5, -0.75, -0.75, -1.5, "F.Fab", 0.1)
    # courtyard: land outer edge 1.39 + 0.31 = 1.70 (+0.25) ; body 1.55 max (+0.25)
    b += rect(-1.95, -1.80, 1.95, 1.80, "F.CrtYd", 0.05)
    b += line(-1.06, -1.61, 1.06, -1.61, "F.SilkS", 0.12)
    b += line(-1.06, 1.61, 1.06, 1.61, "F.SilkS", 0.12)
    b += circle(-1.75, -1.62, 0.1, "F.SilkS", 0.1, fill=True)
    L = '"F.Cu" "F.Mask" "F.Paste"'
    rr = 0.05 / 0.25
    for i in range(6):
        b += smd(str(i + 1), -1.39, -1.25 + 0.5 * i, 0.62, 0.25, L, "roundrect", rr)
    for i in range(6):
        b += smd(str(7 + i), 1.39, 1.25 - 0.5 * i, 0.62, 0.25, L, "roundrect", rr)
    b += smd("13", 0, 0, 1.3, 2.5, '"F.Cu" "F.Mask"')
    for y in (-0.65, 0.65):
        b += smd("", 0, y, 1.21, 1.1, '"F.Paste"')
    return fp_wrap("TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm",
                   "TI DRR0012E WSON-12 3x3 mm 0.5 mm pitch, thermal pad 1.3x2.5 (LM74800-Q1 / LM74800). Land SNOSD95C p.44, stencil p.45, outline p.43. Pad 13 = RTN, leave floating: no vias, no GND",
                   "WSON-12 DRR DRR0012E LM74800 LM7480 TI", b, -2.6, 2.6)


def sod323_onsemi():
    """onsemi SOD-323 CASE 477-02 issue G (BAT54HT1G datasheet BAT54HT1/D, p.4, rendered).
    Soldering footprint: two lands 0.63 (along the part) x 0.83 (across), 1.60 between them, 2.85 overall
    -> centres +/-1.1125. Body D 1.60..1.80 x E 1.15..1.35, HE 2.30..2.70, A 1.00 max, lead b 0.25..0.40.
    STYLE 1: pin 1 = cathode (band end), pin 2 = anode. Pad 1 = K, as KiCad Device:D_Schottky pin 1."""
    b = ""
    b += rect(-0.9, -0.675, 0.9, 0.675, "F.Fab", 0.1)
    b += line(-0.55, -0.675, -0.55, 0.675, "F.Fab", 0.1)  # cathode band
    # courtyard: land outer edge 1.425 + 0.25 ; land half-width 0.415 / body 0.675 + 0.25
    b += rect(-1.68, -0.93, 1.68, 0.93, "F.CrtYd", 0.05)
    b += line(-1.6, -0.8, 0.9, -0.8, "F.SilkS", 0.12)
    b += line(-1.6, 0.8, 0.9, 0.8, "F.SilkS", 0.12)
    b += line(-1.6, -0.8, -1.6, 0.8, "F.SilkS", 0.12)
    L = '"F.Cu" "F.Mask" "F.Paste"'
    b += smd("1", -1.1125, 0, 0.63, 0.83, L, "roundrect", 0.25)
    b += smd("2", 1.1125, 0, 0.63, 0.83, L, "roundrect", 0.25)
    return fp_wrap("D_SOD-323_onsemi_477-02",
                   "SOD-323 onsemi CASE 477-02 soldering footprint (BAT54HT1/D p.4): lands 0.63 x 0.83, gap 1.60, overall 2.85. Pad 1 = cathode (STYLE 1)",
                   "SOD-323 SC-76 diode BAT54HT1G onsemi 477-02", b, -1.7, 1.7)


# ---------------------------------------------------------------- symbols
def prop(name, val, x, y, hide=True, justify=None):
    return (f'\t\t(property "{name}" "{val}"\n\t\t\t(at {f(x)} {f(y)} 0)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n'
            + (f'\t\t\t\t(justify {justify})\n' if justify else '')
            + ('\t\t\t\t(hide yes)\n' if hide else '') + '\t\t\t)\n\t\t)\n')


def pin(typ, x, y, rot, name, num, length=2.54, hidden=False):
    return (f'\t\t\t(pin {typ} line\n\t\t\t\t(at {f(x)} {f(y)} {rot})\n\t\t\t\t(length {f(length)})\n'
            + ('\t\t\t\t(hide yes)\n' if hidden else '')
            + f'\t\t\t\t(name "{name}"\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n'
            f'\t\t\t\t(number "{num}"\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)\n')


def symbol(name, value, fp, ds, desc, extra_props, w, top, bot, left, right):
    """left/right: list of (type, name, number, y). Box from -w..w, top..bot (mm)."""
    s = (f'\t(symbol "{name}"\n\t\t(pin_names\n\t\t\t(offset 1.016)\n\t\t)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n')
    s += prop("Reference", "U", -w, top + 1.27, hide=False, justify="left")
    s += prop("Value", value, -w, bot - 1.27, hide=False, justify="left")
    s += prop("Footprint", fp, 0, bot - 3.81)
    s += prop("Datasheet", ds, 0, bot - 6.35)
    s += prop("Description", desc, 0, bot - 8.89)
    yy = bot - 11.43
    for k, v in extra_props:
        s += prop(k, v, 0, yy)
        yy -= 2.54
    s += (f'\t\t(symbol "{name}_0_1"\n\t\t\t(rectangle\n\t\t\t\t(start {f(-w)} {f(top)})\n\t\t\t\t(end {f(w)} {f(bot)})\n'
          '\t\t\t\t(stroke\n\t\t\t\t\t(width 0.254)\n\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type background)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n')
    s += f'\t\t(symbol "{name}_1_1"\n'
    for typ, nm, num, y in left:
        s += pin(typ, -w - 2.54, y, 0, nm, num)
    for typ, nm, num, y in right:
        s += pin(typ, w + 2.54, y, 180, nm, num)
    s += '\t\t)\n\t\t(embedded_fonts no)\n\t)\n'
    return s


def btg_sym():
    # BTG7016A-1EPW datasheet Rev 1.11, Fig. 3 and pin table p.7, p.8. EP = VS, numbered 15 (intent B12).
    left = [("power_in", "VS", "15", 12.7),
            ("input", "IN", "2", 7.62),
            ("input", "DEN", "3", 5.08),
            ("passive", "I2t", "5", 0),
            ("passive", "OCT", "7", -2.54),
            ("power_in", "GND", "1", -12.7)]
    right = [("passive", "OUT", "8", 12.7), ("passive", "OUT", "9", 10.16), ("passive", "OUT", "10", 7.62),
             ("passive", "OUT", "12", 5.08), ("passive", "OUT", "13", 2.54), ("passive", "OUT", "14", 0),
             ("output", "IS", "4", -5.08),
             ("open_collector", "IDL", "6", -7.62),
             ("no_connect", "NC", "11", -12.7)]
    return symbol("BTG7016A-1EPW", "BTG7016A-1EPW",
                  "dome-a-local:Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias",
                  "refs/datasheets/btg7016a-1epw.pdf",
                  "Infineon PROFET Wire Guard smart high-side switch, 18 mohm, PG-TSDSO-14 EP. Pins: datasheet Rev 1.11 p.7, p.8 (EP = VS = pin 15 here). All six OUT pins must be joined on the PCB (p.8 note 1). Same pins as BTS7008-1EPP (its 5..7 are n.c.)",
                  [("LCSC", "C22394341"), ("MPN", "BTG7016A-1EPW"), ("Manufacturer", "Infineon"),
                   ("ki_keywords", "high side switch PROFET BTG7016A")],
                  7.62, 15.24, -15.24, left, right)


def lm74800_sym():
    # LM7480-Q1 SNOSD95C Table 6-1 p.3 (identical in LM7480 SNOSDD8 p.3). Thermal pad = RTN, numbered 13
    # (drawing DRR0012E p.43 labels the pad 13). RTN: leave floating, never GND (p.3).
    left = [("power_in", "VS", "10", 10.16),
            ("passive", "A", "2", 5.08),
            ("input", "C", "12", 2.54),
            ("input", "VSNS", "3", -2.54),
            ("passive", "SW", "4", -5.08),
            ("input", "OV", "5", -7.62),
            ("input", "EN/UVLO", "6", -10.16)]
    right = [("passive", "CAP", "11", 10.16),
             ("output", "DGATE", "1", 5.08),
             ("output", "HGATE", "8", 2.54),
             ("input", "OUT", "9", -2.54),
             ("passive", "RTN", "13", -7.62),
             ("power_in", "GND", "7", -10.16)]
    return symbol("LM74800_DRR", "LM74800",
                  "dome-a-local:TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm",
                  "refs/datasheets/lm7480-q1.pdf",
                  "TI ideal diode controller with load disconnect, back-to-back N-FETs, WSON-12 DRR. Pins: SNOSD95C Table 6-1 p.3 (= SNOSDD8 p.3). Pad 13 RTN: leave floating, do not connect to GND (p.3). Fits LM74800QDRRRQ1 (C3215600) and LM74800MDRRR (C7216630): set Value/MPN/LCSC per instance",
                  [("LCSC", ""), ("MPN", ""), ("Manufacturer", "Texas Instruments"),
                   ("ki_keywords", "ideal diode controller LM74800 LM7480 DRR")],
                  10.16, 12.7, -12.7, left, right)


def main():
    pretty = os.path.join(LIB, "dome-a-local.pretty")
    for name, txt in (("Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias", tsdso14()),
                      ("TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm", drr12()),
                      ("D_SOD-323_onsemi_477-02", sod323_onsemi())):
        with open(os.path.join(pretty, name + ".kicad_mod"), "w") as fh:
            fh.write(txt)
    sym = ('(kicad_symbol_lib\n\t(version 20241209)\n\t(generator "dome-a-gen_lib_v7")\n\t(generator_version "1.0")\n'
           + btg_sym() + lm74800_sym() + ')\n')
    with open(os.path.join(LIB, "dome-a-local.kicad_sym"), "w") as fh:
        fh.write(sym)
    print("written")


if __name__ == "__main__":
    main()
