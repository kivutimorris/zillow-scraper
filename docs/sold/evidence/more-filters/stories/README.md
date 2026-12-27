# G9 Sold — More Filters: Number of Stories

**Evidence ID:** `G9-SOLD-MORE-FILTERS-STORIES-1.0`  
**Category:** Sold  
**Filter:** Number of stories  
**Status:** VALIDATED  
**Route:** `/homes/recently_sold/`  
**Test result:** 42 passed in 0.84s

---

## 1. Purpose

This evidence documents how Zillow's Sold search URL represents the **Number of stories** filter.

The observed control is a checkbox labelled **Single-story only**. The evidence compares its unchecked and checked states and records the corresponding URL-state behavior.

The objective is to establish a reproducible reference for the Zillow URL-state adapter and future filter implementation.

## 2. Source evidence

**HTML source:** `docs/sold/html_snippets/more_filters.html`

The relevant HTML control is:

| Property | Observation |
|---|---|
| Section label | Number of stories |
| Checkbox label | Single-story only |
| Input ID | `singleStory` |
| Input type | `checkbox` |

The HTML establishes the visible control and its identity. The source URLs establish its serialized URL state.

## 3. URL-state findings

The filter uses the URL key:

```json
{
    "sto": {
        "value": true
    }
}
```

Two scenarios were captured.

| Scenario | UI state | URL representation |
|---|---|---|
| `unchecked` | Single-story only unchecked | `sto` omitted |
| `checked` | Single-story only checked | `sto.value = true` |

### 3.1 Unchecked

The unchecked source URL does not contain the `sto` key in `filterState`.

Expected Stories state:

```json
{}
```

### 3.2 Checked

The checked source URL contains:

```json
{
    "sto": {
        "value": true
    }
}
```

Expected Stories state:

```json
{
    "sto": {
        "value": true
    }
}
```

### 3.3 Route

Both scenarios use:

```text
/homes/recently_sold/
```

### 3.4 Unrelated URL state

Both captured URLs also contain:

```json
{
    "rs": {
        "value": true
    }
}
```

This key is present in both the checked and unchecked URLs. It is therefore excluded from the Stories-specific evidence state.

Geographic bounds, map visibility, sorting, listing-type flags, and other unrelated URL state are also excluded.

## 4. Scenario inventory

| Scenario directory | Source URL | Expected state | Actual output |
|---|---|---|---|
| `unchecked/` | Present | `sto` omitted | `{}` |
| `checked/` | Present | `sto.value = true` | `sto.value = true` |

There are **2 independently captured scenarios**.

## 5. Repository structure

```text
stories/
├── README.md
├── conftest.py
├── generate_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
│
├── checked/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
└── unchecked/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

Python-generated `__pycache__` and pytest cache directories are not evidence scenarios.

## 6. Expected-output manifest

The independent scenario manifest is maintained in `conftest.py`:

```python
SCENARIOS = {
    "unchecked": {},
    "checked": {
        "sto": {
            "value": True,
        },
    },
}
```

The manifest defines the expected Stories state independently of the extracted actual output.

`expected_output.json` files are generated from this manifest, not copied from actual outputs.

## 7. Generator responsibilities

### 7.1 `generate_outputs.py`

Extracts actual Stories state from each scenario's `source_url.txt` using:

```python
extract_search_query_state(url)
```

The generator:

- Validates HTTPS.
- Validates the `www.zillow.com` host.
- Validates the expected Sold route.
- Requires exactly one `searchQueryState` parameter.
- Extracts only the `sto` key.
- Checks extracted state against the independent manifest.
- Writes `fixture/actual_output.json`.
- Uses atomic file replacement.
- Preserves existing populated actual outputs unless `--overwrite` is explicitly supplied.

Run:

```powershell
python .\generate_outputs.py
```

To intentionally regenerate existing actual outputs:

```powershell
python .\generate_outputs.py --overwrite
```

### 7.2 `generate_expected_outputs.py`

Generates expected output files from the independent `SCENARIOS` manifest.

It does not derive expected results from actual output files.

Run:

```powershell
python .\generate_expected_outputs.py
```

To intentionally regenerate existing expected outputs:

```powershell
python .\generate_expected_outputs.py --overwrite
```

## 8. Test coverage

Tests are implemented in `test_fixture.py`, with shared fixtures and the scenario manifest in `conftest.py`.

The test suite validates:

1. Exact scenario-directory inventory.
2. HTTPS source URLs.
3. Zillow hostname.
4. Expected Sold route.
5. Exactly one `searchQueryState` parameter.
6. Existence of expected-output files.
7. Existence of actual-output files.
8. Valid JSON output structures.
9. Evidence ID consistency.
10. Scenario-name consistency.
11. Expected route in both outputs.
12. Expected Stories state from the independent manifest.
13. Actual Stories state against the independent manifest.
14. Stories-key scope.
15. Exact expected-versus-actual equality.
16. Boolean type and `true` value for the checked scenario.
17. Omission of `sto` in the unchecked scenario.
18. Exact two-scenario manifest inventory.

## 9. Validation

Command:

```powershell
python -m pytest . -v
```

Latest result:

```text
42 passed in 0.84s
```

Generation results:

```text
Actual outputs:
Generated: 2
Skipped:   0
Failed:    0

Expected outputs:
Generated: 2
Skipped:   0
```

Both scenarios have expected and actual output files. Their JSON contents match exactly.

## 10. Scope and limitations

This evidence establishes only the observed URL-state behavior of the **Single-story only** checkbox.

It does not establish:

- The behavior of other property filters.
- Whether the filter is combined with other filters in every possible configuration.
- The behavior of other listing categories.
- Any undocumented meaning for unrelated URL keys.
- A complete Zillow filter implementation.

The evidence is limited to the two captured Sold scenarios and the observed URL state.

## 11. Acceptance criteria

- [x] HTML control identified.
- [x] Checked source URL captured.
- [x] Unchecked source URL captured.
- [x] Both scenarios use the expected Sold route.
- [x] `sto` is present with Boolean `true` when checked.
- [x] `sto` is omitted when unchecked.
- [x] Unrelated URL keys excluded from the Stories state.
- [x] Independent expected-output manifest created.
- [x] Actual-output generator created.
- [x] Expected-output generator created.
- [x] Both actual outputs generated.
- [x] Both expected outputs generated.
- [x] Expected and actual outputs match.
- [x] Pytest validation passed.

## 12. Final status

**G9-SOLD-MORE-FILTERS-STORIES-1.0 is VALIDATED.**

The evidence establishes that Zillow represents the **Single-story only** filter using the `sto` URL key:

- Unchecked: key omitted.
- Checked: `sto: {"value": true}`.

The evidence contains two scenarios and passes all 42 tests.

No shared URL-state adapter implementation was modified as part of this evidence task.