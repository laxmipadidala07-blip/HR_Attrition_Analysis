"""
01_build_database.py
---------------------
Loads the raw IBM HR Employee Attrition CSV, cleans it, and loads it
into a normalized star-schema SQLite database (hr_attrition.db).

Why SQLite: zero-setup, portable, and the SQL written against it is
standard ANSI SQL that runs unchanged (or with trivial syntax tweaks)
on MySQL / SQL Server -- matching the resume's "MySQL, SQL Server"
experience while keeping this project runnable anywhere.

Schema (star schema):
    dim_department   (department_id, department_name)
    dim_job_role      (job_role_id, job_role_name, department_id)
    dim_education_field (education_field_id, education_field_name)
    dim_employee      (employee_id, age, gender, marital_status,
                        education, education_field_id, job_role_id,
                        department_id, business_travel, over_time,
                        distance_from_home)
    fact_employment   (employee_id, job_level, monthly_income,
                        daily_rate, hourly_rate, monthly_rate,
                        percent_salary_hike, stock_option_level,
                        num_companies_worked, total_working_years,
                        training_times_last_year, years_at_company,
                        years_in_current_role, years_since_last_promotion,
                        years_with_curr_manager,
                        env_satisfaction, job_satisfaction,
                        relationship_satisfaction, work_life_balance,
                        job_involvement, performance_rating,
                        attrition)
"""

import pandas as pd
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "IBM HR Analytics Employee Attrition dataset.csv")
DB_PATH = os.path.join(BASE_DIR, "data", "hr_attrition.db")

def main():
    df = pd.read_csv(CSV_PATH)

    # ---- Basic cleaning ----
    # Drop constant / non-informative columns (matches the
    # "data quality checks / duplicate & irrelevant column removal"
    # workflow described in the resume).
    drop_cols = ["EmployeeCount", "Over18", "StandardHours"]
    df = df.drop(columns=[c for c in drop_cols if c in df.columns])

    # Check duplicates / nulls
    n_dupes = df.duplicated().sum()
    n_nulls = df.isnull().sum().sum()
    print(f"Duplicate rows removed: {n_dupes}")
    print(f"Null values found: {n_nulls}")
    df = df.drop_duplicates()

    # ---- Build dimension tables ----
    dim_department = (
        df[["Department"]]
        .drop_duplicates()
        .reset_index(drop=True)
        .reset_index()
        .rename(columns={"index": "department_id", "Department": "department_name"})
    )
    dim_department["department_id"] += 1

    dim_education_field = (
        df[["EducationField"]]
        .drop_duplicates()
        .reset_index(drop=True)
        .reset_index()
        .rename(columns={"index": "education_field_id", "EducationField": "education_field_name"})
    )
    dim_education_field["education_field_id"] += 1

    dim_job_role = (
        df[["JobRole", "Department"]]
        .drop_duplicates()
        .reset_index(drop=True)
        .reset_index()
        .rename(columns={"index": "job_role_id", "JobRole": "job_role_name"})
    )
    dim_job_role["job_role_id"] += 1
    dim_job_role = dim_job_role.merge(dim_department, on=None, how="left",
                                       left_on="Department", right_on="department_name")
    dim_job_role = dim_job_role[["job_role_id", "job_role_name", "department_id"]]

    # ---- dim_employee ----
    dept_map = dict(zip(dim_department["department_name"], dim_department["department_id"]))
    edu_field_map = dict(zip(dim_education_field["education_field_name"], dim_education_field["education_field_id"]))

    # job_role mapping needs department context because the same JobRole
    # name could theoretically exist in two departments
    jobrole_lookup = dim_job_role.merge(dim_department, on="department_id")
    jobrole_map = {(r.job_role_name, r.department_name): r.job_role_id for r in jobrole_lookup.itertuples()}

    dim_employee = df[[
        "EmployeeNumber", "Age", "Gender", "MaritalStatus", "Education",
        "EducationField", "JobRole", "Department", "BusinessTravel",
        "OverTime", "DistanceFromHome"
    ]].copy()

    dim_employee["department_id"] = dim_employee["Department"].map(dept_map)
    dim_employee["education_field_id"] = dim_employee["EducationField"].map(edu_field_map)
    dim_employee["job_role_id"] = dim_employee.apply(
        lambda r: jobrole_map[(r["JobRole"], r["Department"])], axis=1
    )

    dim_employee = dim_employee.rename(columns={
        "EmployeeNumber": "employee_id",
        "Age": "age",
        "Gender": "gender",
        "MaritalStatus": "marital_status",
        "Education": "education_level",
        "BusinessTravel": "business_travel",
        "OverTime": "over_time",
        "DistanceFromHome": "distance_from_home"
    })[[
        "employee_id", "age", "gender", "marital_status", "education_level",
        "education_field_id", "job_role_id", "department_id",
        "business_travel", "over_time", "distance_from_home"
    ]]

    # ---- fact_employment ----
    fact_cols = [
        "EmployeeNumber", "JobLevel", "MonthlyIncome", "DailyRate", "HourlyRate",
        "MonthlyRate", "PercentSalaryHike", "StockOptionLevel", "NumCompaniesWorked",
        "TotalWorkingYears", "TrainingTimesLastYear", "YearsAtCompany",
        "YearsInCurrentRole", "YearsSinceLastPromotion", "YearsWithCurrManager",
        "EnvironmentSatisfaction", "JobSatisfaction", "RelationshipSatisfaction",
        "WorkLifeBalance", "JobInvolvement", "PerformanceRating", "Attrition"
    ]
    fact_employment = df[fact_cols].rename(columns={
        "EmployeeNumber": "employee_id",
        "JobLevel": "job_level",
        "MonthlyIncome": "monthly_income",
        "DailyRate": "daily_rate",
        "HourlyRate": "hourly_rate",
        "MonthlyRate": "monthly_rate",
        "PercentSalaryHike": "percent_salary_hike",
        "StockOptionLevel": "stock_option_level",
        "NumCompaniesWorked": "num_companies_worked",
        "TotalWorkingYears": "total_working_years",
        "TrainingTimesLastYear": "training_times_last_year",
        "YearsAtCompany": "years_at_company",
        "YearsInCurrentRole": "years_in_current_role",
        "YearsSinceLastPromotion": "years_since_last_promotion",
        "YearsWithCurrManager": "years_with_curr_manager",
        "EnvironmentSatisfaction": "env_satisfaction",
        "JobSatisfaction": "job_satisfaction",
        "RelationshipSatisfaction": "relationship_satisfaction",
        "WorkLifeBalance": "work_life_balance",
        "JobInvolvement": "job_involvement",
        "PerformanceRating": "performance_rating",
        "Attrition": "attrition"
    })

    # ---- Write to SQLite ----
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)

    dim_department.to_sql("dim_department", conn, index=False)
    dim_education_field.to_sql("dim_education_field", conn, index=False)
    dim_job_role.to_sql("dim_job_role", conn, index=False)
    dim_employee.to_sql("dim_employee", conn, index=False)
    fact_employment.to_sql("fact_employment", conn, index=False)

    # Add primary/foreign key indexes for performance
    cur = conn.cursor()
    cur.execute("CREATE UNIQUE INDEX idx_dim_employee_pk ON dim_employee(employee_id)")
    cur.execute("CREATE UNIQUE INDEX idx_fact_employment_pk ON fact_employment(employee_id)")
    cur.execute("CREATE INDEX idx_dim_employee_dept ON dim_employee(department_id)")
    cur.execute("CREATE INDEX idx_dim_employee_jobrole ON dim_employee(job_role_id)")
    conn.commit()

    print("\nTables created:")
    for t in ["dim_department", "dim_education_field", "dim_job_role", "dim_employee", "fact_employment"]:
        n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"  {t}: {n} rows")

    conn.close()
    print(f"\nDatabase written to: {DB_PATH}")

if __name__ == "__main__":
    main()
