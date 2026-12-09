# Setting up the assistant in Open WebUI

Everything runs on this computer. Takes about 20 minutes the first time, mostly downloads.

## 1. Install the pieces

1. **Ollama** (runs the model): install from https://ollama.com, then in a terminal:
   `ollama pull qwen3:8b`
2. **Open WebUI** (the chat app). Either:
   - Python 3.11: `pip install open-webui`, then `open-webui serve`
   - or Docker: follow the "Quick start with Docker" steps at https://docs.openwebui.com
3. **This project's libraries**, in the same Python as Open WebUI:
   `pip install pandas openpyxl`
4. Put **Data List.xlsx** in this project's `data/` folder.

Open http://localhost:8080 and create the first account. It becomes the admin.

## 2. Add the tool

1. **Workspace > Tools > +**
2. Delete the starter code and paste the whole of `tools/openwebui_gmc_crm.py`. Save.
3. Click the tool's **gear (Valves)** and set **project_path** to this folder's full path,
   e.g. `C:\Users\you\Desktop\GMC CRM Agent` or `/Users/you/Desktop/GMC CRM Agent`.
   Leave **today** blank (or set a fixed date like `2026-12-03` for a repeatable demo).

Docker only: the container can't see your Desktop unless you mount it. Add
`-v "/path/to/GMC CRM Agent:/gmc"` to the `docker run` command and set project_path to `/gmc`.

## 3. Create the assistant

1. **Workspace > Models > +**
2. Name: **Patrick GMC Sales Assistant**. Base model: **qwen3:8b**.
3. System prompt: paste all of `src/system_prompt.txt` (Open WebUI fills in `{{CURRENT_DATE}}`).
4. Tools: tick **GMC CRM Tools**.
5. Advanced params: set **Function Calling** to **Native**.
6. Save.

## 4. Salespeople's accounts

**Admin Panel > Users**: add an account per salesperson with the **user** role.
On the assistant's model page, set access so only your sales team can use it.

## 5. Try it

Start a chat with **Patrick GMC Sales Assistant**:
- Who are my top 5 lease-end leads?
- Tell me about C0042.
- Draft a text I could send them.

If an answer says the data file wasn't found, recheck **project_path** in the tool's Valves.

## Quick test without Open WebUI

`python src/agent.py "Who are my top 3 lease-end leads?"` runs the same tools and model in the terminal.
