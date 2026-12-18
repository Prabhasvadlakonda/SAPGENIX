# D04 · §6 Container queries, subgrid, :has() — 11 concepts

### Concepts

1. `LAY.06.01` — **container-type** `[P0]`
2. `LAY.06.02` — **@container syntax** `[P0]`
3. `LAY.06.03` — **Named containers** `[P1]`
4. `LAY.06.04` — **Container units** `[P1]`
5. `LAY.06.05` — **Style container queries** `[P2]`
6. `LAY.06.06` — **Subgrid alignment** `[P1]`
7. `LAY.06.07` — **:has() selector** `[P0]`
8. `LAY.06.08` — **:has() state patterns** `[P1]`
9. `LAY.06.09` — **Progressive enhancement** `[P1]`
10. `LAY.06.10` — **Nesting containers** `[P2]`
11. `LAY.06.11` — **Container query performance** `[P2]`

### Quick Reference

- `LAY.06.01` **container-type** [P0] · Why: enables size queries against the component's slot. Apply: `container-type: inline-size` on an ancestor wrapper that receives its width from layout (not shrink-to-fit); `size` only when both axes are constrained; note `inline-size` applies style and inline-size containment (an intrinsically sized wrapper can collapse to 0) and, since Chrome 129 / Firefox 133 / Safari 18.4, no longer applies layout containment or creates a stacking context/containing block for `position: fixed` descendants; `container-type: normal` already permits style queries. Fails: querying with no size-container ancestor, or putting `inline-size` on a shrink-to-fit wrapper that collapses.
- `LAY.06.02` **@container syntax** [P0] · Why: styles descendants when an ancestor container matches the condition. Apply: set `container-type: inline-size` on an ancestor, then `@container (width >= 30rem) { .card__body { display: grid; } }` (range syntax preferred; legacy `(min-width: 30rem)` also works); only descendants inside the matched container are styled. Fails: trying to style the container itself (a container cannot query itself), or using a media query for a reusable card.
- `LAY.06.03` **Named containers** [P1] · Why: avoids querying the wrong ancestor. Apply: `container: card / inline-size` (or `container-name: card; container-type: inline-size`), then `@container card (width >= 30rem) { .card__body { display: grid; } }`; unnamed queries use the nearest ancestor size container. Fails: a nested query matching an outer page container because the inner wrapper lacks `container-type` or the wrong name is queried.
- `LAY.06.04` **Container units** [P1] · Why: sizing relative to the slot. Apply: `cqi` for inline size, `cqb`/`cqmin`/`cqmax` as needed; pair font sizes with `rem` inside `clamp()`, e.g. `font-size: clamp(1rem, 0.9rem + 1cqi, 1.5rem)`; with no size-query-container ancestor, units fall back to small viewport units (`sv*`). Fails: pure `cqi` text sizing that breaks 200% text zoom, or expecting units to ignore an un-containerized wrapper (`container-type: normal` does not count).
- `LAY.06.05` **Style container queries** [P2] · Why: adapt by state, not only size. Apply: `@container style(--variant: compact) { .card { padding: 0.5rem; } }`; queries CSS custom properties only, requires no `container-type: inline-size` on the ancestor, and has no browser support yet for ordinary CSS properties; Baseline newly available 2026-05-19 (Chrome 111, Safari 18, Firefox 151). Fails: expecting universal support (widely available expected around late 2028) or assuming style queries work on standard properties.
- `LAY.06.06` **Subgrid alignment** [P1] · Why: nested cards align to the page grid. Apply: parent defines the tracks; the child must be `display: grid`, span the parent rows it uses (e.g. `grid-row: span 3`), and set `grid-template-rows: subgrid` (optionally `grid-template-columns: subgrid` too); span count should match the number of parts/rows. Fails: setting `grid-template-rows: subgrid` without spanning multiple parent rows (collapses to one row) or without `display: grid`.
- `LAY.06.07` **:has() selector** [P0] · Why: parent and earlier-sibling styling based on descendants. Apply: `form:has(:invalid)`, `.card:has(img)`, `h2:has(+ p)`; scope selectors to components, because specificity equals the most specific argument, `:has()` cannot be nested inside `:has()`, and pseudo-elements are invalid inside `:has()` or as anchors; Baseline widely available since 2026-06-19. Fails: broad root-level selectors such as `body:has(.row input:checked)` that trigger wide invalidation and restyling, or nested `:has()` selectors that never match.
- `LAY.06.08` **:has() state patterns** [P1] · Why: removes JS class toggling and `MutationObserver` for common UI states. Apply: empty state via `ul:not(:has(li))` (while `:has(li)` matches non-empty lists), error summary via `form:has(:invalid)`, checked state via `.field:has(:checked)`, selected count via `.grid:has(:checked)`; use container queries instead of `ResizeObserver` for size-driven changes. Fails: using `:has(.item)` for an empty state, or expecting `:has()` to replace `ResizeObserver`.
- `LAY.06.09` **Progressive enhancement** [P1] · Why: newer features ship before universal support. Apply: gate with `@supports selector(:has(*))`, `@supports (grid-template-rows: subgrid)`, or `@supports (container-type: inline-size)` and keep working base styles outside the query; in 2027 focus enhancement on newly available/limited features like style queries and scroll-state queries, and keep style-query rules layered over base declarations because there is no direct `@supports` test for `style()`. Fails: examples depending on baseline features such as plain Grid or `:has()`, or layouts that break when the newer feature is absent.
- `LAY.06.10` **Nesting containers** [P2] · Why: component inside component. Apply: name each layout boundary and query by name at the intended level, and test at both outer and inner sizes; an unnamed `@container` already queries the nearest ancestor size container, and only ancestors with `container-type: inline-size`/`size` participate in size queries. Fails: a card query matching an outer page container because the inner wrapper omitted `container-type` or a name mismatch routed the query outward.
- `LAY.06.11` **Container query performance** [P2] · Why: too many query containers multiply layout and style work. Apply: containerize layout boundaries (card, list wrapper, shell region), not every `div` or row, and give each size container a width determined by its parent layout. Fails: 1,000 containerized rows, which multiply independent formatting contexts, inline-size containment and sizing side effects (collapse or extra explicit sizing), per-container query evaluation, and style/layout invalidation on resize.

### §6 Reference Article — Container queries, subgrid, and :has()

> **Scope.** This part of Section 6 covers all eleven concepts, `LAY.06.01` through `LAY.06.11`, showing how a query container (an element whose size or style descendants can query), named containers, container units, style queries, subgrid, `:has()`, progressive enhancement, nested containers, and performance limits make components respond to the space and state they actually receive. Concepts 1 through 6 build the core tools for declaring and naming containers, writing size and style queries, sizing with container-relative units, and aligning nested grids with subgrid, while concepts 7 through 11 extend the same component-first thinking to parent and sibling selectors, safe enhancement, nesting, and cost control.

### How the Concepts Fit Together

1. **Declare the container.** Find the layout boundary that owns the available space, such as a card slot, sidebar, or grid cell, and give it `container-type: inline-size` so its descendants can query its inline size. This turns the element into a query container for size queries and applies containment so the container’s size does not depend on its contents.
2. **Query the size by name.** Use `@container card (width >= 30rem)` or an unnamed `@container (width >= 30rem)` to style descendants when the chosen container matches. Name containers when components sit inside other containers so a query cannot accidentally measure an outer layout wrapper.
3. **Scale with container units.** Inside the component, use container units (length units measured relative to a query container, such as `cqi` for inline size) with `clamp()` and `rem` bounds so typography and spacing grow with the slot without breaking text zoom.
4. **Query style and state.** Use a style query (`@container style(--density: compact)`) to react to a custom property inherited from an ancestor without needing a size container. Use `:has()` for DOM-driven parent and sibling states, remembering that an empty state uses `:not(:has(item))` and size observation belongs to container queries rather than `:has()`.
5. **Align nested tracks with subgrid.** When several cards or panels must share row lines, let the child grid inherit its parent’s tracks through subgrid track inheritance (a nested grid adopting tracks defined by its parent grid). The child must be `display: grid`, span multiple parent rows, and set `grid-template-rows: subgrid`.
6. **Enhance safely and keep it lean.** Place a complete base layout outside newer rules, gate optional features with `@supports`, name nested containers clearly, and containerize layout boundaries rather than every row or `div` so containment side effects and query evaluation stay predictable.

**Useful distinctions:**

- **Size container versus style query container:** a size container needs `container-type: inline-size` or `size` and adds containment, while any element can act as a style query container and shipping browsers query only its custom properties.
- **Container query versus media query:** a container query measures an ancestor box available to a component; a media query measures the viewport and device environment such as width, orientation, `hover`, and `prefers-reduced-motion`.
- **`:has()` versus container queries:** `:has()` styles an element based on descendants or siblings in the DOM; container queries style descendants based on an ancestor’s size or state. Neither replaces the other.
- **Subgrid versus an ordinary nested grid:** an ordinary nested grid creates independent tracks, while a subgrid shares the parent’s tracks on each axis set to `subgrid` where it spans those tracks.
- **Baseline status in 2026–2027:** size container queries, subgrid, and `:has()` are Baseline widely available; custom-property style queries became Baseline newly available in May 2026; scroll-state container queries remain limited to recent Chromium browsers.

---

### Concept 1 · LAY.06.01 — Declaring Containers with container-type [P0]

> **In one line:** `container-type` turns an ancestor wrapper into a query container so its descendants can adapt to the space that wrapper actually receives.

**What it is.** `container-type` is a CSS property that declares an element as a query container for container queries. For size queries, the two practical values are `inline-size` and `size`: `inline-size` enables queries on the inline axis, usually width in horizontal writing modes, while `size` enables queries on both the inline and block axes. `normal` opts an element out of being a size container, but the element still works as a style query container for custom properties.

**Why it matters.** Media queries only describe the viewport, so a reusable card placed in a wide article body and a narrow sidebar receives the same media query result even though its available width is completely different. A size container lets the card respond to its own slot instead. Without a container ancestor, `@container` rules never match, and without understanding containment, developers accidentally place `container-type` on shrink-to-fit elements that collapse to zero width.

**What it does.**

- `inline-size` turns on inline-axis size queries and applies style containment plus inline-size containment, meaning the container’s inline size is calculated as if it had no contents, and establishes an independent formatting context.
- `size` turns on queries for both axes and applies style containment plus full size containment, so neither inline nor block size can be derived from the container’s contents.
- `normal` does not permit size queries and applies no size containment, but style queries such as `@container style(--theme: dark)` still work against it.
- Modern browsers no longer apply layout containment for `container-type`; since Chrome 129, Firefox 133, and Safari 18.4, it does not create a stacking context or a containing block for `position: fixed` or `position: absolute` descendants.

| Value | Size queries enabled | Containment and layout side effects | Best use |
| --- | --- | --- | --- |
| `normal` | None | No size containment; still valid for style queries | Default value; style-only containers or elements that must stay out of size queries |
| `inline-size` | Inline axis only (`width`, `inline-size`, `aspect-ratio` where inline size is known) | Style containment, inline-size containment, and an independent formatting context; inline size ignores contents | Layout boundaries whose width comes from the parent, such as card slots, columns, and sidebars |
| `size` | Both inline and block axes | Style containment, full size containment, and an independent formatting context; both dimensions ignore contents | Fixed-size panels or regions whose width and height are already set by the parent layout |

**How it works.**

1. The browser finds elements with `container-type: inline-size` or `size` and treats them as size query containers.
2. It lays out the container using containment rules: inline-size containment means descendant content cannot push the container’s inline size wider, so the width must come from the parent layout, an explicit size, or a sizing property.
3. When a descendant later evaluates an `@container` size condition, the browser measures the nearest eligible ancestor container’s content box and applies matching rules.

```css
/* Parent layout decides the slot width */
.card-slot {
  container-type: inline-size;
  inline-size: 100%;
}
```

**How it helps (Real-world use).**

- A reusable product card placed inside a three-column grid, a single-column article, or a narrow sidebar adapts when its slot crosses its own width threshold, not when the viewport does.
- A dashboard widget inside a resizable panel can change from stacked rows to a compact horizontal summary as the panel changes size.
- An application sidebar container can switch labels and icons based on the rail’s actual width without JavaScript measuring the DOM.

**Common pitfalls.**

- **Wrong:** Putting `container-type: inline-size` on an `inline-block`, floated, or `width: max-content` wrapper → **Why it breaks:** inline-size containment calculates inline size without looking at children, so a shrink-to-fit wrapper can collapse to zero → **Right fix:** Put the container on a block-level layout slot whose width comes from its parent, or give the wrapper an explicit width.
- **Wrong:** Adding `container-type: inline-size` to the same element whose own styles are changed by `@container` → **Why it breaks:** a container cannot query itself, and query rules style descendants, so the condition never targets that element → **Right fix:** Declare the container on an ancestor wrapper and style the child component inside it.
- **Wrong:** Adding `container-type` expecting it to create a stacking context or trap fixed-position descendants → **Why it breaks:** layout containment was removed from size containers, so fixed and absolute positioning no longer anchor to the container in modern browsers → **Right fix:** Use explicit positioning or containment only when you intentionally need that behavior, such as `contain: layout` on a dedicated element.

**2027 / Browser note.** Size container queries are Baseline widely available across Chrome 105, Firefox 110, and Safari 16, so they are safe as a default layout tool in 2027. Remember the modern containment behavior: `inline-size` no longer creates a stacking context or containing block for fixed descendants, but it still applies inline-size containment and can collapse intrinsically sized wrappers.

---

### Concept 2 · LAY.06.02 — Querying Containers with @container [P0]

> **In one line:** `@container` applies styles to descendants when the nearest matching query container satisfies a size or style condition.

**What it is.** `@container` is a CSS conditional at-rule, similar in shape to `@media`, that evaluates its condition against a query container rather than the viewport. A size query can use legacy `min-width` or `max-width` syntax or modern range syntax such as `(width >= 30rem)` and `(inline-size >= 30rem)`. The rule styles elements inside the matched container, which means a container can never style itself through its own query.

**Why it matters.** Components are reused in different slots, so their layout should depend on the space the slot provides rather than the screen width. Without `@container`, teams either write viewport breakpoints that break inside sidebars or duplicate component variations with JavaScript measurement. The self-query rule also matters because styling the container element itself inside `@container` is one of the most common reasons a rule appears to do nothing.

**What it does.**

- **Measures size features of the container:** `width`, `inline-size`, `height`, `block-size`, `aspect-ratio`, and `orientation` are available when the query container supports them, for example `@container (width >= 40rem)` or `@container (inline-size < 28rem)`.
- **Supports range and boolean logic:** modern range syntax such as `(20rem <= width < 40rem)` and combinations with `and`, `or`, and `not` are supported in all Baseline browsers.
- **Styles only descendants of the matched container:** `.card` inside `@container` is evaluated only for descendants of the query container; the container element itself is excluded.
- **Uses the nearest unnamed container or a named one:** an unnamed query selects the nearest ancestor size container, while `@container card (width >= 30rem)` selects the nearest ancestor container with that name.

**How it works.**

1. The browser starts from the element matched by the style rule inside the `@container` block and walks up its ancestors to find the nearest eligible query container, filtered by the optional container name.
2. It evaluates size features against that container’s content box, not its border box or the viewport.
3. If the condition is true, the declarations apply to the matched descendants; if no eligible container exists or the condition is false, the rule does not apply.

```css
.card {
  display: grid;
  gap: 1rem;
}
.card-slot { container-type: inline-size; }
@container (width >= 40rem) {
  .card { grid-template-columns: 12rem 1fr; }
}
```

**How it helps (Real-world use).**

- A card shows a stacked layout in a narrow sidebar and a two-column media-and-text layout when placed in the main content column.
- A filter bar switches from a full row of labeled selects to compact icon buttons when its slot becomes narrow.
- A reusable table wrapper hides secondary columns inside a narrow dashboard tile while keeping them visible in the full-width page.

**Common pitfalls.**

- **Wrong:** Writing `.card { container-type: inline-size; }` and then trying to restyle `.card` inside `@container` → **Why it breaks:** a container cannot query itself, so the rule only matches descendants → **Right fix:** Put the container on a wrapper such as `.card-slot` and style `.card` inside it.
- **Wrong:** Placing `@container` rules without any ancestor that has `container-type: inline-size` or `size` → **Why it breaks:** no eligible size container exists, so the condition never matches → **Right fix:** Declare the container on an ancestor layout boundary.
- **Wrong:** Using a viewport media query to adapt a reusable component → **Why it breaks:** media queries respond to the window, not the component’s slot, so the same card can break inside a sidebar → **Right fix:** Use `@container` with range syntax such as `(width >= 30rem)` for component layout.

**2027 / Browser note.** Container size queries and modern range syntax are Baseline widely available and safe for production. Scroll-state queries use a related but separate syntax, `@container scroll-state(stuck: top)`, and remain limited to recent Chromium browsers, so treat them as progressive enhancements rather than baseline layout rules.

---

### Concept 3 · LAY.06.03 — Naming Containers for Predictable Queries [P1]

> **In one line:** Naming containers lets a query target the exact layout ancestor it cares about instead of guessing which nearby container is nearest.

**What it is.** `container-name` assigns a case-sensitive custom name to a query container, and the `container` shorthand combines the name and type, such as `container: card / inline-size`. A query written as `@container card (width >= 30rem)` walks up from the styled element until it finds the nearest ancestor that has the name `card` and qualifies as the required container type. This makes nested layouts predictable because an inner wrapper without the expected name is skipped instead of silently becoming the measured container.

**Why it matters.** Real pages nest containers: a page shell contains a sidebar container, which contains a card container, which contains a list container. An unnamed query always measures the nearest size container, so a list item may accidentally respond to the sidebar width or a card query may match the page wrapper. Names also make styles readable during review because the query states which layout region supplies the measurement.

**What it does.**

- **Names one container:** `container-name: card;` plus `container-type: inline-size;` is equivalent to `container: card / inline-size;`.
- **Accepts multiple names:** an element can carry more than one name with a space-separated list such as `container-name: card summary;`, and a query matches the nearest ancestor carrying the requested name.
- **Supports named style queries too:** `container: theme;` names an element without making it a size container, and `@container theme style(--mode: dark)` can query its custom property.
- **Uses ordinary identifier rules:** names are case-sensitive custom identifiers, `none` is the default, and CSS-wide keywords or reserved words such as `and`, `or`, and `not` must be avoided.

**How it works.**

1. A wrapper declares `container: card / inline-size`, giving it both a name and size query capability.
2. For `@container card (width >= 30rem)`, the browser walks upward from each styled descendant until it finds the nearest ancestor with the name `card` that also qualifies as a size query container.
3. It tests that container’s width and applies the rule only when the condition is true.

```css
.card-slot {
  /* One wrapper, one clear name for queries */
  container: card / inline-size;
}
@container card (width >= 30rem) {
  .card__body { display: grid; grid-template-columns: 1fr 2fr; }
}
```

**How it helps (Real-world use).**

- A page shell uses `container: page / inline-size`, each sidebar uses `container: rail / inline-size`, and each card uses `container: card / inline-size`, so every component queries the layer that owns its space.
- A dashboard renders the same chart component inside a narrow tile and a wide panel, with each instance querying its own named chart container.
- A design system ships a card that queries `card` while the host layout owns and names the card wrapper, avoiding queries leaking into host layout containers.

**Common pitfalls.**

- **Wrong:** Relying on unnamed queries inside a nested layout → **Why it breaks:** the nearest size container might be an outer page or sidebar wrapper rather than the intended card slot → **Right fix:** Give each layout boundary a name and query by that name.
- **Wrong:** Setting only `container-name: card` on the inner wrapper without `container-type: inline-size` → **Why it breaks:** the wrapper has a name but is not a size query container, so a named size query skips it and may match an outer container → **Right fix:** Use the shorthand `container: card / inline-size` or set both properties together.
- **Wrong:** Renaming a container in one rule without updating every query → **Why it breaks:** a query with no matching named container never matches and fails silently → **Right fix:** Keep container names in shared conventions and test each named query after renames.

---

### Concept 4 · LAY.06.04 — Sizing with Container Units and Accessible Clamps [P1]

> **In one line:** Container units size elements relative to their query container so spacing and typography scale with the slot rather than the viewport.

**What it is.** Container query length units are CSS length units measured against the content box of an eligible query container, such as `cqi` for one percent of the container’s inline size and `cqb` for one percent of its block size. They behave like viewport units, except they follow a component’s ancestor container instead of the browser window. When no eligible size query container exists, these units fall back to the small viewport units for that axis, represented by the `sv` family such as `svw` and `svh`, which describe the viewport when dynamic browser chrome is expanded.

**Why it matters.** Fluid sizing based on `vw` makes text huge in a wide window even inside a narrow sidebar, while fixed `rem` sizes can look cramped in wide cards or oversized in compact tiles. Container units solve that mismatch by relating sizes to the same box the layout query is measuring. For font sizes, however, raw container units must be paired with `rem` bounds inside `clamp()` so users who zoom text to 200 percent still get readable, scalable type.

**What it does.**

| Unit | What it measures | Typical use |
| --- | --- | --- |
| `cqi` | 1% of the query container’s inline size | Logical inline sizing for horizontal and vertical writing modes; fluid type and spacing |
| `cqb` | 1% of the query container’s block size | Block-direction sizing when the container has a known height |
| `cqw` | 1% of the query container’s physical width | Width-based sizing when physical width is the intended reference |
| `cqh` | 1% of the query container’s physical height | Height-based sizing when the container has a known height |
| `cqmin` | The smaller of `cqi` and `cqb` | Sizing that must stay conservative on the tighter axis |
| `cqmax` | The larger of `cqi` and `cqb` | Sizing that can expand to the roomier axis without overflowing the smaller one |

- **Resolve against eligible containers:** units use the nearest ancestor that qualifies as a size query container, so `container-type: normal` does not establish a target for them.
- **Prefer logical `cqi` for inline rhythm:** use `cqi` for inline padding, gaps, and type so the behavior follows writing mode, and reserve `cqw` and `cqh` for cases that genuinely depend on physical dimensions.
- **Budget for fallback:** when no eligible container exists, `cqi` and `cqw` fall back to small viewport width units, while `cqb` and `cqh` fall back to small viewport height units, so a missing container silently changes the reference to the viewport.
- **Protect text scaling:** combine `cqi` with `rem` inside `clamp()` so user zoom and browser font-size preferences still affect the text.

**How it works.**

1. The browser finds the nearest eligible query container for the element that uses a container unit.
2. It resolves the unit against that container’s content box: for `cqi`, one percent of the inline size; for `cqmin` and `cqmax`, the smaller or larger of the inline and block percentages.
3. The value participates in normal calculation such as `clamp()` or `calc()`, where the minimum and preferred values protect against extremes.

```css
.card-slot {
  container: card / inline-size;
}
.card__title {
  /* rem keeps 200% text zoom usable; cqi adds fluidity */
  font-size: clamp(1rem, 0.75rem + 2cqi, 1.5rem);
}
```

**How it helps (Real-world use).**

- A card title scales smoothly between `1rem` and `1.5rem` as its card slot grows, while zooming the page to 200 percent still enlarges the minimum and preferred sizes.
- Padding and gap inside a dashboard tile can use `cqi` so a narrow tile becomes compact while a wide tile gains breathing room.
- A hero panel with a known height can use `cqmin` for a decorative badge or icon so it never outgrows the shorter dimension.

**Common pitfalls.**

- **Wrong:** Setting `font-size: 5cqi` without `rem` bounds → **Why it breaks:** text can become unreadably small in narrow slots or fail to respect 200 percent text zoom → **Right fix:** Wrap the value in `clamp()` with `rem` minimum, preferred, and maximum values.
- **Wrong:** Using `cqi` inside a component whose wrapper has only `container-name: card` or `container-type: normal` → **Why it breaks:** neither qualifies as a size query container, so the units fall back to small viewport units and unexpectedly track the window → **Right fix:** Give the wrapper `container-type: inline-size` or use the `container` shorthand.
- **Wrong:** Using physical `cqw` for inline spacing in a vertical writing mode → **Why it breaks:** `cqw` always measures physical width while inline flow follows the block-to-inline writing mode → **Right fix:** Prefer `cqi` for inline padding, gaps, and typography.

**2027 / Browser note.** Container query units are Baseline widely available alongside container size queries. Keep the fallback behavior in mind during testing: if a container declaration is missing, container units quietly resolve against small viewport units rather than failing loudly.

---

### Concept 5 · LAY.06.05 — Styling by State with Style Container Queries [P2]

> **In one line:** Style container queries let a component adjust to a custom property inherited from an ancestor, such as a compact density or dark theme token, without JavaScript class juggling.

**What it is.** A style query is an `@container` condition written with `style()`, for example `@container style(--variant: compact)` or the bare form `@container style(--variant)`. It checks the computed value of a CSS custom property on an ancestor style query container. Every element is a style query container by default, so a style query does not require `container-type: inline-size` and does not introduce size containment.

**Why it matters.** Components often need to change appearance based on a host context that is not a width, such as a compact table density, a dark theme region, or a campaign variant. Without style queries, teams either pass modifier classes through many components, set data attributes and duplicate CSS, or toggle classes with JavaScript. Style queries let the ancestor declare a custom property once and let descendants opt into matching styles with plain CSS, while still allowing base styles when support is missing.

**What it does.**

- **Matches custom property values:** `@container style(--density: compact)` applies when the nearest relevant ancestor’s computed `--density` equals `compact`; token values must match after CSS value computation.
- **Supports a bare property test:** `@container style(--density)` checks that the custom property is present with a value different from any registered initial value, which is useful for opt-in flags.
- **Combines with size conditions:** a component can require both space and context, such as `@container card (width >= 36rem) and style(--density: compact)`, when the container carries both a name and suitable declarations.
- **Queries only custom properties in shipping browsers:** despite specification text allowing ordinary properties such as `style(color: red)`, current browsers implement style queries for custom properties only, so design tokens should be exposed as custom properties.

**How it works.**

1. An ancestor sets a custom property, either through a rule, an inline style, or a theme wrapper, such as `--density: compact`.
2. Descendants inside `@container style(--density: compact)` evaluate the inherited computed value on the relevant ancestor style query container.
3. When the value matches, the declarations apply to the matched descendants; no element size is measured and no extra containment is created.

```css
.card-slot {
  /* Any ancestor works as a style query container */
  --density: compact;
}
@container style(--density: compact) {
  .card { padding: 0.5rem; gap: 0.375rem; }
}
```

**How it helps (Real-world use).**

- A data-table component reads `--density: compact` from a toolbar or page region and tightens row padding and gaps for power users without adding a modifier class to every row.
- A theme region sets `--theme: dark` on a wrapper, and cards, menus, and badges inside it adapt colors through style queries instead of relying on long descendant selectors.
- A marketing campaign wrapper sets `--promo: featured`, allowing the same pricing card to show a highlighted ribbon and stronger spacing only inside that region.

**Common pitfalls.**

- **Wrong:** Writing `@container style(background-color: red)` and expecting it to match an ordinary property → **Why it breaks:** browsers ship style queries only for custom properties, so queries on standard CSS properties do not work → **Right fix:** Define and query a custom property token such as `--surface: red`.
- **Wrong:** Adding `container-type: inline-size` to every wrapper just to enable a style query → **Why it breaks:** style queries already work on any element, and adding inline-size containment can collapse shrink-to-fit wrappers → **Right fix:** Omit `container-type` for style-only containers, or keep `container-type: normal`.
- **Wrong:** Shipping style-query-only styling in 2026 with no base declarations outside the query → **Why it breaks:** Firefox only gained custom-property style queries in version 151 in May 2026, so the feature is newly available rather than universally safe → **Right fix:** Put the default styles outside `@container` and layer the style query as an enhancement.

**2027 / Browser note.** Custom-property style queries became Baseline newly available on 19 May 2026, when Firefox 151 shipped `style()` support alongside Chrome 111 and Safari 18, with widely available status expected around 19 November 2028. Queries on ordinary CSS properties are specified in CSS Conditional Rules Level 5 but are not implemented in browsers, so treat style queries as newly available progressive enhancement in 2027.

---

### Concept 6 · LAY.06.06 — Aligning Nested Grids with Subgrid [P1]

> **In one line:** Subgrid lets a nested grid use its parent’s tracks so repeated parts across cards or panels line up on the same rows and columns.

**What it is.** `subgrid` is a keyword accepted by `grid-template-rows` and `grid-template-columns` that makes a nested grid inherit tracks from its parent grid instead of creating independent tracks. This is subgrid track inheritance: the child grid item spans a set of parent tracks, and those tracks become the child’s own tracks. For row alignment, the child must be `display: grid`, must span multiple parent rows with a property such as `grid-row: span 3`, and must set `grid-template-rows: subgrid`.

**Why it matters.** A grid aligns its direct children, but grandchildren inside each card usually form independent grids whose rows size separately. When one card has a two-line title, its body and footer shift lower than those of neighboring cards, so buttons and section dividers no longer line up across a row. Subgrid solves this by tying the cards’ internal rows to one shared set of parent rows, so the tallest title in any card grows the title row for every card.

**What it does.**

- **Shares parent rows in a nested grid:** `.card { display: grid; grid-row: span 3; grid-template-rows: subgrid; }` makes the card cover three parent rows and assign its children to those shared rows.
- **Requires a multi-row span:** the child must span more than one parent row; setting `grid-template-rows: subgrid` on a child occupying only one row gives it one row and stacks or overlaps its contents.
- **Shares one or both axes:** `grid-template-rows: subgrid` shares rows while the child still defines its own columns; `grid-template-columns: subgrid` shares columns; using both shares both axes.
- **Sizes tracks from content across siblings:** auto-sized parent rows grow to fit the largest content placed in that row by any subgrid item, which is what produces cross-card alignment.

**How it works.**

1. The parent grid defines the columns and rows that will serve as the shared alignment structure.
2. Each card, as a grid item, spans the matching number of parent rows and establishes its own grid layout with `grid-template-rows: subgrid`.
3. The browser maps the card’s internal row lines onto the parent rows the card spans, and each child section such as header, body, and footer lands in the same shared row across all cards.
4. When content in one card changes the height of a row, the parent track sizing updates and every subgrid item sharing that row aligns with it.

```css
.cards {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  grid-template-rows: repeat(3, auto);
}
.card {
  display: grid;
  grid-row: span 3;
  grid-template-rows: subgrid;
}
```

**How it helps (Real-world use).**

- Pricing cards with a title, feature list, and action button align all titles, feature blocks, and buttons horizontally even when one card has a longer heading or more feature text.
- Product listing cards align image rows, title rows, price rows, and button rows across a multi-column grid while keeping each card as its own component.
- A form or settings sheet built as a parent grid can let each fieldset use subgrid rows so labels, controls, and helper text align across columns.

**Common pitfalls.**

- **Wrong:** Setting `grid-template-rows: subgrid` on a card without spanning multiple parent rows → **Why it breaks:** the card covers one parent row, so its three sections collapse into that single row and overlap or stack → **Right fix:** Add `grid-row: span 3` (or the matching span count) and make sure the parent has that many rows.
- **Wrong:** Setting `grid-template-rows: subgrid` on an element that is not a grid container → **Why it breaks:** the subgrid value applies to a nested grid, so without `display: grid` on the card the declaration has no layout effect → **Right fix:** Add `display: grid` to the child along with the spanning rule.
- **Wrong:** A card spans two rows while its internal markup expects three sections, or a fourth child is added without increasing the span → **Why it breaks:** there are too few shared tracks for the sections, so extra children fall into the last row or create misaligned rows → **Right fix:** Match the span count to the number of internal rows and update both when the card structure changes.
- **Wrong:** Using an ordinary nested grid and expecting card headers and buttons to align across siblings → **Why it breaks:** an ordinary nested grid creates independent tracks and sizes rows from its own card content alone → **Right fix:** Use `subgrid` on the axis that must align across siblings.

**2027 / Browser note.** Subgrid is Baseline widely available across Chrome 117, Firefox 71, and Safari 16, so it is a safe layout tool in 2027. Keep `@supports (grid-template-rows: subgrid)` only for legacy embedded browsers that need a non-subgrid fallback, not as a general requirement for current browsers.

---

### Concept 7 · LAY.06.07 — Styling Parents with the :has() Selector [P0]

> **In one line:** `:has()` lets CSS style a parent or earlier sibling based on whether a matching descendant or relative exists.

**What it is.** `:has()` is a relational CSS pseudo-class that receives a relative selector list and matches an element when at least one of those relative selectors finds a match anchored against that element. It can look down into descendants with `form:has(:invalid)` or `.card:has(> img)`, and sideways to later siblings with `h2:has(+ p)`. This lets CSS style a container based on what it contains instead of only styling descendants from an ancestor.

**Why it matters.** Many interface states depend on what lives inside an element: a form is invalid because one of its fields is invalid, a card should lose its top padding because it contains an image, or a heading needs adjusted spacing because a paragraph follows it. Before `:has()`, those states usually required JavaScript to add and remove classes, leaving the visual state to drift out of sync whenever markup changed on the server. `:has()` keeps the state rule directly beside the structure it describes.

**What it does.**

- **Matches descendants and siblings:** `.card:has(> img)` matches a card with a direct image child, `form:has(:invalid)` matches a form containing any invalid control, and `h2:has(+ p)` matches a heading immediately followed by a paragraph.
- **Takes the specificity of its most specific argument:** like `:is()` and `:not()`, the specificity of `:has()` is the highest specificity found among its arguments, which matters when overriding component styles.
- **Forbids nesting and pseudo-elements:** `:has()` cannot be nested inside another `:has()`, pseudo-elements are invalid inside its argument, and pseudo-elements cannot be the anchor before `:has()`.
- **Rewards narrow scope:** keep `:has()` anchored to a component such as `.form`, `.card`, or `.row` rather than `body` or `html`, and use direct combinators so the browser checks fewer elements when the DOM changes.

**How it works.**

1. The browser starts from each candidate element matched by the selector before `:has()`, such as `.card`.
2. It evaluates the relative selector inside `:has()` from that element, checking the indicated descendants or siblings; if any match, the element satisfies `:has()`.
3. When DOM changes occur, the browser invalidates affected `:has()` rules and re-evaluates matching for elements in the relevant scope, which is why narrow selectors are both faster and easier to reason about.

```css
/* Scope :has() to the field and card, not body or html */
.field:has(:invalid) .field__error {
  display: block;
}
.card:has(> img) {
  padding-block-start: 0;
}
```

**How it helps (Real-world use).**

- A form shows its error summary only when at least one control is invalid, using `form:has(:invalid)`, while CSS highlights each invalid field's message with `.field:has(:invalid)`.
- A reusable card removes top padding when an image sits at the top edge, using `.card:has(> hero-image)` or a class selector, without requiring the author to add a modifier class.
- A table of contents reduces spacing after a heading only when a paragraph follows, using `h2:has(+ p)`, which handles variable page structures cleanly.

**Common pitfalls.**

- **Wrong:** Anchoring `:has()` on `body`, like `body:has(.row input:checked) .row` → **Why it breaks:** the browser must check a large subtree and invalidate broad styles when unrelated DOM state changes → **Right fix:** Anchor `:has()` on `.row:has(input:checked)` or the smallest component containing both the trigger and the styled element.
- **Wrong:** Writing nested `:has()` such as `.card:has(.media:has(img))` → **Why it breaks:** `:has()` cannot be nested inside another `:has()`, so the selector is invalid and never matches → **Right fix:** Flatten the relationship, such as `.card:has(.media img)`.
- **Wrong:** Trying to match pseudo-elements with `.card:has(::before)` or `::before:has(img)` → **Why it breaks:** pseudo-elements are invalid inside `:has()` and cannot serve as anchors → **Right fix:** Use real elements for structural relationships and keep pseudo-elements for decoration.

**2027 / Browser note.** `:has()` is Baseline widely available as of 19 June 2026 across Chrome 105, Firefox 121, and Safari 15.4, so it is safe to treat as a standard CSS feature in 2027. The support status does not remove the performance rule: broad root-level `:has()` selectors still trigger wider checking and invalidation than component-scoped selectors.

---

### Concept 8 · LAY.06.08 — Expressing UI State Patterns with :has() [P1]

> **In one line:** `:has()` turns common DOM-state styles such as empty states, error summaries, and checked rows into pure CSS without class-toggling scripts.

**What it is.** `:has()` state patterns are practical recipes for UI states that depend on the presence or checked state of descendant elements. An element matches `:has(.item)` when at least one matching item exists, so an **empty state** uses the inverse: `:not(:has(.item))`. Checked, selected, and invalid states follow the same idea, for example `.row:has(:checked)` or `form:has(:invalid)`.

**Why it matters.** Traditional implementations use JavaScript with `MutationObserver` or manual class toggles to set an `is-empty` class, an `has-errors` class, or a `data-checked` attribute whenever content changes. Those scripts duplicate DOM state in classes, break when content is added on the server, and add maintenance work. CSS state selectors keep the visual state derived directly from the DOM, while container queries and not `:has()` handle changes in element size.

**What it does.**

- **Empty state uses negation:** `.list:not(:has(.item))` matches a list with no item descendants, whereas `.list:has(.item)` matches a non-empty list.
- **Checked and selected states:** `.row:has(input:checked)` styles the row containing a checked box, and `.toolbar:has(:checked)` detects that at least one option in a group is selected.
- **Validation and error states:** `.form:has(:invalid)` reveals an error banner, and `.field:has(:invalid)` shows field-level help without toggling classes.
- **Keeps size adaptation out of `:has()`:** `:has()` replaces JavaScript class toggling and `MutationObserver` patterns for DOM structure and state; container queries replace `ResizeObserver` for responding to a component's width.

**How it works.**

1. The browser checks the anchored element's subtree for the relative selector inside `:has()`, such as whether a checked input exists inside `.row`.
2. Adding or removing descendants or changing a checkbox updates the match result automatically, so the CSS state follows the DOM without script intervention.
3. For empty states, `:not(:has(.item))` succeeds only when the inner `:has(.item)` fails, which means no matching item exists.

```css
/* Empty state: the list has no item children */
.list:not(:has(.item)) .list__empty {
  display: block;
}
/* Checked state: highlight the row containing a checked box */
.row:has(input:checked) {
  background: light-dark(white, #222);
}
```

**How it helps (Real-world use).**

- A task list shows its empty-state illustration whenever `.list:not(:has(.task))` matches, even if the final task is removed dynamically without script touching an empty-state class.
- A settings row highlights itself when its toggle is checked with `.row:has(input:checked)`.
- A filter bar shows a reset button or summary message when any filter chip is present using `.toolbar:has(.chip)`, and validation banners appear with `.form:has(:invalid)`.

**Common pitfalls.**

- **Wrong:** Writing `.list:has(.item)` to show the empty state → **Why it breaks:** `:has(.item)` matches when an item exists, which is the non-empty state, so the empty message hides on populated lists and never appears when empty → **Right fix:** Use `.list:not(:has(.item))` for the empty state.
- **Wrong:** Expecting `:has()` to replace a `ResizeObserver` that watches a component's width → **Why it breaks:** `:has()` observes DOM elements and state, not layout dimensions, so resizing does not change its match result → **Right fix:** Use container queries and container units to respond to width and height changes.
- **Wrong:** Using a `MutationObserver` to add an `is-empty` class whenever child nodes change → **Why it breaks:** duplicated state drifts if server-rendered content changes or if a script path forgets to update the class → **Right fix:** Derive the state from the DOM with `:not(:has(.item))` and use script only for behavior that CSS cannot express.

**2027 / Browser note.** `:has()` is Baseline widely available, so these state patterns work without a fallback in modern browsers. Remember that `:has()` expresses existence and matching state, not numeric counts or measured sizes; for size-driven adaptation, container queries remain the correct tool.

---

### Concept 9 · LAY.06.09 — Layering Features with Progressive Enhancement [P1]

> **In one line:** Progressive enhancement ships a complete baseline layout first, then layers newer CSS features only when the browser supports them.

**What it is.** Progressive enhancement in CSS means writing base styles that deliver a working, readable layout with broadly supported CSS, then adding newer features inside `@supports` conditions or alongside base declarations. `@supports` is a feature query at-rule that tests whether the browser accepts a property and value pair or a selector. This keeps newer features from taking down the whole layout in older or unusual browsers.

**Why it matters.** Container queries, subgrid, `:has()`, style queries, and scroll-state queries did not all arrive at the same time, and embedded browsers or older devices can lag behind desktop releases. If a whole layout depends on a newly available feature with no base rules, one unsupported block can collapse the page structure. A baseline-first approach lets teams adopt newer tools early without turning support gaps into broken pages.

**What it does.**

- **Base layout first:** Write complete, usable rules outside conditional blocks, then treat the newer feature as an improvement rather than a dependency.
- **Test properties, values, and selectors accurately:** use `@supports (container-type: inline-size)`, `@supports (grid-template-rows: subgrid)`, `@supports selector(:has(*))`, and matching `not` conditions for fallbacks.
- **Recognize what cannot be tested cleanly:** style queries have no direct property or `@supports` test, and `@supports (container-type: inline-size)` does not prove `style()` support, so keep base styles outside the style query.

| Feature | Reliable `@supports` check | Practical note |
| --- | --- | --- |
| Container size queries | `@supports (container-type: inline-size)` | Matches browser support for size query containers; use it to gate size-query-driven component rules |
| Subgrid | `@supports (grid-template-rows: subgrid)` | Use for row subgrid; test `grid-template-columns: subgrid` if column sharing is the enhancement |
| `:has()` | `@supports selector(:has(*))` | Tests selector support; keep ordinary descendant rules as the base fallback |
| Style queries | No direct property or selector test | `@supports (container-type: inline-size)` does not imply style queries, and `@supports at-rule(@container)` only tests the at-rule name; keep base declarations outside `@container style(--variant: compact)` |

- **Focus on genuinely new features in 2027:** plain CSS Grid and `:has()` are Baseline widely available; custom-property style queries are newly available, and scroll-state queries remain limited, so those newer features are the meaningful enhancement targets.

**How it works.**

1. The browser applies the unconditional base rules first, ensuring the layout remains usable even if newer syntax is ignored.
2. It evaluates each `@supports` condition; only when the test passes does it parse and apply the rules inside the block, overriding base rules where intended.
3. Style queries and other at-rule conditions that older browsers do not recognize are ignored as a block, which is why the fallback must already exist outside the query.

```css
/* Base: always show the empty-state hint */
.toolbar__hint { display: block; }
@supports selector(:has(*)) {
  /* Enhancement: hide the hint when filter chips exist */
  .toolbar:has(.chip) .toolbar__hint { display: none; }
}
```

**How it helps (Real-world use).**

- A filter toolbar shows a helpful base hint, then hides it with `:has()` when chips are present and `selector(:has(*))` is supported.
- A card grid uses a dependable single-column flex or grid base, then layers subgrid row alignment inside `@supports (grid-template-rows: subgrid)`.
- A sticky header adds scroll-state shadows or compact styling with `@container scroll-state(stuck: top)` as an enhancement in supporting Chromium browsers while keeping its base styles unchanged elsewhere.

**Common pitfalls.**

- **Wrong:** Putting the entire page layout inside `@supports selector(:has(*))` with no base rules outside → **Why it breaks:** a browser without `:has()` drops the whole block and the page loses its layout → **Right fix:** Keep the complete base layout unconditional and put only the `:has()` improvement inside `@supports`.
- **Wrong:** Using `@supports (container-type: inline-size)` to confirm style query support → **Why it breaks:** Firefox supported container-type size queries for years before shipping `style()` queries in version 151, so the test can pass while style queries fail → **Right fix:** Write base declarations outside `@container style(--variant: compact)` and treat style queries as the enhancement.
- **Wrong:** Presenting a CSS Grid or `:has()` fallback as the main 2027 progressive-enhancement example → **Why it breaks:** both are Baseline widely available, so this no longer reflects realistic support gaps → **Right fix:** Focus enhancement examples on style queries, scroll-state queries, or newly available features with documented support dates.

**2027 / Browser note.** By 2027, size container queries, subgrid, and `:has()` are safe baseline tools. Custom-property style queries became Baseline newly available on 19 May 2026 and are expected to become widely available around November 2028, while scroll-state container queries are limited to Chrome and Edge 144 and later as of late 2026, so both belong behind base-first enhancement patterns.

---

### Concept 10 · LAY.06.10 — Nesting Containers and Querying the Right One [P2]

> **In one line:** When containers are nested, name each layout boundary so every query measures the intended ancestor instead of accidentally matching an outer page or sidebar container.

**What it is.** Nested containers occur when a query container sits inside another query container, such as a card container inside a rail container inside a page container. An unnamed `@container` query always resolves against the nearest ancestor size container, while a named query walks upward until it finds the nearest ancestor with that name and matching container type. Clear names and complete `container` declarations make the resolution path predictable.

**Why it matters.** Real interfaces nest layout boundaries all the time: a page shell contains a sidebar, the sidebar contains cards, and each card contains a list. When a component query accidentally hits an outer container, its layout responds to the wrong box and may never switch at the expected width. Most “wrong container” bugs come from an unnamed query or from an inner wrapper that has a `container-name` but forgot `container-type: inline-size`.

**What it does.**

- **Name each layout level:** give boundaries distinct names such as `container: page / inline-size`, `container: rail / inline-size`, and `container: card / inline-size`.
- **Query by the boundary's name:** `@container card (width >= 28rem)` measures the nearest ancestor named `card`, skipping the page and rail containers above it.
- **Remember that an unnamed query uses the nearest size container:** if the inner wrapper lacks `container-type`, an unnamed query silently measures the page or rail container instead.
- **Keep name and type together:** a wrapper with only `container-name: card` is not a size container; use the shorthand `container: card / inline-size` or declare both longhands.

**How it works.**

1. The browser begins at the element matched by a rule inside `@container` and walks up its ancestor chain.
2. With a named query, it ignores ancestors that lack the requested name or do not qualify as the required query container type; with an unnamed size query, it selects the first ancestor with `container-type: inline-size` or `size`.
3. It evaluates the condition against that selected container's content box and applies the rule only when the condition matches.

```css
/* Each layout level owns a size container and a name */
.page { container: page / inline-size; }
.rail { container: rail / inline-size; }
.card-slot { container: card / inline-size; }
/* Query the card boundary, not the outer page or rail */
@container card (width >= 28rem) {
  .card { grid-template-columns: 8rem 1fr; }
}
```

**How it helps (Real-world use).**

- A dashboard shell uses `page`, `rail`, and `widget` container names so each widget adapts to its own tile rather than to the full window or sidebar width.
- A design system card queries its `card-slot` host container, allowing the same card component to render in product pages, checkout summaries, and narrow sidebars without knowing the surrounding layout.
- A documentation layout names the article body and the table-of-contents rail separately, so callouts inside the article respond to article width while navigation components respond to rail width.

**Common pitfalls.**

- **Wrong:** Using an unnamed `@container` rule inside nested containers → **Why it breaks:** it resolves to the nearest ancestor size container, which may be the page or rail rather than the intended card wrapper → **Right fix:** Name each layout boundary and include the name in every component query.
- **Wrong:** Adding only `container-name: card` to an inner wrapper and assuming it is now a card size container → **Why it breaks:** naming an element does not make it a size query container, so the query skips it and may match an outer container → **Right fix:** Use `container: card / inline-size` or set both `container-name` and `container-type`.
- **Wrong:** Renaming a container in one component while another component still queries the old name → **Why it breaks:** a query with no matching named ancestor simply never applies, which is easy to miss in review → **Right fix:** Centralize container naming conventions and test each named query at both nested and outer sizes.

**2027 / Browser note.** Named containers and size queries are Baseline widely available and behave consistently across modern browsers. In Chromium 144 and later, a wrapper can combine size and scroll-state container capability with `container-type: inline-size scroll-state`, but scroll-state remains unsupported in Firefox and Safari, so nested layout queries should continue to rely on standard size containers.

---

### Concept 11 · LAY.06.11 — Managing Container Query Performance [P2]

> **In one line:** Containerize layout boundaries rather than every element, because every size container adds containment, layout boundaries, and query evaluation work.

**What it is.** Container query performance is the practice of using query containers deliberately so components adapt without multiplying containment costs or recomputation. Every element with `container-type: inline-size` or `size` becomes an independent formatting context with style and size containment, and the browser must evaluate container queries and update styles when that container's content box changes. A page with a few well-placed containers stays efficient; a page with a container on every one of 1,000 rows multiplies work and side effects.

**Why it matters.** Container queries make component-level responsiveness easy, which also makes over-containerizing tempting. Marking every row, chip, or wrapper as a size container creates many independent formatting contexts, introduces inline-size containment that can alter intrinsic sizing, and multiplies the style and layout invalidation that occurs when a panel resizes. Keeping containers on real layout boundaries preserves the benefit while avoiding both performance regressions and unexpected sizing changes.

**What it does.**

- **Containerize layout boundaries:** place `container-type: inline-size` on the list wrapper, card slot, rail, or panel that actually allocates space, not on individual rows or icons.
- **Query once from a shared ancestor:** one container on a table or list wrapper can drive descendant rules for every row inside it, avoiding per-row containers.
- **Account for containment side effects:** each size container creates an independent formatting context and applies inline-size or full size containment, so an auto-width or shrink-to-fit box can collapse and needs a parent-determined width.
- **Keep query rules focused:** target specific descendants inside `@container` rather than broad selectors that restyle huge subtrees on every container resize.

**How it works.**

1. The browser registers each query container and tracks its content box size during layout.
2. When a size container's dimensions change, the browser re-evaluates size queries that apply to its descendants and recalculates styles and layout for affected elements.
3. Containment limits some layout propagation, which helps when content changes inside a fixed-size container, but more containers still mean more formatting contexts, more containment boundaries, and more query evaluations to maintain across resizes.

```css
/* Containerize the list boundary once */
.list { container: list / inline-size; }
/* Rows inherit the query result without becoming containers */
@container list (width >= 36rem) {
  .row__meta { display: inline-flex; }
}
```

**How it helps (Real-world use).**

- A 1,000-row data list places one `list` container on the scrolling table wrapper and adapts row metadata inside `@container list`, instead of turning every row into a size container.
- A grid of product cards gives each card slot a container so cards adapt to column width, while the title, price, and button inside each card stay ordinary elements without their own containers.
- A resizable analytics dashboard containerizes each panel boundary and keeps chart internals uncontained, reducing layout boundaries while letting every chart respond to its panel width.

**Common pitfalls.**

- **Wrong:** Putting `container-type: inline-size` on each of 1,000 rows so rows can adjust their own padding → **Why it breaks:** each row adds an independent formatting context, inline-size containment, and separate query tracking, increasing layout and style work on resize and risking sizing changes → **Right fix:** Put one container on the list wrapper and use descendant selectors inside `@container list` to style rows.
- **Wrong:** Adding `container-type: inline-size` to a shrink-to-fit chip, tag, or inline badge → **Why it breaks:** inline-size containment ignores content when computing inline size, so the element can collapse to zero width or overlap neighbors → **Right fix:** Keep containers on block-level wrappers with width supplied by the parent, and style small inline components with normal CSS.
- **Wrong:** Using a broad selector inside `@container` that restyles hundreds of descendants on every resize → **Why it breaks:** large matched subtrees increase style recalculation and layout work during dragging or panel resizing → **Right fix:** Keep each container query focused on the elements whose layout actually depends on the container size, and test resize performance on large lists.

**2027 / Browser note.** Size container queries are Baseline widely available, and modern browsers no longer apply layout containment or create a stacking context for `container-type`, reducing some historical side effects. Inline-size and full size containment, independent formatting contexts, and per-container query evaluation still exist, so containerizing layout boundaries remains the safe performance pattern; scroll-state queries remain limited to recent Chromium browsers and should be profiled carefully if used on many elements.

---

### Authoritative Sources for Section 6

- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/container-type
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@container
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Containment/Container_size_and_style_queries
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Containment/Container_queries
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Conditional_rules/Container_scroll-state_queries
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/:has
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Grid_layout/Subgrid
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/grid-template-rows
- https://developer.mozilla.org/en-US/docs/Mozilla/Firefox/Releases/151
- https://drafts.csswg.org/css-conditional-5/
- https://drafts.csswg.org/css-conditional-5/#changes
- https://drafts.csswg.org/css-contain-3/
- https://drafts.csswg.org/css-grid-2/
- https://drafts.csswg.org/selectors-4/
- https://web-platform-dx.github.io/web-features-explorer/features/container-style-queries/
- https://web-platform-dx.github.io/web-features-explorer/features/container-scroll-state-queries/
- https://web-platform-dx.github.io/web-features-explorer/features/has/
- https://webkit.org/blog/16574/webkit-features-in-safari-18-4/
