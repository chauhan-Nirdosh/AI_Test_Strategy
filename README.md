# Test Strategy Generator — BLAST Framework

Automated test strategy creation using **JIRA**, **GROQ AI**, and a **React** UI.

---

## What Is This?

### The Application

**Test Strategy Generator** is a tool for QA engineers, test leads, and delivery teams who need to turn JIRA requirements into a structured test strategy quickly. Instead of writing test plans from scratch, you point the app at a JIRA issue (for example `VWO-048`), and it:

1. **Fetches** the issue details from JIRA (summary, status, assignee, description)
2. **Analyzes** the requirement using GROQ AI (`openai/gpt-oss-120b`)
3. **Produces** a professional test strategy document covering scope, approach, risks, and test cases
4. **Displays** the result in a React UI and lets you **download** it as a `.txt` file

This reduces manual effort, keeps strategies consistent across projects, and gives teams a repeatable starting point for test planning sessions, sprint reviews, and release readiness checks.

### The BLAST Framework

This project was built using the **BLAST** methodology — a structured approach for creating reliable, maintainable automation:

| Phase | Name | Purpose in This Project |
|-------|------|-------------------------|
| **B** | Blueprint | Defined data schemas, requirements, and project rules in `LLM.md` |
| **L** | Link | Verified JIRA and GROQ API connections before building core logic |
| **A** | Architect | Built the 3-layer system: SOPs → Flask API → Python tools |
| **S** | Stylize | Delivered the React UI for credential input, results, and download |
| **T** | Trigger | Deployment and automation (pending) |

BLAST separates **planning** (what to build), **connectivity** (prove integrations work), **architecture** (deterministic backend logic), **presentation** (user-facing UI), and **deployment** (production triggers). That separation keeps the system predictable: business logic lives in tested Python scripts, the API routes requests, and the UI stays focused on input and output.

### Who Is It For?

| Role | How They Use It |
|------|-----------------|
| **QA Engineers** | Generate a first-draft test strategy from a JIRA ticket in minutes |
| **Test Leads** | Standardize strategy format across teams and sprints |
| **Project Managers** | Review test scope and risk coverage before a release |
| **Developers / POC builders** | Learn the BLAST pattern for JIRA + AI integrations |

### What Problem Does It Solve?

Writing test strategies manually is slow, inconsistent, and easy to skip under deadline pressure. This framework:

- **Saves time** — automates the first draft from live JIRA data
- **Improves consistency** — every strategy follows the same structure
- **Surfaces risk early** — includes a risk matrix and key test cases
- **Stays local-first** — credentials go to your machine only; nothing is stored in the cloud by default
- **Uses free AI** — GROQ's free tier keeps experimentation cost at zero

---

## Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.9+ |
| Node.js | 18+ |
| npm | 9+ |

You also need:

- A **JIRA** account with API token access
- A **GROQ** API key ([console.groq.com](https://console.groq.com)) — uses the free `openai/gpt-oss-120b` model

---

## Quick Start

### 1. Clone and install dependencies

```bash
# Python backend dependencies
pip install flask flask-cors python-dotenv requests

# Frontend dependencies
cd react-app
npm install
cd ..
```

### 2. (Optional) Configure `.env` for CLI scripts

The React UI collects credentials at runtime. A `.env` file is only needed if you run the handshake scripts directly:

```env
JIRA_EMAIL=your-email@company.com
JIRA_TOKEN=your_jira_api_token
JIRA_URL=https://your-domain.atlassian.net
GROQ_KEY=your_groq_api_key
```

Copy from a template (create `.env` manually — it is gitignored and must not be committed).

### 3. Start the backend

```bash
python tools/backend_api.py
```

Runs at [http://localhost:5000](http://localhost:5000)

### 4. Start the frontend

```bash
cd react-app
npm run dev
```

Opens at [http://localhost:5173](http://localhost:5173). Vite proxies `/api` requests to the Flask backend on port 5000.

### 5. Generate a strategy

1. Open [http://localhost:5173](http://localhost:5173)
2. Enter JIRA email, API token, and base URL
3. Enter your GROQ API key
4. Optionally change the JIRA issue ID (default: `VWO-048`)
5. Click **Generate Test Strategy**
6. Review the result and download as `.txt`

---

## Project Structure

```
TestStrategy/
├── .env                    # Local secrets (gitignored — do not commit)
├── .gitignore
├── README.md
│
├── architecture/
│   └── SOP_pipeline.md     # System design & API specs
│
├── react-app/              # React + Vite frontend
│   ├── src/
│   │   ├── App.jsx
│   │   └── components/
│   │       ├── ConfigForm.jsx
│   │       └── StrategyDisplay.jsx
│   ├── vite.config.js      # Dev server + API proxy
│   └── package.json
│
├── tools/                  # Python backend
│   ├── backend_api.py      # Flask REST API
│   ├── test_strategy_generator.py
│   ├── jira_handshake.py
│   └── groq_handshake.py
│
└── .tmp/                   # Generated strategy cache (gitignored)
```

---

## Available Commands

```bash
# Verify JIRA connection (uses .env)
python tools/jira_handshake.py

# Verify GROQ connection (uses .env)
python tools/groq_handshake.py

# Run backend API server
python tools/backend_api.py

# Run frontend dev server
cd react-app && npm run dev

# Build frontend for production
cd react-app && npm run build

# Preview production build
cd react-app && npm run preview
```

**Windows (PowerShell):** use `;` instead of `&&` when chaining commands, e.g. `cd react-app; npm run dev`.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/api/verify/jira` | Verify JIRA credentials |
| `POST` | `/api/verify/groq` | Verify GROQ API key |
| `POST` | `/api/generate` | Generate test strategy |
| `GET` | `/api/download/<doc_id>` | Download strategy as text |

---

## How It Works

```
JIRA Issue ID + Credentials (React UI)
        ↓
Flask API (localhost:5000)
        ↓
Fetch issue data from JIRA REST API
        ↓
Generate test strategy via GROQ AI
        ↓
Return JSON document to React
        ↓
Display results + download as .txt
```

Generated strategies include issue overview, test scope, test approach, risk matrix, and key test cases.

---

## Tech Stack

| Layer | Stack |
|-------|-------|
| Frontend | React 18, Vite 5, Axios |
| Backend | Python, Flask, Flask-CORS |
| External APIs | JIRA REST API v3, GROQ Chat Completions |

The UI uses a viewport-locked layout (no page scroll) so the full app fits on one screen.

---

## Security Notes

- Credentials entered in the UI are sent only to your **local** Flask backend
- `.env` and `.tmp/` are excluded via `.gitignore` — never commit API keys or generated output
- Use `.env` for local CLI testing; production deployments should use environment variables or a secrets manager

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Cannot reach JIRA | Check `JIRA_URL` format (`https://your-domain.atlassian.net`) and token validity |
| GROQ API error | Regenerate key at [console.groq.com](https://console.groq.com); check rate limits on free tier |
| React won't load | Ensure backend is running on port 5000; run `npm install` in `react-app/` |
| API calls fail | Confirm Vite dev server is on 5173 and `vite.config.js` proxy points to `localhost:5000` |
| Port 5173 in use | Vite will try the next port (e.g. 5174) — check the terminal output |

---

## Documentation

| File | Description |
|------|-------------|
| `PROJECT_SUMMARY.md` | Full project walkthrough |
| `architecture/SOP_pipeline.md` | Architecture & API documentation |
| `LLM.md` | Data schemas & project rules |
| `findings_final.md` | BLAST phase summary |
| `task_plan.md` | Phase checklist |

---

## BLAST Framework Progress

| Phase | Status | Deliverable |
|-------|--------|-------------|
| 0: Init | Done | Planning & findings docs |
| 1: Blueprint | Done | `LLM.md` schemas |
| 2: Link | Done | JIRA & GROQ handshake scripts |
| 3: Architect | Done | `backend_api.py`, `test_strategy_generator.py` |
| 4: Stylize | Done | `react-app/` UI |
| 5: Trigger | Pending | Deployment |

---

**Status:** Phases 0–4 complete — ready for testing and deployment  
**Last updated:** 2026-06-07
