# CSS Layout, Explained Simply

How boxes get placed on a page — and why they sometimes don't behave.
A plain-language companion to `frontend-ui-craft/reference/04-layout-responsive.md`.

## The mental model

Every layout result comes from the same short chain:

1. **`display`** decides what kind of box an element creates — or that it creates no box.
2. The **parent's formatting context** decides how those boxes are arranged.
3. **Writing mode and direction** define which way "inline" and "block" run.
4. **Sizing and overflow rules** decide what happens when content doesn't fit.

Two words carry most of the weight:

- **Block-level** boxes stack along the block axis; **inline-level** boxes flow together along the inline axis and wrap into lines.
- **Formatting context** is the rulebook a box uses to arrange its children. An **independent** formatting context keeps its floats and margins from leaking across its boundary.

The browser can also generate **anonymous boxes** — real boxes that have no HTML element behind them.

---

## 1. Normal flow

Normal flow is the default: block boxes stack along the block axis, inline content flows and wraps into lines, and an auto-width block fills the available inline space. Adjacent block margins may collapse.

Staying in flow is usually what you want. `position: relative` stays in flow (it just shifts visually); floats and `absolute`/`fixed` positioning leave flow.

- "Blocks stack vertically" is only true along the **block axis** — vertical writing modes stack blocks horizontally.
- Margin collapse between adjacent blocks is normal, not a bug.
- Absolute-positioning everything breaks when text changes, screens resize, or someone tabs through the page.

---

## 2. `display`

Every `display` value combines an **outer** role (how the box sits in its parent) with an **inner** role (how it lays out its children).

| Value | What it does |
|---|---|
| `block` / `inline` | Normal flow; fills a row / flows with text |
| `inline-block` | Flows inline, but accepts width, height, and box spacing |
| `flex` / `inline-flex` | One-dimensional layout (row or column) |
| `grid` / `inline-grid` | Two-dimensional layout |
| `flow-root` | A normal block that establishes its own BFC (section 3) |
| `none` | Creates no box — element and descendants vanish from layout and the accessibility tree |
| `contents` | Removes the element's own box; children keep rendering |

Children of flex and grid containers are **blockified** — their `display` behaves like a block even if declared `inline`.

**`hidden` is not just CSS.** The HTML `hidden` attribute is semantic state; CSS can override it. `hidden="until-found"` uses `content-visibility: hidden`, still generates a box, and lets the browser reveal the content via find-in-page or a fragment link. Don't replace either with `display: none`.

**`display: contents` is risky.** Only the wrapper's own box disappears; children and pseudo-elements remain. Browsers have repeatedly gotten its accessibility behavior wrong, hiding elements from assistive tech. Avoid it on semantic or interactive elements — buttons, links, lists, headings, form controls, tables, custom elements — unless tested.

---

## 3. Block formatting context (BFC)

A BFC is a self-contained block region. It contains its own floats, blocks outside floats from intruding, and stops its internal margins from collapsing through its edges.

| Creates a BFC | Trade-off |
|---|---|
| `display: flow-root` | Clean — no clipping, no scrollbars |
| `overflow: hidden` / `auto` / `scroll` | Clips content and/or adds scrollbars |
| Float, `position: absolute` / `fixed` | Takes the box out of normal flow |
| `inline-block`, table cells | Context applies to their contents |
| Flex / grid items | Independent context for their contents; the item itself still lives in the parent flex/grid context |

**Two traps:**

- `overflow: clip` clips but does **not** create a BFC. Want both? Use `display: flow-root` with `overflow: clip`.
- `overflow: hidden` cuts off focus rings, shadows, dropdowns, and tooltips. `display: flow-root` contains floats without that cost.

---

## 4. Inline formatting context (IFC)

Any block container holding only inline content puts it in an IFC: inline boxes flow along the inline axis and wrap into **line boxes**. A line box includes a **strut** from the block's font and line-height, so a line can be taller than any individual item in it.

This explains two classic mysteries:

- **Gap under an inline image.** Images sit on the text baseline, leaving room below for descenders (g, p, y). Make standalone images `display: block`.
- **Gap between `inline-block` elements.** Whitespace in your HTML becomes a rendered space. That's inline layout — not an anonymous flex item.

`vertical-align` aligns boxes inside a line box. It applies to **inline-level and table-cell boxes only** — block-level boxes ignore it, and flex/grid items are aligned with `align-items` / `align-self` instead. Avoid the `line-height: 0` trick for image gaps; it inherits and damages nearby text.

---

## 5. Anonymous boxes

When the HTML lacks structure the layout rules need, the browser fills it in — creating boxes you can't select or style directly.

- A direct text node **with content** inside a flex or grid container becomes an anonymous flex/grid **item** (with its own gap and alignment). This is why stray text or un-wrapped text in a button row shows up as an extra item.
- **Whitespace-only** text between flex/grid items is not rendered.
- Inline runs beside block children get wrapped in anonymous block boxes, and malformed table markup gets anonymous wrappers and cells to repair it.

If text needs its own styling, wrap it in a real element.

---

## 6. Writing modes and direction

Two properties do different jobs:

- **`writing-mode`** sets line orientation and **block** flow. `horizontal-tb` stacks top to bottom; `vertical-rl` stacks right to left; `vertical-lr` stacks left to right.
- **`direction`** (`ltr` / `rtl`) sets the **inline** base direction — the reading direction within a line.

So `writing-mode: vertical-rl` is **not** an RTL switch: in that mode, lines still read down with LTR inline direction by default. For Arabic or Hebrew, use `<html dir="rtl">` or `direction: rtl` in CSS.

Changing `writing-mode` can also change box generation and formatting-context behavior, so check the layout — not just the glyphs.

---

## 7. Logical properties

Logical properties express spacing, sizing, and offsets as **inline/block start and end**, so one stylesheet adapts to writing mode and direction automatically:

- `margin-inline`, `padding-block` — spacing along the axes
- `inline-size`, `block-size` — dimensions along the axes
- `inset-inline-start`, `inset-block-start` — offsets for positioned boxes
- `border-inline-start`, etc.

| Context | Block-start | Inline-start |
|---|---|---|
| Horizontal, LTR | Top | Left |
| Horizontal, RTL | Top | Right |
| Vertical right-to-left, LTR | Right | Top |
| Vertical right-to-left, RTL | Right | Bottom |

`block-start`/`end` depend on writing mode; `inline-start`/`end` depend on both writing mode and direction.

Two caveats: `inset-*` only affects positioned elements (`position` other than `static`), and physical properties are still right for genuinely physical effects (like a shadow cast down and right). Test both direction and writing mode when building for internationalization.

---

## 8. Overflow: when content doesn't fit

Overflow usually comes from one of three constraints:

1. **An item won't shrink.** Flex items (and some grid items) have a content-based automatic minimum. A long word can hold the row open. Add `min-width: 0` (or `min-height: 0` in a column) to let it shrink.
2. **A grid track won't shrink.** Bare `1fr` has an automatic minimum and grows for content. Use `minmax(0, 1fr)`.
3. **Text can't break usefully.** `overflow-wrap: break-word` breaks visually but does **not** count those breaks when computing intrinsic (minimum) sizes. `overflow-wrap: anywhere` does. Use it when an intrinsically sized grid or flex item must shrink.

```css
.grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 2fr);
}

.cell {
  min-width: 0;
  overflow-wrap: anywhere;
}

.ellipsis {
  min-width: 0;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
```

Remember: `min-width: 0` permits shrinking — it doesn't wrap text or stop painting outside the box. And `overflow: hidden` hides the symptom, not the cause.

---

## 9. Height: `auto`, percentages, and `min-height`

`height: auto` is content-driven. A percentage height resolves against the containing block's height — and if that containing block has no **definite** height, the percentage behaves as `auto` (and a percentage `min-height` is treated as `0`).

That's why this fails:

```css
/* Parent has no definite height for normal-flow children */
.parent { min-height: 100vh; }
.child  { height: 100%; }   /* behaves like auto */
```

`min-height` is a floor for the element itself; it does not make child percentage heights resolve against it. Fix it by putting the floor on the element that needs to grow, or by giving the parent a definite height:

```css
.panel     { min-height: 100dvh; }      /* floor directly on the panel */
.app-shell { height: 100dvh; }          /* definite parent */
.app-main  { height: 100%; }            /* now 100% resolves */
```

Other consequences of the same rule:

- Grid `1fr` rows only distribute free space when the grid container has a definite height — an auto-height grid won't become viewport height.
- `aspect-ratio` links one dimension to the other.
- Absolutely positioned boxes resolve percentages differently, through the positioning model.

---

## 10. Debugging layout

Most layout bugs are one property interacting with its context — not a wrong layout system. Work the chain:

1. **Box and context:** computed `display`, `position`, `writing-mode`, `direction`.
2. **Containing block:** nearest positioned/transformed ancestor, or the writing mode for logical values.
3. **Ancestors:** `overflow`, fixed sizes, min/max sizes, flex/grid sizing, containment.
4. **The item:** automatic minimum, `min-width`/`min-height`, intrinsic size, wrapping.
5. **Real geometry:** rendered dimensions, `scrollWidth` vs `clientWidth`, box edges.
6. **Semantics separately:** when `display` or `contents` changed, check the accessibility tree.

Test one change at a time; temporary `outline` shows boxes without affecting layout.

| Symptom | Likely culprit |
|---|---|
| Parent collapses around floated children | Needs a BFC — `display: flow-root` |
| Gap under inline image / between inline-blocks | Baseline space / HTML whitespace in an IFC |
| Row items won't align with `vertical-align` | Use flex/grid alignment instead |
| Extra unexpected item in flex/grid | Stray text node → anonymous item |
| Long URL widens a row | `min-width: 0`, `minmax(0, 1fr)`, `overflow-wrap: anywhere` |
| `height: 100%` does nothing | Parent has no definite height |
| Dropdown or focus ring clipped | An ancestor's `overflow` |
| Screen reader misses a wrapper's role | `display: contents` on a semantic element |

---

## Copy-paste fixes

```css
.parent      { display: flow-root; }              /* contain floats cleanly */
.flex-item   { min-width: 0; }                    /* allow shrinking */
.grid        { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.text        { overflow-wrap: anywhere; }         /* break and shrink */
.shell       { height: 100dvh; }                  /* definite viewport height */
.card        { padding-inline: 1rem; margin-block: 1rem; } /* logical spacing */
```

## Go deeper

- [CSS 2.2 — Visual formatting model](https://www.w3.org/TR/CSS22/visuren.html) and [model details](https://www.w3.org/TR/CSS22/visudet.html)
- [CSS Display Level 3](https://www.w3.org/TR/css-display-3/)
- [CSS Writing Modes Level 4](https://www.w3.org/TR/css-writing-modes-4/)
- [CSS Text Level 4 — `overflow-wrap`](https://www.w3.org/TR/css-text-4/#overflow-wrap-property)
- [MDN — Block formatting context](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_display/Block_formatting_context)
- [Adrian Roselli — Display: Contents Is Not a CSS Reset](https://adrianroselli.com/2018/05/display-contents-is-not-a-css-reset.html)
