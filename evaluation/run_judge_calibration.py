import json
from pathlib import Path
from collections import Counter, defaultdict
from turtle import mode

from evaluation.semantic_evaluator import evaluate_review_semantically

import argparse
import time

from evaluation.semantic_evaluator import (
    evaluate_review_semantically,
    DEFAULT_MODEL,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    PROJECT_ROOT / "benchmarks" / "judge_calibration.json"
)

OUTPUT_PATH = (
    PROJECT_ROOT / "benchmarks" / "judge_calibration_results.json"
)


VALID_VERDICTS = {
    "correct",
    "partially_correct",
    "incorrect",
    "unverifiable",
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def run_calibration(model=DEFAULT_MODEL, output_path=OUTPUT_PATH):
    dataset = load_json(DATASET_PATH)

    results = []
    verdict_counts = Counter()
    confusion_matrix = defaultdict(Counter)
    failed_cases = []

    for case in dataset["cases"]:
        case_id = case["case_id"]
        human_verdict = case["human_verdict"]
        started_at = time.perf_counter()
        print(f"\nEvaluating: {case_id}")

        try:
            if human_verdict not in VALID_VERDICTS:
                raise ValueError(
                    f"Invalid human verdict: {human_verdict}"
                )

            semantic_result = evaluate_review_semantically(
                source_text=case["source"],
                expected_findings=case["expected_findings"],
                actual_review=case["actual_review"],
                model=model,
            )

            semantic_data = semantic_result.model_dump()

            assessments = semantic_data["finding_assessments"]

            if len(assessments) != 1:
                raise ValueError(
                    f"Expected exactly one assessment, received "
                    f"{len(assessments)}"
                )

            assessment = assessments[0]
            predicted_verdict = assessment["verdict"]

            if predicted_verdict not in VALID_VERDICTS:
                raise ValueError(
                    f"Invalid predicted verdict: {predicted_verdict}"
                )

            matched = predicted_verdict == human_verdict

            verdict_counts[predicted_verdict] += 1
            confusion_matrix[human_verdict][predicted_verdict] += 1
            duration_seconds = time.perf_counter() - started_at

            result = {
                "case_id": case_id,
                "status": "success",
                "human_verdict": human_verdict,
                "predicted_verdict": predicted_verdict,
                "matched": matched,
                "semantic_evaluation": semantic_data,
                "duration_seconds": round(duration_seconds, 2),
            }

            print(
                f"Human: {human_verdict} | "
                f"Judge: {predicted_verdict} | "
                f"Match: {matched}"
            )
            

        except Exception as error:
            failed_cases.append(case_id)
            duration_seconds = time.perf_counter() - started_at
            result = {
                "case_id": case_id,
                "status": "failed",
                "error_type": type(error).__name__,
                "error": str(error),
                "duration_seconds": round(duration_seconds, 2),
            }

            print(f"Failed: {case_id} - {error}")

        results.append(result)

    successful_results = [
        result
        for result in results
        if result["status"] == "success"
        
    ]

    matched_cases = sum(
        result["matched"]
        for result in successful_results
    )

    assessed_cases = len(successful_results)

    accuracy = (
        matched_cases / assessed_cases
        if assessed_cases
        else None
    )

    report = {
        "benchmark": dataset["benchmark"],
        "total_cases": len(dataset["cases"]),
        "successful_cases": assessed_cases,
        "failed_cases": len(failed_cases),
        "failed_case_ids": failed_cases,
        "matched_cases": matched_cases,
        "accuracy": accuracy,
        "verdict_counts": dict(verdict_counts),
        "confusion_matrix": {
            human: dict(predictions)
            for human, predictions in confusion_matrix.items()
        },
        "cases": results,
        "model": model,
    }

    save_json(output_path, report)

    print("\n========== JUDGE CALIBRATION SUMMARY ==========")
    print(f"Total cases: {report['total_cases']}")
    print(f"Successful: {report['successful_cases']}")
    print(f"Failed: {report['failed_cases']}")
    print(f"Matched: {report['matched_cases']}")
    print(f"Accuracy: {report['accuracy']}")
    print(f"Predicted verdicts: {report['verdict_counts']}")
    print("\nConfusion matrix:")

    for human, predictions in report["confusion_matrix"].items():
        print(f"{human}: {predictions}")

    print(f"\nReport saved to: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Run semantic judge calibration."
    )

    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help="Ollama model to use for evaluation.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT_PATH,
        help="Path for the calibration report.",
    )

    args = parser.parse_args()

    run_calibration(
        model=args.model,
        output_path=args.output,
    )