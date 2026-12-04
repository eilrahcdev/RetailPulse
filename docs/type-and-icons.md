# Typography and icon consistency

27 November 2026. Follow-up to the approved skeuomorphic design. The existing
palette, surfaces, calculations, navigation state, and data remain intact.
The owner's Anti Slop during mode and the installed Impeccable polish and
UI UX Pro Max guidance inform this pass.

## Shared roles

`assets/styles.css` defines one Arial/Helvetica/sans-serif text family and shared
size/line-height tokens. The native theme and Plotly already use Arial; chart
axes and legends retain their compact 12px role and tooltips 13px.

| Role | Size / line height |
| --- | --- |
| Page title | 30 / 38px; phone 26 / 34px |
| Section title / body | 16 / 24px |
| Controls | 14 / 22px; phone inputs 16px to avoid focus zoom |
| Captions / metric labels | 13 / 20px, including sidebar text |
| Navigation group headings | 12 / 18px |
| Primary KPI | 32 / 40px |
| Other metrics, including credits and quality | 28 / 40px |
| All metrics below 560px content width | 20 / 32px |

Visible metric text inherits its container's type role. Long metric labels
wrap instead of truncating, including Average Order Value on a phone.

Navigation now uses the same existing Material Symbols Rounded font as action
icons, replacing the custom SVG masks. Navigation/action symbols use 18px,
weight 400, unfilled, optical size 20. Header and field utilities use 20px;
compact native help icons use 16px. Decorative navigation symbols use an empty
CSS content alternative. No new font download, icon dependency, or asset is added.

## Verification

- Existing test suite: **84 passed in 16.16s**.
- Chrome checked all six pages at **1440, 768, and 375px**: 18 page/width cases.
  Measured actual visible metric text, heading/control/caption fonts and sizes,
  chart text, loaded icon font, and navigation icon roles.
- No page overflow, clipped metric values, Streamlit exceptions, or browser
  console/page errors in the recorded cases.
- Keyboard ArrowDown changes Overview to Sales Analysis. Reset retains its
  visible 3px keyboard outline. Phone navigation opens and closes.
- Chrome's accessibility tree confirms all six original page names; decorative
  glyphs do not add icon names to radio labels.
- The country popup retains Arial as its primary font and 14px control sizing.
  Native framework fallback fonts remain behind Arial in that portal.
- All four saved captures were opened and inspected after the final fixes.
  They show selected viewports, rather than full-page coverage.
- Design YAML and JSON parse, and `git diff --check` passes. The unavailable
  Impeccable engine/detector was not used or claimed as a successful check.

[Measured checks](evidence/type-icons/checks.json),
[desktop](evidence/type-icons/desktop.png),
[phone](evidence/type-icons/phone.png),
[phone navigation](evidence/type-icons/phone-navigation.png), and
[quality metrics](evidence/type-icons/quality-desktop.png).

The updated role definitions are recorded in [DESIGN.md](../DESIGN.md),
[the canonical system](../design-system/retailpulse/MASTER.md), and the
Impeccable design sidecar. These checks cover the stated real-workbook flows,
viewports, and Chrome environment; they do not claim every possible data state.
