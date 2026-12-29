# Sale Listing Type — URL-State Evidence

**Evidence ID:** G8-SALE-LISTING-TYPE-1.0  
**Status:** Verified  
**Route:** `/homes/for_sale/`

## 1. Purpose

This evidence documents how Zillow serializes Sale listing-type selections into the `searchQueryState` URL parameter.

It verifies:
- The URL route remains `/homes/for_sale/`.
- Each listing-type scenario produces its observed filter-state representation.
- Omitted keys remain omitted rather than being converted to `false`, `null`, or empty objects.
- Explicit `false` and `true` values retain their Boolean types.
- The shared URL-state adapter reproduces the captured listing-type state.

## 2. Evidence scenarios

Seven scenarios were captured and tested:

| Scenario | Selected key | Observed serialization |
|---|---|---|
| Agent-listed | `fsba` | Omitted |
| Owner-posted | `fsbo` | Omitted |
| New construction | `nc` | Omitted |
| Foreclosures | `fore` | Omitted |
| Auctions | `auc` | Omitted |
| Pre-foreclosures | `pf` | `{"value": true}` |
| Foreclosed | `pmf` | `{"value": true}` |

For the five ordinary listing-type scenarios, the other ordinary listing-type keys are explicitly serialized as `{"value": false}`.

For the two special scenarios, all five ordinary keys are explicitly false, while the corresponding special key is explicitly true.

## 3. Listing-type key reference

| Key | Listing-type control |
|---|---|
| `fsba` | Agent-listed |
| `fsbo` | Owner-posted |
| `nc` | New construction |
| `fore` | Foreclosures |
| `auc` | Auctions |
| `pf` | Pre-foreclosures |
| `pmf` | Foreclosed |

The HTML control mapping was inspected separately. The captured source URLs and their decoded `searchQueryState` values are the serialization evidence.

## 4. Important serialization behavior

**Omission is not equivalent to explicit false.**

For example, the Agent-listed scenario contains:

```json
{
  "fsbo": {"value": false},
  "nc": {"value": false},
  "fore": {"value": false},
  "auc": {"value": false}
}
```

The `fsba` key is absent.

The implementation and future tests must preserve this distinction. Do not automatically insert an explicit false value for an omitted key.

The special listing types use explicit true values:

```json
{
  "pf": {"value": true}
}
```

and:

```json
{
  "pmf": {"value": true}
}
```

All values are JSON Booleans, not strings or integers.

## 5. Evidence directory

```text
listing-type/
├── create_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
├── agent-listed/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── owner-posted/
├── new-construction/
├── foreclosures/
├── pre-foreclosures/
├── auctions/
└── foreclosed/
```

Each scenario directory contains:
- `source_url.txt` — captured Zillow source URL.
- `expected_output.json` — independently defined expected route and listing-type state.
- `fixture/actual_output.json` — output extracted through the shared URL-state adapter.

## 6. Extraction and comparison

Actual outputs are generated using:

```python
from filter.functions.url_state_adapter import extract_search_query_state

state = extract_search_query_state(url)
```

The evidence generator extracts the listing-type keys and compares them against the expected scenario state.

The expected-output generator derives its expected values from the documented scenario definitions, independently of the shared adapter.

Existing populated outputs are protected from accidental overwrites unless an explicit overwrite option is supplied.

## 7. Test coverage

The pytest suite checks:

1. Source URL existence.
2. Zillow host and Sale route.
3. Exact listing-type state in captured source URLs.
4. Expected-output file existence.
5. Exact expected-output state.
6. Actual-output file existence.
7. Actual versus expected equality.
8. Exact listing-type state in actual outputs.
9. Omission of the selected key for ordinary listing types.
10. Boolean types for explicit false values.
11. Boolean types for special listing-type true values.

### Latest test result

```text
70 passed, 2 skipped in 0.56s
```

No test failures were reported.

## 8. Scope and implementation boundary

This document records observed Sale listing-type URL behavior.

It does not authorize changes to:
- Shared URL-state adapter behavior.
- Protected URL-builder or search-profile files.
- Other Sale filter implementations.
- Rent or Sold filter behavior.

Any future implementation should preserve the observed distinction between omitted keys and explicit Boolean values.

## 9. Conclusion

All seven Sale listing-type scenarios have captured source URLs, expected outputs, and adapter-generated actual outputs.

The expected and actual JSON outputs matched for all seven scenarios, and the test suite completed with 70 passed and 2 skipped.

**Evidence status: Verified.**