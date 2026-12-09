"""Convert Data List.xlsx into the two JSON files the web app reads.
Usage: python3 export_data.py "Data List.xlsx"
Seeded_Lead_Type is left out on purpose: the agent finds leads with its own rules."""
import sys, json, pandas as pd
src = sys.argv[1]
c = pd.read_excel(src, sheet_name="Customers_Vehicles")
v = pd.read_excel(src, sheet_name="Service_Visits")
c = c.drop(columns=["Seeded_Lead_Type"], errors="ignore")
def clean(df):
    df = df.copy()
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].dt.strftime("%Y-%m-%d")
    return json.loads(df.to_json(orient="records"))
json.dump(clean(c), open("customers.json", "w"), separators=(",", ":"))
json.dump(clean(v), open("visits.json", "w"), separators=(",", ":"))
print(len(c), "customers,", len(v), "visits")
