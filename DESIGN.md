---
name: RetailPulse
description: A tactile retail analytics workspace in the established logo palette.
colors:
  brand-navy: "#060a23"
  brand-blue: "#2759fb"
  brand-cyan: "#3daafd"
  brand-violet: "#404efd"
  canvas: "#f5f7fd"
  surface: "#fff"
  ink: "#070c27"
  muted: "#56617b"
  selected: "#e9efff"
  border: "#dce2f0"
  control-border: "#80899f"
typography:
  body:
    fontFamily: "Arial, Helvetica, sans-serif"
    fontSize: "16px"
    lineHeight: "24px"
  control:
    fontFamily: "Arial, Helvetica, sans-serif"
    fontSize: "14px"
    lineHeight: "22px"
  headline:
    fontFamily: "Arial, Helvetica, sans-serif"
    fontSize: "30px"
    fontWeight: 600
    lineHeight: "38px"
    letterSpacing: "-0.5px"
  title:
    fontFamily: "Arial, Helvetica, sans-serif"
    fontSize: "16px"
    fontWeight: 600
    lineHeight: "24px"
  label:
    fontFamily: "Arial, Helvetica, sans-serif"
    fontSize: "13px"
    lineHeight: "20px"
  metric:
    fontFamily: "Arial, Helvetica, sans-serif"
    fontSize: "28px"
    fontWeight: 600
    lineHeight: "40px"
  metric-primary:
    fontFamily: "Arial, Helvetica, sans-serif"
    fontSize: "32px"
    fontWeight: 600
    lineHeight: "40px"
rounded:
  panel: "16px"
  control: "10px"
  well: "12px"
  segment: "6px"
spacing:
  unit: "8px"
  group: "16px"
  outer: "32px"
components:
  button-secondary:
    rounded: "{rounded.control}"
  input:
    backgroundColor: "{colors.canvas}"
    rounded: "{rounded.control}"
  navigation-selected:
    textColor: "{colors.surface}"
    rounded: "{rounded.control}"
    padding: "10px 12px"
  panel:
    rounded: "{rounded.panel}"
  revenue-card:
    textColor: "{colors.surface}"
    rounded: "{rounded.panel}"
    padding: "20px"
  segment-selected:
    textColor: "{colors.brand-violet}"
    rounded: "{rounded.segment}"
---

# Design System: RetailPulse

## Overview

**Creative North Star: "Molded instrument panel"**

Soft skeuomorphism gives the established retail analytics workspace tactile
grouping and clear state feedback. Cool white panels rise from the canvas;
fields and plots sit inside it. The navy revenue card carries the strongest
depth, while the existing analytical order stays compact and easy to scan.

The owner's 27 November 2026 dashboard reference sets the material treatment.
ENERGY 2 / RHYTHM 2 / MOTION 2 adds the owner's requested motion while keeping
analytical data steady. The canonical project
direction, analytical constraints, and brand history remain in
[MASTER.md](design-system/retailpulse/MASTER.md). Tokens here are extracted from
[assets/styles.css](assets/styles.css); update this record when that source changes.

**Key Characteristics:**

- Established navy, blue, cyan, violet, and cool white palette.
- Upper-left highlights, paired shadows, and recessed data wells.
- Revenue-first hierarchy, native controls, and restrained state motion.

## Colors

The incumbent logo supplies the blue family. Neutral surfaces carry most of the
screen; derived gradient stops simulate light without introducing a new accent.

### Primary

- **Electric blue** (`brand-blue`): active navigation, focus, and current sales.
- **Deep navy** (`brand-navy`): revenue's convex surface and shadow color family.

### Secondary

- **Clear cyan** (`brand-cyan`): revenue help icon against navy.
- **Logo violet** (`brand-violet`): selected segmented controls.

### Neutral

- **Cool canvas / white surface** (`canvas`, `surface`): recessed wells and raised frames.
- **Navy ink / muted blue-gray** (`ink`, `muted`): primary and supporting text.
- **Pale selected blue** (`selected`): hover and KPI grouping.
- **Quiet border / control boundary** (`border`, `control-border`): region rules and discoverable fields.

**The Palette Rule.** Keep the brand primitives intact; derive highlights and
shadows from the existing palette. Preserve native signed delta semantics.

## Typography

Arial with Helvetica and sans-serif fallbacks keeps reporting local and familiar.
The shared `--rp-type-*` and `--rp-leading-*` tokens define each text role.
Page titles use 30px / 38px, sections 16px / 24px, body 16px / 24px,
controls 14px / 22px, and all captions and metric labels 13px / 20px.
Chart axes/legends and navigation group headings use the compact 12px role.
Brand text uses 18px / 24px. Weight 600 identifies headings and metric values;
body and control text use regular weight. Figures use tabular numerals.

The primary KPI uses 32px / 40px and other metrics 28px / 40px, including
secondary credit and quality measures. Below 560px content width, all metrics
use 20px / 32px. Phone page titles use 26px / 34px, and inputs retain 16px text
to avoid focus zoom. Selected filter labels wrap.

Navigation and action icons use the existing Material Symbols Rounded font at
18px, weight 400, unfilled, optical size 20. Native header/field utilities use
20px; compact help icons use 16px. Navigation glyphs have an empty CSS content
alternative so accessible names remain the existing page labels. Native chart
and table utility controls retain their framework behavior.

## Layout

The main container stops at 1600px, with 72px top and 32px side/bottom padding.
At the 760px viewport threshold, side/bottom padding becomes 16px. Group gaps
follow the spacing tokens. At 900px content width, KPIs and filters wrap into
two columns while chart rows stack; at 560px, long filter controls and trend
controls stack. At 320px content width, KPIs use one column. Wide tables scroll
inside their own boundary. Sidebar collapse and the phone drawer remain native.

### Sales page roles

Sales Overview owns the four sales KPIs, a concise selected-period comparison,
top-five invoice-item and country rankings, and a compact credit summary.
Sales Analysis owns the metric-selectable trend, period comparison table,
exportable date breakdown, record drilldowns, and detailed recorded credits.
Single-month selections offer daily and weekly grouping; monthly grouping is
available across calendar months. Both pages retain the shared filters and
existing metric definitions. Overview's summary uses open spacing rather than
an additional raised panel; the established palette and materials remain.

Overview uses one comparison line with a tertiary Sales Analysis action. Source
filename and coverage details sit in Dataset & methodology; the visible context
keeps historical status, the data cutoff and GBP. Row count and duplicate policy
remain beside the filters. The repeated performance narrative is removed.

Desktop ranking panels share a 56px header, 300px plot, 40px supporting-note area
and aligned footer. The existing 1.4:1 product/country width ratio and wider navy
revenue KPI remain intentional. Product labels wrap; stock codes stay in hover,
tables and record pickers. Country plots have a fixed revenue/share label column.
Under 560px content width, rankings become five readable rows with full names,
product codes and exact values. Native data disclosures and record pickers
remain available; expanded disclosures take the full panel width.

Credits use an unraised strip with exact value, invoice count and a direct
detail action. Its action focuses the credit section without animated scrolling.
Excluded lines have their own scoped Explorer action. Both preserve global
filters and duplicate policy. Context-scoped focus requests expire on the next
run, including errors and empty selections. The shared app uses the viewer toolbar.

## Elevation & Depth

Paired upper-left white highlights and lower-right navy shadows raise filters,
KPI cards, and analytical panels. Filters and panels use a quieter 3px/4px
shadow at 8 percent navy opacity so metrics retain stronger elevation.
Inset shadows recess fields, plots, tables,
and disclosures. Revenue uses a convex navy gradient with a stronger edge;
selected blue navigation is beveled. Exact shadow recipes and timings live in
[the sidecar](.impeccable/design.json), extracted from the stylesheet.
Overview's static plot wells and disclosures use the separate `--rp-data-inset`
token at 6 percent navy opacity; editable controls retain their stronger boundary.

**The Material Rule.** Depth groups a task or communicates a state; charts and
KPI values remain stable. The quiet findings section retains a simple top rule.

## Shapes

Panels use the broadest curve; controls and disclosures use the tighter control
curve. Plot wells and segmented trays use the well radius, with smaller choices
inside. Keep this radius variation and visible input boundaries.

## Components

- **Buttons:** raised neutral gradient; pressing reverses to inset with 1px
  downward feedback and 0.99 scale over 140ms. Primary actions share the press
  feedback. Disabled buttons lose their shadow. Principal controls
  retain a 44px minimum height.
  Pointer hover keeps the target still and blends the base color beneath a
  fixed translucent material gradient over 160ms.
- **Fields:** inset canvas surface, visible control border, native editable
  semantics, and wrapping selected tags. Preserve native disabled/error states.
- **Navigation:** the existing six-page radio owns state. Selected rows are
  beveled blue with white labels; fine-pointer hover adds an inset treatment.
  A single blue marker tracks the selected row over 240ms using transform only.
  Its position follows native selection and resizing, with immediate keyboard
  and reduced-motion updates. Navigation icons stay still.
- **Panels and KPIs:** raised frames; navy revenue remains the focal point,
  with tinted supporting metrics. Plot/data regions sit in recessed wells.
- **Segments:** selected choices rise within an inset tray and use violet text
  and border. The native selected state remains authoritative.
- **Focus and motion:** visible blue outlines (3px, 2px offset), 160ms state
  feedback, and 140ms press feedback. Titles remain still. A 112px by 48px inset
  signal tile echoes the three logo bars and adds a finite baseline sweep and
  endpoint reveal. These are brand geometry, with no analytical meaning. The
  sequence uses 220ms transform/opacity animations with 30ms offsets and settles
  within 280ms on the first document load. Page navigation, filters and repeat visits do
  not replay it. Below 560px content width, the tile reduces to 48px and hides
  the baseline. Pointer menus scale from 0.99 at their trigger edge over 220ms;
  disclosures use 220ms opacity with 2px translation, and analytical tooltips appear
  immediately. Keyboard input and reduced-motion preferences cancel active
  graphics and use immediate states. The signal and menus use the
  gentler `cubic-bezier(0.32, 0.72, 0, 1)` settle curve; press feedback retains
  `cubic-bezier(0.23, 1, 0.32, 1)`. Motion tokens live on `:root` so portal menus inherit them;
  `assets/motion.js` uses native Web Animations and guarded observers without a
  library or rerun event-listener duplication. Charts and values do not animate.
- **Page handoff:** `assets/page-flow.js` retains one inert copy of the outgoing
  main viewport while Streamlit streams the destination. The sidebar remains
  available. The outgoing copy stays still and fully legible, with a destination
  label while data renders. Once ready, it fades over 180ms while two visible
  water ripples expand inside the content over 280ms, with a 24ms overlap. The
  native destination is never cloned for the regular reveal. The ripple uses
  five SVG nodes and transform/opacity, with non-scaling strokes. Sidebar clicks
  project the origin into the content so the ripple remains visible. Interrupted
  fades preserve their visible composition as the next outgoing frame. There
  is no horizontal loading sweep or moving sidebar marker; the selected native
  navigation row supplies immediate feedback. Cards, chart marks, and rows stay steady.
  New requests replace the pending destination. Keyboard and reduced-motion
  handoffs remain immediate. Refresh keeps the startup skeleton; same-page
  filtering keeps measured result placeholders. Shared CSS and controllers load
  once per document, and CSV generation happens on the download click. A single
  900ms compositor shimmer passes over loading surfaces at most three times.
  Static skeletons remain available for keyboard and reduced-motion use. Local
  workbook parsing can reuse a fingerprinted, ignored Parquet cache; uploads
  remain in memory.

## Do's and Don'ts

### Do

- Do preserve logo primitives, analytical hierarchy, and native control semantics.
- Do use raised grouping and inset wells consistently with upper-left lighting.
- Do preserve wrapping filter labels, explicit focus, and reduced-motion behavior.

### Don't

- Don't turn static KPI cards into apparent actions with hover motion.
- Don't replace real data, metric definitions, navigation, or existing assets for a visual change.
- Don't add looping decoration, animate numerical data, or introduce an unrelated accent.

## Loading states

The initial HTTP document includes a static light skeleton for the app shell,
filters, KPI cards and chart wells before the frontend loads. It follows the
existing navy revenue hierarchy and responsive grouping, then hands over to
the selected page's complete loading layout or ready content. Errors and dialogs
also release it. Its shapes are inert and hidden from assistive technology,
with one loading status announcement and no shimmer or forced wait.

First-load placeholders follow the current page's native grouping and share
column ratios, labels, chart heights, row heights, typography, and material
tokens with the completed view. Overview retains its summary and top-five
rankings; Sales Analysis starts with trends; Explorer starts with its records.

On slower reruns, mask real content in place so text wrapping and component
dimensions remain authoritative. Keep controls available, hide placeholder
shapes from assistive technology, announce loading once, and restore states on
completion or disconnect. Use static bars and recessed chart/table wells;
avoid shimmer, numerical animation, and forced waits. The 180ms feedback delay
does not delay calculations. Suppress native stale-opacity fading only while
the skeleton is active. See [loading implementation and verification](docs/skeleton-loading.md).
