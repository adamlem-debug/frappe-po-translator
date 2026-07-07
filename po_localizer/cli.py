import argparse

from po_localizer.engine import LocalizationEngine
from po_localizer.glossary import load_glossary
from po_localizer.memory import TranslationMemory


def main():
    parser = argparse.ArgumentParser(prog="po-localizer")
    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    translate_parser = subparsers.add_parser("translate")
    translate_parser.add_argument("input")
    translate_parser.add_argument("--output", default=None)
    translate_parser.add_argument("--limit", type=int, default=None)
    translate_parser.add_argument(
        "--batch-size",
        type=int,
        default=50,
    )
    translate_parser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="Skip the confirmation prompt.",
    )
    translate_parser.add_argument(
        "--glossary",
        default="glossaries/frappe_cs.json",
    )

    args = parser.parse_args()

    if args.command == "translate":
        glossary = load_glossary(args.glossary)
        memory = TranslationMemory()

        translator = LocalizationEngine(
            glossary=glossary,
            memory=memory,
            batch_size=args.batch_size,
        )

        translator.translate_file(
            input_path=args.input,
            output_path=args.output,
            limit=args.limit,
            assume_yes=args.yes,
        )


if __name__ == "__main__":
    main()