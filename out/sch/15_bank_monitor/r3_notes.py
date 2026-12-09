"""Round 3 (9 Dec 2026) text edits to state/schematic/15_bank_monitor.yaml for critic
state/CRITIC/2026-12-08_sch_15_bank_monitor_r2.md M1 / L1-L5. Text only: no part, net or position of a part changes.
Every replaced string must occur exactly once (asserted)."""
import sys
P = "/Users/sandhyakothuri/dome-a-pcb/state/schematic/15_bank_monitor.yaml"
s = open(P).read()
R = [
 # M1(a) pull-up value in note 2
 ("the SDA / SCL pull-ups are the Pi's (pac1954.md 2).",
  "the SDA / SCL pull-ups are the Pi's own fixed 1.8 k to 3.3 V on GPIO2 / GPIO3 (rpi5.md line 107; intent I2C_A_SDA), none on this board."),
 # M1(d) footprint name in note 3
 ("R501 CSS2H-2512R-1L00F 1.0 mohm 1 % on its Kelvin footprint (taps from the inner pad edges, intent F-34),",
  "R501 CSS2H-2512R-1L00F 1.0 mohm 1 % on footprint dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin (LIBRARY_V8; taps from the inner pad edges, intent F-34),"),
 # L1 RDIFF
 ("bias 2.5 nA max x 10 ohm = 25 nV (INA p.5), 2 % of one 1.25 uV LSB [calc].",
  "bias 2.5 nA max x 10 ohm = 25 nV (INA p.5); the input differential impedance RDIFF 92 kohm typ (INA p.6, ina237.txt line 254) loads the 20 ohm: 20 / 92 k = 0.022 % gain error, 4.6 uV = 3.7 LSB at 21 A, inside the +/-0.3 % gain error [calc]."),
 # L5 R501 rise
 ("No thermal resistance is published (NOT FOUND, battery_side.md 3), so no rise is quoted; at 3.2 % (8.8 % worst) of rating the terminals sit at the board temperature.",
  "No thermal resistance is published (NOT FOUND, battery_side.md 3): the temperature rise is NOT quantified (bench item, RISKS sheet 15); 0.441 W worst continuous = 10 % of the 4.25 W left at 85 C [calc]."),
 # M1 note 5 numerator
 ("U502 SENSE 40 V abs max = 65 %, 32 V operating = 81 %,",
  "U502 SENSE 26.0 V / 40 V abs max = 65 %, 26.0 V / 32 V operating = 81 %,"),
 # M1(b) / misreading / L3 in note 10
 ("PI_3V3 is off whenever the Pi is halted or off (sheet 16): U501, U502, U465 are unpowered and bus A is at 0 V.",
  "PI_3V3 is off whenever the Pi is off, or halted with EEPROM POWER_OFF_ON_HALT=1 (caption top right; the default 0 halts to WARM_STANDBY with 3.3 V on and the monitors keep running): U501, U502, U465 are then unpowered and bus A is at 0 V."),
 ("the PAC1954 SENSE pins may sit at up to 32 V with VDD at 0 V (PAC p.5; their current in that state NOT ON FILE, pac1954.md 12; CHG_BUS is dead at night).",
  "the PAC1954 SENSE pins are allowed up to 32 V with VDD at 0 V (PAC p.5); they see at most CHG_BUS (OV barrier opens 15.98 to 17.02 V; 26.0 V pack crowbar while a path conducts), so 32 V is the allowance, not the exposure. Their current at VDD 0 is NOT ON FILE (pac1954.md 12) and costs the packs nothing: every SENSE pin is on CHG_BUS or its side of a charge FET, dead at night; by day the charger supplies it."),
 # L2 note 11
 ("TP501 VBAT_SYS = TP302 less I x 1 mohm: 7 mV at 7 A, 12.6 mV at 12.6 A [calc]; more means a bad R501 joint.",
  "TP501 VBAT_SYS. R501 check: read HUB_INP - HUB_INN differentially at the C501 pads (no current in R502 / R503, so it is the Kelvin voltage) = I x 1 mohm: 7 mV at 7 A, 12.6 mV at 12.6 A [calc], and compare with U501. TP302 - TP501 includes the bus copper: a coarse joint check only."),
 # firmware caption: L3 / L4
 ('      - "AIN1 (note 8)."\n',
  '      - "AIN1 (note 8). U465 read failure, ratio out of range or pin above"\n'
  '      - "0.56 V: wing temperature unknown -> that P1 / P2_CHG_EN low"\n'
  '      - "(calcs/wing_ntc.md 7 items 3-4; no hardware temperature cut)."\n'
  '      - "Pi EEPROM POWER_OFF_ON_HALT=1 (sheet 16): only then is PI_3V3"\n'
  '      - "off when halted (default 0 = WARM_STANDBY, 3.3 V stays on;"\n'
  '      - "datasheets/raspberry_pi_5_power.md 1, 2)."\n'),
 # left wrap
 ("  - at: [25.4, 180.34]\n    wrap: 200\n", "  - at: [25.4, 180.34]\n    wrap: 205\n"),
]
for a, b in R:
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
# new captions (inserted before the notes block): R501 footprint, bus A pull-ups
cap = '''  - at: [25.4, 71.12]
    lines:
      - "R501 footprint dome-a-local:R_Shunt_Bourns_"
      - "CSS2H-2512_Kelvin (intent F-34; footprints.md"
      - "line 99, css2h p.2): the bus uses the 2 solder pads;"
      - "copper stubs (pad numbers 1 / 2) from the inner pad"
      - "edges are the Kelvin taps to R502.1 / R503.1."
  - at: [198.12, 165.1]
    lines:
      - "Bus A pull-ups: the Pi's own fixed 1.8 k to 3.3 V"
      - "on GPIO2 / GPIO3 (sheet 16; rpi5.md line 107,"
      - "intent I2C_A_SDA); none on this board."
'''
anchor = "  - at: [25.4, 180.34]\n"
assert s.count(anchor) == 1
s = s.replace(anchor, cap + anchor)
open(P, "w").write(s)
print("ok", len(R), "replacements + 2 captions")
