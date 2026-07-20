# Bajaj Two-Wheeler Showroom — Sales, Finance & Customer Analytics
**End-to-End Data Analyst Portfolio Project**

An analytics project built around a two-wheeler showroom's sales and 
Bajaj Finance-style EMI/loan workflow — bringing hands-on showroom + 
Business Development Associate experience together with data analytics. 
Covers data cleaning, SQL analysis, Python EDA, and a Power BI dashboard, 
end to end.

## Business Problem

A multi-branch Bajaj two-wheeler showroom chain wants to understand:
- Which models/branches/months drive revenue, and where seasonality hits
- How much of the business runs on finance (EMI) vs cash, and how 
  healthy the loan approval funnel is
- Which customer segments carry higher loan-rejection risk
- Which sales executives and referral/lead channels perform best

## Project Structure

- `bajaj_showroom_sales_raw.csv` — Raw "ERP export" with real-world messiness
- `bajaj_showroom_sales_clean.csv` — Cleaned, analysis-ready dataset
- `Bajaj_Showroom_Data.xlsx` — Same data in Excel format
- `generate_data.py` — Script used to synthesize the dataset
- `Bajaj_Showroom_EDA.ipynb` — Python EDA notebook (cleaning + analysis + charts)
- `sql_analysis.sql` — Schema + 15+ business KPI SQL queries
- `powerbi_dashboard_guide.md` — Power BI build guide + DAX measures
- `README.md` — This file

## Tech Stack

| Layer | Tool |
|---|---|
| Data cleaning | Python (pandas, numpy) |
| Exploratory analysis | Python (matplotlib), Jupyter Notebook |
| Structured querying | SQL (MySQL) |
| Dashboard | Power BI |
| Raw data handling | Excel |

## Dataset

~2,600 synthetic-but-realistic vehicle sale records (Jan 2023 – Jun 2025) 
across 9 branches, 12 Bajaj models, with customer demographics, payment 
mode, finance company, loan tenure/interest/EMI, loan status, sales 
executive, referral source, and customer satisfaction data.

## Key Insights

1. **Seasonality** — Sales peak in the Oct–Nov festive window and 
   Dec–Feb wedding season; Jul–Aug monsoon is the weakest period.
2. **Finance penetration** — A majority of sales are financed, with 
   Bajaj Finance the dominant lender.
3. **Loan risk segments** — Daily-wage and student occupation segments 
   show a meaningfully higher loan rejection rate.
4. **Model mix** — Commuter models drive volume; Cruiser/Electric models 
   drive disproportionate revenue share.
5. **Referral channel** — Exchange-offer camps and pre-approved finance 
   offers convert a meaningful share of sales.

## How to Run

1. Open `Bajaj_Showroom_EDA.ipynb` in Jupyter Notebook, run all cells — 
   cleans the data and produces all charts.
2. Run `sql_analysis.sql` in MySQL Workbench against the cleaned CSV — 
   15+ KPI queries covering sales, finance, and customer analysis.
3. Follow `powerbi_dashboard_guide.md` to build the Power BI dashboard 
   using the cleaned dataset.

## About Me

Data Analyst with hands-on Business Development Associate experience at 
Bajaj Finance and two-wheeler showroom sales — this project combines 
that real-world domain context with SQL, Python, and Power BI skills.

---
*All data in this project is synthetically generated for portfolio 
purposes and does not represent real Bajaj Finance or Bajaj Auto 
customer records.*
