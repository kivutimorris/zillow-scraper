from pathlib import Path
from urllib.parse import urlsplit

import pytest

from filter.functions.url_state_adapter import extract_search_query_state


# ---------------------------------------------------------------------
# Evidence configuration
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[5]
EVIDENCE_ROOT = Path(__file__).resolve().parent

EXPECTED_ROUTE = "/homes/recently_sold/"

EVIDENCE_ID = "G9-SOLD-MORE-FILTERS-BASEMENT-1.0"


# ---------------------------------------------------------------------
# Independent basement scenario manifest
#
# This manifest contains only basement-specific URL state.
# Other filters, including the shared "built" filter, are deliberately
# excluded from this comparison.
# ---------------------------------------------------------------------

SCENARIOS = {
    "default-unchecked": {},

    "finished": {
        "hbas": {"value": True},
        "basf": {"value": True},
    },

    "unfinished": {
        "hbas": {"value": True},
        "basu": {"value": True},
    },

    "finished-and-unfinished": {
        "hbas": {"value": True},
        "basf": {"value": True},
        "basu": {"value": True},
    },
}


BASEMENT_KEYS = {
    "hbas",
    "basf",
    "basu",
}


# ---------------------------------------------------------------------
# Scenario fixtures
# ---------------------------------------------------------------------

@pytest.fixture(scope="session")
def scenario_names():
    """Return the registered scenario names."""
    return set(SCENARIOS)


@pytest.fixture(scope="session")
def scenario_directories():
    """Discover scenario directories, excluding Python cache."""
    return {
        path.name
        for path in EVIDENCE_ROOT.iterdir()
        if path.is_dir() and path.name != "__pycache__"
    }


@pytest.fixture(scope="session")
def scenario_paths():
    """Return scenario names mapped to their directories."""
    return {
        name: EVIDENCE_ROOT / name
        for name in SCENARIOS
    }


# ---------------------------------------------------------------------
# Source URL fixtures
# ---------------------------------------------------------------------

@pytest.fixture(scope="session")
def source_urls(scenario_paths):
    """Load the source URL for every registered scenario."""
    urls = {}

    for name, scenario_path in scenario_paths.items():
        source_file = scenario_path / "source_url.txt"

        if not source_file.is_file():
            raise FileNotFoundError(
                f"Missing source URL for scenario '{name}': "
                f"{source_file}"
            )

        url = source_file.read_text(encoding="utf-8").strip()

        if not url:
            raise ValueError(
                f"Source URL is empty for scenario '{name}': "
                f"{source_file}"
            )

        urls[name] = url

    return urls


# ---------------------------------------------------------------------
# URL validation fixtures
# ---------------------------------------------------------------------

@pytest.fixture(scope="session")
def extracted_search_states(source_urls):
    """Extract searchQueryState from every scenario source URL."""
    states = {}

    for name, url in source_urls.items():
        parsed_url = urlsplit(url)

        if parsed_url.scheme != "https":
            raise ValueError(
                f"Scenario '{name}' must use HTTPS."
            )

        if parsed_url.netloc.lower() not in {
            "www.zillow.com",
            "zillow.com",
        }:
            raise ValueError(
                f"Scenario '{name}' does not use a Zillow URL."
            )

        if parsed_url.path != EXPECTED_ROUTE:
            raise ValueError(
                f"Unexpected route for '{name}': "
                f"{parsed_url.path}"
            )

        states[name] = extract_search_query_state(url)

    return states


# ---------------------------------------------------------------------
# Basement-specific expected and actual state fixtures
# ---------------------------------------------------------------------

@pytest.fixture(scope="session")
def expected_basement_states():
    """Return the independent basement-state manifest."""
    return SCENARIOS


@pytest.fixture(scope="session")
def actual_basement_states(extracted_search_states):
    """
    Extract only basement-related keys from each source URL.

    Omitted keys remain omitted. Explicit false, null, and empty
    values are not converted or normalized.
    """
    actual = {}

    for name, search_state in extracted_search_states.items():
        filter_state = search_state.get("filterState", {})

        actual[name] = {
            key: filter_state[key]
            for key in BASEMENT_KEYS
            if key in filter_state
        }

    return actual
