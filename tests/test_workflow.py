import pytest
from fastapi.testclient import TestClient
from database import seed_database, get_connection
from workflow import graph
from app import app

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_test_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS referrals")
    cursor.execute("DROP TABLE IF EXISTS households")
    cursor.execute("DROP TABLE IF EXISTS triage_results")
    cursor.execute("DROP TABLE IF EXISTS handoffs")
    cursor.execute("DROP TABLE IF EXISTS audit_logs")
    conn.commit()
    conn.close()
    
    seed_database()
    yield

def test_referral_with_minor_routes_to_handoff():
    state = graph.invoke({"referral_id": "REF001", "auto_approve": True})
    assert state.get("has_minor") is True
    assert state.get("route") == "handoff"
    assert "handoff" in state
    assert "triage" not in state

def test_referral_without_minor_routes_to_triage():
    state = graph.invoke({"referral_id": "REF002", "auto_approve": True})
    assert state.get("has_minor") is False
    assert state.get("route") == "generate_triage"
    assert "triage" in state
    assert state.get("approval_status") == "APPROVED"
    assert state.get("execution_status") == "SUCCESS"

def test_audit_logging_recorded():
    graph.invoke({"referral_id": "REF001", "auto_approve": True})
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM audit_logs WHERE referral_id = 'REF001'")
    count = cursor.fetchone()[0]
    conn.close()
    assert count >= 5

def test_fastapi_endpoints():
    # Test POST /process-referral
    resp = client.post("/process-referral", json={"referral_id": "REF001", "auto_approve": True})
    assert resp.status_code == 200
    data = resp.json()
    assert data["route"] == "handoff"

    # Test GET /case/REF001
    resp_case = client.get("/case/REF001")
    assert resp_case.status_code == 200
    case_data = resp_case.json()
    assert case_data["referral"]["referral_id"] == "REF001"
    assert case_data["handoff"] is not None

    # Test GET /audit/REF001
    resp_audit = client.get("/audit/REF001")
    assert resp_audit.status_code == 200
    audit_data = resp_audit.json()
    assert len(audit_data["logs"]) >= 5
