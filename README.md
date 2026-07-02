# Pulse-Company-Health-Score
Pulse produces a single score out of 100, built from 5 weighted categories. Each category rolls up 1-2 underlying metrics into a sub-score, so the pie chart stays readable (5 slices) while still capturing real analytical depth underneath each slice.

Two modes share the same scoring engine and category structure — only the
Market Standing category swaps its underlying metrics, since public
companies have market data and small businesses don't.


Final Score

Final Score = 0.30 × Profitability
            + 0.20 × Liquidity
            + 0.25 × Growth
            + 0.15 × Leverage
            + 0.10 × Market Standing

CategoryWeightProfitability30%Growth25%Liquidity20%Leverage15%Market Standing10%


Category Breakdown

1. Profitability (30%)

Profitability = 0.70 × Net Margin Score + 0.30 × Gross Margin Score


Net margin weighted higher — it reflects total profitability
including overhead, interest, and taxes, not just cost of goods.
Gross margin still counted — a gap between the two signals something
specific (e.g. good product economics undermined by high overhead/debt).
Same for both modes.


2. Liquidity (20%)

Liquidity = 0.70 × Current Ratio Score + 0.30 × Quick Ratio Score


Current ratio weighted higher — broader, more commonly available.
Quick ratio (excludes inventory) adds a stricter short-term view.
Same for both modes.


3. Growth (25%)

Public companies:

Growth = 0.50 × Revenue Growth Score + 0.50 × Earnings Growth Score

Small business:

Growth = Revenue Growth Score  (only metric available)

4. Leverage (15%)

Leverage = 0.70 × Debt-to-Equity Score + 0.30 × Interest Coverage Score


Debt-to-equity weighted higher — the core leverage signal.
Interest coverage ratio adds nuance: shows how easily a company
covers its debt payments from earnings, not just how much debt it holds.
Same for both modes.


5. Market Standing (10%) — the mode-specific slice

Public companies:

Market Standing = 0.70 × Market Cap Score + 0.30 × Stock Volatility Score

Small business:

Market Standing = 0.50 × Customer Retention Score + 0.50 × Repeat-Business Rate Score


Full Metric List

CategoryPublic Company MetricsSmall Business MetricsProfitabilityNet margin, Gross marginNet margin, Gross marginLiquidityCurrent ratio, Quick ratioCurrent ratio, Quick ratioGrowthRevenue growth YoY, Earnings growth YoYRevenue growth YoYLeverageDebt-to-equity, Interest coverage ratioDebt-to-equity, Interest coverage ratioMarket StandingMarket cap, Stock volatilityCustomer retention rate, Repeat-business rate


Design Notes


Every weight above should have a one-line justification (as shown) —
this is what separates "a documented scoring methodology" from
"some numbers I picked," and it's the first thing worth surfacing to
anyone (technical or not) asking how the score works.
Not yet defined: how each raw metric (e.g. a net margin of 12%)
converts into a 0-100 sub-score. This needs either fixed healthy-range
thresholds (small business mode) or percentile-against-peers scoring
(public company mode) — worth locking in next.
Not yet defined: industry-adjusted benchmark ranges for small
business mode (flagged earlier as a strong v2 feature, not required
for MVP).
Add a visible "not financial advice" disclaimer given the score could
read as investment guidance.
