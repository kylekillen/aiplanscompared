"""Typical savings and balance-sheet mix by income and age, READ from the Fed's 2025 Survey of Consumer Finances summary
extract (SCFP2025.csv, 2025 dollars), for the home page's personal finder.  Same class definitions and the same
'typical member' rule as tools/scf_groups.py (the mix of the members between the 25th and 75th percentile of
net worth in the cell).  Cells: age band x family-income band (weighted percentiles of INCOME over all families).
Usage, from the repository root: python tools/scf_mix.py sources/scf2025/extract/SCFP2025.csv paper/data/scf_mix_2025.json
(see paper/data/DATA-SOURCES.md, 3a)"""
import json, sys, os
import numpy as np, pandas as pd

CSV = sys.argv[1]
d = pd.read_csv(CSV)
d["retirement"] = d["RETQLIQ"]; d["equity"] = d["STOCKS"] + d["NMMF"] + d["BOND"] + d["OTHMA"]
d["cash"] = d["LIQ"] + d["CDS"] + d["SAVBND"] + d["CASHLI"]; d["home"] = d["HOUSES"] - d["MRTHEL"]
d["other_re"] = d["ORESRE"] + d["NNRESRE"]; d["business"] = d["BUS"]
CLS = ["retirement", "equity", "cash", "home", "other_re", "business"]

def wq(x, w, q):
    o = np.argsort(x); x, w = np.asarray(x)[o], np.asarray(w)[o]; c = np.cumsum(w) / w.sum()
    return float(np.interp(q, c, x))

o = np.argsort(d["INCOME"].values); cw = np.cumsum(d["WGT"].values[o]) / d["WGT"].sum()
pct = np.empty(len(d)); pct[o] = cw; d["inc_pct"] = pct
AGES = [(18, 34), (35, 44), (45, 54), (55, 64), (65, 74), (75, 120)]
INC = [(0.0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.9), (0.9, 1.0001)]
cells = []
for a0, a1 in AGES:
    row = []
    for p0, p1 in INC:
        g = d[d["AGE"].between(a0, a1) & (d["inc_pct"] >= p0) & (d["inc_pct"] < p1)]; w = g["WGT"].values
        nw = g["NETWORTH"].values
        q25, q50, q75 = (wq(nw, w, q) for q in (0.25, 0.5, 0.75))
        mid = g[(g["NETWORTH"] >= q25) & (g["NETWORTH"] <= q75)]; wm = mid["WGT"].values
        T = float(np.sum(wm * mid["NETWORTH"].values))
        mix = {c: (float(np.sum(wm * mid[c].values)) / T if T > 0 else 0.0) for c in CLS}
        row.append(dict(age=[a0, a1], income_pct=[p0, min(p1, 1.0)], records=int(len(g)), median_income=round(wq(g["INCOME"].values, w, 0.5)),
                        median_net_worth=round(q50), mix={c: round(v, 3) for c, v in mix.items()}, positive_net_worth=T > 0))
    cells.append(row)
json.dump(dict(source="Federal Reserve, 2025 Survey of Consumer Finances, summary extract SCFP2025.csv; 2025 dollars; five implicates pooled (records = rows / 5 families each)",
               ages=AGES, income_pct=INC, cells=cells), open(sys.argv[2], "w"), indent=1)
for row in cells:
    print(" | ".join(f"{c['age'][0]}-{c['income_pct'][0]:.2f} inc{c['median_income']//1000}K nw{c['median_net_worth']//1000}K home{c['mix']['home']:.2f} n{c['records']}" for c in row))
