from envdoctor.models.finding import Finding, Severity
from envdoctor.parsers.env_parser import EnvVariable


class DuplicatesDetector:
    """Identifies variables declared more than once."""

    RULE_ID = "ENV002"

    @staticmethod
    def detect(variables: list[EnvVariable]) -> list[Finding]:
        """Generates findings for duplicate variables."""

        occurrences = {}

        for variable in variables:
            occurrences.setdefault(variable.name, []).append(variable)

        findings = []

        for variable_name, entries in occurrences.items():
            if len(entries) <= 1:
                continue

            findings.append(
                Finding(
                    rule_id=DuplicatesDetector.RULE_ID,
                    severity=Severity.WARNING,
                    message=(f"Variable {variable_name} was declared {len(entries)} times."),
                    line=entries[1].line,
                    variable_name=variable_name,
                )
            )

        return findings
