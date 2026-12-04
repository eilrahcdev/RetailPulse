# Sales Overview and Sales Analysis

Implemented on 27 November 2026 to remove the repeated opening KPI row and
revenue chart from these two pages.

## Page responsibilities

| Surface | Contents |
| --- | --- |
| Sales Overview | Four existing KPIs; source-backed performance summary; top five invoice items; top five countries; compact recorded credits |
| Sales Analysis | Revenue/orders/AOV/units trend selector; equal-length prior-period comparison; grouped date breakdown and CSV; source-record drilldowns; existing credit details and exports |

Overview links open Sales Analysis, Product Performance, or Geographic Analysis
with the shared date, country, product, and duplicate filters retained. Full
product and geographic detail remains on the existing dedicated pages.

The three monthly bar charts have been replaced by one selectable trend and
its grouped table. Daily and weekly grouping are available for any selection;
monthly grouping is offered when the dates span more than one calendar month.
On first use, the default is daily for up to 31 days, weekly for 32-62 days,
and monthly for longer selections. An existing valid user choice is retained.
An unavailable monthly choice falls back when filters return to a single month.

## Analytical contract

- Existing positive-sales, order, unit, duplicate, and credit definitions remain.
- Summary sentences describe observed changes; they do not infer their causes.
- Comparison uses the immediately preceding equal number of calendar days with
  identical country, product, and duplicate policies.
- Incomplete prior coverage produces blank comparison values. A zero baseline
  produces an absolute change and no percentage.
- Daily, weekly, and monthly orders count distinct invoices inside each bucket.
  They are not sums of daily order counts. Bucket counts need not sum to the
  full-period distinct count if an invoice spans buckets.
- AOV is bucket revenue divided by distinct bucket orders. No-order buckets
  have a gap in the trend and a blank AOV in the export.
- Prior dates are shifted by the selection length before grouping, preserving
  the original aligned comparison behavior. The prior line is dashed.
- Weeks start Monday. Tables identify the actual selected dates and mark
  partial calendar buckets. Grouped exports contain every plotted bucket.
- Current-period chart points retain the matching positive-sales record view
  and full CSV export. Back restores filters, metric, grouping, and duplicate
  policy. A native selector provides keyboard access to the same records.
- Credits remain separate from positive sales. Observed sales less credits is
  a dataset subtotal, not reconciled accounting net revenue.

## Design guidance

Used the installed Impeccable plugin's simplification and craft-floor guidance
and UI UX Pro Max's local chart/UX reference searches. The Impeccable context
launcher was unavailable because its engine cache could not be created; the
existing DESIGN.md, MASTER.md, application, and supplied screenshots provided
the incumbent context. No new palette, font, asset, navigation system, hosted
site, or external dependency was introduced.

The existing raised/recessed materials, native controls, chart line styles,
focus treatment, and reduced-motion support remain. Trend controls stack on
phones. Wide analytical tables scroll inside their own boundary.

The local UX search did not return a verified match for progressive disclosure,
even after one narrower retry. The existing native expanders and Impeccable's
simplification guidance informed that choice. The chart search returned the
applicable Trend Over Time guidance: line charts, distinct prior-period line
styles, visible legends, and a data-table/keyboard alternative. Streamlit is not
among the skill's supported stacks, so no unrelated stack recipe was adopted.

## Verification

- Regression suite: 94 tests passed, including distinct-invoice aggregation,
  missing AOV, aligned comparison, zero baselines, page separation, filtered
  navigation, monthly fallback, credit-only selections, and drilldown Back.
- Python compile checks and `git diff --check` passed.
- Chrome checks passed at 1440px and 390px, including the original four KPI
  values, top-five rankings, filtered navigation, all four chart metrics,
  daily/weekly/monthly grouping, comparison/breakdown/record/credit downloads,
  and record drilldown Back. No browser page exceptions or console errors were
  observed. Viewport and metric-width checks found no page overflow or clipped
  metric values. Native keyboard focus and reduced-motion behavior were checked.
- Browser and workbook evidence is stored in [evidence/sales-pages](evidence/sales-pages/).
- Independent workbook groupbys reconciled all four daily metric series and
  their aligned previous-period values, 30 daily export rows, five weekly
  export rows, two October-November monthly rows, all comparison values and
  changes, and every source-row identifier in the 1,733-row 1 November sales
  drilldown export. Monthly recorded credits reconciled to GBP 47,740.08.
  See [reconciliation.json](evidence/sales-pages/reconciliation.json).

Screenshots: [Overview desktop](evidence/sales-pages/overview-desktop.png),
[Analysis desktop](evidence/sales-pages/analysis-desktop.png),
[Overview phone](evidence/sales-pages/overview-phone.png), and
[Analysis phone](evidence/sales-pages/analysis-phone.png).

Local QA scripts and full downloaded records are in `.venv/qa/sales-pages/`
and remain ignored. This change does not publish or deploy the application.
