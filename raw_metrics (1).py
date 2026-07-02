"""
raw_metrics.py

Computes Pulse's raw financial metrics from FMP statement data. Nothing in
here calls the API - it takes already-fetched dicts (profile, income
statement, balance sheet) and returns plain numbers.

Field names below are based on FMP's documented Stable API schema but
UNVERIFIED against a live response - fetch_benchmarks.py already found two
cases (marketCap, grossProfitRatio) where the real field name differed
from what the docs implied. Test this against one real ticker's income
statement + balance sheet before trusting it for all 165.
"""


def net_margin(income_statement: dict) -> float | None:
    """Net Income / Revenue."""
    revenue = income_statement.get("revenue")
    net_income = income_statement.get("netIncome")
    if not revenue:
        return None
    return net_income / revenue


def gross_margin(income_statement: dict) -> float | None:
    """Gross Profit / Revenue - prefers a pre-calculated field if present."""
    ratio = income_statement.get("grossProfitRatio")
    if ratio is not None:
        return ratio
    revenue = income_statement.get("revenue")
    gross_profit = income_statement.get("grossProfit")
    if not revenue:
        return None
    return gross_profit / revenue


def current_ratio(balance_sheet: dict) -> float | None:
    """Total Current Assets / Total Current Liabilities."""
    assets = balance_sheet.get("totalCurrentAssets")
    liabilities = balance_sheet.get("totalCurrentLiabilities")
    if not liabilities:
        return None
    return assets / liabilities


def quick_ratio(balance_sheet: dict) -> float | None:
    """(Total Current Assets - Inventory) / Total Current Liabilities.
    Excludes inventory since it's the least liquid current asset."""
    assets = balance_sheet.get("totalCurrentAssets")
    inventory = balance_sheet.get("inventory", 0) or 0
    liabilities = balance_sheet.get("totalCurrentLiabilities")
    if not liabilities or assets is None:
        return None
    return (assets - inventory) / liabilities


def debt_to_equity(balance_sheet: dict) -> float | None:
    """Total Debt / Total Stockholders' Equity."""
    debt = balance_sheet.get("totalDebt")
    equity = balance_sheet.get("totalStockholdersEquity")
    if not equity:
        return None
    return debt / equity


def interest_coverage(income_statement: dict) -> float | None:
    """Operating Income / Interest Expense - how easily earnings cover debt payments."""
    operating_income = income_statement.get("operatingIncome")
    interest_expense = income_statement.get("interestExpense")
    if not interest_expense:
        return None
    return operating_income / interest_expense


def revenue_growth(current_income_statement: dict, prior_income_statement: dict) -> float | None:
    """Year-over-year revenue growth, given two periods' income statements."""
    current = current_income_statement.get("revenue")
    prior = prior_income_statement.get("revenue")
    if not prior:
        return None
    return (current - prior) / prior


def earnings_growth(current_income_statement: dict, prior_income_statement: dict) -> float | None:
    """Year-over-year net income growth, given two periods' income statements."""
    current = current_income_statement.get("netIncome")
    prior = prior_income_statement.get("netIncome")
    if not prior:
        return None
    return (current - prior) / prior


def stock_volatility_proxy(profile: dict) -> float | None:
    """
    Beta as a stand-in for stock volatility - not a perfect measure (Beta
    is volatility *relative to the market*, not absolute price swings) but
    it's a single field already present on the profile endpoint, versus
    computing standard deviation from a full price history separately.
    Flagged as a placeholder - swap for real volatility if it matters more
    than convenience once the rest of the pipeline is working.
    """
    return profile.get("beta")
