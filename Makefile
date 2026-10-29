# Dome A board build. Everything under kicad/, kicad_dome_sensor/ and out/ is
# generated: change design/*.yaml and run `make`.
PY := .venv/bin/python

.PHONY: all lib main breakout docs clean

all: main breakout docs

lib:
	$(PY) scripts/import_lcsc.py

# main board: generate, ERC, pin/pad gate, netlist parity, PDF
main:
	$(PY) scripts/build.py sch erc
	$(PY) scripts/check_pins.py
	$(PY) scripts/check_netlist.py
	kicad-cli sch export pdf -o out/dome_a_schematic.pdf kicad/dome_a.kicad_sch

breakout:
	$(PY) scripts/build.py sch erc --design design/breakout.yaml
	DOME_BUILD=build/dome_sensor $(PY) scripts/check_pins.py
	DOME_BUILD=build/dome_sensor DOME_KICAD=kicad_dome_sensor $(PY) scripts/check_netlist.py
	kicad-cli sch export pdf -o out/dome_sensor_schematic.pdf kicad_dome_sensor/dome_sensor.kicad_sch

docs:
	$(PY) scripts/gen_docs.py
	DOME_BUILD=build/dome_sensor $(PY) scripts/gen_docs.py
	$(PY) scripts/feasibility.py

clean:
	rm -rf build kicad/*.kicad_sch kicad_dome_sensor/*.kicad_sch out/erc*.json
