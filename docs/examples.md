# Examples

A complete fixture project is available in [`examples/`](../examples/).

## Inspect the bundled PO file

```bash
po-localizer stats examples/messages.po
po-localizer check examples/messages.po
```

## Review three translations

```bash
po-localizer review examples/messages.po --limit 3
```

The reviewed file is written to `examples/messages_reviewed.po` unless an
output path is supplied.

## Use the example glossary

```bash
po-localizer glossary --file examples/glossary.json list
po-localizer glossary --file examples/glossary.json list "Settings"
```

## Import example memory

```bash
po-localizer memory import examples/memory.json
po-localizer memory search "Save"
```

## Translate a small sample

The translation command requires an OpenAI API key:

```bash
po-localizer translate examples/messages.po \
  --output examples/messages_translated.po \
  --glossary examples/glossary.json \
  --limit 2
```

## Script-friendly validation

```bash
po-localizer check examples/messages.po

if [ $? -ne 0 ]; then
  echo "PO validation failed"
  exit 1
fi
```

## Quiet automation

```bash
po-localizer translate examples/messages.po \
  --output examples/messages_translated.po \
  --glossary examples/glossary.json \
  --yes \
  --quiet
```

## Memory backup

```bash
po-localizer memory export memory_backup.json
po-localizer memory clear --yes
po-localizer memory import memory_backup.json
```

## Windows Git Bash

Use forward slashes or quote the path:

```bash
po-localizer check "C:/Users/Admin/Documents/project/locale/cs.po"
```
