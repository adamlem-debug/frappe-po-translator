# Translation memory

## Storage

Translation memory is stored in:

```text
translation_memory.db
```

The SQLite table uses source text as the primary key and stores:

- source
- target
- creation timestamp
- update timestamp

Accepted AI translations are persisted immediately with UPSERT behavior.

## Cache behavior

Before calling the API, the engine looks up each source string.

A cached translation is used only when it passes the current validation pipeline against the source.

## Legacy JSON migration

On startup, the backend checks for:

```text
translation_memory.json
```

A successful import is recorded in SQLite metadata.

Rules:

- migration runs once
- existing SQLite translations win
- legacy JSON is never modified or deleted
- malformed JSON emits a warning and is retried later

## Search

```bash
po-localizer memory search "Save"
```

Search is case-insensitive across source and target text. SQL wildcard characters in the query are escaped.

## Import

Expected JSON:

```json
{
  "Save": "Uložit",
  "Delete": "Smazat"
}
```

Default behavior preserves existing values:

```bash
po-localizer memory import translations.json
```

Overwrite explicitly:

```bash
po-localizer memory import translations.json --overwrite
```

## Export

```bash
po-localizer memory export translations.json
```

Output is UTF-8 JSON sorted by source.

## Statistics and clearing

```bash
po-localizer memory stats
po-localizer memory clear
po-localizer memory clear --yes
```

Clearing translations does not remove migration metadata.
