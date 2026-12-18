# D04 · §2 Flexbox — 14 concepts

### Concepts

1. `LAY.02.01` — **Main axis vs cross axis** `[P0]`
2. `LAY.02.02` — **justify-content** `[P0]`
3. `LAY.02.03` — **align-items** `[P0]`
4. `LAY.02.04` — **align-self** `[P1]`
5. `LAY.02.05` — **flex-grow** `[P1]`
6. `LAY.02.06` — **flex-shrink** `[P1]`
7. `LAY.02.07` — **flex-basis** `[P1]`
8. `LAY.02.08` — **flex shorthand** `[P1]`
9. `LAY.02.09` — **gap** `[P0]`
10. `LAY.02.10` — **Wrapping** `[P1]`
11. `LAY.02.11` — **min-width: 0** `[P0]`
12. `LAY.02.12` — **Order** `[P2]`
13. `LAY.02.13` — **Nested flex pitfalls** `[P1]`
14. `LAY.02.14` — **Flex vs grid choice** `[P0]`

### Quick Reference

- `LAY.02.01` **Main axis vs cross axis** [P0] · Why: flex sizing and alignment are axis-relative. Apply: `flex-direction` sets the main axis (`row` is default and follows the inline axis; `column` follows the block axis), and `flex-wrap` controls cross-axis line flow; use `justify-content` on the main axis, `align-items`/`align-self` per line, and `align-content` across lines on the cross axis. Fails: expecting `align-items` to center horizontally in a row (it is vertical there); in a column, `align-items` is horizontal and `justify-content` is vertical.
- `LAY.02.02` **justify-content** [P0] · Why: distributes positive free space along the main axis after flexing and auto margins. Apply: `normal` initial (packs at the start in flex), `center`, `space-between/around/evenly`, `safe center`; `flex-start/flex-end` follow flex main-start/end and flip with `row-reverse`, while `start/end` follow writing mode/direction. Fails: `space-between` with one item (falls back to a start alignment), or expecting it to work when `flex-grow` or an auto margin has consumed all free space.
- `LAY.02.03` **align-items** [P0] · Why: aligns items on the cross axis within each line. Apply: `normal` initial (behaves as `stretch` for flex items), `center`, `flex-start/flex-end`, logical `start/end` and `self-start/self-end`, `baseline`/`first baseline`/`last baseline` for text rows, and `safe center` for overflow safety. Fails: expecting `stretch` with a fixed cross size or auto cross-axis margin, or expecting geometric `center` to optically center icon ink and text glyphs; use baseline, line-height, padding, or a small optical adjustment when needed.
- `LAY.02.04` **align-self** [P1] · Why: per-item cross-axis override. Apply: `auto` initial delegates to the parent’s `align-items`; set a concrete value on one child to override (for example `align-self: center`); use auto margins for per-item main-axis pushes because `justify-self` is ignored in flexbox. Fails: wrapper hacks for one item, expecting `align-self` to work with an auto cross-axis margin (it is ignored), or trying to use it on the main axis.
- `LAY.02.05` **flex-grow** [P1] · Why: shares positive free space proportionally to grow factors. Apply: `flex: 1 1 0` plus `min-width: 0` and consistent `box-sizing` for equal columns; use `flex: none` or `flex: 0 0 auto` for fixed rails because `flex-grow: 0` alone still allows shrinking. Fails: `flex-grow: 1` alone (basis stays `auto`, so content widths differ), or `flex: 1` with long-content auto-minimum floors; `flex: 1` itself normally equalizes when the main size is definite and minimum floors are cleared.
- `LAY.02.06` **flex-shrink** [P1] · Why: removes negative free space on the main axis when the container is constrained. Apply: `flex-shrink: 0` or preferably `flex: none` on fixed-size icons/avatars (zero shrink can overflow rather than shrink); default is `1` for all flex items; shrinking is weighted by flex base size × shrink factor and stops at the automatic minimum, so pair shrinking text with `min-width: 0` in rows or `min-height: 0` in columns. Fails: a shrinkable icon wrapper being squashed in a tight row; in a column, `flex-shrink` affects height, not width, so protect cross sizes separately.
- `LAY.02.07` **flex-basis** [P1] · Why: sets the flex base size on the main axis before grow/shrink. Apply: `auto` (initial) uses the main-size property (`width` in a row, `height` in a column), then content if that is `auto`; `content` ignores the main-size property; `0` (rather than `0%`) gives deterministic zero bases in indefinite containers; min/max still clamp, and `box-sizing` controls what the basis measures. Use `flex: 1 1 0` plus `min-width: 0` for equal columns. Fails: assuming `auto` ignores `width`, or assuming a non-`auto` `flex-basis` fights `width`—it overrides it for the flex base size; `auto` is what defers to it.
- `LAY.02.08` **flex shorthand** [P1] · Why: resets all three components and fills omitted values differently from the longhands, causing bugs. Apply: `initial`/no declaration = `0 1 auto`; `auto` = `1 1 auto`; `none` = `0 0 auto`; `flex: 1` = `1 1 0%`; use `flex: 1 1 0` when the `0%` versus indefinite-container difference matters. Fails: assuming `flex: 1` preserves content width (it resets basis to `0%`; `flex: auto` preserves content basis), assuming `flex-grow: 1` equals `flex: 1` (basis stays `auto`), or calling `flex: 1 1 auto` the default.
- `LAY.02.09` **gap** [P0] · Why: internal gutters without margin hacks. Apply: `gap` (one value for both axes; two values are `row-gap` then `column-gap`), `row-gap`, and `column-gap`; in horizontal writing mode, row flex uses `column-gap` between items and `row-gap` between wrapped lines, while column flex uses `row-gap` between items and `column-gap` between wrapped lines. Fails: doubled spacing from gap plus margins; expecting gap to add outer padding (it works only between items/lines and never collapses); or assuming the first gap value is always the main-axis gutter.
- `LAY.02.10` **Wrapping** [P1] · Why: reflow into multiple lines when space runs out. Apply: `flex-wrap: wrap` (initial is `nowrap`) with a non-zero preferred `flex-basis` such as `flex: 1 1 16rem` or `flex-basis: min(100%, 16rem)`; use `gap` and `align-content` for wrapped lines (`align-content: normal` behaves as `stretch` in flex); avoid fixed `min-width` floors larger than the viewport, using `min(100%, 16rem)` if a floor is required. Fails: `flex: 1` plus `wrap` with nothing forcing a line break, fixed `min-width` causing overflow on narrow screens, or items shrinking to slivers on one line instead of wrapping.
- `LAY.02.11` **min-width: 0** [P0] · Why: on the main axis, a flex item with `min-width`/`min-height: auto` gets a content-based automatic minimum unless it is a scroll container; this blocks shrinking. Apply: `min-width: 0` on horizontal flex items, `min-height: 0` on column flex items, or logical `min-inline-size: 0`/`min-block-size: 0`; add `overflow: hidden; text-overflow: ellipsis; white-space: nowrap` (or multi-line clamp) on the truncating element itself; `overflow: hidden/auto/scroll` on the flex item also zeros its auto minimum, but `overflow: clip` does not. Fails: ellipsis never appearing and the row overflowing; `min-width: 0` alone only lets the box shrink, and the content can still overflow visibly.
- `LAY.02.12` **Order** [P2] · Why: visual/paint reorder without changing the DOM. Apply: initial `0`, ascending order, ties stay in source order, negative values allowed; reorder the DOM for meaningful sequence and reserve `order` for purely visual changes that keep logical order intact, testing keyboard and screen-reader flow. Fails: assuming tab order follows `order`—sequential focus and reading order stay in DOM order while visuals move, causing focus to jump; `reading-flow`/`reading-order` are still limited-availability and not Baseline, so do not rely on them yet.
- `LAY.02.13` **Nested flex pitfalls** [P1] · Why: automatic minimum sizes, indefinite percentage bases, and per-container alignment stack across nested flex levels. Apply: remove the main-axis floor at every level that must shrink (`min-width: 0` for row chains, `min-height: 0` for column chains, or logical equivalents); set each nested container’s own `flex-direction` and alignment explicitly and handle overflow at the leaf. Fails: a nested row overflowing only with long text because an inner wrapper still has `min-width: auto`; placing `min-width: 0` on every wrapper blindly can collapse column or shrink-to-fit layouts where `min-height: 0` or a basis is needed.
- `LAY.02.14` **Flex vs grid choice** [P0] · Why: wrong tool creates fragile layout; flex is content-out and lays out one line at a time, while grid is layout-in with shared tracks in both axes. Apply: flex for toolbars, nav clusters, media objects, and one-axis content-driven distribution; grid for dashboards, card grids, shared row/column alignment, explicit placement, and `minmax()`/`fr` tracks; combine both and use subgrid for nested track alignment. Fails: a flex row imitating a dashboard grid with percentage widths (gaps add to 100% and wrapped lines do not align across rows); prefer grid tracks such as `repeat(auto-fit, minmax(min(100%, 16rem), 1fr))`, remembering `1fr` itself has an auto minimum floor unless `minmax(0, 1fr)` is used.

### §2 Reference Article — Flexbox

> **Scope.** Covers all 14 Flexbox concepts, `LAY.02.01`–`LAY.02.14`: axes, main-axis spacing, cross-axis alignment, per-item overrides, flex sizing, the `flex` shorthand, gaps, wrapping, minimum sizes, visual order, nested containers, and choosing between Flexbox and Grid. Each concept keeps its original ID and priority and connects the Flexbox formatting model to practical layout decisions.

### How the Concepts Fit Together

1. **Create the flex container and identify the axes.** `LAY.02.01` Main axis vs cross axis starts with `display: flex` or `display: inline-flex`, which turns direct children into flex items. `flex-direction` chooses the main axis, and the cross axis always runs perpendicular to it, so `row` follows the inline direction while `column` follows the block direction.
2. **Set the starting sizes before free space is shared.** `LAY.02.07` flex-basis gives each item a flex base size on the main axis, while `LAY.02.08` flex shorthand sets grow, shrink, and basis together and resets any longhands it replaces. Remember that the default is `0 1 auto`, not `1 1 auto`.
3. **Resolve growth and shrinking.** `LAY.02.05` flex-grow shares positive free space in proportion to grow factors, and `LAY.02.06` flex-shrink removes negative free space when the container is too tight. `LAY.02.11` min-width: 0 removes the content-based automatic minimum on the main axis so shrinking can actually continue in rows with `min-width: 0` or columns with `min-height: 0`.
4. **Let items wrap or stay on one line.** With the default `nowrap`, items shrink or overflow on one line. `LAY.02.10` Wrapping uses `flex-wrap: wrap` plus a preferred basis or width so items get a real break threshold, while `LAY.02.09` gap adds internal space between items and between wrapped lines without margin hacks.
5. **Distribute leftover space on the main axis.** `LAY.02.02` justify-content positions items along the main axis when positive free space remains after sizing, margins, and gaps. Auto margins absorb free space before `justify-content` runs.
6. **Align items and lines on the cross axis.** `LAY.02.03` align-items sets the default cross-axis alignment within each line, `LAY.02.04` align-self overrides one item, and `align-content` distributes wrapped lines across the container’s cross axis.
7. **Guard the tricky cases.** `LAY.02.12` Order changes visual and paint order without changing DOM, focus, or reading order. `LAY.02.13` Nested flex pitfalls repeats the minimum-size, percentage, and alignment checks at every nested level. `LAY.02.14` Flex vs grid choice switches to Grid when rows and columns need shared tracks.

**Useful distinctions:**

- **Main axis versus cross axis:** `justify-content` works on the main axis; `align-items` and `align-self` work on the cross axis inside each line, while `align-content` works on wrapped lines across the cross axis.
- **`flex: 1` versus `flex-grow: 1`:** `flex: 1` expands to `1 1 0%`, resetting shrink to `1` and basis to `0%`. `flex-grow: 1` alone changes only growth, leaving the basis at `auto` unless it was already changed.
- **`flex: auto` versus `flex: initial` versus `flex: none`:** They mean `1 1 auto`, `0 1 auto`, and `0 0 auto`. The default when no `flex` value is set is `flex: initial`.
- **`flex-start` versus `start`:** `flex-start` and `flex-end` follow the flex container’s main or cross start and end, so they can flip with flex direction or cross-axis reversal. `start` and `end` follow writing mode, while `self-start` and `self-end` follow the item’s own writing mode.
- **`flex-basis: auto` versus `content`:** `auto` uses the item’s main-size property first, such as `width` in a row, and falls back to content if that property is also `auto`. `content` ignores the main-size property and uses content size.
- **Shrinking versus removing the automatic minimum:** `flex-shrink` removes available negative space, but it stops at the item’s minimum size. Set `min-width: 0` for horizontal flex items or `min-height: 0` for column flex items when content must shrink below its automatic floor.
- **Wrapping versus shrinking:** `nowrap` keeps items on one line, so they may shrink or overflow. `wrap` needs a preferred size, basis, or floor to decide when a new line should start.
- **`gap` versus margins:** `gap` creates internal gutters only between items and lines, and it never collapses. Margins can add outer spacing or push items with `auto` values.

---

### Concept 1 · LAY.02.01 — Main axis vs cross axis [P0]

> **In one line:** Every Flexbox layout has a main direction for flow and a cross direction for alignment, and changing `flex-direction` swaps which direction each property controls.

**What it is.** A flex container has two perpendicular axes. The **main axis** is the direction items flow. The **cross axis** runs across it. `flex-direction` sets the main axis, and `flex-wrap` controls how flex lines stack along the cross axis. The default is `row`, which follows the inline direction of the writing mode, while `column` follows the block direction.

**Why it matters.** Flex sizing and alignment properties are defined relative to these axes, not relative to fixed horizontal and vertical directions. Main-axis sizing and spacing follow the main axis, and main-axis packing uses `justify-content`. Cross-axis item alignment uses `align-items` or `align-self`, and cross-axis line distribution uses `align-content`. Assuming “horizontal” or “vertical” breaks as soon as the layout switches between row and column or supports another writing mode.

**What it does.**

| `flex-direction` | Main axis in typical horizontal English layout | Cross axis in typical horizontal English layout | Alignment rule |
| --- | --- | --- | --- |
| `row` (default) | Inline direction, usually left to right | Block direction, usually top to bottom | `justify-content` on main; `align-items`, `align-self`, and `align-content` on cross |
| `row-reverse` | Inline direction reversed, usually right to left | Block direction, usually top to bottom | Same property roles; main-start and main-end swap |
| `column` | Block direction, usually top to bottom | Inline direction, usually left to right | `justify-content` becomes vertical; `align-items` becomes horizontal |
| `column-reverse` | Block direction reversed, usually bottom to top | Inline direction, usually left to right | Same property roles; main-start and main-end swap |

**How it works.** `display: flex` creates a block-level flex container, and `display: inline-flex` creates an inline-level one; direct children become flex items. `flex-direction` selects the main axis and its start and end, while the cross axis is always perpendicular to it. `flex-wrap` controls line flow on the cross axis: the default `nowrap` keeps one line, and `wrap-reverse` flips the cross-axis direction in which lines stack. Alignment properties attach to these axes: main-axis packing uses `justify-content`, per-line cross-axis item alignment uses `align-items`, and cross-axis line distribution uses `align-content`.

```css
.row {
  display: flex;
  flex-direction: row;
  justify-content: space-between; /* main axis: horizontal in English */
  align-items: center; /* cross axis: vertical in English */
}

.column {
  display: flex;
  flex-direction: column;
  justify-content: center; /* main axis: vertical in English */
  align-items: flex-start; /* cross axis: horizontal in English */
}
```

**How it helps (Real-world use).**

- A top navigation bar uses a row container with `justify-content: space-between` for the main-axis layout and `align-items: center` to vertically center logos, links, and buttons.
- A sidebar-and-content shell uses a row container with a fixed-width sidebar and a growing main area, while a stacked card footer uses a column container and aligns its buttons horizontally on the cross axis.
- Right-to-left and vertical writing-mode pages reuse the same component logic because `row` and `column` follow the writing mode rather than fixed screen directions.

**Common pitfalls.**

- **Wrong:** assume `align-items: center` always centers items horizontally → **Why it breaks:** in a row it centers items vertically on the cross axis, and in a column the roles reverse, so the alignment lands on the wrong direction → **Right fix:** use `justify-content: center` for main-axis centering and `align-items: center` for cross-axis centering, then verify which axis is which.
- **Wrong:** assume `row` always means left to right → **Why it breaks:** `row` follows the inline direction, so it runs right to left in right-to-left content and changes again in vertical writing modes → **Right fix:** use logical alignment values and test the actual writing mode instead of hard-coding physical sides.
- **Wrong:** expect nested flex containers to inherit their parent’s direction → **Why it breaks:** `flex-direction` is not inherited, so every nested flex container defaults to `row` → **Right fix:** set `flex-direction` explicitly on every nested container whose axis matters.

---

### Concept 2 · LAY.02.02 — justify-content [P0]

> **In one line:** `justify-content` decides where leftover space goes along the main axis after items have taken their sizes.

**What it is.** `justify-content` is a flex-container property that packs and spaces items along the main axis within each flex line. It works only with **positive free space** that remains after item sizes, margins, and gaps are accounted for. Its initial value is `normal`, which packs items at the start in Flexbox. Common values include `center`, `flex-start`, `flex-end`, `start`, `end`, `space-between`, `space-around`, and `space-evenly`.

**Why it matters.** Many layouts depend on placing a group of items at the start, center, end, or apart from each other, and `justify-content` does that cleanly when free space exists. It does not control sizing itself and cannot create space already consumed by `flex-grow` or an auto margin. Understanding that difference prevents the common “I set `space-between`, but nothing moved” bug.

**What it does.**

| Value group | What it does | Good use |
| --- | --- | --- |
| `normal` (initial) | Packs items at the start in a flex container | Default start-aligned row |
| `flex-start` or `flex-end` | Packs items at the flex container’s main-start or main-end | Start and end relative to flex direction; these flip with `row-reverse` |
| `start` or `end` | Packs items toward the writing mode’s start or end | Logical alignment that does not follow `row-reverse` |
| `center` | Centers the group in the remaining main-axis space | Centered buttons or a single centered item |
| `space-between` | Places the first item at the start, the last at the end, and splits equal space between items | Split header with two or more items |
| `space-around` or `space-evenly` | Distributes equal space around each item or evenly including outer edges | Evenly spaced navigation or tag groups |
| `safe center` or `unsafe center` | `safe` falls back to start when centering would overflow; `unsafe` keeps the requested alignment | Prevent content from becoming unreachable at the start edge |

**How it works.** The browser first resolves item base sizes, grow and shrink, gaps, and margins. Auto margins absorb free space before `justify-content` runs. If positive free space remains, `justify-content` positions the items or distributes that space along the main axis for each flex line. If `flex-grow` consumes all free space, or if content overflows, there is no positive free space to distribute, and `space-between` with one item falls back to a start alignment.

```css
.bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.bar-reversed-flex {
  display: flex;
  flex-direction: row-reverse;
  justify-content: flex-start; /* flex main-start; right side in English */
}

.bar-reversed-writing {
  display: flex;
  flex-direction: row-reverse;
  justify-content: start; /* writing-mode start; left side in English */
}
```

**How it helps (Real-world use).**

- A two-item header uses `space-between` to pin a brand on one side and an action on the other without spacer elements.
- A centered call-to-action or button group uses `center` so the items sit together in the remaining main-axis space.
- A navigation row in an internationalized product uses logical `start` and `end` values, while a reversed visual toolbar keeps `flex-start` tied to the flex direction.

**Common pitfalls.**

- **Wrong:** use `justify-content: space-between` and expect items to spread apart → **Why it breaks:** it only works when positive free space remains; if a child has `flex: 1` or an auto margin absorbs the space, there is nothing left to distribute → **Right fix:** remove the growth or auto margin on the items that consume space, or use an auto margin deliberately on the specific item you want to push.
- **Wrong:** expect `space-between` with one item to center it → **Why it breaks:** with no second item, it falls back to start alignment → **Right fix:** use `justify-content: center` for a lone item or add the intended companion item.
- **Wrong:** treat `flex-start` and `start` as interchangeable → **Why it breaks:** `flex-start` follows flex main-start and flips with `row-reverse`, while `start` follows the writing mode and direction → **Right fix:** use `start` and `end` for logical writing-mode behavior, and `flex-start` and `flex-end` for flex-direction behavior.

---

### Concept 3 · LAY.02.03 — align-items [P0]

> **In one line:** `align-items` lines up all items inside each flex line on the cross axis.

**What it is.** `align-items` is a flex-container property that sets the default cross-axis alignment for items within each flex line. Its initial value is `normal`, which behaves as `stretch` for flex items. The cross axis is usually vertical in a row and usually horizontal in a column. It aligns items inside a line; for wrapped lines across the container’s cross axis, use `align-content`, and for a single-item override, use `align-self`.

**Why it matters.** Cross-axis alignment covers everyday needs: centering icon and label boxes, making cards equal height, aligning text baselines, and respecting right-to-left or vertical writing modes. The default stretch makes cards share a line’s height when their height is auto, which is useful, but it does not stretch fixed-size items. Geometric centering also does not guarantee that icon ink and text glyphs look centered to the eye.

**What it does.**

| Value | Effect | Good use |
| --- | --- | --- |
| `normal` (initial) | Behaves as `stretch` for flex items | Default cross-axis fill for auto-sized items |
| `stretch` | Stretches items with an `auto` cross size, subject to min and max sizes | Equal-height cards with auto heights |
| `center` | Centers items within the line on the cross axis | Icon and label boxes, vertically centered toolbar |
| `flex-start` or `flex-end` | Aligns items to the flex container’s cross-start or cross-end | Start and end relative to flex cross-axis; cross-axis reversal can change the side |
| `start` or `end` | Aligns items to the writing mode’s start or end; `self-start` and `self-end` use the item’s own writing mode | Logical layouts, RTL, vertical writing modes, mixed directions |
| `baseline`, `first baseline`, `last baseline` | Aligns items by text baselines; `baseline` means `first baseline` | Labels with different font sizes and text rows |
| `safe center` or `unsafe center` | `safe` falls back to start when centering would overflow; `unsafe` keeps the requested alignment | Overflow-safe centering in a constrained container |

**How it works.** Each flex line occupies space on the cross axis, and `align-items` aligns every item within that line. With `stretch`, an item grows only when its cross size is `auto`; a fixed cross size or an auto cross-axis margin prevents stretching. Positional values pack items at a start, end, or center edge, while baseline values line up text baselines instead of box edges. In a wrapping flex container, `align-content` controls how flex lines are distributed on the cross axis, while `align-items` controls items inside each line and `align-self` overrides one item.

```css
.toolbar {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.card-row {
  display: flex;
  align-items: stretch; /* auto-height cards share the line height */
}

.text-row {
  display: flex;
  align-items: baseline; /* first lines of text share a baseline */
}
```

**How it helps (Real-world use).**

- A toolbar uses `align-items: center` to line up buttons, search inputs, and icons within a single row.
- A row of pricing or product cards uses `stretch` so auto-height cards share equal height without JavaScript.
- A row mixing large headings and small labels uses `baseline` so the text sits on a common baseline instead of relying on box edges.

**Common pitfalls.**

- **Wrong:** expect `align-items: center` to optically center icons and text → **Why it breaks:** it centers boxes geometrically, while font metrics and icon padding can make glyphs look high or low → **Right fix:** use `baseline`, adjust `line-height` or padding, or apply a small optical correction.
- **Wrong:** expect `stretch` to make every item fill the container → **Why it breaks:** it only stretches items with an `auto` cross size and no auto cross-axis margin; a fixed height or width, or an auto margin, prevents stretching → **Right fix:** remove the fixed cross size and auto cross-axis margin when equal-height stretching is wanted.
- **Wrong:** assume `flex-start` and `start` point to the same edge → **Why it breaks:** `flex-start` follows flex cross-start and can change with cross-axis reversal, while `start` follows writing mode and `self-start` follows the item’s own writing mode → **Right fix:** pick the value that matches the rule you mean and test both row and column layouts.

---

### Concept 4 · LAY.02.04 — align-self [P1]

> **In one line:** `align-self` lets one flex item choose its own cross-axis alignment instead of using the container’s `align-items`.

**What it is.** `align-self` is a property on an individual flex item, and it also works on grid items. Its initial value is `auto`, which resolves to the parent container’s `align-items` value. It accepts the same alignment values as `align-items`, plus `auto`. It affects only the cross axis, does not control position on the main axis, and is ignored when the item has an auto margin on the cross axis.

**Why it matters.** Real interfaces often have one exception: a badge centered while the rest of the row aligns to the top, or one card stretched to full height. `align-self` solves that on the item itself without adding wrapper elements or changing the container’s alignment for every child. It is also a common source of confusion when someone expects it to push an item left or right on the main axis.

**What it does.**

| Declaration | Result | Good use |
| --- | --- | --- |
| `align-self: auto` (initial) | Uses the parent container’s `align-items` value | Keep normal container alignment without repeating it |
| `align-self: center` | Centers this item on the cross axis within its line | One raised or centered badge |
| `align-self: flex-start` or `flex-end` | Aligns this item to the flex cross-start or cross-end | One item at the top or bottom of a row |
| `align-self: start` or `end` | Aligns this item using writing-mode start or end; `self-start` and `self-end` use the item’s own writing mode | Mixed writing modes or logical alignment |
| `align-self: stretch` | Stretches this item’s auto cross size to fill the line | One card taking full row height |
| `align-self: baseline`, `first baseline`, `last baseline` | Aligns this item by its baseline | One text item matching another line’s baseline |

**How it works.** The container sets a default cross-axis alignment with `align-items`. An item with `align-self: auto` follows that default, while a concrete value on the item overrides the default for that item only. Alignment happens within the item’s flex line on the cross axis and does not change order or main-axis sizing. An auto margin on the cross axis absorbs free space before alignment, so `align-self` has no effect when one is present; for a main-axis push, use an auto margin on the main axis instead of `justify-self`, which Flexbox ignores.

```css
.row {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
}

.row .badge {
  align-self: center;
}

.row .tall-card {
  align-self: stretch;
}

.row .push-end {
  margin-inline-start: auto; /* main-axis push; flexbox has no working justify-self */
}
```

**How it helps (Real-world use).**

- A status badge in a row of form fields centers itself with `align-self: center` while labels and helper text stay top-aligned.
- One featured pricing card uses `align-self: stretch` or a specific cross alignment to stand out without changing how every other card aligns.
- A trailing action in a toolbar uses `margin-inline-start: auto` on the main axis when it should be pushed to the end, instead of trying to use `align-self` or `justify-self`.

**Common pitfalls.**

- **Wrong:** use `align-self` to push one item to the right on the main axis → **Why it breaks:** `align-self` only works on the cross axis and cannot move an item along the main axis → **Right fix:** use an auto margin on the main axis, such as `margin-inline-start: auto`, to push that item and the items after it toward the end.
- **Wrong:** expect `align-self` to override alignment when the item has an auto cross-axis margin → **Why it breaks:** auto margins take precedence on the cross axis, and `align-self` is ignored when one is present → **Right fix:** remove the auto cross-axis margin or use it intentionally instead of also setting `align-self`.
- **Wrong:** set `align-self` on every child just to change one exception → **Why it breaks:** `auto` already follows the container’s `align-items`, so repeating values adds noise and makes future container changes harder → **Right fix:** set a concrete `align-self` only on the item that actually differs from the container default.

---

### Concept 5 · LAY.02.05 — flex-grow [P1]

> **In one line:** `flex-grow` decides how much of the remaining positive space each item receives along the main axis.

**What it is.** `flex-grow` is a flex-item property that accepts a non-negative number. Its initial value is `0`. It does not set an item’s width directly; it shares positive free space that remains after base sizes, gaps, margins, and constraints are considered. The share is proportional to the grow factors: items with `1` and `2` receive one third and two thirds of the extra space, not final widths in a 1-to-2 size ratio.

**Why it matters.** Equal columns and fill-the-rest layouts are common, and `flex-grow` is where many of them go wrong. The biggest trap is confusing `flex-grow: 1` with `flex: 1`: `flex: 1` resets the basis to `0%`, while `flex-grow: 1` alone keeps the content or width basis, so final widths can differ. Long content can also create an automatic minimum floor that makes `flex: 1` columns unequal until `min-width: 0` clears it.

**What it does.**

| Declaration | Grow | Shrink | Basis | Practical effect |
| --- | --- | --- | --- | --- |
| `flex-grow: 1` alone | `1` | Unchanged; default `1` | Unchanged; default `auto` | Starts from content or width basis, then shares extra space; widths can differ |
| `flex: 1` | `1` | `1` | `0%` | Starts from a zero-percentage basis; equal shares when the main size is definite and minimum floors are cleared |
| `flex: 1 1 0` | `1` | `1` | `0` | Deterministic zero basis even in an indefinite container; equal shares when grow factors match and minimum floors are cleared |
| `flex: none` | `0` | `0` | `auto` | Fixed rail or icon that neither grows nor shrinks |
| `flex-grow: 0` alone | `0` | Unchanged; default `1` | Unchanged; default `auto` | Cannot grow, but can still shrink |

**How it works.** Each item starts at its flex base size from `flex-basis`, or from `width`, `height`, or content when the basis is `auto`, with minimum and maximum constraints applied. The browser adds base sizes, gaps, and margins; any remaining positive space becomes free space for growth. Growable items receive a share proportional to their grow factors, and if a minimum or maximum constraint clamps an item, the browser can redistribute the remaining free space until the line resolves. If there is no positive free space, `flex-grow` has no effect.

```css
.row {
  display: flex;
  gap: 1rem;
}

.row > .equal {
  flex: 1 1 0;
  min-width: 0;
  box-sizing: border-box;
}

.row > .rail {
  flex: none;
  width: 12rem;
}
```

**How it helps (Real-world use).**

- A dashboard row makes equal-width KPI columns with `flex: 1 1 0`, `min-width: 0`, and consistent `box-sizing` so long labels do not make one column wider.
- A content area fills the remaining width beside a fixed sidebar using `flex: 1 1 0` on the main area and `flex: none` plus a width on the rail.
- A toolbar leaves action buttons at their natural width with `flex: none` while a search field grows to fill the available space.

**Common pitfalls.**

- **Wrong:** put `flex-grow: 1` on every child and expect equal columns → **Why it breaks:** `flex-grow` alone keeps the `auto` basis, so content widths remain different and only the extra space is shared → **Right fix:** use `flex: 1 1 0` with `min-width: 0` and consistent `box-sizing`.
- **Wrong:** assume `flex: 1` always makes columns equal → **Why it breaks:** a larger content-based automatic minimum, an indefinite main size where `0%` resolves like content, or different padding and borders can still produce unequal widths → **Right fix:** clear minimum floors with `min-width: 0`, use `flex: 1 1 0` when deterministic zero bases are needed, and keep the box model consistent.
- **Wrong:** think `flex-grow: 0` keeps a sidebar fixed → **Why it breaks:** it stops growth but still allows shrinking from the basis → **Right fix:** use `flex: none` or `flex: 0 0 auto`, or set an explicit width and prevent shrinking.

---

### Concept 6 · LAY.02.06 — flex-shrink [P1]

> **In one line:** `flex-shrink` decides how much an item gives up on the main axis when the flex items are too large for their container.

**What it is.** `flex-shrink` is a flex-item property that accepts a non-negative number. Its initial value is `1` for every flex item, not only for text. It takes effect only when there is negative free space: the items, gaps, and margins exceed the container’s main size along a constrained main axis. Shrinking is weighted by flex base size multiplied by the shrink factor, and it stops at the item’s minimum size.

**Why it matters.** Shrinking prevents overflow in narrow rows, but it can also squash icons, avatars, and buttons that should keep their size. It behaves differently by axis. In a row, `flex-shrink` reduces width and is limited by `min-width`. In a column, it reduces height and is limited by `min-height`, so a fixed-height container is needed for vertical shrinking. Protecting only the width of an avatar in a column does not stop `flex-shrink` from changing its height.

**What it does.**

| Situation | What shrinks | Automatic floor to watch | How to allow or prevent shrinking |
| --- | --- | --- | --- |
| Row (`flex-direction: row`) | Width on the main axis | `min-width: auto`, content-based for items with non-scrollable overflow | Set `min-width: 0` to allow shrinking below content |
| Column (`flex-direction: column`) | Height on the main axis | `min-height: auto`, content-based for items with non-scrollable overflow | Set `min-height: 0`; the container also needs a constrained height |
| Icon or avatar on the main axis | Its main-axis size | Specified width or content can already act as a floor for some elements | Use `flex: none` or `flex-shrink: 0`; zero shrink may overflow if space is too small |
| Icon or avatar in a column, cross size | Width is on the cross axis and is not controlled by `flex-shrink` | Cross-axis sizing rules apply | Set width and minimum width, or use cross-axis alignment |

**How it works.** The browser computes flex base sizes and available space; if the total exceeds the container’s main size, negative free space exists. Items with `flex-shrink` greater than `0` share that negative space using their flex base size multiplied by their shrink factor, so larger base sizes generally absorb more reduction. Each item stops shrinking at its minimum size, and an automatic `min-width: auto` or `min-height: auto` can stop shrinking before the item fits, leaving overflow. Set the main-axis minimum to `0` when the item must shrink further, and protect fixed elements with `flex-shrink: 0` or `flex: none`.

```css
.row {
  display: flex;
  gap: 0.75rem;
}

.icon {
  flex: none; /* grow 0, shrink 0, basis auto */
}

.label {
  flex: 1 1 auto;
  min-width: 0;
}
```

**How it helps (Real-world use).**

- A media row lets a long title shrink and truncate with `min-width: 0` while a leading icon and trailing button stay fixed with `flex: none`.
- An avatar or status icon keeps its dimensions inside a tight row instead of being squashed into an oval or small square.
- A column layout lets a panel body shrink and scroll by giving the shrinking item `min-height: 0` inside a height-constrained container.

**Common pitfalls.**

- **Wrong:** assume only text defaults to shrinking → **Why it breaks:** every flex item defaults to `flex-shrink: 1`, so icons, avatars, and buttons can all shrink unless protected → **Right fix:** set `flex: none` or `flex-shrink: 0` on fixed-size items.
- **Wrong:** put `flex-shrink: 0` on an avatar in a column to keep it from getting narrow → **Why it breaks:** in a column, shrinking happens on height, not width, so the avatar can still lose height while its cross-axis width follows separate rules → **Right fix:** set its width or minimum width for the cross axis, and use `flex: none` if its height must also stay fixed.
- **Wrong:** expect `flex-shrink: 1` to squeeze an item as small as needed → **Why it breaks:** shrinking stops at the item’s minimum size, often a content-based automatic minimum → **Right fix:** set `min-width: 0` in rows or `min-height: 0` in columns when the item must go smaller, and accept overflow when nothing can shrink.

---

### Concept 7 · LAY.02.07 — flex-basis [P1]

> **In one line:** `flex-basis` sets the starting size of a flex item along the main axis before `flex-grow` or `flex-shrink` changes it.

**What it is.** `flex-basis` is a flex-item property with an initial value of `auto`. It sets the flex base size on the main axis: width when the main axis is horizontal and height when it is vertical. Its value is not necessarily the final size because growing, shrinking, and min/max constraints can adjust it. It accepts width-like values plus `content`, including lengths, percentages, intrinsic keywords, and `auto`.

**Why it matters.** The base size determines how free space is calculated, and it explains many “my width is ignored” bugs: a non-`auto` `flex-basis` overrides the main-size property for the flex base size, while `auto` uses that property first. Choosing `auto`, `content`, or `0` changes whether items start from declared width, content width, or equal zero bases. Percentages also need care in containers with indefinite main sizes.

**What it does.**

| Value | Starting size it uses | Good to know |
| --- | --- | --- |
| `auto` (initial) | `width` in a row or `height` in a column; if that is `auto`, content size | Defers to the main-size property first |
| `content` | Content size, ignoring the main-size property | Use when width or height is set but content should set the basis |
| `0` | Zero length basis | Stays zero even in an indefinite container; pair with equal grow factors and `min-width: 0` or `min-height: 0` |
| `0%` | Percentage of the flex container’s inner main size | If the container main size is indefinite, the used value becomes content; `flex: 1` expands to `1 1 0%` |
| Length or percentage | That length, or a percentage of the container’s inner main size | Non-`auto` basis overrides the main-size property for flex base size |
| `min-content`, `max-content`, `fit-content` | Intrinsic content-based sizes | Useful for specialized content-sized bases |

**How it works.** For each item, the browser computes a flex base size. If `flex-basis` is a length or percentage, it uses that value; if it is `auto`, it checks `width` or `height` depending on the main axis; if that is also `auto`, it uses content size. Minimum and maximum constraints clamp the hypothetical main size, and percentages resolve against the container’s inner main size, with an indefinite container main size causing a percentage basis to use content instead. `flex-grow` or `flex-shrink` then adjusts from that base, while a non-`auto` basis overrides the main-size property for the flex base size. For equal columns, give equal grow factors a zero basis and remove automatic minimum floors that could force unequal content widths.

```css
.row {
  display: flex;
  gap: 1rem;
}

.from-width {
  flex-basis: auto; /* starts from width: 12rem */
  width: 12rem;
}

.from-content {
  flex-basis: content; /* ignores width and starts from content */
  width: 12rem;
}

.equal {
  flex: 1 1 0; /* grow 1, shrink 1, zero basis */
  min-width: 0;
}
```

**How it helps (Real-world use).**

- A button row preserves natural button widths with `flex-basis: auto` while letting one search field start from a zero base and grow.
- A card component starts from its content width with `flex-basis: content` even though a desktop `width` is declared for a non-flex context.
- Equal columns in an indefinite-width container use `flex: 1 1 0` so the basis stays zero instead of resolving a percentage against unknown space.

**Common pitfalls.**

- **Wrong:** assume `flex-basis: auto` always uses content size → **Why it breaks:** it uses `width` in a row or `height` in a column first, falling back to content only when that property is also `auto` → **Right fix:** use `flex-basis: content` to ignore the main-size property, or use `auto` when the declared size should define the base.
- **Wrong:** think setting `width` and `flex-basis` together is always a conflict → **Why it breaks:** the behavior is deterministic: a non-`auto` `flex-basis` overrides the main-size property for the flex base size, while `auto` defers to it → **Right fix:** choose the intended base deliberately, remember that min/max sizes still clamp the result, and keep `box-sizing` consistent with what the basis measures.
- **Wrong:** treat `flex-basis: 0%` as always identical to `0` → **Why it breaks:** in an indefinite main-size container, `0%` can resolve like `content`, while unitless `0` stays zero → **Right fix:** use `flex: 1 1 0` with a zero main-axis minimum when equal columns must be deterministic.

---

### Concept 8 · LAY.02.08 — flex shorthand [P1]

> **In one line:** The `flex` shorthand sets grow, shrink, and basis together, and its keyword and number forms fill in omitted values in ways that often surprise people.

**What it is.** `flex` is a shorthand for `flex-grow`, `flex-shrink`, and `flex-basis`. The initial value when no `flex` is declared is `0 1 auto`, which is also `flex: initial`. It resets all three components, so setting `flex` can overwrite longhands you set earlier or in another rule.

**Why it matters.** Most flex sizing bugs come from shorthand assumptions. People call `flex: 1 1 auto` the default, expect `flex: 1` to keep content width, or assume `flex-grow: 1` is the same as `flex: 1`. Those assumptions produce unequal columns, collapsed items, and layouts that change when content gets longer.

**What it does.**

| Shorthand | Grow | Shrink | Basis | What it means in practice |
| --- | --- | --- | --- | --- |
| `initial` or no declaration | `0` | `1` | `auto` | Default: start from content or main-size property, do not grow, can shrink |
| `auto` | `1` | `1` | `auto` | Preserves the content or width basis, then shares extra space |
| `none` | `0` | `0` | `auto` | Neither grows nor shrinks; useful for fixed icons, avatars, rails |
| `1` | `1` | `1` | `0%` | Zero-percentage basis; shares space evenly when the main size is definite and floors are cleared |
| `1 1 0` | `1` | `1` | `0` | Deterministic zero basis even in indefinite containers |
| `1 1 auto` | `1` | `1` | `auto` | Content-preserving flexible item; this is `flex: auto`, not the default |

**How it works.** The shorthand expands to the three longhands, and omitted values use shorthand rules rather than the longhands’ own initial values. For example, a plain number sets grow to that number, shrink to `1`, and basis to `0%`. The item’s basis is resolved first: `auto` checks the main-size property and then content, `0%` resolves as content in an indefinite main-size container, while `0` stays zero. Grow, shrink, and minimum constraints then determine the final size, and `flex: 1` can still be clamped by an item’s automatic content minimum, so `min-width: 0` is often needed for true equal columns.

```css
.equal {
  flex: 1; /* 1 1 0% */
  min-width: 0;
}

.content-sized {
  flex: auto; /* 1 1 auto */
}

.fixed {
  flex: none; /* 0 0 auto */
}
```

**How it helps (Real-world use).**

- A column grid uses `flex: 1` with `min-width: 0` for common equal shares, while a deterministic zero basis uses `flex: 1 1 0`.
- Fixed toolbars and icon buttons use `flex: none` so they keep their natural size while adjacent fields grow.
- Content-sized badges and chips use `flex: auto`, preserving their width before sharing any remaining space.

**Common pitfalls.**

- **Wrong:** call `flex: 1 1 auto` the default → **Why it breaks:** the default is `0 1 auto` (`flex: initial`), while `1 1 auto` is `flex: auto` and preserves content size before sharing free space → **Right fix:** start from the actual default and set `flex: auto`, `flex: 1`, or `flex: 1 1 0` intentionally.
- **Wrong:** expect `flex: 1` to preserve content width → **Why it breaks:** it resets the basis to `0%` and starts from zero, which can collapse content-sized items → **Right fix:** use `flex: auto` to preserve content width, or pair `flex: 1` with `min-width: 0` when equal shares are intended.
- **Wrong:** assume `flex-grow: 1` and `flex: 1` are the same → **Why it breaks:** `flex-grow: 1` leaves shrink and basis unchanged so the basis stays `auto`, while `flex: 1` sets shrink to `1` and basis to `0%` → **Right fix:** use the longhand only for the one component you mean to change, and use the shorthand when resetting all three is intended.

---

### Concept 9 · LAY.02.09 — gap [P0]

> **In one line:** `gap` adds space only between flex items and between wrapped flex lines, without margins or extra elements.

**What it is.** Flexbox supports `gap`, `row-gap`, and `column-gap`. `gap` takes one value for both axes or two values where the first is `row-gap` and the second is `column-gap`. In Flexbox, the names refer to the container’s physical row and column axes, not the flex main and cross axes, so which gap separates items depends on `flex-direction`.

**Why it matters.** Gaps replace many negative-margin and margin-reset hacks, and they work cleanly with wrapping. The main traps are expecting `gap` to add outer spacing, adding both gap and margins and getting doubled spacing, and assuming the first value always controls spacing between items.

**What it does.**

| Layout | Space between items | Space between wrapped lines |
| --- | --- | --- |
| Row flex, horizontal writing mode | `column-gap` in the normal case | `row-gap` |
| Column flex, horizontal writing mode | `row-gap` in the normal case | `column-gap` |
| Any flex container | Internal only, never outer edges | Internal only, never collapses with margins |

**How it works.** The container’s inner size is divided among items, gaps, and margins, and gaps consume free space before `flex-grow` or `justify-content` distributes the remainder. In a row flex container, items sit side by side, so `column-gap` separates neighbors while `row-gap` separates flex lines when wrapping is on. In a column flex container, items stack vertically, so `row-gap` separates neighbors while `column-gap` separates wrapped lines. Gaps never add space before the first item, after the last item, or outside the container; use container padding for outer spacing.

```css
.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem 1rem; /* row-gap 0.75rem, column-gap 1rem */
}
```

**How it helps (Real-world use).**

- A wrapping toolbar uses one `gap` declaration to space buttons across a row and separate the wrapped lines when the toolbar becomes narrow.
- A tag list uses `gap` for consistent chips without margin resets on the first and last child.
- A column of form actions uses `row-gap` for vertical spacing while `column-gap` handles wrapped button groups on wider screens.

**Common pitfalls.**

- **Wrong:** expect `gap` to replace all margins and negative-margin grids → **Why it breaks:** it replaces internal gutters only; outer spacing still needs container padding, and margins or auto margins may still be needed to push individual items → **Right fix:** use `gap` for internal spacing and container padding or deliberate margins for outer spacing and per-item pushes.
- **Wrong:** assume the first `gap` value always sets space between items → **Why it breaks:** the first value is `row-gap` and the second is `column-gap`; row flex usually uses `column-gap` between items, while column flex uses `row-gap` → **Right fix:** choose one-value or two-value `gap` syntax according to the physical axes, and remember to check the layout direction.
- **Wrong:** combine gap and margins expecting them to collapse → **Why it breaks:** gaps do not collapse, so a child margin plus a parent gap adds together and creates doubled spacing → **Right fix:** choose one spacing mechanism for an edge, using `gap` for internal gutters or margins for individual spacing rather than both.

---

### Concept 10 · LAY.02.10 — Wrapping [P1]

> **In one line:** `flex-wrap: wrap` lets items move onto new flex lines when they no longer fit, but only when something gives the browser a reason to break the line.

**What it is.** `flex-wrap` controls whether flex items stay on one line or wrap onto multiple flex lines. Its initial value is `nowrap`. The values are `nowrap`, `wrap`, and `wrap-reverse`. Wrapping happens on the cross axis, so in a normal row container, wrapped lines stack downward.

**Why it matters.** Wrapping is the main way a flex row reflows on narrow screens. But `flex-wrap: wrap` alone does not guarantee useful wrapping. Zero-basis items such as `flex: 1` have no preferred size to trigger a break, so they can remain on one line and shrink to narrow slivers or overflow instead of wrapping.

**What it does.**

| Piece | What it controls | Key detail |
| --- | --- | --- |
| `flex-wrap: nowrap` | Keeps all items on one line | Default; items shrink or overflow |
| `flex-wrap: wrap` | Moves items to new lines when they do not fit | Needs a preferred basis, width, or minimum floor to break |
| `flex-wrap: wrap-reverse` | Wraps lines in the opposite cross direction | Main axis is unchanged |
| `flex-basis` or preferred width | Gives the browser a break threshold | Non-zero bases make wrapping predictable |
| `align-content` | Distributes wrapped lines on the cross axis | Has no effect on a single-line flex container |
| `gap` | Spaces items and wrapped lines | Internal spacing only |

**How it works.** The browser places items on the current flex line using their hypothetical main sizes, which come from flex base sizes clamped by min and max constraints. If the next item does not fit and `flex-wrap` is `wrap` or `wrap-reverse`, the browser starts a new line. Each flex line is sized independently, so line one can have two items and line two can have three, and columns do not align across lines. Use `gap` for spacing and `align-content` when wrapped lines need distribution on the cross axis.

```css
.cards {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
}

.cards > .card {
  flex: 1 1 min(100%, 16rem);
  min-width: 0;
}
```

**How it helps (Real-world use).**

- A filter or tag bar wraps chips onto new lines as the viewport narrows, using a preferred basis so the browser knows when to break.
- A responsive card row uses `flex: 1 1 min(100%, 16rem)` so cards wrap on phones, fill the row on tablets, and grow into leftover space on wide screens.
- A button group wraps secondary actions onto a second line while `gap` keeps consistent spacing between both items and lines.

**Common pitfalls.**

- **Wrong:** add `flex-wrap: wrap` and expect items to wrap automatically → **Why it breaks:** items need a preferred size or basis that can exceed the available line width, and `flex: 1` alone has a `0%` basis so it may stay on one line and shrink instead → **Right fix:** give items a non-zero preferred basis such as `flex: 1 1 16rem` or `flex-basis: min(100%, 16rem)`.
- **Wrong:** rely on a fixed `min-width` as a wrapping tool → **Why it breaks:** a floor wider than the viewport causes horizontal overflow → **Right fix:** use a flexible preferred basis or `min(100%, 16rem)` so items never demand more than the container.
- **Wrong:** expect wrapped flex lines to line up like grid rows → **Why it breaks:** flex lines are independent, and items in different lines have no shared column tracks → **Right fix:** use CSS Grid when alignment across rows matters.

---

### Concept 11 · LAY.02.11 — min-width: 0 [P0]

> **In one line:** Flex items have an automatic content-based minimum on the main axis that can stop them from shrinking, and `min-width: 0` or `min-height: 0` removes that floor.

**What it is.** A flex item’s `min-width` and `min-height` default to `auto`. On the main axis, `auto` resolves to a content-based minimum when the item is not a scroll container. That is why long words, URLs, images, or wide child elements can prevent a flex item from shrinking. Setting `min-width: 0` on a row item, or `min-height: 0` on a column item, lets it shrink below that automatic minimum.

**Why it matters.** This is the most common cause of flex rows that overflow when they should truncate or shrink. It is also commonly misdiagnosed: people add `text-overflow: ellipsis` and wonder why no ellipsis appears. The flex item must first be allowed to become narrower than its content. Column layouts have the same issue on height and need `min-height: 0` plus a constrained container height.

**What it does.**

| Property or value | Effect on a flex item |
| --- | --- |
| `min-width: auto` in a row | Content-based automatic minimum unless the item is a scroll container |
| `min-height: auto` in a column | Content-based automatic minimum on height unless the item is a scroll container |
| `min-width: 0` or `min-height: 0` | Removes the automatic floor on that axis so the item can shrink |
| `overflow: hidden`, `auto`, or `scroll` | Makes the item a scroll container, which zeroes its automatic minimum |
| `overflow: clip` | Does not make a scroll container and does not zero the automatic minimum |
| `text-overflow: ellipsis` | Draws the ellipsis only when the text box is clipped and single-line or line-clamped |

**How it works.** The browser computes each flex item’s automatic minimum on the main axis, and for non-scrollable items that minimum is based on content size and can be quite large. During shrinking, the item stops at that minimum even if the flex container has less space, causing overflow or squeezing a neighbor more than expected. Set `min-width: 0` on each flex item in the shrink chain for rows, or `min-height: 0` for columns, with logical equivalents `min-inline-size: 0` and `min-block-size: 0` when writing modes vary. For visible truncation, also set `overflow: hidden`, `white-space: nowrap`, and `text-overflow: ellipsis` on the truncating element, or use a multi-line clamp; `min-width: 0` only permits shrinking and does not hide overflowing content.

```css
.row {
  display: flex;
  gap: 1rem;
}

.row > .label {
  flex: 1 1 auto;
  min-width: 0; /* allow the flex item to shrink below its content floor */
}

.row > .label > .text {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
```

**How it helps (Real-world use).**

- A file list truncates long filenames with an ellipsis instead of pushing action buttons off-screen.
- A chat or email header keeps an avatar and action button at fixed size while a long subject or email address shrinks and truncates.
- A scrollable column panel uses `min-height: 0` so its body can shrink inside a height-constrained app shell and scroll independently.

**Common pitfalls.**

- **Wrong:** add `text-overflow: ellipsis` and expect truncation → **Why it breaks:** ellipsis needs a constrained box, clipped overflow, and nowrap or a line clamp; in a flex row the flex item also needs `min-width: 0` before it can become narrower than its content → **Right fix:** clear the automatic minimum on the flex item, then apply `overflow: hidden`, `white-space: nowrap`, and `text-overflow: ellipsis` to the truncating element.
- **Wrong:** put `overflow: hidden` or `overflow: clip` on a child instead of the flex item to clear the minimum → **Why it breaks:** the overflow property must be on the flex item itself, and only `hidden`, `auto`, or `scroll` zero the automatic minimum; `clip` does not → **Right fix:** set `min-width: 0` or `min-height: 0` on the flex item directly, and use clipping on the inner text element only for visible truncation.
- **Wrong:** treat `min-width: 0` as the fix for every direction → **Why it breaks:** in a column flex container the main axis is height, so `min-width: 0` does not clear the height floor → **Right fix:** use `min-height: 0` or `min-block-size: 0` for columns and ensure the container has a constrained height that can become tight.

---

### Concept 12 · LAY.02.12 — Order [P2]

> **In one line:** `order` changes where flex items are painted and laid out, while DOM order, keyboard focus order, and screen-reader reading order stay in source order.

**What it is.** `order` is a flex-item property that accepts an integer. Its initial value is `0`. Items are laid out in ascending order value. Items with the same value stay in source order, and negative values are allowed. It changes visual and paint order only.

**Why it matters.** Visual order and logical order can diverge, and that creates accessibility problems. A keyboard user tabs through the DOM order and sees focus jump around the screen, while screen readers read the source order that may no longer match what sighted users see. `order` is useful for small purely visual changes, not for rebuilding content sequence.

**What it does.**

| Point | Behavior |
| --- | --- |
| Affected order | Visual layout and paint order only |
| Unaffected order | DOM order, sequential focus order, screen-reader reading order |
| Default and ties | Initial `0`; equal values keep source order |
| Negative values | Allowed; they sort before `0` |
| Modern alternatives | `reading-flow` and `reading-order` exist in Chromium but are not Baseline as of late 2026 |

**How it works.** Items are grouped by their `order` value and laid out from the lowest value to the highest, while the browser’s tab sequence and accessibility tree still follow DOM order. If the visual order matters to understanding or interaction, change the DOM; reserve `order` for decorative or non-sequential shifts that preserve comprehension. Test with a keyboard and a screen reader, and do not rely on `reading-flow` or `reading-order` for production while they remain limited-availability.

```css
.badge {
  order: -1; /* visually first, but still after its DOM siblings for focus and reading */
}
```

**How it helps (Real-world use).**

- A decorative badge or status dot moves visually before a label without duplicating markup, while focus and reading order remain tied to the label in the DOM.
- A purely visual secondary icon can move after a primary action on wide screens without changing how a keyboard user reaches the two controls.
- When a responsive design seems to need extensive `order` changes, moving the markup instead keeps focus and reading order aligned across breakpoints.

**Common pitfalls.**

- **Wrong:** expect `order` to change tab order so focus follows the new visual order → **Why it breaks:** focus stays in DOM order while visuals move, which is why focus appears to jump → **Right fix:** reorder the DOM when sequence matters, and use `order` only for changes that do not affect meaningful navigation sequence.
- **Wrong:** reorder major content blocks with `order` across responsive breakpoints → **Why it breaks:** visual reordering can create a serious mismatch between sighted and keyboard or screen-reader users → **Right fix:** move the markup or choose a layout that preserves reading order across all breakpoints.
- **Wrong:** assume `reading-flow` and `reading-order` make `order` safe now → **Why it breaks:** they are supported only in Chromium and are not Baseline, so other browsers keep DOM-order navigation → **Right fix:** keep DOM order as the source of truth and treat those properties as unavailable for production.

**2027 / Browser note.** `reading-flow` and `reading-order` exist in Chromium but are still limited-availability and not Baseline as of late 2026. Until support is broad, `order` remains a visual-only tool, and keyboard focus and screen-reader reading order continue to follow the DOM.

---

### Concept 13 · LAY.02.13 — Nested flex pitfalls [P1]

> **In one line:** When flex containers are nested, automatic minimums, percentage bases, and alignment settings compound at every level, so each level must be checked on its own.

**What it is.** A flex item can itself be a flex container. Each nested container gets its own axis, alignment, wrapping, and sizing rules. Common problems come from automatic minimums propagating through every level of a shrink chain, percentage bases or heights resolving against an indefinite container, and assuming alignment is inherited.

**Why it matters.** A row can look correct at one level and still overflow because an inner wrapper still has `min-width: auto`. Alignment is also per container: `align-items` is not inherited, and a child’s `align-self: auto` resolves against its own parent container’s `align-items`. Percentages add another layer because a percentage basis needs a definite container size, and indefinite heights can make content sizing kick in where a percentage was expected.

**What it does.**

| Issue | What happens | Fix |
| --- | --- | --- |
| Automatic minimum chain | Every non-scrollable flex item in the chain may refuse to shrink below content | Remove the floor at each level that must shrink: `min-width: 0` in rows, `min-height: 0` in columns |
| Indefinite percentage base | A percentage basis or height can resolve as content instead of the intended percentage | Give the container a definite size or use a non-percentage basis such as `0` or a length |
| Alignment assumption | Children do not inherit `align-items`; `align-self: auto` uses the immediate parent’s value | Set `align-items` explicitly on each nested container whose alignment matters |
| Overflow location | Overflow can appear at an outer edge even though the inner content is the cause | Handle truncation and overflow at the leaf element that actually contains the text |

**How it works.** Treat each nested flex container as its own layout: choose its `flex-direction`, decide wrapping, and set its alignment. Trace the shrink chain from the outermost constrained container down to the text or media element, and clear the automatic minimum on every flex item along a main-axis shrink path for that axis. Check percentage bases and percentage heights, which need a definite containing block size or else the browser may fall back to content-based sizing. Put truncation on the leaf: `min-width: 0` on the flex ancestors that must shrink, then overflow clipping, nowrap or line clamp, and ellipsis on the text element itself.

```css
.page-row {
  display: flex;
  gap: 1rem;
}

.page-row > .sidebar {
  flex: none;
  width: 14rem;
}

.page-row > .main {
  flex: 1 1 0;
  min-width: 0; /* this level must shrink below content */
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.main > .panel {
  display: flex;
  min-height: 0; /* column-axis shrink chain */
  flex: 1 1 auto;
}

.panel > .content {
  flex: 1 1 auto;
  min-width: 0;
  overflow: auto;
}
```

**How it helps (Real-world use).**

- An application shell combines a fixed sidebar, a flexible main column, stacked panels, and scrollable content while every shrink level clears the right main-axis minimum.
- A card grid item contains a flex header row with a fixed avatar, a shrinking title that truncates, and a trailing menu, so the inner row stays stable at narrow widths.
- A nested column panel inside a dashboard lets its body scroll by setting `min-height: 0` along the column chain rather than only on the outer wrapper.

**Common pitfalls.**

- **Wrong:** put `min-width: 0` on the outer flex item and assume the whole chain can shrink → **Why it breaks:** every flex item on the shrink path can impose its own automatic minimum, so an inner wrapper can still force overflow → **Right fix:** clear the main-axis floor at each level that must shrink, using `min-width: 0` for rows and `min-height: 0` for columns.
- **Wrong:** put `min-width: 0` on every nested container → **Why it breaks:** column chains need `min-height: 0`, and removing minimums blindly can collapse content that should keep its size → **Right fix:** match the property to the main axis and the intended shrinking goal at each level.
- **Wrong:** expect nested containers to inherit alignment and direction from the parent → **Why it breaks:** neither `flex-direction` nor `align-items` is inherited, and each flex container sets its own axis and default alignment → **Right fix:** set `flex-direction` and `align-items` explicitly on each nested container when they matter.

---

### Concept 14 · LAY.02.14 — Flex vs grid choice [P0]

> **In one line:** Flexbox is content-out and lays out one line at a time, while Grid is layout-in and creates shared tracks across rows and columns.

**What it is.** Flexbox and Grid are complementary layout models. Flexbox distributes items along one main axis, with optional wrapping into independent lines. Grid defines rows and columns as shared tracks and places items into them. The useful distinction is not simply “one-dimensional versus two-dimensional,” because flex can wrap and grid can be used for simple one-axis layouts; the real difference is content-driven distribution versus track-driven structure.

**Why it matters.** Choosing the wrong model creates fragile layouts. A flex row imitating a dashboard grid with percentage widths breaks when gaps are added, and wrapped flex lines do not align columns across rows. Grid solves shared alignment, explicit placement, and responsive track sizing directly, while Flex remains the better fit for toolbars, navigation clusters, media objects, and content-sized distribution.

**What it does.**

| Choice | Flexbox | Grid |
| --- | --- | --- |
| Layout mindset | Content-out: items determine line breaks and shares | Layout-in: the container defines tracks, then items place into them |
| Axes | One main axis controls flow; wrapping creates independent lines | Rows and columns are defined together as shared tracks |
| Cross-line alignment | Wrapped lines are independent; columns do not align across lines | Items and nested grids can align across shared tracks, including with subgrid |
| Typical uses | Toolbars, button groups, navigation, media objects, tag lists, fill-the-rest rows | Dashboards, card grids, page shells, form layouts, any layout needing aligned rows and columns |
| Responsive tools | `flex-wrap`, flexible bases, `gap` | `repeat()`, `auto-fit` and `auto-fill`, `minmax()`, `fr`, container queries |

**How it works.** Ask whether items should decide their own flow from content or whether the container needs shared columns and rows. Content-driven, single-axis distribution points to Flexbox, while shared tracks or cross-row alignment point to Grid. For a flex row that needs equal flexible columns, use a zero basis and clear automatic minimums, and wrap only when a preferred basis gives a break threshold. For a grid, define tracks explicitly and remember that `1fr` has an automatic minimum floor, so use `minmax(0, 1fr)` when tracks must be allowed to shrink below content. Combine the models: a grid can hold cards whose internal toolbars are flex rows, and a flex item can contain a grid.

```css
.dashboard {
  display: grid;
  gap: 1rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr));
}

.toolbar {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
```

**How it helps (Real-world use).**

- A dashboard uses Grid for shared card and chart tracks, while each card’s internal header uses Flexbox for a title and trailing action button.
- A navigation bar uses Flexbox because its items flow naturally along one axis and wrap into independent lines on smaller screens.
- A form or settings page uses Grid for aligned label and control columns, with flex rows inside each field for inputs and inline help text.

**Common pitfalls.**

- **Wrong:** claim Flexbox is one-dimensional and therefore can never wrap or line up rows → **Why it breaks:** Flexbox can wrap into multiple lines, but those lines are independent and have no shared column tracks → **Right fix:** use Flexbox for one-axis content-driven flow and switch to Grid when items in different rows must align.
- **Wrong:** use flex with percentage widths for a dashboard grid → **Why it breaks:** gaps add to percentage widths, and wrapped flex lines do not align across rows → **Right fix:** use Grid tracks with `minmax()` and `fr`, and account for `1fr`’s automatic minimum floor with `minmax(0, 1fr)` when needed.
- **Wrong:** assume a layout must be either all Flexbox or all Grid → **Why it breaks:** most real interfaces naturally mix content-driven rows inside track-based page structures, and forcing one model can make the other part harder → **Right fix:** use Grid for shared structure and Flexbox for content-driven rows inside grid areas.

### Authoritative Sources for Section 2

- https://www.w3.org/TR/css-flexbox-1/
- https://www.w3.org/TR/css-flexbox-1/#flex-direction-property
- https://www.w3.org/TR/css-flexbox-1/#flex-property
- https://www.w3.org/TR/css-flexbox-1/#min-size-auto
- https://www.w3.org/TR/css-flexbox-1/#flex-wrap-property
- https://www.w3.org/TR/css-flexbox-1/#order-property
- https://www.w3.org/TR/css-align-3/
- https://www.w3.org/TR/css-align-3/#distribution-flex
- https://www.w3.org/TR/css-align-3/#gaps
- https://www.w3.org/TR/css-align-3/#overflow-values
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Basic_concepts
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Aligning_items
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Controlling_flex_item_ratios
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Wrapping_items
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Ordering_items
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Relationship_with_other_layout_methods
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Box_alignment/In_flexbox
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Box_alignment/Overview
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/flex
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/flex-grow
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/flex-shrink
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/flex-basis
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/flex-wrap
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/justify-content
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/align-items
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/align-self
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/align-content
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/gap
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/min-width
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/order
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/reading-flow
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/reading-order
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Grid_layout/Subgrid
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Containment/Container_queries
- https://developer.mozilla.org/en-US/docs/Glossary/Baseline/Compatibility
- https://web-platform-dx.github.io/web-features-explorer/features/flexbox-gap
- https://web-platform-dx.github.io/web-features-explorer/features/container-queries/
- https://web-platform-dx.github.io/web-features-explorer/features/align-content-block
- https://caniuse.com/flexbox
- https://caniuse.com/flexbox-gap
