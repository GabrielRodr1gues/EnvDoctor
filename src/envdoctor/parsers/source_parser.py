import ast
from dataclasses import dataclass


@dataclass
class EnvironmentReference:
    """Represents a reference to an environment variable."""

    name: str
    line: int = 0


class SourceParser:
    """Analyzes Python source code for references to environment variables."""

    def __init__(self):
        self.module_aliases = {"os"}
        self.getenv_aliases = set()
        self.environ_aliases = set()

    def parse_content(self, content: str) -> list[EnvironmentReference]:
        """Identifies references to environment variables in source code."""

        tree = ast.parse(content)

        self.module_aliases = {"os"}
        self.getenv_aliases = set()
        self.environ_aliases = set()

        self._collect_imports(tree)

        references = []

        for node in ast.walk(tree):
            name = self._extract_reference(node)

            if name is not None:
                references.append(EnvironmentReference(name=name, line=node.lineno))

        return references

    def _collect_imports(self, tree: ast.AST) -> None:
        """Identifies aliases used in imports from the os module."""

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "os":
                        self.module_aliases.add(alias.asname or "os")

            elif isinstance(node, ast.ImportFrom) and node.module == "os":
                for alias in node.names:
                    imported_name = alias.asname or alias.name

                    if alias.name == "getenv":
                        self.getenv_aliases.add(imported_name)

                    elif alias.name == "environ":
                        self.environ_aliases.add(imported_name)

    def _extract_reference(self, node: ast.AST) -> str | None:
        """Extracts the variable name from a recognized expression."""

        if isinstance(node, ast.Call):
            function = node.func

            # os.getenv("VARIABLE")
            if (
                isinstance(function, ast.Attribute)
                and function.attr == "getenv"
                and isinstance(function.value, ast.Name)
                and function.value.id in self.module_aliases
            ):
                return self._get_string_argument(node)

            # getenv("VARIABLE"), imported directly from os.
            if isinstance(function, ast.Name) and function.id in self.getenv_aliases:
                return self._get_string_argument(node)

            # os.environ.get("VARIABLE")
            if (
                isinstance(function, ast.Attribute)
                and function.attr == "get"
                and self._is_environment_access(function.value)
            ):
                return self._get_string_argument(node)

        # os.environ["VARIABLE"] or environ["VARIABLE"]
        if isinstance(node, ast.Subscript):
            if self._is_environment_access(node.value):
                if isinstance(node.slice, ast.Constant):
                    if isinstance(node.slice.value, str):
                        return node.slice.value

        return None

    def _is_environment_access(self, node: ast.AST) -> bool:
        """Checks whether an expression represents access to os.environ."""

        if (
            isinstance(node, ast.Attribute)
            and node.attr == "environ"
            and isinstance(node.value, ast.Name)
            and node.value.id in self.module_aliases
        ):
            return True

        if isinstance(node, ast.Name) and node.id in self.environ_aliases:
            return True

        return False

    @staticmethod
    def _get_string_argument(node: ast.Call) -> str | None:
        """Gets the first argument if it is a string literal."""

        if not node.args:
            return None

        argument = node.args[0]

        if isinstance(argument, ast.Constant):
            if isinstance(argument.value, str):
                return argument.value

        return None
