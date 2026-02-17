"""Database schema models"""
import re
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

import thetaray.feature_feasibility.error_logger.error_context

SQL_TYPE_PATTERN = re.compile(r"^\s*([A-Za-z]+)\s*(?:\((.*?)\))?\s*$")

ALLOWED_SQL_BASE_TYPES = {
    "char", "varchar", "nchar", "nvarchar", "text", "clob", "string",
    "int", "integer", "bigint", "smallint", "tinyint",
    "double", "float", "real", "decimal", "numeric",
    "timestamp", "datetime", "date", "time",
    "boolean", "bool",
}


class ColumnDefinition(BaseModel):
    """Represents a single column definition in a table"""
    column_name: str = Field(..., description="Name of the column.")
    data_type: str = Field(..., description="Data type of the column.")
    key_type: Optional[str] = Field(None, description="Type of key (Primary Key, Foreign Key, etc.)")
    references_to: Optional[str] = Field(None, description="Table.Column that this foreign key references")
    format: Optional[str] = Field(None, description="Format specification for date/time fields")
    description: str = Field(..., description="Description of what the column contains.")
    valid_values_name: Optional[str] = Field(None, description="Valid values set name for this field.")
    occurred_on: Optional[bool] = Field(False, description="Whether this field indicates when the event occurred.")

    @field_validator("data_type")
    def validate_sql_data_type(cls, v: str) -> str:
        s = str(v).strip()
        m = SQL_TYPE_PATTERN.match(s)
        if not m:
            msg = f"Invalid SQL type syntax: {s!r}"
            thetaray.feature_feasibility.error_logger.error_context.error_report.add("invalid_data_types", msg, {"value": s})
            return s
        base = m.group(1).lower()
        if base not in ALLOWED_SQL_BASE_TYPES:
            allowed = ", ".join(sorted(ALLOWED_SQL_BASE_TYPES))
            msg = f"Unsupported SQL Base type: {base!r}. Allowed: {allowed}"
            thetaray.feature_feasibility.error_logger.error_context.error_report.add("invalid_data_types", msg, {"value": s})
        return s


class TableDefinition(BaseModel):
    """Represents a complete table definition with all its columns"""
    table_name: str = Field(..., description="Name of the table")
    columns: List[ColumnDefinition] = Field(default_factory=list, description="List of column definitions")


class DatabaseSchema(BaseModel):
    """Represents the complete database schema with all table definitions"""
    tables: List[TableDefinition] = Field(default_factory=list, description="List of all table definitions")
