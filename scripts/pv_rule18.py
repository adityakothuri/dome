"""Round 32 (V18, critic 2026-12-04 H3, reviewer ruling, PENDING OWNER SIGNATURE): the scoped D-054 PV clearance, one place for every checker.

  * PV nets: intent v over 50 V (exactly D-054's list).
  * 1.0 mm (D-054): a PV pad to a pad of another part on a low-voltage SIGNAL net, and any PV pad to a pad of a connector (J*) or test point (TP*)
    on another net. Screws and metal stay with `metal` (3 mm).
  * 0.6 mm (IPC-2221B Table 6-1 B2, 31 to 100 V external uncoated): inside the power stage, a PV pad to a pad on a power-stage net: intent class
    power* (which includes GND), the charger's gate-drive / bootstrap nets and the PV-referenced VAC divider taps (STAGE below; the critic's
    "between the VAC / ACP / ACN / BTST / HIDRV parts").
  * 0.6 mm: the D-046 barrier nets CHG_LINK / CHG_OVP_* (NEW_PARTS_D046.md), as before.
  * Exempt: pads of one footprint, and any pair with a pad of U101 (BQ25756 0.5 mm pitch; the reviewer's ruling: U101's own pins exempt).
"""
import os
import yaml

PV_V = 50.0
CLR_SIG = 1.0
CLR_PWR = 0.6
EXEMPT_REFS = ("U101",)
BARRIER_06 = ("CHG_LINK", "CHG_OVP_")
STAGE = {"CHG_LODRV1", "CHG_LODRV2", "CHG_HIDRV1", "CHG_HIDRV2", "CHG_Q101_G", "CHG_Q102_G", "CHG_Q103_G", "CHG_Q104_G", "CHG_BTST1", "CHG_BTST1_C",
         "CHG_BTST2", "CHG_BTST2_C", "CHG_BST_A", "CHG_BST_B", "CHG_REGN", "CHG_DRV_SUP", "CHG_SNB1", "CHG_SNB2", "CHG_ACUV", "CHG_ACOV", "PV_Q_G"}
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_C = {}


def _load():
    if not _C:
        d = yaml.safe_load(open(os.path.join(_ROOT, "state", "intent_netlist.yaml")))
        nets = d["nets"]
        _C["pv"] = {n for n, a in nets.items() if isinstance(a, dict) and float(a.get("v") or 0) > PV_V}
        _C["pwr"] = {n for n, a in nets.items() if isinstance(a, dict) and str(a.get("class", "")).startswith("power")}
    return _C


def pv_nets():
    return set(_load()["pv"])


def need(ref_a, net_a, ref_b, net_b):
    """Clearance (mm) pad a / pad b of DIFFERENT parts must keep, or None when the rule does not apply."""
    c = _load()
    if not net_a or not net_b or net_a == net_b or ref_a == ref_b:
        return None
    ha, hb = net_a in c["pv"], net_b in c["pv"]
    if ha == hb:
        return None
    if ref_a in EXEMPT_REFS or ref_b in EXEMPT_REFS:
        return None
    hv_ref, lv_ref, lv_net = (ref_a, ref_b, net_b) if ha else (ref_b, ref_a, net_a)
    hv_net = net_a if ha else net_b
    if lv_ref.startswith(("J", "TP")) or hv_ref.startswith(("J", "TP")):
        return CLR_SIG
    if hv_net.startswith(BARRIER_06) or lv_net.startswith(BARRIER_06):
        return CLR_PWR
    if lv_net in c["pwr"] or lv_net in STAGE:
        return CLR_PWR
    return CLR_SIG
