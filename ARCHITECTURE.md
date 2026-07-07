# Architecture

po-localizer is a modular Python package for AI-assisted GNU gettext localization.

## System overview

```text
CLI
├── translate → LocalizationEngine
├── stats     → POStatisticsAnalyzer
├── check     → POChecker
├── review    → ReviewSession
├── glossary  → Glossary
└── memory    → TranslationMemory

LocalizationEngine
├── OpenAI Structured Outputs
├── Cost estimator
├── ValidationPipeline
├── TranslationMemory
└── Terminal
```

See [docs/architecture-diagrams.md](docs/architecture-diagrams.md) for Mermaid diagrams.

## Main modules

```text
po_localizer/
├── check.py             # Read-only validation command
├── cli.py               # Argument parsing and orchestration
├── config.py            # Environment configuration
├── cost.py              # Token and cost estimates
├── engine.py            # Translation workflow
├── glossary.py          # Glossary storage and management
├── memory.py            # SQLite translation memory
├── models.py            # Pydantic structured output models
├── prompts.py           # Reserved prompt module
├── review.py            # Interactive review workflow
├── stats.py             # Read-only PO statistics
├── terminal.py          # Rich output, prompts, and output policies
└── validators/
    ├── base.py
    ├── pipeline.py
    ├── placeholder.py
    ├── html.py
    ├── markdown.py
    ├── urls.py
    └── variable.py
```

## Translation flow

1. CLI parses options and constructs dependencies.
2. Engine loads the PO file.
3. Active untranslated singular entries are selected.
4. Valid translation-memory matches are reused.
5. Cost is estimated for remaining entries.
6. User confirms unless `--yes` is set.
7. OpenAI returns structured batches.
8. Each translation runs through validation.
9. Accepted entries are written to PO and SQLite memory.
10. Checkpoints and final summaries are rendered.

## Validation

The pipeline uses composition. Each validator receives source and target strings and returns `ValidationResult`.

Current validators protect placeholders, HTML tags, Markdown code/links/images, URLs, and shell variables.

The pipeline rejects invalid output; it never silently repairs it.

## Translation memory

SQLite is the current backend. Source text is the primary key. Writes are committed immediately.

Legacy `translation_memory.json` can be imported once on startup. Migration metadata prevents repeated imports. Existing SQLite values take precedence.

Management operations—search, import, export, statistics, and clear—remain inside `TranslationMemory`.

## Glossary

Glossary persistence and validation belong to `Glossary`. The CLI delegates list/set/remove/import/export operations. JSON is UTF-8 and source-to-target mapping based.

## Read-only commands

`POStatisticsAnalyzer` and `POChecker` do not mutate PO files.

`POChecker` reuses the same `ValidationPipeline` as translation and review.

## Review

`ReviewSession` presents translated entries through `Terminal`. Accepted or edited entries are checkpointed to a separate output file by default. Edited values must pass validation.

## Terminal boundary

`Terminal` owns:

- Rich panels/tables
- semantic colors
- confirmation prompts
- progress and ETA
- quiet/normal/verbose policies
- command result rendering

Domain modules do not contain presentation-mode conditionals.

## Provider status

OpenAI is currently integrated directly in `LocalizationEngine`. Multi-provider abstraction is a Future Idea, not a v1 requirement.

## Design principles

- Reliability over speed
- Explicit behavior
- One module, one responsibility
- One feature, one commit
- Composition over inheritance
- Parameterized SQL only
- Read-only commands remain read-only
- Generated output is validated before persistence