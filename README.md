# EnvDoctor

**Environment Configuration Auditor**

EnvDoctor is a Python command-line tool designed to audit environment configuration files, detect missing variables, identify configuration inconsistencies, and detect potentially exposed secrets in software projects.

## Status

Under development — MVP 0.1.0.

## Requirements

- Python 3.11 or higher.

## Features

The current MVP includes:

- **Environment File Parsing:** Reads and parses `.env` and `.env.example` files.
- **Configuration Comparison:** Identifies missing, empty, and duplicate environment variables.
- **Source Code Analysis:** Detects references to environment variables in Python source code.
- **Undefined References:** Identifies environment variables used in source code but missing from the reference configuration.
- **Secret Detection:** Identifies potentially exposed secrets in configuration files and hard-coded credentials in source code.
- **File Scanning:** Scans project directories while respecting file size limits and ignored directories.
- **Reporting:** Provides findings through terminal output and JSON reports.

## Security Considerations

- Real `.env` files are not scanned by default.
- Secret values are masked in findings.
- The tool is designed to audit files without modifying project configurations.

## Current Limitations

- Source code environment-variable analysis currently supports Python.
- JavaScript and TypeScript source files can be identified during scanning, but their environment-variable references are not yet analyzed.
- Secret detection relies on predefined patterns and may produce false positives or miss certain credentials.

## Development

The project uses the following tools and libraries:

- Python
- Typer
- Rich
- Pydantic
- Pytest
- Ruff

## Running Tests

Run the test suite with:

```bash
pytest -v
```

Check code quality with:

```bash
ruff check .
ruff format --check .
```

## License

This project is licensed under the MIT License.