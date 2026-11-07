"""Audit C: power + signal block schematic of rev10 from the BOM fuse map and layout.json (matplotlib, SVG + PNG)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
OUT = Path(__file__).resolve().parents[1] / "img"
fig, ax = plt.subplots(figsize=(15, 9.5)); ax.set_xlim(0, 150); ax.set_ylim(0, 95); ax.axis("off")
def box(x, y, w, h, t, c="#eef", ec="#335"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=c, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8)
def wire(pts, c="k", lw=1.6, ls="-", label=None, lp=0.5):
    xs, ys = zip(*pts); ax.plot(xs, ys, c=c, lw=lw, ls=ls)
    if label:
        i = max(0, int(lp * (len(pts) - 1)) - 0) ; (x0, y0), (x1, y1) = pts[i], pts[min(i + 1, len(pts) - 1)]
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 1.0, label, fontsize=6.5, ha="center", color=c, bbox=dict(fc="w", ec="none", pad=0.3))
def fuse(x, y, t):
    ax.add_patch(FancyBboxPatch((x - 2.5, y - 1.2), 5, 2.4, boxstyle="round,pad=0.1", fc="#fd8", ec="#a60"))
    ax.text(x, y, t, ha="center", va="center", fontsize=6.5)
RED, BLU, GRN = "#c22", "#225", "#272"
ax.text(2, 92, "Dome P1 rev10: power and control (battery-only TEDx build). Audit drawing from BOM.md section 4 + rev10/layout.json; not a wiring diagram for build", fontsize=10, weight="bold")
# bricks
box(3, 70, 18, 10, "B pack LEFT\n84 Wh brick, PCM 16 A\n(18 AWG lead)", "#def")
box(3, 46, 18, 10, "Brick in A\n84 Wh, PCM 16 A\n(18 AWG lead, 3.3 mm gap)", "#def")
box(3, 22, 18, 10, "B pack RIGHT\n84 Wh brick, PCM 16 A\n(18 AWG lead)", "#def")
fuse(26, 75, "10 A"); fuse(26, 27, "10 A")
box(31, 72, 10, 6, "Powerpole\nPP15/45 pair\n(genderless!)", "#fee")
box(31, 24, 10, 6, "Powerpole\nPP15/45 pair\n(genderless!)", "#fee")
fuse(48, 75, "10 A"); fuse(48, 27, "10 A"); fuse(30, 51, "10 A\nmain")
box(56, 40, 14, 22, "+ / - BUS\n2 + 2 WAGO\n221-415\n10.0-14.6 V", "#ffe")
wire([(21, 75), (23.5, 75)], RED); wire([(28.5, 75), (31, 75)], RED, label="14 AWG"); wire([(41, 75), (45.5, 75)], RED, label="14 AWG")
wire([(50.5, 75), (63, 75), (63, 62.5)], RED, label="14 AWG")
wire([(21, 27), (23.5, 27)], RED); wire([(28.5, 27), (31, 27)], RED); wire([(41, 27), (45.5, 27)], RED)
wire([(50.5, 27), (63, 27), (63, 39.5)], RED, label="14 AWG")
wire([(21, 51), (27.5, 51)], RED, label="18 AWG"); wire([(32.5, 51), (55.5, 51)], RED, label="18 AWG")
ax.text(4, 40, "pack side: fuse at the brick, 18 AWG then 14 AWG\nA side: FHAC0001ZXJ holders have 16 AWG pigtails", fontsize=6.5)
# loads
fuse(78, 82, "10 A"); fuse(78, 51, "5 A")
box(85, 76, 18, 12, "Boost  RSDW60F-24\n9-36 V in, 24 V 2.5 A\n(backup TEN 60-2415WIN)\npin3 R.C: open=ON, short=OFF", "#efe")
box(85, 44, 18, 13, "Witty Pi 5 HAT+\nVIN 6-30 V (KF350)\nbuck 5 V 5 A to Pi\nI2C only (GPIO2/3), 0x51", "#efe")
box(112, 44, 18, 13, "Pi 5 + NVMe Base + SSD\nGPIO8 (default pull-UP)\n-> Relay 3 Click CS = RE2", "#efe")
box(112, 76, 18, 12, "Starlink Mini\n12-48 V, 60 W\nDC barrel 5.5 x 2.5 (measure)", "#eee")
box(112, 18, 18, 14, "Relay 3 Click (5 V coil, 0.4 W)\nRE2 MOSFET: GPIO HIGH = coil ON\nSPDT: NC = R.C to -Vin", "#fde")
box(85, 18, 18, 10, "IP67 momentary switch\n-> Witty Pi P2 SWITCH/GND\nLED ring 12 V (P2 LED is 3.3 V)", "#eee")
wire([(70, 58), (74, 58), (74, 82), (75.5, 82)], RED, label="16 AWG")
wire([(80.5, 82), (85, 82)], RED)
wire([(103, 82), (112, 82)], RED, label="18 AWG 24 V (unfused; OLP)")
wire([(70, 51), (75.5, 51)], RED, label="18 AWG"); wire([(80.5, 51), (85, 51)], RED)
wire([(103, 50), (112, 50)], GRN, label="40-pin stack")
wire([(121, 44), (121, 32)], BLU, ls="--", label="jumpers: 5 V, GND, GPIO8")
wire([(112, 25), (106, 25), (106, 70), (94, 70), (94, 76)], BLU, ls="--", label="22 AWG: NC contact R.C <-> -Vin", lp=0.4)
wire([(94, 28), (94, 44)], BLU, ls="--")
# truth table
tt = ("Starlink state with rev10 wiring (coil ON = boost ON):\n"
      "  Pi powered off by Witty Pi  -> no 5 V on Click -> NC closed -> Starlink OFF\n"
      "  Pi booting (GPIO8 pull-up)  -> coil may energise (Click gate pull-down unverified) -> Starlink may turn ON\n"
      "  SPARROW script unchanged     -> writes LOW for ON -> coil OFF -> Starlink OFF (inverted)\n"
      "  Pi hung / kernel crash       -> GPIO keeps last level -> Starlink keeps last state (stays ON if it was ON)\n"
      "  script exit (GPIO.cleanup) -> pin becomes input with pull-up -> coil likely ON -> Starlink ON")
ax.text(2, 2, tt, fontsize=7.2, family="monospace", va="bottom", bbox=dict(fc="#fff8e8", ec="#a60"))
fig.savefig(OUT / "schematic_rev10.svg"); fig.savefig(OUT / "schematic_rev10.png", dpi=110)
print("ok")
