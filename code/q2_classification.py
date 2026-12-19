"""Q2: when quantiles break down (parts 2.1 and 2.2). Run: python q2_classification.py"""
from common import *
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

hh, codes, g = load()
dist, q, fj, own_bins = classify(district_table(hh))
s = dist.share.values

# 2.1 five-class quantile breaks
print("Quantile break values (class upper bounds):", [round(float(b), 3) for b in q.bins])
print("  with the minimum added, as R/Stata list them:", [round(float(s.min()), 3)] + [round(float(b), 3) for b in q.bins])
print("  districts per class:", q.counts.tolist(), "| exact zeros:", int((s == 0).sum()), "of", len(s))

# 2.2 break values of both maps
print("Own classification breaks (zero class, then quartiles of positive shares):", [round(b, 3) for b in own_bins])
print("  districts per class:", dist.own_cls.value_counts().sort_index().tolist())
print("Fisher-Jenks breaks (class upper bounds):", [round(float(b), 3) for b in fj.bins])
print("  districts per class:", fj.counts.tolist())

gm = g.merge(dist.reset_index(), on="dist_code", how="left")
gm["fj_plot"] = gm.fj_cls - 1
pal = plt.cm.YlGnBu(np.linspace(.15, .95, 5)); cmap5 = ListedColormap(pal)

def labels(bins, first_zero=False):
    lo = [0.0] + list(bins[:-1]); out = []
    for i, (a, b) in enumerate(zip(lo, bins)):
        out.append("exactly 0" if (first_zero and i == 0) else f"{a:.1f} to {b:.1f}" if i == 0 else f"> {a:.1f} to {b:.1f}")
    return out

def class_map(ax, col, labs, title):
    p = gm.to_crs(CRS)
    p[p.in_pslm == 0].plot(ax=ax, color="#c8c8c8", edgecolor="white", linewidth=.3)
    p[p.in_pslm == 1].plot(ax=ax, column=col, cmap=cmap5, vmin=0, vmax=4, edgecolor="white", linewidth=.2)
    small = p[(p.in_pslm == 1) & (p.n_households < 50)]
    ax.scatter(small.geometry.centroid.x, small.geometry.centroid.y, s=14, facecolor="none", edgecolor="#d62728", linewidth=1.1, zorder=5)
    for nm in ["Gilgit-Baltistan", "Azad Jammu and Kashmir", "Panjgur", "Chagai", "Zhob", "Jhal Magsi", "Musakhel"]:
        c = p[p.district == nm].iloc[0].geometry.representative_point()
        ax.annotate("not surveyed", (c.x, c.y), fontsize=5.5, ha="center", va="center", color="#333")
    ax.set_axis_off(); ax.set_title(title, fontsize=9)
    h = [Patch(facecolor=pal[i], label=labs[i]) for i in range(5)] + [Patch(facecolor="#c8c8c8", label="Not surveyed (gray)"),
         Line2D([], [], marker="o", ls="", markerfacecolor="none", markeredgecolor="#d62728", label="< 50 households in sample")]
    ax.legend(handles=h, title="% of households receiving foreign remittances", fontsize=7, title_fontsize=7,
              loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3, frameon=False)

fig, axs = plt.subplots(1, 2, figsize=(14, 8))
class_map(axs[0], "own_cls", labels([0.0] + list(own_bins[1:]), True),
          "Own classes: zero as its own class + quartiles of positive shares\nHouseholds receiving foreign remittances, PSLM 2019-20 (weighted)\nProjection: UTM 42N (EPSG:32642)")
class_map(axs[1], "fj_plot", labels(fj.bins),
          "Fisher-Jenks, 5 classes\nHouseholds receiving foreign remittances, PSLM 2019-20 (weighted)\nProjection: UTM 42N (EPSG:32642)")
fig.savefig(f"{FIG}/q2_district_maps.svg", bbox_inches="tight"); plt.close()
print("saved figures/q2_district_maps.svg")
