# D04 · §7 Fluid sizing and intrinsic layout — 9

### Concepts

1. `LAY.07.01` — **clamp for type** `[P0]`
2. `LAY.07.02` — **clamp for space** `[P1]`
3. `LAY.07.03` — **Fluid gutters** `[P1]`
4. `LAY.07.04` — **Measure and line length** `[P0]`
5. `LAY.07.05` — **Intrinsic grid** `[P1]`
6. `LAY.07.06` — **Flex-basis percentages with gap** `[P1]`
7. `LAY.07.07` — **Aspect-ratio grids** `[P1]`
8. `LAY.07.08` — **Density scaling** `[P2]`
9. `LAY.07.09` — **Fluid limits** `[P1]`

### Quick Reference

- `LAY.07.01` **clamp for type** [P0] · Why: fluid type stays readable across widths without breakpoints while still honoring user zoom. Apply: use `rem` minimum and maximum bounds with a preferred value combining `rem` and a viewport/container unit such as `clamp(1.75rem, 1.2rem + 2vi, 3rem)`; never use pure `vw` for font size, and keep the maximum no more than 2.5 times the minimum so 200% browser text zoom (WCAG 1.4.4) still enlarges text; use `cqi` for component-relative type. Fails: pure `vw` text that does not grow with browser zoom, or a maximum far above the minimum that prevents reliable 200% text resizing.
- `LAY.07.02` **clamp for space** [P1] · Why: section rhythm scales with the viewport without becoming cramped or oversized. Apply: combine `rem` with a viewport unit inside bounded `clamp()`, for example `padding-block: clamp(2rem, 1rem + 4vw, 5rem)`, or use `cqi` when spacing should follow a container. Fails: fixed 120px section padding on a tablet, or pure-`vw` spacing that ignores root font-size and zoom preferences.
- `LAY.07.03` **Fluid gutters** [P1] · Why: edge spacing should shrink on narrow screens and expand smoothly on wide ones. Apply: `padding-inline: clamp(1rem, 0.5rem + 3vi, 2.5rem)` so the `rem` minimum protects 320px reflow, the logical `vi` unit follows writing mode, and the maximum stays within 2.5 times the minimum. Fails: fixed `3rem` gutters consuming most of a 320px screen, or unbounded viewport-based gutters wider than the content.
- `LAY.07.04` **Measure and line length** [P0] · Why: a comfortable 45–75 character line length improves readability on wide screens. Apply: `max-width: min(100% - 2rem, 65ch)` or `inline-size: min(100%, 65ch)` on prose; remember `1ch` is the advance width of the `"0"` glyph in the current font, so `65ch` varies by typeface, and `min()` accepts `100% - 2rem` directly without an extra `calc()`; use a smaller measure for captions. Fails: full-width paragraphs on a 1920px monitor, or a fixed `width: 65ch` overflowing narrow screens.
- `LAY.07.05` **Intrinsic grid** [P1] · Why: a complete responsive card grid without media queries or container queries. Apply: `grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr))`; `min()` works directly without `calc()`, `auto-fit` collapses empty tracks while `auto-fill` preserves them, and `min(100%, 20rem)` prevents overflow when the container is narrower than 20rem. Fails: overflow on a 320px screen from a fixed `20rem` minimum, or unconstrained `max-content` sizing causing horizontal scroll (`fit-content` clamps between `min-content` and `max-content` based on available space).
- `LAY.07.06` **Flex-basis percentages with gap** [P1] · Why: percentage bases ignore gaps, so equal thirds plus gaps overflow or wrap. Apply: subtract all gaps before dividing (3 columns need 2 gaps), for example `flex: 1 1 calc((100% - 2 * var(--gap, 1rem)) / 3)`, with `flex-wrap: wrap` and `box-sizing: border-box`; spaces around `+` and `-` are required in `calc()`, while `*` and `/` do not require them; or prefer `grid-template-columns: repeat(3, minmax(0, 1fr))` with `gap`. Fails: `flex-basis: 33.33%` plus gaps wrapping the third item, or an undefined `--gap` invalidating the calculation.
- `LAY.07.07` **Aspect-ratio grids** [P1] · Why: consistent media boxes without fixed heights or layout shift. Apply: set `aspect-ratio` on a block/grid wrapper with only one dimension explicit, since setting both `width` and `height` ignores `aspect-ratio` and non-replaced inline elements ignore it until given a block, inline-block, grid, or flex display; fill it with `width: 100%; height: 100%; object-fit: cover`, and handle overflow with `overflow: hidden` or `overflow: auto` plus `min-height: 0` on grid/flex items (and `max-height: 100%` on oversized children). Fails: content stretching the box beyond its ratio, or mixed image heights breaking the grid rhythm.
- `LAY.07.08` **Density scaling** [P2] · Why: the same component can serve spacious marketing pages and dense admin interfaces. Apply: expose a unitless `--density` multiplier consumed in `calc()` with a fallback (for example `padding: calc(var(--density, 1) * 1rem)`), or switch spacing tokens with a size query or `@container style(--density: compact)` layered over base styles; respect readable text and keep targets at least 24 by 24 CSS pixels (or the WCAG 2.2 spacing exception). Fails: a `--density` token nothing consumes, compact mode shrinking targets below 24px, or fixed 64px rows wasting space in a dense admin table.
- `LAY.07.09` **Fluid limits** [P1] · Why: unbounded fluid values become absurd on very wide screens and can break zoom scaling. Apply: bound every fluid value with `rem` minimum and maximum, keep text maximum no more than 2.5 times its minimum with a preferred `rem + vw`/`vi`/`cqi` expression, and cap the layout container with `max-inline-size: min(100% - 2rem, 80rem)` plus auto inline margins. Fails: raw `vw` creating oversized headings or 24px body text on a 4K monitor, or prose spanning the full 3840px width.

### §7 Reference Article — Fluid sizing and intrinsic layout

> **Scope.** This part of Section 7 covers all nine concepts, `LAY.07.01` through `LAY.07.09`: how CSS math functions, intrinsic and extrinsic sizing, viewport units, and aspect-ratio constraints let type, spacing, gutters, grids, and media scale smoothly without a breakpoint for every width. Concepts 1 through 5 build the core toolkit with bounded fluid typography, fluid spacing and gutters, readable `ch` measures, and intrinsic grids, while concepts 6 through 9 extend it to gap-aware flex bases, aspect-ratio media boxes, density scaling, and safety limits for very large screens and user zoom.

### How the Concepts Fit Together

1. **Understand where a size comes from.** Intrinsic sizing comes from the content itself, such as the `min-content` and `max-content` widths of text or images; extrinsic sizing comes from outside the element, such as a parent grid track, the viewport, or an explicit length. Intrinsic values let content fit naturally, while extrinsic limits cap the layout and keep it inside the available space.
2. **Apply CSS math functions with correct syntax.** Use `min()`, `max()`, and `clamp()` to create bounded values: `clamp(min, preferred, max)` keeps the preferred expression unless a bound wins. These functions accept arithmetic expressions directly without an extra `calc()`, while any `calc()` containing `+` or `-` requires spaces around those operators.
3. **Bound fluid typography and spacing.** Fluid type combines `rem` with a viewport unit (a length unit measured against the browser viewport, such as `vw` or logical `vi`) or with a container unit such as `cqi`. A pure viewport preferred value does not grow reliably under browser zoom, so mix in `rem`, keep the maximum no more than 2.5 times the minimum for text, and test WCAG 1.4.4 text resizing at 200 percent. Fluid spacing and gutters use logical properties and `vi` with a `rem` minimum so content still reflows at 320 CSS pixels (WCAG 1.4.10).
4. **Cap line length by the font.** The `ch` unit is the advance width of the `"0"` glyph in the current font, so it scales with font size and typeface. Pair it with a viewport safety cap such as `max-width: min(100% - 2rem, 65ch)` so prose keeps its readable 45–75 character measure without overflowing narrow screens.
5. **Let grids and media adapt intrinsically.** Use `repeat(auto-fit, minmax(min(100%, 20rem), 1fr))` so card columns fit the available width and never exceed it; use gap-aware calculations or CSS Grid for equal flex columns, and aspect-ratio wrappers with `object-fit: cover` for replaced elements (images, video, and other embedded content with their own intrinsic dimensions). Remember that `max-content` and fixed widths can overflow when unconstrained, and that explicit dimensions can override `aspect-ratio`.
6. **Scale by context and cap the extremes.** Use density tokens or container style queries to vary spacing between marketing and admin contexts without shrinking targets below 24 by 24 CSS pixels, and bound every fluid value plus the overall container width so very large screens do not produce oversized text or unreadably long lines.

**Useful distinctions:**

- **Intrinsic versus extrinsic sizing:** intrinsic size comes from content (`min-content`, `max-content`, `auto`), while extrinsic size comes from the parent, viewport, or an explicit length.
- **Physical versus logical viewport units:** `vw` and `vh` always measure physical width and height, while `vi` and `vb` measure the inline and block axes and swap meaning in vertical writing modes.
- **Intrinsic keywords:** `min-content` is the smallest size without overflow, `max-content` is the ideal width with no soft wrapping, and `fit-content` clamps between them according to the available space.
- **`ch`, `rem`, and viewport units:** `ch` measures the `"0"` glyph of the current font, `rem` measures the root font size, and viewport units measure the window, so each answers a different sizing question.
- **Continuous versus stepped layout:** `clamp()` produces continuous fluid scaling, while media and container queries create deliberate stepped changes; use fixed tokens for small internal spacing that should not drift with the viewport.

---

### Concept 1 · LAY.07.01 — Fluid Typography with clamp() [P0]

> **In one line:** `clamp()` lets headings scale smoothly between a readable minimum and a sensible maximum while still responding to user zoom.

**What it is.** Fluid typography uses CSS math functions, usually `clamp(min, preferred, max)`, to compute font sizes that grow with the viewport and then stop at defined bounds. The minimum and maximum are written in `rem` so they follow the user’s root font size, while the preferred value combines `rem` with a viewport unit such as `vi` or `vw`, or with a container unit such as `cqi`. This creates a bounded value: the browser uses the preferred expression until it falls below the minimum or rises above the maximum.

**Why it matters.** Fixed font sizes either look cramped on smaller screens or force a series of breakpoints to step headings up as space increases. Unbounded viewport sizing looks clever on one monitor but produces tiny text on phones and giant text on ultrawide displays. Fluid typography sits between those extremes, and pairing `rem` with viewport units keeps the text usable for people who zoom the page: viewport units alone do not increase rendered text size under browser zoom, so WCAG 1.4.4 text resizing at 200 percent depends on the `rem` components and on keeping the maximum no more than 2.5 times the minimum.

**What it does.**

| Function | Behavior | Example |
| --- | --- | --- |
| `calc()` | Evaluates arithmetic with mixed units; `+` and `-` require spaces on both sides | `calc(100% - 2rem)` |
| `min()` | Returns the smallest argument and accepts arithmetic without an extra `calc()` | `min(100% - 2rem, 65ch)` |
| `max()` | Returns the largest argument and accepts arithmetic directly | `max(1rem, 2cqi)` |
| `clamp()` | Returns a bounded value equivalent to `max(min, min(preferred, max))`; if `min` exceeds `max`, the minimum wins | `clamp(1.75rem, 1.2rem + 2vi, 3rem)` |

- **Use `rem` for both bounds:** minimum and maximum sizes written in `rem` respect the root font size and browser text settings instead of freezing sizes in pixels.
- **Mix `rem` into the preferred value:** write `1.2rem + 2vi` rather than a bare `2vi`, because the viewport unit contributes the fluid growth while the `rem` term keeps zoom behavior predictable.
- **Keep the maximum at most 2.5 times the minimum for text:** for example, `1.75rem` to `3rem` has a ratio of about 1.71, which leaves enough headroom for the clamp to reach 200 percent text resizing under WCAG 1.4.4.
- **Prefer logical or container units when appropriate:** `vi` follows the inline viewport axis, and `cqi` measures the component’s container, so a reusable card heading can scale with its slot rather than the browser window.

**How it works.**

1. The browser evaluates the preferred expression first, resolving `rem` against the root font size and `vi` against one percent of the viewport’s inline size.
2. It compares that result with the minimum and maximum bounds using the same logic as `max(min, min(preferred, max))`.
3. If the preferred value is below the minimum, the minimum applies; if above the maximum, the maximum applies; otherwise the computed preferred value is used, giving smooth scaling between the bounds.

```css
/* Fluid heading: rem bounds keep zoom working */
h1 {
  font-size: clamp(1.75rem, 1.2rem + 2vi, 3rem);
}
```

**How it helps (Real-world use).**

- Page titles and section headings scale gently from a readable mobile size to a strong desktop size without three or four typography breakpoints.
- Article ledes and pull quotes can use a slightly wider clamp than body copy, giving visual hierarchy while still respecting zoom and small screens.
- Component headings inside a card can use `clamp(1.125rem, 1rem + 1cqi, 1.5rem)` so the title grows with the card slot instead of the window.

**Common pitfalls.**

- **Wrong:** `font-size: clamp(1rem, 4vw, 4rem)` → **Why it breaks:** the preferred value is pure viewport width, so text does not reliably grow under browser zoom, and a 4-times maximum-to-minimum ratio reduces zoom headroom for WCAG 1.4.4 → **Right fix:** Combine `rem` with the viewport unit, for example `clamp(1.75rem, 1.2rem + 2vi, 3rem)`, and keep the maximum no more than 2.5 times the minimum.
- **Wrong:** `clamp(1.5rem, 1rem + 2vw, 1.25rem)` where the minimum is larger than the maximum → **Why it breaks:** CSS resolves `clamp()` with the minimum winning, so the size is stuck at `1.5rem` instead of scaling → **Right fix:** Ensure the minimum is less than or equal to the maximum and test the computed values at narrow and wide widths.
- **Wrong:** Setting `font-size: 4vw` with no bounds → **Why it breaks:** text becomes tiny on a 320px phone, enormous on a 4K monitor, and does not respond properly to browser zoom → **Right fix:** Wrap the fluid calculation in `clamp()` with `rem` bounds and a preferred value that includes `rem`.

---

### Concept 2 · LAY.07.02 — Fluid Spacing with clamp() [P1]

> **In one line:** `clamp()` keeps section padding and major gaps proportional to the viewport while preventing them from becoming too small on phones or too large on desktops.

**What it is.** Fluid spacing applies the same bounded-value idea from typography to padding, margins, and large layout gaps. A typical declaration uses a `rem` minimum, a preferred value blending `rem` and a viewport unit, and a `rem` maximum, such as `clamp(2rem, 1rem + 4vw, 5rem)`. This lets a section’s vertical rhythm grow as the screen widens without letting a 768px tablet receive the same 120px padding intended for a wide desktop layout.

**Why it matters.** Spacing set only in fixed pixels or `rem` either feels suffocating on small screens or leaves large screens looking sparse, while spacing set only in viewport units ignores the user’s font settings and changes too aggressively as the window resizes. A bounded preferred value scales smoothly in between, and a `rem` minimum preserves usable room for content on narrow screens. Spacing does not have the same strict WCAG ratio rule as text, but keeping the preferred expression tied to `rem` and bounding the maximum keeps zoom and reflow predictable.

**What it does.**

- **Bound section rhythm with `rem` and a viewport unit:** use `padding-block: clamp(2rem, 1rem + 4vw, 5rem)` so padding stays between `2rem` and `5rem` while the middle value changes with viewport width.
- **Choose the right unit for the spacing scale:** use `rem` for page-level rhythm tied to the root font size, `em` for spacing that should follow a component’s font size, and `cqi` inside a container query when spacing should scale with a component slot rather than the window.
- **Use logical properties for direction-aware spacing:** `padding-block`, `padding-inline`, `margin-block`, and `gap` map to the writing mode automatically, avoiding separate physical top/bottom or left/right declarations.
- **Keep small internal spacing on tokens:** reserve fluid clamps for large layout rhythm such as section padding and hero margins; small component gaps are usually clearer and more predictable as fixed `rem` tokens.

**How it works.**

1. The browser resolves the preferred expression, adding the `rem` term to the viewport-based term so spacing still changes with user font settings while scaling with the window.
2. It compares the result against the `rem` minimum and maximum, selecting the nearest bound when the preferred value falls outside.
3. Because the property uses a logical name such as `padding-block`, the computed space is applied to the block axis for the element’s writing mode.

```css
/* Section rhythm scales gently between 2rem and 5rem */
.section {
  padding-block: clamp(2rem, 1rem + 4vw, 5rem);
}
```

**How it helps (Real-world use).**

- Landing page sections tighten their vertical padding on mobile and breathe more on desktop without separate media queries for every breakpoint.
- Modal dialog bodies can use a fluid inline and block padding so the dialog feels compact on a phone and generous on a laptop while keeping edges clear of the viewport.
- Marketing feature grids can scale the main row and column gaps with the page while smaller icon-to-label gaps remain fixed `rem` tokens.

**Common pitfalls.**

- **Wrong:** `padding-block: clamp(2rem, 5vw, 6rem)` with a pure viewport preferred value → **Why it breaks:** spacing ignores root font size and zoom until a bound is hit, and the 3-times ratio is wider than the accessible text and rhythm guidelines recommend → **Right fix:** Incorporate `rem` in the preferred value, for example `clamp(2rem, 1rem + 4vw, 5rem)`, keeping the maximum around 2.5 times or less of the minimum.
- **Wrong:** Leaving a fixed `120px` section padding on all screens → **Why it breaks:** it consumes far too much vertical room on a 768px tablet and forces content to scroll unnecessarily → **Right fix:** Bound the value with `clamp()` so it shrinks smoothly on tablets and phones.
- **Wrong:** Using `2vw` for a gap inside a narrow card → **Why it breaks:** the gap follows the browser window, so the card looks sparse in a wide window even when its own slot is narrow → **Right fix:** Use a `rem` token or a container-relative unit such as `cqi` with a bounded clamp when spacing should follow the card.

---

### Concept 3 · LAY.07.03 — Fluid Gutters and Logical Viewport Units [P1]

> **In one line:** Fluid gutters use `clamp()` with `padding-inline` and the logical viewport unit `vi` so page edge spacing shrinks on phones and grows smoothly on larger screens.

**What it is.** Gutters are the inline padding between the viewport or page edge and the content, usually applied to a page shell with `padding-inline`. Pairing `padding-inline` with `vi`, the viewport unit representing one percent of the inline-axis size, follows the writing mode: `vi` equals `vw` in horizontal writing modes and behaves like `vh` in vertical writing modes. A clamp such as `clamp(1rem, 0.5rem + 3vi, 2.5rem)` keeps a `1rem` minimum on narrow phones, a smooth middle range, and a `2.5rem` cap on wide displays.

**Why it matters.** Fixed gutters like `padding-inline: 3rem` consume 96px of a 320px screen, leaving only 224px for text and increasing the risk of cramped lines or horizontal overflow; zero gutters on mobile let text touch the screen edges. Fluid gutters solve both problems by shrinking to a safe minimum on small screens and expanding only until they reach a comfortable maximum. WCAG 1.4.10 reflow expects vertical content to fit at 320 CSS pixels without two-dimensional scrolling, which makes a defensible `rem` gutter minimum especially important.

**What it does.**

- **Protect small screens with a `rem` minimum:** `clamp(1rem, 0.5rem + 3vi, 2.5rem)` never drops below `1rem`, preserving 288px of content width inside a 320px viewport.
- **Use `vi` with `padding-inline`:** the logical property and logical viewport unit follow the writing mode together, so the gutter stays on the inline edges even when text runs vertically.
- **Bridge into intrinsic sizing with `min()` and `max()`:** `min()` picks the smaller of its arguments and `max()` the larger; for example, `inline-size: min(100% - 2rem, 80rem)` caps a centered container without needing `calc()`, because math functions accept the subtraction directly.
- **Pair gutters with a centered content cap:** apply the fluid gutter to the page shell and constrain the inner content with `max-inline-size` and `margin-inline: auto` so large displays get whitespace without line lengths growing indefinitely.

**How it works.**

1. The browser resolves `vi` against the viewport’s inline size, which is width in horizontal writing modes and height in vertical writing modes.
2. It adds the `rem` term to the viewport term, evaluates the clamp bounds candidate by candidate, and chooses the final gutter between `1rem` and `2.5rem`.
3. Because the declaration uses `padding-inline`, the computed gutter applies to the inline start and end edges according to the element’s writing mode and direction.

```css
/* Gutters shrink on phones and stop growing on desktops */
.page-shell {
  padding-inline: clamp(1rem, 0.5rem + 3vi, 2.5rem);
}
.page-shell > .content {
  max-inline-size: min(100%, 80rem);
  margin-inline: auto;
}
```

**How it helps (Real-world use).**

- A site shell keeps content comfortably inset from phone edges at 16px and expands to a 40px gutter on wide desktop screens without separate padding breakpoints.
- A marketing hero can use a slightly larger clamp than body sections so the hero copy feels spacious while shared page containers stay consistent.
- A dashboard layout can cap its main content area with `min(100%, 90rem)` while its outer nav uses the same fluid gutter token for aligned edges.

**Common pitfalls.**

- **Wrong:** `padding-inline: 3rem` on all viewports → **Why it breaks:** 96px of fixed gutters consumes nearly a third of a 320px screen, squeezing content and causing overflow or awkward wrapping → **Right fix:** Use `padding-inline: clamp(1rem, 0.5rem + 3vi, 2.5rem)` so the minimum protects narrow screens and the maximum caps wide ones.
- **Wrong:** `padding-inline: 4vw` with no clamp → **Why it breaks:** gutters become too small on phones and too large on ultra-wide monitors, and spacing ignores zoom because the preferred value is pure viewport width → **Right fix:** Bound the value with `rem` minimum and maximum and include `rem` in the preferred expression.
- **Wrong:** Combining physical `padding-left` and `padding-right` with `vw` in a multilingual or vertical-writing layout → **Why it breaks:** physical sides and physical viewport units can disagree with the inline direction when writing mode or direction changes → **Right fix:** Use `padding-inline` with `vi` so the property and unit both follow the inline axis.

---

### Concept 4 · LAY.07.04 — Readable Line Length with ch and min() [P0]

> **In one line:** Cap prose with `max-width: min(100% - 2rem, 65ch)` so lines stay in the readable 45–75 character range without overflowing narrow screens.

**What it is.** Measure is the length of a line of text, and `ch` is a CSS unit equal to the advance width of the `"0"` glyph in the element’s current font, meaning the horizontal space that glyph occupies before the next character begins. A cap such as `65ch` keeps body text near the commonly recommended 45–75 character range while scaling with the font size and typeface. Wrapping that cap in `min(100% - 2rem, 65ch)` makes the measure shrink to the available width on small containers while still applying `65ch` on large ones.

**Why it matters.** On a 1920px or wider monitor, an unconstrained paragraph can run 150 characters or more per line, making it hard for the eye to find the start of the next line and increasing reading effort. At the same time, setting `width: 65ch` unguarded can overflow a 320px phone or a narrow grid column because the font-based cap does not know about the container width. Pairing `ch` with `min()` and a viewport or container safety limit gives readable line lengths on large screens without horizontal scrolling on small ones. Because `ch` is derived from the `"0"` glyph rather than an average character width, the real character count varies by typeface, so 45–75 characters is a design target rather than an exact guarantee.

**What it does.**

- **Apply a capped measure to prose:** use `max-width: min(100% - 2rem, 65ch)` or `inline-size: min(100% - 2rem, 65ch)`, where the `min()` expression is evaluated directly without an extra `calc()`.
- **Adjust the cap for text role:** body copy usually works around `60ch` to `70ch`, while captions, sidebars, and narrow callouts can use a smaller cap such as `45ch` to `55ch`.
- **Account for padding in the subtraction:** `100% - 2rem` reserves one `rem` on each side for gutters when the prose sits directly inside a full-width container; if the parent already provides padding, `min(100%, 65ch)` is sufficient.
- **Use a unitless `line-height` with the cap:** a value around `1.5` to `1.6` gives comfortable line spacing that scales with whichever font size the measure resolves against, unlike fixed pixel line heights.

**How it works.**

1. The browser measures the advance width of the `"0"` glyph in the element’s current font and font size, then multiplies it by 65 to resolve `65ch`.
2. It evaluates `100% - 2rem` against the containing block’s inline size and subtracts the gutter allowance.
3. `min()` chooses the smaller value, so the element uses `65ch` when the container is wide and drops to the available width when the container, and its gutters, are narrower than 65 characters.

```css
/* Keep prose readable without overflowing narrow screens */
.prose {
  max-width: min(100% - 2rem, 65ch);
  margin-inline: auto;
}
```

**How it helps (Real-world use).**

- Long-form documentation and article bodies keep lines near 65 characters on wide monitors while shrinking cleanly inside a phone viewport.
- A narrow sidebar or callout can use a smaller cap such as `max-width: min(100%, 50ch)` so short supporting text stays scannable.
- Centered opt-in forms and newsletter descriptions can share the same measure pattern, keeping headings and paragraphs aligned to a readable column inside a full-width page.

**Common pitfalls.**

- **Wrong:** `width: 65ch` on a prose block with no safety cap → **Why it breaks:** when the container is narrower than 65 characters, such as a 320px phone or narrow grid column, the fixed width can overflow and create horizontal scrolling → **Right fix:** Use `max-width: min(100% - 2rem, 65ch)` or `inline-size: min(100%, 65ch)` so the cap always respects the available space.
- **Wrong:** Treating `65ch` as exactly 65 characters in every font → **Why it breaks:** `ch` is the advance width of the `"0"` glyph in the current font, so proportional typefaces can fit noticeably more or fewer characters in `65ch` → **Right fix:** Treat `45ch–75ch` as an approximate design range, check the actual typeface in the browser, and adjust the cap if lines look too long or too short.
- **Wrong:** Setting the measure with a fixed pixel width or a percentage such as `width: 70vw` → **Why it breaks:** pixel measures ignore user font-size changes, while viewport percentages tie line length to the window instead of the text size, producing too few characters in a wide font or too many in a small one → **Right fix:** Base the measure on `ch` or `rem`, cap it with `min(100%, value)`, and test at large widths and at 320 CSS pixels.

---

### Concept 5 · LAY.07.05 — Intrinsic Grids with minmax() and min() [P1]

> **In one line:** `repeat(auto-fit, minmax(min(100%, 20rem), 1fr))` builds a responsive card grid that adapts to the available width without media queries or horizontal overflow.

**What it is.** An intrinsic grid sizes its columns from content-aware or available-space rules rather than a fixed column count at each breakpoint. The pattern `grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr))` creates as many columns as fit, each at least `20rem` wide when space allows and at least `100%` when the container is narrower than `20rem`, with extra space shared through `1fr` (one fraction of the remaining free space). Here `minmax(min, max)` sets the smallest and largest track size, and `min(100%, 20rem)` is a math function that directly chooses the smaller of the full container width and `20rem` without needing `calc()`.

**Why it matters.** A fixed three-column grid squeezes cards into unusable slivers on a 320px phone, while a list of media queries adds ceremony and still misses intermediate widths. The auto-fit intrinsic pattern lets the grid choose one, two, three, or more columns based on the actual container width. The `min(100%, 20rem)` floor is the safety detail that prevents horizontal overflow: below `20rem` of available space, the track minimum becomes `100%` instead of forcing a `20rem` track that is wider than its container. Intrinsic keywords also explain how content-driven sizing works: `min-content` is the smallest size an element can take without overflowing its content, `max-content` is the size it would take if content never soft-wrapped, and `fit-content` clamps between them according to the available space.

**What it does.**

- **Create as many columns as fit:** `repeat(auto-fit, minmax(min(100%, 20rem), 1fr))` repeats tracks automatically and lets `1fr` share remaining space among the placed columns.
- **Prevent narrow-container overflow:** `min(100%, 20rem)` chooses `20rem` when there is room and `100%` when the container is smaller than `20rem`, so the grid stays within its parent on 320px screens.
- **Choose `auto-fit` or `auto-fill` deliberately:** `auto-fit` collapses empty repeated tracks so existing cards stretch across the row, while `auto-fill` keeps empty tracks and preserves the column rhythm even with only one or two items.
- **Use intrinsic keywords with their limits in mind:** `min-content` avoids overflow by breaking where possible, `max-content` can cause horizontal scrolling if a track or box is not constrained, and `fit-content` behaves like `min(max-content, max(min-content, available-space))`.

| Intrinsic keyword | Meaning | Common caution |
| --- | --- | --- |
| `min-content` | Smallest size without overflowing content, such as the width of the longest unbreakable word | Can still overflow if a single word or replaced element is wider than the container |
| `max-content` | Ideal size with no soft wrapping | Unconstrained use can force horizontal scroll on narrow screens and wide grids |
| `fit-content` | clamps between `min-content` and `max-content` based on available space, using `min(max-content, max(min-content, available-space))` | With a length argument (`fit-content(20rem)`), it acts as a track maximum; the keyword form fits the box to its content within the container |

**How it works.**

1. The grid layout subtracts gaps from the container’s inline size and calculates how many `minmax(min(100%, 20rem), 1fr)` tracks can fit at their minimum sizes.
2. For a container narrower than `20rem`, `min(100%, 20rem)` resolves to `100%`, so the auto-repeat count is one and that single track fits without overflow.
3. For wider containers, the minimum is `20rem`, `auto-fit` generates the fitting tracks, and the flexible `1fr` maxima divide any leftover space while collapsing empty tracks.

```css
/* Responsive cards with no media queries */
.card-grid {
  display: grid;
  gap: 1rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr));
}
```

**How it helps (Real-world use).**

- Product, article, or pricing card grids rearrange from one column on a phone to two on a tablet and three or more on desktop without writing breakpoints.
- Dashboard widget tiles can use the same pattern with a `min(100%, 18rem)` floor and `1fr` maximum to fill available panel space while adapting as the sidebar opens and closes.
- Documentation “next steps” link cards and blog tag lists can use `auto-fill` instead of `auto-fit` when the column rhythm should stay predictable even with only a few items.

**Common pitfalls.**

- **Wrong:** `repeat(auto-fit, minmax(20rem, 1fr))` without wrapping the minimum in `min(100%, 20rem)` → **Why it breaks:** on containers narrower than `20rem`, a `20rem` minimum track is wider than its parent and causes horizontal overflow → **Right fix:** Use `minmax(min(100%, 20rem), 1fr)` so the track floor is never wider than the available container.
- **Wrong:** Using `repeat(3, 1fr)` for card lists and adding media queries to reduce the count → **Why it breaks:** the grid stays three cramped columns on small screens and needs extra breakpoints for every intermediate width → **Right fix:** Use intrinsic `auto-fit` with a `minmax()` floor so the column count responds to actual space automatically.
- **Wrong:** Placing `max-content` on a grid track or long text column without a cap → **Why it breaks:** `max-content` sizes to the unwrapped content width and can push the grid wider than its container, creating horizontal scrolling → **Right fix:** Use `minmax(0, 1fr)` for flexible tracks that may truncate or wrap, and use `fit-content` or `min(100%, max-content)` when content should stay compact within available space.

---

### Concept 6 · LAY.07.06 — Gap-Aware Flex Bases with calc() [P1]

> **In one line:** When flex items need equal columns with gaps, subtract the total gap space inside `calc()` before dividing, or let CSS Grid handle gaps for you.

**What it is.** A percentage `flex-basis` is measured against the flex container’s inner main size, and it does not account for the gaps placed between items. The gap-aware pattern subtracts all gaps from `100%` first, then divides the remaining space by the number of columns: `calc((100% - (columns - 1) * gap) / columns)`. This is useful when a row must stay flex-based, while CSS Grid is usually the clearer choice for true equal-column layouts.

**Why it matters.** Setting three items to `flex-basis: 33.33%` plus a `1rem` gap makes their combined size exceed `100%`, so the third item wraps onto a new line or the row overflows when wrapping is disabled. The mistake becomes worse when the gap token changes, because every hard-coded percentage is now wrong. Subtracting gaps with `calc()` makes the relationship explicit and keeps the row stable. CSS Grid solves the same problem natively with `repeat(3, minmax(0, 1fr))` and `gap`, which is why it is often the better default for equal columns.

**What it does.**

- **Subtract every gap before dividing:** for three columns, subtract two gaps: `calc((100% - 2 * var(--gap, 1rem)) / 3)`. More generally, use `(columns - 1)` gaps rather than always assuming two.
- **Respect `calc()` syntax:** spaces are required around `+` and `-`, as in `100% - 2rem`. Spaces around `*` and `/` are optional, though adding them keeps the formula easier to read.
- **Always give `var()` a fallback or a guaranteed token:** if `--gap` is undefined, `var(--gap, 1rem)` falls back cleanly and prevents the whole `flex` declaration from becoming invalid.
- **Choose flex or grid deliberately:** `flex: 1 1` with a `calc()` basis allows growth to absorb small leftover space, while `box-sizing: border-box` keeps item padding and borders inside the basis. CSS Grid avoids gap math and gives stronger row alignment across items.

| Situation | Flex with `calc()` | CSS Grid |
| --- | --- | --- |
| Three equal items with gaps | `flex: 1 1 calc((100% - 2 * var(--gap, 1rem)) / 3)` | `grid-template-columns: repeat(3, minmax(0, 1fr))` |
| Gap token changes later | Update the formula’s gap term and test widths | Gap updates automatically; tracks resize themselves |
| Responsive column count | Requires wrapping, media queries, or container queries | `repeat(auto-fit, minmax(min(100%, 20rem), 1fr))` handles it intrinsically |

**How it works.**

1. Each item’s percentage basis resolves against the flex container’s inner main size, without first subtracting gaps.
2. The browser places items on a line and adds the gap between neighbors. If the combined bases and gaps exceed the available space, wrapping or shrinking behavior decides what happens next.
3. A gap-aware basis starts from `100% - total gaps`, so the items’ bases plus the gaps add up to the container width before growth or rounding.
4. Subpixel rounding can still create surprises at some widths; using `flex: 1 1` lets positive free space be absorbed, and testing or switching to CSS Grid avoids fragile wrap behavior.

```css
/* Three gap-aware columns that wrap cleanly */
.row {
  display: flex;
  flex-wrap: wrap;
  gap: var(--gap, 1rem);
}
.row > * {
  flex: 1 1 calc((100% - 2 * var(--gap, 1rem)) / 3);
  min-inline-size: 0;
}
```

**How it helps (Real-world use).**

- Action bars with three equal buttons keep consistent spacing on narrow screens instead of dropping the last button to a new line unexpectedly.
- Summary cards in a legacy flex layout can share equal widths with a single gap token, making spacing easier to maintain.
- Form footer rows can align equal-width secondary actions with a fallback gap while keeping flex-specific alignment or ordering behavior.

**Common pitfalls.**

- **Wrong:** `flex-basis: 33.33%` with `gap: 1rem` → **Why it breaks:** three bases already fill the row before any gap is added, so the items exceed the container and wrap or overflow → **Right fix:** Use `calc((100% - 2 * var(--gap, 1rem)) / 3)` or switch to `grid-template-columns: repeat(3, minmax(0, 1fr))`.
- **Wrong:** `calc(100%-2rem)` → **Why it breaks:** `calc()` requires spaces around `-`, so the browser rejects the declaration → **Right fix:** Write `calc(100% - 2rem)`, and keep spaces around every `+` and `-` operator.
- **Wrong:** `calc((100% - 2 * var(--gap)) / 3)` when `--gap` may be unset → **Why it breaks:** an undefined custom property without a fallback invalidates the calculation and the `flex` declaration → **Right fix:** Use `var(--gap, 1rem)` and define the gap token on a shared ancestor.

---

### Concept 7 · LAY.07.07 — Aspect-Ratio Media Grids [P1]

> **In one line:** Put `aspect-ratio` on a block-level wrapper with only one explicit dimension, then fill it with `object-fit: cover` and handle overflow so content cannot stretch the box out of shape.

**What it is.** The `aspect-ratio` property expresses a preferred width-to-height ratio, such as `16 / 9` or `1 / 1`, so the browser can reserve space before media loads or keep cards visually consistent. It is most reliable on a block or grid wrapper whose width is determined by the layout while its height stays `auto`. A grid of media cards can then reserve a consistent ratio for images, videos, and embedded frames, and crop replaced content with `object-fit: cover`.

**Why it matters.** Images and videos without reserved dimensions cause layout shifts when they load, while mixed image sizes make cards look uneven and hard to scan. `aspect-ratio` removes the need for JavaScript dimension calculations or fixed pixel heights, but it only works as expected when its rules are respected. Setting both dimensions, applying it to a plain inline element, or letting overflowing content expand an automatic height are common reasons a carefully planned ratio grid still breaks.

**What it does.**

- **Set the ratio on an auto dimension:** a wrapper with `width` from its grid track and `height: auto` can use `aspect-ratio: 16 / 9`, allowing the browser to derive height from width.
- **Respect explicit dimensions:** when both `width` and `height` are explicitly set, `aspect-ratio` is ignored because no dimension is left to derive from the ratio.
- **Use it on block-level or replaced boxes:** non-replaced inline boxes such as a plain `<span>` ignore `aspect-ratio`; give them `display: block`, `inline-block`, `grid`, or `flex` as appropriate.
- **Contain flowing content carefully:** overflow content can still stretch a grid or flex item beyond its preferred ratio. Use `min-height: 0` with `overflow: auto` for scrollable content, or `overflow: hidden` for media wrappers where clipping is intended. Use `object-fit: cover` with `width: 100%; height: 100%` on the image itself.

| Situation | What happens | Correct approach |
| --- | --- | --- |
| Explicit `width` and `height` on the box | `aspect-ratio` is ignored | Set only one dimension explicitly or place the ratio on a wrapper |
| Plain `<span>` with inline display | Non-replaced inline box ignores the ratio | Change its display to `block`, `inline-block`, `grid`, or `flex` |
| Long text inside a ratio box in grid or flex | Automatic minimum size lets content stretch the box | Use `min-height: 0` plus `overflow: auto` or `hidden` |
| Image inside a ratio wrapper | Image may letterbox, stretch, or overflow | Fill it with `width: 100%; height: 100%; object-fit: cover` |

**How it works.**

1. When at least one axis is automatic, the browser uses the preferred ratio to compute the other axis: a known width derives height, and a known height derives width.
2. For grid and flex items, the automatic minimum size in the block axis can prevent a box from becoming smaller than its content. Setting `min-height: 0` or a non-visible overflow value removes that lower bound so the ratio can hold.
3. Replaced elements such as images and videos have their own intrinsic ratio and dimensions. A ratio wrapper creates a predictable frame, and `object-fit: cover` decides how the replaced content fills it.
4. For text-heavy cards, ratio the media area only and let the card grow with its body copy; forcing an entire text card into a fixed ratio usually creates clipping or squeezed layouts.

```css
/* Reserve a 16:9 media box before the image loads */
.media {
  aspect-ratio: 16 / 9;
  overflow: hidden;        /* keep oversized media inside */
}
.media > img {
  width: 100%; height: 100%;
  object-fit: cover;       /* crop, do not stretch */
}
```

**How it helps (Real-world use).**

- Video thumbnails and embedded video frames hold a stable `16 / 9` slot, preventing the page from jumping when the poster or player loads.
- Product and article card grids keep every thumbnail at the same `4 / 3` or `1 / 1` ratio while `object-fit: cover` gives consistent crops.
- Team avatar grids and dashboard preview tiles align at `1 / 1`, while the card text area below grows naturally with names and labels.

**Common pitfalls.**

- **Wrong:** `width: 300px; height: 200px; aspect-ratio: 1 / 1` → **Why it breaks:** both dimensions are explicit, so the ratio is ignored and the box remains `300px` by `200px` → **Right fix:** Leave one dimension `auto`, or put the ratio on a wrapper whose width comes from the layout.
- **Wrong:** `span { aspect-ratio: 1; background: teal; }` → **Why it breaks:** a non-replaced inline element ignores `aspect-ratio`, so the box does not become square → **Right fix:** Set `display: inline-block` or another non-inline display, with an explicit width or grid/flex sizing.
- **Wrong:** A grid card with `aspect-ratio` and visible overflow containing long text → **Why it breaks:** the content’s minimum size stretches the card taller than its ratio, breaking row alignment → **Right fix:** Apply `min-height: 0` and `overflow: auto` or `hidden` when the box must stay fixed, or move the ratio to the media wrapper and let the card grow.

---

### Concept 8 · LAY.07.08 — Density Scaling with Tokens and Queries [P2]

> **In one line:** Use a unitless density multiplier or scoped token switch to give the same component comfortable or compact spacing without shrinking text and targets below accessible limits.

**What it is.** Density scaling changes spacing, padding, row height, and control sizing to fit different product contexts, such as a spacious marketing page versus a dense admin table. A common implementation exposes a unitless custom property such as `--density: 1` and consumes it inside `calc()`, so every component spacing token scales proportionally. Context can be switched with a class, a size container query, or a custom-property style query, while a separate semantic token such as `--density-mode: compact` handles token-level overrides.

**Why it matters.** Data-heavy admin screens waste space when every row uses marketing-sized padding, while cramming marketing cards into compact spacing makes pages feel cramped and hard to scan. Duplicating components for each density is expensive and causes behavior to drift between versions. A density layer lets one component adapt to context, but it must stop at spacing: compact mode cannot shrink controls below WCAG 2.2 target size guidance or make text unreadable.

**What it does.**

- **Use a unitless multiplier for math:** define `--density: 1` for comfortable spacing and `0.85` for compact spacing, then write `calc(var(--density, 1) * 1rem)`. A keyword such as `compact` cannot be multiplied by a length.
- **Provide a fallback everywhere:** `var(--density, 1)` ensures components outside a density scope still render valid spacing instead of dropping their declaration.
- **Choose the switching mechanism by need:** a class or ancestor scope works everywhere; a size container query changes density when the component’s own slot becomes narrow; a custom-property style query changes token sets when an ancestor declares a density mode.
- **Protect accessibility:** scale spacing and control padding, keep body text readable, and enforce a minimum target size of 24 by 24 CSS pixels under WCAG 2.2, or meet the spacing exception. Touch-oriented controls often deserve a larger minimum.

| Mechanism | How it works | Best for and caution |
| --- | --- | --- |
| Unitless `--density` with `calc()` | Multiplies spacing bases by a number | Smooth token scaling; must be numeric and include a fallback |
| Class or ancestor scope | `.admin-shell { --density: 0.85; }` | Simple, broadly supported base; requires clear token ownership |
| Size container query | `@container (max-width: 30rem)` changes spacing rules | Slot-driven compactness; requires `container-type` on the container |
| Style container query | `@container style(--density-mode: compact)` matches inherited custom properties | Semantic token switching; newly available in 2026, so keep base rules as fallback |

**How it works.**

1. A shell or feature region sets the density context, such as `.admin-shell { --density: 0.85; --density-mode: compact; }`.
2. Descendants inherit those custom properties, and each component multiplies its spacing bases by the numeric `--density` inside `calc()`.
3. The browser computes the used padding, gaps, and minimum sizes during layout, with no JavaScript recalculation when density changes.
4. When a style query matches `--density-mode: compact` on an ancestor, it can swap selected tokens such as radius or control padding. Style-only queries do not require `container-type`, and base component rules remain the fallback for browsers without style query support.

```css
/* One spacing scale, two density contexts */
.card {
  padding: calc(var(--density, 1) * 1rem);
  gap: calc(var(--density, 1) * 0.75rem);
}
.admin-shell {
  --density: 0.85;          /* unitless multiplier */
  --density-mode: compact;  /* semantic token for style queries */
}
```

**How it helps (Real-world use).**

- The same data table looks open and comfortable in a customer portal and efficient in an internal admin dashboard by changing one shell-level density value.
- Settings cards and marketing feature cards share component code while tuning their spacing, radius, and row height through tokens.
- A dense dashboard can tighten secondary metadata rows while keeping primary buttons at least 24 by 24 CSS pixels, protecting the actions users rely on most.

**Common pitfalls.**

- **Wrong:** `--density: compact; padding: calc(var(--density) * 1rem)` → **Why it breaks:** a keyword cannot be multiplied by a length, so the declaration becomes invalid → **Right fix:** Store a unitless number in `--density` and use a separate `--density-mode` token for style queries and semantic overrides.
- **Wrong:** Compact mode shrinking icon buttons to `16px` → **Why it breaks:** targets fall below the WCAG 2.2 minimum of 24 by 24 CSS pixels without the spacing exception → **Right fix:** Keep a minimum target size, scale surrounding padding instead of the hit area, and use larger targets for touch interfaces.
- **Wrong:** Using `--density` without a fallback or allowing extreme values such as `0.4` → **Why it breaks:** missing variables invalidate spacing declarations, and very low values crush content until it is unreadable or untappable → **Right fix:** Always write `var(--density, 1)`, constrain density to a sensible range such as `0.85` to `1.15`, and test compact mode with real content.

**2027 / Browser note.** Custom-property style queries became Baseline newly available on 19 May 2026, so they are usable in 2026–2027 but should not yet be the only path for density modes. Keep class or base-token styles as fallback, and use `@container style(--density-mode: compact)` to match inherited custom properties such as `--density-mode` without adding size containment.

---

### Concept 9 · LAY.07.09 — Fluid Limits and Safe Viewport Caps [P1]

> **In one line:** Bound fluid values with `rem` limits, cap containers with `min(100% - gutters, max-width)`, and choose `svh`, `lvh`, or `dvh` deliberately so very wide screens, zoom, scrollbars, and mobile browser chrome cannot break the layout.

**What it is.** Fluid limits are the guardrails around otherwise flexible sizing: bounded `clamp()` expressions, maximum widths, safe full-width patterns, and the right viewport height unit for mobile browser chrome. A fluid value should scale smoothly in the middle but always stop at a readable minimum and a sensible maximum written in `rem`. Containers should use an available-space cap such as `max-inline-size: min(100% - 2rem, 80rem)` with auto margins, rather than an unguarded fixed width or `100vw`.

**Why it matters.** Unbounded viewport units look reasonable on a laptop and become absurd on a 4K monitor, while fixed widths overflow phones and refuse to respect user zoom. Full-width blocks using `100vw` can trigger horizontal scrolling when a classic vertical scrollbar is present, and a mobile hero using `100vh` can jump or hide content behind browser chrome. Limits keep the layout usable across those extremes without adding a breakpoint for every device.

**What it does.**

- **Bound every fluid value at both ends:** use `rem` for minimum and maximum bounds and mix `rem` with `vw`, `vi`, or `cqi` in the preferred value. For text, keep the maximum no more than 2.5 times the minimum so WCAG 1.4.4 text resizing at 200 percent still works reliably.
- **Cap the container, not the viewport:** `max-inline-size: min(100% - 2rem, 80rem); margin-inline: auto;` subtracts gutters safely on small screens and centers the column on large screens. Use `100%` or `inline-size: 100%` for full-width blocks instead of `100vw`.
- **Choose viewport height by behavior:** prefer `svh` for stable mobile heroes and app shells, use `dvh` only when the layout must track the visible area live, and use `lvh` only when the layout can rely on the largest viewport with browser chrome retracted.
- **Use 2026–2027 intrinsic sizing features as enhancements:** `field-sizing: content` is newly available for auto-growing form controls, while `interpolate-size: allow-keywords` and `calc-size()` remain limited. Pair them with bounded max sizes, overflow handling, and fallbacks.

| Unit | What it measures | Best use or caution |
| --- | --- | --- |
| `svh` | Small viewport height, with browser UI visible | Best default for stable mobile heroes and shells that should not jump |
| `lvh` | Large viewport height, with browser UI retracted | Use only when the layout can rely on maximum available height |
| `dvh` | Dynamic viewport height, updated as browser UI animates | Use for live visible-area layouts such as full-screen tools; expect reflow |
| `vh` | Legacy default viewport height; often matches the large viewport on mobile | Prefer `svh` or `dvh` for critical mobile heights |
| `vi` / `vb` | One percent of the viewport’s inline or block axis | Follow writing mode; pair with logical properties |
| `vw` and width variants | Width-based viewport units, including classic scrollbar space | Avoid `100vw` for full-width blocks; `svw`, `dvw`, and `lvw` do not fix scrollbar overflow |

**How it works.**

1. The browser resolves `clamp()` bounds in `rem`, which follow the root font size and user zoom, while viewport or container units provide fluid movement between those bounds.
2. For `min(100% - 2rem, 80rem)`, the browser calculates the available inline space minus gutter allowance, compares it with the maximum column width, and chooses the smaller value. `margin-inline: auto` centers any leftover space.
3. Browsers define separate small, large, and dynamic viewport boxes as mobile browser chrome expands and collapses. `svh` stays tied to the smallest box, `lvh` to the largest, and `dvh` updates continuously as the visible area changes.
4. Newer intrinsic features sit on top of these limits: `field-sizing` needs a max height and overflow policy, while `interpolate-size` and `calc-size()` need `@supports` guards and fallback transitions or layout patterns.

```css
/* Stable mobile hero with bounded content and spacing */
.hero {
  min-height: 100svh;                /* smallest viewport: no jump */
  padding-block: clamp(2rem, 1rem + 5svh, 5rem);
}
.hero__inner {
  max-inline-size: min(100% - 2rem, 80rem);
  margin-inline: auto;
}
```

**How it helps (Real-world use).**

- A full-height landing hero uses `min-height: 100svh`, so its layout stays steady when the mobile address bar hides or reveals instead of jumping or pushing the call to action off screen.
- Marketing pages, checkout forms, and documentation shells stay centered at a comfortable maximum column width while automatically preserving gutters on phones.
- A full-screen dashboard, map, or chat workspace can use `100dvh` when controls must stay anchored to the visible viewport, while ordinary content pages avoid that continuous reflow.
- Auto-growing textareas can opt into `field-sizing: content` with a `rows` fallback and a `max-height` plus `overflow: auto`, preventing an empty multiline input from becoming a giant empty box.

**Common pitfalls.**

- **Wrong:** `width: 100vw` on a full-width section → **Why it breaks:** when a classic vertical scrollbar is present, `100vw` includes the scrollbar area and the section becomes wider than the available page width, creating horizontal scroll → **Right fix:** Use `width: 100%` or `inline-size: 100%` on normal block elements, and add `scrollbar-gutter: stable` only if a consistent gutter is specifically needed.
- **Wrong:** `min-height: 100vh` on a mobile hero → **Why it breaks:** `vh` often corresponds to the large viewport, so content can sit behind browser chrome or jump as the address bar animates → **Right fix:** Use `min-height: 100svh` for a stable minimum, reserve `100dvh` for interfaces that must follow the visible area live, and test both orientations.
- **Wrong:** `font-size: clamp(1rem, 1vw, 10rem)` or unconstrained `vw` typography → **Why it breaks:** a pure viewport preferred value does not reliably grow under browser zoom, the wide maximum-to-minimum ratio blocks predictable 200 percent text resizing, and the heading becomes enormous on wide monitors → **Right fix:** Use `clamp(1.75rem, 1.2rem + 2vi, 3rem)`, keep the maximum at or below 2.5 times the minimum for text, and cap the surrounding container width.

**2027 / Browser note.** The small, large, and dynamic viewport units (`svh`, `lvh`, `dvh`) plus logical `vi` and `vb` are Baseline widely available. `field-sizing: content` became Baseline newly available on 16 June 2026 through Chrome 123, Safari 26.2, and Firefox 152, so keep `rows`, `min-height`, and `max-height` fallbacks while support matures. `interpolate-size: allow-keywords` and `calc-size()` remain limited availability, supported in Chromium 129 and later but not in Firefox or Safari stable as of late 2026; use them only as progressive enhancements under `@supports`, with explicit-length transitions or a `grid-template-rows` expansion fallback for disclosure panels and similar animated size changes.

---

### Authoritative Sources for Section 7

- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/clamp
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/min
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/max
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/calc
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Values_and_units/Using_math_functions
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/length
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Values_and_units/Numeric_data_types
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/fit-content
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/aspect-ratio
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Box_sizing/Aspect_ratios
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/overflow
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/interpolate-size
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/calc-size
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/field-sizing
- https://drafts.csswg.org/css-values-4/
- https://drafts.csswg.org/css-sizing-3/
- https://drafts.csswg.org/css-sizing-4/
- https://drafts.csswg.org/css-grid-2/
- https://www.w3.org/TR/WCAG22/#resize-text
- https://www.w3.org/TR/WCAG22/#reflow
- https://www.w3.org/TR/WCAG22/#target-size-minimum
- https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html
- https://www.w3.org/WAI/WCAG22/Understanding/reflow.html
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- https://developer.chrome.com/docs/modern-web-guidance/guides/css/responsive-design
- https://web-platform-dx.github.io/web-features-explorer/features/interpolate-size
- https://web-platform-dx.github.io/web-features-explorer/features/field-sizing/
