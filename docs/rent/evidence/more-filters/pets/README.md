# G9-RENT-PETS-1.0 — Rent Pets Filter Evidence

## Status

VALIDATED

- Scenarios: 8
- Tests: 72 passed
- Failures: 0
- Skipped: 0

## Scope

This evidence documents Zillow Rent URL-state behavior for the captured Pets filter scenarios:

- Small dogs
- Large dogs
- Cats allowed
- No pets allowed
- Small dogs + large dogs
- Small dogs + cats
- Large dogs + cats
- Small dogs + large dogs + cats

This is an evidence record of observed URL behavior. It does not authorize changes to the shared URL-state adapter or application implementation.

## Observed filter keys

| Filter | URL-state key | Observed value |
| --- | --- | --- |
| Small dogs | `sdog` | `{"value": true}` |
| Large dogs | `ldog` | `{"value": true}` |
| Cats allowed | `cat` | `{"value": true}` |
| No pets allowed | `np` | `{"value": true}` |

Only the keys relevant to the Pets filter are included in the expected and actual outputs. Unrelated URL-state keys are outside this evidence scope.

## Observed route behavior

Seven captured scenarios use:

`/homes/for_rent/`

The captured combination of all three pet-friendly options (`sdog`, `ldog`, and `cat`) uses:

`/pet-friendly/`

This special-route transition is established only for the captured three-option combination.

No captured scenario combines `np` with pet-friendly keys. Compatibility or conflict behavior between those options is therefore NOT OBSERVABLE from this evidence.

No no-selection baseline was captured. No default or cleared-state behavior is asserted.

## Evidence structure

Each scenario directory contains:

- `source_url.txt` — captured Zillow source URL.
- `expected_output.json` — expected route and relevant filter state.
- `fixture/actual_output.json` — output extracted using the shared URL-state adapter.

The generator is:

`generate_outputs.py`

It extracts the relevant Pets keys from each captured URL and preserves existing actual-output files rather than overwriting them.

## Reproduce actual outputs

From this directory:

```powershell
python .\generate_outputs.py
```
