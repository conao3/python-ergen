from html import escape
from pathlib import Path
import re

import jinja2

from . import types

_PORT_PREFIX = "_ergen_port_"
_SIMPLE_PORT = re.compile(r"[A-Za-z0-9_]+")


def _dot_string(value: str) -> str:
    """Quote a DOT identifier or label, preserving literal backslashes."""
    if "\0" in value:
        raise ValueError(f"DOT strings cannot contain NUL: {value!r}")
    value = value.replace("\\", "\\\\").replace('"', '\\"')
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    return '"' + value.replace("\n", r"\n") + '"'


def _html_text(value: str) -> str:
    """Graphviz expands backslash escapes even in HTML-like labels."""
    return escape(value).replace("\\", "\\\\")


def _port(value: str) -> str:
    """Keep plain port names; encode names Graphviz may parse as syntax."""
    if _SIMPLE_PORT.fullmatch(value) and not value.startswith(_PORT_PREFIX):
        return value
    return _PORT_PREFIX + value.encode("utf-8").hex()


current_dir = Path(__file__).resolve().parent
fileSystemLoader = jinja2.FileSystemLoader(searchpath=current_dir / "template")
env = jinja2.Environment(loader=fileSystemLoader)
env.filters.update(
    dot_string=_dot_string, html_text=_html_text, port_name=_port
)


def main(data: types.ErdType) -> str:
    return generate_erd(data)


def generate_erd(data: types.ErdType) -> str:
    template = env.get_template("erd.dot.jinja")
    return template.render(**data.model_dump())
