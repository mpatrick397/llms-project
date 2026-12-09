"""Checks the Open WebUI tool file works on its own, the way Open WebUI loads it. Run: pytest tests/"""
import importlib.util
import json
import os

import test_tools  # reuses the tiny made-up dataset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_tool():
    spec = importlib.util.spec_from_file_location("owui_tool", os.path.join(ROOT, "tools", "openwebui_gmc_crm.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    t = mod.Tools()
    t.valves.project_path = ROOT
    t.valves.today = test_tools.TODAY
    return t


def test_tool_methods_with_injected_db():
    t = load_tool()
    import crm_tools
    t._crm, t._db, t._loaded_from = crm_tools, test_tools.make_db(), ROOT   # skip the Excel file
    assert json.loads(t.find_leads("lease end", 3))["customers"][0]["customer_id"] == "C0001"
    assert json.loads(t.get_customer_profile("C0002"))["service_summary"]["visits"] == 2
    assert "talking_points" in json.loads(t.get_playbook("Referral Prompt"))
    assert json.loads(t.calculate_payment(52000, 6.9, 72, 5000))["monthly_payment"] == 799.05


def test_missing_data_file_is_a_clear_error():
    t = load_tool()
    t.valves.project_path = "/nonexistent/folder"
    t._db = None
    out = json.loads(t.find_leads("Lease-End"))
    assert "error" in out


def test_only_tool_methods_are_public():
    t = load_tool()
    public = sorted(m for m in dir(t) if callable(getattr(t, m)) and not m.startswith("_") and m != "Valves")
    assert public == ["calculate_payment", "find_leads", "get_customer_profile", "get_playbook"]
