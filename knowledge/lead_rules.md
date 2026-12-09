# Lead rules

The seven lead types the agent can find. Each is one SQL query in `tools/crm_tools.py`; the thresholds are constants at the top of that file.

| Lead type | Rule | Ranked by |
|---|---|---|
| Lease-End | Lease ends within 180 days (or ended in the last 30) | Soonest first |
| Loan Payoff | Loan ends within 180 days, or was paid off in the last 365 | Closest to payoff date |
| Trade-Up Candidate | Not a lease, owned 3+ years, 45,000–99,999 miles | Most miles |
| Aging Vehicle | Vehicle 8+ model years old, or 100,000+ miles | Most miles |
| First-Time Buyer Follow-Up | First vehicle, bought in the last 365 days | Most recent |
| Service-to-Sales Handoff | Last 12 months: $1,500+ in repairs, or 3+ repair visits | Highest repair spend |
| Referral Prompt | 3+ service visits with an average rating of 4.5+ | Highest rating |

Talking points for each lead type are in `playbook.json`.
