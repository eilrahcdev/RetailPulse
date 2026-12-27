# RetailPulse waterdrop page transition

Superseded later on 4 December 2026 by the owner's recording-led
[navigation refinement](navigation-polish.md). The historical implementation
and checks below describe the earlier clipped reveal. The follow-up request
removed that effect on 20 December 2026; see the
[current smooth page handoff](navigation-transition.md).

Updated 4 December 2026. The installed Animate and Animation Performance skills
guide this change. The established direction remains a retail analytics
workspace with ENERGY 2 / RHYTHM 2 / MOTION 2. Anti Slop checks run during the
work, as the owner selected.

## Behavior

- Navigation gives two small ripple rings at the click, projected inside the
  main viewport when the click is in the sidebar. Their transform and opacity
  use the existing ease-out token, finishing within 240ms.
- The outgoing page remains visible while Streamlit prepares the destination.
  Existing departure feedback, destination label, and bounded activity sweep
  continue to show that work is underway.
- When the destination is ready, a circular waterdrop reveals it over 260ms
  using the existing `cubic-bezier(0.32, 0.72, 0, 1)` settle curve. This replaces
  the previous three-section wave; chart marks and metric values stay steady.
- Keyboard navigation and reduced-motion mode use the immediate ready-page
  handoff. Changing either preference cancels an active effect.
- A new navigation during a reveal preserves its current clipped composition
  as the outgoing frame. Scroll, resize, sidebar layout changes, and disconnects
  release visual layers and restore native controls. Unsupported circle
  clipping falls back to the existing 100ms fade.

The purpose is feedback and preventing a jarring page change. The circle links
the destination to the navigation action, while its short duration keeps the
dashboard usable. The rings use the existing blue accent rather than adding
new imagery or a new color system. Layout, type, spacing, and data calculations
retain their established design reasons in `DESIGN.md`.

## Rendering and speed

`assets/page-flow.js` uses native Web Animations, without adding a library or
requesting extra Streamlit reruns. The native click runs before snapshot work.
Bounds, scroll positions, and easing values are read before presentation nodes
are attached; ripple setup reuses those values instead of forcing layout after
each ring insertion. Repeated click/change notifications share one activation.

The circle clips a fixed, non-scrolling presentation layer. Clipping the native
Chromium scrollport produced a dark wedge in the slowed diagnostic; the
separate layer avoids that artifact. It is inert, hidden from assistive
technology, has isolated SVG IDs, and is removed on completion. Layer layout
and paint are contained. Clip promotion is scoped to this temporary layer,
following the measured rendering cost, and the animation starts after its
preparation frame. The finish guard starts with playback rather than cutting
off a delayed first frame. Shared motion observers ignore presentation copies.

The outgoing frame and startup/filter skeleton lifecycles are preserved.
Skeleton sheen still ends as soon as its content is ready. Data preparation
time is separate from the 260ms motion token; this change does not claim that
every destination loads in 260ms. CPU throttling models processor contention,
not a physical phone GPU, and is not evidence of guaranteed device frame rate.

## Verification

- `python -m pytest -q`: 118 passed. One existing Starlette/httpx deprecation
  warning remains.
- [Browser checks](evidence/waterdrop/flows/checks.json): all six pages at 1440,
  390, and 320px; rapid navigation; interruption; keyboard; reduced motion;
  CPU throttling; product drilldown, CSV, and Back; credit focus; excluded-line
  review; country filtering and reset; cancelled activation; disconnect; and
  four shared assets fetched once. No JavaScript errors.
- Seven [lifecycle checks](evidence/waterdrop/edge-checks.json) record cancellation
  behavior and the exact preserved clip during interruption.
- [Main app check](evidence/waterdrop/main-smoke.json) verifies localhost:8501,
  Sales Analysis and Back, and the unchanged November 2011 KPI baseline.
- [Timing samples](evidence/waterdrop/performance.json) separate navigation
  waiting, reveal callbacks, and long tasks at normal and four-times CPU cost.
  Callback samples are not compositor-frame measurements.
  The sampled window still includes long tasks from chart rendering, especially
  under CPU throttling; a guaranteed 60fps result on physical devices is not
  established by these checks.
- [Slowed diagnostic](evidence/waterdrop/diagnostic-circle.png) freezes the
  circle at 20% of an 1800ms diagnostic duration to inspect the curved boundary.
  Production uses 260ms.

## Design delivery gate

- **Hard Gate PASS:** the page/viewport matrix has no horizontal overflow;
  keyboard, reduced motion, loading, cancellation, native controls, real KPI
  values, and error-free click-through are recorded in the browser evidence.
  No new copy, data, links, identities, or third-party assets were introduced.
- **Purpose-Gate PASS:** the circle bridges the page change; finite rings
  acknowledge its trigger. Their purpose, blue accent, scope, and timing are
  documented above. Cards, chart marks, and rows receive no separate motion.
- **Liveliness PASS:** ENERGY 2 / RHYTHM 2 / MOTION 2 retains the revenue-first
  hierarchy, structural spacing, existing blue accent, and requested circular
  navigation motif, visible in the diagnostic and ready-page screenshots.
- **Craftsmanship and Quality Locks PASS:** navigation, filtering, drilldown,
  credit focus, downloads, responsive layout, and preference cleanup were
  exercised; analytical behavior passed the project test suite. The existing
  palette, typography, component geometry, and real-data scope are preserved.
