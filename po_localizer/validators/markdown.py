import re
from collections import Counter
from dataclasses import dataclass

from po_localizer.validators.base import ValidationResult, Validator


FENCED_CODE_RE = re.compile(
    r"""
    (?P<fence>`{3,}|~{3,})       # Opening fence
    [^\n]*                       # Optional language/info string
    \n
    (?P<content>.*?)
    \n
    (?P=fence)                   # Matching closing fence
    """,
    re.DOTALL | re.VERBOSE,
)

INLINE_CODE_RE = re.compile(
    r"(?<!`)(?P<fence>`+)(?!`)(?P<content>.*?)(?<!`)(?P=fence)(?!`)",
    re.DOTALL,
)

IMAGE_RE = re.compile(
    r"""
    !\[
        (?P<label>[^\]]*)
    \]
    \(
        \s*
        (?P<destination>
            <[^>\n]+>
            |
            [^\s)]+
        )
        (?:
            \s+
            (?P<title>
                "(?:[^"\\]|\\.)*"
                |
                '(?:[^'\\]|\\.)*'
                |
                \((?:[^)\\]|\\.)*\)
            )
        )?
        \s*
    \)
    """,
    re.VERBOSE,
)

LINK_RE = re.compile(
    r"""
    (?<!!)
    \[
        (?P<label>[^\]]*)
    \]
    \(
        \s*
        (?P<destination>
            <[^>\n]+>
            |
            [^\s)]+
        )
        (?:
            \s+
            (?P<title>
                "(?:[^"\\]|\\.)*"
                |
                '(?:[^'\\]|\\.)*'
                |
                \((?:[^)\\]|\\.)*\)
            )
        )?
        \s*
    \)
    """,
    re.VERBOSE,
)

AUTOLINK_RE = re.compile(
    r"<(?P<destination>(?:https?://|mailto:)[^>\s]+)>",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class CodeBlock:
    fence_character: str
    fence_length: int
    content: str


@dataclass(frozen=True)
class LinkTarget:
    destination: str
    title: str | None


class MarkdownValidator(Validator):
    name = "markdown"

    def validate(self, source: str, target: str) -> ValidationResult:
        source = source or ""
        target = target or ""

        checks = (
            self._validate_fenced_code_blocks,
            self._validate_inline_code,
            self._validate_images,
            self._validate_links,
            self._validate_autolinks,
        )

        for check in checks:
            result = check(source, target)
            if not result.ok:
                return result

        return ValidationResult(ok=True)

    def _validate_fenced_code_blocks(
        self,
        source: str,
        target: str,
    ) -> ValidationResult:
        source_blocks = self._fenced_code_blocks(source)
        target_blocks = self._fenced_code_blocks(target)

        if Counter(source_blocks) != Counter(target_blocks):
            return ValidationResult(
                ok=False,
                message=(
                    "Fenced code block mismatch: "
                    f"source={source_blocks}, target={target_blocks}"
                ),
            )

        return ValidationResult(ok=True)

    def _validate_inline_code(
        self,
        source: str,
        target: str,
    ) -> ValidationResult:
        source_without_blocks = self._remove_fenced_code_blocks(source)
        target_without_blocks = self._remove_fenced_code_blocks(target)

        source_code = self._inline_code(source_without_blocks)
        target_code = self._inline_code(target_without_blocks)

        if Counter(source_code) != Counter(target_code):
            return ValidationResult(
                ok=False,
                message=(
                    "Inline code mismatch: "
                    f"source={source_code}, target={target_code}"
                ),
            )

        return ValidationResult(ok=True)

    def _validate_images(
        self,
        source: str,
        target: str,
    ) -> ValidationResult:
        source_targets = self._image_targets(source)
        target_targets = self._image_targets(target)

        if Counter(source_targets) != Counter(target_targets):
            return ValidationResult(
                ok=False,
                message=(
                    "Markdown image mismatch: "
                    f"source={source_targets}, target={target_targets}"
                ),
            )

        return ValidationResult(ok=True)

    def _validate_links(
        self,
        source: str,
        target: str,
    ) -> ValidationResult:
        source_targets = self._link_targets(source)
        target_targets = self._link_targets(target)

        if Counter(source_targets) != Counter(target_targets):
            return ValidationResult(
                ok=False,
                message=(
                    "Markdown link mismatch: "
                    f"source={source_targets}, target={target_targets}"
                ),
            )

        return ValidationResult(ok=True)

    def _validate_autolinks(
        self,
        source: str,
        target: str,
    ) -> ValidationResult:
        source_targets = self._autolinks(source)
        target_targets = self._autolinks(target)

        if Counter(source_targets) != Counter(target_targets):
            return ValidationResult(
                ok=False,
                message=(
                    "Markdown autolink mismatch: "
                    f"source={source_targets}, target={target_targets}"
                ),
            )

        return ValidationResult(ok=True)

    def _fenced_code_blocks(self, text: str) -> list[CodeBlock]:
        blocks = []

        for match in FENCED_CODE_RE.finditer(text):
            fence = match.group("fence")
            blocks.append(
                CodeBlock(
                    fence_character=fence[0],
                    fence_length=len(fence),
                    content=match.group("content"),
                )
            )

        return blocks

    def _inline_code(self, text: str) -> list[str]:
        return [
            match.group("content")
            for match in INLINE_CODE_RE.finditer(text)
        ]

    def _image_targets(self, text: str) -> list[LinkTarget]:
        text = self._remove_fenced_code_blocks(text)

        return [
            LinkTarget(
                destination=self._normalize_destination(
                    match.group("destination")
                ),
                title=match.group("title"),
            )
            for match in IMAGE_RE.finditer(text)
        ]

    def _link_targets(self, text: str) -> list[LinkTarget]:
        text = self._remove_fenced_code_blocks(text)

        return [
            LinkTarget(
                destination=self._normalize_destination(
                    match.group("destination")
                ),
                title=match.group("title"),
            )
            for match in LINK_RE.finditer(text)
        ]

    def _autolinks(self, text: str) -> list[str]:
        text = self._remove_fenced_code_blocks(text)

        return [
            match.group("destination")
            for match in AUTOLINK_RE.finditer(text)
        ]

    def _remove_fenced_code_blocks(self, text: str) -> str:
        return FENCED_CODE_RE.sub("", text)

    def _normalize_destination(self, destination: str) -> str:
        if destination.startswith("<") and destination.endswith(">"):
            return destination[1:-1]

        return destination