from pathlib import Path

import pytest
from typer.testing import CliRunner

from ergen.cli import app

runner = CliRunner()
SAMPLE = Path(__file__).resolve().parents[1] / "sample/dvdrental/erd.yml"
SCHEMA = "version: 1\ntitle: Café\ntables: []\n"


def test_sample_works_with_both_schema_commands():
    diagram = runner.invoke(app, ["er", str(SAMPLE)])
    assert diagram.exit_code == 0
    assert diagram.stdout.startswith("digraph {")
    assert '"film":"film_id" -> "film_category":"film_id"' in diagram.stdout
    assert not diagram.stderr

    checked = runner.invoke(app, ["validate", str(SAMPLE)])
    assert checked.exit_code == 0
    assert checked.stdout == "Schema is valid.\n"


@pytest.mark.parametrize("command", ["er", "validate", "ping"])
def test_stdin_matches_utf8_file(tmp_path, command):
    path = tmp_path / "schema.yml"
    path.write_text(SCHEMA, encoding="utf-8")
    file_run = runner.invoke(app, [command, str(path)])
    pipe_run = runner.invoke(app, [command, "-"], input=SCHEMA)
    assert file_run.exit_code == pipe_run.exit_code == 0
    expected = file_run.stdout.replace(f"Input file: {path}", "Input file: -")
    assert pipe_run.stdout == expected
    if command == "er":
        assert 'label="Café"' in pipe_run.stdout


@pytest.mark.parametrize("command", ["er", "validate"])
@pytest.mark.parametrize(
    ("yaml_text", "expected"),
    [
        ("", "expected a YAML mapping"),
        ("- version: 1", "expected a YAML mapping"),
        ("plain text", "expected a YAML mapping"),
        ("version: 1\ntables: [\n", "while parsing"),
        ("version: 1\ntables: wrong", "tables: Input should be a valid list"),
        ("tables: []", "Version: Field required"),
    ],
)
def test_invalid_schema_reports_context_without_dot(command, yaml_text,
                                                    expected):
    result = runner.invoke(app, [command, "-"], input=yaml_text)
    assert result.exit_code == 1
    assert result.stdout == ""
    assert "Error in standard input:" in result.stderr
    assert expected in result.stderr
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize("command", ["er", "validate", "ping"])
@pytest.mark.parametrize("invalid_bytes", [None, b"\xff"])
def test_file_access_and_decode_errors(tmp_path, command, invalid_bytes):
    path = tmp_path / "bad.yml"
    if invalid_bytes is not None:
        path.write_bytes(invalid_bytes)
    result = runner.invoke(app, [command, str(path)])
    assert result.exit_code == 1
    assert result.stdout == ""
    assert f"Error in {path}:" in result.stderr
    assert "Traceback" not in result.stderr


def test_validate_reports_duplicates_and_missing_targets():
    source = """\
version: 1
tables:
  - name: users
    columns:
      - name: id
        type: INTEGER
      - name: id
        type: INTEGER
  - name: users
    columns: []
  - name: posts
    columns:
      - name: user_id
        type: INTEGER
        foreign_key: {ref_table: users, ref_column: typo}
      - name: group_id
        type: INTEGER
        foreign_key: {ref_table: groups}
"""
    result = runner.invoke(app, ["validate", "-"], input=source)
    assert result.exit_code == 1
    assert result.stdout == ""
    assert "duplicate table name 'users'" in result.stderr
    assert "duplicate column 'id' in table 'users'" in result.stderr
    assert "'user_id' references unknown column 'typo'" in result.stderr
    assert "'group_id' references unknown table 'groups'" in result.stderr
    assert runner.invoke(app, ["er", "-"], input=source).exit_code == 0


def test_validate_allows_forward_self_and_table_only_references():
    source = """\
Version: 1
Tables:
  - Name: posts
    Columns:
      - Name: id
        Type: INTEGER
      - Name: previous
        Type: INTEGER
        ForeignKey: {RefTable: posts, RefColumn: id}
      - Name: user_id
        Type: INTEGER
        ForeignKey: {RefTable: users}
  - Name: users
    Columns: []
"""
    checked = runner.invoke(app, ["validate", "-"], input=source)
    assert checked.exit_code == 0
    diagram = runner.invoke(app, ["er", "-"], input=source)
    assert diagram.exit_code == 0
    assert '"users" -> "posts":"user_id"' in diagram.stdout
    assert '"posts":"id" -> "posts":"previous"' in diagram.stdout
    assert ':"None"' not in diagram.stdout


@pytest.mark.parametrize("command", ["er", "validate", "ping"])
def test_invalid_yaml_date_reports_input_error(command):
    source = "version: 1\ntitle: 2025-02-30\ntables: []\n"
    result = runner.invoke(app, [command, "-"], input=source)
    assert result.exit_code == 1
    assert result.stdout == ""
    assert "Error in standard input:" in result.stderr
    assert "day" in result.stderr and "range" in result.stderr


def test_er_rejects_nul_but_keeps_literal_backslash_in_title():
    source = 'version: 1\ntitle: "{}"\ntables: []\n'
    result = runner.invoke(app, ["er", "-"], input=source.format(r"a\0b"))
    assert result.exit_code == 1
    assert result.stdout == ""
    assert "Error in standard input:" in result.stderr
    assert r"cannot contain NUL: 'a\x00b'" in result.stderr
    literal = runner.invoke(app, ["er", "-"], input=source.format(r"a\\0b"))
    assert literal.exit_code == 0
    assert r'label="a\\0b"' in literal.stdout
