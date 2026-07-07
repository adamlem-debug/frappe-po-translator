# po-localizer

AI-assisted localization toolkit for GNU gettext (`.po`) files.

`po-localizer` translates missing entries, reuses approved translations from SQLite memory, validates protected syntax, and provides commands for statistics, checking, review, glossary management, and translation-memory management.

> Status: v1.0 release candidate. Packaging and publication checks are in progress.

## Highlights

- Batch translation with OpenAI Structured Outputs
- Cost estimate and confirmation before API usage
- SQLite translation memory with legacy JSON migration
- Placeholder, HTML, Markdown, URL, and variable validation
- Rich terminal output with progress, ETA, quiet, and verbose modes
- Read-only `stats` and `check` commands
- Interactive translation review
- Glossary and translation-memory management commands

## Requirements

- Python 3.11 or newer
- An OpenAI API key for the `translate` command

## Installation

Install from PyPI after the public release:

```bash
python -m pip install po-localizer
```

For development, clone the repository and install it in editable mode:

```bash
git clone https://github.com/adamlem-debug/frappe-po-translator.git
cd frappe-po-translator
python -m pip install -e .
```

Create a `.env` file:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-5.5
```

`OPENAI_MODEL` is optional and defaults to `gpt-5.5`.

## Quick start

Translate missing entries:

```bash
po-localizer translate path/to/messages.po
```

Inspect a file without changing it:

```bash
po-localizer stats path/to/messages.po
po-localizer check path/to/messages.po
```

Review existing translations interactively:

```bash
po-localizer review path/to/messages.po
```

## Documentation

- [Getting started](docs/getting-started.md)
- [User guide](docs/user-guide.md)
- [CLI reference](docs/cli-reference.md)
- [Validation](docs/validators.md)
- [Translation memory](docs/translation-memory.md)
- [Glossaries](docs/glossaries.md)
- [Developer guide](docs/developer-guide.md)
- [API reference](docs/api-reference.md)
- [Architecture diagrams](docs/architecture-diagrams.md)
- [Examples](docs/examples.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Roadmap](docs/roadmap.md)
- [Release checklist](docs/release-checklist.md)
- [Publishing to PyPI](docs/publishing.md)
- [Contributing](CONTRIBUTING.md)

## Safety model

Generated translations are never silently repaired. Each accepted translation must pass the validation pipeline. Invalid translations are skipped and reported.

## License

See [LICENSE](LICENSE).

## Tests

Install test dependencies and run the suite:

```bash
python -m pip install -e .[test]
python -m pytest --cov=po_localizer
```

CI runs the suite on Linux and Windows with supported Python versions.
