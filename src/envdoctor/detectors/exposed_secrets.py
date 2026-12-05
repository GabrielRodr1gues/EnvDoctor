import re

from envdoctor.models.finding import Finding, Severity
from envdoctor.parsers.env_parser import EnvVariable


class ExposedSecretsDetector:
    """Identifies potentially exposed secrets in configuration files."""

    RULE_ID = "SEC001"

    SENSITIVE_NAME_PATTERN = re.compile(
        r"(?:^|_)(?:"
        r"password|passwd|pwd|secret|token|api_key|"
        r"access_key|private_key|client_secret|credential"
        r")(?:_|$)",
        re.IGNORECASE,
    )

    PLACEHOLDER_VALUES = {
        "changeme",
        "change_me",
        "example",
        "placeholder",
        "your_secret",
        "your_token",
        "your_password",
        "xxx",
        "redacted",
        "none",
        "null",
        "dummy",
    }

    @classmethod
    def detect(
        cls,
        variables: list[EnvVariable],
        file_path: str = ".env",
    ) -> list[Finding]:
        """Generates findings for potentially exposed secrets."""

        findings = []

        for variable in variables:
            value = variable.value.strip()

            if not value:
                continue

            if not cls.SENSITIVE_NAME_PATTERN.search(variable.name):
                continue

            if value.casefold() in cls.PLACEHOLDER_VALUES:
                continue

            findings.append(
                Finding(
                    rule_id=cls.RULE_ID,
                    severity=Severity.CRITICAL,
                    message=(f"Variable {variable.name} may contain an exposed secret."),
                    file_path=file_path,
                    line=variable.line,
                    variable_name=variable.name,
                )
            )

        return findings
