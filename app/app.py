import streamlit as st

st.set_page_config(
    page_title="E-Commerce Order Risk Analytics",
    page_icon="📦",
    layout="wide"
)

# =========================
# CSS
# =========================

st.markdown("""
<style>

#MainMenu {
    visibility:hidden;
}

footer {
    visibility:hidden;
}

header {
    visibility:hidden;
}

[data-testid="stSidebar"] {
    display:none;
}

[data-testid="collapsedControl"] {
    display:none;
}

.block-container{
    padding-top:0rem;
    padding-bottom:0rem;
    padding-left:2rem;
    padding-right:2rem;
}

.stApp{
    background-color:#123F79;
}

/* Title */

.title{
    text-align:center;
    color:white;
    font-size:55px;
    font-weight:bold;
    margin-top:15px;
    margin-bottom:20px;
}

/* Menu Buttons */

div.stButton > button{
    width:100%;
    background-color:#123F79;
    color:white;
    border:none;
    font-size:30px;
    font-weight:500;
    text-align:left;
    padding:20px;
    margin-top:20px;
}

div.stButton > button:hover{
    background-color:#123F79;
    color:#A7D8FF;
}

</style>
""", unsafe_allow_html=True)

# =========================
# TITLE
# =========================

st.markdown("""
<div class="title">
📦 E-COMMERCE ORDER RISK ANALYTICS<br>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div style='text-align:center;
color:white;
font-size:20px;
margin-bottom:20px;'>

Predict At-Risk Orders Before Delivery and Improve Customer Satisfaction Through Data-Driven Decision Making

</div>
""", unsafe_allow_html=True)

# =========================
# LAYOUT
# =========================

left, right = st.columns([1.1, 1.4])

# =========================
# LEFT SIDE MENU
# =========================

with left:

    st.write("")
    st.write("")

    if st.button("➜ EXECUTIVE SUMMARY"):
        st.switch_page("pages/1_Executive_Summary.py")

    st.write("")

    if st.button("➜ ORDER RISK ANALYTICS"):
        st.switch_page("pages/2_Order_Risk_Analytics.py")

    st.write("")

    if st.button("➜ CUSTOMER SATISFACTION"):
        st.switch_page("pages/3_Customer_Satisfaction.py")

    st.write("")

    if st.button("➜ DELIVERY PERFORMANCE"):
        st.switch_page("pages/4_Delivery_Performance.py")

    st.write("")

    if st.button("➜ ML RISK PREDICTION"):
        st.switch_page("pages/5_ML_Risk_Prediction.py")

# =========================
# RIGHT SIDE IMAGE
# =========================

import os

with right:

    image_path = os.path.join(
        os.path.dirname(__file__),
        "assets",
        "landing.png"
    )

    st.image(
        image_path,
        width=700
    )