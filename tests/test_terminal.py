from collections import Counter
from io import StringIO
from pathlib import Path

from rich.console import Console

from po_localizer.terminal import OutputMode, Terminal


def make_terminal(mode=OutputMode.NORMAL):
    buffer = StringIO()
    return Terminal(Console(file=buffer, force_terminal=False, width=100), mode), buffer


def test_quiet_mode_suppresses_nonessential_output():
    terminal, buffer = make_terminal(OutputMode.QUIET)
    terminal.print_project_summary(
        untranslated=2,
        model="gpt-5.5",
        output_path=Path("out.po"),
        loaded_from_memory=1,
        api_needed=1,
    )
    terminal.debug("hidden")
    terminal.print_result(translated=2, skipped=0, output_path=Path("out.po"))
    terminal.print_validation_summary(Counter())
    output = buffer.getvalue()
    assert "Translation plan" not in output
    assert "hidden" not in output
    assert "Saved: out.po" in output
    assert "Validation summary" not in output


def test_verbose_mode_prints_debug():
    terminal, buffer = make_terminal(OutputMode.VERBOSE)
    terminal.debug("diagnostic")
    assert "diagnostic" in buffer.getvalue()
