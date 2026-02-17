import logging
from dataclasses import dataclass
from typing import Optional, Set, Pattern, Iterable, List, Any

from thetaray.feature_feasibility.error_logger.error_context import error_report

logger = logging.getLogger("excel_parser")


@dataclass
class HeaderValidationRules:
    allowed: Optional[Set[str]] = None
    naming_regex: Optional[Pattern[str]] = None


def _norm(s: Any) -> str:
    return str(s).strip().lower().replace("\n", " ")


def _normalize_headers(headers: Iterable[str]) -> List[str]:
    return [_norm(h) for h in headers]


def validate_headers(headers: List[str], tab_name: str, rules: HeaderValidationRules) -> None:
    norm = _normalize_headers(headers)
    seen = set()
    duplicates = {h for h in norm if (h in seen) or (seen.add(h) or False)}
    if duplicates:
        msg = f"Duplicate column headers in '{tab_name}': {sorted(duplicates)}"
        logger.error(msg)
        error_report.add("format_errors", msg, {"tab": tab_name})
        raise ValueError(msg)

    if rules.naming_regex:
        bad = [orig for orig in headers if not rules.naming_regex.match(str(orig))]
        if bad:
            msg = (
                f"Headers violating naming convention in '{tab_name}': {bad} "
                f"(pattern: {rules.naming_regex.pattern})"
            )
            logger.error(msg)
            error_report.add("format_errors", msg, {"tab": tab_name, "headers": bad})
            raise ValueError(msg)

    if rules.allowed is not None:
        allowed_norm = {_norm(h) for h in rules.allowed}
        unexpected = [h for h in norm if h not in allowed_norm]
        if unexpected:
            msg = (
                f"Unexpected columns in '{tab_name}': {unexpected}. "
                f"Allowed: {sorted(allowed_norm)}"
            )
            logger.error(msg)
            error_report.add("format_errors", msg, {"tab": tab_name, "unexpected": unexpected})
            raise ValueError(msg)
