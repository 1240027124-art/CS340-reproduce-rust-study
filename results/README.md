# Experimental Results & Traceability Index

This directory serves as the central index for all raw data, logs, and evidence generated during our reproduction.

## 1. Section 7: Bug Detection (UAF & Data Race)

- **Original Static Detector Failure:** 
  - **Evidence:** `results/original_detector_fail_log.txt`
  - **Description:** Proves that the original artifact from the paper fails to compile/run due to hardcoded `aarch64` targets, missing `python3`, and obsolete `nightly-2019-08-08` toolchains.

- **Alternative Verification (Miri) - UAF Detection:**
  - **Evidence:** `bugs/uaf/miri_output.png`
  - **Description:** Miri successfully detected the Use-After-Free bug, aborting execution with a "memory access failed: alloc288 has been freed" error. 
  - **Limitation:** This is a proof-of-concept demo, not a full reproduction of the paper's static analysis scale.

- **Extension Experiment - Data Race Detection:**
  - **Evidence:** `bugs/race_demo/race_output.png`
  - **Description:** Miri successfully caught the data race between non-atomic read and write operations (`src/main.rs:19:17`). 
  - **Claim Interpretation:** Shows Miri's capability in detecting concurrency issues beyond the paper's original UAF scope.

## 2. Section 4: Unsafe Usage Statistics
*(这里留给负责 Section 4 的同学填，比如：Data saved at `results/section4_data.csv`. Scripts at `unsafe_block_extractor/`)*
