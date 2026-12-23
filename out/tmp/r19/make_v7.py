"""Round 19 scratch: writes scripts/floorplan_gen_v7.py from scripts/floorplan_gen_v6.py (text edits). Run once; the result is then edited by hand."""
s = open("scripts/floorplan_gen_v6.py").read()


def rep(a, b):
    global s
    assert s.count(a) >= 1, a[:80]
    s = s.replace(a, b, 1)


a = s.index('"""')
b = s.index('"""', a + 3) + 3
s = s[:a] + '''"""Round 19 (2 Dec 2026): arrangement V7 = V6 (round 18) with the pack isolation V4 of the netlist at 3644f26 (D-026, D-028) on state/placement/outline_V6.json.
  .venv/bin/python scripts/floorplan_gen_v7.py 96 [--place] [--tmp] [--stage 1|2|3] [--<TUNABLE> value]
ONE hand-made arrangement, NOT an optimum, and NOT a passing one (PACKING.md Round 19). What differs from scripts/floorplan_gen_v6.py:
  cells     four isolation cells (b03_iso x 2, b04_iso x 2): A1 / A2 directly above their input stages (pack node straight up into the cell), P1 above port 1
            beside the charger's exit corner, P2 above port 2 at the left end; every cell's Dd drains face up
  bar       bank bar ABOVE the A cells: the cells' drain edges stand on its bank lane; the dock cells reach the lane's two ends by a bank feed each
  rail      charger-rail parts (clamp, bleed, landing pads, the two NOT FITTED fallback links) between port 1 and the P1 cell at the charger's exit corner
  CHG_BUS   new bus: charger exit link -> rail -> the Dc source of each cell (8.5 A)
  VBAT_SYS  the id the checker requires is now the fallback path JP104 (rail) -> shunt R501 (bar), 8 A: the charger output itself is CHG_BUS
  switch    Starlink switch beside the bar in the same row (left of it)
  clamps    one pack-side clamp per A stage (b03_tvs) between its battery header and its stage
The stack stage + cell + bar is 70.2 mm deep from Yb 36.9: it needs D 108. At D 94 / 96 / 98 the SAME positions are written, so that the checker
states by how much they miss. Power flow: PV -> charger -> CHG_BUS -> cells -> pack nodes -> packs; packs -> pack nodes -> cells -> bank lane -> shunt -> loads.
Buses: own list below."""''' + s[b:]
rep('"SY": 36.9, "X1": 94.14, "BX": 107.5,', '"SY": 36.9, "X1": 94.14, "BX": 104.0, "CA1": 95.9, "CP1": 75.6, "CP2": 140.0, "G": 0.2, "RY": 52.6, "W_CHG": 4.0,')
rep('"SWX": 135.8, "SWY": 72.7,', '"SWX": 137.3, "SWY": 0.0,')
rep('class V6(g2.G2):', 'class V7(g2.G2):')
rep('dropped = ["ui_env", "b13_spares", "conn_spare", "b12_boost_a", "conn_starlink", "conn_starlink_mf2"]',
    'dropped = ["b12_boost_a", "conn_starlink", "conn_starlink_mf2"]      # b12_boost_a names the dropped boost scope for the checker (its SL_OUT alias); there is no such module file any more')
rep('g = V6(name or "V6_D%d" % H, H, "outline V6 (frozen board_envelope_v5.json + exchanges 64, 66, 69), band 174 x %.0f mm, one-sided, no boost, two battery inputs; Pi harness header on the left leg; strict checker; round 18" % H,',
    'g = V7(name or "V7_D%d" % H, H, "outline V6 (frozen board_envelope_v5.json), band 174 x %.0f mm, one-sided, pack isolation V4 (four cells), two battery inputs; round 19" % H,')
rep('g.L.update(one_sided=True, variant="V6", one_pack=False)', 'g.L.update(one_sided=True, variant="V7", one_pack=False)')
rep('    BY = SY + st["h"] + 0.3\n', '    cl = MODS["b03_iso"]["bounding_box"]\n    CYB = SY + st["h"] + T["G"]\n    BY = CYB + cl["h"] + T["G"]\n')
rep('''    P("bar", "b03_bar", T["BX"], BY, 180, why="bank bar above the stages: both bank nodes come straight up onto its lane; shunt end toward the charger")
    P("switch", "b12_switch", T["SWX"], min(T["SWY"], H - 8.0 - fp.EDGE - MODS["b12_switch"]["bounding_box"]["h"]), 180, why="Starlink switch lying left of the bar above the bank feed of port 2, as high as the plain-boss notch lets it (away from the humidity sensor): load bus in at its right end, output at its left end above port 2")''',
    '''    P("isoA1", "b03_iso", T["CA1"], CYB, 180, instance="1", why="A1 isolation cell directly above stage 1: pack node straight up into it, Dd drains up onto the bank lane, Dc source toward the charger")
    P("isoA2", "b03_iso", T["CA1"] + cl["w"] + 0.3, CYB, 180, instance="2", why="A2 isolation cell directly above stage 2")
    P("isoP1", "b04_iso", T["CP1"], T["RY"] + MODS["b01_rail"]["bounding_box"]["h"] + 0.3, 180, instance="1", why="P1 isolation cell above port 1 beside the charger's exit corner: pack node down onto port 1's top end, bank feed left onto the lane")
    P("isoP2", "b04_iso", T["CP2"], CYB, 180, instance="2", why="P2 isolation cell above port 2 at the left end: pack node down onto port 2's top end, bank feed right onto the lane")
    P("rail", "b01_rail", T["CP1"], T["RY"], 180, why="charger-rail parts at the charger's exit corner between port 1 and the P1 cell")
    P("tvs1", "b03_tvs", X1 + 11.0, 29.9, 180, instance="1", why="pack-side clamp of A1 between the header and the stage, at the fuse's stage-side pad")
    P("tvs2", "b03_tvs", X1 + st["w"] + 0.3 + 11.0, 29.9, 180, instance="2", why="pack-side clamp of A2")
    P("bar", "b03_bar", T["BX"], BY, 180, why="bank bar above the A cells: their drain edges stand on its lane; shunt end toward the charger")
    P("switch", "b12_switch", T["SWX"], BY + T["SWY"], 180, why="Starlink switch left of the bar in the same row: load bus in at its right end, output at its left end")''')
rep('os.path.join(fg.ROOT, "out", "tmp", "r18")', 'os.path.join(fg.ROOT, "out", "tmp", "r19")')
a = s.index('    # charger output: on the BOTTOM')
b = s.index('    R("PORT1", "P1_PORT"')
new = '''    # ---- V4: charger rail CHG_BUS from the exit link to the rail parts and to the Dc source of every cell (8.5 A, _shared.yaml)
    def chg(cid, a_, b_, what):
        return first(cid, "CHG_BUS", 8.5, a_, b_, [(ly, w_, None, "charger rail CHG_BUS %s, %s, %.2f mm (3.7 needed for 8.5 A)" % (what, ly, w_)) for w_ in (T["W_CHG"], 3.75) for ly in ("top", "bottom")])
    chg("CHG_BUS_R", dict(module="charger", net="CHG_BUS", ref="JP101"), dict(module="rail", net="CHG_BUS", ref="D107"), "from the charger's exit link onto the rail clamp")
    chg("CHG_BUS_P1", dict(module="rail", net="CHG_BUS", ref="D107"), dict(module="isoP1", net="CHG_BUS", ref="Q405"), "from the rail onto the P1 cell's Dc source")
    chg("CHG_BUS_A1", dict(module="rail", net="CHG_BUS", ref="JP103"), dict(module="isoA1", net="CHG_BUS", ref="Q307"), "from the rail onto the A1 cell's Dc source")
    chg("CHG_BUS_A2", dict(module="isoA1", net="CHG_BUS", ref="Q307"), dict(module="isoA2", net="CHG_BUS", ref="Q327"), "on from the A1 cell to the A2 cell's Dc source")
    chg("CHG_BUS_P2", dict(module="isoA2", net="CHG_BUS", ref="Q327"), dict(module="isoP2", net="CHG_BUS", ref="Q435"), "on from the A2 cell to the P2 cell's Dc source")
    # the id the checker requires as VBAT_SYS: since V4 the only VBAT_SYS copper outside the bar is the fallback path from JP104 (NOT FITTED) to the shunt's system pad
    first("VBAT_SYS", "VBAT_SYS", 8.0, dict(module="rail", net="VBAT_SYS", ref="JP104"), dict(module="bar", net="VBAT_SYS", ref="R501"),
          [(ly, w_, None, "fallback level B path (JP104 NOT FITTED) from the rail to the shunt's system pad, %s, %.2f mm (3.5 needed)" % (ly, w_)) for w_ in (4.0, 3.5) for ly in ("top", "bottom")])
    R("BATA", "BATA1_P", "top", 7.0, dict(module="conn_battery", net="BATA1_P"), dict(module="in1", net="BATA1_P", ref="F301"), why="battery A1 + from the header's back-row pin up onto its fuse")
    first("BANK_A1", "PK_A1", 7.0, dict(module="in1", net="PK_A1", ref="Q302"), dict(module="isoA1", lane="pk"),
          [("top", w_, None, "pack node of A1 from stage 1's far FET up through the cell's entry lane onto its pack-node strip, %.2f mm" % w_) for w_ in (3.0, 2.9)])
    first("BATA2", "BATA2_P", 7.0, dict(module="conn_battery2", net="BATA2_P"), dict(module="in2", net="BATA2_P", ref="F321"),
          [("top", w_, None, "battery A2 + from its header up and across onto its fuse, %.2f mm" % w_) for w_ in (T["W_BATA2"], 3.5, 3.0)])
    first("BANK_A2", "PK_A2", 7.0, dict(module="in2", net="PK_A2", ref="Q322"), dict(module="isoA2", lane="pk"),
          [("top", w_, None, "pack node of A2 from stage 2's far FET up through the cell's entry lane onto its pack-node strip, %.2f mm" % w_) for w_ in (3.0, 2.9)])
    for k_, q_ in (("isoA1", "Q305"), ("isoA2", "Q325")):
        first("BANKL_" + k_[-2:], "BAT_BANK", 7.0, dict(module=k_, net="BAT_BANK", ref=q_), bank,
              [("top", w_, None, "Dd drains of the %s cell onto the bank lane directly above them, %.2f mm" % (k_[-2:], w_)) for w_ in (6.0, 4.0, 3.0)])
    first("BAT_BANK_P1", "BAT_BANK", 12.0, dict(module="isoP1", net="BAT_BANK", ref="Q403"), bank,
          [("top", w_, None, "bank feed of the P1 cell: from its Dd drains left onto the bank lane's right end, %.2f mm" % w_) for w_ in (6.25, 6.1)])
    first("BAT_BANK_P2", "BAT_BANK", 12.0, dict(module="isoP2", net="BAT_BANK", ref="Q433"), bank,
          [("top", w_, None, "bank feed of the P2 cell: from its Dd drains right onto the bank lane's left end, %.2f mm" % w_) for w_ in (T["W_P"], 6.25, 6.1)])
    for k_, pk_, pm_, r_ in (("PK_P1", "P1_PK", "port1", "R401"), ("PK_P2", "P2_PK", "port2", "R431")):
        first(k_, pk_, 12.0, dict(module="isoP" + k_[-1], lane="pk"), dict(module=pm_, net=pk_, ref=r_),
              [(ly, w_, None, "pack node of dock %s from its cell's strip down onto the port shunt, %s, %.2f mm (6.1 needed for 12 A)" % (k_[-1], ly, w_)) for w_ in (6.25, 6.1) for ly in ("top", "bottom")])
'''
s = s[:a] + new + s[b:]
a = s.index('    ret("BANK_A1")\n')
b = s.index('    # Starlink feed return in two parts')
s = s[:a] + '''    for b_ in ("BANK_A1", "BANK_A2", "BANKL_A1", "BANKL_A2", "BAT_BANK_P1", "BAT_BANK_P2", "PK_P1", "PK_P2", "CHG_BUS_R", "CHG_BUS_P1", "CHG_BUS_A1", "CHG_BUS_A2", "CHG_BUS_P2", "VBAT_SYS"):
        ret(b_) or ret(b_, layers=("inner1",))
    p1b = P["port1"].box
''' + s[b:]
a = s.index('    ret("VBAT_SYS", width=[25.0]')
b = s.index('    if "5V_PI_B" in ids():')
s = s[:a] + s[b:]
rep('pick("AON_BAT", "VBAT_SYS", ("inner2", "bottom"), 0.15, dict(module="charger", net="VBAT_SYS"), dict(module="aon", net="VBAT_SYS"), width=lane, why="battery leg of the always-on supply from the charger\'s output corner")',
    'pick("AON_BAT", "VBAT_SYS", ("inner2", "bottom"), 0.15, dict(module="bar", net="VBAT_SYS"), dict(module="aon", net="VBAT_SYS"), width=lane, why="battery leg of the always-on supply from the shunt\'s system pad (V4: the charger is no longer on VBAT_SYS)")')
rep('pick("TS", "CHG_TS", ("inner2", "bottom"), 0.02, dict(module="ntc1", net="CHG_TS"), dict(module="ts2", net="CHG_TS"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS"]), why="pack A1 NTC line from its header to the comparator strip")',
    'pick("TS", "CHG_TS_LEAD", ("inner2", "bottom"), 0.02, dict(module="ntc1", net="CHG_TS_LEAD"), dict(module="charger", net="CHG_TS_LEAD"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS_LEAD"]), why="pack A1 NTC lead line from its header to the series position R141 at the charger")')
rep('fg.LANE_NAMES.update({("ntc1", "charger"): "TS", ("ntc1", "ts2"): "TS"})', 'fg.LANE_NAMES.update({("ntc1", "charger"): "TS"})')
open("scripts/floorplan_gen_v7.py", "w").write(s)
print("written")
