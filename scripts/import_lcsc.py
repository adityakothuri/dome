"""Import LCSC parts listed in design/board.yaml (`lcsc_imports`) into lib/.

Writes lib/dome.kicad_sym, lib/dome.pretty/ and lib/dome.3dshapes/ with
easyeda2kicad, then points every footprint's 3D model at the STEP file through
${KIPRJMOD}/../lib/dome.3dshapes (toolchain report T4). Every imported part still
needs the manual audit in docs/library_audit.md.
"""
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "lib"
# The EasyEDA STEP models don't always share the .wrl origin. Measured fixes (KiCad model offset,
# mm): footprint -> (x, y, z). S02B-PASK: leads 2.3 mm off the pins (CAD envelope check 2026-10-30).
MODEL_OFFSETS = {"CONN-TH_S02B-PASK-2-LF-SN": (0.0, 2.3, 0.0)}


def main():
    design = yaml.safe_load((ROOT / "design" / "board.yaml").read_text())
    wanted = design.get("lcsc_imports", {})
    LIB.mkdir(exist_ok=True)
    out = LIB / "dome"
    existing = (LIB / "dome.kicad_sym").read_text() if (LIB / "dome.kicad_sym").exists() else ""
    for name, code in wanted.items():
        if f'"LCSC Part" "{code}"' in existing or f'"{code}"' in existing:
            continue
        print(f"import {name} ({code})")
        r = subprocess.run([sys.executable, "-m", "easyeda2kicad", "--full", "--lcsc_id", code,
                            "--output", str(out), "--overwrite", "--use-cache"],
                           capture_output=True, text=True, cwd=ROOT / "build")
        if r.returncode:
            sys.exit(f"easyeda2kicad failed for {code}:\n{r.stdout}\n{r.stderr}")
    # model paths: absolute .wrl -> project-relative .step
    for fp in (LIB / "dome.pretty").glob("*.kicad_mod"):
        text = fp.read_text()
        new = re.sub(r'\(model "[^"]*/([^"/]+)\.wrl"',
                     r'(model "${KIPRJMOD}/../lib/dome.3dshapes/\1.step"', text)
        if fp.stem in MODEL_OFFSETS:
            x, y, z = MODEL_OFFSETS[fp.stem]
            new = re.sub(r"\(offset \(xyz [^)]*\)\)", f"(offset (xyz {x:.3f} {y:.3f} {z:.3f}))", new, count=1)
        if new != text:
            fp.write_text(new)
    # footprint references inside symbols: "dome:<name>"
    sym = LIB / "dome.kicad_sym"
    text = sym.read_text()
    text = re.sub(r'\(property "Footprint" "[^":"]*:', '(property "Footprint" "dome:', text)
    # easyeda pins are all "unspecified", which ERC flags on every connection.
    # Passive keeps ERC quiet; supply pins are checked by the review instead.
    text = text.replace("(pin unspecified ", "(pin passive ")
    sym.write_text(text)


if __name__ == "__main__":
    main()
