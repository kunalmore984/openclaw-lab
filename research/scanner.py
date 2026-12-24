from pathlib import Path

from .dependencies import parse_manifest
from .osv_client import build_osv_queries, query_vulnerabilities


def scan_manifest(file_path: str | Path) -> list[dict]:
    analysis = parse_manifest(file_path)

    queries = build_osv_queries(analysis.dependencies)

    return query_vulnerabilities(queries)