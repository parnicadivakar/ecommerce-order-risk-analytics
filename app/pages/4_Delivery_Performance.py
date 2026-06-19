import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Delivery Performance",
    page_icon="🚚",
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

df["customer_state_name"] = df["customer_state"].map(state_mapping)
df["seller_state_name"] = df["seller_state"].map(state_mapping)

# =====================================================
# PAGE TITLE
# =====================================================

st.title("🚚 Delivery Performance Dashboard")

st.markdown("---")

# =====================================================
# FILTERS
# =====================================================

col1, col2 = st.columns(2)

with col1:

    customer_state_filter = st.selectbox(
        "Customer State",
        ["All"]
        + sorted(
            df["customer_state_name"]
            .dropna()
            .unique()
            .tolist()
        )
    )

with col2:

    seller_state_filter = st.selectbox(
        "Seller State",
        ["All"]
        + sorted(
            df["seller_state_name"]
            .dropna()
            .unique()
            .tolist()
        )
    )

filtered_df = df.copy()

if customer_state_filter != "All":
    filtered_df = filtered_df[
        filtered_df["customer_state_name"]
        == customer_state_filter
    ]

if seller_state_filter != "All":
    filtered_df = filtered_df[
        filtered_df["seller_state_name"]
        == seller_state_filter
    ]

# =====================================================
# KPI CARDS
# =====================================================

avg_delay = round(
    filtered_df["delivery_delay_days"]
    .fillna(0)
    .mean(),
    2
)

on_time = len(
    filtered_df[
        filtered_df["delivery_status"]
        == "On Time"
    ]
)

medium_delay = len(
    filtered_df[
        filtered_df["delivery_status"]
        == "Medium Delay"
    ]
)

high_delay = len(
    filtered_df[
        filtered_df["delivery_status"]
        == "High Delay"
    ]
)
on_time_percentage = round(
    (on_time / len(filtered_df)) * 100,
    2
)
k1, k2, k3, k4, k5 = st.columns(5)


with k1:
    st.metric(
        "🚚 Avg Delay",
        f"{avg_delay} Days"
    )

with k2:
    st.metric(
        "✅ On Time Orders",
        f"{on_time:,}"
    )

with k3:
    st.metric(
        "🟠 Medium Delay",
        f"{medium_delay:,}"
    )

with k4:
    st.metric(
        "🔴 High Delay",
        f"{high_delay:,}"
    )
with k5:
    st.metric(
        "📈 On-Time %",
        f"{on_time_percentage}%"
    )
st.markdown("---")

# =====================================================
# DELIVERY STATUS DISTRIBUTION
# =====================================================

delivery_dist = (
    filtered_df.groupby("delivery_status")
    .size()
    .reset_index(name="orders")
)

# =====================================================
# AVERAGE DELAY BY SELLER STATE
# =====================================================

seller_delay = (
    filtered_df.groupby("seller_state_name")
    ["delivery_delay_days"]
    .mean()
    .reset_index()
)

seller_delay = (
    seller_delay.sort_values(
        by="delivery_delay_days",
        ascending=False
    )
    .head(10)
)

# =====================================================
# ROW 1
# =====================================================

c1, c2 = st.columns(2)

with c1:

    fig1 = px.bar(
        delivery_dist,
        x="delivery_status",
        y="orders",
        text_auto=True,
        title="Delivery Status Distribution",
        color="delivery_status",
        color_discrete_map={
            "On Time":"#10B981",
            "Medium Delay":"#F59E0B",
            "High Delay":"#EF4444",
            "Unknown":"#7C3AED"
        }
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )
    top_delivery = (
    delivery_dist.sort_values(
        by="orders",
        ascending=False
    )
    .iloc[0]["delivery_status"]
    )

    st.info(
    f"🚚 Most orders fall under the '{top_delivery}' delivery category."
    ) 

with c2:

    fig2 = px.bar(
        seller_delay,
        x="seller_state_name",
        y="delivery_delay_days",
        text_auto=".1f",
        title="Average Delay by Seller State",
        color_discrete_sequence=["#2563EB"]
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )
    worst_state = (
    seller_delay.iloc[0]["seller_state_name"]
    )

    worst_delay = round(
    seller_delay.iloc[0]["delivery_delay_days"],
    1
    )

    st.info(
    f"📍 {worst_state} has the highest average delivery delay of {worst_delay} days."
    )
# =====================================================
# DELIVERY DELAY BY PRODUCT CATEGORY
# =====================================================

category_delay = (
    filtered_df.groupby(
        "product_category_name"
    )["delivery_delay_days"]
    .mean()
    .reset_index()
)

category_delay = (
    category_delay.sort_values(
        by="delivery_delay_days",
        ascending=False
    )
    .head(10)
)

# =====================================================
# ORDER VALUE BY DELIVERY STATUS
# =====================================================

value_status = (
    filtered_df.groupby(
        "delivery_status"
    )["order_value"]
    .sum()
    .reset_index()
)

# =====================================================
# ROW 2
# =====================================================

c3, c4 = st.columns(2)

with c3:

    fig3 = px.bar(
        category_delay,
        x="delivery_delay_days",
        y="product_category_name",
        orientation="h",
        title="Most Delayed Product Categories",
        color_discrete_sequence=["#EF4444"]
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )
    worst_category = (
    category_delay.iloc[0]["product_category_name"]
    )

    st.info(
    f"📦 {worst_category} experiences the longest delivery delays."
    )
with c4:

    fig4 = px.bar(
        value_status,
        x="delivery_status",
        y="order_value",
        text_auto=".2s",
        title="Order Value by Delivery Status",
        color="delivery_status",
        color_discrete_map={
            "On Time":"#10B981",
            "Medium Delay":"#F59E0B",
            "High Delay":"#EF4444",
            "Unknown":"#7C3AED"
        }
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )
    highest_value_status = (
    value_status.sort_values(
        by="order_value",
        ascending=False
    )
    .iloc[0]["delivery_status"]
    )

    st.info(
    f"💰 {highest_value_status} deliveries contribute the largest share of order value."
    )
# =====================================================
# DELIVERY DELAY VS RISK LEVEL
# =====================================================

risk_delay = (
    filtered_df.groupby(
        "risk_level"
    )["delivery_delay_days"]
    .mean()
    .reset_index()
)

fig5 = px.bar(
    risk_delay,
    x="risk_level",
    y="delivery_delay_days",
    text_auto=".1f",
    title="Average Delivery Delay by Risk Level",
    color="risk_level",
    color_discrete_map={
        "Low Risk":"#10B981",
        "Medium Risk":"#F59E0B",
        "High Risk":"#EF4444"
    }
)

st.plotly_chart(
    fig5,
    use_container_width=True
)
highest_risk_delay = (
    risk_delay.sort_values(
        by="delivery_delay_days",
        ascending=False
    )
    .iloc[0]["risk_level"]
)

st.info(
    f"⚠️ {highest_risk_delay} orders experience the highest average delivery delays."
)
