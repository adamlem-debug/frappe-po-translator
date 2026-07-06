import re

PLACEHOLDER_RE = re.compile(r"(\{[0-9a-zA-Z_]+\}|\{\{.*?\}\}|%\([^)]+\)s|%s|%d)")


def placeholders(text: str) -> list[str]:
    return sorted(PLACEHOLDER_RE.findall(text or ""))


def is_safe_translation(source: str, translated: str) -> bool:
    return placeholders(source) == placeholders(translated)