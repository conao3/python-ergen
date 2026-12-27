<p align="center"><img src="docs/assets/banner.png" alt="ergen: Make database diagrams from one simple YAML file" width="880"></p>
<p align="center"><strong>Make database diagrams from one simple YAML file</strong></p>
<p align="center"><a href="LICENSE"><img src="https://img.shields.io/github/license/conao3/python-ergen" alt="License"></a> <a href="https://github.com/conao3/python-ergen/stargazers"><img src="https://img.shields.io/github/stars/conao3/python-ergen?style=flat" alt="GitHub stars"></a></p>
<p align="center"><a href="#installation">Installation</a> | <a href="#usage">Usage</a> | <a href="#license">License</a></p>

Maintaining database entity-relationship diagrams by hand in GUI tools makes schema diffs hard to review in version control. `ergen` is a Typer CLI that reads a declarative YAML schema definition and emits Graphviz DOT output so you can render diagrams directly from source files.

## Installation

Clone the repository and install with Poetry (make sure Graphviz `dot` is installed if you want to render PNG or SVG images):

```bash
git clone https://github.com/conao3/python-ergen.git
cd python-ergen
poetry install
```

## Usage

Generate Graphviz DOT output from a YAML schema and pipe it into `dot`:

```bash
poetry run ergen er sample/dvdrental/erd.yml | dot -Tpng > erd.png
```

Read from standard input with `-`:

```bash
cat schema.yml | poetry run ergen er - | dot -Tsvg > erd.svg
```

Validate a schema file or check parsing with `ping`:

```bash
poetry run ergen validate sample/dvdrental/erd.yml
poetry run ergen ping sample/dvdrental/erd.yml
```

Example DOT excerpt from `ergen er`:

```dot
digraph ERD {
  rankdir=LR;
  "actor" [shape=none, label=<...>]
  "film_actor" -> "actor" [arrowhead=crow];
}
```

## Commands and Schema Format

- `ergen er <path|->`: emit a Graphviz DOT entity-relationship diagram
- `ergen validate <path|->`: validate YAML schema structure
- `ergen ping <path|->`: verify that a schema file loads cleanly
- Accepts both `snake_case` and `PascalCase` schema keys; see `sample/dvdrental/erd.yml` for a complete example

## License

Apache-2.0. See [LICENSE](LICENSE) for details.
