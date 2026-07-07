from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from po_localizer.check import POCheckResult
    from po_localizer.glossary import GlossaryImportResult
    from po_localizer.memory import (
        ImportResult,
        MemoryEntry,
        MemoryStatistics,
    )
    from po_localizer.review import ReviewResult
    from po_localizer.stats import POStatistics

from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TaskProgressColumn,
    TextColumn,
    TimeElapsedColumn,
    TimeRemainingColumn,
)
from rich.prompt import Confirm, Prompt
from rich.table import Table
from rich.text import Text


INFO_STYLE = "bold blue"
SUCCESS_STYLE = "bold green"
WARNING_STYLE = "bold yellow"
ERROR_STYLE = "bold red"


class OutputMode(str, Enum):
    NORMAL = "normal"
    QUIET = "quiet"
    VERBOSE = "verbose"


class Terminal:
    def __init__(
        self,
        console: Console | None = None,
        mode: OutputMode = OutputMode.NORMAL,
    ):
        self.console = console or Console()
        self.mode = mode

    @property
    def is_quiet(self) -> bool:
        return self.mode is OutputMode.QUIET

    @property
    def is_verbose(self) -> bool:
        return self.mode is OutputMode.VERBOSE

    def info(self, message: str) -> None:
        if self.is_quiet:
            return

        self.console.print(f"[{INFO_STYLE}]ℹ[/] {message}")

    def success(self, message: str) -> None:
        self.console.print(f"[{SUCCESS_STYLE}]✓[/] {message}")

    def warning(self, message: str) -> None:
        self.console.print(f"[{WARNING_STYLE}]![/] {message}")

    def error(self, message: str) -> None:
        self.console.print(f"[{ERROR_STYLE}]✗[/] {message}")

    def debug(self, message: str) -> None:
        if not self.is_verbose:
            return

        self.console.print(f"[dim]• {message}[/]")

    def print_project_summary(
        self,
        *,
        untranslated: int,
        model: str,
        output_path: Path,
        loaded_from_memory: int,
        api_needed: int,
    ) -> None:
        if self.is_quiet:
            return

        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Field", style="bold")
        table.add_column("Value")

        table.add_row("Untranslated", str(untranslated))
        table.add_row("Model", model)
        table.add_row("Output", str(output_path))
        table.add_row("Loaded from memory", str(loaded_from_memory))
        table.add_row("Need API translation", str(api_needed))

        self.console.print(
            Panel(
                table,
                title="Translation plan",
                title_align="left",
                border_style="blue",
                expand=False,
            )
        )

    def print_cost_estimate(
        self,
        *,
        model: str,
        strings: int,
        batches: int,
        input_tokens: int,
        output_tokens: int,
        input_price_per_million: float,
        output_price_per_million: float,
        input_cost_usd: float,
        output_cost_usd: float,
        total_cost_usd: float,
        cost_per_batch_usd: float,
    ) -> None:
        if self.is_quiet:
            return

        table = Table(
            show_header=True,
            header_style="bold cyan",
        )
        table.add_column("Category")
        table.add_column("Tokens", justify="right")
        table.add_column("Rate / 1M", justify="right")
        table.add_column("Estimated cost", justify="right")

        table.add_row(
            "Input",
            f"{input_tokens:,}",
            f"${input_price_per_million:.2f}",
            f"${input_cost_usd:.4f}",
        )
        table.add_row(
            "Output",
            f"{output_tokens:,}",
            f"${output_price_per_million:.2f}",
            f"${output_cost_usd:.4f}",
        )

        summary = Table(
            show_header=False,
            box=None,
            padding=(0, 1),
        )
        summary.add_column("Field", style="bold")
        summary.add_column("Value", justify="right")

        summary.add_row("Model", model)
        summary.add_row("Strings", f"{strings:,}")
        summary.add_row("Batches", f"{batches:,}")
        summary.add_row(
            "Average per batch",
            f"${cost_per_batch_usd:.4f}",
        )
        summary.add_row(
            "Estimated total",
            f"[bold]${total_cost_usd:.4f}[/]",
        )

        content = Table.grid(padding=(0, 0))
        content.add_row(table)
        content.add_row("")
        content.add_row(summary)

        self.console.print(
            Panel(
                content,
                title="Cost estimate",
                title_align="left",
                border_style="cyan",
                expand=False,
            )
        )

    def confirm_translation(self) -> bool:
        return Confirm.ask("Proceed?", default=False, console=self.console)

    @contextmanager
    def translation_progress(
        self,
        total_batches: int,
    ) -> Iterator[Callable[[], None]]:
        if self.is_quiet:
            yield lambda: None
            return

        progress = Progress(
            SpinnerColumn(style="blue"),
            TextColumn("[bold blue]Translating[/]"),
            BarColumn(),
            MofNCompleteColumn(),
            TaskProgressColumn(),
            TimeElapsedColumn(),
            TextColumn("elapsed"),
            TimeRemainingColumn(),
            TextColumn("remaining"),
            console=self.console,
        )

        with progress:
            task_id = progress.add_task(
                "Translating",
                total=total_batches,
            )

            def advance() -> None:
                progress.advance(task_id)

            yield advance

    def print_retry(
        self,
        *,
        attempt: int,
        max_retries: int,
        error: Exception,
        wait_seconds: int | None,
    ) -> None:
        self.warning(
            f"Batch failed, attempt {attempt}/{max_retries}: {error}"
        )

        if wait_seconds is not None:
            self.info(f"Retrying in {wait_seconds}s...")

    def print_file_error(
        self,
        *,
        title: str,
        path: Path,
        reason: str,
        tip: str,
    ) -> None:
        body = Text()
        body.append("File: ", style="bold")
        body.append(f"{path}\n")
        body.append("Reason: ", style="bold")
        body.append(f"{reason}\n\n")
        body.append("Tip:\n", style="bold")
        body.append(tip)

        self.console.print(
            Panel(
                body,
                title=title,
                title_align="left",
                border_style="red",
                expand=False,
            )
        )

    def print_validation_failure(
        self,
        *,
        message: str,
        source: str,
        target: str,
    ) -> None:
        body = Text()
        body.append(f"{message}\n\n")
        body.append("Source:\n", style="bold")
        body.append(f"{source}\n\n")
        body.append("Translation:\n", style="bold")
        body.append(target)

        self.console.print(
            Panel(
                body,
                title="Validation failed",
                title_align="left",
                border_style="yellow",
                expand=False,
            )
        )

    def print_api_error(self, error: Exception) -> None:
        self.console.print(
            Panel(
                f"{error}\n\nSaving progress before exit...",
                title="API error",
                title_align="left",
                border_style="red",
                expand=False,
            )
        )

    def print_cancelled(self) -> None:
        self.warning("Translation cancelled.")

    def print_result(
        self,
        *,
        translated: int,
        skipped: int,
        output_path: Path,
    ) -> None:
        if self.is_quiet:
            self.console.print(
                f"Saved: {output_path} "
                f"(translated: {translated}, skipped: {skipped})"
            )
            return

        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Field", style="bold")
        table.add_column("Value")

        table.add_row("Translated", str(translated))
        table.add_row("Skipped", str(skipped))
        table.add_row("Saved", str(output_path))

        self.console.print(
            Panel(
                table,
                title="Translation complete",
                title_align="left",
                border_style="green",
                expand=False,
            )
        )




    def print_po_check_result(
        self,
        result: "POCheckResult",
    ) -> None:
        if result.is_valid:
            table = Table(
                show_header=False,
                box=None,
                padding=(0, 1),
            )
            table.add_column("Field", style="bold")
            table.add_column("Value", justify="right")

            table.add_row("File", str(result.path))
            table.add_row(
                "Checked translations",
                f"{result.checked_translations:,}",
            )
            table.add_row(
                "Skipped untranslated",
                f"{result.skipped_untranslated:,}",
            )
            table.add_row("Validation issues", "0")

            self.console.print(
                Panel(
                    table,
                    title="PO validation passed",
                    title_align="left",
                    border_style="green",
                    expand=False,
                )
            )
            return

        for issue in result.issues:
            location = f"Entry {issue.entry_number}"

            if issue.plural_index is not None:
                location += (
                    f", plural form {issue.plural_index}"
                )

            body = Text()
            body.append(f"{issue.message}\n\n")
            body.append("Location: ", style="bold")
            body.append(f"{location}\n")
            body.append("Source:\n", style="bold")
            body.append(f"{issue.source}\n\n")
            body.append("Translation:\n", style="bold")
            body.append(issue.translation)

            self.console.print(
                Panel(
                    body,
                    title="Validation issue",
                    title_align="left",
                    border_style="yellow",
                    expand=False,
                )
            )

        summary = Table(
            show_header=True,
            header_style="bold yellow",
        )
        summary.add_column("Validator")
        summary.add_column("Issues", justify="right")

        for validator_name, count in (
            result.issue_counts.items()
        ):
            summary.add_row(
                validator_name,
                str(count),
            )

        summary.add_section()
        summary.add_row(
            "Total",
            str(len(result.issues)),
        )

        details = Table(
            show_header=False,
            box=None,
            padding=(0, 1),
        )
        details.add_column("Field", style="bold")
        details.add_column("Value", justify="right")

        details.add_row("File", str(result.path))
        details.add_row(
            "Checked translations",
            f"{result.checked_translations:,}",
        )
        details.add_row(
            "Skipped untranslated",
            f"{result.skipped_untranslated:,}",
        )

        content = Table.grid(padding=(0, 0))
        content.add_row(details)
        content.add_row("")
        content.add_row(summary)

        self.console.print(
            Panel(
                content,
                title="PO validation failed",
                title_align="left",
                border_style="yellow",
                expand=False,
            )
        )

    def print_po_statistics(
        self,
        statistics: "POStatistics",
    ) -> None:
        overview = Table(
            show_header=False,
            box=None,
            padding=(0, 1),
        )
        overview.add_column("Field", style="bold")
        overview.add_column("Value", justify="right")

        overview.add_row("File", str(statistics.path))
        overview.add_row(
            "Total entries",
            f"{statistics.total_entries:,}",
        )
        overview.add_row(
            "Active entries",
            f"{statistics.active_entries:,}",
        )
        overview.add_row(
            "Translated",
            f"{statistics.translated_entries:,}",
        )
        overview.add_row(
            "Untranslated",
            f"{statistics.untranslated_entries:,}",
        )
        overview.add_row(
            "Completion",
            f"{statistics.completion_percentage:.1f}%",
        )
        overview.add_row(
            "Fuzzy",
            f"{statistics.fuzzy_entries:,}",
        )
        overview.add_row(
            "Obsolete",
            f"{statistics.obsolete_entries:,}",
        )
        overview.add_row(
            "Plural",
            f"{statistics.plural_entries:,}",
        )
        overview.add_row(
            "With comments",
            f"{statistics.commented_entries:,}",
        )

        protected = Table(
            show_header=True,
            header_style="bold cyan",
        )
        protected.add_column("Protected content")
        protected.add_column("Entries", justify="right")

        protected.add_row(
            "Placeholders",
            f"{statistics.placeholder_entries:,}",
        )
        protected.add_row(
            "HTML",
            f"{statistics.html_entries:,}",
        )
        protected.add_row(
            "Markdown",
            f"{statistics.markdown_entries:,}",
        )
        protected.add_row(
            "URLs",
            f"{statistics.url_entries:,}",
        )
        protected.add_row(
            "Variables",
            f"{statistics.variable_entries:,}",
        )

        content = Table.grid(padding=(0, 0))
        content.add_row(overview)
        content.add_row("")
        content.add_row(protected)

        self.console.print(
            Panel(
                content,
                title="PO statistics",
                title_align="left",
                border_style="cyan",
                expand=False,
            )
        )

    def print_command_error(
        self,
        *,
        title: str,
        message: str,
    ) -> None:
        self.console.print(
            Panel(
                message,
                title=title,
                title_align="left",
                border_style="red",
                expand=False,
            )
        )



    def print_review_item(
        self,
        *,
        position: int,
        total: int,
        source: str,
        translation: str,
        plural_index: int | None,
        references: list[tuple[str, str]],
    ) -> None:
        body = Text()
        body.append("Source:\n", style="bold")
        body.append(f"{source}\n\n")
        body.append("Translation:\n", style="bold")
        body.append(translation)

        if plural_index is not None:
            body.append(
                f"\n\nPlural form: {plural_index}",
                style="dim",
            )

        if references:
            rendered = ", ".join(
                f"{file}:{line}" if line else file
                for file, line in references[:3]
            )
            body.append(f"\nReferences: {rendered}", style="dim")

        self.console.print(
            Panel(
                body,
                title=f"Review {position}/{total}",
                title_align="left",
                border_style="cyan",
                expand=False,
            )
        )

    def prompt_review_action(self) -> str:
        choice = Prompt.ask(
            "Action",
            choices=["a", "e", "s", "q"],
            default="a",
            console=self.console,
        )
        return {
            "a": "accept",
            "e": "edit",
            "s": "skip",
            "q": "quit",
        }[choice]

    def prompt_review_translation(self, current: str) -> str:
        return Prompt.ask(
            "Translation",
            default=current,
            console=self.console,
        )

    def print_review_result(self, result: "ReviewResult") -> None:
        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Field", style="bold")
        table.add_column("Value", justify="right")
        table.add_row("Reviewed", str(result.reviewed))
        table.add_row("Accepted", str(result.accepted))
        table.add_row("Edited", str(result.edited))
        table.add_row("Skipped", str(result.skipped))
        table.add_row("Saved", str(result.output_path))
        table.add_row(
            "Status",
            "stopped early" if result.stopped_early else "complete",
        )
        self.console.print(
            Panel(
                table,
                title="Review summary",
                title_align="left",
                border_style="green",
                expand=False,
            )
        )

    def print_glossary_entries(
        self,
        *,
        path: str,
        entries: list[tuple[str, str]],
        query: str | None,
    ) -> None:
        if not entries:
            self.warning("No glossary entries found.")
            return

        table = Table(
            show_header=True,
            header_style="bold cyan",
        )
        table.add_column("Source")
        table.add_column("Target")

        for source, target in entries:
            table.add_row(source, target)

        title = "Glossary"

        if query:
            title += f': "{query}"'

        self.console.print(
            Panel(
                table,
                title=title,
                title_align="left",
                border_style="cyan",
                expand=False,
                subtitle=path,
            )
        )
        self.info(f"Entries: {len(entries)}")

    def print_glossary_import_result(
        self,
        *,
        path: str,
        result: "GlossaryImportResult",
        overwrite: bool,
    ) -> None:
        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Field", style="bold")
        table.add_column("Value", justify="right")

        table.add_row("File", path)
        table.add_row("Imported", str(result.imported))
        table.add_row("Skipped existing", str(result.skipped))
        table.add_row("Invalid", str(result.invalid))
        table.add_row(
            "Overwrite mode",
            "enabled" if overwrite else "disabled",
        )

        self.console.print(
            Panel(
                table,
                title="Glossary import",
                title_align="left",
                border_style="green",
                expand=False,
            )
        )

    def confirm_memory_clear(self) -> bool:
        return Confirm.ask(
            "Delete all translation-memory entries?",
            default=False,
            console=self.console,
        )

    def print_memory_statistics(
        self,
        statistics: "MemoryStatistics",
    ) -> None:
        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Field", style="bold")
        table.add_column("Value", justify="right")

        table.add_row("Database", str(statistics.path))
        table.add_row("Entries", f"{statistics.entries:,}")
        table.add_row(
            "Database size",
            self._format_bytes(statistics.database_size_bytes),
        )
        table.add_row(
            "Oldest entry",
            statistics.oldest_created_at or "—",
        )
        table.add_row(
            "Newest update",
            statistics.newest_updated_at or "—",
        )

        self.console.print(
            Panel(
                table,
                title="Translation memory statistics",
                title_align="left",
                border_style="cyan",
                expand=False,
            )
        )

    def print_memory_clear_result(self, deleted: int) -> None:
        self.success(
            f"Deleted {deleted} translation-memory entries."
        )

    def _format_bytes(self, size: int) -> str:
        value = float(size)

        for unit in ("B", "KB", "MB", "GB"):
            if value < 1024 or unit == "GB":
                if unit == "B":
                    return f"{int(value)} {unit}"
                return f"{value:.1f} {unit}"
            value /= 1024

        return f"{size} B"

    def print_memory_search_results(
        self,
        *,
        query: str,
        entries: list["MemoryEntry"],
    ) -> None:
        if not entries:
            self.warning(
                f'No translation-memory entries matched "{query}".'
            )
            return

        table = Table(
            show_header=True,
            header_style="bold cyan",
        )
        table.add_column("Source", overflow="fold")
        table.add_column("Target", overflow="fold")
        table.add_column("Updated", no_wrap=True)

        for entry in entries:
            table.add_row(
                entry.source,
                entry.target,
                entry.updated_at,
            )

        self.console.print(
            Panel(
                table,
                title=f'Translation memory search: "{query}"',
                title_align="left",
                border_style="cyan",
                expand=False,
            )
        )
        self.info(f"Results: {len(entries)}")

    def print_memory_import_result(
        self,
        *,
        path: str,
        result: "ImportResult",
        overwrite: bool,
    ) -> None:
        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Field", style="bold")
        table.add_column("Value", justify="right")

        table.add_row("File", path)
        table.add_row("Imported", str(result.imported))
        table.add_row("Skipped existing", str(result.skipped))
        table.add_row("Invalid", str(result.invalid))
        table.add_row(
            "Overwrite mode",
            "enabled" if overwrite else "disabled",
        )

        self.console.print(
            Panel(
                table,
                title="Translation memory import",
                title_align="left",
                border_style="green",
                expand=False,
            )
        )

    def print_memory_export_result(
        self,
        *,
        path: str,
        exported: int,
    ) -> None:
        self.success(
            f"Exported {exported} translation-memory entries to {path}."
        )

    def print_memory_error(self, message: str) -> None:
        self.console.print(
            Panel(
                message,
                title="Translation memory error",
                title_align="left",
                border_style="red",
                expand=False,
            )
        )

    def print_validation_summary(
        self,
        failures: Mapping[str, int],
    ) -> None:
        if self.is_quiet and not failures:
            return

        if not failures:
            self.console.print(
                Panel(
                    "No validation failures.",
                    title="Validation summary",
                    title_align="left",
                    border_style="green",
                    expand=False,
                )
            )
            return

        table = Table(show_header=True)
        table.add_column("Validator")
        table.add_column("Failures", justify="right")

        for validator_name, count in failures.items():
            table.add_row(validator_name, str(count))

        table.add_section()
        table.add_row("Total", str(sum(failures.values())))

        self.console.print(
            Panel(
                table,
                title="Validation summary",
                title_align="left",
                border_style="yellow",
                expand=False,
            )
        )