"""Deterministic micro-benchmarks for po-localizer core operations.

This script does not call OpenAI and does not measure network performance.
Results are intended for regression comparison on the same machine.
"""

from __future__ import annotations

import argparse
import statistics
import tempfile
import time
from pathlib import Path

import polib

from po_localizer.check import POChecker
from po_localizer.memory import TranslationMemory
from po_localizer.stats import POStatisticsAnalyzer
from po_localizer.validators import ValidationPipeline


def measure(function, repetitions: int) -> tuple[float, float]:
    samples = []

    for _ in range(repetitions):
        started = time.perf_counter()
        function()
        samples.append(time.perf_counter() - started)

    return statistics.mean(samples), statistics.median(samples)


def build_po(path: Path, entries: int) -> None:
    po = polib.POFile()
    po.metadata = {
        "Language": "cs",
        "Content-Type": "text/plain; charset=UTF-8",
    }

    for index in range(entries):
        po.append(
            polib.POEntry(
                msgid=f"Open item {{item_{index}}} at https://example.com/{index}",
                msgstr=f"Otevřít položku {{item_{index}}} na https://example.com/{index}",
            )
        )

    po.save(str(path))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--entries", type=int, default=5_000)
    parser.add_argument("--repetitions", type=int, default=5)
    args = parser.parse_args()

    if args.entries <= 0:
        raise SystemExit("--entries must be greater than zero")

    if args.repetitions <= 0:
        raise SystemExit("--repetitions must be greater than zero")

    pipeline = ValidationPipeline()
    source = "Open {item} at https://example.com using $HOME."
    target = "Otevřít {item} na https://example.com pomocí $HOME."

    validator_mean, validator_median = measure(
        lambda: pipeline.validate(source, target),
        args.repetitions * 1_000,
    )

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        po_path = root / "benchmark.po"
        database_path = root / "memory.db"

        build_po(po_path, args.entries)

        memory = TranslationMemory(
            path=database_path,
            legacy_json_path=None,
        )

        for index in range(args.entries):
            memory.set(f"Source {index}", f"Target {index}")

        memory_mean, memory_median = measure(
            lambda: memory.get(f"Source {args.entries // 2}"),
            args.repetitions * 1_000,
        )

        stats_mean, stats_median = measure(
            lambda: POStatisticsAnalyzer().analyze(po_path),
            args.repetitions,
        )

        check_mean, check_median = measure(
            lambda: POChecker().check(po_path),
            args.repetitions,
        )

    print("po-localizer deterministic benchmark")
    print(f"Entries: {args.entries:,}")
    print(f"Repetitions: {args.repetitions}")
    print()
    print("Operation                         mean       median")
    print("--------------------------------------------------")
    print(
        f"Validation pipeline           {validator_mean * 1_000:8.3f} ms"
        f"  {validator_median * 1_000:8.3f} ms"
    )
    print(
        f"SQLite exact lookup           {memory_mean * 1_000:8.3f} ms"
        f"  {memory_median * 1_000:8.3f} ms"
    )
    print(
        f"PO statistics ({args.entries:,})       {stats_mean:8.3f} s"
        f"  {stats_median:8.3f} s"
    )
    print(
        f"PO validation ({args.entries:,})       {check_mean:8.3f} s"
        f"  {check_median:8.3f} s"
    )


if __name__ == "__main__":
    main()
