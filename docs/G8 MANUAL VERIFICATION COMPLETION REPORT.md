# G8 MANUAL VERIFICATION COMPLETION REPORT
## Zillow Search Filters — Revision 1.0

**Artifact ID:** G8-MVR-ZILLOW-FILTERS-1.0  
**Date:** 22 December 2026  
**Status:** Submitted for formal user sign-off  
**Verification phase:** G8 — Manual Browser Verification  
**Governing scope:** G8-ZILLOW-FILTERS-MANUAL-VERIFICATION-SCOPE-1.0  
**Implementation baseline:** G7-ZILLOW-FILTERS-EXECUTION-COMPLETION-1.0  
**Approved implementation specification:** G6-IAR-ZILLOW-FILTERS-1.4

---

## 1. Executive Summary

Manual verification of the Zillow search-filter URL implementation has been completed against the approved G8 scope.

The verification covered:

- All 13 G8 checklist items.
- All eleven managed Zillow filter-state keys.
- Preservation of existing price and property-type selections.
- Policy B down-payment activation and clearing behavior.
- Browser-visible filter labels and selected control values.
- Combined-filter coexistence.

**Result: All 13 checklist items and both Policy B checks are assessed PASS against the supplied evidence.**

The evidence consists of generated Zillow URLs and browser observations supplied by the user during this conversation. The report does not claim independent access to, recording of, or capture of the user's browser session.

No source, test, or dependency modifications were authorized or performed during G8.

---

## 2. Scope and Authorization

G8 was authorized strictly as a read-only manual browser verification phase.

### Approved files

The following G7-approved files were the implementation baseline and remained read-only:

1. `workflows/search/zillow_url_builder.py`
2. `tests/test_search_filters_url.py`

### G8 restrictions

- No source-file modifications.
- No test-file modifications.
- No dependency modifications.
- No implementation changes.
- No bypassing bot checks, login restrictions, or Zillow interface controls.
- No expansion of the approved G8 verification scope.

**Scope compliance:** PASS, based on the work and evidence reported in this conversation.

---

## 3. Verification Results

| ID | Verification | Expected result | Assessment |
|---|---|---|---|
| G8-01 | Maximum HOA | $200/month displayed and encoded | PASS |
| G8-02 | Incomplete HOA data | Checkbox unchecked; `nohoa.value=false` | PASS |
| G8-03 | Parking | 2+ parking spots | PASS |
| G8-04 | Square feet | 1,500–3,000 sqft | PASS |
| G8-05 | Lot size | 7,500–10,890 | PASS |
| G8-06 | Year built | 2000–2020 | PASS |
| G8-07 | Down payment | $20,000 | PASS |
| G8-08 | Credit score | 720 and above | PASS |
| G8-09 | Travel mode | Walk | PASS |
| G8-10 | Time of day | Rush hour | PASS |
| G8-11 | Days on Zillow | 7 days | PASS |
| G8-12 | Combined filters | All managed filters coexist | PASS |
| G8-13 | Existing filters | Original price and property type preserved | PASS |

### 3.1 Individual verification evidence

**G8-01 — Maximum HOA**

- URL contains `hoa.max=200`.
- Browser-visible label: `$200/mo or less HOA fee`.
- Removal control was visible.

**G8-02 — Incomplete HOA data**

- URL contains `hoa.max=200`.
- URL contains `nohoa.value=false`.
- Browser-visible checkbox: `Include homes with incomplete HOA data`.
- Reported checkbox state: Unchecked.
- This matches the approved Revision 1.2 contract.

**G8-03 — Parking**

- URL contains `parks.min=2`.
- Browser-visible label: `2+ parking spots`.

**G8-04 — Square feet**

- URL contains `sqft.min=1500` and `sqft.max=3000`.
- Browser-visible label: `1,500 to 3,000 sqft`.

**G8-05 — Lot size**

- URL contains `lot.min=7500` and `lot.max=10890`.
- Browser-visible label: `7,500 to 1/4 acre lot size`.

**G8-06 — Year built**

- URL contains `built.min=2000` and `built.max=2020`.
- Browser-visible label: `Built between 2000 and 2020`.

**G8-07 — Down payment**

- URL contains `mcdp.value=20000`.
- Browser-visible selection: `Down Payment 20,000`.
- Original price bounds remain encoded.
- Top-level `listPriceActive=false`.

**G8-08 — Credit score**

- URL contains `mccs.value=CS720_AND_ABOVE`.
- Browser-visible selection: `Credit Score 720 & above`.

**G8-09 — Travel mode**

- URL contains `comMode.value=walking`.
- Browser-visible dropdown selection: `Walk`.

**G8-10 — Time of day**

- URL contains `comTime.value=rushHour`.
- Browser-visible dropdown selection: `Rush hour`.

**G8-11 — Days on Zillow**

- URL contains `doz.value="7"`.
- Browser-visible label: `Posted in last 1 week`.
- Browser-visible control value: `Time on Zillow 7 days`.

---

## 4. Combined Filter Verification — G8-12

The combined URL contains all eleven managed keys:

| Key | Encoded selection |
|---|---|
| `hoa` | Maximum 200 |
| `nohoa` | False |
| `parks` | Minimum 2 |
| `sqft` | 1,500–3,000 |
| `lot` | 7,500–10,890 |
| `built` | 2000–2020 |
| `mcdp` | 20,000 |
| `mccs` | CS720_AND_ABOVE |
| `comMode` | walking |
| `comTime` | rushHour |
| `doz` | 7 |

The combined URL also retains:

- `price.min=200000`
- `price.max=500000`
- `sf.value=true`
- Top-level `listPriceActive=false`

### Browser-visible combined observations

The user reported the following active filter labels:

- 1,500 to 3,000 sqft
- Built between 2000 and 2020
- 2+ parking spots
- $200/mo or less HOA fee
- Posted in last 1 week
- 7,500 to 1/4 acre lot size

The commute controls displayed:

- Travel mode: Walk
- Time of day: Rush hour
- Max. travel time: Any

Down payment and credit score were separately confirmed in G8-07 and G8-08.

**Assessment: PASS.** All managed keys coexist in the combined URL without overwriting the preserved price or property-type state. The combined browser observation visibly confirms the reported subset of filter labels, supplemented by the individual browser observations.

---

## 5. Existing Filter Preservation — G8-13

The clearing/default-state URL contains:

- `price.min=200000`
- `price.max=500000`
- `sf.value=true`

All eleven newly managed filter keys are absent.

Browser observations reported:

- Travel mode: Drive
- Time of day: Now
- Max. travel time: Any

This verifies preservation of the original price and single-family property-type state while clearing the newly managed filters and restoring the commute defaults.

**Assessment: PASS.**

---

## 6. Policy B Verification

Policy B requires price bounds and down-payment state to remain independent.

### 6.1 Policy B Check A — Down payment active

**Input selection:** $20,000 down payment.

Observed URL state:

- `filterState.price.min=200000`
- `filterState.price.max=500000`
- `filterState.mcdp.value=20000`
- Top-level `listPriceActive=false`

Browser-visible selection:

- Down Payment 20,000

The `listPriceActive` property is correctly located outside `filterState`.

**Assessment: PASS.**

### 6.2 Policy B Check B — Down payment cleared

Observed URL state:

- `filterState.price.min=200000`
- `filterState.price.max=500000`
- `mcdp` absent
- Top-level `listPriceActive=true`

The original price bounds remain intact after clearing down payment.

Browser observation also reported the original price range and default commute selections.

**Assessment: PASS for URL-state verification and reported browser observations.**

### 6.3 Policy B conclusion

Both transitions satisfy the approved contract:

| Condition | Down payment | `listPriceActive` | Price bounds |
|---|---|---|---|
| Active | $20,000 | false | Preserved |
| Cleared | Absent | true | Preserved |

**Policy B overall assessment: PASS.**

---

## 7. Evidence and Limitations

### Evidence provenance

The evidence used in this report was supplied by the user in the conversation and includes:

1. Complete generated Zillow URLs for G8-01 through G8-13.
2. Browser-visible filter labels.
3. Browser-visible checkbox state for G8-02.
4. Browser-visible dropdown selections for G8-09 and G8-10.
5. Browser-visible down-payment and credit-score selections.
6. Policy B active and cleared URL states.

### Evidence limitations

- The assistant did not independently operate or record the user's browser.
- Browser observations are recorded as user-reported evidence.
- No screenshots or separate browser recording artifacts are included in this report.
- PASS assessments are based on the supplied URL and browser observations, not independent reproduction.

### Inherited G7 integrity limitation

G7 was approved with a documented integrity limitation: historical pre-implementation SHA-256 hashes were unavailable for five existing test files. Their current sizes and timestamps were consistent with the recorded baseline, but exact historical hash-to-hash comparisons could not be completed.

G8 does not resolve or expand that G7 limitation.

---

## 8. Final G8 Assessment

| Area | Result |
|---|---|
| Individual filter URL states | PASS |
| Individual browser-visible selections | PASS |
| Incomplete HOA checkbox | PASS |
| Combined filter coexistence | PASS |
| Existing price preservation | PASS |
| Existing property-type preservation | PASS |
| Policy B Check A | PASS |
| Policy B Check B | PASS |
| G8 read-only scope compliance | PASS |

**Overall G8 recommendation: APPROVE.**

The evidence supports closing G8 manual verification, subject to the user's formal sign-off below.

---

## 9. Formal User Sign-Off

**Artifact:** G8-MVR-ZILLOW-FILTERS-1.0  
**Decision requested:** Formal acceptance of G8 manual verification completion.

Please select one decision and record any conditions.

### Proposed approval

I approve `G8-MVR-ZILLOW-FILTERS-1.0` as the completion record for the approved G8 manual browser verification scope.

I confirm that:

1. The G8-01 through G8-13 checklist assessments are accepted.
2. Policy B Check A and Check B are accepted.
3. User-supplied URLs and browser observations are accepted as the evidence basis.
4. The stated evidence limitations are acknowledged.
5. G8 is considered complete for its approved verification scope.
6. No source, test, or dependency modification is authorized by this approval.
7. Any subsequent implementation work requires its own explicit authorization.

**Decision:** PENDING USER APPROVAL

**User decision:** ______________________________

**Conditions/comments:** _________________________

**Approval date:** _______________________________

---

## 10. Post-Approval Boundary

If formally approved, this artifact closes G8 only.

It does not automatically authorize:

- Additional source changes.
- Test changes.
- Dependency changes.
- Zillow interface changes or new filter support.
- Additional implementation increments.
- Repository documentation placement or modifications.

Any subsequent work must proceed under a separately reviewed and explicitly approved governance artifact.

**End of report — G8-MVR-ZILLOW-FILTERS-1.0**