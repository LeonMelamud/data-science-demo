import thetaray.feature_feasibility.error_logger.error_context as ec
from thetaray.tools.parsers import excel_parser as xp
from thetaray.tools.parsers.excel_parser import parse_tables_dictionary, HeaderValidationRules

from test_utils import mk_df


def test_tables_dictionary_has_expected_entries(tables_dict):
    names = {e.table_name for e in tables_dict.entries}
    expected = {"Customer", "ActivityHist", "CountryRisk", "ProhibitedCountries", "TransactionTypes", "CryptoKeywords"}
    assert names == expected


def test_tables_dictionary_entry_shapes(tables_dict):
    for e in tables_dict.entries:
        assert isinstance(e.table_name, str) and e.table_name.strip()
        assert isinstance(e.description, str)
        assert isinstance(e.sample_data_filename, str)


def test_parses_basic_rows(monkeypatch):
    def fake_tab(path, tab):
        assert tab == "tables dictionary"
        cols = ["Table Name", "Description", "Sample File name"]
        rows = [
            ["Customer", "Customer Data", "customer_data.csv"],
            ["ActivityHist", "Transactions", "sample_trx_csv.csv"],
            ["CountryRisk", "Country risk levels", "country_risk.csv"],
        ]
        return mk_df(cols, rows)

    monkeypatch.setattr(xp, "_excel_tab_to_df", fake_tab)

    dd = parse_tables_dictionary("dummy.xlsx")
    names = {e.table_name for e in dd.entries}
    assert names == {"Customer", "ActivityHist", "CountryRisk"}


def test_header_validation_blocks_unexpected_columns(monkeypatch):
    def fake_tab(path, tab):
        assert tab == "tables dictionary"
        cols = ["Table Name", "Description", "Extra"]
        rows = [["T", "D", "X"]]
        return mk_df(cols, rows)

    monkeypatch.setattr(xp, "_excel_tab_to_df", fake_tab)

    rules = HeaderValidationRules(
        allowed={"table name", "description"},
    )

    dd = parse_tables_dictionary("dummy.xlsx", header_rules=rules)
    assert dd.entries == []

    report = ec.error_report.as_dict()
    assert any(
        ("Unexpected columns" in e.get("message", "")) and (e.get("tab") == "tables dictionary")
        for e in report.get("format_errors", [])
    )


def test_case_sensitive_allowed_headers_pass(monkeypatch):
    def fake_tab(path, tab):
        assert tab == "tables dictionary"
        cols = ["Table Name", "Description", "Sample File name"]
        rows = [["T", "D", "S"]]
        return mk_df(cols, rows)

    monkeypatch.setattr(xp, "_excel_tab_to_df", fake_tab)

    rules = HeaderValidationRules(
        allowed={"Table Name", "Description", "Sample File name"},
    )
    dd = parse_tables_dictionary("dummy.xlsx", header_rules=rules)
    assert len(dd.entries) == 1


def test_case_insensitive_duplicates_detected(monkeypatch):
    def fake_tab(path, tab):
        assert tab == "tables dictionary"
        cols = ["Table Name", "table name", "Description"]
        rows = [["A", "B", "desc"]]
        return mk_df(cols, rows)

    monkeypatch.setattr(xp, "_excel_tab_to_df", fake_tab)

    rules = HeaderValidationRules()
    dd = parse_tables_dictionary("dummy.xlsx", header_rules=rules)
    assert dd.entries == []

    report = ec.error_report.as_dict()
    assert any(
        ("Duplicate column headers" in e.get("message", "")) and (e.get("tab") == "tables dictionary")
        for e in report.get("format_errors", [])
    )
