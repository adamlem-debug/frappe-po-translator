import re

from po_localizer.validators.base import (
    ValidationResult,
    Validator,
    build_mismatch_result,
)


URL_RE = re.compile(
    r"""
    (?:
        \b(?:https?://|ftp://|mailto:)
        [^\s<>"'`\])]+
        |
        \bwww\.
        [^\s<>"'`\])]+
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)

TRAILING_PUNCTUATION = ".,;:!?"


class URLValidator(Validator):
    name = "url"

    def urls(self, text: str) -> list[str]:
        return [
            self._normalize_url(match.group(0))
            for match in URL_RE.finditer(text or "")
        ]

    def validate(self, source: str, target: str) -> ValidationResult:
        return build_mismatch_result(
            "URL",
            self.urls(source),
            self.urls(target),
        )

    def _normalize_url(self, url: str) -> str:
        return url.rstrip(TRAILING_PUNCTUATION)