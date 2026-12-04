from unittest.mock import patch

import pytest

from envdoctor.core.scanner import Scanner


class FakeEntry:
    def __init__(
        self,
        name,
        path,
        symlink=False,
        directory=False,
        file=False,
        stat_error=None,
    ):
        self.name = name
        self.path = path
        self.symlink = symlink
        self.directory = directory
        self.file = file
        self.stat_error = stat_error

    def is_symlink(self):
        return self.symlink

    def is_dir(self, follow_symlinks=False):
        return self.directory

    def is_file(self, follow_symlinks=False):
        return self.file

    def stat(self, follow_symlinks=False):
        if self.stat_error:
            raise self.stat_error

        return type("Stat", (), {"st_size": 10})()


class FakeScandir:
    def __init__(self, entries):
        self.entries = entries

    def __enter__(self):
        return iter(self.entries)

    def __exit__(self, exc_type, exc_value, traceback):
        return False


def test_reject_zero_file_size_limit():
    with pytest.raises(ValueError):
        Scanner(max_file_size=0)


def test_reject_negative_file_size_limit():
    with pytest.raises(ValueError):
        Scanner(max_file_size=-1)


def test_reject_nonexistent_directory(tmp_path):
    root = tmp_path / "inexistente"

    with pytest.raises(FileNotFoundError):
        Scanner().scan(root)


def test_reject_file_as_root(tmp_path):
    root = tmp_path / "arquivo.txt"
    root.write_text("conteudo", encoding="utf-8")

    with pytest.raises(NotADirectoryError):
        Scanner().scan(root)


def test_ignore_symbolic_links(tmp_path):
    entry = FakeEntry(
        name="app.py",
        path=str(tmp_path / "app.py"),
        symlink=True,
    )

    with patch(
        "envdoctor.core.scanner.os.scandir",
        return_value=FakeScandir([entry]),
    ):
        result = Scanner().scan(tmp_path)

    assert result.source_files == ()


def test_ignore_non_regular_files(tmp_path):
    entry = FakeEntry(
        name="app.py",
        path=str(tmp_path / "app.py"),
    )

    with patch(
        "envdoctor.core.scanner.os.scandir",
        return_value=FakeScandir([entry]),
    ):
        result = Scanner().scan(tmp_path)

    assert result.source_files == ()


def test_record_file_inspection_errors(tmp_path):
    entry = FakeEntry(
        name=".env.example",
        path=str(tmp_path / ".env.example"),
        file=True,
        stat_error=PermissionError(),
    )

    with patch(
        "envdoctor.core.scanner.os.scandir",
        return_value=FakeScandir([entry]),
    ):
        result = Scanner().scan(tmp_path)

    assert len(result.errors) == 1
    assert "PermissionError" in result.errors[0]


def test_record_directory_scanning_errors(tmp_path):
    with patch(
        "envdoctor.core.scanner.os.scandir",
        side_effect=PermissionError(),
    ):
        result = Scanner().scan(tmp_path)

    assert len(result.errors) == 1
    assert "PermissionError" in result.errors[0]
