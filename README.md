# Data Science Demo

A demo project for testing the [Data Science Orchestrator](https://github.com/overcut/overcut-playbooks/tree/main/data-science-orchestrator) Overcut workflow.

## Overview

This project contains a simplified ThetaRay-style data pipeline with:
- Excel data dictionary parser (tables, columns, valid values)
- PySpark dataset schema generator
- Pydantic models for validation
- pytest test suite with coverage

## Project Structure

```
src/thetaray/
├── tools/
│   ├── parsers/
│   │   ├── excel_parser.py          # Parse Excel data dictionaries
│   │   └── header_validation_rules.py
│   └── models/
│       ├── data_dictionary.py       # Column/table schema models
│       ├── table_dictionary.py      # Table metadata models
│       └── valid_values.py          # Valid values catalog models
├── feature_feasibility/
│   ├── error_logger/
│   │   ├── error_report.py          # Error collection
│   │   └── error_context.py         # Global error context
│   └── common/
│       └── logger.py                # Logging utilities
└── config/
    └── models.py                    # Configuration models

tests/
├── conftest.py                      # Shared fixtures
├── test_utils.py                    # Test helpers
├── test_parse_data_dictionary.py    # Data dictionary tests
├── test_parse_tables_dictionary.py  # Tables dictionary tests
├── test_parse_valid_values.py       # Valid values tests
└── example/
    ├── data/
    │   └── data_dictionary.xlsx     # Sample Excel file
    └── sample_config.yaml           # Sample configuration
```

## Quick Start

```bash
# Install dependencies
uv sync

# Run tests
PYTHONPATH=src uv run pytest tests/ -v

# Run with coverage
PYTHONPATH=src uv run pytest tests/ -v --cov=thetaray --cov-report=term-missing
```

## Overcut Workflow

This repo is designed to be used with the **Data Science Orchestrator** workflow from [overcut-playbooks](https://github.com/overcut/overcut-playbooks).

Trigger the workflow with `/data-science` in an issue comment.
