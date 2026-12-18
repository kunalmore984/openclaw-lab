
from reviewer.schemas import ReviewResult
from evaluation.matcher import evaluate_findings


def run_evaluation(review_data, expected_ids, verified_matches):
    """
    Validate an AI review and evaluate its findings
    against a human-verified reference.
    """

    # Step 1: Validate the incoming review data.
    review = ReviewResult.model_validate(review_data)

    # Step 2: Convert Pydantic Finding objects into dictionaries.
    actual_findings = [
        finding.model_dump()
        for finding in review.findings
    ]

    # Step 3: Match findings and calculate evaluation metrics.
    metrics = evaluate_findings(
        expected_ids=expected_ids,
        actual_findings=actual_findings,
        verified_matches=verified_matches
    )

    # Step 4: Return one combined result.
    return {
        "review": review.model_dump(),
        "evaluation": metrics
    }
