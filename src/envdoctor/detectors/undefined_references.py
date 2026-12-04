from envdoctor.models.finding import Finding, Severity


class UndefinedReferencesDetector:
    """Identifica referências a variáveis ausentes no arquivo de referência."""

    RULE_ID = "ENV004"

    @staticmethod
    def detect(
        undefined_references: tuple[str, ...],
    ) -> list[Finding]:
        """Gera achados para cada variável não declarada."""

        findings = []

        for variable_name in undefined_references:
            findings.append(
                Finding(
                    rule_id=UndefinedReferencesDetector.RULE_ID,
                    severity=Severity.WARNING,
                    message=(
                        f"A variável {variable_name} é utilizada no código, "
                        "mas não está declarada no arquivo de referência."
                    ),
                    file_path=".env.example",
                    variable_name=variable_name,
                )
            )

        return findings
