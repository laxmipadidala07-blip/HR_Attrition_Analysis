# HR Employee Attrition Analytics & Prediction System

An end-to-end data analytics project that identifies the key drivers of employee attrition, predicts which employees are at risk of leaving, and presents findings through an interactive Power BI dashboard.

Built using **SQL**, **Python**, and **Power BI** on the IBM HR Analytics Employee Attrition dataset (1,470 employees, 35 attributes).

---

## Project Overview

Employee attrition is one of the most costly challenges for any organization. This project answers three core business questions:
- **Why** are employees leaving?
- **Who** is most likely to leave next?
- **What** should HR do about it?

---

## Dashboard Preview

### Page 1 — Executive Overview
- Overall attrition rate: **16.12%**
- Total employees: **1,470** | Employees left: **237**
- Average monthly income: **$6,503**
- Attrition breakdown by department and job role

### Page 2 — Driver Analysis
- Overtime workers leave at **3x the rate** of non-overtime workers (30.5% vs 10.4%)
- Employees with lowest job satisfaction (level 1) have **~22% attrition rate**

### Page 3 — ML Risk List
- ML model flags **362 high-risk employees** (attrition probability > 0.6)
- Each employee shown with their risk score and risk band (High/Medium/Low)

---

## Key Findings

| Finding | Detail |
|---|---|
| Overall Attrition Rate | 16.12% |
| Highest Risk Job Role | Sales Representatives — 39.76% |
| Overtime Impact | 30.53% (overtime) vs 10.44% (no overtime) |
| Youngest Age Group Risk | Under 25 — 39.18% attrition rate |
| Top Attrition Driver | Monthly Income |
| High Risk Employees Flagged | 362 out of 1,470 |
| Model ROC-AUC Score | 0.807 (Logistic Regression) |

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python (Pandas, NumPy) | Data cleaning, feature engineering |
| Python (Matplotlib, Seaborn) | Exploratory data analysis & charts |
| Python (Scikit-learn) | Logistic Regression + Random Forest models |
| SQL (SQLite) | Star-schema database design & analysis queries |
| Power BI | Interactive 3-page dashboard with DAX measures |

---

## Project Structure

```
HR_Attrition_Project/
│
├── data/
│   ├── IBM HR Analytics Employee Attrition dataset.csv   ← raw dataset
│   ├── hr_attrition.db                                   ← SQLite database
│   ├── employee_risk_scores.csv                          ← ML model output
│   └── model_comparison_results.csv                      ← model metrics
│
├── sql/
│   ├── 01_schema.sql                                     ← star schema DDL
│   └── 02_analysis_queries.sql                           ← 14 business queries
│
├── python/
│   ├── 01_build_database.py                              ← builds SQLite DB
│   ├── 02_run_queries.py                                 ← runs SQL queries
│   ├── 03_eda_visualizations.py                          ← generates 9 charts
│   ├── 04_attrition_prediction_model.py                  ← trains ML models
│   └── charts/                                           ← saved chart PNGs
│
├── powerbi/
│   └── HR_Attrition_Dashboard.pbix                       ← Power BI dashboard
│
└── README.md
```

---

## Database Schema (Star Schema)

```
dim_department ──────────────────────────────┐
dim_education_field ─────────────────────────┤
dim_job_role ────────────────────────────────┤──► dim_employee ──► fact_employment
                                                                        │
employee_risk_scores ◄──────────────────────────────────────────────────┘
```

**Tables:**
- `dim_employee` — employee demographics (age, gender, marital status, education)
- `fact_employment` — job details, salary, satisfaction scores, attrition label
- `dim_department` — department lookup (3 departments)
- `dim_job_role` — job role lookup (11 roles across departments)
- `dim_education_field` — education field lookup (6 fields)

---

## SQL Highlights

14 queries covering:
- Overall and department-level attrition KPIs
- Multi-table joins (up to 4 tables)
- Subqueries: employees earning below department average who left
- Window functions: RANK() employees by income within job role
- CTEs: intersectional attrition by marital status and gender
- HAVING clause: departments with above-average attrition rates

---

## Machine Learning

Two models trained and compared:

| Model | Accuracy | Recall (Left) | ROC-AUC |
|---|---|---|---|
| Logistic Regression | 75.2% | **76.6%** | **0.807** |
| Random Forest | 83.0% | 42.6% | 0.787 |

**Logistic Regression selected for final risk scoring** — in an HR early-warning system, recall matters more than overall accuracy (better to flag too many at-risk employees than miss real ones).

**Top 10 Attrition Drivers (Random Forest Feature Importance):**
1. Monthly Income
2. Total Working Years
3. Age
4. OverTime
5. Years At Company
6. Stock Option Level
7. Years With Current Manager
8. Daily Rate
9. Num Companies Worked
10. Distance From Home

---

## How to Run

### 1. Clone the repository
```bash
git clone https://github.com/laxmipadidala07-blip/HR_Attrition_Analysis
cd hr-attrition-analytics
```

### 2. Install dependencies
```bash
pip install pandas matplotlib seaborn scikit-learn
```

### 3. Build the database
```bash
python python/01_build_database.py
```

### 4. Run SQL analysis queries
```bash
python python/02_run_queries.py
```

### 5. Generate EDA charts
```bash
python python/03_eda_visualizations.py
```

### 6. Train the ML model + generate risk scores
```bash
python python/04_attrition_prediction_model.py
```

### 7. Open the dashboard
Open `powerbi/HR_Attrition_Dashboard.pbix` in Power BI Desktop.
Reconnect data sources to point to your local `data/` folder if prompted.

---

## Dataset

**IBM HR Analytics Employee Attrition & Performance**
- Source: [Kaggle](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)
- 1,470 employees | 35 features | Binary attrition label (Yes/No)
- No missing values | No duplicates

---

## Author

**Laxmi Padidala**
Data Analyst | SQL • Python • Power BI • AWS ML

[LinkedIn](https://www.linkedin.com/in/laxmi-p-92bb77298/) 
---

## Skills Demonstrated

`SQL` `Python` `Pandas` `NumPy` `Matplotlib` `Seaborn` `Scikit-learn` `Power BI` `DAX` `SQLite` `Machine Learning` `Data Visualization` `EDA` `Star Schema` `ETL`
