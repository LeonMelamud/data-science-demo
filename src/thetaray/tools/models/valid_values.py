from typing import List, Optional, Set
from pydantic import BaseModel, Field


class ValidValue(BaseModel):
    model_config = {"frozen": True}
    value: str = Field(..., description="Valid value")
    description: Optional[str] = Field(None, description="Description of the valid value")


class ValidValuesSet(BaseModel):
    name: str = Field(..., description="Name of the set of valid values")
    values: Set[ValidValue] = Field(default_factory=set, description="Set of valid values")


class ValidValuesCatalog(BaseModel):
    sets: List[ValidValuesSet] = Field(default_factory=list, description="List of valid values sets")
