# D04 · §3 Grid — 14 concepts

### Concepts

1. `LAY.03.01` — **grid-template-columns** `[P0]`
2. `LAY.03.02` — **grid-template-rows** `[P1]`
3. `LAY.03.03` — **fr units** `[P0]`
4. `LAY.03.04` — **repeat() and auto-fit/auto-fill** `[P0]`
5. `LAY.03.05` — **minmax()** `[P0]`
6. `LAY.03.06` — **grid-template-areas** `[P1]`
7. `LAY.03.07` — **Placement by line and span** `[P1]`
8. `LAY.03.08` — **Implicit tracks** `[P1]`
9. `LAY.03.09` — **gap, row-gap, column-gap** `[P0]`
10. `LAY.03.10` — **Alignment in grid** `[P1]`
11. `LAY.03.11` — **Dense packing** `[P2]`
12. `LAY.03.12` — **Subgrid** `[P1]`
13. `LAY.03.13` — **Grid for page shell** `[P0]`
14. `LAY.03.14` — **Grid performance** `[P2]`

### Quick Reference

- `LAY.03.01` **grid-template-columns** [P0] · Why: defines explicit column tracks, line names, and repeats. Apply: `repeat(12, minmax(0, 1fr))`, named lines such as `[content-start]`, explicit track counts before relying on auto-placement. Fails: bare `1fr` (which behaves as `minmax(auto, 1fr)`) letting minimum content size force overflow; gaps whose total exceeds the container even when tracks shrink to zero; `auto-fit` used outside `repeat()`.
- `LAY.03.02` **grid-template-rows** [P1] · Why: defines explicit row tracks; implicit rows are controlled separately by `grid-auto-rows`. Apply: explicit shell rows such as `64px minmax(0, 1fr)` inside a sized shell; `auto` or `minmax(min-content, max-content)` for content-driven rows; set `grid-auto-rows` for extra auto-generated rows. Fails: expecting `grid-template-rows` to size implicit rows, or a `1fr` row without a sized container—`1fr` behaves content-sized when there is no definite block space (see `LAY.03.13`).
- `LAY.03.03` **fr units** [P0] · Why: distributes leftover space after fixed tracks and gaps are deducted. Apply: `minmax(0, 1fr)` when tracks must shrink below their content minimum; remember gaps are fixed deductions, not fractional shares; handle inner overflow separately with wrapping, `min-width: 0`, or `overflow`. Fails: bare `1fr` tracks beside a fixed sidebar overflowing when content minimums plus fixed sizes and gaps exceed the container; assuming `fr` divides the full container width; total fixed gaps overflowing a narrow container.
- `LAY.03.04` **repeat() and auto-fit/auto-fill** [P0] · Why: creates responsive track counts without media queries. Apply: `repeat(auto-fit, minmax(min(100%, 16rem), 1fr))`; use `auto-fill` to retain empty tracks; cap the maximum track width or use `justify-content` when a few cards should not stretch across the row. Fails: raw `minmax(16rem, 1fr)` overflowing containers narrower than `16rem`; `auto-fit` with a `1fr` maximum stretching one or two cards to near-full width on wide screens; using `auto-fit`/`auto-fill` outside `repeat()` or with intrinsic track sizing.
- `LAY.03.05` **minmax()** [P0] · Why: bounds track minimum and maximum sizes. Apply: `minmax(12rem, 18rem)` or `clamp(12rem, 20vw, 18rem)` to bound both sides; `minmax(0, 1fr)` to remove the content-based minimum; `minmax(auto, 40ch)` only when the content minimum fits below the cap. Fails: an unbounded sidebar such as `minmax(12rem, 1fr)` or one collapsing to zero with `minmax(0, 1fr)`; `minmax(auto, 40ch)` exceeding `40ch` when min wins over max; using `fr` as the minimum.
- `LAY.03.06` **grid-template-areas** [P1] · Why: readable named page regions. Apply: rectangular, contiguous areas with equal cell counts per row, `.` for empty cells, `grid-area: <name>` on children, and visual regions aligned with DOM/source order. Fails: using areas to visually reorder meaningful content away from DOM, tab, or reading order (CSS does not change focus order, and `reading-flow` is not Baseline); non-rectangular or mismatched area definitions, which make the declaration invalid.
- `LAY.03.07` **Placement by line and span** [P1] · Why: precise line/span composition. Apply: `grid-column: 1 / -1` for the whole explicit column range; `grid-column: span 2` or `grid-row: span 2`; `grid-area: 2 / 1 / 3 / 3` (row-start / column-start / row-end / column-end). Fails: expecting `1 / -1` or other negative lines to cover implicit tracks—negative lines count only within the explicit grid, so `grid-row: 1 / -1` with implicit rows effectively covers one row; line numbers beyond the explicit grid creating unexpected implicit tracks.
- `LAY.03.08` **Implicit tracks** [P1] · Why: placement or auto-placement beyond explicit tracks creates implicit rows or columns. Apply: declare enough explicit tracks and keep placements in range; size overflow with `grid-auto-rows` and `grid-auto-columns` (for example `grid-auto-rows: minmax(0, auto)` for shrinkable rows); use `grid-auto-flow` deliberately. Fails: an item placed in column 13 of a 12-column grid creating an unexpected implicit column, not a row; extra auto-placed rows left at default `auto` when uniform sizing was intended.
- `LAY.03.09` **gap, row-gap, column-gap** [P0] · Why: native gutters between adjacent grid tracks only. Apply: `gap` on the spacing scale, or two-value `gap: row column` / separate `row-gap` and `column-gap` when axes differ; use container padding for outer spacing. Fails: adding item margins on top of gap (grid-item margins do not collapse and double the rhythm); expecting gap to pad outer edges; fixed gaps whose total exceeds a narrow container, since gaps are deducted before `fr` distribution.
- `LAY.03.10` **Alignment in grid** [P1] · Why: aligns tracks, all items, or individual items on the inline and block axes. Apply: `justify-content`/`align-content` (or `place-content`) for tracks inside the container; `justify-items`/`align-items` (or `place-items`) for items inside their grid areas; `justify-self`/`align-self` (or `place-self`) per item; `text-align` for text inside an item; consider `safe center` to avoid overflow clipping. Fails: expecting `justify-items: center` to center text inside a stretched card—it centers the card's box in its grid area and can shrink auto-width items; applying `text-align: center` to the grid container and having it inherit into cards; assuming `place-content` aligns items.
- `LAY.03.11` **Dense packing** [P2] · Why: fills earlier holes but can reorder auto-placed items visually. Apply: `grid-auto-flow: row dense` (or `dense`) only for order-insensitive galleries or collections; keep DOM order meaningful and verify tab/focus order. Fails: dense reordering interactive or ordered content so focus and reading order jump; expecting `dense` to move explicitly placed items, since it affects only auto-placement.
- `LAY.03.12` **Subgrid** [P1] · Why: aligns nested content to parent grid tracks. Apply: to align internal card rows, give cards `display: grid; grid-row: span N; grid-template-rows: subgrid`; use `grid-template-columns: subgrid` for nested columns, or subgrid both axes; the subgrid item must span parent tracks in that axis; gaps inherit, line numbers restart, and no implicit tracks are created in a subgridded axis. Fails: using column subgrid to fix misaligned card rows; extra auto-placed children piling into the last subgridded track. Subgrid is Baseline widely available (cross-browser since September 2023), so `@supports` is only for legacy browsers.
- `LAY.03.13` **Grid for page shell** [P0] · Why: maintainable named-region page/app shell. Apply: `display: grid; grid-template: "sidebar header" 64px "sidebar main" minmax(0, 1fr) / 240px minmax(0, 1fr)`; give the shell a definite block size for the `1fr` row—`height: 100dvh` with `main { min-height: 0; overflow: auto; }` for a viewport-constrained app shell with internal scrolling, or `min-height: 100dvh` for a page layout that may grow; collapse the sidebar on narrow screens. Fails: no height/min-height, so the `1fr` row only fits content and does not fill the viewport; `min-height` with tall content letting main grow instead of scrolling internally; bare `1fr` tracks blown out by content; fixed `240px` sidebar overflowing narrow screens.
- `LAY.03.14` **Grid performance** [P2] · Why: very large grids or long track lists can add layout cost, but cost depends on complexity and content, not cell count alone. Apply: measure with browser tooling; keep track counts and spanning modest; virtualize/window or paginate huge data sets, and use semantic `<table>` for tabular data; for long offscreen sections use `content-visibility: auto` with `contain-intrinsic-size`; consider containment for isolated heavy widgets. Fails: claiming a 1,000-cell grid inherently stalls style recalculation—style recalc is usually not the bottleneck, and layout/paint and complexity matter; using CSS Grid as a substitute for data virtualization; expecting `content-visibility: auto` to remove DOM/script/style costs or replace virtualization.

### §3 Reference Article — Grid

> **Scope.** This section covers all 14 CSS Grid concepts, `LAY.03.01` through `LAY.03.14`, from defining explicit tracks and sizing them to placement, gaps, alignment, subgrid, page shells, and performance. A grid container turns its direct children into grid items and lays them into rows and columns called tracks, which sit between numbered grid lines and meet at cells; tracks you declare form the explicit grid, while tracks the browser adds for extra items form the implicit grid.

### How the Concepts Fit Together

1. **Container:** `display: grid` turns an element into a grid container and makes its direct children grid items. The container establishes the grid formatting context; the items are placed into tracks and cells inside it.
2. **Explicit tracks:** `grid-template-columns` and `grid-template-rows` declare the columns and rows you control, while `grid-template-areas` gives regions readable names. Together they define the explicit grid and its numbered lines.
3. **Flexible sizing:** `fr`, `repeat()`, and `minmax()` decide how tracks share leftover space, repeat patterns, and respect minimum or maximum sizes. This is where most responsive column behavior lives.
4. **Placement and implicit tracks:** Line-and-span placement and named areas put items where you want them. Anything that falls outside the explicit grid creates implicit tracks, which are sized by `grid-auto-rows`, `grid-auto-columns`, and the packing behavior of `grid-auto-flow`.
5. **Spacing and alignment:** `gap` spaces adjacent tracks, while box alignment properties position tracks inside the container, items inside their grid areas, or one item on its own. `text-align` handles text inside an item.
6. **Advanced layouts and scale:** Subgrid shares parent tracks with nested grids, page-shell patterns combine named areas with deliberate height control, and large grids need sensible track counts, measured rendering, and virtualization or pagination for huge data sets.

**Useful distinctions:**
- **Track, line, and cell:** A track is a row or column; a line is a boundary between tracks; a cell is the intersection of one row and one column.
- **Explicit vs. implicit grid:** Explicit tracks are declared with `grid-template-*`; implicit tracks are added by the browser when placement or auto-placement runs past the explicit grid.
- **Bare `1fr` vs. `minmax(0, 1fr)`:** Bare `1fr` means `minmax(auto, 1fr)` and keeps a content-based minimum; `minmax(0, 1fr)` removes that floor so the track can shrink.
- **`auto-fit` vs. `auto-fill`:** Both choose a responsive track count, but `auto-fit` collapses empty tracks while `auto-fill` keeps them.
- **Container, item, and self alignment:** `justify-content`/`align-content` position tracks; `justify-items`/`align-items` position every item in its area; `justify-self`/`align-self` override one item.

---

### Concept 1 · LAY.03.01 — grid-template-columns [P0]

> **In one line:** `grid-template-columns` defines the columns a grid container creates and how wide each column may become.

**What it is.** `grid-template-columns` defines the explicit column tracks of a grid container. Each entry creates one column between two vertical grid lines, and the lines receive numbers starting at 1. The property can also assign line names so items can be placed by readable labels instead of counted line numbers.

**Why it matters.** It sets the horizontal structure that every grid item is placed into. Without useful column definitions, auto-placement puts each child in a single column on its own row, which is rarely the multi-column layout a team expects. Weak flexible columns can also let long words or wide children push a grid wider than its container.

**What it does.**
- Accepts fixed lengths and percentages such as `240px` and `25%`, plus content keywords such as `auto`, `min-content`, and `max-content`.
- Accepts flexible `fr` units and `minmax()` ranges so columns can share space or stay within limits.
- Accepts `repeat()` patterns for fixed counts like `repeat(12, 1fr)` or responsive auto-repeat patterns.
- Accepts named grid lines such as `[content-start]` and multiple names on the same line.

**How it works.** The browser reads the track list from start to finish and creates a line before the first column, between each pair of columns, and after the last column. A fixed `repeat()` count expands into that many track definitions before sizing, and named lines such as `[full-start]` join the same line map. Bare `1fr` is equivalent to `minmax(auto, 1fr)`, so a column's content-based automatic minimum can make it wider than its equal share. `minmax(0, 1fr)` lowers the minimum to zero so the track can shrink, though inner content still needs wrapping, `min-width: 0`, or controlled overflow to avoid spilling out.

```css
.dashboard {
  display: grid;
  /* 12 flexible columns plus named outer lines */
  grid-template-columns: [full-start] repeat(12, minmax(0, 1fr)) [full-end];
  gap: 1rem;
}
```

**How it helps (Real-world use).** Use it for dashboard column systems, card grids, form layouts, and page shells where every row must share the same column structure. Named lines are especially useful in editorial layouts where a headline or media block needs to align to a specific content boundary.

**Common pitfalls.**
- **Wrong:** `grid-template-columns: auto-fit` → **Why it breaks:** `auto-fit` is not a track size and is only valid inside `repeat()` → **Right fix:** use `grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr))`.
- **Wrong:** bare `1fr` columns holding long unbroken text → **Why it breaks:** bare `1fr` is `minmax(auto, 1fr)`, so min-content can force the column wider than its share → **Right fix:** use `minmax(0, 1fr)` and allow content to wrap, scroll, or shrink with `min-width: 0`.
- **Wrong:** large fixed column gaps on a narrow container → **Why it breaks:** gaps are fixed deductions, and tracks cannot shrink below zero to absorb them → **Right fix:** keep gaps responsive with `clamp()` or smaller values and test very narrow widths.

---

### Concept 2 · LAY.03.02 — grid-template-rows [P1]

> **In one line:** `grid-template-rows` defines the explicit rows of a grid container and their heights.

**What it is.** `grid-template-rows` defines the explicit row tracks of a grid container. Each entry creates one horizontal row between two horizontal grid lines, and those lines can be numbered or named. Rows the browser adds later for extra items are implicit rows and are controlled separately by `grid-auto-rows`.

**Why it matters.** It controls vertical structure, such as a fixed header above a main area that should fill the rest of a shell. Without deliberate row definitions, auto-height rows can look fine with short content and then break when a long panel or viewport constraint appears. A `1fr` row also needs a sized container with free block space; otherwise it simply fits its content.

**What it does.**
- Accepts fixed heights, percentages, `auto`, `min-content`, `max-content`, `fr`, `minmax()`, and `repeat()`.
- Supports named horizontal lines such as `[header-end]` for clear row-based placement.
- Sizes only explicit rows; use `grid-auto-rows` for rows generated automatically after the explicit grid.
- Can include `1fr` rows that share leftover vertical space when the container has a definite height or available block space.

**How it works.** `grid-template-rows` creates explicit horizontal tracks in order and numbers the horizontal lines around them. Fixed rows, such as a `64px` header, take their stated size first, and `1fr` rows share whatever block space remains after fixed tracks and row gaps. If the container has no definite height or min-height, there is no free block space to share, so a `1fr` row sizes to its content. Rows created automatically after the explicit grid are implicit tracks and use `grid-auto-rows`, which defaults to `auto`.

```css
.app-shell {
  display: grid;
  /* Fixed header, flexible main row, regular implicit rows */
  grid-template-rows: 64px minmax(0, 1fr);
  grid-auto-rows: minmax(4rem, auto);
  min-height: 100dvh;
}
```

**How it helps (Real-world use).** Use it for app shells with a fixed header and flexible main pane, modal dialogs with fixed header and footer rows, and documentation layouts with a sticky toolbar above scrolling content. It is also the backing structure for dashboard tiles whose heights need a consistent rhythm.

**Common pitfalls.**
- **Wrong:** expecting `grid-template-rows` to size extra rows created by auto-placement → **Why it breaks:** `grid-template-rows` controls explicit rows only → **Right fix:** set `grid-auto-rows` for implicit rows.
- **Wrong:** a `1fr` row in an auto-height grid → **Why it breaks:** there is no leftover block space to distribute, so the row becomes content-sized → **Right fix:** give the shell `height: 100dvh` for a fixed app frame or `min-height: 100dvh` for a page that may grow.
- **Wrong:** a bare `1fr` main row holding tall or wide content → **Why it breaks:** its automatic minimum can make the row grow beyond the viewport or overflow its track → **Right fix:** use `minmax(0, 1fr)` and let the main area scroll with `min-height: 0; overflow: auto`.

---

### Concept 3 · LAY.03.03 — fr units [P0]

> **In one line:** `fr` shares the space left after fixed tracks and gaps, rather than dividing the whole container equally.

**What it is.** The `fr` unit is a flexible length that represents a share of the leftover space in a grid container. After fixed-size tracks and gaps are accounted for, `fr` tracks split what remains according to their factors. It is not a percentage of the container, so `1fr` and `50%` are different tools.

**Why it matters.** It makes fluid columns and rows without hard-coded percentages that break when gaps change. A common bug is assuming `fr` shares out the full width or that `1fr` always shrinks; in reality gaps come off first and `1fr` carries an automatic minimum. Understanding both rules prevents sidebar-plus-content layouts from overflowing on smaller screens.

**What it does.**
- Shares leftover space proportionally, so `1fr 2fr` gives the second track twice the flexible share of the first.
- Works alongside fixed tracks, `minmax()`, and `repeat()` in the same track list.
- Deducts fixed tracks and gaps before flexible space is calculated.
- Keeps a content-based automatic minimum in bare `1fr`; wrap it in `minmax(0, 1fr)` to allow shrinking below content.

**How it works.** The browser first resolves non-flexible tracks and subtracts gaps from the grid's inner size. It divides the remaining free space by the sum of the `fr` factors and gives each flexible track its share, so `1fr` and `2fr` end up at one-third and two-thirds of the leftover space. Gaps are fixed deductions rather than fractional shares, and their total can overflow a container that is narrower than the gaps alone. Because bare `1fr` means `minmax(auto, 1fr)`, content minimums are considered before free space is shared; use `minmax(0, 1fr)` when tracks must shrink below content.

```css
.workspace {
  display: grid;
  /* Sidebar is fixed; remaining space is shared 2 to 1 */
  grid-template-columns: 16rem minmax(0, 2fr) minmax(0, 1fr);
  gap: 1rem;
}
```

**How it helps (Real-world use).** Use `fr` for sidebar-and-main layouts, media-plus-details splits, multi-column card rows, and flexible dashboard spans where available width should be shared. It is the right tool when columns should stay proportional after fixed elements and gutters are subtracted.

**Common pitfalls.**
- **Wrong:** assuming `1fr 1fr` splits the full container width → **Why it breaks:** fixed tracks and gaps are removed first, so the columns only share the remainder → **Right fix:** account for gaps and use `minmax(0, 1fr)` where columns must shrink cleanly.
- **Wrong:** bare `1fr` beside a fixed sidebar with long content → **Why it breaks:** min-content can force the flexible track wider than the remaining space → **Right fix:** use `minmax(0, 1fr)` and handle inner overflow with wrapping, `min-width: 0`, or a scroll container.
- **Wrong:** `minmax(1fr, 2fr)` → **Why it breaks:** `fr` is invalid as the minimum argument of `minmax()` → **Right fix:** put `fr` only in the maximum slot, such as `minmax(0, 2fr)` or `minmax(12rem, 2fr)`.

---

### Concept 4 · LAY.03.04 — repeat() and auto-fit/auto-fill [P0]

> **In one line:** `repeat()` creates repeated grid tracks, and `auto-fit` or `auto-fill` lets the browser choose how many responsive columns fit on one row.

**What it is.** `repeat()` is a CSS function that repeats one or more track definitions a fixed number of times or lets the browser choose the count automatically. `auto-fit` and `auto-fill` are repeat counts, not standalone track sizes, so they are only valid inside `repeat()` and only with a valid fixed-size or flexible track pattern. `auto-fill` keeps empty repeated tracks, while `auto-fit` collapses them when there are fewer items than tracks.

**Why it matters.** It lets a card grid adapt its column count to the available container width without a separate media query for every breakpoint. Used carelessly, though, a fixed minimum like `16rem` overflows containers narrower than `16rem`, and `auto-fit` can stretch one or two cards across a very wide row. Choosing between `auto-fit` and `auto-fill`, and making the minimum shrinkable, keeps the layout predictable.

**What it does.**

| Pattern | What the browser does | Best for |
| --- | --- | --- |
| `repeat(3, 1fr)` | Creates exactly three equal flexible tracks. | Layouts that need a fixed column count. |
| `repeat(auto-fill, minmax(min(100%, 16rem), 1fr))` | Fits as many tracks as possible and keeps empty tracks in the grid. | Galleries where empty slots preserve the column rhythm. |
| `repeat(auto-fit, minmax(min(100%, 16rem), 1fr))` | Fits as many tracks as possible, then collapses empty repeated tracks. | Card grids where remaining cards should share the row. |
| `minmax(16rem, 1fr)` without `min(100%, 16rem)` | Demands at least a `16rem` track even when the container is narrower. | Avoid on narrow layouts; wrap the minimum in `min(100%, 16rem)`. |

**How it works.** For `auto-fill` and `auto-fit`, the browser calculates how many tracks of the minimum size plus gaps fit inside the container's content box. It creates that many tracks, then lets the flexible maximums share any leftover space. `auto-fill` keeps empty repeated tracks in the grid, while `auto-fit` collapses empty tracks to zero size so the remaining tracks stretch across the row. Wrapping the minimum in `min(100%, 16rem)` lets the minimum shrink below `16rem` when the container itself is narrower, preventing a one-column overflow on small screens.

```css
.card-grid {
  display: grid;
  /* One column fits narrow screens; extra width is shared */
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr));
  gap: 1rem;
}
```

**How it helps (Real-world use).** Use it for product card grids, photo galleries, dashboard widget collections, and other repeated items that should fit as many columns as the container allows. It is also useful inside narrow dashboard panels where the container width matters more than the viewport width.

**Common pitfalls.**
- **Wrong:** `repeat(auto-fit, minmax(16rem, 1fr))` on a container narrower than `16rem` → **Why it breaks:** the fixed `16rem` minimum cannot shrink, so the single column overflows its container → **Right fix:** use `minmax(min(100%, 16rem), 1fr)`.
- **Wrong:** `auto-fit` with one or two cards on a wide screen → **Why it breaks:** empty tracks collapse and the remaining `1fr` tracks stretch each card across almost the whole row → **Right fix:** use `auto-fill`, cap the maximum track size, or limit the grid's `max-width` or use `justify-content`.
- **Wrong:** `auto-fit` or `auto-fill` used outside `repeat()`, or combined with intrinsic sizing like `min-content` → **Why it breaks:** these keywords are only valid as auto-repeat counts with valid track sizing → **Right fix:** keep them inside `repeat()` with a fixed-size or `minmax()` pattern.

---

### Concept 5 · LAY.03.05 — minmax() [P0]

> **In one line:** `minmax()` gives a grid track a minimum size it cannot go below and a maximum size it should not exceed.

**What it is.** `minmax()` is a track-sizing function that sets a minimum and a maximum size for one grid track. It lets a column or row shrink down to a safe floor and grow only up to a chosen ceiling. If the maximum is smaller than the minimum, the maximum is ignored and the minimum wins.

**Why it matters.** It stops a track from collapsing below a usable minimum or growing past a comfortable maximum. Without a bounded range, sidebars can be crushed by content, cards can stretch across huge monitors, or text columns can become unreadably wide. `minmax()` also gives you a safe way to clear `1fr`'s content-based floor with `minmax(0, 1fr)`.

**What it does.**

| Pattern | What it does | Use it when |
| --- | --- | --- |
| `minmax(12rem, 18rem)` | Keeps the track between a `12rem` floor and an `18rem` ceiling. | You want a bounded sidebar, tile, or media panel. |
| `minmax(0, 1fr)` | Allows a flexible track to shrink to zero instead of respecting content minimums. | The track must share space and shrink inside a constrained container. |
| `minmax(auto, 40ch)` | Uses the content-based automatic minimum but tries to cap growth at `40ch`. | The content's minimum is known to stay below the cap. |
| `minmax(12rem, 1fr)` | Sets a floor of `12rem` but has no upper cap, so the track can keep growing. | You need a minimum width only, not a bounded range. |

**How it works.** Track sizing starts at the minimum value and grows toward the maximum only if extra space is available. If the maximum is smaller than the minimum, the browser ignores the maximum and keeps the minimum, so the range never becomes smaller than its own floor. `fr` is allowed only as the maximum argument because it represents a share of leftover space; using it as the minimum makes the declaration invalid. When the minimum is `auto` or a content keyword, content can also influence the final size, which is why a vague minimum can beat a tight cap.

```css
.layout {
  display: grid;
  /* Bounded sidebar plus a flexible, shrinkable main column */
  grid-template-columns: minmax(12rem, 18rem) minmax(0, 1fr);
  gap: 1.5rem;
}
```

**How it helps (Real-world use).** Use it for bounded sidebars, readable article columns, media cards with a minimum useful width, and layouts that combine a fixed floor with a flexible ceiling. It is the go-to tool for preventing both collapsed rails and oversized cards.

**Common pitfalls.**
- **Wrong:** `minmax(12rem, 1fr)` when the goal is a capped sidebar → **Why it breaks:** `1fr` has no upper limit, so the track keeps growing with available space → **Right fix:** use `minmax(12rem, 18rem)` or `clamp(12rem, 20vw, 18rem)`.
- **Wrong:** `minmax(auto, 40ch)` with long unbreakable content → **Why it breaks:** if the content-based minimum is larger than `40ch`, the maximum is ignored and the track exceeds the cap → **Right fix:** use a fixed or percentage minimum, allow wrapping, or enforce a safe `min-width: 0` with overflow handling.
- **Wrong:** `minmax(1fr, 2fr)` → **Why it breaks:** `fr` cannot be used as a `minmax()` minimum → **Right fix:** use a length, percentage, or `0` for the minimum and `fr` for the maximum, such as `minmax(0, 2fr)`.

---

### Concept 6 · LAY.03.06 — grid-template-areas [P1]

> **In one line:** `grid-template-areas` describes a grid as a readable map of named regions, and children join those regions with `grid-area`.

**What it is.** `grid-template-areas` defines named regions in a grid by drawing a small text map with quoted row strings. Each token in the map names a group of cells, and the browser turns those names into placement areas. Children then join a region with `grid-area`, so the CSS reads like a diagram of the page.

**Why it matters.** It makes complex page shells and dashboards readable at a glance, because teammates can see where the header, sidebar, and main regions sit without tracing line numbers. Changing a region in one place can reposition multiple children, and media queries can redefine the map for narrow screens. The tradeoff is that named areas only change visual placement; they do not change DOM, focus, or reading order.

**What it does.**
- Each quoted string represents one grid row, and each space-separated token represents one cell; every row must contain the same number of cells.
- Each repeated name must form a single rectangular, contiguous area; areas cannot be L-shaped, split, or diagonal.
- A `.` token marks an empty cell that is not part of any named region.
- Children join a region with `grid-area: nav` (or the full `grid-area` shorthand) and can also be placed on a named line.

**How it works.** Each quoted row string corresponds to one grid row, and each space-separated token maps to one cell in that row. For the declaration to remain valid, every row string must contain the same number of cells, and every named area must be a single contiguous rectangle. A dot `.` marks an empty cell, and children join a region by setting `grid-area` to the area name. The browser places items into those named cells visually, but DOM order, tab order, and screen-reader order stay unchanged.

```css
.page {
  display: grid;
  grid-template-columns: 1fr 3fr;
  /* Each named area must be a single rectangle */
  grid-template-areas:
    "nav header"
    "nav main";
}
.nav { grid-area: nav; }
```

**How it helps (Real-world use).** Use it for page shells such as header, sidebar, main, and footer; dashboards with navigation and content areas; and promotional layouts that rearrange regions across breakpoints. It is easiest to maintain when the area names match the page landmarks teammates already use.

**Common pitfalls.**
- **Wrong:** using dense or `reading-flow` to fix reading order → **Why it breaks:** CSS Grid areas do not change DOM, focus, or screen-reader order, and `reading-flow` is not a cross-browser baseline fix → **Right fix:** keep DOM order aligned with visual order; if content order matters, reorder the markup, using a true sequence.
- **Wrong:** an L-shaped area, a split area name, or rows with different token counts → **Why it breaks:** the `grid-template-areas` declaration becomes invalid and the named regions are ignored → **Right fix:** make each area a rectangle, repeat the name consistently, and keep every row string equal in cell count.
- **Wrong:** children not assigned to regions → **Why it breaks:** unassigned children are auto-placed into available cells and can land outside the intended map → **Right fix:** give each direct child a matching `grid-area` name.

**2027 / Browser note.** `reading-flow` and `reading-order` can make sequential focus and reading order follow visual grid order in Chromium, but as of late 2026 they remain limited-availability and not Baseline in Firefox or Safari. Keep DOM order meaningful and treat those properties as a progressive enhancement, not a repair for visually reordered content.

---

### Concept 7 · LAY.03.07 — Placement by line and span [P1]

> **In one line:** Line and span placement puts an item between exact grid lines or stretches it across a set number of tracks.

**What it is.** Line-based placement is the technique of placing an item by specifying the grid lines where it starts and ends. `grid-column` and `grid-row` control the column and row axes, while the `grid-area` shorthand can set row-start, column-start, row-end, and column-end in one declaration. Positive line numbers count from the start of the explicit grid, and negative numbers count backward from its end.

**Why it matters.** It gives precise control for layouts where auto-placement cannot know the intended composition, such as a banner spanning every column or a sidebar card spanning several rows. The main traps are negative line numbers and implicit tracks: `-1` refers to the end of the explicit grid, not the end of everything the browser creates. Knowing exactly which lines are explicit prevents items from landing in surprise tracks.

**What it does.**
- `grid-column: 1 / -1` spans from the first explicit column line to the last explicit column line.
- `grid-column: span 2` or `grid-row: span 2` makes an item cover two tracks from its starting position.
- `grid-area: 2 / 1 / 3 / 3` sets row-start, column-start, row-end, and column-end in that order.
- Placement beyond the explicit grid creates implicit tracks sized by `grid-auto-rows` and `grid-auto-columns`.

**How it works.** Positive line numbers count from the start of the explicit grid, and negative numbers count backward from its end, so `-1` means the last explicit line. `grid-column: 1 / -1` therefore spans all explicit columns, but it stops before any implicit columns created by overflow placement. With only one explicit row and extra implicit rows, `grid-row: 1 / -1` covers the explicit range only, not the full set of auto-generated rows. Any placement line beyond the explicit grid creates implicit tracks sized by `grid-auto-columns` or `grid-auto-rows`.

```css
.feature {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
}
.feature__lead {
  /* Span all explicit columns and two rows */
  grid-column: 1 / -1;
  grid-row: 1 / span 2;
}
```

**How it helps (Real-world use).** Use it for full-width hero banners, featured cards that span multiple columns, sidebars that cover several rows, and overlays placed in exact grid cells. It is especially valuable in editorial layouts where alignment to a shared column grid is part of the design.

**Common pitfalls.**
- **Wrong:** expecting `grid-column: 1 / -1` to cover implicit columns → **Why it breaks:** `-1` counts only the explicit grid's last line → **Right fix:** declare the needed columns explicitly or use a known span and size extra columns with `grid-auto-columns`.
- **Wrong:** `grid-row: 1 / -1` with implicit rows → **Why it breaks:** negative lines ignore implicit tracks, so the item does not span all auto-generated rows → **Right fix:** declare the rows explicitly or use a known `span` value.
- **Wrong:** placement lines beyond the explicit grid → **Why it breaks:** the browser creates extra implicit tracks and changes the layout unexpectedly → **Right fix:** keep placement in range, or deliberately define and size the extra tracks with `grid-auto-rows` and `grid-auto-columns`.

---

### Concept 8 · LAY.03.08 — Implicit tracks [P1]

> **In one line:** `grid-auto-rows` and `grid-auto-columns` size the extra tracks the browser creates outside the explicit grid.

**What it is.** Implicit tracks are rows or columns the browser creates automatically when grid items are placed outside the explicit grid. They are controlled by `grid-auto-rows` for extra rows and `grid-auto-columns` for extra columns. Both properties default to `auto`, so an implicit track normally sizes itself to its content.

**Why it matters.** Most grids start with enough explicit tracks for the common case, but lists grow, filters add items, and a single off-by-one placement can create extra tracks. If those tracks are left at their default `auto` size, spacing and alignment can change unpredictably; if placement pushes items into the wrong axis, a 12-column layout can gain unwanted columns as well as rows. Controlling implicit tracks keeps overflow behavior intentional.

**What it does.**
- `grid-auto-rows` sizes automatic rows, and `grid-auto-columns` sizes automatic columns.
- `grid-auto-flow` values `row` (default), `column`, `row dense`, and `column dense` decide how auto-placement advances and whether it backfills holes.
- Auto-placement fills explicit tracks first, then creates implicit tracks once items run out of room; explicit line placements beyond the explicit grid also create implicit tracks.
- In a 12-column grid, placing an item in column 13 creates an implicit column, while extra cards in normal row flow create implicit rows.

**How it works.** The explicit grid is the rectangle declared by `grid-template-columns`, `grid-template-rows`, and `grid-template-areas`. Auto-placement begins at the first explicit cell and follows `grid-auto-flow`, moving across columns and then down rows in the default row mode. When there is no room left in the explicit tracks, the browser adds implicit tracks in the flow direction and sizes them with `grid-auto-rows` or `grid-auto-columns`. Explicit placement past the declared lines creates the needed implicit tracks too, even when auto-placement is not involved.

```css
.feed {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  /* Extra auto-placed cards create rows with this rhythm */
  grid-auto-rows: minmax(4rem, auto);
  /* Keep any unexpected extra columns purposeful */
  grid-auto-columns: minmax(0, 1fr);
  gap: 1rem;
}
```

**How it helps (Real-world use).** Use it for card feeds, activity lists, dashboard widget collections, and boards where new items arrive without a fixed count. It also helps when a 12-column layout must tolerate an occasional off-grid placement without collapsing the spacing rhythm.

**Common pitfalls.**
- **Wrong:** forcing a card into an implicit row in a 12-column grid → **Why it breaks:** placing an item in column 13 creates an implicit column, not an implicit row, because the two axes are separate → **Right fix:** keep placements within the explicit lines, or size the correct overflow axis with `grid-auto-columns` or `grid-auto-rows`.
- **Wrong:** leaving implicit rows at the default `auto` size when uniform cards are expected → **Why it breaks:** each implicit row measures its own content, so rows can vary in height → **Right fix:** set `grid-auto-rows` deliberately, such as `minmax(4rem, auto)`.
- **Wrong:** placing an item far outside the explicit grid to avoid auto-placement → **Why it breaks:** placement past the explicit lines still creates implicit tracks and can widen or lengthen the grid → **Right fix:** keep placement in range or define and size those implicit tracks on purpose.

---

### Concept 9 · LAY.03.09 — gap, row-gap, column-gap [P0]

> **In one line:** `gap` sets consistent space only between grid tracks, with separate row and column values when the axes need different spacing.

**What it is.** `gap` is the shorthand for `row-gap` and `column-gap`, and it sets the gutters between adjacent grid tracks. One value sets both axes; two values set the row gap first and the column gap second. Gaps exist only between tracks inside the grid, not outside its outer edges.

**Why it matters.** It replaces margin hacks and last-child resets with one clean spacing rule on the container. Because gaps are fixed deductions, they also shape how much space `fr` tracks have and can overflow very narrow containers. Understanding that gap is internal spacing prevents doubled gutters and missing outer padding.

**What it does.**
- `gap: 1rem` sets both row and column gaps; `gap: 0.5rem 1rem` sets the row gap then the column gap.
- `row-gap` and `column-gap` set each axis independently when vertical and horizontal spacing differ.
- Gaps apply only between adjacent tracks; use container `padding` for space around the outer edge.
- Grid-item margins do not collapse, so adding margins to children combines with gap instead of merging with it.

**How it works.** Before track sizing resolves, the grid subtracts its gaps from the available inline and block space. That makes gaps fixed costs: flexible tracks share only what remains, and gaps can overflow if their total exceeds the container. Gap space is inserted only between tracks, so there is no leading or trailing gutter. Item margins live inside grid items and do not collapse with gaps, so gap plus margins adds together.

```css
.toolbar-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 10rem), 1fr));
  /* Row gap first, column gap second */
  gap: 0.75rem 1rem;
  /* Outer spacing comes from container padding, not gap */
  padding: 1rem;
}
```

**How it helps (Real-world use).** Use it for card grids, dashboard tiles, form control rows, and button groups where consistent internal spacing matters. It keeps spacing decisions on the container instead of scattering margin resets across every child.

**Common pitfalls.**
- **Wrong:** adding child margins on top of a container gap → **Why it breaks:** grid-item margins do not collapse with gaps, so spacing doubles → **Right fix:** use `gap` for internal gutters and margins only for deliberate offsets.
- **Wrong:** expecting `gap` to create space around the outside of the grid → **Why it breaks:** gap exists only between tracks → **Right fix:** add `padding` to the grid container for outer spacing.
- **Wrong:** large fixed gaps inside a very narrow container → **Why it breaks:** gaps are deducted before `fr` distribution and can exceed the container width on their own → **Right fix:** reduce or clamp gap values at narrow widths and test the smallest expected container.

---

### Concept 10 · LAY.03.10 — Alignment in grid [P1]

> **In one line:** Box alignment positions tracks, groups of items, or individual items without confusing box alignment with text alignment.

**What it is.** Box alignment in Grid controls where tracks sit inside the grid container and where items sit inside their grid areas. CSS separates this into content alignment for tracks, item alignment for every item, and self alignment for one item. Inline-axis properties start with `justify-`, block-axis properties start with `align-`, and `place-*` shorthands set both axes.

**Why it matters.** Alignment is where teams often confuse moving a card with centering the text inside it. Container-level alignment distributes tracks, item-level alignment positions boxes within cells, and `text-align` controls inline text inside an item. Mixing those levels produces layouts that look centered in one state and break as soon as content wraps.

**What it does.**

| Property | What it aligns | Axis and level |
| --- | --- | --- |
| `justify-items` | Default position of every item's box inside its grid area. | Inline axis, inside each area. |
| `align-items` | Default position of every item's box inside its grid area. | Block axis, inside each area. |
| `justify-content` | Position or spacing of the column tracks as a group inside the container. | Inline axis, track level. |
| `align-content` | Position or spacing of the row tracks as a group inside the container. | Block axis, track level. |
| `place-items` | Shorthand for `align-items` then `justify-items`. | Both axes, inside each area. |
| `place-content` | Shorthand for `align-content` then `justify-content`. | Both axes, track level. |

- `justify-self` and `align-self` override alignment for one item, and `place-self` sets both.
- `normal` behaves as `stretch` for grid items when the relevant size is `auto`.
- `safe center` falls back to start alignment when centering would overflow, while `unsafe center` keeps centering regardless.

**How it works.** Start by deciding what object should move: the tracks as a group, every item inside its area, or one item by itself. `justify-content` and `align-content` distribute or position the track grid inside the container, while `justify-items` and `align-items` set the default alignment of each item's box inside its own grid area. A child can override the item default with `justify-self` or `align-self`; `place-content`, `place-items`, and `place-self` are shorthands for the two-axis properties. `justify-items: center` does not set `text-align` and is not inherited, but it can stop auto-width items from stretching, making them shrink to fit-content and wrap differently.

```css
.toolbar {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  /* Center every item box in its cell, not the text inside */
  justify-items: center;
  align-items: center;
}
.toolbar__label {
  /* Center the inline text inside this item */
  text-align: center;
}
```

**How it helps (Real-world use).** Use content alignment to pack or spread dashboard columns and rows as a group, item alignment to center icon buttons or cards inside grid cells, and self alignment for one-off exceptions. Use `text-align` on the text element itself when the goal is readable inline alignment.

**Common pitfalls.**
- **Wrong:** `justify-items: center` to center text inside a stretched card → **Why it breaks:** it centers the item's box inside its grid area and may shrink an auto-width item, but it does not set `text-align` → **Right fix:** use `text-align: center` on the text or align the card's inner contents.
- **Wrong:** `place-content` to center items inside their cells → **Why it breaks:** `place-content` aligns tracks as a group, not items inside tracks → **Right fix:** use `place-items` for all items or `place-self` for one item.
- **Wrong:** `text-align: center` on the grid container → **Why it breaks:** `text-align` inherits into every grid item and centers all inline content, not just the item boxes → **Right fix:** set `text-align` on the specific items that need centered text.

---

### Concept 11 · LAY.03.11 — Dense packing [P2]

> **In one line:** Dense packing fills holes left by earlier items by letting later auto-placed items move back into them, at the cost of visual order.

**What it is.** Dense packing is a `grid-auto-flow` mode that tells the auto-placement algorithm to backfill holes left earlier in the grid. With `grid-auto-flow: row dense` or `column dense`, later items in DOM order can be placed into an earlier gap if they fit. Explicitly placed items stay where they were declared.

**Why it matters.** Sparse auto-placement leaves holes when a large item does not fit in the current row, which can make a gallery look uneven. Dense packing fills those holes without manual placement. The tradeoff is that visual order can diverge from DOM order, so keyboard focus and reading order may jump around the page.

**What it does.**
- `grid-auto-flow: dense` is equivalent to `row dense`; `column dense` packs down columns and backfills column holes.
- Affects only auto-placed items; explicitly placed items keep their assigned lines.
- Fills earlier holes with later DOM items, so visual sequence can differ from source sequence.
- Does not change DOM order, tab order, or screen-reader order.

**How it works.** Normal sparse auto-placement moves forward through the grid and never goes back to fill an earlier gap. Dense packing makes the placement cursor revisit earlier open cells and tracks for each auto-placed item, which lets a small later item fill space skipped by a larger earlier item. The browser still uses DOM order as the source of placement, so the visual result can interleave later items before earlier ones. Explicitly placed items are anchors and are never moved by dense packing.

```css
.gallery {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr));
  /* Fill earlier holes; order does not matter in this gallery */
  grid-auto-flow: row dense;
  gap: 0.75rem;
}
```

**How it helps (Real-world use).** Use dense packing for photo galleries, logo walls, and masonry-like card collections where visual filling matters more than sequence. Avoid it for navigation, forms, step-by-step flows, and any collection where reading order carries meaning.

**Common pitfalls.**
- **Wrong:** dense packing on forms, navigation, or ordered content → **Why it breaks:** later DOM items can appear before earlier ones visually, causing focus and reading order to jump → **Right fix:** keep normal sparse flow for meaningful sequences, or reorder the DOM if the sequence itself changes.
- **Wrong:** expecting `dense` to move explicitly placed items → **Why it breaks:** dense packing only changes auto-placement decisions → **Right fix:** adjust explicit placement lines for those items.
- **Wrong:** assuming `reading-flow` repairs dense packing for every user → **Why it breaks:** `reading-flow` is still limited-availability and not Baseline across browsers → **Right fix:** keep logical DOM order aligned with visual order whenever sequence matters.

**2027 / Browser note.** `reading-flow` and `reading-order` can change sequential focus and reading order in Chromium, but as of late 2026 they are not supported across all major browsers and are not Baseline. Treat them as progressive enhancements, not a substitute for a logical DOM order.

---

### Concept 12 · LAY.03.12 — Subgrid [P1]

> **In one line:** Subgrid lets a nested grid share its parent's row or column tracks so content lines up across siblings.

**What it is.** Subgrid lets a grid item that is itself a grid container adopt its parent's tracks along one or both axes instead of defining new track sizes. In the row axis, `grid-template-rows: subgrid` makes the child share parent row tracks; in the column axis, `grid-template-columns: subgrid` makes it share parent column tracks. The item must span the parent tracks it wants to share, and its children then line up across sibling items.

**Why it matters.** It solves row alignment across sibling cards without fixed heights or JavaScript, so titles, body copy, and footers line up even when text lengths differ. It also lets nested columns share a parent column grid. The most common mistake is using the wrong axis, such as column subgrid when the real problem is misaligned card rows.

**What it does.**
- Row subgrid uses `grid-template-rows: subgrid` on a child that spans parent rows, such as `grid-row: span 3`.
- Column subgrid uses `grid-template-columns: subgrid` on a child that spans parent columns, such as `grid-column: span 2`.
- Both axes can be subgridded together, and a subgrid inherits the parent's gaps by default with the option to override them locally.
- Line numbering restarts inside the subgrid, and a subgridded axis cannot create implicit tracks, so extra auto-placed children pile into the last available track.

**How it works.** A subgrid item must itself be a grid container and must span the parent tracks it wants to adopt. The parent's track sizing and gaps are shared across the subgrid's children, so corresponding rows or columns align across siblings. Line numbering restarts inside the subgrid even though the tracks are shared with the parent. Because a subgridded axis cannot create implicit tracks, extra children that would normally make new rows land in the last available track instead.

```css
.cards {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  grid-template-rows: repeat(3, auto); /* shared title, body, footer rows */
}
.card {
  display: grid;
  grid-row: span 3; /* cover the three parent row tracks */
  grid-template-rows: subgrid; /* use grid-template-columns: subgrid for nested columns */
}
```

**How it helps (Real-world use).** Use row subgrid for pricing cards, product cards, and profile cards whose titles, descriptions, and footers must line up across a row. Use column subgrid when nested card layouts or forms need to align their columns to the parent page grid.

**Common pitfalls.**
- **Wrong:** `grid-template-columns: subgrid` to align internal card rows → **Why it breaks:** column subgrid shares columns, not rows → **Right fix:** use `grid-template-rows: subgrid` and make each card span the parent row tracks with `grid-row: span N`.
- **Wrong:** applying `grid-template-rows: subgrid` without `display: grid` or a row span → **Why it breaks:** the item is not a grid container or does not cover the parent tracks it wants to share → **Right fix:** set `display: grid` on the item and give it the matching `grid-row: span N`.
- **Wrong:** expecting extra auto-placed children to create new subgrid rows → **Why it breaks:** a subgridded axis cannot generate implicit tracks, so extra children pile into the last track → **Right fix:** control the child count or leave that axis non-subgridded.

**2027 / Browser note.** Subgrid is Baseline widely available, supported across Chrome and Edge 117, Firefox 71, and Safari 16 since September 2023. Treat it as a standard layout tool in 2027 and reserve `@supports` for legacy-browser fallbacks.

---

### Concept 13 · LAY.03.13 — Grid for page shell [P0]

> **In one line:** A Grid page shell places header, sidebar, and main regions into one named layout with deliberate height control.

**What it is.** A Grid page shell is a layout pattern that defines the main regions of a page or app as named areas in one grid container. The shell can include a header, sidebar, main content area, and optional footer, with each direct child assigned to its region. It works best when the track sizes and the container's height model are designed together.

**Why it matters.** A shell needs stable regions and predictable scrolling: a header in a fixed row, a sidebar beside the content, and a main area that takes the remaining space. Without a definite block size, the `1fr` main row does not fill the viewport and long content simply expands the page. With a fixed height and shrink controls, the shell keeps a viewport frame while the main pane scrolls internally; a page that should scroll normally instead uses `min-height`.

**What it does.**
- Uses the `grid-template` shorthand or separate `grid-template-columns`, `grid-template-rows`, and `grid-template-areas` declarations to define named regions and track sizes.
- Assigns each direct child to a region with `grid-area`, such as `grid-area: sidebar`, `grid-area: header`, or `grid-area: main`.
- Uses `height: 100dvh` for a viewport-constrained app shell with internal scrolling, or `min-height: 100dvh` for a page that grows with its content.
- Uses `minmax(0, 1fr)` for the main row and column, pairs it with `min-height: 0; overflow: auto` on the main pane, and collapses the sidebar on narrow screens.

**How it works.** The area map and track sizes declare one coordinate system for the shell. With `height: 100dvh`, the grid has a definite block size, so the `64px` header row is reserved and `minmax(0, 1fr)` receives the remaining viewport height. The main pane needs `min-height: 0` so it can shrink inside that row, and `overflow: auto` so its content scrolls there instead of expanding the row. With `min-height: 100dvh` instead, tall content grows the grid and the page scrolls normally, so choose the height model that matches the shell.

```css
.page-shell {
  display: grid;
  height: 100dvh; /* definite height fills the viewport */
  grid-template: "sidebar header" 64px "sidebar main" minmax(0, 1fr) / 240px minmax(0, 1fr);
}
.main {
  min-height: 0; /* allow the grid row to shrink */
  overflow: auto; /* scroll long content inside main */
}
```

**How it helps (Real-world use).** Use it for admin dashboards, documentation sites with a sidebar and top bar, email or chat app frames, and any application shell that needs stable regions with a single main scrolling area. For a marketing or article layout that should scroll as a normal page, the same map works with `min-height: 100dvh` instead of a fixed height.

**Common pitfalls.**
- **Wrong:** a shell with no `height` or `min-height` → **Why it breaks:** the `1fr` row has no free block space to share and sizes to its content → **Right fix:** use `height: 100dvh` for an app frame or `min-height: 100dvh` for a page that may grow.
- **Wrong:** `min-height: 100dvh` while expecting the main pane to scroll internally → **Why it breaks:** tall content expands the grid and the whole page scrolls instead of the main pane → **Right fix:** use a definite `height: 100dvh` for an internally scrolling app shell and allow `main` to shrink with `min-height: 0; overflow: auto`.
- **Wrong:** a fixed `240px` sidebar with a bare `1fr` main column → **Why it breaks:** the sidebar overflows narrow screens and long content can push the bare `1fr` column wider than its share → **Right fix:** collapse or rearrange the sidebar with media or container queries and use `minmax(0, 1fr)` plus `min-width: 0` for shrinkable content.

**2027 / Browser note.** Dynamic viewport units such as `100dvh` are Baseline widely available and match the visible viewport as mobile browser toolbars show or hide. Keep `100vh` only as a fallback, and use `100svh` when the shell should stay fixed to the small viewport instead of resizing with toolbar changes.

---

### Concept 14 · LAY.03.14 — Grid performance [P2]

> **In one line:** Treat large grids as a rendering budget: measure layout complexity, keep huge data out of the DOM, and defer offscreen work where it helps.

**What it is.** Grid performance is the practice of keeping grid layout work proportional to what users actually see and interact with. Cost comes from track sizing, placement, intrinsic content measurement, painting, and resizing, not simply from the number of cells in a layout. `content-visibility` and containment can defer offscreen rendering, and virtualization or pagination can keep huge data sets out of the DOM.

**Why it matters.** A simple-looking grid can become expensive when it has thousands of tracks, many spanning items or intrinsic tracks such as `auto`, `min-content`, and `max-content` that require repeated measurement, or when it renders thousands of DOM nodes at once. Treating cell count as the only metric leads to premature rewrites or missed bottlenecks.

**What it does.**
- Cost depends on track count, spanning items, intrinsic sizing, DOM size, paint work, and resize behavior rather than cell count alone.
- Keep explicit track counts modest, avoid unnecessary spanning, and prefer predictable track sizes where a layout does not need intrinsic measurement.
- Virtualize or window huge data sets, paginate long results, and use semantic `<table>` markup for genuinely tabular data.
- Use `content-visibility: auto` with `contain-intrinsic-size` on long offscreen sections, and add containment around isolated heavy widgets when profiling shows it helps.

**How it works.** During layout, the browser resolves track sizes, places items, measures intrinsic content where tracks depend on it, and then paints the resulting boxes. That work grows with the number of tracks, spanning items, intrinsic tracks, and resizing events; style recalculation is usually not the main bottleneck. `content-visibility: auto` lets the browser skip layout and paint for offscreen content until it approaches the viewport, while `contain-intrinsic-size` supplies an estimated size so scrollbars stay stable. Skipped content remains in the DOM and available to find-in-page, focus, and accessibility tools, so this technique reduces rendering cost but does not replace virtualizing a huge data set.

```css
.long-section {
  /* Skip layout and paint for offscreen content */
  content-visibility: auto;
  contain-intrinsic-size: auto 600px; /* remembered size limits scrollbar shifts */
}
.results-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  contain: layout paint; /* isolate a heavy grid where appropriate */
}
```

**How it helps (Real-world use).** Use `content-visibility: auto` for long documentation pages, dashboards with many stacked sections, or comment threads where offscreen blocks are expensive. Use virtualization or windowing for huge tables, logs, and result lists, and pagination when users need stable navigation and shareable page state.

**Common pitfalls.**
- **Wrong:** assuming a 1,000-cell grid always stalls style recalculation → **Why it breaks:** cell count alone predicts little, and layout, paint, and intrinsic sizing are usually the larger costs → **Right fix:** profile the real interaction with browser performance tools before changing the layout.
- **Wrong:** using CSS Grid as a substitute for data virtualization → **Why it breaks:** every row is still a DOM node with style and layout work, even when the grid is simple → **Right fix:** window or paginate rows and use semantic table markup for tabular data.
- **Wrong:** `content-visibility: auto` with no intrinsic size estimate → **Why it breaks:** offscreen sections have no placeholder height, causing scrollbar jumps and scroll position shifts as they enter and leave view → **Right fix:** pair it with `contain-intrinsic-size: auto <length>`, remembering that skipped content still exists in the DOM.

**2027 / Browser note.** `content-visibility: auto` is Baseline 2024 newly available, supported across Chrome and Edge 85, Firefox 125, and Safari 18 since September 2024. Under the 30-month Baseline rule it is on track to reach widely available status around March 2027; pair it with `contain-intrinsic-size`, which is Baseline widely available, and keep virtualization for very large data sets.

### Authoritative Sources for Section 3

- https://www.w3.org/TR/css-grid-1/
- https://www.w3.org/TR/css-grid-2/
- https://www.w3.org/TR/css-grid-2/#subgrids
- https://www.w3.org/TR/css-grid-1/#fr-unit
- https://www.w3.org/TR/css-grid-1/#auto-repeat
- https://www.w3.org/TR/css-grid-1/#line-placement
- https://www.w3.org/TR/css-grid-1/#min-size-auto
- https://www.w3.org/TR/css-align-3/
- https://www.w3.org/TR/css-align-3/#justify-items-property
- https://www.w3.org/TR/css-display-4/#reading-flow
- https://www.w3.org/TR/css-contain-2/#content-visibility
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Grid_layout/Basic_concepts
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Grid_layout/Subgrid
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Grid_layout/Line-based_placement
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Box_alignment/In_grid_layout
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/grid-auto-rows
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/grid-auto-flow
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/reading-flow
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/content-visibility
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/contain-intrinsic-size
