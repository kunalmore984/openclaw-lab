
import re


def evaluate_review_quality(review_data):
    """
    Run basic deterministic quality checks on an AI-generated review.

    These checks identify structural problems and obvious
    contradictions. They do not establish technical correctness.
    """

    issues = []

    overall_assessment = (
        review_data.get("overall_assessment") or ""
    ).strip()

    findings = review_data.get("findings", [])

    # 1. Check whether the overall assessment exists.
    if not overall_assessment:
        issues.append({
            "type": "missing_assessment",
            "message": "The overall assessment is empty."
        })

    # 2. Check finding IDs and required text fields.
    finding_ids = []

    for index, finding in enumerate(findings):
        finding_id = finding.get("id", "").strip()

        if not finding_id:
            issues.append({
                "type": "missing_finding_id",
                "finding_index": index,
                "message": "A finding has no ID."
            })
        else:
            finding_ids.append(finding_id)

        for field in ("claim", "explanation", "evidence"):
            value = finding.get(field)

            if not isinstance(value, str) or not value.strip():
                issues.append({
                    "type": f"missing_{field}",
                    "finding_id": finding_id or None,
                    "message": f"Finding {finding_id or index} has empty {field}."
                })

    # 3. Check for duplicate finding IDs.
    seen_ids = set()

    for finding_id in finding_ids:
        if finding_id in seen_ids:
            issues.append({
                "type": "duplicate_finding_id",
                "finding_id": finding_id,
                "message": f"Finding ID {finding_id} appears more than once."
            })

        seen_ids.add(finding_id)

    # 4. Check for obvious assessment/findings contradictions.
    assessment = overall_assessment.lower()

    says_no_issues = bool(re.search(
        r"\b(no|zero)\s+(genuine\s+)?(issues?|problems?|bugs?|vulnerabilities)\b",
        assessment
    ))

    says_issues_exist = (
        bool(re.search(
            r"\b(issues?|problems?|bugs?|vulnerabilities|risks?)\b",
            assessment
        ))
        and not says_no_issues
    )

    if findings and says_no_issues:
        issues.append({
            "type": "assessment_contradicts_findings",
            "message": (
                "The assessment says there are no issues, "
                "but the review contains findings."
            )
        })

    elif not findings and says_issues_exist:
        issues.append({
            "type": "assessment_contradicts_findings",
            "message": (
                "The assessment mentions issues, but the findings list is empty."
            )
        })

    return {
        "passed": len(issues) == 0,
        "issue_count": len(issues),
        "issues": issues,
    }
