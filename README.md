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
