import re

from po_localizer.validators.base import ValidationResult, Validator

HTML_TAG_RE = re.compile(r"</?([a-zA-Z][a-zA-Z0-9]*)\b[^>]*>")


class HTMLValidator(Validator):
    name = "html"

    def tags(self, text: str) -> list[str]:
        return sorted(HTML_TAG_RE.findall(text or ""))

    def validate(self, source: str, target: str) -> ValidationResult:
        source_tags = self.tags(source)
        target_tags = self.tags(target)

        if source_tags != target_tags:
            return ValidationResult(
                ok=False,
                message=f"HTML tag mismatch: source={source_tags}, target={target_tags}",
            )

        return ValidationResult(ok=True)