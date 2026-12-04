# Sales Overview refinement

2 December 2026. Implemented all five findings from the Impeccable review while
preserving the existing logo palette, tactile surfaces, analytical definitions,
six-page navigation and native filters.

## Changes

| Before | After | Purpose |
| --- | --- | --- |
| KPI deltas repeated in a performance paragraph and multiple comparison captions | One comparison line and a compact Sales Analysis action | Let analysts reach the rankings sooner |
| Product/country plots start 100px apart; desktop cards have different heights | Shared 56px header, 300px plot, supporting-note and footer structure | Align peer information without forcing equal widths |
| Truncated product labels, stock codes consuming chart space, tiny phone plotting area | Wrapped desktop labels; phone ranked rows with names, codes and exact values | Keep five-item rankings readable and identifiable |
| Small country bars with values close to the axis | Fixed revenue/share text column beside an honest common-scale bar chart | Make smaller countries readable without distorting their bars |
| Full-width raised credit card and a passive excluded-line notice | Compact credit strip, direct credit-section focus and scoped review-record action | Connect each summary to its relevant evidence |
| Strong inset treatment on charts, disclosures and fields alike | Separate quieter Overview data-well token | Retain useful field boundaries and the navy revenue emphasis |

Historical-data context remains visible. The filename, full coverage dates and
last transaction are in the existing Dataset & methodology disclosure. Row count
and duplicate policy stay beside the filters. Source attribution and the
positive-sales/credit distinction remain available.

Native chart selection, data tables, keyboard record pickers and complete CSV
exports are retained. Product selection still uses stock-code identity rather
than display descriptions. Keyboard picker labels now include description and
code. Expanded data disclosures use the full card width.

The credit action captures the source/filter context and consumes that request
on the next script run. Empty/error/cancelled navigation cannot leave a stale
focus request for a later visit. The small local focus adapter uses immediate
scroll and heading focus after the destination is ready. Excluded-line review
clears obsolete chart context and selects only excluded/review records while
preserving dates, country, product and duplicate policy.

The first-load and measured rerun loading states remain, with updated Overview
placeholders. The startup skeleton keeps the brand text placeholder and branded
favicon behavior. No dependencies, data-processing formulas or source data changed.

## Verification

- **108 tests passed in 37.98s**, including new scope-preservation and stale-focus
  cases. One existing installed Starlette TestClient deprecation warning remains.
- A batched Chrome inspection and one layout confirmation covered 1920, 1536,
  1440, 768, 390 and 320px. Desktop cards are both **506px high**, with matched
  chart and footer positions. The credit strip is **93px** on desktop. Stacked
  phone cards size naturally. No page overflow, clipped metrics or overflowing
  ranking rows were observed at these widths.
- The phone view shows full product names, stock codes, exact amounts and country
  shares; hidden desktop plots do not occupy layout space. Native data sections
  and record pickers remain operable. Expanded product data occupies 606px of a
  668px card, including normal panel/disclosure padding.
- Revenue/Units switching retains the sales KPIs. Product record selection,
  full CSV download and Back navigation work; the observed download was 33,075
  bytes. Excluded-line review opens the correct transaction type. Credit details
  receive heading focus and are fully visible; a focused check verified this
  without assuming an arbitrary top offset near the end of the document.
- All six pages render and returning to Overview retains the observed workbook
  baseline: £1,509,496.33 revenue, 2,769 orders, £545.14 AOV and 754,507 units.
- The independent source reviewer identified phone-code disambiguation and stale
  focus cleanup before final verification; both were addressed. No browser page
  or console errors were recorded in the completed flow checks.

The screenshots were opened and inspected. This covers desktop Chrome and
emulated viewport widths, not physical touch-device or screen-reader testing.
The Impeccable engine remains unavailable; no deterministic detector or overlay
success is claimed. Existing project context, independent source review,
application tests and live browser evidence were used. No critique snapshot was
available to close. No commit, push or production deployment was performed.

- [Browser checks](evidence/overview-refinement/checks.json)
- [Credit focus check](evidence/overview-refinement/focus-check.json)
- [Desktop](evidence/overview-refinement/1536-top.png)
- [Product card](evidence/overview-refinement/1536-products.png)
- [Country card](evidence/overview-refinement/1536-countries.png)
- [Phone ranking](evidence/overview-refinement/390-products.png)
