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

## Currently under active development.