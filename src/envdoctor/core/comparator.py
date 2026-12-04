from dataclasses import dataclass

from envdoctor.parsers.env_parser import EnvVariable


@dataclass(frozen=True)
class ComparisonResult:
    """Armazena o resultado da comparação entre arquivos .env."""

    missing_variables: tuple[str, ...]
    present_variables: tuple[str, ...]
    empty_variables: tuple[str, ...]
    duplicate_variables: tuple[str, ...]


class Comparator:
    """Compara variáveis de ambiente entre arquivos de referência e locais"""

    @staticmethod
    def compare(
        reference_variables: list[EnvVariable],
        local_variables: list[EnvVariable],
    ) -> ComparisonResult:
        """Identifica variáveis ausentes, presentes, vazias e duplicadas."""

        reference_names = {variable.name for variable in reference_variables}

        local_names = {variable.name for variable in local_variables}

        missing_variables = reference_names - local_names

        present_variables = reference_names & local_names

        empty_variables = {
            variable.name
            for variable in local_variables
            if variable.name in reference_names and not variable.value.strip()
        }

        local_name_counts = {}

        for variable in local_variables:
            local_name_counts[variable.name] = local_name_counts.get(variable.name, 0) + 1

        duplicate_variables = {name for name, count in local_name_counts.items() if count > 1}

        return ComparisonResult(
            missing_variables=tuple(sorted(missing_variables)),
            present_variables=tuple(sorted(present_variables)),
            empty_variables=tuple(sorted(empty_variables)),
            duplicate_variables=tuple(sorted(duplicate_variables)),
        )
