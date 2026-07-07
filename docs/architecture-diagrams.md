# Architecture diagrams

## Translation flow

```mermaid
flowchart TD
    CLI[CLI: translate] --> Engine[LocalizationEngine]
    Engine --> PO[Load PO file]
    PO --> Select[Select untranslated entries]
    Select --> Memory[SQLite translation memory]
    Memory -->|valid hit| Output[Write translated entry]
    Memory -->|miss| Estimate[Cost estimator]
    Estimate --> Confirm[User confirmation]
    Confirm --> Provider[OpenAI Structured Output]
    Provider --> Validation[ValidationPipeline]
    Validation -->|pass| Persist[Write PO + memory]
    Validation -->|fail| Skip[Skip and report]
    Persist --> Summary[Result + validation summary]
    Skip --> Summary
```

## Command architecture

```mermaid
flowchart LR
    CLI[cli.py] --> Engine[engine.py]
    CLI --> Stats[stats.py]
    CLI --> Check[check.py]
    CLI --> Review[review.py]
    CLI --> Glossary[glossary.py]
    CLI --> Memory[memory.py]

    Engine --> Validators[validators/]
    Check --> Validators
    Review --> Validators

    Engine --> Terminal[terminal.py]
    Stats --> Terminal
    Check --> Terminal
    Review --> Terminal
    Glossary --> Terminal
    Memory --> Terminal
```

## Validation pipeline

```mermaid
flowchart LR
    Source[Source + target] --> Placeholder
    Placeholder --> HTML
    HTML --> Markdown
    Markdown --> URL
    URL --> Variable
    Variable --> Approved[Approved]
    Placeholder -->|fail| Rejected[Rejected]
    HTML -->|fail| Rejected
    Markdown -->|fail| Rejected
    URL -->|fail| Rejected
    Variable -->|fail| Rejected
```

## Translation memory

```mermaid
flowchart TD
    Startup[TranslationMemory startup] --> Schema[Create SQLite schema]
    Schema --> Legacy{Legacy JSON exists?}
    Legacy -->|no| Ready[Ready]
    Legacy -->|yes| Migrated{Migration marker exists?}
    Migrated -->|yes| Ready
    Migrated -->|no| Import[Insert missing JSON entries]
    Import --> Marker[Write migration marker]
    Marker --> Ready
```
