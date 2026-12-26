# G9-RENT-POPULAR-AMENITIES-1.0 — Rent Popular Amenities Evidence

## Status

VALIDATED

- Scenarios: 3
- Captured source URLs: 3
- Generated actual outputs: 3
- Test result: 27 passed

## Scope

This evidence documents the individually captured Zillow Rent URL states for:

- In-unit laundry
- Must have A/C
- On-site parking

It records observed URL behavior only. It does not authorize changes to the shared URL-state adapter or application implementation.

## Observed filter keys

| Filter | URL-state key | Observed value |
| --- | --- | --- |
| In-unit laundry | `lau` | `{"value": true}` |
| Must have A/C | `ac` | `{"value": true}` |
| On-site parking | `parka` | `{"value": true}` |

The on-site parking key is `parka`, not `park`.

Only the key relevant to each scenario is included in its expected and actual `filter_state`. The shared Rent baseline key `fr` and unrelated URL-state keys are outside this evidence scope.

## Observed route behavior

All three captured individual scenarios use:

`/homes/for_rent/`

No combinations between these three options have been captured. Combination behavior, route transitions, dependencies, and conflicts are therefore NOT OBSERVABLE from this evidence.

No no-selection baseline or cleared-state behavior is asserted.

## Evidence structure

Each scenario directory contains:

- `source_url.txt` — captured Zillow source URL.
- `expected_output.json` — expected route and relevant filter state.
- `fixture/actual_output.json` — output extracted using the shared URL-state adapter.

The generator is `generate_outputs.py`. It extracts only the Popular amenities keys and preserves existing actual-output files rather than overwriting them.

## Reproduce actual outputs

From this directory:

```powershell
python .\generate_outputs.py
```
