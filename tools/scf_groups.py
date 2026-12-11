"""Asset holdings of the site's households, read from the Federal Reserve's 2025 Survey of Consumer Finances
summary extract (SCFP2025.csv, all dollars in 2025 dollars; downloaded 2026-12-08 from
https://www.federalreserve.gov/econres/files/scfp2025excel.zip; unpack SCFP2025.csv into sources/scf2025/extract/).

For each group: weighted median net worth, and the composition of a TYPICAL member's balance sheet, measured on
the members between the 25th and 75th percentile of net worth within the group (so the top of the group, which
holds most of the dollars, does not set the mix).  Classes:
  retirement  = RETQLIQ (401k, IRA, other account-type plans; quasi-liquid)
  equity      = STOCKS + NMMF (directly held stocks and pooled funds other than money market) + BOND + OTHMA (managed)
  cash        = LIQ + CDS + SAVBND + CASHLI (transaction accounts, CDs, savings bonds, cash value life insurance)
  home        = HOUSES - MRTHEL  (primary residence minus home-secured debt)
  other_re    = ORESRE + NNRESRE (other residential and nonresidential real estate)
  business    = BUS
  vehicles + other nonfinancial, less other debt, close the gap to NETWORTH.
Prints the groups as JSON.  Run from the repository root: python tools/scf_groups.py (see paper/data/DATA-SOURCES.md, 3a).
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "..", "sources", "scf2025", "extract", "SCFP2025.csv")
d = pd.read_csv(CSV)
d["retirement"] = d["RETQLIQ"]
d["equity"] = d["STOCKS"] + d["NMMF"] + d["BOND"] + d["OTHMA"]
d["cash"] = d["LIQ"] + d["CDS"] + d["SAVBND"] + d["CASHLI"]
d["home"] = d["HOUSES"] - d["MRTHEL"]
d["other_re"] = d["ORESRE"] + d["NNRESRE"]
d["business"] = d["BUS"]
CLS = ["retirement", "equity", "cash", "home", "other_re", "business"]
d["rest"] = d["NETWORTH"] - d[CLS].sum(axis=1)

def wq(x, w, q):
    o = np.argsort(x); x, w = np.asarray(x)[o], np.asarray(w)[o]; c = np.cumsum(w) / w.sum()
    return float(np.interp(q, c, x))

def wpct(col, q):
    return wq(d[col].values, d["WGT"].values, q)

# weighted income percentile of every family (all implicates pooled)
o = np.argsort(d["INCOME"].values); cw = np.cumsum(d["WGT"].values[o]) / d["WGT"].sum()
pct = np.empty(len(d)); pct[o] = cw; d["inc_pct"] = pct

def group(name, mask, note):
    g = d[mask]; w = g["WGT"].values
    nw = g["NETWORTH"].values
    q25, q50, q75 = (wq(nw, w, q) for q in (0.25, 0.5, 0.75))
    mid = g[(g["NETWORTH"] >= q25) & (g["NETWORTH"] <= q75)]; wm = mid["WGT"].values
    tot = {c: float(np.sum(wm * mid[c].values)) for c in CLS + ["rest"]}
    T = float(np.sum(wm * mid["NETWORTH"].values))
    out = dict(note=note, families_in_sample=int(len(g) / 5), weighted_families_millions=round(float(w.sum()) / 5 / 1e6, 2) if w.sum() > 1e8 else round(float(w.sum()) / 1e6, 2),
               median_income=round(wq(g["INCOME"].values, w, 0.5)), median_wage_income=round(wq(g["WAGEINC"].values, w, 0.5)),
               median_age=round(wq(g["AGE"].values, w, 0.5)),
               net_worth=dict(p25=round(q25), median=round(q50), p75=round(q75), mean=round(float(np.average(nw, weights=w)))),
               median_of_each_class={c: round(wq(g[c].values, w, 0.5)) for c in CLS},
               share_holding_any={c: round(float(np.average(g[c].values > 0, weights=w)), 3) for c in CLS},
               typical_mix_share_of_net_worth={c: round(tot[c] / T, 3) for c in CLS + ["rest"]},
               homeowner_share=round(float(np.average(g["HOUSES"].values > 0, weights=w)), 3))
    return name, out

G = dict([
    group("professional_250k_age40_54", (d["WAGEINC"] >= 200e3) & (d["WAGEINC"] <= 300e3) & d["AGE"].between(40, 54),
          "Families whose wage income is $200,000 to $300,000, head aged 40 to 54: the professional on $250,000"),
    group("professional_250k_all_ages", (d["WAGEINC"] >= 200e3) & (d["WAGEINC"] <= 300e3),
          "Families whose wage income is $200,000 to $300,000, any age"),
    group("professional_250k_age30_39", (d["WAGEINC"] >= 200e3) & (d["WAGEINC"] <= 300e3) & d["AGE"].between(30, 39),
          "Families whose wage income is $200,000 to $300,000, head aged 30 to 39 (low-end variant: earlier in career)"),
    group("young_first_job", d["AGE"].between(20, 25) & (d["WAGEINC"] >= 20e3) & (d["WAGEINC"] <= 50e3),
          "Head aged 20 to 25, wage income $20,000 to $50,000: the 22-year-old in a first job"),
    group("median_worker", d["inc_pct"].between(0.4, 0.6) & (d["WAGEINC"] > 0),
          "Families between the 40th and 60th income percentile with some wage income"),
    group("retiree_65_74", d["AGE"].between(65, 74) & (d["LF"] == 0),
          "Head aged 65 to 74, not in the labor force"),
    group("retiree_ss_20_30k", d["AGE"].between(65, 79) & (d["LF"] == 0) & d["SSRETINC"].between(15e3, 45e3),
          "Head aged 65 to 79, not in the labor force, Social Security and pension income $15,000 to $45,000"),
    group("bottom_fifth_income", d["inc_pct"] < 0.2, "Bottom fifth of income"),
    group("top_1_income", d["inc_pct"] >= 0.99, "Top 1 percent of income"),
])
# how many families have (next to) nothing
G["share_with_net_worth_under_10k"] = dict(all_families=round(float(np.average(d["NETWORTH"] < 10e3, weights=d["WGT"])), 3),
    bottom_fifth_income=round(float(np.average(d.loc[d["inc_pct"] < 0.2, "NETWORTH"] < 10e3, weights=d.loc[d["inc_pct"] < 0.2, "WGT"])), 3),
    professional_250k_age40_54=round(float(np.average(d.loc[(d["WAGEINC"] >= 200e3) & (d["WAGEINC"] <= 300e3) & d["AGE"].between(40, 54), "NETWORTH"] < 10e3,
                                                     weights=d.loc[(d["WAGEINC"] >= 200e3) & (d["WAGEINC"] <= 300e3) & d["AGE"].between(40, 54), "WGT"])), 3))
G["income_percentile_of_250k_wage"] = round(float(np.interp(250e3, np.sort(d["INCOME"].values), np.cumsum(d["WGT"].values[np.argsort(d["INCOME"].values)]) / d["WGT"].sum())), 3)
print(json.dumps(G, indent=1))
