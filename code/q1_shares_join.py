"""Q1: district shares and the join (parts 1.1 and 1.2). Run: python q1_shares_join.py"""
from common import *

hh, codes, g = load()
dist = district_table(hh)                                     # 1.1
print("Districts computed:", len(dist))
print("Households in file:", len(hh), "| with missing foreign-remittance value (left out of shares):", int(hh.remit.isna().sum()))
print("Household counts match the district codes file:", bool((dist.n_households.reindex(codes.dist_code).values == codes.n_households.values).all()))

gm = g.merge(dist.reset_index(), on="dist_code", how="left")  # 1.2 join on dist_code
print("Map units in total:", len(g))
print("Map units that receive a value:", int(gm.share.notna().sum()))
print("Districts with fewer than 50 households:", int((dist.n_households < 50).sum()))
print("  ", gm[gm.n_households < 50][["district", "n_households"]].values.tolist())
print("Districts with a share of exactly zero:", int((dist.n_pos == 0).sum()))
