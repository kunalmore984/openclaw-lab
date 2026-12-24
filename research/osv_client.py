import httpx
from .dependencies import Dependency

OSV_BATCH_URL = "https://api.osv.dev/v1/querybatch"

def build_osv_queries(dependencies: list[Dependency]) -> list[dict]:
    queries = []

    for dependency in dependencies:
        queries.append({
            "package": {
                "name": dependency.name,
                "ecosystem": dependency.ecosystem
            },
            "version": dependency.version
        })

    return queries

def query_vulnerabilities(queries: list[dict]) -> list[dict]:
    if not queries:
        return []

    response = httpx.post(
        OSV_BATCH_URL,
        json={"queries": queries},
        timeout=15.0
    )

    response.raise_for_status()

    data = response.json()
    return data.get("results", [])
