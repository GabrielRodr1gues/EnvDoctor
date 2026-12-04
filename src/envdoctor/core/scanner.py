import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ScanInventory:
    """Arnazena os arquivos encontrados durante a varredura."""

    env_files: tuple[Path, ...]
    source_files: tuple[Path, ...]
    oversized_files: tuple[Path, ...]
    errors: tuple[str, ...]


class Scanner:
    """Localiza arquivos de configuração e código-fonte em um projeto."""

    IGNORED_DIRECTORIES = {
        ".git",
        ".venv",
        "venv",
        "env",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "node_modules",
        "dist",
        "build",
        ".tox",
        ".nox",
    }

    SOURCE_EXTENSIONS = {
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
    }

    ENV_REFERENCE_FILES = {
        ".env.example",
    }

    MAX_FILE_SIZE = 1_048_576  # 1 MB

    def __init__(self, max_file_size: int = MAX_FILE_SIZE):
        if max_file_size <= 0:
            raise ValueError("O limite de tamanho deve ser maior que zero.")

        self.max_file_size = max_file_size

    def scan(
        self,
        root: str | Path,
        include_env: bool = False,
    ) -> ScanInventory:
        """Percorre o projeto e identifica arquivos que podem ser analisados."""

        root_path = Path(root).expanduser()

        if not root_path.exists():
            raise FileNotFoundError(f"Diretório não encontrado: {root_path}")

        if not root_path.is_dir():
            raise NotADirectoryError(f"O caminho informado não é um diretório: {root_path}")

        root_path = Path(root).resolve()

        env_files = []
        source_files = []
        oversized_files = []
        errors = []

        pending_directories = [root_path]

        while pending_directories:
            current_directory = pending_directories.pop()

            try:
                with os.scandir(current_directory) as entries:
                    for entry in entries:
                        try:
                            if entry.is_symlink():
                                continue

                            if entry.is_dir(follow_symlinks=False):
                                if entry.name.casefold() not in self.IGNORED_DIRECTORIES:
                                    pending_directories.append(Path(entry.path))

                                    continue

                            if not entry.is_file(follow_symlinks=False):
                                continue

                            file_name = entry.name.casefold()
                            file_path = Path(entry.path)

                            is_env_reference = file_name in self.ENV_REFERENCE_FILES
                            is_real_env = file_name == ".env" and include_env
                            is_source_file = file_path.suffix.casefold() in self.SOURCE_EXTENSIONS

                            if not (is_env_reference or is_real_env or is_source_file):
                                continue

                            file_size = entry.stat(follow_symlinks=False).st_size

                            if file_size > self.max_file_size:
                                oversized_files.append(file_path)
                                continue

                            if is_env_reference or is_real_env:
                                env_files.append(file_path)

                            elif is_source_file:
                                source_files.append(file_path)

                        except OSError as error:
                            errors.append(f"{entry.path}: {type(error).__name__}")

            except OSError as error:
                errors.append(f"{current_directory}: {type(error).__name__}")

        return ScanInventory(
            env_files=tuple(sorted(env_files, key=lambda path: str(path).casefold())),
            source_files=tuple(sorted(source_files, key=lambda path: str(path).casefold())),
            oversized_files=tuple(sorted(oversized_files, key=lambda path: str(path).casefold())),
            errors=tuple(errors),
        )
