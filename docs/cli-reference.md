# CLI reference

## Top-level commands

```text
translate   Translate missing PO entries
stats       Show PO statistics
check       Validate translated PO entries
review      Review translations interactively
glossary    Manage glossary JSON
memory      Manage SQLite translation memory
```

Use:

```bash
po-localizer COMMAND --help
```

## `translate`

```bash
po-localizer translate INPUT
```

Options:

- `--output PATH`: output PO path
- `--limit N`: process at most N selected entries
- `--batch-size N`: API batch size, default 50
- `-y`, `--yes`: skip confirmation
- `--quiet`: suppress non-essential output
- `--verbose`: show diagnostics
- `--glossary PATH`: glossary JSON path

## `stats`

```bash
po-localizer stats INPUT
```

Read-only report of PO completion and structural content.

## `check`

```bash
po-localizer check INPUT
```

Read-only validation. Returns non-zero when issues are found.

## `review`

```bash
po-localizer review INPUT [--output PATH] [--limit N]
```

Interactive review of existing translated entries.

## `glossary`

```bash
po-localizer glossary [--file PATH] list [QUERY]
po-localizer glossary [--file PATH] set SOURCE TARGET
po-localizer glossary [--file PATH] remove SOURCE
po-localizer glossary [--file PATH] import PATH [--overwrite]
po-localizer glossary [--file PATH] export PATH
```

## `memory`

```bash
po-localizer memory search QUERY [--limit N]
po-localizer memory import PATH [--overwrite]
po-localizer memory export PATH
po-localizer memory stats
po-localizer memory clear [-y|--yes]
```
