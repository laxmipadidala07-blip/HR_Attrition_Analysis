-- ============================================================
-- 02_analysis_queries.sql
-- HR Attrition Analytics -- core business queries
-- Demonstrates: joins, aggregations, filtering, subqueries,
-- window functions, CTEs, and KPI calculations.
-- ============================================================


-- ------------------------------------------------------------
-- 1. OVERALL ATTRITION RATE (headline KPI)
-- ------------------------------------------------------------
SELECT
    COUNT(*)                                              AS total_employees,
    SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)    AS employees_left,
    ROUND(100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM fact_employment;


-- ------------------------------------------------------------
-- 2. ATTRITION RATE BY DEPARTMENT (join + group by)
-- ------------------------------------------------------------
SELECT
    d.department_name,
    COUNT(*)                                                          AS headcount,
    SUM(CASE WHEN f.attrition = 'Yes' THEN 1 ELSE 0 END)              AS left_count,
    ROUND(100.0 * SUM(CASE WHEN f.attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM fact_employment f
JOIN dim_employee e   ON f.employee_id = e.employee_id
JOIN dim_department d ON e.department_id = d.department_id
GROUP BY d.department_name
ORDER BY attrition_rate_pct DESC;


-- ------------------------------------------------------------
-- 3. ATTRITION RATE BY JOB ROLE (join across 3 tables)
-- ------------------------------------------------------------
SELECT
    d.department_name,
    jr.job_role_name,
    COUNT(*)                                                          AS headcount,
    SUM(CASE WHEN f.attrition = 'Yes' THEN 1 ELSE 0 END)              AS left_count,
    ROUND(100.0 * SUM(CASE WHEN f.attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM fact_employment f
JOIN dim_employee e    ON f.employee_id = e.employee_id
JOIN dim_job_role jr   ON e.job_role_id = jr.job_role_id
JOIN dim_department d  ON jr.department_id = d.department_id
GROUP BY d.department_name, jr.job_role_name
HAVING COUNT(*) >= 10           -- ignore tiny roles for stability
ORDER BY attrition_rate_pct DESC;


-- ------------------------------------------------------------
-- 4. ATTRITION RATE BY AGE GROUP (CASE-based bucketing)
-- ------------------------------------------------------------
SELECT
    CASE
        WHEN e.age < 25 THEN 'Under 25'
        WHEN e.age BETWEEN 25 AND 34 THEN '25-34'
        WHEN e.age BETWEEN 35 AND 44 THEN '35-44'
        WHEN e.age BETWEEN 45 AND 54 THEN '45-54'
        ELSE '55+'
    END AS age_group,
    COUNT(*)                                                          AS headcount,
    SUM(CASE WHEN f.attrition = 'Yes' THEN 1 ELSE 0 END)              AS left_count,
    ROUND(100.0 * SUM(CASE WHEN f.attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM fact_employment f
JOIN dim_employee e ON f.employee_id = e.employee_id
GROUP BY age_group
ORDER BY age_group;


-- ------------------------------------------------------------
-- 5. OVERTIME vs ATTRITION (a known strong driver)
-- ------------------------------------------------------------
SELECT
    e.over_time,
    COUNT(*)                                                          AS headcount,
    SUM(CASE WHEN f.attrition = 'Yes' THEN 1 ELSE 0 END)              AS left_count,
    ROUND(100.0 * SUM(CASE WHEN f.attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM fact_employment f
JOIN dim_employee e ON f.employee_id = e.employee_id
GROUP BY e.over_time
ORDER BY attrition_rate_pct DESC;


-- ------------------------------------------------------------
-- 6. AVERAGE TENURE (YearsAtCompany) BY DEPARTMENT
-- ------------------------------------------------------------
SELECT
    d.department_name,
    ROUND(AVG(f.years_at_company), 1)        AS avg_tenure_years,
    ROUND(AVG(f.years_with_curr_manager), 1) AS avg_years_with_manager
FROM fact_employment f
JOIN dim_employee e   ON f.employee_id = e.employee_id
JOIN dim_department d ON e.department_id = d.department_id
GROUP BY d.department_name
ORDER BY avg_tenure_years;


-- ------------------------------------------------------------
-- 7. SALARY vs ATTRITION -- average monthly income by attrition status
--    and department (correlation check)
-- ------------------------------------------------------------
SELECT
    d.department_name,
    f.attrition,
    COUNT(*)                              AS headcount,
    ROUND(AVG(f.monthly_income), 0)       AS avg_monthly_income
FROM fact_employment f
JOIN dim_employee e    ON f.employee_id = e.employee_id
JOIN dim_department d  ON e.department_id = d.department_id
GROUP BY d.department_name, f.attrition
ORDER BY d.department_name, f.attrition;


-- ------------------------------------------------------------
-- 8. SUBQUERY: Employees earning BELOW their department's average
--    monthly income who LEFT the company
--    (matches resume's "subqueries" skill)
-- ------------------------------------------------------------
SELECT
    e.employee_id,
    d.department_name,
    jr.job_role_name,
    f.monthly_income,
    dept_avg.avg_income AS department_avg_income,
    f.attrition
FROM fact_employment f
JOIN dim_employee e   ON f.employee_id = e.employee_id
JOIN dim_department d ON e.department_id = d.department_id
JOIN dim_job_role jr  ON e.job_role_id = jr.job_role_id
JOIN (
    SELECT e2.department_id, AVG(f2.monthly_income) AS avg_income
    FROM fact_employment f2
    JOIN dim_employee e2 ON f2.employee_id = e2.employee_id
    GROUP BY e2.department_id
) dept_avg ON e.department_id = dept_avg.department_id
WHERE f.monthly_income < dept_avg.avg_income
  AND f.attrition = 'Yes'
ORDER BY d.department_name, f.monthly_income;


-- ------------------------------------------------------------
-- 9. SUBQUERY: Departments whose attrition rate is HIGHER than the
--    company-wide attrition rate
-- ------------------------------------------------------------
SELECT
    d.department_name,
    ROUND(100.0 * SUM(CASE WHEN f.attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS dept_attrition_rate
FROM fact_employment f
JOIN dim_employee e   ON f.employee_id = e.employee_id
JOIN dim_department d ON e.department_id = d.department_id
GROUP BY d.department_name
HAVING
    (100.0 * SUM(CASE WHEN f.attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*))
    >
    (SELECT 100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*) FROM fact_employment)
ORDER BY dept_attrition_rate DESC;


-- ------------------------------------------------------------
-- 10. YEARS SINCE LAST PROMOTION vs ATTRITION
--     (do employees who haven't been promoted in a long time leave more?)
-- ------------------------------------------------------------
SELECT
    CASE
        WHEN years_since_last_promotion = 0 THEN '0 (Promoted this year)'
        WHEN years_since_last_promotion BETWEEN 1 AND 2 THEN '1-2 years'
        WHEN years_since_last_promotion BETWEEN 3 AND 5 THEN '3-5 years'
        ELSE '6+ years'
    END AS promotion_gap,
    COUNT(*)                                                          AS headcount,
    SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                AS left_count,
    ROUND(100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM fact_employment
GROUP BY promotion_gap
ORDER BY promotion_gap;


-- ------------------------------------------------------------
-- 11. JOB SATISFACTION vs ATTRITION
-- ------------------------------------------------------------
SELECT
    job_satisfaction,
    COUNT(*)                                                          AS headcount,
    SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                AS left_count,
    ROUND(100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM fact_employment
GROUP BY job_satisfaction
ORDER BY job_satisfaction;


-- ------------------------------------------------------------
-- 12. TOP 10 HIGHEST-RISK EMPLOYEES (rule-based heuristic, pre-ML)
--     Flags employees with overtime + low satisfaction + long
--     promotion gap -- a simple business rule the dashboard can show
--     before/alongside the ML model's output.
-- ------------------------------------------------------------
SELECT
    e.employee_id,
    d.department_name,
    jr.job_role_name,
    e.over_time,
    f.job_satisfaction,
    f.years_since_last_promotion,
    f.monthly_income,
    f.attrition
FROM fact_employment f
JOIN dim_employee e    ON f.employee_id = e.employee_id
JOIN dim_department d  ON e.department_id = d.department_id
JOIN dim_job_role jr   ON e.job_role_id = jr.job_role_id
WHERE e.over_time = 'Yes'
  AND f.job_satisfaction <= 2
  AND f.years_since_last_promotion >= 2
ORDER BY f.years_since_last_promotion DESC, f.job_satisfaction ASC
LIMIT 10;


-- ------------------------------------------------------------
-- 13. WINDOW FUNCTION: Rank employees by monthly income within
--     their job role (useful for pay-equity / pay-gap checks)
-- ------------------------------------------------------------
SELECT
    e.employee_id,
    jr.job_role_name,
    f.monthly_income,
    RANK() OVER (PARTITION BY jr.job_role_name ORDER BY f.monthly_income DESC) AS income_rank_in_role
FROM fact_employment f
JOIN dim_employee e  ON f.employee_id = e.employee_id
JOIN dim_job_role jr ON e.job_role_id = jr.job_role_id
ORDER BY jr.job_role_name, income_rank_in_role;


-- ------------------------------------------------------------
-- 14. CTE: Attrition rate by marital status AND gender (intersectional view)
-- ------------------------------------------------------------
WITH attrition_summary AS (
    SELECT
        e.marital_status,
        e.gender,
        COUNT(*) AS headcount,
        SUM(CASE WHEN f.attrition = 'Yes' THEN 1 ELSE 0 END) AS left_count
    FROM fact_employment f
    JOIN dim_employee e ON f.employee_id = e.employee_id
    GROUP BY e.marital_status, e.gender
)
SELECT
    marital_status,
    gender,
    headcount,
    left_count,
    ROUND(100.0 * left_count / headcount, 2) AS attrition_rate_pct
FROM attrition_summary
ORDER BY attrition_rate_pct DESC;
