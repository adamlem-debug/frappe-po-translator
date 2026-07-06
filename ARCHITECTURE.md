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
├── cli.py              # Command-line interface
├── config.py           # Environment/config loading
├── translator.py       # Main translation workflow
├── memory.py           # Translation memory
├── glossary.py         # Glossary loading
├── cost.py             # Token/cost estimation
├── models.py           # Pydantic structured output models
└── validators/         # Validation pipeline
```

## Translation Flow

1. User runs:

```bash
po-localizer translate path/to/file.po
```

2. `cli.py` parses arguments.
3. `translator.py` loads the `.po` file.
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
```

Planned validators:

```text
MarkdownValidator
URLValidator
VariableValidator
ICUPluralValidator
```

Each validator returns a `ValidationResult`.

If any validator fails, the translation is skipped and reported.

## Translation Memory

Current implementation:

```text
translation_memory.json
```

Planned implementation:

```text
SQLite database
```

The memory stores previously approved translations so future runs avoid unnecessary API calls and maintain consistency.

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