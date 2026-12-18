
import unittest

from reviewer.pipeline import run_evaluation


class TestReviewPipeline(unittest.TestCase):

    def test_pipeline_with_valid_review(self):
        review_data = {
            "file": "notes/asyncio.md",
            "overall_assessment": "Needs improvement",
            "findings": [
                {
                    "id": "F001",
                    "category": "correctness",
                    "severity": "high",
                    "claim": "Duplicate asyncio.run() calls",
                    "explanation": "The main function is invoked twice.",
                    "evidence": "Two separate main guards invoke asyncio.run(main())."
                },
                {
                    "id": "F002",
                    "category": "code_quality",
                    "severity": "medium",
                    "claim": "Redundant main guard",
                    "explanation": "The entry-point check is repeated.",
                    "evidence": "The file contains two main guards."
                }
            ]
        }

        expected_ids = ["E001", "E002"]

        verified_matches = {
            "F001": "E001",
            "F002": "E002"
        }

        result = run_evaluation(
            review_data,
            expected_ids,
            verified_matches
        )

        self.assertEqual(
            result["evaluation"]["true_positives"], 2
        )
        self.assertEqual(
            result["evaluation"]["false_positives"], 0
        )
        self.assertEqual(
            result["evaluation"]["false_negatives"], 0
        )
        self.assertEqual(
            result["evaluation"]["precision"], 1.0
        )
        self.assertEqual(
            result["evaluation"]["recall"], 1.0
        )


if __name__ == "__main__":
    unittest.main()
