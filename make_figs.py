import json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon, Circle
from matplotlib.lines import Line2D

# ---- one visual system for the three figures -------------------------------------------------
INK, MUTED, RULE, GRID = "#1a1a1a", "#5f6368", "#9aa0a6", "#e6e8eb"
BLUE, BLUE_T = "#257de0", "#e8f1fc"        # BCC / receiver
RED, RED_T = "#c8452e", "#fbebe7"          # failure / abstention
AMBER, AMBER_E = "#f2a600", "#9c6b00"      # static split
GREY_T = "#f2f3f5"
W = 3.15                                    # column width in inches
plt.rcParams.update({
    "font.family": "Inter", "font.size": 7, "axes.linewidth": 0.6, "text.color": INK,
    "axes.edgecolor": RULE, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
    "mathtext.fontset": "custom", "mathtext.rm": "Inter", "mathtext.it": "Inter:italic",
    "mathtext.bf": "Inter:bold", "mathtext.fallback": "stixsans", "savefig.dpi": 600,
    "svg.fonttype": "path", "pdf.fonttype": 42,
})
r = json.load(open("results.json")); ALPHA = r["alpha"]; T = 1 - ALPHA

def save(fig, stem):
    """Vector (SVG, PDF) for print and a 600 dpi PNG for screens."""
    for ext in ("svg", "pdf", "png"):
        fig.savefig(f"{stem}.{ext}", metadata={"Date": None} if ext == "svg" else ({"CreationDate": None} if ext == "pdf" else None))
    plt.close(fig)

names = list(r["scen"].keys())
short = ["U0", "U1", "U2", "U3", "U4", "U5", "U6"]

# ---------- Fig 1: the protocol ----------
H1 = 2.18
fig = plt.figure(figsize=(W, H1)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H1); ax.axis("off")
def rbox(x0, x1, y0, y1, fc, ec, lw=0.7, ls="-", z=2, rs=0.045):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle=f"round,pad=0,rounding_size={rs}", fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))
def arrow(p, q, col=INK, lw=0.8, z=3):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=6.5, lw=lw, color=col, shrinkA=0, shrinkB=0, zorder=z))
def lines(x, y, rows, dy=0.105, ha="center"):
    for i, (t, kw) in enumerate(rows):
        ax.text(x, y - i * dy, t, ha=ha, va="center", zorder=5, **kw)
B7 = dict(fontsize=7, fontweight="bold"); N63 = dict(fontsize=6.3); M6 = dict(fontsize=6.2, color=MUTED)
# agents
rbox(0.02, 1.00, 1.66, 2.16, GREY_T, MUTED)
lines(0.51, 2.045, [("Agent 1", B7), ("triage rApp", N63), (r"certified at $\alpha_1$", N63)])
rbox(2.15, 3.13, 1.66, 2.16, BLUE_T, BLUE)
lines(2.64, 2.045, [("Agent 2", B7), ("localisation xApp", N63), (r"stored scores, $n_2$", N63)])
# the certificate travelling between them
arrow((1.00, 1.84), (2.15, 1.84))
rbox(1.10, 2.05, 1.93, 2.13, "white", INK, lw=0.6)
ax.text(1.575, 2.03, r"$m_1=(S_1,\ \alpha_1,\ n_1,\ e_1)$", ha="center", va="center", fontsize=6.3, zorder=5)
ax.text(1.575, 1.75, "certificate", ha="center", va="center", fontsize=6.2, color=MUTED, style="italic")
# zoom into the receiver
ax.add_patch(Polygon([(2.15, 1.66), (3.13, 1.66), (3.13, 1.53), (0.02, 1.53)], closed=True, fc=BLUE_T, ec="none", alpha=0.55, zorder=1))
rbox(0.02, 3.13, 0.60, 1.53, "white", BLUE, lw=0.7, ls=(0, (3, 2)), z=1, rs=0.06)
ax.text(0.10, 1.435, "BCC receiver: what Agent 2 does with the certificate", ha="left", va="center", fontsize=6.3, fontweight="bold", color=BLUE, zorder=5)
steps = [(0.08, 0.95, "Add budgets", r"$A=\sum_{k<K}\alpha_k$", None),
         (1.04, 1.94, "Check", r"$A\leq\alpha$, epoch $e_k$", "accepted?"),
         (2.16, 3.07, "Recompute", r"$\hat{q}_K$ at $\alpha_K=\alpha-A$", r"full set if $\alpha_K<1/(n_K+1)$")]
for i, (x0, x1, t, l1, l2) in enumerate(steps):
    rbox(x0, x1, 0.70, 1.32, "white", INK, lw=0.6)
    ax.add_patch(Circle((x0 + 0.105, 1.225), 0.062, fc=BLUE, ec="none", zorder=5))
    ax.text(x0 + 0.105, 1.222, str(i + 1), ha="center", va="center", fontsize=6.2, color="white", fontweight="bold", zorder=6)
    ax.text(x0 + 0.205, 1.222, t, ha="left", va="center", fontsize=6.6, fontweight="bold", zorder=5)
    xc = (x0 + x1) / 2
    if l2 is None: ax.text(xc, 0.93, l1, ha="center", va="center", fontsize=6.3, zorder=5)
    else:
        ax.text(xc, 1.02, l1, ha="center", va="center", fontsize=6.3, zorder=5)
        ax.text(xc, 0.85, l2, ha="center", va="center", fontsize=6.3 if i == 1 else 5.6, color=INK if i == 1 else MUTED, zorder=5)
arrow((0.95, 1.01), (1.04, 1.01)); arrow((1.94, 1.01), (2.16, 1.01), col=BLUE)
ax.text(2.045, 1.085, "yes", ha="center", va="center", fontsize=6.2, color=BLUE)
# outcomes
arrow((1.49, 0.70), (1.49, 0.47), col=RED); ax.text(1.54, 0.537, "no", ha="left", va="center", fontsize=6.2, color=RED, zorder=6)
rbox(0.08, 1.94, 0.05, 0.47, RED_T, RED)
lines(1.01, 0.315, [("Abstain and escalate to the operator", dict(fontsize=6.6, fontweight="bold", color=RED)), ("no set is certified", M6)], dy=0.12)
arrow((2.615, 0.70), (2.615, 0.47), col=BLUE)
rbox(2.16, 3.07, 0.05, 0.47, BLUE, BLUE)
lines(2.615, 0.315, [(r"Chain set $S$", dict(fontsize=6.6, fontweight="bold", color="white")), (r"$\Pr[Y\notin S]\leq\alpha$", dict(fontsize=6.6, color="white"))], dy=0.12)
save(fig, "fig1_architecture")

# ---------- Fig 2: coverage after upstream replacement (one line per agent, no bars) ----------
H2 = 2.16
desc = ["reference", "higher budget", "higher budget", "new model", "whole budget", "stress test", "over budget"]
fig = plt.figure(figsize=(W, H2)); ax = fig.add_axes([0.375, 0.16, 0.605, 0.685])
x0, x1 = 0.830, 0.926
ax.axvspan(x0, T, color=RED_T, lw=0, zorder=0)
ax.axvline(T, color=INK, lw=0.7, zorder=2)
for i, n in enumerate(names):
    S = r["scen"][n]
    # the four chains are dodged vertically inside each row, so equal values never hide each other
    vals = [S[m]["cov"]["mean"] for m in ("frozen", "static", "recal", "BCC") if S[m]]
    ax.plot([min(vals), max(vals)], [i, i], color=GRID, lw=2.6, zorder=1, solid_capstyle="round")
    DY = {"frozen": -0.17, "BCC": -0.17, "static": 0.17, "recal": 0.17}   # two lanes; no two markers in a lane coincide
    ax.plot(S["frozen"]["cov"]["mean"], i + DY["frozen"], "s", ms=4.0, color=RED, mec="white", mew=0.5, zorder=3)
    ax.plot(S["static"]["cov"]["mean"], i + DY["static"], "D", ms=3.3, color=AMBER, mec=AMBER_E, mew=0.5, zorder=4)
    ax.plot(S["recal"]["cov"]["mean"], i + DY["recal"], "^", ms=4.6, mfc="white", mec=INK, mew=0.7, zorder=5)
    if S["BCC"]: ax.plot(S["BCC"]["cov"]["mean"], i + DY["BCC"], "o", ms=5.0, color=BLUE, mec="white", mew=0.5, zorder=6)
    else:
        ax.plot(T + 0.0045, i + DY["BCC"], "o", ms=4.6, mfc="white", mec=BLUE, mew=0.9, zorder=6)
        ax.text(T + 0.0085, i + DY["BCC"], "abstains", fontsize=6.3, color=BLUE, va="center", ha="left", fontweight="bold")
    ax.text(-0.60, i, short[i], transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=7, fontweight="bold")
    ax.text(-0.475, i, desc[i], transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=6.4, color=MUTED)
    ax.text(-0.035, i, f"{S['alpha1']:.2f}", transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=6.6)
ax.text(-0.60, -0.92, "Agent 1", transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=6.4, fontweight="bold")
ax.text(-0.035, -0.92, r"$\alpha_1$", transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7)
ax.text(T - 0.0015, 6.78, "below target", fontsize=6.2, color=RED, ha="right", va="center")
ax.text(T + 0.0015, 6.78, "target met", fontsize=6.2, color=MUTED, ha="left", va="center")
ax.set_ylim(7.08, -0.55); ax.set_xlim(x0, x1); ax.set_yticks([])
ax.set_xticks([0.84, 0.86, 0.88, 0.90, 0.92]); ax.set_xticklabels(["0.84", "0.86", "0.88", "0.90", "0.92"])
ax.tick_params(axis="x", labelsize=6.6, length=2, width=0.5, pad=2)
ax.set_xlabel("End-to-end coverage of the faulty cell", fontsize=7, labelpad=2)
for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
hd = [Line2D([], [], marker="s", ls="", ms=4.0, color=RED, mec="white", mew=0.5, label="Frozen joint"),
      Line2D([], [], marker="D", ls="", ms=3.3, color=AMBER, mec=AMBER_E, mew=0.5, label="Static split"),
      Line2D([], [], marker="^", ls="", ms=4.6, mfc="white", mec=INK, mew=0.7, label="Oracle recalibration"),
      Line2D([], [], marker="o", ls="", ms=5.0, color=BLUE, mec="white", mew=0.5, label="BCC")]
fig.legend(handles=hd, loc="upper center", bbox_to_anchor=(0.5, 1.005), ncol=4, frameon=False, fontsize=6.4,
           handletextpad=0.1, columnspacing=0.9, borderpad=0.2)
save(fig, "fig2_coverage")

# ---------- Fig 3: triage budget, candidate cells against final set size ----------
H3 = 1.55
a = r["alloc"]; ks = sorted(a, key=float)
x = np.array([a[k]["size"]["mean"] for k in ks]); y = np.array([5 * a[k]["clusters"] for k in ks]); al = np.array([float(k) for k in ks])
fig = plt.figure(figsize=(W, H3)); ax = fig.add_axes([0.135, 0.215, 0.845, 0.755])
lo, hi = int(np.where(np.isclose(al, 0.01))[0][0]), int(np.where(np.isclose(al, 0.02))[0][0])
ax.axvspan(x[lo], x[hi], color=BLUE_T, lw=0, zorder=0)
ax.text((x[lo] + x[hi]) / 2, 4.5, "triage budget\n10–20% of " + r"$\alpha$", ha="center", va="bottom", fontsize=6.2, color=BLUE, linespacing=1.1)
ax.plot(x, y, "-", lw=1.3, color=BLUE, zorder=2, solid_capstyle="round")
ax.plot(x, y, "o", ms=3.2, color="white", mec=BLUE, mew=0.9, zorder=3)
key = [0, hi, len(ks) - 1]
ax.plot(x[key], y[key], "o", ms=4.6, color=BLUE, mec="white", mew=0.6, zorder=4)
ax.annotate(r"$\alpha_1=0$" + f"\n{y[0]:.0f} candidates, {x[0]:.2f} cells", (x[0], y[0]), xytext=(9, -1), textcoords="offset points", fontsize=6.3, va="center", ha="left", linespacing=1.15)
ax.annotate(r"$\alpha_1=0.02$" + f"\n{100 * (1 - y[hi] / y[0]):.0f}% fewer candidates,\n{100 * (x[hi] / x[0] - 1):.0f}% larger set", (x[hi], y[hi]), xytext=(20, 15), textcoords="offset points", fontsize=6.3, va="center", ha="left", linespacing=1.15,
            arrowprops=dict(arrowstyle="-", lw=0.5, color=MUTED, shrinkA=1, shrinkB=3))
ax.annotate(r"$\alpha_1=0.09$" + f"\n{y[-1]:.1f} candidates, {x[-1]:.2f} cells", (x[-1], y[-1]), xytext=(0, 8), textcoords="offset points", fontsize=6.3, va="bottom", ha="right", linespacing=1.15, bbox=dict(fc="white", ec="none", pad=0.8))
ax.set_xlabel("Mean final set size (cells)", fontsize=7, labelpad=2); ax.set_ylabel("Candidate cells for Agent 2", fontsize=6.7, labelpad=3)
ax.set_xlim(2.35, 5.35); ax.set_ylim(4, 22); ax.set_yticks([5, 10, 15, 20]); ax.set_xticks([2.5, 3.0, 3.5, 4.0, 4.5, 5.0])
ax.tick_params(labelsize=6.6, length=2, width=0.5, pad=2); ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
save(fig, "fig3_tradeoff")

# ---------- numbers for text ----------
S = r["scen"]; g = lambda n, m, f: S[n][m][f]
out = {}
for n, s in zip(names, short):
    out[s] = {"a1": S[n]["alpha1"]}
    for m in ("BCC", "frozen", "recal", "static"):
        d = S[n][m]
        out[s][m] = None if d is None else {"cov": d["cov"]["mean"], "se": d["cov"]["se"], "size": d["size"]["mean"], "fb": d["cov"]["frac_below"]}
out["alloc"] = {k: {"size": a[k]["size"]["mean"], "cells": 5 * a[k]["clusters"], "cov": a[k]["cov"]["mean"]} for k in ks}
json.dump(out, open("numbers.json", "w"), indent=1)
for s in short:
    o = out[s]; print(s, o["a1"], {m: (None if o[m] is None else (round(o[m]["cov"], 4), round(o[m]["size"], 2))) for m in ("BCC", "frozen", "recal", "static")})
print("price of modularity (BCC/recal size):", {s: round(out[s]["BCC"]["size"] / out[s]["recal"]["size"], 3) for s in short if out[s]["BCC"]})
a0 = out["alloc"]["0.0"]; a2 = out["alloc"]["0.02"]; a1 = out["alloc"]["0.01"]
print("candidate cells at 0:", a0["cells"], "at 0.02:", a2["cells"], "reduction", 1 - a2["cells"] / a0["cells"], "size inc", a2["size"] / a0["size"] - 1)
print("0.01:", 1 - a1["cells"] / a0["cells"], a1["size"] / a0["size"] - 1)
