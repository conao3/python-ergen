import shutil
import subprocess

import pytest

from ergen.main import generate_erd, main
from ergen.types import ColumnType, ErdType


@pytest.fixture
def punctuation_schema():
    parent_name = 'authors & "friends":archive\\'
    type_arg = "x&y"
    return ErdType.model_validate(
        {
            "version": 1,
            "title": 'A "quoted" title with \\N\nSecond line',
            "tables": [
                {
                    "name": parent_name,
                    "columns": [
                        {
                            "name": "key: id",
                            "type": "List<T>",
                            "type_arg1": type_arg,
                            "type_arg2": 0,
                        },
                        {"name": r"user\N", "type": r"type\G"},
                        {"name": "_ergen_port_6b65793a206964", "type": "INT"},
                    ],
                },
                {
                    "name": "文書",
                    "columns": [
                        {
                            "name": "author&name",
                            "type": "INT",
                            "foreign_key": {
                                "ref_table": parent_name,
                                "ref_column": "key: id",
                            },
                        },
                    ],
                },
            ],
        }
    )


def test_quoted_dot_and_escaped_html_labels(punctuation_schema):
    output = generate_erd(punctuation_schema)
    assert main(punctuation_schema) == output
    title = r'label="A \"quoted\" title with \\N\nSecond line"'
    assert title in output
    assert "authors &amp; &quot;friends&quot;:archive" in output
    assert "List&lt;T&gt;(x&amp;y, 0)" in output
    assert r"user\\N" in output
    assert r"type\\G" in output
    assert "author&amp;name" in output
    assert 'port="_ergen_port_6b65793a206964"' in output
    assert 'port="_ergen_port_5f657267656e5f706f72745f' in output
    assert ':"_ergen_port_6b65793a206964" -> "文書":' in output


def test_graphviz_renders_labels_and_ports(punctuation_schema):
    dot = shutil.which("dot")
    if not dot:
        pytest.skip("Graphviz is not installed")
    result = subprocess.run(
        [dot, "-Tsvg"],
        input=generate_erd(punctuation_schema),
        text=True,
        capture_output=True,
        check=True,
        timeout=10,
    )
    assert result.stderr == ""
    assert 'class="edge"' in result.stdout
    assert r"user\N" in result.stdout
    assert r"type\G" in result.stdout
    assert "Second line" in result.stdout
    assert r"\N" in result.stdout


@pytest.mark.parametrize("key", ["primary_key", "PrimaryKey", "IsPrimaryKey"])
def test_primary_key_accepts_documented_and_sample_field_names(key):
    data = {"name": "id", "type": "INT", key: True}
    column = ColumnType.model_validate(data)
    assert column.primary_key is True
    assert column.model_dump(by_alias=True)["PrimaryKey"] is True
