# po-localizer

AI-assisted localization tool for GNU gettext (.po) files.

## Features

- Translate missing strings using GPT
- Translation memory
- Glossary support
- Placeholder validation


## Usage

Translate a PO file:
```bash
po-localizer translate path/to/file.po
```

Skip the confirmation prompt:
```bash
po-localizer translate path/to/file.po --yes
```

Suppress non-essential output:
```bash
po-localizer translate path/to/file.po --quiet
```

Show additional diagnostics:
```bash
po-localizer translate path/to/file.po --verbose
```

## Translation memory management

Search translation memory:

```bash
po-localizer memory search "Save"
```

Limit search results:
```bash
po-localizer memory search "Save" --limit 10
```

Import translations from JSON while preserving existing entries:
```bash
po-localizer memory import translations.json
```

Overwrite existing entries explicitly:
```bash
po-localizer memory import translations.json --overwrite
```

Export translation memory:
```bash
po-localizer memory export translations.json
```

Show translation-memory statistics:
```bash
po-localizer memory stats
```

Delete all translation-memory entries:
```bash
po-localizer memory clear
```

Skip the clear confirmation explicitly:
```bash
po-localizer memory clear --yes
```

## PO file statistics

Show translation statistics for a PO file:

```bash
po-localizer stats path/to/file.po
```

The report includes completion, fuzzy and obsolete entries, plural
entries, comments, and protected content such as placeholders, HTML,
Markdown, URLs, and variables.

## Currently under active development.

## Glossary management

```bash
po-localizer glossary list
po-localizer glossary set "Invoice" "Faktura"
po-localizer glossary remove "Invoice"
po-localizer glossary import glossary.json
po-localizer glossary export glossary.json
```

## Interactive review

Review translated entries without modifying the source file:

```bash
po-localizer review path/to/file.po
```

Use `--output` to choose the reviewed file and `--limit` for a shorter session.
Actions are accept, edit, skip, and quit. Edited translations pass through the validation pipeline before being saved.