# D03 · CSS core — §10 expanded explanations

> Companion to `03-css-core.md` §10 (Stacking, containment, overflow, clipping — 11 concepts).
> IDs and priorities match the compact ledger; IDs are stable.
> Compatibility notes verified December 2026 (Chromium 158, MDN BCD, W3C drafts) — re-verify before citing as current.
> Scope: §10 only.
> Corrections to the compact ledger are recorded in the verification notes at the end; the ledger itself is unchanged.

## Contents

- `CSS.10.01` · z-index requires positioning [P1]
- `CSS.10.02` · Stacking contexts [P0]
- `CSS.10.03` · isolation: isolate [P1]
- `CSS.10.04` · z-index scale [P1]
- `CSS.10.05` · overflow values [P1]
- `CSS.10.06` · Scroll containers [P1]
- `CSS.10.07` · contain [P1]
- `CSS.10.08` · content-visibility [P2]
- `CSS.10.09` · clip vs clip-path [P2]
- `CSS.10.10` · Sticky positioning constraints [P1]
- `CSS.10.11` · Paint order [P1]

---

### CSS.10.01 · z-index requires positioning [P1]

**What it is:** The `z-index` property takes `auto | <integer>` (negative, zero or positive integers are valid), has initial value `auto`, is not inherited, and applies to positioned boxes **and flex/grid items**. An integer sets the box's stack level and makes it create a stacking context; `auto` does not create a stacking context for `relative`/`absolute` boxes (though `fixed` and `sticky` boxes always create one regardless of `z-index`). On non-positioned, non-flex/grid boxes `z-index` has no effect.

**Why it matters:** It is the property behind most "impossible" layering bugs. It is silently ignored on static boxes, yet honored on static flex/grid items — and a value such as `9999` still loses if an ancestor created a stacking context. Knowing when `z-index` applies and where its value is compared is the whole foundation of layer management.

**What it does:**
- Applies to positioned elements (`position` other than `static`) and to flex/grid items, even when those items have `position: static`.
- `auto`: the box does not create a new stacking context (unless `fixed`, `sticky`, or another trigger applies); it paints at stack level 0 in tree order.
- Integer: creates a stacking context and sets the stack level. Negative values paint behind in-flow content; positive values paint above zero-level content.
- Values are compared only among siblings **inside the same stacking context**. A descendant's value never escapes its ancestor context.
- Flex/grid items with a non-`auto` value create stacking contexts just like positioned boxes.

**How it works:** Live checks in Chromium 158 (Dec 2026): a static block with `z-index: 10` was covered by a later static sibling (computed `z-index` 10 but no effective layering). A flex item with `z-index: 5` painted above a later overlapping flex sibling, and a grid item with `z-index: 5` behaved the same. In a nested test, a child with `z-index: 9999` inside a parent `z-index: 1` painted **below** an unrelated sibling with `z-index: 2` — proof that values only compete within one stacking context. A `position: absolute; z-index: auto` holder did not contain its child `9999`, while `position: fixed` and `position: sticky` holders with `z-index: auto` did (they are always stacking contexts). A grid item with `z-index: 0` also created a context.

**Syntax & example:**
```css
/* Positioned box: z-index participates */
.dropdown {
  position: absolute;
  z-index: var(--z-dropdown, 200);
}

/* Flex/grid item: static position is fine, z-index still applies */
.drawer-item {
  z-index: var(--z-overlay, 300);
  position: static; /* works because it is a flex/grid item */
}

/* auto = no new context; the child's 9999 can still compete with outside siblings */
.tooltip-anchor {
  position: relative;
  z-index: auto;
}
```

**Common mistakes:**
- Setting `z-index` on a static non-flex/grid element and expecting it to layer.
- Dropping `z-index: 9999` on a child that lives inside a lower stacking context.
- Assuming `z-index: auto` creates a stacking context (it does not for relative/absolute; fixed/sticky always do).
- Using `z-index: 0` when `auto` was intended (0 creates a stacking context and traps descendants).
- Forgetting that flex and grid items honor `z-index` without `position`.

**Related concepts:** `CSS.10.02` Stacking contexts · `CSS.10.04` z-index scale · `CSS.10.11` Paint order · `CSS.09.11` will-change.

**Sources:** CSS Positioned Layout 3/4 (`z-index`, stack levels); CSS Flexbox 1 §5.4; CSS Grid Layout 1 §5.4; MDN `z-index`, `Stacking context`; live checks in Chromium 158 (Dec 2026).

---

### CSS.10.02 · Stacking contexts [P0]

**What it is:** A stacking context is an atomic unit for painting: the element's own background/borders, its positioned descendants and its stacking-context children are painted as one group, and nothing inside it can be painted between it and its sibling contexts. Every element belongs to exactly one stacking context; the root element creates the initial one.

**Why it matters:** It explains "impossible" z-index bugs: a modal trapped under another component, a tooltip that cannot rise above a card, a toast hidden behind a header. It also explains why adding `opacity`, `transform` or `filter` to an innocent wrapper can break fixed-position children or hide content. Knowing the full trigger list is essential for debugging and for avoiding accidental contexts.

**What it does:**
- Creates a stacking context (complete Dec 2026 list):
  - the document root element;
  - positioned elements (`relative`/`absolute`) with `z-index` other than `auto`;
  - `position: fixed` and `position: sticky` — **always**, even with `z-index: auto`;
  - flex/grid items with `z-index` other than `auto`;
  - `opacity` less than 1;
  - `mix-blend-mode` other than `normal`;
  - `transform`, `scale`, `rotate`, `translate`, `filter`, `backdrop-filter`, `perspective`, `clip-path` or `mask` other than `none`;
  - `isolation: isolate`;
  - `will-change` naming any property that would itself create a stacking context (e.g. `transform`, `opacity`, `filter`);
  - `contain: layout`, `paint`, `content` or `strict`;
  - `content-visibility: auto` or `hidden` (implicit containment);
  - elements in the **top layer** (modal `dialog`, popover, fullscreen);
  - an animation of a stacking-context-creating property while `animation-fill-mode: forwards` keeps it applied.
- Does **not** create a stacking context: `position: relative`/`absolute` with `z-index: auto`; `contain: style`; `will-change: color`; `container-type: size` or `inline-size` (Dec 2026 semantics: style + size/inline-size containment only, no layout containment); `content-visibility: visible`; `isolation: auto`; `clip-path: none`.
- Some triggers also change layout/containing blocks: `transform`, `filter`, `backdrop-filter`, `perspective`, `will-change: transform`, `contain: layout|paint|content`, `content-visibility: auto|hidden` and top-layer rendering make the element (or viewport/ICB) the containing block for `position: fixed` descendants. `clip-path` and `mask` create a context but **not** a fixed containing block. `opacity`, `mix-blend-mode`, `isolation` and `will-change: opacity` create only a paint context.
- Descendants cannot escape: a child's `z-index: 9999` is clamped to the ancestor context's stack level. Siblings compare only at the parent level.
- Top-layer boxes are rendered as if they were siblings of the root element: they escape ancestor `transform`, `overflow`, `opacity` and stacking contexts and paint above all ordinary content regardless of `z-index`.

**How it works:** Live trigger matrix in Chromium 158 (Dec 2026), tested with a child `z-index: 9999` versus a sibling `z-index: 1` and with a `position: fixed; inset: 0` child: `position: relative; z-index: 0`, `position: fixed`, `position: sticky`, a flex item with `z-index: 0`, grid item with `z-index: 0`, `opacity: .99`, `transform`, `filter`, `perspective`, `backdrop-filter`, `clip-path: inset(0)`, `mask-image`, `mix-blend-mode: multiply`, `isolation: isolate`, `will-change: transform`, `will-change: opacity`, `contain: layout`, `contain: paint`, `content-visibility: auto|hidden`, and an animation with `fill-mode: forwards` all created contexts. `position: relative` alone, `contain: style`, `will-change: color`, `container-type: inline-size|size`, and `content-visibility: visible` did not. A fixed child inside a `transform: translateZ(0)` holder sized to the holder (200×100) instead of the 400×300 viewport, while fixed children under `clip-path`, `mask`, `opacity`, `isolation` and `container-type` stayed viewport-sized. `dialog.showModal()` on a dialog nested inside `transform: translateX(30px)` centered in the viewport and painted above a `z-index: 9999` fixed blocker; a non-modal `<dialog open>` stayed in flow and was covered by that blocker; a popover also painted above the blocker. `content-visibility: auto|hidden` created both a stacking context and a fixed containing block (200×100) even though `getComputedStyle(el).contain` reported `none`. `animation: k .01s forwards` on `opacity` still contained a child after finishing (opacity computed 1); `fill-mode: none` did not.

**Syntax & example:**
```css
/* A modal layer that must escape transformed/overflow ancestors: use the top layer */
dialog.modal[open] { /* opened with showModal(), not the open attribute alone */ }

/* If you only need paint containment, prefer: */
.card-root {
  isolation: isolate; /* no clipping, no containing block, no BFC */
}

/* Avoid accidental contexts around fixed UI */
.hero {
  /* transform: translateY(0);  ← makes .hero the containing block for fixed children */
  /* opacity: .99;              ← creates a stacking context */
}
```

**Common mistakes:**
- Putting `transform`, `filter`, `opacity < 1` or `contain: paint` on an ancestor of a `position: fixed` modal, then wondering why the modal is clipped or sized to the card.
- Expecting a child's `z-index: 9999` to beat a sibling of an ancestor context.
- Assuming `position: relative` alone creates a context (it does not without a non-`auto` `z-index`).
- Assuming `container-type` creates a stacking context/containing block — the Dec 2026 spec applies only style + size/inline-size containment, and Chromium 158 confirmed no context and no containing block.
- Forgetting that `will-change: transform` and a finished `animation-fill-mode: forwards` leave a stacking context (and, for transform, a fixed containing block) behind.
- Believing a popover outside an open modal dialog is clickable: it is top layer but inert.

**Related concepts:** `CSS.10.01` z-index requires positioning · `CSS.10.03` isolation: isolate · `CSS.10.04` z-index scale · `CSS.10.07` contain · `CSS.10.11` Paint order · `CSS.07.09` mix-blend-mode · `CSS.07.10` clip-path · `CSS.09.11` will-change · `CSS.09.08` animation-fill-mode.

**Sources:** CSS Positioned Layout 4 §3 (top layer) and stacking context rules; CSS Compositing and Blending 1; CSS Containment 3; CSS Conditional Rules 5 (`container-type`); MDN `Stacking context`, `z-index`, `position`, `top layer`, `dialog`, `popover`; live checks in Chromium 158 (Dec 2026).

---

### CSS.10.03 · isolation: isolate [P1]

**What it is:** The `isolation` property takes `auto | isolate`. `isolation: isolate` makes the element create a stacking context and an isolated group for blending, nothing else. It has initial value `auto`, is not inherited, applies to all elements, and does not clip, scroll, establish a block formatting context or change the containing block for positioned descendants.

**Why it matters:** It is the surgical tool for containing child `z-index` values and scoping `mix-blend-mode` without the side effects of `transform: translateZ(0)` or `overflow: hidden`. A card root can trap its badge's `z-index: 9999` at the card's own level while keeping fixed children viewport-relative and margins collapsing normally. It does **not** raise the card above its siblings by itself.

**What it does:**
- Creates a stacking context: descendants' `z-index` values are contained at this element's level and cannot leak above siblings.
- Forms an isolated group for `mix-blend-mode`: descendants blend only with the element's own contents, not with the page behind it.
- Establishes no block formatting context: child margins still collapse with the parent's margins and floats still escape.
- Creates no containing block for `position: fixed` or `absolute` descendants (fixed children still use the viewport).
- Makes a negative `z-index` child paint above the isolated element's own background (because the element is now the stacking context), unlike in a non-isolated parent where it paints behind that background.
- Leaves the element's own position among siblings unchanged; use `z-index` (with position/flex/grid) at the parent level if the root itself must rise.

**How it works:** Live checks in Chromium 158 (Dec 2026): without isolation, a badge with `z-index: 9999` painted above a sibling modal with `z-index: 10`; with `isolation: isolate` on the card, the modal painted above the badge. A `position: fixed; inset: 0` child inside an isolated parent still filled the 400×300 viewport (no containing block). Margin collapse: parent top and child top were both 30px with plain CSS and with `isolation: isolate`, while `overflow: hidden` and `contain: layout` changed parent top to 0 — isolation is not a BFC. Float containment: isolated parent had height 0 (float escaped), same as plain; `contain: layout` and `paint` contained the float (height 40). A `z-index: -1` child sat above the parent's blue background when the parent was isolated (`label` hit first), but behind the parent's background and behind `BODY` when not isolated (hit order `parent`, `BODY`, `label`).

**Syntax & example:**
```css
/* Contain a component's internal z-index values without clipping or CB changes */
.card {
  position: relative;
  isolation: isolate;
}
.card__badge {
  position: absolute;
  top: 0.5rem;
  right: 0.5rem;
  z-index: 9999; /* competes only inside .card */
}

/* Scope a blend mode to the component */
.media {
  isolation: isolate;
}
.media__overlay {
  mix-blend-mode: difference;
}
```

**Common mistakes:**
- Expecting `isolation: isolate` to lift the element above sibling components — it only contains descendants; the element still participates at its parent level.
- Using `transform: translateZ(0)` as the "isolation hack" — it also creates a containing block for fixed descendants and a BFC-ish containing block for abs.
- Using `overflow: hidden` to contain z-index — it clips, establishes a BFC and makes a scroll container.
- Expecting isolation to stop margin collapse or contain floats (it does neither).
- Putting a negative `z-index` decoration behind a parent background without `isolation` and losing it behind the background/canvas.

**Related concepts:** `CSS.10.02` Stacking contexts · `CSS.10.01` z-index requires positioning · `CSS.10.11` Paint order · `CSS.07.09` mix-blend-mode · `CSS.10.04` z-index scale.

**Sources:** CSS Compositing and Blending 1 (`isolation`); CSS Positioned Layout 3; MDN `isolation`; live checks in Chromium 158 (Dec 2026).

---

### CSS.10.04 · z-index scale [P1]

**What it is:** A small, documented set of semantic layer tokens mapped to `z-index` values — the convention used here: `--z-sticky: 100`, `--z-dropdown: 200`, `--z-overlay: 300`, `--z-modal: 400`, `--z-toast: 500`, `--z-tooltip: 600`. It is a design-system convention, not a browser feature, and it only works when its boundaries are respected: values compare inside one stacking context, and top-layer UI sits outside the scale entirely.

**Why it matters:** Ad-hoc numbers (`999`, `9999`, `2147483647`) collide and lose meaning. A small scale with gaps makes layer order reviewable and keeps components from inventing new numbers. But tokens are not a substitute for knowing stacking contexts: a token on a child inside a lower context still loses to a sibling context, and a `z-index` on a modal `dialog` or popover is ignored because the top layer outranks every integer.

**What it does:**
- Assigns each semantic layer a token with wide gaps (100, 200, …) so a new layer can be inserted without renumbering.
- Tokens are consumed with `var(--z-*)` and live in one place (`:root` or a tokens layer).
- Works only within a stacking context; portaled elements move into the context of their portal root, so portals must share the root context with the tokens.
- Top-layer elements — `dialog.showModal()`, popovers (`showPopover()` / `popovertarget`), fullscreen elements — are in a separate layer above all ordinary content and are **not** ordered by z-index tokens. Top-layer order is last-in, first-out.
- Non-modal `<dialog open>` and `dialog.show()` are not in the top layer and do need the normal scale/position.
- Must be paired with `isolation: isolate` on component roots so a component's internal badge/tooltip cannot escape its layer.

**How it works:** Live checks in Chromium 158 (Dec 2026). Nested contexts: a child `z-index: 9999` inside a context at `z-index: 1` painted below a sibling at `z-index: 2` — token values are only comparable at the same context level. Top layer: `dialog.showModal()` painted above a fixed `z-index: 9999` blocker and centered in the viewport even inside a `transform: translateX(30px)` ancestor; a popover painted above the same `9999` blocker; a non-modal `<dialog open>` was covered by the blocker. Top-layer order is insertion order: with two dialogs, the second `showModal()` painted on top; with two popovers, the later `showPopover()` painted on top. Modal dialog and popover visual ordering after both are shown could not be pixel-verified (screenshots were unavailable), and hit-testing returns the modal dialog because clicks on its backdrop target the dialog; CSS Positioned Layout 4 specifies last-in-top-layer on top. Popovers outside a modal dialog are inert: an outside popover opened (`:popover-open` true, display block) but its button and the page behind could not receive focus; a popover inside the dialog worked. Auto popovers close other auto popovers. Orphan manual-popover trap: a manual popover left open after its dialog closes stays open; reopening the dialog puts the dialog above it again, and calling `showPopover()` on the already-open popover is a no-op, so it stays beneath the dialog. `dialog.showModal()` support: Chrome 37 / Firefox 98 / Safari 15.4; popover is Baseline-wide in Dec 2026.

**Syntax & example:**
```css
:root {
  --z-sticky: 100;
  --z-dropdown: 200;
  --z-overlay: 300;
  --z-modal: 400;
  --z-toast: 500;
  --z-tooltip: 600;
}

.site-header {
  position: sticky;
  top: 0;
  z-index: var(--z-sticky);
}

.toast-region {
  position: fixed;
  z-index: var(--z-toast);
}

/* Top layer: no z-index needed (or honored) */
dialog[data-modal] { /* call showModal() */ }
[popover] { /* showPopover() / popovertarget */ }
```

**Common mistakes:**
- Two components both using `999` (or any shared raw number) with no scale.
- Using a token inside a component without `isolation: isolate`, then losing to a sibling context.
- Expecting a modal dialog or popover to participate in the token order, or assigning it a high `z-index` instead of using the top layer.
- Opening a dialog with `show()` / the `open` attribute and expecting top-layer behavior.
- Rendering a toast/popover outside the node tree of an open modal dialog and expecting it to be interactive — it is inert.
- Leaving a manual popover open when its dialog closes, then reopening the dialog above it.
- Creating a portal to `body` without checking which stacking context the portal joins.

**Related concepts:** `CSS.10.01` z-index requires positioning · `CSS.10.02` Stacking contexts · `CSS.10.03` isolation: isolate · `CSS.10.11` Paint order · `CSS.10.06` Scroll containers.

**Sources:** CSS Positioned Layout 4 §3 (top layer); HTML Living Standard (`dialog`, `popover`, `showModal()`, `showPopover()`); MDN `z-index`, `dialog.showModal()`, `popover`, `top layer`; MDN BCD (Dec 2026); live checks in Chromium 158 (Dec 2026).

---

### CSS.10.05 · overflow values [P1]

**What it is:** `overflow` is the shorthand for `overflow-x` and `overflow-y`, with values `visible | hidden | clip | auto | scroll` (the shorthand copies one value to both axes, or takes horizontal then vertical). Initial value `visible`; not inherited; applies to block containers, flex containers and grid containers. The computed values are coupled: `visible` computes to `auto` when the other axis is something other than `visible` or `clip`; `visible` with `clip` is allowed (`visible/clip`).

**Why it matters:** `overflow` decides both clipping and scrollability per axis, and the coupling rule means one declaration can silently turn the other axis into a scroll container. The most common mistake in this whole section is `overflow-x: hidden` being expected to clip the vertical axis too — it does not; it computes `overflow-y: auto`. `hidden` and `clip` also differ in scrollability, keyboard access, formatting context and clip edge.

**What it does:**
- `visible`: no clipping; content may paint outside the padding box; not a scroll container.
- `hidden`: clips at the padding box; the box **is still a scroll container** with no scrollbars — programmatic scrolling and focus-driven scrolling into view still work; establishes an independent formatting context (BFC).
- `clip`: clips at the overflow clip edge (padding box plus `overflow-clip-margin`); **never** scrollable by any mechanism; not a scroll container; does **not** establish a BFC; hidden focusable content receives focus but does not scroll into view.
- `auto`: scroll container; scrollbars appear only when content overflows.
- `scroll`: scroll container; scrollbars are always shown on platforms with visible scrollbars.
- Computed-value coupling: `overflow-x: hidden` → computed `hidden/auto`; `overflow-x: visible` + `overflow-y: hidden` → `auto/hidden`; `overflow-x: clip; overflow-y: visible` → `clip/visible`; `overflow-x: clip; overflow-y: hidden` → Chromium keeps `clip/hidden` (the spec says `clip` should compute to `hidden` when the other axis is neither `visible` nor `clip`; Chromium 158 deviates in computed value and keeps clip behavior).
- `overflow-clip-margin` extends (or shifts) the `clip` edge: `<length>` and box keywords `content-box | padding-box | border-box`; default `0px` at the padding box.
- Clipping applies only to descendants whose containing block is the box or a descendant of it. A non-positioned `overflow: hidden` box does not clip an absolutely positioned child whose containing block is the initial containing block.
- On the root/viewport: `html { overflow-x: hidden }` computes `hidden/auto`; window scrolling remains possible programmatically (`scrollTo` moved x to 300 in a 2000px page) while wheel input was blocked by `html{overflow:hidden}`.

**How it works:** Live checks in Chromium 158 (Dec 2026). Computed matrix (x/y): `visible/visible` → `visible/visible`; `visible/clip` → `visible/clip`; `visible/hidden` → `auto/hidden`; `visible/auto` → `auto/auto`; `hidden/visible` → `hidden/auto`; `hidden/clip` → `hidden/clip`; `clip/visible` → `clip/visible`; `clip/clip` → `clip/clip`; `clip/hidden` → `clip/hidden`; `auto/visible` → `auto/auto`; `scroll/visible` → `scroll/auto`. Scrollability: on a 100×50 box with 300px content, `hidden` accepted `scrollTop = 100`, `auto` accepted 100, `clip` stayed 0 (while `scrollHeight` was 300 for both hidden and clip). Focus: focusing an offscreen button inside `hidden` scrolled the box (`scrollTop` 171.2, horizontal `scrollLeft` 160.8); inside `clip` the button still became `activeElement` but the box did not scroll. BFC: `hidden` and `auto` blocked margin collapse (parent top 0) and contained a float (height 40); `clip` did not (parent top 30, float escaped height 0). Clip margin: with a `position: relative` 100×50 box (5px border, 5px padding) and an abs child extending right, `0px` clipped at the padding box, `10px`/`20px` extended the clipped area, `content-box 10px` clipped earlier and `border-box 10px` extended from the border box (`padding-box 10px` serialized as `10px`). Containing block requirement: a non-positioned clipper with an abs child at viewport coordinates did not clip it; adding `position: relative` to the clipper clipped it. Root: `html{overflow-x:hidden}` left body computed `visible/visible` and window could still `scrollTo(300, 200)`; real wheel scrolling was blocked with `html{overflow:hidden}`, `html{overflow:clip}`, and `body{overflow:hidden;height:100%}` in the tested setup.

**Syntax & example:**
```css
/* One-axis clipping that really leaves the other axis visible */
.trim {
  overflow-x: clip;
  overflow-y: visible;
}

/* A card crop that still lets a focus ring/shadow bleed by 12px */
.card-crop {
  overflow: clip;
  overflow-clip-margin: 12px;
}

/* Scroll region with a fallback for older engines lacking overflow: clip */
.panel {
  overflow-x: hidden;          /* older fallback: becomes hidden/auto */
  overflow-y: hidden;
  overflow-x: clip;            /* modern: clip/visible if paired with visible */
}

/* Grid/flex children that must actually shrink and scroll */
.grid > .cell {
  min-width: 0;
  min-height: 0;
  overflow: auto;
}
```

**Common mistakes:**
- Writing `overflow-x: hidden` expecting `overflow-y` to be clipped — computed becomes `hidden/auto` (a vertical scroll container).
- Using `overflow: hidden` when only clipping is wanted: it stays programmatically scrollable, focus scrolls hidden content into view, and it establishes a BFC/scroll container.
- Using `overflow: clip` for content that must remain reachable by keyboard scrolling: focus moves to hidden controls but the box cannot scroll them into view.
- Assuming `overflow: hidden` clips absolutely positioned descendants whose containing block is outside the clipper.
- Forgetting that `overflow: clip` does not establish a BFC — use `display: flow-root` alongside it if margin collapse/float containment is needed.
- Relying on the spec rule that `clip` computes to `hidden` when paired with a non-`visible`/`clip` axis: Chromium 158 keeps `clip` and its non-scrollable behavior.
- Expecting `overflow: hidden` on `html`/`body` to be an absolute scroll lock — programmatic `scrollTo` still moves the root.

**Related concepts:** `CSS.10.06` Scroll containers · `CSS.10.09` clip vs clip-path · `CSS.03.08` Overflow · `CSS.10.10` Sticky positioning constraints · `CSS.03.05` Margin collapsing.

**Sources:** CSS Overflow 3/4 §3 (`overflow-x`, `overflow-y`, `overflow`, `overflow-clip-margin`); MDN `overflow`, `overflow-x`, `overflow-clip-margin`; MDN BCD (Dec 2026: `overflow: clip` Chrome 90 / Firefox 81 / Safari 16; `overflow-clip-margin` Chrome 90 / Firefox 102 / Safari not supported); live checks in Chromium 158 (Dec 2026).

---

### CSS.10.06 · Scroll containers [P1]

**What it is:** A scroll container is a box with a scrolling mechanism: `overflow: auto`, `scroll` or `hidden` (the scrollable values) make a box a scroll container, and the viewport itself is one. `visible` and `clip` do not. Scroll containers own scroll offsets, scrollbars, scroll chaining and the scrollport used by `position: sticky`, scroll snap and `scrollIntoView`. `overscroll-behavior` (`auto | chain | contain | none`) controls what happens at a scroll boundary.

**Why it matters:** Nested scroll regions trap users (scrolling a modal scrolls the page behind it, or a drawer refuses to hand off to the page). Scrollbars appearing and disappearing shift layout. Keyboard users cannot scroll a region they cannot focus. Understanding what counts as a scroll container and how boundary behavior works is the difference between a controlled overlay and a scroll trap.

**What it does:**
- Establishes scroll behavior on `auto | scroll | hidden`; `hidden` still scrolls programmatically and via focus but shows no scrollbar; `clip` is not a scroll container.
- `overscroll-behavior`: `auto` = default chaining/bounce; `chain` = allow chaining but prevent bounce; `contain` = stop chaining but bounce may occur; `none` = stop chaining and bounce. Applies only to scroll containers.
- A scroll container with no scrollable overflow (for example `overflow: hidden`) is always at its boundary, so a non-default `overscroll-behavior` (`contain`/`none`) on it prevents chaining to ancestor scrollers — the intended way to stop background scrolling under an overlay.
- Scroll snap: `scroll-snap-type` on the container, `scroll-snap-align` on items; `scroll-padding` insets the scrollport for snapping/`scrollIntoView`, `scroll-margin` outsets the target.
- `scrollbar-gutter: stable` reserves scrollbar space on classic-scrollbar platforms to prevent layout shift.
- A scrollable region that keyboard users must operate needs `tabindex="0"`, a role and an accessible name; native modal `dialog` makes the rest of the page inert and returns focus on close.
- `overscroll-behavior` is not a scroll lock: pair it with a real lock (`overflow: hidden` on the root, or `inert`/modal dialog) when overlays cover the page.

**How it works:** Live checks in Chromium 158 (Dec 2026). Scroll chaining with real wheel input: an inner scroller already at its maximum, wheel `deltaY: 300` — with `overscroll-behavior: auto` the page scrolled 300px; with `contain` the page stayed at 0; with `none` the page stayed at 0. Snap: a 200px wide `scroll-snap-type: x mandatory; scroll-padding-left: 20px` flex scroller set to `scrollLeft = 130` snapped to **180** (second item start 200 − 20), while a non-snapping control stayed at 130.4. `scrollIntoView` with `scroll-padding-top: 20px` on the scroller and `scroll-margin-top: 10px` on the target placed the target 30px from the scroller top (10px without padding). `scrollbar-gutter: stable` on a non-overflowing 200px box reserved 15px (`clientWidth` 185; `overflow: hidden` box `clientWidth` 200). Wheel scroll lock: plain tall page scrolled 300px; `html{overflow:hidden}`, `html{overflow:hidden;height:100%}`, `body{overflow:hidden;height:100%}` and `html{overflow:clip;height:100%}` all kept wheel `scrollY` at 0. Modal dialog inertness: with `dialog.showModal()` open, focusing a page button or a button in a popover outside the dialog failed (focus stayed in the dialog); a popover inside the dialog was focusable. Non-overflowing containers and `overscroll-behavior`: MDN/Bcd note that Chrome before 144, Firefox before 150 and current Safari ignore `overscroll-behavior` on scroll containers with no scrollable overflow.

**Syntax & example:**
```css
/* Drawer/modal scroll that does not chain to the page behind it */
.modal-body {
  overflow: auto;
  overscroll-behavior: contain;
  scrollbar-gutter: stable;
}

/* Background lock while an overlay is open (JS toggles the class) */
html.is-locked,
html.is-locked body {
  overflow: hidden;
  overscroll-behavior: none;
}

/* Snap carousel */
.carousel {
  display: flex;
  overflow-x: auto;
  scroll-snap-type: x mandatory;
  scroll-padding-inline: 1rem;
}
.carousel > * {
  flex: 0 0 100%;
  scroll-snap-align: start;
}

/* Keyboard-scrollable region needs to be focusable */
/* <section class="scroller" tabindex="0" role="region" aria-label="Release notes"> */
.scroller {
  overflow: auto;
  max-height: 24rem;
}
```

**Common mistakes:**
- Relying on `overflow-x: hidden` on `body`/`html` as the only scroll lock: wheel was blocked in Chromium, but the root remains programmatically scrollable and Safari/Firefox details vary — pair with `inert`/modal behavior.
- Putting `overscroll-behavior: contain` on a non-scrollable overlay backdrop and expecting it to stop scrolling — the property only applies to scroll containers.
- Assuming `contain` works on non-overflowing scrollers everywhere: Chrome < 144, Firefox < 150 and Safari are partial (Dec 2026).
- Using `overflow: hidden` on a wrapper that only needs clipping — it silently becomes the nearest scrollport and breaks `position: sticky` relative to the outer scroller.
- Forgetting `tabindex="0"` and a name on a scrollable region, leaving keyboard users unable to scroll it.
- Forgetting `scroll-margin`/`scroll-padding` and having sticky headers cover anchored targets.

**Related concepts:** `CSS.10.05` overflow values · `CSS.10.10` Sticky positioning constraints · `CSS.10.02` Stacking contexts · `CSS.03.08` Overflow.

**Sources:** CSS Overflow 3/4 (`overscroll-behavior`, scroll containers); CSSOM View (`scrollIntoView`, scroll offsets); CSS Scroll Snap 1; MDN `overscroll-behavior`, `scroll-snap-type`, `scroll-padding`, `scroll-margin`, `scrollbar-gutter`, `dialog`; MDN BCD (Dec 2026: `overscroll-behavior` Chrome 63/144, Firefox 59/150, Safari 16 partial; `scrollbar-gutter` Chrome 94 / Firefox 97 / Safari 18.2); live checks in Chromium 158 (Dec 2026).

---

### CSS.10.07 · contain [P1]

**What it is:** The `contain` property (`none | size | inline-size | layout | paint | style`, or a combination) declares that an element's subtree is independent of the rest of the page for certain purposes. Shorthands: `contain: content` = `layout paint style`; `contain: strict` = `size layout paint style`. Initial value `none`; not inherited; applies to all elements. `contain-intrinsic-size` supplies fallback dimensions when size containment is in effect.

**Why it matters:** It is a performance tool: layout containment limits layout invalidation, paint containment clips and isolates painting, size containment lets an element be sized without looking at its contents. Applied to the wrong value it produces real bugs: `contain: paint` clips popovers and badges, `contain: layout` (and `paint`) traps fixed descendants in a new containing block, and `contain: size` collapses anything that depended on content sizing. The compact ledger's failure example ("elements that depend on outside sizing collapse") actually belongs to `size`, not `layout paint`.

**What it does:**
- `size`: the element is sized as if it had no contents; its own size no longer depends on descendants. Pair with `contain-intrinsic-size` to supply width/height or remembered size.
- `inline-size`: same idea for the inline axis only; block size still considers contents.
- `layout`: isolates the element's internal layout and makes it a new containing block for absolutely and fixed positioned descendants, a new stacking context, and a new block formatting context. Does **not** clip.
- `paint`: everything `layout` does, plus clipping descendants to the overflow clip edge (padding box by default). Creates a containing block for abs/fixed, a stacking context, and a BFC.
- `style`: scopes counter increments/sets and quotes to the element's subtree; creates no stacking context and no BFC.
- `content` = `layout paint style`; `strict` = `size layout paint style`.
- `contain-intrinsic-size`: one value for both axes or two (width height); `auto <length>` remembers the last rendered size; `auto none` / `none` disables a remembered size.
- Side effects to remember: `layout`, `paint`, `content`, `strict` all create a stacking context and a fixed containing block; `paint`, `content`, `strict` clip overflow.

**How it works:** Live checks in Chromium 158 (Dec 2026). Auto-height boxes (content height 50px): plain → 50; `contain: layout paint` → 50; `contain: size` → **0**. `contain: size` with `contain-intrinsic-size: 80px 60px` → height 60. `contain: inline-size` with the same intrinsic size → height 50 (child height still counted). `contain: paint` clipped an overflowing badge: a point outside the card hit `BODY` while the control hit the badge; `contain: paint` and `contain: layout` both made a fixed child size to the 200×100 holder instead of the 400×300 viewport. Stacking: a child `z-index: 9999` inside a `contain: layout paint` card painted below a sibling `z-index: 10`. BFC: `contain: layout/paint/content` contained a float (holder height 40; plain and `isolation: isolate` height 0) and blocked margin collapse (holder top 0; plain/isolation top 30); `contain: style` did neither. Style scoping: nine counter increments outside then a `contain: style` span made the inner counter render at **1** (single digit, width 9) versus the control continuing at **10** (width 18). Quote scoping was **not** observed in Chromium 158: an inner `<q>` without its own `quotes` kept using the outer element's quotes inside `contain: style` (width 176 in both scoped and control runs). `contain: paint` on a wrapper did not create a scrollport for sticky — the sticky child still stuck to the outer scroller (delta 0).

**Syntax & example:**
```css
/* Complex card: isolate layout and painting — but keep popovers outside it */
.card {
  contain: layout paint;
}

/* Fixed-size virtual row / placeholder that must not size from content */
.virtual-row {
  contain: size;
  contain-intrinsic-size: 80px 60px;
}

/* Inline-axis only containment for a responsive container */
.column {
  contain: inline-size;
}

/* Clip only safely when nothing interactive overflows the box */
.thumbnail {
  contain: paint;
}
```

**Common mistakes:**
- Expecting `contain: layout paint` to collapse an auto-sized box — nothing collapses (50 stays 50); that is `contain: size` (0), which needs `contain-intrinsic-size`.
- Using `contain: paint` on a card whose dropdown, tooltip, badge or focus ring extends outside the box: it is clipped.
- Putting `contain: layout` or `paint` on an ancestor of a `position: fixed` modal/drawer: the descendant is now contained by that ancestor.
- Forgetting the new stacking context: a child's `z-index` is trapped at the card's level.
- Relying on `contain: style` to scope quotes — it scoped counters in Chromium 158, but quote scoping was not observed.
- Using `contain: size` without `contain-intrinsic-size` and getting a zero-height box.

**Related concepts:** `CSS.10.08` content-visibility · `CSS.10.02` Stacking contexts · `CSS.10.05` overflow values · `CSS.10.10` Sticky positioning constraints · `CSS.10.09` clip vs clip-path.

**Sources:** CSS Containment 3/4; MDN `contain`, `contain-intrinsic-size`; MDN BCD (Dec 2026: `contain` Chrome 52 / Firefox 69 / Safari 15.4; `inline-size` Chrome 105 / Firefox 101 / Safari 16; `style` Chrome 52 / Firefox 103 / Safari 15.4, Safari 27 quote fix); live checks in Chromium 158 (Dec 2026).

---

### CSS.10.08 · content-visibility [P2]

**What it is:** The `content-visibility` property (`visible | auto | hidden`) controls whether the browser skips rendering work for an element's contents. `visible` renders normally; `auto` skips contents while they are offscreen (or otherwise not relevant) and renders them again when they approach the viewport, receive focus, or are selected/found; `hidden` skips the contents entirely while keeping the element's own box (sized by `contain-intrinsic-size` if provided). Initial value `visible`; not inherited. `contain-intrinsic-size` provides placeholder dimensions and can remember the last rendered size with `auto`.

**Why it matters:** It lets long pages and lists skip style, layout and paint for offscreen sections, improving initial rendering and scrolling. But skipping creates a placeholder box: without an intrinsic size the box collapses and the scrollbar jumps; without `contain-intrinsic-size: auto`, returning content can change the scrollbar again. Scripts that measure content inside skipped boxes see the placeholder size, not the real one.

**What it does:**
- `visible`: no skipping, no extra containment.
- `auto`: applies layout, style and paint containment; skips contents when offscreen / not relevant; contents remain available to find-in-page, tab order and the accessibility tree; focusing or targeting content makes it relevant and renders it.
- `hidden`: applies layout, style and paint containment and skips the contents entirely — descendants are not focusable and not findable; the element box itself still exists and takes its size from `contain-intrinsic-size` (or 0).
- Implicit containment side effects: `auto` and `hidden` create a stacking context and a containing block for fixed/absolute descendants, even though `getComputedStyle(el).contain` reports **`none`** (implicit containment is not reflected there).
- `contain-intrinsic-size`: one or two lengths; `auto <length>` remembers the last rendered size; `auto none` disables remembering; one axis can be `none`.
- The skip cost only pays on sizable offscreen blocks; don't wrap tiny or above-the-fold elements in it.

**How it works:** Live checks in Chromium 158 (Dec 2026). Offscreen `content-visibility: auto` with a 400px child and no intrinsic size had `offsetHeight` 0 while skipped; adding `contain-intrinsic-size: 500px` gave 500. A button inside the offscreen auto block was focusable (`focused: true`); focusing it made the content relevant and `offsetHeight` went 0 → **400**. Under `content-visibility: hidden` the same button was **not** focusable and height stayed 0; with `contain-intrinsic-size: 300px 200px` the hidden box kept height **200** (children still not focusable, `inner.offsetParent` non-null). `contain-intrinsic-size: auto 500px` gave 500 before scroll, 400 while in view, and **400** after scrolling away again (last rendered size remembered). `contain-intrinsic-size: auto none` gave 0. Stacking/containing block: `content-visibility: auto` and `hidden` contained a child `z-index: 9999` under a sibling `z-index: 1`, and a fixed child sized to the 200×100 holder instead of the 400×300 viewport; `visible` did neither. Computed `contain` was `none` in all cases despite the implicit containment. Safari 18–25 was partial for `auto` (skipped content not findable via find-in-page; fixed in Safari 26).

**Syntax & example:**
```css
/* Long, self-contained sections below the fold */
.long-section {
  content-visibility: auto;
  contain-intrinsic-size: auto 500px; /* placeholder, then remember rendered size */
}

/* Collapsed/off-screen panel that should not be reachable or findable */
.offscreen-panel {
  content-visibility: hidden;
  contain-intrinsic-size: 300px 200px;
}

/* Keep above-the-fold and tiny items untouched */
.hero,
.badge {
  content-visibility: visible;
}
```

**Common mistakes:**
- Applying `content-visibility: auto` with no `contain-intrinsic-size`, causing the scrollbar to jump wildly on load.
- Using a fixed `contain-intrinsic-size` only, so returning content changes the scrollbar again — prefer `auto <length>` so the last rendered size is remembered.
- Measuring skipped content with JavaScript and getting the placeholder size.
- Applying it to small items, above-the-fold content, or elements that need to be always measurable.
- Using `content-visibility: hidden` around focusable or meaningful content that must stay reachable.
- Forgetting the implicit stacking context and fixed containing block (layout containment) even though computed `contain` shows `none`.
- Expecting skipped `auto` content to be findable in Safari < 26.

**Related concepts:** `CSS.10.07` contain · `CSS.10.02` Stacking contexts · `CSS.10.05` overflow values · `CSS.10.06` Scroll containers.

**Sources:** CSS Containment 4 (`content-visibility`, `contain-intrinsic-size`); MDN `content-visibility`, `contain-intrinsic-size`; MDN BCD (Dec 2026: `content-visibility` Chrome 85 / Firefox 125 / Safari 18; `contain-intrinsic-size` Chrome 83 / Firefox 107 / Safari 17; `auto` keyword Chrome 117 / Firefox 117 / Safari 17); live checks in Chromium 158 (Dec 2026).

---

### CSS.10.09 · clip vs clip-path [P2]

**What it is:** Three related clipping tools: the deprecated legacy `clip` property (`auto | rect(top, right, bottom, left)`, applies only to absolutely positioned elements — absolute and fixed), the modern `clip-path` property (`none | basic-shape | geometry-box | url()/path()`, applies to all elements, creates a stacking context), and `overflow: clip` for clipping a box to its overflow clip edge (`overflow-clip-margin`). `clip-path` defines a clip region for the element's rendered content (including descendants) and affects hit testing.

**Why it matters:** Legacy `clip` is still seen in old code and silently does nothing on statically positioned elements, while `clip-path` is the modern shape/reveal tool that works anywhere — but it also creates a stacking context and clips hit areas. `overflow: clip` handles ordinary box clipping without creating a scroll container (unlike `overflow: hidden`). Choosing the right one avoids dead code, unexpected z-index containment and inaccessible clipped content.

**What it does:**
- Legacy `clip`: only for absolutely positioned elements (including `position: fixed` in Chromium); `rect(top, right, bottom, left)` offsets from the element's box edges; `auto` means that edge; deprecated; ignored on non-positioned elements; does not create a stacking context.
- `clip-path`: any element; accepts basic shapes (`inset()`, `circle()`, `ellipse()`, `polygon()`, `path()`, `shape()`/`rect()`/`xywh()` in newer engines), geometry boxes (`border-box`, `padding-box`, `content-box`, `margin-box`, `fill-box`, `stroke-box`, `view-box`) and `url()` references; `none` disables it.
- `clip-path` clips painting **and** hit testing; it does not change layout (`offsetWidth`/`offsetHeight` unchanged) and does not make the element scrollable.
- Non-`none` `clip-path` creates a stacking context, so descendants' `z-index` is contained. It does **not** make the element a containing block for fixed descendants, but it still clips fixed descendants that render inside it.
- Animating/transitioning `clip-path` between compatible shapes is possible in modern engines (discrete/geometric interpolation rules apply).
- `overflow: clip` clips at the box's overflow clip edge (padding box for `overflow: clip`; see `overflow-clip-margin` for extending or shifting it) and never creates a scroll container.
- Accessibility: don't use clipping to hide content from assistive technology (it stays in the accessibility tree and focusable); clipped focusable controls can become invisible but still reachable.

**How it works:** Live checks in Chromium 158 (Dec 2026). Legacy `clip: rect(0 50px 50px 0)`: on a **static** 200×100 box the computed value showed the `rect(...)` but hit-testing ignored it (points both inside and outside the intended clip area hit the box); on `position: absolute` and `position: fixed` it clipped hit testing (inside hit the box; outside hit `HTML`). `clip: rect(auto, auto, auto, auto)` computed as such and clipped nothing. `clip-path: inset(0 50% 50% 0)` on a static box clipped hit testing (outside point hit `BODY`); `circle(50% at 50% 50%)` missed the corner and hit the center; `polygon()` and `path()` followed their shapes. Stacking: a card with `clip-path: inset(0)` contained a child `z-index: 9999` under a sibling `z-index: 10`; the control card without `clip-path` let the child paint above. Fixed containing block: a `clip-path` parent did not become the fixed containing block (fixed child stayed viewport-based) yet clipped the fixed child's hit area — inside the clip hit the fixed child, right of the clip hit `BODY`. `overflow: clip` + `overflow-clip-margin` checked in `CSS.10.05` (`0px` clips at padding box; `10px` extends; `content-box 10px` clips earlier; `border-box 10px` extends from border box).

**Syntax & example:**
```css
/* Modern shape */
.avatar {
  clip-path: circle(50% at 50% 50%);
}

/* Reveal panel: inset from the bottom (transition optional) */
.reveal {
  clip-path: inset(0 0 100% 0);
  transition: clip-path 240ms ease-out;
}
.reveal[data-open="true"] {
  clip-path: inset(0 0 0 0);
}

/* Box crop without a scroll container (modern engines) */
.crop {
  overflow: clip;
  overflow-clip-margin: 12px; /* keep focus rings visible */
}

/* Do not use legacy clip on static elements; this does nothing */
.old {
  clip: rect(0, 100px, 100px, 0);
}
```

**Common mistakes:**
- Using deprecated `clip` on a non-positioned element — it is ignored; use `clip-path` or `overflow: clip`.
- Assuming `clip-path` changes layout size (it is paint-only; layout box stays full size).
- Forgetting `clip-path` creates a stacking context — child `z-index` no longer competes outside.
- Forgetting `clip-path` affects hit testing and can clip away the clickable area or a focus ring.
- Clipping focusable content out of view — it remains keyboard-focusable but invisible.
- Expecting `overflow-clip-margin` in Safari (not supported as of Dec 2026) or older Firefox.
- Using `clip-path` purely for box crop where `overflow: clip` is simpler and avoids a stacking context.

**Related concepts:** `CSS.10.05` overflow values · `CSS.07.10` clip-path · `CSS.10.02` Stacking contexts · `CSS.10.07` contain · `CSS.07.04` Focus rings.

**Sources:** CSS Masking 1 (`clip-path`); CSS Overflow 3/4 (`overflow: clip`, `overflow-clip-margin`); MDN `clip`, `clip-path`, `overflow-clip-margin`; MDN BCD (Dec 2026: `clip-path` Chrome 55 / Firefox 3.5 / Safari 9.1; basic shapes Chrome 23 / Firefox 54 / Safari 7; legacy `clip` universal but deprecated; `overflow-clip-margin` Chrome 90 / Firefox 102 / Safari not supported); live checks in Chromium 158 (Dec 2026).

---

### CSS.10.10 · Sticky positioning constraints [P1]

**What it is:** `position: sticky` makes a box behave like relative positioning until a scrollport edge reaches a non-`auto` inset threshold (`top`, `right`, `bottom`, `left`, or their logical equivalents), after which the box stays offset ("sticks") while its containing block is still in view. It always creates a stacking context, regardless of `z-index`. It fails silently when any condition is missing.

**Why it matters:** Sticky headers, table headers and section labels are common, and when they fail they look like the browser ignored the CSS — no error, no warning. Most failures come from one of four causes: no inset threshold, no travel room in the containing block, an ancestor `overflow: hidden/auto/scroll` that becomes the nearest scrollport, or the page root being made a non-scrolling scrollport by `overflow` on both `html` and `body`.

**What it does:**
- Reference scrollport: the nearest ancestor that is a scroll container — any ancestor with `overflow: hidden`, `auto`, `scroll` or `overlay` (in practice any scrollable value) — or the **viewport** when there is no such ancestor. `overflow: clip` does **not** create a scrollport. `contain: paint` does not. `transform` does not.
- Inset threshold: needs a non-`auto` inset on the sticky axis (`top: 0`, `top: 1rem`, `bottom: 0`, `left: 0`, …); with `top: auto` (default) the box never sticks.
- Containing block: the box stays constrained to its containing block (its nearest block-level ancestor, usually the parent). The parent must be taller/wider than the box along the scroll axis so there is travel room; it stops at the opposite edge and scrolls away with the parent.
- Stacking: sticky always creates a stacking context (child `z-index` values are contained) and paints at the positioned/zero level in paint order.
- If both `top` and `bottom` are set, the top threshold wins while scrolling down through the available range in Chromium (observed 10px for all scroll positions).
- `scroll-padding` on the scroller does not offset sticky; it affects snap and `scrollIntoView`.
- Root behavior: in Chromium 158, `overflow-x: hidden` on `body` only or `html` only still let a page-level sticky header stick; setting it on **both** `html` and `body` broke it. `overflow-x: clip` on `html`/`body` kept it working.
- A scroller with `overflow: hidden` is still a scroll container: if scrolled programmatically (`scrollTop`), a sticky child sticks to it.

**How it works:** Live matrix in Chromium 158 (Dec 2026); scroller `scrollTop = 100`, measured sticky top minus scroller top (0 = stuck, −100 = not stuck): baseline `top: 0` → **0**; `top: 10px` → **10**; no inset → **−100**; `bottom: 0` → **0** (at `scrollTop` 0); `top: 10px; bottom: 10px` → **10** at scrollTop 0, 100 and 400; parent height 30px → **−100**; wrapper `overflow: hidden` → **−100**; wrapper `overflow: auto` → **−100**; wrapper `overflow: clip` → **0**; wrapper `contain: paint` → **0**; wrapper `transform: translateZ(0)` → **0**; horizontal `left: 0` at `scrollLeft = 100` → **0**; `<th>` in a scrolling table at `scrollTop = 100` → **0**; scroller itself `overflow: hidden` + programmatic `scrollTop = 100` → **0**; `scroll-padding-top: 20px` on the scroller → still **0**. Body/html: plain, body-only `overflow-x: hidden`, html-only `overflow-x: hidden`, `body{overflow-x:clip}` and `html{overflow-x:clip}` all kept the page header stuck at 0; `html` **and** `body` both `overflow-x: hidden` left the header at **−100** (not stuck). Stacking: a sticky holder with `z-index: auto` contained a child `z-index: 9999` below a sibling `z-index: 1`.

**Syntax & example:**
```css
/* Scrolling table with a sticky header row */
.table-wrap {
  max-height: 24rem;
  overflow: auto;            /* this is the scrollport */
}
.table-wrap th {
  position: sticky;
  top: 0;                    /* threshold required */
  z-index: var(--z-sticky, 100);
  background: var(--color-bg-surface);
}

/* Clipping wrapper that must NOT steal stickiness from an outer scroller */
.clip-wrapper {
  overflow: clip;            /* clip, not hidden/auto */
}

/* Page-level header stuck to the viewport (no overflow scroll container ancestor) */
.site-header {
  position: sticky;
  top: 0;
}
/* Avoid setting overflow-x: hidden on both html and body:
   html, body { overflow-x: hidden; }  ← breaks sticky in Chromium 158 */
```

**Common mistakes:**
- Omitting the inset threshold (sticky without `top`/`bottom`/`left`/`right` set).
- Giving the parent no travel room — a 30px-tall parent around a 30px sticky child never moves.
- Putting `overflow: hidden` or `overflow: auto` on a wrapper between the sticky element and the intended scroller: that wrapper becomes the nearest scrollport and sticks nothing (or breaks it).
- Thinking `overflow: hidden` on the scroller itself breaks sticky — it does not; it is a scroll container, just without UI scrolling.
- Confusing `overflow: clip` with `overflow: hidden` for wrappers: `clip` preserves sticking to the outer scroller.
- Setting `overflow-x: hidden` on both `html` and `body` while also wanting a page-level sticky header.
- Expecting `scroll-padding-top` to move the stuck position (it doesn't).
- Adding a huge `z-index` to a sticky header without `isolation` on the header's parent and letting inner content escape its stacking context.

**Related concepts:** `CSS.10.05` overflow values · `CSS.10.06` Scroll containers · `CSS.10.02` Stacking contexts · `CSS.10.11` Paint order · `CSS.03.08` Overflow.

**Sources:** CSS Positioned Layout 3/4 (`position: sticky`); CSS Overflow 3 (scroll containers); MDN `position` (sticky), `overflow`; MDN BCD (Dec 2026: `position: sticky` Chrome 56 / Firefox 32 / Safari 13; sticky table elements Chrome 56 / Firefox 59 / Safari 8); live checks in Chromium 158 (Dec 2026).

---

### CSS.10.11 · Paint order [P1]

**What it is:** Paint order is the order in which the browser paints boxes inside a stacking context. It is defined by stacking level and tree order, not by DOM order alone. Within a stacking context the sequence is: the context's own background and borders → negative `z-index` child contexts → in-flow non-positioned block-level descendants → non-positioned floats → in-flow inline-level content → positioned descendants with `z-index: auto`/`0` and zero-level stacking contexts → positive `z-index` child contexts ascending. Outlines are painted either in-band or out-of-band at the UA's discretion (the spec recommends out-of-band, i.e. last). Hit testing follows paint order.

**Why it matters:** "Later siblings paint above earlier ones" is only true at the same stacking level. An absolutely positioned label with `z-index: auto` paints above a later **static** sibling, and a negative `z-index` child paints behind its non-isolated parent's background. Knowing the phase order explains why overlays appear under content, why a label disappears behind a card background, and why `isolation: isolate` is safer than escalating `z-index`.

**What it does:**
- Fixes the layering phases inside every stacking context:
  1. the element's own background and borders;
  2. child stacking contexts with negative stack levels (most negative first);
  3. in-flow, non-positioned, non-inline-level descendants (blocks, tables);
  4. non-positioned floats;
  5. in-flow inline-level content (inline boxes, inline blocks, inline tables, replaced inline elements);
  6. positioned descendants with `z-index: auto` or `0`, and stacking contexts with stack level 0, in tree order;
  7. child stacking contexts with positive stack levels, ascending.
- Tree order breaks ties within a phase; the `order` property in flex/grid changes the order used for painting (order-modified document order).
- `position: fixed` and `sticky` elements are positioned and also stacking contexts, so they paint in phase 6 unless raised/lowered by `z-index`.
- `opacity < 1`, `transform`, `filter`, `clip-path`, `isolation` and other triggers create zero-level contexts when `z-index` is `auto`: they paint in phase 6 by tree order, above ordinary in-flow content.
- Negative `z-index` children paint behind their parent's background only if the parent does **not** create a stacking context; inside a parent that is a stacking context (including `isolation: isolate`), the child paints above the parent's own background but below the parent's in-flow content.
- Outlines: UA-dependent in-band vs out-of-band; Chromium painted a parent's outline beneath a `z-index: 1` child (in-band-looking).
- Top-layer elements (modal dialog, popover, fullscreen) paint above all ordinary stacking contexts regardless of `z-index`.

**How it works:** Live checks in Chromium 158 (Dec 2026), using `elementsFromPoint` at overlap points. `position: absolute; z-index: auto` label vs a later **static** sibling → label on top (positioned phase 6 beats in-flow block phase 3). Same label vs a later **relative** sibling (`z-index: auto`) → later relative sibling on top (same phase, tree order). Same label vs a later sibling with `opacity: .99` → the opacity sibling on top (zero-level stacking context in tree order). Positioned `z-index: 0` blue vs sibling `z-index: -1` red → blue on top. Negative `z-index: -1` label inside a non-isolated blue parent → hit order `parent`, `BODY`, `label` (label behind both), while with the parent isolated → `label`, `parent` (label above the parent background). A non-positioned float before a block with a background → float on top. A parent outline 10px solid under a `z-index: 1` child at the overlap → child on top. Flex items: `order: 2` red (earlier in DOM) vs `order: 1` blue overlapping → red on top, so `order` changes paint order; static flex items with `z-index: 2` vs `1` honored z-index. A fixed `z-index: auto` box vs a later absolute `z-index: 1` → the `z-index: 1` box on top. Stacking contexts with positive z-index: modal dialog/popover over a fixed `z-index: 9999` blocker.

**Syntax & example:**
```css
/* Keep card internals in a local paint order instead of a z-index war */
.card {
  position: relative;
  isolation: isolate;
}
.card__media {
  position: relative;
  z-index: 0;                 /* phase 6, below badge */
}
.card__badge {
  position: absolute;
  top: 0.5rem;
  right: 0.5rem;
  z-index: 1;                 /* phase 7 inside .card */
}
.card__scrim {
  position: absolute;
  inset: 0;
  z-index: -1;                /* behind card content, above card background because .card is a context */
}
```

**Common mistakes:**
- Believing a later static sibling always paints above an earlier positioned `z-index: auto` element — it does not; positioned elements paint in a later phase.
- Believing an absolutely positioned label can be hidden behind a later static sibling's background — only negative `z-index`, a later positioned/stacking-context sibling (or the parent background for a negative `z-index` child in a non-isolated parent) can cover it.
- Giving a `z-index: -1` decoration a non-isolated parent and watching it vanish behind the parent's background/canvas.
- Forgetting that flex/grid `order` changes paint order and hit testing.
- Relying on outlines painting last — Chromium paints a parent outline under a positive `z-index` child (UA choice).
- Trying to fix layer order with `z-index: 99999` inside a lower stacking context instead of removing/fixing the context boundary or using `isolation`.
- Forgetting that hit testing follows paint order, so invisible/low layers receive clicks accordingly.

**Related concepts:** `CSS.10.01` z-index requires positioning · `CSS.10.02` Stacking contexts · `CSS.10.03` isolation: isolate · `CSS.10.04` z-index scale · `CSS.10.09` clip vs clip-path.

**Sources:** CSS 2.1 Appendix E (Elaborate description of Stacking Contexts); CSS Positioned Layout 4 (painting order, top layer); MDN `Stacking context`, `z-index`; live checks in Chromium 158 (Dec 2026).

---

## Deep-research verification notes (December 2026)

> Browser-observed evidence and spec cross-checks behind the 11 entries above. Live results are from Chromium 158 tests in December 2026 using `srcdoc` iframes, `getComputedStyle`, `elementsFromPoint`, `scrollTop`/`scrollLeft` writes, and real wheel input in the in-app browser; compatibility claims are date-stamped and can change. Firefox/Safari behavior is BCD/spec-based, not locally executed; screenshot pixel checks were unavailable in this session.

- **CSS.10.01 · z-index requires positioning.** Live: static block with `z-index: 10` was covered by a later static sibling; flex item `z-index: 5` and grid item `z-index: 5` painted above later overlapping siblings; child `z-index: 9999` inside parent `z-index: 1` lost to sibling `z-index: 2`; `absolute` with `z-index: auto` did not contain a `9999` child, while `fixed` and `sticky` with `z-index: auto` did; grid item with `z-index: 0` created a context. Spec: `z-index` applies to positioned boxes and flex/grid items; integers create stacking contexts and stack levels; `auto` does not (except fixed/sticky).
- **CSS.10.02 · Stacking contexts.** Live trigger matrix (child `9999` vs sibling `1`, plus fixed-child CB check): contexts **and** fixed CB — `transform`, `filter`, `backdrop-filter`, `perspective`, `will-change: transform`, `contain: layout`, `contain: paint`, `content-visibility: auto|hidden`; contexts only (no fixed CB) — `position: relative/absolute` + `z-index: 0`, `position: fixed`, `position: sticky`, flex/grid item + `z-index: 0`, `opacity: .99`, `clip-path: inset(0)`, `mask-image`, `mix-blend-mode: multiply`, `isolation: isolate`, `will-change: opacity`, animation of opacity with `fill-mode: forwards`; not triggers — plain `position: relative`, `contain: style`, `will-change: color`, `content-visibility: visible`, `container-type: inline-size|size`. `dialog.showModal()` escaped a `transform: translateX(30px)` ancestor, centered in the viewport and beat a fixed `z-index: 9999` blocker; a non-modal `<dialog open>` was covered by the blocker; a popover beat the blocker. `container-type` correction: Dec 2026 MDN/spec say `inline-size` applies style + inline-size containment and `size` applies style + size containment (no layout containment); Chromium 158 confirmed no stacking context, no abs/fixed containing block, no BFC; container queries and `cqw` still worked (`@container (min-width:150px)` matched; `50cqw` = 100px in a 200px container).
- **CSS.10.03 · isolation: isolate.** Live: without isolation badge `9999` painted above sibling modal `10`; with `isolation: isolate` on the card the modal painted above; fixed child inside isolated parent stayed viewport-sized (400×300); margins collapsed through isolated parent (parent top 30) while `overflow: hidden` / `contain: layout` blocked collapse (top 0); floats escaped isolated parent (height 0) while `contain: layout/paint` contained them (height 40); `z-index: -1` child painted above the isolated parent's background and behind the non-isolated parent's background/BODY. Spec: isolation creates a stacking context and isolated blend group only.
- **CSS.10.04 · z-index scale.** Evidence from 10.01/10.02: token values only compare inside one stacking context (nested 9999 vs 2); top layer (`showModal()`, popover, fullscreen) outranks all z-index; later-added top-layer elements paint on top per CSS Position 4 (two dialogs: second on top; two popovers: later shown on top). Modal dialog + popover ordering could not be pixel-verified; hit-testing returns the modal dialog because its backdrop targets the dialog; spec says last-added top-layer is on top. Popover outside an open modal dialog stays open (`:popover-open`, display block) but is inert (focus stays in dialog); a popover inside the dialog is focusable; auto popovers close other auto popovers; an orphan manual popover stays open after its dialog closes and reopening the dialog puts the dialog above it while `showPopover()` on the already-open popover is a no-op. `dialog.showModal()` support C37/F98/S15.4; non-modal `show()` same.
- **CSS.10.05 · overflow values.** Live 5×5 computed matrix (x/y): `visible/visible`→`visible/visible`; `visible/clip`→`visible/clip`; `visible/hidden|auto|scroll`→`auto/hidden|auto/scroll`; `hidden/visible`→`hidden/auto`; `hidden/clip`→`hidden/clip`; `hidden/auto|scroll` unchanged; `clip/visible`→`clip/visible`; `clip/clip`→`clip/clip`; `clip/hidden|auto|scroll` stayed `clip/...`; `auto/visible`→`auto/auto`; `scroll/visible`→`scroll/auto`; all other pairs unchanged. hidden vs clip: `scrollTop=100` accepted by `hidden`/`auto`, rejected by `clip` (0) while `scrollHeight` was 300 for both; focusing offscreen button scrolled `hidden` (`scrollTop` 171.2, horizontal 160.8) and `clip` stayed 0 with focus true; `hidden`/`auto` establish BFC (margin collapse blocked, float contained height 40) and `clip` does not (collapse through, float escaped height 0). `overflow-clip-margin`: `0px` clips at padding box, `10px`/`20px` extend, `content-box 10px` clips earlier, `border-box 10px` extends from border box, `padding-box 10px` serializes `10px`. Non-positioned `overflow:hidden` did not clip an abs child relative to the ICB; `position:relative` clipper did. Root: `html{overflow-x:hidden}` computed `hidden/auto`, body `visible/visible`, `window.scrollTo(300,200)` worked; wheel blocked by `html{overflow:hidden}`, `html{overflow:clip}`, `body{overflow:hidden;height:100%}`. Spec discrepancy: CSS Overflow 3 says `clip` computes to `hidden` when the other axis is neither visible nor clip; Chromium 158 kept `clip` and clip behavior.
- **CSS.10.06 · Scroll containers.** Live real-wheel chaining: inner scroller at max + wheel 300 → `overscroll-behavior: auto` pageY 300; `contain` pageY 0; `none` pageY 0. `scroll-snap-type: x mandatory; scroll-padding-left: 20px` snapped `scrollLeft` 130 → 180 (control 130.4). `scrollIntoView` with `scroll-padding-top: 20px` + `scroll-margin-top: 10px` → target 30px from scroller top (10px without padding). `scrollbar-gutter: stable` reserved 15px (`clientWidth` 185 vs 200; hidden 200). Wheel scroll lock: plain 300; `html{overflow:hidden}` 0; `html{overflow:hidden;height:100%}` 0; `body{overflow:hidden;height:100%}` 0; `html{overflow:clip}` 0. Modal inertness: page button and popover-outside-dialog button unfocusable, popover-inside button focusable. MDN/BCD (Dec 2026): `overscroll-behavior` values now `auto | chain | contain | none`; on non-overflowing scroll containers Chrome < 144, Firefox < 150 and Safari are partial; `scrollbar-gutter` C94/F97/S18.2.
- **CSS.10.07 · contain.** Live: auto-height content 50 → plain 50, `layout paint` 50, `size` 0; `size` + `contain-intrinsic-size: 80px 60px` → 60; `inline-size` + same intrinsic → 50; `paint` clipped overflowing badge (outside hit BODY vs control badge); `layout` and `paint` made fixed child size to 200×100 holder instead of 400×300 viewport; `layout paint` contained child `9999` below sibling `10`; `layout/paint/content` BFC (float height 40, margin collapse blocked holder top 0) while `plain`/`isolation`/`style` did not; `contain: style` scoped counters (inner counter 1 width 9 vs control 10 width 18) but not quotes (inner q width 176 = outer quotes in both scoped and control) in Chromium 158; `contain: paint` wrapper kept sticky sticking to outer scroller (delta 0); computed `contain` echoes `content`/`strict`/`layout paint`/`size`/`style`; `contain: inline-size` exists in Chromium 158.
- **CSS.10.08 · content-visibility.** Live: offscreen `auto` without intrinsic size height 0; with `contain-intrinsic-size: 500px` height 500; button focusable, focus revealed content (0 → 400); `hidden` button not focusable, height 0; `hidden` + `contain-intrinsic-size: 300px 200px` height 200, children not focusable, `inner.offsetParent` non-null; `contain-intrinsic-size: auto 500px` 500 → 400 in view → 400 after scroll away; `auto none` height 0; `auto`/`hidden` created stacking context and fixed CB (200×100 holder) while `visible` did not; `getComputedStyle().contain` reported `none` even for `auto`/`hidden`. BCD: `content-visibility` C85/F125/S18 (Safari `auto` partial before 26: find-in-page); `contain-intrinsic-size` C83/F107/S17; `auto` keyword C117/F117/S17.
- **CSS.10.09 · clip vs clip-path.** Live: legacy `clip: rect(0 50px 50px 0)` on static box computed the rect but hit tests ignored it; on `absolute` and `fixed` boxes it clipped hit testing; `clip: rect(auto, auto, auto, auto)` clipped nothing. `clip-path: inset(0 50% 50% 0)` clipped hit testing on a static box; `circle(50% at 50% 50%)` corner missed/center hit; `polygon()`/`path()` followed shapes. `clip-path: inset(0)` created a stacking context (child `9999` contained below sibling `10`); a `clip-path` parent stayed viewport-based for a fixed child (no fixed CB) yet clipped that fixed child's hit area. BCD: `clip-path` C55/F3.5/S9.1 (shapes C23/F54/S7); `overflow-clip-margin` C90/F102/Safari not supported.
- **CSS.10.10 · Sticky positioning constraints.** Live matrix as in the entry: baseline 0, `top:10px` 10, no inset −100, `bottom:0` 0, top+bottom 10 (top wins across scroll positions), short 30px parent −100, wrapper `hidden` −100, wrapper `auto` −100, wrapper `clip` 0, wrapper `contain:paint` 0, wrapper `transform` 0, horizontal `left:0` 0, sticky `<th>` 0, scroller `overflow:hidden` + programmatic `scrollTop=100` 0, `scroll-padding-top:20px` 0. Body/html: plain, body-only `overflow-x:hidden`, html-only `overflow-x:hidden`, body `clip`, html `clip` all stuck (0); both html and body `overflow-x:hidden` → −100. Sticky holder with `z-index:auto` contained child `9999` below sibling `1`. BCD: `position: sticky` C56/F32/S13 (7 prefixed); sticky table elements C56/F59/S8.
- **CSS.10.11 · Paint order.** Live: abs `z-index:auto` label above later static sibling, below later relative sibling and later `opacity:.99` sibling (tree order among phase 6); fixed `z-index:auto` below later absolute `z-index:1`; float above block background; inline background above block background; parent outline under `z-index:1` child (Chromium in-band); negative `-1` child hit order `parent, BODY, label` non-isolated vs `label, parent` isolated; positioned `z-index:0` above negative `-1`; flex `order:2` earlier-DOM red above `order:1` blue; static flex items `z-index:2` vs `1` honored; grid items likewise; modal dialog and popover above fixed `z-index:9999`. Spec: CSS 2.1 Appendix E phases; CSS Position 4 outlines UA choice (recommended out-of-band).

### Corrections to the compact §10 ledger (main file unchanged)

- `CSS.10.01` (ledger line): "`z-index` does nothing on static elements" is only true for non-flex/grid boxes. `z-index` applies to positioned boxes **and** flex/grid items (even `position: static`); it must be a non-`auto` integer to create a stacking context, and `fixed`/`sticky` create one even with `auto`. Fails example stands, with the explanation that values compare only within one stacking context.
- `CSS.10.02` (ledger line): the trigger list is incomplete. Add: `position: fixed`/`sticky` always; flex/grid item with `z-index ≠ auto`; `mix-blend-mode`; `clip-path`; `mask`; `transform`/`scale`/`rotate`/`translate`/`filter`/`backdrop-filter`/`perspective`; `isolation: isolate`; `will-change` naming any of those; `contain: layout|paint|content|strict`; `content-visibility: auto|hidden`; top layer (modal dialog, popover, fullscreen); animation of a stacking property with `fill-mode: forwards`. `container-type` is **not** a trigger (Dec 2026 spec applies style + size/inline-size containment only; verified Chromium 158). Also note that `transform`, `filter`, `backdrop-filter`, `perspective`, `will-change: transform`, `contain: layout|paint` and `content-visibility: auto|hidden` create a containing block for fixed descendants; `clip-path`/`mask` do not.
- `CSS.10.04` (ledger line): the scale is valid only within one stacking context; portal components to a shared root context, and keep top-layer UI (`dialog.showModal()`, popover, fullscreen) outside the scale — top layer beats any z-index and is ordered LIFO, not by tokens. Fails example extends to a token that loses inside a lower stacking context.
- `CSS.10.05` (ledger line): "`overflow-x: hidden` also clipping `overflow-y`" is wrong. `overflow-x: hidden` forces computed `overflow-y: auto` (a vertical scroll container). Use `overflow-x: clip` (with `overflow-y: visible`) for one-axis clipping. Also: `hidden` still scrolls programmatically and on focus; `clip` never scrolls and makes hidden focusable content unreachable; `hidden` establishes a BFC, `clip` does not; Chromium 158 keeps `clip` when paired with a non-visible axis (spec says it computes to `hidden`).
- `CSS.10.06` (ledger line): `overscroll-behavior` applies only to scroll containers, and on scroll containers with no scrollable overflow it had no effect in Chrome < 144 / Firefox < 150 and is still partial in Safari 16+ (Dec 2026); a non-overflowing `overflow: hidden` container now counts as always at its boundary so `contain`/`none` can block chaining to ancestors. It is not a scroll lock — pair it with a root scroll lock or `inert`/modal dialog. Scrollable regions that must be keyboard-operable need `tabindex="0"`, a role and a name.
- `CSS.10.07` (ledger line): "contained elements that depend on outside sizing collapse" belongs to `contain: size` (and `inline-size`), not `contain: layout paint`. The real failures of `layout paint` are: clipping overflowing popovers/badges/focus rings (from `paint`), trapping fixed/abs descendants in a new containing block, and creating a new stacking context. `contain: layout paint` leaves auto height intact (content height 50 stays 50; only `contain: size` gives 0).
- `CSS.10.10` (ledger line): a sticky element does not strictly need a scrolling ancestor — the viewport is the fallback scrollport. It needs: the nearest scrollport (nearest ancestor with `overflow: hidden|auto|scroll|overlay`, or the viewport), a non-`auto` inset threshold on the sticky axis, and a containing block with travel room. An ancestor `overflow: hidden`/`auto` breaks stickiness relative to an outer scroller because it becomes the scrollport; `overflow: clip` does not; `contain: paint` does not. Sticky always creates a stacking context. Setting `overflow-x: hidden` on both `html` and `body` broke page-level sticky in Chromium 158 (either alone did not).
- `CSS.10.11` (ledger line): "later siblings paint above earlier ones" is true only within the same stacking phase and tree order. The failure example "an absolutely positioned label hidden behind a sibling's background" is not true for a later **static** sibling — the positioned `z-index: auto` label paints above it. It is covered only by a negative `z-index` arrangement (a negative `z-index` child sits behind its non-isolated parent's background), a later positioned/stacking-context sibling, or a higher stacking level. Paint phases: own background/borders → negative z-index children → in-flow blocks → floats → inline content → positioned `auto`/0 and zero-level contexts → positive z-index contexts. Outlines are UA-choice in-band vs out-of-band (Chromium painted a parent outline under a `z-index: 1` child); don't rely on outlines painting last.

### Durability into 2027

- **Stable:** the stacking-context concept and the paint-order algorithm (CSS 2.1 Appendix E / Position 4); `z-index` applying to positioned boxes and flex/grid items, with integers creating contexts and `auto` not; `isolation: isolate` as paint-only containment; `overflow: hidden` vs `clip` mechanics (scroll container vs non-scrollable, BFC vs not, padding box vs overflow clip edge); computed `visible` → `auto` coupling; clipping only applying to descendants whose containing block is inside the clipper; `contain` value semantics (`size`/`inline-size`/`layout`/`paint`/`style`, `content`, `strict`) and their stacking/containing-block/BFC side effects; `content-visibility: auto|hidden` skipping + `contain-intrinsic-size: auto` size memory; sticky constraints (nearest scrollport, non-auto inset, containing-block travel room, `overflow: clip` does not steal stickiness); top layer outranking all z-index; scroll chaining and `overscroll-behavior` on scroll containers.
- **Stable features with moving details:** browser support numbers and Baseline badges are Dec 2026 snapshots (most §10 features are now widely available, but Safari still lacks `overflow-clip-margin`, is partial on `overscroll-behavior` for non-overflowing scroll containers, and was partial on `content-visibility: auto` find-in-page before Safari 26); CSS Overflow 3/4, Position 4 (top layer/`overlay`/discrete transitions), Containment 3/4 and Conditional 5 are drafts whose details can shift; Chromium deviations observed here (`clip` computed value when paired with a non-visible axis; `contain: style` quote scoping); new stacking-context/top-layer triggers may appear (e.g. `view-transition-name`, overlay transitions/`@starting-style`, popover `hint`/`command` refinements, anchor positioning interactions).
- **Re-verify in 2027:** MDN BCD version numbers and Baseline badges for `overflow: clip`, `overflow-clip-margin`, `overscroll-behavior` (including the new `chain` value and non-overflowing-scroller support), `scrollbar-gutter`, `contain` (`inline-size`, `style` quote fix), `content-visibility` (`auto` find-in-page), `contain-intrinsic-size` (`auto` keyword), `position: sticky`, `dialog.showModal()`, popover and top layer; whether Chromium changes `overflow: clip` to compute to `hidden` when paired with a non-visible/non-clip axis; whether Chromium implements `contain: style` quote scoping; whether `container-type` gains/changes containment again; Firefox/Safari live checks for the trigger matrix, sticky/body-html behavior, `overflow: clip` focus behavior, and popover/dialog inertness; and the 2027 spec status of `view-transition-name` and other new stacking-context triggers.
