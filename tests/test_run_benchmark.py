import json
from unittest.mock import MagicMock

from reviewer.run_benchmark import run_benchmark
from reviewer.schemas import ReviewResult


def test_run_benchmark_uses_injected_provider(tmp_path, monkeypatch):
    dataset = {
        "dataset_name": "test_dataset",
        "dataset_version": "1.0",
        "cases": [
            {
                "case_id": "case_1",
                "file_name": "example.py",
                "source": "def add(a, b): return a + b",
                "expected_findings": [],
            }
        ],
    }

    dataset_path = tmp_path / "cases.json"
    results_path = tmp_path / "results.json"

    dataset_path.write_text(json.dumps(dataset), encoding="utf-8")

    monkeypatch.setattr(
        "reviewer.run_benchmark.DATASET_PATH",
        dataset_path,
    )
    monkeypatch.setattr(
        "reviewer.run_benchmark.RESULTS_PATH",
        results_path,
    )

    mock_provider = MagicMock()
    mock_provider.generate.return_value = json.dumps(
        {
            "file": "example.py",
            "overall_assessment": "No issues found.",
            "findings": [],
        }
    )

    run_benchmark(provider=mock_provider)

    saved_results = json.loads(results_path.read_text(encoding="utf-8"))

    assert saved_results["metadata"]["model"] == "qwen2.5:3b-16k"

    assert saved_results["cases"][0]["status"] == "success"
    assert saved_results["cases"][0]["actual_review"]["file"] == "example.py"
    mock_provider.generate.assert_called_once()
