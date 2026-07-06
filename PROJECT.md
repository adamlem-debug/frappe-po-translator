# po-localizer

## Vision

po-localizer is an open-source AI-assisted localization toolkit for GNU gettext (.po) files.

The goal is not to replace translators, but to eliminate repetitive work while preserving correctness and consistency.

Reliability always takes priority over speed.

---

# Philosophy

Every design decision should improve one or more of:

- Reliability
- Maintainability
- Developer experience
- Extensibility

The project should be provider-agnostic and suitable for production use.

---

# Current Status

Current Version:

0.1.5

---

# Implemented

- Python package structure
- Installable CLI
- GPT-5.5 translation
- Structured Outputs (Pydantic)
- Translation Memory (JSON)
- Cost Estimator
- Retry Mechanism
- Validation Pipeline
- Placeholder Validator
- Glossary Support

---

# Current Architecture

po_localizer/

- cli.py
- config.py
- cost.py
- glossary.py
- memory.py
- models.py
- prompts.py
- translator.py

validators/

- base.py
- pipeline.py
- placeholder.py

---

# Development Principles

- One feature = one commit
- Small, reviewable commits
- Avoid giant classes
- Prefer composition over inheritance
- One module = one responsibility
- Never silently modify translations

---

# Validation Pipeline

Translation

↓

Validation Pipeline

↓

Placeholder Validator

↓

HTML Validator

↓

Markdown Validator

↓

URL Validator

↓

Variable Validator

↓

Approved Translation

---

# Roadmap

## v0.1.x

- HTML validator
- Markdown validator
- URL validator
- Variable validator
- Better retry logic
- Better error messages

## v0.2

- SQLite Translation Memory
- Rich terminal UI
- Better progress reporting
- Cost breakdown

## v0.3

- Interactive Review Mode
- AI Proofreader
- Consistency Checker

## v0.4

- Anthropic provider
- Gemini provider
- Ollama provider

## v1.0

- Public GitHub release
- Full documentation
- Unit tests
- GitHub Actions
- PyPI package

---

# Future Ideas

- Translation confidence scoring
- Batch quality evaluation
- Automatic glossary generation
- Project-specific translation memories
- GUI application
- VS Code extension