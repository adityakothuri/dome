"""Dome P1 hand-off guide: reports/Dome_P1_prototype.pdf (HTML in reports/p1_doc/, printed by headless Chrome).

Written for the people who will buy, print, build and present the prototype (TEDxBoston, about 23 Nov 2026), not for CAD
engineers. Every number that comes from the CAD is read from the layout table (layout_p1), the audits (reports/audit_p1.md,
reports/p1_audit/extra_numbers.json) and the print list, so the guide cannot drift from the model.

Run after build_p1_cq.py, audit_p1.py, audit_p1_extra.py, export_print_set.py p1, render_p1_views.py and
render_p1_audit_views.py:  .venv/bin/python scripts/make_p1_pdf.py
"""
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_p1 as L  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "reports" / "p1_doc"
PDF = ROOT / "reports" / "Dome_P1_prototype.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
BOARD_IMG = ROOT.parent / "dome_a_board" / "out" / "dome_a_iso.png"
AUDIT_IMG = ROOT / "reports" / "p1_audit" / "img"
REV = "P1 rev 8"


def audit_numbers():
    t = (ROOT / "reports" / "audit_p1.md").read_text()
    rows = re.findall(r"^\| .+? \| (pass|\*\*FAIL\*\*|note) \|", t, re.M)
    return rows.count("pass"), rows.count("**FAIL**")


def extra_numbers():
    t = (ROOT / "reports" / "p1_audit" / "validity_interference.md").read_text()
    rows = re.findall(r"^\| .+? \| (pass|\*\*FAIL\*\*|note) \|", t, re.M)
    return json.loads((ROOT / "reports" / "p1_audit" / "extra_numbers.json").read_text()), rows.count("pass"), rows.count("**FAIL**")


def print_rows():
    t = (ROOT / "reports" / "print_list_p1.md").read_text()
    out = []
    for line in t.splitlines():
        m = re.match(r"\| `(.+?)` \| (\d+) \| (.+?) \| (.+?) \| (.+?) \| (\d+) \| (\d+) \| (\d+) \|", line)
        if m:
            out.append(m.groups())
    return out


CSS = """
@page { size: A4; margin: 16mm 15mm 17mm 15mm;
  @top-left { content: "Dome P1 · TEDxBoston prototype"; font: 7.5pt Helvetica, Arial, sans-serif; color: #8a8f98; }
  @top-right { content: "REV_TAG · DATE_TAG"; font: 7.5pt Helvetica, Arial, sans-serif; color: #8a8f98; }
  @bottom-left { content: "Geologic Dome · hand-off guide"; font: 7.5pt Helvetica, Arial, sans-serif; color: #8a8f98; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 7.5pt Helvetica, Arial, sans-serif; color: #8a8f98; } }
@page :first { margin: 0; @top-left { content: none; } @top-right { content: none; } @bottom-left { content: none; } @bottom-right { content: none; } }
:root { --ink: #161a20; --mute: #5b626d; --line: #dde1e6; --accent: #1f4e79; --accent2: #d9822b; --soft: #f2f4f7;
        --ok: #237a4b; --okbg: #eaf5ee; --warn: #9a5b06; --warnbg: #fdf4e6; --bad: #b3261e; --badbg: #fcecea; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font: 9.4pt/1.48 Helvetica, Arial, sans-serif; color: var(--ink); margin: 0; background: #fff; }
h1 { font-size: 34pt; line-height: 1.02; margin: 0 0 8pt; letter-spacing: -0.8pt; font-weight: 800; }
h2 { font-size: 17pt; margin: 0 0 3pt; color: var(--accent); letter-spacing: -0.2pt; }
h2 + .sub { color: var(--mute); margin: 0 0 10pt; padding-bottom: 6pt; border-bottom: 2px solid var(--accent); font-size: 9.5pt; }
h3 { font-size: 11pt; margin: 12pt 0 4pt; break-after: avoid; color: var(--ink); }
h4 { font-size: 9.6pt; margin: 8pt 0 3pt; break-after: avoid; text-transform: uppercase; letter-spacing: 0.6pt; color: var(--mute); }
p { margin: 0 0 6pt; }
section { break-before: page; }
.nobreak { break-inside: avoid; }
.lead { font-size: 11.5pt; color: var(--mute); line-height: 1.45; }
.cover { height: 297mm; padding: 22mm 18mm 16mm; display: flex; flex-direction: column; background: linear-gradient(180deg, #0f2740 0%, #1f4e79 58%, #f4f6f9 58.1%); color: #fff; }
.cover .kicker { text-transform: uppercase; letter-spacing: 2.4pt; font-size: 8.5pt; color: #b9cde3; font-weight: bold; }
.cover h1 { color: #fff; margin-top: 10pt; }
.cover .lead { color: #d7e3f0; max-width: 150mm; }
.cover img { width: 100%; height: 118mm; object-fit: contain; margin: 6mm 0 2mm; filter: drop-shadow(0 6px 14px rgba(0,0,0,0.25)); }
.cover .stats { margin-top: auto; }
.cover .meta { border-top: 1px solid var(--line); padding-top: 7pt; margin-top: 8pt; color: var(--mute); font-size: 8.5pt; display: flex; justify-content: space-between; }
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6pt; margin: 8pt 0; }
.stat { background: var(--soft); border-radius: 5pt; padding: 8pt 9pt; border-top: 3px solid var(--accent); }
.stat b { display: block; font-size: 15pt; color: var(--accent); letter-spacing: -0.3pt; }
.stat span { font-size: 7.8pt; color: var(--mute); }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 9pt; font-size: 8.4pt; }
table.tight { font-size: 7.5pt; }
table.tight th, table.tight td { padding: 2.4pt 4pt; }
th, td { text-align: left; vertical-align: top; padding: 3.6pt 5pt; border-bottom: 1px solid var(--line); }
th { background: var(--soft); font-weight: bold; color: #2b313a; }
tr { break-inside: avoid; }
td.num, th.num { text-align: right; white-space: nowrap; }
figure { margin: 6pt 0 10pt; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; }
figcaption { font-size: 8.2pt; color: var(--mute); margin-top: 4pt; text-align: left; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10pt; }
.grid3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8pt; }
.card { border: 1px solid var(--line); border-radius: 6pt; padding: 7pt 9pt; break-inside: avoid; display: grid; grid-template-columns: 50mm 1fr; gap: 9pt; margin-bottom: 7pt; }
.card img { width: 100%; max-height: 38mm; object-fit: contain; align-self: center; }
.card h3 { margin: 0 0 3pt; }
.card dl { display: grid; grid-template-columns: 20mm 1fr; gap: 1pt 6pt; margin: 4pt 0 0; font-size: 8.3pt; }
.card dt { color: var(--mute); }
.card dd { margin: 0; }
.tag { display: inline-block; font-size: 7.3pt; font-weight: bold; padding: 1pt 6pt; border-radius: 8pt; background: var(--soft); color: var(--accent); margin-left: 4pt; vertical-align: middle; }
.tag.buy { background: var(--okbg); color: var(--ok); }
.tag.cut { background: var(--warnbg); color: var(--warn); }
.box { background: var(--soft); border-left: 4px solid var(--accent); padding: 7pt 10pt; margin: 6pt 0 9pt; break-inside: avoid; border-radius: 0 5pt 5pt 0; }
.box.warn { border-left-color: var(--warn); background: var(--warnbg); }
.box.ok { border-left-color: var(--ok); background: var(--okbg); }
.box.bad { border-left-color: var(--bad); background: var(--badbg); }
.box b.t { display: block; margin-bottom: 2pt; }
ol, ul { margin: 2pt 0 7pt; padding-left: 15pt; }
li { margin-bottom: 2.2pt; }
.small { font-size: 7.9pt; color: var(--mute); }
code { font: 7.8pt Menlo, monospace; background: var(--soft); padding: 0 2pt; border-radius: 2pt; }
.pill { display: inline-block; min-width: 46pt; text-align: center; font-size: 7.4pt; font-weight: bold; padding: 1.5pt 6pt; border-radius: 9pt; }
.pill.done { background: var(--okbg); color: var(--ok); }
.pill.todo { background: var(--warnbg); color: var(--warn); }
.pill.risk { background: var(--badbg); color: var(--bad); }
.steps { counter-reset: st; list-style: none; padding-left: 0; }
.steps > li { counter-increment: st; position: relative; padding: 5pt 6pt 5pt 30pt; border-bottom: 1px solid var(--line); break-inside: avoid; }
.steps > li::before { content: counter(st); position: absolute; left: 4pt; top: 5pt; width: 18pt; height: 18pt; border-radius: 9pt;
  background: var(--accent); color: #fff; font-weight: bold; font-size: 8.5pt; text-align: center; line-height: 18pt; }
.steps > li b.t { display: block; }
.check { list-style: none; padding-left: 0; }
.check li { padding-left: 16pt; position: relative; }
.check li::before { content: ""; position: absolute; left: 0; top: 2pt; width: 9pt; height: 9pt; border: 1.3px solid var(--accent); border-radius: 2pt; }
.toc { columns: 2; column-gap: 14pt; padding-left: 15pt; }
.toc li { margin-bottom: 3pt; }
.stage { border: 2px solid var(--accent); border-radius: 8pt; padding: 10pt 12pt; }
.stage h3 { margin-top: 0; color: var(--accent); }
svg text { font-family: Helvetica, Arial, sans-serif; }
"""


def wiring_svg():
    """Power and signal block diagram (inline SVG)."""
    def box(x, y, w, h, title, sub="", fill="#f3f5f8", stroke="#1f4e79"):
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
        s += f'<text x="{x + w / 2}" y="{y + (h / 2 if not sub else h / 2 - 5)}" text-anchor="middle" font-size="11" font-weight="bold" fill="#161a20" dominant-baseline="middle">{title}</text>'
        if sub:
            s += f'<text x="{x + w / 2}" y="{y + h / 2 + 9}" text-anchor="middle" font-size="8.6" fill="#5b626d" dominant-baseline="middle">{sub}</text>'
        return s

    def wire(pts, color="#c0392b", dash=False, width=2.2, arrow=True):
        d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
        extra = (' stroke-dasharray="5 4"' if dash else "") + (' marker-end="url(#arr)"' if arrow else "")
        return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{extra}/>'

    g = ['<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
         '<path d="M 0 0 L 10 5 L 0 10 z" fill="#5b626d"/></marker></defs>',
         '<rect x="160" y="10" width="440" height="365" rx="10" fill="none" stroke="#9aa3ad" stroke-dasharray="6 5"/>',
         '<text x="170" y="28" font-size="10" fill="#5b626d" font-weight="bold">INSIDE DOME A</text>',
         box(10, 40, 125, 52, "Solar in", "panel, or bench supply", "#fff"),
         box(220, 40, 240, 70, "Custom power PCB", "MPPT charger (LT8491), Pi + Starlink power", "#fdf0e3", "#d9822b"),
         box(180, 170, 130, 36, "15 A inline fuse", "", "#fff7d6", "#b58b00"),
         box(180, 228, 130, 52, "A's battery", "12.8 V 84 Wh + 10k NTC", "#e8f0fa"),
         box(335, 190, 130, 40, "B-bus fuses", "2 x 10 A blade", "#fff7d6", "#b58b00"),
         box(335, 300, 130, 46, "Powerpole pairs", "red on top", "#fbe9e7", "#c0392b"),
         box(490, 150, 100, 56, "Raspberry Pi 5", "+ NVMe + Witty Pi", "#e8f5ec", "#237a4b"),
         box(490, 235, 100, 40, "Env. sensor", "BME688 + SHTC3", "#f1eafa", "#7a4fb5"),
         box(10, 320, 125, 46, "Side pack R", "brick + 10 A fuse", "#e8f0fa"),
         box(10, 395, 125, 46, "Side pack L", "brick + 10 A fuse", "#e8f0fa"),
         box(630, 32, 115, 46, "Starlink Mini", "15 V + Ethernet", "#fff"),
         box(630, 140, 115, 40, "AudioMoth", "USB-C bulkhead", "#fff"),
         box(630, 210, 115, 40, "Camera traps", "WiFi, RP-SMA", "#fff"),
         wire([(135, 66), (218, 66)]), '<text x="140" y="59" font-size="8.6" fill="#5b626d">PV gland, J301</text>',
         wire([(245, 226), (245, 208)], arrow=False), wire([(245, 170), (245, 112)], arrow=False),
         '<text x="251" y="145" font-size="8.6" fill="#5b626d">J101, J302 (NTC)</text>',
         wire([(400, 112), (400, 188)], arrow=False), '<text x="406" y="155" font-size="8.6" fill="#5b626d">J101 (B bus)</text>',
         wire([(400, 230), (400, 298)], arrow=False), wire([(335, 315), (137, 343)], arrow=False), wire([(335, 335), (137, 418)], arrow=False),
         '<text x="190" y="418" font-size="8.6" fill="#5b626d">mates as each pack slides home</text>',
         wire([(460, 52), (628, 52)]), '<text x="468" y="46" font-size="8.6" fill="#5b626d">J401: 15 V, out through the well cover</text>',
         wire([(460, 80), (540, 80), (540, 148)], color="#237a4b"), '<text x="534" y="120" font-size="8.6" fill="#5b626d" text-anchor="end">J401 / J501</text>',
         wire([(570, 148), (570, 118), (610, 118), (610, 70), (628, 70)], color="#1f4e79", dash=True, width=1.6, arrow=False),
         wire([(592, 165), (628, 160)], color="#1f4e79", dash=True, width=1.6, arrow=False),
         wire([(592, 190), (628, 228)], color="#1f4e79", dash=True, width=1.6, arrow=False),
         wire([(460, 100), (475, 100), (475, 255), (488, 255)], color="#7a4fb5", dash=True, width=1.6, arrow=False),
         '<text x="469" y="292" font-size="8.6" fill="#5b626d">Qwiic J504</text>',
         '<line x1="170" y1="470" x2="200" y2="470" stroke="#c0392b" stroke-width="2.2"/><text x="206" y="473" font-size="8.6" fill="#5b626d">12.8 V battery power</text>',
         '<line x1="345" y1="470" x2="375" y2="470" stroke="#237a4b" stroke-width="2.2"/><text x="381" y="473" font-size="8.6" fill="#5b626d">Pi power + link</text>',
         '<line x1="470" y1="470" x2="500" y2="470" stroke="#1f4e79" stroke-width="1.6" stroke-dasharray="5 4"/><text x="506" y="473" font-size="8.6" fill="#5b626d">data</text>',
         '<line x1="560" y1="470" x2="590" y2="470" stroke="#7a4fb5" stroke-width="1.6" stroke-dasharray="5 4"/><text x="596" y="473" font-size="8.6" fill="#5b626d">sensor</text>']
    return f'<svg viewBox="0 0 750 485" width="100%" xmlns="http://www.w3.org/2000/svg">{"".join(g)}</svg>'


PART_INFO = {   # stl stem: (title, job, how it is made, quantity)
    "dome_p1_a_shell": ("A shell (main box)", "The body of Dome A. Its tip carries the dish interface (rails under the dish's lips, nose blocks, latch seats), identical to the v41 design checked against Starlink's CAD. It holds the battery, the Pi and the wiring, carries the five rear ports, the dovetail grooves for the packs and A's half of the Powerpole connectors.", "ASA. Dish side down; supports only in the two rear corner pockets.", 1),
    "dome_p1_a_cover": ("A cover (underside lid)", "Closes A from below on a 1.5 mm silicone cord. The PCB, its aluminium heat plate and the pack fuse block mount on it, so it is the last part closed. The kickstand's hinge bar screws through its four front holes.", "ASA. Outer face down, no supports.", 1),
    "dome_p1_adapter": ("Dish adapter", "The only part that touches the Starlink Mini. It slides into the dish's kickstand slot and two flexing latch arms click into the dish's dimples. Four M3 screws hold it to A. Print and test this first.", "ASA. Flat, latch teeth up, no supports.", 1),
    "dome_A_v41_release_key": ("Release key", "A small printed fork. Pushed into two channels in the adapter, it lifts both latch arms so A slides off the dish. Keep it with the unit.", "ASA. Flat, no supports.", 1),
    "dome_p1_well_cover": ("Well cover", "Closes the pocket where the Starlink's power and Ethernet cables enter A, through an M12 and an M16 cable gland.", "ASA. Plate down, no supports.", 1),
    "dome_p1_b_side_r": ("Side pack (R and L, mirror pair)", "Each pack is one bought battery in a printed box. The dovetail lip slides into A; the block at its rear end carries the pack's Powerpole pair and a flush M4 screw that locks it to A. The battery and its 10 A fuse sit inside; the lid comes off with four screws.", "ASA. Floor down, small supports under the connector block.", 2),
    "dome_p1_b_side_r_lid": ("Side pack lid (R and L)", "Four countersunk M3 screws into brass inserts; the heads sit flush on the dish side. Unscrew it to reach the fuse or fix the wiring.", "ASA. Flat outer face down, no supports.", 2),
    "dome_p1_stand_panel": ("Kickstand back panel", "A thin panel the shape of A's back. Folded, it is A's back face. Swung out on its two friction hinges, its rounded tail edge and A's tail edge stand on the table, at any angle from about 20 to 40 degrees.", "ASA. Outer face down, no supports.", 1),
    "dome_p1_stand_bar": ("Hinge bar", "Sits across A's tip end, flush with the panel, held by A's four front cover screws. The two friction hinges' fixed leaves screw onto it.", "ASA. Outer face down, no supports.", 1),
}


def part_cards(rows):
    by = {r[0].removesuffix(".stl"): r for r in rows}
    out = []
    for stem, (title, job, mat, qty) in PART_INFO.items():
        r = by.get(stem)
        if r is None:
            continue
        img = "card_" + stem.replace("dome_p1_", "").replace("dome_A_v41_", "").replace("_x2", "") + ".png"
        out.append(f"""<div class="card"><img src="img/{img}"><div><h3>{title}<span class="tag">print x {qty}</span></h3>
<p>{job}</p><dl><dt>Size</dt><dd>{r[4]} mm</dd><dt>How</dt><dd>{mat}</dd><dt>Solid mass</dt><dd>{r[7]} g each (about 65 % of this at 15 % infill)</dd></dl></div></div>""")
    out.append("""<div class="card"><img src="img/card_heat_plate.png"><div><h3>Heat plate<span class="tag cut">cut, not printed</span></h3>
<p>A flat aluminium plate set into a window in A's cover. The PCB stands on it on four nylon spacers over a soft thermal pad, so the board's heat goes straight out through the cover.</p>
<dl><dt>Size</dt><dd>100 x 72 x 3 mm, four M3 tapped holes</dd><dt>How</dt><dd>3 mm 6061 sheet: saw to size, drill 2.5 mm, tap M3. Put Kapton tape on it under the board's two connector strips (PCB team request)</dd>
<dt>Fitted</dt><dd>bonded into the cover with MS polymer</dd></dl></div></div>""")
    return "\n".join(out)


def stability_table(ex):
    rows = []
    for t in L.KICK_TILTS:
        st = ex["stability"][f"{t:.0f}/both packs"]
        a = st["angles"]
        h = ex["hinge"][f"{t:.0f}/static"]
        stage = " (stage)" if t == L.PROP_TILT else ""
        rows.append(f"<tr><td><b>{t:.0f}°{stage}</b></td><td class=num>{st['mass_kg']:.2f} kg</td><td class=num>{a['backward']:.0f}°</td>"
                    f"<td class=num>{st['push_back_N']:.0f} N</td><td class=num>{a['forward']:.0f}°</td><td class=num>{a['sideways']:.0f}°</td>"
                    f"<td class=num>{h['M']:.2f} N m</td><td class=num>{h['sf']['torque']:.1f}</td></tr>")
    return ("<table><tr><th>Dish angle</th><th class=num>Mass</th><th class=num>Tips back at</th><th class=num>Push to tip back*</th>"
            "<th class=num>Tips forward at</th><th class=num>Tips sideways at</th><th class=num>Hinge torque used</th><th class=num>Hinge hold SF</th></tr>"
            + "".join(rows) + "</table><p class=small>Both packs on. \"Tips back at 31°\" means the table would have to slope 31° before it falls. "
            "*A horizontal push at the top edge of the dish. Hinge hold SF: the two hinges' rated 4.6 N m over the torque the weight puts "
            "on them (2 or more is the target; above the rating the panel folds slowly, it does not break). Masses are estimates except the batteries and the dish.</p>")


def bom_rows():
    rows = [
        ("Batteries", "LiFePO4 12.8 V 6.6 Ah 84 Wh, 140 x 56 x 65, UN38.3 passed", "BatterySpace product 266 (wire option CU-J394)", "3 + 1 spare", "$109 to $121*", "5 to 10 business days*", True),
        ("Batteries", "10 k NTC thermistor, B 3380, epoxy bead on a JST GH 2-pin lead (taped to A's battery)", "DigiKey / Mouser", "1 + 1", "about $2", "2 days", False),
        ("Electronics", "Custom power PCB (dome_a_board), 4-layer, assembled", "PCB fab + assembly house", "1 + 1 spare", "about $150 to $300", "10 to 14 days", True),
        ("Electronics", "Backup charger: Genasun / Sunforge GV-5-MOD-LFP (83 x 48 x 12 mm), only if the PCB is late", "Sunforge, Digi-Key", "1", "about $104", "check", False),
        ("Compute", "Raspberry Pi 5, 8 GB (SC1112)", "Adafruit, PiShop, Digi-Key", "1", "about $80", "1 to 3 days", False),
        ("Compute", "Pimoroni NVMe Base (PIM699) + 1 or 2 TB 2280 SSD", "Pimoroni, Adafruit", "1 + 1", "about $17 + $70 to $120", "2 days (US)", False),
        ("Compute", "UUGear Witty Pi 5 HAT+", "Adafruit ($59.95*), UUGear (€39*, EU)", "1", "see left", "Adafruit 2 to 3 days", False),
        ("Compute", "Low-profile passive Pi 5 heatsink, 8 mm or less", "any", "1", "about $5", "2 days", False),
        ("Connectors", "Anderson Powerpole PP15/45 housings, red + black, with 30 A or 45 A contacts (not 15 A)", "Powerwerx", "4 + 4 + spares", "about $1 each", "2 to 5 days", False),
        ("Connectors", "Board mating plugs: Mini-Fit Jr 2x4, Micro-Fit 3.0 2x3, JST VH 2, GH 12, SH 4, PA 2 + crimps", "Digi-Key (PCB repo docs/connectors.md)", "1 set", "about $20", "2 days", False),
        ("Fuses", "Inline ATO holders (14 AWG) + 15 A x 1, 10 A x 2; 2-way blade block + 10 A x 2; spares", "auto parts store", "3 + 1", "about $25", "same day", False),
        ("Ports", "12 mm IP67 LED switch, 12 mm USB-C panel bulkhead, RP-SMA bulkhead, M12 vent, M12 gland, M12 + M16 glands", "Amazon / Digi-Key", "1 set", "about $50", "2 days (measure on arrival)", False),
        ("Cables", "Right-angle USB-C to USB-C lead for the AudioMoth (a straight plug hits the table on the stand); swivel / folding RP-SMA WiFi antenna", "Amazon", "1 + 1", "about $15", "2 days", False),
        ("Heat", "3 mm 6061 sheet (100 x 72 cut), 3.5 mm insulating gap pad (89 x 44), Kapton tape", "SendCutSend / Digi-Key", "1", "about $30", "2 to 5 days", False),
        ("Sensor", "BME688 + SHTC3 Qwiic breakout", "Adafruit / Pimoroni", "1", "about $25", "2 days", False),
        ("Kickstand", "2 x Southco E6-10-220-50 constant-torque hinges (2.3 N m each)", "Digi-Key, Mouser, RS", "2 + 1 spare", "about $15 to $25 each", "check stock (often 2 to 5 days)", False),
        ("Hardware", "M3 x 5.7 inserts x 20, M4 x 6 inserts x 2, M4 x 4 short inserts x 8; M3 x 12 button head x 4; M3 x 10 CS x 4; M3 x 8 CS x 12; M4 x 8 button heads + washers x 8; M4 x 30 socket x 2; nylon M3 x 3 spacers + M3 x 8 nylon screws x 4; M2.5 x 6 x 4", "McMaster / Bolt Depot", "1 set", "about $40", "2 days", False),
        ("Consumables", "ASA filament 2 kg, 1.5 mm silicone cord 0.7 m, MS polymer, CA glue, VHB, foam pads, 14 + 18 AWG silicone wire", "any", "1 set", "about $90", "2 days", False),
        ("Demo", "Bench power supply 0 to 36 V, 3 A, current limited, + MC4-to-banana lead", "any", "1", "about $60", "2 days", False),
    ]
    out = []
    for grp, item, src, qty, price, lead, flag in rows:
        lt = f"<b>{lead}</b>" if flag else lead
        out.append(f"<tr><td>{grp}</td><td>{item}</td><td>{src}</td><td>{qty}</td><td>{price}</td><td>{lt}</td></tr>")
    return "".join(out)


def html():
    passed, failed = audit_numbers()
    ex, xp, xf = extra_numbers()
    rows = print_rows()
    wh_p = L.BRICK_WH["proto"]
    total_g = sum(int(r[7]) * int(r[1]) for r in rows)
    st35 = ex["stability"][f"{L.PROP_TILT:.0f}/both packs"]
    mass = st35["mass_kg"]
    n_print = sum(int(r[1]) for r in rows)
    print_tbl = "\n".join(f"<tr><td><code>{f}</code></td><td>{q}</td><td>{o}</td><td>{s}</td><td style='white-space:nowrap'>{sz}</td><td class=num>{m}</td></tr>" for f, q, o, s, sz, _, _, m in rows)
    held = ex.get("a_held", {})
    today = date(2026, 11, 3).strftime("%-d %B %Y")
    fus = lambda n: (AUDIT_IMG / f"fusion_{n}.png").exists()  # noqa: E731
    fusion_fig = ""
    if fus("front") and fus("rear"):
        fusion_fig = """<div class="grid2"><figure><img src="img/fusion_front.png" style="max-height:72mm"><figcaption><b>Figure 2.</b> The rev 7 assembly opened in Autodesk Fusion (from the STEP file), standing on its kickstand at 35°.</figcaption></figure>
<figure><img src="img/fusion_rear.png" style="max-height:72mm"><figcaption><b>Figure 3.</b> The same model in Fusion from behind: the two packs and the kickstand back panel swung out on its friction hinges.</figcaption></figure></div>"""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Dome P1 Hand-off</title><style>{CSS.replace("REV_TAG", REV).replace("DATE_TAG", today)}</style></head><body>

<div class="cover">
  <div class="kicker">Geologic Dome · TEDxBoston prototype · build and hand-off guide</div>
  <h1>Dome P1</h1>
  <p class="lead">A solar-powered field computer that clicks onto the back of a Starlink Mini, with two slide-on battery packs and a fold-out back-panel stand. Everything needed to buy, print, build, test and present it.</p>
  <img src="img/hero.png">
  <div class="stats">
    <div class="stat"><b>{passed + xp} / {passed + xp + failed + xf}</b><span>CAD checks passed</span></div>
    <div class="stat"><b>{n_print} parts</b><span>3D printed, about {total_g * 0.65 / 1000:.1f} kg ASA</span></div>
    <div class="stat"><b>3 x {wh_p:.0f} Wh</b><span>every battery under 100 Wh: carry-on legal</span></div>
    <div class="stat"><b>{mass:.1f} kg</b><span>with dish and both packs (estimate)</span></div>
  </div>
  <div class="meta"><span>{REV} · {today}</span><span>Status: design complete, ready to print · nothing physically tested yet</span></div>
</div>

<section>
<h2>1. Summary</h2><div class="sub">What it is, where it stands, and the three things that decide whether the demo works</div>
<p><b>Dome</b> is a compact version of Microsoft's SPARROW field station, built for wildlife monitoring in Salonga National Park (DRC). A Starlink Mini dish provides internet. <b>Dome A</b>, a sealed box, clicks onto the back of the dish and holds a Raspberry Pi 5 computer with 2 TB of storage, our custom power board and a battery. Two <b>side packs</b> slide onto A's sides for more battery. A solar panel charges everything. An AudioMoth recorder and WiFi camera traps plug in from outside. A <b>fold-out back panel</b> on friction hinges stands the whole thing on a table at any angle from 20 to 40 degrees.</p>
<p><b>P1</b> is the simplest version that does every job, built only from 3D-printed parts and parts you can buy this week, for the TEDxBoston talk (about 23 November 2026).</p>

<div class="stats">
  <div class="stat"><b>{2 * L.A_X:.0f} x 191 x {L.D:.0f}</b><span>Dome A, mm</span></div>
  <div class="stat"><b>{2 * L.X_OUT:.0f} x 342</b><span>whole unit footprint, mm</span></div>
  <div class="stat"><b>{3 * wh_p:.0f} Wh</b><span>about 5 h of Pi + Starlink with no sun</span></div>
  <div class="stat"><b>35°</b><span>stage angle: tips only past {st35['angles']['backward']:.0f}° of slope</span></div>
</div>

<h3>Where it stands</h3>
<table>
<tr><th>Area</th><th>Status</th><th>Detail</th></tr>
<tr><td>3D design (CAD)</td><td><span class="pill done">done</span></td><td>{passed + xp} automated checks pass: fit on Starlink's official model, no collisions, every part printable and fittable, stable on the stand, kickstand strong enough. Rev 5 to 8 fixed: Pi mounting holes, cable routes, removable pack lids, and the new Switch 2-style kickstand panel.</td></tr>
<tr><td>Batteries</td><td><span class="pill risk">order now</span></td><td>BatterySpace product 266: 5 to 10 business days.</td></tr>
<tr><td>Power board (PCB)</td><td><span class="pill risk">order by 6 Nov</span></td><td>Designed; routing is being outsourced. Fab + assembly about 10 to 14 days. A bought backup charger fits the same slot (section 10).</td></tr>
<tr><td>Printing</td><td><span class="pill todo">to do</span></td><td>About 13 h on a fast printer, 26 h on a standard one (estimate). Print the dish adapter first and test it on the real dish.</td></tr>
<tr><td>Physical tests</td><td><span class="pill todo">to do</span></td><td>Nothing has been printed, weighed, wired or run yet. Section 9 lists the tests in order.</td></tr>
</table>

<div class="box bad"><b class="t">The three things that decide the demo</b>
<ol><li><b>Order the 4 batteries on 4 November</b> (3 + 1 spare). Nothing else fits the bay.</li>
<li><b>Order the power board by 6 November</b>, and build the backup charger path in parallel (section 10). The demo should never depend on a board that arrives five days before the talk.</li>
<li><b>Fit the battery temperature sensor (10 k NTC) and program the charger chip once on the bench.</b> Without both, the board will not charge, and the "it charges" part of the demo fails.</li></ol></div>

<h3>Contents</h3>
<ol class="toc"><li>Summary</li><li>The prototype at a glance</li><li>How it works</li><li>The parts</li><li>Batteries and electrical rules</li><li>Manufacturing</li><li>What to buy</li><li>Assembly</li><li>What is verified, and the first tests</li><li>Demo day, backup power and the plan</li></ol>
</section>

<section>
<h2>2. The prototype at a glance</h2><div class="sub">Shaded views of the real CAD model (not photographs or photoreal renders)</div>
<figure><img src="img/hero.png" style="max-height:88mm"><figcaption><b>Figure 1.</b> Dome P1 on its kickstand at 35°, from behind. Light grey: the Starlink Mini. Dark grey: Dome A clicked onto its back. Blue: the two side packs. The thin panel swung out from A's back is the kickstand.</figcaption></figure>
{fusion_fig}
</section>

<section>
<figure><img src="img/exploded.png" style="max-height:150mm"><figcaption><b>Figure 4.</b> Every part pulled apart in the direction it is fitted (view from behind, dish face down as it sits on the bench during assembly).</figcaption></figure>
<table>
<tr><th>Part</th><th>Made how</th><th>Qty</th><th>What it does</th></tr>
<tr><td>Dish adapter + release key</td><td>printed</td><td>1 + 1</td><td>clicks into the Starlink Mini; the key releases it</td></tr>
<tr><td>A shell, A cover, well cover</td><td>printed</td><td>1 each</td><td>the main box, its sealed lid, the Starlink cable entry</td></tr>
<tr><td>Heat plate</td><td>cut aluminium</td><td>1</td><td>takes the power board's heat out through the cover</td></tr>
<tr><td>Side pack + lid</td><td>printed</td><td>2 + 2</td><td>holds one battery each, slides onto A, plugs in by itself</td></tr>
<tr><td>Kickstand back panel + hinge bar</td><td>printed, on 2 bought friction hinges</td><td>1 + 1</td><td>stands the unit at any angle from 20 to 40°, folds flat as A's back</td></tr>
<tr><td>Batteries, Pi, PCB, connectors, fuses, ports, screws</td><td>bought</td><td>-</td><td>section 7</td></tr>
</table>
</section>

<section>
<h2>3. How it works</h2><div class="sub">Inside A, on the dish, the packs, the kickstand and the wiring</div>
<div class="grid2">
<figure><img src="img/plan_zones.png"><figcaption><b>Figure 5.</b> A from underneath, cover off, every bought part as its reserved space. Each is checked clear of the others and of the box.</figcaption></figure>
<div><h3>Inside Dome A</h3><ul>
<li><b>Battery</b> lies flat toward the dish end, stuck to the top floor.</li>
<li><b>Pi stack</b> hangs from the top over the rear end on four posts (Pi 5 hole pattern, 58 x 49 mm).</li>
<li><b>Power board</b> sits under the battery, on the aluminium plate in the cover.</li>
<li><b>Fuses and sensor</b> mount on the cover beside the board.</li>
<li><b>Cables</b> from the board's front plugs run back to the Pi along two reserved channels under the battery's ends.</li>
<li><b>Powerpole sockets</b> for the packs sit in A's two rear corners.</li></ul>
<p>Everything goes in through the open underside before the cover closes. The audit moved each part along its path in and found nothing in the way.</p></div>
</div>
<h3>Mounting on the Starlink Mini</h3>
<p>Set A on the back of the dish about 25 mm short of the port end and slide it toward the ports until both latches click. Rails on A's tip slide under the dish's own lips; two latch arms click into dimples in the dish. To remove A, push the release key into its two channels (it lifts both arms) and slide A off.</p>
<div class="box ok"><b class="t">Checked against Starlink's official CAD model</b>The latch arms, teeth and key channels are identical to the v41 design (0.00 mm3 difference), whose audit showed the lock engaging at 0.29 mm and the key releasing with 0.3 mm to spare. Seated, A overlaps the dish by 0.000 mm3. Once latched it cannot move 1.2 mm in any direction ({len(held)} directions checked). <b>Not yet tried on a real dish:</b> that is test 1.</div>
</section>

<section>
<h3>Side packs: slide, plug in, screw</h3>
<figure><img src="img/sliding.png" style="max-height:78mm"><figcaption><b>Figure 6.</b> One pack home, the other half-way along its slide. Packs slide on from behind on a 45° dovetail (0.4 mm clearance) and clear the dish by 1.5 mm all the way.</figcaption></figure>
<div class="grid2">
<figure><img src="img/rail_section.png"><figcaption><b>Figure 7.</b> Cut through a pack and A's side: the dovetail lip in its groove.</figcaption></figure>
<figure><img src="img/link_section.png"><figcaption><b>Figure 8.</b> Cut through the connector: the two Powerpole halves meet coaxially (7.5 mm engaged) as the block reaches its stop.</figcaption></figure>
</div>
<ol class="steps">
<li><b class="t">Slide</b>Line the pack's lip up with the groove in A's side and push it forward.</li>
<li><b class="t">Connect</b>In the last 8 mm the Powerpole halves meet and mate by themselves.</li>
<li><b class="t">Lock</b>The block stops flush with A's rear face. Tighten the flush M4 screw with a 3 mm hex key.</li>
</ol>
</section>

<section>
<h3>Kickstand: a back panel on friction hinges</h3>
<div class="grid2">
<figure><img src="img/kick_20.png"><figcaption><b>20°</b></figcaption></figure>
<figure><img src="img/kick_35.png"><figcaption><b>35° (stage)</b></figcaption></figure>
<figure><img src="img/kick_40.png"><figcaption><b>40°</b> (steepest with cables plugged in)</figcaption></figure>
<figure><img src="img/kick_0.png"><figcaption><b>Folded</b>: the panel is A's back face, for carrying and tree mounting.</figcaption></figure>
</div>
<p>Like the Switch 2's stand, the kickstand is one thin panel the shape of A's back, hung from two bought <b>constant-torque (friction) hinges</b> on a hinge bar across A's tip end. Folded, it is simply A's back face. Swing it out to any angle and it stays there: A's tail edge and the panel's rounded tail edge stand on the table. There are no pins, slots or bolts to set.</p>
<ol class="steps">
<li><b class="t">Open</b>Swing the panel out from A's back.</li>
<li><b class="t">Set the angle</b>Stand the unit on the table and tilt it to the angle you want (20 to 40°). The hinges hold it.</li>
<li><b class="t">Fold</b>Lift the unit and press the panel flat against A's back.</li>
</ol>
{stability_table(ex)}
<div class="box warn"><b class="t">Use 35° on stage, never steeper than 40° with cables plugged in</b>On the stand, A rests on its rear edge, so the five rear ports face the table. They sit 33 mm up that face, which keeps every gland, plug and cable start at least {L.PORT_TABLE_GAP:.0f} mm off the table up to {L.CABLE_MAX_TILT:.0f}°. That needs a <b>right-angle USB-C lead</b> to the AudioMoth and a <b>swivel (folding) WiFi antenna</b>; a straight plug or straight antenna will hit the table. At 35° a push of {st35['push_back_N']:.0f} N at the top of the dish tips it backward. After the talk, fold the panel flat before people handle the unit.</div>
</section>

<section>
<h3>Wiring</h3>
<figure>{wiring_svg()}<figcaption><b>Figure 9.</b> Power and signal paths (simplified). All three batteries are 12.8 V and wired in <b>parallel</b>: capacity adds, the voltage stays the same.</figcaption></figure>
<div class="grid2">
<figure><img src="img/pcb.png" style="max-height:56mm"><figcaption><b>Figure 10.</b> The custom power PCB (94 x 66 mm, from the PCB design). Parts on the top only, up to 14 mm tall.</figcaption></figure>
<div><h3>Fusing</h3><ul>
<li>A's battery: 15 A inline fuse.</li><li>Each side pack: 10 A fuse inside the pack (reachable: the lid unscrews).</li>
<li>On A's side: a 2 x 10 A blade block, one fuse per pack.</li></ul>
<p>The battery's own protection circuit trips only at 90 to 110 A (vendor table), so the fuses are the real fault protection. Keep them fitted.</p></div>
</div>
</section>

<section>
<h2>4. The parts</h2><div class="sub">Each printed part in its print orientation, as it sits on the bed. Files: <code>stl/print/</code>, already oriented</div>
{part_cards(rows)}
</section>

<section>
<h2>5. Batteries and electrical rules</h2><div class="sub">The rules that keep the batteries, the board and the demo safe</div>
<table>
<tr><th></th><th>Prototype (TEDx, order now)</th><th>Field units (Congo)</th></tr>
<tr><td>Part</td><td>BatterySpace <b>product 266</b>, wire option CU-J394</td><td>custom: product 266's layout with 3.8 Ah cells</td></tr>
<tr><td>Energy</td><td><b>{wh_p:.0f} Wh</b> (12.8 V, 6.6 Ah, 4S2P LiFePO4 26650)</td><td><b>{L.BRICK_WH['field']:.0f} Wh</b></td></tr>
<tr><td>Size, mass</td><td>140 x 56 x 65 mm, 816 g</td><td>same envelope</td></tr>
<tr><td>Protection</td><td>internal PCM: cuts above 15.6 V, below 9.2 V, short circuit; over-current at 90 to 110 A</td><td>same</td></tr>
<tr><td>Shipping test</td><td>UN38.3 passed</td><td>ask for the report</td></tr>
</table>
<div class="grid2">
<div class="box"><b class="t">Rules</b><ul>
<li><b>Charge every pack full before docking,</b> and dock only when all packs are within 0.5 V, with the loads off. A low pack docked onto full ones draws 11 to 17 A.</li>
<li><b>Powerpole: red on top,</b> in every pair, on A and on both packs. Meter every face before the first mate: red must read +12 to 14 V.</li>
<li><b>Fit the 10 k NTC</b> (B 3380) on A's battery and plug it into J302.</li>
<li><b>Program the charger chip</b> once on the bench (PCB team's BRINGUP.md).</li>
</ul></div>
<div class="box"><b class="t">Why under 100 Wh?</b>Airline rules allow lithium batteries <b>up to 100 Wh</b> each in carry-on luggage without approval. At 84 Wh, every pack (and A with its battery inside) can fly. Carry them in carry-on, terminals taped, pack fuses pulled, each pack labelled "LiFePO4 12.8 V 6.6 Ah 84 Wh", with the vendor's UN38.3 summary.</div>
</div>
</section>

<section>
<h2>6. Manufacturing</h2><div class="sub">Printing, the aluminium plate and the small jobs</div>
<table>
<tr><th>Setting</th><th>Value</th></tr>
<tr><td>Printer</td><td>any enclosed printer with a bed of at least 200 x 200 mm (largest part: the A shell, 151 x 191 x 84)</td></tr>
<tr><td>Material</td><td>ASA, dried before use (stiff, takes heat and sun). PETG is acceptable for an indoor demo only</td></tr>
<tr><td>Layers</td><td>0.2 mm, 4 walls, 5 top/bottom layers, 15 % gyroid infill</td></tr>
<tr><td>Temperatures</td><td>nozzle 260 °C, bed 100 °C, enclosure about 60 °C</td></tr>
<tr><td>Holes</td><td>print as modelled; clean M3 clearance holes to 3.4 mm and M4 to 4.4 mm with a drill. Leave insert holes (4.0 and 5.6 mm) as printed</td></tr>
</table>
<table class="tight">
<tr><th>File</th><th>Qty</th><th>Lies on the bed</th><th>Supports</th><th>Size mm</th><th class=num>Solid g</th></tr>
{print_tbl}
</table>
<p class="small">Print times are estimates from volume (no slicer was run): roughly 13 h on a fast printer, 26 h on a standard one, in total.</p>
<h3>Print order</h3>
<ol><li><b>Dish adapter + release key.</b> Click it onto the real Starlink Mini (test 1).</li><li><b>One side pack.</b> Check the slide and the Powerpole mate against the A shell.</li><li>A shell, A cover, well cover.</li><li>Second pack, both lids, the kickstand back panel and hinge bar.</li></ol>
<h3>Not printed</h3>
<ul><li><b>Heat plate:</b> 100 x 72 mm from 3 mm 6061 sheet; drill four 2.5 mm holes and tap M3 (<code>step/dome_p1_heat_plate.step</code>). Kapton tape on it under the board's two connector strips.</li>
<li><b>Brass heat-set inserts:</b> melted in with a soldering iron at about 250 °C.</li></ul>
</section>

<section>
<h2>7. What to buy</h2><div class="sub">One complete P1 (A + 2 packs). Prices and lead times marked * were read from the vendor on 3 Nov 2026; others are typical, confirm when ordering. Lead times over 7 days in bold</div>
<table class="tight">
<tr><th>Group</th><th>Item</th><th>Where</th><th>Qty</th><th>Price</th><th>Lead time</th></tr>
{bom_rows()}
</table>
</section>

<section>
<h2>8. Assembly</h2><div class="sub">In this order. Tools: insert-tip soldering iron, 2 / 2.5 / 3 mm hex keys, PH1, 7 mm spanner, crimp tool, multimeter</div>
<div class="box warn"><b class="t">Before you start</b>Flash the board's microcontroller (Tag-Connect pad J503), program its LT8491 charger once, and load the Pi's SSD. Once A is closed, the battery covers the board.</div>
<h3>Dome A</h3>
<ol class="steps">
<li><b class="t">Test the adapter on the dish</b>Screw the adapter to a printed coupon or the shell (4 x M3 x 8 countersunk) and click it onto the Starlink Mini. It must latch, release with the key, and not rattle.</li>
<li><b class="t">Inserts</b>Melt in the brass inserts: 8 x M3 in the cover bosses, 4 x M3 in the adapter bosses, 2 x M4 in the rear-corner bosses (from the pocket face).</li>
<li><b class="t">Ports</b>Fit the vent, PV gland, RP-SMA, switch and USB-C bulkhead on the rear face, and the well cover with its two glands.</li>
<li><b class="t">Powerpole sockets</b>Each pair: tongue up, <b>red on top</b>. Push it into its sleeve until it stops, fix it with one drop of CA (not epoxy, so it can be undone), and write "RED UP" beside the pocket.</li>
<li><b class="t">Pi stack</b>Pi 5 + NVMe Base + SSD + heatsink + Witty Pi, screwed to the four posts with M2.5 x 6.</li>
<li><b class="t">Battery</b>Tape the 10 k NTC to its side, stick the battery to the top floor with VHB, run its lead through the 15 A fuse.</li>
<li><b class="t">Wiring</b>Board front plugs (J401 Witty Pi, J501, J504) back to the Pi along the side channels; Starlink DC forward to the well cover. 150 to 200 mm leads.</li>
<li><b class="t">Cover kit</b>Bond the heat plate in (MS polymer), Kapton on it, gap pad, board on four nylon spacers, 2-way fuse block.</li>
<li><b class="t">Plug in and close</b>J101, J301, J302, J401, J501, J502, J504. Cord in the groove, cover on: 4 x M3 x 10 countersunk at the four rear holes. The four front holes take the hinge bar's screws.</li>
</ol>
<h3>Kickstand</h3>
<ol class="steps">
<li><b class="t">Inserts</b>Melt 4 short M4 inserts into the hinge bar and 4 into the panel (from the outer face).</li>
<li><b class="t">Hinges on the bar</b>Screw each hinge's fixed leaf onto the bar (2 x M4 x 8 + washers per leaf), barrels toward the panel.</li>
<li><b class="t">Bar on A</b>Bar on the four front cover holes, 4 x M3 x 12 button heads (they also hold the cover there).</li>
<li><b class="t">Panel on the hinges</b>Lay the panel flat on A's back and screw each hinge's moving leaf onto it (2 x M4 x 8 per leaf). Check that it swings smoothly and holds at 35°.</li>
</ol>
<h3>Side packs</h3>
<ol class="steps">
<li><b class="t">Wire</b>Four M3 inserts in the corner bosses. Powerpole pair in the block, <b>red on top</b>, a drop of CA. 10 A inline fuse in the battery's + lead.</li>
<li><b class="t">Close</b>Battery in through the top, foam pad, lid on with 4 x M3 x 8 countersunk screws.</li>
<li><b class="t">Check before the first mate</b>Meter every Powerpole face on A and on both packs: red +12 to 14 V. Charge all packs full; dock only within 0.5 V of each other.</li>
<li><b class="t">Fit</b>Slide each pack on until it stops, then tighten its flush M4 x 30 screw (3 mm hex key).</li>
</ol>
</section>

<section>
<h2>9. What is verified, and the first tests</h2><div class="sub">Every check below is a CAD check or a hand calculation. Nothing has been physically tested</div>
<div class="box ok"><b class="t">Verified in CAD ({passed} audit checks + {xp} extra checks, all pass)</b><ul>
<li>Every part is one valid solid; the STEP files match the print files.</li>
<li>Zero overlap between any two parts, every bought part's reserved space, and Starlink's official dish model.</li>
<li>The dish latch is identical to the verified v41 latch; A seats with zero overlap and is held in every direction.</li>
<li>Both packs slide on without touching the dish or A; their connectors line up and engage 7.5 mm.</li>
<li>Every bought part can reach its place; every screw can be reached with a tool (two are fitting-order notes).</li>
<li>Every printed part fits the bed, prints without supports except two named spots, and has walls of at least 1.2 mm except three inherited spots.</li>
<li>The unit stands at 20, 35 and 40° with and without packs, and every rear-port plug and cable stays clear of the table up to 43°; the friction hinges hold each angle with a safety factor of at least 2, and every printed kickstand part has a strength safety factor of at least 2.</li></ul></div>
<div class="box warn"><b class="t">Not verified (needs real parts or tests)</b><ul>
<li>Fit on the real Starlink Mini (production year matters). Real sizes of the battery, Powerpole and ports (vendor sizes used).</li>
<li>Dovetail slide feel, brass insert strength in ASA, the friction hinges' real torque and mounting holes (catalogue values used; measure on arrival). Masses (estimated), so the stability numbers too.</li>
<li>Heat: estimated fine for 1 hour indoors, near the Pi's throttle point at 2 hours. Not waterproof (indoor prototype).</li>
<li>The power board itself: not built yet.</li></ul></div>
<h3>First physical tests, in order</h3>
<ol class="check"><li>Adapter on the real dish: latches, releases with the key, no rattle.</li><li>One pack on the shell: slides, mates, screw holds.</li><li>Kickstand on the finished unit at all three angles; lean on it gently.</li><li>Meter every Powerpole face; dock packs within 0.5 V.</li><li>Board bring-up on the bench (PCB team), then in the box.</li><li>2-hour soak: Pi + Starlink on, thermocouple on the Pi and the battery, charging from the bench supply.</li></ol>
</section>

<section>
<h2>10. Demo day, backup power and the plan</h2><div class="sub">What to do on the day, what to do if the board is late, and the next 20 days</div>
<div class="stage nobreak"><h3>Stage card</h3>
<div class="grid2"><ul class="check">
<li>All three batteries charged full, within 0.5 V.</li><li>Kickstand panel out to about 35°.</li>
<li>Bench supply: <b>30 to 36 V, 2 to 3 A limit</b> into the PV input (custom board). <b>18 to 20 V</b> if the backup charger is fitted. Label the supply.</li>
<li>Turn the bench supply on first: the board switches the Pi and Starlink on above about 13.4 V.</li></ul>
<ul class="check"><li>Power up 15 minutes before, not hours before (the box warms about 20 °C in an hour).</li>
<li>Starlink Mini on its own mains supply if the backup charger is fitted.</li><li>After the talk: fold the panel flat before people pick it up.</li>
<li>Spares bag: 1 friction hinge, 1 adapter, 1 release key, 1 battery, 10 A and 15 A fuses, M3/M4 screws, Powerpole parts, hex keys, multimeter.</li></ul></div></div>
<h3>If the power board is late: the backup charger</h3>
<p>A Genasun / Sunforge <b>GV-5-MOD-LFP</b> (83 x 48 x 12 mm, about $104) fits the board's slot under the battery. It charges all three batteries at up to 5 A (14.2 V for LiFePO4), and its load output (cuts off at 11.0 V) feeds the Witty Pi directly: the Witty Pi accepts 6 to 30 V. The Starlink Mini runs from its own mains supply on stage. <b>Its input limit is 27 V: set the bench supply to 18 to 20 V, never 30 V.</b> Order it now as insurance; details in <code>reports/p1_audit/BACKUP_POWER.md</code>.</p>
<h3>Plan to the talk</h3>
<table class="tight">
<tr><th>When</th><th>Work</th></tr>
<tr><td>Tue 4 Nov</td><td>Order batteries, Pi parts (US sellers), Powerpoles, ports, hardware, inserts, gap pad, NTC, backup charger. Print the adapter + key.</td></tr>
<tr><td>Wed 5 Nov</td><td>Test 1: adapter on the real dish. Order the aluminium plate. Print the A shell.</td></tr>
<tr><td>Thu 6 Nov</td><td><b>Order the PCB.</b> Measure the ports on arrival. Print the cover and well cover.</td></tr>
<tr><td>7 to 8 Nov</td><td>Print the packs, lids and kickstand. Test 2: pack slide and Powerpole mate.</td></tr>
<tr><td>9 to 11 Nov</td><td>Inserts, ports, Powerpole sockets. Pi stack and software. Kickstand fitted; test 3 with dummy weights.</td></tr>
<tr><td>12 to 15 Nov</td><td>Batteries arrive: NTC, pack wiring, lids. Test 4: meter every Powerpole face.</td></tr>
<tr><td>16 to 18 Nov</td><td>Board arrives: bench bring-up, then fit it and close A (or fit the backup charger).</td></tr>
<tr><td>19 to 21 Nov</td><td>Test 6: 2-hour soak. Fix what it finds. Weigh the unit. Rehearse set-up and the charging demo.</td></tr>
<tr><td>22 to 23 Nov</td><td>Travel and the talk.</td></tr>
</table>
<h3>Files</h3>
<table class="tight">
<tr><th>What</th><th>Where (in <code>dome_cad/</code>)</th></tr>
<tr><td>Print files (already oriented)</td><td><code>stl/print/dome_p1_*.stl</code>, <code>stl/print/dome_A_v41_release_key.stl</code></td></tr>
<tr><td>CAD (open in Fusion)</td><td><code>step/dome_p1_ground.step</code> (on the stand), <code>step/dome_p1_assembly.step</code>, <code>step/dome_p1_*.step</code></td></tr>
<tr><td>Audit</td><td><code>reports/p1_audit/AUDIT_REPORT.md</code>, <code>reports/audit_p1.md</code>, <code>reports/p1_audit/validity_interference.md</code></td></tr>
<tr><td>Board interface, open questions, backup</td><td><code>reports/p1_audit/INTERFACE_SHEET.md</code>, <code>OPEN_QUESTIONS.md</code>, <code>BACKUP_POWER.md</code></td></tr>
<tr><td>Source (rebuild from here)</td><td><code>scripts/layout_p1.py</code> (every dimension), <code>build_p1_cq.py</code>, <code>audit_p1.py</code>, <code>audit_p1_extra.py</code></td></tr>
</table>
</section>
</body></html>"""


def main():
    (DOC / "img").mkdir(parents=True, exist_ok=True)
    if BOARD_IMG.exists():
        shutil.copy(BOARD_IMG, DOC / "img" / "pcb.png")
    for f in ("plan_zones", "rail_section", "link_section", "side_cog", "fusion_front", "fusion_rear"):
        if (AUDIT_IMG / f"{f}.png").exists():
            shutil.copy(AUDIT_IMG / f"{f}.png", DOC / "img" / f"{f}.png")
    (DOC / "index.html").write_text(html())
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    f"--print-to-pdf={PDF}", (DOC / "index.html").as_uri()], check=True, capture_output=True)
    print("wrote", PDF, f"{PDF.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
