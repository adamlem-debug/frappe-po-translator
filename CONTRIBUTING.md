# Contributing to po-localizer

Thanks for your interest in contributing.

## Principles

- Reliability over speed
- One feature per commit
- Small, reviewable changes
- Composition over inheritance
- Keep modules focused
- Never silently alter protected translation structures
- Update documentation with behavior changes

## Setup

```bash
git clone https://github.com/adamlem-debug/frappe-po-translator.git
cd frappe-po-translator
python -m pip install -e .
```

For translation tests, create `.env`:

```env
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-5.5
```

Never commit `.env`, local databases, generated PO output, or exported memory files.

## Development workflow

1. Read `PROJECT.md`, `VISION.md`, `ARCHITECTURE.md`, and `TODO.md`.
2. Design the change before implementation.
3. Keep one feature in one commit.
4. Add or run focused tests.
5. Run:

```bash
python -m compileall po_localizer
```

6. Update `CHANGELOG.md`.
7. Update `TODO.md`.
8. Update `ARCHITECTURE.md` when responsibilities or module boundaries change.

## Commit style

Examples:

```text
feat: add PO validation command
fix: close SQLite connections on Windows
docs: complete project documentation
chore: standardize line endings
```

## Pull requests

A pull request should explain:

- what changed
- why the design was chosen
- tradeoffs
- test steps
- documentation changes

Avoid unrelated cleanup in feature pull requests.

## Architecture guidance

- CLI parses and delegates.
- Domain services own behavior.
- `Terminal` owns presentation.
- `ValidationPipeline` owns validation composition.
- Storage logic remains in `TranslationMemory`.
- Provider-specific behavior should not leak into validators or storage.

## Reporting issues

Include:

- command used
- operating system and Python version
- relevant output or traceback
- minimal PO example when possible
- whether the issue reproduces with `--verbose`


## Running tests

Before submitting a change:

```bash
python -m pip install -e .[test]
python -m compileall po_localizer
python -m pytest --cov=po_localizer
```
