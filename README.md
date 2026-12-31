# Globetrotter AI — Zero-Cost Multi-Agent Travel & Logistics Planner

Globetrotter AI is a full-stack multi-agent travel planning application engineered for free-tier reliability. Instead of relying on a single LLM call, it coordinates specialized agents through a custom harness featuring multi-provider failover (Gemini, Groq, OpenRouter), prompt-injection guardrails, schema-validated logistics tools, SHA-256 state checkpoints, human-in-the-loop approval gates, and evaluation telemetry.

## Live Demo

- **Frontend (Vercel):** `https://YOUR-VERCEL-URL.vercel.app`
- **Backend API (Render):** `https://YOUR-RENDER-URL.onrender.com/docs`
- **Demo Video:** `https://YOUR-DEMO-VIDEO-LINK`

## Architecture Overview

```text
User Brief (React + Vite)
   │
   ▼
[01. Prompt-Injection & Bounds Guardrail] ──► Blocks override / exfiltration attempts
   │
   ▼
[02. Planning Agent] ──► Day-by-day itinerary draft
   │
   ▼
[03. Schema-Validated Tools]
   ├── search_flights()
   ├── search_hotels()
   └── compute_budget()
   │
   ▼
[04. Reflection / Critic Agent] ──► Budget audit, risk alerts & optimizations
   │
   ▼
[05. Human-in-the-Loop Approval Gate] ──► Final sign-off + SHA-256 checkpoint ledger
   │
   ▼
[Pre-Trip Packing & Document Checklist] ──► Saved locally per run
