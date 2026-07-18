"""
Generates a realistic (synthetic) Bajaj Two-Wheeler Showroom
Sales + Finance + Customer dataset for a Data Analyst portfolio project.

Domain mirrors real showroom + Bajaj Finance workflows:
- Vehicle sales across multiple Bajaj models / branches
- Cash vs Finance (EMI) payment split, mirroring Bajaj Finance loan process
- Loan approval funnel, tenure, interest rate, EMI
- Customer demographics, satisfaction, service visits, referral source
- Deliberate real-world messiness (duplicates, missing values, inconsistent
  text casing) so the EDA notebook has a genuine data-cleaning story to tell.
"""

import random
import numpy as np
import pandas as pd
from faker import Faker
from datetime import date, timedelta

random.seed(42)
np.random.seed(42)
fake = Faker("en_IN")
Faker.seed(42)

# ---------------------------------------------------------------------
# Reference data
# ---------------------------------------------------------------------
BRANCHES = {
    "Pune - Pimpri":        ("Pune", 0.16),
    "Pune - Wakad":         ("Pune", 0.11),
    "Pune - Hadapsar":      ("Pune", 0.10),
    "Chhatrapati Sambhajinagar - MG Road": ("Chhatrapati Sambhajinagar", 0.13),
    "Mumbai - Andheri":     ("Mumbai", 0.14),
    "Nashik - College Road":("Nashik", 0.09),
    "Nagpur - Sitabuldi":   ("Nagpur", 0.10),
    "Kolhapur - Rajarampuri": ("Kolhapur", 0.08),
    "Aurangabad Rural - Waluj": ("Aurangabad Rural", 0.09),
}
branch_names = list(BRANCHES.keys())
branch_weights = [v[1] for v in BRANCHES.values()]

MODELS = [
    # (model, category, base_price)
    ("Bajaj Platina 100",     "Commuter", 68000),
    ("Bajaj CT 100",          "Commuter", 60000),
    ("Bajaj Pulsar 125",      "Commuter", 92000),
    ("Bajaj Pulsar 150",      "Sports",   118000),
    ("Bajaj Pulsar NS200",    "Sports",   152000),
    ("Bajaj Pulsar RS200",    "Sports",   178000),
    ("Bajaj Avenger Street 160", "Cruiser", 128000),
    ("Bajaj Avenger Cruise 220", "Cruiser", 168000),
    ("Bajaj Dominar 250",     "Cruiser", 198000),
    ("Bajaj Dominar 400",     "Cruiser", 242000),
    ("Bajaj Chetak Electric", "Electric", 138000),
    ("Bajaj Freedom NG04 CNG","Commuter", 105000),
]

FINANCE_COMPANIES = ["Bajaj Finance", "Bajaj Finance", "Bajaj Finance", "HDB Financial", "Muthoot Finance", "Local Cooperative Bank"]
FIN_WEIGHTS =        [0.55, 0.55, 0.55, 0.15, 0.08, 0.10]  # will normalize

REFERRAL_SOURCES = ["Walk-in", "Online Enquiry", "Existing Customer Referral", "Exchange Offer Camp", "Finance Pre-approved Offer"]
REFERRAL_WEIGHTS = [0.38, 0.17, 0.20, 0.12, 0.13]

OCCUPATIONS = ["Salaried - Private", "Salaried - Govt", "Self-Employed / Business", "Student", "Farmer", "Daily Wage / Driver"]
OCC_WEIGHTS = [0.34, 0.10, 0.24, 0.12, 0.10, 0.10]

SALES_EXECS = ["Rohit Kadam", "Sneha Pawar", "Amit Deshmukh", "Pooja Shinde", "Vikas More",
               "Sayali Jadhav", "Ganesh Kale", "Neha Bhosale", "Shubham Gaikwad", "Anjali Wagh"]

GENDERS = ["Male", "Female"]
GENDER_WEIGHTS = [0.78, 0.22]  # two-wheeler showroom skew, realistic for the segment

# ---------------------------------------------------------------------
# Date range: Jan 2023 - Jun 2025, with seasonality
# ---------------------------------------------------------------------
start_date = date(2023, 1, 1)
end_date = date(2025, 6, 30)
total_days = (end_date - start_date).days

def seasonal_weight(d: date) -> float:
    """Festive (Oct-Nov) and wedding season (Dec-Feb) boost; monsoon (Jul-Aug) dip."""
    m = d.month
    w = 1.0
    if m in (10, 11):
        w = 1.55
    elif m in (12, 1, 2):
        w = 1.25
    elif m in (7, 8):
        w = 0.75
    # mild YoY growth
    yr_factor = 1 + 0.012 * ((d.year - 2023) * 12 + d.month)
    return w * yr_factor

n_rows = 2600

# Build a weighted date pool
date_pool = [start_date + timedelta(days=i) for i in range(total_days + 1)]
date_weights = np.array([seasonal_weight(d) for d in date_pool])
date_weights = date_weights / date_weights.sum()
sale_dates = np.random.choice(date_pool, size=n_rows, p=date_weights)

records = []
for i in range(n_rows):
    sale_id = f"BJS{10000 + i}"
    s_date = sale_dates[i]

    branch = np.random.choice(branch_names, p=np.array(branch_weights) / sum(branch_weights))
    city = BRANCHES[branch][0]

    model, category, base_price = random.choice(MODELS)
    # small price variance (on-road extras, regional RTO/tax differences)
    ex_showroom_price = int(base_price * np.random.uniform(0.97, 1.06))

    age = int(np.clip(np.random.normal(31, 9), 18, 65))
    gender = np.random.choice(GENDERS, p=GENDER_WEIGHTS)
    occupation = np.random.choice(OCCUPATIONS, p=OCC_WEIGHTS)
    customer_name = fake.name_male() if gender == "Male" else fake.name_female()

    # Payment mode: finance more common for costlier bikes / lower income proxies
    finance_prob = 0.62 if category in ("Cruiser", "Electric") else 0.55
    if occupation in ("Student", "Daily Wage / Driver", "Farmer"):
        finance_prob += 0.10
    payment_mode = np.random.choice(["Finance", "Cash"], p=[min(finance_prob, 0.85), 1 - min(finance_prob, 0.85)])

    discount = int(np.random.choice([0, 1000, 2000, 3000, 5000], p=[0.35, 0.25, 0.20, 0.12, 0.08]))
    total_price = ex_showroom_price - discount

    referral = np.random.choice(REFERRAL_SOURCES, p=REFERRAL_WEIGHTS)
    exec_name = random.choice(SALES_EXECS)

    if payment_mode == "Finance":
        finance_company = np.random.choice(FINANCE_COMPANIES, p=np.array(FIN_WEIGHTS) / sum(FIN_WEIGHTS))
        down_pct = np.random.uniform(0.10, 0.35)
        down_payment = int(total_price * down_pct)
        loan_amount = total_price - down_payment
        tenure = int(np.random.choice([12, 18, 24, 30, 36], p=[0.18, 0.20, 0.30, 0.17, 0.15]))
        interest_rate = round(np.random.uniform(11.5, 24.0), 2)
        r = interest_rate / 1200
        emi = round(loan_amount * r * (1 + r) ** tenure / ((1 + r) ** tenure - 1)) if r > 0 else round(loan_amount / tenure)

        # Loan approval funnel — riskier profiles more likely rejected/pending
        approval_score = 0.90
        if occupation in ("Daily Wage / Driver", "Student"):
            approval_score -= 0.18
        if age < 21 or age > 58:
            approval_score -= 0.10
        p_approved = max(approval_score, 0.45)
        p_pending = 0.10
        p_rejected = max(1 - p_approved - p_pending, 0.02)
        probs = np.array([p_approved, p_rejected, p_pending])
        probs = probs / probs.sum()
        loan_status = np.random.choice(["Approved", "Rejected", "Pending"], p=probs)
    else:
        finance_company = None
        down_payment = total_price
        loan_amount = 0
        tenure = 0
        interest_rate = None
        emi = 0
        loan_status = "Not Applicable"

    delivery_status = np.random.choice(["Delivered", "Pending", "Cancelled"], p=[0.90, 0.07, 0.03])
    if loan_status == "Rejected":
        delivery_status = np.random.choice(["Cancelled", "Pending"], p=[0.7, 0.3])

    csat = np.random.choice([5, 4, 3, 2, 1, np.nan], p=[0.30, 0.32, 0.18, 0.08, 0.05, 0.07])
    service_visits = int(np.clip(np.random.poisson(2.1), 0, 8)) if delivery_status == "Delivered" else 0
    exchange = np.random.choice(["Yes", "No"], p=[0.22, 0.78])

    records.append({
        "Sale_ID": sale_id,
        "Sale_Date": s_date,
        "Branch": branch,
        "City": city,
        "Vehicle_Model": model,
        "Vehicle_Category": category,
        "Ex_Showroom_Price": ex_showroom_price,
        "Discount_Amount": discount,
        "Total_Vehicle_Price": total_price,
        "Customer_Name": customer_name,
        "Customer_Age": age,
        "Customer_Gender": gender,
        "Customer_Occupation": occupation,
        "Payment_Mode": payment_mode,
        "Finance_Company": finance_company,
        "Down_Payment": down_payment,
        "Loan_Amount": loan_amount,
        "Tenure_Months": tenure,
        "Interest_Rate_Pct": interest_rate,
        "EMI_Amount": emi,
        "Loan_Status": loan_status,
        "Sales_Executive": exec_name,
        "Referral_Source": referral,
        "Exchange_Vehicle": exchange,
        "Delivery_Status": delivery_status,
        "Customer_Satisfaction_Score": csat,
        "Service_Visits_6M": service_visits,
    })

df = pd.DataFrame(records)

# ---------------------------------------------------------------------
# Inject realistic messiness for a genuine data-cleaning story
# ---------------------------------------------------------------------
# 1. Inconsistent city text casing / whitespace (common ERP export issue)
mask = df.sample(frac=0.06, random_state=1).index
df.loc[mask, "City"] = df.loc[mask, "City"].str.upper()
mask2 = df.sample(frac=0.04, random_state=2).index
df.loc[mask2, "City"] = " " + df.loc[mask2, "City"].str.lower() + "  "

# 2. Duplicate rows (re-exported records)
dupes = df.sample(frac=0.015, random_state=3)
df = pd.concat([df, dupes], ignore_index=True)

# 3. A few missing Customer_Age and Sales_Executive values
for col, frac in [("Customer_Age", 0.02), ("Sales_Executive", 0.015)]:
    idx = df.sample(frac=frac, random_state=4).index
    df.loc[idx, col] = np.nan

# 4. Shuffle rows so it doesn't look date-sorted-and-clean out of the box
df = df.sample(frac=1, random_state=7).reset_index(drop=True)

df.to_csv("/home/claude/project/bajaj_showroom_sales_raw.csv", index=False)
print("Rows:", len(df))
print(df.head(3).to_string())
print("\nMissing values per column:\n", df.isna().sum()[df.isna().sum() > 0])
print("\nDuplicate rows:", df.duplicated().sum())
