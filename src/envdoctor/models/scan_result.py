from dataclasses import dataclass, field

from envdoctor.models.finding import Finding


@dataclass(frozen=True)
class ScanResult:
    """Stores the complete result of a scan."""

    findings: tuple[Finding, ...] = field(default_factory=tuple)
    scanned_files: tuple[str, ...] = field(default_factory=tuple)
    errors: tuple[str, ...] = field(default_factory=tuple)

    @property
    def has_critical_findings(self) -> bool:
        """Checks whether any critical findings exist."""

        return any(finding.severity == "Critical" for finding in self.findings)

    @property
    def has_errors(self) -> bool:
        """Checks whether any errors occurred during the scan."""

        return bool(self.errors)

    @property
    def finding_count(self) -> int:
        """Returns the total number of findings."""

        return len(self.findings)
