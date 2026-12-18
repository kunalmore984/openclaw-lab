
import json
from datetime import datetime, timezone
from pathlib import Path

from reviewer.llm_reviewer import review_source, DEFAULT_MODEL


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = PROJECT_ROOT / "benchmarks" / "cases.json"
RESULTS_PATH = PROJECT_ROOT / "benchmarks" / "results.json"

PROMPT_VERSION = "v3"


def run_benchmark(provider=None, model_name=DEFAULT_MODEL):
    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    results = {
        "metadata": {
            "dataset_name": dataset["dataset_name"],
            "dataset_version": dataset["dataset_version"],
            "model": model_name,
            "prompt_version": PROMPT_VERSION,
            "run_at": datetime.now(timezone.utc).isoformat(),
        },
        "cases": []
    }

    for case in dataset["cases"]:
        print(f"\nReviewing: {case['case_id']}")

        try:
            review = review_source(
                source_text=case["source"],
                file_name=case["file_name"],
                provider=provider,
            )

            case_result = {
                "case_id": case["case_id"],
                "status": "success",
                "expected_findings": case["expected_findings"],
                "actual_review": review.model_dump(),
                "verified_matches": {}
            }

            print(
                f"Model generated {len(review.findings)} finding(s)."
            )

        except Exception as error:
            case_result = {
                "case_id": case["case_id"],
                "status": "error",
                "error": str(error),
                "expected_findings": case["expected_findings"],
                "actual_review": None,
                "verified_matches": {}
            }

            print(f"Review failed: {error}")

        results["cases"].append(case_result)

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    with RESULTS_PATH.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)

    successful = sum(
        case["status"] == "success"
        for case in results["cases"]
    )

    print("\nBenchmark run completed.")
    print(f"Successful cases: {successful}/{len(results['cases'])}")
    print(f"Results saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    run_benchmark()
