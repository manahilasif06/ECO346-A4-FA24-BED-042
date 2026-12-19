"""Q4: your focus district (parts 4.1 and 4.2). Run: REG_N=42 python q4_focus.py"""
from common import *

hh, codes, g = load()
dist, q, fj, own_bins = classify(district_table(hh))

k = ((REG_N - 1) % 126) + 1
row = codes.iloc[k - 1]; dc = int(row.dist_code)
r = dist.loc[dc]
info = g[g.dist_code == dc].iloc[0]
print(f"k = {k}; focus district: {info.district} (dist_code {dc}), province: {info.province}")
print(f"Weighted share receiving foreign remittances: {r.share:.2f}%")
print(f"Households in the file: {int(r.n_households)} (valid answers {int(r.n_valid)}, receiving: {int(r.n_pos)})")
print(f"Fisher-Jenks class (1 = lowest): {int(r.fj_cls)}   [breaks {[round(float(b),2) for b in fj.bins]}]")
print(f"Fewer than 50 households: {r.n_households < 50}")
# how large a true share a zero could hide: 95% upper bound with Wilson interval and effective sample size
d = hh[(hh.dist_code == dc) & hh.remit.notna()]
neff = d.hhweight.sum() ** 2 / (d.hhweight ** 2).sum(); p = r.share / 100; z = 1.96
hi = ((p + z*z/(2*neff)) + z*np.sqrt(p*(1-p)/neff + z*z/(4*neff*neff))) / (1 + z*z/neff)
print(f"Effective sample size {neff:.0f}; 95% upper bound on the true share: {hi*100:.1f}%")
