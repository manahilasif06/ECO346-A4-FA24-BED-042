"""Shared helpers for ECO346 A4: reads every file from the course repo URL, builds district shares, classifications.
Not run on its own; each question has its own script that imports this."""
import os, io, urllib.request
import numpy as np, pandas as pd, geopandas as gpd, mapclassify as mc
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures"); os.makedirs(FIG, exist_ok=True)
plt.rcParams["svg.fonttype"] = "none"
CRS = "EPSG:32642"                                   # UTM zone 42N, stated on every map
REG_N = int(os.environ.get("REG_N", "42"))           # last three digits of registration number
PROV = {1: "Khyber Pakhtunkhwa", 2: "Punjab (incl. Islamabad)", 3: "Sindh", 4: "Balochistan"}

def read_gpkg(url):
    with urllib.request.urlopen(url) as r:
        data = r.read()
    return gpd.read_file(io.BytesIO(data))

def load():
    hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
    codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")
    g = read_gpkg(BASE + "geo/pak_districts_pslm2019.gpkg")
    # receives foreign remittances if hh_inc_remit_for > 0; missing stays missing and is left out of every share
    hh["remit"] = np.where(hh.hh_inc_remit_for.isna(), np.nan, (hh.hh_inc_remit_for > 0).astype(float))
    return hh, codes, g

def wshare(d):
    return np.average(d.remit, weights=d.hhweight)

def district_table(hh):
    """Q1.1: survey-weighted share (%) and household count for each of the 126 districts."""
    v = hh[hh.remit.notna()]
    t = v.groupby("dist_code").apply(wshare, include_groups=False).rename("share").to_frame() * 100
    t["n_valid"] = v.groupby("dist_code").size()
    t["n_pos"] = v.groupby("dist_code").remit.sum()
    t["n_households"] = hh.groupby("dist_code").size()        # all households in the file (matches the codes file)
    return t

def classify(dist):
    """Quantile, Fisher-Jenks and own (zero as its own class + quartiles of positive shares) classifications."""
    s = dist.share.values
    q = mc.Quantiles(s, k=5)
    fj = mc.FisherJenks(s, k=5)
    qb = np.quantile(s[s > 0], [.25, .5, .75, 1.0])
    own_bins = [0.0] + [float(b) for b in qb]
    dist = dist.copy()
    dist["fj_cls"] = fj.yb + 1                                # 1 = lowest
    dist["own_cls"] = dist.share.apply(lambda x: 0 if x == 0 else 1 + int(np.searchsorted(qb, x, side="left")))
    return dist, q, fj, own_bins
