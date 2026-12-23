"""Netlist loaders shared by intent_check.py, intent_rules.py, intent_seed_faults.py and netlist_diff.py.

Nothing in this file writes to disk.

One neutral structure, two loaders:
  load(dir)                 the intent block files state/intent/B*.yaml + _shared.yaml
  load_kicad(xml, meta)     a netlist written by `kicad-cli sch export netlist --format kicadxml`
Both return (comps, nets, nc, seen, errs, warn, nblocks):
  comps  {ref: {value, pins, dnp, block, ...}}        pins = list of pin ids as strings
  nets   {name: {pins: ['REF.PIN', ...], class, v, i}}
  nc     {'REF.PIN': reason}
  seen   {'REF.PIN': net name or 'NC'}
  errs   structural errors (a non-empty list fails intent_check.py)
  warn   notes

Limits of the KiCad loader (stated, not hidden):
  - A KiCad netlist has no net voltage, net class or block. Those are taken BY NAME from the intent block files
    (meta). A net or part that is not in the intent has none, and the rules that need them say so.
  - KiCad gives pad numbers. The intent names the pins of discretes (D G S, A K, P N, B E C). A part whose KiCad pin
    functions are all inside one of those sets is loaded by function name, so a FET with four drain pads is one D.
    The pad NUMBERS of those parts are compared by netlist_diff.py, and only for parts whose block-file note gives
    the mapping from the datasheet (pad_map below: 'pin 1 = cathode (K), pin 2 = anode (A)', 'Pins 1 G, 2 S, 3 D',
    'pads 1, 2 anode, pad 3 cathode'). For every other such part the pad order is NOT checked here: the footprint
    audit of ground truth 20.2 owns it, and netlist_diff.py says so, part by part (critic 2026-12-02 fallbacks H3).
  - The manufacturer part number is read from a field named MPN (or Part); a schematic without it has no `part`.
  - Net names: the last path segment is used ('/power/LOAD_EN' -> 'LOAD_EN'). Two sheets that reuse one local label
    for two different nets would be merged: use unique names (README rule) or global labels.
  - A pin on a net named 'unconnected-(...)' is treated as not connected (nc).
"""
import pathlib
import re
import xml.etree.ElementTree as ET

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
STORED = ROOT / "state" / "intent_netlist.yaml"
NAMED_PIN_SETS = [{"D", "G", "S"}, {"A", "K"}, {"P", "N"}, {"B", "E", "C"}]


_PAD_WORD = {"cathode": "K", "anode": "A", "gate": "G", "source": "S", "drain": "D", "base": "B", "emitter": "E", "collector": "C"}
_PAD_FN = r"(cathode|anode|gate|source|drain|base|emitter|collector|[AKGSDBECPN])\b"
_PAD_RE = re.compile(r"\b[Pp](?:in|ad)s? ((?:\d+(?:, | and )?)+)\s*(?:=|:|is)?\s*(?:the )?" + _PAD_FN)
_PAD_LIST_RE = re.compile(r"\b[Pp]ins ((?:\d+ [AKGSDBECPN])(?:, \d+ [AKGSDBECPN])+)\b")


def named_pins(c):
    """The pin names of a part the intent declares by function (D G S / A K / P N / B E C), else None."""
    p = c.get("pins")
    if isinstance(p, int) or p is None:
        return None
    s = {str(x) for x in p}
    return s if any(s <= ns for ns in NAMED_PIN_SETS) else None


def pad_map(c):
    """Pad numbers of a function-named part, read from the datasheet line in its block-file role / note.

    Returns ({pad: function}, None) or (None, reason). Forms understood (each must name a pad number):
      'pin 1 = cathode (K), pin 2 = anode (A)'   'pin 1 = A, pin 3 = K'   'Pins 1 G, 2 S, 3 D'
      'pads 1, 2 anode, pad 3 cathode'
    A mapping counts only if it is free of contradiction and gives at least one pad for EVERY function of the part.
    This reads prose: a note that words the mapping differently yields no mapping, and the caller must say that the
    pad order was not checked (it never guesses an order)."""
    names = named_pins(c)
    if not names:
        return None, "not a function-named part"
    text = f"{c.get('role', '')} {c.get('note', '')}"
    found = {}

    def put(pad, fn):
        found.setdefault(pad, set()).add(fn)

    for m in _PAD_RE.finditer(text):
        w = m.group(2)
        fn = _PAD_WORD.get(w.lower()) if len(w) > 1 else w
        if fn in names:
            for pad in re.findall(r"\d+", m.group(1)):
                put(pad, fn)
    for m in _PAD_LIST_RE.finditer(text):
        for pad, fn in re.findall(r"(\d+) ([A-Z])", m.group(1)):
            if fn in names:
                put(pad, fn)
    if not found:
        return None, "the block-file note gives no pad numbers"
    clash = sorted(p for p, f in found.items() if len(f) > 1)
    if clash:
        return None, f"the block-file note gives two functions for pad {', '.join(clash)}"
    got = {p: next(iter(f)) for p, f in found.items()}
    lost = sorted(names - set(got.values()))
    if lost:
        return None, f"the block-file note gives no pad for {', '.join(lost)}"
    return got, None


class DuplicateKey(ValueError):
    pass


class _UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that refuses a mapping with the same key twice (critic 2026-12-02 M6)."""


def _unique_mapping(loader, node, deep=False):
    keys = {}
    for k_node, _ in node.value:
        k = loader.construct_object(k_node, deep=deep)
        if k in keys:
            raise DuplicateKey(f"duplicate key '{k}' at line {k_node.start_mark.line + 1} (first at line {keys[k]})")
        keys[k] = k_node.start_mark.line + 1
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


_UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping)


def load_yaml(path):
    """yaml.safe_load that rejects duplicate keys. Raises ValueError with the file name in the message."""
    try:
        return yaml.load(pathlib.Path(path).read_text(), Loader=_UniqueKeyLoader)
    except DuplicateKey as e:
        raise ValueError(f"{pathlib.Path(path).name}: {e}") from None
    except yaml.YAMLError as e:
        raise ValueError(f"{pathlib.Path(path).name}: YAML error: {str(e).splitlines()[0]}") from None


def pins_of(c):
    p = c.get("pins")
    return [str(i) for i in range(1, p + 1)] if isinstance(p, int) else [str(x) for x in p]


def load(d=None):
    """Load the intent block files. Returns comps, nets, nc, seen, errs, warn, nblocks. Never raises on bad YAML."""
    D = pathlib.Path(d) if d else ROOT / "state" / "intent"
    errs, warn = [], []
    comps, nets, nc, owner = {}, {}, {}, {}
    try:
        shared = load_yaml(D / "_shared.yaml")["shared"]
    except (ValueError, KeyError, TypeError, OSError) as e:
        return comps, nets, nc, {}, [f"_shared.yaml cannot be loaded: {e}"], warn, 0
    files = sorted(D.glob("B*.yaml"))
    for f in files:
        try:
            b = load_yaml(f)
            blk = b["block"]
        except (ValueError, KeyError, TypeError) as e:
            errs.append(f"{f.name} cannot be loaded: {e}")
            continue
        nums = {int(x) for x in re.findall(r"\d+", f.name.split("_")[0])} | {int(x) for x in b.get("also_blocks", [])}
        for ref, c in (b.get("components") or {}).items():
            if ref in comps:
                errs.append(f"{f.name}: duplicate reference {ref}")
            m = re.match(r"[A-Z]+(\d+)$", ref)
            if not m or int(m.group(1)) // 100 not in nums:
                errs.append(f"{f.name}: {ref} is outside this block's reference range")
            if not isinstance(c, dict) or "pins" not in c:
                errs.append(f"{f.name}: {ref} has no pins")
                continue
            c["block"] = blk
            comps[ref] = c
            if c.get("ds") == "MISSING":
                warn.append(f"no datasheet file: {ref} ({c.get('role', '')}, {c.get('part', c.get('value', ''))})")
            if c.get("lcsc") == "TBD":
                warn.append(f"no LCSC number: {ref} ({c.get('part', c.get('value', ''))})")
        for name, n in (b.get("nets") or {}).items():
            if name in shared:
                tgt = nets.setdefault(name, dict(shared[name], pins=[]))
            else:
                if name in nets:
                    errs.append(f"{f.name}: net {name} already defined in {owner[name]} and not in _shared.yaml")
                if "class" not in n:
                    errs.append(f"{f.name}: net {name} has no class")
                if n.get("class", "").startswith("power") and ("v" not in n or "i" not in n):
                    errs.append(f"{f.name}: power net {name} needs v and i")
                tgt = nets.setdefault(name, dict({k: v for k, v in n.items() if k != "pins"}, pins=[]))
                owner[name] = f.name
            tgt["pins"] += n.get("pins", [])
        for pin, why in (b.get("nc") or {}).items():
            nc[pin] = why

    seen = {}
    for name, n in nets.items():
        for p in n["pins"]:
            if p in seen:
                errs.append(f"pin {p} on two nets: {seen[p]} and {name}")
            seen[p] = name
    for p in nc:
        if p in seen:
            errs.append(f"pin {p} is both NC and on net {seen[p]}")
        seen[p] = "NC"
    for ref, c in comps.items():
        for p in pins_of(c):
            if f"{ref}.{p}" not in seen:
                errs.append(f"pin {ref}.{p} is on no net and not in nc")
    for p in seen:
        ref, _, pin = p.partition(".")
        if ref not in comps:
            errs.append(f"{p}: component {ref} is not declared")
        elif pin not in pins_of(comps[ref]):
            errs.append(f"{p}: {ref} has no pin {pin}")
    for name, n in nets.items():
        if len(n["pins"]) == 1 and not re.match(r"(TP|J)\d+", n["pins"][0]):
            errs.append(f"net {name} has a single pin {n['pins'][0]}")
        if len(n["pins"]) == 0:
            warn.append(f"shared net {name} has no pins yet")
    for name in shared:
        if name not in nets:
            warn.append(f"shared net {name} not used by any block yet")
    return comps, nets, nc, seen, errs, warn, len(files)


def built(comps, nets, nc):
    """The dictionary that intent_check.py stores as state/intent_netlist.yaml."""
    return {"generated_by": "scripts/intent_check.py from state/intent/*.yaml; do not edit by hand",
            "components": comps, "nets": nets, "nc": nc}


def stale_lines(comps, nets, nc, stored=None, limit=12):
    """Compare a fresh build with the stored netlist. Returns a list of difference lines (empty = identical)."""
    path = pathlib.Path(stored) if stored else STORED
    if not path.exists():
        return [f"{path.name} does not exist"]
    try:
        old = yaml.safe_load(path.read_text()) or {}
    except yaml.YAMLError as e:
        return [f"{path.name} cannot be read: {str(e).splitlines()[0]}"]
    new = yaml.safe_load(yaml.safe_dump(built(comps, nets, nc), sort_keys=True, width=160, allow_unicode=True))
    out = []
    for key, label in (("components", "component"), ("nets", "net"), ("nc", "nc pin")):
        a, b = old.get(key) or {}, new.get(key) or {}
        only_old, only_new = sorted(set(a) - set(b)), sorted(set(b) - set(a))
        changed = sorted(k for k in set(a) & set(b) if a[k] != b[k])
        if only_old:
            out.append(f"{len(only_old)} {label}(s) only in the stored file: {', '.join(only_old[:limit])}{' ...' if len(only_old) > limit else ''}")
        if only_new:
            out.append(f"{len(only_new)} {label}(s) only in the block files: {', '.join(only_new[:limit])}{' ...' if len(only_new) > limit else ''}")
        if changed:
            out.append(f"{len(changed)} {label}(s) differ: {', '.join(changed[:limit])}{' ...' if len(changed) > limit else ''}")
    if out:
        out.insert(0, f"stored {len(old.get('components') or {})} components / {len(old.get('nets') or {})} nets, "
                      f"fresh build {len(new['components'])} components / {len(new['nets'])} nets")
    return out


def kicad_net_name(name):
    """'/sheet/LOAD_EN' -> 'LOAD_EN'; '+3V3_AON' stays. See the module docstring for the limit."""
    return name.rsplit("/", 1)[-1] if name.startswith("/") else name


def _pin_function(node):
    """KiCad writes 'K_1' or 'VS_6' when a function name repeats: strip the '_<pad>' it added."""
    fn, pad = node.get("pinfunction", ""), node.get("pin", "")
    return fn[: -len(pad) - 1] if pad and fn.endswith("_" + pad) else fn


def read_kicad_xml(path):
    """Raw read: (parts {ref: {value, dnp, fields}}, nodes [(ref, pad, function, net)])."""
    root = ET.parse(path).getroot()
    parts, nodes = {}, []
    for c in root.iter("comp"):
        props = {p.get("name"): p.get("value") for p in c.findall("property")}
        fields = {f.get("name"): (f.text or "") for f in c.iter("field")}
        parts[c.get("ref")] = {"value": (c.findtext("value") or ""), "dnp": "dnp" in props, "fields": fields}
    for n in root.iter("net"):
        name = kicad_net_name(n.get("name", ""))
        for nd in n.findall("node"):
            nodes.append((nd.get("ref"), nd.get("pin"), _pin_function(nd), name))
    return parts, nodes


def kicad_pin_id(functions_of_ref, pad, fn):
    """Pin id in the intent's convention: the function name for D G S / A K / P N / B E C parts, else the pad."""
    fset = set(functions_of_ref)
    return fn if fn and any(fset <= s for s in NAMED_PIN_SETS) else pad


def load_kicad(path, meta=None):
    """Load a kicad-cli XML netlist into the neutral structure. meta = (comps, nets) of the intent, for v / class / block."""
    errs, warn = [], []
    try:
        parts, nodes = read_kicad_xml(path)
    except (ET.ParseError, OSError) as e:
        return {}, {}, {}, {}, [f"{pathlib.Path(path).name} cannot be read as a KiCad XML netlist: {e}"], warn, 0
    mcomps, mnets = meta if meta else ({}, {})
    fns = {}
    for ref, pad, fn, _ in nodes:
        fns.setdefault(ref, []).append(fn)
    comps, nets, nc, seen = {}, {}, {}, {}
    for ref, p in parts.items():
        m = re.match(r"[A-Z]+(\d+)$", ref)
        blk = mcomps.get(ref, {}).get("block") or (f"B{int(m.group(1)) // 100}" if m else "?")
        comps[ref] = {"value": p["value"], "pins": [], "block": blk, "role": p["fields"].get("Description", "")}
        if p["dnp"]:
            comps[ref]["dnp"] = True
        if p["fields"].get("LCSC"):
            comps[ref]["lcsc"] = p["fields"]["LCSC"]
        if p["fields"].get("MPN") or p["fields"].get("Part"):
            comps[ref]["part"] = p["fields"].get("MPN") or p["fields"].get("Part")
    for ref, pad, fn, net in nodes:
        if ref not in comps:
            errs.append(f"net {net}: node {ref}.{pad} has no component entry")
            continue
        pid = kicad_pin_id(fns[ref], pad, fn)
        key = f"{ref}.{pid}"
        if pid not in comps[ref]["pins"]:
            comps[ref]["pins"].append(pid)
        if net.startswith("unconnected-"):
            nc[key] = "KiCad no-connect"
            seen[key] = "NC"
            continue
        if seen.get(key, net) != net:
            errs.append(f"pin {key} on two nets: {seen[key]} and {net}")
        if key not in seen:
            nets.setdefault(net, dict({k: v for k, v in mnets.get(net, {}).items() if k != "pins"}, pins=[]))["pins"].append(key)
        seen[key] = net
    for name in nets:
        if name not in mnets:
            warn.append(f"net {name} is not in the intent: no voltage or class for it")
    return comps, nets, nc, seen, errs, warn, 1
