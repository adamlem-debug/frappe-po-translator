import re
from collections import Counter

from po_localizer.validators.base import ValidationResult, Validator


VARIABLE_RE = re.compile(
    r"""
    (?<!\\)              # Ignore escaped dollar signs
    \$
    (?:
        \{
            [A-Za-z_][A-Za-z0-9_]*
        \}
        |
        [A-Za-z_][A-Za-z0-9_]*
    )
    """,
    re.VERBOSE,
)


class VariableValidator(Validator):
    name = "variable"

    def variables(self, text: str) -> list[str]:
        return VARIABLE_RE.findall(text or "")

    def validate(self, source: str, target: str) -> ValidationResult:
        source_variables = self.variables(source)
        target_variables = self.variables(target)

        if Counter(source_variables) != Counter(target_variables):
            return ValidationResult(
                ok=False,
                message=(
                    "Variable mismatch: "
                    f"source={source_variables}, target={target_variables}"
                ),
            )

        return ValidationResult(ok=True)