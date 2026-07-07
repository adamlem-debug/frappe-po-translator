# Example project

This directory contains a small self-contained PO project for trying the
read-only and management commands without using a real application file.

## Files

- `messages.po` — sample English-to-Czech translations with placeholders,
  HTML, Markdown, URLs, variables, plurals, fuzzy entries, and untranslated
  entries.
- `glossary.json` — project-specific terminology.
- `memory.json` — sample translation-memory import.

## Try the example

Show statistics:

```bash
po-localizer stats examples/messages.po
```

Validate existing translations:

```bash
po-localizer check examples/messages.po
```

Review three translations interactively:

```bash
po-localizer review examples/messages.po --limit 3
```

Inspect the glossary without changing the main project glossary:

```bash
po-localizer glossary --file examples/glossary.json list
```

Import the sample memory:

```bash
po-localizer memory import examples/memory.json
```

The `translate` command requires an OpenAI API key. To test it safely:

```bash
po-localizer translate examples/messages.po \
  --output examples/messages_translated.po \
  --glossary examples/glossary.json \
  --limit 2
```

Generated `*_translated.po` and `*_reviewed.po` files are ignored by Git.
