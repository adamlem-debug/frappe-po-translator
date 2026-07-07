import re

from po_localizer.validators.base import (
    ValidationResult,
    Validator,
    build_mismatch_result,
)


PLACEHOLDER_RE = re.compile(
    r"(\{[0-9a-zA-Z_]+\}|\{\{.*?\}\}|%\([^)]+\)s|%s|%d)"
)


class PlaceholderValidator(Validator):
    name = "placeholder"

    def placeholders(self, text: str) -> list[str]:
        return PLACEHOLDER_RE.findall(text or "")

    def validate(self, source: str, target: str) -> ValidationResult:
        return build_mismatch_result(
            "Placeholder",
            self.placeholders(source),
            self.placeholders(target),
        )