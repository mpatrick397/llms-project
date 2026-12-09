"""Tests for the lead rules and tools on a tiny made-up dataset. Run: pytest tests/"""
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import crm_tools  # noqa: E402

TODAY = "2026-12-01"


def make_db():
    customers = pd.DataFrame([
        # lease ending in 60 days
        dict(Customer_ID="C0001", Vehicle_Year=2024, Make="GMC", Model="Terrain", Condition_At_Purchase="New",
             Current_Mileage=30000, Purchase_Date=pd.Timestamp("2023-09-30"), Finance_Type="Lease", Term_Months=39,
             Monthly_Payment=550.0, Term_End_Date=pd.Timestamp("2027-01-30"), First_Vehicle_Purchase="No"),
        # loan paid off 100 days ago, old high-mileage truck
        dict(Customer_ID="C0002", Vehicle_Year=2017, Make="GMC", Model="Sierra 1500", Condition_At_Purchase="Used",
             Current_Mileage=120000, Purchase_Date=pd.Timestamp("2020-08-23"), Finance_Type="Loan", Term_Months=72,
             Monthly_Payment=700.0, Term_End_Date=pd.Timestamp("2026-08-23"), First_Vehicle_Purchase="No"),
        # first-time buyer, bought 30 days ago, cash
        dict(Customer_ID="C0003", Vehicle_Year=2026, Make="GMC", Model="Canyon", Condition_At_Purchase="New",
             Current_Mileage=1500, Purchase_Date=pd.Timestamp("2026-11-01"), Finance_Type="Cash", Term_Months=None,
             Monthly_Payment=None, Term_End_Date=pd.NaT, First_Vehicle_Purchase="Yes"),
    ])
    visits = pd.DataFrame([
        dict(Customer_ID="C0002", Visit_Number=1, Visit_Date=pd.Timestamp("2026-03-01"), Visit_Type="Repair",
             Mileage_At_Visit=110000, Repair_Total=900.0, Turnaround_Days=3, Warranty_Repair="No", Loaner_Provided="Yes", Service_Rating=3),
        dict(Customer_ID="C0002", Visit_Number=2, Visit_Date=pd.Timestamp("2026-09-01"), Visit_Type="Repair",
             Mileage_At_Visit=118000, Repair_Total=800.0, Turnaround_Days=2, Warranty_Repair="No", Loaner_Provided="No", Service_Rating=3),
        *[dict(Customer_ID="C0001", Visit_Number=i, Visit_Date=pd.Timestamp(f"2025-0{i}-15"), Visit_Type="Maintenance",
               Mileage_At_Visit=10000 * i, Repair_Total=100.0, Turnaround_Days=0, Warranty_Repair="No", Loaner_Provided="No", Service_Rating=5)
          for i in (1, 2, 3)],
    ])
    return crm_tools.load_frames(customers, visits)


def ids(db, lead_type):
    return [r["Customer_ID"] for r in crm_tools.run_rule(db, lead_type, TODAY)]


def test_lead_rules():
    db = make_db()
    assert ids(db, "Lease-End") == ["C0001"]
    assert ids(db, "Loan Payoff") == ["C0002"]
    assert ids(db, "Aging Vehicle") == ["C0002"]
    assert ids(db, "First-Time Buyer Follow-Up") == ["C0003"]
    assert ids(db, "Service-to-Sales Handoff") == ["C0002"]   # $1,700 of repairs in the last year
    assert ids(db, "Referral Prompt") == ["C0001"]            # 3 visits, all rated 5


def test_find_leads_accepts_loose_names():
    out = json.loads(crm_tools.find_leads(make_db(), "lease end", 5, TODAY))
    assert out["lead_type"] == "Lease-End"
    assert out["customers"][0]["reason"] == "Lease ends in 60 days"


def test_unknown_lead_type_and_customer():
    db = make_db()
    assert "error" in json.loads(crm_tools.find_leads(db, "banana", 5, TODAY))
    assert "error" in json.loads(crm_tools.get_customer_profile(db, "C9999", TODAY))


def test_customer_profile():
    p = json.loads(crm_tools.get_customer_profile(make_db(), "c0002", TODAY))
    assert p["days_left_on_term"] == -100
    assert set(p["lead_types"]) == {"Loan Payoff", "Aging Vehicle", "Service-to-Sales Handoff"}
    assert p["service_summary"] == {"visits": 2, "total_spent": 1700.0, "avg_rating": 3.0}


def test_playbook():
    assert "lease" in json.loads(crm_tools.get_playbook("Lease-End"))["talking_points"].lower()


def test_calculate_payment():
    out = json.loads(crm_tools.calculate_payment(52000, 6.9, 72, 5000))
    assert out["amount_financed"] == 47000
    assert abs(out["monthly_payment"] - 799.05) < 0.01
    assert json.loads(crm_tools.calculate_payment(10000, 0, 10))["monthly_payment"] == 1000
