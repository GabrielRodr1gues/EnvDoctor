from dataclasses import dataclass, field

from envdoctor.models.finding import Finding


@dataclass(frozen=True)
class ScanResult:
    """Armazena o resultado completo de uma varredura"""

    findings: tuple[Finding, ...] = field(default_factory=tuple)
    scanned_files: tuple[str, ...] = field(default_factory=tuple)
    errors: tuple[str, ...] = field(default_factory=tuple)

    @property
    def has_critical_findings(self) -> bool:
        """Verifica se existem achados de severidade crítica."""

        return any(finding.severity == "Critical" for finding in self.findings)

    @property
    def has_errors(self) -> bool:
        """Verifica se ocorreram erros durante a varredura."""

        return bool(self.errors)

    @property
    def finding_count(self) -> int:
        """Retorna a quantidade total de achados."""

        return len(self.findings)
