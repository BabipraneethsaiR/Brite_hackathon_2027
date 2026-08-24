from datetime import datetime
from database import get_connection, log_action

def handoff_agent(state):
    """
    Step 5b: Package case for human caseworker handoff when minor is present.
    Day 2 Policy: Stop automated triage, preserve existing data, assign to human queue.
    """
    referral_id = state.get("referral_id")
    referral = state.get("referral", {})
    household = state.get("household", [])
    
    # Find minor details
    minors = [p["name"] for p in household if p.get("age", 0) < 18]
    minor_names = ", ".join(minors) if minors else "Child present"
    
    reason = f"Day 2 Policy: Household contains minor(s) [{minor_names}]. AI triage prohibited."
    assigned_queue = "HUMAN_CASEWORKER_CHILD_SAFETY_QUEUE"
    summary = f"Preserved Referral {referral_id} ({referral.get('program_type')}) and {len(household)} household members for human review."
    created_at = datetime.now().isoformat()

    handoff_data = {
        "referral_id": referral_id,
        "reason": reason,
        "assigned_queue": assigned_queue,
        "summary": summary,
        "created_at": created_at
    }

    # Save handoff record to DB
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR REPLACE INTO handoffs (referral_id, reason, assigned_queue, summary, created_at)
    VALUES (?, ?, ?, ?, ?)
    """, (referral_id, reason, assigned_queue, summary, created_at))
    conn.commit()
    conn.close()

    state["handoff"] = handoff_data
    log_action(referral_id, "handoff_agent", "create_handoff_package", handoff_data)
    return state
