import streamlit as st
import pandas as pd
import plotly.express as px
import pickle
import numpy as np
from sqlalchemy import create_engine

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="ML Risk Prediction",
    page_icon="🤖",
    layout="wide"
)

# =====================================================
# LOAD MODEL
# =====================================================

with open(
    "final_xgboost_model.pkl",
    "rb"
) as file:

    model = pickle.load(file)

with open(
    "customer_encoder.pkl",
    "rb"
) as file:

    customer_encoder = pickle.load(file)

with open(
    "seller_encoder.pkl",
    "rb"
) as file:

    seller_encoder = pickle.load(file)

with open(
    "risk_encoder.pkl",
    "rb"
) as file:

    risk_encoder = pickle.load(file)

# =====================================================
# DATABASE
# =====================================================

engine = create_engine(
    "postgresql://postgres:root123@localhost:5432/order_risk_analytics"
)

query = """
SELECT *
FROM ecommerce.master_order_risk_enhanced
"""

df = pd.read_sql(
    query,
    engine
)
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
# =====================================================
# TITLE
# =====================================================

st.title("🤖 Machine Learning Risk Prediction")

st.markdown(
    """
    Predict order risk before delivery using a trained
    XGBoost machine learning model.
    """
)

st.markdown("---")

# =====================================================
# KPI CARDS
# =====================================================

c1, c2, c3, c4 = st.columns(4)

with c1:

    st.metric(
        "Best Model",
        "XGBoost"
    )

with c2:

    st.metric(
        "Accuracy",
        "49.69%"
    )

with c3:

    st.metric(
        "Risk Classes",
        "3"
    )

with c4:

    st.metric(
        "Records Used",
        "99,441"
    )

st.markdown("---")

# =====================================================
# MODEL COMPARISON
# =====================================================

model_df = pd.DataFrame({

    "Model": [
        "XGBoost",
        "Random Forest",
        "Gradient Boosting"
    ],

    "Accuracy": [
        49.69,
        47.80,
        45.60
    ]
})

# =====================================================
# FEATURE IMPORTANCE
# =====================================================

feature_df = pd.DataFrame({

    "Feature": [
        "Customer State",
        "Seller State",
        "Product Weight",
        "Product Length",
        "Freight Value",
        "Price",
        "Product Height",
        "Product Width"
    ],

    "Importance": [
        0.146588,
        0.128561,
        0.123318,
        0.122771,
        0.121495,
        0.121348,
        0.120062,
        0.115857
    ]
})

# =====================================================
# VISUALIZATIONS
# =====================================================

col1, col2 = st.columns(2)

with col1:

    fig1 = px.bar(
        model_df,
        x="Model",
        y="Accuracy",
        text="Accuracy",
        title="Model Comparison",
        color="Model"
    )

    fig1.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

with col2:

    fig2 = px.bar(
        feature_df,
        x="Importance",
        y="Feature",
        orientation="h",
        title="Feature Importance",
        color_discrete_sequence=["#7C3AED"]
    )

    fig2.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

st.markdown("---")

# =====================================================
# CLASSIFICATION REPORT
# =====================================================

st.subheader("📋 Classification Report")

report_df = pd.DataFrame({

    "Class": [
        "High Risk",
        "Low Risk",
        "Medium Risk"
    ],

    "Precision": [
        0.26,
        0.80,
        0.13
    ],

    "Recall": [
        0.41,
        0.54,
        0.33
    ],

    "F1 Score": [
        0.32,
        0.64,
        0.19
    ]
})

st.dataframe(
    report_df,
    use_container_width=True
)

st.markdown("---")

# =====================================================
# PREDICT EXISTING ORDER
# =====================================================

st.subheader("🔮 Predict Existing Order")

selected_order = st.selectbox(
    "Select Order ID",
    sorted(
        df["order_id"]
        .astype(str)
        .unique()
        .tolist()
    )
)

order_data = df[
    df["order_id"].astype(str)
    == selected_order
].iloc[0]

st.write("### Selected Order Details")

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Price",
        f"${order_data['price']:.2f}"
    )

with col2:

    st.metric(
        "Freight Value",
        f"${order_data['freight_value']:.2f}"
    )

with col3:

    st.metric(
        "Order Value",
        f"${order_data['order_value']:.2f}"
    )

if st.button(
    "Predict Risk"
):

    customer_encoded = (
        customer_encoder.transform(
            [order_data["customer_state"]]
        )[0]
    )

    seller_encoded = (
        seller_encoder.transform(
            [order_data["seller_state"]]
        )[0]
    )

    features = np.array(
        [[
            order_data["price"],
            order_data["freight_value"],
            order_data["product_weight_g"],
            order_data["product_length_cm"],
            order_data["product_height_cm"],
            order_data["product_width_cm"],
            customer_encoded,
            seller_encoded
        ]]
    )

    prediction = model.predict(
        features
    )[0]

    predicted_risk = (
        risk_encoder.inverse_transform(
            [prediction]
        )[0]
    )

    confidence = (
        model.predict_proba(
            features
        ).max()
        * 100
    )

    if predicted_risk == "High Risk":

        st.error(
            f"🔴 Predicted Risk: {predicted_risk}"
        )

    elif predicted_risk == "Medium Risk":

        st.warning(
            f"🟠 Predicted Risk: {predicted_risk}"
        )

    else:

        st.success(
            f"🟢 Predicted Risk: {predicted_risk}"
        )

    st.metric(
        "Prediction Confidence",
        f"{confidence:.2f}%"
    )

    st.markdown("---")

    st.subheader("📦 Order Details")
    customer_state_full = state_mapping.get(
    order_data["customer_state"],
    order_data["customer_state"]
    )

    seller_state_full = state_mapping.get(
    order_data["seller_state"],
    order_data["seller_state"]
    )

    st.info(
        f"""
        • Customer State: {customer_state_full}

        • Seller State: {seller_state_full}

        • Freight Value: ${order_data['freight_value']:.2f}

        • Product Weight: {order_data['product_weight_g']} g

        These are among the most influential
        factors used by the model to determine risk.
        """
    )

    st.subheader("🎯 Recommended Business Action")

    if predicted_risk == "High Risk":

        st.error(
            """
            • Contact customer proactively.

            • Prioritize shipment monitoring.

            • Investigate seller performance.

            • Offer support or compensation if needed.
            """
        )

    elif predicted_risk == "Medium Risk":

        st.warning(
            """
            • Monitor shipment progress.

            • Send delivery updates.

            • Track seller performance closely.
            """
        )

    else:

        st.success(
            """
            • Order appears stable.

            • Continue normal fulfillment process.
            """
        )

st.markdown("---")