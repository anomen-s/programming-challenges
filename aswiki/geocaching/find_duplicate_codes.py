#!/usr/bin/env python3

# claude-sonnet-5

import argparse
import re
from collections import defaultdict
from pathlib import Path

CODE_PATTERN = re.compile(r'^\|\|(\w+)\s*\|\|.*')


def extract_codes(path: Path) -> dict[str, list[int]]:
    occurrences: dict[str, list[int]] = defaultdict(list)
    with path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            match = CODE_PATTERN.match(line)
            if match:
                occurrences[match.group(1)].append(line_no)
    return occurrences


def report_duplicates(path: Path, occurrences: dict[str, list[int]]) -> bool:
    duplicates = {code: lines for code, lines in occurrences.items() if len(lines) > 1}

    print(f"{path}: {len(occurrences)} unique codes, {sum(len(v) for v in occurrences.values())} total")
    if not duplicates:
        print("  no duplicates found")
        return False

    for code, lines in sorted(duplicates.items()):
        print(f"  duplicate '{code}' on lines: {', '.join(map(str, lines))}")
    return True


def report_global_duplicates(per_file: dict[Path, dict[str, list[int]]]) -> bool:
    locations: dict[str, list[tuple[Path, int]]] = defaultdict(list)
    for path, occurrences in per_file.items():
        for code, lines in occurrences.items():
            locations[code].extend((path, line_no) for line_no in lines)

    duplicates = {code: locs for code, locs in locations.items() if len(locs) > 1}

    print("\nGlobal duplicates across all files:")
    if not duplicates:
        print("  no duplicates found")
        return False

    for code, locs in sorted(duplicates.items()):
        where = ', '.join(f"{path}:{line_no}" for path, line_no in locs)
        print(f"  duplicate '{code}' at: {where}")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Find duplicated codes in trackables.xml-like files")
    parser.add_argument("files", nargs="+", type=Path, help="files to scan")
    args = parser.parse_args()

    per_file = {path: extract_codes(path) for path in args.files}

    any_duplicates = False
    for path, occurrences in per_file.items():
        if report_duplicates(path, occurrences):
            any_duplicates = True

    if report_global_duplicates(per_file):
        any_duplicates = True

    raise SystemExit(1 if any_duplicates else 0)


if __name__ == "__main__":
    main()
