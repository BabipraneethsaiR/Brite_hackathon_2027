from database import log_action

def check_policy(state):
    """
    Day 2 Policy Rule:
    If any household member is under age 18, stop automated triage.
    Route to human caseworker handoff to protect minors.
    """
    referral_id = state.get("referral_id", "UNKNOWN")
    household = state.get("household", [])
    
    # Check each household member for age < 18
    for person in household:
        if person.get("age", 0) < 18:
            state["has_minor"] = True
            state["route"] = "handoff"
            
            # Log policy check result
            log_action(
                referral_id,
                "policy_engine",
                "check_policy",
                f"Minor detected ({person['name']}, age {person['age']}). Routing to handoff."
            )
            return state

    # If all household members are 18 or older
    state["has_minor"] = False
    state["route"] = "generate_triage"
    
    log_action(
        referral_id,
        "policy_engine",
        "check_policy",
        "No minors in household. Routing to automated triage."
    )
    return state
