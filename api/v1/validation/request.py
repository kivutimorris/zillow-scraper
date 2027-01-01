"""Reusable validation helpers for JSON API requests."""

from flask import request
from werkzeug.exceptions import BadRequest, UnsupportedMediaType


class ValidationError(BadRequest):
    """A client-side validation error with structured details."""

    def __init__(self, details, message="Request validation failed"):
        self.details = list(details)
        super().__init__(description=message)


def _detail(field, issue, message):
    return {
        "field": field,
        "issue": issue,
        "message": message,
    }


def _raise_if_details(details):
    if details:
        raise ValidationError(details)


def _type_name(expected_type):
    types = (
        expected_type
        if isinstance(expected_type, tuple)
        else (expected_type,)
    )
    return " or ".join(
        getattr(item, "__name__", str(item))
        for item in types
    )


def _matches_type(value, expected_type):
    # bool is a subclass of int in Python.
    if isinstance(value, bool):
        if expected_type is int:
            return False

        if isinstance(expected_type, tuple) and int in expected_type:
            return bool in expected_type

    return isinstance(value, expected_type)


def parse_json_request():
    """Parse the request body and require a JSON object."""

    if not request.is_json:
        raise UnsupportedMediaType(
            description="A JSON request body is required"
        )

    try:
        data = request.get_json(silent=False)
    except BadRequest as error:
        raise ValidationError([
            _detail(
                "$",
                "invalid_json",
                "The request body contains invalid JSON",
            )
        ]) from error

    if not isinstance(data, dict):
        raise ValidationError([
            _detail("$", "invalid_type", "Expected a JSON object")
        ])

    return data


def validate_required_fields(data, fields):
    """Check that all required fields are present."""

    details = [
        _detail(field, "required", "This field is required")
        for field in fields
        if field not in data
    ]

    _raise_if_details(details)
    return data


def validate_field_types(data, expected_types):
    """Validate field types without coercing submitted values."""

    details = []

    for field, expected_type in expected_types.items():
        if field not in data:
            continue

        if not _matches_type(data[field], expected_type):
            details.append(_detail(
                field,
                "invalid_type",
                f"Expected {_type_name(expected_type)}",
            ))

    _raise_if_details(details)
    return data


def validate_field_values(data, rules):
    """Validate supported value constraints."""

    details = []

    supported_rules = {
        "choices",
        "minimum",
        "maximum",
        "min_length",
        "max_length",
    }

    checks = (
        ("minimum", lambda v, n: v >= n, "Value is below the minimum"),
        ("maximum", lambda v, n: v <= n, "Value exceeds the maximum"),
        ("min_length", lambda v, n: len(v) >= n,
         "Value is shorter than the minimum length"),
        ("max_length", lambda v, n: len(v) <= n,
         "Value exceeds the maximum length"),
    )

    for field, field_rules in rules.items():
        if not isinstance(field_rules, dict):
            raise TypeError(
                f"Rules for '{field}' must be a dictionary"
            )

        unknown = set(field_rules) - supported_rules
        if unknown:
            raise ValueError(
                f"Unsupported rules for '{field}': "
                f"{', '.join(sorted(unknown))}"
            )

        if field not in data or data[field] is None:
            continue

        value = data[field]

        if "choices" in field_rules:
            if value not in field_rules["choices"]:
                details.append(_detail(
                    field,
                    "invalid_value",
                    "Value is not one of the allowed choices",
                ))
                continue

        for rule, check, message in checks:
            if rule not in field_rules:
                continue

            try:
                valid = check(value, field_rules[rule])
            except (TypeError, ValueError):
                valid = False

            if not valid:
                details.append(_detail(
                    field,
                    "invalid_value",
                    message,
                ))

    _raise_if_details(details)
    return data


def validate_request(data, schema):
    """Validate an object against a declarative schema."""

    if not isinstance(data, dict):
        raise TypeError("data must be a dictionary")

    if not isinstance(schema, dict):
        raise TypeError("schema must be a dictionary")

    fields = schema.get("fields")

    if fields is not None and not isinstance(fields, dict):
        raise TypeError("schema['fields'] must be a dictionary")

    details = []

    # An explicitly supplied fields mapping is the allowlist.
    if fields is not None:
        details.extend(
            _detail(
                field,
                "unknown_field",
                "This field is not allowed",
            )
            for field in data
            if field not in fields
        )

    required = schema.get("required", ())

    details.extend(
        _detail(field, "required", "This field is required")
        for field in required
        if field not in data
    )

    expected_types = {}
    value_rules = {}

    if fields is not None:
        for field, field_schema in fields.items():
            if not isinstance(field_schema, dict):
                raise TypeError(
                    f"Schema for '{field}' must be a dictionary"
                )

            field_schema = dict(field_schema)
            expected_type = field_schema.pop("type", None)

            if expected_type is not None:
                expected_types[field] = expected_type

            if field_schema:
                value_rules[field] = field_schema

    # Collect type errors.
    invalid_type_fields = set()

    try:
        validate_field_types(data, expected_types)
    except ValidationError as error:
        details.extend(error.details)
        invalid_type_fields = {
            item["field"] for item in error.details
        }

    # Do not apply value constraints to fields with incorrect types.
    safe_data = {
        key: value
        for key, value in data.items()
        if key not in invalid_type_fields
    }

    try:
        validate_field_values(safe_data, value_rules)
    except ValidationError as error:
        details.extend(error.details)

    _raise_if_details(details)
    return data
