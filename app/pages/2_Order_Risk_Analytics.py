import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Order Risk Analytics",
    page_icon="⚠️",
    layout="wide"
)

# =====================================================
# DATABASE CONNECTION
# =====================================================

engine = create_engine(
    "postgresql://postgres:root123@localhost:5432/order_risk_analytics"
)

query = """
SELECT *
FROM ecommerce.master_order_risk_enhanced
"""

df = pd.read_sql(query, engine)
state_mapping = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AP": "Amapá",
    "AM": "Amazonas",
    "BA": "Bahia",
    "CE": "Ceará",
    "DF": "Federal District",
    "ES": "Espírito Santo",
    "GO": "Goiás",
    "MA": "Maranhão",
    "MT": "Mato Grosso",
    "MS": "Mato Grosso do Sul",
    "MG": "Minas Gerais",
    "PA": "Pará",
    "PB": "Paraíba",
    "PR": "Paraná",
    "PE": "Pernambuco",
    "PI": "Piauí",
    "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte",
    "RS": "Rio Grande do Sul",
    "RO": "Rondônia",
    "RR": "Roraima",
    "SC": "Santa Catarina",
    "SP": "São Paulo",
    "SE": "Sergipe",
    "TO": "Tocantins"
}

df["state_name"] = (
    df["customer_state"]
    .map(state_mapping)
)
seller_state_name = {
    k: v for k, v in state_mapping.items()
}

df["seller_state_name"] = (
    df["seller_state"]
    .map(seller_state_name)
)
# =====================================================
# PAGE TITLE
# =====================================================

st.title("⚠️ Order Risk Analytics")

st.markdown("---")

# =====================================================
# FILTERS
# =====================================================

col1, col2 = st.columns(2)

with col1:

    state_filter = st.selectbox(
      "Select State",
      ["All"] +
        sorted(
         df["state_name"]
         .dropna()
         .unique()
         .tolist()
        )
    )

with col2:

    risk_filter = st.selectbox(
        "Select Risk Level",
        ["All", "High Risk", "Medium Risk", "Low Risk"]
    )

filtered_df = df.copy()

if state_filter != "All":
    filtered_df = filtered_df[
        filtered_df["state_name"] == state_filter
    ]

if risk_filter != "All":
    filtered_df = filtered_df[
        filtered_df["risk_level"] == risk_filter
    ]

# =====================================================
# KPI CARDS
# =====================================================

high_risk = (
    filtered_df[
        filtered_df["risk_level"] == "High Risk"
    ]["order_id"]
    .nunique()
)

medium_risk = (
    filtered_df[
        filtered_df["risk_level"] == "Medium Risk"
    ]["order_id"]
    .nunique()
)

low_risk = (
    filtered_df[
        filtered_df["risk_level"] == "Low Risk"
    ]["order_id"]
    .nunique()
)

avg_delay = round(
    filtered_df["delivery_delay_days"]
    .fillna(0)
    .mean(),
    2
)
revenue_at_risk = round(
    filtered_df[
        filtered_df["risk_level"] == "High Risk"
    ]["order_value"].sum(),
    2
)
c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    st.metric(
        "🔴 High Risk Orders",
        f"{high_risk:,}"
    )

with c2:
    st.metric(
        "🟠 Medium Risk Orders",
        f"{medium_risk:,}"
    )

with c3:
    st.metric(
        "🟢 Low Risk Orders",
        f"{low_risk:,}"
    )

with c4:
    st.metric(
        "🚚 Avg Delivery Delay",
        f"{avg_delay} Days"
    )
with c5:
    st.metric(
        "💰 Revenue At Risk",
        f"${revenue_at_risk/1000000:.2f}M"
    )

st.markdown("---")

# =====================================================
# RISK BY STATE
# =====================================================

risk_state = (
    filtered_df.groupby(
        ["state_name", "risk_level"]
    )["order_id"]
    .nunique()
    .reset_index()
)

top_states = (
    filtered_df.groupby("state_name")
    ["order_id"]
    .nunique()
    .sort_values(ascending=False)
    .head(10)
    .index
)

risk_state = risk_state[
    risk_state["state_name"].isin(top_states)
]

# =====================================================
# HIGH RISK PRODUCT CATEGORIES
# =====================================================

high_risk_products = filtered_df[
    filtered_df["risk_level"] == "High Risk"
]

high_risk_products = (
    high_risk_products.groupby(
        "product_category_name"
    )["order_id"]
    .nunique()
    .reset_index()
)

high_risk_products = (
    high_risk_products.sort_values(
        by="order_id",
        ascending=False
    )
    .head(10)
)

# =====================================================
# ROW 1
# =====================================================

col3, col4 = st.columns(2)

with col3:

    fig_state = px.bar(
        risk_state,
        x="state_name",
        y="order_id",
        color="risk_level",
        title="Risk by State",
        barmode="stack",
        color_discrete_map={
            "Low Risk": "#10B981",
            "Medium Risk": "#F59E0B",
            "High Risk": "#EF4444"
        }
    )

    st.plotly_chart(
        fig_state,
        use_container_width=True
    )
    top_state = (
    risk_state.groupby("state_name")["order_id"]
    .sum()
    .idxmax()
    )

    top_state_orders = (
    risk_state.groupby("state_name")["order_id"]
    .sum()
    .max()
    )

    st.info(
    f"📍 {top_state} currently has the highest concentration of risky orders with {top_state_orders:,} orders."
    )
with col4:

    fig_product = px.bar(
        high_risk_products,
        x="order_id",
        y="product_category_name",
        orientation="h",
        title="Top High Risk Product Categories",
        color_discrete_sequence=["#2563EB"]
    )

    fig_product.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig_product,
        use_container_width=True
    )
    top_category = (
    high_risk_products.iloc[0]["product_category_name"]
    )

    top_category_orders = (
    high_risk_products.iloc[0]["order_id"]
    )

    st.info(
    f"📦 {top_category} is currently the highest-risk product category with {top_category_orders:,} risky orders."
    )
# 
# =====================================================
# REVENUE BY RISK LEVEL
# =====================================================

risk_revenue = (
    filtered_df.groupby(
        "risk_level"
    )["order_value"]
    .sum()
    .reset_index()
)

# =====================================================
# ROW 2
# =====================================================

col5, col6 = st.columns(2)

with col5:

    high_risk_table = filtered_df[
        filtered_df["risk_level"] == "High Risk"
    ][
        [
            "order_id",
            "state_name",
            "seller_state_name",
            "order_value",
            "delivery_delay_days"
        ]
    ].head(20)

    high_risk_table.columns = [
        "Order ID",
        "Customer State",
        "Seller State",
        "Order Value",
        "Delay (Days)"
    ]

    st.subheader("High Risk Orders")

    st.dataframe(
        high_risk_table,
        use_container_width=True
    )
    st.info(
    "The table highlights orders requiring immediate attention due to elevated operational risk."
    )
with col6:

    fig_revenue = px.bar(
        risk_revenue,
        x="risk_level",
        y="order_value",
        color="risk_level",
        title="Revenue by Risk Level",
        text_auto=".2s",
        color_discrete_map={
            "Low Risk": "#10B981",
            "Medium Risk": "#F59E0B",
            "High Risk": "#EF4444"
        }
    )

    fig_revenue.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig_revenue,
        use_container_width=True
    )
    highest_revenue_risk = (
    risk_revenue.sort_values(
        by="order_value",
        ascending=False
    )
    .iloc[0]["risk_level"]
    )

    st.info(
    f"💰 {highest_revenue_risk} orders currently contribute the largest share of revenue."
    )
st.markdown("---")

risk_trend = (
    filtered_df.groupby(
        [
            pd.Grouper(
                key="order_purchase_timestamp",
                freq="ME"
            ),
            "risk_level"
        ]
    )
    .size()
    .reset_index(name="orders")
)
risk_trend = risk_trend[
    risk_trend["order_purchase_timestamp"] < "2018-09-01"
]
fig_trend = px.line(
    risk_trend,
    x="order_purchase_timestamp",
    y="orders",
    color="risk_level",
    title="Risk Trend Over Time",
    markers=True,
    color_discrete_map={
        "Low Risk": "#10B981",
        "Medium Risk": "#F59E0B",
        "High Risk": "#EF4444"
    }
)

st.plotly_chart(
    fig_trend,
    use_container_width=True
)

latest_month = (
    risk_trend["order_purchase_timestamp"]
    .max()
)

latest_data = risk_trend[
    risk_trend["order_purchase_timestamp"]
    == latest_month
]

highest_risk_type = (
    latest_data.sort_values(
        by="orders",
        ascending=False
    )
    .iloc[0]["risk_level"]
)

st.info(
    f"📈 In the most recent period, {highest_risk_type} orders were the most frequently observed risk category."
)