from envdoctor.models.finding import Finding, Severity


class UndefinedReferencesDetector:
    """Identifies references to variables missing from the reference file."""

    RULE_ID = "ENV004"

    @staticmethod
    def detect(
        undefined_references: tuple[str, ...],
    ) -> list[Finding]:
        """Generates findings for each undeclared variable."""

        findings = []

        for variable_name in undefined_references:
            findings.append(
                Finding(
                    rule_id=UndefinedReferencesDetector.RULE_ID,
                    severity=Severity.WARNING,
                    message=(
                        f"Variable {variable_name} is used in the source code "
                        "but is not declared in the reference file."
                    ),
                    file_path=".env.example",
                    variable_name=variable_name,
                )
            )

        return findings
