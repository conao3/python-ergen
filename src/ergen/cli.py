import sys
from typing import NoReturn

import typer
import yaml
from pydantic import ValidationError

from . import main, types

app = typer.Typer()


def _fail(input_file: str, message: str) -> NoReturn:
    source = "standard input" if input_file == "-" else input_file
    typer.echo(f"Error in {source}: {message}", err=True)
    raise typer.Exit(1)


def _load_yaml(input_file: str):
    try:
        if input_file == "-":
            return yaml.safe_load(sys.stdin)
        with open(input_file, encoding="utf-8") as stream:
            return yaml.safe_load(stream)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        _fail(input_file, str(exc))


def _load_schema(input_file: str) -> types.ErdType:
    data = _load_yaml(input_file)
    if not isinstance(data, dict):
        _fail(input_file, "expected a YAML mapping for the schema")
    try:
        return types.ErdType.model_validate(data)
    except ValidationError as exc:
        issues = []
        for error in exc.errors(include_url=False, include_input=False):
            path = ".".join(map(str, error["loc"]))
            issues.append(f"  {path}: {error['msg']}")
        _fail(input_file, "invalid schema\n" + "\n".join(issues))


@app.command()
def ping(
    input_file: str = typer.Argument(..., help="YAML file, or - for stdin"),
):
    """Load and echo a YAML document."""
    data = _load_yaml(input_file)
    typer.echo(f"Input file: {input_file}")
    typer.echo(yaml.dump(data))


@app.command()
def er(
    input_file: str = typer.Argument(..., help="YAML file, or - for stdin"),
):
    """Generate an entity-relationship diagram in Graphviz DOT."""
    data = _load_schema(input_file)
    try:
        diagram = main.generate_erd(data)
    except ValueError as exc:
        _fail(input_file, str(exc))
    typer.echo(diagram)


@app.command()
def validate(
    input_file: str = typer.Argument(..., help="YAML file, or - for stdin"),
):
    """Check schema structure, duplicate names, and foreign-key targets."""
    issues = types.schema_issues(_load_schema(input_file))
    if issues:
        _fail(input_file, "invalid schema\n  " + "\n  ".join(issues))
    typer.echo("Schema is valid.")


@app.callback()
def callback():
    pass


if __name__ == "__main__":
    app()
