# 🧠 AI-First CRM HCP Module

## Log Interaction Screen

An enterprise-grade AI-powered Healthcare CRM interaction logging system built using:

- React + Vite
- Redux Toolkit
- FastAPI
- LangGraph
- Groq LLMs
- PostgreSQL

---

# 🚀 Project Overview

This project is an AI-first pharmaceutical CRM module designed for Healthcare Professional (HCP) interaction logging.

Instead of manually filling forms, users interact with an AI assistant conversationally.

The AI agent:

- Understands natural language
- Uses LangGraph orchestration
- Dynamically selects tools
- Extracts structured CRM entities using LLM reasoning
- Updates the CRM form automatically
- Syncs frontend and backend state

---

# 🏗️ Tech Stack

## Frontend
- React (Vite)
- Redux Toolkit
- Tailwind CSS
- Framer Motion
- Axios
- Google Inter Font

## Backend
- Python
- FastAPI
- SQLAlchemy

## AI Framework
- LangGraph
- LangChain

## LLM
- Groq API
- gemma2-9b-it
- llama-3.3-70b-versatile (optional)

## Database
- PostgreSQL

---

# ✨ Features

## AI-Controlled CRM Form
- Form is read-only
- Users cannot manually type into fields
- AI assistant auto-fills the form
- Redux state updates dynamically

## Conversational AI Assistant
- Natural language interaction
- Tool execution using LangGraph
- AI reasoning-based extraction
- Smart field editing
- Summaries
- Compliance checking
- Follow-up recommendations

---

# 🧠 LangGraph Workflow

```text
START
   ↓
AI Agent Node
   ↓
LLM Tool Selection
   ↓
Tool Execution
   ↓
Structured JSON Response
   ↓
Redux State Update
   ↓
CRM Form Auto Population
   ↓
END
```

---

# 🛠️ AI Tools

## 1. log_interaction_tool
Creates CRM interaction entries.

Extracts:
- HCP Name
- Date
- Sentiment
- Product Discussed
- Follow-up Actions
- Brochures Shared
- Notes

---

## 2. edit_interaction_tool
Updates only requested fields while preserving all other data.

---

## 3. summarize_interaction_tool
Generates concise CRM summaries.

---

## 4. followup_recommendation_tool
Suggests intelligent next actions.

---

## 5. compliance_checker_tool
Detects risky or unsupported medical claims.

---

# 🖥️ UI Layout

```text
------------------------------------------------------
| Interaction Form | AI Assistant Chat               |
|                  |                                 |
|                  |                                 |
------------------------------------------------------
```

---

# 📂 Project Structure

```text
ai-crm-hcp-module/
│
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   ├── services/
│   │   ├── tools/
│   │   ├── graph/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── features/
│   │   ├── pages/
│   │   ├── services/
│   │   └── App.jsx
│   │
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

---

# 🔐 Environment Variables

Create a `.env` file inside `/backend`.

```env
GROQ_API_KEY=your_groq_api_key

DATABASE_URL=postgresql://postgres:password@localhost:5432/ai_crm

MODEL_NAME=gemma2-9b-it

CONTEXT_MODEL=llama-3.3-70b-versatile
```

---

# ⚙️ Backend Setup

## 1. Navigate to backend

```bash
cd backend
```

## 2. Create virtual environment

```bash
python -m venv venv
```

## 3. Activate virtual environment

### Windows

```bash
venv\Scripts\activate
```

### Mac/Linux

```bash
source venv/bin/activate
```

## 4. Install dependencies

```bash
pip install -r requirements.txt
```

## 5. Run FastAPI server

```bash
uvicorn app.main:app --reload
```

Backend runs at:

```text
http://localhost:8000
```

---

# 💻 Frontend Setup

## 1. Navigate to frontend

```bash
cd frontend
```

## 2. Install dependencies

```bash
npm install
```

## 3. Run React app

```bash
npm run dev
```

Frontend runs at:

```text
http://localhost:5173
```

---

# 📦 Backend Dependencies

Example `requirements.txt`

```txt
fastapi
uvicorn
sqlalchemy
psycopg2-binary
python-dotenv
langchain
langgraph
langchain-groq
pydantic
```

---

# 📦 Frontend Dependencies

```bash
npm install react-router-dom
npm install @reduxjs/toolkit react-redux
npm install axios
npm install framer-motion
npm install tailwindcss
```

---

# 📡 API Endpoint

## POST `/api/interactions/chat`

### Request

```json
{
  "message": "Today I met Dr Smith and discussed Product X."
}
```

### Response

```json
{
  "tool_used": "log_interaction_tool",
  "updated_fields": {
    "hcp_name": "Dr Smith",
    "sentiment": "positive"
  }
}
```

---

# 🧪 Demo Prompts

## 1. Log interaction

```text
Today I met Dr Smith and discussed Product X.
Sentiment was positive and brochures were shared.
```

---

## 2. Edit interaction

```text
Actually the doctor was Dr John and sentiment negative.
```

---

## 3. Generate summary

```text
Summarize this interaction.
```

---

## 4. Follow-up recommendation

```text
What follow-up action do you recommend?
```

---

## 5. Compliance check

```text
Check this interaction for compliance issues.
```

---

# 🎨 UI Design

Inspired by:
- Salesforce Health Cloud
- Veeva CRM
- Enterprise healthcare dashboards

Features:
- Glassmorphism cards
- Smooth animations
- Professional healthcare theme
- Responsive layout
- Typing indicators
- Tool execution indicators

---

# 🧠 AI Architecture Notes

This project strictly uses:

✅ LangGraph orchestration  
✅ Groq LLM integration  
✅ Redux state management  
✅ FastAPI backend  
✅ AI-controlled form updates  
✅ LLM reasoning for extraction  

This project intentionally avoids:

❌ Hardcoded parsing  
❌ Regex-only extraction  
❌ Manual tool routing  
❌ Static field mapping  

---

# 🏁 Final Notes

This project demonstrates:

- AI Agent Engineering
- LangGraph workflows
- Enterprise React architecture
- FastAPI backend development
- Groq LLM integration
- Redux synchronization
- Healthcare CRM UX patterns

Built as a production-quality AI-first pharmaceutical CRM system.