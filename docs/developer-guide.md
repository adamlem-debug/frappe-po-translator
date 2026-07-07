# Developer guide

## Development setup

```bash
git clone https://github.com/adamlem-debug/frappe-po-translator.git
cd frappe-po-translator
python -m pip install -e .
```

Create `.env` only when testing translation:

```env
OPENAI_API_KEY=...
OPENAI_MODEL=gpt-5.5
```

## Project principles

- reliability over speed
- one module, one responsibility
- one feature per commit
- small, reviewable changes
- composition over inheritance
- no silent mutation of protected translation structures
- documentation follows behavior

## Workflow

1. Design
2. Implementation
3. Testing
4. Git commit
5. Update `CHANGELOG.md`
6. Update `TODO.md`
7. Update `ARCHITECTURE.md` for architectural changes

## Module boundaries

- `cli.py`: argument parsing and orchestration
- `engine.py`: translation workflow
- `terminal.py`: rendering, prompts, output modes
- `memory.py`: SQLite storage and memory commands
- `glossary.py`: glossary persistence and commands
- `check.py`: read-only PO validation
- `stats.py`: read-only PO statistics
- `review.py`: interactive review workflow
- `cost.py`: token/cost estimates
- `validators/`: protected-structure checks

Keep SQL out of the CLI and terminal formatting out of domain services.

## Adding a validator

1. Implement `Validator.validate(source, target)`.
2. Return `ValidationResult`.
3. Register it in `ValidationPipeline`.
4. Add focused tests for valid, missing, unexpected, and duplicate structures.
5. Document exact guarantees and known limitations.

## Testing expectations

Before committing:

```bash
python -m compileall po_localizer
po-localizer --help
```

Run targeted tests for the feature and a real smoke test when safe.

The v1.0 milestone will add a permanent automated test suite and GitHub Actions.

## Error handling

Domain services raise useful Python exceptions such as `FileNotFoundError` or `ValueError`. The CLI catches expected user-facing failures, renders them with `Terminal`, and exits non-zero where appropriate.

Do not swallow unexpected programming errors without preserving context.

## Formatting and line endings

`.gitattributes` standardizes source and documentation files to LF in the repository.

## Versioning note

The package metadata version in `pyproject.toml` is not yet synchronized with the documentation milestones. Version normalization belongs to the v1.0 release work.
