from po_localizer.validators.base import ValidationResult, Validator
from po_localizer.validators.html import HTMLValidator
from po_localizer.validators.markdown import MarkdownValidator
from po_localizer.validators.placeholder import PlaceholderValidator
from po_localizer.validators.urls import URLValidator
from po_localizer.validators.variable import VariableValidator


class ValidationPipeline:
    def __init__(self, validators: list[Validator] | None = None):
        self.validators = validators or [
            PlaceholderValidator(),
            HTMLValidator(),
            MarkdownValidator(),
            URLValidator(),
            VariableValidator(),
        ]

    def validate(self, source: str, target: str) -> ValidationResult:
        for validator in self.validators:
            result = validator.validate(source, target)

            if not result.ok:
                return ValidationResult(
                    ok=False,
                    message=f"{validator.name}: {result.message}",
                    validator=validator.name,
                )

        return ValidationResult(ok=True)