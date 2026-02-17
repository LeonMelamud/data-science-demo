"""Data dictionary table model"""
from typing import List, Optional
from pydantic import BaseModel, Field


class TableDictionaryEntry(BaseModel):
    """Represents a single row in the table dictionary"""
    table_name: str = Field(..., description="Name of the table")
    description: str = Field(..., description="Description of what the table contains")
    sample_data_filename: str = Field(..., description="Name of the CSV file containing sample data")
    ingestion_mode: Optional[str] = Field(None, description="Ingestion mode: append, update or overwrite")


class TableDictionary(BaseModel):
    """Represents the complete table dictionary"""
    entries: List[TableDictionaryEntry] = Field(default_factory=list, description="List of table entries")
