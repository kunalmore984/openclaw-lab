import pytest
from unittest.mock import MagicMock, patch
import json
import urllib
from llm.ollama import OllamaProvider
import io
import urllib.error


def create_provider():
    return OllamaProvider(model="test-model", base_url="http://ollama.test")

def generate_response(provider):
    return provider.generate(
        system_prompt="system",
        user_prompt="user",
        response_schema={"type": "object"},
    )

def fake_response(body: bytes):
    response = MagicMock()
    response.read.return_value = body
    response.__enter__.return_value = response
    response.__exit__.return_value = False
    return response

def test_successful_response():
    # Arrange: Prepare test data and mock response.
    fake_bytes = json.dumps({"message": {"content": "the review"}}).encode("utf-8")
    with patch("llm.ollama.urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.return_value = fake_response(fake_bytes)
        # Act: Call the provider.
        result = generate_response(create_provider())
    # Assert: Verify the expected result.
    assert result == "the review"

def test_http_error():
    error = urllib.error.HTTPError(
        url="http://ollama.test/api/chat",
        code=404,
        msg="Not Found",
        hdrs=None,
        fp=io.BytesIO(b"model missing"),
    )
    with patch("llm.ollama.urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.side_effect = error
        with pytest.raises(RuntimeError) as exc_info:
            generate_response(create_provider())
    
    assert "404" in str(exc_info.value)
    assert "model missing" in str(exc_info.value)

def test_connection_error():
    with patch ("llm.ollama.urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.side_effect = urllib.error.URLError("Connection refused.")
        with pytest.raises(RuntimeError) as exc_info:
            generate_response(create_provider())
    assert "Could not connect to Ollama" in str(exc_info.value)
    assert "Connection refused" in str(exc_info.value)

def test_invalid_json():

    with patch("llm.ollama.urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.return_value = fake_response(b"This is not json")
        with pytest.raises(RuntimeError, match="Ollama returned an invalid JSON response.") as exc_info:
            generate_response(create_provider())
    assert "invalid JSON response" in str(exc_info.value)

def test_missing_content():
    body = json.dumps({"message": {}}).encode("utf-8")
    with patch ("llm.ollama.urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.return_value = fake_response(body)
        with pytest.raises(RuntimeError, match = "Ollama response did not contain message content.") as exc_info:
            generate_response(create_provider())
    assert " did not contain message content" in str(exc_info.value)