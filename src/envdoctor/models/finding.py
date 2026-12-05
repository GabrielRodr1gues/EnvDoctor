from dataclasses import dataclass
from enum import StrEnum


class Severity(StrEnum):
    """Defines finding severity levels."""

    CRITICAL = "Critical"
    ERROR = "Error"
    WARNING = "Warning"
    INFO = "Info"


@dataclass(frozen=True)
class Finding:
    """Represents a finding identified during analysis."""

    rule_id: str
    severity: Severity
    message: str
    file_path: str | None = None
    line: int | None = None
    variable_name: str | None = None
