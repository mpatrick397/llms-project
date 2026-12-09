Put Data List.xlsx in this folder.

It is the synthetic Patrick GMC customer dataset (not checked in here):
  - Customers_Vehicles: 300 customers, one row each
  - Service_Visits: 1,476 service visits, linked by Customer_ID
  - a short data dictionary sheet

Columns

Customers_Vehicles
  Customer_ID, Vehicle_Year, Make, Model, Condition_At_Purchase, Current_Mileage,
  Purchase_Date, Finance_Type (Loan / Lease / Cash), Term_Months, Monthly_Payment,
  Term_End_Date, First_Vehicle_Purchase (Yes / No), Seeded_Lead_Type

Service_Visits
  Customer_ID, Visit_Number, Visit_Date, Visit_Type, Mileage_At_Visit, Repair_Total,
  Turnaround_Days, Warranty_Repair, Loaner_Provided, Service_Rating (1-5)

Seeded_Lead_Type is the label the data was generated with. The agent never sees it;
it is only used to check the lead rules.
