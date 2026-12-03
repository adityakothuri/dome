# Intent netlist: format and shared names

`state/intent_netlist.yaml` is BUILT from the per-block files here by `scripts/intent_check.py`
(check with `.venv/bin/python scripts/intent_check.py --check`, which also fails if the built file is stale; rebuild
deliberately with the same command without `--check`). Electrical rules: `scripts/intent_rules.py` against
`state/intent/rules.yaml`. Edit the block files, never the built file.
It is written before the schematic and is what the schematic's exported netlist is diffed against.
Once approved at Gate 1 it changes only through a DECISIONS.md entry.

## Block file format (`state/intent/Bxx_name.yaml`)
```yaml
block: B2
title: PV input protection
sources: [state/calcs/pv_input.md, state/datasheets/bsc070n10ls5.md]   # where the circuit comes from
components:
  Q201: {role: "reverse-polarity FET, low side", part: BSC070N10LS5ATMA1, lcsc: C3278731, value: "100 V 7 mohm",
         pins: [D, G, S], ds: state/datasheets/bsc070n10ls5.md}
  R201: {role: "gate feed", value: "100k 1% 0805, 150 V", pins: [1, 2]}
  U101: {role: charger, part: BQ25756RRVR, lcsc: C19272232, pins: 37, ds: state/datasheets/bq25756.md}
nets:
  PV_POS: {class: power-high, v: 87.1, i: 7.3, pins: [F201.2, D201.1, R201.1], note: "..."}
nc:            # pins the datasheet says to leave open, each with the reason
  U101.15: "NC, leave floating (bq25756.md pin table)"
```
Rules:
- `pins: N` means pins 1..N by datasheet number (ICs, connectors: ALWAYS datasheet pin numbers, exposed pad
  included as its own number). A list gives logical names for discretes: FET `[D, G, S]`, diode `[A, K]`,
  bidirectional TVS and passives `[1, 2]`, polarised capacitor `[P, N]`, LED `[A, K]`, 3-pin reference etc. by
  datasheet number. Dual parts in one package use datasheet numbers.
- Every pin of every component is on exactly one net or in `nc`. The checker fails otherwise.
- A component needs `ds:` (datasheet file in the repo) if it is an IC, FET, diode, inductor, connector or any
  part whose rating matters. If no datasheet file exists yet write `ds: MISSING` (the checker lists these;
  they must be closed before schematic capture). `lcsc:` likewise `TBD` if not chosen. Add `dnp: true` for
  footprints that are not populated. Never invent a pin number: if the datasheet file does not give it, stop
  and report.
- Net `class`: power-high (over 3 A or over 30 V), power, signal, diff-pair, analog-sense. `v` = highest
  voltage in normal use or clamped surge (V), `i` = highest continuous current (A). Give both for power nets.
- A net used by more than one block must use the shared name below. A block may only add pins to a shared
  net; the class/v/i of a shared net are set in `state/intent/_shared.yaml`.
- Local nets are prefixed with the block's short tag (CHG_, PV_, HUB_, P1_, P2_, AON_, MCU_, PI_, SL_, SP_, AM_, ENV_, UI_).
- Reference designators: block Bn uses n01 to n99 (B1: U101, R101...; B12: U1201, R1201...). Test points TPn01...

## Blocks and files
B01_charger, B02_pv_input, B03_hub (B3 A packs + B5 monitor + B6 load disconnect), B04_ports (docks), B10_pi (B10 + B11), B12_starlink,
B14_audiomoth, B15_sht40, B17_ui.

Cut blocks are kept in `state/intent/removed/` (moved with `git mv`, not loaded: the loader reads `state/intent/B*.yaml` only):
B13_spares (spare 12 V outputs) and B16_env (outside sensor port), both cut on 2 Dec 2026 (DECISIONS D-028 items 3d and 2).
Their MCU pins are spare test pads in B08 (SPARE_GPIO27, 28, 29, 32, 46, 47).
V6 (2 Dec 2026, DECISIONS D-029, relayed): B07_always_on and B08_mcu moved to `removed/` too: the Pi 5 is the only computer and drives the
board through the harness J1001 (B10). See state/ARCHITECTURE_V6.md. Local net prefixes AON_ and MCU_ are no longer in use.
