# Sale Basement Filter Evidence

**Evidence ID:** G8-SALE-BASEMENT-1.0  
**Category:** Sale  
**Filter:** Basement  
**Canonical route:** `/homes/for_sale/`

## 1. Purpose

This directory documents the observed Zillow Sale Basement filter URL-state behavior.

The evidence covers the unchecked state, Finished selection, Unfinished selection, and simultaneous Finished and Unfinished selections.

## 2. Evidence Structure

```text
basement/
├── create_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
├── unchecked/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
└── checked/
    ├── finished/
    │   ├── source_url.txt
    │   ├── expected_output.json
    │   └── fixture/
    │       └── actual_output.json
    ├── unfinished/
    │   ├── source_url.txt
    │   ├── expected_output.json
    │   └── fixture/
    │       └── actual_output.json
    └── checked-and-unchecked/
        ├── source_url.txt
        ├── expected_output.json
        └── fixture/
            └── actual_output.json
```

## 3. Observed URL-State Behavior

The Basement filter uses the following `filterState` keys:

| Key | Observed role |
|---|---|
| `hbas` | Parent Has basement state |
| `basf` | Finished selection |
| `basu` | Unfinished selection |

All observed selected values use:

```json
{"value": true}
```

### Scenario results

| Scenario | `hbas` | `basf` | `basu` |
|---|---|---|---|
| Unchecked | Omitted | Omitted | Omitted |
| Finished | `true` | `true` | Omitted |
| Unfinished | `true` | Omitted | `true` |
| Finished and Unfinished | `true` | `true` | `true` |

### Observations

1. When neither basement subcategory is selected, all three Basement-related keys are omitted.
2. Selecting Finished produces `hbas` and `basf`.
3. Selecting Unfinished produces `hbas` and `basu`.
4. Selecting both produces all three keys.
5. Unselected Basement keys are omitted rather than serialized as explicit `false` values.
6. All four scenarios retain the `/homes/for_sale/` route.

These findings describe the captured URL states. They do not claim undocumented internal Zillow semantics beyond the observed relationships.

## 4. Shared Search State

All four captured scenarios preserve the same geographic and general search state:

- `mapZoom`: `7`
- `usersSearchTerm`: empty string
- `sort.value`: `globalrelevanceex`
- `isMapVisible`: `true`
- `isListVisible`: `true`
- `listPriceActive`: `true`
- Identical `mapBounds`
- Identical Sale route

## 5. Expected and Actual Output Verification

Each scenario contains:

- `source_url.txt`: captured Zillow URL.
- `expected_output.json`: expected normalized URL-state output.
- `fixture/actual_output.json`: output generated through the shared URL-state adapter.

All four expected and actual JSON files were compared.

| Scenario | Expected bytes | Actual bytes | JSON match |
|---|---:|---:|---|
| Unchecked | 485 | 485 | PASS |
| Finished | 585 | 585 | PASS |
| Unfinished | 585 | 585 | PASS |
| Finished and Unfinished | 635 | 635 | PASS |

**Result: 4 of 4 JSON comparisons match.**

Matching JSON confirms that the shared adapter preserves the captured route and search-state structure, including the observed Basement keys and their omission.

## 6. Shared Adapter Integration

Actual outputs are generated using:

`filter/functions/url_state_adapter.py`

The generic URL-state adapter extracts the `searchQueryState` from the captured Zillow URLs.

No Basement-specific changes to the shared adapter are required by this evidence.

## 7. Automated Fixture Tests

Test file:

`test_fixture.py`

Command:

```powershell
python -B -m pytest .\test_fixture.py -v
```

Result:

```plaintext
44 passed in 0.31s
```

| Test result | Count |
|---|---:|
| Passed | 44 |
| Failed | 0 |

The fixture tests verify the source URL structure, Sale route, Basement state, expected output, actual output, and equality between expected and actual JSON.

## 8. Conclusion

The four captured Basement scenarios are represented consistently in the expected and actual JSON outputs.

The shared URL-state adapter successfully preserves the observed Basement filter state across all four fixtures.

The automated fixture suite passed all 44 tests.

**Evidence status:** Fixture verification passed.
'@

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText((Join-Path $PWD "README.md"), $readme + "`n", $utf8NoBom)
