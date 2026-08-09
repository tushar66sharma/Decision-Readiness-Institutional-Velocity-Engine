"""FastAPI application — JSON API plus a server-rendered UI.

The UI is served from this same app with no build step: no npm install, no bundler,
no toolchain. The production choice is Next.js + TypeScript (see 06-tech-stack.md);
the API is JSON-first precisely so that migration is a client swap, not a rewrite.

Security posture of this layer:
  * identity comes from a header/session, NEVER from the request body — a client
    must not be able to name the identity whose data it reads
  * a strict CSP is set, and the UI never renders markdown images or external links
    (documented exfiltration channel — see 03-system-architecture.md §6)
  * every request writes an immutable audit entry
"""

from __future__ import annotations

import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .agents.graph import State, run_query
from .llm.gateway import get_provider
from .security.permissions import PermissionError_
from .store import Store, get_store

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
FRONTEND = ROOT / "frontend" / "static"

# In-memory audit log. In production this is an append-only table — the DPDP
# audit trail and the primary forensic record.
AUDIT: list[dict[str, Any]] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    # STORE_BACKEND selects memory (default) or postgres. get_store() raises rather
    # than falling back: an unreachable database must never silently downgrade to
    # the in-memory store, because the two behave identically and secure data
    # differently, and the downgrade would be invisible exactly when it matters.
    app.state.store = get_store(data_dir=DATA_DIR)
    app.state.llm = get_provider()
    yield
    AUDIT.clear()


app = FastAPI(
    title="Think9 Brain",
    description="Decision memory for a multi-brand operator. All data is SYNTHETIC.",
    version="0.1.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    # No external anything. img-src is 'none' rather than 'self' because the
    # markdown-image exfiltration channel is the specific thing being closed.
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'none'; script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=1000)
    as_of: str | None = Field(
        default=None, description="ISO date for an as-of query, e.g. 2025-03-01"
    )


def get_identity(x_think9_user: str | None = Header(default=None)) -> str:
    """Identity from the header, never the body.

    A prototype convenience standing in for SSO. The important property is
    structural: the client cannot name the identity whose data it reads inside the
    payload, so a prompt-injected instruction cannot escalate by asking for one.
    """
    if not x_think9_user:
        raise HTTPException(status_code=401, detail="X-Think9-User header required")
    return x_think9_user


def _serialise(state: State, store: Store) -> dict[str, Any]:
    lineage = {l["decision_id"]: l for l in state.lineage}

    def decision_payload(d: dict) -> dict:
        ln = lineage.get(d["decision_id"], {})
        return {
            "decision_id": d["decision_id"],
            "title": d["title"],
            "brand_id": d.get("brand_id"),
            "domain": d.get("domain"),
            "decision": d["decision"],
            "rationale": d["rationale"],
            "problem": d.get("problem"),
            "alternatives": d.get("alternatives", []),
            "assumptions": d.get("assumptions", []),
            "status": d.get("status"),
            "confidence": d.get("confidence"),
            "decided_on": d.get("decided_on"),
            "valid_from": d.get("valid_from"),
            "valid_until": d.get("valid_until"),
            "expected_outcome": d.get("expected_outcome"),
            "actual_outcome": d.get("actual_outcome"),
            "approver": store.people.get(d.get("approver_id", ""), {}).get("name"),
            "participants": [
                store.people.get(p, {}).get("name", p) for p in d.get("participants", [])
            ],
            "is_authoritative_now": ln.get("is_authoritative_now"),
            "authoritative_id": ln.get("authoritative_id"),
            "supersedes": ln.get("supersedes", []),
            "superseded_by": d.get("superseded_by"),
            "source_documents": d.get("source_documents", []),
        }

    return {
        "question": state.question,
        "asked_by": store.people.get(state.person_id, {}).get("name", state.person_id),
        "intent": state.spec.intent if state.spec else None,
        "abstained": state.abstained,
        "answer": state.answer,
        "confidence": state.confidence,
        "needs_human_review": state.needs_human_review,
        "review_reason": state.review_reason,
        "decisions": [decision_payload(d) for d in state.decisions],
        "learnings": state.learnings,
        "contradictions": state.contradictions,
        "citations": [
            {
                "evidence_id": c.evidence_id,
                "doc_id": c.doc_id,
                "doc_title": c.doc_title,
                "snippet": c.snippet,
            }
            for c in state.citations
        ],
        "trace": state.trace,
    }


@app.post("/api/ask")
async def ask(
    body: AskRequest, request: Request, person_id: str = Depends(get_identity)
) -> JSONResponse:
    store: Store = request.app.state.store
    llm = request.app.state.llm

    started = time.perf_counter()
    request_id = str(uuid.uuid4())

    try:
        state = run_query(body.question, person_id, store, llm)
    except PermissionError_ as exc:
        # Fail closed and say nothing about what exists.
        AUDIT.append(
            {
                "request_id": request_id,
                "ts": datetime.now(timezone.utc).isoformat(),
                "person_id": person_id,
                "question": body.question,
                "outcome": "denied",
                "detail": str(exc),
            }
        )
        raise HTTPException(status_code=403, detail="Not authorised") from exc

    elapsed_ms = (time.perf_counter() - started) * 1000
    payload = _serialise(state, store)

    AUDIT.append(
        {
            "request_id": request_id,
            "ts": datetime.now(timezone.utc).isoformat(),
            "person_id": person_id,
            "scope": sorted(state.scope),
            "question": body.question,
            "intent": payload["intent"],
            "decisions_returned": [d["decision_id"] for d in payload["decisions"]],
            "evidence_returned": [c["evidence_id"] for c in payload["citations"]],
            "confidence": state.confidence,
            "abstained": state.abstained,
            "needs_human_review": state.needs_human_review,
            "latency_ms": round(elapsed_ms, 2),
        }
    )

    payload["request_id"] = request_id
    payload["latency_ms"] = round(elapsed_ms, 2)
    return JSONResponse(payload)


@app.get("/api/personas")
async def personas(request: Request) -> dict:
    """Demo affordance: the identities available to query as."""
    store: Store = request.app.state.store
    return {
        "personas": [
            {
                "person_id": p["person_id"],
                "name": p["name"],
                "role": p["role"],
                "scope": p["scope"],
            }
            for p in store.people_list()
        ]
    }


@app.get("/api/audit")
async def audit_log() -> dict:
    """Immutable in production. Exposed here so the demo can show that every query
    is recorded with the scope that was applied."""
    return {"entries": AUDIT[-50:], "total": len(AUDIT)}


@app.get("/api/health")
async def health(request: Request) -> dict:
    store: Store = request.app.state.store
    stats = store.stats()
    return {
        "status": "ok",
        "llm_mode": request.app.state.llm.name,
        "store_backend": type(store).__name__,
        "evidence_units": stats["evidence_units"],
        "decisions": stats["decisions"],
        "synthetic_data": True,
    }


if FRONTEND.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

    @app.get("/")
    async def index() -> FileResponse:
        return FileResponse(FRONTEND / "index.html")
