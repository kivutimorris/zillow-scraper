## F04 — Rent Exact Match: Evidence and Verification Report

### 1. Overview

F04 verifies the Zillow Rent Exact Match bedroom filter using 12 documented scenarios.

The evidence distinguishes between:

- **Minimum-only selection:** the unchecked Exact Match option, where the selected bedroom count is the minimum.
- **Exact selection:** the checked Exact Match option, where minimum and maximum bedroom counts are equal.
- **Studio-plus:** an unchecked minimum selection with no `beds` key.
- **Studio exact match:** a checked selection explicitly represented by `min: 0` and `max: 0`.

The verification uses the repository URL-state adapter:

`filter/functions/url_state_adapter.py`

Specifically, it exercises:

`extract_search_query_state(url)`

The adapter extracts and validates the decoded `searchQueryState` object from each supplied Zillow URL.

### 2. Scenario inventory

The evidence set contains 12 scenarios.

| Scenario | Selection mode | Expected `beds` state |
|---|---|---|
| `unchecked/studio-plus` | Minimum | Key absent |
| `unchecked/1-plus` | Minimum | `{"min": 1}` |
| `unchecked/2-plus` | Minimum | `{"min": 2}` |
| `unchecked/3-plus` | Minimum | `{"min": 3}` |
| `unchecked/4-plus` | Minimum | `{"min": 4}` |
| `unchecked/5-plus` | Minimum | `{"min": 5}` |
| `checked/studio` | Exact | `{"min": 0, "max": 0}` |
| `checked/1-bedroom` | Exact | `{"min": 1, "max": 1}` |
| `checked/2-bedroom` | Exact | `{"min": 2, "max": 2}` |
| `checked/3-bedroom` | Exact | `{"min": 3, "max": 3}` |
| `checked/4-bedroom` | Exact | `{"min": 4, "max": 4}` |
| `checked/5-bedroom` | Exact | `{"min": 5, "max": 5}` |

### 3. Evidence files

Each scenario contains:

- `source_url.txt` — original supplied Zillow URL.
- `input.json` — scenario input and selection metadata.
- `expected_output.json` — expected URL-state and bedroom-filter representation.
- `fixture/actual_output.json` — actual decoded output captured from the repository adapter.

The resulting evidence inventory is:

| Evidence item | Count |
|---|---:|
| Scenario directories | 12 |
| Original source URLs | 12 |
| Input JSON files | 12 |
| Expected-output JSON files | 12 |
| Actual-output JSON files | 12 |
| Total JSON files across these three fixture categories | 36 |

The original source URLs were retained as the input to adapter execution.

### 4. Expected-versus-actual verification

For every scenario, the test suite executes:

`extract_search_query_state(source_url)`

The returned state is recorded in the corresponding `fixture/actual_output.json`.

The adapter comparison test checks:

1. Complete decoded `searchQueryState` equality against `expected_search_query_state`.
2. Expected Rent route: `/homes/for_rent/`.
3. Explicit presence or absence of `filterState.beds`.
4. Exact key structure of the bedroom filter.
5. Bedroom values and integer types.
6. Agreement between the actual bedroom state and the expected summary representation.

#### Minimum-only semantics

Unchecked bedroom selections from 1 through 5 must contain only the `min` key.

For example:

`{"min": 2}`

The `max` key must not be present. A missing maximum must not be represented as an explicit null value or an empty object.

#### Exact-match semantics

Checked bedroom selections must contain both `min` and `max`, with equal integer values.

For example:

`{"min": 2, "max": 2}`

#### Studio distinction

The two Studio scenarios intentionally represent different states:

- `unchecked/studio-plus`: the `beds` key is absent from `filterState`.
- `checked/studio`: the `beds` key exists with `{"min": 0, "max": 0}`.

Absence is not equivalent to an empty object or a zero-to-zero exact match.

### 5. Test execution results

**Final reported F04 test execution: PASS**

| Metric | Result |
|---|---:|
| Test framework | pytest 9.2.0 |
| Python version | 3.13.14 |
| Platform | Windows |
| Collected tests | 169 |
| Passed | 169 |
| Failed | 0 |
| Execution time | 2.00 seconds |

The test command was:

`python -m pytest -v`

Reported result:

`169 passed in 2.00s`

### 6. Actual-output inventory verification

After pytest execution, a PowerShell inventory check confirmed:

`Actual output files: 12`

The check verified that exactly 12 files named `actual_output.json` existed under the F04 evidence directory.

A separate PowerShell validation loop confirmed that all 12 files:

- Were non-empty.
- Could be parsed successfully using `ConvertFrom-Json`.

Reported result:

`All 12 actual output JSON files are valid.`

### 7. Verification status

**Completed: Offline fixture and adapter verification**

The evidence establishes that:

- All 12 documented scenarios were included in the test execution.
- The repository adapter successfully extracted the supplied URL states.
- Actual decoded states matched their corresponding expected states.
- Minimum-only and exact-match representations were distinguished.
- Studio exact match and Studio-plus absence semantics were preserved.
- All 12 actual-output evidence files were created and validated as JSON.
- The reported test suite completed with 169 passing tests and no failures.

### 8. Verification limitations

This checkpoint is an offline URL-state adapter verification.

The adapter receives the saved source URL and extracts its encoded `searchQueryState`. Consequently, the results do not establish that:

1. The application UI correctly responds when a user checks or unchecks the Exact Match control.
2. The application's filter-selection logic constructs the correct bedroom state before URL serialization.
3. The complete application workflow generates the expected Zillow URL from user interaction.
4. The live Zillow website renders or interprets all 12 states as expected.
5. Browser-level integration or end-to-end behavior has been verified.

The original source URLs are supplied evidence. The adapter's actual outputs are derived from parsing those URLs; they are not independent live Zillow observations.

### 9. Recommended follow-up

The next verification stage should examine the application-side filter integration:

- Confirm how Exact Match selections are represented in the filter UI.
- Trace the selected values into the application's filter-state construction.
- Verify that minimum-only and exact-match selections serialize correctly.
- Exercise the relevant application integration tests.
- Perform browser-level verification if required by the broader evidence plan.

Any further implementation or live verification should be recorded as a separate evidence stage.

---

**F04 current evidence conclusion:** Offline URL-state fixture validation and repository adapter extraction/comparison passed for all 12 scenarios. Live UI and end-to-end behavior remain unverified.