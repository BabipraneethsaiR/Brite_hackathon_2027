from database import log_action

def get_history_agent(state):
    """
    Step 2: Retrieve history records for the resident.
    """
    referral_id = state.get("referral_id")
    referral = state.get("referral", {})
    resident_name = referral.get("resident_name", "Unknown")

    # Simulated resident history lookup
    history = {
        "resident_name": resident_name,
        "previous_assistance": ["Food Vouchers (2024)", "Emergency Shelter (2025)"],
        "compliance_status": "Good Standing",
        "last_contact_date": "2025-11-15"
    }

    state["history"] = history
    log_action(referral_id, "history_agent", "get_history", history)
    return state
