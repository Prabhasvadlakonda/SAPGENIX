# D04 · §4 Positioning & containing blocks — 11 concepts

### Concepts

1. `LAY.04.01` — **static** `[P1]`
2. `LAY.04.02` — **relative** `[P0]`
3. `LAY.04.03` — **absolute** `[P0]`
4. `LAY.04.04` — **Containing block** `[P0]`
5. `LAY.04.05` — **fixed** `[P1]`
6. `LAY.04.06` — **sticky** `[P0]`
7. `LAY.04.07` — **inset shorthand** `[P1]`
8. `LAY.04.08` — **Overlay positioning** `[P0]`
9. `LAY.04.09` — **Popover API and top layer** `[P1]`
10. `LAY.04.10` — **Safe area insets** `[P2]`
11. `LAY.04.11` — **Positioning debugging** `[P1]`

### Quick Reference

- `LAY.04.01` **static** [P1] · Why: the default normal-flow value, not a positioning reference. Apply: leave elements static unless a positioned ancestor is needed; use `relative`, `absolute`, `fixed`, or `sticky` (or a containing-block-forming property) deliberately. Fails: expecting a static parent to contain an `absolute` child—static is not positioned and does not establish its containing block; adding `position: relative` to every wrapper by habit creates unnecessary containing blocks and stacking side effects.
- `LAY.04.02` **relative** [P0] · Why: shifts an element visually without removing it from normal flow, and can anchor `absolute` descendants. Apply: use it as a containing block for positioned children; keep offsets small because the original space remains reserved; use `transform` for purely visual movement. Fails: a large offset leaves a hole in the layout and can overlap siblings; `relative` does not create a containing block for `fixed` descendants by itself.
- `LAY.04.03` **absolute** [P0] · Why: precise out-of-flow placement against a containing block. Apply: position against the nearest non-static ancestor or a containing-block-forming ancestor (`transform`, `filter`, `contain: layout`/`paint`, etc.); if none exists, it resolves against the initial containing block (ICB), not the viewport; `inset: 0` can stretch it to fill the containing block, and `inset-inline-end` anchors on the inline end. Fails: believing it always needs a positioned ancestor or that it is viewport-fixed—`fixed` is the viewport-anchored value.
- `LAY.04.04` **Containing block** [P0] · Why: `absolute` and `fixed` resolve offsets and percentages against a containing block, not always the viewport. Apply: non-static `position` creates a containing block for `absolute` only; `transform` (including `rotate`/`scale`/`translate`), `perspective`, `filter`, `backdrop-filter`, `contain: layout|paint|strict|content`, `will-change` naming one of those, and `content-visibility: auto` create one for both `absolute` and `fixed` descendants. Fails: a tooltip positioned relative to a transformed, filtered, or contained card; `container-type` no longer creates a containing block in current browsers (Chrome/Edge 129+, Firefox 133+, Safari 18.4+).
- `LAY.04.05` **fixed** [P1] · Why: viewport-anchored chrome that stays put while scrolling. Apply: headers, FABs, and bottom bars; reserve space with `padding-bottom`/`scroll-padding-bottom` so they do not cover content; respect `env(safe-area-inset-*)` and dynamic mobile viewports; remember an ancestor with `transform`, `filter`, `contain`, `will-change`, or `content-visibility: auto` traps fixed positioning. Fails: a fixed footer covering the last form field; a fixed element positioned against a transformed ancestor instead of the viewport; ignoring mobile browser chrome and safe areas.
- `LAY.04.06` **sticky** [P0] · Why: headers and columns that follow scroll while remaining in flow. Apply: set a non-auto inset on the scroll axis (`top: 0` or `inset-block-start: 0`); give the sticky element room to travel inside its parent and use `align-self: start`/`flex-start` if a flex or grid parent stretches it; keep the nearest scroll container as the page or intended pane. Fails: `overflow: hidden`, `auto`, or `scroll` on an ancestor (including `overflow-x: hidden`, which computes the other axis to `auto`) makes that ancestor the scroll container and breaks page-level sticky; `overflow: clip` does not create a scroll container and does not break sticky; missing insets make sticky behave like `relative`.
- `LAY.04.07` **inset shorthand** [P1] · Why: concise physical shorthand for `top`/`right`/`bottom`/`left`, not a logical property. Apply: `inset: 0` for all sides; use `inset-inline`, `inset-inline-start`, or `inset-block-start` for writing-mode- and RTL-aware anchoring. Fails: expecting `inset` to flip in RTL or vertical writing modes; `left`/`right` pairs that break in RTL; applying inset properties to non-positioned elements, where they have no effect.
- `LAY.04.08` **Overlay positioning** [P0] · Why: dropdowns, tooltips, and menus must not clip or land offscreen. Apply: render in the top layer (`popover` or modal `<dialog>`) or a portal outside clipping/stacking ancestors; CSS anchor positioning (`anchor-name`, `position-anchor`, `position-area`, `position-try-fallbacks`) is available as a progressive enhancement where supported, with JavaScript-based flipping and scroll/resize updates as fallback. Fails: a dropdown clipped by `overflow: hidden` or trapped in a stacking context; positioning against the trigger without edge fallback logic; relying on anchor positioning as widely available in 2027.
- `LAY.04.09` **Popover API and top layer** [P1] · Why: native top-layer overlays escape ancestor clipping, stacking contexts, and fixed containing-block traps. Apply: `popover` (`auto` or `manual`) with `popovertarget` or `showPopover()`/`hidePopover()`; use `popover="hint"` only as progressive enhancement (limited availability: Chrome/Edge 151+, Firefox 153+, not Safari stable as of late 2026); use `<dialog>.showModal()` for modal dialogs with focus trapping and an inert background. Fails: z-index escalation instead of using the top layer; expecting a popover to provide modal semantics; depending on `popover="hint"` across browsers. Baseline 2025 newly available since January 2025, expected widely available July 2027.
- `LAY.04.10` **Safe area insets** [P2] · Why: keeps fixed and sticky controls clear of notches and home indicators. Apply: add `viewport-fit=cover` to the viewport meta tag; use `padding-bottom: max(1rem, env(safe-area-inset-bottom, 0px))` or `calc(1rem + env(safe-area-inset-bottom, 0px))` when spacing should add, with a plain `padding` fallback declaration first; handle top/left/right insets in landscape. Fails: `padding-bottom: env(safe-area-inset-bottom)` directly, which becomes `0px` on non-notched devices; omitting the `0px` fallback and preceding plain padding rule; forgetting `viewport-fit=cover`, which leaves insets at zero.
- `LAY.04.11` **Positioning debugging** [P1] · Why: unexpected placement usually comes from the containing block, a clipping or scroll ancestor, an inset, or a stacking context. Apply: inspect computed `position`, offsets, and ancestors for `transform`, `filter`, `backdrop-filter`, `perspective`, `contain`, `will-change`, and `content-visibility`; for sticky, check the nearest scroll container (`overflow: hidden`/`auto`/`scroll`), a non-auto inset, and parent height; check top layer and `z-index`. Fails: adding `!important` or raising `z-index` when an ancestor transform/filter/contain created the containing block; guessing at sticky fixes instead of checking overflow, inset, and available room.

### §4 Reference Article — Positioning and containing blocks

> **Scope.** This section covers positioning and containing blocks, `LAY.04.01` through `LAY.04.11`: how `static`, `relative`, `absolute`, `fixed`, and `sticky` place boxes, what establishes a containing block for each, and how logical insets, top-layer overlays, safe-area insets, and systematic debugging keep layouts predictable. It explains when an element stays in flow and reserves its space, when it is taken out of flow so siblings lay out as if it were absent, and why the browser chooses a particular containing block or scroll container.

### How the Concepts Fit Together

1. **Default static flow:** Every element starts with `position: static` and lives in normal flow, the default layout model where boxes participate in their parent's layout and reserve space. Static elements ignore inset offsets and are not positioned elements; an element is positioned only when its `position` value is something other than `static`.
2. **Relative anchors:** `position: relative` keeps an element in normal flow while letting it shift visually with inset offsets. Because it is positioned, it also acts as a containing block for any absolutely positioned children, making it the usual anchor wrapper for badges, menus, and overlays.
3. **Containing block resolution:** A containing block is the reference rectangle that a box uses to resolve its offsets and percentage sizes. An absolutely positioned box uses the nearest non-static positioned ancestor or containing-block-forming ancestor, falling back to the initial containing block (ICB), the viewport-sized rectangle at the document origin that scrolls with the page; a fixed box uses the viewport (the visible browser window) unless an ancestor traps it with a property such as `transform`, `filter`, or `contain: paint`.
4. **Absolute, fixed, and sticky placement:** Absolute and fixed boxes are taken out of flow and positioned against a containing block, while sticky stays in flow and pins inside its parent once scrolling reaches a non-auto inset threshold. Sticky attaches to the nearest scroll container, an ancestor with `overflow` set to `hidden`, `auto`, or `scroll`; `overflow: visible` and `overflow: clip` do not create one.
5. **Logical insets and top-layer overlays:** The `inset` shorthand controls physical `top`/`right`/`bottom`/`left` edges, while logical properties such as `inset-inline` and `inset-block-start` follow writing mode and RTL direction. Overlays can be anchored to a trigger or rendered in the top layer, a browser-managed layer painted above the document so elements escape ancestor clipping, overflow, and stacking contexts, which are isolated groups that control paint order and `z-index`.
6. **Safe areas and debugging:** `env(safe-area-inset-*)` with `viewport-fit=cover` keeps fixed and sticky controls clear of notches and home indicators, while systematic debugging checks computed `position`, insets, overflow, transforms, filters, containment, and top-layer status before touching `z-index` or `!important`.

**Useful distinctions:**
- **In flow vs out of flow:** `static`, `relative`, and `sticky` stay in normal flow and reserve space; `absolute` and `fixed` are removed from flow, so siblings close up and parents ignore their size.
- **Positioned ancestor vs containing-block-forming property:** Any non-static `position` creates a containing block for `absolute` descendants. Properties such as `transform`, `filter`, `backdrop-filter`, `perspective`, `contain: layout`/`paint`, relevant `will-change`, and `content-visibility: auto` create one for both `absolute` and `fixed` descendants; `container-type` no longer does.
- **Initial containing block vs viewport:** An absolute element with no containing-block ancestor resolves against the ICB and scrolls with the document. A fixed element resolves against the viewport and stays put on screen unless an ancestor captures it as a fixed containing block.
- **Absolute vs fixed vs sticky:** Absolute anchors to its nearest containing block, fixed anchors to the viewport by default, and sticky stays in flow while pinning to an inset inside its parent and nearest scroll container.
- **`overflow: hidden` vs `overflow: clip` for sticky:** `hidden`, `auto`, and `scroll` create scroll containers and can capture a sticky element; `clip` clips content without creating a scroll container, so sticky children keep sticking to the real scrolling ancestor.

---

### Concept 1 · LAY.04.01 — Default Flow with position: static [P1]

> **In one line:** `position: static` is the default normal-flow behavior: the element stays in flow, reserves its space, and does not anchor absolutely positioned children.

**What it is.** `position: static` is the initial value of the `position` property for every element. A static box stays in normal flow, meaning it participates in its parent's layout and reserves the space required by its width, height, margins, borders, and content. Static elements are not positioned, so inset offsets such as `top` and `left` have no effect, and they do not establish a containing block (the reference rectangle positioned descendants resolve against) for absolutely positioned children.

**Why it matters.** Most of a page should remain static because normal flow keeps the document predictable and preserves the order that keyboard, screen-reader, and pointer users follow. Confusing static with a positioning reference leads to absolute children escaping to a distant ancestor or to the initial containing block at the page origin. Reflexively adding `position: relative` to every wrapper also creates unnecessary containing blocks and stacking side effects, making later layout bugs harder to trace.

**What it does.**
- Remains in flow, reserves space, and is laid out by normal block, inline, flex, grid, or table rules.
- Ignores `top`, `right`, `bottom`, `left`, and logical inset properties because it is not positioned.
- Does not establish a containing block for absolutely positioned descendants; the browser skips static ancestors unless they form a containing block through another property.
- Can still be a flex or grid item or container; changing `display` does not make an element positioned.

**How it works.** The browser places static boxes according to their parent's layout rules: block boxes stack vertically, inline boxes flow into line boxes, and flex or grid containers size and arrange items in tracks. Because the box is not positioned, there is no offset step, so any inset declaration is ignored. When the browser later searches for a containing block for an absolute descendant, it walks up the ancestor chain and skips static boxes unless one has a containing-block-forming property such as `transform`, `filter`, `contain: layout` or `paint`, relevant `will-change`, or `content-visibility: auto`.

```css
/* Default: leave the element static and in normal flow */
.card {
  padding: 1rem;
  border: 1px solid #d0d7de;
}

/* Add position only where an anchor is deliberate */
.badge-host {
  position: relative; /* containing block for positioned children */
}
```

**How it helps (Real-world use).** Use static for nearly all page content: headings, paragraphs, form fields, tables, footer links, and cards inside flex or grid layouts. Add another positioning value only where an element actually needs to anchor positioned children or shift its own placement, such as a card that holds a corner badge.

**Common pitfalls.**
- **Wrong:** `position: static` combined with `top: 12px` to nudge an element → **Why it breaks:** inset offsets have no effect on a non-positioned box → **Right fix:** use `position: relative` for a small visual shift, or margin, padding, or grid/flex alignment when the goal is to change layout space.
- **Wrong:** a card left static while an absolute badge expects the card as its anchor → **Why it breaks:** the card is not a containing block, so the badge resolves against a farther positioned or containing-block-forming ancestor, or the initial containing block → **Right fix:** make the card `position: relative` or otherwise establish a deliberate containing block.
- **Wrong:** adding `position: relative` to every wrapper out of habit → **Why it breaks:** each wrapper becomes a containing block for absolute descendants and can change stacking behavior even when no offsets are used → **Right fix:** position only the anchor wrappers that actually need to contain positioned children.

---

### Concept 2 · LAY.04.02 — Relative Positioning [P0]

> **In one line:** `position: relative` keeps an element in normal flow while letting it shift visually and act as a containing block for absolute descendants.

**What it is.** `position: relative` positions an element relative to its own normal place while keeping it in flow. The element can be shifted with `top`, `right`, `bottom`, `left`, or logical inset properties, but those offsets are visual only: the original space stays reserved in the layout. A relative element also becomes a containing block for absolutely positioned descendants, which is why it is commonly used as an anchor wrapper.

**Why it matters.** Relative positioning is the simplest way to create an anchor for a badge, menu, or overlay inside a card without breaking the surrounding layout. Because offsets do not reflow siblings, it is also useful for tiny optical tweaks and decorative shifts. The tradeoff is that large offsets leave a hole behind and can overlap neighboring content, so relative positioning is not a substitute for margin, padding, grid, or flex sizing.

**What it does.**
- Stays in normal flow and keeps its original space reserved; siblings and parent layout do not move when offsets change.
- Shifts the rendered box visually relative to its normal position using physical or logical inset properties.
- Establishes a containing block for absolutely positioned descendants, which resolve against its padding box, even when no offsets are set.
- Does not establish a containing block for fixed descendants by itself; it can also take `z-index`, and a non-auto `z-index` creates a stacking context.

**How it works.** Layout first places the element at its normal position in the document flow. The browser then offsets the painted and hit-tested box using the inset values while leaving the original flow footprint in place, so later content stays where it was. If the element is the nearest positioned ancestor of an absolute child, that child's offsets resolve against the relative element's padding box along with its visual shift. Fixed descendants ignore the relative element unless it also has a property such as `transform`, `filter`, or `contain: paint` that creates a fixed containing block.

```css
.card {
  position: relative; /* anchor for the corner badge */
  padding: 1rem;
}
.card__badge {
  position: absolute;
  top: 0.5rem;
  inset-inline-end: 0.5rem; /* logical, RTL-safe */
}
.card--nudge { position: relative; top: -1px; } /* visual tweak only */
```

**How it helps (Real-world use).** Use relative on cards and input wrappers that contain corner badges, status dots, dropdown triggers, or overlay buttons. Use tiny relative offsets for optical alignment of icons, underlines, or validation markers. Avoid relative when the goal is to change how much space an element occupies in the layout.

**Common pitfalls.**
- **Wrong:** a large `top: 40px` or `left: 60px` on a relative element to move it within the layout → **Why it breaks:** the original space stays reserved, leaving an empty hole and potentially overlapping siblings → **Right fix:** use margin, padding, grid, or flex when space should change; use `transform` for purely visual movement.
- **Wrong:** expecting a relative parent to trap a fixed child → **Why it breaks:** `position: relative` establishes a containing block for absolute descendants only, while fixed descendants still use the viewport unless another property traps them → **Right fix:** use `transform`, `filter`, `contain`, or another containing-block-forming property only when trapping is intentional, or render the overlay in the top layer or a portal instead.
- **Wrong:** using a relative `top` offset to make an element stay visible during scrolling → **Why it breaks:** a relative element scrolls normally with the document → **Right fix:** use `position: sticky` or `position: fixed`.

---

### Concept 3 · LAY.04.03 — Absolute Positioning [P0]

> **In one line:** `position: absolute` removes an element from normal flow and places it against its nearest containing block.

**What it is.** `position: absolute` takes an element out of flow and positions it against its containing block, the reference rectangle for its offsets and percentage sizes. Other elements lay out as if the absolute box did not exist, and the parent reserves no space for it. The containing block is the padding box of the nearest ancestor whose `position` is not `static` or that creates a containing block through another property; if no ancestor qualifies, the element resolves against the initial containing block (ICB), the viewport-sized rectangle at the document origin that scrolls with the page.

**Why it matters.** Absolute positioning is how badges sit on card corners, close buttons sit inside dialogs, and overlays cover images without shifting surrounding content. The common failures come from the containing block: a missing anchor makes the element resolve against a distant ancestor or the ICB, while a transformed or contained ancestor can capture it unexpectedly. Absolute elements also contribute nothing to parent height, so an absolute child can leave its container with no height at all.

**What it does.**
- Removes the box from normal flow; siblings close the gap and the parent's auto height ignores the element.
- Positions the box with `top`, `right`, `bottom`, `left`, or logical insets; `inset: 0` can stretch an auto-sized box to the containing block edges, and percentage sizes resolve against the containing block.
- Uses the nearest non-static positioned ancestor or containing-block-forming ancestor as its containing block, falling back to the ICB when none exists.
- Does not stay fixed to the viewport while scrolling; it scrolls with its containing block and document, unlike `fixed`.

**How it works.** The browser first removes the box from normal flow, so siblings close the gap and the parent's auto height ignores the box. It then walks up the ancestor chain to find the containing block: the nearest non-static positioned ancestor or an ancestor with a containing-block-forming property such as `transform`, `filter`, `backdrop-filter`, `perspective`, `contain: layout` or `paint`, relevant `will-change`, or `content-visibility: auto`, falling back to the ICB if none exists. Offsets are applied from that containing block, and auto widths and heights shrink or stretch depending on which insets are set. Because the containing block scrolls with the document unless it is the viewport, an absolute element normally scrolls away with the page.

```css
.card {
  position: relative; /* containing block for the badge */
  padding: 1rem;
}
.card__badge {
  position: absolute; /* removed from flow; no space reserved */
  top: 0.5rem;
  inset-inline-end: 0.5rem; /* logical corner offset */
}
```

**How it helps (Real-world use).** Use absolute for corner badges, avatar status dots, close buttons, carousel controls, hero text overlays, and decorative shapes inside a positioned card. Use it for tooltips and dropdown menus only when a top-layer or portal strategy is not needed, and always pair it with a deliberate containing block.

**Common pitfalls.**
- **Wrong:** an absolute badge with a static card as its intended parent → **Why it breaks:** the static card is skipped, so the badge resolves against a farther positioned ancestor or the initial containing block and may appear at the page corner → **Right fix:** set `position: relative` on the card or establish another deliberate containing block.
- **Wrong:** relying on an absolute child to give a container height → **Why it breaks:** out-of-flow boxes are not counted in normal-flow sizing, so the container can collapse → **Right fix:** give the container an explicit `min-height` or `aspect-ratio`, or keep sizing content in flow.
- **Wrong:** expecting an absolute element to stay pinned in the viewport while scrolling → **Why it breaks:** absolute elements scroll with their containing block and document → **Right fix:** use `fixed` for viewport anchoring, `sticky` for in-flow scroll pinning, or the top layer for overlays.

---

### Concept 4 · LAY.04.04 — Containing Block Resolution [P0]

> **In one line:** A containing block is the reference rectangle that positioned elements measure their offsets and percentage sizes against.

**What it is.** A containing block is the reference rectangle a box uses to resolve its offsets and percentage sizes. Every element has one: normal-flow boxes usually use the nearest block container or formatting-context ancestor, while `absolute` and `fixed` boxes look for special ancestors or fall back to the initial containing block or viewport. The initial containing block (ICB) is the viewport-sized rectangle that contains the root element at the document origin; it scrolls with the page, unlike the fixed-position viewport.

**Why it matters.** Containing blocks explain many positioning bugs that look mysterious: a tooltip that ignores its button, a fixed header that scrolls away inside an animated wrapper, or a dropdown clipped by a card. Properties such as `transform`, `filter`, and `contain: layout` or `paint` create containing blocks for both absolute and fixed descendants, so adding an animation or containment feature for performance can silently change what a child positions against. Knowing the rules lets you choose the right anchor deliberately and debug layout problems with confidence.

**What it does.**

| Element's `position` | Containing block used | What establishes it |
| --- | --- | --- |
| `static`, `relative`, `sticky` | Content box of the nearest block container or formatting-context ancestor. | Normal layout structure such as a block, flex, grid, or table container. |
| `absolute` | Padding box of the nearest positioned or containing-block-forming ancestor; otherwise the initial containing block (ICB). | Any non-static `position` (`relative`, `absolute`, `fixed`, or `sticky`), or a containing-block-forming property listed below. |
| `fixed` | Viewport by default; otherwise the nearest ancestor that forms a fixed containing block. | `transform`, `perspective`, `filter`, `backdrop-filter`, `contain: layout` or `paint`, relevant `will-change`, or `content-visibility: auto`. A non-static `position` alone does not trap `fixed`. |

- For absolutely and fixed positioned boxes, offsets and percentage `width`, `height`, `padding`, and `margin` resolve against the containing block.
- These properties create a containing block for both `absolute` and `fixed` descendants: `transform` (including individual `rotate`, `scale`, and `translate`), `perspective`, `filter`, `backdrop-filter`, `contain: layout`, `paint`, `strict`, or `content`, `will-change` naming one of those properties, and `content-visibility: auto`.
- `container-type: inline-size` or `size` no longer creates a containing block for absolute or fixed descendants in current browsers; top-layer elements such as popovers and modal dialogs escape ancestor containing-block traps for their own layout.

**How it works.** The browser chooses a containing block before solving offsets. It checks the element's `position`: normal-flow boxes use their nearest block-container or formatting-context ancestor, absolute boxes walk up for a non-static positioned or containing-block-forming ancestor and fall back to the ICB, and fixed boxes use the viewport unless an ancestor establishes a fixed containing block. Once chosen, that rectangle's padding box becomes the origin for offsets and the base for percentages. A transformed, filtered, or contained ancestor therefore changes geometry for every positioned descendant inside it, while a top-layer element is laid out outside that ancestor trap.

```css
/* .card is the badge's containing block */
.card {
  position: relative;
}
.card__badge {
  position: absolute; /* resolves against .card's padding box */
  top: 0.5rem; inset-inline-end: 0.5rem;
}
/* Avoid transform/filter on ancestors unless fixed children should be trapped */
```

**How it helps (Real-world use).** Anchoring a tooltip or dropdown trigger to its button uses a relative containing block; if a card around it has a hover `transform`, that card becomes the containing block and can pull the overlay along with it. Fixed headers and modals need the viewport as their containing block, so they are easiest to keep predictable by rendering them in the top layer or outside transformed animated wrappers. Absolute badges and overlays should name their intended containing block explicitly with `position: relative` on the right wrapper.

**Common pitfalls.**
- **Wrong:** a fixed tooltip inside a card with `transform: translateY(-4px)` on hover → **Why it breaks:** the transform creates a containing block for fixed descendants, so the tooltip positions against the card and scrolls with it instead of staying in the viewport → **Right fix:** render the overlay in the top layer or a portal outside the transformed ancestor, or animate an inner wrapper instead of the ancestor.
- **Wrong:** assuming only `position: relative` creates a containing block for absolute children → **Why it breaks:** `transform`, `filter`, `backdrop-filter`, `perspective`, `contain: layout` or `paint`, relevant `will-change`, and `content-visibility: auto` also create one, so the child may anchor to an unexpected ancestor → **Right fix:** inspect the ancestor chain and set the intended nearest anchor deliberately.
- **Wrong:** using `container-type: inline-size` as a containing block for positioned children → **Why it breaks:** current browsers dropped layout containment from `container-type`, so it no longer traps absolute or fixed descendants → **Right fix:** add `position: relative` or another deliberate containing-block property, and test older browsers that still trap fixed children.

**2027 / Browser note.** `container-type` stopped creating containing blocks for absolute and fixed descendants in Chrome and Edge 129+, Firefox 133+, and Safari 18.4+; older browsers in a support matrix may still trap fixed children, so test both behaviors. Top-layer elements such as popovers and modal dialogs are laid out outside ancestor containing-block traps: if their `position` is fixed, their containing block is the viewport; otherwise it is the initial containing block.

---

### Concept 5 · LAY.04.05 — Fixed Positioning [P1]

> **In one line:** `position: fixed` removes an element from normal flow and pins it to the viewport so it stays put while the page scrolls.

**What it is.** `position: fixed` takes an element out of normal flow and anchors it to the viewport, so it remains in the same place on screen while the document scrolls. It behaves like absolute positioning except that its default containing block is the viewport, meaning the visible browser window in continuous media or the page area when printing. An ancestor with a containing-block-forming property such as `transform`, `filter`, or `contain: paint` can capture a fixed element and make it scroll with that ancestor instead.

**Why it matters.** Fixed positioning keeps high-value controls visible without JavaScript: top navigation, floating action buttons, bottom mobile bars, chat launchers, and modal backdrops. Without care, fixed elements cover page content, break inside transformed wrappers, or collide with mobile home indicators and resizing browser chrome. Reserving space and using top-layer overlays when appropriate keeps the convenience without hiding content.

**What it does.**
- Removes the box from normal flow and anchors it to the viewport; offsets and percentage sizes resolve against the viewport, and the element stays in place while the document scrolls.
- Uses the viewport as its containing block unless an ancestor has `transform`, `filter`, `backdrop-filter`, `perspective`, `contain: layout` or `paint`, relevant `will-change`, or `content-visibility: auto`, in which case that ancestor traps it.
- Always creates a new stacking context and participates in positioned layering; top-layer elements such as popovers and modal dialogs escape ancestor traps and use the viewport as their containing block when fixed.
- Reserves no space in normal flow, so surrounding content needs padding or scroll padding and fixed UI needs safe-area and mobile viewport handling.

**How it works.** The browser removes the box from normal flow and selects the viewport as its containing block unless it finds a closer ancestor that establishes a fixed containing block. It resolves offsets against that containing block and paints the element in its own stacking context while scrolling leaves its viewport position unchanged. On mobile, the viewport can resize as browser toolbars appear or the virtual keyboard opens, so fixed layouts should use dynamic viewport units and safe-area insets while testing focus and keyboard states. If the element is promoted to the top layer, such as a popover or modal dialog, ancestor clipping and containing-block traps no longer affect its placement.

```css
.mobile-cta {
  position: fixed;
  inset-inline: 0; /* viewport width */
  bottom: 0;
  padding: 0.75rem 1rem max(0.75rem, env(safe-area-inset-bottom, 0px));
}
body {
  /* Reserve space so the bar never covers the last form field */
  padding-bottom: calc(4rem + env(safe-area-inset-bottom, 0px));
}
```

**How it helps (Real-world use).** Use fixed for persistent top app bars, floating action buttons, bottom navigation bars, mobile call-to-action bars, and chat launchers. Use a fixed full-screen backdrop only for overlays that should cover the viewport, and prefer top-layer popover or modal dialog elements for menus and dialogs. Always verify that fixed UI does not cover the last form field, footer link, or safe-area content.

**Common pitfalls.**
- **Wrong:** a fixed bottom bar with no bottom page padding → **Why it breaks:** the bar covers the last form field or footer content because it takes no space in flow → **Right fix:** reserve bottom space on the page or scroll container equal to the bar height plus `env(safe-area-inset-bottom, 0px)`, and use `scroll-padding-bottom` for focused controls.
- **Wrong:** a fixed header inside a transformed or animated ancestor → **Why it breaks:** the transformed, filtered, or contained ancestor becomes the fixed containing block, so the header scrolls away with that section or lands inside it → **Right fix:** move the element outside the trapping ancestor, remove the unnecessary containing-block property, or use the top layer; for an in-content header that should stay in flow, consider `position: sticky`.
- **Wrong:** a fixed full-height element using `100vh` and ignoring safe areas on mobile → **Why it breaks:** mobile browser toolbars, the virtual keyboard, and the home indicator can clip or shift the element → **Right fix:** use `100dvh` for dynamic full-height layouts, keep a plain fallback, and add `env(safe-area-inset-*, 0px)` padding where fixed UI meets screen edges.

**2027 / Browser note.** Dynamic viewport units (`dvh`, `svh`, and `lvh`) are Baseline widely available in 2027: use `100dvh` for fixed full-height layouts that should track mobile toolbars, and `100svh` when the layout must stay within the smallest viewport. Safe-area `env(safe-area-inset-*)` values and top-layer overlays such as popovers and modal dialogs are standard in current browsers; keep a plain `100vh` fallback declaration only where older browsers matter.

---

### Concept 6 · LAY.04.06 — Sticky Positioning [P0]

> **In one line:** `position: sticky` stays in normal flow but pins at a chosen inset once scrolling reaches its threshold, inside its parent and nearest scroll container.

**What it is.** `position: sticky` is a hybrid of relative and fixed positioning: the element scrolls normally with the page until it reaches an inset threshold, then sticks in place inside its nearest scroll container. A scroll container is the nearest ancestor with `overflow` set to `hidden`, `auto`, or `scroll`; `overflow: visible` and `overflow: clip` do not create one. The element keeps its space in flow, can only stick while its parent's box remains visible, and needs a non-auto inset such as `top: 0` on the scrolling axis.

**Why it matters.** Sticky positioning keeps context visible while scrolling, such as table column headers, section navigation, or a sidebar summary, without removing the element from the document flow. It is often preferable to fixed positioning because it stays inside its parent and leaves layout space reserved. Most sticky bugs come from a missing inset, an ancestor that accidentally becomes a scroll container, or a parent that gives the element no room to travel.

**What it does.**
- Stays in normal flow and reserves space, then pins at its inset threshold while its containing block remains visible; if both insets on the scrolling axis are `auto`, it behaves like `relative`.
- Requires a non-auto inset on the scroll axis, such as `top: 0`, `bottom: 1rem`, `inset-block-start: 0`, or `inset-block-end: 0`.
- Sticks relative to the nearest scroll container and within its parent's bounds; an ancestor with `overflow: hidden`, `auto`, or `scroll` captures it, while `overflow: visible` and `overflow: clip` do not.
- Creates its own stacking context, and `overflow-x: hidden` on an ancestor computes the other axis to `auto`, accidentally creating a two-axis scroll container.

**How it works.** The browser lays the element out in normal flow and identifies its nearest scroll container and containing block. As the scroll container scrolls, the element behaves like relative positioning until the distance to the inset threshold is reached; then it behaves like fixed positioning within the scroll container's visible area, staying at that inset while the containing block is still visible. Once the opposite edge of the parent passes, the sticky element is carried away with the parent. If the nearest scroll container is an `overflow: hidden` wrapper that never scrolls, the element never sticks to the page.

```css
.table-scroll {
  overflow-x: auto; /* intentional scroll container */
  overflow-y: auto;
  max-height: 24rem;
}
.table-scroll th {
  position: sticky;
  top: 0; /* required non-auto inset on the scroll axis */
  background: Canvas; /* keep header readable over rows */
}
```

**How it helps (Real-world use).** Use sticky for table header rows inside a scrolling table, documentation sidebars or tables of contents, category headers in long lists, and form action bars kept at the bottom of a scrollable panel. Keep each sticky element inside a parent tall enough for it to travel, and make the intended scroll container explicit.

**Common pitfalls.**
- **Wrong:** a sticky header inside a card or wrapper with `overflow: hidden` added for rounded corners → **Why it breaks:** the wrapper becomes a scroll container that never scrolls, so the sticky element sticks inside the wrapper and scrolls away with it → **Right fix:** change the wrapper to `overflow: clip` when only clipping is needed, or replace `overflow-x: hidden` with `overflow-x: clip`.
- **Wrong:** `position: sticky` with no `top`, `bottom`, or other inset on the scrolling axis → **Why it breaks:** both inset properties on that axis remain `auto`, so the element behaves like `position: relative` and never pins → **Right fix:** set `top: 0` or `inset-block-start: 0` for a sticky header, or `bottom: 0` for a sticky footer.
- **Wrong:** a sticky element stretched to full height by a flex or grid parent, or placed in a parent the same height as the element → **Why it breaks:** there is no room for the element to travel inside its containing block → **Right fix:** make the parent taller than the sticky element and set `align-self: start` or `align-self: flex-start` so the parent does not stretch it.

**2027 / Browser note.** `overflow: clip` is the modern replacement for `overflow: hidden` when you only need to clip corners or content without creating a scroll container; it keeps sticky children attached to the real scrolling ancestor and is widely supported in 2027. Use logical sticky insets such as `inset-block-start` when layouts support vertical writing modes, and remember that `clip` still cuts off ordinary positioned children, so overlays that must escape clipping still need the top layer or a portal.

---

### Concept 7 · LAY.04.07 — Logical Insets and the `inset` Shorthand [P1]

> **In one line:** The `inset` shorthand sets physical `top`, `right`, `bottom`, and `left` offsets, while logical properties such as `inset-inline` and `inset-block-start` follow writing mode and RTL direction.

**What it is.** `inset` is a shorthand that sets the four physical offsets — `top`, `right`, `bottom`, and `left` — in one declaration using the familiar top/right/bottom/left value order. It is a physical property: its edges never flip with `direction` or writing mode. Logical inset properties — `inset-inline`, `inset-inline-start`, `inset-inline-end`, `inset-block`, `inset-block-start`, and `inset-block-end` — describe offsets along the inline and block axes of text, so they mirror automatically in RTL layouts and vertical writing modes.

**Why it matters.** In left-to-right-only layouts physical offsets look harmless, yet the same stylesheet used for Arabic, Hebrew, Persian, or vertical Japanese text pins controls to the wrong physical edge. Logical insets keep one rule set for left-to-right and right-to-left interfaces without duplicating every declaration for RTL. They also prevent quiet conflicts: mixing `left` and `inset-inline-start` in one component makes the result depend on cascade order because both resolve to the same physical edge.

**What it does.**
- `inset` expands to physical `top`/`right`/`bottom`/`left` longhands (taking one to four values); it has no effect on `position: static` boxes.
- `inset-inline` sets start and end offsets along the inline axis (left/right in horizontal LTR, right/left in horizontal RTL); `inset-block` sets top/bottom in horizontal writing modes and left/right in vertical ones.
- `inset-inline-start`/`inset-inline-end` and `inset-block-start`/`inset-block-end` apply one side and resolve at computed-value time against the element's writing mode and `direction`.
- Physical and logical insets target the same underlying edges, so the cascade decides which declaration wins for each side; `inset: 0` is a convenient reset for all four physical edges before setting a logical offset.

| Goal | Physical | Logical | In RTL or vertical text |
| --- | --- | --- | --- |
| Set all four edges | `inset` | No single shorthand; combine `inset-inline` and `inset-block` | `inset` stays top/right/bottom/left; the logical pair follows writing mode |
| Offset from the reading start | `left` | `inset-inline-start` | Moves to the right in RTL; maps to top/bottom in vertical writing modes |
| Offset from the reading end | `right` | `inset-inline-end` | Moves to the left in RTL |
| Offset from the block start | `top` | `inset-block-start` | Stays top in horizontal RTL; follows block direction in vertical modes |
| Offset from the block end | `bottom` | `inset-block-end` | Stays bottom in horizontal RTL |

**How it works.** Positioned boxes calculate offsets from their containing block's padding box, and browsers resolve both physical and logical inset declarations to physical top, right, bottom, and left values before layout. Logical longhands map through the element's writing mode (`writing-mode`) and base direction (`direction`), so the same `inset-inline-start: 1rem` becomes `left: 1rem` in horizontal LTR and `right: 1rem` in horizontal RTL. Shorthand declarations expand to longhands, and when physical and logical rules set the same physical side, the normal cascade — specificity, source order, and cascade layers — decides the winner. When both starts and ends are constrained on an oversized box, inset resolution rules determine which edge wins.

```css
.card {
  position: relative;
  padding: 1rem;
}
.card__close {
  position: absolute;
  inset-block-start: 0.5rem; /* top in horizontal writing modes */
  inset-inline-end: 0.5rem;  /* right in LTR, left in RTL */
}
.overlay {
  position: absolute;
  inset: 0; /* physical top/right/bottom/left reset */
}
```

**How it helps (Real-world use).** Close buttons and badges inside cards that must swap corners between English and Arabic or Hebrew interfaces; slide-over drawers and dropdowns anchored to the reading end of their trigger; vertical navigation, labels, or decorative vertical text in CJK writing modes that consistently use `inset-block-start` and `inset-inline`.

**Common pitfalls.**
- **Wrong:** positioning a close button with `left: 1rem` in a multilingual app → **Why it breaks:** `left` is physical, so in RTL it stays on the left edge while the rest of the interface mirrors → **Right fix:** use `inset-inline-end: 1rem` (or `inset-inline-start` for a leading control) so the control follows the reading direction.
- **Wrong:** setting `top: 0.5rem` in one rule and `inset-block-start: 1rem` in a later override → **Why it breaks:** both resolve to the same physical top edge in horizontal text, so the later cascade winner replaces the earlier value and maintaining both invites confusion → **Right fix:** choose physical or logical insets per component and override with the same model; clear all sides with `inset: auto` or the matching logical shorthands when resetting.
- **Wrong:** applying `inset` to an element whose `position` was never set → **Why it breaks:** inset properties apply only to positioned elements, so a static box ignores them → **Right fix:** add `position: relative` (or the appropriate positioned value) before applying offsets.

**2027 / Browser note.** Logical inset properties are widely supported in current browsers, so the practical risk is mixing models rather than availability: computed styles always show the resolved physical edges (`top`, `right`, `bottom`, `left`), which is what to inspect when an RTL or vertical-text offset behaves unexpectedly.

---

### Concept 8 · LAY.04.08 — Overlay Positioning [P0]

> **In one line:** Overlay positioning keeps dropdowns, tooltips, and menus anchored to their trigger, visible inside the viewport, and free from ancestor clipping or stacking traps.

**What it is.** Overlay positioning is the set of layout decisions that place a floating panel — a dropdown menu, select list, tooltip, context menu, or popover — near the control that opened it while keeping the panel fully on screen. It has three parts: anchoring the panel to its trigger, collision handling that flips or shifts the panel when the preferred side overflows the viewport, and rendering context that moves the panel out of clipping and stacking ancestors. CSS anchor positioning is the native browser feature for the first two parts; the top layer or a portal handles the third.

**Why it matters.** Overlays sit at the intersection of containing blocks, overflow clipping, and stacking contexts, so they are where layout bugs are most visible. A dropdown inside a rounded card with `overflow: hidden` gets cut off, a tooltip inside a transformed hover card anchors to the card instead of the page, and a menu near the bottom of the viewport disappears below the fold — and `z-index` cannot fix any of those. Users lose access to options or help text, and teams end up maintaining brittle JavaScript measurements for every menu.

**What it does.**
- Anchors the panel to its trigger: CSS anchor positioning names the trigger with `anchor-name` and attaches the panel with `position-anchor`, then places it with `position-area` or `anchor()` offsets; the fallback is a positioned wrapper or a JavaScript measurement library.
- Handles collisions: `position-try-fallbacks` with `@position-try` placements lets the browser try alternative sides when the preferred placement would overflow; JavaScript fallbacks measure the trigger and viewport and choose an alternative placement themselves.
- Escapes ancestor clipping and stacking: rendering via the top layer (a `popover` or modal `<dialog>`) or a portal at the end of `<body>` removes the panel from ancestor `overflow`, containing-block, and `z-index` traps while keeping it visually aligned to the trigger.
- Manages lifecycle and accessibility: wires the trigger with `aria-expanded`/`aria-controls` (or `aria-describedby` for tooltips), closes on Escape and outside click, repositions or closes on scroll and resize when the trigger moves, and returns focus to the trigger when a menu closes.

**How it works.** The browser needs the trigger rectangle, the panel size, and a placement preference. With CSS anchor positioning, the trigger declares `anchor-name: --trigger`, and the panel sets `position: absolute` or `fixed`, `position-anchor: --trigger`, and `position-area: bottom` to occupy the space below the anchor. If that placement would leave the viewport, the browser tries each entry in `position-try-fallbacks` in order — for example `flip-block` or a custom `@position-try` rule — and uses the first one that fits, without JavaScript layout math. In browsers without anchor positioning, the same component needs a positioned wrapper plus JavaScript that measures the trigger, sets offsets, and runs its own flip and shift logic; top-layer rendering via `popover` or a portal can be adopted independently of which placement technique is used.

```css
.trigger {
  anchor-name: --menu-trigger; /* declares the anchor */
}
.menu {
  position: absolute; /* or fixed when rendered in the top layer */
  position-anchor: --menu-trigger;
  position-area: bottom; /* preferred placement: below the trigger */
  position-try-fallbacks: flip-block; /* flip above if it would overflow */
}
```

**How it helps (Real-world use).** A header "Sort" dropdown that opens below its button but flips above when the table sits near the bottom of the viewport; a tooltip that stays attached to a help icon inside a scrolling form without being clipped by the fieldset; an overflow ("⋯") menu on the last row of a scrollable table that renders in the top layer so the table container cannot clip it.

**Common pitfalls.**
- **Wrong:** keeping an absolute dropdown inside a card and raising its `z-index` above sibling cards → **Why it breaks:** `z-index` only orders elements within the same stacking context and cannot escape an ancestor's `overflow` clipping, so the menu is still cut off or painted beneath later content → **Right fix:** render the overlay in the top layer (popover or modal dialog) or move it to a portal outside the clipping and stacking ancestor.
- **Wrong:** computing a fixed `top`/`left` from the trigger once when the overlay opens → **Why it breaks:** scrolling, resizing, or reflow moves the trigger while the panel stays behind, and the panel runs off-screen near viewport edges → **Right fix:** use `position-area` plus `position-try-fallbacks` where supported, or update JavaScript measurements on scroll and resize with flip and shift fallback logic.
- **Wrong:** shipping CSS anchor positioning as the only placement mechanism in 2027 → **Why it breaks:** anchor positioning only reached Baseline newly available in December 2026 and is not expected to be widely available until around June 2029, so many browsers lack it → **Right fix:** treat it as progressive enhancement behind `@supports (position-anchor: --trigger)` or a feature check, and keep a JavaScript or wrapper-based fallback.

**2027 / Browser note.** CSS anchor positioning became Baseline newly available on December 8, 2026 (Chrome/Edge 157, Firefox 162, Safari 27) and is expected to reach Baseline widely available around June 2029, so in 2027 it is a progressive enhancement rather than a sole solution. The properties to feature-detect are `anchor-name`, `position-anchor`, `position-area`, `position-try-fallbacks`, and `@position-try`. Top-layer rendering via `popover` or modal `<dialog>` is already Baseline widely available and independently solves clipping and stacking-context traps; `overflow: clip` still clips ordinary descendants, so it is not a replacement for top-layer or portal rendering.

---

### Concept 9 · LAY.04.09 — Popover API and the Top Layer [P1]

> **In one line:** The Popover API lets any element open as a native overlay in the top layer, escaping ancestor clipping and stacking contexts with built-in light-dismiss behavior.

**What it is.** The Popover API is a set of HTML attributes and JavaScript methods that show and hide an element as a browser-managed overlay: the `popover` attribute on the panel, `popovertarget` on a trigger button, and `showPopover()`, `hidePopover()`, and `togglePopover()` on the element. When shown, a popover enters the top layer, a browser-managed ordered list of elements painted above the whole document as if they were siblings of the root element. Popovers are non-modal by default; `<dialog>` with `showModal()` also uses the top layer but adds modal semantics such as focus trapping and an inert background.

**Why it matters.** Overlays inside complex interfaces are routinely broken by ancestors: a dropdown in a card with `overflow: hidden` gets clipped, a menu inside a transformed page-transition wrapper gets mispositioned, and `z-index` battles fail across stacking contexts. The top layer sidesteps all of that because top-layer elements are not clipped by ancestor overflow and are not constrained by ancestor stacking or containing-block traps. The Popover API also provides Escape-to-close and click-outside light dismiss without custom event code, reducing bugs and JavaScript for common menus, hints, and panels.

**What it does.**
- `popover` turns any element into a popover: `popover="auto"` (also the default when the attribute is empty) light-dismisses on outside click or Escape and closes other open `auto` popovers; `popover="manual"` has no light dismiss or automatic closing; `popover="hint"` targets ephemeral hints such as tooltips — it light-dismisses and closes other hint popovers but does not close an open `auto` popover.
- Declarative triggers use `<button popovertarget="id">` with optional `popovertargetaction="show|hide|toggle"`; JavaScript uses `element.showPopover()`, `hidePopover()`, and `togglePopover()` along with the `toggle` event.
- When shown, the popover renders in the top layer: it escapes ancestor overflow clipping, transformed containing blocks, and stacking contexts, and is positioned relative to the viewport unless re-anchored.
- Non-modal semantics: a popover does not make the page inert or trap focus automatically; use `<dialog>.showModal()` for modal dialogs that require focus containment and a dimmed, non-interactive background.

**How it works.** When the browser shows a popover, it adds the element to the document's top layer and paints it outside normal ancestor flow; top-layer boxes are laid out as children of the root and painted in top-layer order, so ancestor `overflow` and `z-index` no longer affect them. The `popover` value selects the behavior stack: showing an `auto` popover hides other unrelated `auto` popovers and installs light-dismiss handling for outside clicks and Escape, `manual` skips those behaviors, and `hint` participates in a separate hint stack alongside `auto`. Default user-agent styles center a popover in the viewport (`position: fixed; inset: 0; margin: auto; width: fit-content; height: fit-content`), so anchored menus usually override margins, insets, and sizing before positioning themselves against a trigger.

```html
<!-- Declarative popover: rendered in the top layer -->
<button popovertarget="row-menu" aria-haspopup="true" aria-expanded="false">
  Row actions
</button>
<div id="row-menu" popover="auto">
  <button>Edit</button>
  <button>Duplicate</button>
  <button>Delete</button>
</div>
<!-- JS alternative: rowMenu.showPopover() / hidePopover() -->
```

**How it helps (Real-world use).** Row action menus in a scrollable table where an absolutely positioned menu would be clipped by the table's `overflow: auto` wrapper; account and notification dropdowns in a sticky or transformed header; modal confirmation flows that use `<dialog>.showModal()` in the same top layer when focus must be trapped.

**Common pitfalls.**
- **Wrong:** using a plain popover for a dialog that must block the page → **Why it breaks:** popovers are non-modal, so the background remains interactive and Tab can move out of the popover into the page behind it → **Right fix:** use `<dialog>` with `showModal()` (or the `inert` attribute plus explicit focus management) when the user must not interact with the rest of the page.
- **Wrong:** relying on `popover="hint"` for a tooltip across all browsers → **Why it breaks:** `hint` is limited availability (Chrome/Edge 151+, Firefox 153+, not supported in Safari stable as of late 2026), and browsers that don't recognize the value fall back to `manual`, so the tooltip neither light-dismisses nor closes other hints → **Right fix:** use `auto` or `manual` where behavior is critical, or feature-detect `element.popover === "hint"` and apply a fallback such as switching the attribute to `auto` before showing.
- **Wrong:** adding a popover and finding it centered in the viewport instead of near its button → **Why it breaks:** the user-agent stylesheet applies `position: fixed; inset: 0; margin: auto`, which centers the popover in the top layer → **Right fix:** reset `margin: 0` and `inset: auto`, set explicit offsets or `position-area`, or anchor it with `position-anchor` and `anchor-name` where supported.

**2027 / Browser note.** The Popover API is Baseline 2025 newly available since January 2025 (Chrome/Edge 114+, Firefox 125+, Safari 17+, iOS Safari 18.3+) and is on track to reach Baseline widely available on July 27, 2027, so it is broadly usable in 2027 while older versions in a support matrix still need a polyfill or fallback. `showPopover()`, `hidePopover()`, `togglePopover()`, `popovertarget`, and top-layer rendering shared with modal `<dialog>` are widely available. `popover="hint"` is limited availability (Chrome/Edge 151+, Firefox 153+, not supported in Safari stable as of late 2026), and unsupported browsers treat it as `manual`. Pairing a popover with CSS anchor positioning still needs a JavaScript placement fallback because anchor positioning is not Baseline widely available until around June 2029.

---

### Concept 10 · LAY.04.10 — Safe Area Insets [P2]

> **In one line:** Safe area insets are CSS environment values that keep content and fixed controls clear of notches, rounded corners, and home indicators on edge-to-edge mobile screens.

**What it is.** Safe area insets are four environment variables — `safe-area-inset-top`, `safe-area-inset-right`, `safe-area-inset-bottom`, and `safe-area-inset-left` — read through the `env()` function. They report the clearance from each viewport edge to the unobstructed area on devices with notches, rounded display corners, or gesture and home indicators, and they equal `0` on ordinary rectangular viewports. The page opts into edge-to-edge rendering with `viewport-fit=cover` in its viewport meta tag; without that, mobile browsers keep the page inside the safe area and the insets stay at zero.

**Why it matters.** Edge-to-edge layouts let backgrounds and media reach the edges of modern phones, but fixed bottom bars, floating buttons, sticky footers, and full-screen drawers can then land under the home indicator or a rounded corner, where taps may fail or controls are unreadable. Safe-area insets let CSS reserve exactly that hardware clearance. The subtle failure is replacing normal spacing with the inset instead of combining them: writing `padding-bottom: env(safe-area-inset-bottom)` removes a bar's normal padding on every non-notched device because the variable exists and evaluates to `0px`. Wrapping it in `max()` or `calc()` preserves base spacing on all devices.

**What it does.**
- Exposes the four `safe-area-inset-*` environment variables through `env()`, with a known value of `0px` on devices without cutouts; nonzero values describe the area intruded by hardware.
- Requires `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`; without it insets are not exposed and the page stays letterboxed inside the safe rectangle.
- Works inside any length context with `calc()`, `max()`, `min()`, `clamp()`, and positioning: `max(1rem, env(safe-area-inset-bottom, 0px))` keeps at least `1rem`, while `calc(1rem + env(safe-area-inset-bottom, 0px))` adds the inset on top of the base padding.
- Accepts the optional fallback second argument `env(safe-area-inset-bottom, 0px)`, but that fallback applies only when the variable is unrecognized; it does not restore normal spacing on supported devices without a notch.

**How it works.** With `viewport-fit=cover`, the browser extends the layout viewport to the full screen and computes the current safe-area insets for the hardware and orientation. When a declaration uses `env(safe-area-inset-bottom, 0px)`, the browser substitutes the live inset value: on a phone with a home indicator that may be about `34px` in portrait and different in landscape, and on desktop it is `0px`. `max()` compares that value with your base spacing, so `max(0.75rem, env(safe-area-inset-bottom, 0px))` resolves to `0.75rem` on desktops and non-notched phones and to the inset where it is larger. `calc()` instead sums them when the base spacing should stack on top of the hardware inset. Keeping a plain `padding-bottom` declaration before the `env()` line supplies a fallback for browsers that don't understand `env()` at all.

```css
/* HTML: <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"> */
.bottom-bar {
  position: fixed;
  inset-inline: 0;
  bottom: 0;
  padding: 0.75rem 1rem;
  padding-bottom: 0.75rem; /* fallback if env() is unsupported */
  padding-bottom: max(0.75rem, env(safe-area-inset-bottom, 0px));
}
```

**How it helps (Real-world use).** A fixed checkout or "Add to cart" bar on mobile that clears the home indicator while keeping normal padding on Android and desktop; a hero image or full-bleed onboarding screen whose content is inset with `env(safe-area-inset-top)` so headlines clear the notch in portrait; a chat input or drawer footer fixed to the bottom edge that remains tappable in both portrait and landscape.

**Common pitfalls.**
- **Wrong:** `padding-bottom: env(safe-area-inset-bottom);` as the only bottom padding → **Why it breaks:** on non-notched devices the recognized variable resolves to `0px`, removing all bottom spacing and leaving content flush with the edge; the fallback argument is not used because the variable exists → **Right fix:** use `padding-bottom: max(0.75rem, env(safe-area-inset-bottom, 0px))` to preserve a minimum, or `calc(0.75rem + env(safe-area-inset-bottom, 0px))` when the inset should add to the base spacing.
- **Wrong:** adding `env()` padding but omitting `viewport-fit=cover` from the viewport meta → **Why it breaks:** without `cover` the browser fits the page inside the safe area and reports zero insets, so the padding does nothing and full-bleed backgrounds stop at the safe boundary → **Right fix:** add `viewport-fit=cover` to the viewport meta tag alongside the `max()`/`env()` rule.
- **Wrong:** padding only the fixed bar for the home indicator while page content scrolls underneath → **Why it breaks:** the bar grows taller into the safe area but the last form field or footer link can still hide beneath the bar → **Right fix:** also add the bar's full height including the inset to the page's `padding-bottom` or `scroll-padding-bottom`, and keep the inset on top of the bar's base padding.

**2027 / Browser note.** `env()` and the `safe-area-inset-*` variables are supported across current browsers, so the practical gotcha is dynamic geometry: mobile toolbars and landscape rotation change the viewport and safe-area values while the page is open. Pair safe-area padding with dynamic viewport handling where layout depends on full height, let CSS `env()` recompute values instead of caching them in JavaScript, and test both orientations.

---

### Concept 11 · LAY.04.11 — Positioning Debugging [P1]

> **In one line:** Positioning debugging means tracing which containing block, scroll container, stacking context, or top-layer state controls an element before changing any CSS.

**What it is.** Positioning debugging is a repeatable diagnostic order for explaining why an element is clipped, offset, stacked wrong, or failing to stick. It checks the element's computed `position` and insets first, then walks the ancestor chain to locate the actual containing block, the nearest scroll or clipping container, and the stacking context that limits `z-index`, and finally confirms whether the element is in the top layer or a portal. Most positioning bugs come from a mismatch between the containing block or scroll container the author assumed and the one the browser selected.

**Why it matters.** Guesswork fixes — inflating `z-index`, appending `!important` to offsets, or randomly adding `position: relative` — often make the layout harder to reason about because each change can create new stacking contexts and containing blocks. A short, ordered inspection finds the real cause quickly: a hover `transform` on a card capturing a fixed tooltip, an `overflow-x: hidden` wrapper breaking sticky, a missing `top: 0` leaving sticky behaving like relative, or a dropdown still clipped because it never left the card. The same sequence also produces fixes that hold up across overlays and viewports instead of trading one bug for another.

**What it does.**
- Checks the element itself: computed `position`, which insets are set (`top`, `inset-block-start`, and so on), whether `position` is still `static`, and for sticky whether an inset on the scroll axis is non-auto.
- Finds the containing block: walks ancestors for non-static `position`, or for `transform`, `perspective`, `rotate`/`scale`/`translate`, `filter`, `backdrop-filter`, `contain: layout`/`paint`/`strict`/`content`, `will-change` naming those, and `content-visibility: auto`; if none applies, an absolute element uses the initial containing block (ICB).
- Checks clipping, scrolling, and stacking: `overflow: hidden`, `auto`, or `scroll` creates a scroll container that clips and can capture sticky (and `overflow-x: hidden` computes the other axis to `auto`), while `overflow: clip` clips without scrolling and does not break sticky; `transform`, `filter`, opacity below 1, `isolation: isolate`, and positioned `z-index` values create stacking contexts that bound `z-index`.
- Confirms top-layer or portal state: whether a popover or modal dialog is open (top-layer elements escape ancestor overflow, transforms, and stacking contexts), and whether a fixed element is trapped because an ancestor forms a fixed containing block.

| Symptom | First check | Likely cause and fix |
| --- | --- | --- |
| Tooltip or dropdown is clipped or offset near a card | Ancestor `overflow` and `transform`/`filter` on the card | The card clips via `overflow: hidden`/`clip` or captures the overlay via a transform, filter, or contain; render the overlay in the top layer or a portal, or remove the ancestor property if it is unintended |
| Fixed header scrolls away inside one section | Ancestors with `transform`, `filter`, `backdrop-filter`, `perspective`, `contain`, `will-change`, `content-visibility` | An ancestor creates a fixed containing block; move the element outside that ancestor or use the top layer |
| Sticky header never sticks or scrolls away with its card | Computed inset on the scroll axis, then ancestor `overflow` and parent height | Missing `top`/`inset-block-start`, an `overflow: hidden`/`auto`/`scroll` (or `overflow-x: hidden`) ancestor acting as scroll container, or a flex/grid parent stretching the item so it has no travel room; add the inset, switch pure clip wrappers to `overflow: clip`, set `align-self: start`, and give the parent room |
| Huge `z-index` still renders under sibling content | Stacking contexts created by ancestors (`transform`, `filter`, `opacity`, `isolation`, positioned `z-index`) | `z-index` only competes inside its nearest stacking context; promote the overlay to the top layer or a portal |
| Absolute child lands at the page corner | Nearest ancestor with non-static `position` or a containing-block property | No qualifying ancestor, so the child uses the initial containing block; add `position: relative` to the intended anchor or correct the unintended transform or filter ancestor |
| Popover appears centered instead of near its button | Computed `position`, `inset`, and `margin` on the popover | User-agent popover styles center it in the top layer (`position: fixed; inset: 0; margin: auto`); reset margins and insets and anchor it explicitly |

**How it works.** Begin at the element and read its computed styles in DevTools: `position`, the resolved physical `top`/`right`/`bottom`/`left`, `z-index`, and `overflow`. Then walk up the ancestor chain in the Elements panel, watching for the first ancestor that establishes the relevant containing block — remember each property resolves independently, so the nearest `position: relative` may be farther away than a `transform` on an intermediate card. Identify the nearest scroll container next; for sticky elements that container is the boundary of the sticking behavior, not necessarily the page. Finally, inspect stacking contexts and top-layer state, and temporarily toggle suspect properties in DevTools to confirm cause and effect before editing source CSS.

```css
/* Avoid transform/filter/contain on wrappers above fixed UI */
.floating-panel {
  position: fixed; /* stays viewport-anchored with no trapping ancestor */
  inset: 0;
}
.sticky-header {
  position: sticky;
  inset-block-start: 0; /* required non-auto inset on the scroll axis */
  align-self: start; /* prevents flex/grid stretching from removing travel room */
}
```

**How it helps (Real-world use).** A dropdown clipped by a rounded card: inspecting ancestors finds `overflow: hidden` on the card, and because `overflow: clip` still clips ordinary descendants, the menu must move to the top layer or a portal. A fixed mobile action bar that scrolls away on one page: the page-transition wrapper carries a `transform`, trapping the bar as its fixed containing block until the bar is moved to the app shell. A sticky table header that does nothing: checking computed styles reveals a missing `top: 0` or a flex parent stretching it, so the inset and `align-self: start` fix it.

**Common pitfalls.**
- **Wrong:** adding `!important` to offsets or raising `z-index` when an overlay is mispositioned or hidden → **Why it breaks:** the cause is usually a containing-block or stacking-context trap on an ancestor (transform, filter, contain, overflow), which the element's own offsets and `z-index` cannot override → **Right fix:** locate and remove or relocate the trapping ancestor, or render the element in the top layer or a portal.
- **Wrong:** assuming a sticky element is broken only because `top` is missing → **Why it breaks:** an `overflow: hidden`/`auto`/`scroll` ancestor (including `overflow-x: hidden`), a short parent, or a flex/grid parent stretching the item also prevents sticking → **Right fix:** check inset, scroll container, parent height, and alignment together; switch pure clipping wrappers to `overflow: clip` where appropriate and add `align-self: start`.
- **Wrong:** adding `position: relative` everywhere to "make `z-index` work" during debugging → **Why it breaks:** each positioned wrapper can become a containing block for absolute descendants and a stacking context when `z-index` is set, changing the behavior of other overlays → **Right fix:** add positioning only to the element or anchor that genuinely needs it, verify the containing block, and remove temporary debug rules before finishing.

**2027 / Browser note.** `container-type: inline-size` and `size` no longer create a containing block for `absolute` or `fixed` descendants in Chrome/Edge 129+, Firefox 133+, and Safari 18.4+, so reports from older engines may involve container-query wrappers trapping fixed children where current browsers let them escape. Top-layer elements such as popovers and modal dialogs escape ancestor containing-block, overflow, and stacking traps, so when a fixed element stays trapped, check whether it is in a popover or dialog; conversely, promoting the element to the top layer is often the cleanest fix when a legacy trap cannot be removed. Logical inset properties resolve to physical edges in computed styles, so inspect computed `top` and `left` when debugging RTL.

---

### Authoritative Sources for Section 4

- https://www.w3.org/TR/css-position-3/
- https://www.w3.org/TR/css-position-4/
- https://www.w3.org/TR/css-anchor-position-1/
- https://drafts.csswg.org/css-anchor-position-1/
- https://www.w3.org/TR/css-logical-1/
- https://www.w3.org/TR/css-overflow-3/
- https://www.w3.org/TR/css-env-1/
- https://html.spec.whatwg.org/multipage/popover.html
- https://html.spec.whatwg.org/multipage/interaction.html
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/position
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Display/Containing_block
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/inset
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/inset-inline
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/inset-block-start
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/overflow
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/contain
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Containment/Using
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Anchor_positioning
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Anchor_positioning/Try_options_hiding
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/anchor-name
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/position-anchor
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/position-area
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/position-try-fallbacks
- https://developer.mozilla.org/en-US/docs/Web/API/Popover_API
- https://developer.mozilla.org/en-US/docs/Web/API/HTMLElement/showPopover
- https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Global_attributes/popover
- https://developer.mozilla.org/en-US/docs/Glossary/Top_layer
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/env
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Environment_variables/Using
- https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/meta/name/viewport
- https://web-platform-dx.github.io/web-features-explorer/features/popover
- https://web-platform-dx.github.io/web-features-explorer/features/popover-hint
- https://web-platform-dx.github.io/web-features-explorer/features/anchor-positioning
