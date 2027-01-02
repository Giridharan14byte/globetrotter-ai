# 🌍 Globetrotter AI

<p align="center">

**Zero-Cost Multi-Agent Travel & Logistics Planner**

A full-stack AI engineering demo featuring multi-provider LLM failover, prompt-injection guardrails, schema-validated tools, critic auditing, human-in-the-loop approval, and automated pre-trip checklists.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://globetrotter-ai-iota.vercel.app/)

[![Backend API](https://img.shields.io/badge/API-Render-46E3B7?style=for-the-badge&logo=render&logoColor=0E1726)](https://globetrotter-ai-7zmx.onrender.com/api/health/providers)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev/)

</p>

---

## 🎬 Demo Video

<p align="center">

**▶️ Watch the Globetrotter AI Project Walkthrough**

[![Watch Demo](https://img.shields.io/badge/▶_Watch_Project_Demo-Video-red?style=for-the-badge&logo=youtube&logoColor=white)](YOUR_DEMO_VIDEO_LINK)

</p>

---

## 📸 Screenshots

| Trip Planner & Route Presets | Prompt-Injection Guardrail Block |
| :---: | :---: |
| ![Planner](docs/screenshots/01-hero-planner.png) | ![Guardrail Block](docs/screenshots/02-guardrail-block.png) |

| Itinerary, Flights & Budget Gates | Critic Review & Pre-Trip Checklist |
| :---: | :---: |
| ![Itinerary](docs/screenshots/03-itinerary-approval.png) | ![Checklist](docs/screenshots/04-critic-checklist.png) |

| Agent Trace, Tool JSON & Checkpoints | Failover Harness & Telemetry |
| :---: | :---: |
| ![Trace](docs/screenshots/05-agent-trace.png) | ![Telemetry](docs/screenshots/06-harness-telemetry.png) |

---

## 🚀 Overview

**Globetrotter AI** is a multi-agent travel planning application designed to demonstrate practical AI engineering concepts through a zero-cost architecture using free-tier LLM providers.

Users can submit travel requirements and receive an AI-generated itinerary supported by deterministic flight, hotel, and budget tools. A dedicated critic agent evaluates the proposed itinerary, while a human-in-the-loop approval mechanism ensures that users retain control over the final plan.

The backend implements a custom LLM failover harness that dynamically switches between multiple providers to improve availability and resilience.

### Live Links

| Resource | Link |
|---|---|
| Frontend | [Globetrotter AI – Vercel](https://globetrotter-ai-iota.vercel.app/) |
| Backend Health | [Provider Health API](https://globetrotter-ai-7zmx.onrender.com/api/health/providers) |
| Demo Video | [Watch Walkthrough](YOUR_DEMO_VIDEO_LINK) |

> **Deployment Note:** The Render free tier may put the backend to sleep after inactivity. The first request may take approximately 30–50 seconds while the service wakes up.

---

## 🏗️ Architecture

The application follows a multi-agent orchestration workflow with centralized LLM failover, deterministic tools, critic evaluation, and human approval.

```mermaid
flowchart TD
    A["User Travel Brief"] --> B["Prompt-Injection Guardrails"]

    B -->|Blocked| X["HTTP 400 - Request Rejected"]
    B -->|Safe| C["Custom LLM Failover Harness"]

    C --> D["Planning Agent"]

    D --> E["Schema-Validated Tools"]

    E --> F["Flight Search"]
    E --> G["Hotel Search"]
    E --> H["Budget Calculator"]

    F --> I["Reflection / Critic Agent"]
    G --> I
    H --> I

    I --> J["Budget & Schedule Validation"]

    J --> K["Human-in-the-Loop Approval"]

    K -->|Approved| L["Final Travel Itinerary"]
    K -->|Rejected / Revision| D

    L --> M["Pre-Trip Checklist"]

    C -.-> N["Gemini"]
    N -.-> O["Groq"]
    O -.-> P["OpenRouter"]
```

### LLM Failover Strategy

```mermaid
flowchart LR
    A["LLM Request"] --> B["Google Gemini"]

    B -->|Failure| C["Groq"]
    C -->|Failure| D["OpenRouter"]

    B -->|Success| E["Validated Response"]
    C -->|Success| E
    D -->|Success| E

    D -->|All Providers Failed| F["Graceful Error Response"]
```

The failover harness implements:

- Dynamic model lookup for Groq.
- Exponential backoff for retryable errors such as HTTP 429 and 5xx.
- Immediate provider fallback for authentication and model errors such as HTTP 401, 403, and 404.
- Centralized provider handling to reduce dependency on a single LLM service.

---

## ✨ Key Features

### 1. Multi-Provider Free-Tier LLM Failover
- Google Gemini → Groq → OpenRouter.
- Dynamic Groq model lookup.
- Exponential backoff for transient failures.
- Automatic fallback between providers.

### 2. Prompt-Injection Guardrails
- Detects instruction-override attempts.
- Blocks out-of-scope and potentially malicious inputs.
- Validates user requests before executing LLM calls.
- Prevents unsafe requests from entering the planning workflow.

### 3. Schema-Validated Tools
- Structured flight search.
- Hotel search and selection.
- Deterministic budget calculations.
- Pydantic-based input and output validation.
- Reduces hallucinated pricing by separating calculations from LLM-generated text.

### 4. Reflection / Critic Agent

Independently evaluates the generated travel plan for:

- Budget feasibility.
- Arrival and departure timing.
- Itinerary consistency.
- Scheduling conflicts and potential risks.

### 5. Human-in-the-Loop (HITL) Approval
- Allows users to inspect the proposed itinerary.
- Requires explicit user approval before finalization.
- Supports human-controlled decision-making instead of fully autonomous execution.

### 6. Pre-Trip Packing & Document Checklist
- Packing and travel document categories.
- Custom checklist items.
- Completion progress tracking.
- Category-based filtering.
- Browser localStorage persistence without requiring a database.

### 7. Secure API Key Management
- All LLM API keys remain server-side.
- Frontend never receives provider credentials.
- Provider health endpoint exposes readiness information through boolean values rather than sensitive credentials.

---

## 💰 Cost Transparency

Globetrotter AI is designed to operate using free-tier LLM providers and free deployment tiers.

| Component | Implementation |
|---|---|
| LLM Providers | Gemini, Groq, OpenRouter free tiers |
| Flight Pricing | Deterministic reference catalog |
| Hotel Pricing | Deterministic reference catalog |
| Budget Calculation | Local deterministic calculation tools |
| Checklist Storage | Browser localStorage |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |

**Important:** Flight and hotel pricing use deterministic reference catalog tools, not paid live Global Distribution System (GDS) APIs. This keeps the demonstration cost-free while maintaining predictable tool outputs.

LLM orchestration, guardrails, failover, structured response parsing, and critic reviews use real LLM API integrations.

---

## 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, TypeScript, Vite |
| Styling | Tailwind CSS |
| Backend | Python 3, FastAPI, Uvicorn |
| Validation | Pydantic |
| HTTP Client | HTTPX |
| LLM Integration | google-genai, Gemini, Groq, OpenRouter |
| State Persistence | Browser localStorage |
| Deployment | Vercel, Render |

---

## ⚙️ Run Locally

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git
- API keys for supported LLM providers

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/globetrotter-ai.git

cd globetrotter-ai
```

### 2. Configure the Backend

Open a new terminal:

```bash
cd backend

python -m venv venv
```

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create the environment configuration:

```bash
cp .env.example .env
```

Add your API keys to the `.env` file.

Start the FastAPI server:

```bash
uvicorn main:app --reload --port 8000
```

Backend: http://localhost:8000

### 3. Configure the Frontend

Open another terminal:

```bash
cd globetrotter-ai/frontend

npm install

npm run dev
```

Frontend: http://localhost:5173

### 4. Access the Application

Open [http://localhost:5173](http://localhost:5173) in your browser.

The frontend communicates with the locally running FastAPI backend.

---

## 🔐 Environment Variables

Configure the required provider credentials in `backend/.env`.

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
OPENROUTER_API_KEY=your_openrouter_api_key
```

> Never commit `.env` files or expose API keys in frontend code or public repositories.

---

## 📡 API Health Check

The backend provides a provider health endpoint:

```http
GET /api/health/providers
```

Deployed endpoint:

https://globetrotter-ai-7zmx.onrender.com/api/health/providers

This endpoint reports provider readiness without exposing API credentials.

---

## 👨‍💻 Author

**Giridharan S.**

AI Engineer | Full-Stack AI Applications | Agentic AI | LLM Systems

- **GitHub:** [GIRIDHARAN S](https://github.com/Giridharan14byte)
- **LinkedIn:** [GIRIDHARAN S](https://www.linkedin.com/in/giridharan-s-3b20142ba)

---

<p align="center">

**Built to explore practical AI engineering, resilient LLM systems, and human-controlled multi-agent workflows.**

⭐ If you find this project interesting, consider starring the repository!

</p>
