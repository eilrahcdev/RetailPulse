# RetailPulse page transition

Updated 20 December 2026. The waterdrop and its ripple overlay are removed.
Chrome and other browsers that support the View Transitions API use its native
snapshot pair for the main page. The outgoing view fades with the existing
ease-out token while the incoming view settles upward by 5px and fades in with
the existing settle token. This leaves snapshot and composite work to the
browser, instead of cloning and restyling the dashboard tree in JavaScript.
Browsers without the API use the existing short WAAPI fade fallback.

The native destination is ready before motion begins, and navigation stays
available during the handoff. A second navigation completes the current native
transition before capturing the next outgoing view. Keyboard input and
reduced-motion preferences clear the handoff immediately. Scroll, resize,
disconnect, and page hide also remove temporary state. No decorative loading
line, sidebar marker, ripple layer, page clip, or extra page clone is part of
the supported-browser transition. Startup and filter skeletons retain their
own loading behavior.

The animation changes only opacity and transform. Duration and easing use the
shared design tokens in `assets/styles.css`; no motion library was added. The
browser check exercised all six pages at desktop width and Data Explorer and
Data Quality Center at 390px and 320px; it found no JS errors or overflow. It
also confirmed that the native transition pseudos were active and that reduced
motion left no temporary view-transition name behind.
