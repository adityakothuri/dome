# Dome A board build. Everything under kicad/ and out/ is generated: change
# design/board.yaml or design/blocks/*.yaml and run `make`.
PY := .venv/bin/python

.PHONY: all lib sch erc check pdf clean

all: erc check pdf

lib:
	$(PY) scripts/import_lcsc.py

sch:
	$(PY) scripts/build.py sch

erc:
	$(PY) scripts/build.py sch erc

check:
	$(PY) scripts/check_pins.py

pdf:
	kicad-cli sch export pdf -o out/dome_a_schematic.pdf kicad/dome_a.kicad_sch

clean:
	rm -rf build kicad/*.kicad_sch out/erc*.json
