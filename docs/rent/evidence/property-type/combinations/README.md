# Property Type Combinations Evidence

Each scenario folder holds a captured Zillow URL in `source_url.txt`.

## Scenarios

- `any__entire-place/source_url.txt`
- `houses__entire-place/source_url.txt`
- `apartments-condos__entire-place/source_url.txt`
- `townhomes__entire-place/source_url.txt`
- `any__any/source_url.txt`
- `houses__any/source_url.txt`
- `apartments-condos__any/source_url.txt`
- `townhomes__any/source_url.txt`
- `any__room-for-rent/source_url.txt`
- `houses__room-for-rent/source_url.txt`
- `apartments-condos__room-for-rent/source_url.txt`
- `townhomes__room-for-rent/source_url.txt`
# Rent Property Type Combinations — Evidence README

## 1. Purpose

This directory documents the observed Zillow Rent search URL behaviour when combining the two Property Type dimensions:

1. **Home Type** — Any, Houses, Apartments/Condos, and Townhomes.
2. **Space** — Any, Entire place, and Room for rent.

The purpose is to establish how individual and simultaneous Home Type selections interact with Space selections, including their effects on the resulting Zillow route and `searchQueryState`.

This evidence supports the implementation and testing of the Rent Property Type filters in Property Data Studio.

## 2. Scope

The evidence covers:

- All four Home Type states.
- All three Space states.
- Individual Home Type selections combined with each Space state.
- Multiple Home Type selections combined with each Space state.
- Pairwise Home Type selections.
- Simultaneous selection of all three specific Home Types.

Home Type selections are treated as a multi-select dimension. The evidence includes combinations containing two or three specific Home Types.

## 3. Directory Structure

```text
combinations/
├── README.md
├── single-home-type/
│   ├── any__any/
│   ├── any__entire-place/
│   ├── any__room-for-rent/
│   ├── houses__any/
│   ├── houses__entire-place/
│   ├── houses__room-for-rent/
│   ├── apartments-condos__any/
│   ├── apartments-condos__entire-place/
│   ├── apartments-condos__room-for-rent/
│   ├── townhomes__any/
│   ├── townhomes__entire-place/
│   └── townhomes__room-for-rent/
└── multiple-home-types/
    ├── houses-and-apartments-condos__any/
    ├── houses-and-apartments-condos__entire-place/
    ├── houses-and-apartments-condos__room-for-rent/
    ├── houses-and-townhomes__any/
    ├── houses-and-townhomes__entire-place/
    ├── houses-and-townhomes__room-for-rent/
    ├── apartments-condos-and-townhomes__any/
    ├── apartments-condos-and-townhomes__entire-place/
    ├── apartments-condos-and-townhomes__room-for-rent/
    ├── houses-apartments-condos-and-townhomes__any/
    ├── houses-apartments-condos-and-townhomes__entire-place/
    └── houses-apartments-condos-and-townhomes__room-for-rent/
```

Each scenario directory currently contains:

| File | Purpose |
|---|---|
| `source_url.txt` | Captures the Zillow URL observed for that combination. |

## 4. Scenario Inventory

### 4.1 Single Home Type × Space

This group contains 12 scenarios: four Home Type states, each tested with three Space states.

| Home Type | Any Space | Entire place | Room for rent |
|---|---|---|---|
| Any | `any__any` | `any__entire-place` | `any__room-for-rent` |
| Houses | `houses__any` | `houses__entire-place` | `houses__room-for-rent` |
| Apartments/Condos | `apartments-condos__any` | `apartments-condos__entire-place` | `apartments-condos__room-for-rent` |
| Townhomes | `townhomes__any` | `townhomes__entire-place` | `townhomes__room-for-rent` |

### 4.2 Multiple Home Types × Space

This group contains 12 scenarios: three possible pairs of specific Home Types and the selection of all three, each tested with all three Space states.

| Selected Home Types | Any Space | Entire place | Room for rent |
|---|---|---|---|
| Houses + Apartments/Condos | `houses-and-apartments-condos__any` | `houses-and-apartments-condos__entire-place` | `houses-and-apartments-condos__room-for-rent` |
| Houses + Townhomes | `houses-and-townhomes__any` | `houses-and-townhomes__entire-place` | `houses-and-townhomes__room-for-rent` |
| Apartments/Condos + Townhomes | `apartments-condos-and-townhomes__any` | `apartments-condos-and-townhomes__entire-place` | `apartments-condos-and-townhomes__room-for-rent` |
| Houses + Apartments/Condos + Townhomes | `houses-apartments-condos-and-townhomes__any` | `houses-apartments-condos-and-townhomes__entire-place` | `houses-apartments-condos-and-townhomes__room-for-rent` |

## 5. Evidence Summary

| Evidence group | Scenarios |
|---|---:|
| Single Home Type × Space | 12 |
| Multiple Home Types × Space | 12 |
| **Total** | **24** |

All 24 scenario directories have been established with their corresponding `source_url.txt` evidence files.

## 6. Observed URL Behaviour

The supplied source URLs demonstrate that Property Type combinations can affect both:

- The Zillow search route.
- The contents of `searchQueryState`, particularly `filterState`.

### 6.1 Route changes

The observed URLs include these route patterns:

| Route | Observed usage |
|---|---|
| `/homes/for_rent/` | Entire-place and some other Home Type/Space combinations |
| `/homes/for_rent/condo,apartment_duplex_type/` | Apartments/Condos with Entire place |
| `/rooms-for-rent/` | Any Space and Room for rent combinations |

The route must be treated as part of the expected result. Comparing only `filterState` is insufficient because different routes can represent different search contexts.

The route should be captured and compared exactly for each scenario rather than inferred from the selected Home Type alone.

### 6.2 Space-related state

The supplied URLs show recurring differences between Space selections:

- Entire place is associated with `filterState.fr={"value":true}` in the observed examples.
- Any Space and Room for rent examples can use the `/rooms-for-rent/` route.
- Room for rent examples include `filterState.r4re={"value":false}` and `filterState.r4r={"value":true}` in the observed examples.

These are observed URL-state relationships. The internal semantic meaning of each Zillow key should not be inferred from its name alone.

### 6.3 Home Type-related state

The supplied URLs show that Home Type combinations can produce different filter-state flags.

Observed keys include:

- `apco`
- `tow`
- `apa`
- `con`
- `sf`

The presence and values of these keys vary across individual and multiple Home Type selections.

The application should reproduce the observed state for each supported selection rather than assume that a multiple-selection state is simply the union of the corresponding individual states.

## 7. Important Evidence Considerations

### 7.1 Multiple selections must be tested independently

The evidence includes:

- Houses + Apartments/Condos.
- Houses + Townhomes.
- Apartments/Condos + Townhomes.
- Houses + Apartments/Condos + Townhomes.

All three specific Home Types can be selected simultaneously, according to the supplied observations.

Therefore, the all-three scenarios are valid evidence cases and must not be excluded from the supported combination inventory.

### 7.2 Unrelated filter state

The supplied multiple-Home-Type URLs contain:

```json
{
  "baths": {
    "min": 4
  }
}
```

This is unrelated to the Property Type combination being investigated.

Important handling:

- Preserve the original source URLs unchanged.
- Do not attribute the bathroom filter to Property Type.
- Exclude unrelated bathroom state when constructing isolated Property Type expected outputs.
- If testing state preservation, record unrelated filters separately from the Property Type assertions.

### 7.3 Geographic state

The supplied URLs contain geographic search parameters, including map-bound information.

These values can differ between URLs even when the Property Type selections are comparable.

For meaningful comparisons:

- Preserve the original URLs as source evidence.
- Compare normalized routes and relevant filter-state entries.
- Do not interpret geographic differences as Property Type behaviour.

### 7.4 Do not infer internal flag meanings

Zillow's internal filter keys should be treated as observed state identifiers.

Their meaning should be established through controlled comparisons, not guessed from abbreviations or key names.

## 8. Expected Evidence Comparison

For each scenario, future verification should capture the following:

| Field | Verification requirement |
|---|---|
| Scenario | Correct Home Type and Space combination |
| Source URL | Original observed URL |
| Route | Exact route extracted from the URL |
| `searchQueryState` | Successfully decoded JSON |
| `filterState` | Relevant Property Type and Space entries |
| Unrelated filters | Identified and excluded from isolated assertions |
| Expected output | Approved normalized route and state |
| Actual output | Result produced by the URL-state adapter |
| Comparison | Expected-versus-actual result |

The comparison should preserve meaningful distinctions such as:

- Missing key versus empty object.
- Boolean `true` versus Boolean `false`.
- Integer versus floating-point values.
- Route differences.
- Nested JSON structure.

## 9. Verification Status and Limitations

This directory currently provides source URL evidence.

It does not, by itself, establish that:

- All 24 URLs have been converted into `input.json` files.
- All 24 expected outputs have been prepared.
- All 24 actual adapter outputs have been generated.
- Automated combination tests have passed.
- The Property Type controls in the desktop application reproduce every observed combination.
- Live Zillow results have been independently verified.

The supplied URLs are the source observations for this evidence set. Any subsequent automated verification should document its own test results separately.

A successful offline URL-state adapter comparison verifies URL parsing and extracted state. It does not prove that the application UI constructs the correct state or that Zillow's live interface behaves identically.

## 10. Recommended Verification Sequence

1. Inventory all 24 source URLs.
2. Confirm that every source URL contains exactly one `searchQueryState`.
3. Extract and normalize the route and search state.
4. Separate Property Type-related state from unrelated filters.
5. Prepare expected outputs for all 24 scenarios.
6. Generate actual outputs using the URL-state adapter.
7. Compare expected and actual outputs.
8. Add automated combination tests.
9. Record application integration results separately.
10. Perform live UI verification where required and available.

## 11. Completion Criteria

The combination evidence can be considered fully verified when:

- All 24 source scenarios are accounted for.
- Every source URL has a corresponding input and expected output.
- Every actual output is generated through the intended adapter.
- Expected and actual routes match.
- Relevant Property Type and Space state matches.
- Unrelated filter state is not incorrectly attributed to Property Type.
- Automated tests cover all 24 scenarios.
- Test results and verification limitations are documented.
- Application-level and live UI verification are reported separately.

---

**Evidence principle:** The source URLs establish observed Zillow URL behaviour. Normalized expected outputs establish the comparison contract. Automated tests establish adapter-level correctness. Application integration and live UI tests establish progressively higher levels of verification.