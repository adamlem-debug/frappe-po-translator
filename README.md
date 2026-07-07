# po-localizer

Production-oriented AI-assisted localization for GNU gettext (`.po`) files.

`po-localizer` translates missing entries, reuses approved translations from
SQLite memory, validates protected syntax, and provides read-only inspection,
interactive review, glossary management, and translation-memory management.

> Current release: **v1.0.0**

## Highlights

- batch translation with OpenAI Structured Outputs
- token and cost estimate before API usage
- incremental saving and retries
- SQLite translation memory with legacy JSON migration
- placeholder, HTML, Markdown, URL, and variable validation
- Rich progress output with ETA, quiet, and verbose modes
- `stats`, `check`, and interactive `review` commands
- glossary and translation-memory management
- cross-platform automated tests and CI
- complete project documentation and example fixtures

## Requirements

- Python 3.11 or newer
- an OpenAI API key only for the `translate` command

## Installation

### GitHub release wheel

Download `po_localizer-1.0.0-py3-none-any.whl` from the v1.0.0 GitHub
Release, then install it:

```bash
python -m pip install po_localizer-1.0.0-py3-none-any.whl
```

### Development installation

```bash
git clone https://github.com/adamlem-debug/frappe-po-translator.git
cd frappe-po-translator
python -m pip install -e .
```

Create `.env` in the project or working directory:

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

Inspect and validate without changing the file:

```bash
po-localizer stats path/to/messages.po
po-localizer check path/to/messages.po
```

Review translations interactively:

```bash
po-localizer review path/to/messages.po
```

Try the bundled fixtures:

```bash
po-localizer stats examples/messages.po
po-localizer check examples/messages.po
po-localizer glossary --file examples/glossary.json list
```

## Commands

```text
translate   translate missing PO entries
stats       show PO statistics
check       validate existing translations
review      interactively review translations
glossary    list, set, remove, import, and export glossary entries
memory      search, import, export, inspect, and clear translation memory
```

Use `po-localizer <command> --help` for complete options.

## Safety model

Generated translations are never silently repaired. Each accepted translation
must pass the validation pipeline. Invalid translations are skipped and
reported.

## Documentation

Start with [the documentation index](docs/index.md).

Key pages:

- [Getting started](docs/getting-started.md)
- [User guide](docs/user-guide.md)
- [CLI reference](docs/cli-reference.md)
- [Validation](docs/validators.md)
- [Translation memory](docs/translation-memory.md)
- [Developer guide](docs/developer-guide.md)
- [Examples](docs/examples.md)
- [Release notes](docs/release-notes-v1.0.0.md)
- [Release checklist](docs/release-checklist.md)

## Tests

```bash
python -m pip install -e ".[test]"
python -m pytest --cov=po_localizer --cov-report=term-missing
```

## Benchmarks

```bash
python benchmarks/benchmark_core.py
```

Benchmarks are deterministic and local; they never call OpenAI.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
