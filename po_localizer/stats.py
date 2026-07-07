from dataclasses import dataclass
from pathlib import Path

import polib

from po_localizer.validators.html import HTMLValidator
from po_localizer.validators.markdown import (
    AUTOLINK_RE,
    FENCED_CODE_RE,
    IMAGE_RE,
    INLINE_CODE_RE,
    LINK_RE,
)
from po_localizer.validators.placeholder import PlaceholderValidator
from po_localizer.validators.urls import URLValidator
from po_localizer.validators.variable import VariableValidator


@dataclass(frozen=True)
class POStatistics:
    path: Path
    total_entries: int
    active_entries: int
    translated_entries: int
    untranslated_entries: int
    fuzzy_entries: int
    obsolete_entries: int
    plural_entries: int
    commented_entries: int
    placeholder_entries: int
    html_entries: int
    markdown_entries: int
    url_entries: int
    variable_entries: int

    @property
    def completion_percentage(self) -> float:
        if self.active_entries == 0:
            return 100.0

        return (
            self.translated_entries
            / self.active_entries
            * 100
        )


class POStatisticsAnalyzer:
    def __init__(self) -> None:
        self.placeholder_validator = PlaceholderValidator()
        self.html_validator = HTMLValidator()
        self.url_validator = URLValidator()
        self.variable_validator = VariableValidator()

    def analyze(self, path: str | Path) -> POStatistics:
        po_path = Path(path)

        if not po_path.is_file():
            raise FileNotFoundError(
                f"PO file does not exist: {po_path}"
            )

        try:
            po = polib.pofile(str(po_path))
        except Exception as error:
            raise ValueError(
                f"Could not parse PO file {po_path}: {error}"
            ) from error

        active_entries = [
            entry
            for entry in po
            if not entry.obsolete
        ]

        return POStatistics(
            path=po_path,
            total_entries=len(po),
            active_entries=len(active_entries),
            translated_entries=sum(
                1
                for entry in active_entries
                if entry.translated()
            ),
            untranslated_entries=sum(
                1
                for entry in active_entries
                if not entry.translated()
            ),
            fuzzy_entries=sum(
                1
                for entry in active_entries
                if "fuzzy" in entry.flags
            ),
            obsolete_entries=sum(
                1
                for entry in po
                if entry.obsolete
            ),
            plural_entries=sum(
                1
                for entry in active_entries
                if entry.msgid_plural
            ),
            commented_entries=sum(
                1
                for entry in active_entries
                if entry.comment or entry.tcomment
            ),
            placeholder_entries=self._count_matching_entries(
                active_entries,
                self._contains_placeholder,
            ),
            html_entries=self._count_matching_entries(
                active_entries,
                self._contains_html,
            ),
            markdown_entries=self._count_matching_entries(
                active_entries,
                self._contains_markdown,
            ),
            url_entries=self._count_matching_entries(
                active_entries,
                self._contains_url,
            ),
            variable_entries=self._count_matching_entries(
                active_entries,
                self._contains_variable,
            ),
        )

    def _count_matching_entries(
        self,
        entries: list[polib.POEntry],
        predicate,
    ) -> int:
        return sum(
            1
            for entry in entries
            if predicate(entry.msgid)
        )

    def _contains_placeholder(self, text: str) -> bool:
        return bool(
            self.placeholder_validator.placeholders(text)
        )

    def _contains_html(self, text: str) -> bool:
        return bool(self.html_validator.tags(text))

    def _contains_markdown(self, text: str) -> bool:
        return any(
            pattern.search(text or "")
            for pattern in (
                FENCED_CODE_RE,
                INLINE_CODE_RE,
                IMAGE_RE,
                LINK_RE,
                AUTOLINK_RE,
            )
        )

    def _contains_url(self, text: str) -> bool:
        return bool(self.url_validator.urls(text))

    def _contains_variable(self, text: str) -> bool:
        return bool(
            self.variable_validator.variables(text)
        )
