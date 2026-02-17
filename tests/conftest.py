import pytest
from pathlib import Path

import thetaray.feature_feasibility.error_logger.error_context as ec
from thetaray.feature_feasibility.error_logger.error_report import ErrorReport
from thetaray.tools.parsers import excel_parser as xp
from thetaray.tools.parsers import header_validation_rules as hvr
from thetaray.tools.parsers.excel_parser import parse_tables_dictionary, parse_data_dictionary, parse_valid_values
from thetaray.config.models import FeasibilityConfig, AzureOpenAIConfig, ReportGenerationConfig

config = FeasibilityConfig.from_yaml(Path("tests/example/sample_config.yaml"))
data_file = str(config.report_generation.data_dictionary_path)


@pytest.fixture(scope="module")
def tables_dict():
    return parse_tables_dictionary(data_file)


@pytest.fixture(scope="module")
def data_schema():
    return parse_data_dictionary(data_file)


@pytest.fixture(scope="module")
def valid_values_catalog():
    return parse_valid_values(data_file)


@pytest.fixture(autouse=True)
def reset_error_report(monkeypatch):
    ec.error_report = ErrorReport()
    monkeypatch.setattr(xp, "error_report", ec.error_report)
    monkeypatch.setattr(hvr, "error_report", ec.error_report)
    yield
