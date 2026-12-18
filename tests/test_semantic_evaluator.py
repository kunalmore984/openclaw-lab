import json

from evaluation.semantic_evaluator import evaluate_review_semantically
from evaluation.semantic_evaluator import (
    evaluate_review_semantically,
    validate_assessment_coverage,
)

def load_json(path):
    with open(path, "r") as file:
        return json.load(file)


def test_blocking_async_evaluation():
    results = load_json("benchmarks/results_v3.json")
    benchmark_data = load_json("benchmarks/cases.json")

    case_id = "blocking_async_operation"

    result_case = next(
        case for case in results["cases"]
        if case["case_id"] == case_id
    )

    input_case = next(
        case for case in benchmark_data["cases"]
        if case["case_id"] == case_id
    )

    result = evaluate_review_semantically(
        source_text=input_case["source"],
        expected_findings=result_case["expected_findings"],
        actual_review=result_case["actual_review"],
    )

    print(result.model_dump_json(indent=2))

    expected_ids = {
        finding["id"]
        for finding in result_case["actual_review"]["findings"]
    }

    assessed_ids = {
        assessment.finding_id
        for assessment in result.finding_assessments
    }

    assert assessed_ids == expected_ids

def test_valid_assessment_coverage():
    validate_assessment_coverage(
        ["F001", "F002"],
        ["F001", "F002"]
    )


def test_missing_assessment_is_rejected():
    try:
        validate_assessment_coverage(
            ["F001", "F002"],
            ["F001"]
        )
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_duplicate_assessment_is_rejected():
    try:
        validate_assessment_coverage(
            ["F001", "F002"],
            ["F001", "F001"]
        )
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_duplicate_actual_finding_ids_are_rejected():
    try:
        validate_assessment_coverage(
            ["F001", "F001"],
            ["F001", "F001"]
        )
        assert False, "Expected ValueError"
    except ValueError:
        pass