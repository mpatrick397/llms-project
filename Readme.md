# Patrick GMC Sales Assistant

**Tailored sales advice from the data a dealership already holds — on the dealership's own computer.**

Ask *"Who should I call today?"* and get a ranked call list, the reason behind every name, and a draft text. A local AI agent for car salespeople, built for Patrick GMC as an individual project for *LLMs & You* (Fall 2026).

[Live demo](https://claude.ai/artifact/PeVx5Qziip7VDqnDpRJuEm) · [Stack diagram](#how-it-works) · [Setup guide](docs/openwebui_setup.md) · [The work behind it](#the-work-behind-it) · [Changelog](changelog.txt)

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

The crux is in one sentence: **it gives tailored advice from the data the dealership already holds, and that data never leaves the dealership.**

| The problem | What the assistant does about it |
|:---|:---|
| Sales and service records are split up | It reads customers, vehicles, finance terms and service visits together, linked by customer |
| Follow-up depends on memory | Seven lead rules find the customers worth calling today, ranked, every time someone asks |
| Reports nobody runs | No reports, no filters: the salesperson just asks a question in plain English |
| New salespeople don't know why to call | Every lead shows its reason (for example, "Lease ends in 51 days") |
| Service can't hand off to sales | The Service-to-Sales Handoff rule turns big repair bills into sales leads |
| Customer data is sensitive | The model, chat app and database all run on the store's computer. Nothing is sent to an outside company |

## How this is different

| | What it does | The catch for this job |
|:---|:---|:---|
| **VinSolutions** (Cox Automotive) — what the store uses today | Full dealer CRM: sales, service and accounting modules, an inbox for texts and emails, and an AI assistant for internet leads | The modules are separate, salespeople can't see across them, and its leads are often scraped from the internet: someone 40 miles away showed interest, no phone number |
| **DriveCentric** | The most AI-focused dealer CRM: one inbox for texts, emails, calls and chat | It *replaces* the store's CRM, a big switch for a store that already has one |
| **Lead-mining add-ons** (Fullpath, Impel, AutoAlert) | Find customers near lease end or with trade-in equity, then run campaigns | Contracted per store, and they run in the vendor's cloud |
| **This project** | A plain-English call list from the store's own customers, with the reason for every lead | Runs on the store's computer, on top of what the store already has. No replacement, no cloud, no scraping |

## What you can ask it

- *"Who are my top 5 lease-end leads?"*
- *"Which customers have been spending a lot in service lately?"*
- *"Tell me about customer C0042."*
- *"Draft a short text I could send them."*
- *"What's the payment on a $52,000 Sierra at 6.9% for 72 months with $5,000 down?"*

Every answer names customers by ID, gives the reason they're a lead, and leaves the salesperson in charge: **the assistant drafts messages, it never sends them.** No AI slop going out to customers; the personal touch stays with the person.

## How it works

![Stack diagram](docs/stack-diagram-detailed.png)

One question, start to finish:

1. **Ask.** The salesperson logs in to Open WebUI in any browser on the store network and types a question.
2. **Add context.** Open WebUI adds the system prompt (`prompt.txt`: today's date and the rules) and the chat so far.
3. **Decide.** The local model, Qwen3 8B, decides whether it needs store data. If it does, it asks for a tool.
4. **Look it up.** Open WebUI runs the tool, which queries the SQLite database or reads the playbook, and hands the result back.
5. **Repeat or answer.** The model calls another tool, or writes the answer: a ranked list with reasons, or a draft text.
6. **Human review.** The salesperson reads it and sends any message themselves.

Everything inside the dashed line runs on one computer at the dealership. Two local addresses (Open WebUI at `localhost:8080`, Ollama at `localhost:11434`) and no cloud: no API key, no per-question cost.

## Why it's built this way

| Choice | Instead of | Why |
|:---|:---|:---|
| **Local model** (Qwen3 8B in Ollama) | A cloud API such as Claude | Buying a car takes a lot of personal data. The project started on the Claude API; switching to a local model means no customer record is ever sent to an outside company. The trade-off: a small model chains tools less reliably, so the precise work is done by SQL, not the model. |
| **Open WebUI** as chat app and harness | Gradio plus a hand-written loop | It already runs the tool loop, keeps chat history, and gives each salesperson a login with roles. The project's own code is just the tools. |
| **One agent with tools** | A fixed RAG pipeline, or a team of agents | A fixed pipeline can't hold a step-by-step conversation ("best lease-end lead → their profile → what do I say?"). A team of agents was discussed with Dr. Gleason and ruled out: more cost and more bugs for a problem that doesn't need it. (Singh et al., *Agentic RAG*, §5.1) |
| **SQLite with fixed SQL rules** | A vector database, or letting the model write SQL | The data is a table of dates, dollars and mileage. "Whose lease ends in 90 days?" needs exact date math, which a vector (meaning-based) search can't do, and the dataset is small enough that a big search index would only add cost and power. Fixed rules give the same answer every time and are tested. |
| **No send tool** | Letting the AI text customers | Texting customers needs their consent, and customers should hear from a person. The model drafts; the salesperson sends. |

## The seven lead types

Each is a single SQL query in [`tools/crm_tools.py`](tools/crm_tools.py). The thresholds are plain numbers at the top of that file, so a sales manager can read and change them.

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

## Privacy by design

- The model, the chat app and the database all run on the dealership's computer.
- Every salesperson logs in; an admin decides who can use the CRM tools.
- The tools are read-only. Nothing the assistant does can change a customer record.
- The assistant cannot send messages.
- No internet scraping: it only knows the store's own customers.
- Customer data is never committed to this repository (`.gitignore` blocks `Data List.xlsx`).
- The data here is a realistic stand-in: real customer records couldn't be used for a class project, so the dataset was designed with help from the dealership to match what real records look like.
- The [web demo](https://claude.ai/artifact/PeVx5Qziip7VDqnDpRJuEm) is the one exception: it uses a cloud model, so it only ever runs on that stand-in data.

## Quick start

You need a computer with **16 GB of RAM** (a GPU makes answers much faster), **Python 3.11**, and about **6 GB** of free disk for the model.

**1. Install Ollama** from [ollama.com](https://ollama.com), then download the model:

```bash
ollama pull qwen3:8b
```

**2. Get the project and its libraries.**

macOS / Linux:

```bash
git clone https://github.com/mpatrick397/llms-project.git
cd llms-project
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt open-webui
```

Windows (PowerShell):

```powershell
git clone https://github.com/mpatrick397/llms-project.git
cd llms-project
python -m venv .venv; .venv\Scripts\Activate.ps1
pip install -r requirements.txt open-webui
```

**3. Add the data.** Put `Data List.xlsx` in the `data/` folder.

**4. Start Open WebUI** and open http://localhost:8080:

```bash
open-webui serve
```

**5. Set up the assistant** (one time, about five minutes — full steps in [`docs/openwebui_setup.md`](docs/openwebui_setup.md)):
- **Workspace › Tools › +** — paste in `tools/openwebui_gmc_crm.py`, then set its **project_path** to this folder.
- **Workspace › Models › +** — base model `qwen3:8b`, system prompt from `prompt.txt`, tick **GMC CRM Tools**, set **Function Calling** to **Native**.

**6. Ask it something:** *"Who are my top 5 lease-end leads?"*

**Just want to see it?** Try the [web demo](https://claude.ai/artifact/PeVx5Qziip7VDqnDpRJuEm). Nothing to install, stand-in data only.

## Tests

The lead rules and tools are tested on a small made-up dataset. No model needed.

```bash
pytest tests/
```

To ask a question from the terminal instead of Open WebUI:

```bash
python src/agent.py "Who are my top 5 lease-end leads?"
```

## Project layout

| Path | What's in it |
|:---|:---|
| [`tools/`](tools/) | `crm_tools.py`: the data loader, seven lead rules and four tools. `openwebui_gmc_crm.py`: the tool file you paste into Open WebUI (it imports the rules, never copies them). |
| [`src/`](src/) | `agent.py`: the same agent from the command line, for testing. `web/`: the browser demo. |
| [`knowledge/`](knowledge/) | `playbook.json` (talking points per lead type) and `lead_rules.md`. |
| [`data/`](data/) | Where `Data List.xlsx` goes. Kept out of git. |
| [`tests/`](tests/) | Tests for every lead rule, every tool, and the Open WebUI tool. |
| [`docs/`](docs/) | Stack diagrams, the Open WebUI setup guide, the stack breakdown, and the earlier Claude API notebook (`archive/`). |
| [`prompt.txt`](prompt.txt) | The assistant's system prompt. |
| [`changelog.txt`](changelog.txt) | What changed, and when. |

## The work behind it

How the project got here, and where each piece of that work lives:

| When | What | Where |
|:---|:---|:---|
| Nov 12 | Found the data, loaded it in Colab, chose single-agent RAG, listed the tools | [`changelog.txt`](changelog.txt) |
| Nov 30 | First stack diagram; instructor feedback asked for a tool behind every box and line, and a decision on API vs. local | [`docs/stack-breakdown.docx`](docs/GMC-CRM-Stack-Breakdown.docx), [`docs/stack-diagram.png`](docs/stack-diagram.png) |
| Nov 30 | Working prototype on the Claude API: SQLite, lead rules, tools, Gradio chat | [`docs/archive/`](docs/archive/) |
| Nov 30 | Browser demo: lead board, chat, customer records | [`src/web/`](src/web/), [live](https://claude.ai/artifact/PeVx5Qziip7VDqnDpRJuEm) |
| Dec 1 | Switched to a local model to keep customer data in the store; switched to Open WebUI as the chat app and harness; added tests | [`tools/`](tools/), [`tests/`](tests/), [`docs/openwebui_setup.md`](docs/openwebui_setup.md) |
| Dec 1–8 | Pitch deck, presentation (Dec 3), detailed stack diagram | [`docs/stack-diagram-detailed.png`](docs/stack-diagram-detailed.png), [`docs/links.txt`](docs/links.txt) |

## Known limits

- **Not yet measured on the live model.** The rules and tools are tested; how often Qwen3 8B picks the right tool has not been measured yet.
- **Two-step questions are the weak spot.** A small local model can miss the second lookup in "who's my best lease-end lead, and what should I say?"
- **Fixed thresholds.** A lease ending in 181 days isn't a Lease-End lead. The numbers are starting points until a sales manager reviews them.
- **No inventory, trade-in values or pricing yet.** The assistant says so instead of guessing.
- **Stand-in data.** All 300 customers and 1,476 service visits are generated to look like the real thing.

## What's next

- **Customer notes — a digital Rolodex.** A place to save what a salesperson learns about each customer (family, where they're from, what they care about) and a tool to read it back before a call. People like talking about their families when they're making a big decision; this makes every salesperson remember like the best one. Stored locally like everything else.
- **An offer tool.** Give a salesperson an approved quote range within the store's pricing rules (for example, relative to MSRP), so a deal can close on one call without waiting on a manager. Suggested by a classmate during the presentation.
- **Run it on Patrick GMC's real records**, on the local install.
- **Inventory and trade-in values** as new tools.
- **The store's documents** (sales scripts, incentive PDFs, warranty policies) in Open WebUI's knowledge base, so the assistant can search them by meaning. This is where a vector database earns its place.
- **Other dealerships** bringing their own data.

## Credits

Michael Patrick · *LLMs & You* · Fall 2026 · with thanks to the Patrick GMC management team for the problems and the data design, and to Dr. Gleason for the design feedback.

Built with help from Claude Code, which wrote much of the code, tests, documentation and diagrams from the project brief. The design decisions, and the reasons for them, are recorded above and in [`changelog.txt`](changelog.txt).
