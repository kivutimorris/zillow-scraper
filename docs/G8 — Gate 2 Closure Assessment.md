# **G8 — Gate 2 Closure Assessment**

**ASSESSMENT: READY TO CLOSE**

**Artifact:** `G8-FILTER-ARCHITECTURE-INTEGRATION-SCOPE-1.0`\
**Gate:** G8-02 — Read-only dependency and test inventory\
**Assessment date:** 23 December 2026\
**Revision:** 1.0

## **1. Gate 2 objective**

Establish the existing repository structure, import conventions, URL-state handling, test coverage, integration dependencies and protected-file boundaries required to design the G8 implementation safely.

Gate 2 was an inspection and inventory activity. It did not authorize implementation.

## **2. Findings**

### **2.1 Proposed package and import conventions**

The approved conceptual architecture is:

```plaintext
filter/
├── functions/
├── sale/
├── rent/
└── sold/
```

G8's 13 filters belong individually under `filter/sale/`.

Existing application code uses root-relative Python imports. The new package design must account for that convention and avoid circular imports between filter modules, URL infrastructure and application views.

The package remains conceptual: no directories or modules have been created.

### **2.2 Existing integration boundaries**

| File                                     | Existing responsibility                                 | G8 treatment                  |
| ---------------------------------------- | ------------------------------------------------------- | ----------------------------- |
| `app/views/search_config_view.py`        | Collects and validates user-facing search configuration | Proposed integration          |
| `app/views/search_view.py`               | Orchestrates URL builders and browser navigation        | Proposed integration boundary |
| `app/main_window.py`                     | Connects application views and signals                  | Proposed integration          |
| `core/search_profile_manager.py`         | Profile persistence and property-type normalization     | Protected; unchanged          |
| `workflows/search/zillow_url_builder.py` | Existing Zillow URL construction                        | Protected; unchanged          |

The supplied source establishes that `SearchView` currently coordinates the existing builders. It does not establish that Sale/Rent/Sold mode selection already exists. Explicit mode context therefore remains a design requirement.

### **2.3 URL-state behavior**

The existing protected URL builder:

- Uses `parse_qsl(..., keep_blank_values=True)`.
- Requires exactly one `searchQueryState` parameter when decoding.
- Rejects duplicate `searchQueryState` parameters.
- Parses the value as JSON and requires an object.
- Serializes compact JSON using `separators=(",", ":")` and `ensure_ascii=False`.
- Removes existing `searchQueryState` pairs and appends the replacement at the end of the query string.

The proposed independent G8 URL adapter must preserve the established JSON serialization behavior while meeting the approved query-preservation requirement:

- Preserve unrelated query parameters, including duplicate keys, blank values and their relative order.
- Replace the single `searchQueryState` parameter in place.
- Reject duplicate `searchQueryState` parameters before mutation.
- Avoid modifying the protected URL builder.

### **2.4 Test inventory**

The following existing test files were confirmed:

| Test file                                   | Inventory finding                                      |
| ------------------------------------------- | ------------------------------------------------------ |
| `tests/test_search_config_filters.py`       | Existing UI/configuration tests                        |
| `tests/test_search_filters_url.py`          | Existing URL-state and legacy mapping tests            |
| `tests/test_search_filter_integration.py`   | Existing MainWindow signal and error-handling tests    |
| `tests/test_search_view_filters.py`         | Three SearchView orchestration and compatibility tests |
| `tests/test_extended_search_filters_url.py` | Confirmed absent; proposed new test file               |

The supplied `test_search_view_filters.py` source protects:

1. Price → property type → filters builder order.
2. Exactly one browser navigation for full filter application.
3. Continued use of the existing price builder.
4. Availability of the legacy `apply_price_filter()` method.

These behaviors must be considered in the Gate 3 contracts and subsequent regression strategy.

### **2.5 Test configuration**

The following six paths were checked and returned no files:

- `pyproject.toml`
- `pytest.ini`
- `setup.cfg`
- `tox.ini`
- `conftest.py`
- `tests/conftest.py`

Consequently, no pytest configuration or shared conftest behavior was established at those locations.

Existing tests use their own fixtures, environment setup and mocking. Gate 3 must avoid assuming a repository-wide fixture or import configuration that has not been found.

### **2.6 Protected boundaries**

The following remain protected:

- `workflows/search/zillow_url_builder.py`
- `core/search_profile_manager.py`
- G6 protected source, dependencies, tests and backups.
- Existing G6 URL-builder behavior and test expectations.

No proposed G8 design should require modifying those protected assets.

### **2.7 Test isolation and regression strategy**

The proposed implementation must distinguish:

- New G8 unit tests for individual filter modules.
- URL adapter tests for query preservation, duplicate-state rejection and explicit removal behavior.
- Integration tests for structured state assembly and Sale-mode context.
- Existing application regression tests.
- Protected G6 regression coverage, which must remain unchanged.

No test execution was part of this gate.

## **3. Outstanding design issues carried into Gate 3**

The following issues are not Gate 2 blockers. They are explicit Gate 3 design requirements.

**A. Explicit clearing semantics**

A fragment containing empty dictionaries cannot distinguish omission from an intentional request to remove existing state.

The contract must therefore support explicit removal fields:

```python
{
    "filter_state": {},
    "top_level": {},
    "clear_filter_state_keys": [],
    "clear_top_level_keys": [],
}
```

The actual contract must reject a key appearing in both a set operation and its corresponding clear operation.

**B. URL query preservation**

The new adapter must preserve unrelated query pairs and replace `searchQueryState` in place. Duplicate `searchQueryState` entries must be rejected before modification.

**C. F01 monthly-payment clearing**

Clearing the monthly-payment filter must explicitly remove `mcp` from `filterState`, rather than simply omitting it from a newly assembled fragment.

**D. SearchView integration**

The design must preserve builder order, one-navigation behavior and legacy compatibility, while defining how G8's new Sale filter modules are invoked.

**E. Mode isolation**

G8 applies to Sale/For Sale only. Rent and Sold are outside this implementation scope and remain gated by G9.

## **4. Gate 2 exit criteria**

| Exit criterion                                    | Assessment |
| ------------------------------------------------- | ---------- |
| Proposed package and import conventions inspected | Satisfied  |
| URL parsing and serialization inspected           | Satisfied  |
| Duplicate and blank query behavior inspected      | Satisfied  |
| Existing test inventory established               | Satisfied  |
| SearchView regression source reviewed             | Satisfied  |
| Missing proposed test file identified             | Satisfied  |
| Configuration-file presence checked               | Satisfied  |
| Protected-file boundaries documented              | Satisfied  |
| Regression and isolation requirements identified  | Satisfied  |
| No unauthorized source changes or test execution  | Satisfied  |

## **5. Formal closure decision**

GATE 2 — CLOSED

Gate 2 is assessed as complete. The read-only dependency and test inventory is sufficient to proceed to Gate 3 design.

**Closure limitations:** This assessment relies on the repository listings and source excerpts supplied during the conversation. It does not certify the entire repository, prove that no other dependencies exist, or constitute a fresh automated repository scan.

**Authorization boundary:** Gate 2 closure does not authorize file creation, modification, deletion, test execution, live Zillow verification or deployment.

# **G8 — Gate 3 Module-Contract Design**

**Artifact:** `G8-FILTER-MODULE-CONTRACTS-1.0`\
**Parent scope:** `G8-FILTER-ARCHITECTURE-INTEGRATION-SCOPE-1.0 Rev 1.0`\
**Revision:** 1.0 — Proposed design\
**Status:** Design for review; not implementation authorization\
**Scope:** Exactly 13 additional Zillow For Sale filters.

## **1. Gate 3 objective**

Define precise responsibilities, input contracts, output contracts, validation rules, state mappings and integration boundaries for the 13 G8 filter modules and shared infrastructure.

The design must:

- Keep each filter independently testable.
- Keep Sale, Rent and Sold separated.
- Preserve existing G6 functionality and protected files.
- Support both Zillow `filterState` and top-level `searchQueryState` properties.
- Distinguish omitted values from explicit clearing.
- Prevent one filter module from silently overwriting another module's state.
- Integrate through `SearchView` without breaking existing navigation behavior.

No implementation is included in this deliverable.

## **2. Proposed package structure**

```plaintext
filter/
├── __init__.py
├── functions/
│   ├── __init__.py
│   ├── filter_contract.py
│   ├── filter_state_merger.py
│   └── url_state_adapter.py
├── sale/
│   ├── __init__.py
│   ├── monthly_payment.py
│   ├── beds_baths.py
│   ├── listing_type.py
│   ├── listing_status.py
│   ├── tours.py
│   ├── parking.py
│   ├── basement.py
│   ├── single_story.py
│   ├── senior_55_plus.py
│   ├── amenities.py
│   ├── views.py
│   ├── commute.py
│   └── price_reduction.py
├── rent/
│   └── __init__.py
└── sold/
    └── __init__.py
```

The Rent and Sold directories are placeholders for architectural separation only. Their filter implementations are not part of G8.

### **Responsibilities**

| Layer               | Responsibility                                                          |
| ------------------- | ----------------------------------------------------------------------- |
| `filter/functions/` | Shared contracts, validation, state merging and URL-state handling      |
| `filter/sale/`      | Individual G8 For Sale filter modules                                   |
| `filter/rent/`      | Reserved for separately authorized Rent work                            |
| `filter/sold/`      | Reserved for separately authorized Sold work                            |
| `SearchConfigView`  | Collects user-facing values and produces application-level filter input |
| `SearchView`        | Coordinates the Sale filter modules and applies the resulting URL       |
| `MainWindow`        | Passes search-mode context and connects application signals             |

The individual Sale modules must not import or call `SearchView`, `MainWindow` or the protected URL builder.

## **3. Common module contract**

Every Sale filter module should expose one consistent public function:

```python
def build_filter_fragment(values: dict) -> dict:
    ...
```

The exact function name is proposed as the common interface for all 13 modules.

Each module receives only its own filter values, validates them, and returns a structured fragment. It must not mutate its input or shared state.

### **3.1 Structured return contract**

```python
{
    "filter_state": {},
    "top_level": {},
    "clear_filter_state_keys": [],
    "clear_top_level_keys": [],
}
```

| Field                     | Required type | Meaning                                                                  |
| ------------------------- | ------------- | ------------------------------------------------------------------------ |
| `filter_state`            | `dict`        | Zillow properties to add or update inside `searchQueryState.filterState` |
| `top_level`               | `dict`        | Zillow properties to add or update directly inside `searchQueryState`    |
| `clear_filter_state_keys` | `list[str]`   | Existing `filterState` keys to remove                                    |
| `clear_top_level_keys`    | `list[str]`   | Existing top-level keys to remove                                        |

All four fields must be present in every returned fragment, even when empty.

### **3.2 Omission versus clearing**

These operations are intentionally different:

- **Omission:** A module does not own or change a particular state key.
- **Set:** A module provides a new value for a key.
- **Clear:** A module explicitly requests removal of an existing key.

Example:

```python
# No change requested
{
    "filter_state": {},
    "top_level": {},
    "clear_filter_state_keys": [],
    "clear_top_level_keys": [],
}
```

```python
# Explicitly clear monthly payment
{
    "filter_state": {},
    "top_level": {},
    "clear_filter_state_keys": ["mcp"],
    "clear_top_level_keys": [],
}
```

### **3.3 Validation rules**

The shared contract validator must reject:

1. Missing contract fields.
2. Unexpected contract fields, unless a future contract revision explicitly permits them.
3. Incorrect field types.
4. Non-string removal keys.
5. Duplicate removal keys.
6. A key present in both a set dictionary and its corresponding removal list.
7. A fragment that attempts to set and clear the same state key.
8. Invalid JSON-compatible state values.
9. Unsupported or ambiguous filter inputs.

It must not silently repair malformed filter fragments.

## **4. Shared infrastructure module contracts**

### **4.1&#x20;**`filter/functions/filter_contract.py`

**Purpose:** Define and validate the common fragment contract.

Proposed public responsibilities:

- Validate the four required fields.
- Validate their types.
- Detect set/clear conflicts.
- Validate that returned state can be serialized as JSON.
- Return a normalized independent fragment without mutating the caller's data.

This module must not know individual Zillow filter mappings.

### **4.2&#x20;**`filter/functions/filter_state_merger.py`

**Purpose:** Merge independently generated filter fragments into one search-state update.

Proposed behavior:

1. Validate each fragment.
2. Merge `filter_state` dictionaries.
3. Merge `top_level` dictionaries.
4. Collect explicit removal requests.
5. Reject conflicting assignments between modules.
6. Reject set/clear conflicts across modules.
7. Return one validated aggregate fragment.

**Collision rule:** Two modules must not silently overwrite the same key. Even if they provide identical values, duplicate ownership should be rejected unless the contract explicitly declares that key as shared.

This is important for F10 Waterfront (`wat`) and F11 Water View (`watv`): they are distinct state properties and must remain separate.

### **4.3&#x20;**`filter/functions/url_state_adapter.py`

**Purpose:** Apply an aggregate fragment to an existing Zillow URL without changing unrelated URL parameters.

Proposed public interface:

```python
def apply_filter_fragment(url: str, fragment: dict) -> str:
    ...
```

Required algorithm:

1. Parse the URL with `urlsplit`.
2. Parse the query using `parse_qsl(..., keep_blank_values=True)`.
3. Count `searchQueryState` occurrences.
4. Reject the URL if there are zero or more than one occurrences.
5. Decode the single value as JSON.
6. Require the decoded state to be a JSON object.
7. Copy the existing state before applying changes.
8. Apply `filter_state` updates.
9. Apply `top_level` updates.
10. Apply explicit removal operations.
11. Serialize using compact JSON:

- `separators=(",", ":")`
- `ensure_ascii=False`

12. Encode the updated query with `urlencode`.
13. Replace the existing `searchQueryState` value at its original position.
14. Preserve the relative order, duplicate occurrences and blank values of unrelated query pairs.
15. Rebuild the URL using `urlunsplit`.

The adapter must not rewrite the URL path or remove unrelated parameters.

**Important distinction:** The protected builder appends its replacement `searchQueryState` pair to the end of the query. The new adapter is required to replace the existing pair in place. This is an intentional difference in the new independent infrastructure, not a reason to change the protected builder.

## **5. Individual Sale filter module contracts**

The following mappings are based on the captured G8 evidence. A distinction is maintained between observed state mappings and behaviors that still require verification.

### **F01 — Monthly Payment**

**Module:** `filter/sale/monthly_payment.py`

**Input:**

```python
{
    "min": 1000,
    "max": 2000,
}
```

**Observed Zillow state:**

```python
{
    "mcp": {
        "min": 1000,
        "max": 2000,
    }
}
```

**Contract:**

- Accept optional minimum and maximum monthly-payment values.
- Validate numeric values and reject negative values.
- Validate minimum does not exceed maximum when both are supplied.
- Emit `mcp` in `filter_state` when at least one bound is supplied.
- Emit `clear_filter_state_keys=["mcp"]` when the user explicitly clears the monthly-payment filter.
- Do not emit `usersSearchTerm` or `listPriceActive` based solely on their observed changes around the finance controls. Their ownership and semantics have not been sufficiently established.

### **F02 — Beds & Baths**

**Module:** `filter/sale/beds_baths.py`

**Input:**

```python
{
    "beds_min": 2,
    "beds_max": 5,
    "baths_min": 1.5,
    "baths_max": 3,
}
```

**Observed state properties:**

- `beds.min`
- `beds.max`
- `baths.min`
- `baths.max`

**Contract:**

- Support independent minimum and maximum values.
- Preserve decimal bathroom values such as `1.5`.
- Do not coerce decimal bathroom values to integers.
- Allow beds and baths to be independently omitted or cleared.
- Do not assume that clearing one field means clearing the entire `beds` or `baths` object. The exact nested-key clearing behavior must be explicitly defined and tested.

**Evidence limitation:** Captured mappings establish minimum-value behavior, but maximum-value and all clearing combinations are not independently verified.

### **F03 — Listing Type**

**Module:** `filter/sale/listing_type.py`

**Observed properties:**

| Option                | Zillow key | Observed state                          |
| --------------------- | ---------- | --------------------------------------- |
| For sale by owner     | `fsbo`     | Default/selected absent; excluded false |
| By agent              | `fsba`     | Default/selected absent; excluded false |
| New construction      | `nc`       | Default/selected absent; excluded false |
| Foreclosures          | `fore`     | Default/selected absent; excluded false |
| Auctions              | `auc`      | Default/selected absent; excluded false |
| Hide foreclosed       | `pmf`      | Selected true                           |
| Hide pre-foreclosures | `pf`       | Selected true                           |

**Contract:**

- Represent selected and excluded states explicitly.
- Preserve Zillow's observed Boolean semantics.
- Do not conflate the five listing categories with the two hidden-category controls.
- Do not assume that absence of a property is equivalent to an explicitly selected false value.

**Evidence limitation:** Clear behavior and actual result filtering were not independently verified.

### **F04 — Listing Status**

**Module:** `filter/sale/listing_status.py`

**Observed properties:**

| Option                   | Zillow key | Observed state                          |
| ------------------------ | ---------- | --------------------------------------- |
| Active                   | `lsact`    | Default/selected absent; excluded false |
| Coming Soon              | `lscmsn`   | Default/selected absent; excluded false |
| Zillow Preview           | `lszp`     | Default/selected absent; excluded false |
| Accepting backup offers  | `abo`      | `{"value": true}`                       |
| Pending & under contract | `pnd`      | `{"value": true}`                       |

**Contract:**

- Keep category selection and exclusion separate.
- Preserve nested `value` properties for the two observed status controls.
- Avoid manufacturing state for controls left at their default.
- Test individual and combined status selections.

**Evidence limitation:** The complete combined state and clear behavior remain unverified.

### **F05 — Tours**

**Module:** `filter/sale/tours.py`

**Observed properties:**

| Option     | State property     |
| ---------- | ------------------ |
| Open house | `open.value=true`  |
| 3D tour    | `3d.value=true`    |
| Showcase   | `shwcs.value=true` |

**Contract:**

- Allow independent Boolean selection of all three options.
- Preserve each option's nested `value` property.
- Support pairwise combinations.
- Do not emit a selected state for an unselected option unless the evidence establishes that Zillow requires explicit false values.

**Evidence limitation:** All-three and cleared-state captures are missing.

### **F06 — Garage/Parking**

**Module:** `filter/sale/parking.py`

**Observed properties:**

- Garage requirement: `gar.value=true`
- Parking minimum: `parks.min`

**Contract:**

- Treat garage requirement and parking-spot count as independent inputs.
- Permit garage-only, parking-only and combined states.
- Validate parking count as a non-negative integer.
- Clearing garage must not clear parking count.
- Clearing parking count must not clear garage requirement.

### **F07 — Basement**

**Module:** `filter/sale/basement.py`

**Observed properties:**

- Basement parent: `hbas.value=true`
- Finished basement: `basf.value=true`
- Unfinished basement: `basu.value=true`

**Contract:**

- Preserve the parent/child relationship in the input model.
- Finished and unfinished options must be independently represented.
- Do not automatically select the parent merely because a child option is supplied unless that behavior is explicitly specified by the approved input contract.
- Clearing the parent must have defined behavior for its child properties.
- Reject contradictory states rather than silently resolving them.

### **F08 — Single Story**

**Module:** `filter/sale/single_story.py`

**Observed property:**

```python
{"sto": {"value": True}}
```

**Contract:**

- Accept an explicit Boolean selection.
- Emit `sto.value=true` when enabled.
- Request explicit removal of `sto` when the filter is cleared.
- Do not emit an unnecessary false property for the default state.

### **F09 — 55+ Community**

**Module:** `filter/sale/senior_55_plus.py`

**Observed property:**

```python
{"55plus": {"value": "o"}}
```

for the observed "Only show" state.

Observed "Don't show" state:

```python
{"55plus": {"value": "e"}}
```

**Contract:**

- Represent the three UI states distinctly:
  - Include/default.
  - Don't show.
  - Only show.
- Map the latter two to their observed values.
- Clear the `55plus` property when returning to the default state.
- Reject unsupported values.

### **F10 — Popular Amenities**

**Module:** `filter/sale/amenities.py`

**Observed properties:**

| Option           | State property    |
| ---------------- | ----------------- |
| Air conditioning | `ac.value=true`   |
| Pool             | `pool.value=true` |
| Waterfront       | `wat.value=true`  |

**Contract:**

- Accept independent Boolean amenity selections.
- Support all observed combinations.
- Keep `wat` exclusively associated with the Waterfront amenity.
- Do not reuse the Water View key `watv`.

### **F11 — Views**

**Module:** `filter/sale/views.py`

**Observed properties:**

| Option   | State property     |
| -------- | ------------------ |
| City     | `cityv.value=true` |
| Mountain | `mouv.value=true`  |
| Park     | `parkv.value=true` |
| Water    | `watv.value=true`  |

**Contract:**

- Accept independent Boolean selections.
- Support all 15 observed non-empty combinations.
- Keep Water View (`watv`) separate from Waterfront (`wat`).
- Clearing views must remove the relevant view properties without affecting amenities.

### **F12 — Commute**

**Module:** `filter/sale/commute.py`

**Observed properties:**

| Input               | Zillow state                  |
| ------------------- | ----------------------------- |
| Destination         | `comDest.value`               |
| Latitude            | top-level `commuteLat`        |
| Longitude           | top-level `commuteLng`        |
| Drive               | Default mode; property absent |
| Transit             | `comMode="transit"`           |
| Walking             | `comMode="walking"`           |
| Biking              | `comMode="biking"`            |
| Now                 | Default time; property absent |
| Rush hour           | `comTime="rushHour"`          |
| Off-peak            | `comTime="offPeak"`           |
| Maximum travel time | `comMax.value`                |

Observed duration values include 15, 30, 45 and 60 minutes.

**Contract:**

- Destination text and coordinates must be handled as one logically connected selection.
- Coordinates must be numeric and validated for geographic ranges.
- A destination without valid coordinates must be rejected unless a separately approved input mode supports unresolved destinations.
- Drive and Now defaults should be represented by omission.
- Transit, walking, biking, rush-hour and off-peak should use the observed values.
- Travel duration must be validated against the supported options.
- Clearing the commute filter must explicitly clear all owned commute keys from both `filterState` and top-level state.
- Changing transport mode must not accidentally clear the destination or duration.

**Important evidence limitations:**

- The commute destination autocomplete endpoint was observed, but the underlying routing provider and polygon-generation algorithm remain unresolved.
- The observed `commuteDestinationAddress:null` has not been explained.
- Aggregate result-count differences do not establish individual property eligibility.
- A null `commutePolygonWkt` in page state does not prove that commute filtering is inactive.

The module must not attempt to reproduce Zillow's routing algorithm or claim a particular provider.

### **F13 — Price Reduction**

**Module:** `filter/sale/price_reduction.py`

**Observed property:**

```python
{"onlyPriceReduction": {"value": True}}
```

**Contract:**

- Emit the observed true state when enabled.
- Explicitly clear `onlyPriceReduction` when the user disables or clears the filter.
- Do not infer that a false value is required by Zillow.

**Evidence limitation:** Explicit uncheck and actual result filtering were not independently verified.

## **6. State ownership matrix**

This matrix defines the proposed ownership boundaries. It is important because multiple filters may contribute to the same overall `searchQueryState`.

| Module              | `filterState` ownership                          | Top-level ownership        |
| ------------------- | ------------------------------------------------ | -------------------------- |
| F01 Monthly Payment | `mcp`                                            | None confirmed             |
| F02 Beds & Baths    | `beds`, `baths`                                  | None                       |
| F03 Listing Type    | `fsbo`, `fsba`, `nc`, `fore`, `auc`, `pmf`, `pf` | None                       |
| F04 Listing Status  | `lsact`, `lscmsn`, `lszp`, `abo`, `pnd`          | None                       |
| F05 Tours           | `open`, `3d`, `shwcs`                            | None                       |
| F06 Parking         | `gar`, `parks`                                   | None                       |
| F07 Basement        | `hbas`, `basf`, `basu`                           | None                       |
| F08 Single Story    | `sto`                                            | None                       |
| F09 55+             | `55plus`                                         | None                       |
| F10 Amenities       | `ac`, `pool`, `wat`                              | None                       |
| F11 Views           | `cityv`, `mouv`, `parkv`, `watv`                 | None                       |
| F12 Commute         | `comDest`, `comMode`, `comTime`, `comMax`        | `commuteLat`, `commuteLng` |
| F13 Price Reduction | `onlyPriceReduction`                             | None                       |

**Ownership qualification:** This is a proposed module-ownership contract based on captured evidence. It is not a claim that every listed key's complete lifecycle, default state and clearing behavior has been independently verified.

## **7. SearchView integration contract**

`app/views/search_view.py` remains the proposed integration boundary.

### **7.1 Proposed processing sequence**

```plaintext
SearchConfigView
      |
      v
SearchView
      |
      v
Validate Sale mode
      |
      v
Existing price/property-type processing
      |
      v
13 independent Sale filter modules
      |
      v
Validate and merge fragments
      |
      v
URL state adapter
      |
      v
Final Zillow URL
      |
      v
One browser navigation
```

### **7.2 Mode context**

The proposed search request should carry an explicit mode:

```python
{
    "search_mode": "sale",
    "price": {},
    "property_type": "Houses",
    "filters": {},
}
```

For G8:

- Only `search_mode="sale"` is accepted by the new G8 integration.
- Missing or unsupported mode must not silently activate Sale filters.
- Rent and Sold must not be routed through the Sale modules.
- Existing callers must be assessed for compatibility before deciding whether mode is mandatory immediately or introduced through a controlled transition.

No profile schema modification is proposed. `SearchProfileManager` remains unchanged.

### **7.3 Existing behavior preservation**

The following existing behaviors are mandatory regression requirements:

1. Existing price builder behavior remains available.
2. Existing property-type builder behavior remains available.
3. Existing builder ordering is preserved unless a separately approved contract establishes a different sequence.
4. The legacy `apply_price_filter()` compatibility method remains available.
5. A complete filter application results in exactly one browser navigation.
6. The protected URL builder is not modified.

**Integration question for review:** The exact placement of the new adapter relative to the existing `build_filters_url()` call must be resolved without modifying that protected builder. The safest proposed approach is to keep the legacy processing intact and apply the independent G8 adapter to the resulting URL, but this must be checked against the existing `SearchView` implementation and actual URL ownership before implementation authorization.

## **8. Proposed test contracts**

Testing should be split by responsibility rather than placing all G8 behavior into one large test file.

| Proposed test file                          | Responsibilities                                                      |
| ------------------------------------------- | --------------------------------------------------------------------- |
| `tests/test_filter_contract.py`             | Contract validation, malformed fragments, set/clear conflicts         |
| `tests/test_filter_state_merger.py`         | Merging, ownership collisions, duplicate assignments                  |
| `tests/test_filter_url_state_adapter.py`    | URL preservation, state mutation, clearing, duplicate query rejection |
| `tests/test_sale_filter_modules.py`         | Individual module mappings and input validation                       |
| `tests/test_sale_filter_combinations.py`    | Cross-filter combinations and independent clearing                    |
| `tests/test_extended_search_filters_url.py` | End-to-end G8 state-to-URL mapping                                    |
| `tests/test_search_view_filters.py`         | Existing SearchView compatibility and one-navigation behavior         |
| `tests/test_search_filter_integration.py`   | MainWindow integration and mode context                               |
| `tests/test_search_config_filters.py`       | Existing configuration behavior and new input integration             |

The first six entries are proposed test files. Their creation is not authorized.

### **8.1 Mandatory URL adapter test cases**

At minimum:

- One existing `searchQueryState`.
- Duplicate unrelated query parameters.
- Unrelated blank query values.
- Query parameters before and after `searchQueryState`.
- Duplicate `searchQueryState` rejection.
- Missing `searchQueryState` rejection.
- Invalid JSON rejection.
- Non-object JSON rejection.
- Compact JSON output.
- Unicode preservation.
- Setting a filter property.
- Clearing a filter property.
- Setting and clearing different keys together.
- Set/clear conflict rejection.
- No mutation of the input URL or fragment.
- Preservation of unrelated URL components.

### **8.2 Regression protection**

The existing tests must retain their current purpose and expectations.

In particular, `test_search_view_filters.py` must continue to protect builder order, single navigation and legacy method availability.

No existing G6 tests should be rewritten to accommodate the new G8 architecture.

## **9. Open design decisions before Gate 3 closure**

The following items need explicit resolution before treating this design as a final implementation contract.

| ID  | Design question                                                       | Proposed resolution                                                            |
| --- | --------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| D01 | Are all modules required to return all four contract fields?          | Yes                                                                            |
| D02 | How should modules handle nested `beds`/`baths` property clearing?    | Define nested-key semantics before implementation                              |
| D03 | How should overlapping module ownership be handled?                   | Reject collisions                                                              |
| D04 | Should a module emit explicit false values?                           | Only where evidence establishes the requirement                                |
| D05 | How should missing Sale-mode context be handled for existing callers? | Define compatibility transition without silently treating missing mode as Sale |
| D06 | How should F12 destination clearing affect coordinates?               | Clear destination and both coordinates together                                |
| D07 | Should F12 preserve a destination when transport mode changes?        | Yes                                                                            |
| D08 | Should F01 own `usersSearchTerm` or `listPriceActive`?                | No, not without additional evidence                                            |
| D09 | Should the new adapter replace or modify the protected builder?       | Replace neither; remain independent                                            |
| D10 | Where should the new adapter run relative to existing builders?       | Resolve using the complete current SearchView source and URL-state ownership   |

## **10. Gate 3 acceptance criteria**

Gate 3 should only close when the following are resolved and approved:

- Common fragment contract accepted.
- Explicit clearing semantics accepted.
- Shared merge and collision behavior accepted.
- URL preservation and duplicate-state behavior accepted.
- All 13 module inputs and state mappings accepted.
- Evidence limitations explicitly retained.
- F02 nested clearing semantics resolved.
- F07 parent/child clearing semantics resolved.
- F12 destination and coordinate lifecycle resolved.
- SearchView adapter placement resolved.
- Sale-mode compatibility behavior resolved.
- Proposed test inventory and regression strategy accepted.
- Protected-file boundaries reaffirmed.

## **11. Authorization boundary**

NO IMPLEMENTATION AUTHORIZATION

This Gate 3 deliverable is a proposed architecture and contract specification only.

It does not authorize:

- Creating the `filter/` package or any module.
- Creating or modifying test files.
- Modifying `SearchView`, `SearchConfigView` or `MainWindow`.
- Modifying protected files.
- Running tests.
- Capturing additional Zillow evidence.
- Performing live Zillow verification.
- Packaging or deploying anything.

## **12. Requested review decision**

The next decision is whether to approve this module-contract design as the Gate 3 baseline, subject to resolving D02, D05, D09 and D10 and the other listed acceptance criteria.

**My recommendation:** Keep Gate 3 open until those four integration and state-lifecycle decisions are explicitly settled. That prevents us from approving module interfaces that later require breaking changes.

No implementation should begin from this draft.