# ECO346 Assignment 4 (Section B): Foreign remittances across Pakistan's districts

Registration number FA24-BED-042, so N = 42 and k = ((42 - 1) mod 126) + 1 = 42.
Focus district (42nd row of `pslm2019_district_codes.csv`): **Gujrat** (dist_code 210, Punjab).

Language: Python (pandas, geopandas, mapclassify, matplotlib). Install: `pip install pandas geopandas mapclassify matplotlib`.
Every file is read from `https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/`; no local copies.
A household receives foreign remittances if `hh_inc_remit_for` > 0; the 19 households with a missing value are left out of every share.
Fisher-Jenks is computed with `mapclassify.FisherJenks` (5 classes). All maps use UTM zone 42N (EPSG:32642).

## Code files (one per question, all in `code/`)

| File | What it does | Writes |
|---|---|---|
| `common.py` | shared helpers: reads files from the repo URL, district shares, classifications | none (imported) |
| `q1_shares_join.py` | Q1.1 and Q1.2: weighted shares, household counts, join on `dist_code`, counts | none |
| `q2_classification.py` | Q2.1 and Q2.2: quantile breaks, own classification, Fisher-Jenks, two maps | `figures/q2_district_maps.svg` |
| `q3_province.py` | Q3.1 and Q3.2: provincial shares, province map beside district map | `figures/q3_province_vs_district.svg` |
| `q4_focus.py` | Q4.1: focus district share, households, Fisher-Jenks class | none |
| `q5_redesign.py` | Q5: ranked dot plot with 95% intervals | `figures/q5_redesign_intervals.svg` |

Run each from the `code/` folder, for example `REG_N=42 python q4_focus.py`. Each script prints the numbers reported below.

## Question 1: District shares and the join

**1.1** For each of the 126 PSLM districts: survey-weighted share (weights `hhweight`) of households receiving
foreign remittances, and the number of households in the file (19,556 in total; counts match the district codes file).

**1.2** Join to the district map on `dist_code`:
- Map units that receive a value: **126** (of 133 map units; the 7 without are Gilgit-Baltistan, Azad Jammu and Kashmir
  and the five unsurveyed Balochistan districts)
- Districts with fewer than 50 households: **7** (Awaran 46, Duki 37, Gwadar 49, Kohlu 44, Lasbela 43,
  Shaheed Sikandar Abad 37, Sherani 26)
- Districts with a share of exactly zero: **43** (21 in Sindh, 22 in Balochistan)

## Question 2: When quantiles break down

**2.1 Five-class quantile breaks** (class upper bounds): **0.00, 0.77, 3.62, 9.57, 37.68**. With the minimum
added, as R and Stata list them: 0, 0, 0.77, 3.62, 9.57, 37.68. Districts per class: 43, 8, 25, 25, 25.

What goes wrong and why: 43 of 126 districts (34%) have a share of exactly 0, which is more than one fifth of the
districts (25.2). The 20th percentile therefore equals the minimum, so two breaks are the same number: the lowest
class has zero width and holds all the zeros, and the next class is left with only 8 districts. Tied values cannot be split,
so the classes cannot be equal in size and the map's five colors do not show five equal groups.

**2.2 Maps and break values.** Both maps use the same sequential palette; Gilgit-Baltistan, Azad Jammu and Kashmir
and the five unsurveyed Balochistan districts are gray and labeled "not surveyed"; districts with fewer than 50
households are ringed in red.

![Q2: own classification beside Fisher-Jenks](figures/q2_district_maps.svg)

| Map | Class break values (%) | Districts per class |
|---|---|---|
| Own: zero as its own class, then quartiles of the positive shares | exactly 0 \| up to 1.98 \| 5.26 \| 11.80 \| 37.68 | 43, 21, 21, 20, 21 |
| Fisher-Jenks | up to 2.75 \| 8.39 \| 15.84 \| 25.89 \| 37.68 | 71, 28, 16, 6, 5 |

**2.3 Defence of my classification.** Zero is a special case, not just the low end: in 43 districts no sampled
household reported foreign remittances, mostly in Sindh and Balochistan. Giving zero its own class shows that group
clearly and keeps the other four classes about the same size (about 20 districts each), so differences among the
positive districts stay visible. Fisher-Jenks puts 71 districts, including every zero, into one pale class (0 to 2.7%),
so it cannot separate a true zero from a small positive share.

## Question 3: Province against district

**3.1 Weighted provincial shares** (`pslm_prov`; Islamabad grouped with Punjab):
**Khyber Pakhtunkhwa 12.7%, Punjab 5.6%, Sindh 0.3%, Balochistan 0.4%.**

**3.2 Province map beside the district map, one common color scale:**

![Q3: province map beside district map](figures/q3_province_vs_district.svg)

**3.3 What the province map hides.** An average hides how uneven the districts are. Punjab's 5.6% covers Gujrat at
29.1% (255 households) and Nankana Sahib at 0.5%; KP's 12.7% covers Hangu at 37.7% and Lakki Marwat at 1.8%. In Sindh
and Balochistan most districts are exactly zero (21 of 29 and 22 of 28), so a province value near zero hides the few
districts with some remittances, such as Nushki at 2.3%. Gujrat is the clearest case: its story is nothing like Punjab's.

## Question 4: Focus district: Gujrat

**4.1** Share: **29.1%** (73 of 255 sampled households receive foreign remittances). Households in the file: **255**.
Fisher-Jenks class: **5** (the highest; class 5 runs from 25.89 to 37.68 and holds 5 districts). Gujrat has the
4th-highest share of the 126 districts.

**4.2** A zero share does not mean that no household in the district receives money from abroad: it means none of the
sampled households did, and with a few dozen to about 100 households a rare event can easily go unseen. Gujrat is
the opposite case, not a zero: 73 sampled households receive remittances, and its 95% interval (23.5% to 35.4%,
effective sample size 221) stays far above zero, so no question of a hidden zero arises for my district.

## Question 5: Critique and redesign

Chapter 7 checklist (Table 7.6) weaknesses of my Fisher-Jenks map:
1. **Color and classes.** Natural breaks are awkward numbers (2.75, 8.39, 15.84, 25.89) that would change with any
   new survey, and one class holds 71 of 126 districts, including every zero, so zero cannot be told from 2.7%.
2. **Rate or count / small numbers (Section 7.7), the most serious.** Each share is an estimate from a sample, and
   some are from very few households (Sherani has 26). The map marks that only with a small ring and colors a
   26-household estimate exactly like one from 322 households, so noise can look like a real difference.
3. **Geometry.** Land area decides the ink: huge, thinly populated districts in Balochistan and the gray units
   dominate the picture, while small districts with high shares are hard to see.

**Redesign (fixes weakness 2):** districts ranked by share, with 95% intervals, the sample size in each label, and the
Fisher-Jenks breaks as dotted lines.

![Q5: ranked dot plot with 95% intervals](figures/q5_redesign_intervals.svg)

**What it shows and what it gives up.** The redesign shows the uncertainty the map hides. The median interval is 7.1
percentage points wide. Sherani has an estimate of zero, but with 26 households the true share could be as high as
20.7%, so its zero tells us almost nothing, while Gujrat (255 households) lies firmly in the top class. Many districts
in neighbouring classes have overlapping intervals, so small differences between them are mostly noise. The ranking is
exact, and land area no longer decides how much space a district gets. What it gives up is geography: you can no longer
see that high shares cluster in northern KP and north-east Punjab or which districts neighbour each other; province
color only partly replaces that.
