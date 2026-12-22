# D03 · CSS core — §7 expanded explanations

> Companion to `03-css-core.md` §7 (Borders, radius, shadows, filters — 11 concepts).
> IDs and priorities match the compact ledger; IDs are stable.
> Compatibility notes verified December 2026 (Chrome 158 in-app browser, Windows, devicePixelRatio 1.25, MDN, W3C drafts) — re-verify before citing as current.
> Scope: §7 only.
> Corrections to the compact ledger are recorded in the verification notes at the end; the ledger itself is unchanged.

## Contents

- `CSS.07.01` · Border shorthand [P1]
- `CSS.07.02` · Hairline borders [P1]
- `CSS.07.03` · border-radius [P1]
- `CSS.07.04` · Focus rings [P0]
- `CSS.07.05` · box-shadow levels [P1]
- `CSS.07.06` · Inner shadows and inset [P2]
- `CSS.07.07` · drop-shadow vs box-shadow [P2]
- `CSS.07.08` · filter functions [P2]
- `CSS.07.09` · mix-blend-mode [P2]
- `CSS.07.10` · clip-path [P2]
- `CSS.07.11` · Surface hierarchy [P0]

---

### CSS.07.01 · Border shorthand [P1]

**What it is:** The `border` shorthand sets width, style, and color for all four sides at once. It is a shorthand of `border-width`, `border-style`, and `border-color` (themselves shorthands of 12 longhands), and it also resets every `border-image-*` longhand to its initial value.

**Why it matters:** It is the most common way a border silently fails to render. A missing style keyword paints nothing, and a `var()` that expands to the wrong number of components invalidates the whole declaration at computed-value time. Dense UI leans on borders for structure (see `CSS.07.11`), so a border bug reads as a layout bug.

**What it does:** Sets all four sides. Omitted components take their initial values: width `medium`, style `none`, color `currentColor`. A border paints only when its style is neither `none` nor `hidden`. It resets `border-image` to `none`.

**How it works:** The grammar is `<line-width> || <line-style> || <color>`; the `||` means the components may appear in any order, each at most once. Values in a shorthand are substituted at computed-value time, so `border: var(--x) 2px` with `--x: 1px solid red` becomes `1px solid red 2px`, which cannot parse: the declaration is invalid at computed-value time (IACVT) and every longhand is reset to its initial value, silently. Borders are drawn inside the border box, so under `box-sizing: border-box` a 20px border eats 40px of the specified width (verified: `width: 100px` + 20px border gives `offsetWidth` 140 in content-box, 100 in border-box). `border` is physical; `border-inline-start`, `border-block-end`, etc. are the logical longhands. Unlike `border`, `outline` never takes space and is never hit-tested.

**Syntax & example:**
```css
.card {
  border: 1px solid var(--color-border);   /* canonical: width style color */
}
/* valid grammar, but paints nothing: style omitted */
.ghost { border: red 1px; }               /* border-style computes to none */
/* valid var(), but IACVT if --x already contains a width or style */
.bad   { border: var(--x) 2px; }          /* whole declaration dropped */
/* border resets border-image, so set it after if you want it */
.tab   { border: 1px solid transparent; border-image: none; }
```

**Common mistakes:**
- `border: var(--color) 1px` — no style, so nothing paints.
- Assuming order matters: `red 1px` is valid. The failure is a missing style or a bad `var()`.
- Forgetting that `border` also resets `border-image`.
- Expecting the border color to inherit; only `currentColor` makes it follow `color`.
- Using `border` to draw focus rings instead of `outline` (layout shift, no `:focus-visible` semantics).
- Believing `border: 0` only zeroes the width: the shorthand still resets style to `none`. Use `border-width: 0` to keep a style.

**Related concepts:** `CSS.03.01` content-box vs border-box · `CSS.07.02` hairline borders · `CSS.07.04` focus rings · `CSS.07.11` surface hierarchy.

**Sources:** CSS Backgrounds and Borders 3 §4.4 (`border`); MDN `border`; live checks (Chrome 158, Dec 2026): `red 1px` parses (`CSS.supports` true) but computes `style: none, width: 0px`; IACVT resets to `none / 0px / currentColor`; `border` resets `border-image-source` to `none`; `border: 1px solid` resolves through `currentColor`; four-value `border-color` maps top/right/bottom/left.

---

### CSS.07.02 · Hairline borders [P1]

**What it is:** A hairline is the thinnest line a display can show: one device pixel. It is not a CSS unit. It is what a 1px or sub-1px border becomes after the browser snaps it to the device pixel grid.

**Why it matters:** Dense UI (tables, dividers, inputs) needs lines that are visible but not heavy. Authors write `1px` and expect a hairline; on a 2x display that is two device pixels, and on fractional scaling the mapping is stranger still.

**What it does:** The physical thickness is the CSS length multiplied by `devicePixelRatio`, snapped to whole device pixels. At dpr 1 nothing is thinner than 1px. At dpr 2, 0.5px is exactly one device pixel. At fractional dpr the result can be counter-intuitive.

**How it works:** Chrome snaps border and outline widths to device pixels. Measured at dpr 1.25: `1px` and `0.5px` borders both compute to `0.8px` (one device pixel); `thin`/`medium`/`thick` become `0.8`/`2.4`/`4.8px`; a `0.5px` outline also computes to `0.8px`, so outline is not a hairline mechanism. Practical techniques: a `@media (min-resolution: 2dppx)` 0.5px border; a pseudo-element with `height: 1px; transform: scaleY(0.5)` (anti-aliased coverage rather than a snapped border); `box-shadow: inset 0 0 0 0.5px`; or the CSS Borders 4 `hairline` keyword where supported (not in Chrome 158).

**Syntax & example:**
```css
.divider { border-top: 1px solid var(--color-border); }

@media (min-resolution: 2dppx) {
  .divider { border-top-width: 0.5px; }        /* true 1-device-px line */
}

.hairline-shadow { box-shadow: inset 0 -1px 0 0 var(--color-border); }

.hairline-pseudo { position: relative; }
.hairline-pseudo::after {
  content: ""; position: absolute; inset-inline: 0; bottom: 0;
  height: 1px; background: var(--color-border);
  transform: scaleY(0.5); transform-origin: bottom;
}
```

**Common mistakes:**
- Assuming `0.5px` is thinner everywhere: at dpr 1.25 it renders the same as 1px.
- Using `outline` to get a hairline; outline widths snap identically.
- Expecting consistent appearance across zoom levels and monitors.
- Drawing hairlines with a 1px background div instead of a border or shadow (harder to theme, different hit-testing).

**Related concepts:** `CSS.07.01` border shorthand · `CSS.07.04` focus rings · `CSS.07.05` box-shadow levels · `PERF.05.04` paint area.

**Sources:** CSS Backgrounds and Borders 4 (`hairline` keyword); MDN `border-width`; live checks (Chrome 158, Windows, dpr 1.25, Dec 2026) as above.

---

### CSS.07.03 · border-radius [P1]

**What it is:** `border-radius` rounds the corners of an element's border box, per corner, optionally with elliptical radii using the `rx / ry` form.

**Why it matters:** Radius is core shape language (`VIS.09.04`) and controls clipping: it decides what a card's corners do to images, badges, and focus rings. Inconsistent radii are one of the most visible "not designed" signals.

**What it does:** Shapes the element's own background, border, shadow, and hit area. Clips descendants only when combined with `overflow: hidden` or `overflow: clip`. Accepts percentages that resolve against the box dimensions at paint time. Propagates with `inherit` for nested content.

**How it works:** One to four values map like margins (`10px 20px` = top-left/bottom-right 10, top-right/bottom-left 20); a slash separates horizontal and vertical radii (`10px / 20px`). Computed style keeps the slash form and keeps percentages unresolved (`50%` stays `50%`, verified). Hit-testing follows the rounded shape: a corner point outside the circle misses the element itself (verified). Children are not clipped by the parent's radius unless the parent has `overflow: hidden` or `clip`; with either, the corner also misses the child (verified for both), while `overflow: visible` leaves the child hit-testable at the corner. Inner corners should use `border-radius: inherit` or `inner = outer − padding` (`VIS.09.05`).

**Syntax & example:**
```css
.card   { border-radius: 12px; }
.pill   { border-radius: 999px; }
.avatar { border-radius: 50%; }
.media  { border-radius: inherit; overflow: hidden; } /* clip image to card corners */
.ellipse{ border-radius: 10px / 20px; }
```

**Common mistakes:**
- Expecting `border-radius` alone to clip a child image; it does not without `overflow: hidden`.
- Six different radii on one page.
- A sharp inner corner inside a round card (forgot `inherit`).
- `overflow: hidden` for radius clipping that also breaks a sticky child or clips a focus ring.
- Using `50%` on a non-square box and expecting a circle (it is an ellipse).

**Related concepts:** `VIS.09.04` radius language · `VIS.09.05` nested radius math · `CSS.03.08` overflow · `CSS.07.05` box-shadow levels.

**Sources:** CSS Backgrounds and Borders 3 §5; MDN `border-radius`; live checks (Chrome 158, Dec 2026): elliptical computed as `10px / 20px`, percentages retained, `inherit` resolves to `12px`, corner outside the circle misses self and overflow-clipped child, center hits child, `overflow: visible` does not clip the child.

---

### CSS.07.04 · Focus rings [P0]

**What it is:** The visible indicator around the element that currently has keyboard focus: a state style on `:focus`, narrowed to `:focus-visible`, usually drawn with `outline`.

**Why it matters:** It is the only affordance keyboard, switch, and screen-reader users have for "where am I". WCAG 2.2 SC 2.4.7 (Focus Visible, AA) requires it; SC 2.4.13 (Focus Appearance, AAA) constrains its area and contrast; SC 1.4.11 requires 3:1 non-text contrast. `outline: none` with no replacement is one of the most common accessibility failures in shipped UI.

**What it does:** Signals the focus location, distinguishes keyboard focus from pointer focus, and must stay legible on any background, through scroll, transforms, and theme changes.

**How it works:** `:focus` matches whenever an element is focused, by any means. `:focus-visible` matches when the UA heuristic decides an indicator is warranted. Measured with real input in Chrome 158: after a pointer click, button, link, checkbox, and `tabindex` elements match `:focus` but not `:focus-visible`, while a text input matches `:focus-visible` anyway; after a Tab keypress all of them match `:focus-visible`. Script focus in a fresh page also matched, so the heuristic depends on prior modality. The UA default ring on a button was `outline-style: auto`, `0.8px` wide at dpr 1.25, `rgb(16, 16, 16)`, offset 0. `outline` is painted outside the border box in a late paint phase, takes no layout space (verified: 2px vs 10px outline changed nothing in `offsetWidth`/`offsetHeight`), is not hit-tested (verified), and in modern browsers follows `border-radius`. `outline-offset` separates the ring from the edge. `box-shadow` rings are dropped in forced-colors mode, outlines are not, so prefer `outline`.

**Syntax & example:**
```css
:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}

/* two-tone ring for unknown backgrounds */
:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
  box-shadow: 0 0 0 4px var(--color-focus-contrast);
}

/* suppress the pointer ring only if :focus-visible is kept */
:focus:not(:focus-visible) { outline: none; }
```

**Common mistakes:**
- `outline: none` for aesthetics with no replacement.
- A ring below 3:1 contrast against its background.
- `box-shadow`-only rings that vanish in High Contrast / forced-colors.
- A ring clipped by an `overflow: hidden` ancestor.
- Styling `:focus` only, so mouse clicks flash a ring.
- Removing the ring on text inputs, which always show one for a reason.

**Related concepts:** `A11Y.03.02` focus visibility · `A11Y.04.01` contrast ratios · `A11Y.04.03` non-text contrast · `CSS.07.11` surface hierarchy · `CSS.10.02` stacking contexts.

**Sources:** WCAG 2.2 SC 2.4.7, 2.4.13, 1.4.11; CSS UI 4 `outline`; MDN `:focus-visible`; CSS Color Adjust 1 (forced colors); live checks (Chrome 158, Dec 2026) for the modality matrix, default ring, and layout/hit-test behavior.

---

### CSS.07.05 · box-shadow levels [P1]

**What it is:** A list of outer or inner shadows drawn from the element's border box, used as an elevation scale.

**Why it matters:** Shadows are the cheapest depth cue, but an unmanaged set of ad-hoc values is visual noise. A small named scale encodes hierarchy (flat, raised, overlay) and keeps light direction consistent.

**What it does:** Paints shadow layers outside the box (or inside with `inset`). Takes no layout space and receives no pointer events (verified). Follows `border-radius`. Multiple comma-separated layers stack with the first on top.

**How it works:** Anatomy is `offset-x offset-y blur-radius spread-radius color`. A tight, dark contact shadow plus a wide, faint ambient shadow reads more realistic than one huge black blur (`VIS.09.02`). An omitted color is `currentColor` (verified: `color: blue` produced a blue shadow). Spread grows the shape: `0 0 0 4px` is a ring. Shadows paint within the element's stacking context and cost paint time proportional to area; avoid them on large scrolling surfaces and dense tables.

**Syntax & example:**
```css
:root {
  --shadow-1: 0 1px 2px rgb(15 23 42 / 0.08);
  --shadow-2: 0 1px 2px rgb(15 23 42 / 0.06), 0 4px 8px rgb(15 23 42 / 0.08);
  --shadow-3: 0 2px 4px rgb(15 23 42 / 0.06), 0 12px 24px rgb(15 23 42 / 0.12);
}
.card    { box-shadow: var(--shadow-1); }
.popover { box-shadow: var(--shadow-3); }
```

**Common mistakes:**
- Eight competing shadow values.
- One giant black blur.
- Shadows on every card (borders first, `VIS.09.03`).
- Expecting a shadow to be clickable.
- Heavy shadows in dark mode, where they are invisible (`VIS.09.08`).

**Related concepts:** `VIS.09.01` elevation model · `VIS.09.02` shadow anatomy · `VIS.09.03` borders vs shadows · `CSS.07.11` surface hierarchy · `PERF.05.04` paint area.

**Sources:** CSS Backgrounds and Borders 3 §7 (`box-shadow`); MDN `box-shadow`; live checks (Chrome 158, Dec 2026): no layout change, no hit-testing in the shadow area, `currentColor` default, spread ring, outer plus inset serialization.

---

### CSS.07.06 · Inner shadows and inset [P2]

**What it is:** `box-shadow` with the `inset` keyword: the shadow is drawn inside the padding box instead of outside the border box.

**Why it matters:** Inset shadows are the standard way to suggest a well, a pressed state, or a subtle inner edge on inputs without extra elements, and the easiest way to make controls look dated if overdone.

**What it does:** Paints inside the element, clipped to the padding-box shape, following `border-radius`. Stacks with outer shadows in one list (verified: inset serializes last).

**How it works:** Same anatomy as outer shadows, but offsets move the shadow from the inside edges, so `inset 0 1px 2px` places a soft dark line under the top edge. Because it paints inside, it interacts with background color and content: keep alpha low (roughly 5–15%) and blur small (1–3px) for controls.

**Syntax & example:**
```css
.input   { box-shadow: inset 0 1px 2px rgb(15 23 42 / 0.08); }
.pressed { box-shadow: inset 0 2px 4px rgb(15 23 42 / 0.16); }
.combo   { box-shadow: 0 2px 8px rgb(15 23 42 / 0.12), inset 0 1px 0 rgb(255 255 255 / 0.6); }
```

**Common mistakes:**
- A heavy inset that looks like a 2008 forum.
- Using it as the only focus indicator.
- Mismatched radii between the element and the inner surface, producing square inner corners.

**Related concepts:** `VIS.09.09` depth and interaction · `CSS.07.05` box-shadow levels · `CSS.07.11` surface hierarchy.

**Sources:** CSS Backgrounds and Borders 3 §7; MDN `box-shadow`; live check (Chrome 158, Dec 2026): `rgba(0, 0, 0, 0.3) 0px 1px 2px 0px inset` serialization.

---

### CSS.07.07 · drop-shadow vs box-shadow [P2]

**What it is:** Two shadow mechanisms with different silhouettes: `filter: drop-shadow()` and `box-shadow`.

**Why it matters:** Picking the wrong one produces a rectangle shadow behind a non-rectangular logo, or a shadow that ignores the shape of text, and it is immediately visible.

**What it does:** `box-shadow` follows the border box (rounded by `border-radius`). `drop-shadow()` follows the rendered alpha silhouette of the element and its content, including text glyphs and transparent PNG/SVG cutouts.

**How it works:** `drop-shadow(offset-x offset-y blur-radius color)` is a filter function: it has no spread, and it creates a stacking context (and, like all filters, a containing block for fixed descendants; see `CSS.07.08`). It is applied after the element is painted, so it sees the final alpha mask. It is more expensive than `box-shadow` because the filter processes the painted bitmap. Neither affects layout, and neither shadow area is hit-testable (verified).

**Syntax & example:**
```css
.logo       { filter: drop-shadow(0 4px 6px rgb(15 23 42 / 0.25)); }
.card       { box-shadow: 0 4px 6px rgb(15 23 42 / 0.15); }
.icon-glyph { filter: drop-shadow(0 1px 1px rgb(15 23 42 / 0.4)); }
```

**Common mistakes:**
- A square shadow behind a round logo.
- Animating `drop-shadow` on a large layer.
- Expecting `drop-shadow()` to support spread; it does not.
- Using `drop-shadow` where a simple `box-shadow` is cheaper.

**Related concepts:** `CSS.07.05` box-shadow levels · `CSS.07.08` filter functions · `PERF.05.04` paint area.

**Sources:** Filter Effects 1 §8 (`drop-shadow`); MDN `drop-shadow()`; live checks (Chrome 158, Dec 2026): both supported, neither shadow area hit-tested, serializations differ.

---

### CSS.07.08 · filter functions [P2]

**What it is:** The `filter` property applies one or more graphical effects to an element's rendered output: `blur()`, `brightness()`, `contrast()`, `drop-shadow()`, `grayscale()`, `hue-rotate()`, `invert()`, `opacity()`, `saturate()`, `sepia()`.

**Why it matters:** It gives image treatment and state effects without editing assets (disabled states, hover treatments, skeletons), but it silently changes containing-block and stacking behavior, which breaks `position: fixed` layouts.

**What it does:** Applies the functions left to right to the painted result. Creates a stacking context, and becomes the containing block for absolutely and fixed positioned descendants (verified: a fixed child landed on the filtered parent, not the viewport). `backdrop-filter` is different: it samples what is behind the element, and also established a containing block in the same test.

**How it works:** Each function maps pixels; `blur()` is the expensive one (Gaussian). Filters force the area into its own paint layer and are costly on large scrolling surfaces (`PERF.05.04`). Animating a filter on a small element is fine; on a full-screen layer it is not. All ten functions are supported in Chrome 158.

**Syntax & example:**
```css
.avatar-off { filter: grayscale(1) opacity(0.6); }
.skeleton   { filter: blur(4px); }
.hero-img   { filter: saturate(1.1) contrast(1.05); }
/* gotcha: this parent now owns the fixed child */
.toolbar    { filter: blur(0px); }
```

**Common mistakes:**
- A `position: fixed` header suddenly positioned relative to a filtered ancestor.
- Filtering a huge scrolling layer.
- Confusing `filter` with `backdrop-filter`.
- Animating `blur()` in a loop.

**Related concepts:** `CSS.07.07` drop-shadow vs box-shadow · `CSS.07.09` mix-blend-mode · `CSS.06.09` backdrop-filter · `PERF.05.04` paint area.

**Sources:** Filter Effects 1 and 2; MDN `filter`; live checks (Chrome 158, Dec 2026): all ten functions supported; fixed child contained by both `filter` and `backdrop-filter` parents.

---

### CSS.07.09 · mix-blend-mode [P2]

**What it is:** Blends an element with its backdrop (the painted content beneath it) using a blend mode such as `multiply`, `screen`, `overlay`, or `difference`.

**Why it matters:** It enables editorial and brand overlays (duotones, texture on imagery, inverted text over photos) without pre-composited assets. It also easily produces unreadable text or effects that leak onto unrelated content.

**What it does:** Composites the element's pixels with the backdrop using the chosen formula. The backdrop is limited to the nearest stacking context, which is why `isolation: isolate` on a parent scopes the effect (verified: with isolation, a child's `z-index: 999` stayed confined and the `z-index: 1` sibling painted above; without it, the child won).

**How it works:** Blend modes operate on color channels after grouping. `isolation: isolate` creates a stacking context so blending cannot reach outside it. Contrast must be checked against the worst-case backdrop, and a non-blended fallback should be provided (`CSS.06.12`). Chrome 158 supports the tested set, including `plus-lighter`.

**Syntax & example:**
```css
.hero { isolation: isolate; }           /* scope the blend */
.hero img { display: block; }
.hero::after {
  content: "";
  position: absolute; inset: 0;
  background: var(--brand);
  mix-blend-mode: multiply;
}
```

**Common mistakes:**
- White text over a busy blended photo.
- Blend leaking above unrelated UI because nothing isolates it.
- No fallback.
- Animating blend modes on large areas.

**Related concepts:** `CSS.10.02` stacking contexts · `CSS.10.03` isolation: isolate · `CSS.06.12` color contrast mechanics · `CSS.07.10` clip-path.

**Sources:** Compositing and Blending 1; MDN `mix-blend-mode`; live checks (Chrome 158, Dec 2026): `isolation: isolate` scopes a z-indexed child; multiply/screen/overlay/difference/plus-lighter supported.

---

### CSS.07.10 · clip-path [P2]

**What it is:** A property that defines a clipping region for an element: what is inside the region paints, what is outside is hidden. Values are `none`, a URL to an SVG `<clipPath>`, or a `<basic-shape>` optionally paired with a `<geometry-box>`.

**Why it matters:** It is how non-rectangular shapes and reveals are done without extra DOM. It is also a common source of invisible interactive content, because clipping is paint-only: clipped-away parts still occupy layout and still take keyboard focus.

**What it does:** Clips painting of the element and its descendants. Leaves the layout box, its size, and the accessibility tree untouched. A non-`none` value creates a stacking context. Pointer hit-testing follows the clip; keyboard focus does not.

**How it works:** `inset()`, `circle()`, `ellipse()`, `polygon()`, `path()`, `rect()`, `xywh()`, and `shape()` resolve against the reference box (`border-box` by default; geometry boxes can be combined, e.g. `padding-box circle()`). Percentages resolve against that box. Compatible shapes interpolate, so transitions work between polygons with matching vertex counts. `clip-path: none` disables it.

**Syntax & example:**
```css
.avatar { clip-path: circle(50%); }
.hero   { clip-path: inset(0 round 16px); }
.badge  { clip-path: polygon(0 0, 100% 0, 100% 100%, 8px 100%); }
/* paint-only: still focusable, still in the a11y tree */
.gone-visually { clip-path: inset(50%); }
```

**Common mistakes:**
- Hiding interactive controls with `clip-path` and assuming they disappear (they stay focusable).
- Forgetting the geometry box and being surprised percentages reference the border box.
- Expecting `clip-path` to change layout or scroll size.
- Animating polygons with different vertex counts.
- Using the deprecated `clip` for non-positioned elements instead of `clip-path` or `overflow: clip`.
- No fallback for engines lacking `shape()`/`xywh()`/`rect()`.

**Related concepts:** `CSS.10.09` clip vs clip-path · `CSS.03.08` overflow · `CSS.10.02` stacking contexts · `A11Y.03.01` tab order.

**Sources:** CSS Masking 1 §6 (`clip-path`); CSS Shapes 2; MDN `clip-path`; live checks (Chrome 158, Dec 2026): layout retained at 200×200, pointer misses outside a polygon, fully clipped button still focusable, all modern value forms supported.

---

### CSS.07.11 · Surface hierarchy [P0]

**What it is:** A small, ordered set of surface values (page background → card → raised → overlay/modal) that encodes how "close" a layer is.

**Why it matters:** Layering must be readable at a glance: a modal that matches its card is invisible as a layer, and too many near-identical surfaces read as mud. Surfaces are also the foundation for theming.

**What it does:** Defines the background ladder plus the border and shadow rules per level, so depth is consistent instead of ad-hoc per component.

**How it works:** Each step changes lightness slightly (one step), adds a border, and only higher levels add shadow. Measured contrast between typical steps is small: white↔slate-50 1.05:1, slate-50↔slate-100 1.05:1, white↔slate-100 1.10:1, slate-200 border↔white 1.23:1. So borders and shadows carry most of the separation, not the background. In dark mode elevation inverts: shadows disappear, higher surfaces get lighter, and subtle borders do the work (`VIS.09.08`). Text contrast is a separate check per surface (white on slate-900 17.85:1, slate-400 on slate-900 6.96:1). Token tiers are primitive → semantic → component (`DS.01.02`), with a three-level shadow scale (`DS.01.08`).

**Syntax & example:**
```css
:root {
  --color-bg-page: #f8fafc;
  --color-bg-surface: #ffffff;
  --color-bg-raised: #ffffff;
  --color-bg-overlay: #ffffff;
  --color-border-subtle: #e2e8f0;
  --shadow-raised: var(--shadow-1);
  --shadow-overlay: var(--shadow-3);
}
.sheet { background: var(--color-bg-surface); border: 1px solid var(--color-border-subtle); }
.modal { background: var(--color-bg-overlay); box-shadow: var(--shadow-overlay); }
```

**Common mistakes:**
- Modal and card at the same value.
- Shadow-only elevation in dark mode.
- Six surface values that are indistinguishable.
- Text contrast checked only on the page background.

**Related concepts:** `VIS.09.01` elevation model · `VIS.09.03` borders vs shadows · `VIS.09.08` dark mode elevation · `DS.01.02` three tiers · `CSS.07.05` box-shadow levels.

**Sources:** MDN `background-color`, `box-shadow`; WCAG 2.2 contrast definition; live contrast math (Chrome 158 session, Dec 2026) on Tailwind-style slate values (illustrative, not project tokens).

---

## Deep-research verification notes (December 2026)

> Browser-observed evidence and spec cross-checks behind the 11 entries above. Live results are from the in-app browser (Chrome 158.0.0.0, Windows x64, devicePixelRatio 1.25, viewport 912×626, December 2026) using `CSS.supports()`, `getComputedStyle()`, and `document.elementFromPoint()` on a scratch `about:blank` page; compatibility claims are date-stamped and can change.

- **Environment · device-pixel snapping.** At dpr 1.25 Chrome snaps lengths to whole device pixels: `1px` → `0.8px`, `0.5px` → `0.8px`, `thin/medium/thick` → `0.8/2.4/4.8px`, `3px` → `2.4px`, `10px` → `9.6px`, `2px` outline offset → `1.6px`. These are observations at one dpr, not universal values.
- **CSS.07.01 · Border shorthand.** `CSS.supports('border', 'red 1px')` is true; computed style for `border: red 1px` is `style: none, width: 0px, color: rgb(255, 0, 0)`. With `--bad: 1px solid red`, `border: var(--bad) 2px` computes to `none / 0px / rgb(0, 0, 0)` (IACVT), while `border: var(--bad)` works (`solid`, 0.8px). `border` reset `border-image-source` to `none`. `border: 1px solid` under a blue parent gave `rgb(0, 0, 255)`. `border-color: red green blue black` maps top/right/bottom/left. `border-style: hidden` computes `hidden` with width 0. `border-width: 10%` is unsupported. `border-inline-start` maps to `border-left` in LTR (1.6px at 1.25 dpr). Content-box vs border-box: `width: 100px` plus a 20px border gives `offsetWidth` 140 vs 100.
- **CSS.07.02 · Hairline borders.** `CSS.supports('border-width', 'hairline')` is false in Chrome 158. `border: 0.5px` and `outline: 0.5px` both computed to 0.8px at dpr 1.25, identical to 1px. `box-shadow: inset 0 0 0 0.5px` is supported.
- **CSS.07.03 · border-radius.** `10px / 20px` computed as `10px / 20px`; `50%` on a 200×100 box stayed `50%` per corner; `border-radius: inherit` resolved to `12px`. Hit-testing: a corner point outside the circle missed the element even without overflow; with `overflow: hidden` or `clip` the corner missed both parent and child, while the center hit the child; with `overflow: visible` the square child was still hit at the corner.
- **CSS.07.04 · Focus rings.** Real pointer click → `:focus` true, `:focus-visible` false for button/link/checkbox/`tabindex` elements, but true for a text input. Real Tab → `:focus-visible` true for all. Script focus on a fresh page matched. UA ring: `outline-style: auto`, width 0.8px, color `rgb(16, 16, 16)`, offset 0. Outline 2px vs 10px did not change `offsetWidth`/`offsetHeight`, and the outline area was not hit-tested. `CSS.supports('selector(:focus-visible)')` is true in the single-argument form; passing an explicit `undefined` second argument returns false (a JS API quirk, not a browser limit). `:focus-within` matched the wrapper in both modalities.
- **CSS.07.05 / CSS.07.06 · Shadows.** Multi-layer serialization: `rgba(0, 0, 0, 0.2) 0px 1px 2px 0px, rgba(0, 0, 0, 0.1) 0px 4px 8px 0px`; inset serialized last: `rgba(0, 0, 0, 0.3) 0px 1px 2px 0px inset`. No layout effect (100×50) and no hit-testing in the shadow area. An omitted color followed `currentColor` (`color: blue` → blue shadow). `0 0 0 4px` produced a spread ring.
- **CSS.07.07 / CSS.07.08 · drop-shadow and filters.** All ten filter functions are supported; `drop-shadow` computed as `drop-shadow(rgb(0, 0, 0) 2px 2px 2px)` vs `box-shadow` `rgb(0, 0, 0) 2px 2px 2px 0px`. Neither shadow area was hit-tested. A `position: fixed` child inside a parent with `filter: blur(0px)` had the same rect as the parent (`[40, 270.4]`), proving the filter is its containing block; `backdrop-filter: blur(2px)` did the same (`[10, 158]`).
- **CSS.07.09 · mix-blend-mode.** Computed `multiply`; `isolation: isolate` computed and supported. Stacking test: without isolation a `z-index: 999` child painted above a `z-index: 1` sibling; with isolation on the parent, the sibling painted above.
- **CSS.07.10 · clip-path.** `polygon()` computed; `offsetWidth/Height` stayed 200×200; `elementFromPoint` outside the triangle returned `BODY` while a point inside returned the element; a button fully clipped with a zero-area polygon was still `document.activeElement` after `focus()`. Value matrix all supported in Chrome 158: `inset()`, `inset(… round …)`, `circle()`, `ellipse()`, `polygon()`, `path()`, `shape()`, `xywh()`, `rect()`, `border-box`, `padding-box circle()`. `inset(10px round 8px)` round-trips in computed style.
- **CSS.07.11 · Surface hierarchy.** Contrast ratios computed from hex values: white↔slate-50 1.05, slate-50↔slate-100 1.05, white↔slate-100 1.10, slate-200↔white 1.23; dark: slate-900↔slate-800 1.22, slate-950↔slate-900 1.13, white on slate-900 17.85, slate-400 on slate-900 6.96. Values are illustrative (Tailwind-style slate), not project tokens.

### Corrections to the compact §7 ledger (main file unchanged)

- `CSS.07.01` (ledger line): "ordering mistakes cause invisible borders" is wrong. `border` components may appear in any order (`||` grammar; `CSS.supports('border', 'red 1px')` is true). Invisible borders come from an omitted `border-style` (which defaults to `none`) or from a `var()` expansion that cannot parse, which invalidates the whole declaration at computed-value time.
- `CSS.07.02` (ledger line): "use `outline`" for true hairlines is misleading. Outline widths are in CSS px and snap exactly like borders (a 0.5px outline also computed 0.8px at dpr 1.25). Use a 0.5px border at dpr ≥ 2, or a scaled pseudo-element.

### Durability into 2027

- **Stable:** border shorthand semantics and resets; `currentColor`; box-sizing and the border box; radius shaping its own hit area and overflow clipping children; the `:focus-visible` concept plus WCAG 2.4.7 and 1.4.11; outline taking no space and not being hit-tested; shadows taking no layout and no hit-testing; filter and backdrop-filter containing blocks; isolation scoping; clip-path's paint-only semantics; the contrast formula.
- **Stable features with moving details:** exact device-pixel snapping values (dpr-dependent); the UA default focus ring and the `:focus-visible` heuristics (UA-defined); outline following `border-radius`; cross-engine support for newer `clip-path` functions (`shape()`, `xywh()`, `rect()`); backdrop-filter performance.
- **Re-verify in 2027:** the `hairline` `border-width` keyword and other CSS Borders 4 additions (e.g. `corner-shape`); `:focus-visible` behavior across Chrome, Safari, and Firefox; forced-colors handling; dpr snapping at new zoom levels and HiDPI defaults; Baseline status of `shape()`/`xywh()`/`rect()`.
