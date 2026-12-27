"""Six pictures that tell the whole Dome story, printed in two inks: black and purple.

    python build.py [1 2 3 4 5 6]     needs Google Chrome (or set CHROME)

The Dome drawings in art/ are traced from the CAD by ../renders/scripts/lines.py, so nothing about the machine is redrawn from memory.
The words here are working notes for Adi, not poster text."""
import csv, json, math, os, random, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; SIM = H.parent / "sim" / "out"; FIELD = H.parent / "field"
K, V, G = "#111014", "#521cc4", "#8b8892"
CSS = f"""@font-face{{font-family:LG;src:url(fonts/league-gothic-latin-400-normal.woff2)}}
@font-face{{font-family:LF;src:url(fonts/libre-franklin-latin-wght-normal.woff2);font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1600px;position:relative;overflow:hidden;background:#fff;color:{K};font:500 27px/1.32 LF}}
body>*{{position:absolute}}h1{{font:400 150px/.92 LG;letter-spacing:-.005em}}.n{{font-family:LG;line-height:.8}}b{{font-weight:750}}.s{{font-size:21px;line-height:1.38}}svg text{{font-family:LF}}svg{{overflow:visible}}"""
rows = lambda f: list(csv.DictReader(open(SIM / f, encoding="utf-8")))


def T(x, y, w, html, cls="", css=""):
    return f"<div class='{cls}' style='left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;{css}'>{html}</div>"


def page(h, title, body, svg="", bg="#fff", fg=K, tw=1420, ts=150):
    return h, f"<!doctype html><meta charset=utf-8><style>{CSS}</style><body style='height:{h}px;background:{bg};color:{fg}'><svg width=1600 height={h} style='left:0;top:0'>{svg}</svg><h1 style='left:70px;top:58px;width:{tw}px;font-size:{ts}px'>{title}</h1>{body}</body>"


def line(*pts, c=K, w=2, dot=True, halo=False):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts); x, y = pts[-1]
    return (f"<polyline points='{p}' fill=none stroke=#fff stroke-width=11 />" if halo else "") + f"<polyline points='{p}' fill=none stroke='{c}' stroke-width={w} />" + (f"<circle cx={x:.1f} cy={y:.1f} r=6 fill='{c}' stroke=#fff stroke-width=2 />" if dot else "")


def dim(x0, x1, y, label, c=K, up=0):
    """A dimension line, the way a drawing office does it."""
    return (f"<path d='M{x0:.1f} {y - 14}V{y + 14}M{x1:.1f} {y - 14}V{y + 14}M{x0:.1f} {y}H{x1:.1f}' stroke='{c}' stroke-width=2 fill=none />"
            f"<path d='M{x0:.1f} {y}l16 -6v12zM{x1:.1f} {y}l-16 -6v12z' fill='{c}'/><text x={(x0 + x1) / 2:.1f} y={y + 38 - up} text-anchor=middle font-size=25 font-weight=600 fill='{c}'>{label}</text>")


def six():
    x0, y0, w = 330, 540, 1010; h = w * 1670 / 2000; P = lambda fx, fy: (x0 + fx * w, y0 + (1 - fy) * h)      # a spot on the drawing, as a share of it
    cap = lambda x, y, wd, a, b, c: T(x, y, wd, f"<b>{a}</b> {b} <b style='color:{V}'>{c}</b>")
    body = f"<img src=art/inside.png style='left:{x0}px;top:{y0}px;width:{w}px'>"
    body += cap(70, 560, 400, "Trees block the signal.", "In Gabon, 72 alerts never left one site under thick canopy.", "The Dome keeps every recording and sends when it finds sky.")
    body += cap(1195, 560, 345, "Footage sits in the forest.", "Salonga's teams waited about two months to see their first videos.", "The computer on board listens, and the dish sends it out.")
    body += cap(70, 1500, 330, "Heat stops the charging.", "In Gabon, one charger shut itself off in the heat and 154 alerts were lost.", "Two packs ride outside the hot box.")
    body += cap(452, 1500, 330, "One battery dies and it all stops.", "Batteries caused half of 401 failures in animal trackers.", "Four packs, each with its own port and fuse. Three can carry on.")
    body += cap(834, 1500, 330, "It breaks, and help is days away.", "A dead SPARROW can be a three day trip.", "One screw frees a side pack. Fuses pull out by hand.")
    body += cap(1216, 1500, 325, "It's too heavy to carry in.", "SPARROW's battery alone weighs 20 kg, and Salonga is reached on foot and by river.", "The whole Dome is about 5.7 kg, dish included.")
    s = line((484, 578), P(.235, .93)) + line((1180, 578), (1150, 578), P(.456, .314), halo=True) + line((235, 1484), (235, 1430), P(.085, .12))
    s += line((617, 1484), P(.33, .06)) + line((1000, 1484), P(.7932, .0262)) + ""
    a, b = P(.036, 0)[0], P(.9638, 0)[0]
    return page(1905, "Six things kill a listening station in the forest. The Dome was designed around all six.", body + T(70, 1826, 1460, "Drawn from the CAD with the lid off. Purple is battery. The side packs are printed; the main box and power board are designed, not built. Weight is a CAD estimate, 5.69 kg. "
                "Sources: Whytock 2023 (Gabon), salonga.org, Mongabay 2026 (SPARROW), Hofman 2019 (trackers).", "s"), "", ts=146) + (s,)


def weight():
    s = 1.72; gy = 1130; bw, bh = 366 * s, 272 * s; dw = 404.4 * s / (1855 / 2000); dh = dw * 1670 / 2000; bx, dx = 92, 1600 - 70 - dw * .9638
    lid = 34 * s; sv = f"<g stroke='{K}' stroke-width=5 fill=#fff stroke-linejoin=round><rect x={bx} y={gy - bh:.0f} width={bw:.0f} height={bh:.0f} /><path d='M{bx} {gy - bh + lid:.0f}h{bw:.0f}' stroke-width=2.5 />"
    for tx in (bx + 40, bx + bw - 40 - 74):
        sv += f"<path d='M{tx:.0f} {gy - bh:.0f}v-20h74v20' fill='{K}'/><rect x={tx + 23:.0f} y={gy - bh - 38:.0f} width=28 height=18 fill='{K}'/>"
    sv += f"</g><path d='M0 {gy + 3}H1600' stroke='{K}' stroke-width=5 />" + dim(bx, bx + bw, gy + 46, "366 mm", "#fff") + dim(dx + dw * .036, dx + dw * .9638, gy + 46, "404 mm", "#fff")
    body = f"<img src=art/inside.png style='left:{dx:.0f}px;top:{gy - dh * .9895:.0f}px;width:{dw:.0f}px'>" + T(bx, gy - bh * .56, bw, "one battery<br>2,560 Wh", "", f"text-align:center;font-weight:700;font-size:40px;line-height:1.2;color:{K}")
    big = lambda x, a: T(x, gy + 128, 700, f"{a}<span style='font-size:.42em'> kg</span>", "n", "font-size:300px")
    body += big(bx - 6, "20") + big(dx + 26, "5.7") + T(bx, gy + 396, 590, "SPARROW's battery, and nothing else. The computer, dish, box and solar panels are extra.", "", "font-size:31px;font-weight:600") + T(dx + 32, gy + 396, 640, "The entire Dome: computer, power board, dish, stand and all four packs. The solar panels and recorder are extra.", "", "font-size:31px;font-weight:600")
    body += T(70, 1700, 1460, "To be fair: that one battery holds nine times more energy. This picture is about what a person has to carry in, not how long each one runs. Both drawn at the same scale. Battery: 24 V 100 Ah, 44.1 lb, maker's page; SPARROW can also take a 50 Ah one. Dome: CAD estimate, 5.69 kg, not weighed yet.", "s")
    return page(1830, "The whole Dome weighs less than a third of SPARROW's battery", body, sv, V, "#fff") + ("",)


def gabon():
    r = random.Random(4); s, body, y = "", "", 480
    for n, col, wt, big, txt in ((154, V, 6.5, V, "never sent from one site. Its charger shut off in the heat and the battery was flat in six days. <b>Two of the Dome's four packs sit outside the hot box.</b>"),
                                 (72, K, 6.5, K, "never sent from another. The antenna sat two metres up under a closed canopy. <b>Trees block the Dome too. It holds the recording and tries again.</b>"),
                                 (588, G, 2.6, G, "arrived, usually about seven minutes later.")):
        lines = math.ceil(n / 100)
        for i in range(n):
            row, k = divmod(i, 100); g, m = divmod(k, 5); x = 566 + g * 48.6; yy = y + row * 92; j = lambda a: r.uniform(-a, a)
            a, b = ((x + m * 8.6 + j(.8), yy + j(2)), (x + m * 8.6 + j(1.2), yy + 64 + j(2.5))) if m < 4 else ((x - 7 + j(1.5), yy + 53 + j(3)), (x + 33 + j(1.5), yy + 9 + j(3)))
            s += f"<path d='M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}' stroke='{col}' stroke-width={wt if m < 4 else wt * .85:.1f} stroke-linecap=round />"
        body += T(70, y - 4, 440, str(n), "n", f"font-size:184px;color:{big}") + T(70, y + 156, 440, txt)
        y += max(lines * 92, 380) + 30
    return page(2010, "In Gabon, 226 of 814 wildlife alerts never made it out of the forest", body + T(70, 1912, 1460, "One stroke is one photo that should have sent an alert, a hundred to a row. Data: Whytock et al. 2023, Methods in Ecology and Evolution 14, 867 to 874, read in the open preprint. Their stations sent over Iridium satellites, not Starlink.", "s"), s) + ("",)


def storm():
    d = rows("SIMULATED_storm_traces.csv"); X = lambda t: 70 + t / 16 * 1460; s, body = "", ""
    s += f"<rect x={X(4)} y=440 width={X(11) - X(4)} height=54 fill='{K}'/><text x={X(7.5)} y=477 text-anchor=middle font-size=30 font-weight=700 fill=#fff>seven days with no sun at all</text><text x={X(0)} y=477 font-size=26 font-weight=600 fill='{K}'>weak sun</text><text x={X(16)} y=477 text-anchor=end font-size=26 font-weight=600 fill='{K}'>weak sun</text>"
    for k, (rule, name, note) in enumerate((("always on", "Everything left on", "Flat before the first night is over."), ("2-hour timer", "Sends every two hours, on a timer", "Flat halfway through day five."), ("energy brain", "The Dome, spending only what it can afford", "Still sending when the sun comes back."))):
        r = [q for q in d if q["rule"] == rule]; H0, y0 = 250, 620 + k * 392; Y = lambda b: y0 + H0 - float(b) / 100 * H0; me = k == 2
        s += "".join(f"<path d='M{X(t):.1f} {y0}V{y0 + H0}' stroke='{K if t in (4, 11) else '#c9c7ce'}' stroke-width={2 if t in (4, 11) else 1} />" for t in range(17)) + "".join(f"<path d='M{X(0)} {y0 + H0 * q / 4:.1f}H{X(16)}' stroke=#c9c7ce stroke-width=1 />" for q in range(5))
        p = " ".join(f"{X(float(q['day'])):.1f},{Y(q['battery_mid']):.1f}" for q in r)
        s += f"<polygon points='{X(0)},{y0 + H0} {p} {X(15.98):.0f},{y0 + H0}' fill='{V if me else K}'/><path d='M{X(0)} {y0 + H0}H{X(16)}' stroke='{K}' stroke-width=4 />"
        body += T(70, y0 - 58, 1460, f"<b>{name}.</b> {note}", "", f"font-size:35px;{'color:' + V if me else ''}")
    s += f"<text x={X(16)} y=608 text-anchor=end font-size=23 fill='{K}'>top line = full battery</text>" + "".join(f"<text x={X(t):.0f} y=1692 text-anchor={'start' if t == 0 else 'end' if t == 16 else 'middle'} font-size=25 font-weight=600 fill='{K}'>{'day ' if t == 0 else ''}{t}</text>" for t in (0, 4, 8, 11, 16))
    return page(1850, "A week with no sun, and only one way of running the Dome gets through it", body + T(70, 1745, 1460, "<b>SIMULATED, not measured.</b> Battery level of the same Dome run three ways, middle of 200 possible Domes with the full kit. The bottom one stayed awake the whole time in 86 of 100. The other two went dark every time.", "s"), s, ts=142) + ("",)


def year():
    d = {q["dome"]: q for q in rows("SIMULATED_year_stripes.csv")}; avg = {q["dome"]: q for q in rows("SIMULATED_year.csv")}
    names = [("The whole Dome", "The whole Dome"), ("Nothing kept if it can't be sent", "Unsent recordings are thrown away"), ("One big battery, not four packs", "One big battery instead of four packs"), ("It can't report its own health", "No health reports, so nobody knows it failed"), ("Broken parts go back to a lab", "Broken parts go back to a lab"), ("A timer, not an energy brain", "A plain 2-hour timer, no energy brain"), ("Everything left switched on", "Always on, no energy brain"), ("None of the ideas", "None of these ideas")]
    s, body, X0, W = "", "", 70, 1168
    s += "".join(f"<text x={X0 + W * m / 12:.1f} y=492 font-size=23 font-weight=600 fill='{K}'>{n}</text>" for m, n in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()))
    body += T(1280, 414, 250, "arrive the<br>same day", "", "font-weight:700;font-size:25px;line-height:1.15;text-align:right")
    for i, (n, k) in enumerate(names):
        y = 510 + i * 158 + (34 if i else 0); st = d[k]["stripes"]; c = V if i == 0 else K; hh = 84; q = W / 365
        s += f"<g fill='{c}'>" + "".join(f"<rect x={X0 + j * q:.2f} y={y + hh * int(v) / 9:.1f} width={q * .74:.2f} height={hh * (1 - int(v) / 9):.1f} />" for j, v in enumerate(st) if v != "9") + "</g>"
        dk, sd = round(float(avg[k]["dark_days_mean"]) + 1e-9), round(float(avg[k]["same_day_mean"]) + 1e-9)
        body += T(X0, y + hh + 9, W, f"<b>{n}</b>, {dk} dark days", "", f"font-size:29px;color:{c}") + T(1280, y + 2, 250, f"{sd}%", "n", f"font-size:124px;text-align:right;color:{c}")
    return page(1950, "A year in the forest, with one idea taken out of the Dome each time", body + T(70, 1828, 1460, "<b>SIMULATED, not measured.</b> One line is one day. Full height means awake all day, a gap means dark. The numbers are averages of 300 possible Domes given the same weather and the same bad luck; the lines are the one Dome closest to that average. Fault rates come from other field devices, repair times and shade are wide guesses. A Dome that wakes for an hour can still send that day's recordings.", "s"), s) + ("",)


def deploy():
    lon0, lon1, lat0, lat1 = -106, 41, -22, 39; W = 1600; q = W / (lon1 - lon0); top = 384; P = lambda lo, la: ((lo - lon0) * q, top + (lat1 - la) * q); hh = (lat1 - lat0) * q
    def path(co, close=True):
        out = ""
        for ring in co:
            pts = [P(*c[:2]) for c in ring]; last = None; seg = []
            for x, y in pts:
                if last is None or abs(x - last[0]) + abs(y - last[1]) > 1.2:
                    seg.append(f"{x:.1f} {y:.1f}"); last = (x, y)
            out += "M" + "L".join(seg) + ("Z" if close else "")
        return out
    J = lambda f: json.load(open(H / "map" / f, encoding="utf-8"))
    land = "".join(path(poly) for f in J("land.json")["features"] for poly in (f["geometry"]["coordinates"] if f["geometry"]["type"] == "MultiPolygon" else [f["geometry"]["coordinates"]]))
    drc = J("drc.json")["features"][0]["geometry"]; drc = "".join(path(poly) for poly in (drc["coordinates"] if drc["type"] == "MultiPolygon" else [drc["coordinates"]]))
    riv = "".join(f"<path d='{path(f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiLineString' else [f['geometry']['coordinates']], False)}'/>" for f in J("rivers.json")["features"])
    s = f"<clipPath id=m><rect x=0 y={top} width=1600 height={hh:.0f} /></clipPath><g clip-path=url(#m)><rect x=0 y={top} width=1600 height={hh:.0f} fill='{V}'/><path d='{land}' fill=#fff /><path d='{drc}' fill=#dcd4f3 /><g fill=none stroke='{V}' stroke-width=2.6 stroke-linejoin=round>{riv}</g></g>"
    a, sal, fr = P(-61, -3.2), P(21, -2), P(-96.8, 33.1); body = ""
    arc = lambda p, z, b: f"<path d='M{p[0]:.0f} {p[1]:.0f}Q{(p[0] + z[0]) / 2:.0f} {min(p[1], z[1]) - b:.0f} {z[0]:.0f} {z[1]:.0f}' fill=none stroke='{K}' stroke-width=5 stroke-dasharray='2 13' stroke-linecap=round />"
    s += f"<g clip-path=url(#m)>{arc(fr, a, -120)}{arc(fr, sal, 40)}</g>" + "".join(f"<circle cx={x:.0f} cy={y:.0f} r={r} fill='{K}' stroke=#fff stroke-width=4 />" for (x, y), r in ((fr, 11), (a, 15), (sal, 15)))
    body += T(fr[0] + 24, fr[1] - 52, 300, "Frisco, Texas", "", "font-weight:700;font-size:27px") + T(a[0] - 62, a[1] + 116, 340, "The Amazon", "n", "font-size:74px") + T(sal[0] - 18, sal[1] - 168, 300, "Salonga", "n", "font-size:74px")
    body += f"<img src=art/hero.png style='left:640px;top:{top + hh - 470:.0f}px;width:396px'>"
    f = sorted(FIELD.glob("PREDICTION_*.json"))[-1]; pr = json.loads(f.read_text(encoding="utf-8")); kit = (FIELD / "kit.txt").read_text(encoding="utf-8").strip(); S, A = (pr["predictions"][f"{k} | {kit}"] for k in ("Salonga, DR Congo", "Amazon"))
    res = json.loads((FIELD / "results.json").read_text(encoding="utf-8")) if (FIELD / "results.json").exists() else {}
    hm = lambda v: f"{round(v * 60 / 5) * 5} min" if v < 1 else f"{int(v)} h" + (f" {round((v % 1) * 60 / 5) * 5:02d}" if round((v % 1) * 60) else "")
    R = [("Arrive the same day", "same_day", lambda p: f"{math.floor(p['arrive_same_day_pct'][0])}% or more"), ("Typical wait, forest to screen", "wait", lambda p: f"{hm(p['typical_wait_h'][0])} to {hm(p['typical_wait_h'][2])}"), ("Chance it never goes dark", "never_dark", lambda p: f"{p['chance_never_dark_pct']}%"), ("Chance something breaks", "breaks", lambda p: f"{p['chance_something_breaks_pct']}%")]
    y0 = top + hh + 186; X = (70, 520, 790, 1060, 1330, 1530); rh = 92
    body += T(70, top + hh + 40, 420, "The first four weeks, written down before they leave", "", "font-weight:750;font-size:33px;line-height:1.18")
    body += "".join(T(X[i], top + hh + 46, 520, n, "n", "font-size:76px") for i, n in ((1, "Salonga"), (3, "The Amazon"))) + "".join(T(X[i], y0 - 48, 260, n, "", f"font-weight:700;font-size:25px;color:{V if i % 2 else K}") for i, n in ((1, "we expect"), (2, "what happened"), (3, "we expect"), (4, "what happened")))
    for i, (n, key, g) in enumerate(R):
        y = y0 + i * rh; body += T(70, y + 28, 430, n, "", "font-size:27px;font-weight:600") + "".join(T(X[c], y + 17, 262, g(p), "n", f"font-size:54px;line-height:1.05;color:{V}") for c, p in ((1, S), (3, A)))
        body += "".join(T(X[c] + 14, y + 17, 180, str(res.get(site, {}).get(key, "")), "n", "font-size:54px;line-height:1.05") for c, site in ((2, "salonga"), (4, "amazon")))
        s += "".join(f"<rect x={X[c]} y={y + 8} width={200} height={rh - 16} fill=none stroke='{K}' stroke-width=3.5 />" for c in (2, 4)) + (f"<path d='M70 {y}H1530' stroke='{K}' stroke-width=1.5 />" if i else f"<path d='M70 {y}H1530' stroke='{K}' stroke-width=5 />")
    yb = y0 + 4 * rh + 34; day = f"{int(f.stem[-2:])} {'January February March April May June July August September October November December'.split()[int(f.stem[-5:-3]) - 1]} {f.stem.split('_')[1][:4]}"
    return page(int(yb + 118), "In January it goes to work<br>in two rainforests", body + T(70, yb, 1460, f"<b>The purple numbers are SIMULATED, saved {day}, before deployment.</b> In the top two rows, at least 80 of 100 possible Domes land in range, for the {kit}, with two panels. The drawing is the final design. The boxes stay empty until the Domes report. Places are shown by region only. Map: Natural Earth.", "s"), s, ts=150) + ("",)


ALL = {"1": ("1_six_failures", six), "2": ("2_what_you_carry", weight), "3": ("3_gabon", gabon), "4": ("4_week_without_sun", storm), "5": ("5_take_one_out", year), "6": ("6_deployment", deploy)}
if __name__ == "__main__":
    chrome = os.environ.get("CHROME") or next((c for c in ("/usr/bin/google-chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome") if Path(c).exists()), "google-chrome")
    for k in sys.argv[1:] or ALL:
        name, f = ALL[k]; h, html, over = f()
        if over:                                                                            # leader lines that sit on top of the drawing
            html = html.replace("</body>", f"<svg width=1600 height={h} style='left:0;top:0'>{over}</svg></body>")
        (H / f"{name}.html").write_text(html, encoding="utf-8")
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--force-device-scale-factor=2", f"--window-size=1600,{h}", "--virtual-time-budget=4000", f"--screenshot={H / (name + '.png')}", (H / f"{name}.html").as_uri()], capture_output=True, timeout=120); print(name, h, (H / f"{name}.png").exists())
