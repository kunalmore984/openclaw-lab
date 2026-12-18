from datetime import datetime
from pydantic import BaseModel, ConfigDict


class FindingHistory(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    finding_id: str
    category: str
    severity: str
    claim: str
    explanation: str
    evidence: str


class ReviewHistory(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    file_name: str
    overall_assessment: str
    created_at: datetime
    findings: list[FindingHistory]

class FindingComparison(BaseModel):
    finding_id: str
    status: str
    category: str
    severity: str
    claim: str
    explanation: str
    evidence: str


class ReviewComparison(BaseModel):
    older_review_id: int
    newer_review_id: int

    resolved_count: int
    new_count: int
    unchanged_count: int

    findings: list[FindingComparison]