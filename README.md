<div align="center">

# Globetrotter AI

**Zero-Cost Multi-Agent Travel & Logistics Planner**

Full-stack AI engineering demo featuring free-tier LLM failover (`Gemini` → `Groq` → `OpenRouter`), prompt-injection guardrails, schema-validated tools, critic auditing, human-in-the-loop approval, and pre-trip checklists.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://YOUR-FRONTEND.vercel.app)
[![Backend API](https://img.shields.io/badge/API-Render-46E3B7?style=for-the-badge&logo=render&logoColor=0E1726)](https://YOUR-BACKEND.onrender.com/api/health/providers)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev/)

</div>

---

## Live Links
- **Frontend (Vercel):** https://globetrotter-ai-iota.vercel.app
- **Backend Health (Render):** https://globetrotter-ai-7zmx.onrender.com/api/health/providers
- **Demo Video:** [Watch Walkthrough](https://YOUR-VIDEO-LINK)

> *Note: Render free tier sleeps after inactivity. The first request may take ~30–50 seconds to wake up.*

---

## Architecture

```mermaid
flowchart LR
    U[User Brief] --> G[Prompt-Injection Guardrails]
    G -->|Blocked| X[HTTP 400 / Blocked]
    G -->|Safe| H[Custom Failover Harness]
    H --> P[Planning Agent]
    P --> T[Flight, Hotel & Budget Tools]
    T --> C[Reflection / Critic Agent]
    C --> HITL[Human-in-the-Loop Approval]
    HITL --> F[Approved Itinerary + Checklist]
    H -.-> F1[Gemini -> Groq -> OpenRouter]
Cost Transparency: Flight and hotel pricing use deterministic reference catalog tools (not paid live GDS APIs) to stay strictly $0. Guardrails, orchestration, failover retries, JSON parsing, and critic reviews run against real LLM APIs.
Key Features
Multi-Provider Free-Tier LLM Failover — Gemini → Groq (dynamic model lookup) → OpenRouter, with exponential backoff on retryable errors (429/5xx) and instant fallback on auth/model errors (401/403/404).
Prompt-Injection Guardrails — Blocks instruction-override attempts and out-of-bounds inputs before any LLM call runs.
Schema-Validated Tools — Deterministic flight, hotel, and budget calculation tools prevent hallucinated pricing.
Reflection / Critic Agent — Audits budget feasibility, arrival timing, and schedule risks before sign-off.
Human-in-the-Loop (HITL) Approval — Users inspect and approve the plan instead of auto-finalizing.
Pre-Trip Packing & Document Checklist — Category filters, custom items, progress bar, and localStorage persistence (no database required).
Safe API Key Handling — All keys stay server-side; /api/health/providers returns readiness booleans only.
Screenshots
Planner & Guardrail Check	Itinerary, Flights & Budget
![Image](docs/screenshots/01-planner.png)	![Image](docs/screenshots/02-itinerary.png)
Approval & Pre-Trip Checklist	Trace & Telemetry
![Image](docs/screenshots/03-checklist.png)	![Image](docs/screenshots/04-trace.png)
Tech Stack
Frontend: React 19, TypeScript, Vite, Tailwind CSS (localStorage persistence)
Backend: Python 3, FastAPI, Uvicorn, Pydantic, HTTPX, google-genai
LLMs: Google Gemini, Groq, OpenRouter (free tiers)
Deployment: Vercel (Frontend) + Render (Backend)
Run Locally
Bash
git clone https://github.com/YOUR_USERNAME/globetrotter-ai.git
Terminal 1 — Backend:
Bash
cd globetrotter-ai/backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # Add your API keys
uvicorn main:app --reload --port 8000
Terminal 2 — Frontend:
Bash
cd globetrotter-ai/frontend
npm install
npm run dev
Open http://localhost:5173 (Backend runs on http://localhost:8000).
Author
Giridharan — GitHub · LinkedIn
