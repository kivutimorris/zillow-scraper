# Sale Single-story Filter Evidence

## Overview

This directory documents the observed Zillow Sale URL-state behavior for the **Single-story only** checkbox under the **Number of stories** filter.

The evidence covers two scenarios:

1. Unchecked — Single-story only is not selected.
2. Checked — Single-story only is selected.

The purpose is to establish the URL-state representation before implementing or modifying filter functionality.

## Source HTML

HTML snippet: `docs/sale/html_snippets/stories.html`

Observed control:

| Property | Observed value |
| --- | --- |
| Fieldset | Number of stories |
| Checkbox label | Single-story only |
| Input ID | `singleStory` |
| Input type | `checkbox` |
| `aria-invalid` | `false` |

## Observed URL-State Behavior

The filter uses the `sto` key inside `searchQueryState.filterState`.

| Scenario | `sto` | Interpretation |
| --- | --- | --- |
| Unchecked | Omitted | Single-story only is not selected |
| Checked | `{"value": true}` | Single-story only is selected |

### Unchecked

The unchecked source URL does not contain the `sto` key.

```json
"filterState": {
  "sort": {
    "value": "globalrelevanceex"
  }
}
```

### Checked

The checked source URL contains:

```json
"filterState": {
  "sort": {
    "value": "globalrelevanceex"
  },
  "sto": {
    "value": true
  }
}
```

### Findings

- The observed URL-state key is `sto`.
- The checked value is the Boolean `true`.
- The unchecked state is represented by omission of the key.
- An explicit `false` value was not observed.
- Both scenarios use the Sale route `/homes/for_sale/`.
- The geographic and map state remain consistent between the two captures.

These findings describe the observed URL states. They do not establish unobserved values or additional filter behavior.

## Evidence Directory

```plaintext
single-story/
├── README.md
├── create_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
├── checked/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
└── unchecked/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

## Scenario Evidence

### 1. Unchecked

Source: `unchecked/source_url.txt`
Expected output: `unchecked/expected_output.json`
Actual output: `unchecked/fixture/actual_output.json`

Observed result:

- `sto` is omitted.
- Expected and actual JSON outputs match.

### 2. Checked

Source: `checked/source_url.txt`
Expected output: `checked/expected_output.json`
Actual output: `checked/fixture/actual_output.json`

Observed result:

- `sto` is present with Boolean value `true`.
- Expected and actual JSON outputs match.

## Scripts

### `create_expected_outputs.py`

Creates expected JSON outputs from the captured source URLs.

Responsibilities:

- Reads each scenario's `source_url.txt`.
- Validates the Zillow Sale route.
- Parses `searchQueryState`.
- Validates the expected `sto` state.
- Creates `expected_output.json`.
- Preserves existing populated outputs unless `--overwrite` is supplied.

### `generate_outputs.py`

Generates actual outputs using the shared URL-state adapter: `filter/functions/url_state_adapter.py`

Responsibilities:

- Reads each scenario's source URL.
- Extracts `searchQueryState` through the shared adapter.
- Validates the observed `sto` state.
- Creates `fixture/actual_output.json`.
- Preserves existing populated outputs unless `--overwrite` is supplied.

### `test_fixture.py`

Tests the source URLs, expected outputs, actual outputs, and observed filter-state behavior.

The tests verify:

- Source files exist.
- URLs use a Zillow host.
- URLs use the Sale route.
- Each URL contains exactly one `searchQueryState`.
- The `sto` key matches the expected presence or omission.
- Expected outputs match their source URLs.
- Actual outputs match expected outputs.
- The observed filter-state values are correct.

## Running the Evidence Workflow

Run these commands from the `single-story` directory.

### 1. Create expected outputs

```powershell
python .\create_expected_outputs.py
```

### 2. Generate actual outputs

```powershell
python .\generate_outputs.py
```

### 3. Run fixture tests

```powershell
python -m pytest .\test_fixture.py -v
```

## Test Results

Latest recorded result:

```plaintext
22 passed in 0.27s
```

Both scenarios passed their fixture checks.

Expected and actual JSON comparisons:

| Scenario | Expected / Actual Match |
| --- | --- |
| Unchecked | True |
| Checked | True |

## Conclusion

The Sale Single-story filter evidence confirms that Zillow represents the selected **Single-story only** checkbox using:

```json
"sto": {
  "value": true
}
```

When the checkbox is unchecked, the `sto` key is omitted from `filterState`. Both captured scenarios have matching expected and adapter-generated actual outputs, and the fixture test suite passed all 22 tests.