"""
04_attrition_prediction_model.py
----------------------------------
Builds a machine-learning model to predict employee attrition.

Steps:
  1. Load + encode the dataset
  2. Train/test split
  3. Train Logistic Regression (interpretable baseline)
  4. Train Random Forest (better accuracy)
  5. Evaluate both (accuracy, precision, recall, F1, ROC-AUC)
  6. Feature importance (what drives attrition?)
  7. Score EVERY employee with an attrition risk probability and
     export employee_risk_scores.csv -- this feeds the Power BI
     "Risk List" page in Week 3.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "IBM HR Analytics Employee Attrition dataset.csv")
CHART_DIR = os.path.join(BASE_DIR, "python", "charts")
OUTPUT_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(CHART_DIR, exist_ok=True)

RANDOM_STATE = 42


def main():
    df = pd.read_csv(CSV_PATH)
    employee_ids = df["EmployeeNumber"].copy()

    # ---- Drop non-informative columns ----
    df = df.drop(columns=["EmployeeCount", "Over18", "StandardHours", "EmployeeNumber"],
                  errors="ignore")

    # ---- Encode target ----
    df["Attrition"] = df["Attrition"].map({"Yes": 1, "No": 0})

    # ---- Encode categorical features (Label Encoding for simplicity;
    #      tree models handle this fine, and LogReg gets scaled below) ----
    categorical_cols = df.select_dtypes(include="object").columns.tolist()
    encoders = {}
    for col in categorical_cols:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col])
        encoders[col] = le

    X = df.drop(columns=["Attrition"])
    y = df["Attrition"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    # ---------------------------------------------------------
    # Logistic Regression (scaled features)
    # ---------------------------------------------------------
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    logreg = LogisticRegression(max_iter=1000, class_weight="balanced",
                                 random_state=RANDOM_STATE)
    logreg.fit(X_train_scaled, y_train)
    logreg_pred = logreg.predict(X_test_scaled)
    logreg_proba = logreg.predict_proba(X_test_scaled)[:, 1]

    # ---------------------------------------------------------
    # Random Forest
    # Note: class_weight="balanced_subsample" + shallower trees give
    # the minority "Left" class more influence per tree, improving
    # recall (catching at-risk employees) vs. plain "balanced".
    # ---------------------------------------------------------
    rf = RandomForestClassifier(
        n_estimators=300, max_depth=6, min_samples_leaf=4,
        class_weight="balanced_subsample", random_state=RANDOM_STATE
    )
    rf.fit(X_train, y_train)
    rf_pred = rf.predict(X_test)
    rf_proba = rf.predict_proba(X_test)[:, 1]

    # ---------------------------------------------------------
    # Evaluation
    # ---------------------------------------------------------
    def evaluate(name, y_true, y_pred, y_proba):
        return {
            "model": name,
            "accuracy": round(accuracy_score(y_true, y_pred), 3),
            "precision": round(precision_score(y_true, y_pred), 3),
            "recall": round(recall_score(y_true, y_pred), 3),
            "f1": round(f1_score(y_true, y_pred), 3),
            "roc_auc": round(roc_auc_score(y_true, y_proba), 3),
        }

    results = [
        evaluate("Logistic Regression", y_test, logreg_pred, logreg_proba),
        evaluate("Random Forest", y_test, rf_pred, rf_proba),
    ]
    results_df = pd.DataFrame(results)
    print("MODEL COMPARISON")
    print(results_df.to_string(index=False))

    print("\nLogistic Regression - Classification Report")
    print(classification_report(y_test, logreg_pred, target_names=["Stayed", "Left"]))

    print("\nRandom Forest - Classification Report")
    print(classification_report(y_test, rf_pred, target_names=["Stayed", "Left"]))

    # ---------------------------------------------------------
    # Confusion matrices
    # ---------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for ax, (name, pred) in zip(axes, [("Logistic Regression", logreg_pred), ("Random Forest", rf_pred)]):
        cm = confusion_matrix(y_test, pred)
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax,
                    xticklabels=["Stayed", "Left"], yticklabels=["Stayed", "Left"])
        ax.set_title(f"{name} - Confusion Matrix")
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Actual")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "10_confusion_matrices.png"), dpi=120)
    plt.close()

    # ---------------------------------------------------------
    # Feature importance (Random Forest)
    # ---------------------------------------------------------
    importances = pd.Series(rf.feature_importances_, index=X.columns).sort_values(ascending=False)
    top_features = importances.head(12)

    fig, ax = plt.subplots(figsize=(8, 6))
    sns.barplot(x=top_features.values, y=top_features.index, color="#27AE60", ax=ax)
    ax.set_title("Top Drivers of Attrition (Random Forest Feature Importance)")
    ax.set_xlabel("Importance Score")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "11_feature_importance.png"), dpi=120)
    plt.close()

    print("\nTOP 10 ATTRITION DRIVERS:")
    print(importances.head(10).to_string())

    # ---------------------------------------------------------
    # Score ALL employees for the "risk list" feeding Power BI.
    # We use Logistic Regression here, not Random Forest:
    # for an HR early-warning tool, RECALL on the "Left" class
    # matters more than precision (better to flag too many at-risk
    # employees than to miss real ones), and Logistic Regression's
    # recall (0.766) is far higher than the Random Forest's (0.170).
    # Random Forest is still used above for feature importance,
    # which is more stable with tree-based models.
    # ---------------------------------------------------------
    X_all_scaled = scaler.transform(X)
    all_proba = logreg.predict_proba(X_all_scaled)[:, 1]

    risk_df = pd.DataFrame({
        "EmployeeNumber": employee_ids,
        "AttritionRiskScore": np.round(all_proba, 4),
        "ActualAttrition": df["Attrition"].map({1: "Yes", 0: "No"})
    })

    def risk_band(p):
        if p >= 0.6:
            return "High"
        elif p >= 0.3:
            return "Medium"
        else:
            return "Low"

    risk_df["RiskBand"] = risk_df["AttritionRiskScore"].apply(risk_band)
    risk_df = risk_df.sort_values("AttritionRiskScore", ascending=False)

    risk_path = os.path.join(OUTPUT_DIR, "employee_risk_scores.csv")
    risk_df.to_csv(risk_path, index=False)
    print(f"\nSaved risk scores for {len(risk_df)} employees -> {risk_path}")
    print(risk_df["RiskBand"].value_counts())
    print("\nTop 5 highest-risk employees:")
    print(risk_df.head(5).to_string(index=False))

    # ---------------------------------------------------------
    # Save model comparison results
    # ---------------------------------------------------------
    results_path = os.path.join(OUTPUT_DIR, "model_comparison_results.csv")
    results_df.to_csv(results_path, index=False)
    print(f"\nSaved model comparison -> {results_path}")


if __name__ == "__main__":
    main()
