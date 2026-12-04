import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class EnvVariable:
    """Representa uma variável encontrada em um arquivo .env."""

    name: str
    value: str = field(repr=False)
    line: int = 0


class EnvParser:
    """Interpreta arquivos de configuração .env."""

    VARIABLE_PATTERN = re.compile(r"^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")

    @staticmethod
    def _parse_value(raw_value: str) -> str | None:
        """Interpreta o valor e identifica comentários e aspas inválidas."""

        value = raw_value.strip()

        if not value:
            return ""

        if value.startswith(("'", '"')):
            quote = value[0]
            closing_position = -1

            for index in range(1, len(value)):
                if value[index] != quote:
                    continue

                backslashes = 0
                previous = index - 1

                while previous >= 0 and value[previous] == "\\":
                    backslashes += 1
                    previous -= 1

                if backslashes % 2 == 0:
                    closing_position = index
                    break

            if closing_position == -1:
                return None

            remaining = value[closing_position + 1 :].strip()

            if remaining and not remaining.startswith("#"):
                return None

            return value[1:closing_position]

        comment_position = re.search(r"\s+#", value)

        if comment_position:
            value = value[: comment_position.start()]

        return value.strip()

    @staticmethod
    def parse_content(content: str) -> list[EnvVariable]:
        """Interpreta o conteúdo de um arquivo .env."""

        variables = []

        for line_number, raw_line in enumerate(content.splitlines(), start=1):
            line = raw_line.strip()

            # Ignora linhas vazias e comentários.
            if not line or line.startswith("#"):
                continue

            match = EnvParser.VARIABLE_PATTERN.match(line)

            # Ignora linhas que não seguem o formato esperado.
            if not match:
                continue

            name = match.group(1)
            value = EnvParser._parse_value(match.group(2))

            # Ignora valores com aspas ou fechamento inválidos.
            if value is None:
                continue

            variables.append(EnvVariable(name=name, value=value, line=line_number))

        return variables

    @staticmethod
    def parse_file(file_path: Path) -> list[EnvVariable]:
        """Lê e interpreta um arquivo .env indicado explicitamente."""

        content = file_path.read_text(encoding="utf-8-sig")

        return EnvParser.parse_content(content)
