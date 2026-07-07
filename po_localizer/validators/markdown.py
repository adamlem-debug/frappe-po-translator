import re
from dataclasses import dataclass

from po_localizer.validators.base import (
    ValidationResult,
    Validator,
    build_mismatch_result,
)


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
        return build_mismatch_result(
            "Fenced code block",
            self._fenced_code_blocks(source),
            self._fenced_code_blocks(target),
            display=self._display_code_block,
        )

    def _validate_inline_code(
        self,
        source: str,
        target: str,
    ) -> ValidationResult:
        source_without_blocks = self._remove_fenced_code_blocks(source)
        target_without_blocks = self._remove_fenced_code_blocks(target)

        return build_mismatch_result(
            "Inline code",
            self._inline_code(source_without_blocks),
            self._inline_code(target_without_blocks),
            display=lambda code: f"`{code}`",
        )

    def _validate_images(
        self,
        source: str,
        target: str,
    ) -> ValidationResult:
        return build_mismatch_result(
            "Markdown image",
            self._image_targets(source),
            self._image_targets(target),
            display=self._display_link_target,
        )

    def _validate_links(
        self,
        source: str,
        target: str,
    ) -> ValidationResult:
        return build_mismatch_result(
            "Markdown link",
            self._link_targets(source),
            self._link_targets(target),
            display=self._display_link_target,
        )

    def _validate_autolinks(
        self,
        source: str,
        target: str,
    ) -> ValidationResult:
        return build_mismatch_result(
            "Markdown autolink",
            self._autolinks(source),
            self._autolinks(target),
            display=lambda destination: f"<{destination}>",
        )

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
    
    def _display_code_block(self, block: CodeBlock) -> str:
        fence = block.fence_character * block.fence_length
        preview = block.content.replace("\n", "\\n")

        if len(preview) > 60:
            preview = f"{preview[:57]}..."

        return f"{fence}{preview}{fence}"

    def _display_link_target(self, target: LinkTarget) -> str:
        if target.title:
            return f"{target.destination} {target.title}"

        return target.destination