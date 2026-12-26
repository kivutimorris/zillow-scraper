# Senior Housing — Rent Filter Evidence

**Evidence ID:** `G9-RENT-SENIOR-HOUSING-1.0`  
**Status:** VALIDATED  
**Category:** Rent  
**Filter:** Senior housing  
**Evidence date:** 2026-12-26

## 1. Purpose

This evidence package records the Zillow URL-state behavior observed for the Senior housing filter on the Rent search page.

It captures three UI selections:

1. Include
2. Don't show
3. Only show

The evidence is based on captured Zillow source URLs. It documents the observed URL state only; it does not infer behavior beyond those captures.

## 2. Evidence Summary

All three scenarios use the route:

`/homes/for_rent/`

The confirmed filter-state key is:

`55plus`

| Scenario | Captured `55plus` state |
|---|---|
| Include | Key omitted |
| Don't show | `{"value": "e"}` |
| Only show | `{"value": "o"}` |

The values `"e"` and `"o"` are strings, not booleans.

## 3. Scenario Inventory

### 3.1 Include

**Directory:** `include/`

Observed behavior:

- The source URL's `filterState` does not contain `55plus`.
- The scoped expected output therefore contains an empty `filter_state` object.
- The key is omitted rather than represented as `false`, `null`, or an empty value.

Expected output:

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {}
}
```

### 3.2 Don't show

**Directory:** `dont-show/`

Observed behavior:

- The source URL contains `55plus`.
- Its captured value is the string `"e"`.

Expected output:

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {
    "55plus": {
      "value": "e"
    }
  }
}
```

### 3.3 Only show

**Directory:** `only-show/`

Observed behavior:

- The source URL contains `55plus`.
- Its captured value is the string `"o"`.

Expected output:

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {
    "55plus": {
      "value": "o"
    }
  }
}
```

## 4. Directory Structure

```text
senior-housing/
├── README.md
├── conftest.py
├── generate_outputs.py
├── test_fixture.py
├── include/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── dont-show/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
└── only-show/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

## 5. Source URL Handling

Each scenario stores its captured Zillow URL in `source_url.txt`.

The generator:

1. Reads the captured source URL.
2. Validates HTTPS and the Zillow hostname.
3. Validates the expected Rent route.
4. Extracts the decoded search state using the shared `url_state_adapter`.
5. Reads the adapter's `filterState` object.
6. Scopes the output to the `55plus` key.
7. Compares the extracted result with the scenario's expected output.

Unrelated URL-state fields are excluded from the scoped evidence output.

In particular, the `fr` flag appears in two source URLs but is not part of this Senior housing evidence.

## 6. Fixture Generation

Run from this directory:

```powershell
python .\generate_outputs.py
```

The generator:

- Uses the shared `filter.functions.url_state_adapter.extract_search_query_state` function.
- Validates the exact expected scenario values.
- Preserves omitted-key semantics.
- Preserves string values without converting them to booleans.
- Writes actual fixture files atomically.
- Does not overwrite existing actual fixtures.
- Rejects existing actual outputs that do not match expected outputs.

## 7. Automated Tests

Run:

```powershell
python -m pytest . -v
```

Compile the Python files:

```powershell
python -m py_compile .\generate_outputs.py .\conftest.py .\test_fixture.py
```

### Validation result

| Check | Result |
|---|---:|
| Python compilation | Passed |
| Pytest collected | 22 |
| Tests passed | 22 |
| Tests failed | 0 |
| Scenarios | 3 |
| Actual fixtures | 3 |

**Test result:** `22 passed in 0.34s`

The tests cover required files, source URL route and host, extraction against expected output, actual-versus-expected equality, scoped key handling, Include omission, and exact string values for the two captured modes.

## 8. Evidence Limitations

This package confirms only the three captured scenarios.

The following behavior has not been established by this evidence:

- Combinations of Senior housing with other Rent filters.
- Interactions between Senior housing and other filter keys.
- The behavior of an independently captured default or reset state.
- Any route transition caused by this filter.
- Additional possible values beyond the two captured strings.
- The semantic meaning of the encoded values beyond their association with the captured UI labels.

The Include scenario records an omitted `55plus` key. It should not be interpreted as proof of every possible default or reset behavior.

## 9. Implementation Boundary

This package is URL-state evidence and automated fixture validation.

It does not independently authorize:

- Changes to the shared URL-state adapter.
- Changes to the Rent application filter implementation.
- Changes to Sale or Sold filters.
- Assumptions about untested combinations or dependencies.

Any application integration should use this evidence together with the project's approved architecture and implementation requirements.

---

**Evidence ID:** `G9-RENT-SENIOR-HOUSING-1.0`  
**Status:** VALIDATED  
**Validation date:** 2026-12-26