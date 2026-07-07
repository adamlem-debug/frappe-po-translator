from dataclasses import dataclass
from pathlib import Path

import polib

from po_localizer.terminal import Terminal
from po_localizer.validators import ValidationPipeline


@dataclass(frozen=True)
class ReviewResult:
    output_path: Path
    reviewed: int
    accepted: int
    edited: int
    skipped: int
    stopped_early: bool


class ReviewSession:
    def __init__(
        self,
        terminal: Terminal,
        validator: ValidationPipeline | None = None,
    ) -> None:
        self.terminal = terminal
        self.validator = validator or ValidationPipeline()

    def run(
        self,
        input_path: str | Path,
        output_path: str | Path | None = None,
        limit: int | None = None,
    ) -> ReviewResult:
        source_path = Path(input_path)

        if not source_path.is_file():
            raise FileNotFoundError(
                f"PO file does not exist: {source_path}"
            )

        try:
            po = polib.pofile(str(source_path))
        except Exception as error:
            raise ValueError(
                f"Could not parse PO file {source_path}: {error}"
            ) from error

        destination = (
            Path(output_path)
            if output_path is not None
            else source_path.with_name(
                f"{source_path.stem}_reviewed.po"
            )
        )

        items = self._collect_items(po)
        if limit is not None:
            if limit <= 0:
                raise ValueError("limit must be greater than zero")
            items = items[:limit]

        reviewed = accepted = edited = skipped = 0
        stopped_early = False

        for position, item in enumerate(items, start=1):
            entry, source, target, plural_index = item
            self.terminal.print_review_item(
                position=position,
                total=len(items),
                source=source,
                translation=target,
                plural_index=plural_index,
                references=entry.occurrences,
            )

            while True:
                action = self.terminal.prompt_review_action()

                if action == "accept":
                    self._mark_reviewed(entry)
                    accepted += 1
                    reviewed += 1
                    po.save(str(destination))
                    break

                if action == "edit":
                    replacement = self.terminal.prompt_review_translation(
                        target
                    )
                    validation = self.validator.validate(
                        source, replacement
                    )
                    if not validation.ok:
                        self.terminal.print_validation_failure(
                            message=validation.message,
                            source=source,
                            target=replacement,
                        )
                        continue

                    if plural_index is None:
                        entry.msgstr = replacement
                    else:
                        entry.msgstr_plural[plural_index] = replacement

                    self._mark_reviewed(entry)
                    target = replacement
                    edited += 1
                    reviewed += 1
                    po.save(str(destination))
                    break

                if action == "skip":
                    skipped += 1
                    break

                if action == "quit":
                    stopped_early = True
                    po.save(str(destination))
                    return ReviewResult(
                        output_path=destination,
                        reviewed=reviewed,
                        accepted=accepted,
                        edited=edited,
                        skipped=skipped,
                        stopped_early=stopped_early,
                    )

        po.save(str(destination))
        return ReviewResult(
            output_path=destination,
            reviewed=reviewed,
            accepted=accepted,
            edited=edited,
            skipped=skipped,
            stopped_early=stopped_early,
        )

    def _collect_items(self, po: polib.POFile):
        items = []
        for entry in po:
            if entry.obsolete:
                continue

            if entry.msgid_plural:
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
                    items.append(
                        (entry, source, target, plural_index)
                    )
                continue

            if entry.msgstr.strip():
                items.append((entry, entry.msgid, entry.msgstr, None))

        return items

    def _mark_reviewed(self, entry: polib.POEntry) -> None:
        if "fuzzy" in entry.flags:
            entry.flags.remove("fuzzy")
