import sys
import json
from database import seed_database, get_connection
from workflow import graph

def run_process(referral_id: str):
    """Process a referral through the CaseFlow workflow."""
    seed_database()
    print(f"\n=======================================================")
    print(f"  CaseFlow AI Caseworker Assistant: Processing {referral_id}")
    print(f"=======================================================\n")

    state = graph.invoke({"referral_id": referral_id, "auto_approve": True})

    print("---------------- WORKFLOW SUMMARY ----------------")
    print(f"Referral ID       : {state.get('referral_id')}")
    print(f"Has Minor (<18)   : {state.get('has_minor')}")
    print(f"Route Selected    : {state.get('route')}")

    if state.get("route") == "handoff":
        print("\n[ROUTE: HUMAN HANDOFF PACKAGE REQUIRED]")
        print(json.dumps(state.get("handoff"), indent=2))
    else:
        print("\n[ROUTE: AUTOMATED TRIAGE & APPROVAL]")
        print("\n--- Triage Recommendation ---")
        print(json.dumps(state.get("triage"), indent=2))
        print(f"\nApproval Status  : {state.get('approval_status')}")
        print(f"Execution Status : {state.get('execution_status')}")

def run_view(referral_id: str):
    """View case details and status."""
    seed_database()
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM referrals WHERE referral_id = ?", (referral_id,))
    ref = cursor.fetchone()
    if not ref:
        print(f"Error: Referral '{referral_id}' not found.")
        conn.close()
        return

    cursor.execute("SELECT name, age, relationship FROM households WHERE referral_id = ?", (referral_id,))
    members = cursor.fetchall()

    cursor.execute("SELECT * FROM triage_results WHERE referral_id = ?", (referral_id,))
    triage = cursor.fetchone()

    cursor.execute("SELECT * FROM handoffs WHERE referral_id = ?", (referral_id,))
    handoff = cursor.fetchone()
    conn.close()

    print(f"\n================ Case File: {referral_id} ================")
    print(f"Resident Name : {ref['resident_name']}")
    print(f"Program Type  : {ref['program_type']}")
    print(f"Priority      : {ref['priority']}")
    print(f"Source        : {ref['referral_source']}")

    print("\n[Household Composition]")
    for m in members:
        print(f"  - {m['name']} ({m['age']} yrs) - {m['relationship']}")

    if handoff:
        print("\n[Human Caseworker Handoff]")
        print(f"  Assigned Queue : {handoff['assigned_queue']}")
        print(f"  Reason         : {handoff['reason']}")
        print(f"  Summary        : {handoff['summary']}")
    elif triage:
        print("\n[Automated Triage Recommendation]")
        print(f"  Recommendation : {triage['recommendation']}")
        print(f"  Urgency Score  : {triage['urgency_score']}/10")
        print(f"  Reasoning      : {triage['reasoning']}")

def run_audit(referral_id: str):
    """View audit trail for a case."""
    seed_database()
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM audit_logs WHERE referral_id = ? ORDER BY id ASC", (referral_id,))
    logs = cursor.fetchall()
    conn.close()

    if not logs:
        print(f"No audit logs found for referral '{referral_id}'.")
        return

    print(f"\n================ Audit Trail: {referral_id} ================")
    print(f"{'TIMESTAMP':<24} | {'AGENT':<18} | {'ACTION':<22} | RESULT")
    print("-" * 90)
    for log in logs:
        ts = str(log["timestamp"])[:19]
        res = str(log["result"])
        if len(res) > 30:
            res = res[:27] + "..."
        print(f"{ts:<24} | {log['agent']:<18} | {log['action']:<22} | {res}")

def main():
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python cli.py process REF001")
        print("  python cli.py view REF001")
        print("  python cli.py audit REF001")
        sys.exit(1)

    cmd = sys.argv[1].lower()
    referral_id = sys.argv[2]

    if cmd == "process":
        run_process(referral_id)
    elif cmd == "view":
        run_view(referral_id)
    elif cmd == "audit":
        run_audit(referral_id)
    else:
        print(f"Unknown command '{cmd}'. Available commands: process, view, audit")

if __name__ == "__main__":
    main()
