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