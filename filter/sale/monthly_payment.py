"""F01: Zillow monthly payment filter."""

from typing import Any

from filter.functions.state_contract import empty_fragment


def _normalize_payment(value: Any, field_name: str) -> int | None:
    """Validate and normalize a monthly payment bound."""
    if value is None or value == "":
        return None

    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a positive integer.")

    if isinstance(value, str):
        normalized = value.strip()
        if not normalized:
            return None
        if not normalized.isdigit():
            raise ValueError(
                f"{field_name} must be a positive integer."
            )
        value = int(normalized)

    if not isinstance(value, int):
        raise ValueError(f"{field_name} must be a positive integer.")

    if value <= 0:
        raise ValueError(f"{field_name} must be greater than zero.")

    return value


def build_monthly_payment_fragment(
    minimum: Any = None,
    maximum: Any = None,
) -> dict[str, Any]:
    """Build an F01 monthly payment state fragment.

    Both bounds absent:
        Explicitly clear filterState.mcp.

    One or both bounds present:
        Set only the supplied mcp.min and/or mcp.max values.
    """
    minimum_value = _normalize_payment(minimum, "minimum")
    maximum_value = _normalize_payment(maximum, "maximum")

    if (
        minimum_value is not None
        and maximum_value is not None
        and minimum_value > maximum_value
    ):
        raise ValueError(
            "Minimum monthly payment cannot exceed maximum."
        )

    fragment = empty_fragment()

    if minimum_value is None and maximum_value is None:
        fragment["clear_filter_state_keys"].append("mcp")
        return fragment

    payment_state: dict[str, int] = {}

    if minimum_value is not None:
        payment_state["min"] = minimum_value

    if maximum_value is not None:
        payment_state["max"] = maximum_value

    fragment["filter_state"]["mcp"] = payment_state

    return fragment
