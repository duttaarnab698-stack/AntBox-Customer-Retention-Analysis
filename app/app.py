from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_FOLDER = Path(__file__).resolve().parent.parent
PROFIT_FILE = PROJECT_FOLDER / "outputs" / "profit_analysis.csv"
STRATEGY_FILE = PROJECT_FOLDER / "outputs" / "profit_strategy_comparison.csv"
PREDICTION_FILE = PROJECT_FOLDER / "outputs" / "customer_predictions.csv"


@st.cache_data
def load_data():
    profit_data = pd.read_csv(PROFIT_FILE)
    strategy_data = pd.read_csv(STRATEGY_FILE)
    prediction_data = pd.read_csv(PREDICTION_FILE)

    profit_data["Customer ID"] = profit_data["Customer ID"].astype(float)
    prediction_data["Customer ID"] = prediction_data["Customer ID"].astype(float)

    return profit_data, strategy_data, prediction_data


def format_gbp(value):
    return f"£{value:,.2f}"


def recalculate_profit(customers, retention_budget, retention_cost, profit_margin, save_rate):
    customer_table = customers.copy()

    customer_table["ChurnProbability"] = customer_table[
        "Logistic_Churn_Probability"
    ].clip(0, 1)

    customer_table["ExpectedRevenue"] = (
        customer_table["Last90DaySpend"]
        * customer_table["ChurnProbability"]
        * save_rate
    )
    customer_table["ExpectedProfit"] = (
        customer_table["ExpectedRevenue"] * profit_margin
    )
    customer_table["NetProfit"] = (
        customer_table["ExpectedProfit"] - retention_cost
    )

    maximum_customers = max(int(retention_budget / retention_cost), 0)

    recency_selected = customer_table.sort_values(
        "Recency", ascending=False
    ).head(maximum_customers).copy()

    churn_selected = customer_table.sort_values(
        "ChurnProbability", ascending=False
    ).head(maximum_customers).copy()

    positive_customers = customer_table[
        customer_table["NetProfit"] > 0
    ].copy()
    expected_value_selected = positive_customers.sort_values(
        "NetProfit", ascending=False
    ).head(maximum_customers).copy()

    return (
        customer_table,
        recency_selected,
        churn_selected,
        expected_value_selected,
    )


def strategy_summary(strategy_name, selected_customers, retention_cost):
    customer_count = selected_customers.shape[0]
    retention_cost_total = customer_count * retention_cost
    expected_revenue = selected_customers["ExpectedRevenue"].sum()
    expected_profit = selected_customers["ExpectedProfit"].sum()
    net_profit = selected_customers["NetProfit"].sum()
    roi = (
        net_profit / retention_cost_total
        if retention_cost_total > 0
        else 0
    )

    return {
        "Strategy": strategy_name,
        "Customers selected": customer_count,
        "Retention cost": retention_cost_total,
        "Expected revenue": expected_revenue,
        "Expected profit": expected_profit,
        "Net profit": net_profit,
        "ROI": roi,
    }


profit_data, saved_strategy_data, prediction_data = load_data()

st.set_page_config(
    page_title="AntBox Profit Intelligence",
    page_icon="A",
    layout="wide",
)

st.markdown(
    """
    <style>
    :root {
        --navy: #111827;
        --muted: #64748b;
        --line: #e8edf4;
        --blue: #3157d5;
        --purple: #7557d8;
        --soft-blue: #eef3ff;
    }

    .stApp {
        background: #f7f9fc;
        color: var(--navy);
    }

    [data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid var(--line);
    }

    [data-testid="stSidebar"] > div {
        padding-top: 1.25rem;
    }

    [data-testid="stSidebar"] [data-testid="stSlider"] {
        padding: 0.15rem 0 0.35rem 0;
    }

    [data-testid="block-container"] {
        max-width: 1380px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    .brand-row {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 4px;
    }

    .brand-mark {
        width: 40px;
        height: 40px;
        border-radius: 12px;
        background: linear-gradient(135deg, #3157d5, #7557d8);
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        letter-spacing: 0.5px;
        box-shadow: 0 8px 20px rgba(49, 87, 213, 0.18);
    }

    .brand-name {
        color: var(--navy);
        font-weight: 800;
        font-size: 1.1rem;
    }

    .dashboard-title {
        color: var(--navy);
        font-size: 2rem;
        line-height: 1.15;
        margin: 0.7rem 0 0.35rem 0;
        letter-spacing: -0.02em;
    }

    .dashboard-subtitle {
        color: var(--muted);
        margin: 0 0 1.25rem 0;
        font-size: 0.98rem;
    }

    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 16px 14px 14px 14px;
        box-shadow: 0 6px 18px rgba(15, 23, 42, 0.055);
        min-height: 112px;
        width: 100%;
        overflow: visible;
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted);
        font-size: 0.82rem;
        font-weight: 650;
    }

    [data-testid="stMetricValue"] {
        color: var(--navy);
        font-size: clamp(1.05rem, 1.35vw, 1.4rem);
        font-weight: 800;
        line-height: 1.25;
        white-space: normal;
        overflow-wrap: anywhere;
        word-break: normal;
        overflow: visible;
        text-overflow: clip;
        max-width: 100%;
    }

    [data-testid="stMetricValue"] > div,
    [data-testid="stMetricValue"] > div > div {
        white-space: normal;
        overflow-wrap: anywhere;
        word-break: normal;
        overflow: visible;
        text-overflow: clip;
    }

    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 12px;
        margin-bottom: 0.75rem;
    }

    .kpi-card {
        background: #ffffff;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 16px 14px 14px 14px;
        box-shadow: 0 6px 18px rgba(15, 23, 42, 0.055);
        min-height: 112px;
        min-width: 0;
        overflow: visible;
    }

    .kpi-label {
        color: var(--muted);
        font-size: 0.82rem;
        font-weight: 650;
        margin-bottom: 7px;
    }

    .kpi-value {
        color: var(--navy);
        font-size: clamp(1.05rem, 1.35vw, 1.4rem);
        font-weight: 800;
        line-height: 1.25;
        white-space: normal;
        overflow-wrap: anywhere;
        word-break: normal;
        overflow: visible;
        text-overflow: clip;
    }

    .section-title {
        color: var(--navy);
        font-size: 1.18rem;
        font-weight: 800;
        margin: 1.4rem 0 0.75rem 0;
    }

    .policy-card {
        background: #ffffff;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 18px;
        min-height: 168px;
        box-shadow: 0 6px 18px rgba(15, 23, 42, 0.055);
    }

    .policy-card:hover {
        box-shadow: 0 10px 24px rgba(49, 87, 213, 0.10);
        border-color: #d8e1f7;
        transition: 0.2s ease;
    }

    .policy-name {
        color: var(--navy);
        font-weight: 800;
        font-size: 1rem;
        margin-bottom: 8px;
    }

    .policy-value {
        color: var(--blue);
        font-weight: 800;
        font-size: 1.45rem;
        margin: 4px 0;
    }

    .policy-detail {
        color: var(--muted);
        font-size: 0.86rem;
        line-height: 1.55;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--line);
        border-radius: 12px;
        overflow: hidden;
        background: #ffffff;
    }

    .info-box {
        background: #ffffff;
        border: 1px solid var(--line);
        border-left: 4px solid var(--blue);
        border-radius: 12px;
        padding: 14px 16px;
        color: var(--muted);
        line-height: 1.6;
    }

    .recommend-target {
        background: #ecfdf3;
        color: #166534;
        border: 1px solid #bbf7d0;
        border-radius: 10px;
        padding: 12px;
        text-align: center;
        font-weight: 800;
        margin-top: 8px;
    }

    .recommend-skip {
        background: #fff7ed;
        color: #9a3412;
        border: 1px solid #fed7aa;
        border-radius: 10px;
        padding: 12px;
        text-align: center;
        font-weight: 800;
        margin-top: 8px;
    }

    @media (max-width: 991px) {
        [data-testid="block-container"] {
            padding-left: 1.25rem;
            padding-right: 1.25rem;
        }
        .dashboard-title {
            font-size: 1.65rem;
        }
        [data-testid="stMetricValue"] {
            font-size: 1.25rem;
        }
        .kpi-grid {
            grid-template-columns: repeat(3, minmax(0, 1fr));
        }
        .kpi-value {
            font-size: 1.25rem;
        }
    }

    @media (max-width: 640px) {
        [data-testid="block-container"] {
            padding-left: 0.75rem;
            padding-right: 0.75rem;
        }
        [data-testid="column"] {
            width: 100% !important;
            flex: 1 1 100% !important;
        }
        .dashboard-title {
            font-size: 1.4rem;
        }
        [data-testid="stMetric"] {
            min-height: 108px;
        }
        [data-testid="stMetricValue"] {
            font-size: 1.15rem;
        }
        .kpi-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
        .kpi-value {
            font-size: 1.15rem;
        }
    }

    @media (max-width: 420px) {
        .kpi-grid {
            grid-template-columns: minmax(0, 1fr);
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="brand-row">
        <div class="brand-mark">A</div>
        <div class="brand-name">AntBox Analytics</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<h1 class="dashboard-title">Customer Profit &amp; Retention</h1>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="dashboard-subtitle">'
    'Compare customer targeting policies and estimate retention value in GBP.'
    '</p>',
    unsafe_allow_html=True,
)

st.sidebar.markdown("## Retention assumptions")
st.sidebar.caption("Adjust the offer assumptions used by the dashboard.")

retention_budget = st.sidebar.slider(
    "Retention budget (£)",
    min_value=0,
    max_value=100000,
    value=15000,
    step=500,
)
retention_cost = st.sidebar.slider(
    "Retention cost per customer (£)",
    min_value=1,
    max_value=100,
    value=15,
    step=1,
)
profit_margin = st.sidebar.slider(
    "Gross margin",
    min_value=5,
    max_value=100,
    value=30,
    step=5,
) / 100
save_rate = st.sidebar.slider(
    "Save rate",
    min_value=5,
    max_value=100,
    value=25,
    step=5,
) / 100

(
    customer_table,
    recency_selected,
    churn_selected,
    expected_value_selected,
) = recalculate_profit(
    profit_data,
    retention_budget,
    retention_cost,
    profit_margin,
    save_rate,
)

comparison = pd.DataFrame([
    strategy_summary("Recency-based", recency_selected, retention_cost),
    strategy_summary("Churn-only", churn_selected, retention_cost),
    strategy_summary("Expected-value-based", expected_value_selected, retention_cost),
])

best_policy = comparison.sort_values("Net profit", ascending=False).iloc[0]
best_roi = best_policy["ROI"]

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Test customers</div>
            <div class="kpi-value">{customer_table['Customer ID'].nunique():,}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Retention budget</div>
            <div class="kpi-value">{format_gbp(retention_budget)}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Selected customers</div>
            <div class="kpi-value">{int(best_policy['Customers selected']):,}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Best net profit</div>
            <div class="kpi-value">{format_gbp(best_policy['Net profit'])}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Best policy ROI</div>
            <div class="kpi-value">{best_roi:.2f}x</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="section-title">Policy comparison</div>', unsafe_allow_html=True)

policy_columns = st.columns(3)
policy_cards = [
    ("Recency-based", comparison.iloc[0]),
    ("Churn-only", comparison.iloc[1]),
    ("Expected-value-based", comparison.iloc[2]),
]

for column, (policy_name, policy_result) in zip(policy_columns, policy_cards):
    with column:
        st.markdown(
            f"""
            <div class="policy-card">
                <div class="policy-name">{policy_name}</div>
                <div class="policy-value">{format_gbp(policy_result["Net profit"])}</div>
                <div class="policy-detail">
                    {int(policy_result["Customers selected"]):,} customers<br>
                    Retention cost: {format_gbp(policy_result["Retention cost"])}<br>
                    ROI: {policy_result["ROI"]:.2f}x
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

comparison_display = comparison.copy()
for column_name in [
    "Retention cost",
    "Expected revenue",
    "Expected profit",
    "Net profit",
]:
    comparison_display[column_name] = comparison_display[column_name].apply(format_gbp)
comparison_display["ROI"] = comparison_display["ROI"].map(
    lambda value: f"{value:.2f}x"
)

st.dataframe(comparison_display, use_container_width=True)

chart_columns = st.columns(2)
with chart_columns[0]:
    st.markdown('<div class="section-title">Net profit by policy</div>', unsafe_allow_html=True)
    st.bar_chart(
        comparison.set_index("Strategy")[["Net profit"]],
        color="#3157d5",
        use_container_width=True,
    )

with chart_columns[1]:
    st.markdown('<div class="section-title">Retention cost by policy</div>', unsafe_allow_html=True)
    st.bar_chart(
        comparison.set_index("Strategy")[["Retention cost"]],
        color="#7557d8",
        use_container_width=True,
    )

st.markdown('<div class="section-title">Customer lookup</div>', unsafe_allow_html=True)
customer_ids = sorted(customer_table["Customer ID"].unique())

selected_customer_id = st.selectbox(
    "Customer ID",
    customer_ids,
    format_func=lambda customer_id: str(int(customer_id)),
)

customer_row = customer_table[
    customer_table["Customer ID"] == selected_customer_id
].iloc[0]

selected_expected_ids = set(expected_value_selected["Customer ID"].tolist())
is_targeted = selected_customer_id in selected_expected_ids

lookup_columns = st.columns(4)
lookup_columns[0].metric(
    "Churn probability",
    f"{customer_row['ChurnProbability']:.2%}",
)
lookup_columns[1].metric(
    "Last 90-day spend",
    format_gbp(customer_row["Last90DaySpend"]),
)
lookup_columns[2].metric(
    "Expected net value",
    format_gbp(customer_row["NetProfit"]),
)
lookup_columns[3].markdown("**Recommendation**")
if is_targeted:
    lookup_columns[3].markdown(
        '<div class="recommend-target">TARGET</div>',
        unsafe_allow_html=True,
    )
else:
    lookup_columns[3].markdown(
        '<div class="recommend-skip">SKIP</div>',
        unsafe_allow_html=True,
    )

st.markdown('<div class="section-title">Policy customer lists</div>', unsafe_allow_html=True)

policy_tab_1, policy_tab_2, policy_tab_3 = st.tabs([
    "Recency-based",
    "Churn-only",
    "Expected-value-based",
])

display_columns = [
    "Customer ID",
    "Recency",
    "ChurnProbability",
    "Last90DaySpend",
    "NetProfit",
]

def prepare_policy_table(selected_customers):
    policy_table = selected_customers[display_columns].copy()
    policy_table["Customer ID"] = policy_table["Customer ID"].apply(
        lambda value: int(value)
    )
    policy_table["ChurnProbability"] = policy_table["ChurnProbability"].map(
        lambda value: f"{value:.2%}"
    )
    policy_table["Last90DaySpend"] = policy_table["Last90DaySpend"].apply(format_gbp)
    policy_table["NetProfit"] = policy_table["NetProfit"].apply(format_gbp)
    return policy_table

with policy_tab_1:
    st.dataframe(
        prepare_policy_table(recency_selected),
        use_container_width=True,
        hide_index=True,
    )

with policy_tab_2:
    st.dataframe(
        prepare_policy_table(churn_selected),
        use_container_width=True,
        hide_index=True,
    )

with policy_tab_3:
    st.dataframe(
        prepare_policy_table(expected_value_selected),
        use_container_width=True,
        hide_index=True,
    )

st.markdown('<div class="section-title">Assumptions and limitations</div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="info-box">
    <strong>Currency.</strong> Monetary values are in GBP. The retention cost and
    budget are adjustable business assumptions.<br>
    <strong>Expected revenue.</strong> Last-90-day spend × churn probability × save rate.<br>
    <strong>Net profit.</strong> Expected revenue × gross margin - retention cost.<br>
    <strong>Limitations.</strong> Values are estimates, not guaranteed realised profit.
    The app uses pre-computed predictions and does not retrain the model.
    </div>
    """,
    unsafe_allow_html=True,
)
