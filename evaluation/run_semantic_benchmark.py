
import json
from pathlib import Path
from collections import Counter

from evaluation.semantic_evaluator import evaluate_review_semantically


PROJECT_ROOT = Path(__file__).resolve().parent.parent

RESULTS_PATH = PROJECT_ROOT / "benchmarks" / "results_v3.json"
CASES_PATH = PROJECT_ROOT / "benchmarks" / "cases.json"

OUTPUT_PATH = (
    PROJECT_ROOT
    / "benchmarks"
    / "results_v3_semantic_evaluation.json"
)


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def run_semantic_benchmark():
    results_data = load_json(RESULTS_PATH)
    benchmark_data = load_json(CASES_PATH)

    # Match benchmark source code to previously generated reviews.
    source_cases = {
        case["case_id"]: case
        for case in benchmark_data["cases"]
    }

    evaluation_results = []

    verdict_counts = Counter()
    failed_cases = []

    for result_case in results_data["cases"]:
        case_id = result_case["case_id"]

        print(f"\nEvaluating: {case_id}")

        try:
            source_case = source_cases[case_id]

            actual_review = result_case["actual_review"]

            if not actual_review.get("findings"):
                semantic_data = {
                    "overall_assessment": (
                        "No generated findings were available for semantic assessment."
                    ),
                    "finding_assessments": [],
                }

            else:
                semantic_result = evaluate_review_semantically(
                    source_text=source_case["source"],
                    expected_findings=result_case["expected_findings"],
                    actual_review=actual_review,
                )

                semantic_data = semantic_result.model_dump()

            for assessment in semantic_data["finding_assessments"]:
                verdict_counts[assessment["verdict"]] += 1

            case_result = {
                "case_id": case_id,
                "status": "success",
                "expected_findings": result_case["expected_findings"],
                "actual_review": result_case["actual_review"],
                "semantic_evaluation": semantic_data,
            }

            print(
                    f"Completed: {case_id} "
                    f"({len(semantic_data['finding_assessments'])} findings assessed)"
                )

        except Exception as error:
            case_result = {
                "case_id": case_id,
                "status": "failed",
                "error_type": type(error).__name__,
                "error": str(error),
            }

            failed_cases.append(case_id)

            print(f"Failed: {case_id} - {error}")

        evaluation_results.append(case_result)

    successful_cases = sum(
        case["status"] == "success"
        for case in evaluation_results
    )

    report = {
        "benchmark": "semantic_review_evaluation",
        "source_results": RESULTS_PATH.name,
        "total_cases": len(evaluation_results),
        "successful_cases": successful_cases,
        "failed_cases": len(failed_cases),
        "failed_case_ids": failed_cases,
        "total_findings_assessed": sum(verdict_counts.values()),
        "verdict_summary": dict(verdict_counts),
        "cases": evaluation_results,
    }

    save_json(OUTPUT_PATH, report)

    print("\n========== SEMANTIC BENCHMARK SUMMARY ==========")
    print(f"Total cases: {report['total_cases']}")
    print(f"Successful: {report['successful_cases']}")
    print(f"Failed: {report['failed_cases']}")
    print(f"Findings assessed: {report['total_findings_assessed']}")
    print(f"Verdicts: {report['verdict_summary']}")
    print(f"\nReport saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    run_semantic_benchmark()
