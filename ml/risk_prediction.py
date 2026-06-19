import pandas as pd
from sqlalchemy import create_engine
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from xgboost import XGBClassifier

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

import matplotlib.pyplot as plt
import seaborn as sns
import pickle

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

print("Dataset Loaded Successfully")
print(df.shape)

# =====================================================
# FEATURE SELECTION
# =====================================================
ml_df = df[
    [
        "price",
        "freight_value",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
        "customer_state",
        "seller_state",
        "risk_level"
    ]
].copy()

ml_df.dropna(inplace=True)

print("\nAfter Removing Null Values:")
print(ml_df.shape)

# =====================================================
# ENCODE FEATURES
# =====================================================

customer_encoder = LabelEncoder()
seller_encoder = LabelEncoder()

ml_df["customer_state"] = customer_encoder.fit_transform(
    ml_df["customer_state"]
)

ml_df["seller_state"] = seller_encoder.fit_transform(
    ml_df["seller_state"]
)

risk_encoder = LabelEncoder()

ml_df["risk_level"] = risk_encoder.fit_transform(
    ml_df["risk_level"]
)

print("\nRisk Level Mapping:")

for risk, code in zip(
    risk_encoder.classes_,
    risk_encoder.transform(
        risk_encoder.classes_
    )
):
    print(risk, "=", code)

# =====================================================
# FEATURES AND TARGET
# =====================================================

X = ml_df.drop("risk_level", axis=1)
y = ml_df["risk_level"]

# =====================================================
# TRAIN TEST SPLIT
# =====================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# =====================================================
# XGBOOST MODEL
# =====================================================

print("\n==============================")
print("XGBOOST")
print("==============================")
sample_weights = compute_sample_weight(
    class_weight="balanced",
    y=y_train
)

xgb_model = XGBClassifier(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.1,
    random_state=42,
    eval_metric="mlogloss"
)

xgb_model.fit(X_train, y_train,sample_weight=sample_weights)

y_pred = xgb_model.predict(X_test)

y_prob = xgb_model.predict_proba(X_test)

accuracy = accuracy_score(
    y_test,
    y_pred
)

print(
    "XGBoost Accuracy:",
    round(accuracy * 100, 2),
    "%"
)

print(
    classification_report(
        y_test,
        y_pred
    )
)

# =====================================================
# CONFUSION MATRIX
# =====================================================

cm = confusion_matrix(
    y_test,
    y_pred
)

plt.figure(figsize=(6, 5))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Greens"
)

plt.title("XGBoost Confusion Matrix")
plt.xlabel("Predicted")
plt.ylabel("Actual")

plt.show()

# =====================================================
# FEATURE IMPORTANCE
# =====================================================

importance = pd.DataFrame(
    {
        "Feature": X.columns,
        "Importance": xgb_model.feature_importances_
    }
)

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nFeature Importance:")
print(importance)

plt.figure(figsize=(10, 5))

plt.bar(
    importance["Feature"],
    importance["Importance"]
)

plt.xticks(rotation=45)

plt.title("XGBoost Feature Importance")
plt.xlabel("Features")
plt.ylabel("Importance")

plt.show()

# =====================================================
# SAVE MODEL
# =====================================================

with open(
    "final_xgboost_model.pkl",
    "wb"
) as file:

    pickle.dump(
        xgb_model,
        file
    )

with open(
    "customer_encoder.pkl",
    "wb"
) as file:

    pickle.dump(
        customer_encoder,
        file
    )

with open(
    "seller_encoder.pkl",
    "wb"
) as file:

    pickle.dump(
        seller_encoder,
        file
    )

with open(
    "risk_encoder.pkl",
    "wb"
) as file:

    pickle.dump(
        risk_encoder,
        file
    )

print("\nFinal XGBoost Model Saved Successfully")
print("Encoders Saved Successfully")