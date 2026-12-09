# GMC CRM Agent

An AI sales assistant for Patrick GMC. A salesperson asks a plain-English question ("Who should I call today?"), and a single agent picks a tool, looks up the dealership's customer and service records, and answers with a ranked list, the reason for each lead, and a draft message to review.

**Everything runs on the dealership's own computer.** The chat app (Open WebUI), the model (Ollama) and the data all stay local, so customer records never leave the store.

Michael Patrick · LLMs & You · Fall 2026

## Folder layout

| Folder / file | What's in it |
|---|---|
| `src/` | `agent.py` (command-line version for quick tests) and `web/` (browser demo, sample data only) |
| `tools/` | `crm_tools.py` (data loader, 7 lead rules, 4 tools) and `openwebui_gmc_crm.py` (the tool you paste into Open WebUI) |
| `knowledge/` | `playbook.json` (talking points per lead type) and `lead_rules.md` |
| `data/` | Where `Data List.xlsx` goes (see `data/README.txt`) |
| `tests/` | Tests for every lead rule, every tool, and the Open WebUI tool |
| `docs/` | `openwebui_setup.md`, stack diagram, stack breakdown, links; `archive/` holds the earlier Claude API notebook |
| `prompt.txt` | The assistant's instructions (system prompt) |
| `changelog.txt` | What changed and when |

## Stack

![Stack diagram](docs/stack-diagram-detailed.png)

- **Interface and harness:** Open WebUI, a self-hosted chat app at http://localhost:8080. It runs the tool-calling loop and handles user logins and roles.
- **Model:** Qwen3 8B, run locally with Ollama
- **Tools:** `find_leads`, `get_customer_profile`, `get_playbook`, `calculate_payment`
- **Data:** `Data List.xlsx` loaded into SQLite with pandas; playbook in JSON

Hardware: a computer with 16 GB of RAM runs it; a GPU makes answers much faster.

## Run it

Full steps: **`docs/openwebui_setup.md`**. In short:

1. Install Ollama and run `ollama pull qwen3:8b`
2. Install Open WebUI (`pip install open-webui`, then `open-webui serve`)
3. Put `Data List.xlsx` in `data/`
4. In Open WebUI, paste `tools/openwebui_gmc_crm.py` as a Tool and set its project_path
5. Create the "Patrick GMC Sales Assistant" model with `prompt.txt` and the tool turned on

Check the tools without a model: `pip install -r requirements.txt`, then `pytest tests/`

## Web demo

https://claude.ai/artifact/PeVx5Qziip7VDqnDpRJuEm shows the same tools and lead rules in a browser. It calls Claude in the cloud, so use it **only with the synthetic sample data**, never real customer records.
