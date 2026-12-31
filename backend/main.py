import hashlib
import json
import uuid
from typing import Any, Dict, List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from guardrails import check_guardrails
from harness import available_providers, run_failover_json
from tools import compute_budget, search_flights, search_hotels

load_dotenv(override=True)

app = FastAPI(title="Globetrotter AI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

RUNS: Dict[str, Dict[str, Any]] = {}


class TripRequest(BaseModel):
    origin: str = "Chennai"
    destination: str = "Tokyo"
    days: int = Field(5, ge=1, le=21)
    travelers: int = Field(2, ge=1, le=16)
    budget: float = Field(2800, gt=0)
    currency: str = "USD"
    notes: str = ""
    provider_order: List[str] = ["gemini", "groq", "openrouter"]
    max_retries: int = Field(2, ge=0, le=3)
    token_budget: int = Field(16000, ge=2000, le=40000)


class ApprovalBody(BaseModel):
    feedback: str = ""


def make_checkpoint(seq: int, stage: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    digest = hashlib.sha256(
        json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
    ).hexdigest()[:12]
    return {
        "id": f"ckpt_{seq:02d}_{stage}",
        "stage": stage,
        "hash": digest,
        "snapshot": payload,
    }


@app.get("/api/health/providers")
def health() -> Dict[str, Any]:
    return {"providers": available_providers()}


@app.get("/api/runs")
def list_runs() -> Dict[str, Any]:
    return {"runs": list(RUNS.values())}


@app.post("/api/plan")
async def plan_trip(req: TripRequest) -> Dict[str, Any]:
    run_id = f"run_{uuid.uuid4().hex[:8]}"
    guard = check_guardrails(req.notes, req.budget, req.days, req.travelers, strict=True)
    checkpoints = [
        make_checkpoint(
            1,
            "intake",
            {
                "origin": req.origin,
                "destination": req.destination,
                "days": req.days,
                "guardrail_risk": guard["risk_level"],
                "blocked": guard["blocked"],
            },
        )
    ]

    if guard["blocked"]:
        blocked_result = {
            "run_id": run_id,
            "status": "blocked",
            "guardrail": guard,
            "checkpoints": checkpoints,
        }
        RUNS[run_id] = blocked_result
        return blocked_result

    try:
        # 1. Planning Agent
        plan = await run_failover_json(
            system_prompt=(
                "You are a travel Planning Agent. Return JSON with keys: "
                "trip_summary (string), highlights (string array), "
                "itinerary (array of {day, theme, neighborhood, activities: [{time, title, estimated_cost}]})."
            ),
            user_prompt=(
                f"Plan a {req.days}-day trip from {req.origin} to {req.destination} "
                f"for {req.travelers} traveler(s). Budget cap: {req.budget} {req.currency}. "
                f"Sanitized preferences: {guard['sanitized_notes'] or 'None'}."
            ),
            provider_order=req.provider_order,
            max_retries=req.max_retries,
            tokens_used=0,
            token_budget=req.token_budget,
        )
        checkpoints.append(
            make_checkpoint(
                2,
                "planning",
                {"provider": plan["provider"], "model": plan["model"], "days": req.days},
            )
        )

        # 2. Schema-validated Flight, Hotel & Budget Tools
        flights = search_flights(req.origin, req.destination, req.travelers, req.currency)
        hotels = search_hotels(req.destination, req.days, req.travelers, req.currency)
        selected_flight = flights[1]
        selected_hotel = hotels[1]
        budget = compute_budget(
            req.budget,
            selected_flight["total_price"],
            selected_hotel["total_price"],
            req.days,
            req.travelers,
            req.currency,
        )
        checkpoints.append(
            make_checkpoint(
                3,
                "logistics_budget",
                {
                    "flight": selected_flight["id"],
                    "hotel": selected_hotel["id"],
                    "projected_total": budget["projected_total"],
                    "over_budget": budget["over_budget"],
                },
            )
        )

        # 3. Reflection / Critic Agent
        critic = await run_failover_json(
            system_prompt=(
                "You are a strict Reflection/Critic Agent auditing a travel plan. "
                "Return JSON with keys: verdict ('approve_ready' or 'revise_recommended'), "
                "summary (string), alerts (string array), optimizations (string array)."
            ),
            user_prompt=(
                f"Audit budget={json.dumps(budget)}, "
                f"flight={json.dumps(selected_flight)}, "
                f"hotel={json.dumps(selected_hotel)}."
            ),
            provider_order=req.provider_order,
            max_retries=req.max_retries,
            tokens_used=plan["tokens"],
            token_budget=req.token_budget,
        )
        checkpoints.append(
            make_checkpoint(
                4,
                "critic",
                {"provider": critic["provider"], "verdict": critic["data"].get("verdict")},
            )
        )

        result = {
            "run_id": run_id,
            "status": "awaiting_approval",
            "guardrail": guard,
            "plan": plan["data"],
            "flights": flights,
            "hotels": hotels,
            "selected_flight_id": selected_flight["id"],
            "selected_hotel_id": selected_hotel["id"],
            "budget": budget,
            "critic": critic["data"],
            "checkpoints": checkpoints,
            "telemetry": {
                "tokens_used": plan["tokens"] + critic["tokens"],
                "token_budget": req.token_budget,
                "providers": [plan["provider"], critic["provider"]],
                "retries": plan["retries"] + critic["retries"],
                "failovers": list(set(plan["failovers"] + critic["failovers"])),
                "total_latency_ms": plan["latency_ms"] + critic["latency_ms"],
            },
        }
        RUNS[run_id] = result
        return result

    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/api/runs/{run_id}/approve")
def approve_run(run_id: str, body: ApprovalBody) -> Dict[str, Any]:
    run = RUNS.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found.")
    run["status"] = "approved"
    run["approval_feedback"] = body.feedback
    run["checkpoints"].append(
        make_checkpoint(len(run["checkpoints"]) + 1, "hitl_approved", {"feedback": body.feedback})
    )
    return run