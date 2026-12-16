#!/usr/bin/env python3
"""Figures 1-3 of the manuscript, drawn at the journal text width (5.46 in) so that
fonts print at their nominal size (7-8.5 pt).

    python3 make_figures.py OUTDIR

Figure 1: UCA architecture (three scored tools; exposure and integrity reported separately).
Figure 2: FABRIC slice topology.
Figure 3: component scores at the three hardening levels (Table 5 values).
"""
import os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.lines import Line2D

W = 5.46  # \textwidth of the MDPI template, inches
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.linewidth": 0.6,
    "pdf.fonttype": 42, "ps.fonttype": 42,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.labelsize": 7.5, "ytick.labelsize": 8,
})
INK, INK2, RULE = "#191919", "#555555", "#d0d0d0"
BLUE = ("#e9f1fc", "#2370cd")    # scored
TEAL = ("#e3f4f0", "#00806a")    # network exposure
ORNG = ("#fdeee5", "#c4561c")    # file integrity
GREY = ("#f1f1f1", "#555555")
LEVELS = ["Reverted baseline", "Partial hardening", "Full hardening"]
LEVEL_COL = ["#84b9f3", "#257de0", "#0f4a96"]   # ordinal blue ramp, validated
LEVEL_MK = ["o", "s", "D"]


def save(fig, out, name):
    fig.savefig(os.path.join(out, name + ".pdf"), bbox_inches="tight", pad_inches=0.02)
    fig.savefig(os.path.join(out, name + ".png"), dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# ---------------------------------------------------------------- shared diagram helpers
def mkbox(ax, x, y, w, h, title, sub="", c=BLUE, fs=7.6, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.0",
                                fc=c[0], ec=c[1], lw=0.9))
    dy = 1.15 if sub else 0
    ax.text(x + w / 2, y + h / 2 + dy, title, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color=INK)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 1.35, sub, ha="center", va="center", fontsize=fs - 1.1, color=INK2)


def line(ax, xs, ys, color=INK2, lw=0.8, ls="-"):
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, solid_capstyle="butt", zorder=1)


def arrow(ax, x1, y1, x2, y2, color=INK2, lw=0.8, ls="-", rad=0.0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), zorder=2,
                arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.22", lw=lw, color=color,
                                ls=ls, shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}"))


# ---------------------------------------------------------------- Figure 1
def figure1(out):
    fig = plt.figure(figsize=(W, 3.15)); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100); ax.set_ylim(0, 57.5); ax.axis("off")
    FX, FW, TX, TW, MX, DX = 17.5, 33.5, 19.5, 29.5, 52.0, 55.0

    def frame(y, h, label, c):
        ax.add_patch(FancyBboxPatch((FX, y), FW, h, boxstyle="round,pad=0,rounding_size=1.2",
                                    fc="none", ec=c[1], lw=0.6, ls=(0, (3, 2))))
        ax.text(FX + 1.2, y + h - 1.9, label, ha="left", va="center", fontsize=6.6, style="italic", color=c[1])

    frame(32.0, 25.0, "Scored: configuration compliance", BLUE)
    frame(18.3, 12.7, "Reported separately: network exposure", TEAL)
    frame(0.5, 16.8, "Reported separately: file integrity", ORNG)

    mkbox(ax, 0.3, 24.0, 13.2, 9, "Target host", "Ubuntu 22.04", c=GREY)
    tools = [
        ("Lynis", "Hardening Index; w = 0.20", 46.8, BLUE),
        ("OpenSCAP Standard", "Standard profile; w = 0.15", 40.3, BLUE),
        ("OpenSCAP CIS", "CIS Level 1 Server; w = 0.20", 33.8, BLUE),
        ("nmap (scanner node)", "open ports, NSE findings, firewall", 20.0, TEAL),
        ("AIDE", "added, removed, changed entries", 8.0, ORNG),
        ("Tripwire", "policy violations", 2.0, ORNG),
    ]
    th = 5.2
    ys = [y + th / 2 for _, _, y, _ in tools]
    line(ax, [13.5, 15.5], [28.5, 28.5]); line(ax, [15.5, 15.5], [min(ys), max(ys)])
    for t, s_, y, c in tools:
        mkbox(ax, TX, y, TW, th, t, s_, c=c)
        arrow(ax, 15.5, y + th / 2, TX, y + th / 2)
    xe = TX + TW

    for k in range(3):
        line(ax, [xe, MX], [ys[k], ys[k]])
    line(ax, [MX, MX], [ys[2], ys[0]]); arrow(ax, MX, ys[1], DX, ys[1], color=BLUE[1])
    mkbox(ax, DX, ys[1] - 5, 13.0, 10, "Normalize", "each to 0-100", c=GREY)
    arrow(ax, DX + 13.0, ys[1], 70.5, ys[1], color=BLUE[1])
    mkbox(ax, 70.5, ys[1] - 5, 16.0, 10, "Weighted sum", "divided by 0.55", c=GREY)
    arrow(ax, 86.5, ys[1], 89.0, ys[1], color=BLUE[1])
    ax.add_patch(FancyBboxPatch((89.0, ys[1] - 6), 10.5, 12, boxstyle="round,pad=0,rounding_size=1.0",
                                fc=BLUE[1], ec=BLUE[1], lw=0.9))
    ax.text(94.25, ys[1] + 1.6, "UCA", ha="center", va="center", fontsize=10, fontweight="bold", color="white")
    ax.text(94.25, ys[1] - 2.3, "0-100", ha="center", va="center", fontsize=7, color="white")

    arrow(ax, xe, ys[3], DX, ys[3], color=TEAL[1])
    mkbox(ax, DX, ys[3] - 4, 44.5, 8, "Exposure observations",
          "ports and findings for each state; not scored", c=TEAL)

    line(ax, [xe, MX], [ys[4], ys[4]], color=ORNG[1]); line(ax, [xe, MX], [ys[5], ys[5]], color=ORNG[1])
    line(ax, [MX, MX], [ys[5], ys[4]], color=ORNG[1])
    yi = (ys[4] + ys[5]) / 2
    arrow(ax, MX, yi, DX, yi, color=ORNG[1])
    mkbox(ax, DX, yi - 4, 44.5, 8, "Integrity findings, reviewed as alerts",
          "raw reports after re-initialization; not scored", c=ORNG)
    save(fig, out, "Figure1_UCA_Architecture_R2")


# ---------------------------------------------------------------- Figure 2
def figure2(out):
    fig = plt.figure(figsize=(W, 2.75)); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100); ax.set_ylim(0, 50); ax.axis("off")
    PURP = ("#f0ecfc", "#6a4ce2"); RED = ("#fdecec", "#c62f30"); GRN = ("#e6f4e8", "#1f7a2e")

    # bridge as a vertical bus
    bx = 46
    ax.add_patch(FancyBboxPatch((bx - 1.6, 4), 3.2, 40, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=GREY[0], ec=GREY[1], lw=0.9))
    ax.text(bx, 47.3, "Experiment network", ha="center", fontsize=7.6, fontweight="bold", color=INK)
    ax.text(bx, 1.0, "L2 bridge, 10.10.1.0/24", ha="center", fontsize=6.8, color=INK2)

    # scanner on the left
    mkbox(ax, 2, 19, 25, 11, "Scanner node", "10.10.1.100", c=RED)
    ax.text(14.5, 16.2, "runs nmap with NSE scripts\nagainst the three hosts", ha="center", va="top",
            fontsize=6.6, color=INK2, linespacing=1.25)
    line(ax, [27, bx - 1.6], [24.5, 24.5], color=INK2, lw=1.0)

    nodes = [("Target node", "10.10.1.3", "Progressive hardening,\nfive runs", 36, GRN),
             ("Web node", "10.10.1.1", "Case Study 1 (Apache);\ntraceability run", 20.5, BLUE),
             ("DVWA node", "10.10.1.4", "Case Study 2 (DVWA)", 5, PURP)]
    for t, ip, role, y, c in nodes:
        mkbox(ax, 60, y, 22, 9, t, ip, c=c)
        line(ax, [bx + 1.6, 60], [y + 4.5, y + 4.5], color=INK2, lw=1.0)
        ax.text(83.5, y + 4.5, role, ha="left", va="center", fontsize=6.6, color=INK2, linespacing=1.25)
        # scan path: dashed, drawn just above the link
        arrow(ax, 27, 26.5 if y > 20 else (24.5 if y > 10 else 22.5), 60, y + 6.4 if y > 10 else y + 2.6,
              color=RED[1], lw=0.8, ls=(0, (3, 2)), rad=0.0)

    handles = [Line2D([], [], color=INK2, lw=1.0, label="Layer 2 link"),
               Line2D([], [], color=RED[1], lw=0.8, ls=(0, (3, 2)), label="nmap NSE scan")]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.0, 1.02), frameon=False, fontsize=6.8,
              handlelength=2.4, ncol=1)
    ax.text(2, 41.0, "All nodes: Ubuntu 22.04 LTS,\nFABRIC MAX site", ha="left", va="top", fontsize=6.6,
            color=INK2, linespacing=1.25)
    save(fig, out, "Figure2_FABRIC_Topology_R2")


# ---------------------------------------------------------------- Figure 3
SCORED = [  # name, (baseline, partial, full)
    ("Lynis", (64.0, 65.0, 70.0)),
    ("OpenSCAP Standard", (68.2, 70.5, 77.3)),
    ("OpenSCAP CIS", (58.8, 59.7, 67.5)),
    ("UCA indicator", (63.25, 64.57, 71.08)),
]
OBSERVED = [  # name, means, 95% half-widths (five runs)
    ("Network exposure score", (97.0, 100.0, 100.0), (0, 0, 0)),
    ("AIDE score", (86.08, 84.44, 80.72), (0.55, 0.46, 0.22)),
    ("Tripwire score", (100.0, 100.0, 99.8), (0, 0, 0)),
]


def dotrow(ax, y, vals, errs=None, big=False):
    ax.plot([min(vals), max(vals)], [y, y], color=RULE, lw=1.6, zorder=1, solid_capstyle="round")
    for i, v in enumerate(vals):
        if errs and errs[i]:
            ax.errorbar(v, y, xerr=errs[i], fmt="none", ecolor=INK2, elinewidth=0.7, capsize=2, zorder=2)
        ax.scatter(v, y, s=34 if big else 26, marker=LEVEL_MK[i], color=LEVEL_COL[i], edgecolor="white",
                   linewidth=0.8, zorder=3)


def figure3(out):
    fig = plt.figure(figsize=(W, 2.6))
    a = fig.add_axes([0.235, 0.20, 0.34, 0.62]); b = fig.add_axes([0.785, 0.20, 0.205, 0.62])
    # (a) scored
    ya = [3.6, 2.6, 1.6, 0.25]
    for (n, v), y in zip(SCORED, ya):
        dotrow(a, y, v, big=(n == "UCA indicator"))
        if n == "UCA indicator":
            a.text(v[0] - 0.8, y, f"{v[0]:.2f}", ha="right", va="center", fontsize=7, color=INK)
            a.text(v[2] + 0.8, y, f"{v[2]:.2f}", ha="left", va="center", fontsize=7, color=INK)
    a.axhline(0.95, color=RULE, lw=0.6)
    a.set_yticks(ya, [n for n, _ in SCORED])
    a.get_yticklabels()[-1].set_fontweight("bold")
    a.set_xlim(54, 80); a.set_xticks([55, 60, 65, 70, 75, 80]); a.set_ylim(-0.35, 4.15)
    a.set_title("(a) Scored components and indicator", fontsize=8, loc="right", color=INK)
    # (b) observed
    yb = [3.6, 2.6, 1.6]
    for (n, v, e), y in zip(OBSERVED, yb):
        dotrow(b, y, v, errs=e)
    b.set_yticks(yb, ["Network exposure", "AIDE", "Tripwire"])
    b.set_xlim(78, 102); b.set_xticks([80, 90, 100]); b.set_ylim(-0.35, 4.15)
    b.set_title("(b) Not scored", fontsize=8, loc="right", color=INK)
    for ax in (a, b):
        ax.grid(axis="x", color="#ececec", lw=0.6); ax.set_axisbelow(True)
        for sp in ("top", "left", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(axis="y", length=0)
    fig.text(0.6, 0.065, "Score (0-100). The horizontal axes do not start at zero.", ha="center",
             fontsize=7, color=INK2)
    handles = [Line2D([], [], ls="", marker=m, color=c, markeredgecolor="white", markersize=6.5, label=l)
               for m, c, l in zip(LEVEL_MK, LEVEL_COL, LEVELS)]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.6, 1.0), ncol=3, frameon=False,
               fontsize=7.4, handletextpad=0.3, columnspacing=1.6)
    save(fig, out, "Figure3_Scores_R2")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    figure1(out); figure2(out); figure3(out)
    print("written to", out)
