"""Wiring diagrams for Dome_Construction.md (TEDX_DESIGN.md section 7). Run: .venv/bin/python scripts/tedx_wiring_diagram.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent.parent / "reports" / "tedx" / "guide"
RED, BLK, BLU, YEL, GRY = "#c62828", "#111111", "#1565c0", "#f9a825", "#607d8b"


def box(ax, x, y, w, h, text, fc="#eceff1", ec="#263238", fs=10, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal")


def wire(ax, pts, c, lw=2.6, ls="-"):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=lw, ls=ls, solid_capstyle="round", solid_joinstyle="round")


def power():
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.set_xlim(0, 28); ax.set_ylim(0, 18); ax.axis("off")
    ax.text(0.2, 17.4, "Dome TEDx: power wiring (12.8 V bus). Red = +, black = -. Every joint is a crimped butt splice, a WAGO lever or a screw terminal.", fontsize=12, fontweight="bold")
    # buses
    box(ax, 12.2, 9.6, 3.6, 1.5, "+BUS\n2 x WAGO 221-415\n+ 14 AWG link", fc="#ffcdd2", fs=9, bold=True)
    box(ax, 12.2, 6.4, 3.6, 1.5, "-BUS\n2 x WAGO 221-415\n+ 14 AWG link", fc="#cfd8dc", fs=9, bold=True)
    # packs in A
    for i, (name, fuse, y) in enumerate((("Pack R (in A)\nLF-H 12.8 V 4.5 Ah", "F1  10 A", 14.6), ("Pack L (in A)\nLF-H 12.8 V 4.5 Ah", "F2  10 A", 11.9))):
        box(ax, 0.4, y, 4.0, 1.6, name, fc="#fff3e0")
        box(ax, 6.2, y + 0.85, 2.4, 0.7, fuse, fc="#fff59d", bold=True)
        wire(ax, [(4.4, y + 1.2), (6.2, y + 1.2)], RED); ax.text(5.3, y + 1.32, "18 AWG", fontsize=7, ha="center")
        wire(ax, [(8.6, y + 1.2), (10.6 + i * 0.5, y + 1.2), (10.6 + i * 0.5, 10.6 - i * 0.4), (12.2, 10.6 - i * 0.4)], RED)
        wire(ax, [(4.4, y + 0.4), (9.6 + i * 0.5, y + 0.4), (9.6 + i * 0.5, 7.4 - i * 0.4), (12.2, 7.4 - i * 0.4)], BLK)
    # wings
    for i, (name, fuse, y) in enumerate((("Wing R pack\nLF-H", "F3  10 A\n(in the wing)", 4.2), ("Wing L pack\nLF-H", "F4  10 A\n(in the wing)", 1.2))):
        box(ax, 0.4, y, 3.2, 1.6, name, fc="#fff3e0")
        box(ax, 4.6, y + 0.75, 2.5, 0.9, fuse, fc="#fff59d", fs=8, bold=True)
        box(ax, 8.0, y, 2.6, 1.6, "Powerpole pair\nwing <-> A's ear\nRED ON TOP", fc="#ffebee", fs=8)
        wire(ax, [(3.6, y + 1.2), (4.6, y + 1.2)], RED); wire(ax, [(7.1, y + 1.2), (8.0, y + 1.2)], RED)
        wire(ax, [(3.6, y + 0.4), (8.0, y + 0.4)], BLK)
        wire(ax, [(10.6, y + 1.2), (11.4 + i * 0.4, y + 1.2), (11.4 + i * 0.4, 9.9), (12.2, 9.9)] if i == 0 else [(10.6, y + 1.2), (11.8, y + 1.2), (11.8, 9.75), (12.2, 9.75)], RED)
        wire(ax, [(10.6, y + 0.4), (13.4 + i * 0.8, y + 0.4), (13.4 + i * 0.8, 6.4)], BLK)
        ax.text(11.0, y + 1.32, "14 AWG", fontsize=7, ha="center")
    # Starlink branch
    box(ax, 17.6, 12.6, 2.4, 0.8, "F5  5 A", fc="#fff59d", bold=True)
    box(ax, 21.0, 12.0, 3.4, 2.0, "Relay 3 Click\nrelay 1\nCOM  ->  NC", fc="#ffcdd2", fs=9)
    box(ax, 21.0, 15.2, 6.4, 1.6, "Starlink Mini DC cable (25 cm)\n+ to relay 1 NC,  - to -BUS\nthrough the butyl-sealed slot in the well cover", fc="#e3f2fd", fs=8)
    wire(ax, [(15.8, 10.8), (16.8, 10.8), (16.8, 13.0), (17.6, 13.0)], RED)
    wire(ax, [(20.0, 13.0), (21.0, 13.0)], RED); ax.text(20.5, 13.15, "COM", fontsize=7, ha="center")
    wire(ax, [(24.4, 13.4), (25.4, 13.4), (25.4, 15.2)], RED); ax.text(25.6, 14.2, "NC", fontsize=8)
    wire(ax, [(15.8, 7.3), (26.6, 7.3), (26.6, 15.2)], BLK)
    ax.text(21.0, 11.5, "GPIO 8 LOW or Pi off = Starlink ON.  GPIO 8 HIGH = Starlink OFF.", fontsize=8, color="#b71c1c")
    # Witty Pi branch
    box(ax, 17.6, 9.2, 2.4, 0.8, "F6  5 A", fc="#fff59d", bold=True)
    box(ax, 21.0, 8.4, 5.0, 2.0, "Witty Pi 5 HAT+  VIN screw terminal\n(+ and -), 16 AWG\nit powers the Pi 5 through the header", fc="#c8e6c9", fs=7)
    wire(ax, [(15.8, 10.3), (16.4, 10.3), (16.4, 9.6), (17.6, 9.6)], RED); wire(ax, [(20.0, 9.6), (21.0, 9.6)], RED)
    wire(ax, [(15.8, 6.9), (22.0, 6.9), (22.0, 8.4)], BLK)
    # charger
    box(ax, 17.6, 3.0, 9.2, 1.8, "Charging: 14.6 V 5 A LiFePO4 charger with a Powerpole pair on its lead.\nTake ONE wing off and plug the charger into that ear's Powerpole.\nNever charge a single wing pack on its own (max 3.45 A).", fc="#f1f8e9", fs=7)
    box(ax, 17.6, 0.6, 9.2, 1.8, "Fuses: F1-F4 10 A (one per pack), F5 5 A (Starlink), F6 5 A (Witty Pi).\nWire: bus 14 AWG, Witty Pi 16 AWG, pack leads 18 AWG as supplied.\nCheck every Powerpole with the meter before the first mating: red = +.", fc="#fffde7", fs=7)
    fig.savefig(OUT / "w01_power.png", dpi=130, bbox_inches="tight"); plt.close(fig)


def signals():
    fig, ax = plt.subplots(figsize=(14, 7.2))
    ax.set_xlim(0, 28); ax.set_ylim(0, 14); ax.axis("off")
    ax.text(0.2, 13.4, "Dome TEDx: signal wiring (all on the Pi's 40-pin header, through the Witty Pi's stacking pins)", fontsize=12, fontweight="bold")
    box(ax, 10.5, 2.0, 7.0, 10.4, "", fc="#e8f5e9")
    ax.text(14.0, 11.8, "Raspberry Pi 5 header", ha="center", fontsize=11, fontweight="bold")
    pins = [("pin 1   3V3", 10.6), ("pin 2   5 V", 9.6), ("pin 3   GPIO 2  SDA", 8.6), ("pin 5   GPIO 3  SCL", 7.6), ("pin 6   GND", 6.6), ("pin 9   GND", 5.6), ("pin 24  GPIO 8", 4.6)]
    for t, y in pins:
        box(ax, 11.2, y - 0.35, 5.6, 0.7, t, fc="white", fs=9)
    box(ax, 0.6, 7.0, 6.0, 4.4, "Adafruit BME688\nSTEMMA QT -> 4 female sockets (150 mm)\n\nred     3V3   -> pin 1\nblack  GND  -> pin 9\nblue    SDA  -> pin 3\nyellow SCL  -> pin 5", fc="#ede7f6", fs=9)
    wire(ax, [(6.6, 10.6), (11.2, 10.6)], RED); wire(ax, [(6.6, 9.0), (9.0, 9.0), (9.0, 5.6), (11.2, 5.6)], BLK)
    wire(ax, [(6.6, 8.6), (11.2, 8.6)], BLU); wire(ax, [(6.6, 7.6), (11.2, 7.6)], YEL)
    box(ax, 21.0, 6.6, 6.4, 4.8, "MIKROE Relay 3 Click\n3 female-female jumpers (200 mm)\n\n5V pin    -> pin 2\nGND pin  -> pin 6\nrelay 1 control pin -> pin 24 (GPIO 8)\n\n(pin names are printed on the board)", fc="#ffebee", fs=9)
    wire(ax, [(16.8, 9.6), (21.0, 9.6)], RED); wire(ax, [(16.8, 6.6), (19.0, 6.6), (19.0, 8.6), (21.0, 8.6)], BLK); wire(ax, [(16.8, 4.6), (20.0, 4.6), (20.0, 7.8), (21.0, 7.8)], GRY)
    box(ax, 0.6, 2.2, 6.0, 3.4, "Power button PV0H240SS\n2 wires -> Witty Pi 5 header P2\n(solder a 2-pin header into P2;\nsolder half a jumper to each lug;\neither way round)", fc="#fff3e0", fs=9)
    box(ax, 21.0, 2.2, 6.4, 3.4, "AudioMoth\nPi USB-A  ->  USB-A to USB-C FEMALE cable\n->  IP67 USB-C panel socket (male plug inside)\n->  outside: USB-C to micro-USB cable", fc="#e3f2fd", fs=8.5)
    ax.text(14.0, 2.6, "Witty Pi P2 is on the Witty Pi board,\nnot on the 40-pin header", ha="center", fontsize=8, color="#555")
    wire(ax, [(6.6, 3.6), (10.5, 3.6)], GRY, ls="--"); wire(ax, [(17.5, 3.6), (21.0, 3.6)], GRY, ls="--")
    fig.savefig(OUT / "w02_signals.png", dpi=130, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    power(); signals()
    print("wiring diagrams written")
