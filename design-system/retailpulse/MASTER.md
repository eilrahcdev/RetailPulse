# RetailPulse interface system

## Purpose and direction

Help a retail analyst assess selected-period sales, compare the preceding period,
then trace changes to invoice items, countries, and individual transactions.
Revenue is the primary decision surface; orders, AOV, and units give context.

Compact, aligned enterprise reporting with the owner's logo palette, confirmed
25 November 2026: deep navy, electric blue, cyan, violet, and white. Cool white
surfaces and blue-family summary tints connect the UI to the logo. The owner's
27 November 2026 sculpted dashboard reference sets the current soft skeuomorphic
material: raised panels, recessed controls and plots, and beveled selected states.
The rounded grouping and restrained motion retain the earlier 24 November video
reference. These references refine the existing dashboard;
its finance screens, payment cards, example values, and navigation are not content
for RetailPulse. Existing analytical hierarchy and native controls remain.

Reading this as: a retail analytics workspace for an analyst, in a cool, restrained
reporting style, dial ENERGY 2 / RHYTHM 2 / MOTION 2 after the owner's request
for animations and motion graphics. Visitor mode: Operate.
Revenue is the focal point of Overview, followed by one comparison line and
aligned item/country rankings. Sales Analysis starts with a metric-selectable
trend and provides period comparisons, date breakdowns, and credit detail.

The installed Brand, Impeccable, Animate, and anti-slop skills inform this refinement.
The Impeccable context launcher could not run because its engine was unavailable;
the existing application and this system provided the project context directly.

## Verified research and scope

Local UI UX Pro Max searches:

- `retail analytics enterprise dashboard --design-system`: Minimalism & Swiss
  Style fits enterprise dashboards. Its Enterprise Gateway marketing pattern is
  irrelevant; a narrower retry returned the same pattern, which is not adopted.
- `Swiss enterprise tabular --domain typography`: Minimal Swiss recommends one
  sans-serif family and weight variation for dashboards. Use locally available
  Arial/Helvetica rather than introducing a network font dependency.
- `trend time-series line --domain chart`: Trend Over Time recommends line charts,
  distinguishable line styles, nearby legends, and a data-table alternative.
- `chip collection reflow --domain ux`: preserve filter labels through wrapping
  rather than clipping a fixed-height row.

The catalog has no Streamlit stack entry. Platform-independent recommendations
are adapted to native Streamlit controls and Plotly. Marketing sections, a second
accent, Fira Code headings, GSAP, and framework changes are not adopted.

## Semantic tokens

Phase 1 analytical extensions retain this system. Data Quality Center uses the
native metrics and inset table regions. Source scope is explicit;
inapplicable shared controls remain visible and disabled. Credit breakdowns use
native tabs inside the established sales page. Small current-period trend
markers enable Plotly point selection; comparison styling remains distinct.
Every selectable chart has a native record selector and context-restoring Back
action. UI UX Pro Max searches for error clarity/recovery and navigation state
preservation informed these interactions; the catalog has no Streamlit stack.

| Role | Value | Reason |
| --- | --- | --- |
| Canvas | #F5F7FD | Cool white tinted toward the logo's blue |
| Surface | #FFFFFF | Clear data and control surfaces |
| Primary text | #070C27 | Navy sampled from the logo at (640, 180) |
| Secondary text | #56617B | Readable blue-gray supporting context |
| Primary accent / focus | #2759FB | Logo blue sampled at (350, 850); navigation, focus, current sales |
| Accent surface | #E9EFFF | Light blue hover and order grouping |
| Revenue surface | #060A23 | Logo navy sampled at (640, 250); primary sales measure |
| Supporting KPI surfaces | #E9EFFF / #EFEDFF / #E7F5FF | Light blue, violet, cyan tints of the logo bars |
| Selected segmented controls | #404EFD | Logo violet sampled at (625, 840) |
| Revenue help icon | #3DAAFD | Logo cyan sampled at (625, 550), visible against navy |
| Static border | #DCE2F0 | Separate analytical regions |
| Control border | #80899F | Discoverable input boundaries |
| Comparison / secondary marks | #717B94 | Prior period and secondary ranked bars |
| Chart grid | #E8ECF5 | Support values without competing with data |

Samples use original image RGB channels; the logo has slightly translucent pixels.
Lighter UI tints and darker hover states are derived colors, not claimed samples.
Exact bright cyan stays on navy; readable text and focus use the darker blue.

Semantic positive/negative delta colors remain native, with arrows and signed
values. They do not introduce another branding accent.

## Typography and spacing

- One family: Arial, Helvetica, sans-serif; no external font request.
- Page title: 30px / 38px (26px / 34px on phones), weight 600.
- Section title: 16px / 24px, weight 600.
- KPI revenue: 32px / 40px; all other metrics, including credit and quality
  measures: 28px / 40px. Below 560px content width, all use 20px / 32px.
  Tabular figures throughout; use fixed role sizes rather than viewport clamps.
- Body: 16px / 24px. Controls: 14px / 22px. Captions and metric labels:
  13px / 20px throughout, including the sidebar. Chart axes/legends and
  navigation group headings: 12px. Phone inputs retain 16px to avoid focus zoom.
- Shared font, size, and line-height tokens live in `assets/styles.css` as
  `--rp-font-*`, `--rp-type-*`, and `--rp-leading-*`; Plotly retains the same
  Arial/Helvetica/sans-serif family with 12px data labels and 13px tooltips.
- Navigation and action icons share the existing Material Symbols Rounded font:
  unfilled, weight 400, optical size 20, rendered at 18px. Header/field utilities
  use 20px and compact help icons 16px. Use role sizes consistently across pages.
- Spacing unit: 8px; group gaps/padding use 8, 16, 24, or 32px.
- Radius: 16px panels, 10px controls/data disclosures, 12px plot wells and
  segmented trays, 6px segmented choices. Raised panels group sales measures;
  inset plots and fields distinguish their contents from the surrounding frame.
- Interactive controls retain visible labels, native semantics, focus indicators,
  and at least 44px height for principal touch controls.

## Five implementation priorities

1. Hierarchy: revenue-weighted native KPI cards, followed by a full-width trend.
2. Density: preserve compact reporting and fine rules, with reference-inspired
   grouping and rounding rather than adding new dashboard sections.
3. Orientation: compact persistent navigation, a short contextual header, and
   stable shared filter controls whose full values remain available.
4. Charts: one logo-blue accent, gray dashed comparison, readable legends and axes,
   rank labels with exact hover values, and optional native data tables.
5. Records: dates/invoices and monetary measures in a useful column order,
   explicit numeric formatting, compact rows, working search and pagination.

## Component and responsive rules

- Sidebar direction follows the supplied video's compact brand row, grouped
  icon navigation, selected-row treatment, and bottom workspace details. Keep
  the logo palette and native sidebar resizing, collapse, and mobile drawer.
- The existing `navigation` radio remains the single stateful control. Visual
  groups are Workspace (Overview), Analytics (sales, products, geography), and
  Data (explorer, quality). Decorative Material glyphs match those six existing
  pages; their order follows `PAGES`. An empty CSS content alternative keeps
  them out of accessible names. Native page labels and arrow keys remain.
- Expanded branding pairs the original image with the existing name/subtitle.
  Native `st.logo` continues to supply the collapsed header logo and favicon.
  The dataset disclosure retains the upload, duplicate policy, and source link.
- Source details sit at the bottom when space permits and remain in the normal
  sidebar scroll flow on short screens. Navigation targets are at least 44px;
  group headings and supporting sidebar copy use 12px or larger text.
- Native radio navigation, date range, multiselects, metrics, segmented controls,
  expanders, dataframes, uploader, and downloads retain their working state keys.
- Main revenue plot spans the content width. Product and country breakdowns share
  the next row when space permits. Period findings use a quiet textual section.
- Four KPI indicators use tinted surfaces, with the wider revenue column first.
  Reflow to two columns on tablet/phone and one only when values cannot fit.
- Controls wrap by content width; date range stays readable. Selected product
  labels wrap rather than disappear. Do not hide filters through CSS.
- Product/country detail tables and explorer records remain native sortable
  dataframes. Wide tables may scroll inside their own boundary; the page must not.
- Routine control feedback uses 160ms color and shadow transitions. Buttons
  reverse from raised to inset on press, with a 1px translation and 0.99 scale
  over 140ms. Primary actions share the same press feedback.
  Hover keeps targets still and blends a base color beneath a fixed translucent
  material gradient, avoiding abrupt background-image changes.
  Hover decoration is gated to fine pointers with hover support.
- Page headers retain stable keys and titles remain still. A decorative inset
  signal tile uses the logo's three bars, a finite baseline sweep and endpoint
  reveal. Its 220ms transform/opacity animations use 30ms offsets, settling in
  280ms with cubic-bezier(0.32, 0.72, 0, 1). Bars start at 0.85 vertical scale;
  the baseline starts at 0.65 horizontal scale to reduce travel. It conveys brand identity, has no
  analytical meaning, label or focus target, and runs on the first document load.
  Page navigation, filters and repeat visits do not replay it. Its 112px width reduces
  to 48px below 560px content width, hiding the baseline and endpoint.
- Native navigation rows supply selection feedback directly. The moving vertical
  marker and its geometry observer were removed following the owner's recording.
  Navigation icons stay still.
- Native filter menu contents scale from 0.99 at the trigger edge and fade over 220ms.
  Disclosure contents use 220ms opacity and 2px translation; Plotly tooltips appear
  immediately. Menu container transforms and chart coordinates stay native.
  Pointer button hover stays still and press depresses 1px with 0.99 scale;
  segmented choices press to 0.99. Menus share the signal's settle
  curve; press feedback retains cubic-bezier(0.23, 1, 0.32, 1).
- Shared motion tokens live on `:root` for native portal menus. The small local
  `assets/motion.js` tracks modality and finite Web Animations once per document.
  Keyboard actions cancel active graphics, and
  subsequent pointer input restores normal feedback. Reduced-motion changes
  and hiding the document also cancel active graphics.
- Reduced-motion mode uses immediate state changes and removes spatial motion.
  Charts and KPI numbers do not animate, count up, or loop.
- Page switches keep a single inert outgoing viewport until the destination
  finishes rendering. The native selected row and a destination label acknowledge
  the request. A 180ms crossfade reveals the live destination with a subtle 5px
  upward settle. Water ripples, the horizontal loading sweep, and full-page clips
  are removed. Interrupted fades finish before the next outgoing snapshot is
  captured.
  Skeletons use
  one 900ms compositor shimmer, limited to three passes. Keyboard and
  reduced-motion handoffs remain immediate.
  Native sidebar navigation remains available, and pending destinations can be
  replaced. Shared CSS and controllers load once per document.
  See [navigation verification](../../docs/navigation-polish.md).
- CSV downloads use native deferred generation and `on_click="ignore"`: page
  navigation does not prepare CSV bytes, and downloading does not rerun the app.
- Preserve loading, missing-file, invalid-upload, and no-match recovery states.

## Material system and recorded finish

Light comes from the upper left: white highlights pair with navy-tinted offset
shadows. Filters, KPI cards, and analytical frames are raised. Fields, plot wells,
dataframes, and disclosures are recessed. Revenue uses the strongest convex navy
surface; selected navigation uses beveled logo blue. A selected segment rises
within its inset tray. The quiet findings section remains unraised to preserve
hierarchy. Native accessible controls and analytical state remain authoritative.

Panels and filters use a quieter 3px/4px shadow at 8 percent navy opacity;
the stronger metric-card elevation preserves the revenue-first hierarchy.
The 2 December Overview refinement removes repeated performance narration,
aligns ranking headers/plots/footers and uses a separate 6 percent inset shadow
for static data wells. Its five-row plots are 300px high. At phone widths, native
data evidence is paired with readable ranked rows. The revenue and product width
hierarchies, real data and analytical definitions remain. Credits and excluded
lines have separate, filter-preserving detail actions. See the
[implementation and verification](../../docs/overview-refinement.md).
The source of exact tokens is [assets/styles.css](../../assets/styles.css).
[DESIGN.md](../../DESIGN.md) records portable visual tokens and
[.impeccable/design.json](../../.impeccable/design.json) carries depth, motion,
responsive thresholds, and component examples. The implementation and
[verification record](../../docs/skeuomorphic-redesign.md#verification) supersede
the former flat panel treatment, while preserving the earlier research and
analytical scope above. The finish received an independent SHIP review with no
required fixes; the context engine and detector were unavailable.

## Preservation boundary

Do not change the data processing, metrics, duplicate policy, comparison dates,
raw workbook, notebooks, Python environment, or dependencies for this visual pass.
No deployment, commit, or push is part of this work.
