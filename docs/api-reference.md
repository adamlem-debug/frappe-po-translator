# Internal API reference

This is an internal Python API reference for contributors. The public interface is currently the CLI.

## `LocalizationEngine`

```python
LocalizationEngine(
    glossary: dict,
    memory,
    batch_size: int = 50,
    terminal: Terminal | None = None,
)
```

Key methods:

```python
translate_batch(batch, max_retries=3)
translate_file(input_path, output_path=None, limit=None, assume_yes=False)
```

`translate_file` coordinates memory lookup, estimation, confirmation, batching, validation, persistence, and reporting.

## `TranslationMemory`

```python
TranslationMemory(
    path="translation_memory.db",
    legacy_json_path="translation_memory.json",
)
```

Primary methods:

```python
get(source) -> str | None
set(source, target) -> None
search(query, limit=20) -> list[MemoryEntry]
import_json(path, overwrite=False) -> ImportResult
export_json(path) -> int
statistics() -> MemoryStatistics
clear() -> int
save() -> None
```

`save()` is retained for backend-interface compatibility; SQLite commits immediately.

## `Glossary`

```python
Glossary(path="glossaries/frappe_cs.json")
```

Methods:

```python
load() -> dict[str, str]
list_entries(query=None) -> list[tuple[str, str]]
set(source, target) -> None
remove(source) -> bool
import_json(path, overwrite=False) -> GlossaryImportResult
export_json(path) -> int
```

## `POStatisticsAnalyzer`

```python
POStatisticsAnalyzer().analyze(path) -> POStatistics
```

The result includes entry counts and protected-content statistics.

## `POChecker`

```python
POChecker(validator=None).check(path) -> POCheckResult
```

`POCheckResult.is_valid` indicates success. `issue_counts` groups failures by validator.

## `ReviewSession`

```python
ReviewSession(terminal, validator=None).run(
    input_path,
    output_path=None,
    limit=None,
) -> ReviewResult
```

The session writes checkpoints after accepted or edited entries.

## `ValidationPipeline`

```python
ValidationPipeline(validators=None).validate(source, target)
```

Returns `ValidationResult(ok, message, validator)`.

## `Terminal`

```python
Terminal(console=None, mode=OutputMode.NORMAL)
```

Owns Rich rendering, prompts, progress, quiet/verbose policy, and command-specific reports.

## `estimate_cost`

```python
estimate_cost(strings, model, batch_size) -> CostEstimate
```

The estimator is approximate. Pricing defaults are editable in `cost.py`.
