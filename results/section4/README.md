# Section 4: Unsafe Rust Usage Reproduction and Extensions

## 1. Overview

This project reproduces and extends the quantitative experiments
in Section 4 of the PLDI 2020 paper:

**Understanding Memory and Thread Safety Practices and Issues
in Real-World Rust Programs**

Original artifact:
https://github.com/system-pclub/rust-study

The objectives of this work are:

1. Reproduce historical unsafe usage statistics.
2. Reproduce the performance experiments comparing safe and unsafe Rust.
3. Improve the efficiency and reliability of the counting pipeline.
4. Investigate limitations in the original extraction methodology.
5. Correct the calculation of source-code interval lengths.
6. Develop lexer-based unsafe code extractors.
7. Audit unsafe function intervals across the complete historical libstd.
8. Identify and quantify overlapping source-code intervals.

This work distinguishes historical reproduction results from
methodological extensions.

## 2. Experimental Environment

| Component | Configuration |
|---|---|
| Operating system | Ubuntu 24.04.5 LTS |
| Execution environment | Windows WSL2 |
| Linux kernel | 6.18.58.1-microsoft-standard-WSL2 |
| Architecture | x86_64 |
| Processor | Intel Core i7-14700HX |
| Logical CPUs | 28 |
| Memory visible to WSL | 7.6 GiB |
| Swap | 2.0 GiB |
| Python | 3.12.3 |
| G++ | 13.3.0 |
| Git | 2.43.0 |
| Rust toolchain | nightly-2019-07-03 |
| Rust compiler | 1.37.0-nightly |
| Cargo | 1.37.0-nightly |

The historical Rust toolchain is used for the original performance
benchmarks. Python and Bash are used for source-code analysis.

The original comment-remover executable was incompatible with Linux.
A Linux-compatible executable was compiled from the supplied C++
source without replacing the original artifact executable.

## 3. Historical Datasets

The datasets are stored under:

    projects/rust-2019-study/

The original artifact is preserved as the original-code Git submodule.

Original artifact commit:

    403b06f30809d10d2bb066d2fbcd33caf3446d17

Historical Rust source commit:

    2975a3c4befa8ad610da2e3c5f5de351d6d70a2b

The application datasets consist of the following historical projects.

| Project | Historical commit |
|---|---|
| rand | 1eef88c78cdef80c6b1675c3553110a5f2a013d8 |
| crossbeam | 0bd562ce1710c58594d57ffa9723298a6df975e9 |
| rust-threadpool | 07d1a5b1b7aaecad8983cd80623f52cbf310ce23 |
| rayon | 003b5e64735a6606c0aa7735cc22f0a259056c2f |
| lazy-static.rs | 88994b26744fac2ceb713a9285985f76195c9c89 |
| servo | 3a33f99cad1e80e1f1a3e12dd98cabd9c40aa246 |
| tikv | 2b0296b7c779afc89c8a0dc64e31a6b41d0d035c |
| parity-ethereum | 04c686766060d1954ba1069d7634e7458053ec43 |
| redox | d68d5890a0079812e49aeacbe76acb49ee5102e1 |
| tock | 10723bd0efac798458ee205b04fe8786e8287cf8 |

Historical revisions are used instead of current project versions
to reduce differences caused by software evolution.

## 4. Reproduction of Unsafe Usage Statistics

### 4.1 Rust Standard Library

The historical counting methodology was applied to libstd,
libcore, and liballoc.

| Library | Unsafe functions | Unsafe regions | Unsafe traits |
|---|---:|---:|---:|
| libstd | 620 | 965 | 2 |
| libcore | 162 | 283 | 9 |
| liballoc | 70 | 333 | 1 |
| Total | 852 | 1581 | 12 |

Comparison with the original paper:

| Metric | Paper | Reproduction | Difference |
|---|---:|---:|---:|
| Unsafe functions | 861 | 852 | -9 |
| Unsafe regions | 1581 | 1581 | 0 |
| Unsafe traits | 12 | 12 | 0 |
| Total | 2454 | 2445 | -9 |

Unsafe region and trait counts exactly match the reported results.

The unsafe function count differs by nine, corresponding to
approximately 1.05% of the original function count.

The discrepancy motivates further investigation of the original
function extraction methodology. The complete cause of the
nine-function difference has not been established.

Result file:

- rust_std_statistics.txt

### 4.2 Application Statistics

Ten historical projects were analyzed.

| Project | Rust files | Unsafe functions | Unsafe regions | Unsafe traits |
|---|---:|---:|---:|---:|
| rand | 103 | 0 | 49 | 0 |
| crossbeam | 104 | 56 | 219 | 0 |
| rust-threadpool | 1 | 0 | 0 | 0 |
| rayon | 167 | 49 | 81 | 1 |
| lazy-static.rs | 10 | 1 | 2 | 0 |
| servo | 1042 | 528 | 1147 | 12 |
| tikv | 399 | 11 | 85 | 0 |
| parity-ethereum | 752 | 4 | 43 | 0 |
| redox (excluding embedded Rust) | 512 | 322 | 715 | 1 |
| tock | 318 | 175 | 366 | 3 |
| Total | 3408 | 1146 | 2707 | 17 |

### 4.3 Redox Scope Sensitivity

The Redox repository contains an embedded historical Rust
source tree. Including this directory substantially changes
the resulting unsafe usage counts.

| Scope | Rust files | Functions | Regions | Traits |
|---|---:|---:|---:|---:|
| Complete Redox | 14018 | 4343 | 4225 | 28 |
| Embedded Rust | 13506 | 4021 | 3510 | 27 |
| Redox excluding embedded Rust | 512 | 322 | 715 | 1 |

The excluded-scope counts were calculated by subtracting
the embedded Rust counts from the complete Redox counts.

Comparison with the original paper:

| Metric | Paper | Including embedded Rust | Excluding embedded Rust |
|---|---:|---:|---:|
| Unsafe functions | 1302 | 5167 | 1146 |
| Unsafe regions | 3665 | 6217 | 2707 |
| Unsafe traits | 23 | 44 | 17 |
| Total | 4990 | 11428 | 3870 |

Neither application scope exactly reproduces the original totals.

The results demonstrate that repository boundaries and embedded
dependencies are important experimental variables.

The precise Redox scope used in the published statistics
has not been independently established.

Both scope variants are retained for transparency.

Result files:

- application_statistics.csv
- application_statistics_full.csv
- application_statistics_excluding_redox_rust.csv
- redox_full_statistics.csv
- redox_rust_statistics.csv
- redox_scope_comparison.csv

## 5. Safe versus Unsafe Performance Experiments

The three original microbenchmarks were executed using
nightly-2019-07-03.

Each benchmark was repeated five times using cargo bench.

### 5.1 Results

All execution times are reported in nanoseconds per iteration.

| Experiment | Mean safe time | Mean unsafe time | Speed ratio | Time reduction |
|---|---:|---:|---:|---:|
| Memory copy | 1815.4 | 1312.6 | 1.38x | 27.70% |
| Array access | 191525.0 | 27776.4 | 6.90x | 85.50% |
| Array offset | 188407.8 | 27376.6 | 6.88x | 85.47% |

Speed ratio:

    mean_safe_time / mean_unsafe_time

Time reduction:

    (1 - mean_unsafe_time / mean_safe_time) * 100%

### 5.2 Comparison with the Paper

The original paper reports a performance advantage for unsafe
memory copying and approximately 4-5x speed ratios for the
array access and pointer traversal experiments.

Our experiments reproduce the direction of these performance
advantages, although the measured magnitudes differ.

Potential contributing factors include processor architecture,
compiler behavior, operating-system configuration, virtualization,
and runtime measurement variability.

These microbenchmarks do not establish that unsafe Rust is
universally faster than safe Rust.

Unsafe operations require programmers to uphold additional
safety preconditions.

Result files:

- mem_copy_repeat5.txt
- array_access_repeat5.txt
- array_offset_repeat5.txt

The array access record was cleaned to remove accidentally
duplicated terminal content. Its original five measurements
were preserved.

## 6. Extension I: Fast Counter Optimization

### 6.1 Motivation

The original counting pipeline performs additional processing
for source-code line statistics even when only unsafe usage
counts are required.

The fast counting path avoids unnecessary unsafe function
interval extraction and total source LOC calculation.

It retains the original counting logic for unsafe functions,
unsafe regions, and unsafe traits.

### 6.2 Reliability Improvements

The counting helpers were also improved to:

- Handle grep's no-match status without treating it as a failure.
- Propagate genuine command execution errors.
- Reject missing or empty input directories.
- Process file names using null-delimited file lists.
- Stop when an individual source file cannot be processed.

### 6.3 Experimental Design

Three projects of different sizes were selected:

- rand: 103 Rust files.
- rayon: 167 Rust files.
- servo: 1042 Rust files.

Each counting method was executed three times per project,
producing 18 benchmark records.

Execution order was alternated to reduce systematic order effects.

The three unsafe usage counts were compared after each round.

### 6.4 Results

| Project | Original mean (s) | Fast mean (s) | Speed ratio | Time reduction | Counts match |
|---|---:|---:|---:|---:|---|
| rand | 3.142000 | 1.658000 | 1.8951x | 47.2311% | PASS |
| rayon | 5.147333 | 2.799667 | 1.8386x | 45.6094% | PASS |
| servo | 33.005333 | 17.368333 | 1.9003x | 47.3772% | PASS |

The fast counter reduced execution time by approximately
45.61-47.38% across the three selected projects.

All three unsafe usage counts matched the historical counter
in every benchmark round.

The optimization is specifically intended for count-only
workloads. It does not provide the complete LOC functionality
of the original counting path.

Implementation:

- scripts/section4_count_helpers.sh
- scripts/benchmark_section4_counters.sh
- scripts/summarize_section4_counters.py

Results:

- counter_benchmark.csv
- counter_benchmark_summary.csv

## 7. Extension II: LOC Calculation Correction

The original sum.py calculates interval length using:

    len(fields[1]) - len(fields[0]) + 1

This expression subtracts the lengths of two strings rather
than the numerical values of their line numbers.

For an inclusive interval from line 10 to line 20:

    Original calculation: 2 - 2 + 1 = 1
    Correct calculation: 20 - 10 + 1 = 11

The corrected implementation converts the endpoints to integers
and calculates:

    end_line - start_line + 1

It also validates the interval format and endpoint ordering.

The original sum.py is retained to preserve the historical
reproduction methodology.

The corrected implementation is provided separately:

- scripts/sum_loc_fixed.py
- scripts/test_sum_loc_fixed.py
- scripts/audit_section4_std_loc.sh

Corrected interval lengths must not be interpreted as unique
source-code coverage when intervals overlap.

### 7.1 Final LOC Audit Results

| Module | Legacy LOC | Region LOC | Function LOC | Corrected Sum | Invalid Regions | Invalid Functions |
|---|---:|---:|---:|---:|---:|---:|
| collections | 76 | 130 | 43 | 173 | 0 | 0 |
| io | 67 | 46 | 79 | 125 | 0 | 0 |
| net | 14 | 8 | 6 | 14 | 0 | 0 |
| os | 26 | 52 | 0 | 52 | 0 | 0 |
| sync | 259 | 670 | 108 | 778 | 0 | 0 |
| sys | 2679 | 3088 | 3399 | 6487 | 1 | 0 |
| thread | 46 | 65 | 100 | 165 | 0 | 0 |
| Total | 3167 | 4059 | 3735 | 7794 | 1 | 0 |

The corrected values are valid interval length sums, not unique source lines.
Overlapping intervals may be counted more than once.

### 7.2 Invalid Interval Case Study

The original extractor produced an invalid interval (0,19) in src/libstd/sys/sgx/abi/reloc.rs.
Exactly one invalid block interval was found across 239 sys Rust files.
The original extractor reported 562 intervals: 561 valid and one invalid.
Both improved block extractors reported 561 intervals.
Invalid intervals are reported separately and excluded from corrected LOC.
The exact internal cause has not been established through execution tracing.

Audit script: scripts/audit_section4_std_loc.sh

Result: results/section4/rust_std_loc_audit.csv

## 8. Extension III: Unsafe Block Extraction

A corrected block extractor and a lexer-based block extractor
were implemented to investigate limitations in the original
unsafe region extraction.

The comparison covers seven selected libstd modules:

    collections, io, net, os, sync, sys, thread

The scope contains 326 Rust source files.

| Module | Original regions | Fixed regions | Lexer regions |
|---|---:|---:|---:|
| collections | 24 | 24 | 24 |
| io | 9 | 9 | 9 |
| net | 4 | 4 | 4 |
| os | 13 | 13 | 13 |
| sync | 112 | 112 | 112 |
| sys | 562 | 561 | 561 |
| thread | 12 | 12 | 12 |
| Total | 736 | 735 | 735 |

Both improved extractors produce identical region counts
for these seven modules.

The one-region difference occurs in the sys module.

Agreement between the improved extractors provides a
consistency check, but does not independently establish
complete semantic correctness.

Implementation:

- scripts/unsafe_block_extractor_fixed.py
- scripts/unsafe_block_extractor_lexer.py
- scripts/audit_section4_std_fixed.py
- scripts/audit_section4_std_lexer.py

Results:

- rust_std_fixed_audit.csv
- rust_std_lexer_audit.csv

## 9. Extension IV: Unsafe Function Lexer

### 9.1 Motivation

The historical function counter uses a line-oriented
regular expression to identify unsafe function declarations.

This approach has limitations when processing:

- Unsafe extern functions.
- Multiline signatures.
- Function declarations without bodies.
- Nested functions.
- Macro-generated function templates.
- Strings and comments containing Rust-like syntax.

A lexer-based extractor was implemented to improve
source-level function recognition and interval extraction.

### 9.2 Seven-Module Comparison

| Module | Original functions | Lexer functions | Difference |
|---|---:|---:|---:|
| collections | 10 | 10 | 0 |
| io | 16 | 16 | 0 |
| net | 2 | 2 | 0 |
| os | 0 | 0 | 0 |
| sync | 13 | 13 | 0 |
| sys | 523 | 536 | +13 |
| thread | 8 | 10 | +2 |
| Total | 572 | 587 | +15 |

The discrepancy analysis identifies 17 lexer-only detections
and two original-grep-only detections in this selected scope.

The resulting net difference is 15.

Implementation:

- scripts/unsafe_fn_extractor_lexer.py
- scripts/test_unsafe_fn_extractor_lexer.py
- scripts/audit_section4_std_functions.py
- scripts/report_section4_function_differences.py

Results:

- rust_std_function_lexer_audit.csv
- function_discrepancy_report.txt

## 10. Extension V: Complete libstd Function Audit

The final audit includes all Rust source files under the
historical libstd directory, including files directly
located in its root.

The earlier audit covered 355 files in 11 subdirectories.
The final audit includes 21 additional root-level files,
giving a total of 376 files.

### 10.1 Function Recognition Comparison

| Method | Detected functions |
|---|---:|
| Original grep | 620 |
| Revised grep | 642 |
| Lexer-based extraction | 640 |

The revised grep recognizes additional unsafe extern
function signatures.

Two revised-grep detections correspond to multiline
trait method declarations without function bodies.

The lexer excludes these declarations.

The lexer counts source-level function definitions and
macro function templates, rather than fully expanded
compiler-level function instances.

### 10.2 Final Audit Results

| Metric | Result |
|---|---:|
| Rust files | 376 |
| Unsafe functions | 640 |
| Raw function LOC | 4895 |
| Unique function LOC | 4855 |
| Duplicate LOC | 40 |
| Files containing overlaps | 6 |
| Overlapping function pairs | 7 |
| Invalid intervals | 0 |

The audit verifies the historical Rust commit and compares
the generated results against the recorded baseline.

All expected baseline checks passed.

These results cover libstd only, not the combined
libstd, libcore, and liballoc scope used in Section 4.1.

Implementation:

- scripts/audit_section4_full_libstd_function_loc.py

Final results:

- full_libstd_function_loc_audit.csv
- full_libstd_function_loc_audit_report.txt

## 11. Extension VI: Function LOC Overlap Analysis

Unsafe function intervals can overlap when functions are nested
or when multiple definitions occupy the same source line.

Simply adding interval lengths can therefore count individual
source lines more than once.

The audit calculates:

    Raw LOC = sum of all inclusive interval lengths

    Unique LOC = length of the union of intervals within each file

    Duplicate LOC = Raw LOC - Unique LOC

Intervals from different files are never merged.

### 11.1 Seven-Module Results

| Metric | Result |
|---|---:|
| Rust files | 326 |
| Unsafe functions | 587 |
| Raw function LOC | 4561 |
| Unique function LOC | 4531 |
| Duplicate LOC | 30 |
| Files containing overlaps | 5 |
| Overlapping function pairs | 6 |
| Invalid intervals | 0 |

### 11.2 Complete libstd Results

| File | Duplicate LOC |
|---|---:|
| sys/redox/fast_thread_local.rs | 10 |
| sys/unix/fast_thread_local.rs | 10 |
| sys/wasm/mod.rs | 1 |
| sys/windows/compat.rs | 4 |
| sys/windows/thread_local.rs | 5 |
| sys_common/thread_local.rs | 10 |
| Total | 40 |

The complete libstd audit reduces the summed function
interval length from 4895 to 4855 unique lines.

Approximately 0.82% of the raw interval LOC is duplicated.

These measurements refer to intervals in the comment-remover
output, rather than a direct count of unsafe operations.

Function interval coverage must not be added directly to
unsafe block coverage without accounting for cross-category
overlap.

Implementation:

- scripts/audit_section4_function_loc_overlap.py
- scripts/audit_section4_full_libstd_function_loc.py

Results:

- rust_std_function_loc_overlap_audit.csv
- rust_std_function_loc_overlap_report.txt
- full_libstd_function_loc_audit.csv
- full_libstd_function_loc_audit_report.txt

## 12. Validation and Testing

The implemented regression tests cover:

- Numerical interval length calculation.
- Empty and multiple-interval inputs.
- Invalid interval handling.
- Ordinary unsafe function definitions.
- Unsafe extern function definitions.
- Multiline signatures.
- Declarations without bodies.
- Function pointer syntax.
- Nested function definitions.
- Macro function templates.
- Raw identifiers.
- Comments and string literals.

Seven LOC tests and thirteen function lexer tests passed,
giving a total of twenty successful unit tests.

Additional validation includes:

- Historical dataset commit verification.
- Count consistency across benchmark methods.
- Invalid interval detection.
- Expected full-libstd baseline verification.
- Git whitespace checks.

Baseline consistency and regression tests do not replace
independent compiler-based validation.

## 13. Reproduction Instructions

### 13.1 Obtain the Repository

Run the following commands in a Linux environment.

    git clone --branch bzq0115-fast-counter --recurse-submodules \
        https://github.com/1240027124-art/CS340-reproduce-rust-study.git

    cd CS340-reproduce-rust-study

    git submodule update --init --recursive

The historical datasets must be placed under:

    projects/rust-2019-study/

Use the revisions listed in Section 3 and the original
artifact's dataset instructions.

The complete clean-environment dataset provisioning workflow
requires separate verification.

### 13.2 Install Dependencies

For Ubuntu:

    sudo apt update
    sudo apt install -y git build-essential python3 curl

Install Rustup if it is not already available, following:

https://rustup.rs/

Install the historical toolchain:

    rustup toolchain install nightly-2019-07-03

### 13.3 Compile the Linux Comment Remover

From the repository root:

    g++ -std=c++11 -O2 \
        comment_remover/comment_remover.cpp \
        -o comment_remover/comment_remover_linux

Verify the historical Rust revision:

    git -C projects/rust-2019-study/rust rev-parse HEAD

Expected revision:

    2975a3c4befa8ad610da2e3c5f5de351d6d70a2b

### 13.4 Reproduce Standard Library Counts

From the repository root:

    source scripts/section4_count_helpers.sh \
        "$PWD/projects/rust-2019-study"

    count_std

Expected total:

    852 1581 12

The output order is functions, regions, and traits.

### 13.5 Reproduce Application Statistics

Run the nine-project counting script:

    bash scripts/run_section4_apps.sh

Redox requires separate counting of the complete repository
and its embedded Rust source tree.

The historical Redox aggregation helper should not be used
without addressing its precomputed-data dependencies.

After generating the two Redox input CSV files, run:

    python3 scripts/summarize_section4_redox.py
    python3 scripts/summarize_section4_apps.py

The existing Redox input CSV files are retained in the
results directory.

### 13.6 Reproduce Performance Benchmarks

From the repository root:

    for experiment in mem-copy array-access array-offset; do
        (
            cd "original-code/section-4-unsafe-usages/section-4-1-reasons-of-usage/$experiment" || exit 1

            for run in 1 2 3 4 5; do
                echo "Run $run"
                cargo +nightly-2019-07-03 bench || exit 1
            done
        ) || break
    done

Performance measurements will vary between environments.

### 13.7 Reproduce Fast Counter Benchmarks

    bash scripts/benchmark_section4_counters.sh
    python3 scripts/summarize_section4_counters.py

### 13.8 Run Regression Tests

    python3 -m unittest discover -s scripts -p 'test_*.py' -v

Expected result: twenty tests pass.

### 13.9 Reproduce LOC and Lexer Audits

Run these commands sequentially from the repository root:

    bash scripts/audit_section4_std_loc.sh

    python3 scripts/audit_section4_std_fixed.py

    python3 scripts/audit_section4_std_lexer.py

    python3 scripts/audit_section4_std_functions.py

    python3 scripts/report_section4_function_differences.py

    python3 scripts/audit_section4_function_loc_overlap.py

    python3 scripts/audit_section4_full_libstd_function_loc.py

The final full-libstd audit should report:

    files: 376
    functions: 640
    raw_loc: 4895
    unique_loc: 4855
    duplicate_loc: 40
    overlap_files: 6
    overlap_pairs: 7
    invalid: 0

### 13.10 Execution Notes

Run the counting scripts sequentially.

The historical counting helpers share temporary files,
including tmp and several unsafe_*.info files.

Concurrent execution in the same working directory
may interfere with intermediate results.

Some reproduction scripts overwrite existing result files.
Preserve the committed results before running new measurements
if a historical comparison is required.


### 13.11 Automated Environment and Dataset Setup

The Section 4 environment can be provisioned using:

    bash scripts/setup_section4_env.sh

Historical dataset repositories and commit hashes
are recorded in scripts/section4_datasets.csv.

Download and verify the historical datasets using:

    bash scripts/setup_section4_datasets.sh

Reproduce the nine application statistics using:

    bash scripts/run_section4_apps.sh

Reproduce both Redox scopes using:

    bash scripts/run_section4_redox.sh

Generate the combined application summaries using:

    python3 scripts/summarize_section4_apps.py

The setup scripts target Ubuntu-compatible Linux
environments, including WSL2.

Historical repository availability and submodule
access depend on external Git hosting services.

The setup and Redox runner scripts have passed
shell syntax checks. Full clean-environment
execution remains to be validated.

## 14. Result File Index

| File | Description |
|---|---|
| rust_std_statistics.txt | Historical standard library counts |
| rust_std_module_statistics.txt | Seven-module historical statistics |
| application_statistics.csv | Nine-project baseline |
| application_statistics_full.csv | Ten-project statistics including embedded Rust |
| application_statistics_excluding_redox_rust.csv | Ten-project statistics excluding embedded Rust |
| redox_full_statistics.csv | Complete Redox statistics |
| redox_rust_statistics.csv | Embedded Rust statistics |
| redox_scope_comparison.csv | Redox scope comparison |
| mem_copy_repeat5.txt | Five memory-copy measurements |
| array_access_repeat5.txt | Five array-access measurements |
| array_offset_repeat5.txt | Five pointer-traversal measurements |
| counter_benchmark.csv | Eighteen counter benchmark records |
| counter_benchmark_summary.csv | Counter performance summary |
| rust_std_fixed_audit.csv | Corrected unsafe block extraction |
| rust_std_lexer_audit.csv | Lexer-based unsafe block extraction |
| rust_std_function_lexer_audit.csv | Seven-module function comparison |
| function_discrepancy_report.txt | Function detection discrepancies |
| rust_std_function_loc_overlap_audit.csv | Seven-module overlap statistics |
| rust_std_function_loc_overlap_report.txt | Seven-module overlap details |
| full_libstd_function_loc_audit.csv | Final complete libstd audit |
| full_libstd_function_loc_audit_report.txt | Final audit and validation report |

Historical results retained for research provenance:

- rust_std_full_lexer_audit.csv
- rust_std_full_lexer_audit_report.txt

These historical files contain the earlier 355-file audit
and are superseded by the final 376-file audit.

They must not be used as the final full-libstd baseline.

## 15. Limitations

1. The application statistics do not exactly match the
   published totals.

2. The original Redox dataset scope has not been fully
   established.

3. The nine-function discrepancy in the combined historical
   standard library remains unresolved.

4. The final function lexer audit covers libstd, rather than
   the entire combined Rust standard library.

5. The lexer is a source-level analysis tool, not a complete
   Rust compiler parser or semantic analyzer.

6. Macro templates are counted without macro expansion.
   Conditional compilation is not evaluated.

7. The original comment remover may affect source-code
   interpretation and line numbering.

8. LOC intervals measure source-code coverage rather than
   the number of individual unsafe operations.

9. Fast counter performance is measured for count-only
   workloads, not equivalent full LOC functionality.

10. Performance results are environment-dependent and
    should not be generalized to all Rust applications.

11. The original paper's qualitative manual labeling studies,
    unsafe removal analysis, and interior unsafe encapsulation
    studies were not independently reproduced in this work.

12. Independent validation was completed in a separate
    repository clone using the historical datasets. A fully
    automated reproduction from a newly provisioned system,
    including all remote dataset downloads, remains unverified.

## Independent Reproduction Validation

The principal automated results were independently validated
in a separate repository clone at commit 26ff06d.

- All 11 historical dataset revisions were verified.
- All nine application project statistics were reproduced.
- Both Redox dataset scopes were reproduced.
- All 20 Python unit tests passed.
- The original comment remover output matched its reference
  fixture exactly.
- The original extraction tools returned 15 unsafe block
  intervals and 4 unsafe function intervals on their fixtures.
- The seven-module LOC audit reproduced the committed CSV
  exactly, including the detection of one invalid region
  interval.
- The full libstd function LOC audit reproduced all eight
  expected metrics and matched the committed CSV exactly.

These checks establish reproducibility of the evaluated
outputs, rather than universal correctness of the parsers.


## 16. Conclusion

This work reproduces the principal automated quantitative
experiments in Section 4 and investigates discrepancies
between the historical artifact and the observed results.

The unsafe region and trait counts for the combined standard
library exactly match the original paper, while the function
count differs slightly.

The performance benchmarks reproduce the advantages of unsafe
operations in the selected microbenchmarks.

The fast counting implementation achieves approximately
1.84-1.90x speed ratios while preserving the three historical
unsafe usage counts in the evaluated workloads.

The methodological extensions identify limitations in the
original interval calculation and function extraction methods.

The final source-level audit identifies 640 unsafe function
definitions or templates across 376 historical libstd files,
with 4895 raw function LOC and 4855 unique function LOC.

Overall, the results highlight the importance of dataset
scope, extraction methodology, reproducibility, and careful
interpretation of empirical software engineering measurements.

## References

- Understanding Memory and Thread Safety Practices and Issues
  in Real-World Rust Programs, PLDI 2020.
- Original artifact: https://github.com/system-pclub/rust-study
- Historical Rust source: https://github.com/rust-lang/rust
- Original artifact documentation in the repository root.
