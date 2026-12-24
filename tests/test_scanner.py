from research.scanner import scan_manifest
import pytest

def test_scan_manifest(monkeypatch, tmp_path):
    manifest = tmp_path / "requirements.txt"

    manifest.write_text(
        "requests==2.32.0\n"
        "httpx==0.28.1\n"
    )

    captured_queries = []

    expected_results = [
        {"vulns": []},
        {"vulns": [{"id": "GHSA-example"}]}
    ]

    def mock_query_vulnerabilities(queries):
        captured_queries.extend(queries)
        return expected_results

    monkeypatch.setattr(
        "research.scanner.query_vulnerabilities",
        mock_query_vulnerabilities
    )

    result = scan_manifest(manifest)

    assert result == expected_results
    assert len(captured_queries) == 2
    assert captured_queries[0]["package"]["name"] == "requests"
    assert captured_queries[1]["package"]["name"] == "httpx"

def test_scan_manifest_propagates_osv_error(monkeypatch, tmp_path):
    manifest = tmp_path / "requirements.txt"
    manifest.write_text("requests==2.32.0\n")

    def mock_query_vulnerabilities(queries):
        raise RuntimeError("OSV service unavailable")

    monkeypatch.setattr(
        "research.scanner.query_vulnerabilities",
        mock_query_vulnerabilities
    )

    with pytest.raises(RuntimeError, match="OSV service unavailable"):
        scan_manifest(manifest)