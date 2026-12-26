# Rent Media Filter — Evidence

**Evidence ID:** G9-RENT-MEDIA-1.0  
**Status:** VALIDATED  
**Validation date:** 2026-12-26

## 1. Purpose

This evidence documents the URL-state behavior of Zillow's **3D tour** media filter on the Rent search route.

The evidence is based on captured Zillow source URLs and their decoded `searchQueryState` values. It records only the confirmed filter behavior.

## 2. Scope

- **Category:** Rent
- **Filter group:** Media
- **Filter:** 3D tour
- **URL-state key:** `3d`
- **Route:** `/homes/for_rent/`
- **Scenarios:** 2

## 3. Confirmed URL-State Behavior

| Scenario | URL-state behavior |
|---|---|
| 3D tour checked | `3d: {"value": true}` |
| 3D tour unchecked | `3d` is omitted |

The unchecked scenario does not contain `3d: {"value": false}`. The key is absent from the captured `filterState`.

Both source URLs contain a shared `fr` flag. This flag is excluded from the scoped Media evidence because it is outside this filter's scope.

## 4. Evidence Structure

```text
media/
├── README.md
├── generate_outputs.py
├── conftest.py
├── test_fixture.py
├── 3d-tour-checked/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
└── 3d-tour-unchecked/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

## 5. Output Schema

Each scenario uses the following structure:

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {}
}
```

The checked scenario contains the confirmed `3d` key. The unchecked scenario preserves the omission of that key.

## 6. Generator

`generate_outputs.py`:

1. Reads each captured source URL.
2. Validates HTTPS, Zillow hostname, route, and query string.
3. Uses the shared `url_state_adapter` to extract `searchQueryState`.
4. Scopes the result to the confirmed `3d` key.
5. Validates the extracted result against `expected_output.json`.
6. Writes `fixture/actual_output.json` atomically.
7. Refuses to overwrite existing actual outputs.

## 7. Validation

Commands:

```powershell
python -m py_compile .\generate_outputs.py .\conftest.py .\test_fixture.py
python -m pytest . -v
```

**Latest result:**

- 18 tests collected
- 16 passed
- 2 skipped
- 0 failed
- Python compilation successful

The skipped tests are scenario-specific checks that do not apply to the other scenario.

## 8. Evidence Limitations

The available captures establish only the checked and unchecked states documented above.

The following behaviors have not been established:

- Combinations with other Media filters.
- Dependencies or interactions with other filter groups.
- No-selection baseline behavior.
- Any route transition caused by the Media filter.
- Whether the omitted key represents a particular UI default beyond the captured unchecked scenario.

No assumptions are made about these behaviors.

## 9. Implementation Boundary

This evidence validates captured Zillow URL-state behavior only.

It does not authorize changes to:

- The shared URL-state adapter.
- The Rent application workflow.
- The Sale or Sold filter implementations.
- Other filter groups.

Any application integration should be handled separately after the relevant evidence and implementation scope are approved.
