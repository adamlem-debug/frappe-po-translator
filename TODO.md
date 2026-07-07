# po-localizer Backlog

This file tracks the development roadmap.

Rules:

- One feature = one commit
- One commit = one CHANGELOG entry
- Finish current milestone before starting the next
- Architecture changes require updating ARCHITECTURE.md

---

## Recently completed

- Renamed translator.py → engine.py

# Completed milestone (v0.1.7)

## Validation Pipeline

- [x] Placeholder validator
- [x] HTML validator
- [x] Markdown validator
- [x] URL validator
- [x] Variable validator
- [x] Better validation error messages
- [x] Validation summary at end of translation

---

# Completed milestone (v0.1.8)

## User Experience

- [x] Rich terminal output
- [x] Colored logging
- [x] Better progress bar
- [x] ETA estimation
- [x] Better cost breakdown
- [x] `--yes` switch (skip confirmation)
- [x] Quiet mode
- [x] Verbose mode

# 🚀 Current milestone (v0.2.0)

# v0.2.0

## Translation Memory

- [x] SQLite backend
- [ ] Automatic migration from JSON
- [ ] Search translation memory
- [ ] Import translation memory
- [ ] Export translation memory

---

# v0.2.1

## Commands

- [ ] stats
- [ ] check
- [ ] review
- [ ] glossary
- [ ] memory

---

# v0.3.0

## Review Workflow

- [ ] Interactive review mode
- [ ] AI proofreader
- [ ] Consistency checker
- [ ] Confidence score
- [ ] Suggested improvements

---

# v0.4.0

## Providers

- [ ] OpenAI provider abstraction
- [ ] Anthropic provider
- [ ] Gemini provider
- [ ] Ollama provider
- [ ] DeepSeek provider

---

# v0.5.0

## Plugins

- [ ] Plugin API
- [ ] Custom validators
- [ ] Custom providers
- [ ] Custom prompts

---

# v0.6.0

## Documentation

- [ ] User guide
- [ ] API documentation
- [ ] Developer guide
- [ ] Contributing guide
- [ ] Architecture diagrams
- [ ] Examples

---

# v1.0.0

## Public Release

- [ ] Unit tests
- [ ] GitHub Actions
- [ ] PyPI release
- [ ] GitHub Release
- [ ] Example projects
- [ ] Performance benchmarks

---

# Future Ideas

## Nice to have

- [ ] VS Code extension
- [ ] GUI
- [ ] Web interface
- [ ] Translation quality report
- [ ] Automatic glossary generation
- [ ] Batch quality scoring
- [ ] Translation statistics dashboard
- [ ] Translation history
- [ ] Undo last translation
- [ ] Resume interrupted translation
- [ ] Parallel batch translation

---

# Current focus

The next issue is:

➡ SQLite backend