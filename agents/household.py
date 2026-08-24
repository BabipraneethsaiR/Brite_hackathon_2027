from database import get_connection, log_action

def get_household_agent(state):
    """
    Step 3: Retrieve household composition from database.
    """
    referral_id = state.get("referral_id")
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT name, age, relationship FROM households WHERE referral_id = ?", (referral_id,))
    rows = cursor.fetchall()
    conn.close()

    household_members = [dict(row) for row in rows]
    state["household"] = household_members

    log_action(referral_id, "household_agent", "get_household", household_members)
    return state
