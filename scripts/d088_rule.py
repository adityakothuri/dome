"""Print the D-088 U101 fan-out DRU rule (plain python). Use: python3 scripts/d088_rule.py [CLEARANCE_MM] [NAME]
Between an item lying wholly inside rule area U101_FANOUT (U101 courtyard + 1.5 mm, scripts/u101_fanout_zone.py)
and an item touching it, both on one of the charger's own nets below, the clearance is the normal net-class 0.15 mm (IPC-2221B Table 6-1
B4, 51-100 V, permanent polymer coating: 0.13 mm). PV to signal / connector / test pad (D-054 1.0 mm) and PV+ to
PV- are untouched: signal nets, GND, PV_NEG / PV_Q_D are not in the set. Two long items that only cross the area
(e.g. two pours) keep their class clearance; outside the area the 0.6 mm PV class holds."""
import sys
NETS = ["CHG_BTST1", "CHG_BTST1_C", "CHG_BTST2", "CHG_BTST2_C", "CHG_HIDRV1", "CHG_HIDRV2", "CHG_LODRV1", "CHG_LODRV2",
        "CHG_Q101_G", "CHG_Q102_G", "CHG_Q103_G", "CHG_Q104_G", "CHG_SW1", "CHG_SW2", "CHG_REGN", "CHG_DRV_SUP",
        "CHG_ACN", "CHG_ACP", "CHG_VACP", "CHG_VIN"]
c = sys.argv[1] if len(sys.argv) > 1 else "0.15"
name = sys.argv[2] if len(sys.argv) > 2 else "D-088 U101 fan-out zone (charger's own nets)"
def grp(x):
    return "(" + " || ".join("%s.NetName == '%s' || %s.NetName == '*/%s'" % (x, n, x, n) for n in NETS) + ")"
print('\n(rule "%s"\n\t(constraint clearance (min %smm))\n\t(condition "((A.enclosedByArea(\'U101_FANOUT\') && B.intersectsArea(\'U101_FANOUT\')) || (B.enclosedByArea(\'U101_FANOUT\') && A.intersectsArea(\'U101_FANOUT\'))) && %s && %s"))'
      % (name, c, grp("A"), grp("B")))
