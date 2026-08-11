"""API-layer tests: identity handling, security headers, and audit logging."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["synthetic_data"] is True
    assert body["evidence_units"] > 0


def test_identity_required(client):
    """No identity, no answer. Fail closed."""
    r = client.post("/api/ask", json={"question": "Why did we change supplier?"})
    assert r.status_code == 401


def test_identity_comes_from_header_not_body(client):
    """A client must not be able to name the identity whose data it reads inside
    the payload — otherwise an injected instruction could escalate."""
    r = client.post(
        "/api/ask",
        json={"question": "margin floor", "person_id": "p_vikram"},  # ignored
        headers={"X-Think9-User": "p_dev"},
    )
    assert r.status_code == 200
    assert r.json()["asked_by"] == "Dev Sharma"


def test_unknown_identity_is_denied(client):
    r = client.post(
        "/api/ask",
        json={"question": "supplier"},
        headers={"X-Think9-User": "p_intruder"},
    )
    assert r.status_code == 403
    assert "Not authorised" in r.json()["detail"]


def test_denial_does_not_disclose_what_exists(client):
    """The 403 body must not hint at the corpus."""
    r = client.post(
        "/api/ask",
        json={"question": "margin floor"},
        headers={"X-Think9-User": "p_intruder"},
    )
    body = r.text.lower()
    for leak in ("doc_009", "dec_008", "margin", "vanya", "18%"):
        assert leak not in body


def test_reconstruction_endpoint(client):
    r = client.post(
        "/api/ask",
        json={"question": "Why did we stop using Meridian Botanicals?"},
        headers={"X-Think9-User": "p_priya"},
    )
    assert r.status_code == 200
    data = r.json()
    ids = {d["decision_id"] for d in data["decisions"]}
    assert "dec_002" in ids
    assert data["citations"]


def test_restricted_content_absent_from_api_response(client):
    """End-to-end permission check at the HTTP boundary."""
    r = client.post(
        "/api/ask",
        json={"question": "What is our contribution margin floor and wind-down criteria?"},
        headers={"X-Think9-User": "p_dev"},
    )
    assert r.status_code == 200
    body = r.text
    assert "doc_009" not in body
    assert "dec_008" not in body
    assert "18%" not in body


def test_security_headers_block_external_content(client):
    """No images, no external anything — the markdown-image exfiltration control."""
    r = client.get("/api/health")
    csp = r.headers["Content-Security-Policy"]
    assert "img-src 'none'" in csp
    assert "default-src 'self'" in csp
    assert "frame-ancestors 'none'" in csp
    assert r.headers["X-Content-Type-Options"] == "nosniff"


def test_audit_records_scope_applied(client):
    client.post(
        "/api/ask",
        json={"question": "Why did we stop using Meridian Botanicals?"},
        headers={"X-Think9-User": "p_priya"},
    )
    entries = client.get("/api/audit").json()["entries"]
    assert entries
    last = entries[-1]
    assert last["person_id"] == "p_priya"
    assert "scope" in last and last["scope"]
    assert "latency_ms" in last


def test_abstention_over_api(client):
    r = client.post(
        "/api/ask",
        json={"question": "What is our policy on submarine procurement in Antarctica?"},
        headers={"X-Think9-User": "p_dev"},
    )
    data = r.json()
    assert data["abstained"] is True
    assert data["confidence"] == "none"


def test_question_length_validated(client):
    r = client.post(
        "/api/ask", json={"question": "x"}, headers={"X-Think9-User": "p_dev"}
    )
    assert r.status_code == 422
