"""Compare base and head benchmark results measured on the same runners.

Every benchmark attempt runs on its own runner and measures the base and the head commit
alternately (see ``run_paired_benchmarks.sh``). Absolute times differ a lot between
GitHub runners, so this script only compares base and head within one attempt and then
combines the attempts:

* per attempt, the change is ``median(head rounds) / median(base rounds) - 1``;
* the reported change is the median of the attempt changes;
* a benchmark regressed only if the change is beyond the threshold in every attempt.

Input layout (one directory per attempt, as written by ``actions/download-artifact``)::

    <input-dir>/<attempt>/base-1.json
    <input-dir>/<attempt>/head-1.json
    ...
"""

from __future__ import annotations

import argparse
import statistics
from dataclasses import dataclass
from pathlib import Path

from compare_benchmarks import Benchmark, extract_benchmarks


@dataclass(frozen=True)
class PairedComparison:
    """Base/head comparison of one benchmark over all attempts.

    Attributes:
        name (str): Benchmark name.
        base (float): Median base value over all attempts and rounds.
        head (float): Median head value over all attempts and rounds.
        unit (str): Display unit.
        attempt_changes (list[float]): Change in percent per attempt.
        regressed (bool): Whether every attempt is slower than the threshold allows.
        improved (bool): Whether every attempt is faster than the threshold.
    """

    name: str
    base: float
    head: float
    unit: str
    attempt_changes: list[float]
    regressed: bool
    improved: bool

    @property
    def change(self) -> float:
        """float: Median change in percent over all attempts."""
        return statistics.median(self.attempt_changes)


def _read_side(attempt_dir: Path, side: str) -> dict[str, list[Benchmark]]:
    """Read all rounds of one side of one attempt.

    Args:
        attempt_dir (Path): Directory of one attempt.
        side (str): ``"base"`` or ``"head"``.

    Returns:
        dict[str, list[Benchmark]]: Benchmarks grouped by name, one entry per round.
    """
    rounds: dict[str, list[Benchmark]] = {}
    for path in sorted(attempt_dir.glob(f"{side}-*.json")):
        for name, benchmark in extract_benchmarks(path).items():
            rounds.setdefault(name, []).append(benchmark)
    return rounds


def compare_attempts(
    attempt_dirs: list[Path], threshold_percent: float
) -> tuple[list[PairedComparison], list[str]]:
    """Compare base and head within each attempt and combine the attempts.

    Args:
        attempt_dirs (list[Path]): One directory per attempt.
        threshold_percent (float): Change in percent that counts as a regression.

    Returns:
        tuple[list[PairedComparison], list[str]]: Comparisons, and the names of head
        benchmarks without base results (new benchmarks).
    """
    changes: dict[str, list[float]] = {}
    base_values: dict[str, list[float]] = {}
    head_values: dict[str, list[float]] = {}
    units: dict[str, str] = {}
    head_only: set[str] = set()

    for attempt_dir in attempt_dirs:
        base = _read_side(attempt_dir, "base")
        head = _read_side(attempt_dir, "head")
        for name, head_rounds in head.items():
            units[name] = head_rounds[0].unit
            base_rounds = base.get(name)
            if not base_rounds:
                head_only.add(name)
                continue
            base_median = statistics.median(b.value for b in base_rounds)
            head_median = statistics.median(b.value for b in head_rounds)
            if base_median <= 0:
                continue
            changes.setdefault(name, []).append((head_median / base_median - 1) * 100)
            base_values.setdefault(name, []).extend(b.value for b in base_rounds)
            head_values.setdefault(name, []).extend(b.value for b in head_rounds)

    comparisons = []
    for name in sorted(changes):
        attempt_changes = changes[name]
        comparisons.append(
            PairedComparison(
                name=name,
                base=statistics.median(base_values[name]),
                head=statistics.median(head_values[name]),
                unit=units.get(name, ""),
                attempt_changes=attempt_changes,
                regressed=all(change >= threshold_percent for change in attempt_changes),
                improved=all(change <= -threshold_percent for change in attempt_changes),
            )
        )
    return comparisons, sorted(head_only - set(changes))


def _status(comparison: PairedComparison) -> str:
    if comparison.regressed:
        return ":red_circle: slower"
    if comparison.improved:
        return ":green_circle: faster"
    return "ok"


def write_summary(
    path: Path,
    comparisons: list[PairedComparison],
    new_benchmarks: list[str],
    threshold_percent: float,
    base_sha: str,
    head_sha: str,
) -> None:
    """Write the Markdown summary used for the job summary and the PR comment.

    Args:
        path (Path): Output file.
        comparisons (list[PairedComparison]): Comparisons to list.
        new_benchmarks (list[str]): Head benchmarks without base results.
        threshold_percent (float): Threshold in percent.
        base_sha (str): Base commit.
        head_sha (str): Head commit.
    """
    regressions = [c for c in comparisons if c.regressed]
    improvements = [c for c in comparisons if c.improved]
    attempts = max((len(c.attempt_changes) for c in comparisons), default=0)

    lines = [
        "<!-- bw-benchmark-comment -->",
        "## Benchmark comparison",
        "",
        f"Base `{base_sha[:10]}` and head `{head_sha[:10]}` were measured alternately on the "
        f"same runner, on {attempts} runner(s). A benchmark is flagged only when it is more "
        f"than {threshold_percent:g}% slower (or faster) on every runner.",
        "",
        f"Result: {len(regressions)} slower, {len(improvements)} faster.",
        "",
        "| Benchmark | Base | Head | Change | Per runner | Status |",
        "| --- | ---: | ---: | ---: | --- | --- |",
    ]
    for c in comparisons:
        per_runner = ", ".join(f"{change:+.1f}%" for change in c.attempt_changes)
        lines.append(
            f"| {c.name} | {c.base:.4g} {c.unit} | {c.head:.4g} {c.unit} | "
            f"{c.change:+.1f}% | {per_runner} | {_status(c)} |"
        )
    if new_benchmarks:
        lines.extend(["", "New benchmarks without a base result:"])
        lines.extend(f"- `{name}`" for name in new_benchmarks)
    if regressions:
        lines.extend(
            [
                "",
                "To measure again, use *Re-run all jobs*: *Re-run failed jobs* only repeats "
                "this comparison on the same timings.",
            ]
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    """Run the command line interface.

    Returns:
        int: ``1`` if a benchmark regressed, otherwise ``0``.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    parser.add_argument("--threshold-percent", required=True, type=float)
    parser.add_argument("--base-sha", default="")
    parser.add_argument("--head-sha", default="")
    args = parser.parse_args()

    attempt_dirs = sorted(
        path for path in args.input_dir.iterdir() if path.is_dir() and any(path.glob("*.json"))
    )
    if not attempt_dirs:
        raise ValueError(f"No benchmark attempts found in {args.input_dir}")

    comparisons, new_benchmarks = compare_attempts(attempt_dirs, args.threshold_percent)
    write_summary(
        args.summary,
        comparisons,
        new_benchmarks,
        args.threshold_percent,
        args.base_sha,
        args.head_sha,
    )
    return 1 if any(c.regressed for c in comparisons) else 0


if __name__ == "__main__":
    raise SystemExit(main())
