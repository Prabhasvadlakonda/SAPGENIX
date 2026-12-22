# D04 · CSS core — §4 expanded explanations

> Companion to `03-css-core.md` §4 (Units, values, functions — 12 concepts).
> IDs and priorities match the compact ledger; IDs are stable.
> Research verified December 2026 (Chromium 152, MDN BCD/webstatus, W3C drafts) — re-verify time-sensitive claims before reusing in 2027+.
> Scope: §4 only.

## Contents

- `CSS.04.01` · px [P1]
- `CSS.04.02` · rem [P0]
- `CSS.04.03` · em [P1]
- `CSS.04.04` · `%` [P1]
- `CSS.04.05` · vw/vh and dynamic viewport [P0]
- `CSS.04.06` · ch and ex [P2]
- `CSS.04.07` · Container units [P2]
- `CSS.04.08` · calc() [P1]
- `CSS.04.09` · clamp() [P0]
- `CSS.04.10` · min()/max() [P1]
- `CSS.04.11` · Color functions [P0]
- `CSS.04.12` · Custom functions and math [P2]

---

### CSS.04.01 · px [P1]

**What it is:** `px` is the CSS reference pixel, a fixed length unit. It is defined as `1/96in` in CSS, but the browser maps it to device pixels using the display density and zoom rather than to a physical pixel on the screen. `10px` is always the same CSS length regardless of the element's font family, font size, or parent size.

**Why it matters:** `px` gives predictable borders, icon boxes, shadows, and small radii that should not change when local typography changes. That same independence makes it unsuitable for body text and spacing that should follow the user's default font-size preference. A page built entirely from `px` can look nearly identical when a user raises their browser's default text size, which can defeat an accessibility setting. Page zoom still helps, so the accurate rule is “ignores the default font-size preference,” not “ignores all user scaling.”

**What it does:** Any property that accepts a `<length>` can use `px`: `width`, `padding`, `border-width`, `border-radius`, `font-size`, `box-shadow`, `transform: translate()`, and so on. The value is resolved without consulting fonts or the containing block. `font-size: 16px` remains 16 CSS px when the root or parent font size changes. Page zoom enlarges CSS px on screen, and browser text settings such as a minimum font size can still alter how small text is rendered. At fractional device-pixel ratios, subpixel lengths may be snapped when painted.

**How it works:** The browser multiplies CSS px by the effective device-pixel ratio to obtain device pixels. At a 1.25 device-pixel ratio in Chromium 152, borders specified as `0.2px`, `0.5px`, `1px`, and `1.5px` all computed and rendered as `0.8px` CSS (one device pixel). Borders of `1.7px` and `2px` rendered as `1.6px` CSS (two device pixels), and a `5px` border computed as `4.8px`. Fractional `px` values therefore do not survive as exact subpixel thicknesses. In a separate test, changing the root from the 16px default to `200%` left text declared in `16px` at 16px while `1rem` text grew to 32px.

**Syntax & example:**
```css
/* Styling that should stay stable across type changes */
.icon {
  inline-size: 24px;
  block-size: 24px;
}

.card {
  border: 1px solid rgb(15 23 42 / 0.15);
  border-radius: 8px;
  box-shadow: 0 2px 8px rgb(15 23 42 / 0.08);
}

/* Body copy should follow user font settings */
body {
  font-size: 1rem;          /* not 16px */
  line-height: 1.5;
}
```

```html
<svg class="icon" aria-hidden="true">…</svg>
<article class="card">…</article>
```

**Common mistakes:**
- Saying “`px` ignores user zoom.” It ignores the default font-size preference; page zoom still scales it.
- Setting all typography and spacing in `px`, so a user's larger browser default font does nothing.
- Expecting `0.5px` borders to be consistently half a CSS pixel across displays; they may snap to one device pixel or disappear at some densities.
- Assuming `1px` is always exactly one device pixel. It is one CSS px mapped to the display density.
- Mixing `px` and `rem` without a deliberate rule, producing spacing that scales in some places and not others.
- **Fix:** use `px` for hairlines, fixed icon sizes, and small effects; use `rem` for text and scalable spacing; test at 200% zoom and with a larger default font size.

**Related concepts:** `CSS.04.02` rem · `CSS.04.06` ch and ex · `CSS.04.08` calc() · `CSS.04.09` clamp().

**Sources:** CSS Values and Units Level 4 — absolute lengths; MDN `<length>` and `px`; live tests in Chromium 152 (Dec 2026).

---

### CSS.04.02 · rem [P0]

**What it is:** `rem` means “root em.” It resolves against the computed `font-size` of the root element (`<html>`), not the current element or its parent. When `rem` is used in the root element's own `font-size` declaration, it resolves against the initial font size instead of recursively multiplying the value being defined.

**Why it matters:** `rem` gives one consistent scale across the page and normally follows the user's browser default font size. That makes it the default choice for body text, headings, and spacing that should grow with the user's preference. The benefit is conditional: if an author sets the root to a fixed pixel size, `rem` simply scales from that locked value. The common `html { font-size: 62.5%; }` trick still scales proportionally from the user's default, but turns `1rem` into 10px and can collide with minimum-font-size settings or make decimal rem values easy to misread.

**What it does:** `1rem` equals the computed root font size everywhere in the document. A parent's `font-size: 40px` does not change a child's `1rem`; only the root does. `rem` works in any length property, including media-query length features and container-query conditions, though those contexts resolve the root differently. Setting `html { font-size: 20px }` makes `1rem = 20px`; setting it to `62.5%` makes `1rem = 10px` when the initial size is 16px.

**How it works:** With the default 16px initial size, `html { font-size: 2rem }` computed to **32px**, not 64px: the root's own `rem` used the initial 16px. `html { font-size: 62.5% }` produced a 10px root and 10px `rem`. A parent at `2em` became 40px while its child's `1rem` stayed the root's 20px, and `padding-left: 2rem` became 40px regardless of local font size. Query contexts differ: `rem` in a `@media` condition uses the **initial** font size (16px), so `(min-width: 40rem)` matched at a 1000px viewport even when the author had set the root to 32px, while `width: 40rem` computed to 1280px. In `@container` conditions, `rem` used the **computed root** size: at root 32px, `(min-width: 30rem)` no longer matched a 600px container.

**Syntax & example:**
```css
:root {
  /* No fixed root size: the browser's default remains the rem base */
  color-scheme: light dark;
}

body {
  font-size: 1rem;
  line-height: 1.6;
}

h1 {
  font-size: 2rem;
}

.page-section {
  max-inline-size: 72rem;
  padding: 2rem 1.5rem;
  margin-inline: auto;
}
```

```html
<main class="page-section">
  <h1>Page title</h1>
  <p>Body copy scales with the user's default font size.</p>
</main>
```

**Common mistakes:**
- Locking the root with `html { font-size: 16px }` and still claiming `rem` honors the user's default font size. It honors the root, which is now fixed.
- Assuming `rem` always means 16px. That is only the common default and changes with user settings or an author root declaration.
- Expecting `html { font-size: 2rem }` to double twice. The root resolves its own `rem` against the initial size.
- Believing `rem` in media queries follows the author's root override. In Chromium 152 it follows the initial size; `@container` is different.
- Using `em` for all spacing and then switching to `rem`, or vice versa, without deciding whether spacing should follow the component's type or the document root.
- **Fix:** leave the root font size alone unless there is a strong reason to change it; use explicit `rem` values; if changing root size, test user font settings and query behavior.

**Related concepts:** `CSS.04.03` em · `CSS.04.01` px · `CSS.04.08` calc() · `CSS.04.09` clamp().

**Sources:** CSS Values and Units Level 4 — `rem`; Media Queries Level 4; CSS Containment/Container Queries; MDN `rem`; live tests in Chromium 152 (Dec 2026).

---

### CSS.04.03 · em [P1]

**What it is:** `em` is relative to the element's own computed `font-size`. There is one critical exception: when `em` is used in the `font-size` property itself, it resolves against the **parent's** computed `font-size`. Every other property — padding, margin, width, border-radius, `text-indent`, and so on — uses the element's own computed font size.

**Why it matters:** `em` ties a component's internal proportions to its type. A button whose padding is `0.75em 1.25em` gets roomier automatically when its font size increases. That is useful when the scale should move together. It becomes a trap for nested `font-size` declarations, where repeated `em` values compound, and for anyone who wrongly expects padding to double inside a smaller nested element.

**What it does:** `font-size: 1.2em` multiplies the parent's computed size. Once the element has a computed font size, `1em` for its padding and margins equals that local computed size. On the root, `em` for `font-size` also resolves against the initial font size. `em` in media queries uses the initial font size; `em` in container queries uses the query container's font size rather than the styled child's.

**How it works:** At a 16px base, an outer box with `font-size: 1.25em` became **20px**; its `padding: 1em` and `margin: 1em` both became **20px**. A nested `font-size: 1.2em` inside that 20px parent became **24px**, and its own `1em` padding became **24px**. A smaller nested child with `font-size: 0.5em` became **10px**, and its `1em` padding became **10px** — smaller, not doubled. Nested `font-size: 1.2em` twice produced **19.2px**, then **23.04px**. Root `font-size: 2em` became **32px**. In a container query with a 16px query container, `(min-width: 30em)` matched at 600px (30 × 16 = 480); when the 600px container's font size was 32px, 30em became 960px and the query no longer matched, regardless of the styled child's 32px or 8px font.

**Syntax & example:**
```css
.button {
  font-size: 1rem;
  padding: 0.75em 1.25em;   /* scales with the button's own font size */
  border-radius: 0.5em;
  border: 1px solid currentColor;
}

.button--large {
  font-size: 1.25rem;        /* padding becomes 0.9375rem × 1.5625rem */
}

.card {
  font-size: 1rem;
  padding: 1.5rem;           /* document spacing: rem is usually clearer */
}

.card__title {
  font-size: 1.25em;         /* 1.25 × the card's font size */
  margin-block-end: 0.5em;   /* 0.5 × the title's new size */
}
```

```html
<button class="button">Save</button>
<button class="button button--large">Save changes</button>
```

**Common mistakes:**
- Claiming padding or margin “doubles” inside a nested smaller element. Only `font-size: em` compounds; padding uses the element's own font size, which is smaller there.
- Nesting `font-size: em` several levels deep and losing track of the computed size. Use `rem` or a custom property when nesting is unavoidable.
- Using `em` for page-level spacing when local font size varies; spacing silently changes with typography.
- Forgetting that `border-width` and `box-shadow` lengths in `em` also follow the element's font size.
- Expecting `em` inside a container query to match the styled element's font size; measured behavior followed the query container.
- **Fix:** use `em` deliberately for component-internal proportions or one-level type scaling; use `rem` for document rhythm; inspect computed font sizes at each nesting level.

**Related concepts:** `CSS.04.02` rem · `CSS.04.01` px · `CSS.04.08` calc() · `CSS.04.09` clamp().

**Sources:** CSS Values and Units Level 4 — `em`; CSS Fonts; CSS Containment/Container Queries; MDN `em`; live tests in Chromium 152 (Dec 2026).

---

### CSS.04.04 · `%` [P1]

**What it is:** A percentage is not a fixed unit. It always resolves against a reference value supplied by the property and the layout context. Widths, heights, padding, margins, font sizes, line heights, transforms, and gaps can all use `%` while measuring against different bases.

**Why it matters:** Percentages make layouts fluid and components reusable, but they are the source of many “why is this zero?” and “why is this 30px?” surprises. A `height: 50%` can collapse because the parent has an auto height; `padding-top: 10%` can unexpectedly resolve from the parent's width; `translate(50%, 50%)` uses the element's own box, not the parent. Knowing the correct basis is the difference between intentional fluid sizing and accidental layout bugs.

**What it does:** The common bases are:

- **Width, inline-size, min/max widths, and grid/flex percentages:** the containing block's inline size (normally its content box).
- **Height and block-size:** the containing block's block size, but only when that size is definite. If it is not, the percentage behaves as `auto` (often collapsing to content height, or zero for an empty element).
- **Margin and padding, including top and bottom:** the containing block's inline size. Vertical padding and margins are not percentages of height in normal flow.
- **`font-size`:** the parent's computed font size; percentage font sizes compound through nesting.
- **`line-height`:** the element's own computed font size. A percentage `line-height` computes to a fixed length and inherits that computed length.
- **`transform: translate()` / `translate`:** the element's own reference box.
- **`top`/`left`/offsets, border-radius, background-position, gaps:** each has its own containing-block or own-box rule; check the property rather than assuming.

**How it works:** In a 300px content-box parent, a child's `width: 50%` became **150px**. A child with its own width 100px still had `padding-top: 10%` and `margin-top: 10%` equal to **30px**, because both resolved from the containing block's 300px inline size. A 300px-wide, zero-height box with `padding: 10% 0` produced **30px** top and bottom padding and a **60px** tall box. Percentage `font-size: 50%` produced 20px → 10px → 5px through two generations. `line-height: 150%` at 20px computed to **30px**, and a 40px child inherited 30px; unitless `line-height: 1.5` gave that child 60px. `height: 50%` was **0px** in auto-height and `min-height`-only parents, and **100px** in a definite 200px parent.

A single live example shows the property-specific bases together: a `200 × 100` child with 10% vertical padding inside a `300 × 200` parent. `left: 10%` and `top: 10%` became **30px** and **20px** from the parent; `font-size: 150%` became **30px** and `line-height: 150%` became **45px** from its own font; `padding: 10% 0` added **30px** top and bottom from the parent's width, making the border box `200 × 160`; and `transform: translate(50%, 50%)` translated **100px, 80px** from that own `200 × 160` border box.

**Syntax & example:**
```css
.media {
  inline-size: 100%;          /* containing block width */
  aspect-ratio: 16 / 9;
}

.media__caption {
  padding: 4%;                /* all four sides use containing block width */
}

.sidebar {
  inline-size: min(100%, 20rem);
}

.fixed-ratio-box {
  block-size: 50%;            /* works only when the parent has definite height */
}

.tooltip {
  position: absolute;
  inset-inline-start: 50%;
  transform: translateX(-50%); /* -50% of the tooltip's own width */
}

.prose {
  font-size: 1rem;
  line-height: 1.5;           /* unitless: children recompute from their size */
}
```

```html
<figure class="media">
  <img src="photo.jpg" alt="">
  <figcaption class="media__caption">Caption</figcaption>
</figure>
```

**Common mistakes:**
- Expecting percentage top/bottom padding or margin to resolve from the parent's height; in normal flow they use its inline size.
- Setting `height: 50%` inside an auto-height parent or a parent constrained only by `min-height`, then wondering why it is zero or content-sized.
- Using `line-height: 150%` and expecting nested larger text to recompute its line height. Use unitless `1.5`.
- Assuming `font-size: 50%` is relative to the root rather than the parent; nested percentages compound.
- Forgetting that `translate(50%, 50%)` is relative to the element's own border box, not its parent.
- Treating all percentages as relying on the same containing block. Absolute positioning, transforms, padding, and fonts all differ.
- **Fix:** identify the property's percentage basis; give parents definite block sizes when percentage heights are required; prefer unitless line-height; test with empty and long content.

**Related concepts:** `CSS.04.03` em · `CSS.04.05` viewport units · `CSS.04.07` container units · `CSS.04.08` calc() · `CSS.04.10` min()/max().

**Sources:** CSS Values and Units Level 4 — percentages; CSS Box Model; CSS Transforms Level 1/2; MDN percentage guides; live tests in Chromium 152 (Dec 2026).

---

### CSS.04.05 · vw/vh and dynamic viewport [P0]

**What it is:** Viewport-percentage lengths size elements against the browser viewport. The original set is `vw`, `vh`, `vmin`, and `vmax`, with logical `vi` and `vb`. Modern CSS adds three viewport-size families: **small** (`svw`, `svh`, `svi`, `svb`, `svmin`, `svmax`), **large** (`lvw`, `lvh`, `lvi`, `lvb`, `lvmin`, `lvmax`), and **dynamic** (`dvw`, `dvh`, `dvi`, `dvb`, `dvmin`, `dvmax`).

**Why it matters:** On mobile, browser controls retract and expand as the user scrolls, so the visible viewport is not one fixed size. Legacy `vh` corresponds to the **large viewport** — the area available when browser UI is retracted — so a `100vh` hero or bottom bar can sit partly behind the address bar when it is visible. `dvh` tracks the current visible viewport but changes as browser UI animates, which can resize or reflow content mid-scroll. `svh` gives the smallest stable viewport; `lvh` gives the largest stable one.

**What it does:** `vw`/`vh` measure the viewport's width/height; `vmin`/`vmax` choose the smaller or larger of those two; `vi`/`vb` follow the inline and block axes of the writing mode. Each family applies the same physical/logical mapping. Legacy `vh`/`vw` behave like the large-viewport family; `sv*` uses the smallest possible viewport; `lv*` uses the largest; `dv*` uses the current dynamic viewport. All are lengths and can be used directly or inside `calc()`, `clamp()`, and `min()/max()`.

**How it works:** Live iframe tests at `400 × 300` confirmed `vw/svw/lvw/dvw/vi/svi/dvi` = 400px, `vh/svh/lvh/dvh/vb/svb/dvb` = 300px, `vmin` = 300px, and `vmax` = 400px; resizing to `260 × 180` updated every family. Desktop iframes cannot simulate mobile browser-chrome animation, so the `sv/lv/dv` distinction itself is spec/mobile behavior, not reproduced by that test. Scrollbar behavior is conditional: at a 400px iframe, short content or `overflow-y: auto` with no scrollbar had `clientWidth = 400` and `100vw = 400px`. With `overflow-y: auto` and tall content, a scrollbar reduced `clientWidth` to 385 while `100vw` stayed **400px**, so a `100vw` element can overflow beside an auto scrollbar. With `overflow-y: scroll` (scrollbar always present), `clientWidth = 385` and `100vw = 385px`; `scrollbar-gutter: stable` with short content also gave `clientWidth = 385` and `100vw = 385px`. Overlay scrollbars on other platforms may differ.

**Syntax & example:**
```css
/* Fallback first for older engines; dvh tracks current visible area */
.app-shell {
  min-block-size: 100vh;
  min-block-size: 100dvh;
}

/* Hero should not resize while browser chrome animates */
.hero {
  min-block-size: 100svh;
}

/* Width: prefer percentages for ordinary containers */
.page {
  inline-size: 100%;
  padding-inline: 1rem;
}

.bleed {
  inline-size: 100vw;
  margin-inline: calc(50% - 50vw); /* deliberate full-bleed; test with scrollbars */
}
```

```html
<div class="app-shell">…</div>
<section class="hero">…</section>
```

**Common mistakes:**
- Using `height: 100vh` on mobile full-height layouts and placing critical actions at the bottom. Use `dvh` for current visible space or `svh` for stability, with a `vh` fallback.
- Assuming every `100vw` is scrollbar-safe. With an auto scrollbar in Chromium, `100vw` stayed 400px while `clientWidth` was 385px.
- Using `100vw` for normal page-width containers; `width: 100%` already fits the available content width.
- Thinking `dvh` is always better. It can change continuously during browser-bar movement, causing reflow or layout shift.
- Treating `vmin` as viewport minimum width only; it compares width and height.
- Forgetting that browser zoom, iframes, and split-screen windows change the viewport too.
- **Fix:** choose `svh`, `lvh`, or `dvh` by stability versus responsiveness; keep full-bleed `vw` uses deliberate; test on a real mobile browser with dynamic browser chrome and both scrollbar modes.

**Related concepts:** `CSS.04.07` container units · `CSS.04.08` calc() · `CSS.04.09` clamp() · `CSS.04.10` min()/max().

**Sources:** CSS Values and Units Level 4 — viewport-percentage lengths; CSS Overflow; MDN viewport units and browser UI; live tests in Chromium 152 (Dec 2026).

---

### CSS.04.06 · ch and ex [P2]

**What it is:** `ch` and `ex` are font-relative units resolved from the element's own font. `ch` is the advance measure of glyph `0` (`U+0030`) in the current font. `ex` is the font's x-height — the distance from the baseline to the top of a lowercase “x” — with a fallback approximation when the font does not expose a usable metric. Neither unit is an average character width.

**Why it matters:** `ch` is useful for approximate line length, code, numeric controls, and input sizing because it follows the actual font rather than a guessed pixel value. It is also easy to misuse as an exact character count. Proportional fonts have different widths for different characters, and the digit zero itself may be much wider or narrower than average lowercase text. `65ch` is a typographic guideline for comfortable prose, not a promise that every line contains exactly 65 characters. `ex` helps align small elements near x-height, but it varies widely by typeface.

**What it does:** Both units scale with the element's computed font size and depend on the selected font, weight, style, and font fallback. `1ch` equals the advance width of `0`; `10ch` is ten zero widths. `1ex` equals the font's x-height. If the requested font is unavailable, the fallback font's metrics are used. A web-font swap can therefore change `ch`/`ex`-based sizes. `ch` unit values can still be used in any length property — they do not have to precede text.

**How it works:** At 100px font size in Chromium 152: Arial `ch = 55.615px`, `ex = 51.855px`; Times New Roman `50px` / `44.726px`; Courier New `60.009px` / `42.285px`; Segoe UI `53.906px` / `50px`; Georgia `ch = 61.376px`. `ch` matched the measured advance of glyph `0` in every case. Arial, Times New Roman, Consolas, Calibri, and Verdana had equal-width digits in the tested styles, but **Georgia's digits varied from 42.97px to 61.38px**, proving that proportional fonts can have proportional digits as well as proportional letters. Bold changed `ch` for Georgia (61.376 → 70.116), Segoe UI (53.906 → 57.519), and Verdana (63.574 → 71.094), while Arial, Times New Roman, Consolas, and Calibri were unchanged. Numeric feature settings such as `slashed-zero` did not change `ch` in these tests.

At 16px Arial, `65ch` computed to **578.398px**. Average sample character advance was about 7.59px, so that line fitted roughly **76 characters**, not 65; Courier New, being monospace, fits exactly 65 characters per 65ch. A missing font fell back to the fallback font's metrics.

**Syntax & example:**
```css
.prose {
  max-inline-size: 65ch;      /* comfortable approximate measure */
}

.code-sample {
  font-family: ui-monospace, "Cascadia Code", Consolas, monospace;
  inline-size: 80ch;
  max-inline-size: 100%;
  overflow-x: auto;
}

.pin-input {
  inline-size: 6ch;           /* room for six zeros; not six arbitrary characters */
  font-variant-numeric: tabular-nums;
}

.drop-cap {
  font-size: 3rem;
  line-height: 1ex;           /* rarely needed; ex is font-dependent */
}
```

```html
<p class="prose">…</p>
<pre class="code-sample"><code>…</code></pre>
<input class="pin-input" inputmode="numeric" maxlength="6">
```

**Common mistakes:**
- Treating `ch` as the average width of a character; it is the advance of `0`, which can be wider than average text.
- Assuming all digits are equal width in every font. Georgia's proportional digits varied substantially.
- Thinking `65ch` guarantees 65 characters per line; for Arial it fitted about 76 average characters.
- Forgetting that `ch` and `ex` change with font weight, font family, fallback, and web-font loading.
- Using `ch` for exact button or input widths containing variable-width letters without testing the actual font.
- Expecting `ex` to be a fixed fraction of `em`; it is a font metric.
- **Fix:** treat `ch` as a font-relative approximation; combine with `min()`/`max()`; test with the final loaded webfont and fallback; use `rem` for fixed component dimensions.

**Related concepts:** `CSS.04.01` px · `CSS.04.02` rem · `CSS.04.03` em · `CSS.04.10` min()/max().

**Sources:** CSS Values and Units Level 4 — font-relative lengths; CSS Fonts Level 4; MDN `ch`, `ex`; live tests in Chromium 152 (Dec 2026).

---

### CSS.04.07 · Container units [P2]

**What it is:** Container query length units size elements relative to a **query container** — an ancestor with a `container-type` that supports the relevant axis. The units are `cqw` and `cqh` (container width and height), `cqi` and `cqb` (inline and block axes of the container's writing mode), and `cqmin`/`cqmax` (smaller and larger of the available axis sizes).

**Why it matters:** Media queries respond to the viewport, which is not enough for reusable components. A card in a narrow sidebar and the same card in a wide main column need different internal proportions while the viewport stays the same. Container units let padding, type, and decoration follow the component's own slot. The costs are containment side effects, axis eligibility, and a fallback that can silently point at the viewport when the expected container is missing.

**What it does:** Units query the **nearest ancestor query container eligible for that axis**. `container-type: inline-size` makes the inline axis eligible for `cqi`, `cqw`, `cqmin`, and `cqmax`; block-axis units fall back to the small viewport's block unit. `container-type: size` makes both axes eligible and applies size containment in both directions, so an auto block size no longer grows from its contents. An element does not query itself. The container's **content box** is the measurement basis, not its padding or border box. If no eligible query container exists, all container units use small viewport units (`sv*`). `cqmin`/`cqmax` compare every axis, using the container size where eligible and the small-viewport fallback where not.

**How it works:** Live checks:

- A `size` container with a 400 × 200 content box: `50cqi`/`50cqw` = **200px**, `50cqb`/`50cqh` = **100px**, `10cqmin` = **20px**, `10cqmax` = **40px**.
- An `inline-size` container with the same 400 × 200 content box: `50cqi` = **200px**, but `50cqb` = **350px** — 50% of the 700px viewport height, the small-viewport fallback — even though the box had an explicit 200px height.
- An `inline-size` container with 20px padding and 5px borders around a 400 × 200 content box: `50cqi` = **200px**, proving the content box, not the 449.6px padded/bordered box, is the basis.
- No eligible ancestor in a 1000 × 700 viewport: `50cqi` = **500px**, `50cqb` = **350px** — the small viewport.
- Outer `size` container 400 × 200, inner `inline-size` container 200 × 100: `50cqi` = **100px** from the inner container; `50cqb` = **100px** from the outer container because the inner one is ineligible on the block axis.
- A 300px inline-size container using `padding-left: 10cqi` on itself did not use its own width: with no ancestor it resolved to **100px** from the 1000px viewport; inside a 500px ancestor container it resolved to **50px**.
- `cqmin`/`cqmax` with an `inline-size` 400 × 200 container in a 600 × 250 viewport: `10cqi` = 40px, `10cqb` ≈ 25px, `10cqmin` ≈ **25px**, `10cqmax` = **40px**. When the viewport was 600 × 500: `10cqmin` = **40px**, `10cqmax` = **50px**. The ineligible axis participates through its viewport fallback.
- Containment side effect: `container-type: size` with auto height and a 50px child collapsed to **height 0**; an inline-block with `container-type: inline-size` and a 100 × 50 child collapsed to **width 0**, height 50.
- In `writing-mode: vertical-rl` on a 400 × 200 size container: `50cqi` = **100px**, `50cqb` = **200px**, while physical `50cqw` = **200px** and `50cqh` = **100px**.

**Syntax & example:**
```css
/* Put container-type on a wrapper, not on the element using cqi */
.card-slot {
  container-type: inline-size;
  container-name: card;
}

.card {
  padding: clamp(1rem, 4cqi, 2rem);
  border-radius: clamp(0.5rem, 2cqi, 1rem);
}

.card__title {
  font-size: clamp(1.125rem, 3cqi + 0.5rem, 1.75rem);
}

/* Block-axis units need a size container with a managed block size */
.hero-slot {
  container-type: size;
  block-size: 24rem;
}

.hero-slot .hero__title {
  font-size: 7cqi;
  margin-block-start: 4cqb;
}
```

```html
<div class="card-slot">
  <article class="card">
    <h2 class="card__title">Card title</h2>
  </article>
</div>

<div class="hero-slot">
  <h1 class="hero__title">Hero</h1>
</div>
```

**Common mistakes:**
- Using `cqb`/`cqh` with only `container-type: inline-size` and getting viewport-sized results. Use `container-type: size` only when block containment is safe.
- Expecting container units to use the element's own box. The element cannot query itself; put `container-type` on an ancestor wrapper.
- Forgetting that no eligible query container falls back to the **small viewport**, not to zero or the parent box.
- Using `container-type: size` on a content-sized card and collapsing its height because size containment ignores descendants.
- Expecting `cqmin`/`cqmax` to ignore an ineligible axis. That axis participates via its small-viewport fallback.
- Measuring the padding or border box when the query uses the content box; use `box-sizing` and padding placement deliberately.
- **Fix:** add a named/typed wrapper container, choose `inline-size` by default and `size` only with an explicit block size, check `@container` behavior, and provide viewport/mobile-width fallbacks.

**Related concepts:** `CSS.04.05` viewport units · `CSS.04.08` calc() · `CSS.04.09` clamp() · `CSS.04.10` min()/max().

**Sources:** CSS Containment Level 3 — container queries and container units; MDN container units; live tests in Chromium 152 (Dec 2026).

---

### CSS.04.08 · calc() [P1]

**What it is:** `calc()` is a CSS math function that evaluates an expression when a property's value is computed or used. It lets compatible units be combined in one value — for example a percentage minus a custom-property length, or `100%` divided by three — while preserving normal CSS type checking.

**Why it matters:** `calc()` handles layouts that need two kinds of sizing at once: remaining width beside a sidebar, gutters subtracted from a full row, typography combining `rem` and viewport units, and derived custom properties. It is also unforgiving: missing spaces around `+`/`-` invalidate the expression, incompatible units fail at parse time, and a custom property with the wrong type fails later at computed-value time.

**What it does:** `calc()` supports `+`, `-`, `*`, `/`, and parentheses. Multiplication and division have higher precedence than addition and subtraction, and operators of equal precedence evaluate left to right. `+` and `-` require whitespace on both sides and the other operator tokens must be tokenized correctly. Values must be dimensionally compatible and the final result must match the property: `calc(100% - 20px)` is a length-percentage, `calc(10px * 2)` is a length, and `calc(100% / 3)` divides a length-percentage by a number. Nested `calc()` is allowed but unnecessary inside `clamp()`, `min()`, or `max()`, which already accept math expressions directly. Newer CSS Values 4 typed arithmetic also permits division of like types to produce a number, such as `calc(100px / 25px)`.

**How it works:** In a 300px wrapper with 20px font, live results were `calc(100% - 20px)` = **280px**, `calc(10px + 2em)` = **50px**, `calc((100% - 20px) / 2)` = **140px**, `calc(10px * 2)` = **20px**, `calc(100% / 3)` = **100px**, and `calc(1rem + 1vw)` = **26px** at a 1000px viewport. Precedence and associativity checks: `calc(10px + 2 * 5px)` = **20px**, `calc((10px + 2px) * 3)` = **36px**, `calc(100% / 2 / 2)` = **75px**, and `calc(100% - 20px - 30px)` = **250px**. `font-size: calc(1em + 1rem + 2px)` inside a 20px parent computed to **38px**: as always, `em` in `font-size` used the parent.

**Strict failure rules.** All of `calc(100%-20px)`, `calc(100% -20px)`, and `calc(100%- 20px)` failed parsing; declarations using them were dropped and earlier fallbacks survived. `calc(100px * 2px)` (length²), `calc(1 + 2)` used for `width` (number where length required), and `calc(100% / 4)%` were all rejected. With custom properties, a missing `--gap` and the fallback in `calc(100% - var(--gap, 20px))` produced 280px. But when `--gap: red` **existed** with the wrong type, `calc(100% - var(--gap))` became invalid at computed-value time: an earlier `width: 123px` fallback did **not** survive, `width` fell back to `auto` (300px in the test), and the `20px` fallback inside `var()` was not used because the custom property was present. For inherited properties this late failure makes the property inherited/unset; for non-inherited properties it falls to the initial value.

Percentages still require a valid basis: `height: calc(50% - 10px)` produced 100px content height in an auto-height parent with a 100px child, and **90px** in a definite 200px parent. `margin-top: calc(10% + 5px)` inside a 300px-wide parent became **35px** because vertical margins use the containing block's width.

**Newer typed arithmetic:** Chromium 152 accepted `calc(100px / 25px * 1rem)` = **64px** and `line-height: calc(100px / 50px)` as the unitless number 2 (40px at 20px font). As of December 2026 BCD, division yielding a unitless number was much newer than legacy `calc()` (Chrome 140, Firefox 158, Safari 26), so it should be treated as progressive enhancement, not baseline CSS. Division by zero is also not parse-invalid: `calc(10px / 0)` and `calc(infinity * 1px)` were accepted and computed to a huge clamped value (~`2.68435e7px` in Chromium 152); do not use this as a layout technique.

**Syntax & example:**
```css
:root {
  --sidebar: 18rem;
  --gap: 1rem;
}

.layout {
  display: grid;
  grid-template-columns: var(--sidebar) minmax(0, 1fr);
  gap: var(--gap);
}

.layout__main {
  inline-size: calc(100% - 2 * var(--gap));
}

.thumb-grid {
  --columns: 3;
  display: grid;
  grid-template-columns: repeat(var(--columns), minmax(0, 1fr));
  gap: var(--gap);
}

.thumb {
  inline-size: calc((100% - (var(--columns) - 1) * var(--gap)) / var(--columns));
}

h1 {
  /* clamp() and calc() can combine; min/max functions accept math directly */
  font-size: clamp(1.75rem, 1.25rem + 2vw, 3rem);
}
```

```html
<div class="layout">
  <aside>Sidebar</aside>
  <main class="layout__main">Main content</main>
</div>
<div class="thumb-grid">
  <div class="thumb">1</div>
  <div class="thumb">2</div>
  <div class="thumb">3</div>
</div>
```

**Common mistakes:**
- Writing `calc(100%-20px)` or `calc(100% -20px)`. The `-` must have whitespace on both sides; otherwise the declaration is dropped.
- Multiplying two lengths (`calc(100px * 2px)`) or assigning a unitless number to a length property.
- Expecting an earlier declaration to rescue an invalid `var()` expression in a supporting browser. It fails at computed-value time and falls to `auto`/initial or inherits; use a valid custom property or `@property` typing.
- Assuming the fallback in `var(--x, 20px)` is used when `--x` exists but has the wrong type. It is not.
- Trying to use `calc(50% - 10px)` for height inside an indefinite-height parent; the percentage basis is still missing.
- Wrapping every math expression in `calc()` inside `clamp()`/`min()`/`max()`, adding noise without changing behavior.
- Relying on typed division (length ÷ length) as if it were as old as `calc()`; date-stamp and feature-test it.
- **Fix:** keep expressions short, put spaces around `+`/`-`, ensure dimensional compatibility, test computed values with fallbacks, and prefer `clamp()`/`min()`/`max()` over deeply nested calculations.

**Related concepts:** `CSS.04.09` clamp() · `CSS.04.10` min()/max() · `CSS.04.02` rem · `CSS.04.03` em · `CSS.04.04` `%` · `CSS.04.07` container units.

**Sources:** CSS Values and Units Level 4 — math functions and typed arithmetic; CSS Custom Properties Level 1; MDN `calc()`; live tests in Chromium 152 (Dec 2026).

---

### CSS.04.09 · clamp() [P0]

**What it is:** `clamp(MIN, VAL, MAX)` is a CSS math function that constrains a preferred value between lower and upper bounds. Its definition is `max(MIN, min(VAL, MAX))`: start with `VAL`, cap it at `MAX`, then raise the result to at least `MIN`.

**Why it matters:** `clamp()` produces fluid type, spacing, and component dimensions that grow with the viewport but stop at accessible minimum and maximum sizes. That removes some media-query breakpoints and prevents both tiny mobile headings and absurdly large desktop headings. The formula also has a sharp edge: if `MIN` is greater than `MAX`, `MIN` wins, and percentage-based values still need a definite basis.

**What it does:** The three arguments accept calculations directly; inner `calc()` calls are optional. All arguments must resolve to compatible types. The preferred value can mix units (`0.9rem + 0.5vw`). The minimum and maximum can use any compatible units; using `rem` for bounds lets them follow the root font size, while pure `px` bounds stay fixed. Because `clamp()` is defined through `min()` and `max()`, it works for lengths, numbers, angles, and other compatible math types, though fluid sizing is its main use. Modern experimental values such as `clamp(none, …)` are not part of the foundational guidance.

**How it works:** Live iframe checks of `font-size: clamp(1rem, 0.9rem + 0.5vw, 1.25rem)` with a 16px root produced **16px** at 320px viewport, **16.4px** at 400px, **19.4px** at 1000px, and **20px** at 1600px. With `clamp(1rem, 1rem + 2vw, 2rem)`, the same widths produced **22px**, **24px**, **32px**, and **32px**, showing that math works directly inside `clamp()` without `calc()`. `clamp(300px, 200px, 100px)` computed to **300px**: the minimum won.

Root scaling at a 1600px viewport: the first formula gave **20px** at root 16px and **36.8px** at root 32px because its `rem` terms scaled. The second gave **32px** and **64px**. In an auto-height parent with 100px of content, `height: clamp(50px, 50%, 200px)` rendered the content at **100px**, not the 50px minimum; in a definite 200px-tall parent the same clamp produced **100px**, and `clamp(150px, 50%, 200px)` produced **150px**. `clamp()` does not make an indefinite percentage definite. `em` in `font-size: clamp(10px, 1em + 1vw, 40px)` resolved against the parent's 20px; at a 1000px viewport it produced **30px**.

**Syntax & example:**
```css
.hero-title {
  /* Minimum 1rem, preferred 0.9rem + 0.5vw, maximum 1.25rem */
  font-size: clamp(1rem, 0.9rem + 0.5vw, 1.25rem);
  line-height: 1.15;
}

.section {
  padding-block: clamp(2rem, 1rem + 4vw, 5rem);
  padding-inline: clamp(1rem, 4vw, 2rem);
}

.container {
  inline-size: min(100%, 72rem);
  margin-inline: auto;
}
```

```html
<section class="section">
  <h1 class="hero-title">Fluid but bounded</h1>
</section>
```

**Common mistakes:**
- Reversing the bounds and expecting a parse error or an empty value. If `MIN > MAX`, the minimum wins.
- Using only `vw` in the preferred value, causing text to grow without limit or become too small. Always provide sensible bounds.
- Using `px` for both bounds and then expecting the text to honor the user's default font size; use `rem` bounds where appropriate.
- Expecting `clamp()` with a percentage to resolve inside an auto-height container. The percentage needs a definite basis.
- Omitting whitespace around `+` or `-` inside the preferred calculation.
- Writing deeply nested clamps and mins where one clamp or a clear `min()`/`max()` would be readable.
- **Fix:** choose the minimum at the smallest supported viewport and the maximum at a realistic large viewport; test several widths and a larger root font size; keep the expression readable.

**Related concepts:** `CSS.04.08` calc() · `CSS.04.10` min()/max() · `CSS.04.02` rem · `CSS.04.05` viewport units · `CSS.04.03` em.

**Sources:** CSS Values and Units Level 4 — `clamp()`, `min()`, and `max()`; MDN `clamp()`; live tests in Chromium 152 (Dec 2026).

---

### CSS.04.10 · min()/max() [P1]

**What it is:** `min()` returns the smallest of its comma-separated calculations; `max()` returns the largest. Unlike a media query, they decide from the values actually available at layout time. Each argument can be a calculation, and both functions accept more than two arguments.

**Why it matters:** `min()` and `max()` express caps and floors without writing breakpoints. `width: min(100%, 72rem)` fills smaller containers but stops at a readable maximum; `padding: max(1rem, 2vw)` keeps a floor on small screens while growing on wide ones. They are also building blocks inside `clamp()`, grid tracks, and component constraints.

**What it does:** `min()`/`max()` evaluate compatible calculations and choose by resolved value, not by unit. `min(100%, 300px, 40vw)` compares all three; `max(50px, 5vw, 10%)` chooses the largest. Arguments may contain arithmetic directly (`min(100% - 20px, 300px)`) and may nest (`clamp(100px, min(50%, 300px), 400px)`). They can be used wherever the property accepts the resulting type. Percentages still depend on their usual basis and remain unresolved against an indefinite block size.

**How it works:** In iframes at 300 / 400 / 1000 / 1600px wide: `min(100%, 300px, 40vw)` produced **120 / 160 / 300 / 300px**, and `max(50px, 5vw, 10%)` produced **50 / 50 / 100 / 160px**. In fixed containers, `min(100%, 300px)` produced **200px** in a 200px parent and **300px** in a 500px parent; `max(100px, 50%)` produced **100px** in a 200px parent and **250px** in a 500px parent. Direct arithmetic `min(100% - 20px, 300px)` worked, yielding **300px** in a 500px parent and **180px** in a 200px parent. Omitting spaces (`min(100%-20px, 300px)`) was rejected and the earlier 111px fallback survived; incompatible `min(100%, 10)` was also rejected. Four arguments in `min()` and three in `max()` worked. Nested `clamp(100px, min(50%, 300px), 400px)` produced **300px** in an 800px parent and **200px** in a 400px parent. In an auto-height parent with 100px of content, `height: min(50%, 200px)` stayed at **100px**; with a definite 200px parent it produced **100px**.

**Syntax & example:**
```css
.page-wrap {
  inline-size: min(100% - 2rem, 72rem);
  margin-inline: auto;
}

.section {
  padding-inline: max(1rem, 4vw);
  padding-block: max(2rem, 5vh);
}

/* A floor and ceiling together are usually clearer as clamp() */
.hero-title {
  font-size: clamp(1.5rem, 1rem + 3vw, 3rem);
}

.sidebar {
  flex-basis: max(14rem, 25%);
  min-inline-size: min(22rem, 100%);
}
```

```html
<div class="page-wrap">
  <section class="section">…</section>
</div>
```

**Common mistakes:**
- Writing `min(100%-20px, 300px)` without spaces around `-`; the declaration is invalid.
- Mixing incompatible types, such as a length with a unitless number in `min(100%, 10)`.
- Assuming `min()` chooses the smallest number regardless of units; it compares resolved lengths, so `10vw` can be larger than `50px` at wide viewports.
- Expecting a percentage in `min()`/`max()` to resolve against an auto-height parent.
- Nesting `min()`/`max()`/`clamp()` several levels deep when one simpler expression would be clearer.
- Using an earlier declaration as a fallback for a runtime-invalid `var()` inside these functions; it fails at computed-value time.
- **Fix:** keep two or three arguments, test values at small and large widths, put spaces around `+`/`-`, and use `clamp()` when both bounds are required.

**Related concepts:** `CSS.04.09` clamp() · `CSS.04.08` calc() · `CSS.04.04` `%` · `CSS.04.05` viewport units · `CSS.04.07` container units.

**Sources:** CSS Values and Units Level 4 — `min()` and `max()`; MDN `min()`, `max()`; live tests in Chromium 152 (Dec 2026).

---

### CSS.04.11 · Color functions [P0]

**What it is:** CSS color functions create color values. They include legacy and modern `rgb()`/`rgba()`, `hsl()`/`hsla()`/`hwb()`, the CIE spaces `lab()` and `lch()`, the perceptual spaces `oklab()` and `oklch()`, and `color()` for predefined spaces such as `display-p3`. Modern CSS also adds `color-mix()` for interpolating two colors and relative color syntax such as `oklch(from var(--brand) …)`. `currentColor` is a keyword, not a color function.

**Why it matters:** `rgb()`/`hsl()` are familiar, but adjusting lightness or saturation in them often shifts perceived hue and brightness. `oklch()` separates perceptual lightness (`l`), chroma (`c`), and hue (`h`), making palettes and state variants more predictable. `color-mix()` creates hover, border, and tint variants from a base color instead of hand-tuned values that drift. `currentColor` lets borders, icons, underlines, and shadows follow the element's own text color automatically.

**What it does:**

- **`rgb()` / `rgba()`:** legacy comma syntax; modern space syntax is `rgb(R G B / A)` with numbers or percentages and alpha after `/`. `rgba()` is also valid, though modern `rgb()` handles alpha.
- **`hsl()` / `hwb()`:** hue plus saturation/lightness or whiteness/blackness; legacy comma and modern slash forms. Hue wraps around the color wheel.
- **`lab()` / `lch()` / `oklab()` / `oklch()`:** device-independent color spaces. In `oklch()`, `l` is perceptual lightness (0–1 or percentage), `c` is chroma, and `h` is hue angle. Out-of-gamut colors are preserved in computed values and clipped when displayed.
- **`color-mix()`:** `color-mix(in <color-space> [<hue-interpolation>], <color> [<percentage>], <color> [<percentage>])`. **The default interpolation space is `oklab`.** Use `in oklch` (or `in hsl`, etc.) when polar hue interpolation is intended. Percentages may be omitted, in which case the other color gets the remainder. If both percentages sum to less than 100%, the mix is normalized to their ratio and alpha is multiplied by the sum; if they sum to more than 100%, they are normalized and alpha is not reduced. Missing percentages are inferred; zero-percent colors drop out.
- **Relative color syntax:** `oklch(from <origin-color> <l> <c> <h> / <alpha>)`, `rgb(from <color> r g b / alpha)`, `hsl(from <color> h s l)`, and so on. Channel keywords refer to the origin converted into the target space; channels accept `calc()` expressions and omit unchanged channels. `currentColor` can be an origin.
- **`currentColor`:** resolves to the computed value of the element's own `color` property. On properties other than `color` it uses the same element's computed text color; on `color` itself it acts as an inherited value. `border-color`, `outline-color`, `text-decoration-color`, and many others default to `currentColor`.

**How it works:** Live tests: `rgb(255 0 0 / 50%)` and `rgba(255, 0, 0, 0.5)` both computed to `rgba(255, 0, 0, 0.5)`. `hsl(120 100% 50%)` and `hwb(120 0% 0%)` computed to `rgb(0, 255, 0)`. `oklch(0.6 0.15 40)` and `lab(50% 40 59.5)` retained their color-space serialization. `rgb(300 -20 0)` clamped to red; `hsl(480 150% 50%)` wrapped to green.

`color-mix()` shows why space matters. In Chromium 152, default `color-mix(red, blue)` serialized as `oklab(0.539974 0.0962086 -0.0928316)` and rendered **rgb(140, 83, 162)** — the same as explicit `in oklab`. `color-mix(in oklch, red, blue)` serialized as `oklch(0.539974 0.285457 326.643)` and rendered **rgb(186, 0, 194)**, a more vivid magenta. `in oklch longer hue` took the other arc: hue `146.643`, rendered **rgb(0, 147, 0)** — green. Percentages: `color-mix(in srgb, red 25%, blue)` → `color(srgb 0.25 0 0.75)`; `red 20%, blue 20%` → 50/50 with alpha **0.4**; `red 80%, blue 80%` → 50/50 with alpha **1**; `red 0%, blue` → pure blue; `red, transparent` → `color(srgb 1 0 0 / 0.5)`.

Relative colors: `oklch(from rgb(200 100 50) l c h / 0.5)` computed to `oklch(0.613842 0.14229 45.079 / 0.5)` and rendered as half-transparent rgb(200, 100, 50). `hsl(from red calc(h + 120) s l)` rendered green. `rgb(from rgb(200 100 50) calc(r + 55) calc(g * 2) b / 50%)` computed to `color(srgb 1 0.784314 0.196078 / 0.5)`; in relative `rgb()`, channel keywords are 0–255 numbers. Relative `oklch` alpha `calc(alpha + 0.25)` changed 0.6 to 0.85. `oklch(from currentColor l c h / 0.5)` worked.

`currentColor` live: with a parent color of `rgb(10, 20, 30)`, a child using `color: currentColor`, `border-color: currentColor`, and `background-color: currentColor` resolved all three to `rgb(10, 20, 30)`. When the child set its own `color: rgb(200, 10, 20)`, `currentColor` on its border, outline, and box-shadow resolved to that own color. `currentcolor` is valid case-insensitively; `currentColor()` is invalid and the declaration falls back. A default `border: 4px solid` without a color used the element's `currentColor`.

**Syntax & example:**
```css
:root {
  --brand: oklch(0.62 0.16 250);
}

.card {
  color: oklch(0.25 0.02 250);
  background: color-mix(in oklch, var(--brand) 10%, white);
  border: 1px solid color-mix(in oklch, var(--brand) 35%, transparent);
}

.button {
  color: white;
  background: #2563eb; /* fallback for engines without oklch() */
  background: var(--brand);
}

.button:hover {
  background: oklch(from var(--brand) calc(l - 0.08) c h / 1);
}

.button:focus-visible {
  outline: 3px solid currentColor;
  outline-offset: 3px;
}

.badge {
  color: var(--brand);
  border: 1px solid currentColor; /* follows .badge's color */
}

.alert {
  color: oklch(0.55 0.18 25 / 0.9);
  background: color-mix(in oklch, currentColor 12%, white);
}
```

```html
<article class="card">
  <button class="button">Save</button>
  <span class="badge">New</span>
</article>
```

**Common mistakes:**
- Treating `currentColor` as a function (`currentColor()`); it is a keyword, and `currentcolor` is the same keyword.
- Expecting `color-mix(red, blue)` to interpolate in sRGB or preserve hue like `oklch`. It defaults to `oklab`, which is often less vivid than `in oklch`.
- Assuming both percentages must sum to 100%. They are normalized; sums below 100% also scale alpha, while sums above 100% do not reduce alpha.
- Forgetting that alpha in modern syntax uses a slash (`rgb(… / 50%)`), not a comma before alpha in the space-separated form.
- Expecting out-of-gamut `oklch()` colors to look identical on every display; they are clipped to the display gamut.
- Relying on relative color syntax without a fallback; as of December 2026 BCD it was substantially newer than `oklch()` itself (roughly Chrome 122, Firefox 128, Safari 18).
- Mixing `color-mix()` with `currentColor` before the element's own color is established; it resolves against the element's computed color, which may be inherited.
- **Fix:** keep a plain color fallback before modern color declarations; use `oklch()` for palette lightness/chroma/hue control; state the interpolation space explicitly in `color-mix()`; use `currentColor` for monochrome borders, icons, and outlines.

**Related concepts:** `CSS.04.01` px · `CSS.04.08` calc() · `CSS.04.12` custom functions and math.

**Sources:** CSS Color Level 4 and Level 5 — color functions, `color-mix()`, relative color syntax, `currentColor`; MDN color values; live tests in Chromium 152 (Dec 2026).

---

### CSS.04.12 · Custom functions and math [P2]

**What it is:** CSS custom functions (`@function`) let authors define reusable, typed value functions in CSS. The CSS math functions include `round()`, `mod()`, `rem()`, `pow()`, and relatives such as `sqrt()`, `hypot()`, `abs()`, and `sign()`. They are separate features with very different support levels: the math functions are widely available, while `@function` is much newer and still limited.

**Why it matters:** `@function` can remove repeated parameterized calculations and make design-system APIs expressive. Math functions solve real layout problems: snapping spacing to a step, keeping indices in range with modulo, or exponentiating a scale factor. The danger is assuming they are equally safe. Shipping `@function` as a baseline dependency or relying on the wrong fallback behavior can silently remove a declaration.

**What it does:**

- **`@function`** declares a dashed-ident function with typed parameters, optional defaults, a declared return type, and one or more `result` descriptors:
  ```css
  @function --space(--steps <number>: 1) returns <length> {
    result: calc(var(--steps) * 0.25rem);
  }
  ```
  Parameters are referenced with `var(--param)`. A local custom property can shadow a parameter. Defaults fill missing arguments and were also used when a supplied argument had the wrong type in Chromium 152; without a default, an invalid argument makes the call invalid. Multiple `result` declarations do not “return early”: the **last applicable** result wins, including conditional results inside `@media`/`@supports`. Custom functions participate in the cascade and layers: later equal-specificity definitions win; unlayered definitions beat layered ones; layer order applies.
- **`round()`:** `round(<rounding-strategy>?, <value>, <step>)`. Strategies are `nearest` (default), `up`, `down`, and `to-zero`. `up` rounds toward **+∞**, `down` toward **−∞**, and `to-zero` toward zero. With `nearest`, ties round toward **+∞**, not away from zero.
- **`mod()` / `rem()`:** both return a remainder, but `mod()` takes the sign of the **divisor** while `rem()` takes the sign of the **dividend**. They differ when the operands have opposite signs.
- **`pow()`:** raises a unitless number to a unitless exponent and returns a unitless number. To get a length, multiply by a length inside `calc()`. `sqrt()`, `hypot()`, `abs()`, and `sign()` follow the same typed-number model.

**Support tiers (December 2026 BCD):** `round()`/`mod()`/`rem()`: Chrome 125, Firefox 118, Safari 15.4. `pow()`: Chrome 120, Firefox 118, Safari 15.4. `@function`: Chrome 139, Safari 27.3, **Firefox unsupported**. Do not group `@function` with the math functions under one “new CSS math” compatibility claim.

**How it works:** Live `@function` tests in Chromium 152:

- `--double(--x <number>) returns <number>` with `result: calc(var(--x) * 2)` made `--double(0.5)` produce `flex-grow: 1`.
- `--step(--n <number>: 2) returns <length>` produced **30px** for `--step(3)`, **20px** for `--step()`, and **20px** for wrong-typed `--step(red)` because the default applied.
- An invalid call without a default, `width: 123px; width: --bare(red)`, did **not** keep 123px: width fell to `auto` (300px). A wrong return type did the same.
- Undefined dashed call: `width: 123px; width: --notDefined(1)` fell to `auto` (**300px**) because Chromium accepts dashed function-call syntax and then fails at computed-value time; `CSS.supports('width', '--notDefined(1)')` was **true**. By contrast, an unknown ordinary function `foo(1)` failed at parse time, so the earlier **123px** fallback survived.
- Parameter shadowing: element `--v: 100px` with a function parameter `--v` receiving `5px` produced **5px**; a local `--x: 99px` inside the function overrode a 10px parameter and returned **99px**.
- A nested function call using a local custom property returned **21px**.
- Result order: conditional `result: 2` before unconditional `result: 1` returned **1**; unconditional `result: 1` before conditional `result: 2` returned **2** when its condition matched. Last applicable wins.
- Cascade: layered high definition won over layered low (**2**); an unlayered definition beat a layered one (**1**); the last duplicate unlayered definition won (**4**).

Math live: `round(nearest, 123px, 10px)` = **120px**; `round(up, 121px, 10px)` = **130px**; `round(down, 129.9px, 10px)` = **120px**; `round(to-zero, -121px, 10px)` = **−120px**; `round(up, -121px, 10px)` = **−120px**; `round(down, -121px, 10px)` = **−130px**. Ties: `round(nearest, 15px, 10px)` = **20px**, `round(nearest, -15px, 10px)` = **−10px**. Mixed units `round(nearest, 123px, 1rem)` = **128px**. Percentages resolve first: `round(up, 10%, 3px)` = **30px** in a 300px basis and **33px** in a 301px basis.

`mod`/`rem` signs: `mod(21, -4) = -3`, `rem(21, -4) = 1`; `mod(-21, 4) = 3`, `rem(-21, 4) = -1`; `mod(-21, -4) = -1`, `rem(-21, -4) = -1`. Unitful examples: `mod(123px, 50px) = 23px`, `mod(-123px, 50px) = 27px`, `rem(-123px, 50px) = -23px`; `mod(50%, 30px)` in a 200px parent = **10px**. `calc(pow(2, 3) * 1px)` = **8px**; `calc(pow(2, -1) * 16px)` = **8px**; `calc(sqrt(16) * 1px)` = **4px**; `calc(hypot(3, 4) * 1px)` = **5px**. `calc(pow(2px, 3))` was rejected and preserved its fallback.

**Syntax & example:**
```css
/* @function: limited availability — keep a normal fallback first */
@function --space(--steps <number>: 1) returns <length> {
  result: calc(var(--steps) * 0.25rem);
}

.card {
  padding-inline: 1rem;             /* fallback if the syntax is unsupported */
  padding-inline: --space(4);       /* 1rem where @function is supported */
}

/* Math functions: widely supported; still keep a plain fallback for older engines */
.stack {
  gap: 1.25rem;
  gap: round(up, 1.2rem, 0.25rem);  /* 1.25rem */
}

.stripe:nth-child(odd) {
  --i: 1;
}

.stripe {
  /* Cycle an offset through four steps without a media query */
  margin-inline-start: calc(mod(var(--i, 0), 4) * 1rem);
}

.power-box {
  inline-size: 8px;
  inline-size: calc(pow(2, 3) * 1px); /* 8px in supporting engines */
}
```

```html
<article class="card">…</article>
<div class="stack">…</div>
```

**Common mistakes:**
- Treating `@function` as Baseline. As of December 2026 it lacked Firefox support; use a prior fallback declaration and test in every target browser.
- Assuming a plain fallback declaration rescues a typo or invalid call in a browser that supports dashed functions. `--notDefined(1)` or an invalid runtime argument becomes invalid at computed-value time and drops the earlier declaration.
- Using `CSS.supports('width', '--any(1)')` as proof that a particular custom function exists. It returned true for an undefined dashed function.
- Expecting the first `result` to return immediately. The last applicable `result` wins.
- Thinking `round(up, …)` rounds away from zero. For negative values it rounds toward +∞ (`-121 → -120`); use `to-zero` for toward-zero behavior.
- Assuming `nearest` breaks ties away from zero; in Chromium 152 ties went toward +∞ (`-15 → -10`).
- Confusing `mod()` and `rem()` when signs differ. `mod` follows the divisor; `rem` follows the dividend.
- Passing a length to `pow()` directly; the base and exponent are numbers, so multiply the result by a length.
- **Fix:** feature-test math functions with `@supports`; keep a fallback declaration; use `@function` only as an enhancement with non-critical fallback paths; verify computed values for negative operands and layer order.

**Related concepts:** `CSS.04.08` calc() · `CSS.04.09` clamp() · `CSS.04.10` min()/max() · `CSS.04.02` rem.

**Sources:** CSS Values and Units Level 4 — math functions; CSS Custom Functions draft; MDN `@function`, `round()`, `mod()`, `rem()`, `pow()`; live tests in Chromium 152 (Dec 2026).

---

## Deep-research verification notes (December 2026)

> Browser-observed evidence and spec cross-checks behind the 12 entries above.
> Live results are from Chromium 152 tests in December 2026; compatibility claims are date-stamped and can change. Firefox/Safari behavior is BCD/spec-based, not locally executed.

- **CSS.04.01 · px.** At DPR 1.25, borders `0.2px`, `0.5px`, `1px`, and `1.5px` all computed/rendered at `0.8px` CSS; `1.7px` and `2px` at `1.6px`; a `5px` border computed at `4.8px`. Root font-size 200% left `16px` text at 16px while `1rem` grew to 32px. Page zoom, OS default-font preference, and minimum-font-size behavior were not directly settable from page script.
- **CSS.04.02 · rem.** Root `font-size: 2rem` → 32px; root `62.5%` → 10px root/rem; parent 40px did not affect child `1rem`; padding 2rem followed the root, not local type. Media `(min-width: 40rem)` used 16px at a 1000px viewport even with root 32px, while `width: 40rem` became 1280px. `@container (min-width: 30rem)` used the computed root: matched at root 16px, failed at root 32px in a 600px container.
- **CSS.04.03 · em.** Base 16px: outer `1.25em` → 20px with `1em` padding/margin 20px; nested `1.2em` → 24px and 1em padding 24px; nested smaller `0.5em` → 10px and 1em padding 10px, not doubled; repeated `1.2em` → 19.2px then 23.04px; root `2em` → 32px. `@container (min-width: 30em)` used the query container's font size (matched at 16px, failed at 32px), independent of the styled child's 32px or 8px font.
- **CSS.04.04 · `%`.** In 300px parent: 50% width = 150px; 10% top padding and margin on a differently sized child = 30px; vertical padding `10% 0` = 30px each side. Height 50% = 0px in auto/`min-height`-only parents and 100px in a definite 200px parent. Font percentages compounded 20 → 10 → 5px. `line-height: 150%` at 20px computed to 30px and inherited 30px to a 40px child; unitless 1.5 gave 60px. One `200 × 100` child in a `300 × 200` parent: left/top 10% = 30/20px; font 150% = 30px; line-height 150% = 45px; 10% vertical padding = 30px each side using parent width; border box 200 × 160; translate 50%/50% = 100/80px from its own border box. `line-height` percentages inherit computed length; unitless stays proportional.
- **CSS.04.05 · viewport units.** 400 × 300 iframe: all `vw/svw/lvw/dvw/vi/svi/dvi` = 400px, all `vh/svh/lvh/dvh/vb/svb/dvb` = 300px, vmin 300px, vmax 400px; 260 × 180 resized all consistently. Scrollbar at 400px: no overflow/short auto → client 400, `100vw` 400; `overflow-y:auto` + tall content → client 385, `100vw` stayed 400; `overflow-y:scroll` → client 385, `100vw` 385; `scrollbar-gutter:stable` with short content → client 385, `100vw` 385. Real mobile chrome animation could not be simulated.
- **CSS.04.06 · ch/ex.** At 100px: Arial ch/ex 55.615/51.855; Times New Roman 50/44.726; Courier New 60.009/42.285; Segoe UI 53.906/50; Georgia ch 61.376 with proportional digits 42.97–61.38. `ch` matched the zero advance in each. Bold changed ch in Georgia (70.116), Segoe UI (57.519), Verdana (71.094); not in Arial/Times/Consolas/Calibri. Numeric feature settings did not change tested ch values. Arial 16px `65ch` = 578.398px; average sample char ~7.593px → about 76 characters. Missing font fell back to fallback metrics.
- **CSS.04.07 · container units.** `size` 400 × 200 content: 50cqi/cqw 200px, 50cqb/cqh 100px, 10cqmin 20px, 10cqmax 40px. `inline-size` 400 × 200: cqi 200px, cqb 350px (50% of 700px viewport fallback) despite own height 200px. With padding 20px/border 5px around 400 × 200 content, 50cqi = 200px. No container viewport 1000 × 700: cqi 500px, cqb 350px. Outer `size` 400 × 200 + inner `inline-size` 200 × 100: cqi 100px (inner), cqb 100px (outer). Self-use `10cqi` padding on a 300px inline-size container: 100px with no ancestor (1000px viewport), 50px inside a 500px ancestor, not 30px from self. `inline-size` 400 × 200 inside 600 × 250 iframe: 10cqi 40px, 10cqb ~25.04px, 10cqmin ~25.04px, 10cqmax 40px; at 600 × 500: cqmin 40px, cqmax 50px. Containment: `size` auto-height box with 50px child collapsed to 0; `inline-block` + `inline-size` with 100 × 50 child collapsed width to 0, height 50. `vertical-rl` 400 × 200 size container: cqi 100px, cqb 200px, cqw 200px, cqh 100px. Scroll-container nuance: an `inline-size` box with auto scrollbar had clientWidth 385, offsetWidth 400, 50% width 192.4px, but 50cqi 200px; with `scrollbar-gutter: stable`, 50cqi ≈ 192.39px.
- **CSS.04.08 · calc().** Verified values and syntax listed above. Invalid whitespace variants all failed `CSS.supports` and preserved 111px fallback. Invalid types `calc(100px * 2px)`, `calc(1 + 2)` for width, and trailing `%` failed. Wrong-type `--gap:red` made `calc(100% - var(--gap))` invalid at computed-value time; earlier width 123px did not survive, width became auto 300px; `var(--gap, 20px)` did not rescue it. Empty custom property `--gap: ;` similarly did not rescue. Indefinite percentage height formulas remained content-driven. `calc(10px / 0)` and `calc(infinity * 1px)` were accepted, computing to a clamped ~2.68435e7px. `@property --gap { syntax:"<length>"; inherits:false; initial-value:10px }` caused `--gap:red` to be rejected at parse time, leaving 10px (width 290px) and giving a child initial 10px; this differs from unregistered wrong-typed custom properties. Typed division `calc(100px / 25px * 1rem)` = 64px; `line-height: calc(100px / 50px)` = number 2.
- **CSS.04.09 · clamp().** Values listed in section. `clamp(300px, 200px, 100px)` = 300px. In auto-height parent with 100px content, `clamp(50px, 50%, 200px)` = 100px; `max(50%, 80px)` = 100px; in definite 200px parent, clamp = 100px and `clamp(150px, 50%, 200px)` = 150px. `clamp(none, 50%, 100%)` was accepted in Chromium 152 as a newer Values extension; not foundational. Two-argument and four-argument `clamp()` failed.
- **CSS.04.10 · min()/max().** Values listed in section. `min(100%, 300px, 40vw)` in 300/400/1000/1600 iframes = 120/160/300/300px; `max(50px, 5vw, 10%)` = 50/50/100/160px. Direct arithmetic `min(100% - 20px, 300px)` worked; no-space version failed. Incompatible `min(100%, 10)` failed. Multi-argument and nesting worked.
- **CSS.04.11 · color functions.** Values listed in section. Color-mix renders: default/oklab pixel [140, 83, 162]; oklch [186, 0, 194]; oklch longer hue [0, 147, 0]. srgb 25% mix [64, 0, 191]. `currentColor` tests for color, border, background, outline, and box-shadow all matched the element's own or inherited computed color as appropriate; `currentColor()` invalid.
- **CSS.04.12 · @function and math.** Live `@function` details and math values listed in section. Additional checks: `CSS.supports('flex-grow', 'round(nearest, 1.2345, 0.01)')` true; `round(nearest, 1.2345, 0.01)` → 1.23; `abs` and `sign` supported in Chromium 152; `pow(2, 3)` as a number in `flex-grow`/similar number context was supported; `calc(pow(2px, 3))` failed. `calc(round(nearest, 0.5, 1) * 10px)` = 10px; `round(nearest, -0.5, 1) * 10px` = 0px, confirming tie direction.
- **Compatibility snapshot (Dec 2026 BCD).** `sv/lv/dv` units: Chrome 108, Firefox 101, Safari 15.4. Container units/`container-type`: Chrome 105, Firefox 110, Safari 16. `clamp()`: Chrome 79, Firefox 75, Safari 13.1. `oklch()`: Chrome 111, Firefox 113, Safari 15.4. `color-mix()`: Chrome 111, Firefox 113, Safari 16.2. Relative color syntax: roughly Chrome 122, Firefox 128, Safari 18 for the full `rgb()`/`oklch()` forms. `@function`: Chrome 139, Safari 27.3, Firefox false. `round()`/`mod()`/`rem()`: Chrome 125, Firefox 118, Safari 15.4. `pow()`: Chrome 120, Firefox 118, Safari 15.4. Typed division to a unitless number: Chrome 140, Firefox 158, Safari 26.

### Refresh checklist for 2027+

Before reusing or republishing these notes:

- **Recheck compatibility:** MDN BCD and webstatus.dev for `@function`, typed arithmetic (`length / length`), relative color syntax, `color-mix()`, `oklch()`, container units/`container-type`, `sv/lv/dv` units, and `round()`/`mod()`/`pow()`. Baseline statuses and browser versions will move.
- **Re-run live tests in current Chromium, Firefox, and Safari:** this pass was Chromium-only; the `@function` fallback boundary and relative-color support in particular should be verified in every target engine.
- **Re-test mobile viewport behavior on real devices:** dynamic browser-chrome animation, on-screen keyboard resizing, `svh/lvh/dvh` reflow, and overlay versus classic scrollbars cannot be reproduced by desktop iframe tests.
- **Re-test scrollbar interactions:** `100vw` with auto versus always-present scrollbars, container-unit bases inside scroll containers, and `scrollbar-gutter` behavior.
- **Re-test font metrics:** `ch`/`ex` values depend on installed fonts, weight, fallback, and webfont loading; do not reuse the Arial/Georgia numbers as universal constants.
- **Re-test query-context units:** `rem` in media versus container queries, `em` in container queries, and `cqmin`/`cqmax` with ineligible axes.
- **Re-test invalid-at-computed-value-time behavior:** wrong-typed custom properties, undefined dashed functions, defaults on invalid arguments, and registered `@property` values in current engines.
- **Recheck newer syntax before promoting it:** `clamp(none, …)`, typed division, relative color syntax, and `@function` may gain support or change details.
- **Update only dated claims:** keep the semantic explanations unless a spec change or new browser behavior contradicts them.
