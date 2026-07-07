from collections.abc import Mapping
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm
from rich.table import Table
from rich.text import Text


class Terminal:
    def __init__(self, console: Console | None = None):
        self.console = console or Console()

    def print_project_summary(
        self,
        *,
        untranslated: int,
        model: str,
        output_path: Path,
        loaded_from_memory: int,
        api_needed: int,
    ) -> None:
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
                expand=False,
            )
        )

    def print_cost_estimate(
        self,
        *,
        strings: int,
        batches: int,
        input_tokens: int,
        output_tokens: int,
        cost_usd: float,
    ) -> None:
        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Field", style="bold")
        table.add_column("Value", justify="right")

        table.add_row("Strings", f"{strings:,}")
        table.add_row("Batches", f"{batches:,}")
        table.add_row("Estimated input tokens", f"{input_tokens:,}")
        table.add_row("Estimated output tokens", f"{output_tokens:,}")
        table.add_row("Estimated cost", f"${cost_usd:.4f}")

        self.console.print(
            Panel(
                table,
                title="Cost estimate",
                expand=False,
            )
        )

    def confirm_translation(self) -> bool:
        return Confirm.ask("Proceed?", default=False, console=self.console)

    def print_retry(
        self,
        *,
        attempt: int,
        max_retries: int,
        error: Exception,
        wait_seconds: int | None,
    ) -> None:
        self.console.print(
            f"Batch failed, attempt {attempt}/{max_retries}: {error}"
        )

        if wait_seconds is not None:
            self.console.print(f"Retrying in {wait_seconds}s...")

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
                expand=False,
            )
        )

    def print_api_error(self, error: Exception) -> None:
        self.console.print(
            Panel(
                f"{error}\n\nSaving progress before exit...",
                title="API error",
                expand=False,
            )
        )

    def print_cancelled(self) -> None:
        self.console.print("Cancelled.")

    def print_result(
        self,
        *,
        translated: int,
        skipped: int,
        output_path: Path,
    ) -> None:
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
                expand=False,
            )
        )

    def print_validation_summary(
        self,
        failures: Mapping[str, int],
    ) -> None:
        if not failures:
            self.console.print(
                Panel(
                    "No validation failures.",
                    title="Validation summary",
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
                expand=False,
            )
        )