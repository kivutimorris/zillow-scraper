# G9 Rent — Other Amenities Evidence

**Evidence ID:** G9-RENT-OTHER-AMENITIES-1.0  
**Status:** VALIDATED  
**Scope:** Zillow Rent search URL-state behavior for the Other Amenities filters.

## 1. Scope

This evidence records the URL state observed when each of the 11 Other Amenities options was selected individually.

Each scenario includes:

- `source_url.txt` — captured Zillow source URL.
- `expected_output.json` — independently defined expected route and filter state.
- `fixture/actual_output.json` — output generated using the URL-state adapter.

Offline pytest tests compare the expected and actual outputs.

This is an evidence and validation artifact only. It does not authorize changes to the application, shared URL-state adapter, or other filter implementations.

## 2. Captured scenarios

All 11 scenarios were captured individually.

| Scenario | Observed URL-state key(s) | Captured value |
|---|---|---|
| Basement | `hbas`, `basf`, `basu` | `true` for all three |
| Dishwasher | `dish` | `true` |
| Elevator | `eaa` | `true` |
| Fitness center | `fit` | `true` |
| Furnished | `fur` | `true` |
| Hardwood floors | `hrdwd` | `true` |
| High-speed internet | `hsia` | `true` |
| Outdoor space | `os` | `true` |
| Pool | `pool` | `true` |
| Utilities included | `uti` | `true` |
| Waterfront | `wat` | `true` |

Basement is represented by three independently observed enabled flags. All three are retained in its expected and actual filter state.

**Total:** 11 scenarios and 13 distinct URL-state keys.

Shared or unrelated URL-state fields, such as `fr`, are excluded from the scoped Other Amenities output.

## 3. Observed route behavior

All 11 captured scenarios use:

`/homes/for_rent/`

No route change was observed in these individual captures.

This finding applies only to the captured scenarios. It does not establish route behavior for combinations or other untested filter states.

## 4. Evidence structure

Each scenario directory contains:

```text
scenario-name/
├── source_url.txt
├── expected_output.json
└── fixture/
    └── actual_output.json
```

The category directory contains:

```text
other-amenities/
├── basement/
├── dishwasher/
├── elevator/
├── fitness-center/
├── furnished/
├── hardwood-floors/
├── high-speed-internet/
├── outdoor-space/
├── pool/
├── utilities-included/
├── waterfront/
├── conftest.py
├── generate_outputs.py
├── test_fixture.py
└── README.md
```

## 5. Regenerating actual outputs

Run from the `other-amenities` directory:

```powershell
python .\generate_outputs.py
```

The generator:

1. Discovers scenario directories containing `source_url.txt`.
2. Reads each captured source URL.
3. Extracts URL state using `filter.functions.url_state_adapter`.
4. Validates the Zillow host and expected Rent route.
5. Scopes the output to the supported Other Amenities keys.
6. Writes `fixture/actual_output.json` only when the output does not already exist.

Existing actual outputs are not overwritten automatically.

## 6. Running validation tests

Run from the `other-amenities` directory:

```powershell
python -m pytest . -v
```

The tests validate:

- Scenario discovery and fixture availability.
- Expected and actual output structure.
- Expected route.
- Exact scenario-specific URL-state keys.
- Captured enabled values.
- Basement's three-key representation.
- Exclusion of unrelated URL-state fields.
- Expected-versus-actual filter-state consistency.

## 7. Validation results

**Verified local test execution:**

| Validation item | Result |
|---|---:|
| Captured scenarios | 11 |
| Expected output files | 11 |
| Actual output files | 11 |
| Distinct URL-state keys | 13 |
| Tests collected | 99 |
| Tests passed | 99 |
| Tests failed | 0 |

**Test result:**

```text
99 passed in 2.46s
```

The result confirms that all currently defined offline fixture tests pass against the captured evidence.

## 8. Evidence limitations

The current evidence covers individual filter selections only.

The following behavior has not been established:

- Combinations of two or more Other Amenities filters.
- Default or no-selection URL state.
- Dependencies between Other Amenities options.
- Interactions with Popular Amenities or other Rent filters.
- Behavior under different geographic or listing contexts.
- Application-level UI or workflow behavior.

No conclusions should be drawn about these untested cases.

## 9. Implementation boundary

This evidence validates captured URL-state behavior. It does not authorize implementation changes.

The following remain outside this evidence scope:

- Shared URL-state adapter changes.
- Rent filter implementation changes.
- Sale or Sold filter changes.
- Search configuration UI changes.
- Scraping workflow changes.

Any implementation work requires a separate, explicitly approved scope based on the validated evidence.

## 10. Final status

**VALIDATED — G9-RENT-OTHER-AMENITIES-1.0**

- 11 individually captured scenarios.
- 13 observed URL-state keys.
- 11 expected output files.
- 11 adapter-generated actual output files.
- 99 offline tests passed.
- 0 test failures.

The Other Amenities individual-selection evidence is complete. Combination behavior and application implementation remain separate tasks.