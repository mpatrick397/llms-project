"""
title: GMC CRM Tools
author: Michael Patrick
description: Finds sales leads, customer profiles, talking points and loan payments from the dealership's own data. Runs locally; no data leaves the computer.
version: 1.0.0
requirements: pandas, openpyxl
"""

# Paste this whole file into Open WebUI: Workspace > Tools > + (Create).
# Then open the tool's Valves (gear icon) and set project_path to this project folder.
# The tool imports tools/crm_tools.py from that folder, so the lead rules live in one place.

import json
import os
import sys
from datetime import date

from pydantic import BaseModel, Field


class Tools:
    class Valves(BaseModel):
        project_path: str = Field(
            default=os.path.join(os.path.expanduser("~"), "Desktop", "GMC CRM Agent"),
            description="Full path to the GMC CRM Agent project folder",
        )
        today: str = Field(
            default="",
            description="Date to treat as today, YYYY-MM-DD. Leave blank for the real date.",
        )

    def __init__(self):
        self.valves = self.Valves()
        self._db = None
        self._loaded_from = None
        self._crm = None

    # ---- helpers (names start with _ so Open WebUI doesn't offer them to the model) ----
    def _load(self):
        root = self.valves.project_path
        if self._db is not None and self._loaded_from == root:
            return
        tools_dir = os.path.join(root, "tools")
        if tools_dir not in sys.path:
            sys.path.insert(0, tools_dir)
        import crm_tools  # noqa: E402

        data_file = os.path.join(root, "data", "Data List.xlsx")
        if not os.path.exists(data_file):
            raise FileNotFoundError(f"Data file not found: {data_file}. Put Data List.xlsx in the data folder.")
        self._crm = crm_tools
        self._db = crm_tools.load_data(data_file)
        self._loaded_from = root

    def _today(self):
        return self.valves.today or date.today().isoformat()

    def _run(self, fn):
        try:
            self._load()
            return fn()
        except Exception as e:  # the model sees the error and can tell the salesperson
            return json.dumps({"error": f"{type(e).__name__}: {e}"})

    # ---- tools the model can call ----
    def find_leads(self, lead_type: str, limit: int = 10) -> str:
        """
        Find a ranked list of customers who are one type of sales lead, each with the reason.
        :param lead_type: One of: Lease-End, Loan Payoff, Trade-Up Candidate, Aging Vehicle, First-Time Buyer Follow-Up, Service-to-Sales Handoff, Referral Prompt.
        :param limit: How many customers to return (default 10).
        """
        return self._run(lambda: self._crm.find_leads(self._db, lead_type, int(limit), self._today()))

    def get_customer_profile(self, customer_id: str) -> str:
        """
        Get one customer's vehicle, finance terms, days left on term, lead types and recent service history.
        :param customer_id: The customer ID, e.g. C0042.
        """
        return self._run(lambda: self._crm.get_customer_profile(self._db, customer_id, self._today()))

    def get_playbook(self, lead_type: str) -> str:
        """
        Get the dealership's talking points for one lead type. Use before drafting a text, email or call script.
        :param lead_type: The lead type, e.g. Lease-End.
        """
        return self._run(lambda: self._crm.get_playbook(lead_type))

    def calculate_payment(self, price: float, apr_percent: float, months: int, down_payment: float = 0.0) -> str:
        """
        Calculate a monthly loan payment, total paid and total interest.
        :param price: Vehicle price in dollars.
        :param apr_percent: Annual interest rate, e.g. 6.9.
        :param months: Loan length in months.
        :param down_payment: Down payment in dollars (default 0).
        """
        return self._run(lambda: self._crm.calculate_payment(price, apr_percent, months, down_payment))
