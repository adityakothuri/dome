# Dome A board build. Everything under kicad/, kicad_dome_sensor/ and out/ is
# generated: change design/*.yaml and run `make`.
PY := .venv/bin/python
CADPY := .venv-cad/bin/python
KIPY := kipython

.PHONY: all lib main pcb autoroute breakout docs clean

all: main pcb breakout docs

lib:
	$(PY) scripts/import_lcsc.py

# main board: generate, ERC, pin/pad gate, netlist parity, PDF
main:
	$(PY) scripts/build.py sch erc
	$(PY) scripts/check_pins.py
	$(PY) scripts/check_netlist.py
	kicad-cli sch export pdf -o out/dome_a_schematic.pdf kicad/dome_a.kicad_sch

# board: generate the placed board, placement gate (DRC + parity + rules), routing gate
# (pre-routing mode until checkpoint 4 copper exists), 3D height gate, plots and renders
pcb:
	$(PY) scripts/build.py pcb
	$(KIPY) scripts/check_route.py --pre
	$(CADPY) scripts/check_3d.py
	$(PY) scripts/plot_place.py
	kicad-cli pcb render --side top --zoom 1 -w 2000 -h 1500 -o out/dome_a_top.png kicad/dome_a.kicad_pcb
	kicad-cli pcb render --rotate "-45,0,30" --zoom 0.9 -w 2000 -h 1500 -o out/dome_a_iso.png kicad/dome_a.kicad_pcb

# signals: export the Specctra DSN of the scripted board, run Freerouting (headless, analytics off),
# save design/routing/signals.ses (+ the DSN hash it belongs to), then rebuild the board with it
autoroute:
	$(PY) scripts/build.py pcb noroute
	$(KIPY) scripts/route_pcb.py --autoroute --passes 3 --chunks 12
	$(MAKE) pcb

breakout:
	$(PY) scripts/build.py sch erc --design design/breakout.yaml
	DOME_BUILD=build/dome_sensor $(PY) scripts/check_pins.py
	DOME_BUILD=build/dome_sensor DOME_KICAD=kicad_dome_sensor $(PY) scripts/check_netlist.py
	kicad-cli sch export pdf -o out/dome_sensor_schematic.pdf kicad_dome_sensor/dome_sensor.kicad_sch

docs:
	$(PY) scripts/gen_docs.py
	DOME_BUILD=build/dome_sensor $(PY) scripts/gen_docs.py
	$(PY) scripts/feasibility.py
	$(PY) scripts/gen_routing_doc.py

clean:
	rm -rf build kicad/*.kicad_sch kicad_dome_sensor/*.kicad_sch out/erc*.json
