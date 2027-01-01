# Project COCKTAIL — preregistration v1 (2026-12-04)

Research question: do different mechanisms improve out-of-sample results after netting positions and paying real portfolio turnover, even when no standalone GPT factor passes? This is a new exploratory family, designed after the first 450 outcomes were seen. Do not claim independent historical confirmation. No formula or choice is based on selecting top historical returns.

## Fixed matrix: 18 configurations

Five sleeves, determined by the original registry order: C01–06, C07–12, C13–18, C19–24, C25–30. Include all six factors per sleeve, not only winners. For each asset at each scheduled signal, compute each factor's centered, average-tie cross-sectional rank in the selected universe; require all six valid values to define that sleeve score (otherwise unavailable for the asset). Use equal mean of these ranks and the original inverse-volatility / BTC hedge / gross-2 mapping. At least eight valid assets per sleeve. Each sleeve is a virtual portfolio. Combine the five target weights, net opposing positions by asset, and DO NOT re-lever the netted result. Charge actual turnover and actual funding on combined positions.

Three fixed allocation methods:
- EQ5: equal 20% weights.
- IVOL8: after eight consecutive completed sleeve periods, inverse sample standard deviation of the most recent eight primary-cost sleeve returns, using floor 0.005 per period; normalize to sum 1. If the history is unavailable, use equal weights. No future sleeve return is used.
- CORRPEN8: same as IVOL8, divide each weight by (1 + sum of max(0, Pearson correlation) with the other four sleeves) over the last eight complete common periods; if undefined use EQ5. This penalizes positive correlation; it is not an optimizer. No shorting sleeve weights.

Three holding horizons (168,240,336h), two original universes (CORE15, TOP15), 18 tests. Separate BH family of 18 for primary net return in each split. Report paired differences versus EQ5 on exactly aligned periods as descriptive only (do not choose winners by these comparisons). If a sleeve unavailable, record unavailable, not zero; if a held-period data gap occurs, invalidate the affected split and do not carry invented NAV. Cost and bootstrap method same as the new audited runner; preserve prior 450 results unchanged. State fixed initial cash; compound primary-cost returns; no leverage search. Report stress cost and full drawdown, coverage and exact count. Stage gate is same as original, including full family BH, at least 30 periods per split, max drawdown, beta, stress, concentration and negative years. No post-hoc selection or optimization. No investment recommendation.
