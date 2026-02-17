import thetaray.feature_feasibility.error_logger.error_context as ec
from thetaray.tools.parsers import excel_parser as xp
from thetaray.tools.parsers.excel_parser import parse_data_dictionary, HeaderValidationRules

from test_utils import mk_df


def _table(schema, name):
    return next((t for t in schema.tables if t.table_name == name), None)


def test_data_dictionary_has_expected_tables(data_schema):
    names = {t.table_name for t in data_schema.tables}
    expected = {"ActivityHist", "Customer", "CountryRisk", "ProhibitedCountries", "CryptoKeywords", "TransactionTypes"}
    assert names == expected


def test_all_columns_have_descriptions(data_schema):
    for table in data_schema.tables:
        for col in table.columns:
            assert col.description.strip()


def test_parses_basic_schema_and_order(monkeypatch):
    def fake_tab(path, tab):
        assert tab == "data dictionary"
        cols = ["Table Name", "Column Name", "Data Type", "Description"]
        rows = [
            ["Customers", "CustomerID", "INT", "id"],
            ["", "FirstName", "VARCHAR(50)", "first"],
            ["", "LastName", "VARCHAR(50)", "last"],
            ["Transactions", "TransactionID", "INT", "txn id"],
            ["", "CustomerID", "INT", "fk to Customers"],
            ["", "Amount", "DECIMAL(12,2)", "amount"],
        ]
        return mk_df(cols, rows)

    monkeypatch.setattr(xp, "_excel_tab_to_df", fake_tab)

    schema = parse_data_dictionary("dummy.xlsx")
    names = [t.table_name for t in schema.tables]
    assert names == ["Customers", "Transactions"]

    cust_cols = [c.column_name for c in schema.tables[0].columns]
    assert cust_cols == ["CustomerID", "FirstName", "LastName"]

    txn_cols = [c.column_name for c in schema.tables[1].columns]
    assert txn_cols[:3] == ["TransactionID", "CustomerID", "Amount"]


def test_forward_fill_and_optional_fields(monkeypatch):
    def fake_tab(path, tab):
        assert tab == "data dictionary"
        cols = [
            "Table Name", "Column Name", "Data Type", "Description",
            "Key Type", "References To", "Format", "Valid Values Name"
        ]
        rows = [
            ["Transactions", "TransactionID", "INT", "pk", "Primary Key", "", "", ""],
            ["", "CustomerID", "INT", "fk", "Foreign Key", "Customers.Email", "", ""],
            ["", "Currency", "CHAR(3)", "currency", "", "", "", "CurrencyCodes"],
            ["Customers", "Email", "VARCHAR(100)", "email", "", "", "email@fmt", ""],
        ]
        return mk_df(cols, rows)

    monkeypatch.setattr(xp, "_excel_tab_to_df", fake_tab)

    schema = parse_data_dictionary("dummy.xlsx")
    txn = next(t for t in schema.tables if t.table_name == "Transactions")
    cust = next(t for t in schema.tables if t.table_name == "Customers")

    cid = next(c for c in txn.columns if c.column_name == "CustomerID")
    assert (cid.key_type or "").lower().startswith("foreign")
    assert cid.references_to == "Customers.Email"

    cur = next(c for c in txn.columns if c.column_name == "Currency")
    assert cur.valid_values_name == "CurrencyCodes"

    email = next(c for c in cust.columns if c.column_name == "Email")
    assert email.format == "email@fmt"


def test_missing_required_headers_raise(monkeypatch):
    def fake_tab(path, tab):
        assert tab == "data dictionary"
        cols = ["Table Name", "Data Type", "Description"]
        rows = [["Customers", "INT", "desc"]]
        return mk_df(cols, rows)

    monkeypatch.setattr(xp, "_excel_tab_to_df", fake_tab)

    schema = parse_data_dictionary("dummy.xlsx")
    assert schema.tables == []
    report = ec.error_report.as_dict()
    assert any(
        "Missing required columns in 'Data Dictionary'" in e.get("message", "")
        for e in report.get("format_errors", [])
    )
