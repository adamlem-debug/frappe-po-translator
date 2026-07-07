# User guide

## Translation workflow

The `translate` command selects active entries with a non-empty `msgid` and empty singular `msgstr`.

```bash
po-localizer translate messages.po
```

The workflow is:

1. Load the PO file.
2. Select untranslated entries.
3. Reuse valid SQLite translation-memory matches.
4. Estimate API cost for remaining entries.
5. Ask for confirmation unless `--yes` is used.
6. Translate in batches.
7. Validate each result.
8. Save accepted translations and checkpoints.
9. Print completion and validation summaries.

### Options

```bash
po-localizer translate INPUT   [--output OUTPUT]   [--limit N]   [--batch-size N]   [--glossary FILE]   [--yes]   [--quiet | --verbose]
```

Examples:

```bash
po-localizer translate messages.po --limit 20
po-localizer translate messages.po --batch-size 25
po-localizer translate messages.po --output reviewed.po
po-localizer translate messages.po --glossary glossaries/custom.json
po-localizer translate messages.po --yes
po-localizer translate messages.po --quiet --yes
po-localizer translate messages.po --verbose
```

`--quiet` and `--verbose` are mutually exclusive.

### Output behavior

- Normal mode shows plans, cost, progress, results, and summaries.
- Quiet mode hides non-essential output but still shows failures and a compact final result.
- Verbose mode adds cache, batch, and checkpoint diagnostics.

## Statistics

```bash
po-localizer stats messages.po
```

Reports completion, fuzzy/obsolete/plural entries, comments, and protected-content counts.

The command is read-only.

## Validation check

```bash
po-localizer check messages.po
```

Checks translated, non-obsolete entries with the validation pipeline.

Exit codes:

- `0`: no validation issues
- `1`: validation issues or file error

This makes `check` suitable for CI.

## Interactive review

```bash
po-localizer review messages.po
```

Options:

```bash
po-localizer review messages.po --limit 10
po-localizer review messages.po --output messages_reviewed.po
```

Actions:

- `a`: accept current translation
- `e`: edit and validate replacement
- `s`: skip
- `q`: quit and save progress

The source file is not modified by default. Output is written to `<stem>_reviewed.po`.

## Glossary management

The default glossary is `glossaries/frappe_cs.json`.

```bash
po-localizer glossary list
po-localizer glossary list "invoice"
po-localizer glossary set "Invoice" "Faktura"
po-localizer glossary remove "Invoice"
po-localizer glossary import glossary.json
po-localizer glossary import glossary.json --overwrite
po-localizer glossary export glossary.json
```

Choose another glossary:

```bash
po-localizer glossary --file glossaries/custom.json list
```

The `--file` option must appear before the glossary subcommand.

## Translation-memory management

```bash
po-localizer memory search "Save"
po-localizer memory search "Save" --limit 5
po-localizer memory import memory.json
po-localizer memory import memory.json --overwrite
po-localizer memory export memory.json
po-localizer memory stats
po-localizer memory clear
po-localizer memory clear --yes
```

Imports preserve existing SQLite entries unless `--overwrite` is supplied.

`memory clear` deletes translations but preserves migration metadata, preventing legacy JSON from being imported again automatically.

## Files created locally

- `translation_memory.db`: SQLite translation memory
- `*_translated.po`: translated output
- `*_reviewed.po`: reviewed output

Keep database and generated output files out of commits unless intentionally used as fixtures.
