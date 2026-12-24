# F02 — Rent Bedrooms Evidence

## 1. Overview

F02 verifies Zillow Rent bedroom-filter URL-state handling.

The filter state key is:

```text
filterState.beds
```

Seven scenarios are covered:

- No bedroom filter selected (`no-selection`).
- Studio+.
- 1+.
- 2+.
- 3+.
- 4+.
- 5+.

Each scenario has its own input, expected output, original source URL, and captured fixture output.

## 2. Confirmed URL-state mapping

| Scenario | Expected URL state |
|---|---|
| `no-selection` | `beds` key absent |
| `studio-plus` | `beds` key absent |
| `1-plus` | `beds.min = 1` |
| `2-plus` | `beds.min = 2` |
| `3-plus` | `beds.min = 3` |
| `4-plus` | `beds.min = 4` |
| `5-plus` | `beds.min = 5` |

Numeric minimum values are expected to be JSON integers.

Neither `no-selection` nor `studio-plus` produces an explicit empty `beds` object.

## 3. Studio+ observation

The supplied Studio+ Zillow URL does not contain `filterState.beds`.

Its URL-state representation is therefore identical to the no-bedroom-filter baseline.

This is an important distinction:

- `no-selection` represents the baseline with no bedroom filter selected.
- `studio-plus` represents the Studio+ scenario.
- Both currently produce the same observed URL-state representation.

Identical URL-state output does not establish that the two UI selections are identical.

## 4. Evidence structure

Each scenario directory contains:

- `input.json` — scenario configuration and expected filter-state information.
- `expected_output.json` — expected extracted URL-state output.
- `source_url.txt` — original Zillow source URL.
- `fixture/actual_output.json` — output captured by the offline fixture test.

The evidence directory also contains:

- `conftest.py` — shared test setup and URL-state extraction integration.
- `test_fixture.py` — scenario-based fixture tests.

Original source URLs must be preserved exactly as supplied. They must not be manually reconstructed or edited.

## 5. Test coverage

The fixture tests cover:

- All seven bedroom scenarios.
- Presence or absence of `filterState.beds`.
- Expected `beds.min` values for numeric selections.
- JSON integer representation of numeric minimum values.
- The distinction between an absent `beds` key and an explicitly empty object.

The test suite includes an additional assertion for the absent-versus-empty distinction.

## 6. Test execution

Run from the repository root:

```powershell
python -m pytest docs/rent/evidence/F02-bedrooms -v
```

Latest recorded result:

```text
8 passed in 0.28s
```

This confirms that the offline fixture tests passed in the recorded test run.

## 7. Verification boundaries

The current evidence establishes the URL-state behavior represented by the supplied Zillow URLs and verifies that the offline extraction tests produce the expected results.

It does not independently establish that Zillow's live interface selected, displayed, or applied each bedroom option.

Live browser verification has not yet been completed and must be reported separately.

## 8. Current status

- Seven scenario inputs: captured.
- Seven original source URLs: recorded.
- Seven expected-output specifications: present.
- Seven actual fixture outputs: generated.
- Five numeric minimum values: confirmed.
- Studio+ absent `beds` state: confirmed.
- No-selection absent `beds` state: confirmed.
- Offline fixture tests: implemented.
- Offline test result: **8 passed**.
- Live Zillow UI verification: not yet completed.

## 9. Conclusion

F02 has completed its offline URL-state evidence and fixture-testing stage.

The observed mapping is consistent across the seven supplied scenarios, including the important distinction that Studio+ and no-selection both produce an absent `filterState.beds` key.

The remaining verification boundary is live browser confirmation of Zillow's interface behavior.
