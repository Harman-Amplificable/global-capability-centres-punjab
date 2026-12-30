"""Draws every chart in the report from the CSV files in data/."""
import csv, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
BLUE, ORANGE, GREY = "#2a5bd7", "#e0692b", "#b9c0cc"
INK, MUTED, GRID = "#17202e", "#5b6675", "#e6e9ee"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 12,
                     "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED})

def rows(name):
    with open(ROOT / "data" / name, newline="") as f:
        return list(csv.DictReader(f))

def clean(ax, grid=None):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GREY)
    ax.tick_params(length=0)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=1)
        ax.set_axisbelow(True)

def save(fig, name):
    fig.savefig(ROOT / "charts" / name, dpi=200, facecolor="white", bbox_inches="tight", pad_inches=.15)
    plt.close(fig)

def bars(ax, labels, vals, fmt, color=BLUE, width=.5):
    b = ax.bar(labels, vals, color=color, width=width)
    for r, v in zip(b, vals):
        ax.annotate(fmt(v), (r.get_x() + r.get_width() / 2, v), xytext=(0, 5),
                    textcoords="offset points", ha="center", color=INK, weight="bold")
    ax.set_yticks([]); clean(ax); ax.set_ylim(0, max(vals) * 1.15)

# 1. Punjab departures
r = rows("student-departures-punjab.csv")
fig, ax = plt.subplots(figsize=(7.6, 3.4))
bars(ax, [x["year"] for x in r], [int(x["students"]) for x in r], lambda v: f"{v:,}")
save(fig, "punjab-student-departures.png")

# 2. India departures
r = rows("student-departures-india.csv")
fig, ax = plt.subplots(figsize=(7.6, 3.4))
bars(ax, [x["year"] for x in r], [int(x["students"]) / 1e5 for x in r], lambda v: f"{v:.1f}", width=.6)
save(fig, "india-student-departures.png")

# 3. Technical education
r = rows("technical-education-punjab.csv")
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.2), gridspec_kw={"wspace": .25})
for ax, m, t in zip(axs, ("approved seats", "technical colleges"), ("Approved seats", "Technical colleges")):
    q = [x for x in r if x["measure"] == m]
    bars(ax, [x["period"] for x in q], [int(x["value"]) for x in q], lambda v: f"{v:,}", color=[GREY, BLUE])
    ax.set_title(t, loc="left", fontsize=12, color=MUTED, pad=10)
save(fig, "technical-education.png")

# 4. Youth unemployment
r = rows("youth-unemployment.csv")
fig, ax = plt.subplots(figsize=(7.6, 3.5))
xs = range(len(r))
for key, c, lab in (("punjab_pct", BLUE, "Punjab"), ("india_pct", ORANGE, "India")):
    ys = [float(x[key]) for x in r]
    ax.plot(xs, ys, color=c, lw=2, marker="o", ms=8, mec="white", mew=2)
    for i in (0, len(ys) - 1):
        ax.annotate(f"{ys[i]:.1f}%", (i, ys[i]), xytext=(0, 10), textcoords="offset points", ha="center", weight="bold")
    ax.annotate(lab, (len(ys) - 1, ys[-1]), xytext=(26, 0), textcoords="offset points", va="center")
ax.set_xticks(list(xs), [x["period"] for x in r]); ax.set_ylim(0, 26); ax.set_xlim(-.3, 3.5)
ax.set_yticks([0, 10, 20], ["0", "10%", "20%"]); clean(ax, "y")
save(fig, "youth-unemployment.png")

# 5. Canada refusals
r = rows("canada-refusals.csv")
fig, ax = plt.subplots(figsize=(7.6, 2.1))
lab = {"2023-08": "August 2023", "2025-08": "August 2025"}
v = [int(x["indian_applications_refused_pct"]) for x in r]
ax.barh([lab[x["month"]] for x in r], [100] * 2, color="#eef1f5", height=.5)
ax.barh([lab[x["month"]] for x in r], v, color=BLUE, height=.5)
for i, n in enumerate(v):
    ax.annotate(f"{n}%", (n, i), xytext=(6, 0), textcoords="offset points", va="center", weight="bold")
ax.invert_yaxis(); ax.set_xticks([]); clean(ax); ax.spines["bottom"].set_visible(False); ax.set_xlim(0, 100)
save(fig, "canada-refusals.png")

# 6. GCC revenue
r = rows("gcc-india.csv")
fig, ax = plt.subplots(figsize=(7.6, 3.2))
bars(ax, [x["fiscal_year"] for x in r], [float(x["gcc_revenue_usd_bn"]) for x in r], lambda v: f"${v} bn", color=[GREY, BLUE], width=.4)
save(fig, "gcc-revenue-india.png")

# 7. Where new GCC units went in 2026
r = rows("gcc-units-added-2026.csv")
fig, ax = plt.subplots(figsize=(7.6, 1.5))
left = 0
for x, c in zip(r, ("#7f8a9b", GREY, BLUE)):
    v = float(x["share_pct"])
    ax.barh([0], [v - .5], left=left, color=c, height=.5)
    tier2 = x["location"].startswith("Tier")
    name = "Others" if x["location"].startswith("Other") else x["location"]
    if tier2:   # too narrow for a label underneath, so name and value sit above
        ax.annotate(f"{name} {v:.0f}%", (left + v - .5, .25), xytext=(0, 5), textcoords="offset points", ha="right", weight="bold")
    else:
        ax.annotate(f"{name} {v:.0f}%", (left, -.25), xytext=(0, -16), textcoords="offset points", ha="left", weight="bold")
    left += v
ax.set_xticks([]); ax.set_yticks([]); clean(ax); ax.spines["bottom"].set_visible(False)
ax.set_xlim(0, 100); ax.set_ylim(-.6, .6)
save(fig, "gcc-units-2026.png")
