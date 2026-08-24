from database import get_connection, log_action

def read_referral_agent(state):
    """
    Step 1: Read referral information from the database.
    """
    referral_id = state.get("referral_id")
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM referrals WHERE referral_id = ?", (referral_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        referral_data = dict(row)
        state["referral"] = referral_data
        log_action(referral_id, "referral_agent", "read_referral", referral_data)
    else:
        state["error"] = f"Referral {referral_id} not found"
        log_action(referral_id, "referral_agent", "read_referral_failed", state["error"])

    return state
