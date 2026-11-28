#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

ROOT="$PWD/projects/rust-2019-study"
MANIFEST="scripts/section4_datasets.csv"

mkdir -p "$ROOT"

while IFS=, read -r name url commit; do
    if [ "$name" = "Project" ]; then
        continue
    fi

    target="$ROOT/$name"

    echo "===== $name ====="

    if [ ! -e "$target" ]; then
        git init "$target"
        git -C "$target" remote add origin "$url"
        git -C "$target" fetch --depth 1 origin "$commit"
        git -C "$target" checkout --detach FETCH_HEAD
    fi

    actual=$(git -C "$target" rev-parse HEAD)

    if [ "$actual" != "$commit" ]; then
        echo "[ERROR] Dataset version mismatch: $name"
        exit 1
    fi

    if [ "$name" = "redox" ]; then
        git -C "$target" submodule update --init --recursive
    fi

    echo "[PASS] $name: $actual"

done < "$MANIFEST"

echo "===== ALL DATASETS VERIFIED ====="
