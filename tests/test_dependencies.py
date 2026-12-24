
from pathlib import Path
import pytest
from research.dependencies import parse_requirements
import json
from research.dependencies import parse_package_lock
from research.dependencies import parse_manifest

def test_parse_pinned_requirements(tmp_path):
    manifest = tmp_path / "requirements.txt"
    manifest.write_text(
        "requests==2.32.0\n"
        "uvicorn[standard]==0.30.0\n"
        "fastapi\n"
        "# comment\n",
        encoding="utf-8",
    )

    result = parse_requirements(manifest)

    assert len(result.dependencies) == 2
    assert result.dependencies[0].name == "requests"
    assert result.dependencies[0].version == "2.32.0"
    assert result.dependencies[1].name == "uvicorn"
    assert result.dependencies[1].version == "0.30.0"


def test_parse_requirements_with_no_pinned_versions(tmp_path):
    manifest = tmp_path / "requirements.txt"
    manifest.write_text(
        "fastapi\n"
        "pydantic>=2.0\n",
        encoding="utf-8",
    )

    result = parse_requirements(manifest)

    assert result.dependencies == []


def test_parse_empty_requirements(tmp_path):
    manifest = tmp_path / "requirements.txt"
    manifest.write_text("", encoding="utf-8")

    result = parse_requirements(manifest)

    assert result.dependencies == []


def test_parse_package_lock(tmp_path):
    lockfile = {
        "lockfileVersion": 3,
        "packages": {
            "": {"name": "test-project"},
            "node_modules/react": {"version": "19.0.0"},
            "node_modules/@types/react": {"version": "19.0.0"},
            "node_modules/foo/node_modules/bar": {"version": "2.0.0"},
            "node_modules/missing-version": {}
        }
    }

    file_path = tmp_path / "package-lock.json"
    file_path.write_text(json.dumps(lockfile))

    result = parse_package_lock(file_path)

    assert len(result.dependencies) == 3
    assert result.dependencies[0].name == "react"
    assert result.dependencies[1].name == "@types/react"
    assert result.dependencies[2].name == "bar"


def test_parse_package_lock_unsupported_version(tmp_path):
    lockfile = {
        "lockfileVersion": 2,
        "packages": {}
    }

    file_path = tmp_path / "package-lock.json"
    file_path.write_text(json.dumps(lockfile))

    with pytest.raises(ValueError):
        parse_package_lock(file_path)


def test_parse_manifest_requirements(tmp_path):
    file_path = tmp_path / "requirements.txt"
    file_path.write_text("requests==2.32.0\n")

    result = parse_manifest(file_path)

    assert len(result.dependencies) == 1
    assert result.dependencies[0].name == "requests"
    assert result.dependencies[0].ecosystem == "PyPI"


def test_parse_manifest_package_lock(tmp_path):
    lockfile = {
        "lockfileVersion": 3,
        "packages": {
            "node_modules/react": {"version": "19.0.0"}
        }
    }

    file_path = tmp_path / "package-lock.json"
    file_path.write_text(json.dumps(lockfile))

    result = parse_manifest(file_path)

    assert len(result.dependencies) == 1
    assert result.dependencies[0].name == "react"
    assert result.dependencies[0].ecosystem == "npm"


def test_parse_manifest_unsupported_file(tmp_path):
    file_path = tmp_path / "unknown.txt"
    file_path.write_text("some content")

    with pytest.raises(ValueError, match="Unsupported manifest"):
        parse_manifest(file_path)
