import json


class ErrorReport:
    def __init__(self):
        self.report = {
            "missing_values": [],
            "invalid_data_types": [],
            "format_errors": [],
            "constraint_violations": [],
            "sql_execution_errors": [],
        }

    def add(self, category: str, message: str, context: dict = None):
        entry = {"message": message}
        if context:
            entry.update(context)
        self.report[category].append(entry)

    def has_errors(self) -> bool:
        return any(self.report[c] for c in self.report)

    def clear(self):
        """Clear all errors from the report"""
        self.report = {
            "missing_values": [],
            "invalid_data_types": [],
            "format_errors": [],
            "constraint_violations": [],
            "sql_execution_errors": [],
        }

    def as_dict(self) -> dict:
        return self.report

    def __str__(self):
        return json.dumps(self.report, indent=2)
