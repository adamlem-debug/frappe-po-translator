# Architecture

po-localizer is built as a modular Python package.

The core idea is:

```text
CLI
 ↓
Localization Engine
 ↓
Provider
 ↓
Validation Pipeline
 ↓
Translation Memory
 ↓
Output Writer
 ↓
Validation Pipeline
 ↓
Translation Memory
 ↓
Output .po file
```

## Main Modules

```text
po_localizer/
├── check.py             # Read-only validation of translated PO entries
├── cli.py
├── config.py
├── cost.py
├── engine.py
├── glossary.py
├── memory.py
├── models.py
├── prompts.py
├── stats.py             # Read-only PO file analysis
├── terminal.py          # Terminal presentation and user prompts
└── validators/
```

## PO Statistics

`stats.py` performs read-only analysis of PO files.

The analyzer calculates translation completion and structural metadata
without modifying the source file. The CLI delegates analysis to
`POStatisticsAnalyzer`, while `Terminal` renders the report.

## PO Validation Command

`check.py` performs read-only validation of existing PO translations.

`POChecker` loads translated, non-obsolete entries and runs each
source/translation pair through the existing `ValidationPipeline`.
It returns structured validation issues to the CLI.

The command never modifies the PO file. A failed check returns a
non-zero exit code, allowing it to be used in CI workflows.

## Terminal Output

Terminal presentation is isolated in `terminal.py`.

The localization engine delegates user-facing output to `Terminal` rather than formatting CLI output directly. This keeps translation logic separate from presentation and supports future quiet, verbose, color, and progress modes.

`Terminal` also owns normal, quiet, and verbose output policies so the localization engine does not contain presentation-mode conditionals.

## Translation Flow

1. User runs:

```bash
po-localizer translate path/to/file.po
```

2. `cli.py` parses arguments.
3. `engine.py` loads the `.po` file.
4. Empty `msgstr` entries are selected.
5. Translation memory is checked first.
6. Only missing entries are sent to the LLM.
7. The LLM returns structured output.
8. Each translation passes through validators.
9. Valid translations are written to the `.po` file.
10. Translation memory is updated.

## Validation Pipeline

The validation pipeline protects `.po` files from unsafe AI output.

Current validators:

```text
PlaceholderValidator
HTMLValidator
MarkdownValidator
URLValidator
VariableValidator
```

Each validator returns a `ValidationResult`.

If any validator fails, the translation is skipped and reported.

## Translation Memory

The current translation-memory backend uses SQLite:

```text
translation_memory.db
```

The TranslationMemory class exposes a small storage interface:

```text
get(source)
set(source, target)
save()
```

The localization engine depends on this interface rather than SQLite directly.

Each accepted translation is stored using an atomic SQLite UPSERT. The source string is the primary key, and each record includes creation and update timestamps.

The save() method is retained for storage-interface compatibility. SQLite writes are committed immediately, so it currently performs no additional work.

On startup, the SQLite backend checks for the legacy
`translation_memory.json` file. A successful migration is recorded in
the SQLite metadata table so the import runs only once.

Migration uses insert-if-missing behavior. Existing SQLite translations
take precedence over legacy JSON values. The original JSON file is
never modified or deleted.

Translation-memory management is exposed through dedicated CLI commands:

```text
memory search
memory import
memory export
```

Search, import, and export logic remains inside TranslationMemory.
The CLI only coordinates commands, while Terminal renders results.

JSON imports preserve existing SQLite values by default. Replacement
requires the explicit --overwrite option.

## Design Principles

- Reliability over speed
- One module = one responsibility
- One feature = one commit
- Never silently corrupt placeholders, HTML, or variables
- Keep provider-specific logic isolated
- Make validation extensible
- Keep the CLI simple and predictable

## Future Architecture

Eventually providers should be separated:

```text
providers/
├── openai.py
├── anthropic.py
├── gemini.py
└── ollama.py
```

The translator should depend on a provider interface, not directly on OpenAI.