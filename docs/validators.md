# Validation pipeline

The validation pipeline rejects translations that alter protected structures.

Current validators:

- `PlaceholderValidator`
- `HTMLValidator`
- `MarkdownValidator`
- `URLValidator`
- `VariableValidator`

Validators return `ValidationResult`. The pipeline stops at the first failing validator and attaches the validator name.

## Placeholders

Protects formats including:

```text
{name}
{0}
{{ variable }}
%(name)s
%s
%d
```

Order may change, but values and duplicate counts must match.

## HTML

Compares HTML tag names found in source and target.

Example:

```html
<strong>Hello</strong>
```

The validator protects tag presence/count, not full DOM correctness or attributes.

## Markdown

Protects:

- inline code
- fenced code blocks
- link destinations and optional titles
- image destinations and optional titles
- autolinks

Visible link text and image alt text may be translated.

Headings, lists, emphasis, and blockquotes are not currently enforced.

## URLs

Protects:

- `http://`
- `https://`
- `ftp://`
- `mailto:`
- `www.` URLs

Common trailing sentence punctuation is ignored.

## Variables

Protects shell-style variables:

```text
$HOME
${DATABASE_URL}
```

Escaped forms such as `\$HOME` are ignored.

## Failure behavior

During translation:

- invalid output is not written
- the entry is counted as skipped
- a diagnostic is printed
- failures are summarized by validator

During `check`:

- all translated entries are inspected
- issues are reported
- exit code is `1` if any issue exists

During `review`:

- edited text must pass validation before it can be accepted
