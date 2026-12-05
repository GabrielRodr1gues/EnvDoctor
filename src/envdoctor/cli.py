import tomllib
from enum import StrEnum
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import typer
from rich.console import Console

from envdoctor.core.engine import Engine
from envdoctor.reporters.json_report import render_json
from envdoctor.reporters.terminal import render_terminal

app = typer.Typer(
    name="envdoctor",
    help="Audit environment configuration and detect exposed secrets.",
    no_args_is_help=True,
    invoke_without_command=True,
)


class ReportFormat(StrEnum):
    TERMINAL = "terminal"
    JSON = "json"


PROJECT_PATH_ARGUMENT = typer.Argument(Path("."), help="Project directory to audit.")
INCLUDE_ENV_OPTION = typer.Option(
    False,
    "--include-env",
    help="Authorize scanning local .env files.",
)
REPORT_FORMAT_OPTION = typer.Option(
    ReportFormat.TERMINAL,
    "--format",
    help="Report format.",
)


def _project_version() -> str:
    try:
        return version("envdoctor")
    except PackageNotFoundError:
        project_file = Path(__file__).resolve().parents[2] / "pyproject.toml"
        with project_file.open("rb") as file:
            project = tomllib.load(file)
        return project["project"]["version"]


@app.callback()
def cli_options(
    version: bool = typer.Option(
        False,
        "--version",
        help="Show the EnvDoctor version and exit.",
        is_eager=True,
    ),
) -> None:
    if version:
        typer.echo(f"EnvDoctor {_project_version()}")
        raise typer.Exit()


@app.command()
def scan(
    path: Path = PROJECT_PATH_ARGUMENT,
    include_env: bool = INCLUDE_ENV_OPTION,
    output_format: ReportFormat = REPORT_FORMAT_OPTION,
) -> None:
    """Scan a project for environment configuration issues."""
    try:
        if not path.exists():
            typer.echo(f"Error: directory not found: {path}", err=True)
            raise typer.Exit(code=2)
        if not path.is_dir():
            typer.echo(f"Error: path is not a directory: {path}", err=True)
            raise typer.Exit(code=2)

        result = Engine().run(path, include_env=include_env)
    except typer.Exit:
        raise
    except (OSError, ValueError) as error:
        typer.echo(f"Error: scan failed: {error}", err=True)
        raise typer.Exit(code=1) from error

    if output_format is ReportFormat.JSON:
        typer.echo(render_json(result))
    else:
        render_terminal(result, Console())

    if result.has_critical_findings or result.has_errors:
        raise typer.Exit(code=1)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
