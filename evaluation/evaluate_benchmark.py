from evaluation.quality_checks import evaluate_review_quality
import json
from pathlib import Path

from evaluation.matcher import evaluate_findings


PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Change this when evaluating a different benchmark run.
RESULTS_PATH = PROJECT_ROOT / "benchmarks" / "results_v3.json"

REPORT_PATH = RESULTS_PATH.with_name(
    f"{RESULTS_PATH.stem}_evaluation.json"
)


def calculate_metrics(tp, fp, fn):
    precision = (
        tp / (tp + fp)
        if tp + fp
        else (0.0 if tp + fn else None)
    )

    recall = (
        tp / (tp + fn)
        if tp + fn
        else None
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision is not None
        and recall is not None
        and precision + recall > 0
        else (
            0.0
            if precision == 0 and recall == 0
            else None
        )
    )

    return {
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
    }


def get_case_status(tp, fp, fn):
    if fp == 0 and fn == 0:
        return "correct"

    if fp > 0 and fn > 0:
        return "mixed_errors"

    if fp > 0:
        return "false_positives"

    return "missed_findings"


def evaluate_benchmark():
    with RESULTS_PATH.open("r", encoding="utf-8") as file:
        benchmark = json.load(file)

    totals = {
        "true_positives": 0,
        "false_positives": 0,
        "false_negatives": 0,
    }

    case_reports = []
    failed_cases = []
    quality_totals = {
        "cases_passed": 0,
        "cases_with_warnings": 0,
        "total_issues": 0,
        "issue_types": {},
    }

    for case in benchmark["cases"]:
        case_id = case["case_id"]

        if case["status"] != "success":
            failed_cases.append(case_id)

            case_reports.append({
                "case_id": case_id,
                "status": "evaluation_failed",
                "error": case.get("error", "Unknown error"),
                
            })

            continue

        expected_ids = [
            finding["id"]
            for finding in case["expected_findings"]
        ]

        actual_findings = case["actual_review"]["findings"]
        quality = evaluate_review_quality(case["actual_review"])

        if quality["passed"]:
            quality_totals["cases_passed"] += 1
        else:
            quality_totals["cases_with_warnings"] += 1

        quality_totals["total_issues"] += quality["issue_count"]

        for issue in quality["issues"]:
            issue_type = issue["type"]

            quality_totals["issue_types"][issue_type] = (
                quality_totals["issue_types"].get(issue_type, 0) + 1
            )

        metrics = evaluate_findings(
            expected_ids=expected_ids,
            actual_findings=actual_findings,
            verified_matches=case["verified_matches"],
        )

        tp = metrics["true_positives"]
        fp = metrics["false_positives"]
        fn = metrics["false_negatives"]

        for key in totals:
            totals[key] += metrics[key]

        case_report = {
            "case_id": case_id,
            "status": get_case_status(tp, fp, fn),
            "expected_findings": len(expected_ids),
            "generated_findings": len(actual_findings),
            "quality": quality,
            **metrics,
            **calculate_metrics(tp, fp, fn),
        }

        case_reports.append(case_report)

    aggregate_metrics = calculate_metrics(
        totals["true_positives"],
        totals["false_positives"],
        totals["false_negatives"],
    )

    report = {
        "model": benchmark["metadata"]["model"],
        "prompt_version": benchmark["metadata"]["prompt_version"],
        "evaluated_cases": len(case_reports) - len(failed_cases),
        "failed_cases": failed_cases,
        "cases": case_reports,
        "quality_summary": quality_totals,
        **totals,
        **aggregate_metrics,
    }

    print(json.dumps(report, indent=2))

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print(f"\nEvaluation report saved to: {REPORT_PATH}")

    return report


if __name__ == "__main__":
    evaluate_benchmark()
