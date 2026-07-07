# Providers

The current translation backend is OpenAI.

Configuration:

```env
OPENAI_API_KEY=...
OPENAI_MODEL=gpt-5.5
```

The engine currently constructs the OpenAI client directly and requests Pydantic Structured Outputs.

Additional providers and a formal provider abstraction have been moved to Future Ideas. They are not part of the v1.0 release plan.

Provider-specific logic should eventually be isolated behind a small interface without changing the validation, memory, or PO-writing layers.
