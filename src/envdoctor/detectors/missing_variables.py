from envdoctor.core.comparator import ComparisonResult
from envdoctor.models.finding import Finding, Severity


class MissingVariablesDetector:
    """Identifies required variables that have not been configured."""

    RULE_ID = "ENV001"

    @staticmethod
    def detect(comparison: ComparisonResult) -> list[Finding]:
        """Generates findings for each missing variable."""

        findings = []

        for variable_name in comparison.missing_variables:
            findings.append(
                Finding(
                    rule_id=MissingVariablesDetector.RULE_ID,
                    severity=Severity.ERROR,
                    message=(f"Variable {variable_name} is missing from the local configuration."),
                    file_path=".env",
                    variable_name=variable_name,
                )
            )

        return findings
