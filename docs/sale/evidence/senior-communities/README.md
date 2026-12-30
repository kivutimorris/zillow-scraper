# Sale Senior Communities Filter Evidence

## 1. Overview

This directory documents the observed Zillow Sale search URL behavior for the **55+ Communities** filter.

The purpose is to establish reliable evidence for how each available UI option is represented in Zillow's `searchQueryState`.

The filter is a radio group with three options:

- Include
- Don't show
- Only show

## 2. Source HTML Evidence

HTML snapshot:

`docs/sale/html_snippets/senior_community.html`

Observed control:

| Property | Observed value |
| --- | --- |
| Fieldset legend | `55+ Communities` |
| Input name | `SeniorCommunity` |
| Control type | Radio |
| Include value | `i` |
| Don't show value | `e` |
| Only show value | `o` |

The HTML snapshot shows Include as checked. The captured source URLs establish the resulting URL-state behavior documented below.

## 3. Observed URL-State Behavior

All three source URLs use the Zillow Sale route:

`/homes/for_sale/`

The relevant URL-state key is:

`filterState.55plus`

| Scenario | URL-state representation | Interpretation |
| --- | --- | --- |
| Include | Key omitted | Default behavior |
| Don't show | `"55plus": {"value": "e"}` | Exclude 55+ communities |
| Only show | `"55plus": {"value": "o"}` | Show only 55+ communities |

### Important observations

1. Include is represented by omission of the `55plus` key.
2. Don't show is represented by the value `"e"`.
3. Only show is represented by the value `"o"`.
4. An explicit false value was not observed.
5. Do not insert `"i"` into the URL state for Include based on the available evidence.

The distinction between an omitted key and an explicit value must be preserved.

## 4. Evidence Directory Structure

```text
senior-communities/
├── README.md
├── create_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
├── dont-show/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── include/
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

## 5. Scenario Evidence

### Include

Source:

`include/source_url.txt`

Observed state:

- Sale route.
- `filterState` contains the existing sort setting.
- `55plus` is omitted.

Expected output:

`include/expected_output.json`

Generated output:

`include/fixture/actual_output.json`

### Don't show

Source:

`dont-show/source_url.txt`

Observed state:

```json
"55plus": {
  "value": "e"
}
```

Expected output:

`dont-show/expected_output.json`

Generated output:

`dont-show/fixture/actual_output.json`

### Only show

Source:

`only-show/source_url.txt`

Observed state:

```json
"55plus": {
  "value": "o"
}
```

Expected output:

`only-show/expected_output.json`

Generated output:

`only-show/fixture/actual_output.json`

## 6. Fixture Generation

### Create expected outputs

```powershell
python .\create_expected_outputs.py
```

Expected outputs are derived from the captured source URLs and validated against the documented scenario behavior.

### Generate actual outputs

```powershell
python .\generate_outputs.py
```

Actual outputs are generated using the shared URL-state adapter:

`filter/functions/url_state_adapter.py`

The generator refuses to overwrite existing non-empty output files unless explicitly instructed to do so.

## 7. Test Coverage

Test file:

`test_fixture.py`

The fixture tests cover:

- Source URL validity.
- Zillow Sale route validation.
- Correct extraction of `searchQueryState`.
- Expected `55plus` state for each scenario.
- Existence and validity of expected outputs.
- Existence and validity of actual outputs.
- Expected-versus-actual JSON equality.
- Shared geographic and map state consistency across scenarios.
- Adapter output consistency with expected outputs.

## 8. Verification Results

Test command:

```powershell
python -m pytest . -v
```

Latest result:

```plaintext
22 passed in 0.33s
```

All three expected outputs were also compared directly with their corresponding actual outputs.

| Scenario | Expected output | Actual output | Match |
| --- | --- | --- | --- |
| Include | Present | Present | PASS |
| Don't show | Present | Present | PASS |
| Only show | Present | Present | PASS |

**Overall result: 3 of 3 JSON comparisons matched.**

## 9. Implementation Reference

The observed URL-state mapping is:

```python
SENIOR_COMMUNITY_VALUES = {
    "include": None,
    "dont-show": "e",
    "only-show": "o",
}
```

`None` represents omission of the `55plus` key. It must not be serialized as JSON `null`.

This mapping documents the observed behavior only. It does not imply that unobserved states or values are supported.

## 10. Evidence Status

**Status: Verified**

- HTML control and available options documented.
- Three scenario source URLs captured.
- Expected outputs generated.
- Actual outputs generated through the shared adapter.
- All three expected and actual JSON outputs match.
- Fixture test suite passes (22 tests).
- Default Include behavior documented as key omission.
- No unsupported explicit false state introduced.

**Scope:** Zillow Sale — Senior Communities (55+ Communities) filter.

**Evidence principle:** Captured source URLs determine observed behavior; generated outputs and tests verify the shared adapter against that evidence.
