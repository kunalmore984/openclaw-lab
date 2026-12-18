def evaluate_review(expected_findings, actual_findings):
    expected = set(expected_findings)
    actual = set(actual_findings)

    true_positives = expected & actual
    false_positives = actual - expected
    false_negatives = expected - actual

    tp = len(true_positives)
    fp = len(false_positives)
    fn = len(false_negatives)

    precision = tp / (tp + fp) if tp + fp > 0 else None
    recall = tp / (tp + fn) if tp + fn > 0 else None

    return {
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": precision,
        "recall": recall,
    }