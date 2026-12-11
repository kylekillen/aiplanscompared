# Rank, the spread from bottom to top, "what it buys" and "feels like $X a year in 2026" (2026-12-08).
# exec'd by site_arm.py twice: the definitions below before any site run, and rank_post(ST) at the end.  Adds keys only:
# every figure that existed before this file is unchanged.
#
# What it buys.  The model's consumer prices have four shelves (planA.py, BUDGET and ces_price_index; compare.py builds the index):
#   goods and services  price 1 (ASSUMED, the Plan A authors' view that machines make them ever cheaper relative to incomes);
#   ordinary housing    rises with average income, to at most seven times its 2025 price once average income is 15.6 times 2025 (ASSUMED);
#   ranked things       (the good school district, the address everyone wants) cost what average income is (ASSUMED: they go to
#                        whoever outbids the rest, so their price moves with everyone's income).
# A household's published figure m is its income deflated by its basket's index P.  Its money income against 2025 is m * P, so the
# quantity of each shelf it can buy, against 2025, is m * P / (that shelf's price).  On the ranked shelf this is the household's
# income against the average: above one it has moved up on everyone else; below one it has slipped.  DERIVED from the run.
# Feels like.  m times the household's 2025 income is what its 2040 income would buy at 2025 prices; times the BLS CPI-U change from
# the 2025 average to October 2026 (READ) it is in late-2026 dollars.  Rounded to two significant figures.  DERIVED.
import math as _math
_RANK_LAST = {"shelves": {}, "ineq": {}}
_TOPCLS = ("median_worker", "top_1_percent", "top_0_1_percent")

def _shelf_prices(wd, t):
    mr = float(wd["Yw"][t] / wd["Yw"][0])
    ph = housing_price(mr)     # compare.py: the one housing-price path
    return ph, max(mr, 1e-6)

def _rank_capture(wd, cls, churn, res, eq):
    """Per run: the shelves for every household path at the end of the horizon, and the spread from bottom to top in 2040."""
    T = len(wd["Yw"]) - 1; ph, pr = _shelf_prices(wd, T)
    sh = {}
    for c, paths in cls.items():
        P = float((wd["pidx_top"] if (TOP_BASKET and c in ("top_1_percent", "top_0_1_percent")) else wd["pidx"] if c in _TOPCLS else wd["pidx_b"])[T]); sh[c] = []
        for path, _ex in paths:
            m = float(path[-1]); money = m * P
            sh[c].append(dict(goods_and_services=_sig(money / float(wd["pg"][T])), housing=_sig(money / ph), ranked=_sig(money / pr)))
    _RANK_LAST["shelves"] = sh
    t = ix(2040)
    w_, y_, _c = cmp_household(wd, t, eq[t], res["take"][t], res["tgs"][t], churn, res["zr"][t]); s_ = M.ineq(w_, y_)
    _RANK_LAST["ineq"] = dict(top_1_percent_income_share_2040=float(s_["top1"]), bottom_half_income_share_2040=float(s_["b50"]), gini_2040=float(s_["gini"]),
                              top_1_percent_average_over_bottom_half_average_2040=float((s_["top1"] / 0.01) / max(s_["b50"] / 0.5, 1e-12)))

# READ figures for the new copy, checked against the saved text like every other READ figure (appended to _READ in site_arm.py)
RANK_READ = [
 ("cpi_u_2025_annual_average", 321.943, "inequality/bls-CUUR0000SA0-2025-2026.json", r'"year":"2025","period":"M13","periodName":"Annual","value":"321\.943"'),
 ("cpi_u_2026_october", 337.511, "inequality/bls-CUUR0000SA0-2025-2026.json", r'"year":"2026","period":"M10","periodName":"October","latest":"true","value":"337\.511"'),
 ("wid_top1_income_share_2025", 21.12, "inequality/wid-US-sptinc-shweal.csv", r"US,sptinc992j,p99p100,2025,0\.2112"),
 ("wid_top1_income_share_1928", 22.29, "inequality/wid-US-sptinc-shweal.csv", r"US,sptinc992j,p99p100,1928,0\.2229"),
 ("wid_bottom_half_income_share_2025", 13.32, "inequality/wid-US-sptinc-shweal.csv", r"US,sptinc992j,p0p50,2025,0\.1332"),
 ("wid_top1_wealth_share_1929", 48.67, "inequality/wid-US-sptinc-shweal.csv", r"US,shweal992j,p99p100,1929,0\.4867"),
 ("wid_top1_wealth_share_2024", 34.78, "inequality/wid-US-sptinc-shweal.csv", r"US,shweal992j,p99p100,2024,0\.3478"),   # same series as 1929 (the database's latest year, an estimate)
 ("ladder_openai_tender_bn", 6.6, "ladder/cnbc-openai-6.6b-tender-2025.txt", r"OpenAI\s+wraps\s+\$6\.6\s+billion\s+share\s+sale\s+at\s+\$500\s+billion\s+valuation"),
 ("ladder_openai_tender_valuation_bn", 500, "ladder/cnbc-openai-6.6b-tender-2025.txt", r"record\s+\$500\s+billion\s+valuation"),
 ("ladder_openai_tender_people", 600, "ladder/yahoo-wsj-openai-600-employees-2026.txt", r"more\s+than\s+600\s+people\s+to\s+collectively\s+pocket"),
 ("ladder_openai_stock_pay_musd", 1.5, "ladder/livemint-wsj-openai-pay-2025.txt", r"stock-based\s+compensation\s+is\s+about\s+\$1\.5\s+million\s+per\s+employee"),
 ("ladder_openai_staff", 4000, "ladder/livemint-wsj-openai-pay-2025.txt", r"workforce\s+of\s+roughly\s+4,000"),
 ("ladder_openai_vs_tech_times", 34, "ladder/livemint-wsj-openai-pay-2025.txt", r"34\s+times\s+the\s+average\s+employee\s+compensation"),
 ("ladder_anthropic_share_price_usd", 83, "ladder/cnbc-anthropic-ipo-millionaires-2026.txt", r"If\s+the\s+stock\s+trades\s+at\s+\$83\s+a\s+share"),   # the condition on the CNBC figures
 ("ladder_anthropic_avg_musd", 40, "ladder/cnbc-anthropic-ipo-millionaires-2026.txt", r"average\s+Anthropic\s+employee\s+could\s+be\s+worth\s+over\s+\$40\s+million"),
 ("ladder_anthropic_over_100m_people", 400, "ladder/cnbc-anthropic-ipo-millionaires-2026.txt", r"over\s+400\s+employees\s+likely\s+to\s+be\s+worth\s+over\s+\$100\s+million"),
 ("ladder_anthropic_total_bn", 232, "ladder/cnbc-anthropic-ipo-millionaires-2026.txt", r"combined\s+wealth\s+of\s+Anthropic\s+employees\s+will\s+be\s+around\s+\$232\s+billion"),
]

def _usd2(v):
    if v is None or not _math.isfinite(v): return None
    return int(float(f"{v:.2g}"))

def rank_post(ST):
    """Feels-like dollars for every published range, the 2025 spread in the model, and the DFA wealth shares (DERIVED from READ)."""
    cpi = 337.511 / 321.943
    A0_ = {nm: float(asset_income(AM["HOLD"][nm], np.ones(TC), np.ones(TC))[0]) for nm in (ENTRY, PROF, "retiree")}
    base = dict(entry_worker=35e3 + A0_[ENTRY], median_worker=float(MED0), no_assets=CP["EXIST_FLOOR"], displaced_professional=250e3 + A0_[PROF],
                retiree=SA["RET_SS"] + A0_["retiree"], top_1_percent=float(TOP1_0), top_0_1_percent=float(TOP01_0), never_hired=35e3)
    def conv(cell):
        out = {}
        for c, ms in cell["classes"].items():
            if c not in base: continue
            out[c] = {m: dict(low=_usd2(d["low"] * base[c] * cpi) if d.get("low") is not None else None, high=_usd2(d["high"] * base[c] * cpi) if d.get("high") is not None else None,
                              low_when=d["low_when"], high_when=d["high_when"]) for m, d in ms.items() if m in ("in_2035", "in_2040", "worst_year_2028_40")}
        return out
    fl = {}
    for pk, scs in ST["outcomes"].items():
        fl[pk] = {}
        for sc, worlds in scs.items():
            if worlds is None: fl[pk][sc] = None; continue
            fl[pk][sc] = {w: conv(cell) for w, cell in worlds.items() if isinstance(cell, dict) and "classes" in cell}
    fz = {pk: conv(cell) for pk, cell in ST["fizzle_jobs_go_no_boom"].items()}
    _w0r, _y0r, _ = cmp_household(_base["wd"], 0, 0.0, 0.0, _tg(), False); s0 = M.ineq(_w0r, _y0r)
    rows = list(csv.DictReader(open(os.path.join(M.DATA, "raw", "dfa-networth-levels.csv")))); last = rows[-1]["Date"]
    lv = {r["Category"]: float(r["Net worth"]) for r in rows if r["Date"] == last}; tot = sum(lv[g] for g in ("Bottom50", "Next40", "Next9", "RemainingTop1", "TopPt1"))
    ST["feels_like_2026"] = dict(
        note="What each published range would feel like in dollars a year: the household's income multiple times its 2025 income, which is what the later income buys at 2025 prices, times the change in consumer prices from the 2025 average to October 2026 (BLS CPI-U). Two significant figures. The ends are the same runs as the published range.",
        cpi_2025_to_oct_2026=round(cpi, 4), base_2025_income={c: round(v) for c, v in base.items()},
        base_2025_income_in_2026_dollars={c: _usd2(v * cpi) for c, v in base.items()}, outcomes=fl, fizzle_jobs_go_no_boom=fz)
    ST["rank"] = dict(
        note="The spread from bottom to top. Model shares are of all adults' income in the model's population (wages, capital income, the plan's payments and today's safety net), ranked by income that year. Published shares are READ.",
        model_2025=dict(top_1_percent_income_share=_sig(s0["top1"]), bottom_half_income_share=_sig(s0["b50"]), gini=_sig(s0["gini"]),
                        top_1_percent_average_over_bottom_half_average=_sig((s0["top1"] / 0.01) / (s0["b50"] / 0.5))),
        dfa_wealth_shares=dict(date=last, top_1_percent=_sig((lv["RemainingTop1"] + lv["TopPt1"]) / tot), bottom_half=_sig(lv["Bottom50"] / tot)),
        shelves=dict(goods_and_services="price fixed at its 2025 level (ASSUMED)", housing="price rises with average income, at most seven times 2025 (ASSUMED)",
                     ranked="price moves with average income (ASSUMED)", unit="quantity the household's 2040 income buys on that shelf, as a multiple of what its 2025 income bought"))
