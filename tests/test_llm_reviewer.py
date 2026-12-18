import json
from unittest.mock import MagicMock
import pytest
from reviewer.llm_reviewer import review_source, SYSTEM_PROMPT
from reviewer.schemas import ReviewResult


def test_review_resource():
    response_data = json.dumps(
        {
            "file": "example.py",
            "overall_assessment": "No issues found.",
            "findings": [],
        }
    )

    mock_provider = MagicMock()
    mock_provider.generate.return_value = response_data

    source_text = "def add(a, b):\n    return a + b"
    file_name = "example.py"

    result = review_source(
        source_text=source_text,
        file_name=file_name,
        provider=mock_provider,
    )

    expected_prompt = (
        f"Review this file: {file_name}\n\n"
        f"Source material:\n{source_text}"
    )

    assert result.file == file_name
    assert result.findings == []

    mock_provider.generate.assert_called_once_with(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=expected_prompt,
        response_schema=ReviewResult.model_json_schema(),
        temperature=0.1,
        timeout=180,
    )


def test_invalid_json_response():
    mock_provider = MagicMock()
    mock_provider.generate.return_value = "This is not JSON"

    with pytest.raises(RuntimeError, match="could not be parsed as JSON"):
        review_source(
            source_text="print('hello')",
            file_name="example.py",
            provider=mock_provider,
        )


def test_invalid_schema_response():
    response_data = json.dumps({
        "file": "example.py",
        "overall_assessment": "Issues found.",
        "findings": [
            {
                "id": "F001",
                "category": "unknown_category",
                "severity": "high",
                "claim": "Example issue",
                "explanation": "Example explanation",
                "evidence": "Example evidence",
            }
        ],
    })

    mock_provider = MagicMock()
    mock_provider.generate.return_value = response_data

    with pytest.raises(ValueError, match="failed schema validation"):
        review_source(
            source_text="print('hello')",
            file_name="example.py",
            provider=mock_provider,
        )


def test_provider_failure_propagates():
    mock_provider = MagicMock()
    mock_provider.generate.side_effect = RuntimeError("Provider unavailable")

    with pytest.raises(RuntimeError, match="Provider unavailable"):
        review_source(
            source_text="print('hello')",
            file_name="example.py",
            provider=mock_provider,
        )

def test_empty_model_response():
    mock_provider = MagicMock()
    mock_provider.generate.return_value = ""

    with pytest.raises(
        RuntimeError,
        match="Model returned an empty response.",
    ):
        review_source(
            source_text="print('hello')",
            file_name="example.py",
            provider=mock_provider,
        )