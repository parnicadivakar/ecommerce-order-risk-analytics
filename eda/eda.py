import pandas as pd
from sqlalchemy import create_engine

import matplotlib.pyplot as plt
import seaborn as sns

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
# BASIC INFORMATION
# =====================================================

print("\nDataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nSummary Statistics:")
print(df.describe())

# =====================================================
# GRAPH 1
# RISK LEVEL DISTRIBUTION
# =====================================================

plt.figure(figsize=(8,5))

risk_counts = df["risk_level"].value_counts()

plt.bar(
    risk_counts.index,
    risk_counts.values,
    color=["#2ecc71", "#f39c12", "#e74c3c"]
)

plt.title("Risk Level Distribution")
plt.xlabel("Risk Level")
plt.ylabel("Number of Orders")

plt.show()

# =====================================================
# GRAPH 2
# REVIEW SCORE BY RISK
# =====================================================

review_risk = (
    df.groupby("risk_level")["review_score"]
    .mean()
    .reset_index()
)

plt.figure(figsize=(8,5))

plt.bar(
    review_risk["risk_level"],
    review_risk["review_score"],
    color=["#2ecc71", "#f39c12", "#e74c3c"]
)

plt.title("Average Review Score by Risk Level")
plt.xlabel("Risk Level")
plt.ylabel("Average Review Score")

plt.show()

# =====================================================
# GRAPH 3
# DELIVERY DELAY BY RISK
# =====================================================

delay_risk = (
    df.groupby("risk_level")["delivery_delay_days"]
    .mean()
    .reset_index()
)

plt.figure(figsize=(8,5))

plt.bar(
    delay_risk["risk_level"],
    delay_risk["delivery_delay_days"],
    color=["#2ecc71", "#f39c12", "#e74c3c"]
)

plt.title("Average Delivery Delay by Risk Level")
plt.xlabel("Risk Level")
plt.ylabel("Average Delay Days")

plt.show()

# =====================================================
# GRAPH 4
# ORDER VALUE BY RISK
# =====================================================

order_risk = (
    df.groupby("risk_level")["order_value"]
    .mean()
    .reset_index()
)

plt.figure(figsize=(8,5))

plt.bar(
    order_risk["risk_level"],
    order_risk["order_value"],
    color=["#3498db", "#9b59b6", "#1abc9c"]
)

plt.title("Average Order Value by Risk Level")
plt.xlabel("Risk Level")
plt.ylabel("Average Order Value")

plt.show()

# =====================================================
# GRAPH 5
# FREIGHT VALUE BY RISK
# =====================================================

freight_risk = (
    df.groupby("risk_level")["freight_value"]
    .mean()
    .reset_index()
)

plt.figure(figsize=(8,5))

plt.bar(
    freight_risk["risk_level"],
    freight_risk["freight_value"],
    color=["#16a085", "#2980b9", "#8e44ad"]
)

plt.title("Average Freight Cost by Risk Level")
plt.xlabel("Risk Level")
plt.ylabel("Average Freight Cost")

plt.show()

# =====================================================
# GRAPH 6
# PRODUCT PRICE BY RISK
# =====================================================

price_risk = (
    df.groupby("risk_level")["price"]
    .mean()
    .reset_index()
)

plt.figure(figsize=(8,5))

plt.bar(
    price_risk["risk_level"],
    price_risk["price"],
    color=["#e67e22", "#3498db", "#2ecc71"]
)

plt.title("Average Product Price by Risk Level")
plt.xlabel("Risk Level")
plt.ylabel("Average Product Price")

plt.show()

# =====================================================
# GRAPH 7
# TOP STATES WITH HIGH RISK ORDERS
# =====================================================

high_risk_states = (
    df[df["risk_level"] == "High Risk"]
    ["customer_state"]
    .value_counts()
    .head(10)
)

plt.figure(figsize=(10,5))

plt.bar(
    high_risk_states.index,
    high_risk_states.values,
    color="#e74c3c"
)

plt.title("Top 10 States with High Risk Orders")
plt.xlabel("Customer State")
plt.ylabel("Number of High Risk Orders")

plt.show()
# =====================================================
# GRAPH 8
# CORRELATION HEATMAP
# =====================================================

features = [
    "price",
    "freight_value",
    "order_value"
]

plt.figure(figsize=(7,5))

sns.heatmap(
    df[features].corr(),
    annot=True,
    cmap="coolwarm"
)

plt.title("Feature Correlation Heatmap")

plt.show()

# =====================================================
# GRAPH 9
# CUSTOMER SATISFACTION DISTRIBUTION
# =====================================================

satisfaction_counts = (
    df["customer_satisfaction"]
    .value_counts()
)

plt.figure(figsize=(8,5))

plt.bar(
    satisfaction_counts.index,
    satisfaction_counts.values,
    color=["#2ecc71", "#f39c12", "#e74c3c", "#95a5a6"]
)

plt.title("Customer Satisfaction Distribution")
plt.xlabel("Customer Satisfaction")
plt.ylabel("Number of Orders")

plt.show()

# =====================================================
# GRAPH 10
# TOP HIGH RISK PRODUCT CATEGORIES
# =====================================================

risk_categories = (
    df[df["risk_level"] == "High Risk"]
    ["product_category_name"]
    .value_counts()
    .head(10)
)

plt.figure(figsize=(10,5))

plt.bar(
    risk_categories.index,
    risk_categories.values,
    color="#e74c3c"
)

plt.title("Top 10 Product Categories with High Risk Orders")
plt.xlabel("Product Category")
plt.ylabel("Number of High Risk Orders")

plt.xticks(rotation=45)

plt.show()

# =====================================================
# GRAPH 11
# CUSTOMER SATISFACTION VS DELIVERY DELAY
# =====================================================

plt.figure(figsize=(10,6))

sns.scatterplot(
    data=df,
    x="delivery_delay_days",
    y="review_score",
    hue="risk_level",
    alpha=0.6
)

plt.title("Customer Satisfaction vs Delivery Delay")
plt.xlabel("Delivery Delay (Days)")
plt.ylabel("Review Score")

plt.show()
# =====================================================
# INSIGHTS
# =====================================================

print("\nEDA COMPLETED SUCCESSFULLY")

