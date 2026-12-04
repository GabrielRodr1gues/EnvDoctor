from envdoctor.core.engine import Engine


def test_engine_runs_on_empty_project(tmp_path):
    engine = Engine()

    result = engine.run(tmp_path)

    assert result.findings == ()
    assert result.errors == ()
    assert result.scanned_files == ()


def test_engine_detects_missing_variables(tmp_path):
    env_example = tmp_path / ".env.example"
    env_example.write_text("DATABASE_URL=localhost\n", encoding="utf-8")

    engine = Engine()
    result = engine.run(tmp_path)

    assert len(result.findings) == 1

    finding = result.findings[0]

    assert finding.rule_id == "ENV001"
    assert finding.severity == "Error"
    assert finding.variable_name == "DATABASE_URL"


def test_engine_ignores_env_without_authorization(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("DATABASE_URL=secret-value\n", encoding="utf-8")

    engine = Engine()
    result = engine.run(tmp_path)

    assert str(env_file) not in result.scanned_files
    assert result.findings == ()
    assert result.errors == ()


def test_engine_includes_env_with_authorization(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("DATABASE_URL=localhost\n", encoding="utf-8")

    engine = Engine()
    result = engine.run(tmp_path, include_env=True)

    assert str(env_file) in result.scanned_files
    assert result.errors == ()


def test_engine_detects_empty_variables(tmp_path):
    env_example = tmp_path / ".env.example"
    env_example.write_text("API_KEY=placeholder\n", encoding="utf-8")

    env_file = tmp_path / ".env"
    env_file.write_text("API_KEY=\n", encoding="utf-8")

    engine = Engine()
    result = engine.run(tmp_path, include_env=True)

    assert any(
        finding.rule_id == "ENV003" and finding.variable_name == "API_KEY"
        for finding in result.findings
    )


def test_engine_detects_duplicate_variables(tmp_path):
    env_example = tmp_path / ".env.example"
    env_example.write_text(
        "DATABASE_URL=localhost\nDATABASE_URL=127.0.0.1\n",
        encoding="utf-8",
    )

    engine = Engine()
    result = engine.run(tmp_path)

    assert any(
        finding.rule_id == "ENV002"
        and finding.variable_name == "DATABASE_URL"
        and finding.severity == "Warning"
        for finding in result.findings
    )


def test_engine_detects_undefined_references(tmp_path):
    env_example = tmp_path / ".env.example"
    env_example.write_text("DATABASE_URL=localhost\n", encoding="utf-8")

    source_file = tmp_path / "app.py"
    source_file.write_text(
        'import os\nAPI_KEY = os.getenv("API_KEY")\n',
        encoding="utf-8",
    )

    engine = Engine()
    result = engine.run(tmp_path)

    assert any(
        finding.rule_id == "ENV004" and finding.variable_name == "API_KEY"
        for finding in result.findings
    )


def test_engine_detects_exposed_secrets(tmp_path):
    env_example = tmp_path / ".env.example"
    env_example.write_text(
        "SECRET_KEY=example-secret-value\n",
        encoding="utf-8",
    )

    engine = Engine()
    result = engine.run(tmp_path)

    assert any(
        finding.rule_id == "SEC001"
        and finding.variable_name == "SECRET_KEY"
        and finding.severity == "Critical"
        for finding in result.findings
    )


def test_engine_detects_hardcoded_secrets(tmp_path):
    source_file = tmp_path / "app.py"
    source_file.write_text(
        'SECRET_KEY = "example-secret-value"\n',
        encoding="utf-8",
    )

    engine = Engine()
    result = engine.run(tmp_path)

    assert any(
        finding.rule_id == "SEC002" and finding.severity == "Critical"
        for finding in result.findings
    )


def test_engine_does_not_expose_secret_values_in_findings(tmp_path):
    secret_value = "example-secret-value"

    env_example = tmp_path / ".env.example"
    env_example.write_text(
        f"SECRET_KEY={secret_value}\n",
        encoding="utf-8",
    )

    engine = Engine()
    result = engine.run(tmp_path)

    assert any(finding.rule_id == "SEC001" for finding in result.findings)

    assert all(secret_value not in finding.message for finding in result.findings)


def test_engine_records_source_file_encoding_errors(tmp_path):
    source_file = tmp_path / "app.py"
    source_file.write_bytes(b"\xff\xfe\xfa")

    engine = Engine()
    result = engine.run(tmp_path)

    assert any("app.py: UnicodeDecodeError" in error for error in result.errors)


def test_engine_records_env_file_encoding_errors(tmp_path):
    env_example = tmp_path / ".env.example"
    env_example.write_bytes(b"\xff\xfe\xfa")

    engine = Engine()
    result = engine.run(tmp_path)

    assert any(".env.example: UnicodeDecodeError" in error for error in result.errors)


def test_engine_records_oversized_files(tmp_path):
    source_file = tmp_path / "app.py"
    source_file.write_bytes(b"x" * (1024 * 1024 + 1))

    engine = Engine()
    result = engine.run(tmp_path)

    assert any("app.py: arquivo excede o limite de tamanho." in error for error in result.errors)


def test_engine_does_not_mix_variables_between_directories(tmp_path):
    backend = tmp_path / "backend"
    frontend = tmp_path / "frontend"

    backend.mkdir()
    frontend.mkdir()

    (backend / ".env.example").write_text(
        "BACKEND_KEY=example",
        encoding="utf-8",
    )

    (frontend / ".env.example").write_text(
        "FRONTEND_KEY=example",
        encoding="utf-8",
    )

    (frontend / ".env").write_text(
        "BACKEND_KEY=some-value",
        encoding="utf-8",
    )

    result = Engine().run(tmp_path, include_env=True)

    assert any(
        finding.rule_id == "ENV001" and finding.variable_name == "BACKEND_KEY"
        for finding in result.findings
    )


def test_engine_records_local_env_encoding_errors(tmp_path):
    (tmp_path / ".env.example").write_text(
        "DATABASE_URL=example",
        encoding="utf-8",
    )

    (tmp_path / ".env").write_bytes(b"\xff\xfe\xfa")

    result = Engine().run(tmp_path, include_env=True)

    assert any(".env: UnicodeDecodeError" in error for error in result.errors)


def test_engine_continues_analysis_after_reference_encoding_error(tmp_path):
    backend = tmp_path / "backend"
    frontend = tmp_path / "frontend"

    backend.mkdir()
    frontend.mkdir()

    (backend / ".env.example").write_bytes(b"\xff\xfe\xfa")

    (frontend / ".env.example").write_text(
        "API_KEY=example",
        encoding="utf-8",
    )

    result = Engine().run(tmp_path)

    assert any("backend" in error and "UnicodeDecodeError" in error for error in result.errors)

    assert any(
        finding.rule_id == "ENV001" and finding.variable_name == "API_KEY"
        for finding in result.findings
    )


def test_engine_compares_each_directory_with_its_own_env(tmp_path):
    backend = tmp_path / "backend"
    frontend = tmp_path / "frontend"

    backend.mkdir()
    frontend.mkdir()

    (backend / ".env.example").write_text(
        "DATABASE_URL=example\nBACKEND_KEY=example",
        encoding="utf-8",
    )

    (backend / ".env").write_text(
        "DATABASE_URL=localhost",
        encoding="utf-8",
    )

    (frontend / ".env.example").write_text(
        "API_URL=example",
        encoding="utf-8",
    )

    (frontend / ".env").write_text(
        "API_URL=http://localhost",
        encoding="utf-8",
    )

    result = Engine().run(tmp_path, include_env=True)

    assert any(
        finding.rule_id == "ENV001" and finding.variable_name == "BACKEND_KEY"
        for finding in result.findings
    )

    assert not any(
        finding.rule_id == "ENV001" and finding.variable_name in {"DATABASE_URL", "API_URL"}
        for finding in result.findings
    )


def test_engine_does_not_mix_source_references_between_directories(tmp_path):
    backend = tmp_path / "backend"
    frontend = tmp_path / "frontend"

    backend.mkdir()
    frontend.mkdir()

    (backend / ".env.example").write_text(
        "DATABASE_URL=example",
        encoding="utf-8",
    )

    (frontend / ".env.example").write_text(
        "FRONTEND_KEY=example",
        encoding="utf-8",
    )

    (backend / "app.py").write_text(
        'import os\nos.getenv("FRONTEND_KEY")',
        encoding="utf-8",
    )

    result = Engine().run(tmp_path)

    assert any(
        finding.rule_id == "ENV004" and finding.variable_name == "FRONTEND_KEY"
        for finding in result.findings
    )
