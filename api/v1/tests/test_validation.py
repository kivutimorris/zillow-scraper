import pytest
from werkzeug.exceptions import UnsupportedMediaType

from api.v1.validation import (
    ValidationError,
    parse_json_request,
    validate_required_fields,
    validate_field_types,
    validate_field_values,
    validate_request,
)


def test_parse_valid_json_object(app):
    with app.test_request_context(
        "/",
        method="POST",
        json={"property_id": "12345"},
    ):
        data = parse_json_request()

    assert data == {"property_id": "12345"}


def test_parse_malformed_json(app):
    with app.test_request_context(
        "/",
        method="POST",
        data='{"property_id":',
        content_type="application/json",
    ):
        with pytest.raises(ValidationError) as exc:
            parse_json_request()

    assert exc.value.details == [
        {
            "field": "$",
            "issue": "invalid_json",
            "message": "The request body contains invalid JSON",
        }
    ]


def test_reject_unsupported_content_type(app):
    with app.test_request_context(
        "/",
        method="POST",
        data="property_id=12345",
        content_type="text/plain",
    ):
        with pytest.raises(UnsupportedMediaType):
            parse_json_request()


def test_reject_json_array(app):
    with app.test_request_context(
        "/",
        method="POST",
        json=["12345", "67890"],
    ):
        with pytest.raises(ValidationError) as exc:
            parse_json_request()

    assert exc.value.details[0]["issue"] == "invalid_type"
    assert exc.value.details[0]["message"] == "Expected a JSON object"

def test_required_fields_present():
    data = {"property_id": "12345"}

    result = validate_required_fields(
        data,
        ("property_id",),
    )

    assert result == data


def test_required_fields_missing():
    data = {}

    with pytest.raises(ValidationError) as exc:
        validate_required_fields(data, ("property_id",))

    assert exc.value.details == [
        {
            "field": "property_id",
            "issue": "required",
            "message": "This field is required",
        }
    ]


def test_valid_field_types():
    data = {
        "property_id": "12345",
        "limit": 25,
    }

    result = validate_field_types(
        data,
        {
            "property_id": str,
            "limit": int,
        },
    )

    assert result == data


def test_invalid_field_type():
    data = {"limit": "25"}

    with pytest.raises(ValidationError) as exc:
        validate_field_types(data, {"limit": int})

    assert exc.value.details[0]["issue"] == "invalid_type"


def test_boolean_rejected_as_integer():
    data = {"limit": True}

    with pytest.raises(ValidationError) as exc:
        validate_field_types(data, {"limit": int})

    assert exc.value.details[0]["issue"] == "invalid_type"


def test_valid_field_values():
    data = {
        "limit": 25,
        "status": "active",
    }

    result = validate_field_values(
        data,
        {
            "limit": {
                "minimum": 1,
                "maximum": 100,
            },
            "status": {
                "choices": ("active", "sold", "pending"),
            },
        },
    )

    assert result == data


def test_invalid_field_value():
    data = {"status": "unknown"}

    with pytest.raises(ValidationError) as exc:
        validate_field_values(
            data,
            {
                "status": {
                    "choices": ("active", "sold", "pending"),
                },
            },
        )

    assert exc.value.details[0]["issue"] == "invalid_value"

def test_value_below_minimum():
    data = {"limit": 0}

    with pytest.raises(ValidationError) as exc:
        validate_field_values(
            data,
            {"limit": {"minimum": 1}},
        )

    assert exc.value.details[0]["issue"] == "invalid_value"

def test_valid_request_schema():
    data = {
        "property_id": "12345",
        "limit": 25,
        "status": "active",
    }

    schema = {
        "required": ("property_id",),
        "fields": {
            "property_id": {
                "type": str,
                "min_length": 1,
            },
            "limit": {
                "type": int,
                "minimum": 1,
                "maximum": 100,
            },
            "status": {
                "type": str,
                "choices": ("active", "sold", "pending"),
            },
        },
    }

    assert validate_request(data, schema) == data


def test_schema_rejects_missing_required_field():
    data = {}

    schema = {
        "required": ("property_id",),
        "fields": {
            "property_id": {"type": str},
        },
    }

    with pytest.raises(ValidationError) as exc:
        validate_request(data, schema)

    assert any(
        detail["field"] == "property_id"
        and detail["issue"] == "required"
        for detail in exc.value.details
    )


def test_schema_rejects_unknown_fields():
    data = {
        "property_id": "12345",
        "proprty_id": "wrong",
    }

    schema = {
        "required": ("property_id",),
        "fields": {
            "property_id": {"type": str},
        },
    }

    with pytest.raises(ValidationError) as exc:
        validate_request(data, schema)

    assert exc.value.details == [
        {
            "field": "proprty_id",
            "issue": "unknown_field",
            "message": "This field is not allowed",
        }
    ]


def test_schema_allows_extra_fields_without_explicit_allowlist():
    data = {
        "property_id": "12345",
        "extra": "allowed",
    }

    schema = {
        "required": ("property_id",),
    }

    assert validate_request(data, schema) == data


def test_schema_rejects_incorrect_field_type():
    data = {
        "property_id": "12345",
        "limit": "25",
    }

    schema = {
        "fields": {
            "property_id": {"type": str},
            "limit": {"type": int, "minimum": 1},
        },
    }

    with pytest.raises(ValidationError) as exc:
        validate_request(data, schema)

    assert any(
        detail["field"] == "limit"
        and detail["issue"] == "invalid_type"
        for detail in exc.value.details
    )


def test_schema_rejects_invalid_field_value():
    data = {
        "status": "unknown",
    }

    schema = {
        "fields": {
            "status": {
                "type": str,
                "choices": ("active", "sold", "pending"),
            },
        },
    }

    with pytest.raises(ValidationError) as exc:
        validate_request(data, schema)

    assert any(
        detail["field"] == "status"
        and detail["issue"] == "invalid_value"
        for detail in exc.value.details
    )


def test_schema_aggregates_multiple_errors():
    data = {
        "limit": "invalid",
        "status": "unknown",
        "extra": "unexpected",
    }

    schema = {
        "required": ("property_id",),
        "fields": {
            "property_id": {"type": str},
            "limit": {"type": int, "minimum": 1},
            "status": {
                "type": str,
                "choices": ("active", "sold"),
            },
        },
    }

    with pytest.raises(ValidationError) as exc:
        validate_request(data, schema)

    issues = {
        (detail["field"], detail["issue"])
        for detail in exc.value.details
    }

    assert ("property_id", "required") in issues
    assert ("limit", "invalid_type") in issues
    assert ("status", "invalid_value") in issues
    assert ("extra", "unknown_field") in issues


def test_schema_rejects_boolean_for_integer_field():
    data = {"limit": True}

    schema = {
        "fields": {
            "limit": {
                "type": int,
                "minimum": 1,
            },
        },
    }

    with pytest.raises(ValidationError) as exc:
        validate_request(data, schema)

    assert any(
        detail["field"] == "limit"
        and detail["issue"] == "invalid_type"
        for detail in exc.value.details
    )

def test_schema_does_not_echo_submitted_values_in_errors():
    data = {
        "limit": "SECRET_VALUE",
    }

    schema = {
        "fields": {
            "limit": {"type": int},
        },
    }

    with pytest.raises(ValidationError) as exc:
        validate_request(data, schema)

    assert "SECRET_VALUE" not in str(exc.value.details)


def test_required_field_with_null_value_fails_type_validation():
    data = {
        "property_id": None,
    }

    schema = {
        "required": ("property_id",),
        "fields": {
            "property_id": {"type": str},
        },
    }

    with pytest.raises(ValidationError) as exc:
        validate_request(data, schema)

    assert any(
        detail["field"] == "property_id"
        and detail["issue"] == "invalid_type"
        for detail in exc.value.details
    )