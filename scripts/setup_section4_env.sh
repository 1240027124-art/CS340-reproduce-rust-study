#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "===== System dependencies ====="

sudo apt-get update
sudo apt-get install -y build-essential curl git python3

echo "===== Rust toolchain ====="

if ! command -v rustup >/dev/null 2>&1; then
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs |
        sh -s -- -y
fi

source "$HOME/.cargo/env"

rustup toolchain install nightly-2019-07-03

echo "===== Original artifact ====="

git submodule update --init original-code

echo "===== Linux comment remover ====="

g++ -std=c++11 -O2 \
    comment_remover/comment_remover.cpp \
    -o comment_remover/comment_remover_linux

echo "===== Verify environment ====="

python3 --version
g++ --version
rustc +nightly-2019-07-03 --version
cargo +nightly-2019-07-03 --version

echo "===== SECTION 4 ENVIRONMENT READY ====="
