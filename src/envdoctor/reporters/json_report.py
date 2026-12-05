import json

from envdoctor.models.scan_result import ScanResult


def render_json(result: ScanResult) -> str:
    """Serialize scan findings, file paths, and errors without secret values."""
    report = {
        "findings": [
            {
                "rule_id": finding.rule_id,
                "severity": str(finding.severity),
                "message": finding.message,
                "file_path": finding.file_path,
                "line": finding.line,
                "variable_name": finding.variable_name,
            }
            for finding in result.findings
        ],
        "scanned_files": list(result.scanned_files),
        "errors": list(result.errors),
    }
    return json.dumps(report, indent=2, ensure_ascii=False)
