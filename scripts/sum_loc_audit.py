#!/usr/bin/env python3

import sys
from pathlib import Path


def audit(path):
    valid_count = 0
    invalid_count = 0
    total_loc = 0

    for number, line in enumerate(
        Path(path).read_text().splitlines(), 1
    ):
        try:
            start, end = map(int, line.split(","))

            if start < 1 or end < start:
                raise ValueError("Invalid interval")

        except ValueError:
            invalid_count += 1
            print(
                f"[INVALID] {path}:{number}: {line}",
                file=sys.stderr
            )
            continue

        valid_count += 1
        total_loc += end - start + 1

    return valid_count, total_loc, invalid_count


if __name__ == "__main__":
    print(*audit(sys.argv[1]))
