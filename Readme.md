# Patrick GMC Sales Assistant

**Ask "Who should I call today?" and get a ranked call list, the reason behind every name, and a draft text — from the dealership's own records, on the dealership's own computer.**

A local AI agent for car salespeople. Built for Patrick GMC as an individual project for *LLMs & You* (Fall 2026).

[Live demo](https://claude.ai/artifact/PeVx5Qziip7VDqnDpRJuEm) · [Stack diagram](#how-it-works) · [Setup guide](docs/openwebui_setup.md) · [Changelog](changelog.txt)

---

## The problem

A dealership already knows who its next customers are. The signals are sitting in its records: a lease ending in two months, a loan paid off last spring, a truck past 100,000 miles, a customer who spent $2,000 on repairs this year, a loyal customer who rates the service department five stars.

Nobody on a busy sales floor has time to dig those out. Finding them means building filters and exports, so follow-up runs on memory, and leads go cold.

| Who | Today | With the assistant |
|:---|:---|:---|
| **Salesperson** | Starts the day guessing who to call | Asks in plain English, gets a ranked list with reasons and a draft text |
| **Sales manager** | No quick view of which opportunities are going stale | Sees how many customers fall into each lead type |
| **Service writer** | Sees a frustrated repair customer, with no easy handoff to sales | High repair spend shows up as a sales lead automatically |

Big dealer CRMs (VinSolutions, Elead, DriveCentric) and lead-mining add-ons (Fullpath, Impel, AutoAlert) cover parts of this. They are platforms a store switches to or contracts for, and they run on the vendor's cloud. This project is a call list you can question in plain English, with the rule behind every lead in plain view, and **customer records that never leave the building.**

## What you can ask it

- *"Who are my top 5 lease-end leads?"*
- *"Which customers have been spending a lot in service lately?"*
- *"Tell me about customer C0042."*
- *"Draft a short text I could send them."*
- *"What's the payment on a $52,000 Sierra at 6.9% for 72 months with $5,000 down?"*

Every answer names customers by ID, gives the reason they're a lead ("Lease ends in 51 days"), and ends with the salesperson in charge: the assistant drafts messages, it never sends them.

## How it works

![Stack diagram](docs/stack-diagram-detailed.png)

One question, start to finish:

1. **Ask.** The salesperson logs in to Open WebUI in any browser on the store network and types a question.
2. **Add context.** Open WebUI adds the system prompt (`prompt.txt`: today's date and the rules) and the chat so far.
3. **Decide.** The local model, Qwen3 8B, decides whether it needs store data. If it does, it asks for a tool.
4. **Look it up.** Open WebUI runs the tool, which reads the SQLite database or the playbook, and hands the result back.
5. **Repeat or answer.** The model calls another tool, or writes the answer: a ranked list with reasons, or a draft text.
6. **Human review.** The salesperson reads it and sends any message themselves.

Everything inside the dashed line runs on one computer at the dealership. No cloud, no API key, no per-question cost.

## Why it's built this way

| Choice | Instead of | Why |
|:---|:---|:---|
| **Local model** (Qwen3 8B in Ollama) | A cloud API such as Claude | Customer records are protected client data. Running the model on the store's own hardware means nothing is sent to an outside company. The trade-off: a small model chains tools less reliably, so the precise work is done by SQL, not the model. |
| **Open WebUI** as chat app and harness | Gradio plus a hand-written loop | It already runs the tool loop, keeps chat history, and gives each salesperson a login with roles. The project's own code is just the tools. |
| **One agent with tools** | A fixed RAG pipeline, or a team of agents | Real questions need two or three lookups in a row ("best lease-end lead, and what do I say?"). A pipeline can't chain them; a team of agents is overkill for one dataset. (Singh et al., *Agentic RAG*, §5.1) |
| **Fixed SQL rules** | A vector database, or letting the model write SQL | "Whose lease ends in 90 days?" needs exact date math, which meaning-based search can't do. Fixed rules give the same answer every time and are tested. |
| **No send tool** | Letting the AI text customers | Texting customers needs their consent. The model drafts; a person sends. |

## The seven lead types

Each one is a single SQL query in [`tools/crm_tools.py`](tools/crm_tools.py). The thresholds are plain numbers at the top of that file, so a sales manager can read and change them.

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

| Tool | You give it | It gives back |
|:---|:---|:---|
| `find_leads` | A lead type, how many | Ranked customers, each with the reason |
| `get_customer_profile` | A customer ID | Vehicle, mileage, loan or lease terms, days left, lead types, recent service |
| `get_playbook` | A lead type | The store's talking points for that kind of customer |
| `calculate_payment` | Price, rate, months, down payment | Monthly payment, total paid, total interest |

## Privacy by design

- The model, the chat app and the database all run on the dealership's computer.
- Every salesperson logs in; an admin decides who can use the CRM tools.
- The tools are read-only. Nothing the assistant does can change a customer record.
- The assistant cannot send messages.
- Customer data is never committed to this repository (`.gitignore` blocks `Data List.xlsx`).
- The [web demo](https://claude.ai/artifact/PeVx5Qziip7VDqnDpRJuEm) is the one exception: it uses a cloud model, so it only ever runs on synthetic sample data.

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

**Just want to see it?** Try the [web demo](https://claude.ai/artifact/PeVx5Qziip7VDqnDpRJuEm). Nothing to install, sample data only.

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

## Known limits

- **Not yet measured on the live model.** The rules and tools are tested; how often Qwen3 8B picks the right tool has not been measured yet.
- **Two-step questions are the weak spot.** A small local model can miss the second lookup in "who's my best lease-end lead, and what should I say?"
- **Fixed thresholds.** A lease ending in 181 days isn't a Lease-End lead. The numbers are starting guesses until a sales manager reviews them.
- **No inventory or trade-in values yet.** The assistant says so instead of guessing.
- **Synthetic data.** All 300 customers and 1,476 service visits are generated.

## What's next

- Run the assistant on Patrick GMC's real records, on the local install.
- Add inventory and trade-in values as new tools.
- Add the store's documents (sales scripts, incentive PDFs, warranty policies) to Open WebUI's knowledge base, so the assistant can search them by meaning.
- Let other dealerships bring their own data.

## Credits

Michael Patrick · *LLMs & You* · Fall 2026

Built with help from Claude Code, which wrote much of the code, tests, documentation and diagrams from the project brief. The design decisions, and the reasons for them, are recorded above and in [`changelog.txt`](changelog.txt).
