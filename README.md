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

## Currently under active development.