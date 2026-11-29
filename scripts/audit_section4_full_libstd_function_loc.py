#!/usr/bin/env python3

import csv
import subprocess
import sys
from pathlib import Path
from collections import defaultdict
from itertools import combinations

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "scripts"))
from unsafe_fn_extractor_lexer import extract_unsafe_fn

SOURCE_ROOT = ROOT / "projects/rust-2019-study/rust/src/libstd"
RUST_REPO = ROOT / "projects/rust-2019-study/rust"
REMOVER = ROOT / "comment_remover/comment_remover_linux"

OUTPUT_DIR = ROOT / "results/section4"

CSV_OUTPUT = OUTPUT_DIR / "full_libstd_function_loc_audit.csv"
REPORT_OUTPUT = OUTPUT_DIR / "full_libstd_function_loc_audit_report.txt"

EXPECTED_COMMIT = "2975a3c4befa8ad610da2e3c5f5de351d6d70a2b"

EXPECTED_TOTALS = {
    "files": 376,
    "functions": 640,
    "raw_loc": 4895,
    "unique_loc": 4855,
    "duplicate_loc": 40,
    "overlap_files": 6,
    "overlap_pairs": 7,
    "invalid": 0,
}


def verify_environment():
    result = subprocess.run(
        ["git", "-C", str(RUST_REPO), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    )

    if result.stdout.strip() != EXPECTED_COMMIT:
        raise RuntimeError("Unexpected historical Rust dataset version")

    if not SOURCE_ROOT.is_dir():
        raise RuntimeError(f"Missing source directory: {SOURCE_ROOT}")

    if not REMOVER.is_file():
        raise RuntimeError(f"Missing comment remover: {REMOVER}")

    print("[PASS] Historical Rust dataset verified")
    print("[PASS] Comment remover found")


def merge_intervals(intervals):
    if not intervals:
        return []

    ordered = sorted(intervals)
    merged = [list(ordered[0])]

    for start, end in ordered[1:]:
        if start <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])

    return merged


def interval_length(intervals):
    return sum(end - start + 1 for start, end in intervals)


def audit_file(path):
    result = subprocess.run(
        [str(REMOVER), str(path)],
        capture_output=True,
        text=True,
        check=True,
    )

    lines = result.stdout.splitlines(keepends=True)
    functions = extract_unsafe_fn(lines)

    intervals = []
    invalid = []

    for index, function in enumerate(functions, 1):
        start = function.start_line_no
        end = function.end_line_no

        if start < 1 or end < start or end > len(lines):
            invalid.append((index, start, end))
            continue

        intervals.append((start, end))

    raw_loc = interval_length(intervals)
    unique_loc = interval_length(merge_intervals(intervals))

    overlaps = []

    for (i, first), (j, second) in combinations(
        enumerate(intervals, 1), 2
    ):
        start = max(first[0], second[0])
        end = min(first[1], second[1])

        if start <= end:
            overlaps.append((i, j, start, end))

    return {
        "functions": len(functions),
        "raw_loc": raw_loc,
        "unique_loc": unique_loc,
        "duplicate_loc": raw_loc - unique_loc,
        "invalid": invalid,
        "overlaps": overlaps,
    }


def main():
    verify_environment()

    files = sorted(SOURCE_ROOT.rglob("*.rs"))

    if not files:
        raise RuntimeError("No Rust source files found")

    modules = defaultdict(lambda: {
        "files": 0,
        "functions": 0,
        "raw_loc": 0,
        "unique_loc": 0,
        "duplicate_loc": 0,
        "overlap_files": 0,
        "overlap_pairs": 0,
        "invalid": 0,
    })

    overlap_details = []
    invalid_details = []

    for index, path in enumerate(files, 1):
        relative = path.relative_to(SOURCE_ROOT)
        module = relative.parts[0] if len(relative.parts) > 1 else "(root)"

        result = audit_file(path)
        stats = modules[module]

        stats["files"] += 1
        stats["functions"] += result["functions"]
        stats["raw_loc"] += result["raw_loc"]
        stats["unique_loc"] += result["unique_loc"]
        stats["duplicate_loc"] += result["duplicate_loc"]
        stats["invalid"] += len(result["invalid"])

        if result["overlaps"]:
            stats["overlap_files"] += 1
            stats["overlap_pairs"] += len(result["overlaps"])

            overlap_details.append(
                (str(relative), result["functions"],
                 result["raw_loc"], result["unique_loc"],
                 result["duplicate_loc"], result["overlaps"])
            )

        if result["invalid"]:
            invalid_details.append((str(relative), result["invalid"]))

        if index % 50 == 0 or index == len(files):
            print(f"[PROGRESS] {index}/{len(files)} files")

    totals = {
        key: sum(stats[key] for stats in modules.values())
        for key in EXPECTED_TOTALS
    }

    totals["files"] = len(files)

    rows = []

    fields = [
        "Module",
        "Rust_Files",
        "Unsafe_Functions",
        "Raw_Function_LOC",
        "Unique_Function_LOC",
        "Duplicate_LOC",
        "Files_With_Overlap",
        "Overlap_Pairs",
        "Invalid_Intervals",
    ]

    for module in sorted(modules):
        stats = modules[module]

        rows.append({
            "Module": module,
            "Rust_Files": stats["files"],
            "Unsafe_Functions": stats["functions"],
            "Raw_Function_LOC": stats["raw_loc"],
            "Unique_Function_LOC": stats["unique_loc"],
            "Duplicate_LOC": stats["duplicate_loc"],
            "Files_With_Overlap": stats["overlap_files"],
            "Overlap_Pairs": stats["overlap_pairs"],
            "Invalid_Intervals": stats["invalid"],
        })

    rows.append({
        "Module": "TOTAL",
        "Rust_Files": totals["files"],
        "Unsafe_Functions": totals["functions"],
        "Raw_Function_LOC": totals["raw_loc"],
        "Unique_Function_LOC": totals["unique_loc"],
        "Duplicate_LOC": totals["duplicate_loc"],
        "Files_With_Overlap": totals["overlap_files"],
        "Overlap_Pairs": totals["overlap_pairs"],
        "Invalid_Intervals": totals["invalid"],
    })

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with CSV_OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=fields,
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)

    report = [
        "=" * 70,
        "FULL LIBSTD UNSAFE FUNCTION LOC AUDIT",
        "=" * 70,
        "",
        f"Historical commit: {EXPECTED_COMMIT}",
        f"Rust source directory: {SOURCE_ROOT}",
        "",
    ]

    for key, value in totals.items():
        report.append(f"{key}: {value}")

    report.extend([
        "",
        "OVERLAPPING FILE DETAILS",
        "=" * 70,
    ])

    for filename, count, raw, unique, duplicate, overlaps in overlap_details:
        report.extend([
            "",
            f"FILE: {filename}",
            f"Functions: {count}",
            f"Raw LOC: {raw}",
            f"Unique LOC: {unique}",
            f"Duplicate LOC: {duplicate}",
        ])

        for i, j, start, end in overlaps:
            report.append(
                f"Function {i} and Function {j}: "
                f"{start}-{end} ({end - start + 1} LOC)"
            )

    report.extend([
        "",
        "INVALID INTERVAL DETAILS",
        "=" * 70,
    ])

    for filename, invalid in invalid_details:
        report.append(f"\nFILE: {filename}")
        for item in invalid:
            report.append(str(item))

    report.extend([
        "",
        "=" * 70,
        "EXPECTED BASELINE CHECK",
        "=" * 70,
    ])

    passed = True

    for key, expected in EXPECTED_TOTALS.items():
        actual = totals[key]
        ok = actual == expected

        report.append(
            f"{key}: expected={expected}, actual={actual}, "
            f"status={'PASS' if ok else 'FAIL'}"
        )

        print(
            f"[{'PASS' if ok else 'FAIL'}] "
            f"{key}: expected={expected}, actual={actual}"
        )

        if not ok:
            passed = False

    report.append("")
    report.append(
        "FINAL STATUS: " + ("PASS" if passed else "FAIL")
    )

    REPORT_OUTPUT.write_text(
        "\n".join(report) + "\n",
        encoding="utf-8",
    )

    print("\n========== FINAL TOTALS ==========")

    for key, value in totals.items():
        print(f"{key}: {value}")

    print("\nCSV:", CSV_OUTPUT)
    print("REPORT:", REPORT_OUTPUT)

    if invalid_details:
        raise RuntimeError("Invalid function intervals detected")

    if not passed:
        raise RuntimeError("Full libstd audit differs from expected baseline")

    print("\n[PASS] Full libstd audit completed successfully")


if __name__ == "__main__":
    main()
