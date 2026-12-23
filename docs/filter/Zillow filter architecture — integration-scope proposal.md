# Zillow filter architecture — integration-scope proposal

(Proposal for review) (Conceptual architecture approved)

**Proposed artifact:** `G8-FILTER-ARCHITECTURE-INTEGRATION-SCOPE-1.0`\
**Revision:** 1.0 — Draft\
**Purpose:** Resolve the outstanding architecture decisions and define the work required to integrate the independent filter package into the existing application.

This proposal keeps the existing G8 For Sale filter scope intact. It does not reopen G6, authorize changes to protected files, or bring G9 Rent/Sold implementation into G8.

## 1. Resolved architectural decisions

### Decision 1 — Search-mode ownership

The authoritative mode will be an explicit value in the search request context:

```python
{
    "search_mode": "sale",
    "price": {},
    "property_type": "Any",
    "filters": {}
}
```

- G8 integration will support `sale` only.
- The current application has no demonstrated mode selector, so this proposal does not introduce one.
- Existing G8 calls will use an explicit Sale context at the application boundary.
- Rent and Sold mode selection and behavior will be separately designed under G9.

### Decision 2 — Profile compatibility

- Existing profile JSON structure will remain unchanged in this increment.
- No mandatory `search_mode` field will be added to saved profiles.
- Existing profiles will continue to supply application-level settings.
- The active mode will belong to the search request, not be inferred from the profile name.
- Any future mode-specific profile persistence will require separate scope approval.

### Decision 3 — Filter ownership

- The 13 G8 filters will initially be owned by `filter/sale/`.
- `filter/functions/` will contain reusable validation, state-contract, and URL-state infrastructure.
- A helper will only move into shared ownership when there is demonstrated reuse and compatible behavior across modes.
- Similar labels in Sale, Rent, and Sold do not establish equivalent filter semantics.

### Decision 4 — Structured state contract

Every filter module will return a structured fragment:

```python
{
    "filter_state": {},
    "top_level": {}
}
```

Rules:

- `filter_state` contains only evidence-supported Zillow filter-state entries.
- `top_level` contains only evidence-supported top-level search-state entries.
- Modules must not silently overwrite another module's values.
- Conflicting assignments must produce a validation error.
- Unobserved or uncertain fields must not be invented.

For F01, `mcp` belongs in `filter_state`. `listPriceActive` is a candidate top-level field whose ownership and exact behavior must be confirmed against the accepted evidence. `usersSearchTerm` must not be emitted merely because it changed in a capture; its relationship to the monthly-payment control remains unproven.

### Decision 5 — URL integration

`SearchView` is the proposed integration boundary.

The new package will produce and validate state fragments. The integration layer will merge those fragments into the current Zillow search state and navigate to the resulting URL.

The existing `workflows/search/zillow_url_builder.py` will remain unchanged. Its existing public functions will not be modified to delegate to the new package.

If the integration cannot be achieved while preserving that constraint, work must stop for a separate architectural and authorization decision.

### Decision 6 — Migration sequence

The proposed migration sequence is:

1. Shared contract and validation infrastructure.
2. F01 Monthly Payment.
3. F02 Beds & Baths.
4. Remaining G8 filters, one filter family at a time.
5. Combined-filter integration and regression verification.

This sequence does not authorize implementation.

## 2. Proposed repository inventory

This is a proposed inventory, not an authorization to create or modify anything.

### A. New package files

```plaintext
filter/
├── __init__.py
├── functions/
│   ├── __init__.py
│   ├── validation.py
│   ├── state_contract.py
│   └── url_state_adapter.py
│
└── sale/
    ├── __init__.py
    ├── monthly_payment.py
    ├── beds_baths.py
    ├── listing_type.py
    ├── listing_status.py
    ├── tours.py
    ├── parking.py
    ├── basement.py
    ├── single_story.py
    ├── senior_55_plus.py
    ├── amenities.py
    ├── views.py
    ├── commute.py
    └── price_reduction.py
```

Responsibilities:

| Module                 | Responsibility                                   |
| ---------------------- | ------------------------------------------------ |
| `validation.py`        | Reusable input validation primitives             |
| `state_contract.py`    | Validate and merge structured state fragments    |
| `url_state_adapter.py` | Safely apply validated fragments to a Zillow URL |
| `monthly_payment.py`   | F01 mapping                                      |
| `beds_baths.py`        | F02 mapping                                      |
| `listing_type.py`      | F03 mapping                                      |
| `listing_status.py`    | F04 mapping                                      |
| `tours.py`             | F05 mapping                                      |
| `parking.py`           | F06 mapping                                      |
| `basement.py`          | F07 mapping                                      |
| `single_story.py`      | F08 mapping                                      |
| `senior_55_plus.py`    | F09 mapping                                      |
| `amenities.py`         | F10 mapping                                      |
| `views.py`             | F11 mapping                                      |
| `commute.py`           | F12 mapping                                      |
| `price_reduction.py`   | F13 mapping                                      |

### B. Existing application files proposed for modification

| File                              | Proposed change                                                 |
| --------------------------------- | --------------------------------------------------------------- |
| `app/views/search_config_view.py` | Collect the G8 filter values as application-level values        |
| `app/views/search_view.py`        | Integrate the new Sale filter translation and URL-state adapter |
| `app/main_window.py`              | Pass explicit Sale mode context into the search request         |

`core/search_profile_manager.py` remains read-only. It does not need to know Zillow's filter-state encoding.

### C. Existing URL builder

`workflows/search/zillow_url_builder.py` is explicitly **read-only** in this proposal.

Its current public functions, signatures, constants, and implementation must remain unchanged. Existing functions may be called where compatible, but the new integration must not depend on modifying that file.

### D. Proposed test inventory

New tests:

```plaintext
tests/
├── test_filter_state_contract.py
├── test_sale_filter_modules.py
└── test_sale_filter_integration.py
```

Existing G8 test files remain relevant:

- `tests/test_search_config_filters.py`
- `tests/test_search_filters_url.py`
- `tests/test_search_filter_integration.py`
- `tests/test_extended_search_filters_url.py`

Their exact modification requirements must be established through read-only test inventory and dependency review before implementation.

Existing G6 tests and protected test paths remain unchanged.

## 3. Scope boundaries

(Included in proposal)

- Integration of all 13 verified G8 Sale filter mappings.
- Structured `filter_state` and `top_level` contract.
- Input validation and conflict detection.
- URL parsing, state merging, and serialization in the new package.
- Application-level collection and passing of G8 filter values.
- Sale-only mode context.
- Automated tests for individual mappings, state merging, URL preservation, and integration.
- Regression checks for existing G6-compatible behavior.

(Excluded)

- Modifications to `workflows/search/zillow_url_builder.py`.
- Modifications to `core/search_profile_manager.py`.
- Changes to G6 accepted source or backups.
- Changes to protected G6 dependencies or tests.
- G7 layout repairs or GUI verification.
- Rent and Sold implementation.
- Zillow login, account, cookie, or authentication changes.
- Live Zillow browser verification.
- Deployment or release packaging.
- Any unsupported filter mappings or speculative top-level state.

## 4. Acceptance criteria

The proposed implementation must satisfy all of the following before acceptance:

| ID  | Acceptance requirement                                                                                                   |
| --- | ------------------------------------------------------------------------------------------------------------------------ |
| A01 | All 13 G8 filters have separately identifiable Sale modules.                                                             |
| A02 | Every module returns the agreed structured contract.                                                                     |
| A03 | Invalid input is rejected before URL mutation.                                                                           |
| A04 | Conflicting state assignments are detected rather than silently overwritten.                                             |
| A05 | Existing unrelated `filterState` entries are preserved.                                                                  |
| A06 | Existing unrelated top-level search-state fields are preserved.                                                          |
| A07 | URL parameters unrelated to `searchQueryState` are preserved.                                                            |
| A08 | Existing search paths and modes are not silently rewritten.                                                              |
| A09 | F01 correctly represents the observed monthly-payment mapping and clearing behavior.                                     |
| A10 | F02 preserves decimal bathroom values and supported minimum values.                                                      |
| A11 | F03–F13 follow the evidence-backed mappings and documented limitations.                                                  |
| A12 | The commute module validates destination, coordinates, mode, time, and duration consistently with the accepted evidence. |
| A13 | The integration explicitly identifies Sale mode.                                                                         |
| A14 | Existing profile files remain readable and compatible.                                                                   |
| A15 | Existing protected URL-builder behavior remains unchanged.                                                               |
| A16 | Existing G6 regression tests remain unaffected.                                                                          |
| A17 | New unit and integration tests pass.                                                                                     |
| A18 | No Rent/Sold behavior is introduced.                                                                                     |
| A19 | Unsupported or unverified behavior is documented rather than guessed.                                                    |
| A20 | Source changes, test results, and final hashes are recorded for review.                                                  |

Passing URL-state tests must not be presented as proof that Zillow actually filters returned properties correctly. Live result verification remains a separate authorization decision.

## 5. Implementation sequence, if later authorized

```plaintext
Gate 1 — Scope and inventory approval
          |
Gate 2 — Read-only dependency and test assessment
          |
Gate 3 — Detailed module contracts
          |
Gate 4 — Implementation authorization
          |
Gate 5 — Shared infrastructure
          |
Gate 6 — F01 and F02
          |
Gate 7 — F03–F13 incrementally
          |
Gate 8 — Application integration
          |
Gate 9 — Automated regression and acceptance
```

Each gate must be reviewed before proceeding to the next. Approval of this proposal alone would not authorize implementation.

## 6. Risks requiring explicit attention

1. **Protected builder conflict:** The new URL adapter must work without changing the existing builder. If this creates incompatible behavior, implementation must stop for a separate decision.
2. **State ownership:** `listPriceActive` and other top-level fields need clear module ownership and evidence-backed behavior.
3. **URL preservation:** The new adapter must avoid destroying unrelated query parameters or existing search-state values.
4. **Mode ambiguity:** The application currently has no demonstrated Sale/Rent/Sold selector. This proposal deliberately supports Sale only.
5. **Evidence limitations:** Several filters have verified state mappings but incomplete clearing or actual-result verification. Those limitations must remain visible in test documentation.

## 7. Formal approval requested

The following approval would establish the integration scope baseline only:

\# G8-FILTER-ARCHITECTURE-INTEGRATION-SCOPE-1.0\
\
\*\*Revision:\*\* 1.0  \
\*\*Status:\*\* Proposed for approval\
\
I approve the proposed independent Zillow filter architecture and the Sale-only integration scope described in this proposal, subject to the following conditions:\
\
1\. The 13 G8 filters remain individually mapped under \`filter/sale/\`.\
2\. Shared functionality is limited to genuinely reusable validation, structured-state handling, and URL-state infrastructure.\
3\. The structured return contract contains both \`filter_state\` and \`top_level\`.\
4\. \`SearchView\` is the proposed integration boundary.\
5\. \`app/views/search_config_view\.py\`, \`app/views/search_view\.py\`, and \`app/main_window\.py\` are included in the proposed application integration inventory.\
6\. \`workflows/search/zillow_url_builder.py\` and \`core/search_profile_manager.py\` remain unchanged.\
7\. Existing G6 protected source, dependencies, tests, and accepted backups remain unchanged.\
8\. Rent and Sold implementation remain outside G8 and gated behind G9.\
9\. Implementation, file creation, test execution, live verification, and deployment require their respective separate authorizations.\
\
This approval establishes an architectural and integration-scope baseline only. It does not constitute implementation authorization.\
\
\*\*Approval:\*\* \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\
\
\*\*Date:\*\* \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\

**Current status:** Draft prepared; awaiting your review. No files have been created or modified.

The next step after approval should be a read-only dependency and test inventory for the proposed new package and integration files, before requesting implementation authorization.