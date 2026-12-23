# G7 GUI Verification Scope Proposal — Revision 1.0

**Project:** Property Data Studio — Zillow Filter Integration  
**Project Root:** `C:\upwork\zillow`  
**Artifact ID:** `G7-GUI-VERIFICATION-SCOPE-1.0`  
**Proposal Date:** 22 December 2026  
**Predecessor:** G6-FVCR-ZILLOW-GUI-FILTERS-1.0  
**Status:** PROPOSED — PENDING USER APPROVAL

## 1. Purpose

Define a controlled follow-on increment to manually verify the Zillow filter integration through the application's graphical user interface, identify and reproduce defects, investigate their causes, implement separately authorized corrections, and verify the resulting behavior.

G6 is formally closed. G7 is a separate increment and does not reopen G6.

## 2. Governing principles

1. Preserve the accepted G6 implementation as the starting baseline.
2. Do not modify G6 files during initial inspection or baseline verification.
3. Record actual GUI behavior rather than assuming that passing automated tests proves correct GUI behavior.
4. Distinguish observed defects, suspected causes, confirmed root causes, and verified fixes.
5. Every proposed source modification must have an identified target file, reason, expected behavior, and verification method.
6. No changes outside an approved G7 modification inventory.
7. Do not interact with Zillow in ways that bypass access controls, create misleading traffic, or violate applicable site restrictions.

## 3. Proposed scope

### G7-01 — Environment and baseline readiness

- Confirm the project root and application launch procedure.
- Inspect the current application environment and required dependencies.
- Confirm that the six G6 implementation targets are present.
- Capture current SHA-256 hashes for the six G6 targets and eight protected dependencies.
- Confirm that the G6 package archive and rollback backups remain preserved.
- Record application startup behavior and any existing errors.

**Expected result:** A documented, read-only G7 baseline.

### G7-02 — Manual GUI functional verification

Launch the application and manually exercise the filter interface.

Proposed checks:

- Search configuration screen opens correctly.
- Filter controls display their expected labels and defaults.
- Property type selections work.
- Minimum and maximum price controls accept valid values.
- Invalid or conflicting inputs are handled appropriately.
- Filter selections persist while navigating the relevant screens.
- Search execution uses the selected filter values.
- GUI feedback and error handling are understandable.
- Repeated changes do not produce inconsistent or stale values.

Capture screenshots or other appropriate evidence for each significant result.

### G7-03 — Search URL integration verification

For representative filter combinations:

- Inspect the generated search URL.
- Verify that selected property types are represented correctly.
- Verify minimum and maximum price parameters.
- Check preservation of existing search parameters where applicable.
- Verify initial-search and existing-search URL paths separately.
- Compare GUI selections with the resulting URL-builder behavior.

Do not assume that a visually correct control necessarily produces a correct search URL.

### G7-04 — Defect reproduction and debugging

For each observed defect:

1. Assign a unique defect identifier.
2. Record the affected screen and control.
3. Document exact reproduction steps.
4. Record expected and actual behavior.
5. Capture relevant logs, error messages, and screenshots.
6. Determine whether the issue is reproducible.
7. Investigate the likely root cause.
8. Identify the affected files and dependencies.

Classify findings as:

- Confirmed defect
- Intermittent defect
- Environment-related issue
- Existing limitation
- Not reproducible
- Enhancement request

Initial debugging is diagnostic only. It does not authorize source changes.

### G7-05 — Controlled remediation

When a defect requires a code correction:

- Prepare a proposed remediation inventory.
- Identify exact file paths and proposed changes.
- Explain why each change is necessary.
- Identify protected dependencies and potential regression risks.
- Define the required tests and expected outcomes.
- Obtain separate explicit implementation authorization.

Only after approval may the authorized files be modified.

### G7-06 — Regression and manual retesting

For approved corrections:

- Run relevant targeted automated tests.
- Run the full automated test suite if authorized.
- Repeat the failed GUI scenario.
- Verify that previously working GUI functions remain functional.
- Compare protected-file hashes against the G7 baseline.
- Capture final evidence and document any remaining defects.

### G7-07 — Final verification record

Prepare a G7 verification report containing:

- Scope and authorization references.
- Environment details.
- Manual test cases and results.
- Screenshots and relevant logs.
- Defect register and root-cause findings.
- Approved changes and their hashes.
- Automated regression results.
- Protected dependency integrity results.
- Unresolved limitations.
- Final acceptance recommendation.

## 4. Proposed modification boundaries

| Category | Proposed treatment |
|---|---|
| Six G6 implementation targets | Read-only during initial verification |
| Eight G6 protected dependencies | Read-only throughout G7 unless separately approved |
| New remediation targets | Not yet authorized |
| G6 implementation package | Preserve unchanged |
| G6 rollback backups | Preserve unchanged |
| G7 evidence and reports | May be created after appropriate authorization |

A remediation proposal must identify every intended modification before implementation begins.

No blanket authorization to modify the repository is requested.

## 5. Browser verification boundary

Manual GUI testing may begin with local application behavior.

Testing against live Zillow pages requires an explicit browser-verification authorization covering the intended actions.

The proposed browser checks should remain limited to ordinary, user-directed search navigation and observation. No automated scraping expansion, access-control bypass, or high-volume requests are included.

## 6. Exclusions

Unless separately approved, G7 does not include:

- Reopening or rewriting G6.
- Reapplying the G6 implementation package.
- Refactoring unrelated application components.
- Modifying protected dependencies.
- Expanding the feature set.
- Automated scraping or data extraction.
- Production deployment.
- Changes to unrelated application workflows.

## 7. Proposed execution gates

| Gate | Activity | Required decision |
|---|---|---|
| G7-01 | Scope approval | User approval |
| G7-02 | Read-only baseline inspection | Authorized by approved scope |
| G7-03 | Local manual GUI testing | Explicit testing authorization |
| G7-04 | Defect reproduction and diagnosis | Explicit debugging authorization |
| G7-05 | Remediation proposal | Review and approval |
| G7-06 | Source modifications and regression tests | Separate implementation and test authorization |
| G7-07 | Live Zillow browser verification | Separate explicit authorization |
| G7-08 | Final verification and sign-off | User acceptance |

The sequence may be adjusted if a defect or environment issue requires an earlier decision.

## 8. Acceptance criteria

G7 may be recommended for closure when:

1. All approved manual GUI test cases have recorded outcomes.
2. All identified defects have documented dispositions.
3. Approved remediation has been implemented and verified, where applicable.
4. Relevant automated regression tests pass.
5. Protected dependencies remain unchanged unless separately approved.
6. All unresolved issues and limitations are explicitly documented.
7. The final verification record is reviewed and accepted.

A failed test does not need to be hidden or worked around to achieve sign-off. Unresolved defects must remain visible in the final record.

## 9. Approval statement

Approval of this proposal establishes the G7 scope baseline only.

It does not automatically authorize source modifications, test execution, live Zillow browser interaction, or production deployment. Those activities require the applicable execution authorization described above.

**Requested decision:**

- APPROVE — establish G7 scope baseline.
- APPROVE WITH CONDITIONS — establish scope subject to stated amendments.
- REJECT — return for revision.

**Current status:** PENDING USER APPROVAL.

**Final governance principle:** G6 remains CLOSED. G7 will independently establish whether the implemented Zillow filter interface works correctly through manual GUI verification and, where separately authorized, controlled debugging and remediation.