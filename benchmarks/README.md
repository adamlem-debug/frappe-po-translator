# Benchmarks

`benchmark_core.py` measures deterministic local operations:

- validation-pipeline latency
- exact SQLite translation-memory lookup
- PO statistics over a synthetic file
- full read-only PO validation

It does **not** call OpenAI and does not benchmark translation quality,
network latency, or provider throughput.

## Run

```bash
python benchmarks/benchmark_core.py
```

Choose a larger file and more repetitions:

```bash
python benchmarks/benchmark_core.py --entries 10000 --repetitions 10
```

## Interpreting results

The numbers are machine-specific. Use them to compare two commits on the same
machine rather than as universal performance guarantees.

Before comparing commits:

1. use the same Python version;
2. close unrelated heavy applications;
3. use the same `--entries` and `--repetitions`;
4. run the script more than once;
5. compare medians, not only a single run.

No benchmark numbers are committed as product claims because filesystem,
SQLite, Python, and CPU performance vary substantially across systems.
