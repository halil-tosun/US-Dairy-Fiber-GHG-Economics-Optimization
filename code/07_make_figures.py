"""
07_make_figures.py (v1.1.0)
Figure 1: IOFC vs predicted enteric GHG intensity along the scenario frontier, with box-whisker plots of IOFC
          across 200 ingredient-price draws (Monte Carlo, script 09) at selected NDF floors.
Figure 2: cost-minimizing diet composition (5 ingredients).
Figure 3: like-for-like IOFC vs total NDF for the 5- and 7-ingredient libraries (script 06).
"""
import json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from _paths import DATA_PROCESSED, FIGURES, NDF_LIKE_FOR_LIKE
fr = json.load(open(DATA_PROCESSED / "frontier_5ingredient.json"))
mc = pd.read_csv(DATA_PROCESSED / "mc_draws.csv")
BLUE, ORANGE, GREY = "#1b6ca8", "#d9782d", "#555555"
ghg = [f["ghg_intensity"] for f in fr]; iofc = [f["iofc_cwt"] for f in fr]; ndf = [f["ndf_floor"] * 100 for f in fr]

fig, ax = plt.subplots(figsize=(6.8, 5.2), dpi=300)
ax.plot(ghg, iofc, color=BLUE, lw=1.4, zorder=2, label="Baseline prices")
ax.scatter(ghg, iofc, s=22, facecolor="white", edgecolor=BLUE, zorder=3)
for f in NDF_LIKE_FOR_LIKE:
    base = [x for x in fr if abs(x["ndf_floor"] - f) < 1e-9][0]
    d = mc[np.isclose(mc.ndf_floor, f)]["iofc_cwt"].values
    ax.boxplot(d, positions=[base["ghg_intensity"]], widths=0.0042, showfliers=False, whis=(5, 95), manage_ticks=False,
               boxprops=dict(color=GREY, lw=0.9), whiskerprops=dict(color=GREY, lw=0.9), capprops=dict(color=GREY, lw=0.9),
               medianprops=dict(color=ORANGE, lw=1.2))
    ax.annotate(f"{f*100:.1f}%", (base["ghg_intensity"], np.percentile(d, 95)), xytext=(0, 6), textcoords="offset points",
                ha="center", fontsize=7.5, color="#333333")
ax.set_xlabel("Predicted enteric GHG intensity (kg CO$_2$e/kg FPCM)", fontsize=10)
ax.set_ylabel("Income over feed cost (lactating cow, $/cwt)", fontsize=10)
ax.set_xlim(0.292, 0.356); ax.set_ylim(13.0, 15.4)
ax.spines[["top", "right"]].set_visible(False); ax.grid(True, lw=.4, alpha=.4, color="#cccccc"); ax.tick_params(labelsize=9)
plt.tight_layout(); plt.savefig(FIGURES / "Figure1_frontier.png", dpi=300); plt.close()

ci = [f["share_Corn silage"] * 100 for f in fr]; gh = [f["share_Grass hay"] * 100 for f in fr]
cg = [f["share_Corn grain ground"] * 100 for f in fr]; sb = [f["share_Soybean meal 48pct CP"] * 100 for f in fr]
fig, ax = plt.subplots(figsize=(6.5, 4.5), dpi=300)
ax.stackplot(ndf, ci, gh, cg, sb, labels=["Corn silage", "Grass hay", "Corn grain", "Soybean meal"],
             colors=["#1b6ca8", "#5fa8d3", "#d9782d", "#f2c288"], edgecolor="white", linewidth=.7)
ax.axvline(34.82, color="#333333", ls="--", lw=.9)
ax.annotate("Total forage reaches 65%;\ncorn silage begins to decline\n(34.8% NDF)", xy=(34.82, 90), xytext=(35.0, 86.5), fontsize=8, color="#333333")
ax.set_xlabel("Dietary NDF floor (% DM)", fontsize=10); ax.set_ylabel("Ingredient inclusion (% of diet DM)", fontsize=10)
ax.set_xlim(28, 37.2); ax.set_ylim(0, 100)
ax.legend(loc="lower center", bbox_to_anchor=(.5, -.32), ncol=4, fontsize=8, frameon=False)
ax.spines[["top", "right"]].set_visible(False); ax.tick_params(labelsize=9)
plt.tight_layout(); plt.savefig(FIGURES / "Figure2_composition.png", dpi=300, bbox_inches="tight"); plt.close()

t6 = pd.read_csv("../output/Table6_ingredient_library_robustness.csv")
fig, ax = plt.subplots(figsize=(6.2, 4.2), dpi=300)
for sc, col, lab in [("A:", BLUE, "5 ingredients"), ("B:", ORANGE, "7 ingredients (+ DDGS, soybean hulls)")]:
    d = t6[t6.scenario.str.startswith(sc)]
    ax.plot(d.ndf_pct, d.iofc_cwt, marker="o", color=col, lw=1.4, ms=4, label=lab)
ax.set_xlabel("Total dietary NDF (% DM)", fontsize=10); ax.set_ylabel("Income over feed cost ($/cwt)", fontsize=10)
ax.spines[["top", "right"]].set_visible(False); ax.grid(True, lw=.4, alpha=.4, color="#cccccc"); ax.tick_params(labelsize=9)
ax.legend(frameon=False, fontsize=8.5); plt.tight_layout(); plt.savefig(FIGURES / "Figure3_library_comparison.png", dpi=300); plt.close()
print("figures written")
