import re

from po_localizer.validators.base import (
    ValidationResult,
    Validator,
    build_mismatch_result,
)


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
        return build_mismatch_result(
            "Variable",
            self.variables(source),
            self.variables(target),
        )