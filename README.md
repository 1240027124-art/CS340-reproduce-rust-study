# CS340 Operating Systems - Research Paper Replication

## 1. Project Overview
This repository contains the artifact and reproduction scripts for the PLDI 2020 paper:
**Understanding Memory and Thread Safety Practices and Issues in Real-World Rust Programs**

**Original Repository:** [https://github.com/system-pclub/rust-study](https://github.com/system-pclub/rust-study)
**Original Commit Used:** `403b06f` (included as a git submodule in `original-code/`)

**Our Group's Reproduction Goals:**

1. **Section 4:** Reproduce historical unsafe usage statistics and Safe vs. Unsafe performance experiments.
2. **Section 7:** Demonstrate Use-After-Free detection using Miri as a modern dynamic-analysis alternative to the original static detector.
3. **Section 4 Extensions:** Optimize the counting pipeline, correct LOC calculations, develop lexer-based extractors, and analyze overlapping source-code intervals.
4. **Section 7 Extension:** Investigate Data Race detection using a custom multi-threaded Rust program.

## 2. Environment Setup
To ensure reproducibility, we provide a setup script to configure the environment.
- **Section 4 OS:** Ubuntu 24.04.5 LTS (WSL2)
- **Section 7 OS:** Ubuntu 20.04.6 LTS (Focal Fossa)
- **Section 4 Python:** Python 3.12.3
- **Section 4 Compiler:** GCC 13.3.0
- **Historical Rust Toolchain:** nightly-2019-07-03 (Section 4 benchmarks)
- **Rust Toolchain (Stable):** rustc 1.100.0 (Pinned via `rust-toolchain.toml`)
- **Rust Toolchain (Nightly for Miri):** nightly-2026-11-19 (Required for the UAF demo)

For Section 7 and the Miri demonstrations, run the following setup script. Section 4 uses the separate setup scripts described in Part A.
```bash
chmod +x setup_env.sh
./setup_env.sh
```

## 3. How to Run
### Part A: Reproducing Unsafe Usages (Section 4)

Tested on Ubuntu 24.04.5 LTS (WSL2), Python 3.12.3,
GCC 13.3.0 and Rust nightly-2019-07-03.

Run from the repository root:

```bash
bash scripts/setup_section4_env.sh
bash scripts/setup_section4_datasets.sh
bash scripts/run_section4_apps.sh
bash scripts/run_section4_redox.sh
python3 scripts/summarize_section4_redox.py
python3 scripts/summarize_section4_apps.py
```

For performance benchmarks, extensions, validation and
complete reproduction instructions, see the
[Section 4 detailed README](results/section4/README.md).

### Part B: Running the UAF Demo (Section 7)

Instead of the original static detector, we reproduced the Use-After-Free detection using **Miri**, the official Rust interpreter for detecting undefined behavior.

To reproduce the UAF detection, run the following commands:
```bash
# 1. Enter the demo directory
cd bugs/uaf/uaf_demo

# 2. (Optional) Ensure the Miri component is installed
rustup component add miri --toolchain nightly-2026-11-19

# 3. Run Miri to detect the Use-After-Free bug
cargo +nightly-2026-11-19 miri run
```
(Note: Miri requires a nightly Rust toolchain. The specific nightly version used here is 2026-11-19).

## 4. Expected Outputs
All raw logs and results from our experiments are saved in the `results/` directory (or specific project directories).

### Part A Output: Section 4

#### A1. Unsafe Usage Statistics

| Dataset Scope | Unsafe Functions | Unsafe Regions | Unsafe Traits |
|---|---:|---:|---:|
| Original paper: applications and libraries | 1302 | 3665 | 23 |
| Reproduction: excluding embedded Rust in Redox | 1146 | 2707 | 17 |
| Reproduction: full Redox repository | 5167 | 6217 | 44 |
| Original paper: Rust standard libraries | 861 | 1581 | 12 |
| Reproduction: Rust standard libraries | 852 | 1581 | 12 |

All ten historical projects were analyzed. Two Redox scopes
are reported because embedded Rust affects the totals.
The standard library region and trait counts match the paper,
while the function count differs by nine.

#### A2. Safe vs. Unsafe Performance

| Benchmark | Safe (ns/iter) | Unsafe (ns/iter) | Speedup | Time Reduction |
|---|---:|---:|---:|---:|
| Memory Copy | 1815.4 | 1312.6 | 1.38x | 27.70% |
| Array Access | 191525 | 27776.4 | 6.90x | 85.50% |
| Array Offset | 188407.8 | 27376.6 | 6.88x | 85.47% |

Each benchmark was repeated five times. These results show
performance benefits in selected workloads, not universal
speedups for all Rust programs.


#### A3. Extension: Fast Counter Optimization

| Project | Original Mean (s) | Fast Mean (s) | Speedup | Counts Match |
|---|---:|---:|---:|---|
| rand | 3.142 | 1.658 | 1.90x | PASS |
| rayon | 5.147 | 2.800 | 1.84x | PASS |
| servo | 33.005 | 17.368 | 1.90x | PASS |

Each method was tested three times per project.
The optimized count-only pipeline reduced execution time
by 45.61%-47.38% while preserving unsafe usage counts.

#### A4. Extension: LOC Correction and Lexer-Based Analysis

We corrected the original numerical interval calculation
and developed lexer-based extraction methods.

| Full libstd Audit Metric | Result |
|---|---:|
| Rust source files | 376 |
| Unsafe function definitions or templates | 640 |
| Raw function LOC | 4895 |
| Unique function LOC | 4855 |
| Duplicate LOC | 40 |
| Files with overlapping intervals | 6 |
| Overlap pairs | 7 |
| Invalid function intervals | 0 |

The separate legacy LOC audit detected one invalid region
interval. The lexer is not a complete Rust compiler parser.

#### A5. Independent Reproduction Validation

All 11 historical dataset revisions were verified.
All 20 Python unit tests passed. Application statistics,
both Redox scopes and LOC audits were reproduced in a
separate repository clone.

Fully automated provisioning on a new system remains unverified.

- [Detailed Section 4 results](results/section4/README.md)
- [Independent validation logs](results/section4/validation/)

#### A6. Experimental Output Screenshots

Screenshots of the recorded experimental results and validation outputs.

<details>
<summary>Unsafe Usage Statistics</summary>

![Unsafe Usage Statistics](results/section4/screenshots/01_unsafe_usage_statistics.png)

</details>

<details>
<summary>Rust Standard Library Statistics</summary>

![Rust Standard Library Statistics](results/section4/screenshots/02_rust_std_statistics.png)

</details>

<details>
<summary>Memory Copy and Array Access</summary>

![Memory Copy and Array Access](results/section4/screenshots/03a_memory_copy_array_access.png)

</details>

<details>
<summary>Array Offset</summary>

![Array Offset](results/section4/screenshots/03b_array_offset.png)

</details>

<details>
<summary>Fast Counter Extension</summary>

![Fast Counter Extension](results/section4/screenshots/04_fast_counter_extension.png)

</details>

<details>
<summary>LOC Correction</summary>

![LOC Correction](results/section4/screenshots/05_loc_correction.png)

</details>

<details>
<summary>Full libstd Audit</summary>

![Full libstd Audit](results/section4/screenshots/06_full_libstd_audit.png)

</details>

<details>
<summary>Independent Validation</summary>

![Independent Validation](results/section4/screenshots/07_independent_validation.png)

</details>

### Part B Output:

When running the Miri command, the terminal will output an Undefined Behavior (UB) error indicating that a pointer is being dereferenced after its memory has been freed.

The output will look similar to this:
```text
2 |     let a = Box::new(100);
  |             ^^^^^^^^^^^^^^
help: alloc307 was deallocated here:
 --> src/main.rs:5:33
5 |     let _ = Box::from_raw(p);

error: aborting due to 1 previous error
Command exited with non-zero status 1
Command being timed: "cargo +nightly-2026-11-19 miri run"
(Followed by system time and memory usage statistics)
```
We have provided a screenshot of our successful run at `bugs/uaf/miri_output.png`.

## 5. Deviations from the Original Paper
To adapt the 2020 PLDI paper's artifact to modern environments, we made the following deviations.

| Item | Original Paper Setting | Our Setting | Reason for Deviation |
| :--- | :--- | :--- | :--- |
| **OS / Environment** | Original VirtualBox VM | Ubuntu 24.04.5 WSL2 / Ubuntu 20.04.6 LTS | Modern environment compatibility. |
| **Rust Version** | Historical Rust toolchain | nightly-2019-07-03 / stable 1.100.0 / nightly-2026-11-19 | Historical benchmarks and modern Miri support. |
| **UAF Detection Tool** | Original static detector built by authors | **Miri** (Dynamic interpreter) | The original static detector had strict dependencies on old compiler versions. We used Miri as an alternative to demonstrate UAF detection effectively. |
| **Project Scale** | 5 OS/Applications, 5 libraries | Section 4: all ten historical projects | Two Redox scopes were evaluated separately. |
| **Experiment Scope** | Original Section 4 and Section 7 experiments | Automated Section 4 experiments and Miri-based demonstrations | Manual labeling studies were not independently reproduced. |

## 6. Group Contributions

- **[Zhang Airan] [1240034584]**: Project management, README documentation, environment setup, Part B (Miri UAF demo execution), and Extension (Data Race detection).
- **[Bu Ziqian] [1240026374]**: Section 4 reproduction, historical dataset preparation, unsafe usage statistics, Safe vs. Unsafe performance benchmarks, Fast Counter optimization, LOC correction, lexer-based extraction, full libstd audit, interval overlap analysis, regression testing, independent reproduction validation, and Section 4 documentation.
- **[Wang Yuhan] [1240027124]**: Assistance Part B, literature review, visual design, and presentation slide preparation.
- **[Zhu Linye] [1240022621]**: Critical analysis of limitations and final report writing.

## 7. Licenses and Acknowledgments
This project reuses the code and dataset from the original authors. The original code is licensed under the MIT License and Apache License 2.0 (see `LICENSE-MIT` and `LICENSE-APACHE` in this repository).
We acknowledge the authors of the PLDI 2020 paper for providing the dataset and the original bug detectors.

## 8. Extension Experiment (Beyond the Paper)
To extend the original paper's work, we explored whether dynamic detection tools could catch **concurrency bugs** (which cause severe system crashes). We created a multi-threaded Rust program (`bugs/race_demo/`) that intentionally performs non-atomic reads and writes via raw pointers.

To run the extension experiment:
```bash
cd bugs/race_demo
cargo +nightly-2026-11-19 miri run
```
**Expected Output:**
Miri successfully detected the Data Race and aborted with the following error:
`error: Undefined Behavior: Data race detected between (1) non-atomic read on thread 'unnamed-1' and (2) non-atomic write on thread 'unnamed-2'`

*(Screenshot available at `bugs/race_demo/race_output.png`)*
