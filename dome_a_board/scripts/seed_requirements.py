#!/usr/bin/env python3
"""One-time seed of state/requirements.json.

Takes every seed requirement verbatim from section 9 of the mega prompt and adds
the expansion list below (drawn from sections 1, 5.6, 14, 16, 18, 19, 20).
Refuses to run if the file exists: after seeding, requirements may only gain
entries or have `passes`/`evidence` changed (mega prompt section 3).
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "state" / "requirements.json"
SRC = ROOT / "design" / "DOME_A_PCB_MEGA_PROMPT.md"

CAT = {"PWR": "power", "PRT": "protection", "MCU": "mcu", "SNS": "sensing",
       "MEC": "mechanical", "INT": "connector", "CON": "connector",
       "THM": "thermal", "DFM": "dfm", "FWH": "firmware-hook",
       "REL": "reliability", "SHO": "showcase", "RDB": "readability",
       "PLC": "placement", "AUD": "audit", "SCH": "schedule",
       "HAT": "connector", "DOC": "documentation"}
SEV = {"PWR": "HIGH", "PRT": "CRITICAL", "MCU": "HIGH", "SNS": "MEDIUM",
       "MEC": "HIGH", "INT": "HIGH", "THM": "HIGH", "DFM": "HIGH",
       "FWH": "HIGH", "REL": "HIGH", "SHO": "LOW", "RDB": "HIGH",
       "PLC": "HIGH", "AUD": "CRITICAL", "SCH": "HIGH"}
SEV_OVERRIDE = {"PWR-001": "CRITICAL", "PWR-002": "CRITICAL", "PWR-003": "CRITICAL",
                "PWR-004": "CRITICAL", "PWR-005": "CRITICAL", "PWR-006": "CRITICAL",
                "PWR-009": "CRITICAL", "PWR-011": "CRITICAL", "FWH-003": "CRITICAL",
                "REL-006": "CRITICAL", "REL-007": "CRITICAL", "REL-009": "CRITICAL",
                "SNS-004": "HIGH", "SNS-001": "HIGH", "SHO-005": "MEDIUM"}
VERIFY = {
    "power": "schematic review + datasheet page in state/datasheets + calc in state/calcs + netlist diff",
    "protection": "schematic review + rating calc in state/calcs + critic pass",
    "mcu": "schematic review against RP2350 hardware design guide pages + GPIO map",
    "sensing": "schematic review + datasheet page + I2C address table script",
    "mechanical": "script check against refs/pcb_envelope + out/board_for_cad.json + render",
    "connector": "connector table in state/calcs + out/HARNESS.md + schematic review",
    "thermal": "calc in state/calcs/thermal + layout render",
    "dfm": "fab_export result + BOM stock script + kicad-cli DRC",
    "firmware-hook": "schematic review of the MCU net + datasheet register/pin page",
    "reliability": "derating table script + BOM columns + schematic review",
    "showcase": "files in out/showcase + silkscreen render",
    "readability": "style checker script output + cold-read subagent report",
    "placement": "placement metric scripts + floorplan overlay render",
    "audit": "report file in state/audits or state/CRITIC",
    "schedule": "dated entry in state/PROGRESS.md / DECISIONS.md",
    "documentation": "file exists in out/ and is reviewed by critic",
}

# (id, severity, requirement, verify_by or None for the category default)
EXTRA = [
    ("PWR-012", "CRITICAL", "Always-on 3.3 V regulator input never exceeds 80% of its voltage rating from either diode-OR source, including the solar leg at cold string Voc plus TVS clamp", None),
    ("PWR-013", "HIGH", "Charger ACUV divider set so charging starts only at a useful PV voltage; value from a saved calc", None),
    ("PWR-014", "HIGH", "Charger input current limit (ILIM) set from panel Imp and the 10 A PV fuse; calc saved", None),
    ("PWR-015", "CRITICAL", "Charger inductor saturation current >= 1.25 x worst-case peak inductor current; calc saved", None),
    ("PWR-016", "CRITICAL", "Charger power FETs VDS rating >= 1.25 x (cold string Voc + TVS clamp) on the PV side and >= 1.25 x max battery voltage on the battery side", None),
    ("PWR-017", "HIGH", "Hardware allows charge to 14.2 to 14.4 V then hold at about 13.5 V (register or pin path cited)", None),
    ("PWR-018", "HIGH", "Pi buck feedback divider calc saved; setpoint may be raised for harness drop only within the Pi 5 input limits (cited)", None),
    ("PWR-019", "CRITICAL", "Boost inductor saturation current >= 1.25 x peak inductor current at 10.5 V in, 30 V 2.2 A out; calc saved", None),
    ("PWR-020", "HIGH", "30 V rail ceramic capacitors used at <= 50% of rated voltage after DC-bias derating", None),
    ("PWR-021", "CRITICAL", "With the Starlink switch off, the Starlink connector sits at 0 V (no battery pass-through via the boost diode path)", None),
    ("PWR-022", "CRITICAL", "Load disconnect blocks current in both directions when off and is controlled by the MCU with hardware default OFF", None),
    ("PWR-023", "HIGH", "Load disconnect FET pair carries worst-case load current at <= 80% of rating at 45 C; conduction loss calc saved", None),
    ("PWR-024", "HIGH", "All battery-side copper, fuse holder and connectors rated for 15 A continuous with derating", None),
    ("PWR-025", "MEDIUM", "Two spare 12 V outputs, each switched, current-sensed to an MCU-readable channel, default OFF", None),
    ("PWR-026", "MEDIUM", "AudioMoth USB VBUS switched by a USB power switch with resistor-set current limit (calc saved), default OFF", None),
    ("PWR-027", "MEDIUM", "Env sensor port 3.3 V switched by a load switch, default OFF", None),
    ("PWR-028", "HIGH", "Each B port has port-side voltage sense with resolution good enough to confirm the pack is within 0.2 V of the bus before closing; calc saved", None),
    ("PWR-029", "CRITICAL", "B-port switch reverse-current behaviour (port higher than bus) is documented from the datasheet and handled in hardware", None),
    ("PWR-030", "CRITICAL", "Charger can charge the battery with the load disconnect open", None),
    ("PWR-031", "HIGH", "Worst-case analysis saved for every rail: min/max input, min/max load, -10 C and 60 C board temperature", None),
    ("PWR-032", "HIGH", "Charger, boost and buck component values cross-checked against the TI design calculator or datasheet design procedure; comparison saved", None),
    ("PWR-033", "HIGH", "Starlink input high-side switch carries boost input current at 10.5 V bus at <= 80% of its rating", None),
    ("PWR-034", "HIGH", "RP2350 core supply implemented exactly as the hardware design guide reference (cited)", None),
    ("PRT-007", "CRITICAL", "PV fuse rated 10 A with DC voltage rating >= cold string Voc", None),
    ("PRT-008", "CRITICAL", "Battery-bus TVS standoff above 14.6 V and clamp voltage below the abs max of every IC on the bus; calc saved", None),
    ("PRT-009", "CRITICAL", "Reverse-connected battery at port A does not damage the board; path analysed and saved", None),
    ("PRT-010", "HIGH", "ESD protection on the env sensor I2C lines and its switched 3.3 V", None),
    ("PRT-011", "HIGH", "Low-capacitance ESD protection on AudioMoth USB D+/D- and VBUS", None),
    ("PRT-012", "HIGH", "ESD protection on the button and LED lines", None),
    ("PRT-013", "HIGH", "ESD protection on B-port sense lines", None),
    ("PRT-014", "CRITICAL", "No Pi GPIO sees more than 3.3 V, and no board signal back-powers the Pi through a GPIO when the Pi 5 V rail is off", None),
    ("PRT-015", "HIGH", "A short on any B port is current-limited by its switch without blowing the main battery fuse", None),
    ("PRT-016", "HIGH", "PV nets keep >= 0.5 mm clearance and meet IPC-2221 creepage for 60 V coated", "DRC net-class rule + kicad-cli DRC report"),
    ("PRT-017", "MEDIUM", "Spare outputs survive a short circuit and an inductive load turn-off", None),
    ("MCU-006", "HIGH", "QSPI flash wired per the RP2350 hardware design guide (cited), with the BOOTSEL circuit", None),
    ("MCU-007", "HIGH", "12 MHz crystal circuit and load capacitors per the hardware design guide; load-cap calc saved", None),
    ("MCU-008", "CRITICAL", "With a blank or absent MCU every load stays OFF (pull-down on every EN net) unless the force-on jumper is fitted", None),
    ("MCU-009", "HIGH", "Enough ADC channels exist for every port voltage and current-sense signal (MCU ADC count from datasheet, or an added mux/ADC); channel map saved", None),
    ("MCU-010", "MEDIUM", "Service USB-C wired for device mode with CC resistors and ESD protection", None),
    ("MCU-011", "HIGH", "I2C topology defined: which bus the MCU masters, how the Pi reaches devices, no multi-master conflict; documented in the I2C table", None),
    ("MCU-012", "MEDIUM", "RUN (reset) accessible on a pad or button", None),
    ("MCU-013", "HIGH", "MCU reaches every block EN and sense line so self-test firmware can exercise each block", None),
    ("MCU-014", "HIGH", "GPIO map saved; no pin double-booked; pin functions checked against the RP2350 datasheet function table", None),
    ("SNS-005", "HIGH", "INA228 shunt dissipation at 15 A is <= 50% of its power rating; calc saved", None),
    ("SNS-006", "MEDIUM", "INA228 ALERT routed to the MCU; address strap documented", None),
    ("SNS-007", "HIGH", "Pack NTC path defined end to end: which pack, which connector pins, harness wire; documented in HARNESS.md", None),
    ("SNS-008", "MEDIUM", "PV voltage and charge current readable by the MCU (charger ADC registers or a divider)", None),
    ("SNS-009", "MEDIUM", "Starlink and spare switch current-sense outputs readable by the MCU", None),
    ("CON-001", "HIGH", "Battery A connector is a Mini-Fit Jr 4-pin with 2 circuits per polarity", None),
    ("CON-002", "HIGH", "B-port board connectors per the approved port count, each behind its own high-side switch", None),
    ("CON-003", "HIGH", "PV connector is keyed so it cannot accept a battery, Starlink or spare plug", None),
    ("CON-004", "HIGH", "Starlink connector differs in pin count or key from the PV connector", None),
    ("CON-005", "MEDIUM", "Two spare 12 V connectors present", None),
    ("CON-006", "CRITICAL", "Pi harness board connector carries 5.1 V on 2 circuits, GND on >= 3, SDA, SCL, ID_SD, ID_SC, heartbeat, shutdown request and power button", None),
    ("CON-007", "MEDIUM", "Env sensor JST GH 4-pin in Qwiic pin order", None),
    ("CON-008", "MEDIUM", "Button + LED JST GH 4-pin connector present", None),
    ("CON-009", "MEDIUM", "USB-A receptacle (switched power) plus JST GH 4-pin USB data input present", None),
    ("CON-010", "HIGH", "Each mating pair uses one plating (gold or tin), never mixed", None),
    ("CON-011", "HIGH", "No unlatched or friction-fit connector on anything leaving the board except the Pi-end 2x20 housing, which has a retention method", None),
    ("CON-012", "MEDIUM", "CR2032 holder with a retention clip", None),
    ("CON-013", "HIGH", "Any through-hole housing JLCPCB cannot assemble is logged in DECISIONS.md with a hand-fit plan", None),
    ("CON-014", "HIGH", "Field-replaceable mini blade fuse holder directly behind the battery connector", None),
    ("HAT-001", "HIGH", "HAT+ ID EEPROM on ID_SD/ID_SC with pull-ups and write protection per the HAT+ spec (cited)", None),
    ("MEC-005", "HIGH", "Mounting holes sit on the enclosure bosses from bosses.json (M2.5 or M3, plated)", None),
    ("MEC-006", "MEDIUM", "Outline corners rounded >= 1 mm; one straight edge or breakaway rails for assembly", None),
    ("MEC-007", "HIGH", "No connector faces a wall closer than its plug length plus the wire minimum bend radius", None),
    ("MEC-008", "MEDIUM", "Every part taller than 5 mm listed with its position", None),
    ("MEC-009", "LOW", "Provisions for a Rev B CM5 board recorded in DECISIONS.md", None),
    ("MEC-010", "HIGH", "No part of the board or its parts sits over the battery", None),
    ("MEC-011", "HIGH", "Conformal-coat keep-outs drawn on a user layer over connectors, test points, SHT40, CR2032 holder and USB-C", None),
    ("MEC-012", "MEDIUM", "Heat-path area marked on a fab layer and passed to the CAD agent", None),
    ("THM-003", "HIGH", "Charger stage, boost and buck are spread apart and away from the SHT40, RTC crystal and MCU", None),
    ("THM-004", "MEDIUM", "No hot part sits where it would heat the Pi SoC region", None),
    ("DFM-004", "HIGH", "Stack-up Signal / GND / Power / Signal with 2 oz outer copper confirmed as a JLCPCB option, with cost", None),
    ("DFM-005", "MEDIUM", "ENIG finish specified", None),
    ("DFM-006", "HIGH", "Board rules per section 5.6: signal track/space >= 0.15 mm, default via 0.3/0.6 mm, copper to edge >= 0.5 mm", "kicad-cli DRC with the custom rules file"),
    ("DFM-007", "HIGH", "No via in pad unless filled and capped by the fab and costed", None),
    ("DFM-008", "MEDIUM", "Fiducials present if JLCPCB assembly needs them", None),
    ("DFM-009", "HIGH", "Gerber viewer render matches the KiCad render layer by layer", None),
    ("DFM-010", "MEDIUM", "No silkscreen on pads; refdes readable from one direction", None),
    ("DFM-011", "HIGH", "Every BOM line in stock at 5 assemblies + 20% on the day of the Gate 3 check", None),
    ("FWH-004", "HIGH", "Pi shutdown-request output and Pi heartbeat input wired between the MCU and the Pi harness", None),
    ("FWH-005", "HIGH", "Pi 5 V enable controllable by the MCU (buck EN or eFuse EN), default OFF", None),
    ("FWH-006", "HIGH", "RTC interrupt wired to the MCU so a schedule can wake it", None),
    ("FWH-007", "HIGH", "Charger enable/disable controllable by the MCU and by the fallback jumper", None),
    ("FWH-008", "MEDIUM", "Rail LEDs can be switched off by the MCU or one solder jumper", None),
    ("DOC-001", "HIGH", "out/BRINGUP.md: block-by-block power-on, expected voltage and current at every test point, failure actions", None),
    ("DOC-002", "HIGH", "out/ACCEPTANCE_TEST.md: pass/fail checklist per board", None),
    ("DOC-003", "MEDIUM", "out/FIELD_SERVICE.md: board swap, LED codes, fuse checks, labelled renders", None),
    ("DOC-004", "LOW", "Serial number box on silkscreen and a serial field in the HAT EEPROM", None),
    ("DOC-005", "HIGH", "out/review/ package complete for the human hardware engineer (section 20.8)", None),
]


def main():
    if OUT.exists():
        sys.exit(f"{OUT} exists. Requirements are append-only; edit by hand per section 3.")
    text = SRC.read_text()
    sec9 = text.split("## 9. SEED REQUIREMENTS")[1].split("## 10. REPORTING FORMAT")[0]
    reqs = []
    for m in re.finditer(r"^- ([A-Z]{3}-\d{3}[a-z]?) (.+)$", sec9, re.M):
        rid, body = m.group(1), m.group(2).strip()
        pre = rid[:3]
        reqs.append({"id": rid, "category": CAT[pre], "requirement": body,
                     "verify_by": VERIFY[CAT[pre]],
                     "severity": SEV_OVERRIDE.get(rid, SEV[pre]),
                     "passes": False, "evidence": None, "source": "section 9 seed"})
    seen = {r["id"] for r in reqs}
    for rid, sev, body, how in EXTRA:
        assert rid not in seen, rid
        seen.add(rid)
        cat = CAT[rid[:3]]
        reqs.append({"id": rid, "category": cat, "requirement": body,
                     "verify_by": how or VERIFY[cat], "severity": sev,
                     "passes": False, "evidence": None, "source": "expansion, iteration 1"})
    OUT.write_text(json.dumps(reqs, indent=1) + "\n")
    print(len(reqs), "requirements written")


if __name__ == "__main__":
    main()
