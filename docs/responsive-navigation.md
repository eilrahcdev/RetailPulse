# Responsive RetailPulse navigation

The follow-up [wave/loading refinement](wave-loading.md) supersedes this
version's whole-view entrance and skeleton timings. The export and calculation
optimizations below remain active.

Refined 3 December 2026 using the installed Emil Animate, Choreograph, and
Animation Performance guidance. The existing ENERGY 2 / RHYTHM 2 / MOTION 2
direction and Anti Slop during mode remain in effect.

The first transition refinement hid streamed layout changes behind a frozen
outgoing view. That preserved continuity but withheld visible motion until the
destination finished. This version addresses the computation behind the wait
and the feedback at the user's click.

## Rendering work removed from navigation

- All seven CSV controls use Streamlit's native deferred-generation API. Opening
  a page no longer generates export bytes. The callable retains the table's
  selected population and existing formula-neutralization rules. Downloading
  uses `on_click="ignore"` and does not rerun the page.
- Sales Analysis computes the selected and aligned prior series once, then uses
  those same series for the chart and breakdown table.
- Metrics select the columns needed for their calculations before grouping or
  copying. The formulas, row classifications, date boundaries, distinct invoice
  counts, and credit separation remain unchanged.
- The startup middleware serves the shared stylesheet and three controllers
  once per document. `dashboard.py` no longer reinserts those assets on every
  rerun. The existing stylesheet is positioned after Emotion's initial style
  insertion point once, preserving the established layout and material styles.
- Destination readiness uses two painted frames with visible content checks,
  instead of a fixed DOM-quiet interval. The bounded recovery path remains for
  stopped scripts and components that cannot finish painting.

## Motion timeline

| Element | Role | Start | Duration | Treatment | Relationship |
| --- | --- | --- | --- | --- | --- |
| Outgoing view | Lead | Click | 180ms | 4px departure and opacity to 0.72 | Immediate response; one container carries its contents |
| Native navigation marker | Support | Selection | Existing 240ms | Transform | Reflects the selected destination |
| Destination label | State | Click | While loading | Static, polite announcement | Identifies actual pending work |
| Activity sweep | State | Click | 1200ms linear, at most three cycles | Transform and opacity | Stops as soon as the destination is ready |
| Destination view | Lead | Content ready | 220ms | Opacity 0.6 to 1; 8px desktop / 4px phone entrance | Runs alongside the outgoing fade |
| Outgoing cover | Support | Content ready | 160ms | Opacity to zero | Reveals the ready view without a queue |
| Individual charts, cards, labels and controls | Static | Carried by their view | None individually | No child entrances or count-ups | Keeps the data readable |

Direction follows the native navigation order and reverses for Back. The
existing ease-out curve is reused. Entry uses native Web Animations; departure,
cover fade, and the activity sweep use CSS. Only transform and opacity animate.
Everything on the destination is available as soon as reveal begins.

There is one pending frame. A subsequent request replaces the destination, and
interruption during the entrance copies the current visible pose before
cancelling the previous animation. Keyboard input, reduced motion, hiding the
document, disconnection, and resize retain their cleanup paths. Refresh keeps
the branded startup skeleton and favicon.

## Local measurements

Single warm AppTest profiles on the actual workbook, including profiler
overhead, recorded these total script times. These are local observations,
not guaranteed end-to-end browser timings. These profiles measure the calculation
and export changes; browser checks below also cover the later asset-loading
refinement.

| Page | Before | After |
| --- | ---: | ---: |
| Sales Analysis | 0.659s | 0.422s |
| Product Performance | 0.443s | 0.294s |
| Geographic Analysis | 0.412s | 0.274s |
| Data Explorer | 1.738s | 0.227s |
| Data Quality Center | 3.576s | 0.446s |
| Overview | 0.549s | 0.553s |

Overview's total preparation time was effectively unchanged in these samples;
its primary improvement is immediate feedback and a coordinated arrival.
Streamlit still computes and renders the requested page. Cold workbook loading
and first-use chart modules can take longer; the transition does not promise
instant data availability. CPU-throttled desktop checks do not establish
physical-phone or cross-browser frame rates.

## Verification

- **112 pytest tests passed**, including two export tests proving that page
  rendering does not call CSV generation and that a pending export keeps its
  population after filters change. Two middleware tests cover once-per-document
  asset tags, exact asset bytes/types, HEAD requests, base paths, and the asset
  allowlist. The installed Starlette TestClient still emits its existing
  deprecation warning.
- Chrome completed **18 page/viewport cases**, covering all six pages at 1440,
  390, and 320px, and **14 workflow checks**. Frames confirm outgoing movement
  during pending work and one 220ms destination entrance. Rapid switching,
  interruption, keyboard/reduced motion, a 4x CPU-throttled switch, record
  inspection, Back, credit focus, filtering/Reset, cancelled activation, and
  disconnection passed with no browser JavaScript errors.
- The four shared frontend resources were requested once each across the
  navigation suite. The header no longer contains reinjected controller scripts.
- **Six edge checks passed**, including preserved desktop/phone padding and
  card radius, stylesheet cascade priority, visible bounded activity feedback,
  live reduced-motion changes, resize cleanup, and refresh/favicon preservation.
  The diagnostic entrance was slowed to 800ms and paused for visual inspection;
  the shipped entrance remains 220ms.
- **All seven CSV controls downloaded successfully without a page rerun**:
  2,939 products, 23 countries, four period-comparison metrics, 30 daily buckets,
  one monthly-credit bucket, all 84,711 selected transaction lines, and all
  140,345 quality-evidence rows. The two large populations matched their rendered
  scope counts. Existing CSV headers and formula-neutralization remain intact.
- The main instance at **http://localhost:8501** was restarted for the middleware
  change. A fresh browser loaded the controller, switched to Sales Analysis and
  back, and retained **£1,509,496.33 / 2,769 / £545.14 / 754,507**, without
  browser JavaScript errors.
- JavaScript syntax, Python compilation, token JSON parsing, and Git whitespace
  checks passed. Existing data, native navigation, upload/recovery behavior,
  filters, analytical definitions, and sales/credit separation remain covered
  by the application tests.

Evidence: [server profiles](evidence/responsive-flow/server-profiles.json),
[workflow checks](evidence/responsive-flow/flows/checks.json),
[edge checks](evidence/responsive-flow/edges.json),
[download populations](evidence/responsive-flow/downloads.json),
[main-instance check](evidence/responsive-flow/main-smoke.json),
[desktop](evidence/responsive-flow/desktop.png),
[phone](evidence/responsive-flow/phone.png),
[pending feedback](evidence/responsive-flow/waiting.png),
[paused diagnostic entrance](evidence/responsive-flow/paused-entrance.png).

## Delivery gate

- **Hard Gate PASS:** 112 application tests; native keyboard, reduced-motion,
  loading/recovery, complete CSV, and base-path checks passed. Eighteen viewport
  cases have no page overflow. No new destinations, fabricated data, dependencies,
  or generated visual assets were added. The status label retains the existing
  muted-on-white treatment, calculated at 6.19:1 contrast.
- **Purpose Gate PASS:** immediate departure and activity acknowledge a real
  request; one view entrance conveys the destination. The timeline records each
  role. No card, graph, or number has its own decorative entrance.
- **Liveliness PASS:** inspected desktop and phone captures retain the navy
  revenue emphasis, logo-derived blue/cyan geometry, tactile controls, and
  established ENERGY 2 / RHYTHM 2 / MOTION 2 direction.
- **Craftsmanship and Quality Locks PASS:** 14 browser workflows, six edge checks,
  seven complete download checks, and the main-instance smoke check passed.
  Browser counts, full exports, and baseline metrics provide evidence; physical
  device frame rates and instant data availability are not claimed.
