from envdoctor.core.comparator import ComparisonResult
from envdoctor.models.finding import Finding, Severity


class MissingVariablesDetector:
    """Identifica variáveis necessárias que não foram configuradas."""

    RULE_ID = "ENV001"

    @staticmethod
    def detect(comparison: ComparisonResult) -> list[Finding]:
        """Gera achados para cada variável ausente."""

        findings = []

        for variable_name in comparison.missing_variables:
            findings.append(
                Finding(
                    rule_id=MissingVariablesDetector.RULE_ID,
                    severity=Severity.ERROR,
                    message=(f"A variável {variable_name} está ausente na configuração local."),
                    file_path=".env",
                    variable_name=variable_name,
                )
            )

        return findings
