
import pytest

from evaluation.semantic_schemas import FindingAssessmentDraft
from evaluation.verdict_classifier import classify_finding


@pytest.mark.parametrize(
    "technical,evidence,explanation,expected",
    [
        ("correct", "sufficient", "accurate", "correct"),
        (
            "correct",
            "sufficient",
            "materially_flawed",
            "partially_correct",
        ),
        ("incorrect", "sufficient", "accurate", "incorrect"),
        (
            "unverifiable",
            "unavailable",
            "unverifiable",
            "unverifiable",
        ),
        ("correct", "weak", "accurate", "unverifiable"),
        (
            "correct",
            "contradictory",
            "accurate",
            "incorrect",
        ),
    ],
)
def test_classify_finding(
    technical,
    evidence,
    explanation,
    expected,
):
    assessment = FindingAssessmentDraft(
        finding_id="F001",
        technical_accuracy=technical,
        evidence_quality=evidence,
        explanation_quality=explanation,
        technical_accuracy_reasoning="Technical assessment.",
        evidence_reasoning="Evidence assessment.",
        explanation_reasoning="Explanation assessment.",
        reasoning="Combined reasoning.",
    )

    result = classify_finding(assessment)

    assert result.verdict == expected
