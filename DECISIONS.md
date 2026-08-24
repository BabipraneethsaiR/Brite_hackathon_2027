# Architectural Decisions Document (DECISIONS.md)

This document outlines key technical decisions, trade-offs, and rationale behind the **CaseFlow AI** architecture for hackathon judges.

---

## 1. Why FastAPI?
- **Speed & Simplicity**: FastAPI provides instant OpenAPI/Swagger documentation (`/docs`), easy Pydantic validation, and minimal boilerplate code.
- **Student Familiarity**: Simple standard Python type hints make code easy to read, modify, and present during hackathon evaluation.

---

## 2. Why LangGraph?
- **Explicit State Machines**: LangGraph allows defining workflows as explicit directed graphs (`StateGraph`) with state passing, eliminating hidden state mutations.
- **Conditional Branching**: Standard `add_conditional_edges` provides deterministic routing between automated triage and human handoffs based on policy evaluations.
- **Auditability**: Every graph node invocation cleanly accepts and returns the `CaseState` dictionary, making full-step execution tracing straightforward.

---

## 3. Why SQLite?
- **Zero Configuration**: No external service dependencies or docker containers required during hackathon demos.
- **File-Based State Persistence**: Standard Python `sqlite3` library offers reliable transactions and easy local inspection.

---

## 4. Why an Independent Policy Engine (`policy.py`)?
- **Safety First**: Isolating policy rules from agent logic prevents LLM hallucination from overriding critical safety guidelines.
- **Deterministic Governance**: Evaluating policy conditions (`age < 18`) via Python logical branches guarantees 100% compliance with legal regulations.

---

## 5. Handling the Day 2 Policy Amendment
- **Requirement**: "If household contains a person under age 18: AI must NOT generate triage notes, must preserve work completed, and hand case to human."
- **Implementation**:
  1. `agents/household.py` retrieves composition.
  2. `policy.py` checks ages. If any age < 18, `state["route"] = "handoff"`.
  3. Conditional router in `workflow.py` routes state directly to `agents/handoff.py`, completely skipping `generate_triage`.
  4. Handoff package preserves referral history and household composition in `handoffs` table.

---

## 6. What Was Cut Due to Hackathon Time Constraints
- Complex auth / RBAC for caseworkers.
- Real-time WebSocket notifications.
- Distributed background job queues (Celery/Redis).

---

## 7. Future Improvements
- Multi-region policy rule engine with dynamic JSON policy rules.
- Automatic SMS alerts to on-duty human caseworkers when a minor handoff package is created.
- Vector search for cross-referencing past similar casework files.
