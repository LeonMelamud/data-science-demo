from collections import OrderedDict
from typing import Optional, List, Set

import pandas as pd

from thetaray.tools.models.data_dictionary import DatabaseSchema, TableDefinition, ColumnDefinition
from thetaray.tools.models.table_dictionary import TableDictionary, TableDictionaryEntry
from thetaray.tools.models.valid_values import ValidValuesCatalog, ValidValuesSet, ValidValue
from thetaray.feature_feasibility.error_logger.error_report import ErrorReport
from thetaray.tools.parsers.header_validation_rules import _norm, HeaderValidationRules, validate_headers
from thetaray.feature_feasibility.common.logger import get_logger


logger = get_logger(__name__)
error_report = ErrorReport()


def _choose_engine(path: str) -> Optional[str]:
    ext = path.split(".")[-1].lower()
    if ext == "xlsx":
        return "openpyxl"
    if ext == "xls":
        return "xlrd"
    return None


def _excel_tab_to_df(path: str, tab_name: str):
    engine = _choose_engine(path)
    try:
        with pd.ExcelFile(path, engine=engine) as xf:
            sheet = next((s for s in xf.sheet_names if _norm(s).casefold() == tab_name.casefold()), None)
            if sheet is None:
                msg = f"'{tab_name}' sheet not found. Available sheets: {xf.sheet_names}"
                logger.error(msg)
                error_report.add("format_errors", msg, {"tab": tab_name})
                return pd.DataFrame()
            df = xf.parse(sheet)
            logger.info(f"Sheet {sheet} was parsed from {path}")
        return df
    except FileNotFoundError:
        msg = f"File not found: {path}"
        logger.error(msg)
        error_report.add("format_errors", msg, {"path": str(path)})
        return pd.DataFrame()
    except PermissionError:
        msg = f"Permission denied: {path}"
        logger.error(msg)
        error_report.add("format_errors", msg, {"path": str(path)})
        return pd.DataFrame()
    except Exception as e:
        msg = f"Failed to read Excel file '{path}': {e}"
        logger.error(msg)
        error_report.add("format_errors", msg, {"path": str(path)})
        return pd.DataFrame()


def parse_tables_dictionary(path: str, header_rules: Optional[HeaderValidationRules] = None) -> TableDictionary:
    logger.info("Starting to parse Tables Dictionary")
    entries: List[TableDictionaryEntry] = []
    seen: Set[str] = set()

    df = _excel_tab_to_df(path, "tables dictionary")
    if df.empty:
        logger.info("Finished parsing Tables Dictionary (empty)")
        return TableDictionary(entries=[])

    raw_headers = list(df.columns)
    if header_rules:
        try:
            validate_headers(raw_headers, "tables dictionary", header_rules)
        except Exception:
            logger.info("Finished parsing Tables Dictionary (header validation error)")
            return TableDictionary(entries=[])

    df.columns = [_norm(c) for c in raw_headers]
    colmap = {
        "table_name": next((c for c in df.columns if "table" in c and "name" in c), None),
        "description": next((c for c in df.columns if "desc" in c), None),
        "sample_data_filename": next((c for c in df.columns if "sample" in c), None),
        "ingestion_type": next((c for c in df.columns if "ingestion" in c), None),
    }

    required_entry_fields = {n for n, f in TableDictionaryEntry.model_fields.items() if f.is_required()}
    required_excel_keys = required_entry_fields & set(colmap.keys())
    missing_headers = [k for k in sorted(required_excel_keys) if not colmap.get(k)]
    if missing_headers:
        msg = f"Missing required columns in 'Tables Dictionary': {missing_headers}. Found columns: {list(df.columns)}"
        error_report.add("format_errors", msg, {"tab": "tables dictionary"})
        logger.info("Finished parsing Tables Dictionary (header errors)")
        return TableDictionary(entries=[])

    for i, row in df.iterrows():
        tname = str(row.get(colmap["table_name"], "") or "").strip()
        desc = str(row.get(colmap["description"], "") or "").strip()
        samp = str(row.get(colmap["sample_data_filename"], "") or "").strip()
        ing_col = colmap.get("ingestion_type")
        ing = str(row.get(ing_col, "") or "").strip() if ing_col else None

        row_missing = []
        if not tname:
            row_missing.append("table_name")
        if not desc:
            row_missing.append("description")
        if not samp:
            row_missing.append("sample_data_filename")

        if row_missing:
            row_num = i + 2
            msg = f"Missing required fields at row {row_num}: {row_missing}"
            error_report.add("missing_values", msg, {"row": row_num, "tab": "tables dictionary"})
            continue

        if tname in seen:
            error_report.add("format_errors", f"Duplicate table '{tname}' skipped", {"table": tname, "row": i + 2})
            continue
        seen.add(tname)

        entries.append(
            TableDictionaryEntry(
                table_name=tname,
                description=desc,
                sample_data_filename=samp,
                ingestion_mode=ing if ing else None,
            )
        )

    logger.info("Finished parsing Tables Dictionary")
    return TableDictionary(entries=entries)


def parse_data_dictionary(path: str, header_rules: Optional[HeaderValidationRules] = None) -> DatabaseSchema:
    """Parse 'Data Dictionary' tab -> DatabaseSchema instance."""
    logger.info("Starting to parse Data Dictionary")
    df = _excel_tab_to_df(path, "data dictionary")
    if df.empty:
        logger.info("Finished parsing Data Dictionary (empty)")
        return DatabaseSchema(tables=[])

    raw_headers = list(df.columns)
    if header_rules:
        try:
            validate_headers(raw_headers, "data dictionary", header_rules)
        except Exception:
            logger.info("Finished parsing Data Dictionary (header validation error)")
            return DatabaseSchema(tables=[])

    df.columns = [_norm(c) for c in raw_headers]

    def find_col(pred):
        return next((c for c in df.columns if pred(c)), None)

    colmap = {
        "table_name": find_col(lambda c: "table" in c and "name" in c),
        "column_name": find_col(lambda c: "column" in c and "name" in c),
        "data_type": find_col(lambda c: "data" in c and "type" in c),
        "key_type": find_col(lambda c: "key" in c and "type" in c),
        "references_to": find_col(lambda c: "references to" in c),
        "format": find_col(lambda c: "format" in c),
        "description": find_col(lambda c: "desc" in c),
        "valid_values_name": find_col(lambda c: "valid values" in c and "name" in c),
    }

    required_model_fields = {name for name, f in ColumnDefinition.model_fields.items() if f.is_required()}
    required_excel_keys = {"table_name"} | (required_model_fields & set(colmap.keys()))
    missing_headers = [k for k in sorted(required_excel_keys) if not colmap.get(k)]
    if missing_headers:
        msg = f"Missing required columns in 'Data Dictionary': {missing_headers}. Found columns: {list(df.columns)}"
        error_report.add("format_errors", msg, {"tab": "data dictionary"})
        logger.info("Finished parsing Data Dictionary (header errors)")
        return DatabaseSchema(tables=[])

    tables_by_name: OrderedDict[str, TableDefinition] = OrderedDict()
    current_table: Optional[str] = None

    for i, row in df.iterrows():
        raw_tname = row.get(colmap["table_name"])
        tname = (str(raw_tname).strip() if pd.notna(raw_tname) else "")
        if tname and tname.lower() != "nan":
            current_table = tname

        raw_cname = row.get(colmap["column_name"])
        raw_dtype = row.get(colmap["data_type"])
        cname = (str(raw_cname).strip() if pd.notna(raw_cname) else "")
        dtype = (str(raw_dtype).strip() if pd.notna(raw_dtype) else "")
        desc = str(row.get(colmap["description"], "")).strip()

        row_missing = []
        if not cname:
            row_missing.append("column_name")
        if not dtype:
            row_missing.append("data_type")
        if not desc:
            row_missing.append("description")

        if row_missing:
            row_num = i + 2
            msg = f"Missing required fields at table '{current_table}'"
            error_report.add("missing_values", msg, {"table": current_table, "row": row_num, "fields": row_missing})
            continue

        def _opt(col_key: str) -> Optional[str]:
            c = colmap.get(col_key)
            if not c:
                return None
            v = row.get(c)
            if pd.isna(v):
                return None
            s = str(v).strip()
            return s or None

        key_type = _opt("key_type")
        references_to = _opt("references_to")
        fmt = _opt("format")
        valid_values_name = _opt("valid_values_name")

        if current_table not in tables_by_name:
            tables_by_name[current_table] = TableDefinition(table_name=current_table, columns=[])

        tables_by_name[current_table].columns.append(
            ColumnDefinition(
                column_name=cname,
                data_type=dtype,
                key_type=key_type,
                references_to=references_to,
                format=fmt,
                description=desc,
                valid_values_name=valid_values_name,
            )
        )

    logger.info("Finished parsing Data Dictionary")
    return DatabaseSchema(tables=list(tables_by_name.values()))


def parse_valid_values(path: str, header_rules: Optional[HeaderValidationRules] = None) -> ValidValuesCatalog:
    """Parse 'Valid Values' tab -> ValidValuesCatalog instance."""
    df = _excel_tab_to_df(path, "valid values")
    if df.empty:
        return ValidValuesCatalog(sets=[])

    raw_headers = list(df.columns)
    if header_rules:
        try:
            validate_headers(raw_headers, "valid values", header_rules)
        except Exception:
            return ValidValuesCatalog(sets=[])

    df.columns = [_norm(c) for c in raw_headers]

    def find_col(pred):
        return next((c for c in df.columns if pred(c)), None)

    colmap = {
        "name": find_col(lambda c: "valid" in c and "value" in c and "name" in c),
        "value": find_col(lambda c: ("value" in c) and ("name" not in c)),
        "description": find_col(lambda c: "desc" in c),
    }

    required_set_fields = {n for n, f in ValidValuesSet.model_fields.items() if f.is_required()}
    required_value_fields = {n for n, f in ValidValue.model_fields.items() if f.is_required()}
    required_excel_keys = (required_set_fields | required_value_fields) & set(colmap.keys())
    missing_headers = [k for k in sorted(required_excel_keys) if not colmap.get(k)]
    if missing_headers:
        msg = f"Missing required columns in 'Valid Values': {missing_headers}. Found columns: {list(df.columns)}"
        error_report.add("format_errors", msg, {"tab": "valid values"})
        return ValidValuesCatalog(sets=[])

    def _opt(row_data: dict, key: str) -> Optional[str]:
        col = colmap.get(key)
        if not col:
            return None
        v = row_data.get(col)
        if pd.isna(v):
            return None
        s = str(v).strip()
        return s or None

    sets_by_name: OrderedDict[str, ValidValuesSet] = OrderedDict()
    current_name: Optional[str] = None

    for row_num, row in enumerate(df.to_dict(orient="records"), start=2):
        name = _opt(row, "name")
        if name and name.lower() != "nan":
            current_name = name

        if not current_name:
            has_any_value = bool(_opt(row, "value") or _opt(row, "description"))
            if has_any_value:
                msg = "Missing required fields at valid-values set context (no 'valid_values_name')"
                error_report.add("missing_values", msg, {"row": row_num, "fields": ["valid_values_name"]})
            continue

        value = _opt(row, "value")
        if not value:
            msg = f"Missing required fields at set '{current_name}'"
            error_report.add("missing_values", msg, {"row": row_num, "set": current_name, "fields": ["value"]})
            continue

        desc = _opt(row, "description")

        if current_name not in sets_by_name:
            sets_by_name[current_name] = ValidValuesSet(name=current_name, values=set())

        sets_by_name[current_name].values.add(ValidValue(value=value, description=desc))

    return ValidValuesCatalog(sets=list(sets_by_name.values()))
