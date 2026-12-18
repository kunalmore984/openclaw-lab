from evaluation.semantic_schemas import (
    FindingAssessment,
    SemanticEvaluation,
)


def test_valid_semantic_evaluation():
    result = SemanticEvaluation(
        overall_assessment="The finding is technically correct.",
        finding_assessments=[
            FindingAssessment(
                finding_id="F001",
                verdict="correct",
                technical_accuracy="correct",
                evidence_quality="sufficient",
                explanation_quality="accurate",
                technical_accuracy_reasoning=(
                    "Correctly identifies blocking sleep."
                ),
                evidence_reasoning=(
                    "Evidence directly shows time.sleep(5)."
                ),
                explanation_reasoning=(
                    "Accurately explains event-loop blocking."
                ),
                reasoning=(
                    "The synchronous sleep blocks coroutine execution."
                ),
            )
        ],
    )

    assert result.finding_assessments[0].verdict == "correct"


def test_empty_semantic_evaluation():
    result = SemanticEvaluation(
        overall_assessment="No findings were generated.",
        finding_assessments=[],
    )

    assert result.finding_assessments == []