import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Customer Satisfaction",
    page_icon="😊",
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

df["state_name"] = df["customer_state"].map(state_mapping)

# =====================================================
# PAGE TITLE
# =====================================================

st.title("😊 Customer Satisfaction Dashboard")

st.markdown("---")

# =====================================================
# FILTERS
# =====================================================

col1, col2 = st.columns(2)

with col1:

    state_filter = st.selectbox(
        "Customer State",
        ["All"]
        + sorted(
            df["state_name"]
            .dropna()
            .unique()
            .tolist()
        )
    )

with col2:

    category_filter = st.selectbox(
        "Product Category",
        ["All"]
        + sorted(
            df["product_category_name"]
            .dropna()
            .unique()
            .tolist()
        )
    )

filtered_df = df.copy()

if state_filter != "All":
    filtered_df = filtered_df[
        filtered_df["state_name"] == state_filter
    ]

if category_filter != "All":
    filtered_df = filtered_df[
        filtered_df["product_category_name"]
        == category_filter
    ]

# =====================================================
# KPI CARDS
# =====================================================

avg_rating = round(
    filtered_df["review_score"].mean(),
    2
)

satisfied_orders = len(
    filtered_df[
        filtered_df["customer_satisfaction"]
        == "Satisfied"
    ]
)

dissatisfied_orders = len(
    filtered_df[
        filtered_df["customer_satisfaction"]
        == "Dissatisfied"
    ]
)

positive_review_pct = round(
    (
        len(
            filtered_df[
                filtered_df["review_score"] >= 4
            ]
        )
        / len(filtered_df)
    ) * 100,
    2
)
nps_score = round(
    (
        satisfied_orders
        - dissatisfied_orders
    ) / len(filtered_df) * 100,
    2
)

c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    st.metric(
        "⭐ Avg Review Score",
        avg_rating
    )

with c2:
    st.metric(
        "😊 Satisfied Orders",
        f"{satisfied_orders:,}"
    )

with c3:
    st.metric(
        "😞 Dissatisfied Orders",
        f"{dissatisfied_orders:,}"
    )

with c4:
    st.metric(
        "👍 Positive Reviews %",
        f"{positive_review_pct}%"
    )
with c5:
    st.metric(
        "📈 Satisfaction Index",
        f"{nps_score}"
    )
st.markdown("---")

# =====================================================
# REVIEW SCORE DISTRIBUTION
# =====================================================

review_dist = (
    filtered_df.groupby("review_score")
    .size()
    .reset_index(name="count")
)

# =====================================================
# AVERAGE REVIEW SCORE BY RISK LEVEL
# =====================================================

risk_rating = (
    filtered_df.groupby("risk_level")
    ["review_score"]
    .mean()
    .reset_index()
)

# =====================================================
# ROW 1
# =====================================================

col3, col4 = st.columns(2)

with col3:

    fig1 = px.bar(
        review_dist,
        x="review_score",
        y="count",
        text_auto=True,
        title="Review Score Distribution",
        color_discrete_sequence=["#2563EB"]
    )

    fig1.update_layout(
        xaxis_title="Review Score",
        yaxis_title="Number of Reviews"
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )
    top_review = (
    review_dist.sort_values(
        by="count",
        ascending=False
    )
    .iloc[0]["review_score"]
    )

    st.info(
    f"⭐ Review score {top_review} is the most frequently submitted rating."
    )

with col4:

    fig2 = px.bar(
        risk_rating,
        x="risk_level",
        y="review_score",
        text_auto=".2f",
        title="Average Review Score by Risk Level",
        color="risk_level",
        color_discrete_map={
            "Low Risk": "#10B981",
            "Medium Risk": "#F59E0B",
            "High Risk": "#EF4444"
        }
    )

    fig2.update_layout(
        xaxis_title="Risk Level",
        yaxis_title="Average Review Score"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )
    best_risk = (
    risk_rating.sort_values(
        by="review_score",
        ascending=False
    )
    .iloc[0]["risk_level"]
    )

    st.info(
    f"✅ {best_risk} orders receive the highest customer ratings."
    )
# =====================================================
# AVERAGE REVIEW SCORE BY DELIVERY STATUS
# =====================================================

delivery_rating = (
    filtered_df.groupby("delivery_status")
    ["review_score"]
    .mean()
    .reset_index()
)

# =====================================================
# LOWEST RATED PRODUCT CATEGORIES
# =====================================================

category_rating = (
    filtered_df.groupby(
        "product_category_name"
    )["review_score"]
    .mean()
    .reset_index()
)

category_rating = (
    category_rating.sort_values(
        "review_score"
    )
    .head(10)
)

# =====================================================
# ROW 2
# =====================================================

col5, col6 = st.columns(2)

with col5:

    fig3 = px.bar(
        delivery_rating,
        x="delivery_status",
        y="review_score",
        text_auto=".2f",
        title="Average Review Score by Delivery Status",
        color="delivery_status",
        color_discrete_map={
            "On Time": "#10B981",
            "Medium Delay": "#F59E0B",
            "High Delay": "#EF4444",
            "Unknown": "#7C3AED"
        }
    )

    fig3.update_layout(
        xaxis_title="Delivery Status",
        yaxis_title="Average Review Score"
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )
    best_delivery = (
    delivery_rating.sort_values(
        by="review_score",
        ascending=False
    )
    .iloc[0]["delivery_status"]
    )

    st.info(
    f"🚚 {best_delivery} deliveries achieve the highest customer satisfaction."
    )
with col6:

    fig4 = px.bar(
        category_rating,
        x="review_score",
        y="product_category_name",
        orientation="h",
        title="Lowest Rated Product Categories",
        color_discrete_sequence=["#EF4444"]
    )

    fig4.update_layout(
        xaxis_title="Average Review Score",
        yaxis_title="Product Category"
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )
    lowest_category = (
    category_rating.iloc[0]["product_category_name"]
    )

    lowest_score = round(
    category_rating.iloc[0]["review_score"],
    2
    )

    st.info(
    f"📦 {lowest_category} has the lowest average review score of {lowest_score}."
    )
# =====================================================
# CUSTOMER SATISFACTION DISTRIBUTION
# =====================================================

sat_dist = (
    filtered_df.groupby(
        "customer_satisfaction"
    )
    .size()
    .reset_index(name="count")
)

fig5 = px.bar(
    sat_dist,
    x="customer_satisfaction",
    y="count",
    text_auto=True,
    title="Customer Satisfaction Distribution",
    color="customer_satisfaction",
    color_discrete_map={
        "Satisfied": "#10B981",
        "Neutral": "#F59E0B",
        "Dissatisfied": "#EF4444",
        "No Review": "#7C3AED"
    }
)

fig5.update_layout(
    xaxis_title="Customer Satisfaction",
    yaxis_title="Orders"
)

st.plotly_chart(
    fig5,
    use_container_width=True
)
top_satisfaction = (
    sat_dist.sort_values(
        by="count",
        ascending=False
    )
    .iloc[0]["customer_satisfaction"]
)

st.info(
    f"😊 Most customers fall under the '{top_satisfaction}' category."
)
