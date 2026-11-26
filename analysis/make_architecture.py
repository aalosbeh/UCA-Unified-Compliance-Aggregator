#!/usr/bin/env python3
"""Figure 1: UCA architecture. Three scored compliance tools; network exposure and
file integrity are reported as separate observation channels."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
fig, ax = plt.subplots(figsize=(9.0, 4.9))
ax.set_xlim(0, 100); ax.set_ylim(0, 56); ax.axis("off")
BLUE = ("#e8eef8", "#3b5b92"); ORNG = ("#fdf0dc", "#b07d2b"); TEAL = ("#e3f2ef", "#2f7f73"); GREY = ("#eeeeee", "#555555")

def box(x, y, w, h, title, sub="", c=BLUE, fs=8.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=c[0], ec=c[1], lw=1.2))
    ax.text(x + w/2, y + h/2 + (1.2 if sub else 0), title, ha="center", va="center", fontsize=fs, fontweight="bold")
    if sub: ax.text(x + w/2, y + h/2 - 1.5, sub, ha="center", va="center", fontsize=fs - 1.2)

def frame(y, h, label, c):
    ax.add_patch(FancyBboxPatch((17, y), 34, h, boxstyle="round,pad=0.3,rounding_size=1.5", fc="white", ec=c[1], lw=0.8, ls="--"))
    ax.text(34, y + h - 1.6, label, ha="center", fontsize=8.3, style="italic", color=c[1])

def arrow(x1, y1, x2, y2, color="#333333"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", lw=1.0, color=color, shrinkA=0, shrinkB=0))

frame(32.5, 22.5, "Scored: configuration compliance", BLUE)
frame(18.0, 12.5, "Reported separately: network exposure", TEAL)
frame(0.8, 15.5, "Reported separately: file integrity", ORNG)
box(1, 24, 12, 10, "Target host", "Ubuntu 22.04", c=GREY, fs=9)

for t, s, y in [("Lynis", "Hardening Index, w = 0.20", 46.0),
                ("OpenSCAP Standard", "Standard profile, w = 0.15", 40.0),
                ("OpenSCAP CIS", "CIS L1 Server, w = 0.20", 34.0)]:
    box(20, y, 28, 4.6, t, s); arrow(13, 29.5, 20, y + 2.3); arrow(48, y + 2.3, 57, 41)
box(20, 20.0, 28, 6.0, "nmap from scanner node", "open ports, NSE findings, firewall", c=TEAL)
arrow(13, 28.5, 20, 23.0); arrow(48, 23.0, 57, 23.0, TEAL[1])
for t, s, y in [("AIDE", "added / removed / changed entries", 8.6), ("Tripwire", "policy violations", 2.4)]:
    box(20, y, 28, 4.2, t, s, c=ORNG); arrow(13, 27.5, 20, y + 2.1); arrow(48, y + 2.1, 57, 7.0, ORNG[1])

box(57, 36, 13, 10, "Normalization", "each to 0-100", c=GREY)
arrow(70, 41, 74, 41)
box(74, 36, 11, 10, "Weighted", "sum / 0.55", c=GREY)
arrow(85, 41, 88.5, 41)
box(88.5, 35, 10.5, 12, "UCA", "0-100", c=("#d9ead3", "#5b8c3a"), fs=11)
box(57, 19.5, 42, 7, "Exposure observations", "ports and findings per state, not scored", c=TEAL)
box(57, 3.5, 42, 7, "Integrity findings reviewed as alerts", "raw reports, after baseline re-initialization", c=ORNG)

fig.tight_layout()
out = sys.argv[1] if len(sys.argv) > 1 else "Figure1_UCA_Architecture_R2.pdf"
fig.savefig(out, bbox_inches="tight"); fig.savefig(out.replace(".pdf", ".png"), dpi=200, bbox_inches="tight")
print("wrote", out)
