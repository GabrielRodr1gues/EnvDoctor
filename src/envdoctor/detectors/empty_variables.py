from envdoctor.core.comparator import ComparisonResult
from envdoctor.models.finding import Finding, Severity


class EmptyVariablesDetector:
    """Identifica variáveis de ambiente declaradas sem valor."""

    RULE_ID = "ENV003"

    @staticmethod
    def detect(comparison: ComparisonResult) -> list[Finding]:
        """Gera achados para cada variável vazia."""

        findings = []

        for variable_name in comparison.empty_variables:
            findings.append(
                Finding(
                    rule_id=EmptyVariablesDetector.RULE_ID,
                    severity=Severity.WARNING,
                    message=(f"A variável {variable_name} está definida, mas não possui um valor."),
                    file_path=".env",
                    variable_name=variable_name,
                )
            )

        return findings
