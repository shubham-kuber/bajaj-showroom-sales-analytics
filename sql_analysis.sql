/* =====================================================================
   BAJAJ TWO-WHEELER SHOWROOM — SQL ANALYSIS
   Author : Shubham | Data Analyst Portfolio Project
   Source : bajaj_showroom_sales_clean.csv (loaded into table sales_clean)
   Engine : Written for MySQL / PostgreSQL syntax (works in both with
            minor date-function tweaks noted inline). Tested logic
            against the cleaned dataset from the Python EDA notebook.
   ===================================================================== */

-- ---------------------------------------------------------------------
-- 1. SCHEMA
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS sales_clean;

CREATE TABLE sales_clean (
    sale_id                 VARCHAR(20)   PRIMARY KEY,
    sale_date               DATE          NOT NULL,
    branch                  VARCHAR(60),
    city                    VARCHAR(60),
    vehicle_model           VARCHAR(60),
    vehicle_category        VARCHAR(20),
    ex_showroom_price       INT,
    discount_amount         INT,
    total_vehicle_price     INT,
    customer_name           VARCHAR(100),
    customer_age            INT,
    customer_gender         VARCHAR(10),
    customer_occupation     VARCHAR(40),
    payment_mode            VARCHAR(10),   -- Cash / Finance
    finance_company         VARCHAR(40),
    down_payment            INT,
    loan_amount             INT,
    tenure_months           INT,
    interest_rate_pct       DECIMAL(5,2),
    emi_amount              INT,
    loan_status             VARCHAR(20),   -- Approved / Rejected / Pending / Not Applicable
    sales_executive         VARCHAR(60),
    referral_source         VARCHAR(40),
    exchange_vehicle        VARCHAR(5),
    delivery_status         VARCHAR(20),
    customer_satisfaction_score DECIMAL(3,1),
    service_visits_6m       INT,
    csat_collected          BOOLEAN,
    sale_month              VARCHAR(7),
    sale_year               INT,
    age_group               VARCHAR(10)
);

-- Import (psql example — adjust for your client):
-- \copy sales_clean FROM 'bajaj_showroom_sales_clean.csv' WITH (FORMAT csv, HEADER true);
-- MySQL Workbench: use Table Data Import Wizard, or LOAD DATA INFILE.

-- ---------------------------------------------------------------------
-- 2. DATA VALIDATION CHECKS  (run these before trusting the numbers)
-- ---------------------------------------------------------------------

-- 2.1 Row count & date range sanity check
SELECT COUNT(*) AS total_rows, MIN(sale_date) AS first_sale, MAX(sale_date) AS last_sale
FROM sales_clean;

-- 2.2 Duplicate sale_id check (should be zero after cleaning)
SELECT sale_id, COUNT(*)
FROM sales_clean
GROUP BY sale_id
HAVING COUNT(*) > 1;

-- 2.3 Referential sanity: financed rows must have a loan_amount > 0
SELECT COUNT(*) AS bad_finance_rows
FROM sales_clean
WHERE payment_mode = 'Finance' AND loan_amount <= 0;

-- ---------------------------------------------------------------------
-- 3. SALES PERFORMANCE KPIs
-- ---------------------------------------------------------------------

-- 3.1 Monthly revenue & units trend
SELECT sale_month,
       COUNT(*)                       AS units_sold,
       SUM(total_vehicle_price)       AS revenue,
       ROUND(AVG(total_vehicle_price)) AS avg_ticket_size
FROM sales_clean
GROUP BY sale_month
ORDER BY sale_month;

-- 3.2 Branch-wise performance ranking (current year)
SELECT branch,
       COUNT(*)                 AS units_sold,
       SUM(total_vehicle_price) AS revenue,
       RANK() OVER (ORDER BY SUM(total_vehicle_price) DESC) AS revenue_rank
FROM sales_clean
WHERE sale_year = 2024
GROUP BY branch
ORDER BY revenue_rank;

-- 3.3 Top 5 best-selling models by revenue
SELECT vehicle_model,
       COUNT(*)                 AS units_sold,
       SUM(total_vehicle_price) AS revenue
FROM sales_clean
GROUP BY vehicle_model
ORDER BY revenue DESC
LIMIT 5;

-- 3.4 Vehicle category revenue share (%)
SELECT vehicle_category,
       SUM(total_vehicle_price) AS revenue,
       ROUND(100.0 * SUM(total_vehicle_price) / SUM(SUM(total_vehicle_price)) OVER (), 1) AS revenue_share_pct
FROM sales_clean
GROUP BY vehicle_category
ORDER BY revenue DESC;

-- 3.5 Month-over-month growth rate (window function)
WITH monthly AS (
    SELECT sale_month, SUM(total_vehicle_price) AS revenue
    FROM sales_clean
    GROUP BY sale_month
)
SELECT sale_month,
       revenue,
       LAG(revenue) OVER (ORDER BY sale_month)              AS prev_month_revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY sale_month))
             / NULLIF(LAG(revenue) OVER (ORDER BY sale_month), 0), 1) AS mom_growth_pct
FROM monthly
ORDER BY sale_month;

-- ---------------------------------------------------------------------
-- 4. FINANCE / EMI ANALYSIS  (Bajaj Finance-style workflow)
-- ---------------------------------------------------------------------

-- 4.1 Cash vs Finance split
SELECT payment_mode,
       COUNT(*) AS txns,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_sales
FROM sales_clean
GROUP BY payment_mode;

-- 4.2 Loan approval funnel (financed sales only)
SELECT loan_status,
       COUNT(*) AS applications,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM sales_clean
WHERE payment_mode = 'Finance'
GROUP BY loan_status
ORDER BY applications DESC;

-- 4.3 Rejection rate by customer occupation (risk segmentation)
SELECT customer_occupation,
       COUNT(*) AS financed_applications,
       SUM(CASE WHEN loan_status = 'Rejected' THEN 1 ELSE 0 END) AS rejected,
       ROUND(100.0 * SUM(CASE WHEN loan_status = 'Rejected' THEN 1 ELSE 0 END) / COUNT(*), 1) AS rejection_rate_pct
FROM sales_clean
WHERE payment_mode = 'Finance'
GROUP BY customer_occupation
ORDER BY rejection_rate_pct DESC;

-- 4.4 Average loan amount, interest rate & EMI by city
SELECT city,
       COUNT(*)                          AS financed_deals,
       ROUND(AVG(loan_amount))           AS avg_loan_amount,
       ROUND(AVG(interest_rate_pct), 2)  AS avg_interest_rate,
       ROUND(AVG(emi_amount))            AS avg_emi
FROM sales_clean
WHERE payment_mode = 'Finance' AND loan_status = 'Approved'
GROUP BY city
ORDER BY financed_deals DESC;

-- 4.5 Finance company market share (among financed sales)
SELECT finance_company,
       COUNT(*) AS deals,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS market_share_pct
FROM sales_clean
WHERE payment_mode = 'Finance'
GROUP BY finance_company
ORDER BY deals DESC;

-- 4.6 EMI tenure distribution
SELECT tenure_months,
       COUNT(*) AS deals,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM sales_clean
WHERE payment_mode = 'Finance'
GROUP BY tenure_months
ORDER BY tenure_months;

-- ---------------------------------------------------------------------
-- 5. CUSTOMER & SALES EXECUTIVE ANALYSIS
-- ---------------------------------------------------------------------

-- 5.1 Sales executive leaderboard with average CSAT
SELECT sales_executive,
       COUNT(*)                              AS units_sold,
       SUM(total_vehicle_price)              AS revenue,
       ROUND(AVG(customer_satisfaction_score), 2) AS avg_csat
FROM sales_clean
WHERE sales_executive <> 'Unassigned'
GROUP BY sales_executive
ORDER BY revenue DESC;

-- 5.2 Referral / lead source effectiveness
SELECT referral_source,
       COUNT(*)                       AS units_sold,
       ROUND(AVG(total_vehicle_price)) AS avg_ticket_size
FROM sales_clean
GROUP BY referral_source
ORDER BY units_sold DESC;

-- 5.3 Vehicle category preference by age group
SELECT age_group,
       vehicle_category,
       COUNT(*) AS units_sold,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY age_group), 1) AS pct_within_age_group
FROM sales_clean
GROUP BY age_group, vehicle_category
ORDER BY age_group, pct_within_age_group DESC;

-- 5.4 Repeat service engagement vs CSAT (does more service contact = happier customer?)
SELECT service_visits_6m,
       COUNT(*)                                       AS customers,
       ROUND(AVG(customer_satisfaction_score), 2)     AS avg_csat
FROM sales_clean
WHERE csat_collected = true
GROUP BY service_visits_6m
ORDER BY service_visits_6m;

-- 5.5 High-value customer segment (top 10% by ticket size)
WITH ranked AS (
    SELECT *, NTILE(10) OVER (ORDER BY total_vehicle_price DESC) AS decile
    FROM sales_clean
)
SELECT customer_occupation, vehicle_category, COUNT(*) AS customers_in_top_decile
FROM ranked
WHERE decile = 1
GROUP BY customer_occupation, vehicle_category
ORDER BY customers_in_top_decile DESC;

-- ---------------------------------------------------------------------
-- 6. A COMBINED "EXECUTIVE SUMMARY" VIEW  (for Power BI / quick reporting)
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_monthly_kpis AS
SELECT sale_month,
       COUNT(*)                                                       AS units_sold,
       SUM(total_vehicle_price)                                       AS revenue,
       ROUND(100.0 * SUM(CASE WHEN payment_mode='Finance' THEN 1 ELSE 0 END) / COUNT(*), 1) AS finance_penetration_pct,
       ROUND(100.0 * SUM(CASE WHEN loan_status='Approved' THEN 1 ELSE 0 END)
             / NULLIF(SUM(CASE WHEN payment_mode='Finance' THEN 1 ELSE 0 END), 0), 1)       AS loan_approval_rate_pct,
       ROUND(AVG(customer_satisfaction_score), 2)                     AS avg_csat
FROM sales_clean
GROUP BY sale_month;

SELECT * FROM vw_monthly_kpis ORDER BY sale_month;
