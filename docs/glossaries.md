# Glossaries

Glossaries are UTF-8 JSON objects mapping source terms to preferred translations.

Example:

```json
{
  "Invoice": "Faktura",
  "Save": "Uložit"
}
```

The default file is:

```text
glossaries/frappe_cs.json
```

The translation prompt includes the selected glossary.

## Commands

```bash
po-localizer glossary list
po-localizer glossary list "invoice"
po-localizer glossary set "Invoice" "Faktura"
po-localizer glossary remove "Invoice"
po-localizer glossary import glossary.json
po-localizer glossary import glossary.json --overwrite
po-localizer glossary export glossary.json
```

Use another file:

```bash
po-localizer glossary --file glossaries/custom.json list
```

## Import rules

- JSON root must be an object
- keys and values must be strings
- empty source terms are invalid
- existing entries are preserved by default
- `--overwrite` allows replacement

Writes are formatted as UTF-8 JSON with stable case-insensitive source ordering.
