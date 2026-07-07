from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import polib

from po_localizer.validators import ValidationPipeline


@dataclass(frozen=True)
class ValidationIssue:
    entry_number: int
    source: str
    translation: str
    validator: str
    message: str
    plural_index: int | None = None


@dataclass(frozen=True)
class POCheckResult:
    path: Path
    checked_translations: int
    skipped_untranslated: int
    issues: tuple[ValidationIssue, ...]

    @property
    def is_valid(self) -> bool:
        return not self.issues

    @property
    def issue_counts(self) -> Counter[str]:
        return Counter(issue.validator for issue in self.issues)


class POChecker:
    def __init__(
        self,
        validator: ValidationPipeline | None = None,
    ) -> None:
        self.validator = validator or ValidationPipeline()

    def check(self, path: str | Path) -> POCheckResult:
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

        issues: list[ValidationIssue] = []
        checked_translations = 0
        skipped_untranslated = 0

        for entry_number, entry in enumerate(po, start=1):
            if entry.obsolete:
                continue

            translations = self._entry_translations(entry)

            if not translations:
                skipped_untranslated += 1
                continue

            for source, target, plural_index in translations:
                checked_translations += 1
                validation = self.validator.validate(source, target)

                if validation.ok:
                    continue

                issues.append(
                    ValidationIssue(
                        entry_number=entry_number,
                        source=source,
                        translation=target,
                        validator=(
                            validation.validator or "unknown"
                        ),
                        message=validation.message,
                        plural_index=plural_index,
                    )
                )

        return POCheckResult(
            path=po_path,
            checked_translations=checked_translations,
            skipped_untranslated=skipped_untranslated,
            issues=tuple(issues),
        )

    def _entry_translations(
        self,
        entry: polib.POEntry,
    ) -> list[tuple[str, str, int | None]]:
        if entry.msgid_plural:
            translations = []

            for plural_index, target in sorted(
                entry.msgstr_plural.items()
            ):
                if not target.strip():
                    continue

                source = (
                    entry.msgid
                    if plural_index == 0
                    else entry.msgid_plural
                )
                translations.append(
                    (source, target, plural_index)
                )

            return translations

        if not entry.msgstr.strip():
            return []

        return [(entry.msgid, entry.msgstr, None)]