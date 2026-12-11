#!/usr/bin/env python3
"""Plan A permit timing: one cohort, checkable by hand.

Reads ONLY paper/data/explorer_planA_dump.json, which is the saved output of the
authors' published Economic Growth Explorer (default Plan A preset, world cost-side
run; saved 2026-12-01 from https://www.ai-2040.com/econ-explorer/index.html).

Every input below is a number the authors' explorer computed:
  cost[t].surplus_per_chip_yr / surplus_per_robot_yr   per-unit surplus in year t ($/unit/yr)
  cost[t].r                                            their interest rate in year t
  cost[t].surplusTax.permit_price_ai / _robot          their permit price per unit ($)
  cost[t].surplusTax.new_H100e / new_Robot             units permitted in year t
  cost[t].surplusTax.auction_efficiency                share of surplus the auction captures
  costSideParams.delta_ai / delta_robot                depreciation; life L = round(1/delta)

Nothing here comes from our own model. Standard library only.
Run:  python3 planA_timing_example.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DUMP = os.path.join(HERE, "..", "data", "explorer_planA_dump.json")
d = json.load(open(DUMP))
cost = d["cost"]
row = {c["year"]: c for c in cost}
LAST = cost[-1]["year"]

ASSETS = {
    "chip": dict(s="surplus_per_chip_yr", p="permit_price_ai", n="new_H100e",
                 L=max(1, round(1.0 / d["costSideParams"]["delta_ai"]))),
    "robot": dict(s="surplus_per_robot_yr", p="permit_price_robot", n="new_Robot",
                  L=max(1, round(1.0 / d["costSideParams"]["delta_robot"]))),
}


def disc(t0, y):
    """Authors' discount factor from year t0 to year y: prod_{j=t0+1..y} 1/(1+r(j))."""
    f = 1.0
    for j in range(t0 + 1, y + 1):
        f /= 1.0 + row[j]["r"]
    return f


def stream(asset, t0, first):
    """Per-unit surplus for a unit permitted in t0 that operates L years starting in `first`."""
    a = ASSETS[asset]
    yrs = [y for y in range(first, first + a["L"]) if y <= LAST]
    und = sum(row[y][a["s"]] for y in yrs)
    dsc = sum(row[y][a["s"]] * disc(t0, y) for y in yrs)
    return yrs, und, dsc


def example(asset, t0):
    a = ASSETS[asset]
    eta = row[t0]["surplusTax"]["auction_efficiency"]
    price = row[t0]["surplusTax"][a["p"]]
    L = a["L"]
    yA, undA, dscA = stream(asset, t0, t0)        # calendar the permit price uses
    yB, undB, dscB = stream(asset, t0, t0 + 1)    # calendar the stock uses (unit in fleet from Jan 1, t0+1)
    print(f"\nONE {asset.upper()} PERMIT BOUGHT IN {t0}  (life {L} years, straight cut-off, no residual value)")
    print(f"{'year':<6}{'surplus $/unit':>15}{'interest r':>12}{'discount':>10}{'PV in ' + str(t0):>12}"
          f"{'in price?':>11}{'in fleet?':>11}")
    for y in range(t0, t0 + L + 1):
        if y > LAST:
            break
        s = row[y][a["s"]]
        f = disc(t0, y)
        print(f"{y:<6}{s:>15,.0f}{row[y]['r']:>12.3f}{f:>10.4f}{s * f:>12,.0f}"
              f"{'yes' if y in yA else 'no':>11}{'yes' if y in yB else 'no':>11}")
    print(f"A. Priced calendar {yA[0]}-{yA[-1]}:  undiscounted {undA:>10,.0f}   discounted {dscA:>10,.0f}")
    print(f"B. Fleet calendar  {yB[0]}-{yB[-1]}:  undiscounted {undB:>10,.0f}   discounted {dscB:>10,.0f}")
    print(f"Permit price in the dump: {price:,.0f}   check: {eta:.2f} x A discounted = {eta * dscA:,.0f}"
          f"   (difference {abs(price - eta * dscA) / price:.2%})")
    print(f"Price / B undiscounted = {price / undB:.2f}     Price / B discounted = {price / dscB:.2f}")
    # residual-value sensitivity: instead of a cut-off at L years, let the unit run to the end of the
    # published horizon with the stock's own geometric decay (1 - 1/L per year after its first year)
    und = dsc = 0.0
    for k, y in enumerate(range(t0 + 1, LAST + 1)):
        w = (1.0 - 1.0 / L) ** k
        und += w * row[y][a["s"]]
        dsc += w * row[y][a["s"]] * disc(t0, y)
    print(f"Sensitivity, no cut-off (unit decays {1 / L:.0%}/yr, runs to {LAST}): "
          f"undiscounted {und:,.0f}, discounted {dsc:,.0f};  price / discounted = {price / dsc:.2f}")
    return price, dscB


def summary():
    print("\nALL COHORTS WHOSE FULL LIFE FALLS INSIDE THE PUBLISHED HORIZON (through 2040)")
    print(f"{'year':<6}{'asset':<7}{'price paid':>12}{'B discounted':>14}{'ratio':>7}{'share of year revenue':>23}")
    for t0 in range(2032, LAST + 1):
        rev = row[t0]["surplusTax"]["cap_trade_revenue"]
        for asset, a in ASSETS.items():
            if t0 + a["L"] > LAST:
                continue
            price = row[t0]["surplusTax"][a["p"]]
            _, _, dscB = stream(asset, t0, t0 + 1)
            share = price * row[t0]["surplusTax"][a["n"]] / rev
            print(f"{t0:<6}{asset:<7}{price:>12,.0f}{dscB:>14,.0f}{price / dscB:>7.2f}{share:>22.0%}")


if __name__ == "__main__":
    print("Source: authors' explorer output, paper/data/explorer_planA_dump.json")
    print("Dates, as stated in the authors' costSide.js: stocks are January 1 stocks; units permitted")
    print("during year t first appear in the January 1, t+1 stock. Payment is dated year t.")
    example("chip", 2032)
    example("robot", 2032)
    summary()
