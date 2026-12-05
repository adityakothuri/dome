"""Round 32 (V18, critic 2026-12-04 H3, reviewer ruling, PENDING OWNER SIGNATURE): the scoped D-054 PV clearance, one place for every checker.

  * PV nets: intent v over 50 V (exactly D-054's list).
  * 1.0 mm (D-054): a PV pad to a pad of another part on a low-voltage SIGNAL net, and any PV pad to a pad of a connector (J*) or test point (TP*)
    on another net. Screws and metal stay with `metal` (3 mm).
  * 0.6 mm (IPC-2221B Table 6-1 B2, 31 to 100 V external uncoated): inside the power stage, a PV pad to a pad on a power-stage net: intent class
    power* (which includes GND), the charger's gate-drive / bootstrap nets and the PV-referenced VAC divider taps (STAGE below; the critic's
    "between the VAC / ACP / ACN / BTST / HIDRV parts").
  * 0.6 mm: the D-046 barrier nets CHG_LINK / CHG_OVP_* (NEW_PARTS_D046.md), as before.
  * Exempt: pads of one footprint, and any pair with a pad of U101 (BQ25756 0.5 mm pitch; the reviewer's ruling: U101's own pins exempt).
  * 5 Dec 2026 (placement-reasonableness audit M6, the critic's seed need('D201','PV_POS','D204','PV_NEG') -> None): two DIFFERENT PV nets were
    exempt (`ha == hb`), so a PV_POS pad 0.1 mm from a PV_NEG pad passed. Now a pair of two different PV nets needs:
      - nothing when both nets are in one LOW-DIFFERENTIAL group (GROUPS: nets joined by a fuse, the 2 mohm RAC shunt or a 10 ohm filter /
        snubber resistor, so they never differ by more than a few volts: the input group PV_CONN_P / PV_POS / CHG_VIN / CHG_ACP / CHG_ACN /
        CHG_VACP / CHG_VIN_DAMP, and the SW1 group SW1 / BTST1 / BTST1_C / HIDRV1 / Q101_G / SNB1 whose bootstrap rides SW1);
      - 0.6 mm (IPC-2221B B2, the same scoped figure as PV to a power-stage net) when both nets are charger power-stage nets (STAGE_PV);
      - 1.0 mm (D-054) otherwise: PV_POS / PV_NEG, PV_POS / PV_Q_D, PV_CONN_P / PV_NEG and every other full-PV-voltage pair.
"""
import os
import yaml

PV_V = 50.0
CLR_SIG = 1.0
CLR_PWR = 0.6
EXEMPT_REFS = ("U101",)
BARRIER_06 = ("CHG_LINK", "CHG_OVP_")
GROUPS = ({"PV_CONN_P", "PV_POS", "CHG_VIN", "CHG_ACP", "CHG_ACN", "CHG_VACP", "CHG_VIN_DAMP"},
          {"CHG_SW1", "CHG_BTST1", "CHG_BTST1_C", "CHG_HIDRV1", "CHG_Q101_G", "CHG_SNB1"})
STAGE_PV = {"CHG_VIN", "CHG_SW1", "CHG_BTST1", "CHG_BTST1_C", "CHG_HIDRV1", "CHG_Q101_G", "CHG_SNB1", "CHG_ACP", "CHG_ACN", "CHG_VACP", "CHG_VIN_DAMP"}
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
    if not ha and not hb:
        return None
    if ref_a in EXEMPT_REFS or ref_b in EXEMPT_REFS:
        return None
    if ha and hb:      # 5 Dec 2026 (audit M6): two different PV nets
        if any(net_a in g and net_b in g for g in GROUPS):
            return None
        if net_a in STAGE_PV and net_b in STAGE_PV and not ref_a.startswith(("J", "TP")) and not ref_b.startswith(("J", "TP")):
            return CLR_PWR
        return CLR_SIG
    hv_ref, lv_ref, lv_net = (ref_a, ref_b, net_b) if ha else (ref_b, ref_a, net_a)
    hv_net = net_a if ha else net_b
    if lv_ref.startswith(("J", "TP")) or hv_ref.startswith(("J", "TP")):
        return CLR_SIG
    if hv_net.startswith(BARRIER_06) or lv_net.startswith(BARRIER_06):
        return CLR_PWR
    if lv_net in c["pwr"] or lv_net in STAGE:
        return CLR_PWR
    return CLR_SIG
