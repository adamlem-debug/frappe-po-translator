import argparse

from po_localizer.engine import LocalizationEngine
from po_localizer.glossary import load_glossary
from po_localizer.memory import TranslationMemory
from po_localizer.terminal import OutputMode, Terminal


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

    output_group = translate_parser.add_mutually_exclusive_group()

    output_group.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress non-essential terminal output.",
    )
    output_group.add_argument(
        "--verbose",
        action="store_true",
        help="Show additional diagnostic output.",
    )

    translate_parser.add_argument(
        "--glossary",
        default="glossaries/frappe_cs.json",
    )

    args = parser.parse_args()

    if args.quiet:
        output_mode = OutputMode.QUIET
    elif args.verbose:
        output_mode = OutputMode.VERBOSE
    else:
        output_mode = OutputMode.NORMAL

    if args.command == "translate":
        glossary = load_glossary(args.glossary)
        memory = TranslationMemory()
        terminal = Terminal(mode=output_mode)

        translator = LocalizationEngine(
            glossary=glossary,
            memory=memory,
            batch_size=args.batch_size,
            terminal=terminal,
        )

        translator.translate_file(
            input_path=args.input,
            output_path=args.output,
            limit=args.limit,
            assume_yes=args.yes,
        )


if __name__ == "__main__":
    main()