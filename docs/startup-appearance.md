# RetailPulse startup appearance

2 December 2026. The reported dark page with a heading bar, four text bars and a
large block is Streamlit 1.67.0's generic `stAppSkeleton`. It appears after 500ms
while the browser waits for the initial app state, before the dashboard can send
its own CSS or selected theme. CSS injected by the dashboard alone arrives too
late to reliably suppress it.

The existing `streamlit run app.py` command now starts Streamlit's supported
`st.App` server with a small document middleware. The dashboard code moved to
`dashboard.py`, retaining its project-relative paths, calculations, navigation,
filters and page-specific loading layouts. Direct script runners and AppTest
still render it through `app.py`.

The middleware inserts a local style into the initial document head, before any
frontend script, and a RetailPulse skeleton at the start of the body. The owner's
follow-up replaces the temporary blank light canvas with immediate loading
feedback. It uses the established `#f5f7fd` canvas, sidebar, filter layout, navy
primary KPI and supporting cards, plus recessed chart wells. Compact layouts
hide the sidebar and wrap filters and KPIs. The shapes are static, inert and
hidden from assistive technology; a status region announces loading.
The sidebar brand name is also a 112px by 16px skeleton bar during startup;
the real RetailPulse text appears when the dashboard takes over. This follow-up
was checked in Chrome with the frontend bundle held, then released to verify
the handoff without page errors. [Brand placeholder capture](evidence/startup-skeleton/brand-placeholder.png).

The small local controller removes the initial skeleton when RetailPulse's
complete page-specific loading layout is visible, when real content finishes,
or when an error or dialog needs to be shown. It disconnects its observer on
handoff and does not force a minimum wait. This keeps the generic `stAppSkeleton`
suppressed, while the existing loading announcements, errors and connection
recovery remain available. No installed Streamlit file or dependency changed.

The source is `assets/startup.css`, `assets/startup.html` and `assets/startup.js`,
inlined into the document by `src/startup.py`. Markup and styles render before
the frontend bundle finishes downloading. They require no additional asset
request and do not display invented analytical values.

## Tab branding on refresh

Streamlit's initial HTML and its new-session handler both select `favicon.png`
before Python's `st.set_page_config` arrives. The middleware now serves the
existing `assets/retailpulse-logo.png` for both that fallback and a dedicated
`retailpulse-favicon.png` endpoint, including under a configured base URL path.
The initial document points at the dedicated endpoint with a logo-content hash
in its query string, and carries the RetailPulse title from the start.

`assets/favicon.js` observes only the favicon link's `href`. If the framework
resets it to its default `favicon.png`, the observer restores the versioned
brand URL so an old cached Streamlit icon cannot take over. Python's normal
branded media URL is allowed. The observer is independent of the skeleton
handoff and is disconnected on page exit. The source logo is unchanged.

The targeted startup and application suite passed **32 tests in 23.74s**, with
the existing installed Starlette TestClient deprecation warning.
The startup regression cases cover initial metadata, branded and fallback PNG
bytes, conditional refresh and base-path routing. Browser checks hold back the
frontend bundle during first load and refresh, verify the early brand link and
PNG content, then verify the native page-icon URL after the app loads. Forced
default-icon resets before and after startup are corrected without page errors.
These are headless Chrome document/resource checks, not screenshots of browser
tab chrome. [Favicon verification record](evidence/startup-favicon/checks.json).

The document is served with `no-store` and without its original file validators.
Old conditional-request validators are discarded for this document so a refresh
cannot reuse an older, unstyled cached shell. The content length is recalculated
and duplicate response headers such as cookies are preserved. Static asset
caching and WebSocket requests pass through. A configured `server.baseUrlPath`
is supported.

Restart an already-running server once to load the new server entry point. The
launch command remains:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Launching `dashboard.py` directly bypasses the server-level startup fix.

## Skeleton refresh verification

The follow-up was verified on the restarted default server at port 8501.

| Before | After | Why |
| --- | --- | --- |
| Blank light canvas before the frontend loads | Static RetailPulse shell, filters, KPI cards and chart wells in the initial HTML | Immediate loading feedback on refresh |
| No initial loading handoff | Remove the initial skeleton when page loading, content, or an error becomes available | Avoid an overlay covering useful or actionable UI |

- **31 targeted tests passed in 35.15s** across startup middleware and existing
  app behavior. The installed Starlette TestClient still emits its deprecation
  warning. JavaScript syntax, Python compilation and Git whitespace checks passed.
- Chrome covered **8 startup/refresh cases**: dark and light preferences, each at
  1440px and 375px. The frontend bundle was deliberately held back; the skeleton
  was already visible while React was absent. It stayed visible while the app
  connection was held, then cleared when the real dashboard loaded.
- All eight cases retained the observed revenue, order, AOV and unit totals.
  Native navigation to Sales Analysis worked at each width and preference;
  phone checks opened and closed the native sidebar. No browser errors occurred.
- Separate browser lifecycle checks confirmed removal on a complete visible
  page loading layout, finished content and a displayed error. These three
  checks simulate DOM lifecycle states; the eight cases above use the real app.
- The skeleton has four KPI placeholders, inert decorative shapes, a loading
  status region, no animations and no horizontal page overflow at tested widths.
  Reduced motion was emulated throughout. Desktop and phone captures were opened
  and inspected. The changed surfaces retain the existing brand direction and
  controls, completing the design delivery checks for this refinement.

[Browser record](evidence/startup-skeleton/checks.json),
[desktop skeleton](evidence/startup-skeleton/dark-1440-startup.png),
[phone skeleton](evidence/startup-skeleton/dark-375-refresh.png),
and [loaded phone dashboard](evidence/startup-skeleton/light-375-loaded.png).

## Initial removal verification

- Full suite: **104 passed in 29.26s**, with one installed Starlette TestClient
  deprecation warning. The 28 existing application cases continue to run through
  `app.py`; analytical tests remain intact.
- Three new regression cases check the initial document and conditional refresh,
  accurate content length, both cookies surviving, static asset caching,
  WebSocket connectivity and a configured base URL path.
- Chrome checked startup and refresh under dark and light browser preferences.
  The WebSocket was held before Python starts, leaving the generic skeleton
  mounted long enough to inspect. In each case its computed display is `none`
  and both body and app canvas are `rgb(245, 247, 253)`.
- Releasing the connection renders the dashboard with the same observed baseline:
  £1,509,496.33 revenue, 2,769 orders, £545.14 AOV and 754,507 units. Sales Analysis
  remains reachable through the native navigation. No browser errors were recorded.
- The default server was restarted with the normal command. A request carrying
  an old cache validator receives HTTP 200 with the early style and `no-store`.
- Python compilation and `git diff --check` pass. Startup and loaded screenshots
  were opened for inspection. This verification covers local Chrome and the pinned
  Streamlit installation; it does not claim a production deployment.

[Browser record](evidence/startup/checks.json),
[dark-preference startup](evidence/startup/dark-startup.png),
[light-preference refresh](evidence/startup/light-refresh.png),
and [loaded dashboard](evidence/startup/light-loaded.png).
