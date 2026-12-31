"""F02: Zillow minimum bedrooms and bathrooms filters."""

from decimal import Decimal, InvalidOperation
from typing import Any

from filter.functions.state_contract import empty_fragment


def _normalize_bedrooms(value: Any) -> int | None:
    """Validate a minimum bedroom selection."""
    if value is None or value == "":
        return None

    if isinstance(value, bool):
        raise ValueError("Minimum bedrooms must be a positive integer.")

    if isinstance(value, str) and not value.strip():
        return None

    if isinstance(value, str):
        normalized = value.strip()
        if not normalized.isdigit():
            raise ValueError(
                "Minimum bedrooms must be a positive integer."
            )
        value = int(normalized)

    if not isinstance(value, int) or value < 1:
        raise ValueError(
            "Minimum bedrooms must be a positive integer."
        )

    return value


def _normalize_bathrooms(value: Any) -> float | int | None:
    """Validate a minimum bathroom selection, preserving decimal values."""
    if value is None or value == "":
        return None

    if isinstance(value, bool):
        raise ValueError(
            "Minimum bathrooms must be a positive number."
        )

    if isinstance(value, str) and not value.strip():
        return None

    try:
        normalized = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValueError(
            "Minimum bathrooms must be a valid positive number."
        ) from None

    if not normalized.is_finite() or normalized <= 0:
        raise ValueError(
            "Minimum bathrooms must be a valid positive number."
        )

    # Keep whole numbers as integers and preserve fractional selections.
    if normalized == normalized.to_integral_value():
        return int(normalized)

    return float(normalized)


def build_beds_baths_fragment(
    minimum_bedrooms: Any = None,
    minimum_bathrooms: Any = None,
) -> dict[str, Any]:
    """Build an F02 fragment for minimum bedroom and bathroom selections.

    Empty bedroom selection clears only filterState.beds.min.
    Empty bathroom selection clears only filterState.baths.min.
    Existing sibling values are preserved by the shared merger.
    """
    bedrooms = _normalize_bedrooms(minimum_bedrooms)
    bathrooms = _normalize_bathrooms(minimum_bathrooms)

    fragment = empty_fragment()

    if bedrooms is None:
        fragment["clear_filter_state_paths"].append(
            ("beds", "min")
        )
    else:
        fragment["filter_state"]["beds"] = {
            "min": bedrooms
        }

    if bathrooms is None:
        fragment["clear_filter_state_paths"].append(
            ("baths", "min")
        )
    else:
        fragment["filter_state"]["baths"] = {
            "min": bathrooms
        }

    return fragment
