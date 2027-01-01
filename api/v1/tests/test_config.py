
import pytest

from api.v1.config import APIConfig, get_bool_env


def test_default_host():
    assert APIConfig.HOST == "127.0.0.1"


def test_default_port():
    assert APIConfig.PORT == 5000


def test_default_debug_is_disabled():
    assert APIConfig.DEBUG is False


@pytest.mark.parametrize(
    "value, expected",
    [
        ("1", True),
        ("true", True),
        ("TRUE", True),
        ("yes", True),
        ("on", True),
        ("0", False),
        ("false", False),
        ("no", False),
        ("off", False),
        ("anything", False),
    ],
)
def test_get_bool_env_parses_values(monkeypatch, value, expected):
    monkeypatch.setenv("TEST_DEBUG", value)

    assert get_bool_env("TEST_DEBUG") is expected


def test_get_bool_env_uses_default_when_missing(monkeypatch):
    monkeypatch.delenv("TEST_DEBUG", raising=False)

    assert get_bool_env("TEST_DEBUG", default=True) is True
    assert get_bool_env("TEST_DEBUG", default=False) is False


def test_get_bool_env_strips_whitespace(monkeypatch):
    monkeypatch.setenv("TEST_DEBUG", "  TRUE  ")

    assert get_bool_env("TEST_DEBUG") is True


def test_get_bool_env_returns_false_for_empty_value(monkeypatch):
    monkeypatch.setenv("TEST_DEBUG", "")

    assert get_bool_env("TEST_DEBUG") is False

def test_get_bool_env_strips_whitespace_from_false_value(monkeypatch):
    monkeypatch.setenv("TEST_DEBUG", "  FALSE  ")

    assert get_bool_env("TEST_DEBUG") is False

def test_get_bool_env_empty_value_uses_false_even_with_true_default(monkeypatch):
    monkeypatch.setenv("TEST_DEBUG", "")

    assert get_bool_env("TEST_DEBUG", default=True) is False

def test_get_bool_env_returns_none_default_when_missing(monkeypatch):
    monkeypatch.delenv("TEST_DEBUG", raising=False)

    assert get_bool_env("TEST_DEBUG", default=None) is None

def test_get_bool_env_missing_variable_returns_false_by_default(monkeypatch):
    monkeypatch.delenv("UNDEFINED_DEBUG", raising=False)

    assert get_bool_env("UNDEFINED_DEBUG") is False

def test_get_bool_env_strips_whitespace_from_yes_value(monkeypatch):
    monkeypatch.setenv("TEST_DEBUG", "  yes  ")

    assert get_bool_env("TEST_DEBUG") is True

def test_get_bool_env_strips_whitespace_from_on_value(monkeypatch):
    monkeypatch.setenv("TEST_DEBUG", "  on  ")

    assert get_bool_env("TEST_DEBUG") is True

def test_get_bool_env_strips_whitespace_from_one_value(monkeypatch):
    monkeypatch.setenv("TEST_DEBUG", "  1  ")

    assert get_bool_env("TEST_DEBUG") is True

def test_get_bool_env_strips_whitespace_from_zero_value(monkeypatch):
    monkeypatch.setenv("TEST_DEBUG", "  0  ")

    assert get_bool_env("TEST_DEBUG") is False

def test_get_bool_env_parses_mixed_case_true(monkeypatch):
    monkeypatch.setenv("TEST_DEBUG", "TrUe")

    assert get_bool_env("TEST_DEBUG") is True

def test_get_bool_env_parses_mixed_case_yes(monkeypatch):
    monkeypatch.setenv("TEST_DEBUG", "YeS")

    assert get_bool_env("TEST_DEBUG") is True

def test_get_bool_env_parses_mixed_case_on(monkeypatch):
    monkeypatch.setenv("TEST_DEBUG", "On")

    assert get_bool_env("TEST_DEBUG") is True