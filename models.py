from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class ReferralRequest(BaseModel):
    """API request payload to process a referral."""
    referral_id: str
    auto_approve: Optional[bool] = False

class HouseholdMemberModel(BaseModel):
    """Schema for a household member."""
    name: str
    age: int
    relationship: str

class TriageResponse(BaseModel):
    """Schema for triage results."""
    referral_id: str
    recommendation: str
    urgency_score: int
    reasoning: str

class HandoffResponse(BaseModel):
    """Schema for human caseworker handoffs."""
    referral_id: str
    reason: str
    assigned_queue: str
    summary: str

class AuditLogItem(BaseModel):
    """Schema for audit log entries."""
    id: int
    referral_id: str
    agent: str
    action: str
    result: str
    timestamp: str
