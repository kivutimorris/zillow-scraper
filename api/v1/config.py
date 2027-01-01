import os


def get_bool_env(name, default=False):
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in ("1", "true", "yes", "on")


class APIConfig:

    # Application information
    APP_NAME = "Property Data Studio API"
    APP_VERSION = "1.0.0"

    # API information
    API_VERSION = "v1"
    API_PREFIX = "/api/v1"

    # Server configuration
    HOST = os.getenv("API_HOST", "127.0.0.1")
    PORT = int(os.getenv("API_PORT", "5000"))
    DEBUG = get_bool_env("API_DEBUG", False)

    # Application modes
    TESTING = False