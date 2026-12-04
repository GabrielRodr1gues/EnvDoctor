from envdoctor.parsers.env_parser import EnvParser


def test_parse_simple_variables():
    content = "DATABASE_URL=localhost\nDEBUG=true"

    result = EnvParser.parse_content(content)

    assert len(result) == 2
    assert result[0].name == "DATABASE_URL"
    assert result[0].value == "localhost"
    assert result[1].name == "DEBUG"
    assert result[1].value == "true"


def test_parse_export_variable():
    result = EnvParser.parse_content("export API_KEY=abc123")

    assert len(result) == 1
    assert result[0].name == "API_KEY"
    assert result[0].value == "abc123"


def test_parse_quoted_values():
    content = "NAME=\"Gabriel\"\nPASSWORD='abc123'"

    result = EnvParser.parse_content(content)

    assert result[0].value == "Gabriel"
    assert result[1].value == "abc123"


def test_parse_value_with_comment():
    content = "DATABASE_URL=localhost # comentário"

    result = EnvParser.parse_content(content)

    assert result[0].value == "localhost"


def test_parse_hash_inside_quotes():
    content = 'TOKEN="abc#123"'

    result = EnvParser.parse_content(content)

    assert result[0].value == "abc#123"


def test_ignore_empty_lines_and_comments():
    content = "\n# comentário\n\nDEBUG=true"

    result = EnvParser.parse_content(content)

    assert len(result) == 1
    assert result[0].name == "DEBUG"


def test_ignore_malformed_lines():
    content = "DATABASE_URL\n=localhost\nDEBUG=true"

    result = EnvParser.parse_content(content)

    assert len(result) == 1
    assert result[0].name == "DEBUG"


def test_ignore_invalid_quoted_values():
    content = 'TOKEN="abc123\nSECRET="abc"invalid'

    result = EnvParser.parse_content(content)

    assert result == []


def test_preserve_duplicate_variables():
    content = "DEBUG=true\nDEBUG=false"

    result = EnvParser.parse_content(content)

    assert len(result) == 2
    assert result[0].name == result[1].name


def test_preserve_original_line_numbers():
    content = "# comentário\n\nDEBUG=true\nAPI_KEY=123"

    result = EnvParser.parse_content(content)

    assert result[0].line == 3
    assert result[1].line == 4


def test_parse_empty_value():
    result = EnvParser.parse_content("API_KEY=")

    assert len(result) == 1
    assert result[0].value == ""


def test_parse_file_with_utf8_bom(tmp_path):
    file_path = tmp_path / ".env"
    file_path.write_text("DEBUG=true", encoding="utf-8-sig")

    result = EnvParser.parse_file(file_path)

    assert len(result) == 1
    assert result[0].name == "DEBUG"
    assert result[0].value == "true"


def test_parse_escaped_quote():
    content = r'TOKEN="abc\"def"'

    result = EnvParser.parse_content(content)

    assert len(result) == 1
    assert result[0].value == 'abc\\"def'
