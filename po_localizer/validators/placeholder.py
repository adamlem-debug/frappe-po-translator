import re

from po_localizer.validators.base import ValidationResult, Validator

PLACEHOLDER_RE = re.compile(r"(\{[0-9a-zA-Z_]+\}|\{\{.*?\}\}|%\([^)]+\)s|%s|%d)")


class PlaceholderValidator(Validator):
    name = "placeholder"

    def placeholders(self, text: str) -> list[str]:
        return sorted(PLACEHOLDER_RE.findall(text or ""))

    def validate(self, source: str, target: str) -> ValidationResult:
        source_placeholders = self.placeholders(source)
        target_placeholders = self.placeholders(target)

        if source_placeholders != target_placeholders:
            return ValidationResult(
                ok=False,
                message=(
                    "Placeholder mismatch: "
                    f"source={source_placeholders}, target={target_placeholders}"
                ),
            )

        return ValidationResult(ok=True)