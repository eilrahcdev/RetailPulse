# RetailPulse navigation refinement

Superseded 20 December 2026 by the [smooth page handoff](navigation-transition.md).
The ripples described below have been removed.

Updated 4 December 2026 after inspecting the owner's 16.28-second screen
recording. Animate and Animation Performance guide the motion changes.
The established ENERGY 2 / RHYTHM 2 / MOTION 2 direction and the owner's
Anti Slop during-mode preference continue.

## Findings and changes

The recording shows the outgoing page lingering under a horizontal loading
sweep, a separate vertical marker following the sidebar selection late, and
little visible evidence of the clipped waterdrop. The previous reveal placed
its origin at the content edge and traversed the whole viewport quickly.
It also cloned the destination, adding layout and paint while charts rendered.

- Removed the horizontal loading sweep, its CSS keyframes, and its token.
- Removed the vertical sidebar marker, its insertion code, its transition,
  and the ResizeObserver and geometry reads used to position it. Native radio
  selection supplies the blue active row directly.
- Keep one outgoing snapshot still and fully legible while the destination
  renders. The former 4px departure and 28% dimming are removed. A destination
  label and live-region announcement identify the pending request.
- Crossfade the outgoing snapshot into the live destination over 180ms with
  the existing strong ease-out. No full-page clipping or regular second
  destination clone is needed.
- Overlay two visible water ripples over the ready destination. They expand
  at constant speed for 280ms and 260ms, with a 24ms offset, and finish within
  284ms. Non-scaling SVG strokes remain thin as the circles grow. A sidebar
  click projects the origin 38% into the content, rather than mostly outside it.
  The established blue accent connects the effect to the selected navigation.

The motion's purpose is feedback and bridging the page change. It does not
animate analytical values, bars, rows, or individual cards. Startup and filter
skeletons retain their existing behavior. Layout, type, palette, and component
geometry retain their existing design reasons in `DESIGN.md`.

## Speed and lifecycle

Native click handling starts before snapshot preparation. Geometry and timing
reads remain batched. The ripple adds only five SVG nodes (one SVG, two groups,
two circles), animating transform and opacity without a JavaScript frame loop.
Its faint fill and strokes do not cover controls or remove text contrast.
It is inert, hidden from assistive technology, and ignores pointer events.

The 180ms crossfade releases its outgoing copy while the ripple finishes
independently, so there is no extra 284ms input lock. A fresh pointer action,
keyboard input, reduced-motion preference, scroll, resize, disconnect, or page
hide cancels the relevant motion. Keyboard navigation and reduced-motion mode
have no spatial effect. A new navigation during a fade preserves its current
visible composition; this exceptional interruption can require a composite
snapshot, while regular navigation uses one outgoing copy.

This removes transition overhead; it does not change Streamlit's data or chart
rendering time. CPU-throttled browser callback samples do not establish a
physical-device frame-rate guarantee.

## Observed validation

- Project suite: **118 tests passed**; the existing Starlette/httpx deprecation
  warning remains.
- [Navigation checks](evidence/navigation-polish/flows/checks.json): all six
  pages at 1440, 390, and 320px; neither unwanted line, no horizontal overflow,
  one outgoing cover, rapid navigation, interrupted fade, keyboard, reduced
  motion, and CPU throttling. Product selection, CSV download, Back navigation,
  credit focus, excluded-line review, country filtering, reset, cancelled
  activation, disconnect, and once-per-document assets also passed. No JS errors.
- [Eight lifecycle and visual checks](evidence/navigation-polish/edges.json):
  correct interruption opacity; keyboard and preference changes; viewport and
  sidebar resizing; scroll; disconnect; and two non-scaling water rings with
  exactly five SVG nodes.
- [Ripple detail](evidence/navigation-polish/ripple-detail.png): production
  280ms ripple paused at 120ms to inspect visibility and stroke width. Only the
  crossfade was slowed for this diagnostic; production fades in 180ms.
- [Timing samples](evidence/navigation-polish/performance.json): separate
  waiting, reveal callback samples, and long tasks at normal and four-times
  CPU cost. The two normal-CPU reveal-to-cleanup samples were approximately
  223ms and 218ms. The throttled samples were approximately 399ms and 251ms,
  with chart-related long tasks still present. The CSS fade itself is 180ms;
  cleanup callbacks also include frame scheduling and layer removal. These
  samples are not compositor-frame recordings or a device frame-rate guarantee.
- [Main application check](evidence/navigation-polish/main-smoke.json):
  localhost:8501, observed water ripple, neither removed indicator, Sales
  Analysis and Back, original KPI values, and no JavaScript errors.

## Design delivery gate

- **Hard Gate PASS:** the desktop/phone matrix records no overflow; native
  controls, loading, keyboard, reduced motion, and real-data checks pass.
  No new data, marketing copy, identities, links, or third-party assets.
- **Purpose-Gate PASS:** two finite water ripples identify destination arrival;
  the short opacity handoff bridges pages. Their timing, blue accent, content
  origin, and five-node implementation have explicit reasons above.
- **Liveliness PASS:** ENERGY 2 / RHYTHM 2 / MOTION 2 retains the revenue-first
  hierarchy, structural spacing, blue accent, and requested water motif.
- **Craftsmanship and Quality Locks PASS:** navigation, filters, drilldown,
  downloads, focus, preference changes, interruption, and responsive layout
  are exercised; the project suite verifies analytical behavior. UI geometry,
  real-data scope, and distinct credit reporting remain intact.
