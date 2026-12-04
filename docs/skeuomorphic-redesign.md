# Skeuomorphic RetailPulse

27 November 2026. The owner requested the attached soft, sculpted dashboard
reference while retaining the RetailPulse palette. Anti Slop runs during
implementation; UI UX Pro Max's neumorphism guidance and Impeccable's Operate
guidance inform the material treatment. The context engine is unavailable, so
the existing code and `design-system/retailpulse/MASTER.md` supply project context.

## Direction contract

THESIS: Give the existing analytical workspace the feel of a molded instrument
panel. Revenue remains the first reading point, followed by the full-width trend
and supporting product and country analysis.

OWN-WORLD: Preserve cool white, navy, electric blue, cyan, and violet. Light comes
from the upper left. Paired highlights and offset shadows raise panels; inset
shadows recess charts, fields, and data disclosures. No new visual assets.

STORY: An analyst selects a period, compares positive sales, and traces changes
to source records. Existing data, text, navigation, and metric definitions remain.

FIRST VIEWPORT: Retain the sidebar, page heading, shared filter tray, and four
KPIs. The navy revenue card has the strongest depth. The trend sits in a recessed
plot well beneath its controls. Supporting panels inherit the same material.

FORM: Owner-pinned reference; code-led implementation of soft skeuomorphism.
ENERGY 2 / RHYTHM 2 / MOTION 1. A pressed button reverses from raised to inset;
keyboard focus stays explicit blue. No concept selection is needed because the
owner supplied both the aesthetic and palette constraint.

FINISH: Review desktop and phone renders, exercise native controls, run existing
tests, and record observed outcomes. Preserve existing assets and document the
finished token system.

## Purpose of the treatments

- Raised filters and analytical panels group tasks and separate evidence regions.
- Inset fields and plots distinguish editable controls and data from panel frames.
- A convex navy revenue card preserves the established primary KPI hierarchy.
- Raised selected segments and depressed button feedback communicate state.
- All gradient stops derive from the existing palette; highlights simulate light.
- Native semantics, control borders, visible focus, and reduced motion remain.

## Verification

Completed locally on 27 November 2026 against the original UCI Online Retail
workbook. Existing pytest suite: **84 passed in 15.94s**. Browser checks recorded
no console or page errors. The independent finish review returned **SHIP**, with
no required fixes. The context engine and detector were unavailable; project
context was read manually and an independent reviewer inspected the finish.

Default November 2011 results matched before and after the material change:
revenue **£1,509,496.33**, **2,769** orders, **£545.14** AOV, and **754,507** units.

Observed interactions covered all six navigation destinations, weekly revenue
aggregation, opening and escaping the date dialog, France country selection and
reset, WHITE HANGING HEART product selection, revenue data disclosure, duplicate
policy changes and restoration, sales credit tabs, explorer transaction search,
audit scope disabling/enabling Reset, and mobile sidebar navigation. Keyboard
focus showed a 3px outline; reduced motion produced 0s control transitions.

No page overflow or clipped KPI values were observed at viewport widths of 375,
390, 768, 1024, 1280, and 1440px. These checks cover the recorded flows and widths;
they do not claim every possible data combination or interaction was exercised.
Measured contrast: white against the lightest selected navigation blue
(#3463FB), **4.86:1**; muted text on #E9EFFF, **5.38:1**; control boundary against
the canvas, **3.27:1**.

### Anti Slop delivery gates

- Direction: owner-pinned sculpted reference, retained logo palette, explicit
  ENERGY 2 / RHYTHM 2 / MOTION 1, and molded instrument-panel motif.
- Purpose: raised groups, inset data/control wells, convex revenue hierarchy,
  beveled navigation, and press feedback each have the purpose recorded above.
- Identity and composition: existing analytical order and real workbook values
  remain; navy revenue is the focal point and blue identifies active navigation.
- Craftsmanship: recorded navigation, filtering, disclosure, keyboard, reduced
  motion, responsive, and regression checks passed within the stated scope.
  No generated assets were introduced; the existing logo is unchanged.

### Evidence

All images are **viewport captures**, including captures after scrolling inside
Streamlit's internal scroller. They are not full-page captures.

- [Desktop overview](evidence/skeuomorphism/desktop.png) and
  [desktop details](evidence/skeuomorphism/desktop-details.png).
- [Phone overview](evidence/skeuomorphism/phone.png),
  [phone trend](evidence/skeuomorphism/phone-trend.png), and
  [phone quality center](evidence/skeuomorphism/quality-phone.png).
- [Tablet](evidence/skeuomorphism/tablet.png).
- [Interaction and responsive results](evidence/skeuomorphism/checks.json) and
  [independent finish review](evidence/skeuomorphism/review.md).
