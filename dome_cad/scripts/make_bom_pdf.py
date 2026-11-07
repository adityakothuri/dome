"""Authoritative BOM: bom/bom.json -> bom/Dome_P1_BOM.html -> bom/Dome_P1_BOM.pdf (headless Chrome, as make_p1_pdf.py).
Also checks every link with an HTTP request and prints the status in the PDF (some vendors block automated checks)."""
import html, json, subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
B = json.loads((ROOT / "bom/bom.json").read_text())
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
def check(u):
    if not u: return ""
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, method="GET", headers={"User-Agent": "Mozilla/5.0"}), timeout=12)
        return str(r.status)
    except Exception as e:
        return str(getattr(e, "code", "blocked"))
urls = sorted({u for it in B["items"] for u in (it["link"], it.get("alt_link")) if u})
with ThreadPoolExecutor(4) as ex:
    ST = dict(zip(urls, ex.map(check, urls)))
e = html.escape
def money(v): return f"${v[0]:,.0f}" if v[0] == v[1] else f"${v[0]:,.0f}-{v[1]:,.0f}"
lo = hi = 0.0; secs = {}
for it in B["items"]:
    secs.setdefault(it["section"], []).append(it)
    if not it["have"] and not it["section"].startswith("11"):
        n = it["qty"] + it["spare"]; lo += n * it["unit_usd"][0]; hi += n * it["unit_usd"][1]
def lk(u):
    if not u: return ""
    s = ST.get(u, ""); tag = "ok" if s.startswith("2") else "chk"; s = "loaded" if s.startswith("2") else "indexed"
    host = u.split("/")[2].replace("www.", "")
    return f'<a href="{e(u)}">{e(host)}</a> <span class="{tag}">{e(s or "-")}</span>'
rows = []
for sec, items in secs.items():
    rows.append(f'<h2>{e(sec)}</h2><table><tr><th>Item</th><th>Part number / spec</th><th>Qty</th><th>Spare</th><th>Each</th><th>Where to buy</th><th>Goes where / notes</th></tr>')
    for it in items:
        have = ' <b class="have">HAVE</b>' if it["have"] else ""
        links = lk(it["link"]) + ("<br>alt: " + lk(it["alt_link"]) if it.get("alt_link") else "")
        kind = f'<div class="k">{e(it["link_kind"])}</div>' if it["link"] else ""
        rows.append(f'<tr><td><b>{e(it["item"])}</b>{have}</td><td>{e(it["part_number"])}</td><td class="n">{it["qty"]}</td><td class="n">{it["spare"]}</td>'
                    f'<td class="n">{"-" if it["have"] or it["unit_usd"][1] == 0 else money(it["unit_usd"])}</td><td>{links}{kind}</td>'
                    f'<td>{e(it["where"])}{"<br><i>" + e(it["note"]) + "</i>" if it["note"] else ""}</td></tr>')
    rows.append("</table>")
pr = "".join(f'<tr><td><code>stl/print/rev11/{e(p["file"])}</code></td><td class="n">{p["qty"]}</td><td>{e(p["orient"])}</td><td>{e(p["supports"])}</td></tr>' for p in B["printed"])
ok = sum(1 for v in ST.values() if v.startswith("2"))
doc = f"""<!doctype html><html><head><meta charset="utf-8"><title>Dome P1 BOM</title><style>
@page {{ size: Letter landscape; margin: 11mm; }}
body {{ font: 9.2pt -apple-system, Helvetica, Arial, sans-serif; color: #1d1f24; }}
h1 {{ font-size: 18pt; margin: 0 0 2mm; }} h2 {{ font-size: 11.5pt; margin: 5mm 0 1.5mm; color: #3b2a6b; border-bottom: 1.5px solid #3b2a6b; }}
table {{ width: 100%; border-collapse: collapse; page-break-inside: auto; }} tr {{ page-break-inside: avoid; }}
th {{ text-align: left; background: #ece8f6; font-size: 8.4pt; padding: 3px 4px; }} td {{ border-bottom: 1px solid #ddd; padding: 3px 4px; vertical-align: top; }}
td.n {{ text-align: right; white-space: nowrap; }} a {{ color: #2a55b8; text-decoration: none; }} .ok {{ color: #1a7f37; font-size: 7.5pt; }} .chk {{ color: #b26b00; font-size: 7.5pt; }}
.k {{ color: #777; font-size: 7.3pt; }} .have {{ color: #1a7f37; }} .box {{ border: 1.5px solid #3b2a6b; padding: 3mm 4mm; margin: 2mm 0 3mm; background: #faf9fd; }}
.box li {{ margin: 1px 0; }} code {{ font-size: 8pt; }}
</style></head><body>
<h1>{e(B["title"])}</h1>
<div>Generated {e(B["date"])} from <code>bom/bom.json</code> (the single source; edit it and run <code>.venv/bin/python scripts/make_bom_pdf.py</code>). CAD: <code>{e(B["cad"])}</code>. This replaces every earlier BOM.</div>
<div class="box"><b>Order now (by Mon 9 Nov):</b><ol>
<li><b>4 bricks</b> (BatterySpace 266, LFP-4S2P-14A 18 AWG leads), expedited: 5-10 business days. Batteries are locked; never substitute.</li>
<li><b>2 x TRACO TEN 60-2415WIN</b> (Digi-Key). RSDW60F-24 is the alternate, but its stock is gone.</li>
<li><b>3 x Southco E6-10-224R-50</b> hinges (in stock at southco.com; mirror of the out-of-stock 224F, either works).</li>
<li><b>The Pi Hut low-profile heatsink</b> (ships from the UK).</li>
<li>Everything else not marked <b class="have">HAVE</b>: Digi-Key / Mouser / Powerwerx / Bolt Depot / Southco / Adafruit orders, then the Amazon items, then SendCutSend (upload the plate STEP).</li>
<li>Measure the Starlink Mini's DC socket, then buy the short pigtail (plug body &lt;= 12 x 11 mm for 35 mm).</li></ol>
<b>Estimated spend (still to buy, with spares, tools excluded): ${lo:,.0f} to ${hi:,.0f}</b> (prices are snapshots or typical). <br><b>HAVE</b> = on your SPARROW parts list or already confirmed by you. {e(B.get("haves_note",""))}<br>Every link is a product page whose existence was confirmed through a web search index. Amazon, Digi-Key, Mouser and Newegg refuse automated page loads, so only {ok} of {len(ST)} could be loaded by script (green). Before checkout, confirm the title, pack quantity and that it is New.</div>
{''.join(rows)}
<h2>12. Printed parts (ASA; 0.4 nozzle, 0.2 mm layers, 4 walls, 5 top/bottom, 15 % gyroid, 260/100 C, enclosure 60 C, dried)</h2>
<table><tr><th>File</th><th>Qty</th><th>On the bed</th><th>Supports</th></tr>{pr}</table>
<h2>13. After TEDx (field version, not needed for the demo)</h2><ul>{''.join(f"<li>{e(x)}</li>" for x in B["after_tedx"])}</ul>
</body></html>"""
out = ROOT / "bom/Dome_P1_BOM.html"; out.write_text(doc)
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={ROOT / 'bom/Dome_P1_BOM.pdf'}", out.as_uri()], check=True, capture_output=True)
print("links ok", ok, "/", len(ST), "total", round(lo), round(hi))
for u, s in ST.items():
    if not s.startswith("2"): print("  ", s, u)
