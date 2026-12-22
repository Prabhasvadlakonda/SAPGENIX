# D03 · CSS core — §9 expanded explanations

> Companion to `03-css-core.md` §9 (Transforms, transitions, animations — 13 concepts).
> IDs and priorities match the compact ledger; IDs are stable.
> Compatibility notes verified December 2026 (Chromium 158, MDN BCD, W3C drafts) — re-verify before citing as current.
> Scope: §9 only.

## Contents

- `CSS.09.01` · transform basics [P1]
- `CSS.09.02` · transform-origin [P1]
- `CSS.09.03` · 3D transforms [P2]
- `CSS.09.04` · transition syntax [P0]
- `CSS.09.05` · Easing curves [P0]
- `CSS.09.06` · Duration budgets [P0]
- `CSS.09.07` · @keyframes [P1]
- `CSS.09.08` · animation-fill-mode [P1]
- `CSS.09.09` · Staggering [P1]
- `CSS.09.10` · prefers-reduced-motion [P0]
- `CSS.09.11` · will-change [P1]
- `CSS.09.12` · View transitions [P2]
- `CSS.09.13` · Animation performance [P0]

---

### CSS.09.01 · transform basics [P1]

**What it is:** The `transform` property applies a space-separated list of transform functions (`translate`, `translateX/Y/Z`, `scale`, `rotate`, `skew`, `matrix`, and their 3D variants) to an element's rendering. Values are `none` or `<transform-function>+`. The individual properties `translate`, `rotate` and `scale` also exist. It applies to transformable elements (box-model-governed elements except non-replaced inline boxes, table-column and table-column-group boxes), is not inherited, and a non-`none` value creates a stacking context.

**Why it matters:** It is the compositor-friendly way to move, scale and rotate: the browser can often animate it without re-running layout or paint, unlike `left`, `top` or `width`. But the function list is order-dependent, so the same functions in a different order produce a different result, and `transform` also changes the containing block for positioned descendants.

**What it does:**
- Establishes a new coordinate space per function; the visual result matches the written order, equivalently right-to-left with the parent space fixed.
- Composes the individual properties first in the fixed order `translate` → `rotate` → `scale`, then applies `transform` last.
- Creates a stacking context and a containing block for `position: fixed` and `position: absolute` descendants when not `none`.
- Does not affect layout of siblings; it changes paint and the scrollable overflow area only.
- Is ignored on non-replaced inline boxes until they become transformable (`inline-block`, `block`, etc.).

**How it works:** The list is a matrix product. Live checks in Chromium 158 (Dec 2026) on a 100×50 box at the origin: `translateX(100px) rotate(90deg)` produced `[125, -25, 50, 100]`; `rotate(90deg) translateX(100px)` produced `[25, 75, 50, 100]`. `translate: 100px; rotate: 90deg` was byte-identical in geometry to `transform: translateX(100px) rotate(90deg)`, confirming the fixed individual-property order. A `<span>` with `transform: translateX(50px)` did not move while inline (x 39.55), then moved exactly 50px after `display: inline-block` (x 89.55).

**Syntax & example:**
```css
.card:hover {
  transform: translateY(-2px) scale(1.01);
}

/* Equivalent for this pair: individual properties always apply before transform */
.card:hover {
  translate: 0 -2px;
  scale: 1.01;
}
```

**Common mistakes:**
- Animating `left`/`top` instead of `translate` (layout every frame).
- Treating the function list as commutative: `translate` then `rotate` is not `rotate` then `translate`.
- Mixing `transform` with individual properties and expecting the written list order to win; individual properties always apply first.
- Forgetting that a transformed ancestor becomes the containing block for `position: fixed` children.
- Applying it to a non-replaced inline element and assuming it is broken.

**Related concepts:** `CSS.09.02` transform-origin · `CSS.09.03` 3D transforms · `CSS.09.11` will-change · `CSS.09.13` Animation performance · `CSS.10.02` Stacking contexts.

**Sources:** CSS Transforms L1 §5, L2 §6; MDN `transform`, `translate`, `rotate`, `scale`; live checks in Chromium 158 (Dec 2026).

---

### CSS.09.02 · transform-origin [P1]

**What it is:** The origin point that transformations pivot around. It accepts one to three values: `<length-percentage>` or the keywords `left | center | right | top | bottom`, with an optional third z-offset. Initial value `50% 50% 0`; applies to transformable elements, not inherited; animatable.

**Why it matters:** Rotation and scale read as anchored to a corner, edge or center depending on this value. A popover that scales from its own center looks detached from its trigger; the same popover scaled from `top left` reads as growing out of the button. It also affects the individual `translate`, `rotate` and `scale` properties.

**What it does:**
- Wraps the transform mathematically in `translate(origin) · transform · translate(-origin)`.
- One value sets the horizontal offset; two values set horizontal and vertical (with keyword rules); three add the z-offset.
- Percentages resolve against the reference box selected by `transform-box` (initial `view-box`, which acts as the border box for HTML; `fill-box` is the common SVG choice).
- Has no effect on a pure translation, which is origin-independent; it matters for rotate, scale, skew and 3D.

**How it works:** For a 100×50 element, live in Chromium 158 (Dec 2026): `scale(0.5)` at the default center produced `[25, 12.5, 50, 25]`; `transform-origin: 0 0` produced `[0, 0, 50, 25]`. The element shrinks toward whichever point is the origin. `transform-box` moves that reference point for SVG and inline fragments.

**Syntax & example:**
```css
.menu {
  transform-origin: top left;
  transform: scale(0.96);
  opacity: 0;
  transition: transform var(--duration-base) var(--ease-out),
              opacity var(--duration-base) var(--ease-out);
}
.menu[data-open="true"] {
  transform: scale(1);
  opacity: 1;
}

/* SVG icon rotating in place */
.icon--spin {
  transform-box: fill-box;
  transform-origin: center;
}
```

**Common mistakes:**
- Using the default center for dropdowns and popovers, so they grow from the wrong corner.
- Forgetting `transform-box: fill-box` for SVG shapes, where the default reference box is the viewport.
- Animating `transform-origin` itself instead of restructuring the transform.
- Assuming origin affects `translate` (it does not).

**Related concepts:** `CSS.09.01` transform basics · `CSS.09.03` 3D transforms · `CSS.09.12` View transitions.

**Sources:** CSS Transforms L1 §6; MDN `transform-origin`, `transform-box`; live check in Chromium 158 (Dec 2026).

---

### CSS.09.03 · 3D transforms [P2]

**What it is:** The 3D layer of the transform model: 3D transform functions (`translateZ`, `rotateX/Y`, `matrix3d`), the `perspective` and `perspective-origin` properties, `transform-style` (`flat | preserve-3d`) and `backface-visibility` (`visible | hidden`).

**Why it matters:** 3D adds depth, card flips and subtle tilt, but it fails silently: a missing `preserve-3d`, an innocent `overflow: hidden` or an `opacity: .99` can flatten the whole scene into a squash. Understanding the flattening rules is the difference between a working flip and a blurry cross-fade.

**What it does:**
- `perspective: <length>` on the parent sets the viewer distance from the z=0 plane: negative values are invalid, values below 1px clamp to 1px, larger values weaken the effect, and elements at z beyond the perspective distance are not drawn. The vanishing point defaults to the element center and moves with `perspective-origin`.
- `transform-style: preserve-3d` lets children share the parent's 3D space; it is not inherited, so every non-leaf element in the scene needs it.
- Many grouping properties force the used value to `flat` even when `preserve-3d` is specified: `overflow` other than `visible`/`clip`, `opacity < 1`, `filter` other than `none`, `clip`, `clip-path`, `isolation: isolate`, `mask-image`, `mask-border-source`, `mix-blend-mode`, `contain: paint` (including `content-visibility: hidden`).
- `backface-visibility: hidden` hides the mirrored back face; it has no effect on 2D transforms.
- `perspective` and 3D transforms create stacking contexts and containing blocks.

**How it works:** With `perspective: 500px` on an outer element and `translateZ(100px)` on a leaf, the projected scale is 500/(500−100) = 1.25. Live in Chromium 158 (Dec 2026), the leaf measured 125×125 with `transform-style: preserve-3d` on the middle element, 100×100 with `flat`, and 100×100 with `preserve-3d; opacity: 0.99` — the opacity silently forced flattening.

**Syntax & example:**
```css
.flip {
  perspective: 1000px;
}
.flip__inner {
  transform-style: preserve-3d;
  transition: transform var(--duration-slow) var(--ease-out);
}
.flip__face {
  backface-visibility: hidden;
}
.flip__back {
  transform: rotateY(180deg);
}
.flip:hover .flip__inner {
  transform: rotateY(180deg);
}
```

**Common mistakes:**
- Missing `preserve-3d` on the flipping container, so children flatten.
- An ancestor `overflow: hidden` (often added for border-radius) or any grouping property killing the 3D scene.
- Forgetting `backface-visibility: hidden`, so the mirrored face shows through.
- Using a huge perspective value and wondering why there is no depth.
- Text blurred by rasterization on a 3D layer.

**Related concepts:** `CSS.09.01` transform basics · `CSS.09.02` transform-origin · `CSS.09.13` Animation performance · `CSS.10.02` Stacking contexts.

**Sources:** CSS Transforms L2 §3, §5; MDN `perspective`, `transform-style`, `backface-visibility`; live checks in Chromium 158 (Dec 2026).

---

### CSS.09.04 · transition syntax [P0]

**What it is:** `transition`, shorthand for `transition-property`, `transition-duration`, `transition-timing-function`, `transition-delay` and `transition-behavior`. It defines how property values animate between two style states.

**Why it matters:** It is the default mechanism for hover, focus, open/close and theme changes. The shorthand's grammar is forgiving in a dangerous way: the same two time values mean different things depending on order, and some transitions people expect (on first render, or on `display`) simply never start without extra CSS.

**What it does:**
- Each comma-separated item: optional property name or `all` (inferred if omitted), optional easing, up to two `<time>` values, optional `allow-discrete`.
- The first time value that parses is the duration; the second is the delay, regardless of written position or an easing in between.
- Starts only when a computed value changes between two style updates. It does not run on initial render, and `display` changes need `allow-discrete` plus `@starting-style`.
- Interrupting a running transition reverses from the current value and fires `transitioncancel`; each property fires its own `transitionend`.
- Discrete properties flip at 50%, except `display` and `content-visibility`, where content stays visible for the whole duration.

**How it works:** Live in Chromium 158 (Dec 2026): `transition: opacity 100ms 500ms` computed `duration 0.1s, delay 0.5s`; `opacity 500ms 100ms` computed `0.5s / 0.1s`; `opacity 100ms ease 500ms` still computed `0.1s / 0.5s`. For a `display: none → block` element with `transition: opacity .5s, display .5s allow-discrete`, the computed opacity right after the class change was `0` with `@starting-style` and `1` without it: no transition happens without the starting style.

**Syntax & example:**
```css
.popover {
  opacity: 0;
  translate: 0 4px;
  transition:
    opacity var(--duration-base) var(--ease-out),
    translate var(--duration-base) var(--ease-out),
    display var(--duration-base) allow-discrete,
    overlay var(--duration-base) allow-discrete;
}
.popover:popover-open {
  opacity: 1;
  translate: 0 0;

  @starting-style {
    opacity: 0;
    translate: 0 4px;
  }
}
```

**Common mistakes:**
- `transition: all`, which animates unintended properties and layout-heavy ones.
- Wrong time order: `transition: opacity 500ms 100ms` is a 500ms transition after 100ms, not the reverse.
- Expecting a transition on first render or across `display: none` without `@starting-style` and `allow-discrete`.
- Forgetting the comma list maps by index to the property list.
- Transitioning layout properties (`width`, `height`, `top`) and blaming the browser for jank.

**Related concepts:** `CSS.09.05` Easing curves · `CSS.09.06` Duration budgets · `CSS.09.08` animation-fill-mode · `CSS.08.04` `@property` registration.

**Sources:** CSS Transitions L1 §2–4, L2 §2; MDN `transition`, `transition-behavior`, `@starting-style`; live checks in Chromium 158 (Dec 2026).

---

### CSS.09.05 · Easing curves [P0]

**What it is:** `<easing-function>`, the timing curve used by `transition-timing-function` and `animation-timing-function`: keyword curves, `cubic-bezier(x1, y1, x2, y2)`, `steps(n, jump-*)` and `linear(...)`.

**Why it matters:** Easing is most of the perceived quality of motion. The same duration with a linear curve feels mechanical, with `ease-out` feels responsive, and with an overshooting curve feels playful. Choosing by feel without knowing the mapping produces inconsistent motion across components.

**What it does:**
- Maps input progress (time) to output progress (animated value) over 0→1.
- Exact keyword definitions: `ease` = `cubic-bezier(0.25, 0.1, 0.25, 1)`; `ease-in` = `(0.42, 0, 1, 1)`; `ease-out` = `(0, 0, 0.58, 1)`; `ease-in-out` = `(0.42, 0, 0.58, 1)`; `linear` = `linear(0, 1)` = `cubic-bezier(0, 0, 1, 1)`.
- `steps()` produces discrete jumps (`jump-start`, `jump-end`, `jump-none`, `jump-both`).
- `linear()` takes progress points with optional percentages, allowing spring-like curves and overshoot.
- Applies per property, so one transition can ease opacity differently from transform.

**How it works:** A cubic-bezier curve has endpoints (0,0) and (1,1); the x control points must stay in [0, 1] so time is monotonic, while y may exceed the range to overshoot. `linear(a, b, …)` interpolates piecewise between the given points. The default is `ease`, not `ease-in-out`.

**Syntax & example:**
```css
.menu-enter {
  transition: transform var(--duration-base) var(--ease-out);
}
.menu-exit {
  transition: transform var(--duration-fast) var(--ease-in-out);
}
.badge-pop {
  animation: pop var(--duration-base) var(--ease-spring);
}
```
Project tokens: `--ease-out` `cubic-bezier(0.16, 1, 0.3, 1)`, `--ease-in-out` `cubic-bezier(0.65, 0, 0.35, 1)`, `--ease-spring` `cubic-bezier(0.34, 1.56, 0.64, 1)`.

**Common mistakes:**
- Leaving the default `ease` everywhere.
- Using `linear` for UI state changes.
- Overshoot on exits or on large elements.
- Different curves for the same interaction's enter and exit without a reason.
- Assuming `ease` equals `ease-in-out` (it does not).

**Related concepts:** `CSS.09.04` transition syntax · `CSS.09.06` Duration budgets · `IXD.03.03`–`IXD.03.06` in `18-interaction-motion.md`.

**Sources:** CSS Easing Functions L1 §2–3; MDN `<easing-function>`; `assets/tokens.css` Motion block.

---

### CSS.09.06 · Duration budgets [P0]

**What it is:** The convention for how long motion lasts by role: micro (hover, press), UI (state change), reveal (entrance), data, and ambient. In this project it is encoded as `--duration-fast` 120ms, `--duration-base` 180ms, `--duration-slow` 240ms, `--duration-enter` 360ms, `--duration-data` 180ms and `--duration-ambient` 2000ms.

**Why it matters:** Too slow feels broken and blocks the next interaction; too fast is invisible. Budgets keep motion consistent across components, make reviews objective, and force the question "what is this animation communicating?" A 600ms dropdown is not a style choice; it is latency.

**What it does:**
- Binds each role to a token instead of an ad-hoc value.
- Scales with distance and size: a tooltip is shorter than a modal or a full-screen sheet.
- Makes exits faster than entrances, because the user has already decided to leave.
- Caps the total of a staggered sequence, not just each item.
- Stays within the 60fps frame budget: 16.7ms per frame at 60Hz.

**How it works:** Perceived responsiveness depends on when motion *ends*, not when it starts. Durations must fit before the next likely interaction and should be measured with the interaction, not in isolation. `18-interaction-motion.md` `IXD.03.05` adds: scale duration with distance and cap at 500ms.

**Syntax & example:**
```css
.tooltip {
  transition: opacity var(--duration-fast) var(--ease-out);
}
.drawer {
  transition: transform var(--duration-slow) var(--ease-out);
}
.hero {
  animation: reveal var(--duration-enter) var(--ease-out) both;
}
```

**Common mistakes:**
- A 600ms dropdown.
- The same duration for a tooltip and a modal.
- A long exit that blocks the next click.
- Staggered totals above ~500ms even though each item is short.
- Using `--duration-ambient` for anything the user did not opt into.

**Related concepts:** `CSS.09.04` transition syntax · `CSS.09.05` Easing curves · `CSS.09.09` Staggering · `IXD.03.05` in `18-interaction-motion.md`.

**Sources:** `assets/tokens.css` Motion block; `18-interaction-motion.md` §3; MDN Animation performance and frame rate (16.7ms at 60fps).

---

### CSS.09.07 · @keyframes [P1]

**What it is:** The at-rule that defines animation waypoints. `@keyframes <name> { <keyframe-selector> { <declarations> } … }`, referenced by `animation-name`. Selectors are `from` (0%), `to` (100%), `<percentage>`, or `<timeline-range-name> <percentage>` for scroll-driven animations.

**Why it matters:** It goes beyond two-state transitions: multi-step entrances, loops, ambient effects. Done with `transform` and `opacity` it stays compositor-friendly; done with `height` it janks. The rules around names, duplicates and `!important` are silent when violated.

**What it does:**
- The name is a case-sensitive `<custom-ident>` or string.
- Missing 0% or 100% uses the element's existing style for that endpoint.
- Percentages may be listed in any order; they are handled in the order they occur.
- Non-animatable properties are ignored; supported ones still animate.
- Duplicate `@keyframes` names: the last rule parsed wins; keyframes do not cascade.
- `!important` declarations inside keyframes are ignored.
- `animation-composition` (`replace | add | accumulate`) controls how keyframe values combine with the underlying value.
- Animations override normal author declarations; transition declarations rank above animations in the cascade.
- For intrinsic sizes (`height: auto`), `interpolate-size: allow-keywords` (inherited) or `calc-size()` enables interpolation.

**How it works:** Live in Chromium 158 (Dec 2026), with two `@keyframes dupProbe` rules ending at `0.1` and `0.9`, the animation ended at `0.9` (last wins). A `to { opacity: 0.1 !important }` keyframe was ignored (computed `1`). With underlying `opacity: 0.5` and a keyframe ending at `0.3`, `animation-composition` gave `replace` 0.3, `add` 0.8, `accumulate` 0.8. `interpolate-size: allow-keywords` is supported in this engine and turned a `max-content` height change from a jump (200px) into a running transition (100px at t=0).

**Syntax & example:**
```css
@keyframes rise {
  from { opacity: 0; translate: 0 8px; }
  to   { opacity: 1; translate: 0 0; }
}

.toast {
  animation: rise var(--duration-base) var(--ease-out) both;
}
```

**Common mistakes:**
- Animating `height`, `width` or `top` instead of transform/opacity.
- Forgetting `both`/`forwards` and watching the element snap back.
- Reusing a keyframes name and silently overriding the earlier rule.
- Expecting `!important` inside keyframes to win.
- Expecting a transition and an animation on the same property to blend.
- Assuming `animation-delay` affects scroll-driven animations (it does not).

**Related concepts:** `CSS.09.08` animation-fill-mode · `CSS.09.09` Staggering · `CSS.09.13` Animation performance · `CSS.08.04` `@property` registration.

**Sources:** CSS Animations L1 §3–4; MDN `@keyframes`, `animation-composition`, `interpolate-size`; live checks in Chromium 158 (Dec 2026).

---

### CSS.09.08 · animation-fill-mode [P1]

**What it is:** The property that controls whether an animation's keyframe values apply outside its active period. Values: `none` (default), `forwards`, `backwards`, `both`; comma-separated lists map to `animation-name` order. Applies to all elements and `::before`/`::after`; not inherited; not animatable.

**Why it matters:** Without it an entrance animation snaps back to the pre-animation style the instant it ends, and a delayed animation paints its final style during the delay instead of its first frame. It is the difference between "stays put" and "flashes".

**What it does:**
- `forwards` retains the last keyframe encountered after the active period.
- `backwards` applies the first relevant keyframe during the delay only.
- `both` is exactly the union of `forwards` and `backwards`.
- Which keyframe counts as "last" depends on `animation-direction` and `animation-iteration-count` (`alternate` with an even count ends on `0%`).
- With `forwards`, animated properties behave as if listed in `will-change`, and a stacking context created during the animation is retained after it ends.

**How it works:** Live in Chromium 158 (Dec 2026): 1s delay, 1s linear animation, underlying `opacity: 1`, keyframes `0.2 → 0.4`, read during the delay / after the end: `none` [1, 1], `forwards` [1, 0.4], `backwards` [0.2, 1], `both` [0.2, 0.4]. `forwards` does not apply during the delay, and `backwards` does not apply after the end.

**Syntax & example:**
```css
.toast {
  animation: slide-in var(--duration-base) var(--ease-out) 100ms both;
}

/* When there is no delay, forwards is enough */
.fade-in {
  animation: fade var(--duration-base) var(--ease-out) forwards;
}
```

**Common mistakes:**
- Missing `forwards`, so the content flashes back.
- `both` where `forwards` suffices: the first frame masks the underlying state during the delay.
- Ignoring direction and iteration count: `forwards` on `alternate` may retain `0%`, not `100%`.
- A finished animation keeping a stacking context alive.
- Expecting `backwards` to hold the end state.

**Related concepts:** `CSS.09.07` @keyframes · `CSS.09.09` Staggering · `CSS.09.11` will-change.

**Sources:** CSS Animations L1 §3 `animation-fill-mode`; MDN `animation-fill-mode`; live check in Chromium 158 (Dec 2026).

---

### CSS.09.09 · Staggering [P1]

**What it is:** Offsetting the start of each item's animation in a list by an increment, normally with `animation-delay` or a `--i` custom property: `animation-delay: calc(var(--i) * 40ms)`.

**Why it matters:** A sequence reads as intentional and communicates hierarchy (container first, then content). Everything appearing at once reads as a pop; a long stagger reads as slowness. It is also the cheapest way to make a list entrance feel crafted.

**What it does:**
- `animation-delay` is a comma-separated `<time>` list mapped to `animation-name` order; positive waits, negative starts mid-cycle, unit required.
- Negative delays start immediately but partway through (live: `-0.5s` on a 1s animation read `opacity: 0.3` at t=0).
- `--i` keeps the delay formula in CSS: `calc(var(--i, 0) * 40ms)`.
- `animation-delay` has no effect on scroll-driven animations.
- Reset `--i` per list, reverse the order on exit, and remove the stagger under reduced motion.

**How it works:** Each animation's start time is `base + i × step`. Total time is `step × (n−1) + duration`, so a 40ms step over 10 items already adds 360ms before the last item finishes. Cap the total (for example, stop staggering after 8 items) and keep the step at 30–60ms.

**Syntax & example:**
```css
.list > * {
  animation: rise var(--duration-base) var(--ease-out) both;
  animation-delay: calc(var(--i, 0) * 40ms);
}
```
```html
<li style="--i: 0">…</li>
<li style="--i: 1">…</li>
```
Fallback without inline custom properties:
```css
.list > :nth-child(1) { --i: 0; }
.list > :nth-child(2) { --i: 1; }
.list > :nth-child(3) { --i: 2; }
```

**Common mistakes:**
- 12 items each delayed 200ms (2.2s before the last starts).
- No cap on the total.
- Staggering every interaction instead of entrances.
- `--i` left over from a previous list or not reset on re-render.
- Negative delays used by accident, so items start mid-animation.

**Related concepts:** `CSS.09.07` @keyframes · `CSS.09.06` Duration budgets · `CSS.09.10` prefers-reduced-motion · `IXD.03.07` in `18-interaction-motion.md`.

**Sources:** CSS Animations L1 §4; MDN `animation-delay`; live check in Chromium 158 (Dec 2026); `18-interaction-motion.md` §3.

---

### CSS.09.10 · prefers-reduced-motion [P0]

**What it is:** The media feature that reflects the user's motion preference: `no-preference | reduce`. Because `reduce` evaluates as true, `@media (prefers-reduced-motion)` is equivalent to `@media (prefers-reduced-motion: reduce)`.

**Why it matters:** Motion can trigger vestibular discomfort, migraine and nausea, especially large scaling or panning. WCAG 2.3.3 (Animation from Interactions, AAA) requires interaction-triggered motion to be disableable, and 2.2.2 (Pause, Stop, Hide, A) covers moving content. Reduced motion is not "no feedback": it is remove, reduce or replace.

**What it does:**
- Removes or replaces non-essential motion: parallax, zoom, large translates, spin.
- Keeps short opacity fades and instant state changes, which carry meaning without movement.
- Keeps loading feedback: a slow opacity pulse plus a text label, never rotation or translation.
- Should also gate `scroll-behavior: smooth`, autoplay media and JS-driven animations.
- `assets/tokens.css` already ships a global reduce block that shortens durations and swaps spinners for `reduced-pulse`.

**How it works:** The UA reports the OS/UA setting; CSS matches the query. CSS can only affect CSS-driven motion, so scripted motion must check `matchMedia("(prefers-reduced-motion: reduce)")` itself. The setting is a preference, not a guarantee about every animation.

**Syntax & example:**
```css
@media (prefers-reduced-motion: reduce) {
  .parallax { transform: none; }
  .card { transition-duration: 0.01ms; }
}

/* Keep essential feedback, replace movement with opacity */
@media (prefers-reduced-motion: reduce) {
  .spinner { animation: reduced-pulse 1.6s ease-in-out infinite; }
  .spinner::after { content: "Loading…"; }
}
```
```js
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
```

**Common mistakes:**
- Removing all feedback, including loading indicators.
- Keeping rotation spinners (the most common vestibular trigger).
- Handling CSS but not JS animations.
- Using reduced motion as a reason to remove focus styles.
- Forgetting `scroll-behavior` and autoplay.

**Related concepts:** `CSS.09.06` Duration budgets · `CSS.09.07` @keyframes · `CSS.09.13` Animation performance · `13-accessibility.md` motion guidance.

**Sources:** Media Queries 5 `prefers-reduced-motion`; MDN `prefers-reduced-motion`; WCAG 2.2 Understanding 2.2.2, 2.3.3; `assets/tokens.css`.

---

### CSS.09.11 · will-change [P1]

**What it is:** A rendering hint that names properties expected to change: `auto | scroll-position | contents | <custom-ident>`, comma-separated. It applies to the element and its subtree and is not inherited as a value that changes the property itself.

**Why it matters:** It can let the browser prepare layers or caches before an animation, but it costs GPU memory and can make things slower. Applied permanently to many elements it exhausts layers; applied nowhere it may leave a janky first frame. It is a last-resort optimization, not a fix.

**What it does:**
- Values: `scroll-position`, `contents`, or a property name (a shorthand applies behaviorally to all its longhands).
- The custom-ident cannot be `will-change`, `none`, `all`, `auto`, `scroll-position` or `contents`.
- Applies to the element and descendants, which means hinting one element hints its subtree.
- Should be added shortly before the change and removed after; never set globally.
- After a `forwards` animation, animated properties already behave as if in `will-change`.

**How it works:** The browser may promote the element to its own compositor layer or precompute caches. The hint does not change behavior, only optimization. Live in Chromium 158 (Dec 2026): `will-change: margin` computed as `"margin"`; the longhand expansion is behavioral, not serialized. Measure with DevTools layers and the performance panel before and after.

**Syntax & example:**
```css
.drawer { will-change: auto; }
.drawer[data-state="opening"] { will-change: transform; }

/* Often better: no hint at all, just animate composited properties */
.card:hover { transform: translateY(-2px); }
```

**Common mistakes:**
- `* { will-change: transform; }`.
- Leaving it on permanently after the animation.
- Hinting layout properties (`width`, `top`).
- Expecting it to fix jank without measuring.
- Stacking it on top of `animation-fill-mode: forwards`, which already keeps the optimization.

**Related concepts:** `CSS.09.13` Animation performance · `CSS.09.01` transform basics · `CSS.10.02` Stacking contexts · `PERF.05.05` in `12-performance.md`.

**Sources:** CSS Will Change L1 §2; MDN `will-change`; live serialization check in Chromium 158 (Dec 2026); `12-performance.md` §5.

---

### CSS.09.12 · View transitions [P2]

**What it is:** The native API for animating between DOM states (same document, SPA) and between documents (cross-document, MPA): `document.startViewTransition(callback)`, `element.startViewTransition()`, `@view-transition { navigation: auto }`, and the `view-transition-name` property.

**Why it matters:** Continuity between views reduces cognitive load and hides loading latency, but hand-rolled old/new DOM juggling is where focus, scroll and accessibility break. Doing it natively is both simpler and safer if the edge cases are handled.

**What it does:**
- Lifecycle: capture old snapshots of named elements → run the DOM update → capture new snapshots → build a pseudo-element tree → animate.
- `view-transition-name`: `<custom-ident> | match-element | none`; names must be unique among rendered elements or the transition is skipped; the ident cannot be `auto`, `match-element`, `none` or a CSS-wide keyword.
- Pseudo tree: `::view-transition` → `::view-transition-group(name)` → `::view-transition-image-pair(name)` → `::view-transition-old(name)` / `::view-transition-new(name)`.
- Cross-document: both documents opt in with `@view-transition { navigation: auto }`, same origin, no cross-origin redirects, navigationType `traverse`/`push`/`replace`; push/replace must be user-initiated.
- Level 2 surface: `view-transition-class`, `view-transition-scope`, transition types (`types` descriptor, `:active-view-transition-type()`), `match-element`, element-scoped transitions, `:active-view-transition`.
- JavaScript control: `ViewTransition` promises `ready`, `updateCallbackDone`, `finished`; `skipTransition()`; `pagereveal` and `pageswap` events.

**How it works:** The root snapshot cross-fades by default; each named element gets its own group animated independently. The old view is a static image; the new view is a live representation. Duplicate names skip the transition (with a console warning). Focus and scroll restoration can break during a transition, so they should be handled explicitly in `pagereveal`. MDN marks `view-transition-name` Baseline 2025 and `@view-transition` Baseline 2026.

**Syntax & example:**
```css
@view-transition { navigation: auto; }

.hero-image { view-transition-name: hero; }
```
```js
const vt = document.startViewTransition(() => render());
await vt.finished;
```
```css
@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*),
  ::view-transition-old(*),
  ::view-transition-new(*) {
    animation: none;
  }
}
```

**Common mistakes:**
- Two elements sharing a `view-transition-name`.
- Not disabling transitions under reduced motion.
- A long transition that blocks interaction.
- Not restoring focus or scroll position.
- Animating enormous elements instead of a small shared one.
- Assuming cross-document transitions work without the `@view-transition` opt-in on both pages.

**Related concepts:** `CSS.09.05` Easing curves · `CSS.09.13` Animation performance · `IXD.04.02` in `18-interaction-motion.md`.

**Sources:** CSS View Transitions L1/L2; MDN View Transition API, Using the View Transition API, `view-transition-name`, `@view-transition`; Chromium 158 (Dec 2026).

---

### CSS.09.13 · Animation performance [P0]

**What it is:** The rendering cost of motion: which pipeline stage each animated property triggers, and whether the result fits the frame budget.

**Why it matters:** Jank is worse than no animation. At 60fps the browser has 16.7ms per frame for style, layout, paint and composite; a property that triggers layout can consume that alone. Perceived quality is smoothness first, creativity second.

**What it does:**
- Pipeline: style → layout → paint → composite.
- Layout-triggering properties: `width`, `height`, `top`, `left`, `margin`, `padding`, `font-size`, `border-width`.
- Paint-triggering properties: `background`, `box-shadow`, `border-radius`, `filter`, `clip-path` (varies).
- Composite-only: `transform` and `opacity` (the reliable pair). Some filters can be composited but remain expensive.
- Work may run on the main thread or the compositor thread; main-thread long tasks block both animation and input.
- Layers consume GPU memory: `will-change`, 3D transforms and `backdrop-filter` create them.
- CSS animations can be cheaper than JS because the browser controls frame scheduling and can drop frames.

**How it works:** Every frame re-runs the stages from the first changed one. Animating a layout property re-lays out the subtree each frame; composited properties skip layout and paint. Measure with the DevTools Performance panel, throttle the CPU, and test on a mid-range Android, not a desktop. Watch long tasks, compositor time and dropped frames.

**Syntax & example:**
```css
/* Do: composite-only */
.card:hover { transform: translateY(-2px); }

/* Don't animate box-shadow; cross-fade a shadow layer instead */
.card { position: relative; }
.card::after {
  content: "";
  position: absolute;
  inset: 0;
  box-shadow: var(--shadow-md);
  opacity: 0;
  transition: opacity var(--duration-base) var(--ease-out);
}
.card:hover::after { opacity: 1; }
```

**Common mistakes:**
- Animating `width`/`height`/`top`/`left`.
- Transitioning `box-shadow` or `filter` on a large surface.
- `will-change` on dozens of elements.
- Testing only on a fast desktop.
- Infinite animations running off-screen.
- `backdrop-filter` over a large scrolling area.

**Related concepts:** `CSS.09.01` transform basics · `CSS.09.11` will-change · `CSS.09.06` Duration budgets · `PERF.05` in `12-performance.md`.

**Sources:** MDN Animation performance and frame rate; web.dev How to create high-performance CSS animations; `12-performance.md` §5.

---

## Deep-research verification notes (December 2026)

> Browser-observed evidence and spec cross-checks behind the 13 entries above. Live results are from Chromium 158 tests in December 2026; compatibility claims are date-stamped and can change.

- **CSS.09.01 · transform basics.** Live: `translateX(100px) rotate(90deg)` → `[125, -25, 50, 100]`; `rotate(90deg) translateX(100px)` → `[25, 75, 50, 100]`; individual `translate` + `rotate` matched the written `T R` list exactly; a `translateX(50px)` on a `<span>` moved it 0px while inline and exactly 50px as `inline-block`. Spec: non-`none` creates a stacking context and containing block; functions establish coordinate spaces in written order.
- **CSS.09.02 · transform-origin.** Live: `scale(0.5)` on 100×50 → `[25, 12.5, 50, 25]` at the default center; `0 0` → `[0, 0, 50, 25]`. Spec: the origin wraps the transform in two translations; percentages resolve against the `transform-box` reference box (initial `view-box`).
- **CSS.09.03 · 3D transforms.** Live: with `perspective: 500px` on the outer element and `translateZ(100px)` on the leaf, `preserve-3d` on the middle element → 125×125, `flat` → 100×100, `preserve-3d; opacity: 0.99` → 100×100. Spec: `preserve-3d` is not inherited; grouping properties force the used value to `flat`; perspective scale is distance/(distance−z).
- **CSS.09.04 · transition syntax.** Live: `100ms 500ms` → duration 0.1s, delay 0.5s; `500ms 100ms` → 0.5s/0.1s; `100ms ease 500ms` → 0.1s/0.5s. `@starting-style` on a `display: none → block` element gave opacity `0` at t=0, versus `1` without it. Spec: first time is duration, second is delay; no transition on initial style or `display` change without `allow-discrete`.
- **CSS.09.05 · Easing curves.** Spec/MDN: exact keyword curves (`ease` `(0.25, 0.1, 0.25, 1)`, `ease-in` `(0.42, 0, 1, 1)`, `ease-out` `(0, 0, 0.58, 1)`, `ease-in-out` `(0.42, 0, 0.58, 1)`, `linear` = `linear(0, 1)`); cubic-bezier x control points stay in [0,1], y may overshoot; `linear()` interpolates listed points.
- **CSS.09.06 · Duration budgets.** No live checks (design convention). Cross-check: 60fps = 16.7ms per frame (MDN); `IXD.03.05` caps at 500ms; `tokens.css` defines the project durations.
- **CSS.09.07 · @keyframes.** Live: duplicate names → last wins (`0.9`); `!important` in a keyframe → ignored (computed `1`); `animation-composition` with underlying 0.5 and effect 0.3 → `replace` 0.3, `add` 0.8, `accumulate` 0.8; `interpolate-size` supported, `max-content` height change was 100px (transitioning) with opt-in and 200px (jumped) without. Spec: names case-sensitive; missing endpoints use element style; no cascade between keyframe rules.
- **CSS.09.08 · animation-fill-mode.** Live (1s delay, 1s linear, underlying 1, keyframes 0.2→0.4): `none` [1, 1], `forwards` [1, 0.4], `backwards` [0.2, 1], `both` [0.2, 0.4]. Spec: `both` = `backwards` + `forwards`; `forwards` retains the last keyframe based on direction and iteration count.
- **CSS.09.09 · Staggering.** Live: `animation-delay: -0.5s` on a 1s animation read opacity `0.3` at t=0. Spec: negative delay starts partway through; `animation-delay` has no effect on scroll-driven animations; comma lists map to `animation-name` order.
- **CSS.09.10 · prefers-reduced-motion.** Spec/MDN: values `no-preference | reduce`; `reduce` evaluates true, so the bare feature equals `: reduce`; intent is remove, reduce or replace; vestibular triggers are large scaling and panning. `tokens.css` implements a global reduce block plus `reduced-pulse`.
- **CSS.09.11 · will-change.** Live: `will-change: margin` computed as `"margin"` (behavioral longhand expansion, not serialized). Spec: hint only; values are `auto`, `scroll-position`, `contents` or a property name; applies to the subtree; overuse costs layers/GPU memory.
- **CSS.09.12 · View transitions.** Spec/MDN: SPA via `document.startViewTransition()` (L2 adds element-scoped `element.startViewTransition()`); MPA via `@view-transition { navigation: auto }` on both same-origin documents; `view-transition-name` must be unique among rendered elements; pseudo tree `::view-transition` → group → image-pair → old/new; L2 adds `view-transition-class`, `view-transition-scope`, types, `match-element`, `:active-view-transition`. MDN Baseline: `view-transition-name` 2025, `@view-transition` 2026.
- **CSS.09.13 · Animation performance.** Spec/MDN/web.dev: pipeline style → layout → paint → composite; `transform` and `opacity` are the recommended animated pair; 60fps = 16.7ms; layers cost GPU memory; CSS animations let the browser schedule and drop frames.

- **Re-test before 2027:** every Chrome/Firefox/Safari version and Baseline badge (especially `@starting-style`, `transition-behavior`, `interpolate-size`, `animation-composition`, `view-transition-name`, `@view-transition`, View Transitions L2); `interpolate-size`/`calc-size()` status; `animation-trigger` and scroll-driven animation details; `will-change` serialization (engine detail); `prefers-reduced-motion` mapping across OSes; and the measured numbers, which are Chromium-specific.
