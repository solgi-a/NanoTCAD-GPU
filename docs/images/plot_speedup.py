"""Draws speedup.png for the front page. Numbers: docs/full-reference.md,
"Measured on a Tesla T4". Usage: python3 plot_speedup.py"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# one color per material, the same in both groups
TUBE, RIBBON, TMD, USER = "#257de0", "#f47230", "#00b894", "#f2a600"
SILICON, GRAPHENE, SILICENE, MIXED = "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"

# label, lowest and highest measured speedup, color
GROUPS = [
    ("One transport solve, against one CPU thread (as in the original code)", [
        ("Carbon nanotube", 12, 12, TUBE),
        ("Graphene nanoribbon", 11, 11, RIBBON),
        ("Nanotube, mode space", 7.5, 7.5, TUBE),
        ("TMD flake", 4, 5, TMD),
        ("User Hamiltonian, 16 × 40", 3, 3, USER),
        ("Silicon nanowire", 2.7, 2.7, SILICON),
        ("Bilayer graphene flake", 1.9, 1.9, GRAPHENE)]),
    ("Complete simulation, against all CPU threads", [
        ("TMD transistor", 5.2, 5.2, TMD),
        ("Silicene transistor", 3.4, 4.1, SILICENE),
        ("Graphene transistor", 3.5, 3.9, GRAPHENE),
        ("Self-consistent nanotube, nanoribbon", 1.0, 1.3, MIXED)]),
]
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"

plt.rcParams["font.family"] = "DejaVu Sans"
fig, ax = plt.subplots(figsize=(8.6, 5.6), dpi=160)
y, ticks, names = 0, [], []
for title, rows in GROUPS:
    ax.text(0.0, y, title, transform=ax.get_yaxis_transform(), ha="left",
            va="center", color=INK, weight="bold", fontsize=10,
            bbox=dict(facecolor="white", edgecolor="none", pad=2), zorder=3)
    y += 1
    # a range is drawn to its middle
    for name, lo, hi, color in rows:
        ax.barh(y, (lo + hi) / 2, height=0.58, color=color, zorder=2)
        text = "%g×" % lo if lo == hi else "%s–%s×" % (lo, hi)
        ax.text((lo + hi) / 2 + 0.18, y, text, va="center", color=INK, fontsize=10, zorder=4)
        ticks.append(y)
        names.append(name)
        y += 1
    y += 0.4
ax.axvline(1, color=MUTED, lw=1.2, ls=(0, (6, 4)), zorder=1)
ax.text(1.12, y - 0.55, "1× = no change", color=MUTED, fontsize=9, va="center")
ax.set_yticks(ticks, names, color=INK, fontsize=10)
ax.set_ylim(y - 0.1, -0.6)
ax.set_xlim(0, 13.5)
ax.set_xticks(range(0, 13, 2), ["%d×" % v for v in range(0, 13, 2)], color=MUTED, fontsize=9)
ax.grid(axis="x", color=GRID, lw=0.8)
ax.set_axisbelow(True)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
fig.suptitle("Speedup with a Tesla T4 GPU and 2 CPU cores", x=0.02, ha="left",
             color=INK, weight="bold", fontsize=13)
fig.tight_layout(rect=(0, 0, 1, 0.98))
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "speedup.png"), facecolor="white")
