from dataclasses import dataclass
from enum import StrEnum


class Severity(StrEnum):
    """Define os níveis de severidade dos achados."""

    CRITICAL = "Critical"
    ERROR = "Error"
    WARNING = "Warning"
    INFO = "Info"


@dataclass(frozen=True)
class Finding:
    """Representa um achado identificado durante a análise."""

    rule_id: str
    severity: Severity
    message: str
    file_path: str | None = None
    line: int | None = None
    variable_name: str | None = None
