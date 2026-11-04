"""Gate: KiCad's own netlist export must match the nets in the YAML source.

Exports the netlist with kicad-cli (kicadsexpr), then compares every net's set of
ref.pin nodes with build/nets.json (written by gen_sch.py). Net names may differ in
form (KiCad prefixes local nets with the sheet path), so nets are matched by their
node sets. Exits non-zero on any difference.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from sexp import find, find_all, loads

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("DOME_BUILD", ROOT / "build"))
KICAD = Path(os.environ.get("DOME_KICAD", ROOT / "kicad"))


def main():
    data = json.loads((BUILD / "board.json").read_text())
    net_file = BUILD / "netlist.net"
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr",
                    "-o", str(net_file), str(KICAD / f"{data['project']}.kicad_sch")],
                   check=True, capture_output=True)
    tree = loads(net_file.read_text())
    kicad_nets = {}
    for net in find_all(find(tree, "nets"), "net"):
        nodes = frozenset(f"{n[1][1]}.{n[2][1]}" for n in find_all(net, "node")
                          if not n[1][1].startswith("#"))
        if nodes:
            kicad_nets[nodes] = find(net, "name")[1]
    yaml_nets = {}
    for name, nodes in json.loads((BUILD / "nets.json").read_text()).items():
        nodes = frozenset(n for n in nodes if not n.startswith("#"))
        if nodes:
            yaml_nets[nodes] = name
    # KiCad also lists single-pin "unconnected" nets for no-connect pins; ignore those
    extra = {k: v for k, v in kicad_nets.items()
             if k not in yaml_nets and not v.startswith("unconnected-")}
    missing = {k: v for k, v in yaml_nets.items() if k not in kicad_nets}
    print(f"check_netlist: {len(yaml_nets)} YAML nets, {len(kicad_nets)} KiCad nets, "
          f"{len(missing)} missing, {len(extra)} extra")
    for k, v in list(missing.items())[:20]:
        print(f"   missing in KiCad: {v} {sorted(k)[:6]}")
    for k, v in list(extra.items())[:20]:
        print(f"   extra in KiCad: {v} {sorted(k)[:6]}")
    sys.exit(1 if missing or extra else 0)


if __name__ == "__main__":
    main()
