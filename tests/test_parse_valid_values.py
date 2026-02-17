import thetaray.feature_feasibility.error_logger.error_context as ec
from thetaray.tools.parsers import excel_parser as xp
from thetaray.tools.parsers.excel_parser import parse_valid_values, HeaderValidationRules

from test_utils import mk_df


def test_valid_values_has_expected_sets(valid_values_catalog):
    names = {s.name for s in valid_values_catalog.sets}
    expected = {"CurrencyCodes", "RiskLevels", "TransactionTypes"}
    assert names & expected == expected & names


def test_catalog_not_empty(valid_values_catalog):
    assert valid_values_catalog.sets
    assert all(s.name.strip() for s in valid_values_catalog.sets)


def test_each_set_has_values(valid_values_catalog):
    for s in valid_values_catalog.sets:
        assert s.values, f"No values for set {s.name}"
        for v in s.values:
            assert v.value.strip(), f"Empty value in set {s.name}"


def test_parses_basic_sets_and_values(monkeypatch):
    def fake_tab(path, tab):
        assert tab == "valid values"
        cols = ["Valid Values Name", "Value", "Description"]
        rows = [
            ["CurrencyCodes", "USD", "US Dollar"],
            ["", "EUR", "Euro"],
            ["RiskLevels", "High", ""],
            ["", "Low", "Low risk"],
        ]
        return mk_df(cols, rows)

    monkeypatch.setattr(xp, "_excel_tab_to_df", fake_tab)

    catalog = parse_valid_values("dummy.xlsx")
    names = [s.name for s in catalog.sets]
    assert names == ["CurrencyCodes", "RiskLevels"]

    cc = catalog.sets[0].values
    rl = catalog.sets[1].values

    assert {v.value for v in cc} == {"USD", "EUR"}
    assert {v.description for v in cc} == {"US Dollar", "Euro"}
    assert {v.value for v in rl} == {"High", "Low"}
    assert {v.description for v in rl} == {None, "Low risk"}


def test_missing_description_column_is_ok(monkeypatch):
    def fake_tab(path, tab):
        assert tab == "valid values"
        cols = ["Valid Values Name", "Value"]
        rows = [
            ["Codes", "A"],
            ["", "B"],
        ]
        return mk_df(cols, rows)

    monkeypatch.setattr(xp, "_excel_tab_to_df", fake_tab)

    catalog = parse_valid_values("dummy.xlsx")
    vals = catalog.sets[0].values
    assert {v.value for v in vals} == {"A", "B"}
    assert all(v.description is None for v in vals)


def test_missing_required_headers_collects_error(monkeypatch):
    def fake_tab(path, tab):
        assert tab == "valid values"
        cols = ["Valid Values Name", "Description"]
        rows = [["Codes", "desc"]]
        return mk_df(cols, rows)

    monkeypatch.setattr(xp, "_excel_tab_to_df", fake_tab)

    catalog = parse_valid_values("dummy.xlsx")
    assert catalog.sets == []

    report = ec.error_report.as_dict()
    assert any(
        (e.get("tab") == "valid values") and ("Missing required columns" in e["message"])
        for e in report["format_errors"]
    )
