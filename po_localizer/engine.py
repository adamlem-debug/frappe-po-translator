import json
import sys
import time
from collections import Counter
from pathlib import Path

import polib
from openai import OpenAI

from po_localizer.config import OPENAI_API_KEY, OPENAI_MODEL
from po_localizer.validators import ValidationPipeline
from po_localizer.models import TranslationBatch
from po_localizer.cost import estimate_cost
from po_localizer.terminal import Terminal



class LocalizationEngine:
    def __init__(
        self,
        glossary: dict,
        memory,
        batch_size: int = 50,
        terminal: Terminal | None = None,
    ):
        self.glossary = glossary
        self.memory = memory
        self.batch_size = batch_size
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.validator = ValidationPipeline()
        self.terminal = terminal or Terminal()

    def translate_batch(self, batch, max_retries: int = 3):
        items = [{"id": i, "text": e.msgid} for i, e in enumerate(batch)]

        prompt = f"""
You are a professional Czech software localization translator.

Translate English UI strings into natural Czech.

Rules:
- Return JSON only.
- Preserve placeholders exactly.
- Preserve HTML tags and Markdown.
- Do not translate product names like Frappe, ERPNext, Twilio, Exotel.
- Use consistent terminology from this glossary:
{json.dumps(self.glossary, ensure_ascii=False, indent=2)}

Return exactly:
{{
  "translations": [
    {{"id": 0, "translation": "..."}}
  ]
}}

Strings:
{json.dumps(items, ensure_ascii=False, indent=2)}
"""

        last_error = None

        for attempt in range(1, max_retries + 1):
            try:
                response = self.client.responses.parse(
                    model=OPENAI_MODEL,
                    input=prompt,
                    text_format=TranslationBatch,
                )

                data = response.output_parsed
                return {x.id: x.translation for x in data.translations}

            except Exception as error:
                last_error = error
                wait_seconds = 2 ** attempt

                self.terminal.print_retry(
                    attempt=attempt,
                    max_retries=max_retries,
                    error=error,
                    wait_seconds=(
                        wait_seconds
                        if attempt < max_retries
                        else None
                    ),
                )

                if attempt < max_retries:
                    time.sleep(wait_seconds)

        raise last_error

    def translate_file(
        self,
        input_path: str,
        output_path: str | None = None,
        limit: int | None = None,
        assume_yes: bool = False,
    ):
        input_path = Path(input_path)
        output_path = Path(output_path) if output_path else input_path.with_name(input_path.stem + "_translated.po")

        if not input_path.exists():
            self.terminal.print_file_error(
                title="Could not open PO file",
                path=input_path,
                reason="File does not exist.",
                tip="po-localizer translate path/to/translations.po",
            )
            return

        try:
            po = polib.pofile(str(input_path))
            self.terminal.debug(f"Loaded PO file: {input_path}")
        except Exception as error:
            self.terminal.print_file_error(
                title="Could not parse PO file",
                path=input_path,
                reason=str(error),
                tip="Make sure the file is a valid GNU gettext .po file.",
            )
            return
        untranslated = [
            entry
            for entry in po
            if entry.msgid and not entry.msgstr and not entry.obsolete
        ]

        if limit:
            untranslated = untranslated[:limit]

        self.terminal.debug(
            f"Selected {len(untranslated)} untranslated entries."
        )

        translated = 0
        skipped = 0
        validation_failures: Counter[str] = Counter()
        api_needed = []

        for entry in untranslated:
            cached = self.memory.get(entry.msgid)
            if cached and self.validator.validate(entry.msgid, cached).ok:
                entry.msgstr = cached
                translated += 1
            else:
                api_needed.append(entry)

        self.terminal.debug(
            f"Translation memory hits: {translated}"
        )
        self.terminal.debug(
            f"Translation memory misses: {len(api_needed)}"
        )

        self.terminal.print_project_summary(
            untranslated=len(untranslated),
            model=OPENAI_MODEL,
            output_path=output_path,
            loaded_from_memory=translated,
            api_needed=len(api_needed),
        )

        if api_needed:
            estimate = estimate_cost(
                strings=[entry.msgid for entry in api_needed],
                model=OPENAI_MODEL,
                batch_size=self.batch_size,
            )

            self.terminal.print_cost_estimate(
                model=OPENAI_MODEL,
                strings=estimate.strings,
                batches=estimate.batches,
                input_tokens=estimate.estimated_input_tokens,
                output_tokens=estimate.estimated_output_tokens,
                input_price_per_million=(
                    estimate.input_price_per_million
                ),
                output_price_per_million=(
                    estimate.output_price_per_million
                ),
                input_cost_usd=estimate.estimated_input_cost_usd,
                output_cost_usd=estimate.estimated_output_cost_usd,
                total_cost_usd=estimate.estimated_cost_usd,
                cost_per_batch_usd=(
                    estimate.estimated_cost_per_batch_usd
                ),
            )

            if (
                not assume_yes
                and not self.terminal.confirm_translation()
            ):
                self.terminal.print_cancelled()
                return

        if api_needed:
            batch_starts = range(
                0,
                len(api_needed),
                self.batch_size,
            )
            total_batches = len(batch_starts)

            self.terminal.debug(
                f"Prepared {total_batches} API batches "
                f"with batch size {self.batch_size}."
            )

            with self.terminal.translation_progress(
                total_batches
            ) as advance:
                for start in batch_starts:
                    batch = api_needed[
                        start:start + self.batch_size
                    ]
                    batch_number = (start // self.batch_size) + 1

                    self.terminal.debug(
                        f"Starting batch {batch_number}/"
                        f"{total_batches} with {len(batch)} entries."
                    )

                    try:
                        result = self.translate_batch(batch)
                    except Exception as error:
                        self.terminal.print_api_error(error)
                        po.save(str(output_path))
                        self.memory.save()
                        sys.exit(1)

                    for i, entry in enumerate(batch):
                        translated_text = result.get(i, "").strip()

                        if not translated_text:
                            skipped += 1
                            continue

                        validation = self.validator.validate(
                            entry.msgid,
                            translated_text,
                        )

                        if not validation.ok:
                            self.terminal.print_validation_failure(
                                message=validation.message,
                                source=entry.msgid,
                                target=translated_text,
                            )

                            validator_name = (
                                validation.validator or "unknown"
                            )
                            validation_failures[
                                validator_name
                            ] += 1

                            skipped += 1
                            continue

                        entry.msgstr = translated_text
                        self.memory.set(
                            entry.msgid,
                            translated_text,
                        )
                        translated += 1

                    po.save(str(output_path))
                    self.memory.save()
                    self.terminal.debug(
                        f"Saved checkpoint after batch "
                        f"{batch_number}/{total_batches}."
                    )
                    advance()
                    time.sleep(0.3)

        po.save(str(output_path))
        self.memory.save()

        self.terminal.debug(f"Saved final PO file: {output_path}")
        self.terminal.debug("Saved translation memory.")

        self.terminal.print_result(
            translated=translated,
            skipped=skipped,
            output_path=output_path,
        )
        self.terminal.print_validation_summary(validation_failures)