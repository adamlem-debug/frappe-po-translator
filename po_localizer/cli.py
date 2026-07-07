import argparse

from po_localizer.engine import LocalizationEngine
from po_localizer.glossary import Glossary, load_glossary
from po_localizer.check import POChecker
from po_localizer.memory import TranslationMemory
from po_localizer.review import ReviewSession
from po_localizer.stats import POStatisticsAnalyzer
from po_localizer.terminal import OutputMode, Terminal


def build_parser() -> argparse.ArgumentParser:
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

    stats_parser = subparsers.add_parser(
        "stats",
        help="Show statistics for a PO file.",
    )
    stats_parser.add_argument("input")

    check_parser = subparsers.add_parser(
        "check",
        help="Validate translated entries in a PO file.",
    )
    check_parser.add_argument("input")



    review_parser = subparsers.add_parser(
        "review",
        help="Interactively review existing translations.",
    )
    review_parser.add_argument("input")
    review_parser.add_argument("--output", default=None)
    review_parser.add_argument("--limit", type=int, default=None)

    glossary_parser = subparsers.add_parser(
        "glossary",
        help="Manage glossary entries.",
    )
    glossary_parser.add_argument(
        "--file",
        default="glossaries/frappe_cs.json",
        help="Glossary JSON file.",
    )
    glossary_subparsers = glossary_parser.add_subparsers(
        dest="glossary_command",
        required=True,
    )

    glossary_list = glossary_subparsers.add_parser(
        "list",
        help="List or search glossary entries.",
    )
    glossary_list.add_argument(
        "query",
        nargs="?",
        default=None,
    )

    glossary_set = glossary_subparsers.add_parser(
        "set",
        help="Add or update a glossary entry.",
    )
    glossary_set.add_argument("source")
    glossary_set.add_argument("target")

    glossary_remove = glossary_subparsers.add_parser(
        "remove",
        help="Remove a glossary entry.",
    )
    glossary_remove.add_argument("source")

    glossary_import = glossary_subparsers.add_parser(
        "import",
        help="Import glossary entries from JSON.",
    )
    glossary_import.add_argument("path")
    glossary_import.add_argument(
        "--overwrite",
        action="store_true",
    )

    glossary_export = glossary_subparsers.add_parser(
        "export",
        help="Export glossary entries to JSON.",
    )
    glossary_export.add_argument("path")

    memory_parser = subparsers.add_parser(
        "memory",
        help="Manage translation memory.",
    )
    memory_subparsers = memory_parser.add_subparsers(
        dest="memory_command",
        required=True,
    )

    search_parser = memory_subparsers.add_parser(
        "search",
        help="Search source and target text.",
    )
    search_parser.add_argument("query")
    search_parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of results.",
    )

    import_parser = memory_subparsers.add_parser(
        "import",
        help="Import translations from JSON.",
    )
    import_parser.add_argument("path")
    import_parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing translations with imported values.",
    )

    export_parser = memory_subparsers.add_parser(
        "export",
        help="Export translations to JSON.",
    )
    export_parser.add_argument("path")

    memory_subparsers.add_parser(
        "stats",
        help="Show translation-memory statistics.",
    )

    clear_parser = memory_subparsers.add_parser(
        "clear",
        help="Delete all translation-memory entries.",
    )
    clear_parser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="Skip the confirmation prompt.",
    )

    return parser


def resolve_output_mode(args: argparse.Namespace) -> OutputMode:
    if getattr(args, "quiet", False):
        return OutputMode.QUIET

    if getattr(args, "verbose", False):
        return OutputMode.VERBOSE

    return OutputMode.NORMAL


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "translate":
        glossary = load_glossary(args.glossary)
        memory = TranslationMemory()
        terminal = Terminal(mode=resolve_output_mode(args))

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
        return

    terminal = Terminal()

    if args.command == "stats":
        try:
            statistics = POStatisticsAnalyzer().analyze(
                args.input
            )
            terminal.print_po_statistics(statistics)
        except (OSError, ValueError) as error:
            terminal.print_command_error(
                title="Could not analyze PO file",
                message=str(error),
            )
            raise SystemExit(1) from error

        return

    if args.command == "check":
        try:
            result = POChecker().check(args.input)
            terminal.print_po_check_result(result)
        except (OSError, ValueError) as error:
            terminal.print_command_error(
                title="Could not check PO file",
                message=str(error),
            )
            raise SystemExit(1) from error

        if not result.is_valid:
            raise SystemExit(1)

        return

    if args.command == "review":
        try:
            result = ReviewSession(terminal).run(
                input_path=args.input,
                output_path=args.output,
                limit=args.limit,
            )
            terminal.print_review_result(result)
        except (OSError, ValueError) as error:
            terminal.print_command_error(
                title="Could not review PO file",
                message=str(error),
            )
            raise SystemExit(1) from error
        return

    if args.command == "glossary":
        glossary = Glossary(args.file)

        try:
            if args.glossary_command == "list":
                entries = glossary.list_entries(args.query)
                terminal.print_glossary_entries(
                    path=args.file,
                    entries=entries,
                    query=args.query,
                )
                return

            if args.glossary_command == "set":
                glossary.set(args.source, args.target)
                terminal.success(
                    f'Glossary entry saved: "{args.source}".'
                )
                return

            if args.glossary_command == "remove":
                removed = glossary.remove(args.source)

                if removed:
                    terminal.success(
                        f'Glossary entry removed: "{args.source}".'
                    )
                else:
                    terminal.warning(
                        f'Glossary entry not found: "{args.source}".'
                    )
                return

            if args.glossary_command == "import":
                result = glossary.import_json(
                    args.path,
                    overwrite=args.overwrite,
                )
                terminal.print_glossary_import_result(
                    path=args.path,
                    result=result,
                    overwrite=args.overwrite,
                )
                return

            if args.glossary_command == "export":
                exported = glossary.export_json(args.path)
                terminal.success(
                    f"Exported {exported} glossary entries "
                    f"to {args.path}."
                )
                return
        except (OSError, ValueError) as error:
            terminal.print_command_error(
                title="Glossary error",
                message=str(error),
            )
            raise SystemExit(1) from error

    if args.command == "memory":
        memory = TranslationMemory()

        try:
            if args.memory_command == "search":
                entries = memory.search(
                    query=args.query,
                    limit=args.limit,
                )
                terminal.print_memory_search_results(
                    query=args.query,
                    entries=entries,
                )
                return

            if args.memory_command == "import":
                result = memory.import_json(
                    args.path,
                    overwrite=args.overwrite,
                )
                terminal.print_memory_import_result(
                    path=args.path,
                    result=result,
                    overwrite=args.overwrite,
                )
                return

            if args.memory_command == "export":
                exported = memory.export_json(args.path)
                terminal.print_memory_export_result(
                    path=args.path,
                    exported=exported,
                )
                return

            if args.memory_command == "stats":
                terminal.print_memory_statistics(
                    memory.statistics()
                )
                return

            if args.memory_command == "clear":
                if (
                    not args.yes
                    and not terminal.confirm_memory_clear()
                ):
                    terminal.print_cancelled()
                    return

                deleted = memory.clear()
                terminal.print_memory_clear_result(deleted)
                return
        except (OSError, ValueError) as error:
            terminal.print_memory_error(str(error))
            raise SystemExit(1) from error


if __name__ == "__main__":
    main()