from dataclasses import dataclass

from envdoctor.core.comparator import Comparator, ComparisonResult
from envdoctor.parsers.env_parser import EnvVariable
from envdoctor.parsers.source_parser import EnvironmentReference


@dataclass(frozen=True)
class AnalysisResult:
    """Stores the consolidated analysis results."""

    comparison: ComparisonResult
    unused_variables: tuple[str, ...]
    undefined_references: tuple[str, ...]


class Analyzer:
    """Coordinates analysis of the project's configuration and references."""

    @staticmethod
    def analyze(
        reference_variables: list[EnvVariable],
        local_variables: list[EnvVariable],
        source_references: list[EnvironmentReference],
    ) -> AnalysisResult:
        """Compares configuration variables with references found in the source code."""

        comparison = Comparator.compare(
            reference_variables,
            local_variables,
        )

        reference_names = {variable.name for variable in reference_variables}

        source_names = {reference.name for reference in source_references}

        unused_variables = reference_names - source_names
        undefined_references = source_names - reference_names

        return AnalysisResult(
            comparison=comparison,
            unused_variables=tuple(sorted(unused_variables)),
            undefined_references=tuple(sorted(undefined_references)),
        )
