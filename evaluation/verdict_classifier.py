
from evaluation.semantic_schemas import (
    FindingAssessment,
    FindingAssessmentDraft,
)


def classify_finding(
    assessment: FindingAssessmentDraft,
) -> FindingAssessment:
    """
    Assign the final verdict using deterministic classification rules.
    """

    if assessment.technical_accuracy == "incorrect":
        verdict = "incorrect"

    elif assessment.evidence_quality == "contradictory":
        verdict = "incorrect"

    elif assessment.technical_accuracy == "unverifiable":
        verdict = "unverifiable"

    elif assessment.evidence_quality in {"weak", "unavailable"}:
        verdict = "unverifiable"

    elif assessment.explanation_quality == "unverifiable":
        verdict = "unverifiable"

    elif assessment.explanation_quality == "materially_flawed":
        verdict = "partially_correct"

    else:
        verdict = "correct"

    return FindingAssessment(
        **assessment.model_dump(),
        verdict=verdict,
    )
