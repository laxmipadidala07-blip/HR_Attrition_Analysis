-- ============================================================
-- 01_schema.sql
-- Star-schema DDL for HR Attrition Analytics
-- Written in ANSI SQL; minor type tweaks may be needed for
-- MySQL (use INT AUTO_INCREMENT) or SQL Server (IDENTITY(1,1)).
-- The Python build script (01_build_database.py) creates this
-- schema automatically in SQLite -- this file is the reference
-- DDL for migrating to MySQL / SQL Server.
-- ============================================================

CREATE TABLE dim_department (
    department_id   INT PRIMARY KEY,
    department_name VARCHAR(50) NOT NULL
);

CREATE TABLE dim_education_field (
    education_field_id   INT PRIMARY KEY,
    education_field_name VARCHAR(50) NOT NULL
);

CREATE TABLE dim_job_role (
    job_role_id   INT PRIMARY KEY,
    job_role_name VARCHAR(50) NOT NULL,
    department_id INT NOT NULL,
    FOREIGN KEY (department_id) REFERENCES dim_department(department_id)
);

CREATE TABLE dim_employee (
    employee_id         INT PRIMARY KEY,
    age                  INT,
    gender               VARCHAR(10),
    marital_status       VARCHAR(15),
    education_level      INT,            -- 1=Below College ... 5=Doctor
    education_field_id   INT,
    job_role_id          INT,
    department_id        INT,
    business_travel      VARCHAR(25),
    over_time            VARCHAR(5),
    distance_from_home   INT,
    FOREIGN KEY (education_field_id) REFERENCES dim_education_field(education_field_id),
    FOREIGN KEY (job_role_id)         REFERENCES dim_job_role(job_role_id),
    FOREIGN KEY (department_id)       REFERENCES dim_department(department_id)
);

CREATE TABLE fact_employment (
    employee_id                 INT PRIMARY KEY,
    job_level                   INT,
    monthly_income              INT,
    daily_rate                  INT,
    hourly_rate                 INT,
    monthly_rate                INT,
    percent_salary_hike         INT,
    stock_option_level          INT,
    num_companies_worked        INT,
    total_working_years         INT,
    training_times_last_year    INT,
    years_at_company             INT,
    years_in_current_role        INT,
    years_since_last_promotion   INT,
    years_with_curr_manager      INT,
    env_satisfaction             INT,    -- 1-4 scale
    job_satisfaction              INT,    -- 1-4 scale
    relationship_satisfaction     INT,    -- 1-4 scale
    work_life_balance              INT,    -- 1-4 scale
    job_involvement                INT,    -- 1-4 scale
    performance_rating             INT,    -- 1-4 scale
    attrition                       VARCHAR(3),  -- 'Yes' / 'No'
    FOREIGN KEY (employee_id) REFERENCES dim_employee(employee_id)
);
