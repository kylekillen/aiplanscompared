# Referee tables for the collectability arm (generated; do not edit)

Source: `results.json -> collectability_referee`, written by `code/collect_referee.py`. Method: TECHNICAL.md; history: CHANGELOG.md.

## KR1. Break-even recomputed

Grid search on direct model calls (no root-finder, no plan cache), one-year lag. Largest absolute difference from table K6 over 64 cells: 0.2% of the levy.

Range across all four permit cases (table K6 quotes single rows): US+China, Levy full match 0% to 89%; US+China, Levy payout match 0% to 90%; near-global, Levy full match 0% to 84%; near-global, Levy payout match 0% to 85%.

## KR2. Is matched size matched year by year?

Share of each year's GDP paid to households, Plan A's own world, one-year lag, no leakage.

| Plan | 2032 | 2033 | 2034 | 2035 | 2036 | 2037 | 2038 | 2039 | 2040 |
|---|---|---|---|---|---|---|---|---|---|
| Plan A | 5.0% | 9.2% | 12.4% | 15.2% | 13.9% | 12.6% | 11.2% | 9.8% | 8.8% |
| Levy, full match | 2.6% | 5.3% | 8.6% | 12.0% | 11.8% | 11.4% | 10.9% | 10.3% | 9.7% |
| Levy, payout match | 6.6% | 8.2% | 9.4% | 10.1% | 10.4% | 10.5% | 10.5% | 10.4% | 10.2% |

The section matches the GDP-weighted sum over 2032-40 (Plan A collects 16.2%, pays 10.3%); the welfare measure weights each year equally. Matching the equal-weighted mean of yearly shares instead (Plan A collects 18.7%, pays 10.9%) needs a levy of 21.1% (full match; reported 17.0%) or 12.3% (payout match; reported 10.8%).

| Levy | Leakage | Welfare ratio to Plan A in its four worlds, lowest to highest | Levy ahead, of 4 |
|---|---|---|---|
| full match, reported rate | no leak | 0.94 to 1.05 | 1 |
| full match, reported rate | central both | 0.96 to 1.03 | 1 |
| full match, equal-year rate | no leak | 1.00 to 1.09 | 3 |
| full match, equal-year rate | central both | 0.99 to 1.06 | 2 |
| payout match, reported rate | no leak | 0.96 to 1.08 | 2 |
| payout match, reported rate | central both | 0.98 to 1.06 | 2 |
| payout match, equal-year rate | no leak | 1.00 to 1.11 | 4 |
| payout match, equal-year rate | central both | 1.01 to 1.08 | 4 |

## KR3. Win counts with a 5 percent margin

One-year lag. Each cell: levy ahead by more than 5 percent / within 5 percent / Plan A ahead by more than 5 percent (median welfare 2028-40).

| Coordination | Rival | Levy leakage | Permit leakage | 16 no-cap worlds (Plan A pays nothing) | 12 other cap worlds | 4 cap worlds at the authors' pace | ratio there |
|---|---|---|---|---|---|---|---|
| US+China | full match | no leak | no leak | 7 / 9 / 0 | 4 / 8 / 0 | 1 / 2 / 1 | 0.94 to 1.05 |
| US+China | full match | low | low | 7 / 9 / 0 | 4 / 8 / 0 | 0 / 3 / 1 | 0.94 to 1.04 |
| US+China | full match | low | central | 7 / 9 / 0 | 4 / 8 / 0 | 2 / 2 / 0 | 1.00 to 1.07 |
| US+China | full match | low | high | 7 / 9 / 0 | 4 / 8 / 0 | 3 / 1 / 0 | 1.04 to 1.30 |
| US+China | full match | central | low | 7 / 9 / 0 | 4 / 8 / 0 | 0 / 2 / 2 | 0.88 to 1.00 |
| US+China | full match | central | central | 7 / 9 / 0 | 4 / 8 / 0 | 0 / 4 / 0 | 0.99 to 1.04 |
| US+China | full match | central | high | 7 / 9 / 0 | 4 / 8 / 0 | 3 / 1 / 0 | 1.02 to 1.23 |
| US+China | full match | high | low | 6 / 10 / 0 | 4 / 8 / 0 | 0 / 0 / 4 | 0.79 to 0.95 |
| US+China | full match | high | central | 6 / 10 / 0 | 4 / 8 / 0 | 0 / 2 / 2 | 0.92 to 0.98 |
| US+China | full match | high | high | 6 / 10 / 0 | 4 / 8 / 0 | 1 / 3 / 0 | 1.00 to 1.13 |
| US+China | payout match | no leak | no leak | 8 / 8 / 0 | 4 / 8 / 0 | 1 / 3 / 0 | 0.96 to 1.08 |
| US+China | payout match | low | low | 8 / 8 / 0 | 4 / 8 / 0 | 1 / 3 / 0 | 0.95 to 1.07 |
| US+China | payout match | low | central | 8 / 8 / 0 | 4 / 8 / 0 | 3 / 1 / 0 | 1.03 to 1.11 |
| US+China | payout match | low | high | 8 / 8 / 0 | 4 / 8 / 0 | 4 / 0 / 0 | 1.07 to 1.32 |
| US+China | payout match | central | low | 8 / 8 / 0 | 4 / 8 / 0 | 0 / 2 / 2 | 0.90 to 1.03 |
| US+China | payout match | central | central | 8 / 8 / 0 | 4 / 8 / 0 | 1 / 3 / 0 | 1.01 to 1.07 |
| US+China | payout match | central | high | 8 / 8 / 0 | 4 / 8 / 0 | 3 / 1 / 0 | 1.05 to 1.25 |
| US+China | payout match | high | low | 7 / 9 / 0 | 4 / 8 / 0 | 0 / 2 / 2 | 0.81 to 0.97 |
| US+China | payout match | high | central | 7 / 9 / 0 | 4 / 8 / 0 | 0 / 3 / 1 | 0.94 to 1.01 |
| US+China | payout match | high | high | 7 / 9 / 0 | 4 / 8 / 0 | 3 / 1 / 0 | 1.02 to 1.15 |
| near-global | full match | no leak | no leak | 7 / 9 / 0 | 4 / 8 / 0 | 1 / 2 / 1 | 0.94 to 1.05 |
| near-global | full match | low | low | 7 / 9 / 0 | 4 / 8 / 0 | 0 / 3 / 1 | 0.94 to 1.04 |
| near-global | full match | low | central | 7 / 9 / 0 | 4 / 8 / 0 | 1 / 3 / 0 | 1.00 to 1.07 |
| near-global | full match | low | high | 7 / 9 / 0 | 4 / 8 / 0 | 3 / 1 / 0 | 1.03 to 1.28 |
| near-global | full match | central | low | 7 / 9 / 0 | 4 / 8 / 0 | 0 / 2 / 2 | 0.88 to 1.01 |
| near-global | full match | central | central | 7 / 9 / 0 | 4 / 8 / 0 | 0 / 4 / 0 | 0.96 to 1.03 |
| near-global | full match | central | high | 7 / 9 / 0 | 4 / 8 / 0 | 3 / 1 / 0 | 1.02 to 1.21 |
| near-global | full match | high | low | 6 / 10 / 0 | 4 / 8 / 0 | 0 / 0 / 4 | 0.79 to 0.95 |
| near-global | full match | high | central | 6 / 10 / 0 | 4 / 8 / 0 | 0 / 2 / 2 | 0.87 to 0.98 |
| near-global | full match | high | high | 6 / 10 / 0 | 4 / 8 / 0 | 1 / 3 / 0 | 1.00 to 1.11 |
| near-global | payout match | no leak | no leak | 8 / 8 / 0 | 4 / 8 / 0 | 1 / 3 / 0 | 0.96 to 1.08 |
| near-global | payout match | low | low | 8 / 8 / 0 | 4 / 8 / 0 | 1 / 3 / 0 | 0.95 to 1.08 |
| near-global | payout match | low | central | 8 / 8 / 0 | 4 / 8 / 0 | 1 / 3 / 0 | 1.02 to 1.10 |
| near-global | payout match | low | high | 8 / 8 / 0 | 4 / 8 / 0 | 4 / 0 / 0 | 1.06 to 1.30 |
| near-global | payout match | central | low | 8 / 8 / 0 | 4 / 8 / 0 | 0 / 2 / 2 | 0.90 to 1.04 |
| near-global | payout match | central | central | 8 / 8 / 0 | 4 / 8 / 0 | 1 / 3 / 0 | 0.98 to 1.06 |
| near-global | payout match | central | high | 8 / 8 / 0 | 4 / 8 / 0 | 3 / 1 / 0 | 1.05 to 1.23 |
| near-global | payout match | high | low | 7 / 9 / 0 | 4 / 8 / 0 | 0 / 2 / 2 | 0.81 to 0.97 |
| near-global | payout match | high | central | 7 / 9 / 0 | 4 / 8 / 0 | 0 / 2 / 2 | 0.88 to 1.00 |
| near-global | payout match | high | high | 7 / 9 / 0 | 4 / 8 / 0 | 3 / 1 / 0 | 1.02 to 1.13 |

Section 13's levy at its own scale (25 percent from 2029, all paid out), same leakage case on both sides, same three columns: US+China, levy no leak, permit no leak: 16 / 0 / 0, 12 / 0 / 0, 4 / 0 / 0; US+China, levy low, permit low: 16 / 0 / 0, 12 / 0 / 0, 4 / 0 / 0; US+China, levy central, permit central: 16 / 0 / 0, 12 / 0 / 0, 4 / 0 / 0; US+China, levy high, permit high: 9 / 7 / 0, 6 / 6 / 0, 4 / 0 / 0; near-global, levy no leak, permit no leak: 16 / 0 / 0, 12 / 0 / 0, 4 / 0 / 0; near-global, levy low, permit low: 16 / 0 / 0, 12 / 0 / 0, 4 / 0 / 0; near-global, levy central, permit central: 16 / 0 / 0, 12 / 0 / 0, 4 / 0 / 0; near-global, levy high, permit high: 11 / 5 / 0, 8 / 4 / 0, 4 / 0 / 0.

## KR4. Sensitivities the section did not run

Central leakage on both sides, near-global, one-year lag, free growth 8x unless the row says otherwise. Each levy cell: wins of 32 / of 16 cap worlds / of the 4 at the authors' pace [welfare ratio there]; break-even there.

| Change | Permit money collected, share of no-leak | Off-book share of machines, 2040 | Levy uncollected (full / payout rate) | Levy, full match | Levy, payout match |
|---|---|---|---|---|---|
| as reported (central both, near-global, one-year lag, 8x) | 74% | 22% | 24% / 22% | 27 / 12 / 1 [0.96 to 1.03]; 9% to 44% | 30 / 14 / 2 [0.98 to 1.06]; 20% to 52% |
| levy stacks on existing tax: whole rate is the gap to a haven | 74% | 22% | 25% / 23% | 27 / 12 / 1 [0.96 to 1.03]; 9% to 44% | 30 / 14 / 2 [0.97 to 1.06]; 20% to 52% |
| permit worth 1x build cost (reported: 2.5x) | 80% | 15% | 24% / 22% | 27 / 12 / 1 [0.94 to 1.03]; 3% to 40% | 30 / 14 / 2 [0.96 to 1.05]; 13% to 49% |
| permit worth 5x build cost (reported: 2.5x) | 68% | 30% | 24% / 22% | 27 / 12 / 1 [0.98 to 1.04]; 16% to 48% | 32 / 16 / 4 [1.00 to 1.07]; 28% to 56% |
| permit worth 10x build cost (reported: 2.5x) | 60% | 40% | 24% / 22% | 29 / 14 / 3 [0.99 to 1.05]; 24% to 53% | 32 / 16 / 4 [1.02 to 1.07]; 38% to 61% |
| cigarette anchor placed at the UK's own tax-to-cost ratio (5.1x, not 2x) | 80% | 14% | 24% / 22% | 27 / 12 / 1 [0.94 to 1.03]; 3% to 39% | 30 / 14 / 2 [0.96 to 1.05]; 12% to 49% |
| hidden machines cannot replicate (input control holds) | 81% | 13% | 24% / 22% | 27 / 12 / 1 [0.94 to 1.03]; 3% to 40% | 30 / 14 / 2 [0.95 to 1.05]; 12% to 49% |
| hidden machines cannot replicate, permit leakage high | 48% | 39% | 24% / 22% | 30 / 15 / 4 [1.01 to 1.07]; 39% to 63% | 32 / 16 / 4 [1.03 to 1.09]; 52% to 69% |
| hidden machines cannot replicate, 16x | 81% | 13% | 24% / 22% | 25 / 11 / 1 [0.94 to 1.03]; 0% to 39% | 30 / 14 / 2 [0.95 to 1.05]; 12% to 48% |
| seizure 15 percent a year (authors' covert-project detection odds, mid) | 56% | 46% | 24% / 22% | 29 / 14 / 3 [0.99 to 1.04]; 17% to 49% | 32 / 16 / 4 [1.01 to 1.07]; 37% to 57% |
| seizure 15 percent a year, 16x | 12% | 95% | 24% / 22% | 28 / 14 / 4 [1.00 to 1.18]; 35% to 76% | 32 / 16 / 4 [1.03 to 1.20]; 55% to 78% |
| seizure 15 percent a year and hidden machines replicate freely | 14% | 92% | 24% / 22% | 30 / 15 / 4 [1.00 to 1.17]; 35% to 74% | 32 / 16 / 4 [1.03 to 1.19]; 54% to 75% |
| treaty strong for both (tax gap 90 percent closed in every case) | 74% | 22% | 21% / 21% | 28 / 12 / 1 [0.97 to 1.04]; 9% to 44% | 30 / 14 / 2 [0.98 to 1.06]; 20% to 52% |
| treaty strong for both, levy leakage high | 74% | 22% | 48% / 48% | 19 / 8 / 0 [0.88 to 0.98]; 9% to 44% | 29 / 13 / 1 [0.89 to 1.00]; 20% to 52% |
| treaty weak for both (outside production 0/5/15 percent under near-global too) | 56% | 45% | 24% / 22% | 28 / 13 / 2 [0.99 to 1.04]; 18% to 49% | 32 / 16 / 4 [1.02 to 1.07]; 36% to 57% |
| levy leakage central, permit high | 13% | 89% | 24% / 22% | 30 / 15 / 4 [1.02 to 1.21]; 59% to 84% | 32 / 16 / 4 [1.05 to 1.23]; 73% to 85% |
| levy leakage high, permit central | 74% | 22% | 52% / 50% | 19 / 8 / 0 [0.87 to 0.98]; 9% to 44% | 28 / 12 / 0 [0.88 to 1.00]; 20% to 52% |
| levy non-compliance at the visible-income rates (1/6/12 percent) | 74% | 22% | 18% / 17% | 28 / 12 / 1 [0.98 to 1.04]; 9% to 44% | 30 / 14 / 2 [1.00 to 1.07]; 20% to 52% |

Levy uncollected (blended base, low / central / high) if the whole statutory rate is the gap to a haven: none: at 10.8% 6% / 26% / 54%, at 17.0% 6% / 28% / 57%, at 26.0% 8% / 33% / 62%, at 41.0% 10% / 40% / 70%; near-global: at 10.8% 4% / 23% / 52%, at 17.0% 4% / 25% / 54%, at 26.0% 4% / 28% / 59%, at 41.0% 5% / 33% / 66%.

