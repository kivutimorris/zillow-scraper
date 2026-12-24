
# F02 — Rent Bedrooms Evidence

## 1. Overview

F02 verifies Zillow Rent bedroom-filter URL-state handling.

The filter state key is `filterState.beds`.

Seven scenarios are represented:
- No bedroom filter selected (baseline).
- Studio+.
- 1+.
- 2+.
- 3+.
- 4+.
- 5+.

## 2. Expected URL-state mapping

| Scenario | Expected state |
|---|---|
| no-selection | `beds` absent |
| studio-plus | `beds` absent |
| 1-plus | `beds.min = 1` |
| 2-plus | `beds.min = 2` |
| 3-plus | `beds.min = 3` |
| 4-plus | `beds.min = 4` |
| 5-plus | `beds.min = 5` |

## 3. Important Studio+ observation

The supplied Studio+ Zillow URL does not contain
`filterState.beds`.

Therefore, the expected URL state for Studio+ is
an absent `beds` key.

The URL-state representation is identical to the
no-bedroom-filter baseline. This does not establish
that the two UI selections are identical.

## 4. Evidence sources

Each scenario uses:
- `input.json` — scenario configuration.
- `expected_output.json` — expected URL-state specification.
- `source_url.txt` — original Zillow URL.

Source URLs must be preserved exactly as supplied.
They must not be manually reconstructed or edited.

The no-bedroom-filter baseline URL remains pending
capture.

## 5. Comparison requirements

The tests must verify:

- Whether `filterState.beds` exists.
- Whether `beds.min` exists.
- The exact minimum value and its JSON type.
- The distinction between an absent key and an
  explicitly empty object.
- Any unexpected changes to other URL-state fields.

## 6. Verification boundaries

Offline URL parsing verifies the contents of the
supplied URLs. It does not prove that Zillow's live
interface selected or applied a filter.

Live browser verification must be reported separately.

## 7. Current status

- Seven scenario definitions: proposed.
- Five numeric minimum values: confirmed from supplied URLs.
- Studio+ absent `beds` state: confirmed from supplied URL.
- No-bedroom-filter baseline URL: pending.
- Fixture tests: not implemented.
- Live browser tests: not implemented.
