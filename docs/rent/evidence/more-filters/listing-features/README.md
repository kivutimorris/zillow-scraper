# Rent Listing Features — URL-State Evidence

**Evidence ID:** `G9-RENT-LISTING-FEATURES-1.0`  
**Status:** VALIDATED  
**Validation date:** 2026-12-26

## 1. Purpose

This directory documents captured Zillow Rent URL-state behavior for two Listing Features:

1. Accept Zillow applications
2. Tour scheduling

The evidence records the URL-state representation for checked, unchecked, and specifically captured combined selections.

This is URL-state evidence, not a general specification of every possible interaction between these options.

## 2. Confirmed URL-state keys

| Listing feature | URL-state key | Captured checked value |
|---|---|---|
| Accept Zillow applications | `app` | `{"value": true}` |
| Tour scheduling | `ita` | `{"value": true}` |

The HTML filter snippet identifies the corresponding controls:

- Accept Zillow applications: `onlyRentalAcceptApplications`
- Tour scheduling: `onlyRentalInstantTourAvailable`

The HTML IDs identify the controls; the URL-state keys above are established by the captured Zillow URLs.

## 3. Captured scenarios

All six scenarios use the route:

`/homes/for_rent/`

| Scenario | `app` | `ita` |
|---|---|---|
| `accept-applications-checked` | Present, true | Omitted |
| `accept-applications-unchecked` | Omitted | Omitted |
| `tour-scheduling-checked` | Omitted | Present, true |
| `tour-scheduling-unchecked` | Omitted | Omitted |
| `both-checked` | Present, true | Present, true |
| `applications-checked-tour-unchecked` | Present, true | Omitted |

Unchecked controls are represented by omission of their corresponding key. They are not represented as `false`.

## 4. Directory structure

```text
listing-features/
├── README.md
├── conftest.py
├── generate_outputs.py
├── test_fixture.py
├── accept-applications-checked/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── accept-applications-unchecked/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── tour-scheduling-checked/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── tour-scheduling-unchecked/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── both-checked/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
└── applications-checked-tour-unchecked/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

## 5. Output schema

Each expected and actual output uses this structure:

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {
    "app": {
      "value": true
    }
  }
}
```

The `filter_state` object contains only the confirmed Listing Features keys relevant to that scenario.

Unrelated Zillow URL-state fields, including shared flags such as `fr`, are excluded from the scoped evidence output.

## 6. Generator

`generate_outputs.py`:

1. Reads each scenario's `source_url.txt`.
2. Validates HTTPS, Zillow hostname, route, and query string.
3. Extracts the decoded URL state using the shared `url_state_adapter`.
4. Scopes the result to `app` and `ita`.
5. Validates the captured state against the scenario definition.
6. Compares the generated result with `expected_output.json`.
7. Writes `fixture/actual_output.json` atomically.
8. Refuses to overwrite existing actual outputs.

Run from this directory:

```powershell
python .\generate_outputs.py
```

## 7. Validation

Python compilation:

```powershell
python -m py_compile .\generate_outputs.py .\conftest.py .\test_fixture.py
```

Test suite:

```powershell
python -m pytest . -v
```

**Validation result:**

- Scenarios: 6
- Source URLs: 6
- Expected outputs: 6
- Actual outputs: 6
- Python compilation: Passed
- Tests collected: 52
- Tests passed: 52
- Tests failed: 0

## 8. Evidence limitations

The available captures establish only the following:

- Individual checked and unchecked states for both options.
- Both options checked simultaneously.
- Accept Zillow applications checked while tour scheduling is unchecked.

The evidence does not establish:

- Every possible combination of the two options.
- Whether either option depends on other Rent filters.
- Whether other filters affect these URL-state keys.
- The behavior of a clean, independently captured default baseline.
- Any route transition caused by these options.

No conclusions should be drawn beyond the captured scenarios.

## 9. Implementation boundary

This evidence documents observed Zillow URL-state behavior.

It does not independently authorize changes to the application, shared URL-state adapter, or other filter implementations.

Any future implementation should use the confirmed keys and preserve the observed omission semantics.

---

**Evidence ID:** `G9-RENT-LISTING-FEATURES-1.0`  
**Status:** VALIDATED  
**Validation date:** 2026-12-26