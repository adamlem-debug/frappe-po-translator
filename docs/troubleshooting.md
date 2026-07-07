# Troubleshooting

## File does not exist

Use an absolute path or run from the correct directory.

Git Bash example:

```bash
po-localizer translate "C:/Users/Admin/Documents/project/locale/cs.po"
```

## PO parsing error

Confirm the file is valid GNU gettext syntax. Open it in a PO editor or run gettext tooling if available.

## No cost estimate appears

A cost estimate is shown only when at least one selected entry is missing from valid translation memory.

## No confirmation prompt appears

The prompt is skipped when:

- `--yes` is used
- no API translations are required

## Translation memory unexpectedly has zero hits

Check:

```bash
po-localizer memory stats
po-localizer memory search "known source text"
```

Memory matches are exact by source string and must pass current validators.

## Validation failure

Read the reported missing/unexpected protected values. The model output is skipped rather than repaired.

Common causes:

- changed placeholder name
- missing HTML tag
- changed URL
- translated inline code
- changed `$VARIABLE`

## SQLite file locked on Windows

The implementation closes database connections explicitly. If a lock persists, close external SQLite viewers and other running `po-localizer` processes.

## `--quiet` still prints something

Quiet mode intentionally preserves errors, validation failures, and a compact completion line.

## Review output not in the source file

Review writes `<stem>_reviewed.po` by default. Use `--output` to choose another path.

## OpenAI errors

Check:

- `OPENAI_API_KEY` exists
- the configured model is available to your account
- internet connectivity
- API limits and billing

Verbose mode can provide additional batch diagnostics:

```bash
po-localizer translate messages.po --verbose
```
