"""Dome_Construction.md -> Dome_Construction.html -> Dome_TEDx_Build_Guide.pdf (headless Chrome, as make_bom_pdf.py).
Run: .venv/bin/python scripts/make_tedx_guide_pdf.py"""
import re, subprocess, sys
from pathlib import Path
import markdown
ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
src = (ROOT / "Dome_Construction.md").read_text()
missing = [m for m in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", src) if not (ROOT / m).exists()]
if missing:
    sys.exit(f"missing pictures: {missing}")
def reindent(line):      # python-markdown nests lists at 4 spaces; the guide is written with 3 (and 5 for the third level)
    m = re.match(r"^( +)(- |\d+\. )", line)
    if not m or len(m.group(1)) >= 8:
        return line
    n = len(m.group(1))
    return " " * (4 if n <= 4 else 8) + line[n:]
src = "\n".join(reindent(l) for l in src.split("\n"))
body = markdown.markdown(src, extensions=["tables", "sane_lists", "fenced_code"])
body = re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" /></p>', r'<figure><img src="\2" alt="\1"><figcaption>\1</figcaption></figure>', body)
body = body.replace("<td>☐</td>", '<td class="box">☐</td>').replace("<li>☐ ", '<li class="tick">☐ ')
body = body.replace("<p><strong>You need:</strong>", '<p class="need"><strong>You need:</strong>').replace("<p><strong>You need, per wing:</strong>", '<p class="need"><strong>You need, per wing:</strong>')
body = re.sub(r"<p><strong>(Check[^<]*)</strong></p>", r'<p class="chkh"><strong>\1</strong></p>', body)
body = re.sub(r"<p><strong>(If [^<]*)</strong>", r'<p class="wrong"><strong>\1</strong>', body)
body = re.sub(r"<h1>(Phase \d\.[^<]*)</h1>", r'<h1 class="phase">\1</h1>', body)
for word, cls in (("Get", "get"), ("Check / Get", "get"), ("Confirm", "chk")):
    body = body.replace(f"<td><strong>{word}</strong></td>", f'<td class="{cls}"><strong>{word}</strong></td>')
css = """
@page { size: Letter; margin: 14mm 13mm 15mm; }
body { font: 10.3pt/1.42 -apple-system, "Helvetica Neue", Helvetica, Arial, sans-serif; color: #1b1d21; }
h1 { font-size: 21pt; margin: 0 0 3mm; page-break-before: always; border-bottom: 2.5px solid #1b1d21; padding-bottom: 2mm; }
h1:first-of-type { page-break-before: avoid; font-size: 24pt; }
h2 { font-size: 14pt; margin: 7mm 0 2mm; color: #12305c; border-bottom: 1.2px solid #b9c3d3; padding-bottom: 1mm; page-break-after: avoid; }
h3 { font-size: 11.5pt; margin: 5mm 0 1.5mm; page-break-after: avoid; }
p, li { orphans: 3; widows: 3; } ul, ol { padding-left: 6mm; margin: 1.5mm 0; } li { margin: 0.8mm 0; }
table { width: 100%; border-collapse: collapse; margin: 2mm 0 3mm; font-size: 9.2pt; }
tr { page-break-inside: avoid; } thead { display: table-header-group; }
th { text-align: left; background: #e9edf4; padding: 1.3mm 1.6mm; border-bottom: 1.2px solid #8d9ab0; }
td { padding: 1.2mm 1.6mm; border-bottom: 0.6px solid #d5dae2; vertical-align: top; }
td.box { font-size: 13pt; width: 6mm; line-height: 1; } li.tick { list-style: none; margin-left: -5mm; }
td.get { color: #b3261e; } td.chk { color: #a15c00; }
code { font: 8.8pt Menlo, monospace; background: #f0f2f5; padding: 0 1mm; border-radius: 2px; }
pre { background: #f0f2f5; padding: 2mm 3mm; border-radius: 3px; page-break-inside: avoid; } pre code { background: none; padding: 0; }
figure { margin: 3mm 0 4mm; text-align: center; page-break-inside: avoid; }
figure img { max-width: 100%; max-height: 96mm; border: 0.6px solid #c9ced6; border-radius: 3px; }
figcaption { font-size: 8.6pt; color: #5b6472; margin-top: 1mm; }
p.need { background: #eef3fb; border-left: 3px solid #12305c; padding: 1.5mm 2.5mm; margin: 2mm 0; }
p.chkh { margin: 3mm 0 0; color: #1d6b34; font-size: 11pt; } p.chkh + ul { background: #eef7f0; border-left: 3px solid #1d6b34; padding: 1.5mm 2.5mm 1.5mm 8mm; margin-top: 1mm; }
p.wrong { background: #fdf3ec; border-left: 3px solid #a15c00; padding: 1.5mm 2.5mm; margin: 2mm 0; }
h1.phase { background: #12305c; color: #fff; padding: 4mm 4mm 3mm; border: 0; border-radius: 2px; }
h2 { page-break-before: auto; } li { page-break-inside: avoid; }
hr { display: none; } a { color: #1b4fa0; text-decoration: none; }
"""
html = f'<!doctype html><html><head><meta charset="utf-8"><title>Dome TEDx build guide</title><style>{css}</style></head><body>{body}</body></html>'
out_html = ROOT / "Dome_Construction.html"
out_html.write_text(html)
pdf = ROOT / "Dome_TEDx_Build_Guide.pdf"
r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", out_html.as_uri()], capture_output=True, text=True, timeout=180)
print("pdf", pdf.exists() and pdf.stat().st_size, r.returncode)
