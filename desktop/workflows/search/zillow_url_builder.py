import json
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

PROPERTY_TYPE_KEYS = {
    "Houses": {"sf"},
    "Townhomes": {"tow"},
    "Multi-family": {"mf"},
    "Condos/Co-ops": {"con", "apco"},
    "Lots/Land": {"land"},
    "Apartments": {"apa"},
    "Manufactured": {"manu"},
}

ALL_PROPERTY_TYPE_KEYS = {"sf", "tow", "mf", "con", "land", "apa", "manu", "apco"}

# Approved Revision 1.2 filter constants.
ALLOWED_MAX_HOA = (0, 50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1500, 2000)
ALLOWED_PARKING_SPOTS = (1, 2, 3, 4)
ALLOWED_SQFT_VALUES = (500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000, 3500, 4000, 5000, 7500)
ALLOWED_LOT_MIN_VALUES = (7500,)
ALLOWED_LOT_MAX_VALUES = (10890,)
MIN_DOWN_PAYMENT = 0
MAX_DOWN_PAYMENT = 10_000_000
ALLOWED_CREDIT_SCORES = (
    "CS720_AND_ABOVE", "CS660_719", "CS620_659", "CS580_619", "CS579_AND_BELOW"
)
ALLOWED_TRAVEL_MODES = ("walking",)
ALLOWED_TIME_OF_DAY = ("rushHour",)
ALLOWED_DAYS_ON_ZILLOW = ("7",)
MANAGED_FILTER_KEYS = {
    "hoa", "nohoa", "parks", "sqft", "lot", "built",
    "mcdp", "mccs", "comMode", "comTime", "doz",
}


def _validate_price(minimum, maximum):
    for name, value in (("Minimum price", minimum), ("Maximum price", maximum)):
        if value is not None:
            # Preserve the pre-existing exception contract for price validation.
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{name} must be a non-negative integer.")
            if value < 0:
                raise ValueError(f"{name} cannot be negative.")
    if minimum is not None and maximum is not None and maximum < minimum:
        raise ValueError("Maximum price cannot be lower than minimum price.")


def _decode_search_state(query):
    parameters = parse_qsl(query, keep_blank_values=True)
    state_values = [value for key, value in parameters if key == "searchQueryState"]
    if len(state_values) != 1:
        raise ValueError("URL must contain exactly one searchQueryState parameter.")
    try:
        state = json.loads(state_values[0])
    except (json.JSONDecodeError, TypeError) as error:
        raise ValueError("The searchQueryState parameter is not valid JSON.") from error
    if not isinstance(state, dict):
        raise ValueError("The Zillow search state must be a JSON object.")
    return parameters, state


def _validate_zillow_url(url):
    if not isinstance(url, str) or not url.strip():
        raise ValueError("A valid Zillow URL is required.")
    parts = urlsplit(url.strip())
    hostname = parts.hostname
    if (parts.scheme not in ("http", "https") or not hostname
            or not (hostname == "zillow.com" or hostname.endswith(".zillow.com"))):
        raise ValueError("URL must belong to Zillow.")
    return parts


def _encode_updated_url(parts, parameters, state):
    encoded_state = json.dumps(state, separators=(",", ":"), ensure_ascii=False)
    updated_parameters = [(key, value) for key, value in parameters if key != "searchQueryState"]
    updated_parameters.append(("searchQueryState", encoded_state))
    return urlunsplit((parts.scheme, parts.netloc, parts.path,
                       urlencode(updated_parameters), parts.fragment))


def build_price_url(current_url, minimum=None, maximum=None):
    """Return a Zillow URL with an updated price filter."""
    _validate_price(minimum, maximum)
    parts = _validate_zillow_url(current_url)
    parameters, state = _decode_search_state(parts.query)
    filter_state = state.setdefault("filterState", {})
    if not isinstance(filter_state, dict):
        raise ValueError("filterState must be a JSON object.")
    if minimum is None and maximum is None:
        filter_state.pop("price", None)
    else:
        price = {}
        if minimum is not None:
            price["min"] = minimum
        if maximum is not None:
            price["max"] = maximum
        filter_state["price"] = price
    return _encode_updated_url(parts, parameters, state)


def build_initial_price_url(base_url, minimum=None, maximum=None):
    """Build an initial Zillow for-sale search URL."""
    _validate_price(minimum, maximum)
    parts = _validate_zillow_url(base_url)
    parameters = parse_qsl(parts.query, keep_blank_values=True)
    state_values = [value for key, value in parameters if key == "searchQueryState"]
    if state_values:
        return build_price_url(base_url, minimum=minimum, maximum=maximum)
    state = {
        "pagination": {},
        "isMapVisible": False,
        "filterState": {"sort": {"value": "globalrelevanceex"}},
        "isListVisible": True,
        "usersSearchTerm": "",
    }
    price = {}
    if minimum is not None:
        price["min"] = minimum
    if maximum is not None:
        price["max"] = maximum
    if price:
        state["filterState"]["price"] = price
    parameters = [(key, value) for key, value in parameters if key != "searchQueryState"]
    parameters.append(("searchQueryState", json.dumps(state, separators=(",", ":"), ensure_ascii=False)))
    path = parts.path.rstrip("/")
    if path == "/homes":
        path = "/homes/for_sale/"
    return urlunsplit((parts.scheme, parts.netloc, path, urlencode(parameters), parts.fragment))


def build_property_type_url(current_url, property_type):
    """Return a Zillow URL with an updated property-type filter."""
    if not isinstance(property_type, str):
        raise ValueError("Property type must be a string.")
    property_type = property_type.strip()
    if property_type != "Any" and property_type not in PROPERTY_TYPE_KEYS:
        raise ValueError("Unsupported property type.")
    parts = _validate_zillow_url(current_url)
    parameters, state = _decode_search_state(parts.query)
    filter_state = state.setdefault("filterState", {})
    if not isinstance(filter_state, dict):
        raise ValueError("filterState must be a JSON object.")
    for key in ALL_PROPERTY_TYPE_KEYS:
        filter_state.pop(key, None)
    if property_type != "Any":
        selected_keys = PROPERTY_TYPE_KEYS[property_type]
        for key in ALL_PROPERTY_TYPE_KEYS - selected_keys:
            filter_state[key] = {"value": False}
    return _encode_updated_url(parts, parameters, state)


def _require_int(name, value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer or None.")


def _validate_choice(name, value, allowed):
    if value is None:
        return
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string or None.")
    if value not in allowed:
        raise ValueError(f"Unsupported {name}.")


def _range_value(name, value, allowed=None, html_unset=False):
    if html_unset and value == -1 and not isinstance(value, bool):
        return None
    if value is None:
        return None
    _require_int(name, value)
    if allowed is not None and value not in allowed:
        raise ValueError(f"Unsupported {name}.")
    return value


def _build_filter_values(filters):
    if not isinstance(filters, dict):
        raise TypeError("filters must be a dictionary.")
    allowed_fields = {
        "max_hoa", "include_incomplete_hoa", "parking_spots", "square_feet",
        "lot_size", "year_built", "down_payment", "credit_score",
        "travel_mode", "time_of_day", "days_on_zillow",
    }
    unknown = set(filters) - allowed_fields
    if unknown:
        raise ValueError(f"Unknown filter field(s): {', '.join(sorted(map(str, unknown)))}")

    result = {}
    hoa = filters.get("max_hoa")
    if hoa is not None:
        _require_int("max_hoa", hoa)
        if hoa not in ALLOWED_MAX_HOA:
            raise ValueError("Unsupported max_hoa.")
        result["hoa"] = {"max": hoa}
        include = filters.get("include_incomplete_hoa", True)
        if not isinstance(include, bool):
            raise TypeError("include_incomplete_hoa must be a boolean.")
        if not include:
            result["nohoa"] = {"value": False}
    else:
        include = filters.get("include_incomplete_hoa", True)
        if not isinstance(include, bool):
            raise TypeError("include_incomplete_hoa must be a boolean.")

    parking = filters.get("parking_spots")
    if parking is not None:
        _require_int("parking_spots", parking)
        if parking not in ALLOWED_PARKING_SPOTS:
            raise ValueError("Unsupported parking_spots.")
        result["parks"] = {"min": parking}

    for field, key, allowed in (
        ("square_feet", "sqft", ALLOWED_SQFT_VALUES),
        ("lot_size", "lot", None),
    ):
        bounds = filters.get(field)
        if bounds is not None:
            if not isinstance(bounds, dict):
                raise TypeError(f"{field} must be a dictionary or None.")
            extra = set(bounds) - {"min", "max"}
            if extra:
                raise ValueError(f"Unknown {field} bound(s).")
            minimum = _range_value(f"{field} minimum", bounds.get("min"),
                                   ALLOWED_LOT_MIN_VALUES if field == "lot_size" else allowed,
                                   html_unset=True)
            maximum = _range_value(f"{field} maximum", bounds.get("max"),
                                   ALLOWED_LOT_MAX_VALUES if field == "lot_size" else allowed,
                                   html_unset=True)
            if minimum is not None and maximum is not None and minimum > maximum:
                raise ValueError(f"{field} minimum cannot exceed maximum.")
            value = {}
            if minimum is not None:
                value["min"] = minimum
            if maximum is not None:
                value["max"] = maximum
            if value:
                result[key] = value

    year = filters.get("year_built")
    if year is not None:
        if not isinstance(year, dict):
            raise TypeError("year_built must be a dictionary or None.")
        if set(year) - {"min", "max"}:
            raise ValueError("Unknown year_built bound.")
        minimum = year.get("min")
        maximum = year.get("max")
        for name, value in (("year_built minimum", minimum), ("year_built maximum", maximum)):
            if value is not None:
                _require_int(name, value)
                if not 1000 <= value <= 9999:
                    raise ValueError(f"{name} must be between 1000 and 9999.")
        if minimum is not None and maximum is not None and minimum > maximum:
            raise ValueError("year_built minimum cannot exceed maximum.")
        value = {}
        if minimum is not None:
            value["min"] = minimum
        if maximum is not None:
            value["max"] = maximum
        if value:
            result["built"] = value

    down_payment = filters.get("down_payment")
    if down_payment is not None:
        _require_int("down_payment", down_payment)
        if not MIN_DOWN_PAYMENT <= down_payment <= MAX_DOWN_PAYMENT:
            raise ValueError("down_payment is outside the approved range.")
        if down_payment > 0:
            result["mcdp"] = {"value": down_payment}

    _validate_choice("credit_score", filters.get("credit_score"), ALLOWED_CREDIT_SCORES)
    if filters.get("credit_score") is not None:
        result["mccs"] = {"value": filters["credit_score"]}
    _validate_choice("travel_mode", filters.get("travel_mode"), ALLOWED_TRAVEL_MODES)
    if filters.get("travel_mode") is not None:
        result["comMode"] = {"value": filters["travel_mode"]}
    _validate_choice("time_of_day", filters.get("time_of_day"), ALLOWED_TIME_OF_DAY)
    if filters.get("time_of_day") is not None:
        result["comTime"] = {"value": filters["time_of_day"]}
    _validate_choice("days_on_zillow", filters.get("days_on_zillow"), ALLOWED_DAYS_ON_ZILLOW)
    if filters.get("days_on_zillow") is not None:
        result["doz"] = {"value": filters["days_on_zillow"]}
    return result


def build_filters_url(url: str, filters: dict) -> str:
    """Apply approved Zillow search filters while preserving unrelated search state."""
    parts = _validate_zillow_url(url)
    parameters, state = _decode_search_state(parts.query)
    filter_state = state.setdefault("filterState", {})
    if not isinstance(filter_state, dict):
        raise ValueError("filterState must be a JSON object.")

    values = _build_filter_values(filters)
    for key in MANAGED_FILTER_KEYS:
        filter_state.pop(key, None)
    filter_state.update(values)

    if "down_payment" in filters and filters["down_payment"] not in (None, 0):
        state["listPriceActive"] = False
    elif "down_payment" in filters:
        state["listPriceActive"] = True

    return _encode_updated_url(parts, parameters, state)
