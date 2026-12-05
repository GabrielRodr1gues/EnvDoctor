from rich.console import Console
from rich.table import Table

from envdoctor.models.scan_result import ScanResult


def render_terminal(result: ScanResult, console: Console | None = None) -> None:
    """Render a readable terminal report without including secret values."""
    console = console or Console()
    console.print("[bold]EnvDoctor scan report[/bold]")
    console.print(f"Scanned files: {len(result.scanned_files)}")
    console.print(f"Findings: {result.finding_count}")

    if result.findings:
        table = Table(show_header=True, header_style="bold")
        table.add_column("Severity")
        table.add_column("Rule")
        table.add_column("Location")
        table.add_column("Finding")

        for finding in result.findings:
            location = finding.file_path or "-"
            if finding.line is not None:
                location = f"{location}:{finding.line}"
            table.add_row(
                str(finding.severity),
                finding.rule_id,
                location,
                finding.message,
            )
        console.print(table)
    else:
        console.print("No findings.")

    if result.errors:
        console.print("[bold red]Errors[/bold red]")
        for error in result.errors:
            console.print(f"- {error}")
