# G9-SOLD-EXACT-MATCH-1.0

**Status:** VALIDATED  
**Date:** 2026-12-27  
**Category:** Sold  
**Filter:** Bedrooms — Exact Match  
**Route:** `/homes/recently_sold/`  
**Evidence scenarios:** 12

## 1. Objective

Document how Zillow encodes the Sold search bedroom filter when the **Exact Match** checkbox is checked or unchecked.

This evidence distinguishes exact bedroom counts from minimum-bedroom searches and records the URL-state representation for Studio and Any.

## 2. Observed behavior

The bedroom filter is represented by the `beds` object inside `searchQueryState.filterState`.

| Checkbox state | Selection | Observed URL state |
|---|---|---|
| Checked | Studio | `beds: {min: 0, max: 0}` |
| Checked | 1 bedroom | `beds: {min: 1, max: 1}` |
| Checked | 2 bedrooms | `beds: {min: 2, max: 2}` |
| Checked | 3 bedrooms | `beds: {min: 3, max: 3}` |
| Checked | 4 bedrooms | `beds: {min: 4, max: 4}` |
| Checked | 5 bedrooms | `beds: {min: 5, max: 5}` |
| Unchecked | Any | `beds` omitted |
| Unchecked | 1+ bedrooms | `beds: {min: 1}` |
| Unchecked | 2+ bedrooms | `beds: {min: 2}` |
| Unchecked | 3+ bedrooms | `beds: {min: 3}` |
| Unchecked | 4+ bedrooms | `beds: {min: 4}` |
| Unchecked | 5+ bedrooms | `beds: {min: 5}` |

## 3. Key findings

1. **Checked Exact Match:** Zillow encodes the selected bedroom count using both `min` and `max`, with equal integer values.
2. **Unchecked Exact Match:** Zillow encodes a minimum-bedroom search using `min` only. The `max` key is omitted.
3. **Studio:** Studio is explicitly represented as `min: 0, max: 0` when selected with Exact Match checked. It is not equivalent to Any.
4. **Any:** With Exact Match unchecked and Any selected, the `beds` key is omitted entirely.
5. **Route:** All 12 scenarios retain `/homes/recently_sold/`.

## 4. Evidence structure

```text
exact-match/
├── README.md
├── conftest.py
├── generate_outputs.py
├── test_fixture.py
├── checked/
│   ├── studio/
│   ├── 1-bedroom/
│   ├── 2-bedroom/
│   ├── 3-bedroom/
│   ├── 4-bedroom/
│   └── 5-bedroom/
└── unchecked/
    ├── any/
    ├── 1-plus/
    ├── 2-plus/
    ├── 3-plus/
    ├── 4-plus/
    └── 5-plus/
```

Each scenario directory contains:

- `source_url.txt` — captured Zillow URL.
- `expected_output.json` — expected route and scoped filter state.
- `fixture/actual_output.json` — extracted route and filter state.

## 5. Extraction and validation

`generate_outputs.py`:

- Reads the scenario URLs.
- Validates HTTPS, Zillow hostname and expected Sold route.
- Uses `filter.functions.url_state_adapter.extract_search_query_state()` to decode the URL state.
- Validates the extracted `beds` state against an explicit scenario manifest.
- Generates expected and actual JSON outputs independently.
- Preserves existing non-empty output files.
- Writes JSON atomically.

The generator reported:

| Result | Count |
|---|---:|
| Scenarios processed | 12 |
| Files generated | 24 |
| Files skipped | 0 |
| Failures | 0 |

## 6. Automated tests

Run from this directory:

```powershell
python -m py_compile .\generate_outputs.py .\conftest.py .\test_fixture.py
python -m pytest . -v
```

**Recorded result:**

```text
collected 60 items
60 passed in 0.35s
```

The 60 tests cover:

- Scenario file completeness.
- Sold route and URL structure.
- Expected output against the independent manifest.
- Actual output against expected output, including JSON types.
- Exact-match and minimum-only bedroom state behavior.

## 7. Scope and limitations

This evidence documents the observed URL-state behavior for the Sold bedroom Exact Match control.

It does not establish:

- Search-result accuracy or completeness.
- Whether Zillow's backend interprets every possible bedroom value identically.
- Behavior for bedroom selections outside the tested scenarios.
- Interactions with other filters.
- Application-level implementation or browser automation behavior.

Other URL parameters, including map and listing defaults, are outside this filter's scope.

## 8. Implementation boundary

The evidence establishes the observed state distinction:

- Exact Match checked: `beds.min` and `beds.max`.
- Exact Match unchecked: `beds.min` only.
- Any: `beds` omitted.

This is a reference for future Sold filter implementation. It does not authorize changes to shared adapters, URL builders, or application code.

---

**Evidence ID:** G9-SOLD-EXACT-MATCH-1.0  
**Validation status:** 60 tests passed across 12 scenarios.