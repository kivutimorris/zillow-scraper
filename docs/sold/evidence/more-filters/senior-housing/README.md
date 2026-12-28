# G9 Sold More Filters — Senior Housing

**Evidence ID:** `G9-SOLD-MORE-FILTERS-SENIOR-HOUSING-1.0`  
**Filter:** Senior Housing / 55+ Communities  
**Category:** Sold  
**Route:** `/homes/recently_sold/`  
**Status:** VALIDATED  
**Validation:** 66 passed in 0.75s

---

## 1. Purpose

This evidence documents how Zillow's **55+ Communities** filter is represented in the Sold search URL.

The investigation establishes the relationship between the three UI options and the `55plus` URL-state key.

The evidence includes:

- The original source URL for each scenario.
- An independent expected-output manifest.
- Actual outputs extracted through the project's URL-state adapter.
- Automated tests comparing expected and actual results.

Only Senior Housing state is included in the filter-specific outputs. Unrelated search state is deliberately excluded.

## 2. Source HTML

**Source file:** `docs/sold/html_snippets/senior-housing.html`

**GitHub source:**  
https://github.com/kivutimorris/zillow-scraper/blob/main/docs/sold/html_snippets/senior-housing.html

The HTML identifies the filter section as:

- Section: `age-restricted`
- Fieldset legend: `55+ Communities`
- Input type: `radio`
- Shared input name: `SeniorCommunity`

The three options are:

| UI option | HTML value |
|---|---|
| Include | `i` |
| Don't show | `e` |
| Only show | `o` |

The radio inputs have dynamically generated IDs. Those IDs are not treated as stable identifiers.

## 3. Scenario inventory

Three scenarios were captured.

| Scenario directory | UI selection | Expected URL state |
|---|---|---|
| `include` | Include | `55plus` omitted |
| `dont-show` | Don't show | `55plus.value = "e"` |
| `only-show` | Only show | `55plus.value = "o"` |

All three source URLs use:

`https://www.zillow.com/homes/recently_sold/`

### 3.1 Include

The Include option is represented by the absence of the `55plus` key.

Expected filter-specific state:

```json
{}
```

The source URL does not contain a `55plus` entry.

### 3.2 Don't show

The Don't show option is represented by:

```json
{
    "55plus": {
        "value": "e"
    }
}
```

The value `"e"` is a JSON string.

### 3.3 Only show

The Only show option is represented by:

```json
{
    "55plus": {
        "value": "o"
    }
}
```

The value `"o"` is a JSON string.

## 4. Important URL-state observations

1. The URL-state key is `55plus`.
2. Include is represented by an omitted key, not an explicit `"i"` value.
3. Don't show is represented by the string `"e"`.
4. Only show is represented by the string `"o"`.
5. The values `"e"` and `"o"` must remain strings, not Booleans.
6. All three scenarios use the Sold route `/homes/recently_sold/`.
7. The source URLs also contain an unrelated `rs` state. It is excluded from the Senior Housing outputs.

The evidence does not infer additional behavior beyond the captured UI and URL observations.

## 5. Independent scenario manifest

`conftest.py` defines the expected states independently of the generated actual outputs.

```python
SCENARIOS = {
    "include": {},
    "dont-show": {
        "55plus": {
            "value": "e",
        },
    },
    "only-show": {
        "55plus": {
            "value": "o",
        },
    },
}

SENIOR_HOUSING_KEYS = {"55plus"}
```

This manifest is the reference used to validate the source URLs and expected outputs.

## 6. Generator scripts

### 6.1 `generate_expected_outputs.py`

Generates each scenario's `expected_output.json` from the independent manifest.

Responsibilities:

- Writes the evidence ID.
- Writes the scenario name.
- Writes the expected route.
- Writes the expected Senior Housing state.
- Uses atomic file replacement.
- Preserves existing expected outputs unless `--overwrite` is supplied.

It does not derive expected values from actual outputs.

### 6.2 `generate_outputs.py`

Reads each original `source_url.txt` and extracts the actual URL state using:

`filter.functions.url_state_adapter.extract_search_query_state`

Responsibilities:

- Validates HTTPS.
- Validates the Zillow host.
- Validates the expected Sold route.
- Requires exactly one `searchQueryState` parameter.
- Extracts only the `55plus` key.
- Preserves omitted keys and original JSON value types.
- Compares extracted state against the independent scenario manifest.
- Writes `fixture/actual_output.json`.
- Uses atomic file replacement.
- Preserves existing populated actual outputs unless `--overwrite` is supplied.

The generator does not modify `source_url.txt` or `expected_output.json`.

## 7. Automated test coverage

`test_fixture.py` validates:

- Scenario directories match the registered manifest.
- Source URLs use HTTPS and a Zillow host.
- Source URLs use the expected Sold route.
- Exactly one `searchQueryState` parameter exists.
- Expected-output files exist and contain valid JSON.
- Actual-output files exist and contain valid JSON.
- Evidence IDs match.
- Scenario names match their directories.
- Expected and actual routes match.
- Expected and actual Senior Housing states match the manifest.
- Only the `55plus` filter key is included.
- Actual outputs match expected outputs.
- Include omits the `55plus` key.
- Don't show retains the string value `"e"`.
- Only show retains the string value `"o"`.
- The manifest contains exactly the three registered scenarios.

## 8. Validation result

**Latest local test result:**

```text
66 passed in 0.75s
```

All three scenarios have matching expected and actual JSON outputs.

| Scenario | Expected output | Actual output | Result |
|---|---|---|---|
| Include | `{}` | `{}` | PASS |
| Don't show | `"e"` | `"e"` | PASS |
| Only show | `"o"` | `"o"` | PASS |

The JSON output files were inspected after the test run. The expected and actual files contain the same evidence ID, scenario, route, and filter-specific state.

## 9. Directory structure

```text
senior-housing/
├── README.md
├── conftest.py
├── generate_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
│
├── include/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── dont-show/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
└── only-show/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

Python-generated cache directories such as `__pycache__` and `.pytest_cache` are not evidence scenarios.

## 10. Reproduction

Run the commands from the Senior Housing evidence directory.

Generate expected outputs:

```powershell
python .\generate_expected_outputs.py
```

Generate actual outputs:

```powershell
python .\generate_outputs.py
```

Run the test suite:

```powershell
python -m pytest . -v
```

To intentionally regenerate existing outputs:

```powershell
python .\generate_expected_outputs.py --overwrite
python .\generate_outputs.py --overwrite
```

## 11. Scope and limitations

This evidence establishes the observed URL-state behavior for the three 55+ Communities options on the Sold search route.

It does not establish:

- Whether Zillow's internal interpretation of the short values changes over time.
- Behavior on Sale or Rent routes.
- Interactions with other filters.
- Property-level eligibility or search-result accuracy.

Those behaviors require separate evidence.

## 12. Final status

**G9-SOLD-MORE-FILTERS-SENIOR-HOUSING-1.0 — VALIDATED LOCALLY**

- Three scenarios documented.
- Original source URLs preserved.
- Expected outputs generated independently.
- Actual outputs extracted through the URL-state adapter.
- String types and omitted-key behavior verified.
- Expected and actual outputs match.
- Latest automated test result: **66 passed in 0.75s**.

GitHub publication and remote verification are separate steps.