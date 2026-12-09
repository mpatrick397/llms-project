# Patrick GMC Sales Assistant

**Tailored sales advice from the data a dealership already holds.**

Ask *"Who should I call today?"* and get a ranked call list, the reason behind every name, and a draft text. A web app with a single AI agent, built for Patrick GMC as an individual project for *LLMs & You* (Fall 2026).

### ▶ [Open the web app](https://claude.ai/artifact/PeVx5Qziip7VDqnDpRJuEm)

[How it works](#how-it-works) · [Try it](#try-it) · [The work behind it](#the-work-behind-it) · [Changelog](changelog.txt)

---

## The problem

I've worked at Patrick GMC for five years, in both sales and service, and will be joining full-time after graduation. This project started from conversations with a general manager there about what actually slows the sales floor down. Three problems came up:

1. **The records are scattered.** The store runs VinSolutions, with separate sales, service and accounting modules. Managers can see across them; the salespeople doing the calling can't. A customer's service history never reaches the person who could sell them their next vehicle.
2. **Follow-up runs on memory.** New salespeople are already overloaded learning the job, and some sales positions turn over quickly. Lease ends, paid-off loans and big repair bills slip past unless someone happens to remember.
3. **The reports nobody runs.** Finding a lead means digging through reports. Salespeople don't have time, managers shouldn't have to do it for them, and a small business can't always hire someone just for that.

The next sale is already in the data. Nobody has time to dig for it.

**A real example from the service drive:** a customer comes in needing an $11,000 engine. For a lot of those customers, a newer vehicle is the better financial decision, and service writers know it. But there's no easy handoff to sales, so the conversation never happens. Service wants more communication with sales; sales wants more from service.

| Who | Today | With the assistant |
|:---|:---|:---|
| **Salesperson** | Starts the day guessing who to call | Asks in plain English, gets a ranked list with reasons and a draft text |
| **Newer salesperson** | Needs a manager to explain why a customer is worth calling | Every lead comes with its reason, so the call sounds professional from day one |
| **Sales manager** | Pulled away from closing deals to build lists and run payment numbers | Spends that time on their own job: closing and financing |
| **Service writer** | Sees a customer facing a huge repair, with no handoff to sales | High repair spend becomes a sales lead automatically |

## Why this fits the problem

The crux in one sentence: **it gives tailored advice from the data the dealership already holds**, its own customers, vehicles, loans and service visits, not leads scraped from the internet.

| The problem | What the web app does about it |
|:---|:---|
| Sales and service records are split up | It reads customers, vehicles, finance terms and service visits together, linked by customer |
| Follow-up depends on memory | Seven lead rules find the customers worth calling, ranked, the moment the page opens |
| Reports nobody runs | No reports, no filters: the salesperson just asks a question in plain English |
| New salespeople don't know why to call | Every lead shows its reason (for example, "Lease ends in 51 days") |
| Service can't hand off to sales | The Service-to-Sales Handoff rule turns big repair bills into sales leads |
| Nothing to install | It's one link. It opens in any browser, on a phone or a laptop |

## How this is different

| | What it does | The catch for this job |
|:---|:---|:---|
| **VinSolutions** (Cox Automotive) — what the store uses today | Full dealer CRM: sales, service and accounting modules, an inbox for texts and emails, and an AI assistant for internet leads | The modules are separate, salespeople can't see across them, and its leads are often scraped from the internet: someone 40 miles away showed interest, no phone number |
| **DriveCentric** | The most AI-focused dealer CRM: one inbox for texts, emails, calls and chat | It *replaces* the store's CRM, a big switch for a store that already has one |
| **Lead-mining add-ons** (Fullpath, Impel, AutoAlert) | Find customers near lease end or with trade-in equity, then run campaigns | Contracted per store, and built around campaigns rather than one salesperson's call list |
| **This project** | A plain-English call list from the store's own customers, with the reason for every lead | Works on top of what the store already has. No replacement, no scraping, one link |

## Try it

**[Open the web app](https://claude.ai/artifact/PeVx5Qziip7VDqnDpRJuEm)** — you'll need to be signed in to claude.ai.

- **Lead board (left):** how many customers fall into each of the seven lead types. Click one for the ranked list and the reason for each customer. No AI involved.
- **Assistant (center):** ask a question. The first time, claude.ai asks you to allow the page to use Claude. Above each answer, small chips show which tools the agent used (for example `find_leads · Lease-End · top 5`), so you can watch it work.
- **Customer record (right):** vehicle, finance terms, days left on the term, lead types and service history. Every customer ID in an answer is clickable.
- **"As of" date (top right):** change "today" to see the leads on another day.

Questions to try:

- *"Who are my top 5 lease-end leads?"*
- *"Which customers have had a lot of repairs lately?"*
- *"Who should I ask for a referral?"*
- *"What would a $52,000 Sierra cost per month at 6.9% for 72 months with $5,000 down?"*
- Click a customer, then *"Draft a text I could send them."*

**The assistant drafts messages, it never sends them.** No AI slop going out to customers; the personal touch stays with the salesperson.

## How it works

![Stack diagram](docs/stack-diagram-web.png)

The whole app is one web page. Everything runs in the browser except the model, Claude, which the page reaches through claude.ai.

One question, start to finish:

1. **Ask.** The salesperson types a question into the chat on the page.
2. **Add context.** The page sends Claude the question, the last 12 turns of the chat, and its instructions: today's date and the rules (look it up first, never invent customers, get the playbook before drafting, use customer IDs).
3. **Decide.** Claude decides whether it needs store data. If it does, it asks for one of the four tools.
4. **Look it up.** The page runs that tool itself, in the browser, against the dealership data loaded into the page, and sends the result back to Claude.
5. **Repeat or answer.** Claude asks for another tool, or writes the answer: a ranked list with reasons, or a draft text. The answer streams into the chat, and customer IDs in it open the record panel.
6. **Human review.** The salesperson reads it and sends any message themselves.

The lead board and customer records don't use AI at all: they run the same seven lead rules directly on the data, so a salesperson can browse leads even without asking a question.

## Why it's built this way

| Choice | Instead of | Why |
|:---|:---|:---|
| **One web page, shared by link** | A server app or a local install | Nothing to install or host. A salesperson opens a link on a phone or laptop. |
| **Claude through claude.ai** | Claude through an API key, or a local model | No API key to manage or leak, and no per-question bill to the project: each person uses their own Claude account. A local model was built and tested too (see [For real customer records](#for-real-customer-records)); for a prototype anyone can open, the web app wins. |
| **Tools run in the page** | Letting the model read the data directly | Claude never sees the whole dataset. It asks for exactly what it needs, and the page answers with small, specific results, so it can't make up customers it was never shown. |
| **One agent with tools** | A fixed RAG pipeline, or a team of agents | A fixed pipeline can't hold a step-by-step conversation ("best lease-end lead → their profile → what do I say?"). A team of agents was discussed with Dr. Gleason and ruled out: more cost and more bugs for a problem that doesn't need it. (Singh et al., *Agentic RAG*, §5.1) |
| **Fixed lead rules on the data** | A vector database, or letting the model write queries | The data is a table of dates, dollars and mileage. "Whose lease ends in 90 days?" needs exact date math, which a vector (meaning-based) search can't do. Fixed rules give the same answer every time and are tested. |
| **No send tool** | Letting the AI text customers | Texting customers needs their consent, and customers should hear from a person. The model drafts; the salesperson sends. |

## The seven lead types

The thresholds are plain numbers, so a sales manager can read and change them. They live in [`src/web/index.html`](src/web/index.html) for the web app, and in [`tools/crm_tools.py`](tools/crm_tools.py) for the local version.

| Lead type | Who counts | Ranked by |
|:---|:---|:---|
| **Lease-End** | Lease ends within 180 days, or ended in the last 30 | Soonest first |
| **Loan Payoff** | Loan ends within 180 days, or was paid off in the last year | Closest to payoff |
| **Trade-Up Candidate** | Owned 3+ years, 45,000–99,999 miles, not a lease | Most miles |
| **Aging Vehicle** | 8+ model years old, or 100,000+ miles | Most miles |
| **First-Time Buyer Follow-Up** | First vehicle, bought in the last year | Most recent |
| **Service-to-Sales Handoff** | $1,500+ in repairs, or 3+ repair visits, in the last year | Highest repair spend |
| **Referral Prompt** | 3+ service visits averaging 4.5 stars or better | Highest rating |

## The four tools

| Tool | You give it | It gives back | Who it's for |
|:---|:---|:---|:---|
| `find_leads` | A lead type, how many | Ranked customers, each with the reason | Anyone starting their day |
| `get_customer_profile` | A customer ID | Vehicle, mileage, loan or lease terms, days left, lead types, recent service | Experienced salespeople who already know who they want to call |
| `get_playbook` | A lead type | The store's talking points for that kind of customer | Newer salespeople preparing a call |
| `calculate_payment` | Price, rate, months, down payment | Monthly payment, total paid, total interest | Salespeople who'd otherwise wait on a sales manager for the numbers |

## About the data

Real customer records couldn't be used for a class project: buying a car takes a lot of personal data. So the dataset, `Data List.xlsx`, was designed with help from the dealership to look like real records: **300 customers** (vehicle, mileage, purchase date, loan, lease or cash, payment, term end) and **1,476 service visits** (date, type, cost, days in the shop, a 1–5 rating), linked by customer ID. About 88% of the vehicles are GMCs.

The web app loads it as two JSON files in [`src/web/`](src/web/), made with [`export_data.py`](src/web/export_data.py).

**Checking the lead rules against the data.** The dataset also labels which lead types each customer was designed to be (`Seeded_Lead_Type`). The assistant never sees that column; it's only there to check the rules. Run as of Dec 9, 2026:

| Lead type | Rules find | Labeled in the data | Labeled customers the rules find |
|:---|---:|---:|---:|
| Lease-End | 34 | 34 | **34 of 34** |
| Aging Vehicle | 66 | 38 | **38 of 38** |
| Loan Payoff | 55 | 34 | **34 of 34** |
| Service-to-Sales Handoff | 37 | 16 | **16 of 16** |
| First-Time Buyer Follow-Up | 33 | 34 | **33 of 34** |
| Trade-Up Candidate | 91 | 48 | 20 of 48 |
| Referral Prompt | 21 | 40 | 3 of 40 |

Five rules find nearly every labeled customer, plus more the labels don't mark, which is fine for a call list. Two need work: the Trade-Up and Referral thresholds don't match how the data defines those customers, so they're the first thresholds for a sales manager to review.

**Privacy note:** in the web app, the question and the tool results (the customer rows Claude asks for) go to Claude through claude.ai. That's fine for stand-in data. For real customer records, use the local version below.

## For real customer records

Buying a car takes a lot of personal data, so a dealership's real records shouldn't leave the building. This repository also holds a **local version** of the same assistant, where nothing goes to the cloud:

- **Model:** Qwen3 8B, run on the dealership's own computer with Ollama
- **Chat app and harness:** Open WebUI, with a login for each salesperson
- **Tools and lead rules:** the same four tools and seven rules, in Python ([`tools/`](tools/)), reading a SQLite database

Setup: [`docs/openwebui_setup.md`](docs/openwebui_setup.md). Diagram: [`docs/stack-diagram-detailed.png`](docs/stack-diagram-detailed.png). The trade-off: a small local model is less reliable at chaining tools than Claude, and it needs a computer with 16 GB of RAM.

Tests for the Python tools and lead rules (no model needed):

```bash
pip install -r requirements.txt
pytest tests/
```

## Project layout

| Path | What's in it |
|:---|:---|
| [`src/web/`](src/web/) | **The web app:** `index.html` (the page, its lead rules and its four tools), `customers.json` and `visits.json` (the data it loads, from `Data List.xlsx`), and `export_data.py` (makes those files). |
| [`docs/`](docs/) | Stack diagrams (`stack-diagram-web.png` for the web app, `stack-diagram-detailed.png` for the local version), the stack breakdown, the Open WebUI setup guide, links, and the earlier Claude API notebook (`archive/`). |
| [`tools/`](tools/) | The local version's tools and lead rules (`crm_tools.py`) and its Open WebUI tool file. |
| [`src/agent.py`](src/agent.py) | The local version from the command line, for testing. |
| [`knowledge/`](knowledge/) | `playbook.json` (talking points per lead type) and `lead_rules.md`. |
| [`data/`](data/) | Where `Data List.xlsx` goes for the local version. Kept out of git. |
| [`tests/`](tests/) | Tests for every lead rule and tool in the local version. |
| [`prompt.txt`](prompt.txt) | The assistant's instructions. |
| [`changelog.txt`](changelog.txt) | What changed, and when. |

## The work behind it

| When | What | Where |
|:---|:---|:---|
| Nov 12 | Found the data, loaded it in Colab, chose single-agent RAG, listed the tools | [`changelog.txt`](changelog.txt) |
| Nov 30 | First stack diagram; instructor feedback asked for a tool behind every box and line, and a decision on API vs. local | [`docs/GMC-CRM-Stack-Breakdown.docx`](docs/GMC-CRM-Stack-Breakdown.docx), [`docs/stack-diagram.png`](docs/stack-diagram.png) |
| Nov 30 | Working prototype on the Claude API: SQLite, lead rules, tools, Gradio chat | [`docs/archive/`](docs/archive/) |
| Nov 30 | The web app: lead board, chat, customer records | [`src/web/`](src/web/), [live](https://claude.ai/artifact/PeVx5Qziip7VDqnDpRJuEm) |
| Dec 1 | Local version: Qwen3 8B in Ollama, Open WebUI as the chat app and harness, tests | [`tools/`](tools/), [`tests/`](tests/), [`docs/openwebui_setup.md`](docs/openwebui_setup.md) |
| Dec 1–8 | Pitch deck, presentation (Dec 3), detailed stack diagram | [`docs/stack-diagram-detailed.png`](docs/stack-diagram-detailed.png), [`docs/links.txt`](docs/links.txt) |
| Dec 9 | Final version centered on the web app, now running on `Data List.xlsx`; new stack diagram; lead rules checked against the data's labels | [`docs/stack-diagram-web.png`](docs/stack-diagram-web.png), [About the data](#about-the-data) |

## Known limits

- **Two lead rules need tuning.** Trade-Up Candidate and Referral Prompt miss most of the customers the data labels that way (see [About the data](#about-the-data)).
- **Stand-in data.** The dataset is designed to look like the dealership's records, but it isn't real customers.
- **Needs a claude.ai account.** Each person's questions use their own Claude usage, and the page asks permission the first time.
- **Customer rows go to Claude.** Fine for stand-in data; real records belong in the local version.
- **Fixed thresholds.** A lease ending in 181 days isn't a Lease-End lead. The numbers are starting points until a sales manager reviews them.
- **No inventory, trade-in values or pricing yet.** The assistant says so instead of guessing.

## What's next

- **Customer notes — a digital Rolodex.** A place to save what a salesperson learns about each customer (family, where they're from, what they care about) and a tool to read it back before a call. People like talking about their families when they're making a big decision; this makes every salesperson remember like the best one.
- **An offer tool.** Give a salesperson an approved quote range within the store's pricing rules (for example, relative to MSRP), so a deal can close on one call without waiting on a manager. Suggested by a classmate during the presentation.
- **Tune the Trade-Up and Referral thresholds** with a sales manager, and re-run the check above.
- **Real records** in the local version.
- **Inventory and trade-in values** as new tools.
- **The store's documents** (sales scripts, incentive PDFs, warranty policies), searchable by meaning. This is where a vector database earns its place.

## Credits

Michael Patrick · *LLMs & You* · Fall 2026 · with thanks to the Patrick GMC management team for the problems and the data design, and to Dr. Gleason for the design feedback.

Built with help from Claude Code, which wrote much of the code, documentation and diagrams from the project brief. The design decisions, and the reasons for them, are recorded above and in [`changelog.txt`](changelog.txt).
