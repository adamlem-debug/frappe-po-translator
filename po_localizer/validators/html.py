import re

from po_localizer.validators.base import (
    ValidationResult,
    Validator,
    build_mismatch_result,
)


HTML_TAG_RE = re.compile(r"</?([a-zA-Z][a-zA-Z0-9]*)\b[^>]*>")


class HTMLValidator(Validator):
    name = "html"

    def tags(self, text: str) -> list[str]:
        return HTML_TAG_RE.findall(text or "")

    def validate(self, source: str, target: str) -> ValidationResult:
        return build_mismatch_result(
            "HTML tag",
            self.tags(source),
            self.tags(target),
            display=lambda tag: f"<{tag}>",
        )