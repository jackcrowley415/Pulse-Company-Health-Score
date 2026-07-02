"""
scoring.py

Turns raw metric values into 0-100 sub-scores, then combines them into the
5 category scores and the final Pulse score, per Pulse_Scoring_Methodology.md.

No API or file dependency except percentile_lookup (for market cap and
gross margin, which use sector-percentile scoring instead of fixed ranges).
"""

from percentile_lookup import percentile_score


def _clamp(value: float, low: float = 0, high: float = 100) -> float:
    return max(low, min(high, value))


def ramp_up(value: float, floor: float, ceiling: float) -> float:
    """Linear 0-100 score: <=floor -> 0, >=ceiling -> 100, linear between."""
    if value is None:
        return 50.0  # neutral fallback for missing data, not a penalty
    if ceiling == floor:
        raise ValueError("ceiling must differ from floor")
    return _clamp((value - floor) / (ceiling - floor) * 100)


def ramp_down(value: float, best: float, worst: float) -> float:
    """Linear 0-100 score where LOWER is better: <=best -> 100, >=worst -> 0."""
    if value is None:
        return 50.0
    return ramp_up(value, worst, best)


def sweet_spot(value: float, low: float, plateau_start: float, plateau_end: float,
               taper_end: float | None = None) -> float:
    """
    0-100 score for metrics with a healthy RANGE rather than "more is
    better" - e.g. current ratio: too low is risky, too high means idle
    cash. Ramps up from `low` to `plateau_start`, holds 100 across the
    plateau, then optionally tapers down toward `taper_end` if given
    (mild penalty for excess, not a cliff).
    """
    if value is None:
        return 50.0
    if value < low:
        return 0.0
    if value < plateau_start:
        return ramp_up(value, low, plateau_start)
    if value <= plateau_end:
        return 100.0
    if taper_end is None:
        return 100.0
    return _clamp(ramp_down(value, plateau_end, taper_end), low=70)  # gentle, not a cliff


# ---------------------------------------------------------------------------
# Per-metric scoring using the ranges locked into the methodology doc.
# These fixed ranges apply to both public-company and small-business modes.
# ---------------------------------------------------------------------------

def score_net_margin(value):       return ramp_up(value, 0.00, 0.20)

def score_gross_margin_generic(value):
    """
    Fixed-range fallback for gross margin, used only in small-business mode.
    Public-company mode uses real sector-percentile scoring instead (see
    profitability_score below) since our benchmark data is built entirely
    from large public companies - comparing a small business's gross margin
    against megacap peers "in the same sector" would compare very different
    scales of company even with a matching sector label. This generic range
    isn't industry-adjusted either, so treat it as a rough gauge, not a
    precise read - worth surfacing that caveat in the UI.
    """
    return ramp_up(value, 0.20, 0.60)
def score_current_ratio(value):    return sweet_spot(value, low=1.0, plateau_start=1.5, plateau_end=3.0, taper_end=6.0)
def score_quick_ratio(value):      return sweet_spot(value, low=0.5, plateau_start=1.0, plateau_end=1.5, taper_end=3.0)
def score_revenue_growth(value):   return ramp_up(value, 0.00, 0.20)
def score_earnings_growth(value):  return ramp_up(value, 0.00, 0.20)
def score_debt_to_equity(value):   return ramp_down(value, best=0.0, worst=2.0)
def score_interest_coverage(value):return ramp_up(value, 1.5, 5.0)
def score_customer_retention(value): return ramp_up(value, 0.70, 0.95)
def score_repeat_business(value):  return ramp_up(value, 0.70, 0.95)

# Placeholder - not yet confirmed with you. Beta ~1.0 is market-average;
# lower is treated as "steadier" here. Flag if you want a different curve.
def score_stock_volatility(beta):  return ramp_down(beta, best=0.5, worst=2.0)


# ---------------------------------------------------------------------------
# Category scores
# ---------------------------------------------------------------------------

def profitability_score(net_margin_value, gross_margin_value, mode="public", sector=None, benchmarks=None):
    net_score = score_net_margin(net_margin_value)
    if mode == "public":
        gross_score = percentile_score(gross_margin_value, sector, "gross_margin", benchmarks) \
            if gross_margin_value is not None else 50.0
    elif mode == "small_business":
        gross_score = score_gross_margin_generic(gross_margin_value)
    else:
        raise ValueError(f"Unknown mode: {mode!r}")
    return 0.70 * net_score + 0.30 * gross_score


def liquidity_score(current_ratio_value, quick_ratio_value):
    return 0.70 * score_current_ratio(current_ratio_value) + 0.30 * score_quick_ratio(quick_ratio_value)


def growth_score(revenue_growth_value, earnings_growth_value=None, mode="public"):
    if mode == "small_business" or earnings_growth_value is None:
        return score_revenue_growth(revenue_growth_value)
    return 0.50 * score_revenue_growth(revenue_growth_value) + 0.50 * score_earnings_growth(earnings_growth_value)


def leverage_score(debt_to_equity_value, interest_coverage_value):
    return 0.70 * score_debt_to_equity(debt_to_equity_value) + 0.30 * score_interest_coverage(interest_coverage_value)


def market_standing_score(mode, sector=None, market_cap_value=None, beta_value=None,
                           customer_retention_value=None, repeat_business_value=None, benchmarks=None):
    if mode == "public":
        cap_score = percentile_score(market_cap_value, sector, "market_cap", benchmarks) \
            if market_cap_value is not None else 50.0
        vol_score = score_stock_volatility(beta_value)
        return 0.70 * cap_score + 0.30 * vol_score
    elif mode == "small_business":
        return 0.50 * score_customer_retention(customer_retention_value) + 0.50 * score_repeat_business(repeat_business_value)
    else:
        raise ValueError(f"Unknown mode: {mode!r}")


# ---------------------------------------------------------------------------
# Final Pulse score
# ---------------------------------------------------------------------------

CATEGORY_WEIGHTS = {
    "profitability": 0.30,
    "liquidity": 0.20,
    "growth": 0.25,
    "leverage": 0.15,
    "market_standing": 0.10,
}


def final_score(profitability, liquidity, growth, leverage, market_standing) -> float:
    """Combine the 5 category scores (each already 0-100) into the final Pulse score."""
    return round(
        CATEGORY_WEIGHTS["profitability"] * profitability
        + CATEGORY_WEIGHTS["liquidity"] * liquidity
        + CATEGORY_WEIGHTS["growth"] * growth
        + CATEGORY_WEIGHTS["leverage"] * leverage
        + CATEGORY_WEIGHTS["market_standing"] * market_standing,
        1
    )
