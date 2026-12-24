
import pytest
from research.osv_client import build_osv_queries, query_vulnerabilities
from research.dependencies import Dependency


def test_query_vulnerabilities_success(monkeypatch):
    expected_results = [
        {"vulns": [{"id": "GHSA-test-1234"}]},
        {"vulns": []}
    ]

    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"results": expected_results}

    def mock_post(url, json, timeout):
        assert url == "https://api.osv.dev/v1/querybatch"
        assert json == {
            "queries": [
                {"package": {"name": "requests", "ecosystem": "PyPI"},
                 "version": "2.32.0"},
                {"package": {"name": "react", "ecosystem": "npm"},
                 "version": "19.0.0"}
            ]
        }
        assert timeout == 15.0
        return MockResponse()

    monkeypatch.setattr("research.osv_client.httpx.post", mock_post)

    queries = [
        {"package": {"name": "requests", "ecosystem": "PyPI"},
         "version": "2.32.0"},
        {"package": {"name": "react", "ecosystem": "npm"},
         "version": "19.0.0"}
    ]

    result = query_vulnerabilities(queries)

    assert result == expected_results


def test_query_vulnerabilities_empty_queries(monkeypatch):
    def mock_post(*args, **kwargs):
        pytest.fail("HTTP request should not be made")

    monkeypatch.setattr("research.osv_client.httpx.post", mock_post)

    assert query_vulnerabilities([]) == []


def test_query_vulnerabilities_http_error(monkeypatch):
    class MockResponse:
        def raise_for_status(self):
            raise Exception("HTTP error")

    def mock_post(*args, **kwargs):
        return MockResponse()

    monkeypatch.setattr("research.osv_client.httpx.post", mock_post)

    with pytest.raises(Exception, match="HTTP error"):
        query_vulnerabilities([{"version": "1.0.0"}])

def test_build_osv_queries_single_dependency():
    dependencies = [
        Dependency(
            name="requests",
            ecosystem="PyPI",
            version="2.32.0",
            manifest="requirements.txt"
        )
    ]

    result = build_osv_queries(dependencies)

    assert result == [
        {
            "package": {
                "name": "requests",
                "ecosystem": "PyPI"
            },
            "version": "2.32.0"
        }
    ]


def test_build_osv_queries_multiple_dependencies():
    dependencies = [
        Dependency(
            name="requests",
            ecosystem="PyPI",
            version="2.32.0",
            manifest="requirements.txt"
        ),
        Dependency(
            name="react",
            ecosystem="npm",
            version="19.0.0",
            manifest="package-lock.json"
        )
    ]

    result = build_osv_queries(dependencies)

    assert len(result) == 2
    assert result[0]["package"]["name"] == "requests"
    assert result[1]["package"]["name"] == "react"


def test_build_osv_queries_empty_dependencies():
    assert build_osv_queries([]) == []