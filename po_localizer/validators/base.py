from dataclasses import dataclass


@dataclass
class ValidationResult:
    ok: bool
    message: str = ""


class Validator:
    name = "base"

    def validate(self, source: str, target: str) -> ValidationResult:
        raise NotImplementedError