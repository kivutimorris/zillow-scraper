# G9 Rent — Other Property Features

**Evidence ID:** G9-RENT-OTHER-PROPERTY-FEATURES-1.0  
**Status:** VALIDATED  
**Category:** Rent → More Filters → Other Property Features

## 1. Scope

This evidence documents the observed Zillow URL-state behavior for five individual Other Property Features filters.

The work captures source URLs, independently defined expected outputs, adapter-generated actual outputs, and automated fixture validation.

This category is evidence-only. It does not authorize application or shared-adapter implementation changes.

## 2. Captured Scenarios

| Scenario | URL-state key | Observed value |
|---|---|---|
| Apartment Community | `fmfb` | `{"value": true}` |
| Controlled Access | `ca` | `{"value": true}` |
| Disabled Access | `disac` | `{"value": true}` |
| For Rent By Owner | `frbo` | `{"value": true}` |
| Income Restricted | `inc` | `{"value": true}` |

Five individual filter scenarios were captured and validated.

## 3. Observed URL-State Behavior

All five captured URLs use the route:

`/homes/for_rent/`

Each source URL contains the shared `fr` flag and its corresponding category-specific filter flag.

The scoped expected and actual outputs retain only the category-specific key. The shared `fr` flag is excluded from this category's filter output.

The observed category-specific flags are:

- `fmfb` — Apartment Community
- `ca` — Controlled Access
- `disac` — Disabled Access
- `frbo` — For Rent By Owner
- `inc` — Income Restricted

All five category-specific flags have the captured value:

```json
{"value": true}
```

## 4. Evidence Structure

Each scenario directory contains:

- `source_url.txt` — captured Zillow URL.
- `expected_output.json` — independently defined expected route and filter state.
- `fixture/actual_output.json` — output generated through the shared URL-state adapter.

Category-level support files:

- `generate_outputs.py`
- `conftest.py`
- `test_fixture.py`
- `README.md`

Scenario directories:

```text
other-property-features/
├── apartment-community/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── controlled-access/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── disabled-access/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── for-rent-by-owner/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── income-restricted/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── generate_outputs.py
├── conftest.py
├── test_fixture.py
└── README.md
```

## 5. Generating Actual Outputs

Run the generator from this category directory:

```powershell
python .\generate_outputs.py
```

The generator uses:

`filter.functions.url_state_adapter.extract_search_query_state`

It validates the Zillow host and expected route, scopes the extracted state to the five category-specific keys, and writes the resulting actual outputs.

Existing actual outputs are preserved rather than overwritten.

The generator is scoped to this category and does not scan or modify sibling filter categories.

## 6. Running Validation Tests

Run the category tests from this directory:

```powershell
python -m pytest . -v
```

Compile the test module with:

```powershell
python -m py_compile .\test_fixture.py
```

The tests validate:

1. Source URL file existence.
2. Expected output file existence.
3. Actual output file existence.
4. Source URL route.
5. Presence of the expected category-specific flag in the decoded source URL state.
6. Expected output route.
7. Actual output route.
8. Exact expected filter-key scope.
9. Exact actual filter-key scope.
10. Boolean type and `true` value of expected and actual flags.
11. Structural equality between actual and expected outputs.

## 7. Validation Results

| Validation item | Result |
|---|---:|
| Source URL captures | 5 |
| Expected outputs | 5 |
| Actual outputs | 5 |
| Scenarios validated | 5 |
| Tests collected | 60 |
| Tests passed | 60 |
| Tests failed | 0 |

**Final test result:**

```text
60 passed in 0.30s
```

The test module also passed Python compilation.

All five actual outputs match their corresponding expected outputs.

## 8. Evidence Limitations

The current evidence covers individual filter selections only.

The following behavior has not been established:

- Combinations between these five filters.
- No-selection baseline behavior.
- Dependencies or incompatibilities between filters.
- Interactions with other Rent filter categories.
- Route transitions outside the five captured scenarios.

No behavior should be inferred beyond the captured URLs.

## 9. Implementation Boundary

This evidence establishes observed URL-state behavior for the five individual filters.

It does not authorize changes to:

- The shared URL-state adapter.
- Rent filter application logic.
- Sale or Sold filter behavior.
- Application UI.
- Scraping workflows.

Any implementation should be handled as a separately scoped task, using this validated evidence as its reference.

## 10. Final Status

**G9-RENT-OTHER-PROPERTY-FEATURES-1.0 — VALIDATED**

All five individual scenarios have source captures, independently defined expected outputs, generated actual outputs, and passing automated tests.

**Validation summary:**

- 5 individual scenarios.
- 5 source URL captures.
- 5 expected outputs.
- 5 actual outputs.
- 60 tests passed.
- 0 test failures.

No outstanding test failures remain.

This category's evidence scope is complete. No implementation changes are authorized by this validation.