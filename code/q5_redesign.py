"""Q5: critique and redesign. Redesign = districts ranked by share with 95% intervals and n shown. Run: python q5_redesign.py"""
from common import *
from matplotlib.lines import Line2D

hh, codes, g = load()
dist, q, fj, own_bins = classify(district_table(hh))
v = hh[hh.remit.notna()]

def wilson(p, n, z=1.96):                       # Wilson interval, with Kish effective sample size for weights
    d = 1 + z*z/n; c = (p + z*z/(2*n))/d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return c - h, c + h

rows = []
for dc, d in v.groupby("dist_code"):
    p = np.average(d.remit, weights=d.hhweight); neff = d.hhweight.sum()**2 / (d.hhweight**2).sum()
    lo, hi = wilson(p, neff); rows.append((dc, p*100, lo*100, hi*100, neff, len(d)))
ci = (pd.DataFrame(rows, columns=["dist_code", "p", "lo", "hi", "neff", "n"])
      .merge(g[["dist_code", "district", "pslm_prov"]], on="dist_code").sort_values("p").reset_index(drop=True))
print("Median width of the 95% interval (pp):", round(float((ci.hi - ci.lo).median()), 1))
print("Widest interval (pp):", round(float((ci.hi - ci.lo).max()), 1))
z0 = ci[ci.p == 0]
print("Zero-share districts:", len(z0), "| largest upper bound:", z0.sort_values("hi").tail(1)[["district", "hi", "n"]].round(1).values.tolist())

colors = {1: "#1b9e77", 2: "#d95f02", 3: "#7570b3", 4: "#e7298a"}
fig, ax = plt.subplots(figsize=(9, 17))
for i, r in ci.iterrows():
    c = colors[int(r.pslm_prov)]
    ax.plot([r.lo, r.hi], [i, i], color=c, lw=1.2, alpha=.8)
    ax.scatter(r.p, i, s=14 if r.n >= 50 else 22, color=c, marker="o" if r.n >= 50 else "D", zorder=3)
ax.set_yticks(range(len(ci))); ax.set_yticklabels([f"{d} (n={n})" for d, n in zip(ci.district, ci.n)], fontsize=5.5)
for b in fj.bins[:-1]: ax.axvline(b, color="#999", ls=":", lw=.8)
ax.set_xlabel("% of households receiving foreign remittances (survey-weighted), with 95% Wilson interval")
ax.set_title("Districts ranked by remittance share with 95% intervals, PSLM 2019-20\n"
             "Dotted lines = Fisher-Jenks class breaks. Diamond = fewer than 50 households. Color = province.", fontsize=9)
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=colors[k], label=PROV[k]) for k in colors], fontsize=7, loc="lower right")
fig.savefig(f"{FIG}/q5_redesign_intervals.svg", bbox_inches="tight"); plt.close()
print("saved figures/q5_redesign_intervals.svg")
