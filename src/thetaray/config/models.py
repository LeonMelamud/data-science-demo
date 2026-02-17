from pathlib import Path
from pydantic import BaseModel, Field, field_validator
from typing import Optional
import yaml


class AzureOpenAIConfig(BaseModel):
    """Configuration for connecting to Azure OpenAI"""
    azure_deployment: str = Field(..., description="Azure Deployment name")
    azure_endpoint: str = Field(..., description="Endpoint URL for Azure OpenAI")
    api_version: str = Field(..., description="API version")
    api_key: str = Field(..., description="API key for authentication")
    max_retries: int = Field(2, description="Maximum retries for API calls")


class ReportGenerationConfig(BaseModel):
    """Configuration for report generation"""
    data_dictionary_path: Path = Field(..., description="Path to data dictionary Excel file")
    risk_model_path: Path = Field(..., description="Path to risk model Excel file")
    sample_files_folder: Path = Field(..., description="Path to folder with CSV sample files")
    output_path: Path = Field(..., description="Path to output folder")
    client_name: str = Field(..., description="Client name for the report")

    @field_validator("data_dictionary_path", "risk_model_path", "sample_files_folder")
    @classmethod
    def validate_paths_exist(cls, v: Path) -> Path:
        expanded_path = v.expanduser().resolve()
        if not expanded_path.exists():
            raise ValueError(f"Path does not exist: {expanded_path}")
        return expanded_path

    @field_validator("output_path")
    @classmethod
    def validate_output_path(cls, v: Path) -> Path:
        expanded_path = v.expanduser().resolve()
        expanded_path.mkdir(parents=True, exist_ok=True)
        return expanded_path


class FeasibilityConfig(BaseModel):
    """Main configuration for the feasibility tool"""
    azure_openai_connection: AzureOpenAIConfig = Field(..., description="Azure OpenAI connection config")
    report_generation: ReportGenerationConfig = Field(..., description="Report generation config")

    @classmethod
    def from_yaml(cls, config_path: Path) -> "FeasibilityConfig":
        config_path = config_path.expanduser().resolve()
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        with open(config_path, "r", encoding="utf-8") as f:
            config_data = yaml.safe_load(f)
        return cls(**config_data)
