# Examples

## Translate a small sample

```bash
po-localizer translate messages.po --limit 5
```

## Translate without confirmation

```bash
po-localizer translate messages.po --yes
```

## Choose output and glossary

```bash
po-localizer translate messages.po   --output build/messages_cs.po   --glossary glossaries/project_cs.json
```

## Script-friendly validation

```bash
po-localizer check messages.po
if [ $? -ne 0 ]; then
  echo "PO validation failed"
  exit 1
fi
```

## Inspect completion

```bash
po-localizer stats messages.po
```

## Review five translations

```bash
po-localizer review messages.po --limit 5
```

## Build a project glossary

```bash
po-localizer glossary --file glossaries/project_cs.json set "Workspace" "Pracovní prostor"
po-localizer glossary --file glossaries/project_cs.json set "Invoice" "Faktura"
po-localizer glossary --file glossaries/project_cs.json list
```

## Backup memory before clearing

```bash
po-localizer memory export memory_backup.json
po-localizer memory clear --yes
po-localizer memory import memory_backup.json
```

## Windows Git Bash

```bash
po-localizer check "C:/Users/Admin/Documents/project/locale/cs.po"
```
