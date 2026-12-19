"""Q3: province against district (parts 3.1 and 3.2). Run: python q3_province.py"""
from common import *
from matplotlib.colors import Normalize

hh, codes, g = load()
dist = district_table(hh)
v = hh[hh.remit.notna()]

# 3.1 weighted provincial shares (pslm_prov; Islamabad is grouped with Punjab in the map file)
prov = v.groupby("prov_code").apply(wshare, include_groups=False) * 100
for k, x in prov.items():
    print(f"{PROV[k]}: {x:.1f}%")

gm = g.merge(dist.reset_index(), on="dist_code", how="left")
gs = gm[gm.in_pslm == 1].copy()
pg = gs.dissolve(by="pslm_prov").reset_index(); pg["share"] = pg.pslm_prov.map(prov)

# 3.2 province map beside district map, one common color scale
norm = Normalize(0, float(max(dist.share.max(), prov.max())))
fig, axs = plt.subplots(1, 2, figsize=(14, 7))
for ax, (d, t) in zip(axs, [(gs, "District shares"), (pg, "Province shares")]):
    gm.to_crs(CRS)[gm.in_pslm == 0].plot(ax=ax, color="#c8c8c8", edgecolor="white", linewidth=.3)
    d.to_crs(CRS).plot(ax=ax, column="share", cmap="YlGnBu", norm=norm, edgecolor="white", linewidth=.3 if t[0] == "D" else 1)
    ax.set_axis_off()
    ax.set_title(f"{t}: % of households receiving foreign remittances, PSLM 2019-20 (survey-weighted)\n"
                 "Common color scale. Projection: UTM 42N (EPSG:32642). Gray = not surveyed", fontsize=8)
fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap="YlGnBu"), ax=axs, orientation="horizontal", shrink=.5, pad=.02,
             label="% of households (same scale on both maps)")
fig.savefig(f"{FIG}/q3_province_vs_district.svg", bbox_inches="tight"); plt.close()
print("saved figures/q3_province_vs_district.svg")

# evidence for the 3.3 answer: districts that the province average misrepresents
gs["pname"] = gs.pslm_prov.map(PROV)
for k, nm in PROV.items():
    t = gs[gs.pslm_prov == k].sort_values("share", ascending=False)
    print(f"{nm}: highest {t[['district','share','n_households']].head(2).round(1).values.tolist()}, "
          f"lowest {t[['district','share','n_households']].tail(2).round(1).values.tolist()}, "
          f"districts at exactly 0: {int((t.share == 0).sum())} of {len(t)}")
