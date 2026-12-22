# D03 · CSS core — §3 expanded explanations

> Companion to `03-css-core.md` §3 (Box model & sizing — 12 concepts).
> IDs and priorities match the compact ledger; IDs are stable.
> Research verified December 2026 (Chromium 152, MDN BCD/webstatus, W3C drafts) — re-verify time-sensitive claims before reusing in 2027+.
> Scope: §3 only.

## Contents

- `CSS.03.01` · content-box vs border-box [P0]
- `CSS.03.02` · Width and height [P1]
- `CSS.03.03` · Padding [P1]
- `CSS.03.04` · Margin [P1]
- `CSS.03.05` · Margin collapsing [P1]
- `CSS.03.06` · min/max-width and height [P0]
- `CSS.03.07` · aspect-ratio [P0]
- `CSS.03.08` · Overflow [P0]
- `CSS.03.09` · Logical properties [P0]
- `CSS.03.10` · Percentage resolution [P1]
- `CSS.03.11` · Intrinsic sizing keywords [P1]
- `CSS.03.12` · Box model debugging [P1]

---

### CSS.03.01 · content-box vs border-box [P0]

**What it is:** Every element generates a box with four edges: the content box, the padding box, the border box, and the margin box. `box-sizing` chooses whether the `width` and `height` you specify describe the content box (`content-box`, the initial value) or the border box (`border-box`). Margin is never included in either mode.

**Why it matters:** `box-sizing` changes what a width declaration means. It decides whether padding and borders add to an element's outer size or eat into its content, which in turn changes responsive grids, form controls, percentage layouts, and whether a `100%`-wide element overflows its parent.

**What it does:** `content-box` applies the specified size to the content box and adds padding and border outside it. `border-box` applies the specified size to the border box, so the content area is reduced by padding and border. The property affects explicit sizes, `min-width`/`min-height`, `max-width`/`max-height`, `flex-basis`, and the logical `inline-size`/`block-size` equivalents. It does not change an automatically sized box or the outer size produced by an intrinsic keyword such as `min-content`.

| Declaration in a 300px-wide parent | `content-box` | `border-box` |
|---|---|---|
| `width: 100px; padding: 10px; border: 5px` | 100px content; 130px border box | 70px content; 100px border box |
| `min-width: 100px` plus the same padding/border | 130px outer minimum | 100px outer minimum |
| `flex: 0 0 100px` plus the same padding/border | 130px flex basis | 100px flex basis |

**How it works:** The containing block for a child's percentage width is the parent's **content box**, so the parent's `box-sizing` and padding change the child's percentage base. A border-box element cannot shrink below its padding and border; in a live check, `width: 20px; padding: 15px; border: 5px` produced a 39.6px border box at DPR 1.25 and zero content width. `box-sizing` is not inherited. Chromium's UA stylesheet is mixed: text inputs, textareas, ranges, file inputs, fieldsets, legends, and `hr` are content-box; checkboxes, submit buttons, buttons, selects, and tables are border-box.

Intrinsic and automatic sizes keep their content-driven outer size under both modes. With Arial 16px text, `width: max-content; padding: 20px; border: 5px` rendered a 202.56px outer box in both modes; only the computed `width` changed (152.96px content-box vs 202.56px border-box). A replaced image with `width: 100px; padding: 10px; border: 5px` rendered at 129.6 × 79.6 content-box (image content 100 × 50), but 100 × 64.8 border-box (image content 70 × 35) — border-box can shrink the rendered replaced content, not just its surrounding space.

**Syntax & example:**
```css
/* Include pseudo-elements: * alone does not match ::before/::after */
*,
*::before,
*::after {
  box-sizing: border-box;
}

.field {
  inline-size: 100%;
  padding: 0.75rem 1rem;
  border: 1px solid;
}

.thumbnail {
  inline-size: 8rem;
  padding: 0.5rem;
  border: 2px solid;
  /* border-box: the rendered image content is smaller than 8rem */
}
```
```html
<input class="field" type="text" value="Full width">
<img class="thumbnail" src="photo.jpg" alt="">
```

**Common mistakes:**
- Using `* { box-sizing: border-box; }` and assuming pseudo-elements are covered. Use `*, *::before, *::after`.
- Expecting border-box to make an auto-sized or intrinsic-sized box smaller. It changes the interpretation of a specified size, not the outer size of `auto`, `min-content`, or `max-content`.
- Forgetting that padding on a parent changes a child's percentage base.
- Setting `width: 100%` with content-box padding and borders, then wondering why the element overflows.
- Assuming border-box can force content to a negative width. It clamps at the padding and border size.
- Treating `box-sizing` as inherited or as a universal reset that fixes every form control.
- **Fix:** decide on one global box-sizing model, audit third-party widgets, and inspect computed width plus client/offset metrics when the visual box and declared width disagree.

**Related concepts:** `CSS.03.02` width and height · `CSS.03.03` padding · `CSS.03.04` margin · `CSS.03.06` min/max sizes · `CSS.03.10` percentage resolution · `CSS.03.12` debugging.

**Sources:** CSS Sizing Level 3 §3.3; MDN `box-sizing`; live tests in Chromium 152 (Dec 2026).

---

### CSS.03.02 · Width and height [P1]

**What it is:** `width` and `height` set a box's preferred inline and block size; their logical equivalents are `inline-size` and `block-size`. `auto` lets the layout algorithm choose the size from the formatting context, the containing block, the element's content, and any intrinsic ratio.

**Why it matters:** Fixed dimensions are the most common source of clipped text, distorted images, and layout shift. Understanding which sizes are definite, which are content-driven, and which are ignored by a formatting context prevents brittle heights and mysterious percentage failures.

**What it does:** A block-level box with `width: auto` fills the available inline space; an inline non-replaced box ignores `width` and `height`; a float with `width: auto` uses shrink-to-fit; an absolutely positioned box with opposing insets and `auto` size stretches between them; flex and grid items use their own auto-sizing rules. A replaced element with one auto dimension preserves its intrinsic ratio. A percentage height resolves only when the containing block has a definite block size.

**How it works:** Percentage heights require a definite chain. `html, body { height: 100% }` can make a child's `height: 100%` resolve, but a parent with only `min-height: 200px` does not make a child's `height: 50%` definite — in a live check the child stayed at 0. A definite 200px parent produced 100px. An `aspect-ratio: 2 / 1` parent 200px wide produced a 50px child height, and a flex container with a definite 200px height also made the child 50% resolve.

Absolute auto sizing uses the containing block's padding box. In a 320 × 220 padding box, `left: 10px; right: 20px; top: 10px; bottom: 30px; width: auto; height: auto` produced a 290 × 180 box. Adding explicit `width: 100px; height: 50px` with `inset: 0; margin: auto` centered the box because the auto margins absorbed the remaining space. Replaced images preserved a 2:1 ratio when only one dimension was set; setting both dimensions distorted them, while `max-width: 100%` shrank a 400 × 200 image to fit a 200px container but did not upscale it in a wider one. Visible overflow can produce a larger `scrollHeight` than `clientHeight` from a transformed child without making the box programmatically scrollable; `hidden` and `auto` can be scrolled by script.

**Syntax & example:**
```css
.responsive-image {
  width: 100%;
  height: auto;          /* preserve intrinsic ratio */
  max-width: 100%;
}

.dialog {
  position: fixed;
  inset: 0;
  width: min(32rem, calc(100% - 2rem));
  height: fit-content;
  margin: auto;          /* center with auto margins */
}

.hero {
  min-height: 24rem;     /* content can grow; no fixed height */
}
```
```html
<img class="responsive-image" src="hero.jpg" alt="">
<div class="dialog">…</div>
```

**Common mistakes:**
- Setting `height: 100%` inside a parent whose height is `auto` or only `min-height`-constrained.
- Putting a fixed height on a text container and clipping translated, wrapped, or user-scaled content.
- Setting both `width` and `height` on an image and distorting it; use one auto dimension plus `object-fit` when necessary.
- Expecting `width` or `height` to affect a non-replaced inline element.
- Assuming `max-width: 100%` will upscale a small image; it only caps it.
- Forgetting that a float or absolutely positioned auto-width box uses shrink-to-fit or inset-based sizing, not normal block fill.
- **Fix:** prefer `min-height`, `max-width`, and intrinsic sizing; test with long content, zoom, and a narrow container.

**Related concepts:** `CSS.03.01` box sizing · `CSS.03.03` padding · `CSS.03.06` min/max sizes · `CSS.03.07` aspect-ratio · `CSS.03.10` percentage resolution · `CSS.03.12` debugging.

**Sources:** CSS 2.1 §10; CSS Sizing Level 3 §3–4; MDN `width`, `height`; live tests in Chromium 152 (Dec 2026).

---

### CSS.03.03 · Padding [P1]

**What it is:** Padding is the space between the content box and the border, inside the element's background and hit area. It has four physical longhands, shorthand forms, and logical `padding-inline`/`padding-block` aliases.

**Why it matters:** Padding defines internal rhythm and the size of interactive hit areas. It also has formatting-context-specific behavior: vertical padding on an inline element paints outside the line box, while the same padding on an inline-block or replaced element changes line layout.

**What it does:** The shorthand accepts one to four values in top/right/bottom/left order; two values mean block/inline in horizontal writing, and three mean top/inline/bottom. Padding percentages — including top and bottom — resolve against the containing block's inline size, not its height. Negative padding is invalid. `display: contents` generates no box, so its computed padding has no layout effect. Padding is included in hit-testing for normal boxes.

**How it works:** For a non-replaced inline box, vertical padding increases the painted area but does not increase the line box height or move subsequent lines; horizontal padding does affect inline spacing. In a live check, a span with 20px vertical padding measured 57.6px high while the containing paragraph stayed 40px high with 20px line-height. For an inline replaced element, padding and border do grow the line box: a 40 × 40 image with 10px padding and 5px border became a 69.6px border box, and the paragraph grew to 89.6px. Inline-block elements behave similarly, and their vertical margins also affect the line box. Table-cell padding works normally. `box-decoration-break: clone` is supported in Chromium for fragmented inline decoration.

Touch-target sizing is not created by padding alone. WCAG 2.5.8 (AA) requires a 24 × 24 CSS-pixel minimum target; WCAG 2.5.5 (AAA) requires 44 × 44. A button with 12px vertical and 16px horizontal padding plus a 1px border measured about 45.6px tall in Chromium's default button style. A 28px-tall control clears the 24px AA minimum but still falls short of the 44px AAA target.

**Syntax & example:**
```css
.button {
  padding-block: 0.75rem;
  padding-inline: 1rem;
  min-height: 44px;       /* AAA target, including content */
  min-width: 44px;
}

.prose p {
  padding-block: 0.75rem;
}

.icon {
  padding: 0.5rem;
  border: 1px solid;
}
```
```html
<button class="button">Save</button>
<p>Readable paragraph spacing.</p>
```

**Common mistakes:**
- Claiming a 44px touch target as the WCAG AA requirement; AA is 24 × 24, AAA is 44 × 44.
- Adding vertical padding to a non-replaced inline link and expecting the line height or surrounding rhythm to grow.
- Assuming percentage padding resolves against the element's own width or the containing block's height; it uses the containing block's inline size.
- Using negative padding; the declaration is invalid.
- Expecting padding on `display: contents` to create space.
- Forgetting that padding is included in border-box width and can shrink the content area.
- **Fix:** use padding for internal space and hit area, then verify the actual border box with `getBoundingClientRect()`; use `min-height`/`min-width` when a target size is mandatory.

**Related concepts:** `CSS.03.01` box sizing · `CSS.03.02` width and height · `CSS.03.04` margin · `CSS.03.09` logical properties · `CSS.03.10` percentages · `CSS.03.12` debugging.

**Sources:** CSS 2.1 §8.4; CSS Logical Properties Level 1; MDN `padding`; WCAG 2.5.8 and 2.5.5; live tests in Chromium 152 (Dec 2026).

---

### CSS.03.04 · Margin [P1]

**What it is:** Margin is space outside the border box. It can be positive, zero, negative, or `auto`; logical aliases include `margin-inline`, `margin-block`, `margin-inline-start`, and `margin-block-end`.

**Why it matters:** Margins control spacing between flow boxes and enable centering, but they also collapse, resolve percentages against the inline axis, and interact with `gap`. Misunderstanding them produces double spacing, off-center elements, and negative-margin hacks.

**What it does:** `margin: auto` absorbs free space where the layout algorithm supports it: block-level horizontal margins can center a fixed-width box, flex/grid auto margins absorb free space on their axis, absolutely positioned boxes with opposing insets and a definite size can center via auto margins, and column flex items can center vertically with `margin-block: auto`. All four margin percentages resolve against the containing block's inline size. Negative margins can overlap following content or widen an auto-width block. Margins on flex and grid items do not collapse; they add to `gap`.

**How it works:** Vertical margins on non-replaced inline elements compute but do not affect line-box spacing; horizontal margins do. Inline-block and replaced elements are different: a 20px vertical margin increased a paragraph's height from 40px to 80px in a live check. A `<td>` can compute a margin value but table-cell layout ignores it. Table elements' margins collapse with adjacent siblings like block margins. `margin-trim` is not supported in Chromium 152 (MDN BCD lists Chrome 155, Safari 16.4, and Firefox behind a preview), so do not rely on it for production spacing yet.

Auto margins in flex/grid can replace spacer elements: `margin-inline-start: auto` pushes a flex item to the end, and `margin: auto` centers a grid item in its cell. Margins and gaps are additive; a 20px margin plus a 20px gap produced 40px of separation in both flex and grid tests. Percentage top margins still use the containing block's width, so a 10% top margin in a 300px-wide block is 30px even if the block is only 100px tall.

**Syntax & example:**
```css
.centered {
  width: min(60rem, 100%);
  margin-inline: auto;
}

.toolbar {
  display: flex;
  gap: 0.75rem;
}

.toolbar .push-end {
  margin-inline-start: auto;
}

.stack > * + * {
  margin-block-start: 1rem;
}
```
```html
<div class="centered">Page content</div>
<div class="toolbar"><button>Back</button><button class="push-end">Next</button></div>
```

**Common mistakes:**
- Combining `gap` with margins and expecting the larger value to win; they add.
- Using `margin: auto` on a non-replaced inline element and expecting horizontal centering.
- Expecting vertical margins on an inline link to create line spacing.
- Expecting `<td>` margins to work; use padding or cell spacing instead.
- Assuming a percentage top margin resolves against the parent's height.
- Relying on `margin-trim` before it is broadly available.
- **Fix:** use `gap` for flex/grid spacing, `margin-inline: auto` for block centering, and verify the used margin in DevTools when negative or percentage margins are involved.

**Related concepts:** `CSS.03.01` box sizing · `CSS.03.03` padding · `CSS.03.05` margin collapsing · `CSS.03.09` logical properties · `CSS.03.10` percentages.

**Sources:** CSS 2.1 §8.3; CSS Box Model Level 3; CSS Flexbox Level 1; CSS Grid Level 1; MDN `margin`, `margin-trim`; live tests in Chromium 152 (Dec 2026).

---

### CSS.03.05 · Margin collapsing [P1]

**What it is:** Adjoining block-axis margins can combine into one collapsed margin. Collapsing applies to vertical margins in horizontal writing modes and to the block axis in vertical writing modes; horizontal/inline-axis margins never collapse.

**Why it matters:** Collapsing explains why a parent and first child appear to share a margin, why two sections produce less space than the sum of their margins, and why a small padding or `flow-root` changes the result. Guessing leads to arbitrary padding and negative-margin patches.

**What it does:** Margins collapse when they are adjoining: both boxes participate in the same block formatting context, no line box, clearance, padding, or border separates them, and they meet as a top margin with a first in-flow child, a bottom margin with the next in-flow sibling, a last child's bottom margin with an auto-height parent's bottom margin, or a box's own top and bottom margins when it is empty. The collapsed margin is the largest positive margin plus the most negative margin. Margins of the root element, floats, absolutely positioned boxes, inline-block boxes, flex/grid items, and boxes that establish new block formatting contexts do not collapse with their children.

**How it works:** Suppression depends on where the separator is. Padding or a border on the **parent** stops its top/bottom margin from collapsing with a child; padding on a **sibling** does not stop sibling margins from collapsing. `overflow: hidden`, `auto`, or `scroll` establishes a block formatting context and stops parent–child collapse; `overflow: clip` does **not**. `display: flow-root`, inline-block, flex/grid containers, floats, absolute positioning, and `contain: layout`/`paint` also stop the relevant collapse. Inline content before a child stops top-margin collapse.

Live Chromium 152 checks: sibling margins 20px + 30px produced a 30px gap; a first child's 40px top margin collapsed through a parent with no border/padding; adding `border-top`, `padding-top`, `overflow: hidden`, `flow-root`, `contain: layout`, `contain: paint`, `inline-block`, flex, or grid stopped that parent–child collapse; inline text before the child also stopped it. `overflow: clip` did not. Negative margins merged as expected: 40px + −10px → 30px, and a triple collapse of 20px + 30px + 40px → 40px (with a −60px margin → −20px). Empty blocks self-collapsed only under the zero-min-height/zero-or-auto-height conditions; `flow-root` stopped self-collapse-through, while `overflow: clip` did not. Clearance from a float won over a child's top margin, and the cleared element's bottom margin still collapsed with the next sibling. Vertical-rl block margins collapsed horizontally, as required by the block axis. Table margins collapsed with siblings.

A bottom-collapse nuance worth testing: with a parent `height: auto`, a last child's 40px bottom margin collapsed out even when `min-height` equaled the content height (`min-height: 10px`, 10px child → parent 10px, 40px gap after). A `min-height` that actually made the parent taller (`11px+`) stopped the collapse. MDN's simplified “unless the parent has a defined height or min-height” is therefore too coarse; browser behavior depends on the resolved height.

**Syntax & example:**
```css
/* A new formatting context keeps child margins inside */
.card {
  display: flow-root;
  padding: 1rem;
}

/* Flex/grid items do not collapse margins */
.stack {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
```
```html
<section class="card"><h2>Title</h2><p>Body</p></section>
<div class="stack"><div>One</div><div>Two</div></div>
```

**Common mistakes:**
- Saying “overflow, padding, or borders always suppress collapse.” Padding/border only separate the specific adjoining edges; sibling margins still collapse.
- Using `overflow: clip` to stop margin collapse; use `hidden`, `auto`, `scroll`, or `flow-root` instead.
- Forgetting that flex/grid items never collapse margins, so their margins add to gaps.
- Expecting `min-height` always to stop bottom-margin collapse.
- Forgetting that a float or clearance changes which margins are adjoining.
- Trying to collapse horizontal margins; they never collapse.
- **Fix:** choose `display: flow-root` or flex/grid layout when spacing must be contained, and inspect the actual gap rather than summing margins.

**Related concepts:** `CSS.03.04` margin · `CSS.03.08` overflow/BFC · `CSS.03.09` logical properties · `CSS.03.10` percentages · `CSS.03.12` debugging.

**Sources:** CSS 2.1 §8.3.1 and CSS 2.2 draft; MDN margin-collapsing guide; live tests in Chromium 152 (Dec 2026).

---

### CSS.03.06 · min/max-width and height [P0]

**What it is:** `min-width`, `min-height`, `max-width`, and `max-height` constrain a box after its preferred size is calculated. Logical equivalents are `min-inline-size`, `max-inline-size`, `min-block-size`, and `max-block-size`. They accept lengths, percentages, and intrinsic keywords such as `min-content`.

**Why it matters:** Constraints let layouts survive content changes: prose max-width, media caps, skeleton heights, and table containment. They also expose automatic minimum sizes in flex/grid, where a child's content can refuse to shrink until `min-width: 0` or `minmax(0, 1fr)` is applied.

**What it does:** When minimum and maximum conflict, the minimum wins. In a live test, `width: 50px; max-width: 100px; min-width: 200px` rendered 200px. A `max-width` caps a preferred size but does not force a smaller size when content is narrower. Percentage min/max sizes resolve against the containing block; percentage heights still need a definite block-size basis. The automatic minimum size of a flex/grid item is content-based when its overflow is `visible` or `clip`; `hidden`, `auto`, or `scroll` makes the item a scroll container and zeros that automatic minimum. `min-width: 0` and `minmax(0, 1fr)` are the explicit fixes.

**How it works:** In a nowrap flex row 120px wide, a long unbreakable word made a default item 215.05px wide and expanded the parent's scroll width. `overflow: hidden` or `auto` reduced it to 120px; `overflow: clip` did not. Grid `1fr 1fr` tracks behaved the same way: `visible`/`clip` expanded the first track to 215.05px, while `hidden`/`auto` kept 100px/100px; `min-width: 0` kept the tracks at 100px/100px but the content still overflowed, and `minmax(0, 1fr)` achieved the same track sizing. A column flex container 100px tall with a 200px child kept the child at 200px by default; `min-height: 0` or `overflow: hidden` shrank it to 100px. A 400 × 200 image in a 100px flex container stayed 400px wide by default; `min-width: 0` with `height: auto` produced 100 × 50, preserving the ratio.

Percentage edge cases: `min-height: 50%` in an auto-height parent behaved like 0; a definite 200px parent made it 100px. `max-height: 50%` was ignored in an auto-height parent, but in a definite 200px parent it capped a 300px content box at 100px (the content overflowed). `max-width: 50%` of a 300px parent was 150px. `min-width: 100%` plus 20px horizontal padding in a 300px content-box parent produced a 340px box; border-box kept it at 300px.

**Syntax & example:**
```css
.prose {
  max-width: 65ch;
  min-width: 0;
}

.media {
  width: 100%;
  max-width: 40rem;
  height: auto;
}

.flex-child {
  min-width: 0;          /* allow shrinking below content minimum */
}

.grid {
  grid-template-columns: minmax(0, 1fr) minmax(0, 2fr);
}

.table-wrap {
  max-width: 100%;
  overflow-x: auto;
}
```
```html
<div class="table-wrap"><table>…</table></div>
```

**Common mistakes:**
- Using `max-width` when the actual problem is an automatic minimum size in flex/grid; use `min-width: 0` or `minmax(0, 1fr)`.
- Forgetting that `overflow: clip` does not zero the automatic minimum size.
- Adding `min-width: 100%` plus padding in content-box and overflowing the parent.
- Expecting percentage heights to resolve against an auto-height parent or a parent with only `min-height`.
- Using a fixed width where a max-width plus `width: 100%` is more robust.
- Forgetting that a table needs a scroll wrapper; a max-width alone may not contain its min-content width.
- **Fix:** inspect the used min/max values and scroll width; use logical min/max properties for writing-mode-aware constraints.

**Related concepts:** `CSS.03.01` box sizing · `CSS.03.02` width and height · `CSS.03.07` aspect-ratio · `CSS.03.08` overflow · `CSS.03.10` percentages · `CSS.03.11` intrinsic sizing.

**Sources:** CSS Sizing Level 3 §3.1, §5; CSS Flexbox Level 1 §4.5; CSS Grid Level 1; MDN `min-width`, `max-width`, `min-height`, `max-height`; live tests in Chromium 152 (Dec 2026).

---

### CSS.03.07 · aspect-ratio [P0]

**What it is:** `aspect-ratio` gives a box a preferred width-to-height ratio. Its syntax is `auto || <ratio>`: `auto` uses a replaced element's natural ratio, and the optional `<ratio>` supplies a preferred ratio, including before a replaced element loads.

**Why it matters:** A ratio reserves space before images load, prevents layout shift, and keeps media wrappers, cards, and thumbnails proportional. It is also easy to misuse as a hard constraint: content, min/max constraints, and flex/grid alignment can all change the final size.

**What it does:** At least one box dimension must be auto for the ratio to affect preferred sizes. With a definite width and auto height, the ratio derives height; with a definite height and auto width, it derives width; with both dimensions definite, the ratio has no effect on those preferred sizes. Min/max constraints win and can break the ratio. A non-replaced auto-height ratio box can grow to fit content; `min-height: 0`, `overflow: hidden`, or a fixed height can prevent that growth. For replaced elements, `auto && ratio` uses the natural ratio after the content loads; HTML `width`/`height` attributes are exposed as a pre-load fallback ratio.

**How it works:** Live checks: `width: 160px; aspect-ratio: 16 / 9` → 160 × 90. `height: 90px; width: auto` on a block → 160 × 90, with the ratio deriving width rather than stretching to the parent. `width: 160px; height: 50px; aspect-ratio: 16 / 9` ignored the ratio and stayed 160 × 50. `max-height: 60px` produced 160 × 60; `min-width: 200px` produced 200 × 112.5; `max-width: 100px` with `height: 90px` produced 100 × 90. A 300px child inside an auto-height 160px-wide ratio box grew the box to 160 × 300; `min-height: 0` and `overflow: hidden` kept 160 × 90, while `overflow: clip` alone grew to 160 × 300 in Chromium 152. A fixed height kept 160 × 90 with visible overflow.

Box sizing selects the measured box: content-box `width: 160px; padding: 10px` plus `16 / 9` rendered 180 × 110; border-box rendered 160 × 90. A loaded 2:1 image with `width: 160px; aspect-ratio: auto 16 / 9` stayed 160 × 80 because the natural ratio won; explicit `16 / 9` produced 160 × 90. A broken or no-source `<img width="400" height="200">` computed `aspect-ratio: auto 400 / 200` and reserved 160 × 80 with `width: 160px; height: auto`, despite a 0 × 0 natural size. Flex stretching overrode the ratio in one test: a 100px 1/1 item beside a 200px-tall sibling became 100 × 200; `align-self: start` kept 100 × 100. An analogous fixed-row grid test kept 100 × 100 rather than stretching, so cross-axis stretching with a ratio is layout-context dependent. Decimal `0.5` produced 160 × 320; `16 / 0` was accepted and produced height 0; `0 / 0` was accepted and produced 160 × 0; a negative ratio was invalid and fell back to `auto`.

**Syntax & example:**
```css
.media {
  aspect-ratio: 16 / 9;
  width: 100%;
  overflow: hidden;
  border-radius: 0.75rem;
}

.media img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar {
  width: 3rem;
  aspect-ratio: 1;
  border-radius: 50%;
  object-fit: cover;
}
```
```html
<figure class="media"><img src="photo.jpg" alt=""></figure>
<img class="avatar" src="avatar.jpg" alt="">
```

**Common mistakes:**
- Setting both width and height and expecting `aspect-ratio` to override them.
- Treating the ratio as a hard clamp; content can make an auto-height box taller unless `min-height: 0`, `overflow: hidden`, or a fixed height prevents it.
- Expecting `overflow: clip` alone to stop content-driven growth.
- Forgetting that `box-sizing` decides whether the ratio applies to the content box or border box.
- Assuming `auto 16 / 9` overrides a loaded image's natural ratio; it does not.
- Forgetting that flex/grid stretching and alignment can change one axis.
- **Fix:** set one dimension auto, use `object-fit` for replaced content, and test the final box with real content and constraints.

**Related concepts:** `CSS.03.02` width and height · `CSS.03.06` min/max sizes · `CSS.03.08` overflow · `CSS.03.10` percentages · `CSS.03.12` debugging.

**Sources:** CSS Sizing Level 4 §4.1–4.2; MDN `aspect-ratio`; live tests in Chromium 152 (Dec 2026).

---

### CSS.03.08 · Overflow [P0]

**What it is:** `overflow` controls what happens to content that extends beyond a box's padding box. It is a shorthand for `overflow-x` and `overflow-y`, with logical aliases `overflow-inline` and `overflow-block`. Values are `visible`, `hidden`, `clip`, `scroll`, and `auto`; `overflow-clip-margin` adjusts the clip edge for `overflow: clip`.

**Why it matters:** Content that escapes its box causes overlapping text, page-wide horizontal scrollbars, clipped menus, and accidental scroll containers. Knowing the difference between `hidden` and `clip` matters for focus accessibility, programmatic scrolling, and scroll chaining.

**What it does:** `visible` lets content paint outside the padding box and creates no scroll container. `hidden` clips at the padding box but still creates a scroll container without scrollbars, so script and focus navigation can scroll it. `clip` clips at the overflow clip edge and creates no scroll container. `scroll` always shows scrollbars; `auto` shows them only when needed. When axes pair `visible` with a non-visible, non-`clip` value, `visible` computes to `auto`; `clip` paired with a non-visible, non-`clip` value computes to `hidden`; `visible` plus `clip` stays `visible | clip`. The shorthand sets both axes; two values map to x and y.

**How it works:** A non-`visible` overflow value other than `clip` establishes a block formatting context and contains floats; `visible` and `clip` do not. Rounded corners clip content and hit-testing for `hidden` and `clip`. `overflow: clip` uses the overflow clip edge defined by `overflow-clip-margin` (default `0px` from the padding box; accepts lengths and `content-box`/`padding-box`/`border-box`); `overflow-clip-margin` is ignored when the axis is not `clip`. On `html`/`body`, body overflow propagates to the viewport only when the root's overflow is `visible`; a non-visible root value wins.

Live Chromium 152 checks: `hidden` accepted programmatic `scrollLeft/Top = 40` and focus-scrolled an off-screen button into view; `clip` kept scroll offsets at 0 and did not scroll on focus, though the button still received focus; `visible` and `clip` failed to contain a tall float while `hidden`/`auto` contained it; `overflow: clip; overflow-clip-margin: 20px` expanded hit-testing past the border box; `overflow: clip` did not suppress margin collapsing or zero an automatic flex/grid minimum size, while `hidden`/`auto` did; viewport `overflow: hidden` still allowed `window.scrollTo(0, 50)`; `overflow: overlay` parsed but computed to `auto/auto` and took scrollbar space. An inline non-replaced element with `overflow: hidden` computed the value but did not clip or become a scroll container; a table cell applied overflow to the cell but was not confirmed to be user-scrollable. Scroll-container padding-bottom was included in `scrollHeight` (a 200px child plus 20px padding produced `scrollHeight` 220 in a 120px client area).

**Syntax & example:**
```css
.card-media {
  overflow: clip;               /* no scroll container */
  overflow-clip-margin: 1rem;   /* clip edge extends past padding box */
  border-radius: 1rem;
}

.panel {
  max-height: 20rem;
  overflow: auto;               /* scroll only when needed */
  overscroll-behavior: contain; /* stop scroll chaining */
}
```
```html
<div class="panel">Long content…</div>
```

**Common mistakes:**
- Using `overflow: clip` expecting it to stop scroll chaining — it avoids creating a scroll container; use `overscroll-behavior: contain` for chaining.
- Thinking `overflow: hidden` is not scrollable — scripts and focus navigation can still scroll it.
- Setting only `overflow-x: hidden` while expecting `overflow-y: visible` — `visible` computes to `auto`.
- Forgetting `overflow: clip` does not establish a BFC or suppress margin collapse.
- Expecting `overflow: clip` to zero an automatic flex/grid minimum size; it does not.
- **Fix:** choose `hidden` when programmatic/focus scrolling is useful, `clip` when it is not, and `auto` for user scrolling.

**Related concepts:** `CSS.03.01` box sizing · `CSS.03.02` height and auto sizing · `CSS.03.05` margin collapsing · `CSS.03.06` automatic minimum size · `CSS.03.07` aspect-ratio content growth · `CSS.03.12` debugging.

**Sources:** CSS Overflow Level 3 §2–3; MDN `overflow`, `overflow-clip-margin`, `overscroll-behavior`; MDN BCD (Dec 2026); live tests in Chromium 152 (Dec 2026).

---

### CSS.03.09 · Logical properties [P0]

**What it is:** Logical properties describe box edges and sizes relative to the writing mode and direction: `inline-start`/`inline-end` follow the inline axis, while `block-start`/`block-end` follow the block axis. Examples include `margin-inline-start`, `padding-block`, `inset-inline`, `border-inline-end`, `min-inline-size`, and `border-start-start-radius`.

**Why it matters:** Logical properties make a component adapt to LTR, RTL, and vertical writing modes without a second stylesheet. They are the correct default for spacing, borders, insets, and sizes in internationalized interfaces.

**What it does:** The mapping is determined by the used `writing-mode` and `direction`:

| Writing mode / direction | inline-start | block-start | inline-size | block-size |
|---|---|---|---|---|
| `horizontal-tb` / LTR | left | top | width | height |
| `horizontal-tb` / RTL | right | top | width | height |
| `vertical-rl` / LTR | top | right | height | width |
| `vertical-rl` / RTL | bottom | right | height | width |
| `vertical-lr` / LTR | top | left | height | width |
| `vertical-lr` / RTL | bottom | left | height | width |

`sideways-rl` maps like `vertical-rl` and `sideways-lr` like `vertical-lr` in Chromium 152, where both are supported. The spec note that `text-orientation: upright` forces the used direction to LTR in vertical writing modes should be kept in mind when reasoning about mapping.

Logical properties cover margins, padding, borders, border radii, insets, sizes, and overflow/scroll properties. `float: inline-start` and `clear: inline-end` are logical values; `text-align: start` aligns to the inline start; `resize: block` is supported. Physical and logical declarations that set the same edge are resolved by source order, not by logical priority: `width: 100px; inline-size: 50px` produced 50px, and reversing the order produced 100px. Logical shorthands such as `margin-inline`, `padding-block`, and `inset-inline` expand to the appropriate physical longhands.

**How it works:** Live mapping checks in Chromium 152 produced the table above for margins, padding, border colors/widths, insets, min/max sizes, and border radii. In `vertical-rl` + RTL, `padding-inline-start: 1px`, `padding-inline-end: 2px`, `padding-block-start: 3px`, and `padding-block-end: 4px` mapped to physical bottom 1px, top 2px, right 3px, and left 4px. `float: inline-start` in RTL floated right; `text-align: start` right-aligned text. Logical border radii mapped correctly in LTR, RTL, and vertical-rl. Logical overflow values also map: in vertical-rl, `overflow-inline: auto` maps to `overflow-y: auto` and `overflow-block: scroll` maps to `overflow-x: scroll`.

Logical properties do not change the layout algorithm; they only rename physical sides. A logical margin still collapses, a logical percentage still resolves against the containing block's inline size, and a logical inset still uses the appropriate containing block edge. Computed styles may expose both physical longhands and logical longhands; use the physical values for box math and the logical names for authoring.

**Syntax & example:**
```css
.card {
  position: relative;
  margin-inline: auto;
  padding-block: 1rem;
  padding-inline: 1.25rem;
  border-inline-start: 4px solid;
  border-start-start-radius: 0.75rem;
  inset-inline-start: 0;
}

.badge {
  float: inline-start;
  margin-inline-end: 0.5rem;
}
```
```html
<article class="card"><span class="badge">New</span>…</article>
```

**Common mistakes:**
- Assuming logical declarations always win over physical declarations; source order and the cascade decide.
- Thinking logical properties flip the block axis when only `direction` changes. `direction` flips the inline axis; writing-mode changes the axes.
- Forgetting that vertical writing modes make the inline axis vertical.
- Mixing physical and logical declarations on the same edge without tracking source order.
- Using logical properties for layout concepts they do not cover; they rename edges, not the formatting context.
- Forgetting the `text-orientation: upright` direction rule when reading spec tables.
- **Fix:** author spacing, borders, insets, and sizes with logical properties by default, then inspect computed physical values in DevTools when debugging.

**Related concepts:** `CSS.03.03` padding · `CSS.03.04` margin · `CSS.03.06` min/max sizes · `CSS.03.10` percentages · `CSS.03.12` debugging.

**Sources:** CSS Writing Modes Level 4 §6.2; CSS Logical Properties and Values Level 1; MDN logical properties guide; live tests in Chromium 152 (Dec 2026).

---

### CSS.03.10 · Percentage resolution [P1]

**What it is:** A percentage has no meaning until a reference size is chosen. CSS chooses different reference boxes for widths, heights, padding, margins, absolute offsets, relative offsets, gaps, transforms, and font sizes.

**Why it matters:** “Percentage padding uses width even vertically” is only half the rule. The reference box changes with the property, writing mode, positioning scheme, and whether the containing block has a definite size. Knowing the base prevents unexpected scaling, collapsed heights, and overflow.

**What it does:** The main reference table:

| Percentage used for | Reference |
|---|---|
| `width`, `height`, `min/max-width`, `min/max-height` | Containing block's content box; height/block-size needs a definite block size |
| `inline-size`, `block-size` | Containing block's inline/block size |
| `padding-*`, `margin-*` (all four sides) | Containing block's **inline size** (width in horizontal writing, height in vertical writing) |
| Absolute `top`/`bottom`/`left`/`right` and width/height | Containing block's **padding box**; top/bottom use its height, left/right its width |
| Relative `top`/`bottom` | Containing block's content-box height; auto-height parents treat the offset as 0 for layout |
| Relative `left`/`right` | Containing block's content-box width |
| `column-gap` | Content-box inline size |
| `row-gap` | Content-box block size; an indefinite block size gives unreliable/quirky results |
| `translate()` | The element's own border box |
| `font-size` | The parent's font size |

**How it works:** In a content-box parent 300px wide, 200px tall, with 20px padding and 10px borders, a child's `width: 50%` and `height: 50%` resolved to 150 × 100, while `padding-top: 10%` and `margin-top: 10%` each resolved to 30px against the 300px content width, not the height. In a border-box parent 300 × 200 with 20px padding and 10px borders, the content box was 240.8 × 140.8, so 50% children were 120.4 × 70.4 and 10% padding/margin was 24.075px. An absolutely positioned child's 10% offsets and size used the padding box; in the content-box case the padding box was 340 × 240, giving 34px horizontal and 24px vertical references, while the border-box case gave a 280.8 × 180.8 padding box.

Percentage heights need a definite containing-block block size. A definite 200px parent made `height: 50%` = 100px; an auto-height parent made it 0; a parent with only `min-height: 200px` did not help; an `aspect-ratio: 2 / 1` parent 200px wide made 50% = 50px; a flex container with a definite 200px height also made it 100px. Relative `top: 10%` in an auto-height parent produced zero layout offset; Chromium serialized the computed value as a resolved pixel value, which can mislead debugging.

Gaps follow their axis: in a 300px-wide grid, `column-gap: 10%` was 30px; in a 200px-tall grid, `row-gap: 10%` was 20px. With an auto-height grid, Chromium 152 produced a 4px row gap against a final 40px height while children overflowed; an auto-height wrapped flex container produced a 0px row gap in the same test. Treat indefinite-axis percentage gaps as a test-before-ship edge case.

In vertical writing modes, physical `width`/`height` percentages still use the containing block's physical width/height, but padding and margin percentages use the inline size, which is now the containing block's height. A vertical-rl parent 200 × 400 gave a child `width: 50%` = 100px, `height: 50%` = 200px, and `padding-top: 10%` / `margin-top: 10%` = 40px. `box-sizing` changes the parent's content box and therefore a child's percentage base. Scrollbars reduce the available content width inside a scroll container; a `width: 100%` scroller with a vertical scrollbar computed to 84.8px in a 100px border-box. `translate(50%, 50%)` on a 129.6 × 69.6 border box translated by 64.8 × 34.8.

**Syntax & example:**
```css
.frame {
  position: relative;
  width: 30rem;
  height: 20rem;
  padding: 1rem;
  border: 0.5rem solid;
}

.fill {
  position: absolute;
  inset: 10%;
  /* Offsets use the padding box; 10% is not 10% of the content box. */
}

.pad {
  padding-block: 10%;   /* In horizontal writing, this uses the inline size (width). */
}
```
```html
<div class="frame"><div class="fill"></div></div>
```

**Common mistakes:**
- Assuming percentage padding-top or margin-top uses the parent's height in horizontal writing.
- Using percentage heights inside an auto-height or min-height-only parent.
- Using the content box as the reference for absolute offsets; they use the padding box.
- Expecting relative `top: 10%` to work in an auto-height parent.
- Treating percentage gaps as reliable on an indefinite block axis.
- Forgetting that vertical writing modes swap the inline/block percentage references for padding and margins.
- **Fix:** identify the property's reference box first, ensure definite sizes where required, and test with vertical writing modes and scrollbars.

**Related concepts:** `CSS.03.01` box sizing · `CSS.03.02` width and height · `CSS.03.06` min/max sizes · `CSS.03.09` logical properties · `CSS.03.12` debugging.

**Sources:** CSS Sizing Level 3 §4.1; CSS 2.1 §10; CSS Box Model; MDN percentage; live tests in Chromium 152 (Dec 2026).

---

### CSS.03.11 · Intrinsic sizing keywords [P1]

**What it is:** Intrinsic sizing keywords let a box derive size from its content instead of a magic number. `min-content` is the smallest size without overflowing unbreakable content; `max-content` is the size with no wrapping; `fit-content` is the smaller of the max-content size and the available space, floored by min-content; `stretch` fills the containing block. `fit-content()` is a separate grid-track function, not a `width` keyword.

**Why it matters:** Intrinsic sizing makes buttons fit their labels, cards size to content, and grid tracks respond without hard-coded widths. It also prevents the common bug where a button is narrower than its own text or a flex item refuses to shrink.

**What it does:** For a text run in Arial 16px, “Hello wonderful world” measured 69.38px min-content and 152.96px max-content. `width: fit-content` resolved to 152.96px in a 200px container, 100px in a 100px container, and 120px in a 120px container. `overflow-wrap: anywhere` and `word-break: break-all` lowered min-content to roughly one character (10.68px). An inline-block with `width: auto` matched the fit-content size.

**How it works:** `fit-content()` in a grid track uses the formula `min(maximum size, max(minimum size, argument))`; it never goes below min-content. In a 600px grid, `min-content max-content fit-content(100px) 1fr` produced 69.38 / 152.96 / 100 / 277.66. With `white-space: nowrap`, min-content became 152.96 and the `fit-content(100px)` track stayed 152.96 rather than shrinking below its minimum; with short content the track stayed at the content width (15.11px). `width: fit-content(100px)` is invalid and was ignored in Chromium 152; `CSS.supports('width', 'fit-content(100px)')` returned false.

Replaced elements resolve intrinsic keywords to their natural size. A 200 × 100 image with `width: min-content`, `max-content`, or `fit-content` rendered 200 × 100 even inside a 150px container; use `max-width: 100%` to shrink it. `width: stretch` is supported and makes an inline-block fill its containing block. Chromium also supports the legacy `-webkit-fill-available`; unprefixed `fill-available` is not supported. `height: min-content` and `height: stretch` are supported, as are `flex-basis: min-content`/`max-content`/`fit-content`.

`field-sizing: content` makes text-like form controls shrink-wrap their value. Live Chromium 152: an empty input was about 8px wide (cursor width), “Hello” was 43.66px, a long value was 160.16px, and a long placeholder was 226.89px when no value was present. `size="40"` was ignored (`"Hi"` was 22.31px, while the same fixed-size input was 361.6px). `max-width` capped the content width plus padding/border. A number input grew to fit `12345` (66.7px); a textarea ignored `rows` and grew from 24px for one line to 116px for six lines; `max-height: 60px` clamped it to a 65.6px border box with `scrollHeight` 151. Checkbox and range were unaffected. MDN's affected-element list omits `<select>`, but Chromium 152 shrank a select from 211.2px default to 59.85px (the selected option) with `field-sizing: content`; treat that as a browser-specific edge to verify.

**Syntax & example:**
```css
.tag {
  width: fit-content;      /* keyword, not fit-content() */
  max-width: 100%;
}

.grid {
  display: grid;
  grid-template-columns: fit-content(12rem) 1fr;
}

.grow {
  width: stretch;          /* fill the containing block */
}

.autosize {
  field-sizing: content;
  min-width: 8rem;
  max-width: 100%;
}
```
```html
<span class="tag">Label</span>
<input class="autosize" value="Shrink-wrapped">
```

**Common mistakes:**
- Writing `width: fit-content(100px)`; only the grid-track function accepts an argument.
- Confusing `fit-content` (keyword) with `fit-content()` (grid track function).
- Expecting intrinsic keywords to shrink a replaced element below its natural size; use `max-width`.
- Forgetting that `white-space: nowrap` raises min-content to the full text width, so `fit-content(100px)` cannot shrink below it.
- Assuming `box-sizing: border-box` changes an intrinsic keyword's outer size; it changes the computed width, not the content-driven outer size.
- Relying on `field-sizing: content` without testing placeholder, max-width, and `<select>` behavior.
- **Fix:** use `min-content`/`max-content` for content-driven sizing, `fit-content()` only in grid tracks, and `max-width`/`overflow-wrap` when content must shrink.

**Related concepts:** `CSS.03.01` box sizing · `CSS.03.02` width and height · `CSS.03.06` min/max sizes · `CSS.03.10` percentages · `CSS.03.12` debugging.

**Sources:** CSS Sizing Level 3 §3.2, §5; CSS Sizing Level 4 §3.2, §7; MDN `fit-content()`, `min-content`, `max-content`, `field-sizing`; MDN BCD (Dec 2026); live tests in Chromium 152 (Dec 2026).

---

### CSS.03.12 · Box model debugging [P1]

**What it is:** The browser exposes several different measurements for one box: computed style, content size, padding box, border box, scrollable overflow, and viewport-relative geometry. Choosing the wrong one makes a correct layout look broken.

**Why it matters:** Most “misalignment” is box math: a scrollbar, border, margin, transform, or percentage resolving against a different base. Measuring the right box before editing CSS avoids negative-margin and fixed-height patches.

**What it does:** The core metrics:

| API | What it measures |
|---|---|
| `getComputedStyle(el).width` | Content-box width in content-box mode, border-box width in border-box mode; may be a percentage string for `display: none` |
| `clientWidth` / `clientHeight` | Padding box minus scrollbars, rounded |
| `offsetWidth` / `offsetHeight` | Border box, rounded, unscaled by transforms (and unscaled by `zoom` in Chromium 152) |
| `getBoundingClientRect()` | Border box, fractional, includes transforms/zoom, relative to the viewport |
| `offsetLeft` / `offsetTop` | From the offsetParent's **padding edge** to the element's border edge, including the element's margin, unscaled |
| `scrollWidth` / `scrollHeight` | Scrollable overflow including padding, not ink overflow such as outlines/shadows |
| `window.innerWidth` / `innerHeight` | Viewport including scrollbars |
| `document.documentElement.clientWidth` / `clientHeight` | Viewport excluding scrollbars |

**How it works:** A content-box element with `width: 100px; padding: 10px; border: 5px` reported computed width 100px, `clientWidth` 120, `offsetWidth` 130, and a 129.6px rect at DPR 1.25. The same declaration with border-box reported computed width 100px, `clientWidth` 90, `offsetWidth` 100. `offsetWidth` rounds: a 33.333% width in a 300px parent had a 99.99px rect but a 100px offsetWidth; a 101.333px rect produced offsetWidth 101.

For a scroll container with `width: 100px; padding: 5px; border: 1px; overflow: auto`, the rect was 111.6px, `clientWidth` 95px, `offsetWidth` 112px, computed width 84.8px, and `scrollWidth` 210px for a 200px child plus 10px padding. The vertical scrollbar consumed 15px in Chromium 152 on Windows. `offsetLeft`/`offsetTop` are relative to the offsetParent's padding edge: with a 10px border and 20px padding on the offsetParent, an absolutely positioned child with `left: 0; top: 0; margin: 5px` reported `offsetLeft`/`offsetTop` 5, while its border edge sat 15px inside the parent's border edge.

An inline span with three line fragments produced three `getClientRects()` entries and a bounding rect of 191.19 × 54.4; `offsetWidth`/`offsetHeight` reflected the bounding box. `transform: scale(2)` on a 130 × 50 box produced a 259.2 × 99.2 rect but left the parent height and following sibling layout unchanged; CSS `zoom: 2` produced the same visual rect but reflowed the parent to 40px high and moved the following sibling to 60px. Both left computed width at 100px and `offsetWidth`/`offsetHeight` at 100 × 20 in Chromium 152, so do not use offset metrics to measure zoomed or transformed visual size.

`getComputedStyle` on a `display: none` element returned the specified/computed values (`width: 50%`, `height: 50%`, padding 10px), not used pixel values. A displayed `height: 50%` child in an auto-height parent returned computed height `0px`. A detached element returned an empty CSSStyleDeclaration (`width`, `height`, `display`, and `box-sizing` all empty; `length` 0) until it was connected to the document. `window.innerWidth` was 400 while `documentElement.clientWidth` was 385 with a 15px scrollbar. Outlines and box-shadows did not enlarge `scrollWidth` or `scrollHeight`; they are ink overflow. `getMatchedCSSRules` is not available; `computedStyleMap()` is.

**Syntax & example:**
```js
const el = document.querySelector('.card');
const cs = getComputedStyle(el);
const rect = el.getBoundingClientRect();

console.table({
  computedWidth: cs.width,
  contentBox: `${el.clientWidth} × ${el.clientHeight}`,
  borderBox: `${el.offsetWidth} × ${el.offsetHeight}`,
  rect: `${rect.width.toFixed(2)} × ${rect.height.toFixed(2)}`,
  scroll: `${el.scrollWidth} × ${el.scrollHeight}`,
  offsetParent: el.offsetParent?.tagName,
});
```
```css
.card {
  box-sizing: border-box;
  width: 20rem;
  padding: 1rem;
  border: 1px solid;
  overflow: auto;
}
```

**Common mistakes:**
- Treating `offsetWidth` as the content width; it is the border box, rounded and unscaled by transforms.
- Forgetting that `clientWidth` excludes scrollbars and borders but includes padding.
- Using `getBoundingClientRect()` values as layout dimensions without accounting for transforms.
- Measuring a `display: none` or detached element and expecting used values.
- Forgetting that `offsetLeft` is relative to the offsetParent's padding edge, not its border edge.
- Blaming margins when the extra space is a scrollbar, outline, or box-shadow; outlines and shadows do not affect layout.
- **Fix:** log computed width, client size, offset size, rect, and scroll size together; inspect the box-model diagram in DevTools before changing the CSS.

**Related concepts:** `CSS.03.01` box sizing · `CSS.03.02` width and height · `CSS.03.04` margin · `CSS.03.08` overflow · `CSS.03.10` percentages.

**Sources:** CSSOM View §4, §5, §7; MDN `getBoundingClientRect`, `clientWidth`, `offsetWidth`, `offsetLeft`; Chrome DevTools box-model documentation; live tests in Chromium 152 (Dec 2026).

---

## Deep-research verification notes (December 2026)

> Browser-observed evidence and spec cross-checks behind the 12 entries above.
> Live results are from Chromium 152 tests in December 2026; compatibility claims are date-stamped and can change.

- **CSS.03.01 · content-box vs border-box.** Live: content-box 100px + 20px horizontal padding + 10px borders → 129.6px rect; border-box → 100px. `min-width: 100px` and `flex: 0 0 100px` followed the same mode. Border-box clamped a 20px width with 15px padding and 5px borders to 39.6px outer with zero content. Intrinsic max-content outer size stayed 202.56px in both modes; computed width differed (152.96 vs 202.56). Replaced image with width 100 + padding 10 + border 5: content-box 129.6 × 79.6 with 100 × 50 content; border-box 100 × 64.8 with 70 × 35 content. UA defaults were mixed as listed above.
- **CSS.03.02 · Width and height.** Live: absolute auto size with `left: 10; right: 20; top: 10; bottom: 30` in a 320 × 220 padding box → 290 × 180; explicit 100 × 50 with `inset: 0; margin: auto` centered. Height 100% worked through `html`/`body` and definite flex/aspect-ratio parents but not through `min-height` alone. Image 2:1 stayed 200 × 100 with one auto dimension; both explicit → 200 × 200; `max-width: 100%` shrank to 200 × 100 in a 200px container but did not upscale in 600px. Visible overflow reported `scrollHeight` 38 for a 32px box with a translated child but was not programmatically scrollable; hidden/auto could set `scrollTop` 6.4.
- **CSS.03.03 · Padding.** Live: inline span with 20px vertical padding measured 57.6px high while the paragraph stayed 40px; inline replaced image 40 × 40 + 10px padding + 5px border grew the line box to 69.6px and the paragraph to 89.6px. Inline-block vertical margins also affected line height. Table-cell padding worked; `display: contents` computed padding but had a 0 × 0 box. Percentage padding resolved against the containing block inline size. WCAG 2.5.8 AA is 24 × 24 CSS px; 2.5.5 AAA is 44 × 44.
- **CSS.03.04 · Margin.** Live: flex `margin-inline-start: auto` pushed an item to the right; grid `margin: auto` centered; absolute `inset: 0; width: 80; height: 40; margin: auto` centered in 300 × 200. Flex/grid margin 20 + gap 20 produced 40. Percentage margins used the CB inline size (10% → 30px in 300px). Negative margins overlapped or expanded auto width (500 → 520). Inline non-replaced vertical margins did not change the 40px line height; inline-block/replaced 20px margins produced 80px. `<td>` margin computed 40px but had no layout effect. `margin-trim` was unsupported in Chromium 152.
- **CSS.03.05 · Margin collapsing.** Live: sibling 20 + 30 → 30; parent–first-child 40px collapsed through an auto-height parent; border/padding/overflow hidden/flow-root/contain/inline-block/flex/grid stopped it; inline content before the child also stopped it; `overflow: clip` did not. Negative merges 40 + −10 → 30; triple 20/30/40 → 40; with −60 → −20. Empty-block self-collapse required the zero-min-height/auto-height conditions; flow-root stopped self-collapse-through but sibling margins still collapsed; `overflow: clip` did not stop self-collapse. Bottom collapse with `min-height` equal to content height still occurred (10px parent, 40px gap); `min-height: 11px+` stopped it. Clearance and vertical-rl block-axis collapse behaved as expected; table margins collapsed with siblings.
- **CSS.03.06 · min/max-width and height.** Live: 50/100/200 → 200; 50/100/150 height → 150. Nowrap flex long word default 215.05 in 120px; hidden/auto → 120; `clip` stayed 215.05; `min-width: 0` → 120. Grid 1fr long word visible/clip expanded to 215.05/8; hidden/auto → 100/100; `min-width: 0` kept 100/100 but content overflowed; `minmax(0,1fr)` matched. Column flex 200px child in 100px height stayed 200 unless `min-height: 0` or `overflow: hidden`; image 400 × 200 in 100px flex stayed 400, with `min-width: 0` → 100 × 50. `min-height: 50%` in auto parent behaved 0; definite 200px → 100; `max-height: 50%` ignored in auto parent, capped at 100 in definite 200. `max-width: 50%` in 300 → 150. `min-width: 100%` + 20px padding in content-box → 340; border-box → 300. Table wrapper with `max-width: 100%; overflow-x: auto` contained a 521px table in 300px.
- **CSS.03.07 · aspect-ratio.** Live: 160 + 16/9 → 160 × 90; height 90 + auto width → 160 × 90; both explicit → 160 × 50. Max-height 60 → 160 × 60; min-width 200 → 200 × 112.5; max-width 100 with height 90 → 100 × 90. Auto-height box with 300px child grew to 160 × 300; `min-height: 0` and `overflow: hidden` kept 160 × 90; `overflow: clip` alone grew to 160 × 300; fixed height kept 160 × 90. Content-box width 160 + padding 10 → 180 × 110; border-box → 160 × 90. Loaded 2:1 image with `auto 16/9` stayed 160 × 80; explicit 16/9 → 160 × 90; broken image with width/height attrs reserved 160 × 80. Flex stretch → 100 × 200, `align-self: start` → 100 × 100; fixed-row grid stayed 100 × 100. 0.5 → 160 × 320; 16/0 → height 0; 0/0 → 160 × 0; −1/2 invalid.
- **CSS.03.08 · Overflow.** Live computed pairs: visible + non-visible/clip → auto; clip + non-visible/clip → hidden; visible + clip stayed visible/clip. Hidden accepted programmatic scroll 40 and focus scrolling; clip stayed at 0 and did not focus-scroll; visible/clip did not contain floats, hidden/auto did; border-radius clipped hit testing for hidden/clip. `overflow-clip-margin: 20px` expanded hit testing past the border box; box keywords and negative lengths parsed; hidden/auto ignored it. `overflow: overlay` computed auto/auto and took scrollbar space. Inline non-replaced overflow hidden computed but did not clip; table-cell overflow applied to the cell. Root/body propagation followed the root-visible rule; viewport hidden/clip removed the scrollbar but `window.scrollTo(0, 50)` still worked. Padding-bottom was included in `scrollHeight`.
- **CSS.03.09 · Logical properties.** Live: mapping table above verified for margins, padding, borders, insets, min/max, sizes, and radii. Source order decided physical/logical conflicts (`width: 100px; inline-size: 50px` → 50; reverse → 100). `float: inline-start` floated right in RTL; `text-align: start` right-aligned; logical overflow mapped to physical axes; `sideways-rl`/`sideways-lr` supported. `text-orientation: upright` forces LTR used direction per spec.
- **CSS.03.10 · Percentage resolution.** Live: content-box 300 × 200 parent + 20px padding + 10px borders → child 50% = 150 × 100; 10% padding/margin = 30px. Border-box parent content 240.8 × 140.8 → child 120.4 × 70.4; 10% = 24.075. Absolute offsets/sizes used the padding box (content-box 340 × 240 → 34 × 24; border-box 280.8 × 180.8 → 28.08 × 18.08). Relative offsets used the content box; auto-height top % produced zero layout offset. Definite 200px parent → 50% height 100; auto/min-height parent → 0; aspect-ratio/flex definite → 50/100. Column-gap 10% of 300 → 30; definite-height row-gap 10% of 200 → 20; auto-height grid gave 4px and auto-height flex gave 0. Vertical-rl physical width/height 50% → 100/200; padding/margin top 10% → 40. Translate 50% of 129.6 × 69.6 → 64.8 × 34.8. Scrollbar reduced a 100% scroller to 84.8px.
- **CSS.03.11 · Intrinsic sizing keywords.** Live: Arial 16 “Hello wonderful world” min-content 69.38, max-content 152.96; fit-content 152.96 in 200, 100 in 100, 120 in 120; overflow-wrap/word-break lowered min-content to ~10.68. Inline-block auto matched fit-content. Grid min/max/fit-content(100)/1fr in 600 → 69.38/152.96/100/277.66; nowrap min-content 152.96 prevented fit-content(100) shrinking; short content track 15.11. `width: fit-content(100px)` invalid; `width: fit-content`, `width: stretch`, `height: stretch`, `height: min-content`, flex-basis intrinsic values supported; `-webkit-fill-available` supported, unprefixed `fill-available` not. Replaced 200 × 100 stayed 200 × 100 for all three intrinsic keywords in 150px and 500px containers. `field-sizing: content` live details as above; select shrank 211.2 → 59.85 despite MDN's list omitting it. `calc-size()` worked (56.46px) and `interpolate-size` was supported in Chromium 152.
- **CSS.03.12 · Box model debugging.** Live: content-box 100 + padding 10 + border 5 → computed 100, client 120, offset 130, rect 129.6; border-box → computed 100, client 90, offset 100. Scroll container rect 111.6, client 95, offset 112, computed 84.8, scroll 210. offsetLeft/Top measured from offsetParent padding edge (child margin 5 → 5; left 10 → 10). offsetWidth rounded 99.99 → 100 and 101.325 → 101. Inline span had 3 client rects and a 191.19 × 54.4 bounding rect. Transform scale 2 and zoom 2 both produced 259.2 × 99.2 rects; transform left parent 20px and sibling at 100, zoom made parent 40px and sibling at 60; both left offset 100 × 20 and computed width 100px. Display:none kept percentage computed values; detached style was empty until connected. innerWidth 400 vs documentElement.clientWidth 385 with a 15px scrollbar. Outline/shadow did not increase scroll size.
- **Compatibility snapshot (Dec 2026).** `field-sizing` Chrome 123 / Firefox 152 / Safari 26.2 (Baseline newly); `margin-trim` Chrome 155 / Firefox preview / Safari 16.4; `overflow-clip-margin` Chrome 90 / Firefox 102 / Safari false; `interpolate-size` Chrome 129 only; `calc-size()` Chromium-only; `sideways-rl`/`sideways-lr` supported in Chromium 152; `overflow: clip` Chrome 90 / Safari 16; `aspect-ratio` Chrome 88 / Firefox 89 / Safari 15.

### Refresh checklist for 2027+

Before reusing or republishing these notes:

- **Recheck compatibility:** MDN BCD and webstatus.dev for `field-sizing`, `margin-trim`, `overflow-clip-margin`, `calc-size()`, `interpolate-size`, `sideways-*`, logical properties, `aspect-ratio`, and `stretch` — Baseline statuses will move.
- **Re-run live tests in current Chromium, Firefox, and Safari:** this pass was Chromium-only for most edge cases.
- **Re-test the dated Chromium 152 quirks:** `overflow: clip` vs margin collapse and aspect-ratio content growth; automatic minimum size with `clip`; flex vs grid ratio stretching; auto-height percentage row gaps; `<select>` with `field-sizing: content`; `zoom` CSSOM metrics; RTL `scrollLeft`; viewport `overflow: hidden/clip` programmatic scrolling; and `overflow: overlay`.
- **Re-test form-control behavior:** UA box-sizing defaults, button metrics, and touch-target sizing with current browser styles.
- **Re-test percentage reference boxes:** especially percentage gaps on indefinite block axes, absolute positioning padding boxes, and vertical writing modes.
- **Re-test CSSOM measurements:** `offsetWidth`/`clientWidth` rounding, scrollbar width, `offsetLeft` relative to padding edges, and display:none/detached computed styles.
- **Recheck DevTools:** the box-model diagram and computed-value UI change more often than CSS specs do.
- **Update only dated claims:** keep the conceptual explanations unless a spec change or browser behavior contradicts them.
