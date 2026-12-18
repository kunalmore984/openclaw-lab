
from evaluation.quality_checks import evaluate_review_quality


def test_clean_review_passes():
    review = {
        "overall_assessment": "No genuine issues found.",
        "findings": []
    }

    result = evaluate_review_quality(review)

    assert result["passed"] is True
    assert result["issue_count"] == 0


def test_assessment_contradicts_findings():
    review = {
        "overall_assessment": "No genuine issues found.",
        "findings": [
            {
                "id": "F001",
                "claim": "SQL injection vulnerability",
                "explanation": "User input is interpolated into SQL.",
                "evidence": "query = f'SELECT ... {username}'"
            }
        ]
    }

    result = evaluate_review_quality(review)

    assert result["passed"] is False
    assert any(
        issue["type"] == "assessment_contradicts_findings"
        for issue in result["issues"]
    )


def test_missing_explanation_is_detected():
    review = {
        "overall_assessment": "A security issue was found.",
        "findings": [
            {
                "id": "F001",
                "claim": "SQL injection",
                "explanation": "",
                "evidence": "query = f'SELECT ... {username}'"
            }
        ]
    }

    result = evaluate_review_quality(review)

    assert result["passed"] is False
    assert any(
        issue["type"] == "missing_explanation"
        for issue in result["issues"]
    )


def test_duplicate_finding_ids_are_detected():
    review = {
        "overall_assessment": "Two issues were found.",
        "findings": [
            {
                "id": "F001",
                "claim": "Issue one",
                "explanation": "Explanation one",
                "evidence": "Evidence one"
            },
            {
                "id": "F001",
                "claim": "Issue two",
                "explanation": "Explanation two",
                "evidence": "Evidence two"
            }
        ]
    }

    result = evaluate_review_quality(review)

    assert result["passed"] is False
    assert any(
        issue["type"] == "duplicate_finding_id"
        for issue in result["issues"]
    )

