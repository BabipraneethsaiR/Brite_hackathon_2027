from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager

from database import seed_database, get_connection
from models import ReferralRequest
from workflow import graph

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB and seed sample data on startup
    seed_database()
    yield

app = FastAPI(
    title="CaseFlow AI",
    description="Policy-Aware Agentic Caseworker Assistant",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
def read_root():
    """Root status endpoint."""
    return {"message": "CaseFlow AI Server Running", "status": "OK"}

@app.post("/process-referral")
def process_referral(req: ReferralRequest):
    """
    Process a referral through the policy-aware LangGraph workflow.
    """
    initial_state = {
        "referral_id": req.referral_id,
        "auto_approve": req.auto_approve
    }
    
    result_state = graph.invoke(initial_state)
    return result_state

@app.get("/case/{referral_id}")
def get_case(referral_id: str):
    """
    Retrieve full details, household, triage result, or handoff package for a case.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM referrals WHERE referral_id = ?", (referral_id,))
    ref_row = cursor.fetchone()
    if not ref_row:
        conn.close()
        raise HTTPException(status_code=404, detail="Referral not found")

    referral = dict(ref_row)

    cursor.execute("SELECT name, age, relationship FROM households WHERE referral_id = ?", (referral_id,))
    household = [dict(r) for r in cursor.fetchall()]

    cursor.execute("SELECT * FROM triage_results WHERE referral_id = ?", (referral_id,))
    triage_row = cursor.fetchone()
    triage = dict(triage_row) if triage_row else None

    cursor.execute("SELECT * FROM handoffs WHERE referral_id = ?", (referral_id,))
    handoff_row = cursor.fetchone()
    handoff = dict(handoff_row) if handoff_row else None

    conn.close()

    return {
        "referral": referral,
        "household": household,
        "triage": triage,
        "handoff": handoff
    }

@app.get("/audit/{referral_id}")
def get_audit_trail(referral_id: str):
    """
    Retrieve audit trail for a specific referral.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM audit_logs WHERE referral_id = ? ORDER BY id ASC", (referral_id,))
    rows = cursor.fetchall()
    conn.close()

    logs = [dict(r) for r in rows]
    return {"referral_id": referral_id, "logs": logs}
