

# G9 — Sold Max HOA & Incomplete HOA Data Evidence

**Evidence ID:** `G9-SOLD-MORE-FILTERS-HOA-1.0`  
**Status:** VALIDATED  
**Date:** 2026-12-27  
**Category:** Sold  
**Filter group:** More Filters → Max HOA / Incomplete HOA Data  
**Route:** `/homes/recently_sold/`

## 1. Purpose

This evidence project documents how Zillow represents the **Max HOA** dropdown and the **Include homes with incomplete HOA data** checkbox in the URL state for Sold property searches.

The objective is to establish independently reproducible evidence for:

- The URL-state representation of each Max HOA selection.
- The observed URL-state difference between checked and unchecked incomplete-HOA settings.
- The relationship between the two controls.
- The route and scoped filter-state values produced by each scenario.

This is an evidence and validation project. It does not authorize changes to the production search implementation.

## 2. Source Evidence

### HTML source

Source file:

`docs/sold/html_snippets/more_filters.html`

GitHub source blob SHA:

`4ab6cc78bc53f4367567ae5cad9723909c1aa093b999a40b0c6b0ffb837255e2`

The HTML source establishes the UI labels, control type, element ID, and available dropdown options.

### Max HOA control

| Property | Observed value |
|---|---|
| Label | Max HOA |
| Element | `select` |
| HTML ID | `hoa` |
| Default | Any |
| URL key | `hoa` |

Observed dropdown options:

| UI option | Option value |
|---|---:|
| Any | No explicit value |
| No HOA Fee | 0 |
| $50/month | 50 |
| $100/month | 100 |
| $200/month | 200 |
| $300/month | 300 |
| $400/month | 400 |
| $500/month | 500 |
| $600/month | 600 |
| $700/month | 700 |
| $800/month | 800 |
| $900/month | 900 |
| $1000/month | 1000 |
| $1500/month | 1500 |
| $2000/month | 2000 |

### Incomplete HOA control

| Property | Observed value |
|---|---|
| Label | Include homes with incomplete HOA data |
| URL key | `nohoa` |
| Control | Checkbox |

The URL-state behavior is documented from the captured URLs, not inferred from the key name.

## 3. Evidence Structure

The evidence directory is:

`docs/sold/evidence/more-filters/hoa/`

```text
hoa/
├── README.md
├── generate_outputs.py
├── conftest.py
├── test_fixture.py
└── incomplete-hoa/
    ├── checked/
    │   ├── any/
    │   ├── no-hoa-fee/
    │   ├── 50-month/
    │   ├── 100-month/
    │   ├── 200-month/
    │   ├── 300-month/
    │   ├── 400-month/
    │   ├── 500-month/
    │   ├── 600-month/
    │   ├── 700-month/
    │   ├── 800-month/
    │   ├── 900-month/
    │   ├── 1000-month/
    │   ├── 1500-month/
    │   └── 2000-month/
    └── unchecked/
        ├── any/
        ├── no-hoa-fee/
        ├── 50-month/
        ├── 100-month/
        ├── 200-month/
        ├── 300-month/
        ├── 400-month/
        ├── 500-month/
        ├── 600-month/
        ├── 700-month/
        ├── 800-month/
        ├── 900-month/
        ├── 1000-month/
        ├── 1500-month/
        └── 2000-month/
```

Each scenario contains:

```text
scenario/
├── source_url.txt
├── expected_output.json
└── fixture/
    └── actual_output.json
```

There are 30 scenarios: 15 Max HOA values under each incomplete-HOA checkbox state.

## 4. Observed URL-State Behavior

### 4.1 Max HOA

The selected Max HOA value is represented by the `hoa` filter-state object:

```json
{
  "hoa": {
    "max": 900
  }
}
```

The numeric value is represented as a JSON number.

The `Any` selection is represented by omission of the `hoa` key.

The No HOA Fee option is represented by:

```json
{
  "hoa": {
    "max": 0
  }
}
```

### 4.2 Incomplete HOA checkbox

The captured URL states show:

| Checkbox scenario | Observed `nohoa` state |
|---|---|
| Checked, with a selected Max HOA value | Omitted |
| Unchecked, with a selected Max HOA value | `{"value": false}` |
| Checked, Any | Omitted |
| Unchecked, Any | Omitted |

Example checked state with a selected value:

```json
{
  "hoa": {
    "max": 900
  }
}
```

Example unchecked state with a selected value:

```json
{
  "hoa": {
    "max": 900
  },
  "nohoa": {
    "value": false
  }
}
```

The checked and unchecked `Any` captures produced identical scoped URL states.

**Interpretation limitation:** These observations establish the captured URL representation only. They do not establish the semantic meaning of omission or `false` beyond the observed UI state. In particular, no conclusion is made that the checkbox has no effect in every possible search context.

## 5. Scenario Inventory

All scenarios use the route:

`/homes/recently_sold/`

| Scenario | Expected `hoa.max` | Checked `nohoa` | Unchecked `nohoa` |
|---|---:|---|---|
| any | Omitted | Omitted | Omitted |
| no-hoa-fee | 0 | Omitted | `false` |
| 50-month | 50 | Omitted | `false` |
| 100-month | 100 | Omitted | `false` |
| 200-month | 200 | Omitted | `false` |
| 300-month | 300 | Omitted | `false` |
| 400-month | 400 | Omitted | `false` |
| 500-month | 500 | Omitted | `false` |
| 600-month | 600 | Omitted | `false` |
| 700-month | 700 | Omitted | `false` |
| 800-month | 800 | Omitted | `false` |
| 900-month | 900 | Omitted | `false` |
| 1000-month | 1000 | Omitted | `false` |
| 1500-month | 1500 | Omitted | `false` |
| 2000-month | 2000 | Omitted | `false` |

The table describes the scoped HOA keys. Unrelated Zillow search-state fields are intentionally excluded.

## 6. Expected Output Format

Each `expected_output.json` contains the route and scoped filter state.

Example:

```json
{
  "filter_state": {
    "hoa": {
      "max": 900
    },
    "nohoa": {
      "value": false
    }
  },
  "route": "/homes/recently_sold/"
}
```

For the `Any` scenario, the `hoa` key is omitted. The `nohoa` key is also omitted in both captured `Any` cases.

The evidence preserves the distinction between:

- An omitted key.
- A present key with an explicit `false` value.
- A present key with a numeric value, including zero.

These states must not be normalized into equivalent representations.

## 7. Adapter Integration

The evidence generator uses the shared URL-state adapter:

`filter/functions/url_state_adapter.py`

Adapter function:

```python
extract_search_query_state(url)
```

The adapter returns the decoded `searchQueryState` dictionary.

The generator obtains:

- The route from `urlsplit(url).path`.
- The nested filter state from `state.get("filterState")`.
- Only the scoped HOA keys: `hoa` and `nohoa`.

Conceptual extraction:

```python
state = extract_search_query_state(url)
filter_state = state.get("filterState")

scoped_filter_state = {}

for key in ("hoa", "nohoa"):
    if key in filter_state:
        scoped_filter_state[key] = filter_state[key]
```

The generator does not modify the shared adapter.

## 8. Generator Safeguards

`generate_outputs.py` provides reproducible fixture generation.

The generator:

1. Discovers the 30 scenario folders.
2. Reads each scenario's `source_url.txt`.
3. Validates the source URL and Zillow route.
4. Extracts the decoded search state using the shared adapter.
5. Scopes the output to `hoa` and `nohoa`.
6. Generates expected and actual JSON outputs.
7. Writes JSON atomically.
8. Preserves existing non-empty output files.

Existing non-empty files are not overwritten. This protects previously reviewed evidence from accidental replacement.

When a source URL is corrected and an actual output must be regenerated, the stale actual output must first be backed up and then removed. The generator can then create the missing output without replacing the other scenario files.

## 9. Validation

Validation was performed from:

`docs/sold/evidence/more-filters/hoa/`

### Generator execution

Command:

```powershell
python .\generate_outputs.py
```

Latest result:

| Metric | Result |
|---|---:|
| Scenarios processed | 30 |
| Expected generated | 0 |
| Expected skipped | 30 |
| Actual generated | 1 |
| Actual skipped | 29 |
| Failed | 0 |

The one regenerated actual output was:

`incomplete-hoa/unchecked/900-month/fixture/actual_output.json`

It was regenerated after correcting its source URL and now contains both:

```json
{
  "hoa": {
    "max": 900
  },
  "nohoa": {
    "value": false
  }
}
```

### Pytest execution

Command:

```powershell
python -m pytest . -v
```

<badge>303 passed</badge>

| Test result | Count |
|---|---:|
| Passed | 303 |
| Skipped | 14 |
| Failed | 0 |
| Total collected | 317 |

The 14 skipped tests are reported as skipped, not passed. Their skip reasons remain subject to the individual pytest skip annotations.

## 10. Evidence Boundaries and Limitations

This evidence establishes the observed URL-state behavior for the captured scenarios.

It does not establish:

- The backend interpretation of the `nohoa` key.
- Whether omitted `nohoa` always means the checkbox is enabled.
- Whether the checkbox behaves identically in other property categories or routes.
- Whether additional HOA-related URL keys exist in other search contexts.
- The production implementation requirements for the filter UI.

The HTML source establishes available UI options. Captured URLs establish URL-state behavior. The shared adapter provides a consistent extraction mechanism.

Unrelated filter-state keys are excluded from this evidence group so that HOA behavior can be tested independently.

## 11. Implementation Boundary

This evidence is intended to support future G9 Sold filter implementation and integration work.

No production filter implementation changes are authorized by this evidence document alone.

Any future implementation should preserve:

- The distinction between omitted and explicit values.
- Numeric JSON types for HOA limits.
- The observed route.
- The separate `hoa` and `nohoa` filter-state keys.
- The ability to test both checkbox states independently.

## 12. Final Status

**G9 Sold Max HOA / Incomplete HOA Data evidence: VALIDATED**

- 30 scenarios documented.
- 30 expected outputs present.
- 30 actual outputs present.
- Corrected `unchecked/900-month` fixture regenerated.
- 303 tests passed.
- 14 tests skipped.
- 0 test failures.

**Evidence ID:** `G9-SOLD-MORE-FILTERS-HOA-1.0`

