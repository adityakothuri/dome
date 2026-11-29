#!/usr/bin/env python3
"""RP2350B GPIO map for Dome A (MCU-004, MCU-009, MCU-013, MCU-014). Writes gpio_map.md.

The function table is NOT typed here: it is parsed from state/datasheets/rp2350b.md section 3
(itself extracted from the RP2350 datasheet, DS p.541-542, and script-checked there). The script
fails (exit 1) on a double-booked pin, a function the datasheet table does not offer on that pin,
or an ADC net on a non-ADC pin.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
src = (ROOT / "state/datasheets/rp2350b.md").read_text().splitlines()

table = {}  # gpio -> dict(pin, F1, F2, F3, F4, F9, F10, F11, ADC, pad)
for line in src:
    m = re.match(r"\|\s*(\d+)\s*\|\s*(\d+)\s*\|(.*)\|\s*$", line)
    if not m:
        continue
    cells = [c.strip().strip("*") for c in m.group(3).split("|")]
    if len(cells) != 10:
        continue
    g = int(m.group(1))
    if g in table:
        continue
    table[g] = dict(pin=int(m.group(2)), F0=cells[0], F1=cells[1], F2=cells[2], F3=cells[3], F4=cells[4],
                    F9=cells[5], F10=cells[6], F11=cells[7], ADC=cells[8], pad=cells[9])
assert sorted(table) == list(range(48)), f"function table incomplete: {len(table)} rows"

# (gpio, net, direction, function column, expected function text or None for SIO/ADC, block, default / note)
PD = "10 k pull-down on the net: OFF with a blank MCU"
PU = "open-drain source, 10 k pull-up to +3V3_AON"
M = [
    (0, "I2C_A_SDA", "IO", "F3", "I2C0 SDA", "bus A", "MCU is the only master; pull-up to +3V3_AON"),
    (1, "I2C_A_SCL", "IO", "F3", "I2C0 SCL", "bus A", "as above"),
    (2, "I2C_PI_SDA", "IO", "F3", "I2C1 SDA", "B10 Pi link", "MCU is slave; behind the PCA9306 enabled by the Pi's 3.3 V"),
    (3, "I2C_PI_SCL", "IO", "F3", "I2C1 SCL", "B10 Pi link", "as above"),
    (4, "PI_HEARTBEAT", "in", "SIO", None, "B10", "from a Pi GPIO, series resistor; FT pad"),
    (5, "PI_SHDN_REQ", "out", "SIO", None, "B10", "active high; 10 k pull-down at the gate of an N-FET that pulls the Pi line low (PRT-014)"),
    (6, "PI_3V3_PRESENT", "in", "SIO", None, "B10", "Pi 3.3 V through a series resistor; FT pad"),
    (7, "PI_5V_EN", "out", "SIO", None, "B10 buck EN", PD + ". Also the watchdog power-cycle path (MCU-005)"),
    (8, "PI_5V_PG", "in", "SIO", None, "B10 buck PG",
     "open-drain source, 100 k pull-up to +3V3_AON (R1008; TI's value, calcs/pi_rail.md section 8: 33 uA while PG is low, not the 330 uA of 10 k). "
     "PG reads high with the buck's VIN below 2 V: qualify with PI_5V_EN and LOAD_EN"),
    (9, "CHG_INT_N", "in", "SIO", None, "B1 BQ25756 INT", PU),
    (10, "CHG_STAT1", "in", "SIO", None, "B1 STAT1", PU),
    (11, "CHG_STAT2", "in", "SIO", None, "B1 STAT2", PU),
    (12, "CHG_PG_N", "in", "SIO", None, "B1 PG (solar present)", PU),
    (13, "CHG_CE_N", "out", "SIO", None, "B1 CE", "default set by a resistor + jumper (Gate 1 decision, D-009 item 1)"),
    (14, "CHG_ICHG_HI", "out", "SIO", None, "B1 second ICHG resistor FET", "10 k pull-down: low charge ceiling with a blank MCU"),
    (15, "CHG_VABS", "out", "SIO", None, "B1 FB divider leg FET", "10 k pull-down: 13.5 V hold voltage with a blank MCU"),
    (16, "INA_ALERT_N", "in", "SIO", None, "B5 INA228 ALERT", PU),
    (17, "RTC_INT_N", "in", "SIO", None, "B9 RV-3028 INT", PU + ". Wake source"),
    (18, "LOAD_EN", "out", "SIO", None, "B6 LM74502 EN", PD),
    (19, "PORT1_EN", "out", "SIO", None, "B4 port 1 latch data input", PD + ". Port closes only after PORT1_ARM clocks this in"),
    (20, "PORT1_OC_N", "in", "SIO", None, "B4 port 1 latch output read-back", "high = port commanded on; goes low when the hardware trip clears the latch"),
    (21, "PORT2_EN", "out", "SIO", None, "B4 port 2", PD),
    (22, "PORT2_OC_N", "in", "SIO", None, "B4 port 2", "as port 1"),
    (23, "SL_SW_EN", "out", "SIO", None, "B12 LM74910 EN", PD),
    (24, "SL_BOOST_EN", "out", "SIO", None, "B12 LM5123 UVLO/EN", PD),
    (25, "SL_PG", "in", "SIO", None, "B12 LM5123 PGOOD", "open-drain; pull-up rail limited by the LM5123 pin rule, see its file"),
    (26, "SL_FLT_N", "in", "SIO", None, "B12 LM74910 FLT", PU),
    (27, "SP1_EN", "out", "SIO", None, "B13 spare 1 TPS16630 SHDN", PD + " (the pin floats ON by itself, F-17)"),
    (28, "SP2_EN", "out", "SIO", None, "B13 spare 2", PD),
    (29, "SP_FLT_N", "in", "SIO", None, "B13 both FLT pins wire-ORed", PU + ". Firmware finds which output from IMON"),
    (30, "AM_EN", "out", "SIO", None, "B14 AudioMoth USB switch EN", PD),
    (31, "PORT1_ARM", "out", "SIO", None, "B4 port 1 latch clock", "10 k pull-down. A rising edge with PORT1_EN high closes the port (calcs/port_switch.md)"),
    (32, "ENV_EN", "out", "SIO", None, "B16 env port switch EN (the I2C isolator follows the switched rail)", PD),
    (33, "AUX_FLT_N", "in", "SIO", None, "B14 and B16 FAULT pins wire-ORed", PU),
    (34, "DBG_UART_TX", "out", "F11", "UART0 TX", "debug pads", "test pads only"),
    (35, "DBG_UART_RX", "in", "F11", "UART0 RX", "debug pads", "test pads only"),
    (36, "LED_STATUS", "out", "SIO", None, "on-board LED", ""),
    (37, "BTN_N", "in", "SIO", None, "panel button", "pull-up to +3V3_AON, ESD part (PRT-012). Wake source"),
    (38, "BTN_LED", "out", "F4", "PWM11 A", "button LED ring driver", PD),
    (39, "PORT2_ARM", "out", "SIO", None, "B4 port 2 latch clock", "10 k pull-down"),
    (40, "PORT1_VSENSE", "adc", "ADC", "ADC0", "B4 port 1 port-side voltage", "divider + clamp: pad is not fault tolerant (F-19)"),
    (41, "PORT1_ISENSE", "adc", "ADC", "ADC1", "B4 port 1 INA181 output", ""),
    (42, "PORT2_VSENSE", "adc", "ADC", "ADC2", "B4 port 2 port-side voltage", "divider + clamp"),
    (43, "PORT2_ISENSE", "adc", "ADC", "ADC3", "B4 port 2 INA181 output", ""),
    (44, "SL_IMON", "adc", "ADC", "ADC4", "B12 LM74910 IMON", "clamped"),
    (45, "SL_VOUT_SENSE", "adc", "ADC", "ADC5", "B12 30 V rail divider", "divider + clamp; also proves 0 V when off (PWR-021)"),
    (46, "SP1_IMON", "adc", "ADC", "ADC6", "B13 spare 1 TPS16630 IMON", ""),
    (47, "SP2_IMON", "adc", "ADC", "ADC7", "B13 spare 2 TPS16630 IMON", ""),
]

errors = []
seen_g, seen_n = set(), set()
for g, net, d, col, want, block, note in M:
    if g in seen_g:
        errors.append(f"GPIO{g} double-booked")
    if net in seen_n:
        errors.append(f"net {net} used twice")
    seen_g.add(g)
    seen_n.add(net)
    row = table[g]
    if col in ("F3", "F4", "F11", "F2", "F1") and row[col] != want:
        errors.append(f"GPIO{g}: datasheet {col} is '{row[col]}', map wants '{want}'")
    if col == "ADC" and row["ADC"] != want:
        errors.append(f"GPIO{g}: datasheet ADC cell is '{row['ADC']}', map wants '{want}'")
    if col != "ADC" and d != "" and row["ADC"] and col == "SIO":
        errors.append(f"GPIO{g}: digital net on an ADC pad")
missing = sorted(set(range(48)) - seen_g)
if missing:
    errors.append(f"GPIOs with no entry: {missing}")

L = ["# RP2350B GPIO map (first issue)\n",
     "Generated by `state/calcs/gpio_map.py`, which parses the function table in `state/datasheets/rp2350b.md` section 3 "
     "(RP2350 datasheet p.541, p.542) and checks every row. Requirements: MCU-004, MCU-009, MCU-013, MCU-014. "
     "Depends on the RP2350B being approved in place of the RP2350A (D-008). Pin numbers are QFN-80 package pins from the same file.\n",
     f"**Check result: {'PASS, 48 of 48 GPIOs assigned, no double booking, every peripheral function exists on its pin' if not errors else 'FAIL'}**\n"]
for e in errors:
    L.append(f"- ERROR: {e}")
L += ["| GPIO | Pkg pin | Net | Dir | Function (datasheet column) | Pad | Block | Default state / note |", "|---|---|---|---|---|---|---|---|"]
for g, net, d, col, want, block, note in M:
    row = table[g]
    fn = "SIO (F5)" if col == "SIO" else f"{want} ({col})"
    L.append(f"| {g} | {row['pin']} | {net} | {d} | {fn} | {row['pad']} | {block} | {note} |")
n_out = sum(1 for m in M if m[2] == "out")
L += ["",
      "## Counts",
      f"- Outputs {n_out}, inputs {sum(1 for m in M if m[2] == 'in')}, bidirectional {sum(1 for m in M if m[2] == 'IO')}, ADC {sum(1 for m in M if m[2] == 'adc')}, spare {sum(1 for m in M if m[2] == '')}.",
      "- **All 8 ADC inputs are used and no digital pin is spare (the two debug UART pins are the only ones that could be given up).** Any new signal means dropping one or adding an I2C expander.",
      "- Not on GPIOs (dedicated pins, see `datasheets/rp2350b.md`): QSPI flash, USB D+/D-, SWD, RUN, crystal.",
      "- Not wired to the MCU at all: battery voltage and net current (INA228 over I2C), PV voltage and charge current (BQ25756 ADC registers over I2C, SNS-008), board temperature (SHT40, INA228 die).",
      "",
      "## Design rules that go with the map",
      "1. Every `_EN` net has a 10 k class pull-down at the load end, and firmware leaves the input buffer off on output-only pins (F-19, erratum E9). Each enable held high costs about 0.33 mA at 3.3 V through 10 k: summed in `calcs/idle_budget.md`.",
      "2. GPIO40 to 47 are not fault tolerant: no more than IOVDD + 0.5 V, which is 0.5 V when the 3.3 V rail is down. Every ADC source that can be live with the rail down gets a high-value divider and a clamp.",
      "3. Wire-ORed fault lines (SP_FLT_N, AUX_FLT_N) rely on every source being open-drain: TPS16630 FLT (`tps1663.md`, p.6), TPS2553 FAULT (`tps2553.md`, p.4). The env-port switch is not chosen yet; if its fault pin is not open-drain it cannot share AUX_FLT_N.",
      "4. I2C: the RP2350 has two controllers. I2C0 masters bus A; I2C1 is the slave on the Pi link. The off-board env sensor cable therefore sits on bus A behind its own PCA9306 isolator, enabled from the port's switched 3.3 V (so it also opens by itself if the cable shorts that rail), so a shorted cable cannot hold the charger/monitor bus low while the port is off. (`calcs/i2c_map.md` updated to match.)",
      "5. Pin order within a group may change at placement to shorten routes. Any change is made here first and the script re-run; the schematic follows this file.",
      "",
      "## Not yet covered",
      "- Charger STAT pins could be dropped (the same status is in I2C registers) if two more pins are needed; MCU-004 lists them, so they stay.",
      "- The port overcurrent trip latches in hardware (flip-flop per port, `calcs/port_switch.md`); PORTn_ARM re-arms it.",
      ]
(pathlib.Path(__file__).parent / "gpio_map.md").write_text("\n".join(L) + "\n")
print(L[2])
for e in errors:
    print("ERROR", e)
sys.exit(1 if errors else 0)
