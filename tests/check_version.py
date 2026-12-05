"""Check that the three packages share one version, optionally matching a release tag."""

import json
from pathlib import Path
import sys
import tomllib
import xml.etree.ElementTree as ElementTree

ROOT = Path(__file__).resolve().parents[1]


def versions():
    node = json.loads((ROOT / "node/package.json").read_text(encoding="utf-8"))["version"]
    python = tomllib.loads((ROOT / "python/pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    pom = ElementTree.parse(ROOT / "java/pom.xml").getroot()
    java = pom.findtext("{http://maven.apache.org/POM/4.0.0}version")
    return {"node/package.json": node, "python/pyproject.toml": python, "java/pom.xml": java}


def main():
    found = versions()
    if len(set(found.values())) != 1:
        sys.exit("Versions differ: " + ", ".join(f"{path} {version}" for path, version in found.items()))
    version = next(iter(found.values()))
    if len(sys.argv) > 1 and sys.argv[1] != f"v{version}":
        sys.exit(f"Tag {sys.argv[1]} does not match version {version}; expected v{version}")
    print(version)


if __name__ == "__main__":
    main()
