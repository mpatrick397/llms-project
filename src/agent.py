"""Command-line version of the agent, for quick tests without Open WebUI.

The main app is Open WebUI (see docs/openwebui_setup.md). This script runs the same
four tools with the same local model from the terminal.

Customer data never leaves the machine: the model runs locally through Ollama
(https://ollama.com), and the tools read a local SQLite database.

Setup (once):
    1. Install Ollama, then:  ollama pull qwen3:8b
    2. pip install -r requirements.txt
    3. Put Data List.xlsx in data/

The loop: send the conversation and tool definitions to the model; if it asks
for tools, run them here and send the results back; repeat until it answers.
"""
import json
import os
import sys
from datetime import date

import ollama

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import crm_tools  # noqa: E402

MODEL = os.environ.get("CRM_MODEL", "qwen3:8b")   # any Ollama model with tool support
MAX_ROUNDS = 6                                     # stop runaway tool loops

DATA_FILE = os.path.join(ROOT, "data", "Data List.xlsx")
TODAY = date.today().isoformat()
db = crm_tools.load_data(DATA_FILE)

with open(os.path.join(ROOT, "src", "system_prompt.txt")) as f:
    SYSTEM = f.read().replace("{{CURRENT_DATE}}", TODAY)


# ---- Tools. Ollama reads each function's signature and docstring to build the tool definition. ----
def find_leads(lead_type: str, limit: int = 10) -> str:
    """Find a ranked list of customers who are one type of sales lead, each with the reason.

    Args:
        lead_type: One of: Lease-End, Loan Payoff, Trade-Up Candidate, Aging Vehicle,
            First-Time Buyer Follow-Up, Service-to-Sales Handoff, Referral Prompt.
        limit: How many customers to return (default 10).
    """
    return crm_tools.find_leads(db, lead_type, int(limit), TODAY)


def get_customer_profile(customer_id: str) -> str:
    """Get one customer's vehicle, finance terms, days left on term, lead types and service history.

    Args:
        customer_id: The customer ID, e.g. C0042.
    """
    return crm_tools.get_customer_profile(db, customer_id, TODAY)


def get_playbook(lead_type: str) -> str:
    """Get the dealership's talking points for one lead type. Use before drafting a text, email or call script.

    Args:
        lead_type: The lead type, e.g. Lease-End.
    """
    return crm_tools.get_playbook(lead_type)


def calculate_payment(price: float, apr_percent: float, months: int, down_payment: float = 0.0) -> str:
    """Calculate a monthly loan payment, total paid and total interest.

    Args:
        price: Vehicle price in dollars.
        apr_percent: Annual interest rate, e.g. 6.9.
        months: Loan length in months.
        down_payment: Down payment in dollars (default 0).
    """
    return crm_tools.calculate_payment(price, apr_percent, months, down_payment)


TOOLS = {f.__name__: f for f in (find_leads, get_customer_profile, get_playbook, calculate_payment)}


def run_tool(name, args):
    if name not in TOOLS:
        return json.dumps({"error": f"No tool named {name}."})
    try:
        return TOOLS[name](**(args or {}))
    except Exception as e:  # bad arguments from the model go back to it as an error, not a crash
        return json.dumps({"error": f"{type(e).__name__}: {e}"})


def ask(messages):
    """Run the agent on a conversation (list of {role, content}) and return its final text."""
    convo = [{"role": "system", "content": SYSTEM}] + list(messages)
    for _ in range(MAX_ROUNDS):
        reply = ollama.chat(model=MODEL, messages=convo, tools=list(TOOLS.values()))
        msg = reply.message
        convo.append(msg)
        if not msg.tool_calls:
            return msg.content
        for call in msg.tool_calls:
            convo.append({"role": "tool", "tool_name": call.function.name,
                          "content": run_tool(call.function.name, call.function.arguments)})
    return "I couldn't finish that lookup. Try asking a simpler question."


if __name__ == "__main__":
    print(ask([{"role": "user", "content": " ".join(sys.argv[1:]) or "Who are my top 3 lease-end leads?"}]))
