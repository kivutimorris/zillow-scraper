# F01 — Rent Price Range Evidence

## 1. Overview

F01 verifies URL-state handling for the Zillow Rent Price filter (`filterState.mp`).

The evidence covers five scenarios representing the absence, application, combination, and clearing of minimum and maximum rent-price boundaries.

This checkpoint uses **offline URL parsing**. It does not claim that the filter was verified through a live Zillow browser session.

## 2. Scope

The test covers:

- No minimum or maximum price.
- Minimum price only.
- Maximum price only.
- Both minimum and maximum prices.
- Clearing the price filter.

The outer state `listPriceActive` is also checked and is expected to remain `true` in all five scenarios.

## 3. Scenario specifications

| Scenario | Expected price state | Actual parsed price state | Comparison |
|---|---|---|---|
| no-min-max | `mp` absent | `mp` absent | PASS |
| min-only | `min: 1000` | `min: 3500` | Intentional mismatch |
| max-only | `max: 2000` | `max: 4500` | Intentional mismatch |
| min-and-max | `min: 1500`, `max: 2500` | `min: 1500`, `max: 2500` | PASS |
| clear | `mp` absent | `mp` absent | PASS |

### Important: intentional mismatches

The `min-only` and `max-only` source URLs deliberately contain values different from their expected specifications.

- Minimum-only: expected 1000, actual 3500.
- Maximum-only: expected 2000, actual 4500.

These are intentional negative-test cases. The comparison must detect the mismatch.

The evidence files therefore record `passed: false` for these two scenarios. The pytest tests pass because they successfully detect the expected mismatches.

The actual values must not be replaced with the expected values.

## 4. Directory structure

```text
F01-price-range/
├── README.md
├── conftest.py
├── test_fixture.py
│
├── no-min-max/
│   ├── input.json
│   ├── expected_output.json
│   ├── source_url.txt
│   └── fixture/
│       └── actual_output.json
│
├── min-only/
│   ├── input.json
│   ├── expected_output.json
│   ├── source_url.txt
│   └── fixture/
│       ├── actual_output.json
│       └── actual_output.json.original.bak
│
├── max-only/
│   ├── input.json
│   ├── expected_output.json
│   ├── source_url.txt
│   └── fixture/
│       └── actual_output.json
│
├── min-and-max/
│   ├── input.json
│   ├── expected_output.json
│   ├── source_url.txt
│   └── fixture/
│       ├── actual_output.json
│       └── actual_output.json.original.bak
│
└── clear/
    ├── input.json
    ├── expected_output.json
    ├── source_url.txt
    └── fixture/
        └── actual_output.json
```

## 5. Evidence methodology

Each scenario uses three input/specification files:

- `input.json` — scenario configuration and expected state.
- `expected_output.json` — expected output specification.
- `source_url.txt` — saved Zillow URL used for offline parsing.

The evidence-generation process:

1. Loads each scenario.
2. Reads its saved source URL.
3. Parses the URL using the repository's existing URL-state adapter.
4. Extracts the actual `filterState.mp` and outer state.
5. Compares actual values against the scenario expectations.
6. Writes the result to `fixture/actual_output.json`.

All five generated evidence files use:

```json
{
  "source_type": "offline_url_parse"
}
```

The evidence separates:

- `expected` — the scenario specification.
- `actual` — the state extracted from the saved URL.
- `comparison` — the comparison results.
- `passed` — whether the actual state matches the expected state.

Existing evidence files were preserved before replacement:

- `min-only/fixture/actual_output.json.original.bak`
- `min-and-max/fixture/actual_output.json.original.bak`

These backups retain the original contents for provenance and historical inspection.

## 6. Test execution

Run from the repository root:

```powershell
python -m py_compile docs/rent/evidence/F01-price-range/test_fixture.py

python -m pytest docs/rent/evidence/F01-price-range/test_fixture.py -v
```

### Verified result

```text
6 passed in 0.18s
```

The six tests comprise:

- Five scenario tests.
- One test distinguishing absent `mp` from present-but-empty `mp`.

The five scenario tests include three positive comparisons and two intentional negative comparisons.

## 7. Evidence integrity verification

All five generated JSON files were loaded and validated successfully.

| Scenario | Source type | Evidence comparison |
|---|---|---|
| no-min-max | offline_url_parse | Passed |
| min-only | offline_url_parse | Intentional mismatch |
| max-only | offline_url_parse | Intentional mismatch |
| min-and-max | offline_url_parse | Passed |
| clear | offline_url_parse | Passed |

Verified output:

```text
no-min-max   bytes=1541  source=offline_url_parse  passed=True
min-only     bytes=1775  source=offline_url_parse  passed=False
max-only     bytes=1775  source=offline_url_parse  passed=False
min-and-max  bytes=1750  source=offline_url_parse  passed=True
clear        bytes=1536  source=offline_url_parse  passed=True

All 5 fixture checks passed.
```

## 8. Limitations

This evidence establishes that the repository's offline URL parser and comparison functions correctly identify the supplied states and intentional mismatches.

It does not establish:

- That Zillow's live interface accepted the specified values.
- That the browser displayed the expected filter selections.
- That applying or clearing a filter generated the same URL in a live session.
- That browser navigation or network behavior was verified.

No live Playwright verification is claimed in this checkpoint.

## 9. Completion status

**F01 offline evidence generation and fixture tests: COMPLETE.**

- Five scenarios represented.
- Five generated actual-output files.
- Two intentional mismatches correctly detected.
- Two original evidence files preserved as backups.
- Six offline pytest tests passing.
- Five evidence JSON files validated.

Live browser verification remains a separate testing scope.