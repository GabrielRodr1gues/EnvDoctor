import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class EnvVariable:
    """Represents a variable found in a .env file."""

    name: str
    value: str = field(repr=False)
    line: int = 0


class EnvParser:
    """Parses .env configuration files."""

    VARIABLE_PATTERN = re.compile(r"^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")

    @staticmethod
    def _parse_value(raw_value: str) -> str | None:
        """Parses a value and identifies comments and invalid quotation marks."""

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
        """Parses the contents of a .env file."""

        variables = []

        for line_number, raw_line in enumerate(content.splitlines(), start=1):
            line = raw_line.strip()

            # Skip blank lines and comments.
            if not line or line.startswith("#"):
                continue

            match = EnvParser.VARIABLE_PATTERN.match(line)

            # Skip lines that do not match the expected format.
            if not match:
                continue

            name = match.group(1)
            value = EnvParser._parse_value(match.group(2))

            # Skip values with invalid quotes or closing delimiters.
            if value is None:
                continue

            variables.append(EnvVariable(name=name, value=value, line=line_number))

        return variables

    @staticmethod
    def parse_file(file_path: Path) -> list[EnvVariable]:
        """Reads and parses an explicitly specified .env file."""

        content = file_path.read_text(encoding="utf-8-sig")

        return EnvParser.parse_content(content)
