import unittest
from evaluation.evaluate_review import evaluate_review


class TestEvaluateReview(unittest.TestCase):

    def test_perfect_match(self):
        result = evaluate_review(
            ["E1", "E2"],
            ["E1", "E2"]
        )
        self.assertEqual(result["true_positives"], 2)
        self.assertEqual(result["false_positives"], 0)
        self.assertEqual(result["false_negatives"], 0)
        self.assertEqual(result["precision"], 1.0)
        self.assertEqual(result["recall"], 1.0)

    def test_mixed_results(self):
        result = evaluate_review(
            ["E1", "E2", "E3"],
            ["E1", "E4"]
        )
        self.assertEqual(result["true_positives"], 1)
        self.assertEqual(result["false_positives"], 1)
        self.assertEqual(result["false_negatives"], 2)
        self.assertEqual(result["precision"], 0.5)
        self.assertAlmostEqual(result["recall"], 1 / 3)

    def test_all_expected_missed(self):
        result = evaluate_review(
            ["E1", "E2"],
            ["E3", "E4"]
        )
        self.assertEqual(result["true_positives"], 0)
        self.assertEqual(result["false_positives"], 2)
        self.assertEqual(result["false_negatives"], 2)
        self.assertEqual(result["precision"], 0.0)
        self.assertEqual(result["recall"], 0.0)

    def test_no_expected_findings(self):
        result = evaluate_review([], ["E1", "E2"])
        self.assertEqual(result["true_positives"], 0)
        self.assertEqual(result["false_positives"], 2)
        self.assertEqual(result["false_negatives"], 0)
        self.assertEqual(result["precision"], 0.0)
        self.assertIsNone(result["recall"])


if __name__ == "__main__":
    unittest.main()