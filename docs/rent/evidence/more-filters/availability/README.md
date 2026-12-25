# G9 Rent — Availability Filter Evidence

**Evidence ID:** G9-RENT-AVAILABILITY-1.0  
**Category:** Rent — More Filters — Availability  
**Status:** Initial evidence captured

## 1. Purpose

This directory documents the observed URL-state behavior of Zillow's Rent Availability filters.

The investigation covers:

- Move-in date.
- Hide listings with no date provided.
- The dependency between these two controls.
- The resulting route and `filterState` values.

The objective is to establish verified behavior before implementing or changing application logic.

## 2. Controls and filter keys

| UI control | URL filter key | Observed representation |
|---|---|---|
| Move-in date | `rad` | `{"value": "YYYY-MM-DD"}` |
| Hide listings with no date provided | `enad` | `{"value": true}` |

Both filters are represented inside `filterState`.

## 3. Important dependency

**The Hide listings with no date provided checkbox depends on selecting a move-in date.**

When no move-in date is selected, the checkbox is disabled by the UI. It cannot be enabled through the normal interface in that state.

Selecting a move-in date makes the checkbox available.

This means the combination of no move-in date and `enad: true` is not a valid UI-generated scenario based on the observed behavior.

## 4. Observed behavior

| Scenario | Move-in date (`rad`) | Hide no-date (`enad`) | UI behavior |
|---|---|---|---|
| No move-in date | Absent | Absent | Checkbox disabled |
| Move-in date selected | Present | Absent | Checkbox available, not selected |
| Move-in date + hide enabled | Present | `true` | Checkbox selected |

The captured move-in date in the current fixtures is `2027-03-14`. It is an evidence value, not a default date or a recommendation for future searches.

## 5. Actual output evidence

All three captured scenarios retain the Rent route:

`/homes/for_rent/`

### 5.1 No move-in date

File: `no-move-in-date/fixture/actual_output.json`

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {}
}
```

Interpretation:

- `rad` is absent.
- `enad` is absent.
- The checkbox is disabled.

### 5.2 Move-in date selected

File: `move-in-date/fixture/actual_output.json`

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {
    "rad": {
      "value": "2027-03-14"
    }
  }
}
```

Interpretation:

- `rad` contains the selected date.
- `enad` is absent because the checkbox was not selected.

### 5.3 Move-in date selected and hide enabled

File: `hide-no-date/fixture/actual_output.json`

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {
    "enad": {
      "value": true
    },
    "rad": {
      "value": "2027-03-14"
    }
  }
}
```

Interpretation:

- `rad` contains the selected date.
- `enad` is explicitly `true`.
- Both filters are present together.

## 6. Scenario inventory

| Scenario directory | Input | Source URL | Actual output |
|---|---|---|---|
| `no-move-in-date` | `input.json` | `source_url.txt` | `fixture/actual_output.json` |
| `move-in-date` | `input.json` | `source_url.txt` | `fixture/actual_output.json` |
| `hide-no-date` | `input.json` | `source_url.txt` | `fixture/actual_output.json` |

Each scenario preserves its own captured input, source URL, and generated actual output.

## 7. Invalid or unsupported combination

The following combination is intentionally excluded:

- No move-in date selected.
- Hide listings with no date provided enabled.

Reason: the checkbox is disabled when no move-in date is selected.

Do not create an expected fixture for this combination as though it were a valid UI state. If future live evidence demonstrates that Zillow permits this state through another interaction, document that evidence separately before expanding the scenarios.

## 8. Actual output generation

The generator is:

`generate_outputs.py`

It uses the shared URL-state adapter:

`filter/functions/url_state_adapter.py`

From this directory, run:

```powershell
python .\generate_outputs.py
```

The generator:

1. Discovers Availability scenarios containing `source_url.txt`.
2. Extracts the URL route and search query state.
3. Retains the relevant Availability keys: `rad` and `enad`.
4. Writes the result to each scenario's `fixture/actual_output.json`.
5. Refuses to overwrite existing actual outputs.

Generated outputs should be reviewed against the captured source URLs and the observed UI behavior.

## 9. Evidence interpretation rules

When reviewing or testing these fixtures:

- An absent key means the filter is not present in the captured URL state.
- Do not treat an absent key as `null`, an empty string, or `false`.
- Preserve JSON value types. The date is a string; `enad.value` is a boolean.
- Do not infer a filter state from the UI label alone. Use the captured source URL and generated actual output.
- Keep the Rent route separate from Sale and Sold route behavior.
- Do not modify shared adapter logic based only on this evidence without a separately approved implementation scope.


## 10. Validation status and next work

**Completed:**

- Three Availability scenarios captured and documented.
- Input and source URL files present for all three scenarios.
- Three actual outputs generated using the shared URL-state adapter.
- Move-in date dependency identified and documented.
- Disabled-checkbox state documented as an observed UI constraint.
- Automated fixture tests implemented in `conftest.py` and `test_fixture.py`.
- All 21 Availability tests passed: **21 passed, 0 failed, 0 skipped**.

**Validation result:**

The expected outputs match the generated actual outputs for all three scenarios. Route validation, required JSON structure, strict filter-state comparison, and the `rad`/`enad` dependency checks passed.

**Status: VALIDATED**

The Availability evidence and automated fixture test suite are validated for the three documented scenarios. This does not establish behavior for untested combinations with other Rent More Filters categories.

**Next work:**

- Preserve the validated Availability fixtures and shared adapter unchanged.
- Perform combination testing separately when its scope is defined.
- Proceed to the next Rent More Filters category.
