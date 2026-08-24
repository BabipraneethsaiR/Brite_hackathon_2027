# CaseFlow AI: Policy-Aware Agentic Caseworker Assistant

**CaseFlow AI** is a lightweight, hackathon-ready agentic casework assistant built with Python, FastAPI, LangGraph, SQLite, and Pydantic. It automates referral triage while strictly enforcing safety policies to protect vulnerable residents.

---

## Architecture Diagram

```mermaid
graph TD
    Client[CLI / REST Client] --> API[FastAPI Server - app.py]
    API --> Workflow[LangGraph StateGraph Engine - workflow.py]
    Workflow --> DB[(SQLite Database - database.py)]
    Workflow --> SubAgents[Agents Layer / policy.py]
    SubAgents --> AuditLog[(audit_logs Table)]
```

---

## Workflow & Policy Routing Diagram

```mermaid
graph TD
    A[Node 1: read_referral] --> B[Node 2: get_history]
    B --> C[Node 3: get_household]
    C --> D[Node 4: check_policy]
    
    D -->|Minor Present (<18)| E[Node 6: handoff]
    D -->|Adults Only| F[Node 5: generate_triage]
    
    F --> G[Node 7: approval]
    G --> H[Node 8: execute]
    
    E --> END1((End - Human Handoff))
    H --> END2((End - Action Executed))
```

---

## Day 2 Policy Requirement

### Policy Rule
If a household contains any person under age 18 (`age < 18`):
- **AI MUST NOT** generate automated triage notes or recommendations.
- **AI MAY**: read referral, fetch resident history, determine household composition, and prepare handoff info.
- **AI MUST**: stop triage, hand the case to a human caseworker queue (`HUMAN_CASEWORKER_CHILD_SAFETY_QUEUE`), and preserve all work completed.

---

## Setup Instructions

### Prerequisites
- Python 3.10 or higher
- `pip` package manager

### Installation

1. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Seed database & run CLI:
   ```bash
   python cli.py process REF001
   ```

3. Launch FastAPI server:
   ```bash
   uvicorn app:app --reload
   ```

---

## CLI Examples

### 1. Process Referral
Process a case through the LangGraph workflow:
```bash
python cli.py process REF001
```
*Output (Household with Minor):*
- Automatically stops automated triage.
- Emits human handoff package for human caseworker.

```bash
python cli.py process REF002
```
*Output (Adult-Only Household):*
- Generates automated triage recommendation.
- Passes approval gate and executes action.

### 2. View Case Details
View aggregated case info, household members, and triage/handoff state:
```bash
python cli.py view REF001
```

### 3. View Audit Trail
Inspect step-by-step agent execution logs for a case:
```bash
python cli.py audit REF001
```

---

## API Documentation

Interactive API documentation is available at `http://localhost:8000/docs` when running the Uvicorn server.

### Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/process-referral` | Process a referral ID through LangGraph workflow |
| `GET` | `/case/{id}` | Fetch complete referral details, household, and output |
| `GET` | `/audit/{id}` | Fetch full audit trail for a referral |

---

## Limitations

- **Simulated Resident History**: History is retrieved from local mock structures for hackathon demonstration.
- **Single-Node Execution**: LangGraph graph operates synchronously within standard process limits.

---

## Future Improvements

- Integrate real-time notification alerts (SMS/Email) for human caseworkers upon handoff.
- Add multi-tenant permissions for different caseworker roles and departments.
- Integrate vector databases for semantic referral matching.
