<p align="center"><img src="docs/assets/banner.png" alt="ergen: Make database diagrams from one simple YAML file" width="880"></p>

<p align="center"><strong>Make database diagrams from one simple YAML file</strong></p>

<p align="center"><a href="LICENSE"><img src="https://img.shields.io/github/license/conao3/python-ergen" alt="License"></a> <a href="https://github.com/conao3/python-ergen/stargazers"><img src="https://img.shields.io/github/stars/conao3/python-ergen?style=flat" alt="GitHub stars"></a></p>

<p align="center"><a href="#installation">Installation</a> | <a href="#usage">Usage</a> | <a href="#license">License</a></p>

<h1>ergen</h1>

A command-line tool for generating Entity-Relationship Diagrams from YAML definitions.

## Overview

ergen simplifies database documentation by generating ERD diagrams from a single YAML source file. Define your tables and relationships in YAML, and ergen outputs Graphviz DOT format that can be rendered into visual diagrams.

## Features

- Define database schemas in human-readable YAML
- Generate Graphviz DOT files for ER diagrams
- Support for foreign key relationships with automatic edge rendering
- Show column types and type arguments
- Validate table names, column names, and foreign-key targets before rendering

## Installation

```bash
pip install ergen
```

Or with Poetry:

```bash
poetry add ergen
```

## Usage

### Basic Command

```bash
ergen er schema.yaml
```

The command writes DOT to standard output. Pass `-` as the input path to read
YAML from standard input, for example `ergen er - < schema.yaml`. The same
input convention works with `validate` and `ping`.

### YAML Schema Format

Define your database schema in YAML:

```yaml
version: 1.0
title: "My Database Schema"
tables:
  - name: users
    columns:
      - name: id
        type: INTEGER
        primary_key: true
      - name: email
        type: VARCHAR
        type_arg1: 255
        unique: true
      - name: created_at
        type: TIMESTAMP

  - name: posts
    columns:
      - name: id
        type: INTEGER
        primary_key: true
      - name: user_id
        type: INTEGER
        foreign_key:
          ref_table: users
          ref_column: id
      - name: title
        type: VARCHAR
        type_arg1: 200
      - name: content
        type: TEXT
        nullable: true
```

The YAML accepts both snake_case names (such as `ref_table`) and their
PascalCase equivalents (such as `RefTable`). Use `ref_column` to point a
foreign key at a particular column, or omit it to point at the table as a whole.
The DVD rental example in [sample/dvdrental/erd.yml](sample/dvdrental/erd.yml)
uses the PascalCase form.

### Validating Schemas

```bash
ergen validate schema.yaml
```

This command checks the YAML shape and required fields, then reports duplicate
table/column names and references to missing tables or columns. It exits with
status 1 when validation fails. Use it before rendering in scripts or CI;
`ergen er` still accepts partial diagrams with unresolved references.

### Generating Diagrams

Generate a DOT file and render it with Graphviz:

```bash
ergen er schema.yaml > schema.dot
dot -Tpng schema.dot -o schema.png
```

## Requirements

- Python 3.11 or higher
- Graphviz is only required to render DOT files as images, not
  to generate DOT.

## Contributing

With the Poetry dependencies installed, run `make lint` and `make test`.
`make build` creates the wheel and source distribution. Tests do not need
network access; the Graphviz integration test is skipped if `dot` is absent.

## License

Apache License 2.0 - see [LICENSE](LICENSE) for details.

## Author

Naoya Yamashita ([@conao3](https://github.com/conao3))
