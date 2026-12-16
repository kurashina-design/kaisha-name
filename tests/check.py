"""Run the common fixtures against an installed package or packaged JAR."""

import argparse
from base64 import b64decode, b64encode
import json
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "spec/rules.tsv"
REGISTERED = ROOT / "spec/registered.tsv"
LEGAL = ("LICENSE", "NOTICE")
CASES = json.loads((ROOT / "tests/cases.json").read_text(encoding="utf-8"))
FIELDS = ("original", "normalized", "corporateType", "baseName", "trailing", "position")


def verify(results):
    if len(results) != len(CASES):
        raise AssertionError(f"Expected {len(CASES)} results, got {len(results)}")
    for expected, actual in zip(CASES, results):
        if expected != actual:
            raise AssertionError(f"Expected {expected!r}, got {actual!r}")


def check_python():
    from importlib.metadata import distribution
    from importlib.resources import files
    from kaisha_name import analyze

    if files("kaisha_name").joinpath("rules.tsv").read_bytes() != RULES.read_bytes():
        raise AssertionError("Installed Python rules differ from shared rules")
    if files("kaisha_name").joinpath("registered.tsv").read_bytes() != REGISTERED.read_bytes():
        raise AssertionError("Installed Python registered names differ from shared registered names")
    for name in LEGAL:
        if (ROOT / "python" / name).read_bytes() != (ROOT / name).read_bytes():
            raise AssertionError(f"python/{name} differs from {name}")
        if distribution("kaisha-name").read_text(f"licenses/{name}") != (ROOT / name).read_text(encoding="utf-8"):
            raise AssertionError(f"Python wheel {name} differs from {name}")
    results = []
    for case in CASES:
        result = analyze(case["original"])
        results.append(dict(zip(FIELDS, (
            result.original, result.normalized, result.corporate_type,
            result.base_name, result.trailing, result.position,
        ))))
    verify(results)
    for value in (None, 1, True, [], {}):
        try:
            analyze(value)
        except TypeError:
            continue
        raise AssertionError(f"Expected TypeError for {value!r}")


def check_node(tarball):
    program = """
import { deepStrictEqual, throws } from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { analyze } from '@kurashina-design/kaisha-name';
const [fixtures, rules, registered, root] = process.argv.slice(1);
const resource = new URL('rules.tsv', import.meta.resolve('@kurashina-design/kaisha-name'));
deepStrictEqual(readFileSync(resource), readFileSync(rules));
deepStrictEqual(readFileSync(new URL('registered.tsv', resource)), readFileSync(registered));
for (const name of ['LICENSE', 'NOTICE']) {
  deepStrictEqual(readFileSync(new URL(name, resource)), readFileSync(join(root, name)));
}
const cases = JSON.parse(readFileSync(fixtures, 'utf8'));
for (const expected of cases) deepStrictEqual(analyze(expected.original), expected);
for (const invalid of [null, undefined, 1, true, [], {}, new String('青葉')]) {
  throws(() => analyze(invalid), TypeError);
}
"""
    with tempfile.TemporaryDirectory() as directory:
        subprocess.run([
            "npm", "install", "--offline", "--ignore-scripts", "--no-audit", "--no-fund",
            "--cache", str(Path(directory) / "cache"), str(tarball.resolve()),
        ], cwd=directory, check=True)
        subprocess.run([
            "node", "--input-type=module", "-e", program,
            str(ROOT / "tests/cases.json"), str(RULES), str(REGISTERED), str(ROOT),
        ], cwd=directory, check=True)


def check_java(jar, java):
    jar = jar.resolve()
    with ZipFile(jar) as archive:
        if archive.read("jp/kurashina/kaishaname/rules.tsv") != RULES.read_bytes():
            raise AssertionError("Packaged Java rules differ from shared rules")
        if archive.read("jp/kurashina/kaishaname/registered.tsv") != REGISTERED.read_bytes():
            raise AssertionError("Packaged Java registered names differ from shared registered names")
        for name in LEGAL:
            if archive.read(f"META-INF/{name}") != (ROOT / name).read_bytes():
                raise AssertionError(f"Packaged Java {name} differs from {name}")
    with tempfile.TemporaryDirectory() as directory:
        subprocess.run([
            "javac", "-encoding", "UTF-8", "--release", "8", "-cp", str(jar),
            "-d", directory, str(ROOT / "tests/Check.java"),
        ], check=True)
        output = subprocess.check_output([
            java, "-cp", os.pathsep.join((str(jar), directory)), "Check",
            *(b64encode(case["original"].encode()).decode() for case in CASES),
        ], text=True)
    results = []
    for line in output.splitlines():
        *encoded, position = line.split("\t")
        fields = [None if value == "-" else b64decode(value).decode() for value in encoded]
        results.append(dict(zip(FIELDS, [*fields, position])))
    verify(results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="language", required=True)
    subparsers.add_parser("python")
    node = subparsers.add_parser("node")
    node.add_argument("tarball", type=Path)
    java = subparsers.add_parser("java")
    java.add_argument("jar", type=Path)
    java.add_argument("--java", default="java")
    args = parser.parse_args()

    if args.language == "python":
        check_python()
    elif args.language == "node":
        check_node(args.tarball)
    else:
        check_java(args.jar, args.java)
    print(f"{args.language}: {len(CASES)} common cases and invalid input checks passed")


if __name__ == "__main__":
    main()
