# RetailPulse motion

## Recording-led navigation cleanup, 4 December 2026

The owner's recording showed an almost invisible waterdrop, a distracting top
loading sweep, and a sidebar marker trailing the selected row. Both lines and
the marker's geometry observer are removed. A stable outgoing page fades into
the live destination over 180ms, with two visible water ripples inside the
content over 280ms. This removes the full-page clip and second destination clone.

See [current behavior and verification](navigation-polish.md). This supersedes
the clipped waterdrop below. Startup and filter skeletons retain their lifecycle.

## Waterdrop page transition, 4 December 2026

Page switches reveal the ready destination with one 260ms circular waterdrop
from the navigation click and two small feedback rings. A non-scrolling,
inert presentation layer keeps native widgets and charts steady. Interruptions
preserve the current composition. Keyboard and reduced-motion handoffs stay
immediate. This replaces the section wave below; skeleton loading is unchanged.

See [implementation and browser verification](waterdrop-transition.md).

## Wave loading and page handoff, 3 December 2026

The requested wave uses one shimmer layer over skeletons and three overlapping
page regions: header, filters, and results. The section wave settles within
196ms; skeleton waves end as soon as content is ready. Batched measurements
reduce skeleton work, and local workbook parsing now has an ignored disk cache.

See [current behavior, measurements, and verification](wave-loading.md). This
supersedes the durations and whole-view entry in the earlier entries below.

## Responsive navigation, 3 December 2026

Navigation now responds at the click with a 180ms departure, an immediate
destination label, and bounded activity feedback. A single 220ms directional
entrance accompanies the 160ms outgoing fade. Keyboard and reduced-motion
handoffs remain immediate. Shared presentation assets load once per document.

Large CSV files are generated on click, and Sales Analysis reuses its computed
series between chart and table. See [current implementation and verification](responsive-navigation.md).

## Coordinated page transitions, 3 December 2026

Page switches now hold one outgoing viewport until the destination is ready,
then reveal the destination with one 160ms opacity fade. Keyboard and reduced
motion handoffs remain immediate. The navigation marker keeps its existing
feedback; page headers no longer replay a separate decorative entrance.

This supersedes the first-visit-per-destination behavior described in the older
entries below. Filter reruns and startup skeletons retain their own lifecycle.
See [implementation, timeline, and verification](page-flow.md).

## Smoother transitions, 30 November 2026

The owner's follow-up asks for smoother transitions and animations. The shared
settle curve now uses `cubic-bezier(0.32, 0.72, 0, 1)` from the installed Emil
animation skill's drawer recipe. Its gentler initial slope reduces the abrupt
launch of the previous curve. Press feedback retains the stronger ease-out so
an action still responds immediately. Existing brand direction and the session's
Anti Slop during mode continue to apply.

| Before | After | Why |
| --- | --- | --- |
| Navigation marker moves in 180ms with a steep ease-out | 240ms with the gentler settle curve | Softer acceleration and deceleration across longer distances |
| Hover swaps entire button gradients and lifts the target | Color blends over 160ms beneath a fixed gradient; target stays still | Remove gradient snapping and hover-to-press hops |
| 100ms button press at 0.98 scale, segments at 0.97 | 140ms press at 0.99 scale | Less compression with a softer return |
| Menus use 180ms and scale from 0.98; disclosures move 4px | 220ms with 0.99 menu scale and 2px disclosure travel | Reduce the visible jump while keeping controls available |
| Graphic bars start at 0.65 scale and the baseline at 0.3 | Bars start at 0.85 and the baseline at 0.65 | Shorter travel with the gentler curve |
| Graphic elements use 200ms with 40ms offsets | 220ms with 30ms offsets, still 280ms total | More overlap without lengthening the sequence |

Transitions still retarget when interrupted. Keyboard actions and reduced-motion
settings remain immediate, and graphs, figures and filters retain their current
behavior. The initial refinement's evidence remains separate from this pass.

### Smoothing verification

Executed `.\.venv\Scripts\python.exe -m pytest tests/test_app.py -q`:
**28 passed in 30.14s**. JavaScript syntax, JSON parsing and Git whitespace
checks passed. Chrome completed **24 page/viewport cases** across the six pages
at 1440, 768, 375 and 320px with no page overflow, clipped metrics, offscreen
graphics, Streamlit exceptions or JavaScript errors.

Browser sampling confirms that button hover traverses three different background
colors at 0, 80 and 160ms while its gradient stays fixed and transform stays
`none`. The first-visit graphic records the new settle curve, 220ms duration and
30ms offsets. Menu transitions record 220ms; keyboard and reduced-motion menus
record 0s. Primary and secondary presses reach 0.99 scale, and the primary action
opens Sales Analysis. Country filtering and Reset preserve the original real
workbook totals, with no graphic replay. The daily breakdown disclosure and
mobile drawer still open and close.

Keyboard navigation remains immediate and the marker stays aligned. Keyboard
input cancels a slowed in-flight graphic; enabling reduced motion cancels a
paused graphic and restores visible bars. Phone and slowed-motion captures were
opened and inspected. The delivery gate was rerun for the changed surfaces:
brand direction, native controls, accessibility preferences and responsive
layouts are preserved. These checks use desktop Chrome with emulated widths and
preferences; physical touch devices and other browser engines were not tested.

- [Browser checks and intermediate color samples](evidence/smooth-motion/checks.json)
- [Primary action and live reduced-motion checks](evidence/smooth-motion/edge-checks.json)
- [Desktop](evidence/smooth-motion/desktop.png) / [Phone](evidence/smooth-motion/phone.png)
- [Slowed graphic](evidence/smooth-motion/graphic-in-flight.png)

## Emil Kowalski refinement, 30 November 2026

The owner's request applies the installed Emil Design Engineering and Animate
skills. Anti Slop is in during mode, explicitly selected for this session.
The direction remains ENERGY 2 / RHYTHM 2 / MOTION 2: a tactile retail analytics
workspace in the existing logo palette, with revenue as the focal point.

| Before | After | Why |
| --- | --- | --- |
| Small three-bar mark and moving title on every destination mount | Inset signal tile with five coordinated elements, once per destination per document; title stays still | A finite brand signature uses the first-visit delight budget without moving readable content |
| Navigation icons nudge on hover | One marker travels to the selected native radio in 180ms | Show an actual change of location; keep frequent hover targets still |
| Secondary actions depress; primary actions have no shared press treatment | Primary and secondary actions use 1px depression and 0.98 scale over 100ms | Consistent feedback for the main workflow |
| Analytical tooltips fade in | Tooltips appear immediately | Repeated data inspection should be immediate |
| Panels, filters and KPIs share strong elevation | Quieter panel/filter shadows, stronger KPI elevation | Keep the revenue-first hierarchy legible |

The signal tile is brand geometry, with no analytical meaning. It uses the
existing blue, violet and cyan bars, a baseline sweep and an endpoint reveal.
Native Web Animations animate transform and opacity over 200ms with 40ms offsets,
settling within 280ms. Backwards fill holds each delayed element at its start
frame; the normal CSS state is always the settled, visible graphic. Cancelling
an animation therefore restores the final state. No animation completion event
controls application behavior.

The graphic runs once per destination per document. The controller records
keyboard/reduced-motion visits too, so returning with a pointer does not replay
an animation the user skipped. Filters and repeat visits stay quiet. Keyboard
input, a newly enabled reduced-motion preference, or hiding the document cancel
active graphics. At content widths under 560px the 112px tile becomes 48px and
hides its baseline and endpoint.

The navigation marker reads the selected native radio's geometry; it never
sets selection, focus or widget values. A transform transition retargets when
the user switches destinations. Resize observation keeps it aligned, including
wrapped labels. The native selected background remains the authoritative state
and works without JavaScript. One document guard prevents duplicated listeners
and observers on Streamlit reruns. No dependencies or data logic changed.

Current implementation: [motion.js](../assets/motion.js),
[styles.css](../assets/styles.css), and the header in [dashboard.py](../dashboard.py).

### Initial refinement verification

Executed `.\.venv\Scripts\python.exe -m pytest -q`: **101 passed in 23.36s**.
JavaScript syntax, Python compilation, design JSON parsing and Git whitespace
checks also passed.

Headless Chrome verified all six destinations at 1440, 768, 375 and 320px:
**24 page/viewport cases**, with no page overflow, clipped metric values,
offscreen signal tiles, Streamlit exceptions, JavaScript errors or console
errors. Desktop, phone and slowed graphic captures were opened and inspected.

- Country selection changes revenue; Reset restores the observed baseline
  of £1,509,496.33 revenue, 2,769 orders, £545.14 AOV and 754,507 units.
- Filters and repeat destination visits produce no graphic replay. First
  visits produce five finite animations with the recorded 200ms/40ms timings.
- Pointer navigation moves exactly one marker. Arrow-key navigation updates it
  immediately and keeps it aligned with the selected radio.
- Pointer menus retain 180ms trigger-edge entry. Keyboard and reduced-motion
  menus have 0s transitions. The daily breakdown disclosure opens and closes.
- Mobile navigation opens and closes across all six pages at each narrow width.
- Primary and secondary presses reach 0.98 scale. The primary Overview action
  retains a 44px target and opens Sales Analysis.
- Keyboard input cancels a slowed in-flight graphic. Enabling reduced motion
  cancels a deliberately paused graphic and restores fully visible bars.

The Anti Slop delivery gate was checked against the changed surfaces: existing
brand direction and real content retained, decorative semantics and native
controls preserved, motion finite and optional, responsive cases exercised,
and the interaction outcomes above recorded. No Lighthouse or field-performance
score was measured. Checks cover desktop Chrome and emulated widths/preferences;
physical touch-device feel and other browser engines were not tested.

- [Recorded browser checks](evidence/emil/checks.json)
- [Press and live-preference checks](evidence/emil/edge-checks.json)
- [Before](evidence/emil/before.png) / [Desktop](evidence/emil/desktop.png)
- [Phone](evidence/emil/phone.png) / [Data Quality Center](evidence/emil/quality.png)
- [Slowed graphic in flight](evidence/emil/graphic-in-flight.png) /
  [Settled graphic](evidence/emil/graphic-settled.png)

## Original implementation, 27 November 2026

27 November 2026. The owner requested animations and motion graphics following
the approved skeuomorphic and typography refinements. ENERGY 2 / RHYTHM 2 /
MOTION 2. The installed Animate skill supplies the timing, easing, property,
input, and reduced-motion rules; Anti Slop remains in the selected during mode.

## Decisions and implementation

- **Brand and destination arrival:** a decorative mark beside the page title
  echoes the logo's blue, violet, and cyan bars. Scale from the bottom and fade
  over 200ms, staggered by 40ms, then stay still. The last bar settles at 280ms.
  Header keys prevent a filter rerun from replaying the mark. This represents
  identity, rather than live or simulated analytical data.
- **Feedback:** pointer hover lifts action buttons 1px, pressing depresses them
  1px, and segmented choices press to 0.97 scale over 100ms. Fine-pointer hover
  gives navigation icons a 2px nudge. Transitions retarget during interruptions.
- **Spatial consistency:** native menu contents scale from their trigger edge
  and fade over 180ms. Positioning stays on the native outer portal. Disclosures
  use 180ms opacity/translation; native opening, closing, inert state, focus,
  and semantics remain authoritative. Tooltip groups use a 125ms opacity fade.
- **Frequency limits:** motion belongs to entry and occasional control use.
  Keyboard actions are immediate, and chart coordinates, KPI values, and tables
  remain stable. Nothing loops or counts up.

CSS extends the existing strong ease-out curve and timing tokens. Shared motion
tokens are on `:root` so portal menus inherit them. The local `assets/motion.js`
only tracks input modality. A document-level guard prevents duplicate listeners
on Streamlit reruns. It does not read or change data, widget values, or navigation.
Its trusted local source runs through Streamlit's supported `st.html` JavaScript
option beside the decorative mark; no external code or dependency is loaded.

The mark is hidden from assistive technology and has no pointer or focus target.
Reduced motion disables the mark, spatial feedback, and menu transitions,
including portals outside the app root. Keyboard input suppresses transitions
immediately; pointer input restores the normal treatment. Normal content is
visible by default in browsers without `@starting-style` support.

## Verification

Existing pytest suite: **84 passed in 18.96s**. JavaScript syntax and whitespace
checks passed. Chrome checked all six pages at 1440, 768, and 375px: 18
page/viewport cases, with no page overflow, clipped KPI text, displaced graphic,
Streamlit exceptions, or console/page errors.

Recorded `transitionrun` events confirm the three bars actually animate, rather
than merely having transition declarations. Pointer Reset hover and press settle
at -1px and +1px respectively. Country filtering changes the real revenue value;
Reset restores it. The revenue disclosure opens with readable, non-inert content.

Arrow-key navigation produces no header/brand transition events, and a keyboard
menu has 0s transitions. Reduced-motion emulation produces no header/brand events,
with all three bars at `transform: none` and 0s transitions. Filter reruns produce
zero brand replay events. Baseline and final sales totals match:
£1,509,496.33 revenue, 2,769 orders, £545.14 AOV, and 754,507 units.

The desktop, menu, and phone captures were opened and inspected. They are viewport
captures, rather than full-page evidence. These checks cover the stated Chrome
environment, real workbook, interactions, and widths; physical touch-device feel
and every possible data state are outside the recorded checks.

- [Recorded motion and behavior checks](evidence/motion/checks.json)
- [Desktop](evidence/motion/desktop.png)
- [Phone](evidence/motion/phone.png)
- [Menu](evidence/motion/menu.png)
