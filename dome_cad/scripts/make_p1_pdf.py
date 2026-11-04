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
REV = "P1 rev 9"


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
@page { size: A4; margin: 13mm 12mm 14mm 12mm;
  @top-left { content: "Dome P1 · TEDxBoston prototype"; font: 7.5pt Helvetica, Arial, sans-serif; color: #8a8f98; }
  @top-right { content: "REV_TAG · DATE_TAG"; font: 7.5pt Helvetica, Arial, sans-serif; color: #8a8f98; }
  @bottom-left { content: "Geologic Dome · hand-off guide"; font: 7.5pt Helvetica, Arial, sans-serif; color: #8a8f98; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 7.5pt Helvetica, Arial, sans-serif; color: #8a8f98; } }

:root { --ink: #161a20; --mute: #5b626d; --line: #dde1e6; --accent: #1f4e79; --accent2: #d9822b; --soft: #f2f4f7;
        --ok: #237a4b; --okbg: #eaf5ee; --warn: #9a5b06; --warnbg: #fdf4e6; --bad: #b3261e; --badbg: #fcecea; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font: 8.5pt/1.36 Helvetica, Arial, sans-serif; color: var(--ink); margin: 0; background: #fff; }
h1 { font-size: 24pt; line-height: 1.02; margin: 0 0 8pt; letter-spacing: -0.8pt; font-weight: 800; }
h2 { font-size: 13pt; margin: 0 0 2pt; color: var(--accent); letter-spacing: -0.2pt; }
h2 + .sub { color: var(--mute); margin: 0 0 6pt; padding-bottom: 3pt; border-bottom: 2px solid var(--accent); font-size: 9.5pt; }
h3 { font-size: 9.6pt; margin: 7pt 0 3pt; break-after: avoid; color: var(--ink); }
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
.stat { background: var(--soft); border-radius: 5pt; padding: 5pt 7pt; border-top: 3px solid var(--accent); }
.stat b { display: block; font-size: 12.5pt; color: var(--accent); letter-spacing: -0.3pt; }
.stat span { font-size: 7.8pt; color: var(--mute); }
table { border-collapse: collapse; width: 100%; margin: 3pt 0 6pt; font-size: 7.8pt; }
table.tight { font-size: 7.2pt; }
table.tight th, table.tight td { padding: 2.4pt 4pt; }
th, td { text-align: left; vertical-align: top; padding: 2.4pt 4pt; border-bottom: 1px solid var(--line); }
th { background: var(--soft); font-weight: bold; color: #2b313a; }
tr { break-inside: avoid; }
td.num, th.num { text-align: right; white-space: nowrap; }
figure { margin: 3pt 0 5pt; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; }
figcaption { font-size: 7.4pt; color: var(--mute); margin-top: 4pt; text-align: left; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10pt; }
.grid3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 6pt; }
.grid4 { display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 5pt; }
.split { display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 10pt; }
.head { display: grid; grid-template-columns: 1fr 70mm; gap: 10pt; align-items: center; border-bottom: 3px solid var(--accent); padding-bottom: 6pt; margin-bottom: 6pt; }
.head img { width: 100%; }
.kicker { text-transform: uppercase; letter-spacing: 1.6pt; font-size: 7.2pt; color: var(--accent); font-weight: bold; }
td img.th { width: 16mm; height: 11mm; object-fit: contain; }
ol.dense, ul.dense { padding-left: 13pt; margin: 1pt 0 4pt; }
ol.dense li, ul.dense li { margin-bottom: 1pt; }
.card { border: 1px solid var(--line); border-radius: 6pt; padding: 7pt 9pt; break-inside: avoid; display: grid; grid-template-columns: 50mm 1fr; gap: 9pt; margin-bottom: 7pt; }
.card img { width: 100%; max-height: 38mm; object-fit: contain; align-self: center; }
.card h3 { margin: 0 0 3pt; }
.card dl { display: grid; grid-template-columns: 20mm 1fr; gap: 1pt 6pt; margin: 4pt 0 0; font-size: 8.3pt; }
.card dt { color: var(--mute); }
.card dd { margin: 0; }
.tag { display: inline-block; font-size: 7.3pt; font-weight: bold; padding: 1pt 6pt; border-radius: 8pt; background: var(--soft); color: var(--accent); margin-left: 4pt; vertical-align: middle; }
.tag.buy { background: var(--okbg); color: var(--ok); }
.tag.cut { background: var(--warnbg); color: var(--warn); }
.box { background: var(--soft); border-left: 4px solid var(--accent); padding: 5pt 8pt; margin: 4pt 0 6pt; break-inside: avoid; border-radius: 0 5pt 5pt 0; }
.box.warn { border-left-color: var(--warn); background: var(--warnbg); }
.box.ok { border-left-color: var(--ok); background: var(--okbg); }
.box.bad { border-left-color: var(--bad); background: var(--badbg); }
.box b.t { display: block; margin-bottom: 2pt; }
ol, ul { margin: 2pt 0 7pt; padding-left: 15pt; }
li { margin-bottom: 1.2pt; }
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


THUMB = {"dome_p1_a_shell": "card_a_shell", "dome_p1_a_cover": "card_a_cover", "dome_p1_adapter": "card_adapter",
         "dome_A_v41_release_key": "card_release_key", "dome_p1_well_cover": "card_well_cover", "dome_p1_b_side_r": "card_b_side_r",
         "dome_p1_b_side_l": "card_b_side_r", "dome_p1_b_side_r_lid": "card_b_side_r_lid", "dome_p1_b_side_l_lid": "card_b_side_r_lid",
         "dome_p1_stand_panel": "card_stand_panel", "dome_p1_stand_bar": "card_stand_bar"}
JOB = {"dome_p1_a_shell": "main box: dish interface, ports, pack grooves, Powerpole pockets",
       "dome_p1_a_cover": "underside lid on silicone cord; carries PCB, heat plate, fuse block",
       "dome_p1_adapter": "slides into the Mini's kickstand slot, 2 latch arms; print + test first",
       "dome_A_v41_release_key": "lifts both latch arms to remove A",
       "dome_p1_well_cover": "Starlink DC (M12) + Ethernet (M16) glands",
       "dome_p1_b_side_r": "right pack: brick, 10 A fuse, Powerpole block, M4 lock screw",
       "dome_p1_b_side_l": "left pack (mirror)", "dome_p1_b_side_r_lid": "4 x M3 CS, removable", "dome_p1_b_side_l_lid": "4 x M3 CS, removable",
       "dome_p1_stand_panel": "kickstand back panel; 2 E6 hinge leaves (4 x M4 inserts)",
       "dome_p1_stand_bar": "hinge bar on the 4 front cover screws; 2 E6 hinge leaves"}


def parts_table(rows):
    out = []
    for f, q, o, sup, sz, _, _, m in rows:
        stem = f.removesuffix(".stl").removesuffix("_x2")
        th = THUMB.get(stem)
        img = f'<img class="th" src="img/{th}.png">' if th else ""
        out.append(f"<tr><td>{img}</td><td><code>{f}</code><br><span class=small>{JOB.get(stem, '')}</span></td><td>{q}</td>"
                   f"<td>{o}</td><td>{sup}</td><td style='white-space:nowrap'>{sz}</td><td class=num>{int(int(m) * 0.65)}</td></tr>")
    return ("<table class='tight'><tr><th></th><th>File / job</th><th>Qty</th><th>On the bed</th><th>Supports</th><th>Size mm</th>"
            "<th class=num>g (15 % infill)</th></tr>" + "".join(out) + "</table>")


def html():
    passed, failed = audit_numbers()
    ex, xp, xf = extra_numbers()
    rows = print_rows()
    wh_p = L.BRICK_WH["proto"]
    total_g = sum(int(r[7]) * int(r[1]) for r in rows)
    st = {t: ex["stability"][f"{t:.0f}/both packs"] for t in L.KICK_TILTS}
    st35 = st[L.PROP_TILT]
    hg = {t: ex["hinge"][f"{t:.0f}/static"] for t in L.KICK_TILTS}
    n_print = sum(int(r[1]) for r in rows)
    held = ex.get("a_held", {})
    today = date(2026, 11, 3).strftime("%-d %B %Y")
    port_rows = "".join(f"<tr><td>{pt['name']}</td><td class=num>{pt['x']:+.0f}</td><td>{' + '.join(f'{2 * r:.0f} x {ln:.0f}' for r, ln in pt['out'])}</td>"
                        f"<td class=num>{L.port_table_gap(pt, L.PROP_TILT):.1f}</td><td class=num>{L.port_table_gap(pt, 40.0):.1f}</td></tr>" for pt in L.PORTS)
    stab_rows = "".join(f"<tr><td><b>{t:.0f}°</b>{' (stage)' if t == L.PROP_TILT else ''}</td><td class=num>{st[t]['angles']['backward']:.0f}°</td>"
                        f"<td class=num>{st[t]['push_back_N']:.0f} N</td><td class=num>{st[t]['angles']['forward']:.0f}°</td><td class=num>{st[t]['angles']['sideways']:.0f}°</td>"
                        f"<td class=num>{st[t]['feet_load_N']:.0f} N</td><td class=num>{hg[t]['M']:.2f}</td><td class=num>{hg[t]['sf']['torque']:.1f}</td>"
                        f"<td class=num>{hg[t]['sf']['panel']:.0f}</td></tr>" for t in L.KICK_TILTS)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Dome P1 Hand-off</title><style>{CSS.replace("REV_TAG", REV).replace("DATE_TAG", today)}</style></head><body>

<div class="head"><div><div class="kicker">Geologic Dome · TEDxBoston prototype · build guide · {REV} · {today}</div>
<h1>Dome P1</h1>
<p>Solar field computer on the back of a Starlink Mini (compact SPARROW, Salonga NP, DRC). <b>A</b>: sealed box with Pi 5 + 2 TB NVMe + Witty Pi, custom MPPT/power PCB, 84 Wh LiFePO4. <b>2 side packs</b> (84 Wh each) slide on and plug in. <b>Back-panel kickstand</b> on 2 friction hinges: 20 to 40°. Inputs: solar (MC4), AudioMoth (USB-C), camera traps (WiFi).</p>
<div class="stats"><div class="stat"><b>{passed + xp}/{passed + xp + failed + xf}</b><span>CAD checks pass</span></div><div class="stat"><b>{n_print} parts</b><span>printed, {total_g * 0.65 / 1000:.2f} kg ASA</span></div>
<div class="stat"><b>{3 * wh_p:.0f} Wh</b><span>3 x {wh_p:.0f} Wh, each &lt; 100 Wh (flies)</span></div><div class="stat"><b>{st35['mass_kg']:.1f} kg</b><span>with dish + packs (est.)</span></div></div></div>
<img src="img/hero.png"></div>

<div class="split"><div>
<h3>Status</h3>
<table><tr><th>Area</th><th></th><th>Detail</th></tr>
<tr><td>CAD</td><td><span class="pill done">done</span></td><td>{passed + xp} checks pass: fit on Starlink's official model, no collisions, printable, fittable, stable, port cables clear the table, strength margins</td></tr>
<tr><td>Batteries</td><td><span class="pill risk">order now</span></td><td>BatterySpace #266, 5 to 10 business days</td></tr>
<tr><td>PCB</td><td><span class="pill risk">by 6 Nov</span></td><td>routing outsourced; fab + assembly 10 to 14 d; backup charger GV-5-MOD fits the same slot</td></tr>
<tr><td>Hinges</td><td><span class="pill todo">order</span></td><td>2 x Southco E6-10-220-50; measure before printing panel + bar</td></tr>
<tr><td>Print</td><td><span class="pill todo">to do</span></td><td>about 13 h (fast printer) to 26 h; adapter first</td></tr>
<tr><td>Tests</td><td><span class="pill todo">to do</span></td><td>nothing physical yet (section 7)</td></tr></table>
</div><div>
<div class="box bad"><b class="t">Decides the demo</b><ol class="dense"><li>Order 4 batteries (3 + spare) on 4 Nov.</li><li>Order the PCB by 6 Nov; build the backup charger path in parallel.</li><li>Fit a 10 k NTC (B 3380) on A's battery and program the LT8491 once on the bench: without both, no charging.</li><li>Stage at 35°, never &gt; 40° with cables in; right-angle USB-C lead + swivel antenna.</li></ol></div>
<h3>Key numbers</h3>
<table><tr><td>Dome A</td><td>{2 * L.A_X:.0f} x 191 x {L.D:.0f} mm</td></tr><tr><td>Whole unit</td><td>{2 * L.X_OUT:.0f} x 342 mm, 102 mm behind the dish face</td></tr>
<tr><td>Runtime, no sun</td><td>about 5 h of Pi + Starlink on {3 * wh_p:.0f} Wh</td></tr><tr><td>Charging (stage)</td><td>bench supply 30 to 36 V, 2 to 3 A limit into the PV input</td></tr>
<tr><td>Dish latch</td><td>identical to verified v41 (0.00 mm3 difference); held in all {len(held)} directions</td></tr></table>
</div></div>

<section>
<h2>1. How it works</h2><div class="sub">Shaded CAD views (B-rep model, not renders). Fusion screenshots from the STEP files</div>
<div class="grid3"><figure><img src="img/fusion_front.png" style="max-height:52mm"><figcaption>Fusion: front, dish up, at 35°.</figcaption></figure>
<figure><img src="img/fusion_rear.png" style="max-height:52mm"><figcaption>Fusion: back panel out on its hinges.</figcaption></figure>
<figure><img src="img/exploded.png" style="max-height:52mm"><figcaption>Exploded along the fitting directions.</figcaption></figure></div>
<div class="split"><div>
<h3>Inside A</h3><ul class="dense">
<li><b>Battery</b> flat at the dish end on VHB; 15 A inline fuse; 10 k NTC taped on (J302).</li>
<li><b>Pi stack</b> hangs from the top floor over the tail on 4 posts (58 x 49 M2.5).</li>
<li><b>PCB</b> 94 x 66 under the battery, on 3 mm nylon spacers over a 3.5 mm gap pad on a 3 mm aluminium plate set in the cover (heat out through the cover).</li>
<li><b>Cables</b> from the board's front plugs run back to the Pi in two reserved side channels.</li>
<li><b>Powerpole sockets</b> for the packs in A's two rear corners; 2 x 10 A B-bus fuses on the cover.</li>
<li>Everything drops in through the open underside before the cover (path-checked).</li></ul>
<h3>On the dish</h3><p>Set A on the dish's back 25 mm short of the ports, slide toward them until both latches click (rails run under the dish's lips, nose blocks stop on the port pocket). Remove: push the release key in, slide out. <b>Untested on a real Mini: test 1.</b></p>
<h3>Packs</h3><p>Slide on from behind on a 45° dovetail (0.4 mm clearance, 1.5 mm off the dish). In the last 8 mm the Powerpole halves mate (7.5 mm engaged). The block stops flush with A's rear face; one flush M4 x 30 (3 mm hex) locks it. Lids: 4 x M3, removable (fuse access).</p>
</div><div>
<figure><img src="img/plan_zones.png"><figcaption>A from below, cover off: every bought part's reserved space, checked clear.</figcaption></figure>
<div class="grid2"><figure><img src="img/rail_section.png"><figcaption>Dovetail lip in A's groove.</figcaption></figure><figure><img src="img/link_section.png"><figcaption>Powerpole halves coaxial at the stop.</figcaption></figure></div>
</div></div>
</section>

<section>
<h2>2. Kickstand, ports and wiring</h2><div class="sub">Back panel on 2 x Southco E6-10-220-50 constant-torque hinges (2.3 N m each, catalogue); holds any angle</div>
<div class="grid4"><figure><img src="img/kick_20.png"><figcaption>20°</figcaption></figure><figure><img src="img/kick_35.png"><figcaption>35° (stage)</figcaption></figure><figure><img src="img/kick_40.png"><figcaption>40° (max with cables)</figcaption></figure><figure><img src="img/kick_0.png"><figcaption>folded = A's back face</figcaption></figure></div>
<table><tr><th>Dish angle</th><th class=num>Tips back at</th><th class=num>Push at top to tip</th><th class=num>Tips fwd</th><th class=num>Tips side</th><th class=num>Panel edge load</th><th class=num>Hinge N m</th><th class=num>Hinge hold SF</th><th class=num>Panel SF</th></tr>{stab_rows}</table>
<p class="small">Both packs on, {st35['mass_kg']:.2f} kg (estimate). Above the rated 4.6 N m the hinges slip and the panel folds slowly: a 50 N press on the dish folds it rather than breaking it. Panel prints flat; bending runs along its layers.</p>
<div class="split"><div>
<h3>Rear ports (33 mm up the rear face) and the table</h3>
<table><tr><th>Port</th><th class=num>x</th><th>Outside keep-out (dia x length)</th><th class=num>Gap 35°</th><th class=num>Gap 40°</th></tr>{port_rows}</table>
<p class="small">On the stand A rests on its rear edge, so these ports look down at the table. Gaps in mm; the audit fails below {L.PORT_TABLE_GAP:.0f} mm. Cables fit up to {L.CABLE_MAX_TILT:.0f}°. Needs a <b>right-angle USB-C plug</b> and a <b>swivel antenna</b>. Starlink DC (M12) and Ethernet (M16) leave through the well cover at A's tip.</p>
</div><div>
<figure>{wiring_svg()}<figcaption>All three batteries 12.8 V in parallel. Fuses: 15 A (A's battery), 2 x 10 A blade (B-bus, on A), 10 A inside each pack; the packs' PCM trips only at 90 to 110 A, so the fuses are the fault protection.</figcaption></figure>
</div></div>
</section>

<section>
<h2>3. Print list</h2><div class="sub">STLs in <code>print/P1_rev9/</code>, already oriented. ASA, 0.2 mm, 4 walls, 5 top/bottom, 15 % gyroid, 260/100 °C, enclosure 60 °C, dried filament, bed &ge; 200 x 200</div>
{parts_table(rows)}
<div class="grid2"><div><h3>Order</h3><ol class="dense"><li>Adapter + release key: click onto the real Mini (latch, release, no rattle).</li><li>One pack: slide + Powerpole mate on the shell.</li><li>Shell, cover, well cover.</li><li>Second pack, lids.</li><li>Hinge bar + back panel after measuring the hinges (update <code>STAND["hw"]</code> if they differ).</li></ol></div>
<div><h3>Not printed</h3><ul class="dense"><li>Heat plate: 100 x 72 x 3 mm 6061, drill 2.5 + tap M3 x 4; Kapton under the board's two connector strips; bond in the cover (MS polymer).</li><li>Brass heat-set inserts: M3 x 5.7 (20), M4 x 6 (2), M4 x 4 short (8), soldering iron about 250 °C.</li><li>Holes: drill M3 clearance to 3.4, M4 to 4.4; leave insert holes as printed.</li></ul></div></div>
</section>

<section>
<h2>4. What to buy</h2><div class="sub">One complete P1. * = vendor page 3 Nov 2026; others typical, confirm when ordering. Bold = lead time over 7 days</div>
<table class="tight"><tr><th>Group</th><th>Item</th><th>Where</th><th>Qty</th><th>Price</th><th>Lead time</th></tr>{bom_rows()}</table>
</section>

<section>
<h2>5. Assembly</h2><div class="sub">Tools: insert-tip soldering iron, 2 / 2.5 / 3 mm hex, PH1/PH2, 7 mm spanner, crimp tool, multimeter. First: flash the board's MCU (J503), program the LT8491, load the Pi's SSD</div>
<div class="grid2"><div><h3>Dome A</h3><ol class="dense">
<li>Inserts: 8 x M3 in the cover bosses, 4 x M3 in the adapter bosses, 2 x M4 in the rear-corner bosses (from the pocket face).</li>
<li>Adapter to shell, 4 x M3 x 8 CS. Test on the dish.</li>
<li>Rear ports (vent, PV gland, RP-SMA, switch, USB-C); well cover with its 2 glands.</li>
<li>Powerpole pairs in the corner sleeves, tongue up, <b>red on top</b>, one drop of CA; mark "RED UP".</li>
<li>Pi 5 + NVMe Base + SSD + heatsink + Witty Pi on the 4 posts, M2.5 x 6.</li>
<li>Battery: NTC taped on, VHB to the top floor, lead through the 15 A fuse.</li>
<li>Harness: J401 / J501 / J504 back to the Pi along the side channels; Starlink DC forward to the well cover; the PV lead climbs from J301 over the inline fuse to its gland (33 mm up the rear face). 150 to 200 mm leads. Sensor breakout: mount it as high as its standoffs allow, toward the vent (it reads A's inside air).</li>
<li>Cover kit: heat plate bonded, Kapton, gap pad, PCB on 4 nylon spacers, 2-way fuse block.</li>
<li>Plug J101, J301, J302, J401, J501, J502, J504; cord in the groove; cover on, 4 x M3 x 10 CS at the 4 rear holes.</li>
</ol></div><div><h3>Kickstand</h3><ol class="dense">
<li>4 short M4 inserts in the bar, 4 in the panel (outer face).</li>
<li>Hinge fixed leaves on the bar, 2 x M4 x 8 + washer each.</li>
<li>Bar on the 4 front cover holes, M3 x 12 button heads.</li>
<li>Panel flat on A's back, moving leaves screwed on; check it swings and holds at 35°.</li></ol>
<h3>Each side pack</h3><ol class="dense">
<li>4 x M3 inserts in the corner bosses; Powerpole pair in the block, red on top, a drop of CA; 10 A inline fuse in the battery + lead.</li>
<li>Battery in through the top, foam pad, lid on (4 x M3 x 8 CS).</li>
<li>Meter every Powerpole face (A and packs): red = +12 to 14 V. Charge all packs full; dock only within 0.5 V, loads off.</li>
<li>Slide on until it stops; tighten the flush M4 x 30.</li></ol></div></div>
<h2>6. Electrical rules and batteries</h2><div class="sub">BatterySpace #266: 12.8 V 6.6 Ah 84 Wh 4S2P LiFePO4 26650, 140 x 56 x 65, 816 g, UN38.3 passed, PCM (over 15.6 V / under 9.2 V / short; over-current 90 to 110 A). Field: 97 Wh custom, same size</div>
<div class="grid2"><ul class="dense">
<li><b>Dock within 0.5 V, loads off.</b> A 12.0 V pack onto 13.6 V packs draws 11 to 17 A and can blow its 10 A fuse.</li>
<li><b>Red on top</b> in every Powerpole pair; meter before the first mate. Use 30 A or 45 A contacts, not 15 A.</li>
<li><b>NTC</b> 10 k B 3380 on J302, or the LT8491 refuses to charge. <b>Program the LT8491</b> once on the bench.</li>
<li>Board switches the Pi + Starlink on above about 13.4 V: turn the bench supply on first.</li></ul>
<ul class="dense"><li><b>Flying:</b> each pack 84 Wh (&lt; 100 Wh, no approval), carry-on only, Powerpole faces taped, pack fuses pulled, label each pack "LiFePO4 12.8 V 6.6 Ah 84 Wh", carry the UN38.3 summary.</li>
<li><b>Heat (estimate):</b> fine for 1 h indoors; near the Pi's throttle point at 2 h; charger stops above 45 °C at the battery.</li></ul></div>

<h2>7. Verified, not verified, first tests</h2><div class="sub">All checks are CAD or hand calculation; nothing printed or tested</div>
<div class="grid2"><div class="box ok"><b class="t">Verified in CAD ({passed} + {xp} checks)</b><ul class="dense">
<li>One valid solid per part; STEP = print STL.</li><li>Zero overlap: parts, reserved spaces, Starlink's model.</li>
<li>Latch identical to verified v41; A held in all directions.</li><li>Packs slide clear; Powerpole coaxial, 7.5 mm engaged.</li>
<li>Every part reachable; every screw reachable.</li><li>Bed fit, supports, walls &ge; 1.2 mm (3 named spots).</li>
<li>Stands at 20 / 35 / 40°; hinge SF &ge; 2.2; port cables clear the table to {L.CABLE_MAX_TILT:.0f}°.</li></ul></div>
<div class="box warn"><b class="t">Not verified</b><ul class="dense"><li>Fit on the real Mini (production year).</li><li>Real sizes: battery, Powerpole, ports, hinges (vendor values used).</li>
<li>Slide feel, insert pull-out in ASA, hinge torque.</li><li>Masses (estimated), so stability too.</li><li>Heat; not waterproof (indoor prototype).</li><li>The PCB (not built).</li></ul></div></div>
<h3>Tests, in order</h3>
<ol class="check"><li>Adapter on the real Mini: latches, releases, no rattle.</li><li>One pack on the shell: slides, mates, screw holds.</li><li>Hinges: panel level, hang 2 kg at its edge: no creep.</li><li>Unit at 35° for 1 h with both packs: no movement; press gently on the dish.</li><li>Meter every Powerpole face; dock within 0.5 V.</li><li>Board bring-up on the bench, then in the box.</li><li>2 h soak: Pi + Starlink on, thermocouples on Pi and battery, charging from the bench supply.</li></ol>
</section>

<section>
<h2>8. Demo day, backup, plan, files</h2><div class="sub">Stage card, the fallback if the board is late, and the next 20 days</div>
<div class="stage nobreak"><div class="grid2"><ul class="check">
<li>All 3 batteries full, within 0.5 V.</li><li>Panel out to about 35°; never &gt; 40° with cables.</li><li>Right-angle USB-C lead, swivel antenna.</li>
<li>Bench supply 30 to 36 V, 2 to 3 A limit (custom board) or 18 to 20 V (backup charger). Label it.</li></ul>
<ul class="check"><li>Bench supply on first, then power up 15 min before (not hours).</li><li>Starlink on its own mains supply if the backup charger is fitted.</li>
<li>After the talk: fold the panel before people handle it.</li><li>Spares: 1 hinge, adapter, release key, battery, 10 A + 15 A fuses, M3/M4 screws, Powerpoles, hex keys, multimeter.</li></ul></div></div>
<div class="grid2"><div><h3>If the PCB is late</h3><p>Genasun / Sunforge <b>GV-5-MOD-LFP</b> (83 x 48 x 12 mm, about $104) in the PCB's slot: 5 A, 14.2 V for 4S LiFePO4; its load output (cut-off 11.0 V) feeds the Witty Pi (6 to 30 V in). Starlink on its own mains supply. <b>Input max 27 V: bench at 18 to 20 V, never 30 V.</b> Details: <code>docs/audit/BACKUP_POWER.md</code>.</p></div>
<div><h3>Plan</h3><table class="tight">
<tr><td>4 Nov</td><td>Order batteries, Pi parts (US), Powerpoles, ports, hardware, NTC, hinges, backup charger. Print adapter + key.</td></tr>
<tr><td>5 Nov</td><td>Test 1. Order the aluminium plate. Print the shell.</td></tr>
<tr><td>6 Nov</td><td><b>Order the PCB.</b> Print cover, well cover.</td></tr>
<tr><td>7 to 11 Nov</td><td>Print packs, lids, bar, panel. Tests 2 and 3. Inserts, ports, Powerpoles, Pi stack, software.</td></tr>
<tr><td>12 to 15 Nov</td><td>Batteries: NTC, pack wiring, lids. Test 5.</td></tr>
<tr><td>16 to 18 Nov</td><td>Board bring-up (test 6), fit, close A (or backup charger).</td></tr>
<tr><td>19 to 21 Nov</td><td>Tests 4 and 7. Weigh. Rehearse set-up and charging demo.</td></tr>
<tr><td>22 to 23 Nov</td><td>Travel, talk.</td></tr></table></div></div>
<h3>Files (repo root)</h3>
<table class="tight"><tr><td>This guide</td><td><code>docs/Dome_P1_build_guide.pdf</code></td></tr><tr><td>Print set</td><td><code>print/P1_rev9/</code> (STLs, PRINT_LIST.md, full assembly STEP)</td></tr>
<tr><td>Audit, hand-off, questions, backup, PCB interface</td><td><code>docs/audit/</code></td></tr><tr><td>CAD source (rebuild from here)</td><td><code>dome_cad/scripts/layout_p1.py</code> (every dimension), <code>build_p1_cq.py</code>, <code>audit_p1.py</code>, <code>audit_p1_extra.py</code>; record: <code>dome_cad/CLAUDE.md</code></td></tr>
<tr><td>PCB project</td><td><code>dome_a_board/</code></td></tr></table>
</section>
</body></html>"""


def main():
    (DOC / "img").mkdir(parents=True, exist_ok=True)
    if BOARD_IMG.exists():
        shutil.copy(BOARD_IMG, DOC / "img" / "pcb.png")
    for f in ("plan_zones", "rail_section", "link_section", "side_cog", "fusion_front", "fusion_rear", "exploded"):
        if (AUDIT_IMG / f"{f}.png").exists():
            shutil.copy(AUDIT_IMG / f"{f}.png", DOC / "img" / f"{f}.png")
    (DOC / "index.html").write_text(html())
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    f"--print-to-pdf={PDF}", (DOC / "index.html").as_uri()], check=True, capture_output=True)
    print("wrote", PDF, f"{PDF.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
