from evaluation.evaluate_review import evaluate_review

def match_findings(expected_ids, actual_findings, verified_matches):
    """
    Normalize actual finding IDs using human-verified mappings.

    Each expected finding can match at most one actual finding.
    Unmatched actual findings remain identifiable as false positives.
    """

    expected_set = set(expected_ids)
    actual_ids = [finding["id"] for finding in actual_findings]

    if len(expected_set) != len(expected_ids):
        raise ValueError("Expected finding IDs must be unique.")

    if len(set(actual_ids)) != len(actual_ids):
        raise ValueError("Actual finding IDs must be unique.")

    actual_id_set = set(actual_ids)

    for actual_id, expected_id in verified_matches.items():
        if actual_id not in actual_id_set:
            raise ValueError(f"Unknown actual finding ID: {actual_id}")

        if expected_id not in expected_set:
            raise ValueError(f"Unknown expected finding ID: {expected_id}")

    normalized_actual = []
    matched_expected = set()

    for actual_id in actual_ids:
        expected_id = verified_matches.get(actual_id)

        if expected_id is not None and expected_id not in matched_expected:
            normalized_actual.append(expected_id)
            matched_expected.add(expected_id)
        else:
            normalized_actual.append(f"UNMATCHED:{actual_id}")

    return expected_ids, normalized_actual





def evaluate_findings(expected_ids, actual_findings, verified_matches):
    expected, actual = match_findings(
        expected_ids,
        actual_findings,
        verified_matches
    )

    return evaluate_review(expected, actual)

