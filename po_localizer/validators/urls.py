import re
from collections import Counter

from po_localizer.validators.base import ValidationResult, Validator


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
        source_urls = self.urls(source)
        target_urls = self.urls(target)

        if Counter(source_urls) != Counter(target_urls):
            return ValidationResult(
                ok=False,
                message=(
                    "URL mismatch: "
                    f"source={source_urls}, target={target_urls}"
                ),
            )

        return ValidationResult(ok=True)

    def _normalize_url(self, url: str) -> str:
        return url.rstrip(TRAILING_PUNCTUATION)