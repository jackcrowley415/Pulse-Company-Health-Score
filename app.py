"""
app.py

Pulse - Company Health Checker (small business mode)

Run with: streamlit run app.py

Needs raw_metrics.py, percentile_lookup.py, scoring.py, and
benchmark_data.json in the same folder (benchmark_data.json isn't
actually needed for small-business mode, but scoring.py imports
percentile_lookup.py at the top either way, so it must be present).
"""

import streamlit as st
import plotly.express as px
import pandas as pd

import scoring as sc

st.set_page_config(page_title="Pulse - Company Health Checker", page_icon="\U0001F4CA", layout="centered")

st.title("Pulse")
st.caption("A quick health check for small businesses. Not financial advice.")

st.markdown(
    "Enter what you know about your business below. Leave anything blank if "
    "you're not sure - Pulse treats missing numbers as neutral rather than "
    "penalizing you for not having them handy."
)

with st.form("pulse_form"):
    st.subheader("Profitability")
    col1, col2 = st.columns(2)
    with col1:
        net_margin_pct = st.number_input(
            "Net profit margin (%)", min_value=-100.0, max_value=200.0, value=None,
            help="Net income \u00f7 revenue, as a percentage. E.g. if you keep $15 profit per $100 of revenue, enter 15."
        )
    with col2:
        gross_margin_pct = st.number_input(
            "Gross profit margin (%)", min_value=-100.0, max_value=200.0, value=None,
            help="(Revenue - cost of goods sold) \u00f7 revenue, as a percentage."
        )

    st.subheader("Liquidity")
    col3, col4 = st.columns(2)
    with col3:
        current_ratio = st.number_input(
            "Current ratio", min_value=0.0, max_value=20.0, value=None,
            help="Current assets \u00f7 current liabilities. A healthy range is roughly 1.5-3.0."
        )
    with col4:
        quick_ratio = st.number_input(
            "Quick ratio", min_value=0.0, max_value=20.0, value=None,
            help="(Current assets - inventory) \u00f7 current liabilities. A healthy range is roughly 1.0-1.5."
        )

    st.subheader("Growth")
    revenue_growth_pct = st.number_input(
        "Revenue growth vs. last year (%)", min_value=-100.0, max_value=500.0, value=None,
        help="How much your revenue grew (or shrank) compared to the same period last year."
    )

    st.subheader("Leverage")
    col5, col6 = st.columns(2)
    with col5:
        debt_to_equity = st.number_input(
            "Debt-to-equity ratio", min_value=0.0, max_value=20.0, value=None,
            help="Total debt \u00f7 total equity. Lower is generally healthier."
        )
    with col6:
        interest_coverage = st.number_input(
            "Interest coverage ratio", min_value=0.0, max_value=100.0, value=None,
            help="Operating income \u00f7 interest expense. How easily earnings cover debt payments."
        )

    st.subheader("Market Standing")
    col7, col8 = st.columns(2)
    with col7:
        customer_retention_pct = st.number_input(
            "Customer retention rate (%)", min_value=0.0, max_value=100.0, value=None,
            help="What percentage of customers stick around over a year."
        )
    with col8:
        repeat_business_pct = st.number_input(
            "Repeat business rate (%)", min_value=0.0, max_value=100.0, value=None,
            help="What percentage of your business comes from returning customers."
        )

    submitted = st.form_submit_button("Calculate My Pulse Score")


def pct_to_fraction(pct):
    """Convert a percentage input (15) to the fraction scoring.py expects (0.15). None stays None."""
    return None if pct is None else pct / 100


if submitted:
    net_margin = pct_to_fraction(net_margin_pct)
    gross_margin = pct_to_fraction(gross_margin_pct)
    revenue_growth = pct_to_fraction(revenue_growth_pct)
    customer_retention = pct_to_fraction(customer_retention_pct)
    repeat_business = pct_to_fraction(repeat_business_pct)

    profitability = sc.profitability_score(net_margin, gross_margin, mode="small_business")
    liquidity = sc.liquidity_score(current_ratio, quick_ratio)
    growth = sc.growth_score(revenue_growth, mode="small_business")
    leverage = sc.leverage_score(debt_to_equity, interest_coverage)
    market_standing = sc.market_standing_score(
        "small_business",
        customer_retention_value=customer_retention,
        repeat_business_value=repeat_business,
    )

    final = sc.final_score(profitability, liquidity, growth, leverage, market_standing)

    st.divider()
    st.header(f"Pulse Score: {final} / 100")

    weights = {"Profitability": 0.30, "Liquidity": 0.20, "Growth": 0.25,
               "Leverage": 0.15, "Market Standing": 0.10}
    scores = {"Profitability": profitability, "Liquidity": liquidity, "Growth": growth,
              "Leverage": leverage, "Market Standing": market_standing}

    # Pie slices = each category's actual point contribution to the final
    # score (weight x score), not just the fixed weight - this way the
    # slices sum to the final score itself, showing both how much a
    # category matters AND how the business actually performed in it.
    category_data = pd.DataFrame({
        "Category": list(weights.keys()),
        "Score": [round(scores[c], 1) for c in weights],
        "Contribution": [round(weights[c] * scores[c], 1) for c in weights],
    })

    fig = px.pie(
        category_data,
        names="Category",
        values="Contribution",
        hover_data=["Score"],
        title="Points contributed to the final score, by category",
    )
    fig.update_traces(textinfo="label+percent")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Category breakdown")
    st.dataframe(category_data.set_index("Category"), use_container_width=True)

    if gross_margin_pct is not None:
        st.caption(
            "Note: gross margin is scored against a generic 20-60% range here, "
            "not adjusted for your specific industry - treat it as a rough gauge."
        )

    missing = [
        name for name, value in [
            ("net margin", net_margin), ("gross margin", gross_margin),
            ("current ratio", current_ratio), ("quick ratio", quick_ratio),
            ("revenue growth", revenue_growth), ("debt-to-equity", debt_to_equity),
            ("interest coverage", interest_coverage),
            ("customer retention", customer_retention), ("repeat business", repeat_business),
        ] if value is None
    ]
    if missing:
        st.info(f"Scored with a neutral 50 for missing fields: {', '.join(missing)}. "
                f"Fill these in for a more accurate score.")
