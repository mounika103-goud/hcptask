# AI‑First CRM HCP "Log Interaction Screen"

A **split‑screen AI‑first CRM** module for Healthcare Professionals (HCPs) built with:

- **Frontend:** React (Vite) + Redux Toolkit, styled with a clean **blue & white** theme.
- **Backend:** FastAPI (Python) with **LangGraph** orchestration.
- **LLM:** Groq API – `gemma2-9b-it` (primary) and optional `llama‑3.3‑70b‑versatile` for context.
- **Database:** SQLite for local development (easy switch to PostgreSQL).

---

## Project Structure
```
hcptask/
├─ backend/                # FastAPI server & LangGraph workflow
│   ├─ app/
│   │   ├─ config.py
│   │   ├─ db/               # SQLAlchemy models & session
│   │   ├─ schemas/          # Pydantic validation
│   │   ├─ tools/            # 5 LangGraph tools
│   │   ├─ graph/            # LangGraph state & workflow
│   │   └─ main.py           # API entry point
│   └─ requirements.txt
│
├─ frontend/               # Vite + React UI
│   ├─ src/
│   │   ├─ App.jsx
│   │   ├─ index.css        # Blue‑white theme variables
│   │   ├─ main.jsx
│   │   └─ store/            # Redux Toolkit slice & store
│   ├─ index.html
│   └─ package.json
│
├─ README.md                # <-- **You are reading it!**
└─ .env (optional)          # Groq API key, DB URL
```

---

## Prerequisites
- **Python 3.10+** (Windows)
- **Node.js 18+** (npm)
- GROQ_API_KEY=your_groq_api_key` – you can also place it in a `.env` file).

---

## Setup & Run
### Backend
```powershell
cd backend
python -m venv venv               # create virtual env (once)
.\venv\Scripts\Activate.ps1       # activate (PowerShell)
pip install -r requirements.txt    # install dependencies
# Initialise DB (creates sqlite file)
python -c "from app.db import database, models; database.Base.metadata.create_all(bind=database.engine)"
uvicorn app.main:app --reload --port 8000   # start server
```
The API will be reachable at **http://localhost:8000**. Swagger UI: `http://localhost:8000/docs`.

### Frontend
```powershell
cd ../frontend
npm install                      # install node modules (once)
npm run dev                      # start Vite dev server
```
Open **http://localhost:5173** in a browser. The UI will automatically connect to the backend.

---

## How It Works
1. **User types a natural‑language request** in the chat panel on the right.
2. The request is POSTed to `/api/chat`.
3. FastAPI invokes the **LangGraph agent** which:
   - Sends the prompt to Groq (`gemma2-9b-it`).
   - The LLM decides which of the five tools to call.
   - The selected tool extracts or updates information, generates summaries, compliance alerts, or follow‑up actions.
4. The tool’s JSON output is merged into the **Redux store** and the left‑hand CRM form updates instantly (read‑only, AI‑controlled).
5. Interactions can be persisted with “Save Interaction” – stored in SQLite and shown in the history drawer.

---

## Demo Prompts (one‑click pills)
| # | Prompt |
|---|--------|
| 1 | `Today I met Dr Smith and discussed Product X. Sentiment was positive and brochures were shared.` |
| 2 | `Actually the doctor was Dr John and sentiment negative.` |
| 3 | `Summarize this interaction.` |
| 4 | `What follow‑up action do you recommend?` |
| 5 | `Check this interaction for compliance issues.` |

Click any pill in the UI to see the whole workflow in action.

---

## Theme Customisation (Blue & White)
The CSS variables in `frontend/src/index.css` define the colour palette. The primary blue (`--primary-color`) and white (`--bg-app`) are used throughout the app. If you wish to tweak shades, edit the values in the `:root` block:
```css
:root {
  --primary-color: #0b53c1;   /* Blue */
  --bg-app: #ffffff;          /* White background */
  /* other vars … */
}
```
All components reference these variables, ensuring a consistent blue‑white look.

---

## Running Tests / Lint (optional)
```bash
# Backend lint & type‑check
pip install flake8 mypy
flake8 app
mypy app

# Frontend lint (ESLint) – already installed with Vite template
npm run lint
```

---

## License
MIT © 2026 AI‑First CRM
