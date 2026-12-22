"""Detailed wiring schematic for the rev14 two-pack layout (concept_2lfh_rev14): 2 x LF-H on edge + Pi 5 stack,
GV-5 MPPT over the Pi, Relay 3 Click switching the Starlink feed directly at bus voltage (no boost), BME688.

Power on the left half (bus, fuses, gauges), signals on the right half (Pi 5 connections).
Run: .venv/bin/python scripts/schematic_2lfh_rev14.py   -> reports/rev14/img/schematic_2lfh.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import schemdraw  # noqa: E402
import schemdraw.elements as e  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "reports" / "rev14" / "img" / "schematic_2lfh.png"
RED, BLK, BLU, GRY = "#c0392b", "#1d1f22", "#2f6fd0", "#6b7280"


def box(d, x, y, w, h, title, lines=(), fill="#f4f6f9"):
    d.add(e.Rect(corner1=(0, 0), corner2=(w, -h), fill=fill).theta(0).at((x, y)))
    d.add(e.Label().at((x + w / 2, y - 0.38)).label(title, fontsize=10.5, halign="center"))
    for i, t in enumerate(lines):
        d.add(e.Label().at((x + w / 2, y - 0.85 - i * 0.42)).label(t, fontsize=8, halign="center", color=GRY))


def wire(d, pts, color=BLK, label=None, lw=1.4, loc=None):
    for a, b in zip(pts[:-1], pts[1:]):
        d.add(e.Line().at(a).to(b).color(color).linewidth(lw))
    if label:
        x, y = loc or ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
        d.add(e.Label().at((x, y + 0.22)).label(label, fontsize=7.5, color=color, halign="center"))


def main():
    schemdraw.config(fontsize=9, lw=1.3)
    d = schemdraw.Drawing(show=False)
    # buses
    wire(d, [(0, 0), (19, 0)], RED, lw=2.4)
    wire(d, [(0, -15), (19, -15)], BLK, lw=2.4)
    d.add(e.Label().at((9.5, 0.55)).label("+BUS 12.8 V nom. (10.0-14.6 V): WAGO 221-415, 14AWG", color=RED, fontsize=10))
    d.add(e.Label().at((9.5, -15.6)).label("-BUS: WAGO 221-415, 14AWG", fontsize=10))

    # two packs
    for i, (x, nm, f) in enumerate(((1.2, "Pack R", "F1"), (4.6, "Pack L", "F2"))):
        d.add(e.Dot().at((x, 0)))
        wire(d, [(x, 0), (x, -0.9)], RED)
        d.add(e.Fuse().at((x, -0.9)).down(1.8).label(f"{f} 10 A ATO\nat the pack", loc="bottom", ofst=0.25))
        wire(d, [(x, -2.7), (x, -4.0)], RED, "18AWG", loc=(x + 0.75, -3.5))
        box(d, x - 1.15, -4.0, 2.3, 4.6, nm, ["LF-H1P6S4R2WRH-V1", "4S3P 18650", "12.8 V 4.5 Ah", "57.6 Wh", "PCM 7 A", "PTC 7 A"], fill="#fbefdc")
        wire(d, [(x, -8.6), (x, -15)], BLK, "18AWG", loc=(x + 0.75, -11))
        d.add(e.Dot().at((x, -15)))

    # GV-5 + PV
    x = 8.3
    d.add(e.Dot().at((x, 0)))
    wire(d, [(x, 0), (x, -0.9)], RED)
    d.add(e.Fuse().at((x, -0.9)).down(1.8).label("F3 7.5 A", loc="bottom", ofst=0.25))
    wire(d, [(x, -2.7), (x, -3.6)], RED, "14AWG", loc=(x + 0.7, -3.2))
    box(d, x - 1.4, -3.6, 2.8, 2.4, "GV-5-MOD-LFP", ["5 A MPPT, 4S LiFePO4", "BAT+  BAT-  PV+  PV-"], fill="#e3ecfb")
    wire(d, [(x, -6.0), (x, -7.2)], RED, "PV+ 16AWG", loc=(x + 0.95, -6.6))
    d.add(e.Solar().at((x, -7.2)).down(2.0))
    d.add(e.Label().at((x - 0.9, -8.2)).label("PV panel\n18-24 V\n50-75 W\nM12 gland", fontsize=8, halign="right"))
    wire(d, [(x, -9.2), (x, -15)], BLK)
    d.add(e.Dot().at((x, -15)))
    wire(d, [(x + 1.4, -4.8), (x + 1.9, -4.8), (x + 1.9, -15)], BLK)
    d.add(e.Dot().at((x + 1.9, -15)))

    # Starlink via relay (no boost)
    x = 12.2
    d.add(e.Dot().at((x, 0)))
    wire(d, [(x, 0), (x, -0.9)], RED)
    d.add(e.Fuse().at((x, -0.9)).down(1.8).label("F4 5 A", loc="bottom", ofst=0.25))
    wire(d, [(x, -2.7), (x, -3.4)], RED, "14AWG", loc=(x + 0.7, -3.05))
    d.add(e.Switch().at((x, -3.4)).down(1.8))
    d.add(e.Label().at((x - 0.5, -4.3)).label("Relay 3 Click\nrelay 1\nCOM -> NO", fontsize=8, halign="right"))
    wire(d, [(x, -5.2), (x, -7.0)], RED, "14AWG", loc=(x + 0.7, -6.1))
    box(d, x - 1.5, -7.0, 3.0, 2.6, "Starlink Mini", ["DC in 12-48 V, 25-40 W", "barrel plug via M12 gland"], fill="#e8eaee")
    wire(d, [(x, -9.6), (x, -15)], BLK, "14AWG", loc=(x + 0.7, -12))
    d.add(e.Dot().at((x, -15)))

    # Witty Pi -> Pi
    x = 16.6
    d.add(e.Dot().at((x, 0)))
    wire(d, [(x, 0), (x, -0.9)], RED)
    d.add(e.Fuse().at((x, -0.9)).down(1.8).label("F5 5 A", loc="bottom", ofst=0.25))
    wire(d, [(x, -2.7), (x, -3.4)], RED, "18AWG", loc=(x + 0.7, -3.05))
    box(d, x - 1.6, -3.4, 3.2, 2.4, "Witty Pi 5 HAT+", ["VIN 6-30 V -> 5 V 5 A", "RTC, wake schedule"], fill="#e7f5ec")
    wire(d, [(x, -5.8), (x, -6.6)], BLK, "40-pin header", loc=(x + 1.1, -6.2))
    box(d, x - 1.6, -6.6, 3.2, 3.2, "Raspberry Pi 5 8 GB", ["+ NVMe Base, 2 TB SSD", "(stack: Pi, NVMe,", "Witty Pi on top)"], fill="#e7f5ec")
    wire(d, [(x + 1.6, -4.4), (x + 2.1, -4.4), (x + 2.1, -15)], BLK)
    d.add(e.Dot().at((x + 2.1, -15)))

    # ---- signals (right) ----
    sx = 22.5
    box(d, sx, 1.0, 5.0, 17.0, "Raspberry Pi 5 connections", [], fill="#f7f9fb")
    rows = [("I2C (GPIO2 SDA / GPIO3 SCL)", "STEMMA QT 50 mm -> BME688 (inside air, by the Pi)", BLU),
            ("I2C (same bus)", "Witty Pi 5 HAT+ RTC / power manager", BLU),
            ("GPIO x2 + 3V3 + GND (jumpers)", "Relay 3 Click: relay 1 = Starlink on/off", BLU),
            ("GPIO via Witty Pi switch header", "12 mm pushbutton (bottom face)", BLU),
            ("Witty Pi LED", "light pipe, status LED (bottom face)", BLU),
            ("RJ45 (right-angle plug)", "slim Cat6 3.8 mm, M16 split gland -> Starlink Mini", BLU),
            ("USB-A (right-angle)", "-> IP67 USB-C bulkhead -> AudioMoth", BLU),
            ("USB-A", "USB WiFi dongle -> RP-SMA bulkhead -> camera-trap antenna", BLU),
            ("PCIe FFC", "NVMe Base, 2 TB SSD (in the stack)", BLU),
            ("GV-5 24-pin header", "status / LED to a screw-terminal breakout (no data link to the Pi)", GRY),
            ("Membrane vent (M12)", "pressure equalising; desiccant 10 g inside", GRY)]
    for i, (a, b, c) in enumerate(rows):
        y = 0.1 - 1.45 * i
        d.add(e.Label().at((sx + 0.25, y)).label(a, fontsize=8.5, halign="left", color=c))
        d.add(e.Label().at((sx + 0.25, y - 0.5)).label("  -> " + b, fontsize=8, halign="left", color=GRY))

    d.add(e.Label().at((0, 2.0)).label(
        "Dome rev14, two-pack layout: 2 x LF-H on edge beside the Pi. No boost converter: the Starlink Mini runs straight off the 12.8 V bus "
        "through relay 1. Each pack is fused at its own cells (F1, F2); every load is fused at the bus.", fontsize=10.5, halign="left"))
    d.add(e.Label().at((0, -17.0)).label(
        "Limits: each pack's PCM trips at 7 A (load here 4-5 A, split over two packs). Charge max 3.45 A per pack (GV-5 gives 5 A, split = 2.5 A each). "
        "Starlink Mini needs >= 12 V: set the Pi to switch relay 1 off below 12.2 V bus (about 10-15 % charge left).",
        fontsize=9, halign="left", color=GRY))
    d.add(e.Label().at((0, -17.6)).label(
        "Check the Relay 3 Click contact rating against the Starlink's 3-5 A DC before relying on it; a 12 V automotive relay or a "
        "high-side MOSFET switch is the fallback.", fontsize=9, halign="left", color=GRY))
    d.save(str(OUT), dpi=100)
    print(OUT)


if __name__ == "__main__":
    main()
