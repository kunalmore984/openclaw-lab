from pydantic import BaseModel, Field

import re
from pathlib import Path



class Dependency(BaseModel):
    name: str
    ecosystem: str
    version: str
    manifest: str


class DependencyAnalysis(BaseModel):
    dependencies: list[Dependency] = Field(default_factory=list)


def parse_requirements(file_path: str | Path) -> DependencyAnalysis:
    path = Path(file_path)
    dependencies = []

    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        match = re.match(
            r"^([A-Za-z0-9_.-]+)(?:\[[^\]]+\])?==([^\s;]+)",
            line
        )

        if not match:
            continue

        name, version = match.groups()

        dependencies.append(
            Dependency(
                name=name,
                ecosystem="PyPI",
                version=version,
                manifest=path.name
            )
        )

    return DependencyAnalysis(dependencies=dependencies)


import json


def parse_package_lock(file_path: str | Path) -> DependencyAnalysis:
    path = Path(file_path)
    data = json.loads(path.read_text(encoding="utf-8"))

    dependencies = []

    if data.get("lockfileVersion") != 3:
        raise ValueError("Only package-lock.json version 3 is supported")

    packages = data.get("packages", {})

    for package_path, package_info in packages.items():
        if not package_path.startswith("node_modules/"):
            continue

        version = package_info.get("version")
        if not version:
            continue

        name = package_path.rsplit("node_modules/", 1)[-1]

        dependencies.append(
            Dependency(
                name=name,
                ecosystem="npm",
                version=version,
                manifest=path.name
            )
        )

    return DependencyAnalysis(dependencies=dependencies)

def parse_manifest(file_path: str | Path) -> DependencyAnalysis:
    path = Path(file_path)

    if path.name == "requirements.txt":
        return parse_requirements(path)

    if path.name == "package-lock.json":
        return parse_package_lock(path)

    raise ValueError(f"Unsupported manifest: {path.name}")