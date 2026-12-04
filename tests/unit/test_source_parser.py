import ast

from envdoctor.parsers.source_parser import EnvironmentReference, SourceParser


def test_parse_os_getenv():
    result = SourceParser().parse_content('import os\nos.getenv("DATABASE_URL")')

    assert len(result) == 1
    assert result[0] == EnvironmentReference("DATABASE_URL", 2)


def test_parse_os_environ_get():
    result = SourceParser().parse_content('import os\nos.environ.get("SECRET_KEY")')

    assert len(result) == 1
    assert result[0].name == "SECRET_KEY"


def test_parse_os_environ_subscript():
    result = SourceParser().parse_content('import os\nos.environ["DEBUG"]')

    assert len(result) == 1
    assert result[0].name == "DEBUG"


def test_parse_direct_getenv_import():
    content = 'from os import getenv\ngetenv("API_KEY")'

    result = SourceParser().parse_content(content)

    assert len(result) == 1
    assert result[0].name == "API_KEY"


def test_parse_direct_environ_import():
    content = 'from os import environ\nenviron["TOKEN"]'

    result = SourceParser().parse_content(content)

    assert len(result) == 1
    assert result[0].name == "TOKEN"


def test_parse_module_alias():
    content = 'import os as sistema\nsistema.getenv("PORT")'

    result = SourceParser().parse_content(content)

    assert len(result) == 1
    assert result[0].name == "PORT"


def test_parse_getenv_alias():
    content = 'from os import getenv as obter\nobter("HOST")'

    result = SourceParser().parse_content(content)

    assert len(result) == 1
    assert result[0].name == "HOST"


def test_parse_environ_alias():
    content = 'from os import environ as ambiente\nambiente["REGION"]'

    result = SourceParser().parse_content(content)

    assert len(result) == 1
    assert result[0].name == "REGION"


def test_ignore_calls_without_arguments():
    content = "import os\nos.getenv()"

    result = SourceParser().parse_content(content)

    assert result == []


def test_ignore_dynamic_arguments():
    content = "import os\nos.getenv(variable_name)"

    result = SourceParser().parse_content(content)

    assert result == []


def test_ignore_non_string_arguments():
    content = "import os\nos.getenv(123)"

    result = SourceParser().parse_content(content)

    assert result == []


def test_ignore_unrelated_modules():
    content = 'import sys\nsys.getenv("DATABASE_URL")'

    result = SourceParser().parse_content(content)

    assert result == []


def test_ignore_unrelated_attributes():
    content = 'import os\nos.path.getenv("DATABASE_URL")'

    result = SourceParser().parse_content(content)

    assert result == []


def test_ignore_unrelated_imports():
    content = 'from sys import getenv\ngetenv("DATABASE_URL")'

    result = SourceParser().parse_content(content)

    assert result == []


def test_reset_aliases_between_parses():
    parser = SourceParser()

    parser.parse_content("import os as sistema")

    result = parser.parse_content('sistema.getenv("DATABASE_URL")')

    assert result == []


def test_parse_multiple_references():
    content = (
        'import os\nos.getenv("DATABASE_URL")\nos.environ.get("SECRET_KEY")\nos.environ["DEBUG"]'
    )

    result = SourceParser().parse_content(content)

    assert {reference.name for reference in result} == {
        "DATABASE_URL",
        "SECRET_KEY",
        "DEBUG",
    }


def test_parse_invalid_python_syntax():
    content = "import os\nos.getenv("

    try:
        SourceParser().parse_content(content)
    except SyntaxError:
        pass
    else:
        raise AssertionError("Era esperado um SyntaxError.")


def test_reject_unrecognized_environment_access():
    parser = SourceParser()
    node = ast.parse("config.environ").body[0].value

    assert parser._is_environment_access(node) is False
