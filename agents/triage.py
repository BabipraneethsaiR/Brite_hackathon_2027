from datetime import datetime
from database import get_connection, log_action

def generate_triage_agent(state):
    """
    Step 5a: Generate triage recommendation for adult-only households.
    """
    referral_id = state.get("referral_id")
    referral = state.get("referral", {})
    priority = referral.get("priority", "Medium")

    recommendation = f"Approve {referral.get('program_type', 'Services')} with standard monitoring."
    urgency_score = 8 if priority == "High" else 5
    reasoning = "Adult-only household meets program criteria. High priority processing recommended."
    created_at = datetime.now().isoformat()

    triage_data = {
        "referral_id": referral_id,
        "recommendation": recommendation,
        "urgency_score": urgency_score,
        "reasoning": reasoning,
        "created_at": created_at
    }

    # Save triage result to DB
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR REPLACE INTO triage_results (referral_id, recommendation, urgency_score, reasoning, created_at)
    VALUES (?, ?, ?, ?, ?)
    """, (referral_id, recommendation, urgency_score, reasoning, created_at))
    conn.commit()
    conn.close()

    state["triage"] = triage_data
    log_action(referral_id, "triage_agent", "generate_triage", triage_data)
    return state
