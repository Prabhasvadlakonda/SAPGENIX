# D04 · §8 Page shells: sidebar, holy grail, dashboard — 8

### Concepts

1. `LAY.08.01` — **Sidebar shell** `[P0]`
2. `LAY.08.02` — **Header shell** `[P0]`
3. `LAY.08.03` — **Holy grail** `[P2]`
4. `LAY.08.04` — **Dashboard grid** `[P0]`
5. `LAY.08.05` — **Split pane** `[P1]`
6. `LAY.08.06` — **Full-bleed sections** `[P1]`
7. `LAY.08.07` — **Scroll regions** `[P1]`
8. `LAY.08.08` — **Shell responsiveness** `[P0]`

### Quick Reference

- `LAY.08.01` **Sidebar shell** [P0] · Why: the dominant app layout. Apply: give the shell a definite block size (`height: 100dvh` for an app frame, or `min-height: 100dvh` for a page that may grow), use `grid-template-columns: minmax(14rem, 16rem) minmax(0, 1fr)`, set `min-block-size: 0` and `min-inline-size: 0` on grid children, and make each pane `overflow-y: auto` with `scrollbar-gutter: stable`; for a page-level sticky sidebar instead use `align-self: start; top: var(--header-height, 4rem); max-height: calc(100dvh - var(--header-height, 4rem)); overflow-y: auto`; use `overflow: clip` on clipping-only wrappers, collapse the rail to a labelled icon rail or accessible modal drawer below a content/container breakpoint, and keep hidden off-canvas navigation out of the tab order. Fails: the sidebar scrolling away with the page, a bare `1fr` main column overflowing horizontally, a fixed 240px rail crushing mobile content, or an off-canvas sidebar that still receives keyboard focus while hidden.
- `LAY.08.02` **Header shell** [P0] · Why: persistent identity and search. Apply: use `position: sticky; inset-block-start: 0; z-index: 10` on the header, `grid-template-columns: auto minmax(0, 1fr) auto`, and a `min-height` around `3.5rem–4rem` in `rem` (not a fixed pixel height) with logical padding; keep ancestors between the header and the intended scroll container free of `overflow: hidden`, `auto`, or `scroll` (use `overflow: clip` on decorative wrappers); set `scroll-padding-top: var(--header-height, 4rem)` on the root scroll container and add `scroll-margin-block-start` on targets only for extra offset so anchors and focused controls clear the header (WCAG 2.4.11); reserve `env(safe-area-inset-top)` when the header meets the notch; pair `backdrop-filter: blur()` with an opaque fallback or persistent border so contrast survives unsupported or reduced-transparency settings, and treat scroll-driven elevation (`animation-timeline: scroll()`) or a passive scroll listener as optional enhancement with a static default and `prefers-reduced-motion` handling. Fails: a header that scrolls away, focused links hidden under sticky chrome, a 96px fixed header crushing mobile or zoomed text, or blurred chrome with unreadable contrast.
- `LAY.08.03` **Holy grail** [P2] · Why: classic header and footer around a three-column content layout. Apply: use `grid-template-areas` with header and footer spanning `1 / -1` and columns `minmax(12rem, 14rem) minmax(0, 1fr) minmax(14rem, 16rem)`, with `min-inline-size: 0` on the center column; collapse the secondary rail into a disclosure/drawer at a content- or container-based breakpoint such as `@media (width < 64rem)` or a container query, keeping main content first in DOM order and avoiding duplicate hidden DOM; use logical properties (`margin-inline`, `padding-inline`, `border-inline`) and test with `<html dir="rtl">`; do not rely on a hard-coded 1024px viewport breakpoint alone. Fails: both rails staying visible at 320 CSS px or 400% zoom, a `1fr` center that refuses to shrink, or visual reordering that breaks keyboard and reading order.
- `LAY.08.04` **Dashboard grid** [P0] · Why: KPI + chart + table composition. Apply: use `grid-template-columns: repeat(12, minmax(0, 1fr))` with explicit `grid-column` spans (`span 8` for a chart, `span 4` for activity) and a breakpoint or container query that stacks cards to `1 / -1` on narrow screens; make the KPI row wrap with `repeat(auto-fit, minmax(min(100%, 14rem), 1fr))` rather than assuming exactly four cards; reserve chart/table block sizes with `aspect-ratio` or intrinsic `width`/`height` attributes to prevent CLS; keep DOM order logical and provide accessible names plus a text/table alternative for charts; make data tables labelled, keyboard-focusable scroll regions with `tabindex="0"` and `role="region"` when they lack focusable children; use `content-visibility: auto` with `contain-intrinsic-size: auto 24rem` only on long off-screen dashboard sections after testing printing and scroll stability. Fails: six KPIs breaking a fixed four-card span-3 row, chart/activity columns never stacking, charts causing layout shift or lacking accessible data, or hierarchy that ignores content priority.
- `LAY.08.05` **Split pane** [P1] · Why: list/detail without navigation. Apply: constrain the split container's block size (`height: 100dvh` or a bounded `max-height`) and use `grid-template-columns: minmax(17.5rem, 23.75rem) minmax(0, 1fr)` with `min-block-size: 0` on both panes so each can have `overflow: auto` independently; collapse to a single-pane drill-in (list to detail with a back button) below a content/container breakpoint instead of forcing 280px plus detail on phones; make the divider a focusable `role="separator"` with `tabindex="0"`, `aria-label`, `aria-orientation="vertical"`, `aria-valuenow`, `aria-valuemin`, `aria-valuemax`, Arrow keys, Home/End, pointer capture, `touch-action: none` on the handle, and a hit area of at least 24×24 CSS px; provide a non-drag collapse/resize or reset button for WCAG 2.5.7 and preserve selection, scroll, and focus when panes resize. Fails: list and detail sharing one long page scroll, a 280px minimum pane overflowing narrow viewports, or a mouse-only drag handle with no keyboard or single-pointer alternative.
- `LAY.08.06` **Full-bleed sections** [P1] · Why: marketing rhythm. Apply: make the section a normal block with `inline-size: 100%` and `box-sizing: border-box` (never `width: 100vw` or `calc(50% - 50vw)` breakout math), set the background on that full-width section, and align content with an inner wrapper using `max-inline-size: 72rem; margin-inline: auto; padding-inline: clamp(1rem, 4vi, 2rem)`; use `padding-block` or a `clamp()` built from `rem` bounds for vertical rhythm, logical properties and `<html dir="rtl">` support, and account for safe-area insets where content meets device edges in landscape; reserve the scrollbar gutter with `scrollbar-gutter: stable` on the root when layout symmetry matters and verify with both classic and overlay scrollbars. Fails: horizontal scrolling from `100vw`, content/background edges misaligning when a scrollbar appears, or content touching notched or zoomed viewport edges.
- `LAY.08.07` **Scroll regions** [P1] · Why: shells must scroll independently. Apply: constrain the height chain with a definite block size or `grid-template-rows` containing `minmax(0, 1fr)`, set `min-height: 0` and `min-width: 0` (or logical `min-block-size: 0`/`min-inline-size: 0`) on the scrollable grid/flex children, and put `overflow: auto` only on the actual pane (for example the table body) plus `scrollbar-gutter: stable`; use `overflow: clip` on wrappers that only need clipping because `overflow: hidden`, `auto`, and `scroll` all create scroll containers and can capture `position: sticky`; give a non-focusable scroll region `tabindex="0"`, `role="region"`, an accessible name, and a visible focus outline (Chrome 132+ and Firefox make scrollers focusable by default, Safari still needs the author-provided tab stop); use `overscroll-behavior: contain` on modal/drawer panes and `dialog::backdrop` with `overflow: hidden` where appropriate as progressive enhancement, not as a body scroll-lock; in `@media print` reset app/scroll containers to `height: auto; max-height: none; overflow: visible` and use `break-inside: avoid` only on discrete cards, figures, and table rows, with `break-after: avoid` on headings. Fails: the whole page scrolling instead of the table body, clipped print output, keyboard users unable to scroll an unfocusable pane, or a hidden ancestor breaking sticky headers.
- `LAY.08.08` **Shell responsiveness** [P0] · Why: app chrome consumes small screens. Apply: switch layouts with container queries or rem/em media queries based on content needs rather than one blanket 1024px breakpoint; when the mobile sidebar becomes a drawer, use a labelled native `<dialog>` opened with `showModal()` (or an equivalent tray using `inert`, focus containment, Esc dismissal, and focus return) so hidden navigation is not tabbable and background scroll/scroll chaining is contained; condense the header by wrapping or moving nonessential actions into an accessible menu instead of hiding essential controls, and keep pointer targets at least 24×24 CSS px (44×44 recommended for touch); make the mobile bottom nav labelled, respect `env(safe-area-inset-bottom)`, and add matching `padding-block-end` to main content; size app shells with `100dvh` (with a `100vh` fallback) and verify at 320 CSS px width, 400% zoom, short landscape viewports, text zoom, RTL/vertical writing modes, and `prefers-reduced-motion`. Fails: a 240px sidebar on a 360px phone, hidden focus trapped behind a CSS-only drawer, bottom nav covering content or violating target size, or fixed chrome causing two-dimensional scrolling at 400% zoom.

### §8 Reference Article — Page shells: sidebar, holy grail, dashboard

> **Scope.** This section covers the page-level layout shells that hold an application together: persistent sidebars, headers, three-column page frames, dashboard grids, split panes, full-width marketing bands, independently scrolling regions, and the rules for adapting all of them to small screens, zoom, right-to-left text, and print. Its focus is structural correctness and stability: keeping the right areas visible, scrollable, reachable by keyboard, and free of horizontal overflow or layout shift, rather than styling individual components.

### How the Concepts Fit Together

1. **Choose the outer page frame.** `LAY.08.01` Sidebar shell, `LAY.08.02` Header shell, and `LAY.08.03` Holy grail decide which regions persist around the content and which parts of the viewport are reserved for navigation and identity.
2. **Choose how the main work area is divided.** `LAY.08.04` Dashboard grid handles summary cards, charts, and tables; `LAY.08.05` Split pane handles list-and-detail work; `LAY.08.06` Full-bleed sections handle full-width marketing or editorial bands inside a centered page.
3. **Make scroll ownership explicit.** `LAY.08.07` Scroll regions constrains the height chain and gives only the intended panes `overflow: auto`, so content does not expand a grid or make the whole page scroll instead of the table body.
4. **Define how the shell transforms on narrow screens.** `LAY.08.08` Shell responsiveness changes sidebars into accessible drawers, condenses the header, and introduces bottom navigation only when small-screen space demands it.
5. **Plan fallback states alongside the wide layout.** Narrow states, 320 CSS px reflow, 400% zoom, right-to-left text, vertical writing modes, short landscape viewports, and print output are part of the layout model, not cleanup work added later.
6. **Verify stability and access as a release gate.** Check keyboard focus, scroll offsets, reserved widget dimensions, layout shift, scrollbar behavior, and print pagination across every shell pattern before treating it as finished.

**Useful distinctions:**

- **App frame versus scrolling page:** `height: 100dvh` with internal pane scrolling is for fixed application shells; `min-height: 100dvh` with normal page scrolling is for articles, marketing pages, and longer documents.
- **Clipping versus scrolling:** `overflow: clip` clips without creating a scroll container; `overflow: hidden`, `auto`, and `scroll` create a scroll container, and even `hidden` can scroll through script or focus movement and can capture `position: sticky`.
- **Content-driven breakpoint versus device breakpoint:** Collapse a rail or stack a chart because the available width can no longer support a readable layout, not because a particular device name crossed 1024px.
- **Visual order versus reading order:** CSS Grid can place blocks in a different visual order from the DOM, but keyboard and screen-reader users still follow DOM order; reorder only when both orders remain coherent.
- **Fixed dimension versus reserved dimension:** A fixed height can clip enlarged text; `aspect-ratio` or intrinsic image dimensions reserve space while still allowing content and text to fit or grow as needed.

---

### Concept 1 · LAY.08.01 — Sidebar shell [P0]

> **In one line:** A sidebar shell keeps navigation in a persistent side rail while the main workspace takes the remaining width and scrolls separately.

**What it is.** A sidebar shell is an application frame with two main columns: a navigation sidebar that can collapse to icons or move into a drawer, and a flexible main work area. In CSS Grid, a **track** is a row or column size, and `1fr` means one share of the remaining free space. The rail gets a bounded track such as `minmax(14rem, 16rem)` and the workspace gets a shrinkable `minmax(0, 1fr)` track. It can be a viewport-height app frame with internal pane scrolling or a normal scrolling page with a sticky rail; those two modes need different height rules.

**Why it matters.** Without an explicit height chain, the grid row grows to fit its tallest child, so a long table makes the whole page scroll and the sidebar scrolls away with it. A bare `1fr` main column has an automatic minimum width based on the content's **min-content width** (the narrowest the content can be before it overflows its own box), so one wide table or long word can make the entire shell wider than the viewport. On a phone, a fixed 240px rail leaves too little space for the actual work and creates horizontal scrolling or unreadable content.

**What it does.**

- Gives an app shell a definite block size such as `height: 100dvh` (dynamic viewport height, which tracks mobile browser chrome) and sets `min-block-size: 0` on grid children so an inner pane's `overflow-y: auto` can actually take effect.
- Keeps the main column shrinkable with `grid-template-columns: minmax(14rem, 16rem) minmax(0, 1fr)` and `min-inline-size: 0` on the main child; `minmax()` sets the smallest and largest size allowed for a grid track.
- Distinguishes two valid sidebar modes: an app-frame sidebar that scrolls as its own pane, or a page-level sticky sidebar that uses `align-self: start`, a top offset below the header, a constrained `max-height`, and its own `overflow-y: auto`.
- Keeps decorative clipping separate from real scrolling: use `overflow: clip` on wrappers that only clip, put `overflow: auto` only on actual panes, and use `scrollbar-gutter: stable` on panes where classic scrollbars appear.

| Sidebar mode | Height rule | How the sidebar scrolls | Best fit |
| --- | --- | --- | --- |
| App frame | Shell has `height: 100dvh`; grid children have `min-block-size: 0` | Sidebar and main are independent `overflow-y: auto` panes | Dashboards, mail, chat, and operations consoles with persistent chrome |
| Page-level sticky rail | Page grows normally; sidebar uses `align-self: start` and a constrained `max-height` | Sidebar scrolls internally while the main page scrolls normally | Documentation and marketing pages where the page itself is the main scroller |

**How it works.** The browser sizes the grid columns, then resolves each grid item's automatic minimum size. Grid items default to `min-height: auto`, and a `1fr` track has an automatic minimum tied to content, so the browser tries to fit the content first; `min-height: 0` and `minmax(0, 1fr)` tell it that shrinking and scrolling are allowed. Once the shell has a definite height, each pane with `overflow-y: auto` becomes its own **scroll container** (a box with its own scroll position, which can be scrolled independently). A sticky sidebar instead attaches to the nearest scroll container, so ancestors between the rail and that scroller must not accidentally have `overflow: hidden`, `auto`, or `scroll`.

```css
/* App frame with independent pane scrolling */
.app-shell {
  display: grid;
  grid-template-columns: minmax(14rem, 16rem) minmax(0, 1fr);
  height: 100vh;
  height: 100dvh;
}
.app-shell > * { min-block-size: 0; min-inline-size: 0; }
.sidebar, .main { overflow-y: auto; scrollbar-gutter: stable; }
```

**How it helps (Real-world use).**

- An analytics console keeps its left navigation fixed while the main workspace scrolls through dashboard reports and tables.
- A team chat or email client keeps the folder or conversation sidebar independently scrollable while the message thread uses the rest of the viewport.
- A documentation portal uses a sticky table-of-contents rail on wide screens and turns it into a disclosure or accessible drawer on small screens.

**Common pitfalls.**

- **Wrong:** `grid-template-columns: 240px 1fr` with `overflow: auto` on children but no shell height or `min-height: 0` → **Why it breaks:** the grid row expands to fit its tallest child, so the panes grow instead of scrolling and the whole page scrolls → **Right fix:** give the shell a definite height or constrained row, add `min-block-size: 0` and `min-inline-size: 0` to children, and apply `overflow-y: auto` only to real panes.
- **Wrong:** a decorative wrapper around the shell uses `overflow-x: hidden` while the sidebar or header relies on `position: sticky` → **Why it breaks:** `hidden` creates a scroll container that captures sticky positioning even if the wrapper never scrolls, so the sticky element scrolls away → **Right fix:** use `overflow-x: clip` on clipping-only wrappers and never put `overflow: hidden`, `auto`, or `scroll` between a sticky element and its intended scroller.
- **Wrong:** slide a sidebar off-canvas with `transform: translateX(-100%)` but leave it focusable in the DOM → **Why it breaks:** keyboard and screen-reader users can tab into invisible navigation and lose their place → **Right fix:** make hidden off-canvas content `inert` or remove it from the accessibility tree, or use an accessible modal drawer that manages focus and returns focus to the toggle.

**2027 / Browser note.** `100dvh` and `overflow: clip` are widely available in current browsers, but `scrollbar-gutter: stable` became Baseline Newly available in December 2024 (Safari 18.2+) and is expected to reach Baseline Widely around June 2027; older Safari ignores it harmlessly, and overlay scrollbars never reserve a gutter. `position: sticky` is still captured by any ancestor with `overflow: hidden`, `auto`, or `scroll`, so keep `overflow: clip` for decorative wrappers.

---

### Concept 2 · LAY.08.02 — Header shell [P0]

> **In one line:** A header shell keeps identity, primary navigation, and search available at the top of the page without covering focused content or anchor targets when users scroll.

**What it is.** A header shell is a top bar that holds brand identity, global navigation, search, and account controls, usually split into three zones. With `position: sticky`, the header stays in normal flow until it reaches a chosen inset, then remains pinned while its containing block scrolls, provided that containing block has enough height for it to travel inside. A header can also remain static in normal flow; sticky is usually preferable to fixed positioning because it stays in flow and does not cover the top of the page on first load.

**Why it matters.** A persistent header preserves orientation and keeps search and navigation within reach on long pages. However, a sticky or fixed header does not tell the browser's scrolling logic how tall it is, so `#hash` links, `scrollIntoView()`, and keyboard focus can land underneath the header, failing WCAG 2.4.11 Focus Not Obscured (Minimum). A fixed pixel height such as 96px also consumes mobile viewport space and clips text when users enlarge type; a translucent blur without an opaque fallback can make navigation unreadable, and a careless scroll handler can cause layout thrashing.

**What it does.**

- Establishes sticky positioning with `position: sticky; inset-block-start: 0; z-index: 10`; `inset-block-start` is the logical equivalent of `top` along the block axis, so it follows writing mode rather than physical screen direction.
- Uses a three-zone grid such as `grid-template-columns: auto minmax(0, 1fr) auto` with the center zone allowed to shrink, and sizes the header with a `min-height` around `3.5rem` to `4rem` in `rem` rather than a fixed pixel height so text can wrap under zoom.
- Reserves scroll offset with `html { scroll-padding-top: var(--header-height, 4rem); }`; `scroll-padding` shrinks the scroller's optimal viewing area, so anchor jumps and focused controls stop below the header without adding layout space. Add `scroll-margin-block-start` only on specific target headings for extra breathing room; it does not replace root `scroll-padding-top` for focused controls.
- Protects contrast with an opaque fallback or persistent border before adding a `backdrop-filter: blur()` blur effect, and respects `env(safe-area-inset-top)` when the header meets a notched screen edge.

| Ancestor `overflow` | Creates a scroll container? | Effect on a sticky header | Appropriate use |
| --- | --- | --- | --- |
| `visible` | No | Header sticks against the outer scroller as expected | Default wrapper |
| `clip` | No | Clips decoration without capturing sticky positioning | Rounded or masked wrapper |
| `hidden`, `auto`, `scroll` | Yes | Captures the sticky header; the header sticks inside that box and can scroll away with the page | Only on an intentional scrolling pane |

**How it works.** `position: sticky` behaves like relative positioning until the element reaches its specified inset within the nearest scrolling ancestor, then stays pinned while remaining constrained to its containing block. If an intermediate ancestor is itself a scroll container, the header sticks to that ancestor instead; if that ancestor never scrolls, the header appears not to stick at all. `scroll-padding-top` changes the scrollport's optimal viewing region, so targets stop below the header while normal content layout remains unchanged. Scroll-driven styling can then add a border or shadow based on scroll progress without a JavaScript scroll listener, but a static readable header must work first.

```css
/* Sticky header: offset anchors and focus, keep an opaque fallback */
:root { --header-height: 4rem; }
html { scroll-padding-top: var(--header-height); }
.site-header {
  position: sticky; inset-block-start: 0; z-index: 10;
  display: grid; grid-template-columns: auto minmax(0, 1fr) auto;
  min-height: var(--header-height); background: Canvas;
}
```

**How it helps (Real-world use).**

- A SaaS application header keeps the product logo, global search, notifications, and account menu visible while users scroll through long records.
- A documentation site uses root `scroll-padding-top` so chapter links and keyboard-focused links below a sticky header remain fully visible.
- A marketing site condenses the header slightly after scrolling and adds a subtle bottom border, with a static bordered state as the fallback when scroll-driven animation is unsupported.

**Common pitfalls.**

- **Wrong:** a page wrapper has `overflow-x: hidden` while the header is `position: sticky` → **Why it breaks:** the wrapper becomes a scroll container and captures the sticky header in a box that does not scroll, so the header scrolls away with the page → **Right fix:** use `overflow-x: clip` on the wrapper and reserve `hidden`, `auto`, or `scroll` for intentional scroll panes.
- **Wrong:** make the header sticky with no root `scroll-padding-top` → **Why it breaks:** anchor links, `scrollIntoView()`, and Tab focus can place headings or controls behind the header, failing WCAG 2.4.11 and confusing keyboard users → **Right fix:** set `scroll-padding-top` on the root scroll container to the live header height and update that custom property if the header's height changes when it wraps.
- **Wrong:** use `height: 64px` with transparent blur and no fallback → **Why it breaks:** enlarged text gets clipped, unsupported or discouraged transparency makes text low-contrast, and large blur surfaces can add painting cost → **Right fix:** use `min-height` in `rem`, allow wrapping, keep an opaque surface fallback or border, and treat blur as optional enhancement.

**2027 / Browser note.** Scroll-driven animations became Baseline Newly available in October 2026 (Chrome 115+, Safari 26+, and Firefox 159+) but will not be Baseline Widely until around April 2029, so use them only as progressive enhancement behind a static default and `prefers-reduced-motion`. Scroll-state container queries such as `@container scroll-state(stuck: top)` are still Chrome-only in 2026 and not Baseline, so do not rely on them for header styling yet.

---

### Concept 3 · LAY.08.03 — Holy grail [P2]

> **In one line:** The holy grail is a classic page frame with a full-width header and footer around three columns: a left rail, a flexible main column, and a right rail.

**What it is.** The holy grail is a page-level layout with a header across the top, three columns in the middle (commonly navigation, main content, and supplementary content such as a table of contents or related links), and a footer across the bottom. CSS Grid expresses it cleanly with `grid-template-areas` (named rectangles that assign regions to grid cells) or named lines, while the center column remains the flexible reading area. The two side rails carry secondary content and should collapse, stack, or move into disclosures when horizontal room is tight.

**Why it matters.** Fixed side tracks plus a default `1fr` center can make the main column resist shrinking, so a wide table or code block pushes the layout beyond the viewport and creates horizontal scrolling. A single hard-coded 1024px breakpoint does not explain what happens to the rail content when columns collapse, and it ignores zoomed users and WCAG 1.4.10 Reflow at 320 CSS px. Without logical properties and a narrow-screen fallback, two side rails on a phone squeeze the reading column to an unusable width or hide content under overflow.

**What it does.**

- Defines the whole frame, not just three columns: header and footer span the full grid with `grid-column: 1 / -1` or a `grid-template-areas` layout containing header, left, main, right, and footer rows.
- Bounds the side rails and frees the center: for example, `minmax(12rem, 14rem) minmax(0, 1fr) minmax(14rem, 16rem)` with `min-inline-size: 0` on the main element and `minmax(0, 1fr)` for the center track.
- Collapses according to available space using a container query on the shell or a rem-based media query such as `@media (width < 64rem)`, moving secondary rail content below the main article, into a disclosure, or into an accessible drawer.
- Uses logical properties such as `padding-inline`, `margin-inline`, and `border-inline`, which name sides by text flow rather than physical left and right; test with `<html dir="rtl">` and vertical writing modes so the inline-start rail moves to the correct side.

| Center track | Minimum width behavior | Result with a wide table or long code line |
| --- | --- | --- |
| `1fr` | Automatic minimum is based on min-content width, so the track refuses to shrink below its widest unbreakable content | Can force the whole grid wider than the viewport and create page-level horizontal scrolling |
| `minmax(0, 1fr)` plus `min-inline-size: 0` on main | Minimum track size is zero, so the column can shrink inside the viewport | Center stays in bounds; wide children wrap or scroll inside their own contained region |

**How it works.** The grid container places the named areas first, then distributes remaining inline space among the columns. With `minmax(0, 1fr)`, the center track itself is allowed to shrink to zero; `min-inline-size: 0` on the main item is also needed because grid items default to a content-based minimum and can otherwise refuse to shrink below their min-content width. A container query or rem-based media query then changes the grid areas below the chosen threshold, moving or hiding the secondary rail only through an accessible mechanism. Keep the main article early in DOM order so narrow-screen and screen-reader users reach the primary content before supplementary rails.

```css
/* Three-column holy grail with a shrinkable main column */
.holy-grail {
  display: grid; gap: 1rem;
  grid-template-areas: "header header header" "left main right" "footer footer footer";
  grid-template-columns: minmax(12rem, 14rem) minmax(0, 1fr) minmax(14rem, 16rem);
}
.holy-grail > main { grid-area: main; min-inline-size: 0; }
@media (width < 64rem) {
  .holy-grail { grid-template-areas: "header" "main" "left" "right" "footer"; grid-template-columns: minmax(0, 1fr); }
}
```

**How it helps (Real-world use).**

- A documentation or wiki page shows chapter navigation on the left, the article in the center, and a table of contents on the right; on tablets the right rail stacks below the article.
- A news or magazine article places the story in the center with related links and supplementary modules in side rails that collapse before the reading measure becomes too narrow.
- A resource hub keeps category navigation on the inline-start side and filter controls on the inline-end side, and the whole layout mirrors correctly under `dir="rtl"`.

**Common pitfalls.**

- **Wrong:** `grid-template-columns: 200px 1fr 240px` and assume the center can absorb any width → **Why it breaks:** the automatic minimum on `1fr` is content-based, so a wide table, code block, or long URL can force the grid wider than the viewport → **Right fix:** use `minmax(0, 1fr)` plus `min-inline-size: 0` on the main element, and make wide children wrap or scroll inside a contained region.
- **Wrong:** collapse columns at 1024px without defining where the rail content goes → **Why it breaks:** the layout becomes single-column but navigation, filters, or related links disappear or remain unreachable, and zoomed or narrow viewports still break → **Right fix:** define the narrow layout explicitly (move rail content below main, into a disclosure, or into an accessible drawer), use a content or container breakpoint, and test at 320 CSS px and 400% zoom.
- **Wrong:** express the grid only with physical left and right positions and margins → **Why it breaks:** under right-to-left direction or vertical writing modes, navigation appears on the wrong side or spacing breaks → **Right fix:** use `grid-template-areas` with flow-aware placement and logical spacing properties, set `dir` on the root HTML element, and test mirroring.

**2027 / Browser note.** CSS Grid, `minmax()`, and logical properties are widely available, so no new syntax is required. Size container queries are now widely available in current browsers and are a better fit than viewport media queries when the holy grail sits inside a resizable panel or when rail collapse should follow the shell's own inline size.

---

### Concept 4 · LAY.08.04 — Dashboard grid [P0]

> **In one line:** A dashboard grid is a responsive multi-column layout that arranges summary cards, charts, and tables by importance while reserving space so widgets do not jump around as data loads.

**What it is.** A dashboard grid is a page composition pattern for at-a-glance monitoring: KPI (key performance indicator) cards, charts, and data tables arranged on a shared column grid with consistent gaps. A 12-column grid is common because it divides into halves, thirds, quarters, and sixths, allowing a main chart to take 8 columns while an activity feed takes 4. The grid handles placement only; clear hierarchy, readable labels, accessible chart data, and stable widget dimensions make the dashboard actually usable.

**Why it matters.** Dashboards combine elements with very different sizing behavior: short KPI cards, flexible charts, and wide tables. Hard-coded spans that assume exactly four KPI cards or never collapse chart and activity side by side break when data counts change or screens narrow. Charts without reserved dimensions shift the page as scripts, fonts, and data arrive, causing Cumulative Layout Shift (CLS, a metric for unexpected movement of visible content), and visually reordered blocks can confuse keyboard and screen-reader users. Without accessible names and text or table alternatives, the most important information is unavailable to people who cannot see the chart.

**What it does.**

- Uses a shrinkable 12-column foundation: `grid-template-columns: repeat(12, minmax(0, 1fr))` on the main dashboard grid, so a wide table or chart cannot force the tracks to overflow the page.
- Makes the KPI row tolerate any card count with a nested grid using `repeat(auto-fit, minmax(min(100%, 14rem), 1fr))`; `auto-fit` creates as many 14rem tracks as fit and lets a card fall to full width when the container is narrower than that minimum.
- Places chart and activity deliberately on wide screens (for example, chart `grid-column: span 8`, activity `grid-column: span 4`) and stacks both to `grid-column: 1 / -1` below a content or container breakpoint, while keeping DOM order logical for keyboard and assistive technology users.
- Stabilizes widgets and data: reserve chart and table block space with `aspect-ratio` or intrinsic `width` and `height` attributes; give wide tables a labelled, keyboard-focusable scroll region; provide a text summary or data-table alternative for charts; and consider `content-visibility: auto` with `contain-intrinsic-size: auto 24rem` only on long off-screen sections.

| Layout choice | Behavior when width or content count changes | When to use it |
| --- | --- | --- |
| KPI auto-fit grid | Adds or removes columns automatically and wraps any number of cards cleanly | Best default when KPI counts vary by plan, role, or data source |
| Fixed 12-column spans (`span 3` for four cards) | Exactly four cards fill one row; a fifth card wraps alone or leaves an uneven row | Only when the product guarantees an exact card count |
| Chart `span 8` plus activity `span 4` | Two-thirds and one-third split on wide screens; needs a breakpoint override to stack on narrow screens | Overview pages with a primary chart and secondary feed or summary |

**How it works.** The browser resolves the 12 flexible tracks after applying each item's minimum contribution. `minmax(0, 1fr)` lowers the track minimum to zero, so the tracks can shrink even when a child contains a wide table or chart; the child must then wrap or scroll inside its own region. Items with explicit `grid-column` spans participate in auto-placement, so a fifth `span 3` KPI no longer fits on the first row and wraps to a new row. A container or media query then overrides the chart and activity spans to `1 / -1`, stacking them in one column without changing DOM order or duplicating markup. Reserving intrinsic chart dimensions tells the browser the footprint before late resources arrive, reducing layout shift while keeping content readable when text enlarges.

```css
/* Dashboard: 12-column wide grid, stacked narrow grid */
.dashboard {
  display: grid; gap: 1rem;
  grid-template-columns: repeat(12, minmax(0, 1fr));
}
.dashboard > .chart { grid-column: span 8; aspect-ratio: 16 / 9; }
.dashboard > .activity { grid-column: span 4; }
@media (width < 64rem) { .dashboard > .chart, .dashboard > .activity { grid-column: 1 / -1; } }
```

**How it helps (Real-world use).**

- A SaaS analytics overview wraps four or more KPI cards in an auto-fit row, places a large revenue trend chart beside an activity feed, and stacks both full-width on tablets.
- An e-commerce operations dashboard pairs order and refund KPI cards with a sales chart and a top-products table, while providing summary text and a data-table view for charts.
- A monitoring console with many long panels uses `content-visibility: auto` on off-screen panels after verifying print and scroll behavior, so initial rendering focuses on the visible viewport.

**Common pitfalls.**

- **Wrong:** direct KPI cards use `grid-column: span 3` on a 12-column grid and assume there are always four → **Why it breaks:** adding a fifth KPI forces an uneven second row, while using `repeat(12, 1fr)` also allows wide content to overflow the tracks → **Right fix:** use `repeat(12, minmax(0, 1fr))` for the page grid and a separate `repeat(auto-fit, minmax(min(100%, 14rem), 1fr))` wrapper for the KPI row; use fixed spans only when the count is guaranteed.
- **Wrong:** place chart, activity, and KPIs in a visual order different from DOM order without checking keyboard navigation → **Why it breaks:** keyboard and screen-reader users move through DOM order, so focus can appear to jump around the page or land in unexpected widgets → **Right fix:** keep DOM order logical (summary first, then chart and supporting details), use grid placement that matches reading order, and collapse to a single-column source-order layout on narrow screens.
- **Wrong:** wait for chart JavaScript to set a widget's height, or add wide charts and tables without accessible data → **Why it breaks:** the page shifts as chart scripts load, CLS increases, and screen-reader users lose the chart's information → **Right fix:** reserve space with `aspect-ratio` or intrinsic dimensions, contain wide tables in a labelled scroll region, and provide accessible names plus a text summary or data table for every chart.

**2027 / Browser note.** `content-visibility: auto` reached Baseline Newly available in September 2025 and is expected to reach Baseline Widely around March 2028; Safari 26+ is the newest browser requirement, so older Safari simply renders normally without the optimization. Use `contain-intrinsic-size: auto 24rem` with it to reduce scrollbar jumps, because the `auto` keyword remembers the last rendered size while a concrete length gives the browser an initial estimate; avoid applying it to above-the-fold widgets, test print output, and watch for first-render scrollbar movement if the estimate is inaccurate.

---

### Concept 5 · LAY.08.05 — Split pane [P1]

> **In one line:** A split pane divides one work area into a list and a detail view that scroll independently and can be resized without losing keyboard or pointer access.

**What it is.** A split pane is a master-detail layout with a narrower primary pane, such as a list, inbox, or file tree, beside a wider secondary pane that shows the selected item. It can be built with CSS Grid columns such as `minmax(17.5rem, 23.75rem) minmax(0, 1fr)` (about 280px to 380px beside the remaining space at default text size), with each pane in its own constrained block box. When the divider between panes can be dragged or resized, it is an interactive control, not just a decorative line.

**Why it matters.** Two panes usually contain different amounts of content. If neither pane has a constrained height and independent scroll, the list and detail become one very long page, and users lose the context of the selected item while scrolling. On narrow screens, a 280px minimum pane plus a detail pane cannot fit, causing horizontal overflow or a tiny unreadable detail column, so narrow layouts need a single-pane drill-in. A drag-only divider also excludes keyboard, switch, and limited-mobility users and fails WCAG 2.1.1 Keyboard, 2.5.7 Dragging Movements, and potentially 2.5.8 Target Size (Minimum).

**What it does.**

- Constrains the container's block size (`height: 100dvh` for an app workspace or another bounded height) and uses `grid-template-columns: minmax(17.5rem, 23.75rem) 0.75rem minmax(0, 1fr)`, with `min-block-size: 0` and `min-inline-size: 0` on both panes so each pane's `overflow: auto` can work independently.
- Collapses to a single-pane drill-in below a content or container breakpoint: the list becomes the full-width screen, selecting an item shows the detail with a visible back control, and scroll position and focus are preserved intentionally.
- Turns the resizer into an accessible control using ARIA (Accessible Rich Internet Applications) attributes: `role="separator"`, `tabindex="0"`, an accessible name, `aria-orientation="vertical"` for a vertical divider between side-by-side panes, `aria-valuenow`, `aria-valuemin`, and `aria-valuemax`; supports Arrow keys, Home/End, and a visible focus ring.
- Gives pointer users a generous hit area of at least 24×24 CSS px (44×44 recommended for touch), uses `touch-action: none` on the handle so browser pan or zoom gestures do not hijack a drag, uses pointer capture so dragging continues outside the handle, and provides a non-drag collapse, preset, or reset button.

| Interaction method | What users need | Recommended implementation |
| --- | --- | --- |
| Drag with mouse or touch | Smooth resizing that does not select text or scroll the page | Handle with pointer capture, `touch-action: none`, a large hit area, and min/max width limits |
| Keyboard | Focus the divider and change pane width without a pointer | `tabindex="0"`, `role="separator"`, Arrow keys, Home/End, and a visible focus style |
| Single-pointer non-drag | Resize or collapse using clicks only, for people who cannot drag | Collapse, expand, preset-width, or reset button with the state announced |

**How it works.** The browser first needs a definite block size on the split container, then resolves the grid columns; a bare `1fr` detail track would otherwise keep a content-based minimum, so `minmax(0, 1fr)` and `min-inline-size: 0` let it shrink. With `min-block-size: 0` on both panes, each pane's `overflow: auto` becomes a separate scroll container inside the constrained grid; without that chain, the panes expand and one document scrollbar appears instead. For resizing, the separator is a focusable widget whose value lives in a CSS custom property (a reusable CSS variable) or an element style property; Pointer Events update it during a drag, while keydown handlers update the same value in steps. `aria-valuenow` mirrors the current width percentage so assistive technology announces changes as the user resizes.

```css
/* Split pane: constrained height, independent scroll, focusable divider */
.split {
  display: grid; height: 100dvh;
  grid-template-columns: minmax(17.5rem, 23.75rem) 0.75rem minmax(0, 1fr);
}
.split > .list, .split > .detail { min-block-size: 0; min-inline-size: 0; overflow: auto; }
.split > .divider { cursor: col-resize; touch-action: none; }
@media (width < 48rem) { .split > .divider { display: none; } .split { display: block; height: auto; } }
```

**How it helps (Real-world use).**

- An email client or support inbox shows conversations in a narrower list pane and the selected thread in the detail pane, each scrolling independently on desktop, with an inbox-to-thread drill-in on phones.
- A code editor, API explorer, or file manager shows a file tree beside an editor or preview; people can drag the divider, adjust it with Arrow keys, or use collapse and reset buttons.
- A documentation reader shows a searchable page list beside the article; on tablets the list becomes a slide-in picker rather than squeezing the article into a thin column.

**Common pitfalls.**

- **Wrong:** `grid-template-columns: minmax(280px, 380px) 1fr` with `overflow: auto` on the panes but no constrained container height or `min-height: 0` → **Why it breaks:** the grid row grows to the tallest pane, so both panes share one long page scroll and the `overflow` never creates independent scrolling; the bare `1fr` can also refuse to shrink below its content width → **Right fix:** give the split container a definite block size, use `minmax(0, 1fr)` for the detail track, add `min-block-size: 0` and `min-inline-size: 0` to both panes, and collapse to a single-pane drill-in on narrow screens.
- **Wrong:** a `<div class="divider">` with pointer drag handlers only and no role, tab stop, or keyboard support → **Why it breaks:** keyboard and screen-reader users cannot focus or move the divider, and people who cannot drag have no way to resize, failing WCAG 2.1.1, 2.5.7, and 4.1.2 Name, Role, Value → **Right fix:** implement a focusable `role="separator"` with an accessible name and value attributes, Arrow/Home/End keys, a visible focus style, a generous hit area, and a non-drag collapse or preset/reset control.
- **Wrong:** save pane sizes as fixed pixels and restore them unchanged on phones → **Why it breaks:** a layout saved on a wide desktop can leave the detail pane off-screen or create targets below the 24px minimum on mobile, and text zoom breaks the proportions → **Right fix:** store a proportional or clamped size, enforce min/max bounds, ignore desktop split state in narrow single-pane mode, and test at 320 CSS px and 400% zoom.

**2027 / Browser note.** Pointer Events, `touch-action`, CSS Grid, and CSS custom properties are stable in current browsers, so no new CSS syntax is required; the 2026–2027 requirement is mostly accessibility. WCAG 2.2 AA's 2.5.7 Dragging Movements and 2.5.8 Target Size (Minimum, 24×24 CSS px) apply now, so keep a non-drag control and a hit area larger than the visual line. Scrollbar gutters in panes can use `scrollbar-gutter: stable`, expected Baseline Widely around June 2027, and `content-visibility` is not a substitute for constrained scroll regions.

---

### Concept 6 · LAY.08.06 — Full-bleed sections [P1]

> **In one line:** A full-bleed section lets a background or color band span the full available page width while its readable content stays aligned to a centered inner container.

**What it is.** A full-bleed section is a full-width block whose background, border, or color extends edge to edge while the text and media inside align to a narrower centered column. It is common in marketing and editorial pages to create visual rhythm between constrained sections. The reliable pattern is a full-width outer section with no maximum width and an inner wrapper that owns `max-inline-size`, automatic inline margins, and side padding; the outer section does not need to escape normal flow with viewport units.

**Why it matters.** The popular `width: 100vw` or `margin-inline: calc(50% - 50vw)` technique treats the viewport width as the available page width, but `100vw` includes the width of a classic vertical scrollbar. On desktop platforms with non-overlay scrollbars, that can make the document wider than the visible client area and create horizontal scrolling or clipping. Text also touches screen edges on phones or notched devices without padding, and viewport-unit breakout math can misalign content and background when scrollbars, zoom, or nested containers change.

**What it does.**

- Makes the section a normal full-width block with `inline-size: 100%` and `box-sizing: border-box`; `box-sizing: border-box` includes padding and border inside the declared size so added padding never pushes the section wider.
- Places the background or color band on the full-width section and centers content inside an inner wrapper using `max-inline-size: 72rem; box-sizing: border-box; margin-inline: auto; padding-inline: clamp(1rem, 4vi, 2rem);`. `vi` is the viewport inline unit, so it scales with the inline axis under the current writing mode, while `clamp()` keeps side padding between a `1rem` minimum and a `2rem` maximum.
- Uses `padding-block` or a `rem`-bounded `clamp()` for vertical rhythm; spacing stays consistent as the background spans every width, and logical properties keep the layout correct in right-to-left text and vertical writing modes.
- Reserves scrollbar space with `scrollbar-gutter: stable` on the root when centered content symmetry matters, and accounts for `env(safe-area-inset-*)` around notches and home indicators if content reaches the edge in landscape; never uses `100vw` as a substitute for available inline width.

| Full-bleed technique | Width calculation | Main risk | Recommended use |
| --- | --- | --- | --- |
| Outer full-width section with inner max-width wrapper | `inline-size: 100%` on the outer block; inner wrapper centers with auto margins and side padding | Needs one extra wrapper element | Default for almost every full-bleed background, band, or border treatment |
| `width: 100vw` or `50vw` negative-margin breakout | Viewport width includes the classic scrollbar and is unrelated to the parent's available width | Horizontal overflow, scrollbar-width misalignment, and broken nesting inside padded containers | Avoid; use only for special art direction after explicit scrollbar and nesting tests |

**How it works.** A block-level section normally fills its containing block's inline size, so a section inside the body already spans all available space between the edges of the client area rather than extending under the scrollbar. The browser then lays out the inner wrapper as a block with a maximum inline width; when the parent is wider than that maximum, auto inline margins split the leftover space equally and center the content. Side padding insets text from the edges before the maximum width is reached, so at narrow widths the background still bleeds edge to edge while text remains readable. Because `100vw` is measured against the initial containing block including classic scrollbar gutter, it does not match that available section width, which is why the outer and inner structure is both simpler and more stable.

```css
/* Full-bleed band: background spans width, content stays centered */
.bleed {
  inline-size: 100%; box-sizing: border-box;
  background: #f4f6f8; padding-block: clamp(2rem, 6vi, 5rem);
}
.bleed > .inner {
  max-inline-size: 72rem; box-sizing: border-box; margin-inline: auto;
  padding-inline: clamp(1rem, 4vi, 2rem);
}
```

**How it helps (Real-world use).**

- A SaaS landing page alternates constrained hero copy with edge-to-edge tinted feature bands or testimonial sections whose inner text lines up with the hero column.
- A nonprofit campaign page uses full-width photo bands with dark overlays and centered content while the outer section background stays edge to edge on ultrawide monitors.
- A product launch page uses alternating color bands for pricing tiers or call-to-action sections, with `clamp()` padding preventing cramped text on phones and excessively wide gaps on desktops.

**Common pitfalls.**

- **Wrong:** `width: 100vw; margin-left: calc(50% - 50vw)` inside a centered container → **Why it breaks:** `100vw` includes classic scrollbar width, so the element extends beyond the client area and can create horizontal scrolling or clipping; the negative margin also depends on the parent's width and breaks inside padded or nested containers → **Right fix:** use a full-width outer section with an inner `max-inline-size` wrapper and auto inline margins; do not use `100vw` for inline width.
- **Wrong:** add side padding only to text inside a full-bleed section without setting `box-sizing` or aligning the background edge → **Why it breaks:** content and background align only at one viewport width; at narrow widths text touches the edge or the background stops short because padding expands a `content-box` element → **Right fix:** set `box-sizing: border-box` on the section and inner wrapper, keep the background on the outer full-width block, and put the centered max-width and responsive side padding on the inner wrapper.
- **Wrong:** expect `scrollbar-gutter: stable` to fix horizontal overflow caused by `100vw` → **Why it breaks:** reserving gutter space reduces layout shift when a scrollbar appears, but `100vw` still measures the gutter-inclusive viewport and overlay scrollbars do not reserve a gutter at all → **Right fix:** remove `100vw` inline sizing, keep `inline-size: 100%` on the full-width section, and test with both classic and overlay scrollbar settings.

**2027 / Browser note.** `scrollbar-gutter: stable` became Baseline Newly available in December 2024 (Safari 18.2+) and is expected to become Baseline Widely around June 2027; older Safari ignores it, and the property has no effect with overlay scrollbars. `vi`, `clamp()`, and logical properties are widely available, but the core fix for full-bleed sections remains structural: use a normal `inline-size: 100%` block and avoid `100vw`, which stays scrollbar-inclusive regardless of browser version.

---

### Concept 7 · LAY.08.07 — Scroll regions [P1]

> **In one line:** A scroll region is a carefully constrained container that scrolls independently inside a layout without making the whole page scroll or trapping keyboard and touch users.

**What it is.** A scroll region is an element with its own scrollport, the visible window through which its content scrolls, typically created by `overflow: auto` on a table body, side panel, code block, or app pane while the outer shell stays fixed. For it to work predictably, the height chain from the scroll container's ancestors must constrain its block size, and the region must be reachable and operable by keyboard. It also needs deliberate choices for clipping, scrollbar appearance, scroll chaining, sticky descendants, and print.

**Why it matters.** Putting `overflow: auto` on a table body without constraining the grid row or flex parent usually does nothing visible: the child expands to fit all rows, the page scrolls as one document, and the table header scrolls away. Once scrolling does work, clipped scroll regions can become inaccessible to keyboard users, nested scroll areas can trap wheel and touch gestures or chain scrolling into the page behind a modal, and fixed-height scroll panes print only the first visible page unless print styles reset them. Getting these details right is what makes an application shell feel stable instead of fragile.

**What it does.**

- Constrains the height chain: give the scroll container a definite height or place it inside a grid or flex track that can shrink, such as `grid-template-rows: minmax(0, 1fr)`, and set `min-height: 0; min-width: 0` (or logical `min-block-size: 0; min-inline-size: 0`) on the scrollable children so the automatic minimum size does not prevent shrinking.
- Chooses the right overflow value: use `overflow: auto` only on a pane that should scroll; use `overflow: clip` for decorative clipping or rounded corners because it does not create a scroll container, while `overflow: hidden`, `auto`, and `scroll` all create scroll containers that can still be scrolled programmatically or by focus and can capture `position: sticky`.
- Makes the region keyboard operable: if a scroll region has no focusable children, give it `tabindex="0"`, `role="region"`, an accessible `aria-label`, and a visible focus style; if it already contains focusable controls, focus moves through those normally. Reserve scrollbar space with `scrollbar-gutter: stable` on panes where classic scrollbars appear.
- Manages boundaries and print output: use `overscroll-behavior: contain` on modal or drawer panes and `dialog::backdrop` so reaching a scroll boundary stops chaining to the page behind it; add `scroll-padding-top` to scroll regions that contain sticky headers; and in `@media print` reset app and scroll containers to `height: auto; max-height: none; overflow: visible;`, applying `break-inside: avoid` only to discrete cards, figures, and table rows plus `break-after: avoid` on headings.

| Overflow value | Creates a scroll container? | Programmatic or focus scrolling? | Best use |
| --- | --- | --- | --- |
| `visible` | No | No; content spills outside the box | Default flow with no clipping |
| `clip` | No | No; clipped content stays hidden | Decorative clipping, rounded corners, and masks without scroll behavior |
| `hidden` | Yes | Yes; script and focus can scroll even with no visible scrollbar, and sticky descendants are captured | Rarely; only when programmatic scrolling is intended and focus is managed |
| `auto` or `scroll` | Yes | Yes; users and script can scroll, with `auto` showing scrollbars only when needed | Actual scroll panes and table bodies |

**How it works.** A scroll container is created by `overflow` values other than `visible` or `clip`, and it establishes its own scrollport and an independent block formatting context (a layout context that contains its children and prevents margins from collapsing through it). Although a scroll container's automatic minimum size as a flex or grid item is zero, its parent track still has to be constrained; if the grid or flex parent grows with content, the scroll container receives all the height it wants and never scrolls. Once constrained, the scroll container clips overflow to its padding box, shows scrollbars according to `auto` or `scroll`, and uses `scrollbar-gutter: stable` to reserve the scrollbar strip so content does not reflow when scrollbars appear. Sticky children stick relative to the nearest scroll container, while `overscroll-behavior: contain` stops scroll gestures at a boundary from moving an ancestor where the browser enforces it.

```css
/* Table pane: definite height, independent scroll, sticky header */
.table-pane {
  display: grid; grid-template-rows: auto minmax(0, 1fr);
  block-size: 70dvh; min-block-size: 0;
}
.table-pane > .scroller {
  min-block-size: 0; overflow: auto; overscroll-behavior: contain;
  scrollbar-gutter: stable; scroll-padding-top: 3rem;
}
.table-pane thead th { position: sticky; inset-block-start: 0; background: Canvas; }
```

**How it helps (Real-world use).**

- An admin table keeps its filter row and table header fixed while only the table body scrolls, with a sticky header row and a focusable scroll region keyboard users can reach and scroll.
- A code block or log viewer caps its height and scrolls horizontally and vertically inside a labelled, focusable region instead of widening the whole documentation page.
- A full-height mail or analytics shell makes the sidebar and main workspace scroll independently, while a modal dialog contains its own scroll and avoids scrolling the page behind it.

**Common pitfalls.**

- **Wrong:** add `overflow: auto` and `min-height: 0` to a table wrapper inside a grid, but never constrain the surrounding grid or flex ancestor with a definite height or shrinkable track → **Why it breaks:** the parent track is sized by content, so the wrapper receives the full content height and the scroll region never gets a scrollbar; the page scrolls instead → **Right fix:** constrain the chain with a definite block size or `grid-template-rows: auto minmax(0, 1fr)`, add `min-block-size: 0` and `min-inline-size: 0` to the scrollable child, and apply `overflow: auto` only to the intended scroller.
- **Wrong:** use `overflow: hidden` on a card with rounded corners and a sticky footer or sticky header → **Why it breaks:** `hidden` creates a scroll container that captures sticky positioning, so sticky descendants stick inside a non-scrolling box and appear to scroll away; it can also still be scrolled programmatically or when focus lands inside → **Right fix:** use `overflow: clip` on decorative or rounded wrappers, and reserve `overflow: hidden` for cases that intentionally need programmatic scroll behavior with managed focus.
- **Wrong:** print the screen layout without overriding scroll containers → **Why it breaks:** a fixed-height pane with `overflow: auto` prints only the visible portion of its content, cutting off most of a table or document → **Right fix:** in `@media print` set scroll containers back to `height: auto; max-height: none; overflow: visible;` (and `display: block` where a flex or grid wrapper prevents fragmentation), hide nonessential app chrome, allow long tables to break across pages, and use `break-inside: avoid` only on discrete cards, figures, and table rows plus `break-after: avoid` on headings.

**2027 / Browser note.** `overflow: clip` is available in current major browsers, while `overflow: hidden`, `auto`, and `scroll` still create scroll containers and capture sticky descendants. Chrome 132+ and Firefox make scroll regions without focusable children keyboard-focusable by default, but Safari did not yet do so in 2026, so keep explicit `tabindex="0"`, `role="region"`, and accessible naming for those regions. `overscroll-behavior` remains Limited overall because Safari still does not enforce it on non-scrollable scroll containers, though Chrome 144+ and Firefox 150+ added that in 2026; use it as progressive enhancement, including the `dialog::backdrop { overflow: hidden; overscroll-behavior: contain; }` modal pattern. `scrollbar-gutter: stable` is expected Baseline Widely around June 2027.

---

### Concept 8 · LAY.08.08 — Shell responsiveness [P0]

> **In one line:** Shell responsiveness defines how the app frame transforms on small screens, at high zoom, and in different writing directions without hiding essential controls or trapping focus.

**What it is.** Shell responsiveness is the set of layout transformations applied to the outer app shell: a desktop sidebar becomes an icon rail or accessible drawer, the header condenses or moves secondary actions into a menu, and mobile navigation may move into a bottom bar. Changes should follow available space and content needs using a container query (a CSS rule that responds to a container's own inline size rather than the viewport's) or `rem`/`em` media queries, not one arbitrary device breakpoint. It also covers viewport-height units, focus management, safe-area insets, target sizes, and reflow at 320 CSS px and 400% zoom.

**Why it matters.** App chrome that works on a desktop can consume most of a phone viewport: a 240px sidebar on a 360px phone leaves only 120px for content, and fixed chrome can obscure content or create two-dimensional scrolling at 400% zoom, failing WCAG 1.4.10 Reflow. A CSS-only off-canvas drawer that only moves off-screen visually leaves hidden links in the tab order, so keyboard users can focus invisible navigation and lose their place. Bottom navigation and condensed headers often fail when they ignore safe-area insets, touch target size, accessible labels, or dynamic viewport height as mobile browser controls appear and disappear.

**What it does.**

- Switches layouts based on available space with a container query on the shell or a `rem`/`em` media query where the layout actually breaks, rather than treating 1024px as a universal device boundary; test at 320 CSS px width and 400% zoom.
- Turns the narrow-screen sidebar into an accessible drawer: use a labelled native `<dialog>` opened with `showModal()`, or an equivalent tray that uses `inert` on the background (making it non-interactive and unfocusable), focus containment, Esc dismissal, focus return to the toggle, and scroll containment for the background.
- Condenses the header responsibly by wrapping, reducing spacing, or moving nonessential actions into an accessible menu; never hide essential navigation or account controls, and keep remaining pointer targets at least 24×24 CSS px, with 44×44 recommended for touch.
- Handles mobile bottom navigation and viewport sizing deliberately: label nav items, respect `env(safe-area-inset-bottom)` for device home indicators, add matching `padding-block-end` to main content when the bar overlays it, and size app shells with `100dvh` (dynamic viewport height, which follows the visible browser viewport) plus a `100vh` fallback.

| Narrow-screen pattern | Implementation choice | Accessibility and space payoff | Watch out for |
| --- | --- | --- | --- |
| Modal drawer through `<dialog>` with `showModal()` | Browser moves the dialog to the top layer, makes the rest inert, handles Esc, traps focus, and returns focus | Best default for navigation that temporarily covers the page | Needs an accessible name and close button; style `::backdrop` carefully |
| Icon rail | Show icons with accessible names and tooltips, expand on focus or hover | Saves inline width while keeping navigation visible | Icons alone need accessible names and at least 24×24 targets; do not remove labels from assistive technology |
| Bottom navigation | Labelled bar with safe-area padding and an explicit active state | Thumb-friendly navigation on phones | Reserve bottom content padding if it overlays content; avoid too many items; test short landscape viewports |

**How it works.** The shell is placed first with CSS Grid; responsive rules then change track counts, convert or hide navigation, and adjust the header based on the shell's own inline size or a text-relative media query. When a drawer opens as a modal `<dialog>`, the browser promotes it to the top layer, marks the rest of the document inert, keeps focus inside, handles Esc dismissal, and returns focus when it closes, eliminating the need for a hand-written focus trap. A bottom navigation bar can live in the layout's last grid row; if it is fixed, it uses `env(safe-area-inset-bottom)` to clear the home indicator and main content receives matching bottom padding so the final row remains reachable. `100dvh` follows the current visible viewport while the preceding `100vh` declaration provides a fallback for older browsers; testing at forced zoom and narrow widths confirms the shell reflows to a single column instead of requiring two-dimensional scrolling.

```css
/* Mobile shell: dynamic viewport height and safe-area-aware bottom nav */
.app-shell {
  display: grid; grid-template-rows: auto minmax(0, 1fr) auto;
  height: 100vh; height: 100dvh;
}
.app-shell > main { min-block-size: 0; overflow-y: auto; }
.bottom-nav { padding-block-end: calc(0.5rem + env(safe-area-inset-bottom)); }
```

**How it helps (Real-world use).**

- A project-management app collapses its full sidebar into a modal `<dialog>` drawer below tablet width, keeps a compact top header, and shows a three-item labelled bottom nav for Home, Tasks, and More on phones.
- An email or messaging app condenses the header toolbar, moves secondary actions into an overflow menu, and uses `100dvh` so the composer and message list fit the visible viewport when browser controls move.
- A documentation or e-commerce site turns wide multi-column navigation into a top disclosure or accessible drawer, keeps closed links out of the tab order, and reserves safe-area padding for bottom actions on notched phones.

**Common pitfalls.**

- **Wrong:** use a single `@media (max-width: 1024px)` rule that hides the sidebar with `display: none` or moves it off-screen with `transform` without an accessible replacement → **Why it breaks:** navigation disappears or remains tabbable while invisible, and users at high zoom or on small landscape screens get a broken frame with no way to reach sections → **Right fix:** use a content or container breakpoint, provide a visible menu button that opens a labelled modal drawer or disclosure, apply `inert` or remove hidden content from tab order, and return focus to the toggle on close.
- **Wrong:** hide essential header controls to make the header "condense" and rely on icon-only buttons without accessible names → **Why it breaks:** users lose search, account, or save actions, and screen-reader or voice-control users cannot identify icon buttons → **Right fix:** keep essential actions, move secondary items into an accessible menu with labels, allow header content to wrap or grow, and keep each target at least 24×24 CSS px with a clear focus style.
- **Wrong:** use `height: 100vh` for a full-screen mobile shell and a fixed bottom bar with no safe-area handling or content offset → **Why it breaks:** `vh` can extend under dynamic mobile browser controls, pushing the bottom bar out of view; on notched phones the home indicator overlaps controls or the bar covers the final content row → **Right fix:** use `100dvh` with a `100vh` fallback, add `env(safe-area-inset-bottom)` to bottom navigation, add matching bottom padding when navigation overlays content, and test short landscape viewports and 400% zoom.

**2027 / Browser note.** Native `<dialog>` with `showModal()` has been Baseline Widely available since March 2022 and is the preferred drawer and modal primitive; size container queries are widely available, and `100dvh` is stable in current browsers. `scrollbar-gutter: stable` is expected Baseline Widely around June 2027, useful on the root when a modal or page change would otherwise shift layout as the root scrollbar disappears. `overscroll-behavior` remains Limited for non-scrollable containers, so pair native dialog inertness with `dialog:modal { overscroll-behavior: contain; }` and `dialog::backdrop { overflow: hidden; overscroll-behavior: contain; }` as progressive enhancement, and avoid body `overflow: hidden` scroll-lock hacks that cause layout shift or are bypassed on iOS. Scroll-state container queries are still not Baseline in 2026.

### Authoritative Sources for Section 8

- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/overflow
- https://developer.mozilla.org/en-US/docs/Glossary/Scroll_container
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/position
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/scrollbar-gutter
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/overscroll-behavior
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/scroll-padding
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/scroll-margin-top
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Logical_properties_and_values
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/margin-inline-start
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/inset-inline-start
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/direction
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/writing-mode
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/content-visibility
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/contain-intrinsic-size
- https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/dialog
- https://developer.mozilla.org/en-US/docs/Web/API/HTMLDialogElement/showModal
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/break-inside
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Media_queries/Printing
- https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Roles/separator_role
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Scroll-driven_animations
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Conditional_rules/Container_scroll-state_queries
- https://www.w3.org/TR/WCAG22/
- https://www.w3.org/TR/WCAG22/#reflow
- https://www.w3.org/TR/WCAG22/#target-size-minimum
- https://www.w3.org/TR/WCAG22/#focus-not-obscured-minimum
- https://www.w3.org/TR/WCAG22/#dragging-movements
- https://www.w3.org/WAI/WCAG22/Understanding/reflow.html
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html
- https://www.w3.org/WAI/WCAG22/Techniques/css/C43
- https://www.w3.org/WAI/WCAG22/Techniques/failures/F110.html
- https://www.w3.org/TR/css-overflow-3/
- https://www.w3.org/TR/css-position-3/#sticky-pos
- https://www.w3.org/TR/css-scroll-snap-1/#scroll-padding
- https://www.w3.org/TR/css-logical-1/
- https://www.w3.org/TR/css-contain-2/
- https://www.w3.org/TR/css-sizing-4/#intrinsic-size-containment
- https://drafts.csswg.org/css-overscroll-1/
- https://drafts.csswg.org/scroll-animations-1/
- https://drafts.csswg.org/css-conditional-5/#scroll-state-container
- https://html.spec.whatwg.org/multipage/interactive-elements.html#the-dialog-element
- https://www.w3.org/TR/wai-aria-1.3/#separator
- https://www.w3.org/WAI/ARIA/apg/patterns/windowsplitter/
- https://www.w3.org/TR/css-writing-modes-4/
- https://www.w3.org/TR/css-break-3/
- https://web.dev/baseline
- https://web.dev/blog/web-platform-10-2026
- https://webstatus.dev/features/scrollbar-gutter
- https://webstatus.dev/features/content-visibility
- https://webstatus.dev/features/scroll-driven-animations
- https://web-platform-dx.github.io/web-features-explorer/features/overscroll-behavior/
- https://developer.chrome.com/docs/modern-web-guidance/guides/ui-components/dialog
- https://developer.chrome.com/docs/modern-web-guidance/guides/ui-atoms/state-aware-sticky-headers
- https://developer.chrome.com/blog/keyboard-focusable-scrollers
