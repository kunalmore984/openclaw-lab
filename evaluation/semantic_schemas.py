
from pydantic import BaseModel, Field
from typing import Literal


class FindingAssessmentDraft(BaseModel):
    """The LLM's technical assessment, before final classification."""

    finding_id: str

    technical_accuracy: Literal[
        "correct",
        "incorrect",
        "unverifiable",
    ]

    evidence_quality: Literal[
        "sufficient",
        "weak",
        "contradictory",
        "unavailable",
    ]

    explanation_quality: Literal[
        "accurate",
        "materially_flawed",
        "unverifiable",
    ]

    technical_accuracy_reasoning: str
    evidence_reasoning: str
    explanation_reasoning: str
    reasoning: str


class SemanticEvaluationDraft(BaseModel):
    """Structured response expected from the LLM."""

    overall_assessment: str

    finding_assessments: list[FindingAssessmentDraft] = Field(
        default_factory=list
    )


class FindingAssessment(FindingAssessmentDraft):
    """Final assessment after deterministic classification."""

    verdict: Literal[
        "correct",
        "partially_correct",
        "incorrect",
        "unverifiable",
    ]


class SemanticEvaluation(BaseModel):
    """Final semantic evaluation returned by our application."""

    overall_assessment: str

    finding_assessments: list[FindingAssessment] = Field(
        default_factory=list
    )
