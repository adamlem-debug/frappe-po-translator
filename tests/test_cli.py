import pytest

from po_localizer.cli import build_parser, resolve_output_mode
from po_localizer.terminal import OutputMode


def test_parser_supports_all_top_level_commands():
    parser = build_parser()
    assert parser.parse_args(["stats", "file.po"]).command == "stats"
    assert parser.parse_args(["check", "file.po"]).command == "check"
    assert parser.parse_args(["review", "file.po", "--limit", "2"]).limit == 2
    assert parser.parse_args(["glossary", "list"]).glossary_command == "list"
    assert parser.parse_args(["memory", "stats"]).memory_command == "stats"


def test_translate_output_modes_and_yes_flag():
    parser = build_parser()
    quiet = parser.parse_args(["translate", "file.po", "--quiet", "--yes"])
    verbose = parser.parse_args(["translate", "file.po", "--verbose"])
    assert resolve_output_mode(quiet) is OutputMode.QUIET
    assert resolve_output_mode(verbose) is OutputMode.VERBOSE
    assert quiet.yes is True


def test_quiet_and_verbose_are_mutually_exclusive():
    parser = build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["translate", "file.po", "--quiet", "--verbose"])
