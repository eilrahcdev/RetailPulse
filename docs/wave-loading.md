# RetailPulse wave loading and motion

The page section wave described below was replaced on 4 December 2026 by the
[waterdrop transition](waterdrop-transition.md). Skeleton and data-loading
optimizations in this record continue to apply.

Refined 3 December 2026 using the newly installed GSAP core, timeline, and
performance skills alongside Emil's choreography and animation-performance
guidance. Their relevant principles are short overlapping beats, batched
geometry reads, transform/opacity animation, visible-only work, and explicit
cleanup. The existing CSS/Web Animations engines express this small timeline;
no animation runtime or dependency was added.

The established brand and ENERGY 2 / RHYTHM 2 / MOTION 2 direction continue.
Anti Slop remains in the owner's selected during mode.

## Wave and handoff

| Surface | Start | Duration | Motion and purpose |
| --- | --- | --- | --- |
| Startup skeleton | Initial document paint | 900ms per pass, at most three | One moving sheen identifies loading |
| Workbook/filter skeleton | After 100ms of actual work | Same bounded sheen | One clipped compositor layer covers the visible loading surface |
| Outgoing page | Navigation click | 120ms | Existing 4px departure and softening acknowledge the request |
| Header | Destination ready | 180ms at 0ms | Leads the requested section wave |
| Filters | Destination ready | 170ms at 22ms | Overlaps the header |
| Results | Destination ready | 160ms at 36ms | Completes the wave at 196ms |
| Outgoing cover | Destination ready | 100ms | Fades alongside the section wave |

The three page sections are non-nested. Individual cards, chart marks, and
table rows have no entrance sequence. The existing ease-out and navigation
direction are reused, with 2-4px travel. There is no minimum skeleton display
time and no wait for a shimmer cycle to finish. Destination controls become
available when reveal starts. Keyboard use and reduced-motion preferences
retain static skeletons and immediate page handoffs.

Rapid requests replace the pending destination. Interruption copies the current
visible poses, and completion callbacks are scoped to their own handoff so an
old animation cannot clear a newer request. Shimmer layers are removed on
completion, disconnect, visibility changes, or reduced-motion/keyboard input.

## Work removed from loading

The previous mask builder alternated geometry reads with DOM changes for each
value. The new builder measures all visible text ranges and boxes first, then
applies changes in one write phase. Unchanged masks are reused, offscreen masks
are released, and passive scroll/resize handling updates coverage. A single
moving layer provides the shimmer instead of an animation per placeholder.

Local Excel parsing now has an optional cache in the already-ignored
`data/processed/workbook-cache` directory. Its key includes source path, size,
modification time, pandas version, and parser/cache code. Writes replace the
cache file atomically. A corrupt or unwritable cache falls back to reading the
workbook. Mixed object cells are tagged as JSON inside Parquet so source cell
types are retained without executable serialization.

The original workbook remains required and unchanged. Upload bytes are never
written to this cache. The first import, a changed workbook, or changed parser
code still requires Excel parsing. Streamlit's prepared-data cache remains in
place for warm reruns. Deleting the generated cache directory forces a fresh
local parse on the next uncached load.

## Observed local timings

| Check | Before | After |
| --- | ---: | ---: |
| Warm skeleton presentation | 545.9ms | 135.4ms |
| Layout passes during presentation | 23 | 3 |
| Style recalculations | 25 | 5 |
| Style recalculation time | 336.6ms | 21.4ms |
| Raw workbook parse | 37.63s from Excel | 1.79s from the parsed cache |

The mask measurements used the same desktop Overview and an isolated loading
lifecycle. The new count is 16 visible masks; the old builder created 24,
including offscreen content. Workbook comparison covered all 541,909 rows and
eight columns with identical values and pandas dtypes. The first workbook read
includes building the reusable cache. These are local samples,
not guaranteed whole-app load times or physical-device frame-rate measurements.

## Verification

- **118 pytest tests passed**, including six parsed-cache cases: round-trip
  values/types, source edits, mixed cell types, corruption recovery, upload
  non-persistence, and an unwritable cache. The installed Starlette TestClient
  still emits its existing deprecation warning.
- Chrome passed **18 page/viewport cases and 14 workflows** across all six pages
  at 1440, 390, and 320px. The recorded page animations use the three expected
  beats at 0/22/36ms and end by 196ms. Rapid requests, interruption, keyboard,
  reduced motion, CPU throttling, filtering, record inspection, Back, credit
  focus, cancelled activation, and disconnection passed without browser
  JavaScript errors or horizontal page overflow.
- **Five additional wave/lifecycle checks passed**. Startup was inspected on
  desktop and phone, with light and dark browser preferences. The loading wave
  moves, reduced motion disables it, the background remains light, the startup
  handoff completes, and the RetailPulse favicon remains intact. WebSocket
  connection was held only to inspect the initial loading presentation.
- Warm loading has one 900ms wave with three passes, and pending values retain
  their hidden/inert accessibility state. Scroll coverage, phone reflow,
  unclipped bars, keyboard focus, disconnect cleanup, and a live reduced-motion
  change during the page wave passed. The diagnostic section wave was slowed
  and paused for inspection; production durations remain 180/170/160ms.
- On the main instance, **all seven complete CSV downloads passed** with no
  page rerun: 2,939 products, 23 countries, four comparison metrics, 30 daily
  buckets, one monthly-credit bucket, 84,711 selected transaction lines, and
  140,345 quality-evidence rows. The large exports matched their rendered
  population counts.
- The restarted main instance at **http://localhost:8501** loaded the updated
  controller, switched to Sales Analysis and back, and preserved the four
  baseline values: **£1,509,496.33 / 2,769 / £545.14 / 754,507**. Python
  compilation, JavaScript syntax, token JSON parsing, and Git whitespace checks
  passed. The generated workbook cache is ignored by Git.

Evidence: [mask baseline](evidence/wave-motion/masks-before.json),
[batched masks](evidence/wave-motion/masks-after.json),
[workbook cache](evidence/wave-motion/workbook-cache.json),
[navigation workflows](evidence/wave-motion/flows/checks.json),
[wave/lifecycle checks](evidence/wave-motion/edges.json),
[main-instance check](evidence/wave-motion/main-smoke.json),
[complete downloads](evidence/wave-motion/downloads.json),
[startup](evidence/wave-motion/startup-1440-light.png),
[warm desktop](evidence/wave-motion/warm-wave-desktop.png),
[warm phone](evidence/wave-motion/warm-wave-phone.png),
[paused page wave](evidence/wave-motion/paused-page-wave.png).

## Delivery gate

- **Hard Gate PASS:** 118 tests, 18 responsive cases, keyboard/reduced-motion
  checks, and recovery checks passed. No new destinations, fabricated data,
  runtime dependencies, or generated visual assets were introduced. Source
  values and all raw dtypes were reconciled against the actual workbook.
- **Purpose Gate PASS:** one moving sheen indicates loading, and the requested
  page wave spans three non-nested regions within 196ms. No animation blocks
  data work or forces a minimum skeleton lifetime. Motion is finite and
  cancellable.
- **Liveliness PASS:** inspected desktop, phone, startup, and intermediate wave
  captures retain the existing retail instrument-panel identity, navy revenue
  emphasis, logo palette, and ENERGY 2 / RHYTHM 2 / MOTION 2 direction.
- **Craftsmanship and Quality Locks PASS:** 14 navigation workflows, five wave
  checks, seven complete downloads, and the main-instance check passed. Existing
  filters, raw-row scope, sales/credit separation, upload behavior, and totals
  remain verified. Physical-device frame rates and instant first-time Excel
  imports are not claimed.
