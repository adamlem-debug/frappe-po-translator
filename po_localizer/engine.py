import json
import sys
import time
from collections import Counter
from pathlib import Path

import polib
from openai import OpenAI
from tqdm import tqdm

from po_localizer.config import OPENAI_API_KEY, OPENAI_MODEL
from po_localizer.validators import ValidationPipeline
from po_localizer.models import TranslationBatch
from po_localizer.cost import estimate_cost



class LocalizationEngine:
    def __init__(self, glossary: dict, memory, batch_size: int = 50):
        self.glossary = glossary
        self.memory = memory
        self.batch_size = batch_size
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.validator = ValidationPipeline()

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
                print(f"Batch failed, attempt {attempt}/{max_retries}: {error}")

                if attempt < max_retries:
                    print(f"Retrying in {wait_seconds}s...")
                    time.sleep(wait_seconds)

        raise last_error
    
    def _print_validation_summary(
        self,
        failures: Counter[str],
    ) -> None:
        print("\nValidation summary")
        print("------------------")

        if not failures:
            print("No validation failures.")
            return

        print(f"Total failures: {sum(failures.values())}")

        for validator_name, count in failures.items():
            print(f"{validator_name}: {count}")

    def translate_file(self, input_path: str, output_path: str | None = None, limit: int | None = None):
        input_path = Path(input_path)
        output_path = Path(output_path) if output_path else input_path.with_name(input_path.stem + "_translated.po")

        if not input_path.exists():
            print("\nError: Could not open PO file")
            print(f"File: {input_path}")
            print("Reason: File does not exist.")
            print("\nTip:")
            print("po-localizer translate path/to/translations.po")
            return

        try:
            po = polib.pofile(str(input_path))
        except Exception as error:
            print("\nError: Could not parse PO file")
            print(f"File: {input_path}")
            print(f"Reason: {error}")
            print("\nTip:")
            print("Make sure the file is a valid GNU gettext .po file.")
            return
        untranslated = [e for e in po if e.msgid and not e.msgstr and not e.obsolete]

        if limit:
            untranslated = untranslated[:limit]

        print(f"Found {len(untranslated)} untranslated strings.")
        print(f"Model: {OPENAI_MODEL}")
        print(f"Output: {output_path}")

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

        print(f"Loaded from memory: {translated}")
        print(f"Need API translation: {len(api_needed)}")

        if api_needed:
            estimate = estimate_cost(
                strings=[e.msgid for e in api_needed],
                model=OPENAI_MODEL,
                batch_size=self.batch_size,
            )

            print("\nCost estimate")
            print("-------------")
            print(f"Strings: {estimate.strings}")
            print(f"Batches: {estimate.batches}")
            print(f"Estimated input tokens: {estimate.estimated_input_tokens:,}")
            print(f"Estimated output tokens: {estimate.estimated_output_tokens:,}")
            print(f"Estimated cost: ${estimate.estimated_cost_usd:.4f}")

            confirm = input("\nProceed? [y/N]: ").strip().lower()
            if confirm not in ("y", "yes"):
                print("Cancelled.")
                return

        for start in tqdm(range(0, len(api_needed), self.batch_size), desc="Translating"):
            batch = api_needed[start:start + self.batch_size]

            try:
                result = self.translate_batch(batch)
            except Exception as e:
                print("\nAPI error:", e)
                print("Saving progress before exit...")
                po.save(str(output_path))
                self.memory.save()
                sys.exit(1)

            for i, entry in enumerate(batch):
                translated_text = result.get(i, "").strip()

                if not translated_text:
                    skipped += 1
                    continue

                validation = self.validator.validate(entry.msgid, translated_text)
                if not validation.ok:
                    print("\nValidation failed:")
                    print(validation.message)
                    print("EN:", entry.msgid)
                    print("CZ:", translated_text)

                    validator_name = validation.validator or "unknown"
                    validation_failures[validator_name] += 1

                    skipped += 1
                    continue

                entry.msgstr = translated_text
                self.memory.set(entry.msgid, translated_text)
                translated += 1

            po.save(str(output_path))
            self.memory.save()
            time.sleep(0.3)

        po.save(str(output_path))
        self.memory.save()

        print("\nDone.")
        print(f"Translated: {translated}")
        print(f"Skipped: {skipped}")
        print(f"Saved: {output_path}")

        self._print_validation_summary(validation_failures)