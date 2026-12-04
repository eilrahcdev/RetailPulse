# RetailPulse loading states

Implemented 27 November 2026 against the current six-page dashboard, including
the separate Overview and Sales Analysis layouts.

## Behavior

- The initial HTTP document includes a light RetailPulse skeleton with a bounded shimmer before
  the frontend or Python dashboard starts, including with a dark browser
  preference. It hands over to the page-specific loading layout or ready app
  and keeps Streamlit's unrelated generic skeleton suppressed. See
  [the startup fix and verification](startup-appearance.md).
- A new or changed workbook gets the selected page's loading layout below its
  real title and sidebar. Filters, metrics, chart wells, tables, explanations,
  and actions occupy their normal groups. Sales Analysis and Data Explorer do
  not acquire an unrelated KPI row.
- Subsequent slow filter/result runs mask the existing results in place. Text bars follow
  measured text ranges, including wrapped lines. Charts and tables retain their
  actual bounding boxes. Data calculation and rendering continue normally.
- Page navigation retains one inert outgoing viewport and reveals the complete
  destination in one fade, rather than masking a changing mixture of two pages.
  See [page transitions](page-flow.md). Refresh continues to use the startup skeleton.
- Loading feedback appears after 100 ms. The timer controls presentation only;
  it never delays calculation or forces a minimum display time. Cached runs can
  finish without showing skeletons. Workbook-cache spinners are disabled to
  avoid competing indicators.
- Navigation, headings, filter controls, and result controls retain native
  behavior. A currently focused result is left available rather than made
  inert. Placeholder shapes cannot receive focus.
- One 900ms compositor wave runs at most three times while loading; keyboard
  and reduced-motion states use static placeholders. The skeleton retains
  the raised panels, recessed wells, navy revenue card, and existing palette.
  Streamlit's stale-element opacity is suppressed only during the skeleton
  state so it does not wash out these materials.
- Measurements are batched before DOM writes and limited to visible results;
  scrolling updates their coverage. Local workbook parsing can reuse the
  fingerprinted cache in `data/processed/workbook-cache`. See the current
  [wave/loading performance report](wave-loading.md).
- A polite live region announces loading. Pending values and graphical regions
  are temporarily hidden from assistive technology and made inert. Completion,
  handled errors, early stops, and connection loss restore the original state.

## Implementation

| File | Responsibility |
| --- | --- |
| `src/layout.py` | Shared column ratios, labels, chart/table dimensions, row heights, and static explanatory copy |
| `src/loading.py` | Data-free layouts for all six pages; native metric, segment, audit, and transaction-type geometry |
| `assets/loading.js` | One observer per document; delayed loading feedback, measured masks, resize handling, and cleanup |
| `assets/styles.css` | Shared loaded/skeleton material and responsive rules; static placeholder styling |
| `app.py` / `src/startup.py` | Serve early startup styling before the frontend loads |
| `dashboard.py` | Loading before workbook work; separate clear operation; stable workspace and results boundaries |

Keep the cold layout beside changes to the corresponding view. Reuse shared
dimensions and native controls rather than adding unrelated fixed-height
approximations. Cold placeholders use formatted, invisible measurement copy to
reserve wrapping space without displaying invented transactions or totals.

The loading slot is cleared separately before rendering the real workspace.
Replacing a long multi-element placeholder with a shorter container in the same
slot left trailing skeleton children in both Streamlit's test tree and browser;
the separate clear avoids that failure.

The frontend adapter is scoped to Streamlit 1.67.0's `stApp` script/connection
attributes and stable `data-testid` hooks. Recheck those hooks when upgrading
Streamlit. The result-mask adapter does not clone pages. The separate page-flow
adapter keeps an inert viewport copy only during navigation, with remapped SVG
IDs and copied canvases. Neither adapter changes session filters, interpolates
uploaded HTML, or modifies analytical values. Uploaded filenames are HTML-escaped.

## Verification

- `python -m pytest -q`: **101 passed**. Seven additional cases check removal
  of first-load placeholders on each page and recovery after workbook failure.
- Python compilation, JavaScript syntax, and `git diff --check` passed.
- Chrome covered all six pages at **1440, 768, and 390px**. No page overflow,
  clipped metric values, browser page errors, console errors, or retained
  placeholders were observed in those 18 cases. Phone cases used reduced motion.
- Fifteen result-update cases checked accessible hidden/inert masks, available
  filters, static presentation, cleanup, and unchanged measured component sizes.
  Quality Center's two audit scopes remain covered by the application tests.
- Cold-load bounds are recorded alongside loaded bounds. In the reference
  workbook, the measured group positions and widths match. The desktop overview
  country panel differs by 20px in height because its leading-country sentence
  is not known before loading; the taller product panel preserves the row's
  overall bounds. The desktop Explorer placeholder differs by 4px in height.
  These are recorded in the evidence rather than described as exact matches.
- Real invalid, valid, and empty file uploads checked error cleanup, recovery,
  filter/reset behavior, and a seven-record fixture CSV export.
- The sales-page interaction suite also passed: four chart metrics, daily,
  weekly and monthly grouping, comparison/breakdown/source-record downloads,
  drilldown Back, keyboard focus, and desktop/phone sidebar navigation.
  See [interaction checks](evidence/skeleton/flows/browser-checks.json).
- Controlled DOM lifecycle checks verified that a 60ms run does not flash,
  viewport changes keep bars inside their regions, and connection loss clears
  masks. These checks simulate the lifecycle attributes; delayed real workbook
  and filtering work separately exercised actual server-driven transitions.
- The normal muted text/canvas pairing was measured at **5.78:1** using the
  installed Anti-slop contrast checker. Placeholder bars are decorative;
  native disabled controls keep their disabled semantics.

Evidence: [geometry and loading checks](evidence/skeleton/checks.json),
[upload and lifecycle checks](evidence/skeleton/lifecycle.json),
[desktop cold load](evidence/skeleton/overview-1440-cold.png),
[desktop update](evidence/skeleton/overview-1440-warm.png),
[phone update](evidence/skeleton/overview-390-warm.png).

QA delays, browser harnesses, and fixture workbooks live only in ignored
`.venv/qa/skeleton/`. Production code has no artificial loading delay, preview
query parameter, or fixture fallback. The workbook and established calculations
are unchanged. This work does not deploy the app.

## Design delivery gate

- **Hard gate PASS:** executable regression checks, 18 responsive browser cases,
  and real upload/recovery/export checks support the loading implementation.
  No invented data, assets, or navigation destinations were introduced.
- **Purpose gate PASS:** existing raised/recessed treatments preserve analytical
  grouping; muted bars identify unavailable content without suggesting chart
  values. No new motion, font, accent, or decorative asset was added.
- **Liveliness PASS:** the established ENERGY 2 / RHYTHM 2 / MOTION 2 direction,
  revenue-first hierarchy, brand mark, and page-specific composition remain.
  The loading state itself is deliberately still.
- **Craft and accessibility PASS:** text-range and component-bound measurements,
  native controls, hidden/inert placeholders, polite announcements, cleanup,
  reduced motion, responsive checks, and measured readable-label contrast are
  backed by the checks above. The first-load measurement limits are explicit.

Used the installed [Impeccable plugin guidance](C:/Users/charlie/.codex/plugins/cache/openai-curated-remote/impeccable/4.3.1/skills/impeccable/SKILL.md),
[UI/UX Pro Max](../.agents/skills/ui-ux-pro-max/SKILL.md), and
[Anti-slop](C:/Users/charlie/.codex/plugins/cache/anti-slop/antislop/3.2.33/skills/antislop/SKILL.md),
including its UI, human/accessibility, and comment guidance. Impeccable's engine
could not initialize its cache; its written references and the current project
design context supplied the applicable guidance. No plugin installation or
external hosting change was needed.
