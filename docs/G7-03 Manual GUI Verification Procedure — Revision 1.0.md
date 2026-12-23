# G7-03 Manual GUI Verification Procedure — Revision 1.0

**Project:** Property Data Studio — Zillow Filter Integration  
**Project Root:** `C:\upwork\zillow`  
**Artifact ID:** G7-MGVP-ZILLOW-GUI-1.0  
**Governing Scope:** G7-GUI-VERIFICATION-SCOPE-1.0 (Approved with Conditions)  
**Predecessor:** G6-FVCR-ZILLOW-GUI-FILTERS-1.0 (CLOSED)  
**Baseline Gate:** G7-02 (PASS, based on user-supplied evidence)  
**Preparation Date:** 22 December 2026  
**Status:** PREPARED — PENDING G7-03 EXECUTION AUTHORIZATION

## 1. Purpose

Define a repeatable manual procedure for verifying the integrated Zillow filter interface locally.

The procedure covers:

- Filter control presentation and interaction.
- Input boundaries and validation.
- Filter state handling.
- Initial-search and existing-search behavior.
- Policy B payload construction.
- Price and property-type separation.
- `listPriceActive` placement and semantics.
- Evidence capture and defect recording.

The procedure does not authorize code changes or live Zillow browser interaction.

## 2. Execution boundaries

### Permitted after separate Gate G7-03 authorization

- Launch the local application.
- Navigate its local GUI.
- Interact with the filter controls.
- Observe application feedback.
- Record generated values where exposed by the local application.
- Capture screenshots and local application logs.

### Not authorized by this procedure

- Source or test file modifications.
- Automated pytest execution.
- Live Zillow navigation or interaction.
- Production deployment.
- Remediation of discovered defects.

A defect may be diagnosed and documented, but implementation requires a separate approved remediation inventory.

## 3. Test execution conventions

Each test must receive one result:

- PASS — observed behavior matches the expected result.
- FAIL — observed behavior contradicts the expected result.
- BLOCKED — prerequisite or environment prevents execution.
- NOT TESTED — test has not been executed.

For each test, record:

1. Test ID.
2. Execution date and time.
3. Starting application state.
4. Actions performed.
5. Expected result.
6. Actual result.
7. PASS / FAIL / BLOCKED.
8. Screenshot or log evidence reference.
9. Defect ID, if applicable.

Do not mark a test PASS based solely on source-code inspection.

## 4. Manual test cases

### A. Application and filter interface

| Test ID | Test | Expected result |
|---|---|---|
| G7-03-001 | Launch local application | Application opens without an unhandled startup error. |
| G7-03-002 | Open search configuration | Search configuration interface is accessible. |
| G7-03-003 | Inspect filter controls | All expected controls and labels are visible and usable. |
| G7-03-004 | Inspect initial values | Defaults and blank states are consistent with the approved filter configuration. |
| G7-03-005 | Change multiple controls | Selected values remain visible and internally consistent. |
| G7-03-006 | Navigate away and return | Filter state behaves according to the intended application workflow. |
| G7-03-007 | Repeat filter changes | No stale or contradictory values appear. |

### B. Price and property type

| Test ID | Test | Expected result |
|---|---|---|
| G7-03-010 | Enter minimum price | Valid minimum is accepted and represented correctly. |
| G7-03-011 | Enter maximum price | Valid maximum is accepted and represented correctly. |
| G7-03-012 | Enter conflicting price range | Invalid or contradictory range is handled appropriately. |
| G7-03-013 | Change property type | Selected property type is reflected in the resulting filter state. |
| G7-03-014 | Clear price selection | Cleared price state is represented correctly, including `listPriceActive`. |
| G7-03-015 | Change property type and price together | Both remain separate from the additional filters object. |

### C. Additional integrated filter controls

| Test ID | Control | Manual test | Expected result |
|---|---|---|---|
| G7-03-020 | `max_hoa` | Test 0 and 2000, then an out-of-range value. | Boundary values are accepted; invalid values are rejected or handled according to validation rules. |
| G7-03-021 | `include_incomplete_hoa` | Toggle on and off. | Checkbox state is reflected accurately in filter state. |
| G7-03-022 | `parking_spots` | Test 1 and 4. | Both permitted boundary values are accepted. |
| G7-03-023 | `square_feet` | Test 500 and 7500. | Both permitted boundary values are accepted. |
| G7-03-024 | `lot_size` minimum | Select `Any` and `7500`. | Only the exact approved options are available and represented correctly. |
| G7-03-025 | `lot_size` maximum | Select `Any` and `10890`. | Only the exact approved options are available and represented correctly. |
| G7-03-026 | `year_built` | Test 1000 and 9999. | Both permitted boundary values are accepted. |
| G7-03-027 | `down_payment` | Test 0 and 10,000,000. | Both permitted boundary values are accepted. |
| G7-03-028 | `down_payment` untouched blank | Leave initially blank. | The field is omitted from the emitted filters object. |
| G7-03-029 | `down_payment` cleared | Set a value, then clear it. | The cleared value is represented as `None`, not confused with an untouched blank. |
| G7-03-030 | `credit_score` | Test all five supported codes individually. | Every supported code can be selected and is represented correctly. |
| G7-03-031 | `travel_mode` | Select `walking`. | The selected value is represented as `walking`. |
| G7-03-032 | `time_of_day` | Select rush hour. | The resulting value is `rushHour`. |
| G7-03-033 | `days_on_zillow` | Select the seven-day option. | The resulting value is the string `"7"`. |

### D. Policy B — payload verification

Policy B requires the following top-level structure:

    {
        "price": ...,
        "property_type": ...,
        "filters": ...
    }

| Test ID | Scenario | Expected result |
|---|---|---|
| G7-03-040 | Apply Filters with price and property type selected | Payload contains all three top-level keys. |
| G7-03-041 | View Zillow Results with price and property type selected | Same top-level payload structure is emitted. |
| G7-03-042 | Inspect `filters` contents | `price` and `property_type` are absent from `filters`. |
| G7-03-043 | Inspect active price state | `listPriceActive` is top-level and equals `false` when active. |
| G7-03-044 | Inspect cleared price state | `listPriceActive` is top-level and equals `true` when cleared. |
| G7-03-045 | Inspect multiple additional filters | All selected additional filter values remain in `filters`. |
| G7-03-046 | Inspect untouched blank down payment | No down-payment key is emitted in `filters`. |
| G7-03-047 | Inspect cleared active down payment | Down-payment key is represented as `None` according to the agreed payload contract. |
| G7-03-048 | Compare both actions | `Apply Filters` and `View Zillow Results` preserve the same payload contract. |

**Important:** The exact runtime payload must be observed through an available local diagnostic surface, such as application logs or an existing debug display. This procedure does not authorize adding instrumentation or modifying code to expose hidden values.

### E. Interaction and state consistency

| Test ID | Scenario | Expected result |
|---|---|---|
| G7-03-050 | Change one filter after selecting several others | Unchanged selections remain intact. |
| G7-03-051 | Clear one additional filter | Other filter values remain unchanged. |
| G7-03-052 | Switch between Apply Filters and View Zillow Results | No unexpected state loss or payload restructuring. |
| G7-03-053 | Repeat the same operation | No duplicate or stale state is introduced. |
| G7-03-054 | Exercise invalid inputs | Clear and predictable validation feedback is provided. |

## 5. Evidence requirements

For each test, capture evidence appropriate to the behavior:

- Screenshot of the relevant GUI state.
- Screenshot of validation feedback where applicable.
- Local application log excerpt where available.
- Observed payload or URL representation where exposed.
- Test execution record with timestamp.

Evidence filenames should follow:

    G7-03-TEST-ID_EVIDENCE-NUMBER_DESCRIPTION.png

Example:

    G7-03-020_E01_HOA_MINIMUM.png

Evidence must not contain passwords, authentication tokens, or unrelated private information.

## 6. Defect register

Use the following record for every failure or unexpected behavior.

| Field | Description |
|---|---|
| Defect ID | `G7-DEF-001`, `G7-DEF-002`, etc. |
| Related test | Test ID |
| Severity | Critical / High / Medium / Low |
| Description | Observable problem |
| Reproduction steps | Exact actions |
| Expected result | Approved behavior |
| Actual result | Observed behavior |
| Reproducibility | Consistent / Intermittent / Not reproducible |
| Evidence | Screenshot or log reference |
| Suspected cause | Initial hypothesis |
| Confirmed root cause | Only after sufficient diagnosis |
| Affected files | Known or suspected paths |
| Disposition | Open / Accepted limitation / Remediation proposed / Fixed / Retest passed |

No defect may be marked Fixed without approved remediation and successful retesting.

## 7. Completion criteria

Gate G7-03 may be reported complete when:

1. Every authorized test case has a recorded result.
2. All ten integrated filter-control groups have been examined.
3. Both Policy B actions have been checked.
4. Down-payment blank-versus-cleared behavior has been examined.
5. `listPriceActive` placement and values have been examined.
6. All failures have corresponding defect records.
7. Blocked and untested cases remain explicitly visible.
8. No unauthorized modifications or external browser interactions occurred.

A PASS recommendation is not mandatory if defects remain. The report must accurately reflect the observed state.

## 8. Execution authorization request

**Requested authorization:** Gate G7-03 — local manual GUI verification.

The requested permission would cover only:

- Starting the local application.
- Manually operating the approved GUI controls.
- Observing local application behavior.
- Capturing screenshots and existing diagnostic output.
- Recording test results and defects.

It would not authorize:

- Source modifications.
- Test modifications.
- Automated test execution.
- Live Zillow browser interaction.
- Remediation or deployment.

**Current status:** PREPARED — NOT EXECUTED.

**Approval required:** Explicit user authorization for Gate G7-03 before local GUI testing begins.