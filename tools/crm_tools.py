"""The four tools the GMC CRM agent can call, plus the data loader and lead rules.

Plain functions: they take a SQLite connection and return JSON strings.
tests/test_tools.py checks them; the web app runs the same rules in JavaScript.
"""
import json
import os
import sqlite3
from datetime import date

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYBOOK_PATH = os.path.join(HERE, "..", "knowledge", "playbook.json")

# ---- Thresholds (documented in knowledge/lead_rules.md) ----
LEASE_WINDOW_DAYS = 180
LOAN_WINDOW_DAYS = 180
LOAN_PAID_OFF_DAYS = 365
TRADE_UP_YEARS = 3
TRADE_UP_MILES = (45000, 99999)
AGING_YEARS = 8
AGING_MILES = 100000
FIRST_BUYER_DAYS = 365
HANDOFF_SPEND = 1500
HANDOFF_REPAIRS = 3
REFERRAL_RATING = 4.5
REFERRAL_VISITS = 3


def load_data(xlsx_path):
    """Load Data List.xlsx (two sheets) into an in-memory SQLite database."""
    customers = pd.read_excel(xlsx_path, sheet_name="Customers_Vehicles")
    visits = pd.read_excel(xlsx_path, sheet_name="Service_Visits")
    return load_frames(customers, visits)


def load_frames(customers, visits):
    db = sqlite3.connect(":memory:", check_same_thread=False)
    db.row_factory = sqlite3.Row
    for df in (customers, visits):
        for col in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[col]):
                df[col] = df[col].dt.strftime("%Y-%m-%d")
    customers.to_sql("customers", db, index=False)
    visits.to_sql("service_visits", db, index=False)
    return db


LEAD_RULES = {
"Lease-End": f"""
    SELECT Customer_ID, CASE WHEN days_left >= 0 THEN 'Lease ends in ' || days_left || ' days'
                             ELSE 'Lease ended ' || -days_left || ' days ago' END AS reason
    FROM (SELECT *, CAST(julianday(Term_End_Date) - julianday(:today) AS INT) AS days_left FROM customers)
    WHERE Finance_Type = 'Lease' AND days_left BETWEEN -30 AND {LEASE_WINDOW_DAYS}
    ORDER BY days_left""",
"Loan Payoff": f"""
    SELECT Customer_ID, CASE WHEN days_left >= 0 THEN 'Loan paid off in ' || days_left || ' days'
                             ELSE 'Loan paid off ' || -days_left || ' days ago' END AS reason
    FROM (SELECT *, CAST(julianday(Term_End_Date) - julianday(:today) AS INT) AS days_left FROM customers)
    WHERE Finance_Type = 'Loan' AND days_left BETWEEN -{LOAN_PAID_OFF_DAYS} AND {LOAN_WINDOW_DAYS}
    ORDER BY ABS(days_left)""",
"Trade-Up Candidate": f"""
    SELECT Customer_ID, 'Owned ' || years_owned || ' years, ' || Current_Mileage || ' miles' AS reason
    FROM (SELECT *, CAST((julianday(:today) - julianday(Purchase_Date)) / 365.25 AS INT) AS years_owned FROM customers)
    WHERE Finance_Type != 'Lease' AND years_owned >= {TRADE_UP_YEARS}
      AND Current_Mileage BETWEEN {TRADE_UP_MILES[0]} AND {TRADE_UP_MILES[1]}
    ORDER BY Current_Mileage DESC""",
"Aging Vehicle": f"""
    SELECT Customer_ID, Vehicle_Year || ' ' || Model || ', ' || age || ' years old, ' || Current_Mileage || ' miles' AS reason
    FROM (SELECT *, CAST(strftime('%Y', :today) AS INT) - Vehicle_Year AS age FROM customers)
    WHERE age >= {AGING_YEARS} OR Current_Mileage >= {AGING_MILES}
    ORDER BY Current_Mileage DESC""",
"First-Time Buyer Follow-Up": f"""
    SELECT Customer_ID, 'First vehicle, bought ' || days_since || ' days ago' AS reason
    FROM (SELECT *, CAST(julianday(:today) - julianday(Purchase_Date) AS INT) AS days_since FROM customers)
    WHERE First_Vehicle_Purchase = 'Yes' AND days_since BETWEEN 0 AND {FIRST_BUYER_DAYS}
    ORDER BY days_since""",
"Service-to-Sales Handoff": f"""
    SELECT Customer_ID, COUNT(*) || ' repair visits, $' || ROUND(SUM(Repair_Total), 2) || ' in the last year' AS reason
    FROM service_visits
    WHERE Visit_Type LIKE '%Repair%' AND julianday(:today) - julianday(Visit_Date) BETWEEN 0 AND 365
    GROUP BY Customer_ID
    HAVING SUM(Repair_Total) >= {HANDOFF_SPEND} OR COUNT(*) >= {HANDOFF_REPAIRS}
    ORDER BY SUM(Repair_Total) DESC""",
"Referral Prompt": f"""
    SELECT Customer_ID, 'Average service rating ' || ROUND(AVG(Service_Rating), 2) || ' over ' || COUNT(*) || ' visits' AS reason
    FROM service_visits
    GROUP BY Customer_ID
    HAVING AVG(Service_Rating) >= {REFERRAL_RATING} AND COUNT(*) >= {REFERRAL_VISITS}
    ORDER BY AVG(Service_Rating) DESC, COUNT(*) DESC""",
}


def _norm(s):
    return "".join(ch for ch in str(s).lower() if ch.isalpha())


def match_lead_type(text):
    """Match loose input like 'lease end' to a lead type name, or None."""
    for lt in LEAD_RULES:
        if _norm(text) and _norm(text) in _norm(lt):
            return lt
    return None


def run_rule(db, lead_type, today=None):
    today = today or date.today().isoformat()
    return [dict(r) for r in db.execute(LEAD_RULES[lead_type], {"today": today})]


def find_leads(db, lead_type, limit=10, today=None):
    lt = match_lead_type(lead_type)
    if lt is None:
        return json.dumps({"error": f"Unknown lead type '{lead_type}'.", "valid_types": list(LEAD_RULES)})
    rows = run_rule(db, lt, today)
    out = []
    for r in rows[:limit]:
        c = db.execute("SELECT Vehicle_Year, Make, Model, Finance_Type FROM customers WHERE Customer_ID = ?",
                       (r["Customer_ID"],)).fetchone()
        out.append({"customer_id": r["Customer_ID"], "vehicle": f"{c['Vehicle_Year']} {c['Make'] or 'GMC'} {c['Model']}",
                    "finance": c["Finance_Type"], "reason": r["reason"]})
    return json.dumps({"lead_type": lt, "total_matching": len(rows), "customers": out})


def get_customer_profile(db, customer_id, today=None):
    today = today or date.today().isoformat()
    cid = str(customer_id).strip().upper()
    c = db.execute("SELECT * FROM customers WHERE Customer_ID = ?", (cid,)).fetchone()
    if c is None:
        return json.dumps({"error": f"No customer with ID {cid}."})
    profile = {k: c[k] for k in c.keys() if k != "Seeded_Lead_Type"}
    if c["Term_End_Date"]:
        profile["days_left_on_term"] = (date.fromisoformat(str(c["Term_End_Date"])[:10]) - date.fromisoformat(today)).days
    profile["lead_types"] = [lt for lt in LEAD_RULES if any(r["Customer_ID"] == cid for r in run_rule(db, lt, today))]
    v = [dict(r) for r in db.execute(
        "SELECT Visit_Date, Visit_Type, Repair_Total, Turnaround_Days, Service_Rating "
        "FROM service_visits WHERE Customer_ID = ? ORDER BY Visit_Date", (cid,))]
    profile["service_summary"] = {
        "visits": len(v),
        "total_spent": round(sum(x["Repair_Total"] for x in v), 2),
        "avg_rating": round(sum(x["Service_Rating"] for x in v) / len(v), 2) if v else None,
    }
    profile["recent_visits"] = v[-10:]
    return json.dumps(profile, default=str)


def get_playbook(lead_type, path=PLAYBOOK_PATH):
    lt = match_lead_type(lead_type)
    with open(path) as f:
        playbook = json.load(f)
    if lt is None:
        return json.dumps({"error": f"Unknown lead type '{lead_type}'.", "valid_types": list(playbook)})
    return json.dumps({"lead_type": lt, "talking_points": playbook[lt]})


def calculate_payment(price, apr_percent, months, down_payment=0.0):
    principal = float(price) - float(down_payment)
    n, r = int(months), float(apr_percent) / 1200
    if principal <= 0 or n <= 0 or r < 0:
        return json.dumps({"error": "Need a positive price, months, and a rate of 0 or more."})
    m = principal / n if r == 0 else principal * r / (1 - (1 + r) ** -n)
    return json.dumps({"amount_financed": round(principal, 2), "monthly_payment": round(m, 2),
                       "total_paid": round(m * n, 2), "total_interest": round(m * n - principal, 2)})
