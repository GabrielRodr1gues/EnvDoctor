from envdoctor.core.comparator import ComparisonResult
from envdoctor.models.finding import Finding, Severity


class EmptyVariablesDetector:
    """Identifies environment variables declared without a value."""

    RULE_ID = "ENV003"

    @staticmethod
    def detect(comparison: ComparisonResult) -> list[Finding]:
        """Generates findings for each empty variable."""

        findings = []

        for variable_name in comparison.empty_variables:
            findings.append(
                Finding(
                    rule_id=EmptyVariablesDetector.RULE_ID,
                    severity=Severity.WARNING,
                    message=(f"Variable {variable_name} is defined but has no value."),
                    file_path=".env",
                    variable_name=variable_name,
                )
            )

        return findings
