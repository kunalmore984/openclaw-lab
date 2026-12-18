from unicodedata import category
from pydantic import BaseModel, Field
from typing import Literal

class Finding(BaseModel):
    id: str
    category: Literal[
        "correctness",
        "performance",
        "security",
        "code_quality"
    ]
    severity: Literal["low", "medium", "high", "critical"]
    claim: str
    explanation: str
    evidence: str

class ReviewResult(BaseModel):
    file: str
    overall_assessment: str
    findings: list[Finding] = Field(default_factory=list)