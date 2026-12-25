# Rent Property Type Combinations — Evidence README

## 1. Purpose

This directory documents the combined behaviour of Zillow's Rent Property Type filters.

The purpose of these tests is to establish how Zillow constructs its URL state when users combine:

- Home Type selections.
- Space selections.

Testing combinations is necessary because the resulting URL state cannot safely be assumed to equal the union of the individual filter states. Zillow may change the route, include or omit filter keys, or apply different values depending on the selected combination.

This evidence supports the implementation of the Rent Property Type filter in Property Data Studio.

## 2. Scope

The tests cover two independent dimensions.

### 2.1 Home Type

| Selection | Description |
|---|---|
| Any | No specific Home Type selected |
| Houses | Houses selected |
| Apartments/Condos | Apartments/Condos selected |
| Townhomes | Townhomes selected |
| Houses + Apartments/Condos | Two Home Types selected |
| Houses + Townhomes | Two Home Types selected |
| Apartments/Condos + Townhomes | Two Home Types selected |
| Houses + Apartments/Condos + Townhomes | All three specific Home Types selected |

The three specific Home Types can be selected simultaneously. The all-three selection is therefore included in the combination test plan.

### 2.2 Space

| Selection | Description |
|---|---|
| Any | Any available space type |
| Entire place | Entire property |
| Room for rent | Individual room |

## 3. Scenario inventory

The full planned evidence set contains **24 scenarios**.

| Group | Home Type states | Space states | Planned scenarios |
|---|---:|---:|---:|
| Single Home Type | 4 | 3 | 12 |
| Multiple Home Types | 4 | 3 | 12 |
| **Total** | **8** | **3** | **24** |

The multiple Home Type group consists of three pairwise selections and one all-three selection.

### 3.1 Directory structure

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
│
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

**Naming clarification:** `apartments-condos-and-townhomes` represents the pair Apartments/Condos + Townhomes. The all-three selection must include `houses` in its directory name to avoid ambiguity.

The directory tree above represents the intended structure. It must not be interpreted as confirmation that every directory or evidence file currently exists.

## 4. Evidence file requirements

Each completed scenario should contain:

```text
scenario-name/
├── source_url.txt
├── input.json
├── expected_output.json
└── fixture/
    └── actual_output.json
```

| File | Purpose |
|---|---|
| `source_url.txt` | Original Zillow URL observed for the scenario |
| `input.json` | Normalized input describing the selected Home Type and Space |
| `expected_output.json` | Expected route and relevant Property Type URL state |
| `fixture/actual_output.json` | Actual state extracted from the source URL using the URL-state adapter |

The original source URL must be preserved. Do not modify it to make it conform to an expected result.

If a scenario has only a source URL, it must be reported as source evidence only. It must not be counted as a completed expected-versus-actual verification.

## 5. Observed URL behaviour

The supplied Zillow URL observations show that Property Type combinations can affect both the route and the contents of `searchQueryState`.

### 5.1 Observed routes

The following routes have appeared in the supplied evidence:

| Route | Observed context |
|---|---|
| `/homes/for_rent/` | Rent listings, including some Entire place combinations |
| `/homes/for_rent/condo,apartment_duplex_type/` | Apartments/Condos + Entire place |
| `/rooms-for-rent/` | Room-related Space selections |

These are observed URL patterns, not a complete route specification for every combination.

### 5.2 Observed Space-related state

The supplied URLs contain the following keys:

| Key | Observed behaviour |
|---|---|
| `fr` | Appears in supplied Entire place URLs |
| `r4r` | Appears in supplied Any Space and Room for rent URLs |
| `r4re` | Appears in supplied Room for rent URLs with `false` |

Do not infer the complete meaning of these keys from their names alone. Preserve their observed values and compare them against the original source URLs.

### 5.3 Observed Home Type-related state

The supplied URLs contain the following keys:

- `apco`
- `tow`
- `apa`
- `con`
- `sf`

Their presence and values vary across the observed combinations.

The expected state must be derived from the corresponding source URL evidence. Do not construct multiple-selection expected states by simply merging the individual Home Type states.

## 6. Important observations and constraints

### 6.1 Multiple Home Type selections

Zillow supports selecting all three specific Home Types simultaneously:

- Houses
- Apartments/Condos
- Townhomes

The all-three selection is part of the planned evidence inventory and must not be excluded from testing.

### 6.2 Combination behaviour is not necessarily additive

A multiple-selection URL may differ from the combined contents of the individual-selection URLs.

For this reason:

- Compare each combination against its own source URL.
- Do not assume that selecting two or three Home Types produces a predictable union of individual filter flags.
- Do not infer missing values without evidence.
- Preserve absent keys as absent.

### 6.3 Unrelated filter state

Some supplied multiple-selection URLs contain an unrelated:

```json
{
  "baths": {
    "min": 4
  }
}
```

This is not part of the Property Type test.

The original source URL must remain unchanged, but unrelated filter state must be excluded from the isolated Property Type expected output and comparison.

### 6.4 Geographic state

The supplied URLs may contain different `mapBounds` values.

These differences should not automatically be treated as Property Type failures.

For isolated Property Type comparison:

- Compare the route.
- Compare relevant Property Type filter state.
- Exclude unrelated geographic state unless a test explicitly covers it.

## 7. Verification procedure

Each scenario should follow the same evidence process.

1. Open the corresponding Zillow Rent filter configuration.
2. Select the specified Home Type combination.
3. Select the specified Space option.
4. Record the resulting URL in `source_url.txt`.
5. Record the normalized selections in `input.json`.
6. Determine the expected route and relevant Property Type state in `expected_output.json`.
7. Run the URL-state adapter against the original source URL.
8. Save the extracted state in `fixture/actual_output.json`.
9. Compare expected and actual route/state.
10. Record the result and any limitations in the scenario evidence.

### Comparison rules

The comparison must:

- Verify the route separately from query-state values.
- Compare relevant Property Type keys.
- Preserve `false` values.
- Distinguish an absent key from an empty object or `null`.
- Preserve JSON value types.
- Exclude unrelated filters and geographic state from the isolated comparison.
- Avoid silently normalizing differences that could affect Zillow behaviour.

## 8. Verification boundaries

Different levels of verification must be reported separately.

| Verification level | What it establishes |
|---|---|
| Source URL observation | A URL was recorded for a particular selection |
| Expected-state definition | The expected route and relevant filter state were documented |
| URL-state adapter comparison | The adapter extracted state matching the expected evidence |
| Application integration | The application constructed the correct state from user selections |
| Live Zillow verification | The actual Zillow interface produced the expected result |

A successful URL-state adapter test does not establish application integration or live Zillow behaviour.

Likewise, the existence of a scenario directory does not establish that the scenario has been tested.

## 9. Current evidence status

The planned inventory contains 24 scenarios:

- 12 single Home Type × Space scenarios.
- 9 pairwise Home Type × Space scenarios.
- 3 all-three Home Type × Space scenarios.

The previously inspected repository directory listing showed the 12 single-selection scenarios and 9 pairwise scenarios. The three all-three scenario directories were not present in that inspected listing.

Therefore, the previously confirmed directory inventory was 21 scenarios, not 24.

The following work remains necessary before claiming the full evidence set is complete:

1. Confirm or create the three all-three scenario directories.
2. Confirm that every planned scenario contains `source_url.txt`.
3. Complete `input.json` and `expected_output.json` for each scenario.
4. Generate and validate `fixture/actual_output.json`.
5. Run the expected-versus-actual comparison.
6. Record the test results and verification limitations.

No total passing-test count is asserted in this README because a verified aggregate test result has not been established here.

## 10. Completion criteria

The Property Type combination evidence can be considered complete when:

- All 24 planned scenario directories exist.
- Every scenario has its original `source_url.txt`.
- Every scenario has a documented `input.json`.
- Every scenario has a reviewed `expected_output.json`.
- Every scenario has a corresponding adapter-generated `fixture/actual_output.json`.
- All expected-versus-actual comparisons have recorded results.
- Any failures or unobservable behaviours are explicitly documented.
- The evidence summary accurately reflects the repository inventory and test results.

## 11. Limitations

This evidence documents observed Zillow URL behaviour and offline URL-state extraction.

It does not, by itself, establish:

- That every combination has been independently observed in the live Zillow interface.
- That the application's Rent UI correctly constructs all combinations.
- That Zillow will preserve the same routes and query-state behaviour indefinitely.
- That unrelated filters, map state, or other search settings have been fully tested.

Future changes to Zillow's interface or URL structure may require the evidence to be captured and reviewed again.

---

**Evidence principle:** Record what Zillow actually produces, compare it against an independently documented expectation, and report only the verification level supported by the available evidence.
