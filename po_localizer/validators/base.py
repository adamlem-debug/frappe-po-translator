from collections import Counter
from collections.abc import Callable, Hashable, Iterable
from dataclasses import dataclass
from typing import TypeVar


T = TypeVar("T", bound=Hashable)


@dataclass
class ValidationResult:
    ok: bool
    message: str = ""
    validator: str | None = None


class Validator:
    name = "base"

    def validate(self, source: str, target: str) -> ValidationResult:
        raise NotImplementedError


def build_mismatch_result(
    label: str,
    source_items: Iterable[T],
    target_items: Iterable[T],
    *,
    display: Callable[[T], str] = str,
) -> ValidationResult:
    source_counter = Counter(source_items)
    target_counter = Counter(target_items)

    if source_counter == target_counter:
        return ValidationResult(ok=True)

    missing = source_counter - target_counter
    unexpected = target_counter - source_counter

    details = []

    if missing:
        details.append(
            "Missing from translation: "
            f"{_format_counter(missing, display)}"
        )

    if unexpected:
        details.append(
            "Unexpected in translation: "
            f"{_format_counter(unexpected, display)}"
        )

    return ValidationResult(
        ok=False,
        message=f"{label} mismatch. {' '.join(details)}",
    )


def _format_counter(
    values: Counter[T],
    display: Callable[[T], str],
) -> str:
    formatted = []

    for value, count in values.items():
        rendered = display(value)

        if count > 1:
            rendered = f"{rendered} (×{count})"

        formatted.append(rendered)

    return ", ".join(formatted)