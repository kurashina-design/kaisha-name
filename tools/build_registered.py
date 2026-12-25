#!/usr/bin/env python3
"""Build registered.tsv from the NTA nationwide UTF-8 CSV."""

import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python/src"))
from kaisha_name import _analyze_rules, _BOUNDARY_SPACE, _REMOVE_SPACE, _RULES

COMPANIES = dict(zip(("301", "302", "303", "304", "305"),
                     ("株式会社", "有限会社", "合名会社", "合資会社", "合同会社")))
DISPLAYS = defaultdict(set)
for _, display, corporate_type in _RULES:
    DISPLAYS[corporate_type].add(display)


def occurrences(name, corporate_type):
    spans = [(i, i + len(display))
             for display in DISPLAYS[corporate_type]
             for i in range(len(name)) if name.startswith(display, i)]
    # A longer spelling can contain a shorter one: 認定特定非営利活動法人 is one occurrence.
    return [(start, end) for start, end in spans
            if not any(s <= start and end <= e and (s, e) != (start, end) for s, e in spans)]


def build(source):
    counts = Counter(dict(A=0, B=0, C=0, missing_display=0, uncertain_position=0,
                          already_correct=0, collision=0, duplicate=0))
    identities = {}
    excluded = set()
    candidates = set()
    with source.open(encoding="utf-8", newline="") as stream:
        for row in csv.reader(stream, strict=True):
            if len(row) != 30:
                raise ValueError("Expected 30 columns in the nationwide CSV")
            if row[23] != "1" or row[18] or row[19]:
                continue
            result = _analyze_rules(row[6])
            name = result.normalized
            expected = COMPANIES.get(row[8])
            corporate_type = expected or result.corporate_type
            # A known type with ambiguous position is a prefix with an unclear end.
            c = result.position == "ambiguous" and result.corporate_type is not None
            a = expected is not None and (result.corporate_type != expected
                or result.position == "none" or result.trailing is not None)
            # The ordinary rules only split on whitespace in the prefix branch.
            b = result.position == "prefix" and result.trailing is not None
            counts["A"] += a
            counts["B"] += b
            counts["C"] += c
            key = name.translate(_REMOVE_SPACE)
            if a or b or c:
                spans = occurrences(name, corporate_type)
                if len(spans) != 1:
                    counts["uncertain_position" if spans else "missing_display"] += 1
                    if spans:
                        excluded.add(key)
                    continue
                start, end = spans[0]
                if start == 0:
                    position, base = "prefix", name[end:].lstrip(_BOUNDARY_SPACE)
                elif end == len(name):
                    position, base = "suffix", name[:start].rstrip(_BOUNDARY_SPACE)
                else:
                    position, base = "middle", name
                if (corporate_type, position, None) == (
                    result.corporate_type, result.position, result.trailing
                ):
                    counts["already_correct"] += 1
                else:
                    if any(c in name or c in base for c in "\t\r\n"):
                        raise ValueError("A registered name cannot be represented in TSV")
                    entry = name, corporate_type, position, base
                    counts["duplicate"] += entry in candidates
                    candidates.add(entry)
            elif corporate_type is not None:
                position = result.position
            else:
                continue
            identity = corporate_type, position
            if identities.setdefault(key, identity) != identity:
                excluded.add(key)

    entries = []
    for entry in sorted(candidates):
        if entry[0].translate(_REMOVE_SPACE) in excluded:
            counts["collision"] += 1
        else:
            entries.append(entry)
    return entries, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "spec/registered.tsv")
    args = parser.parse_args()
    entries, counts = build(args.csv)
    with args.output.open("w", encoding="utf-8", newline="\n") as output:
        output.writelines("\t".join(entry) + "\n" for entry in entries)
    for reason, count in counts.items():
        label = "法人格の位置が決まらない" if reason == "uncertain_position" else reason
        print(f"{label}: {count}")
    print(f"registered: {len(entries)}")
    for entry in entries[:10]:
        print("\t".join(entry))


if __name__ == "__main__":
    main()
