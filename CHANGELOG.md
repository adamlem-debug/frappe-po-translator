# Changelog

## 1.0.0

- Added permanent pytest coverage and cross-platform GitHub Actions CI.
- Finalized package metadata and verified wheel/source-distribution builds.
- Added a complete example PO project, glossary, and memory fixture.
- Added deterministic local benchmarks for validation, SQLite lookup, statistics, and checking.
- Added GitHub-first release documentation, checklist, and v1.0.0 release notes.
- Made PyPI publishing optional and manual-only.

## 0.6.0

- Completed the user, CLI, API, developer, architecture, examples, and troubleshooting documentation.
- Reorganized the roadmap to focus the next milestone on the v1.0 public release.

## 0.2.1

- Added glossary list, search, set, remove, import, and export commands.
- Added an interactive review command with validation for edited translations.
- Added translation-memory statistics and guarded clear commands.
- Added a `stats` command for PO translation and content statistics.

## 0.2.0

- Replaced JSON translation memory storage with a SQLite backend.
- Added automatic one-time migration from legacy JSON translation memory.
- Added translation-memory search, JSON import, and JSON export commands.

## 0.1.8

- Added structured terminal output using Rich panels and tables.
- Added semantic colored terminal messages and status panels.
- Replaced the tqdm progress indicator with a Rich batch progress bar.
- Added elapsed-time and remaining-time estimates to translation progress.
- Expanded cost estimates with separate input, output, rate, and per-batch breakdowns.
- Added `--yes` / `-y` to skip the translation confirmation prompt.
- Added mutually exclusive quiet and verbose output modes.

## 0.1.7

- Added Markdown validation for inline code, fenced code blocks, links, images, and autolinks.
- Added URL validation to ensure translated strings preserve source URLs.
- Added validation for shell-style variables such as `$NAME` and `${NAME}`.
- Improved validation errors to report missing and unexpected protected values.
- Added an end-of-run validation summary grouped by validator.

## 0.1.5

- Added Validation Pipeline
- Added Placeholder Validator

## 0.1.4

- Added Retry Mechanism

## 0.1.3

- Added Cost Estimator

## 0.1.2

- Switched to Structured Outputs

## 0.1.1

- Initial package architecture

## 0.1.0

- First working translator