import unittest

from evaluation.matcher import evaluate_findings


class TestFindingMatcher(unittest.TestCase):

    def test_verified_matches_and_unmatched_finding(self):
        expected = ["E001", "E002"]

        actual = [
            {"id": "F001"},
            {"id": "F002"},
            {"id": "F003"}
        ]

        mappings = {
            "F001": "E001",
            "F002": "E002"
        }

        result = evaluate_findings(expected, actual, mappings)

        self.assertEqual(result["true_positives"], 2)
        self.assertEqual(result["false_positives"], 1)
        self.assertEqual(result["false_negatives"], 0)
        self.assertEqual(result["precision"], 2 / 3)
        self.assertEqual(result["recall"], 1.0)

    def test_duplicate_mapping_counts_extra_finding_as_false_positive(self):
        expected = ["E001"]

        actual = [
            {"id": "F001"},
            {"id": "F002"}
        ]

        mappings = {
            "F001": "E001",
            "F002": "E001"
        }

        result = evaluate_findings(expected, actual, mappings)

        self.assertEqual(result["true_positives"], 1)
        self.assertEqual(result["false_positives"], 1)
        self.assertEqual(result["false_negatives"], 0)


if __name__ == "__main__":
    unittest.main()
