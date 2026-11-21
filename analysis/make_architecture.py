#!/usr/bin/env python3
"""Figure 1 (Round 2): UCA architecture. Scored components vs. separate integrity channel."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
fig, ax = plt.subplots(figsize=(9.0, 4.6))
ax.set_xlim(0, 100); ax.set_ylim(0, 52); ax.axis("off")

def box(x, y, w, h, title, sub="", fc="#e8eef8", ec="#3b5b92", bold=True, fs=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                fc=fc, ec=ec, lw=1.2))
    ax.text(x + w/2, y + h/2 + (1.3 if sub else 0), title, ha="center", va="center",
            fontsize=fs, fontweight="bold" if bold else "normal")
    if sub:
        ax.text(x + w/2, y + h/2 - 1.6, sub, ha="center", va="center", fontsize=fs-1.2)

def arrow(x1, y1, x2, y2, color="#333333", ls="-"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=1.0, color=color, linestyle=ls,
                                shrinkA=0, shrinkB=0))

# region frames
ax.add_patch(FancyBboxPatch((17, 18.5), 34, 32, boxstyle="round,pad=0.3,rounding_size=1.5",
                            fc="#f7f9fc", ec="#9aa9c2", lw=0.8, ls="--"))
ax.text(34, 49.2, "Scored components", ha="center", fontsize=8.5, style="italic", color="#3b5b92")
ax.add_patch(FancyBboxPatch((17, 1.0), 34, 14.5, boxstyle="round,pad=0.3,rounding_size=1.5",
                            fc="#fbf6ef", ec="#c9a26b", lw=0.8, ls="--"))
ax.text(34, 14.0, "Integrity channel (not scored)", ha="center", fontsize=8.5, style="italic", color="#8a5a14")

box(1, 21, 12, 10, "Target host", "Ubuntu 22.04", fc="#eeeeee", ec="#555555")

tools = [("Lynis", "Hardening Index, w = 0.20", 42.0),
         ("OpenSCAP Standard", "Standard profile, w = 0.15", 34.5),
         ("OpenSCAP CIS", "CIS L1 Server, w = 0.20", 27.0),
         ("Network exposure", "nmap NSE from scanner, w = 0.15", 19.5)]
for t, s, y in tools:
    box(20, y, 28, 5.6, t, s, fs=8.6)
    arrow(13, 26, 20, y + 2.8)
    arrow(48, y + 2.8, 57, 31)

integ = [("AIDE", "added / removed / changed entries", 8.8), ("Tripwire", "policy violations", 2.0)]
for t, s, y in integ:
    box(20, y, 28, 4.0, t, s, fc="#fdf0dc", ec="#b07d2b", fs=8.6)
    arrow(13, 24, 20, y + 2.0)
    arrow(48, y + 2.0, 57, 6.5, color="#b07d2b")

box(57, 26, 15, 10, "Normalization", "each to 0-100", fc="#eeeeee", ec="#555555")
arrow(72, 31, 77, 31)
box(77, 26, 9, 10, "Weighted", "sum / 0.70", fc="#eeeeee", ec="#555555", fs=8.6)
arrow(86, 31, 89, 31)
box(89, 25, 10, 12, "UCA", "0-100", fc="#d9ead3", ec="#5b8c3a", fs=11)

box(57, 3, 42, 7, "Integrity findings reviewed as alerts",
    "raw reports, after baseline re-initialization", fc="#fdf0dc", ec="#b07d2b", fs=8.6)

fig.tight_layout()
out = sys.argv[1] if len(sys.argv) > 1 else "Figure1_UCA_Architecture_R2.pdf"
fig.savefig(out, bbox_inches="tight"); fig.savefig(out.replace(".pdf", ".png"), dpi=200, bbox_inches="tight")
print("wrote", out)
