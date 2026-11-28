#!/usr/bin/env bash

cd "$(dirname "$0")/.." || exit 1

source scripts/section4_count_helpers.sh \
    "$PWD/projects/rust-2019-study"

mkdir -p results/section4

run_scope() {
    local label="$1"
    local target="$2"
    local output="$3"
    local files start end elapsed row

    echo "===== Counting: $label ====="

    if [ ! -d "$target" ]; then
        echo "[ERROR] Dataset missing: $target" >&2
        return 1
    fi

    files=$(find "$target" -type f -name '*.rs' | wc -l)

    if [ "$files" -eq 0 ]; then
        echo "[ERROR] No Rust files: $target" >&2
        return 1
    fi

    g_reset
    reset

    start=$(date +%s.%N)

    count_dir_fast "$target" || return 1

    end=$(date +%s.%N)

    elapsed=$(awk -v s="$start" -v e="$end" \
        'BEGIN {printf "%.3f", e-s}')

    row="$label,$files,$unsafe_fn_num,$unsafe_region_num,$unsafe_trait_num,$elapsed"

    {
        echo "Project,Rust_Files,Unsafe_Functions,Unsafe_Regions,Unsafe_Traits,Elapsed_Seconds"
        echo "$row"
    } > "$output"

    echo "$row"
    echo "[DONE] $label"
}

run_scope \
    redox-full \
    "$count_dir/redox" \
    results/section4/redox_full_statistics.csv || exit 1

run_scope \
    redox-rust \
    "$count_dir/redox/rust" \
    results/section4/redox_rust_statistics.csv || exit 1

python3 scripts/summarize_section4_redox.py || exit 1

echo "===== REDOX AUDIT COMPLETE ====="
