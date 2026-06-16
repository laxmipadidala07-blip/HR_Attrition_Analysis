"""
03_eda_visualizations.py
--------------------------
Exploratory Data Analysis for the HR Attrition dataset.
Generates a set of charts (saved as PNGs in python/charts/) that
visualize the key attrition drivers found in the SQL analysis,
using Pandas + Matplotlib + Seaborn (per resume skill set).
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "IBM HR Analytics Employee Attrition dataset.csv")
CHART_DIR = os.path.join(BASE_DIR, "python", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")
PALETTE = {"Yes": "#E74C3C", "No": "#2E86C1"}

def main():
    df = pd.read_csv(CSV_PATH)
    df = df.drop(columns=["EmployeeCount", "Over18", "StandardHours"], errors="ignore")

    # ---------------------------------------------------------
    # 1. Overall attrition distribution (pie)
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(5, 5))
    counts = df["Attrition"].value_counts()
    ax.pie(counts, labels=counts.index, autopct="%1.1f%%",
           colors=[PALETTE["No"], PALETTE["Yes"]], startangle=90,
           explode=(0, 0.08))
    ax.set_title("Overall Attrition Rate")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "01_overall_attrition.png"), dpi=120)
    plt.close()

    # ---------------------------------------------------------
    # 2. Attrition rate by department (bar)
    # ---------------------------------------------------------
    dept_rate = (df.groupby("Department")["Attrition"]
                  .apply(lambda x: (x == "Yes").mean() * 100)
                  .sort_values(ascending=False))
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.barplot(x=dept_rate.values, y=dept_rate.index, ax=ax, color="#E74C3C")
    ax.set_xlabel("Attrition Rate (%)")
    ax.set_title("Attrition Rate by Department")
    for i, v in enumerate(dept_rate.values):
        ax.text(v + 0.3, i, f"{v:.1f}%", va="center")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "02_attrition_by_department.png"), dpi=120)
    plt.close()

    # ---------------------------------------------------------
    # 3. Attrition rate by job role (horizontal bar, sorted)
    # ---------------------------------------------------------
    role_rate = (df.groupby("JobRole")["Attrition"]
                 .apply(lambda x: (x == "Yes").mean() * 100)
                 .sort_values(ascending=True))
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.barplot(x=role_rate.values, y=role_rate.index, ax=ax, color="#E67E22")
    ax.set_xlabel("Attrition Rate (%)")
    ax.set_title("Attrition Rate by Job Role")
    for i, v in enumerate(role_rate.values):
        ax.text(v + 0.3, i, f"{v:.1f}%", va="center")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "03_attrition_by_jobrole.png"), dpi=120)
    plt.close()

    # ---------------------------------------------------------
    # 4. OverTime vs Attrition (count plot)
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.countplot(data=df, x="OverTime", hue="Attrition", ax=ax, palette=PALETTE)
    ax.set_title("Attrition by OverTime Status")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "04_overtime_vs_attrition.png"), dpi=120)
    plt.close()

    # ---------------------------------------------------------
    # 5. Age distribution by attrition (histogram/KDE)
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.histplot(data=df, x="Age", hue="Attrition", multiple="stack",
                  palette=PALETTE, bins=20, ax=ax)
    ax.set_title("Age Distribution by Attrition")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "05_age_distribution.png"), dpi=120)
    plt.close()

    # ---------------------------------------------------------
    # 6. Monthly Income by Attrition (boxplot)
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.boxplot(data=df, x="Attrition", y="MonthlyIncome", palette=PALETTE, ax=ax)
    ax.set_title("Monthly Income vs Attrition")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "06_income_vs_attrition.png"), dpi=120)
    plt.close()

    # ---------------------------------------------------------
    # 7. Job Satisfaction vs Attrition (count plot)
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.countplot(data=df, x="JobSatisfaction", hue="Attrition", palette=PALETTE, ax=ax)
    ax.set_title("Job Satisfaction Level vs Attrition")
    ax.set_xlabel("Job Satisfaction (1=Low, 4=High)")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "07_jobsatisfaction_vs_attrition.png"), dpi=120)
    plt.close()

    # ---------------------------------------------------------
    # 8. Years Since Last Promotion vs Attrition
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.boxplot(data=df, x="Attrition", y="YearsSinceLastPromotion", palette=PALETTE, ax=ax)
    ax.set_title("Years Since Last Promotion vs Attrition")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "08_promotion_gap_vs_attrition.png"), dpi=120)
    plt.close()

    # ---------------------------------------------------------
    # 9. Correlation heatmap of numeric features
    # ---------------------------------------------------------
    numeric_df = df.select_dtypes(include="number")
    fig, ax = plt.subplots(figsize=(14, 12))
    sns.heatmap(numeric_df.corr(), cmap="coolwarm", center=0, annot=False, ax=ax)
    ax.set_title("Correlation Heatmap (Numeric Features)")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "09_correlation_heatmap.png"), dpi=120)
    plt.close()

    print(f"Saved {len(os.listdir(CHART_DIR))} charts to {CHART_DIR}")
    for f in sorted(os.listdir(CHART_DIR)):
        print(" -", f)

if __name__ == "__main__":
    main()
