# Design Brief — Harbour Street Legal Clinic

Target story: US-3 (coordinator schedule dashboard), with the same palette and type scale applied to US-1 and US-2 as well.

## 1. Color palette

Three named values cover the entire site. Define them as CSS custom properties on `:root` and use them everywhere — no inline hex codes.

```css
:root {
  --color-ink:    #1E4E5F;   /* deep teal — headers, button fills, strong chrome */
  --color-bg:     #F6F3EE;   /* warm off-white — page background */
  --color-accent: #C97A30;   /* amber — focus rings, active indicators, attention spots */
  --color-text:   #2C2C2C;   /* near-black — all body copy */
  --color-surface:#FFFFFF;   /* form cards, table cells, panels */
  --color-border: #C8C2B8;   /* input borders, cell outlines */
  --color-muted:  #6B6560;   /* helper text, secondary labels */
}
```

The deliberate choice that makes this theirs: the page background is not white. `#F6F3EE` is a slightly warm, paper-toned off-white. It sits under every form and panel and immediately distinguishes the site from any framework default. Combined with the deep teal, it reads as a local, independent organization rather than a government portal or a SaaS product.

Avoid all Bootstrap default shades (`#0d6efd`, `#6c757d`, `#dee2e6`). They must not appear anywhere in the stylesheet.

## 2. Typography

**Fonts:** Load a single weight of "Lora" from Google Fonts (`font-weight: 700`) for the clinic name in the header only. Use the system font stack for everything else — it loads in zero time and is immediately legible on old Android phones.

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Lora:wght@700&display=swap" rel="stylesheet">
```

```css
body {
  font-family: system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
  font-size: 17px;          /* one step above the minimum; aids stressed readers */
  line-height: 1.6;
  color: var(--color-text);
  background-color: var(--color-bg);
}
```

**Scale (use these values exactly; do not add intermediate sizes):**

- Body: 17px / line-height 1.6
- Helper text, counters, secondary labels: 14px / line-height 1.4
- h1 (page-level title): 26px / line-height 1.25 / font-weight 700
- h2 (section heading, e.g. "Evening schedule"): 20px / line-height 1.3 / font-weight 600
- h3 (panel sub-heading, e.g. "Pending requests"): 17px / line-height 1.3 / font-weight 600
- Clinic name in header: 21px / font-family Lora / font-weight 700 / color var(--color-surface) on the teal header bar

No font-size below 14px anywhere on any page. If something feels like it needs 12px, reduce its content instead.

## 3. Visual identity — name treatment

The header bar spans the full page width, `background-color: var(--color-ink)`, `padding: 14px 24px`. It contains one element: the clinic identity block.

The identity block is an inline flex row (`display: inline-flex; align-items: center; gap: 10px`). It holds a small inline SVG mark on the left and the clinic name on the right.

**SVG mark** — a minimal balance beam, 24 × 24 px, no fill on the page (uses `currentColor` so it inherits the white text color):

```html
<svg width="24" height="24" viewBox="0 0 24 24" fill="none"
     stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
  <!-- vertical post -->
  <line x1="12" y1="4" x2="12" y2="20"/>
  <!-- horizontal beam -->
  <line x1="4"  y1="8" x2="20" y2="8"/>
  <!-- left pan -->
  <path d="M4 8 L2 14 Q4 16 6 14 Z"/>
  <!-- right pan -->
  <path d="M20 8 L18 14 Q20 16 22 14 Z"/>
  <!-- base -->
  <line x1="8" y1="20" x2="16" y2="20"/>
</svg>
```

The clinic name follows: `<span class="site-name">Harbour Street Legal Clinic</span>` — Lora 700, 21px, `color: var(--color-surface)`.

No tagline, no strapline, no decorative border under the header, no drop shadow on the header bar. The header is intentionally flat and direct.

## 4. Button style

**Primary action button** (e.g. "Submit request", "Sign in"):

```css
.btn-primary {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 10px 24px;
  background-color: var(--color-ink);
  color: var(--color-surface);
  font-size: 17px;
  font-weight: 600;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}
.btn-primary:hover {
  background-color: #163844;   /* 12% darker than --color-ink */
}
```

**Topic choice buttons** (tenancy / employment / family / debt — rendered as `<button type="button">` toggles, not radio inputs):

The four buttons sit in a 2 × 2 grid on mobile and a single row on desktop. They must feel like physical choices — large, padded, human. Do not render them as `<select>` elements or inline radio buttons.

```css
.topic-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 56px;
  padding: 14px 20px;
  background-color: var(--color-surface);
  color: var(--color-ink);
  font-size: 17px;
  font-weight: 500;
  border: 2px solid var(--color-ink);
  border-radius: 8px;
  cursor: pointer;
  text-align: center;
}
.topic-btn:hover {
  background-color: #EAF0F2;   /* very pale teal tint */
}
.topic-btn[aria-pressed="true"],
.topic-btn.selected {
  background-color: var(--color-ink);
  color: var(--color-surface);
  border-color: var(--color-ink);
}
```

The same approach applies to the preferred session date buttons. The "No date preference" option is selected by default (`aria-pressed="true"` and `.selected` class on page load).

**Secondary / ghost button** (e.g. "Cancel", "Unassign"):

```css
.btn-ghost {
  min-height: 44px;
  padding: 10px 20px;
  background: transparent;
  color: var(--color-ink);
  font-size: 16px;
  font-weight: 500;
  border: 1.5px solid var(--color-border);
  border-radius: 6px;
  cursor: pointer;
}
.btn-ghost:hover {
  border-color: var(--color-ink);
  background-color: #EAF0F2;
}
```

## 5. Form layout

Forms are single-column, `max-width: 480px`, centered with `margin: 0 auto`. The form card sits on `background-color: var(--color-surface)`, `padding: 28px 24px`, `border-radius: 8px`. On mobile (< 480px) the card edge-to-edge with `border-radius: 0` and `padding: 20px 16px`.

**Label–field pairing:**

Each field is wrapped in a `<div class="field">` with `margin-bottom: 20px`. The label comes first (`display: block; font-weight: 600; font-size: 16px; margin-bottom: 6px; color: var(--color-text)`), then the input.

```css
.field input[type="text"],
.field input[type="email"],
.field input[type="tel"],
.field textarea {
  display: block;
  width: 100%;
  height: 48px;             /* inputs; textarea overrides this */
  padding: 0 14px;
  font-size: 17px;
  color: var(--color-text);
  background-color: var(--color-surface);
  border: 1.5px solid var(--color-border);
  border-radius: 6px;
  box-sizing: border-box;
  appearance: none;
}
.field textarea {
  height: auto;
  min-height: 96px;
  padding: 12px 14px;
  resize: vertical;
  line-height: 1.5;
}
```

**Focus ring** — applied globally, never removed:

```css
:focus-visible {
  outline: 3px solid var(--color-accent);   /* amber */
  outline-offset: 2px;
  border-radius: 4px;   /* prevents sharp corners on the outline around rounded elements */
}
/* Remove browser default on the input's own border so there's no double ring */
.field input:focus-visible,
.field textarea:focus-visible {
  border-color: var(--color-ink);
  outline: 3px solid var(--color-accent);
  outline-offset: 2px;
}
```

**Character counter** (below the description textarea):

```css
.char-counter {
  display: block;
  text-align: right;
  font-size: 14px;
  color: var(--color-muted);
  margin-top: 4px;
}
.char-counter.warning {
  color: #B52828;   /* distinct red, 5.6:1 on --color-bg */
  font-weight: 600;
}
```

Switch `.warning` on when 50 or fewer characters remain.

**Error messages** appear directly below the field they describe, before the next `.field` block:

```css
.field-error {
  font-size: 14px;
  color: #B52828;
  font-weight: 500;
  margin-top: 4px;
}
```

Errors are paired with `aria-describedby` on the input pointing at the error element's id.

## 6. Dashboard layout

The coordinator dashboard page uses a two-panel layout. At 1024px and wider, the schedule grid sits to the left and the pending panel to the right. At 768px the pending panel stacks below the grid. No horizontal scroll at either breakpoint.

```css
.dashboard-layout {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(260px, 1fr);
  gap: 24px;
  align-items: start;
  padding: 24px;
}
@media (max-width: 768px) {
  .dashboard-layout {
    grid-template-columns: 1fr;
  }
}
```

**Schedule grid:**

The grid is an HTML `<table>` with `border-collapse: separate; border-spacing: 4px`. The first column is the time column (`width: 72px`); the remaining three columns share the remaining width equally. Table header cells (`<th>`) show lawyer names: `font-weight: 600; font-size: 15px; padding: 8px 10px; text-align: left; color: var(--color-ink)`. A second header row immediately below shows each lawyer's topic coverage in `font-size: 13px; color: var(--color-muted)`.

**Cell dimensions:** Each `<td>` has `min-height: 72px` (set via `height` on the td, or a min-height on its inner div). Width is determined by the table layout. At 1024px with the pending panel taking about 35% of the viewport and 24px gap and 24px padding each side, the grid gets roughly 580px. Time column: 72px. Three lawyer columns: `(580 - 72 - 3*4) / 3 ≈ 166px` each. That is enough to show a first name and topic.

**Empty cell:**

```css
.slot-empty {
  background-color: var(--color-bg);     /* warm off-white — not grey, not pure white */
  border: 1.5px solid var(--color-border);
  border-radius: 6px;
  min-height: 72px;
  vertical-align: top;
  padding: 8px 10px;
  cursor: pointer;         /* clickable when a request is selected for assignment */
}
.slot-empty:hover {
  background-color: #EAF0F2;
  border-color: var(--color-ink);
}
.slot-disabled {
  background-color: #EDEBE7;
  border: 1.5px solid #D4CFCA;
  cursor: not-allowed;
  opacity: 0.6;
}
```

**Assigned cell:**

The client's given name appears at the top of the cell in `font-weight: 600; font-size: 15px; color: var(--color-surface)`. The topic appears below in `font-size: 13px; color: rgba(255,255,255,0.80)`. The cell background is `var(--color-ink)` (deep teal).

```css
.slot-assigned {
  background-color: var(--color-ink);
  border: 1.5px solid var(--color-ink);
  border-radius: 6px;
  min-height: 72px;
  padding: 8px 10px;
  vertical-align: top;
  cursor: pointer;
}
.slot-assigned .slot-name  { display: block; font-weight: 600; font-size: 15px; color: #FFFFFF; }
.slot-assigned .slot-topic { display: block; font-size: 13px; color: rgba(255,255,255,0.80); margin-top: 2px; }
```

**Time column cells:** `font-size: 15px; font-weight: 600; color: var(--color-ink); vertical-align: middle; padding-right: 12px; white-space: nowrap`.

**Pending requests panel:**

The panel is a `<section>` with `background-color: var(--color-surface); border-radius: 8px; padding: 16px; border-left: 4px solid var(--color-accent)`. The panel heading ("Pending requests") uses h3 style. Each pending item is a `<button>` occupying the full width of the panel (`width: 100%; text-align: left`), with `padding: 10px 12px; border-radius: 6px; border: 1.5px solid var(--color-border); margin-bottom: 8px; background: var(--color-bg)`. When a request is selected, it gets `background-color: #EAF0F2; border-color: var(--color-ink); outline: 2px solid var(--color-ink)`.

Each pending item shows three lines of text: the given name (`font-weight: 600; font-size: 15px`), the topic and reference code on one line (`font-size: 13px; color: var(--color-muted)`), and the preferred session date if one was given (`font-size: 13px; color: var(--color-muted)`). Contact details and issue descriptions are absent from this panel entirely.

**Session selector** sits above the two-panel layout as a row of four date buttons using the same `.topic-btn` style with `min-height: 44px` and `font-size: 15px`.

**Toast notifications** (assignment confirmation, error) appear as a fixed bar at the bottom center of the viewport:

```css
.toast {
  position: fixed;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  background-color: var(--color-ink);
  color: var(--color-surface);
  font-size: 15px;
  padding: 12px 20px;
  border-radius: 6px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.18);
  z-index: 100;
}
.toast.error {
  background-color: #B52828;
}
```

## 7. Accessibility notes

**Contrast:** Every piece of body text (`var(--color-text)` on `var(--color-bg)`) achieves at least 10:1 contrast ratio, well above the WCAG AA minimum of 4.5:1. White text on `var(--color-ink)` achieves approximately 11:1. The amber `var(--color-accent)` must never be used as a text color on a white or off-white background — its contrast against `--color-bg` is below 4.5:1. Amber is used only as a focus outline stroke and as an accent border on the pending panel.

The warning/error red `#B52828` on `var(--color-bg)` achieves approximately 5.6:1, passing AA for normal text.

**Focus visible:** `outline: none` must not appear anywhere in the stylesheet. Every interactive element shows the amber focus ring (`outline: 3px solid var(--color-accent); outline-offset: 2px`) when it receives keyboard focus. This applies to all `<a>`, `<button>`, `<input>`, `<textarea>`, and `<select>` elements. The `:focus-visible` pseudo-class is used so mouse users do not see the ring on click, but keyboard users always see it.

**Color is never the only signal:** Assigned cells differ from empty cells by both color and content (a name and topic appear in assigned cells). Error states pair red text with an error message string. Attendance indicators (attended / no-show, in US-6) must pair the color indicator with a visible label or icon title, not color alone.

**Touch targets:** Every `<button>`, `<a>`, and `<input>` has a minimum clickable area of 44 × 44 px. Use `min-height: 44px` and ensure padding is not absorbed by `box-sizing` in a way that reduces the visual target below that threshold.

**Reduced motion:** Wrap the toast fade-in and any transition in `@media (prefers-reduced-motion: no-preference)` so that users who prefer reduced motion see the element appear immediately.

**Language assistance notice** (US-1 AC 6): The three-language notice on the client form must be `<p lang="...">` elements with the appropriate BCP 47 language tag (`en`, `es`, `fr`) so screen readers switch pronunciation correctly.

## 8. What NOT to do

**1. Do not use Bootstrap default colors or add Bootstrap to the project.** The site must not carry `#0d6efd` (Bootstrap primary blue), `#6c757d` (Bootstrap secondary grey), or `#dee2e6` (Bootstrap border grey) anywhere in the stylesheet. If a utility class framework is used for layout only, its color tokens must be overridden or unused. The engineering agent should write purpose-specific CSS using the named variables above, not reach for a component library that ships its own palette.

**2. Do not add a hero, banner, or introductory splash to the client form page.** The public page opens straight into the form with the clinic name in the header and a short plain-English sentence of context. No full-width image, no gradient band, no "Welcome to Harbour Street Legal Clinic" panel before the form, no centered icon-and-strapline block. Stressed clients on small phones must see the form immediately without scrolling.

**3. Do not use pill-shaped (fully-rounded) buttons.** `border-radius: 9999px` or values above 10px on buttons are a startup/consumer-app convention. This clinic uses `border-radius: 6px` on action buttons and `border-radius: 8px` on the larger topic toggle buttons. The shape should feel functional, not decorative. Rounded rectangles, not lozenges.
