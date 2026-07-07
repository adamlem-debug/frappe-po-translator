# Getting started

## 1. Install the project

```bash
git clone https://github.com/adamlem-debug/frappe-po-translator.git
cd frappe-po-translator
python -m pip install -e .
```

Verify the command:

```bash
po-localizer --help
```

## 2. Configure OpenAI

Create `.env` in the repository root:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-5.5
```

The API key is required only for AI translation. Commands such as `stats`, `check`, `review`, `glossary`, and `memory` do not call OpenAI.

Never commit `.env`.

## 3. Translate a PO file

```bash
po-localizer translate path/to/messages.po
```

By default, the output is written beside the source file as:

```text
messages_translated.po
```

Before making API calls, the command displays:

- untranslated entry count
- translation-memory hits
- number of API translations required
- estimated input/output tokens
- estimated cost
- confirmation prompt

## 4. Verify output

```bash
po-localizer check path/to/messages_translated.po
po-localizer stats path/to/messages_translated.po
```

## 5. Review translations

```bash
po-localizer review path/to/messages_translated.po
```

The default reviewed output is:

```text
messages_translated_reviewed.po
```

## Windows Git Bash example

```bash
po-localizer translate "C:/Users/Admin/Documents/project/locale/cs.po"
```

Forward slashes are recommended in Git Bash.
