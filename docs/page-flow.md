# RetailPulse page transitions

The follow-up [responsive navigation refinement](responsive-navigation.md)
supersedes this initial frozen-frame approach. The implementation and evidence
below describe the earlier version.

Implemented 3 December 2026 with the installed Emil Animate, Choreograph, and
Animation Performance guidance. The established ENERGY 2 / RHYTHM 2 / MOTION 2
direction and the owner's Anti Slop during mode apply.

## Problem and treatment

The previous browser recording showed a destination heading above the outgoing
page's cards. Delayed skeleton masks then covered separate sections while
Streamlit replaced their contents and changed the page height. Retuning the
individual easing curves could not correct that mixed layout.

`assets/page-flow.js` captures one inert copy of the outgoing main viewport on a
native navigation activation. It holds that frame while Streamlit renders the
destination, then fades the copy away as one unit. The native sidebar stays
available, so another navigation request can replace the pending destination.
There is no child stagger, moving title, chart animation, or new dependency.

The copy preserves scroll position, SVG clip references, and canvas pixels.
Its IDs are remapped and native form-group names removed. It is hidden from
assistive technology and cannot receive focus or clicks. The live main region
is busy and inert only until the destination can be revealed. Native session
state and analytical calculations remain owned by Streamlit.

## Timeline

| Element | Role | Starts | Duration | Treatment | Relationship |
| --- | --- | --- | --- | --- | --- |
| Native sidebar marker | Support | Selection changes | Existing 240ms | Transform | Reflects selection while the page loads |
| Outgoing main viewport | Lead | Activation | Until destination readiness | Holds its current frame | Carries all outgoing content together |
| Loading label | State indication | After 180ms, only if needed | Until reveal | Static, polite status | Identifies the pending destination |
| Outgoing viewport fade | Lead | Destination settles | 160ms | Opacity, existing `--rp-ease-out` | Reveals the destination together |
| Destination title, charts, metrics, filters | Static | Destination reveal | None individually | Already in their final positions | One coordinated page handoff |

Script completion is followed by a short DOM/visible-chart readiness check.
That check stops waiting after 300ms; it cannot impose an unbounded paint wait.
The fade uses `--rp-page-fade`, and keyboard or reduced-motion handoffs are
immediate. The decorative header signal does not restart during navigation.

## Lifecycle and existing flows

- The 180ms result-mask adapter skips navigation, avoiding competing overlays.
  Ordinary filter reruns retain measured placeholders. Refresh retains the
  existing branded startup skeleton and favicon behavior.
- Page actions, record inspection, and Back use the same page handoff as the
  sidebar. Main scrolling resets behind the outgoing frame; the recorded-credit
  action then focuses its requested section when the live page is available.
- Rapid requests reuse one waiting frame. A request during the fade starts from
  the ready live destination, with no queued animations or retained old frames.
- Completion, stopped reruns, disconnection, page exit, and viewport resize
  release the temporary copy and restore native controls. Sidebar geometry
  changes update its bounds. An activation that never starts a script run is
  released after 1.5 seconds.

The adapter depends on the installed Streamlit frontend's script/connection
attributes, page keys, and native widget hooks. Recheck those boundaries when
upgrading Streamlit or adding navigation actions. It does not reduce workbook
processing time. Browser CPU throttling approximates a slower CPU; it does not
establish performance on a physical phone or other browser engines.

## Verification

- `.\.venv\Scripts\python.exe -m pytest -q`: **108 passed**, with the existing
  installed Starlette TestClient deprecation warning. JavaScript syntax, token
  JSON parsing, and Git whitespace checks passed.
- Chrome completed **18 destination/viewport cases**: all six pages at 1440,
  390, and 320px. Frames recorded during navigation had at most one outgoing
  cover, no overlapping result masks, and no horizontal page overflow.
- **13 browser workflow checks** cover the coordinated reveal, rapid navigation,
  interruption during the fade, keyboard and reduced-motion behavior, a 4x CPU
  throttled switch, record selection, CSV download, Back, credit focus,
  excluded-line review, persistent filters/Reset, cancelled activation, and
  disconnection. The filter/lifecycle suffix was resumed after correcting the
  harness to search the virtualized country menu and await the rendered metric.
- **Five additional edge checks** cover snapshot IDs/form groups, a live reduced
  motion change, resizing mid-switch, refresh/favicon preservation, and a stopped
  script whose running/not-running changes occur between frames. The stopped
  script released in 577ms in this diagnostic, rather than waiting for the
  unconfirmed-action timeout.
- The recorded-credit heading received focus with the complete panel visible.
  Filtering to France retained **£31,758.71** across navigation; Reset restored
  the baseline **£1,509,496.33 / 2,769 / £545.14 / 754,507**. Credits remain
  separate from sales.
- The main instance at **http://localhost:8501** loaded the new controller,
  switched to Sales Analysis and back, and retained the four baseline metrics
  without browser JavaScript errors.
- An 800ms diagnostic transition was paused at an intermediate frame for visual
  inspection. This is a feel-check artifact; the shipped duration is 160ms.
  Screencast event labels have approximate frame alignment, so the paused frame
  is used for visual evidence of the intermediate composition.

Evidence: [browser checks](evidence/page-flow/checks.json),
[edge checks](evidence/page-flow/edges.json),
[main-instance check](evidence/page-flow/main-smoke.json),
[waiting frame](evidence/page-flow/waiting.png),
[paused diagnostic fade](evidence/page-flow/slowed-crossfade.png),
[ready destination](evidence/page-flow/destination.png),
[390px](evidence/page-flow/390-ready.png),
[320px](evidence/page-flow/320-ready.png).

## Delivery gate

- **Hard Gate PASS:** no new destinations, fabricated data, or visual assets;
  18 browser cases have no horizontal overflow, keyboard/reduced-motion checks
  pass, and the new status label has calculated 6.19:1 contrast on white.
- **Purpose Gate PASS:** the single opacity fade bridges streamed page changes.
  No separate title, metric, chart, or child entrance competes with it. The
  timeline above records the purpose and timing.
- **Liveliness PASS:** the existing navy/blue retail instrument-panel identity,
  revenue emphasis, signal geometry, and ENERGY 2 / RHYTHM 2 / MOTION 2 direction
  remain visible in the desktop and phone captures.
- **Craftsmanship and Quality Locks PASS:** 108 application tests, 13 browser
  workflow checks, five edge checks, and the main-instance smoke check passed.
  Filters, exports, native navigation, credit focus, and sales totals were
  checked against the actual workbook. No physical-device or cross-engine
  performance claim is made.

