#!/usr/bin/env bash

# Run the benchmark suite for the base and the head checkout on this runner, in the order
# base, head, head, base, base, head, ... so that both sides see the same machine, and
# neither side always runs first or last.
#
# Environment:
#   BENCHMARK_BASE_DIR      base checkout (required)
#   BENCHMARK_BASE_PYTHON   Python of the base environment (required)
#   BENCHMARK_HEAD_PYTHON   Python of the head environment (default: python on PATH)
#   BENCHMARK_PAIR_DIR      where base-<round>.json and head-<round>.json are written
#   BENCHMARK_PAIR_ROUNDS   number of base/head rounds (default: 2)

set -euo pipefail

head_dir="$PWD"
base_dir="$(cd "${BENCHMARK_BASE_DIR:?}" && pwd)"
base_python="${BENCHMARK_BASE_PYTHON:?}"
head_python="${BENCHMARK_HEAD_PYTHON:-$(command -v python)}"
pair_dir="${BENCHMARK_PAIR_DIR:-benchmark-results/pair}"
rounds="${BENCHMARK_PAIR_ROUNDS:-2}"

mkdir -p "$pair_dir"
pair_dir="$(cd "$pair_dir" && pwd)"

run_side() {
  local side="$1" round="$2" dir python work_dir
  if [ "$side" = "base" ]; then
    dir="$base_dir"
    python="$base_python"
  else
    dir="$head_dir"
    python="$head_python"
  fi
  work_dir="$pair_dir/work/$side-$round"
  echo "::group::Benchmarks for $side, round $round"
  (
    cd "$dir"
    export PATH="$(dirname "$python"):$PATH"
    export BENCHMARK_JSON="$work_dir/result.json"
    if [ "$side" = "base" ]; then
      export BENCHMARK_ALLOW_FAILURES=1
    fi
    bash .github/scripts/run_benchmarks.sh
  )
  cp "$work_dir/result.json" "$pair_dir/$side-$round.json"
  echo "::endgroup::"
}

for round in $(seq 1 "$rounds"); do
  if [ $((round % 2)) -eq 1 ]; then
    run_side base "$round"
    run_side head "$round"
  else
    run_side head "$round"
    run_side base "$round"
  fi
done

rm -rf "$pair_dir/work"
