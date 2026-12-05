import json

from typer.testing import CliRunner

from envdoctor.cli import app

runner = CliRunner()


def test_cli_help_and_version():
    help_result = runner.invoke(app, ["--help"])
    version_result = runner.invoke(app, ["--version"])

    assert help_result.exit_code == 0
    assert "scan" in help_result.stdout
    assert version_result.exit_code == 0
    assert "EnvDoctor 0.1.0" in version_result.stdout


def test_cli_scans_empty_project(tmp_path):
    result = runner.invoke(app, ["scan", str(tmp_path)])

    assert result.exit_code == 0
    assert "No findings." in result.stdout
    assert "Scanned files: 0" in result.stdout


def test_cli_returns_nonzero_for_critical_finding(tmp_path):
    (tmp_path / ".env.example").write_text("SECRET_KEY=private-value\n", encoding="utf-8")

    result = runner.invoke(app, ["scan", str(tmp_path)])

    assert result.exit_code == 1
    assert "Critical" in result.stdout
    assert "private-value" not in result.stdout


def test_cli_requires_authorization_to_scan_env_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("SECRET_KEY=private-value\n", encoding="utf-8")

    default_result = runner.invoke(app, ["scan", str(tmp_path), "--format", "json"])
    authorized_result = runner.invoke(
        app,
        ["scan", str(tmp_path), "--include-env", "--format", "json"],
    )

    default_report = json.loads(default_result.stdout)
    authorized_report = json.loads(authorized_result.stdout)
    assert default_result.exit_code == 0
    assert str(env_file) not in default_report["scanned_files"]
    assert authorized_result.exit_code == 1
    assert str(env_file) in authorized_report["scanned_files"]
    assert "private-value" not in authorized_result.stdout


def test_cli_json_report_has_findings_files_and_errors(tmp_path):
    (tmp_path / ".env.example").write_text("API_KEY=example\n", encoding="utf-8")

    result = runner.invoke(app, ["scan", str(tmp_path), "--format", "json"])
    report = json.loads(result.stdout)

    assert result.exit_code == 0
    assert set(report) == {"findings", "scanned_files", "errors"}
    assert report["findings"][0]["rule_id"] == "ENV001"
    assert str(tmp_path / ".env.example") in report["scanned_files"]
    assert report["errors"] == []


def test_cli_renders_terminal_report(tmp_path):
    source_file = tmp_path / "app.py"
    source_file.write_text('API_KEY = "example-key"\n', encoding="utf-8")

    result = runner.invoke(app, ["scan", str(tmp_path)])

    assert result.exit_code == 1
    assert "EnvDoctor scan report" in result.stdout
    assert "Findings: 1" in result.stdout
    assert "Critical" in result.stdout
