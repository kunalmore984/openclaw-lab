
from reviewer.llm_reviewer import review_source
from reviewer.pipeline import run_evaluation


def review_and_evaluate(
    source_text,
    file_name,
    expected_ids,
    verified_matches,
):
    # Generate a review using the local LLM.
    review = review_source(
        source_text=source_text,
        file_name=file_name
    )

    # Evaluate the generated review.
    result = run_evaluation(
        review_data=review.model_dump(),
        expected_ids=expected_ids,
        verified_matches=verified_matches
    )

    return result
