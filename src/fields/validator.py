from datetime import date
from .utils import safe_float


def validate_candidate(candidate, constraints, all_lines):
    """
    Validate a candidate against field constraints.
    all_lines: list of line objects (not tokens!)
    """

    value = candidate.get("value")

    if value is None:
        return False

    # ---------- Numeric constraints ----------
    num_value = safe_float(value)

    if num_value is not None:
        if "min" in constraints and num_value < constraints["min"]:
            return False

        if "max" in constraints and num_value > constraints["max"]:
            return False

    # ---------- Date constraints ----------
    if constraints.get("not_future"):
        try:
            if value > date.today().isoformat():
                return False
        except Exception:
            return False

    # ---------- Must be maximum ----------
    if constraints.get("must_be_max"):
        all_numeric_values = []

        for line in all_lines:
            for t in line["tokens"]:
                num = safe_float(t.get("value"))
                if num is not None:
                    all_numeric_values.append(num)

        if not all_numeric_values:
            return False

        if num_value is None or num_value != max(all_numeric_values):
            return False

    return True