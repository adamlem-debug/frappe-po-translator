# po-localizer v1.0.0

The first public GitHub release of `po-localizer`.

## Highlights

- AI-assisted Czech translation of GNU gettext PO files
- OpenAI Structured Outputs
- pre-run token and cost estimation
- retry handling and incremental progress saving
- SQLite translation memory
- legacy JSON memory migration
- glossary management
- interactive translation review
- PO statistics and read-only validation commands
- placeholder, HTML, Markdown, URL, and variable validation
- Rich terminal output with progress, ETA, quiet, and verbose modes
- permanent pytest suite and cross-platform GitHub Actions CI
- complete user, CLI, API, architecture, and contributor documentation

## Main commands

```bash
po-localizer translate messages.po
po-localizer stats messages.po
po-localizer check messages.po
po-localizer review messages.po
po-localizer glossary list
po-localizer memory stats
```

## Installation

The v1.0.0 release is distributed through GitHub source and wheel assets.

Download the wheel from the GitHub Release and install it with:

```bash
python -m pip install po_localizer-1.0.0-py3-none-any.whl
```

Developers may also install from a clone:

```bash
python -m pip install -e .
```

## Requirements

- Python 3.11 or newer
- an OpenAI API key for translation
- no API key is required for stats, check, review, glossary, or memory commands

## Known limitations

- the translation prompt is currently Czech-focused;
- OpenAI is the only implemented provider;
- translation-memory keys currently use the source string only;
- plural validation maps form zero to the singular source and other forms to
  the plural source;
- benchmark results are machine-specific;
- PyPI publication is deferred and may be added later.

## Upgrade note

Legacy `translation_memory.json` content is imported once into SQLite without
overwriting existing SQLite values. The original JSON file is preserved.
