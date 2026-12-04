import re

from envdoctor.models.finding import Finding, Severity


class HardcodedSecretsDetector:
    """Identifica possíveis credenciais escritas diretamente no código."""

    RULE_ID = "SEC002"

    SENSITIVE_NAME_PATTERN = re.compile(
        r"password|passwd|pwd|secret|token|api[_-]?key|"
        r"access[_-]?key|private[_-]?key|client[_-]?secret|credential",
        re.IGNORECASE,
    )

    ASSIGNMENT_PATTERN = re.compile(
        r"""^\s*(?:(?:export|const|let|var|final|static)\s+)*"""
        r"""(?P<name>[A-Za-z_$][A-Za-z0-9_$]*)\s*[:=]\s*"""
        r"""(?P<quote>["'])(?P<value>.*?)["']\s*[,;]?\s*(?:#.*)?$"""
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
        source_content: str,
        file_path: str,
    ) -> list[Finding]:
        """Gera achados para possíveis credenciais hardcoded."""

        findings = []

        for line_number, line in enumerate(source_content.splitlines(), start=1):
            match = cls.ASSIGNMENT_PATTERN.match(line)

            if not match:
                continue

            variable_name = match.group("name")
            secret_value = match.group("value").strip()

            if not cls.SENSITIVE_NAME_PATTERN.search(variable_name):
                continue

            if not secret_value:
                continue

            if secret_value.casefold() in cls.PLACEHOLDER_VALUES:
                continue

            findings.append(
                Finding(
                    rule_id=cls.RULE_ID,
                    severity=Severity.CRITICAL,
                    message=(
                        f"A variável {variable_name} pode conter "
                        "uma credencial escrita diretamente no código."
                    ),
                    file_path=file_path,
                    line=line_number,
                    variable_name=variable_name,
                )
            )

        return findings
