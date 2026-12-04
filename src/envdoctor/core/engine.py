from pathlib import Path

from envdoctor.core.analyzer import Analyzer
from envdoctor.core.scanner import Scanner
from envdoctor.detectors.duplicates import DuplicatesDetector
from envdoctor.detectors.empty_variables import EmptyVariablesDetector
from envdoctor.detectors.exposed_secrets import ExposedSecretsDetector
from envdoctor.detectors.hardcoded_secrets import HardcodedSecretsDetector
from envdoctor.detectors.missing_variables import MissingVariablesDetector
from envdoctor.detectors.undefined_references import UndefinedReferencesDetector
from envdoctor.models.scan_result import ScanResult
from envdoctor.parsers.env_parser import EnvParser
from envdoctor.parsers.source_parser import SourceParser


class Engine:
    """Coordena a auditoria de configurações e códigos de um projeto."""

    def __init__(self, scanner: Scanner | None = None):
        self.scanner = scanner or Scanner()

    def run(
        self,
        root: str | Path,
        include_env: bool = False,
    ) -> ScanResult:
        """Executa a auditoria e consolida os resultados."""

        inventory = self.scanner.scan(
            root,
            include_env=include_env,
        )

        root_path = Path(root).expanduser().resolve()

        findings = []
        errors = list(inventory.errors)
        scanned_files = []

        reference_files = [
            path for path in inventory.env_files if path.name.casefold() == ".env.example"
        ]

        environment_files = list(inventory.env_files)
        parsed_environment_files = {}

        for file_path in environment_files:
            try:
                variables = EnvParser.parse_file(file_path)

            except (OSError, UnicodeError) as error:
                errors.append(f"{file_path}: {type(error).__name__}")
                continue

            parsed_environment_files[file_path] = variables
            scanned_files.append(str(file_path))

            findings.extend(DuplicatesDetector.detect(variables))

            findings.extend(
                ExposedSecretsDetector.detect(
                    variables,
                    file_path=str(file_path),
                )
            )

        reference_directories = {
            file_path.parent
            for file_path in reference_files
            if file_path in parsed_environment_files
        }

        source_references_by_directory = {directory: [] for directory in reference_directories}

        source_parser = SourceParser()

        for file_path in inventory.source_files:
            try:
                content = file_path.read_text(encoding="utf-8")

            except (OSError, UnicodeError) as error:
                errors.append(f"{file_path}: {type(error).__name__}")
                continue

            scanned_files.append(str(file_path))

            findings.extend(
                HardcodedSecretsDetector.detect(
                    content,
                    file_path=str(file_path),
                )
            )

            if file_path.suffix.casefold() == ".py":
                try:
                    references = source_parser.parse_content(content)

                except (SyntaxError, ValueError) as error:
                    errors.append(f"{file_path}: {type(error).__name__}")
                    continue

                directory = file_path.parent

                while directory not in reference_directories and directory != root_path:
                    directory = directory.parent

                if directory in source_references_by_directory:
                    source_references_by_directory[directory].extend(references)

        for reference_file in reference_files:
            if reference_file not in parsed_environment_files:
                continue

            analysis = Analyzer.analyze(
                parsed_environment_files[reference_file],
                [],
                source_references_by_directory[reference_file.parent],
            )

            findings.extend(UndefinedReferencesDetector.detect(analysis.undefined_references))

            local_file = reference_file.parent / ".env"
            local_exists = local_file.is_file()

            if local_exists and not include_env:
                continue

            if local_exists and local_file not in parsed_environment_files:
                continue

            comparison = Analyzer.analyze(
                parsed_environment_files[reference_file],
                parsed_environment_files.get(local_file, []),
                [],
            ).comparison

            findings.extend(MissingVariablesDetector.detect(comparison))
            findings.extend(EmptyVariablesDetector.detect(comparison))

        for file_path in inventory.oversized_files:
            errors.append(f"{file_path}: arquivo excede o limite de tamanho.")

        return ScanResult(
            findings=tuple(findings),
            scanned_files=tuple(scanned_files),
            errors=tuple(errors),
        )
