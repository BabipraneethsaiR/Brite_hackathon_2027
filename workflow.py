from typing import TypedDict, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END

from database import log_action
from policy import check_policy
from agents.referral import read_referral_agent
from agents.history import get_history_agent
from agents.household import get_household_agent
from agents.triage import generate_triage_agent
from agents.handoff import handoff_agent

# Simple TypedDict for state tracking
class CaseState(TypedDict, total=False):
    referral_id: str
    auto_approve: bool
    referral: Dict[str, Any]
    history: Dict[str, Any]
    household: List[Dict[str, Any]]
    has_minor: bool
    route: str
    triage: Dict[str, Any]
    handoff: Dict[str, Any]
    approval_status: str
    execution_status: str
    error: str

# Node functions
def read_referral(state: CaseState) -> CaseState:
    return read_referral_agent(state)

def get_history(state: CaseState) -> CaseState:
    return get_history_agent(state)

def get_household(state: CaseState) -> CaseState:
    return get_household_agent(state)

def approval(state: CaseState) -> CaseState:
    """Node 7: Request or process approval for triage action."""
    referral_id = state.get("referral_id", "")
    auto_approve = state.get("auto_approve", False)
    
    status = "APPROVED" if auto_approve else "PENDING_APPROVAL"
    state["approval_status"] = status
    
    log_action(referral_id, "approval_agent", "approval", {"status": status})
    return state

def execute(state: CaseState) -> CaseState:
    """Node 8: Execute approved triage recommendations."""
    referral_id = state.get("referral_id", "")
    if state.get("approval_status") == "APPROVED":
        state["execution_status"] = "SUCCESS"
        log_action(referral_id, "execution_agent", "execute", "Action executed successfully.")
    else:
        state["execution_status"] = "SKIPPED_AWAITING_APPROVAL"
        log_action(referral_id, "execution_agent", "execute", "Execution skipped; awaiting human approval.")
    return state

def route_policy(state: CaseState) -> str:
    """Conditional router based on policy check."""
    return state.get("route", "handoff")

def build_workflow():
    """Assemble the LangGraph StateGraph workflow."""
    builder = StateGraph(CaseState)

    # Register 8 required nodes
    builder.add_node("read_referral", read_referral)
    builder.add_node("get_history", get_history)
    builder.add_node("get_household", get_household)
    builder.add_node("check_policy", check_policy)
    builder.add_node("generate_triage", generate_triage_agent)
    builder.add_node("handoff", handoff_agent)
    builder.add_node("approval", approval)
    builder.add_node("execute", execute)

    # Set workflow edges
    builder.set_entry_point("read_referral")
    builder.add_edge("read_referral", "get_history")
    builder.add_edge("get_history", "get_household")
    builder.add_edge("get_household", "check_policy")

    # Conditional routing after policy check
    builder.add_conditional_edges(
        "check_policy",
        route_policy,
        {
            "handoff": "handoff",
            "generate_triage": "generate_triage"
        }
    )

    builder.add_edge("handoff", END)
    builder.add_edge("generate_triage", "approval")
    builder.add_edge("approval", "execute")
    builder.add_edge("execute", END)

    return builder.compile()

# Instantiated graph ready to invoke
graph = build_workflow()
