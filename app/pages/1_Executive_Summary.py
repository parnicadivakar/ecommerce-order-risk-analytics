import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Executive Summary",
    page_icon="📊",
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

# =====================================================
# TITLE
# =====================================================

st.title("📊 Executive Summary")

st.markdown("---")

# =====================================================
# KPI CARDS
# =====================================================

total_orders = df["order_id"].nunique()

total_revenue = df["order_value"].sum()

high_risk_orders = (
    df[df["risk_level"] == "High Risk"]
    ["order_id"]
    .nunique()
)

avg_rating = round(
    df["review_score"].mean(),
    2
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "📦 Total Orders",
        f"{total_orders:,}"
    )

with col2:
    st.metric(
        "💰 Revenue",
        f"${total_revenue/1000000:.2f}M"
    )

with col3:
    st.metric(
        "⚠️ High Risk Orders",
        f"{high_risk_orders:,}"
    )

with col4:
    st.metric(
        "⭐ Avg Rating",
        avg_rating
    )

st.markdown("---")

# =====================================================
# RISK DISTRIBUTION
# =====================================================

risk_dist = (
    df["risk_level"]
    .value_counts()
    .reset_index()
)

risk_dist.columns = [
    "Risk Level",
    "Orders"
]

# =====================================================
# CUSTOMER SATISFACTION
# =====================================================

satisfaction = (
    df["customer_satisfaction"]
    .value_counts()
    .reset_index()
)

satisfaction.columns = [
    "Customer Satisfaction",
    "Orders"
]

# =====================================================
# ROW 1
# =====================================================

col1, col2 = st.columns(2)

with col1:

    fig_risk = px.pie(
        risk_dist,
        names="Risk Level",
        values="Orders",
        hole=0.45,
        title="Risk Distribution",
        color="Risk Level",
        color_discrete_map={
            "Low Risk": "#10B981",
            "Medium Risk": "#F59E0B",
            "High Risk": "#EF4444"
        }
    )

    st.plotly_chart(
        fig_risk,
        use_container_width=True
    )
    st.info(
    "73% of orders are classified as Low Risk, while 17% are High Risk, highlighting opportunities for proactive risk mitigation."
    )
with col2:

    fig_sat = px.pie(
        satisfaction,
        names="Customer Satisfaction",
        values="Orders",
        hole=0.45,
        title="Customer Satisfaction Distribution",
        color="Customer Satisfaction",
        color_discrete_map={
            "Satisfied": "#06B6D4",
            "Neutral": "#F59E0B",
            "Dissatisfied": "#EF4444",
            "No Review": "#7C3AED"
        }
    )

    st.plotly_chart(
        fig_sat,
        use_container_width=True
    )
    st.info(
    "More than 74% of customers are satisfied, indicating strong overall service performance."
     )
# =====================================================
# Top States by High Risk Orders
# =====================================================
top_states = (
    df[df["risk_level"] == "High Risk"]
    .groupby("customer_state")["order_id"]
    .nunique()
    .reset_index()
    .sort_values(
        by="order_id",
        ascending=False
    )
    .head(10)
)
# =====================================================
# TOP PRODUCT CATEGORIES
# =====================================================

top_categories = (
    df[df["risk_level"] == "High Risk"]
    .groupby("product_category_name")["order_id"]
    .count()
    .reset_index()
    .sort_values(
        by="order_id",
        ascending=False
    )
    .head(10)
)

# =====================================================
# ROW 2
# =====================================================

col3, col4 = st.columns(2)

with col3:

    fig_states = px.bar(
        top_states,
        x="customer_state",
        y="order_id",
        title="Top States with High Risk Orders",
        color_discrete_sequence=["#2563EB"]
    )

    fig_states.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig_states,
        use_container_width=True
    )
    st.info(
    "São Paulo and Rio de Janeiro have the highest number of high-risk orders."
    )
with col4:

    fig_categories = px.bar(
        top_categories,
        x="order_id",
        y="product_category_name",
        orientation="h",
        title="Top High Risk Product Categories",
        color_discrete_sequence=["#10B981"]
    )

    fig_categories.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig_categories,
        use_container_width=True
    )
    st.info(
    "Home, furniture and technology-related categories account for the largest share of high-risk orders."
    )
# =====================================================
# REVENUE BY RISK
# =====================================================

risk_revenue = (
    df.groupby("risk_level")["order_value"]
    .sum()
    .reset_index()
)

# =====================================================
# DELIVERY STATUS
# =====================================================

delivery_status = (
    df["delivery_status"]
    .value_counts()
    .reset_index()
)

delivery_status.columns = [
    "Delivery Status",
    "Orders"
]

# =====================================================
# ROW 3
# =====================================================

col5, col6 = st.columns(2)

with col5:

    fig_rev = px.bar(
        risk_revenue,
        x="risk_level",
        y="order_value",
        title="Revenue by Risk Level",
        color="risk_level",
        color_discrete_map={
            "Low Risk": "#10B981",
            "Medium Risk": "#F59E0B",
            "High Risk": "#EF4444"
        }
    )

    st.plotly_chart(
        fig_rev,
        use_container_width=True
    )
    st.info(
    "A significant portion of revenue is associated with risky orders, highlighting potential revenue exposure."
    )
with col6:

    fig_delivery = px.pie(
        delivery_status,
        names="Delivery Status",
        values="Orders",
        hole=0.45,
        title="Delivery Status Distribution",
        color="Delivery Status",
        color_discrete_map={
            "On Time": "#10B981",
            "Medium Delay": "#F59E0B",
            "High Delay": "#EF4444",
            "Unknown": "#7C3AED"
        }
    )

    st.plotly_chart(
        fig_delivery,
        use_container_width=True
    )
    st.info(
    "Over 90% of orders are delivered on time, while delayed deliveries remain a key driver of customer dissatisfaction."
    )
# =====================================================
# MONTHLY RISK TREND
# =====================================================

risk_trend = (
    df.groupby(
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
    title="Monthly Risk Trend",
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
st.info(
    "Risk levels increased as order volumes grew, indicating the need for continuous monitoring of operational performance."
)