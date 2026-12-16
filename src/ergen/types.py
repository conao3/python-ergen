import pydantic

# None is meaningful value, use this magic keyword as default value
default_none = "::None"


def to_camel(arg: str) -> str:
    return "".join(x.capitalize() or " " for x in arg.split("_"))


class CamelModel(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        coerce_numbers_to_str=True,
    )


class ForeignKeyType(CamelModel):
    ref_table: str
    ref_column: str | None = None


class ColumnType(CamelModel):
    name: str
    type: str
    type_arg1: str | None = None
    type_arg2: str | None = None
    nullable: bool = False
    primary_key: bool = pydantic.Field(
        default=False,
        alias="PrimaryKey",
        validation_alias=pydantic.AliasChoices("PrimaryKey", "IsPrimaryKey"),
    )
    foreign_key: ForeignKeyType | None = None
    unique: bool = False
    default: str = default_none
    comment: str | None = None


class TableType(CamelModel):
    name: str
    columns: list[ColumnType]


class ErdType(CamelModel):
    version: float
    tables: list[TableType]
    title: str | None = None


def schema_issues(data: ErdType) -> list[str]:
    """Find duplicate names and unresolved references in source order."""
    issues = []
    table_columns: dict[str, set[str]] = {}

    for table in data.tables:
        if table.name in table_columns:
            issues.append(f"duplicate table name {table.name!r}")
        known_columns = table_columns.setdefault(table.name, set())
        columns: set[str] = set()
        for column in table.columns:
            if column.name in columns:
                issues.append(
                    f"duplicate column {column.name!r} in table {table.name!r}"
                )
            columns.add(column.name)
        known_columns.update(columns)

    for table in data.tables:
        for column in table.columns:
            target = column.foreign_key
            if target is None:
                continue
            location = f"table {table.name!r}, column {column.name!r}"
            if target.ref_table not in table_columns:
                issues.append(
                    f"{location} references unknown table "
                    f"{target.ref_table!r}"
                )
            elif (
                target.ref_column is not None
                and target.ref_column not in table_columns[target.ref_table]
            ):
                issues.append(
                    f"{location} references unknown column "
                    f"{target.ref_column!r}"
                    f" in table {target.ref_table!r}"
                )

    return issues
