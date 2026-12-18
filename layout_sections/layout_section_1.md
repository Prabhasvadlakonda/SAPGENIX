## §1 Normal flow, display, formatting contexts — 11

- `LAY.01.01` **Normal flow** [P0] · Why: the baseline every layout disrupts. Apply: block-level boxes stack in block formatting contexts and inline-level boxes run into lines in inline formatting contexts; relative positioning stays in flow, while floats and absolute/fixed positioning are out of flow; start here, add layout only where needed. Fails: absolute positioning used to place everything.
- `LAY.01.02` **display values** [P0] · Why: sets the outer display type (how the box participates in flow) and inner display type (how its contents are laid out). Apply: `block`, `inline`, `inline-block` (`inline flow-root`), `flow-root`, `flex`, `grid`, `none`, `contents`; two-value syntax such as `inline flow-root` is supported. Fails: `display: none` used when HTML `hidden` semantics were needed; remember author CSS can override `[hidden]`.
- `LAY.01.03` **Block formatting context** [P1] · Why: contains floats and prevents margin collapsing between the BFC root and its in-flow children. Apply: `display: flow-root` always creates a BFC; scrollable `overflow` values (`hidden`, `auto`, `scroll`) establish an independent formatting context on block boxes, while `overflow: visible` and `clip` do not; root, floats, absolutely/fixed-positioned boxes, inline-blocks, and table cells/captions also establish BFCs, and flex/grid items establish independent formatting contexts for their contents. Use `display: flow-root` to contain without clipping or creating a scroll container. Fails: a floated child escaping its parent.
- `LAY.01.04` **Inline formatting context** [P1] · Why: explains whitespace and vertical alignment of inline-level content. Apply: `vertical-align` applies to inline-level and table-cell elements (aligning cell contents); it has no effect on flex/grid items, so use flex/grid alignment for those; set images to `display: block` or adjust `vertical-align` to remove baseline gaps. Fails: mystery gaps under images (inline baseline).
- `LAY.01.05` **display: contents** [P2] · Why: removes the element's own box from layout while its children and pseudo-elements generate boxes; DOM semantics are unchanged in the spec, but accessibility exposure can be lost. Apply: use with care; CSS Display 3 warns that major browsers do not implement its semantics correctly and it can prevent accessibility tools from accessing the element's semantics; avoid it on replaced elements and form controls (where it computes to `display: none`) and test semantic/list/table/focusable structures with assistive technology. Fails: a list wrapper removed and its semantics lost or inconsistently exposed to accessibility tools.
- `LAY.01.06` **Anonymous boxes** [P2] · Why: the browser generates boxes you did not write. Apply: non-whitespace text sequences directly in a flex/grid container become anonymous flex/grid items, but whitespace-only text sequences are not rendered (as if `display: none`) and do not create items; anonymous boxes also arise from block-in-inline splitting and table fixup. Fails: unexpected gaps from stray whitespace between inline-block/inline elements (an inline formatting context issue), not between flex/grid items.
- `LAY.01.07` **Writing modes** [P2] · Why: controls horizontal versus vertical text flow and block-flow direction; RTL/LTR text direction is a separate axis. Apply: use `writing-mode: vertical-rl` or `vertical-lr` for vertical layout (`sideways-*` have weaker support); set RTL/LTR with `direction`/HTML `dir`; logical properties resolve against both writing mode and direction. Fails: hard-coded left/right (or top/bottom) that breaks in vertical writing modes or RTL.
- `LAY.01.08` **Flow-relative spacing** [P0] · Why: one layout adapts to LTR/RTL and vertical writing modes. Apply: use logical spacing and borders on both axes — e.g. `margin-inline`, `margin-block`, `padding-inline`, `padding-block`, `border-inline`, `border-block` — plus `inset-inline-start`/`inset-block-start` only on positioned elements; logical properties resolve against writing mode and direction. Fails: a mirrored layout with the icon on the wrong side (e.g. physical `left`/`right`/`float` assumptions).
- `LAY.01.09` **Overflow interaction with flow** [P1] · Why: content can overflow or flex/grid items can refuse to shrink because of automatic minimum sizes. Apply: reset the relevant automatic minimum size (`min-width: 0` for horizontal sizing such as row flex main axes and grid columns; `min-height: 0` for vertical sizing such as column flex main axes and grid rows), use `minmax(0, 1fr)` for flexible grid tracks, and use `overflow-wrap: anywhere` on wrapping text, which counts wrap opportunities toward min-content unlike `break-word`. Fails: a long unbreakable token forcing a flex/grid item or track wider (note `min-width: 0` alone does not fix `white-space: nowrap` or replaced content).
- `LAY.01.10` **Height: auto and percentage** [P1] · Why: percentage heights need a definite containing-block height; an auto-height parent's `min-height` does not by itself make percentage-height children resolve. Apply: for full-height panels, give the container a viewport-unit height or min-height (`min-height: 100svh`/`100dvh`, with `100vh` fallback) and let children fill it with flex/grid (`flex: 1` or grid rows) rather than relying on `height: 100%` chains; `aspect-ratio` needs at least one definite axis; grid `1fr` rows only fill available height when the container has a height/min-height that leaves free space. Fails: a full-height panel collapsing to content.
- `LAY.01.11` **Layout debugging** [P0] · Why: most bugs are one property, not the whole file. Apply: toggle outline (it does not affect layout), inspect computed display/position (note blockification can change computed `display`), and check parent constraints such as clipping or scroll containers (`overflow: hidden`, `clip`), automatic minimum sizes, and definite-height availability. Fails: rewriting a grid when the parent had `overflow: hidden`.

### §1 Reference Article — Normal flow, display, and formatting contexts

> **Scope.** Covers `LAY.01.01`–`LAY.01.11`: normal flow, `display` values, block and inline formatting contexts, `display: contents`, anonymous boxes, writing modes, flow-relative spacing, overflow interaction with flow, auto and percentage heights, and layout debugging. All IDs and priority tags match the §1 quick-reference bullets; this article does not cover §2–§8.

#### How the concepts fit together

1. **Normal flow** (`LAY.01.01`) is the default formatting model: in-flow boxes participate in block or inline formatting contexts, with floats and absolute/fixed positioning outside normal flow.
2. **`display`** (`LAY.01.02`) chooses the element's outer display type (block-level or inline-level) and inner display type (flow, flow-root, flex, grid, table, ruby), or suppresses/replaces box generation.
3. **Block formatting contexts** (`LAY.01.03`) and **inline formatting contexts** (`LAY.01.04`) describe the two core flow layout patterns: block stacking with margin/float containment, and inline line layout with whitespace processing and vertical alignment.
4. **`display: contents`** (`LAY.01.05`) and **anonymous boxes** (`LAY.01.06`) explain how the box tree can differ from the DOM tree: an element can generate no box, and user agents can synthesize anonymous boxes for text runs and structural fixups.
5. **Writing modes** (`LAY.01.07`) and **flow-relative spacing** (`LAY.01.08`) make layout adapt to vertical writing modes and to LTR/RTL direction by defining logical axes and properties.
6. **Overflow interaction with flow** (`LAY.01.09`) and **height: auto and percentage** (`LAY.01.10`) explain common sizing failures when min-content constraints, automatic minimums, indefinite containing blocks, and available free space collide.
7. **Layout debugging** (`LAY.01.11`) applies these models systematically: inspect computed values, check parent constraints, and fix the controlling property rather than rewriting the whole layout.

**Useful distinctions:**
- **Outer vs inner display type:** outer type controls participation in the parent's layout; inner type controls how the element's own contents are laid out.
- **Block formatting context vs independent formatting context:** a BFC is a specific block-layout formatting context; flex/grid items establish an independent formatting context for their contents but are not block-level boxes participating in a BFC.
- **BFC vs scroll container:** `display: flow-root` creates a BFC without clipping/scrolling; `overflow: hidden` creates a scroll container and BFC and clips; `overflow: clip` clips without creating either.
- **`writing-mode` vs `direction`:** `writing-mode` controls horizontal/vertical flow and block progression; `direction` / HTML `dir` controls inline base direction (LTR/RTL). They are independent axes.
- **Flow-relative vs physical properties:** logical properties map to different physical sides depending on writing mode and direction; physical properties keep their physical side.
- **Automatic minimum vs zero minimum:** flex/grid items default to content-based automatic minimums in relevant axes; `min-width: 0`/`min-height: 0` and `minmax(0, 1fr)` allow shrinking where appropriate.
- **Element tree vs box tree:** `display: contents` removes the element's box but not its DOM node; anonymous boxes exist only in the box tree and cannot be targeted with selectors.
- **`display: none` vs `hidden` vs `hidden="until-found"`:** `display: none` generates no boxes; the `hidden` attribute is a semantic HTML state usually styled as `display: none`; `hidden="until-found"` uses `content-visibility: hidden` and remains discoverable by find-in-page/fragment navigation.

#### LAY.01.01

**What it is.** Normal flow is the default CSS layout mode in which in-flow boxes are laid out by the formatting context they belong to. Block-level boxes participate in a block formatting context and stack along the block axis; inline-level boxes participate in an inline formatting context and are arranged into line boxes along the inline axis. Relative positioning remains in normal flow, while floats and absolutely/fixed-positioned boxes are out of flow.

**Why it matters.** Normal flow is the baseline for document structure, reading order, and responsive layout. Most interfaces should be built from normal flow first and then enhanced with flex, grid, or positioning only where needed. Reaching for absolute positioning to place everything discards the browser's intrinsic handling of content size, line wrapping, and source order.

**What it does.** Normal flow determines how boxes participate in layout and how they affect siblings. The table below summarizes the common cases:

| Box or positioning | In normal flow? | Layout effect |
|---|---|---|
| Static block-level box | Yes | Stacks in block formatting context; margins can collapse with adjacent/child margins under normal rules. |
| Static inline-level box | Yes | Placed into line boxes in an inline formatting context; wraps with text. |
| Relatively positioned box | Yes | Remains in flow and preserves its space; offset visually using `top`/`right`/`bottom`/`left` or logical insets. |
| Float | No | Removed from normal flow, but still influences line boxes and surrounding block layout. |
| Absolute/fixed positioned box | No | Removed from normal flow and positioned against its containing block; generates no flow space for siblings. |
| In-flow flex/grid item | Yes, as a child item | Participates in its container's flex/grid formatting context rather than the parent block/inline formatting context. |

**How it works.** CSS 2.2 defines normal flow through the formatting context model: a block container lays out block-level children in a block formatting context and inline-level content in an inline formatting context. Block boxes in normal flow generally fill the available inline size of their containing block unless constrained; inline boxes flow into line boxes and wrap at soft wrap opportunities. Vertical margins of adjacent block boxes in normal flow can collapse, which is why spacing sometimes appears smaller than the sum of two margins. Relative positioning computes an offset from the box's normal-flow position without changing the layout space reserved for it.

```css
/* Build on normal flow first */
main {
  max-width: 65ch;
  margin-inline: auto;
}

.stack > * + * {
  margin-block-start: 1rem;
}

/* Relative positioning offsets visually without removing space */
.badge {
  position: relative;
  inset-block-start: -0.125rem;
}
```

**How it helps.** Starting from normal flow produces layouts that respond naturally to content length, font size, zoom, and viewport width. It keeps DOM order aligned with visual order and avoids the sizing, overlap, and overflow problems that appear when absolute positioning is used as the primary layout mechanism. When a layout bug appears, asking "what would normal flow do here?" often identifies which formatting context, margin, or positioning rule is interfering.

**Common pitfalls.**
- Using absolute positioning to place every region, which removes boxes from flow and makes content-driven sizing fragile.
- Conflating relative positioning with out-of-flow positioning: relatively positioned boxes still reserve their normal-flow space.
- Treating floats as fully removed from layout influence: they are out of flow, but text and inline content still wrap around them.
- Forgetting normal margin collapsing between adjacent block boxes in normal flow.
- Expecting a normal-flow block box to shrink-wrap its content: block-level boxes usually fill the available inline size unless sized or placed in another formatting context.

#### LAY.01.02

**What it is.** The `display` property determines box generation and layout roles. In CSS Display 3, most values have two parts: an **outer display type** (`block` or `inline`) describing how the principal box participates in its parent's layout, and an **inner display type** (`flow`, `flow-root`, `table`, `flex`, `grid`, `ruby`) describing the formatting context used for its contents. `none` suppresses box generation, and `contents` omits the element's own box while retaining its children's boxes and pseudo-elements.

**Why it matters.** `display` controls whether a box stacks as a block, participates inline, establishes a BFC for its contents, or becomes a flex/grid container. Getting the value wrong leads to incorrect assumptions about shrinking, float containment, alignment, and accessibility. Modern support is strong: `display: flow-root` has been Baseline widely available since 2022-07-15, and two-value `display` syntax such as `inline flow-root` is Baseline high since 2026-01-21. `inline-block` remains valid as the legacy precomposed equivalent of `inline flow-root`.

**What it does.** The common display values map as follows:

| `display` value | Equivalent / role | Outer / inner behavior |
|---|---|---|
| `block` | `block flow` | Block-level box; contents participate in normal flow. |
| `inline` | `inline flow` | Inline-level box; contents participate in inline layout. |
| `inline-block` | `inline flow-root` | Inline-level block container that establishes a BFC for its contents. |
| `flow-root` | `block flow-root` | Block-level block container that always establishes a BFC. |
| `flex` / `inline-flex` | `block flex` / `inline flex` | Flex container with flex formatting context for children. |
| `grid` / `inline-grid` | `block grid` / `inline grid` | Grid container with grid formatting context for children. |
| `none` | — | Element and descendants generate no boxes or text sequences. |
| `contents` | — | Element generates no principal box; children and pseudo-elements generate boxes as if replacing the element in the box tree. Special rules apply to replaced elements/form controls. |
| `table` and table-internal values | — | Table formatting structures and table fixup rules. |

**How it works.** The `display` property acts on the box tree generated from the DOM. Flex/grid items, floated boxes, and absolutely positioned boxes have their outer display type **blockified**, so the computed `display` value can differ from the authored value. Anonymous boxes may also be generated around text runs or mixed content. For hiding:
- `display: none` removes the element and its descendants from rendering and the accessibility tree.
- The HTML `hidden` attribute carries semantic meaning ("not yet or no longer relevant"); UAs normally style `[hidden]` as `display: none`, but author CSS with higher specificity can override it.
- `hidden="until-found"` uses `content-visibility: hidden` rather than `display: none`, allows find-in-page and fragment navigation to reveal the content, and fires `beforematch` before revealing. The element still has a generated box, so borders/margins/padding can still render; because layout containment is required, `display: none`, `display: contents`, or `display: inline` prevents proper reveal. Older browsers fall back to `display: none`. Support is newly arriving (Chrome/Edge 102+, Firefox 148+, Safari 26.2+ per December 2025 Baseline reporting) and the feature is not yet Baseline widely available.

```css
.toolbar {
  display: flex;
  gap: 0.75rem;
}

.media {
  display: flow-root; /* contains floats without clipping */
}

.badge {
  display: inline flow-root; /* modern equivalent of inline-block */
}
```

**How it helps.** Thinking in outer/inner display types makes layout decisions explicit: use `flow-root` when you need containment, flex/grid when you need a child layout model, inline-level values for atomic inline boxes, and `none`/`hidden`/`contents` only when their distinct box-generation effects are actually wanted. It also prevents confusing "`display: block`" with "creates a BFC" — a plain `block` box is not automatically a BFC.

**Common pitfalls.**
- Treating `display` as only "which formatting context": it also controls outer flow participation and box generation.
- Forgetting `display: flow-root`; using `overflow: hidden` solely to contain floats adds clipping and a scroll container.
- Using `display: none` when semantic HTML `hidden` state is needed, or assuming `[hidden]` always wins over author CSS.
- Using `display: contents` on replaced elements or form controls, where it computes to `display: none`.
- Confusing specified `display` with computed `display` after blockification in flex/grid, float, or absolute positioning contexts.

#### LAY.01.03

**What it is.** A block formatting context is a formatting context in which block-level boxes are laid out according to block layout rules, including rules for floats, clearance, and margin collapsing. A box that establishes a BFC creates an independent block-layout context for its contents.

**Why it matters.** BFCs solve common containment problems: a floated child no longer escapes its parent, and margins of the BFC root do not collapse with those of its in-flow children. `display: flow-root` is the clean, explicit way to create a BFC. `overflow: hidden` also creates a BFC, but it clips content and makes the box a scroll container, which can cause side effects such as trapping sticky positioning or hiding shadows and focus rings.

**What it does.** Establishing a BFC:
- Contains floats placed inside it so they contribute to the BFC root's height.
- Prevents margin collapsing between the BFC root and its in-flow children.
- Establishes an independent layout context for children without making the root a scroll container unless overflow requires it.
- Does not prevent all margin collapsing elsewhere: the root's own outer margins still follow normal margin-collapsing rules with adjacent boxes.

**How it works.** The main BFC/independent-formatting-context triggers are:

| Trigger | Creates BFC / independent context? | Notes |
|---|---|---|
| `display: flow-root` | Yes, always a BFC | Preferred clean containment; no clipping or scroll container. |
| `inline-block` / `inline flow-root` | Yes, BFC for contents | Inline-level block container. |
| `overflow: hidden`, `auto`, or `scroll` on a block box | Yes, independent formatting context | The box also becomes a scroll container and clips overflow; `hidden` is still programmatically scrollable. |
| `overflow: visible` | No | Default overflow behavior. |
| `overflow: clip` | No | Clips without creating a BFC or scroll container; combine with `display: flow-root` if both are needed. If one axis is scrollable, `visible` on the other computes to `auto`. |
| Root element | Yes | Establishes the root formatting context. |
| Floats | Yes | Floats create BFCs for their contents. |
| Absolutely/fixed-positioned boxes | Yes | Out-of-flow boxes establish BFCs/independent contexts. |
| Table cells and table captions | Yes | Table formatting contexts. |
| Flex and grid items | Independent formatting context for contents, not a BFC participant | Flex items are flex-level boxes and grid items are grid-level boxes; they participate in their container's flex/grid formatting context, not a BFC. |

```css
/* Clean containment: no clipping or scroll container */
.clearfix {
  display: flow-root;
}

/* Clipping without BFC: combine if both are needed */
.clip-and-contain {
  display: flow-root;
  overflow: clip;
}
```

**How it helps.** When a floated child escapes its parent, `display: flow-root` fixes the containment without the side effects of `overflow: hidden`. Understanding independent formatting contexts also explains why flex/grid items contain their floats and do not collapse margins with their children, even though they are not "BFCs" themselves. In 2027, `overflow: clip` is Baseline widely available since 2025-03-12 and is the modern clipping tool when a scroll container is not wanted; `overflow-clip-margin` is less broadly available and should not be assumed in baseline layouts.

**Common pitfalls.**
- Claiming any `overflow` value creates a BFC: `visible` and `clip` do not.
- Using `overflow: hidden` as the default clearfix: it clips overflow, creates a scroll container, and can break sticky positioning descendants.
- Describing flex/grid items as establishing BFCs: they establish independent formatting contexts for their contents but are not BFC participants.
- Expecting a BFC to stop every margin from collapsing everywhere.

#### LAY.01.04

**What it is.** An inline formatting context is the formatting context in which inline-level boxes — text sequences, inline elements, inline-blocks, and inline replaced elements — are laid out into line boxes. It governs line breaking, whitespace processing, and vertical alignment of inline-level content.

**Why it matters.** Much of a page's default layout is inline formatting: paragraphs, links, icons, badges, and images inside text. Understanding inline formatting explains mysterious whitespace gaps between inline-block elements, descender space under images, baseline alignment, and why `vertical-align` behaves differently from flex/grid alignment.

**What it does.** Inline-level boxes are placed into line boxes along the inline axis; line boxes stack along the block axis. Collapsible whitespace is processed according to `white-space` rules; line breaks occur at allowed wrap opportunities; inline replaced elements and atomic inlines participate as indivisible units in a line. `vertical-align` controls vertical alignment relative to the parent's baseline or line box for inline-level boxes, and for table cells it controls the vertical alignment of the cell's contents.

**How it works.** CSS 2.2 §10.8.1 specifies that `vertical-align` applies to **inline-level and table-cell elements** — not only inline-level. On flex and grid items, `vertical-align` has no effect because those items are not inline-level or table-cell boxes; use flex/grid alignment properties instead. An inline image sits on the text baseline by default, leaving room below for descenders (the line box's descender space). Making the image `display: block` removes that inline baseline gap, or `vertical-align` can shift it relative to the line box.

```css
/* Remove the inline baseline gap under an image */
img {
  display: block;
  max-width: 100%;
  height: auto;
}

/* Or keep it inline and adjust alignment */
.icon {
  vertical-align: middle;
}
```

| Layout context | Alignment controls |
|---|---|
| Inline text / inline boxes | `vertical-align` (baseline, middle, top, bottom, text-top, text-bottom, lengths) |
| Table cells | `vertical-align` for vertical alignment of cell content |
| Flex items | `align-items`, `align-self`, `justify-content`, baseline alignment |
| Grid items | `align-*`, `justify-*`, `place-*`, baseline alignment |

**How it helps.** Recognizing an inline formatting context explains why whitespace in HTML can produce visible gaps between inline-block siblings, why images leave space beneath them, and why `vertical-align` works on inline icons and table cells but not on flex/grid items. It lets you choose the right fix: remove whitespace or use flex/grid for spacing between inline-blocks, set `display: block` on images, or use the appropriate alignment property for the formatting context.

**Common pitfalls.**
- Believing `vertical-align` only applies to inline-level elements; it also applies to table cells.
- Trying to vertically align flex/grid items with `vertical-align`.
- Leaving whitespace/newlines between `inline-block` or inline elements and wondering why a gap appears — that is normal inline formatting.
- Expecting inline images to sit flush to the bottom of the line box; the baseline and descender space create the gap.
- Using `display: inline` on an element expecting block-level width/height behavior; inline non-replaced boxes do not honor width/height like block containers.

#### LAY.01.05

**What it is.** `display: contents` causes an element to generate no principal box while its children and pseudo-elements still generate boxes as normal, as though the element were replaced in the box tree by its contents. The element remains in the DOM tree. On replaced elements and form controls, however, the computed value becomes `display: none`.

**Why it matters.** It can remove an otherwise unnecessary wrapper from layout so that its children participate directly in the parent's layout — for example, wrapper children can become grid or flex items. However, accessibility support remains a current caveat: CSS Display 3 warns that major browsers do not implement its semantics correctly and that it can prevent accessibility tools from accessing the element's semantics, and MDN notes that some browsers remove `display: contents` elements from the accessibility tree. The visual property itself has been Baseline widely available since 2022-07-15, but the broader `display-contents` feature remains non-Baseline because unusual-element and focusable-element cases are still incomplete.

**What it does.**

| Element or situation | Result |
|---|---|
| Regular wrapper in block, flex, or grid layout | Wrapper's principal box is omitted; children and pseudo-elements generate boxes directly in the parent's formatting context. |
| Replaced element or form control (`img`, `input`, `button`, `select`, etc.) | Computes to `display: none`; the element and its contents are not rendered. |
| Element with background, border, padding, or margin | No principal box is generated, so those box decorations do not render on the element. |
| Semantic wrapper such as a list or table structure | DOM semantics remain, but accessibility-tree exposure may be dropped or inconsistent depending on browser and assistive technology. |
| `::before` / `::after` pseudo-elements | Still generate boxes as normal, placed before/after the element's children in the parent's formatting context. |

**How it works.** `display: contents` operates on the box tree, not the DOM tree. CSS Display 3 states that selectors, event handling, and property inheritance based on the document tree are unaffected; the element is simply treated as replaced by its contents for box generation and layout. That makes it useful for "unwrapping" a layout-only element without restructuring markup, but it also means the element cannot act as a box for backgrounds, borders, padding, or margins. Its children still inherit inheritable properties through the DOM tree.

```css
.grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1rem;
}

/* Wrapper box disappears; its children become grid items */
.card-group {
  display: contents;
}
```

When accessibility semantics or focusability matter, prefer restructuring the markup or styling the existing wrapper rather than relying on `display: contents`. Test lists, tables, navigation landmarks, and any wrapper containing focusable descendants with actual assistive technologies.

**How it helps.** It solves the specific problem of a wrapper that interferes with a parent's flex/grid/flow layout without wanting to duplicate or remove DOM nodes. It also explains why certain CSS properties appear to have no effect on the element itself: there is no box to paint or size. Knowing the replaced-element/form-control exception prevents silently hiding controls when trying to unwrap them.

**Common pitfalls.**
- Assuming DOM semantics guarantee accessibility semantics; some browsers/ATs drop the element from the accessibility tree.
- Applying `display: contents` to form controls or replaced elements and unintentionally getting `display: none`.
- Expecting background, border, padding, or margin on the `display: contents` element itself to render.
- Using it on list, table, or other semantic wrappers without testing accessibility.
- Assuming inheritance breaks because the box is gone; inheritance follows the DOM tree, not box generation.

#### LAY.01.06

**What it is.** Anonymous boxes are boxes generated by the user agent to complete the box tree when the DOM does not provide a box that fits the formatting model. They have no corresponding DOM element, cannot be targeted directly by selectors, and exist to make layout rules applicable — for example, wrapping inline content inside a block container, wrapping non-whitespace text runs in flex/grid containers, or supplying missing table structure during table fixup.

**Why it matters.** Anonymous boxes explain why the rendered box tree can contain boxes you did not write and why text nodes sometimes behave like layout items. They also prevent a very common misconception: whitespace-only text between flex/grid items does **not** generate anonymous items or gaps. Gaps from stray whitespace are an inline-formatting-context phenomenon, not a flex/grid one.

**What it does.**

| Situation | Anonymous box behavior | Layout consequence |
|---|---|---|
| Block container with mixed block and inline children | Anonymous block boxes wrap contiguous inline runs (CSS 2.2 §9.2.1.1) | Inline content is laid out in anonymous block containers between block siblings. |
| Non-whitespace text sequence directly inside a flex container | Wrapped in an anonymous block container flex item (Flexbox 1 §4) | The text behaves as a flex item that can be flexed and aligned. |
| Whitespace-only text sequence directly inside a flex container | Not rendered, as if its text nodes were `display: none` | No anonymous flex item and no gap are created. |
| Non-whitespace text sequence directly inside a grid container | Wrapped in an anonymous grid item (Grid 1 §6) | The text occupies a grid item/area. |
| Whitespace-only text sequence directly inside a grid container | Not rendered, as if `display: none` | No anonymous grid item and no gap. |
| Table fixup | Missing anonymous table/row/cell boxes are generated | Malformed table structures are completed per table layout rules. |
| Whitespace between inline-block/inline siblings | Not an anonymous box; normal inline whitespace processing applies | A visible gap can appear depending on `white-space` and font size. |

**How it works.** Direct text in a flex or grid container is treated differently depending on whether the text sequence contains non-whitespace characters. In this example the newline/spaces between the spans form a whitespace-only text sequence, so it is not rendered as an anonymous item and creates no gap:

```html
<div class="flex">
  <span>A</span>
  <span>B</span>
</div>
```

```css
.flex {
  display: flex;
  gap: 1rem; /* spacing comes from gap or margins, not stray whitespace */
}
```

By contrast, non-whitespace text becomes an anonymous flex/grid item:

```html
<div class="flex">Hello <span>A</span></div>
<!-- "Hello" becomes an anonymous flex item -->
```

In an inline formatting context, whitespace between inline-level boxes is processed normally and can create a visible gap:

```html
<p>
  <span class="inline-block">A</span>
  <span class="inline-block">B</span>
</p>
```

Anonymous boxes inherit inheritable properties from their enclosing non-anonymous box; non-inherited properties take initial values unless the formatting model says otherwise. Because they have no DOM node, you cannot select or style the anonymous box directly.

**How it helps.** Understanding anonymous boxes explains unexpected flex/grid items created by text nodes, why whitespace-only text does not cause gaps in flex/grid, why block-in-inline structures generate extra block boxes, and how malformed table markup is repaired. It also directs whitespace-gap fixes to the right context: remove whitespace or switch to flex/grid with `gap` for inline-block gaps, rather than blaming flex containers for whitespace between items.

**Common pitfalls.**
- Expecting all text nodes between flex items to become anonymous items; whitespace-only sequences are not rendered.
- Blaming flex containers for gaps caused by whitespace between inline-block/inline elements in an inline formatting context.
- Trying to target anonymous boxes with CSS selectors; they have no DOM element.
- Forgetting that non-whitespace direct text in flex/grid becomes an anonymous item with its own box behavior.
- Overlooking anonymous block and table-fixup boxes when debugging generated layout structure.

#### LAY.01.07

**What it is.** Writing modes are a pair of independent controls in CSS:
- `writing-mode` determines whether lines flow horizontally or vertically and which direction blocks progress: `horizontal-tb` (default), `vertical-rl`, `vertical-lr`, and the less broadly supported `sideways-rl`/`sideways-lr`.
- `direction` (or preferably the HTML `dir` attribute) determines inline base direction and bidi ordering — LTR or RTL — within the current writing mode.

**Why it matters.** Vertical typography and RTL interfaces solve different problems and use different controls. Using `writing-mode: vertical-rl` expecting RTL text produces rotated/vertical text, not a right-to-left paragraph. Conversely, `direction: rtl` does not make text vertical. Logical properties depend on both writing mode and direction, so getting the model right is essential for internationalized layouts. `writing-mode` has been Baseline widely available since 2019-09-27; `horizontal-tb`, `vertical-rl`, and `vertical-lr` are well supported, while `sideways-rl`/`sideways-lr` remain Baseline low. HTML `dir` is the preferred way to set document text direction.

**What it does.**

| Property / attribute | Controls | Values / notes |
|---|---|---|
| `writing-mode` | Block flow direction and line orientation | `horizontal-tb`, `vertical-rl`, `vertical-lr`, `sideways-rl`, `sideways-lr` |
| `direction` / HTML `dir` | Inline base direction and bidi ordering | `ltr`, `rtl`; `dir` also supports `auto` |
| Logical axes | Derived mapping of inline/block start/end | Determined by the combination of writing mode and direction, not by writing mode alone |

| Writing mode | Line orientation | Default block progression | Notes |
|---|---|---|---|
| `horizontal-tb` | Horizontal | Top-to-bottom | Default for Latin and most web content. |
| `vertical-rl` | Vertical | Right-to-left | Columns/blocks progress right-to-left; inline base direction runs top-to-bottom. |
| `vertical-lr` | Vertical | Left-to-right | Columns/blocks progress left-to-right. |
| `sideways-rl` / `sideways-lr` | Sideways | Right-to-left / left-to-right | Useful for sideways text; weaker browser support. |

**How it works.** `writing-mode` swaps which physical axis is the inline axis and which is the block axis, and changes block progression. For example, with `writing-mode: vertical-rl`, the inline axis is vertical, blocks progress right-to-left, and a logical inline-start margin maps to the physical top side. `direction` sets the inline base direction and bidi ordering within that writing mode: horizontal LTR/RTL runs left-to-right/right-to-left, while in vertical writing modes it determines whether the inline base direction is top-to-bottom or bottom-to-top. Logical properties resolve against both.

```css
/* Vertical writing mode */
.vertical {
  writing-mode: vertical-rl;
}

/* RTL is a direction, not a writing mode */
.rtl {
  direction: rtl;
}

.rtl .icon {
  margin-inline-start: 0.5rem; /* mirrors automatically */
}
```

```html
<section dir="rtl">
  <p>Right-to-left paragraph.</p>
</section>

<p class="vertical">Vertical text</p>
```

**How it helps.** Separating the two axes lets you implement vertical CJK typography or vertical navigation with `writing-mode` while implementing Arabic/Hebrew layouts with `dir="rtl"` or `direction: rtl`. Combined with logical properties, one component structure can adapt to horizontal LTR, horizontal RTL, and vertical writing modes without separate physical overrides. It also tells you which physical properties are likely to break: left/right assumptions in RTL, and both left/right and top/bottom assumptions in vertical modes.

**Common pitfalls.**
- Treating RTL as a writing mode or using `writing-mode: vertical-rl` to make text right-to-left.
- Using `writing-mode` instead of `direction`/HTML `dir` for RTL alignment and bidi ordering.
- Relying on `sideways-rl`/`sideways-lr` without checking Baseline support; prefer `vertical-rl`/`vertical-lr` where they meet the typographic need.
- Hard-coding physical `left`/`right`/`top`/`bottom` values instead of logical properties that respond to both writing mode and direction.
- Reordering content visually in a way that contradicts DOM order; keep source order meaningful for accessibility and keyboard navigation.

#### LAY.01.08

**What it is.** Flow-relative (logical) properties and values express spacing, borders, positioning, and sizing in terms of inline/block axes and their start/end edges instead of physical top/right/bottom/left sides. They resolve against both the current `writing-mode` and `direction`.

**Why it matters.** One logical-property stylesheet adapts to LTR, RTL, and vertical writing modes without separate physical overrides. Logical properties have been Baseline widely available since 2024-03-20; physical properties remain valid and are not deprecated. Note that logical `overflow-block`/`overflow-inline` properties are still limited (Baseline low), so do not assume full logical coverage there.

**What it does.**

| Logical property | `horizontal-tb`, LTR | `horizontal-tb`, RTL | `vertical-rl` |
|---|---|---|---|
| `margin-inline-start` | `left` | `right` | `top` |
| `margin-inline-end` | `right` | `left` | `bottom` |
| `margin-block-start` | `top` | `top` | `right` |
| `margin-block-end` | `bottom` | `bottom` | `left` |
| `padding-inline-start` | `left` | `right` | `top` |
| `inset-inline-start` | `left` | `right` | `top` |

Logical sizing properties such as `inline-size` and `block-size` similarly map width/height according to writing mode. Shorthand logical properties include `margin-inline`, `margin-block`, `padding-inline`, `padding-block`, `border-inline`, and `border-block`. Logical border-corner properties and `text-align: start`/`end` also follow the flow-relative model.

**How it works.** Logical-to-physical resolution is computed from the element's writing mode and direction, then inherited through layout. Physical properties keep their physical side regardless of writing mode. `inset-*` properties apply only to positioned elements (not `position: static` normal-flow boxes), so use margins, padding, `gap`, or flex/grid alignment for ordinary spacing. For icons and labels in normal flow, a logical margin is usually the correct tool; `inset-inline-start` is only for positioned boxes.

```css
.card {
  margin-inline: auto;
  padding-inline: 1rem;
  padding-block: 0.75rem;
  border-inline-start: 4px solid currentColor;
}

.icon-start {
  margin-inline-end: 0.5rem; /* normal-flow spacing */
}

.positioned-note {
  position: absolute;
  inset-inline-start: 1rem; /* only works because it is positioned */
  inset-block-start: 0;
}
```

**How it helps.** Mirrored layouts no longer need separate `[dir="rtl"]` overrides for margins, padding, borders, or insets. Vertical writing modes re-map the same declarations automatically. It also makes the "wrong-side icon" problem explicit: use logical margins or `gap` rather than physical `left`/`right`/`float` assumptions, and let flex/grid row axis follow writing mode and direction.

**Common pitfalls.**
- Using only inline-axis logical properties and forgetting the block axis.
- Applying `inset-inline-start` to a `position: static` element and expecting spacing; it has no effect.
- Assuming logical properties solve only RTL; they also respond to vertical writing modes.
- Hard-coding physical `left`/`right`, floats, or `text-align: left` when the layout must mirror.
- Assuming every property has mature logical longhands; `overflow-block`/`overflow-inline` are still limited.

#### LAY.01.09

**What it is.** Overflow interaction with flow is the relationship between content's intrinsic/min-content size, automatic minimum sizes on flex/grid items, flexible grid tracks, overflow values, and line-breaking properties such as `overflow-wrap`. It explains why a long unbreakable token can prevent a flex/grid item from shrinking or force a whole grid column wider.

**Why it matters.** This is one of the most common responsive layout bugs. Flex/grid items default to automatic minimum sizes that can be content-based, so "make it shrink" requires resetting the correct axis and allowing text to wrap. In 2027, `overflow-wrap: anywhere` is Baseline widely available since 2021-04-02 and is the preferred value for these cases; `break-word` does not contribute its wrap opportunities to min-content sizing, and `word-break: break-word` is deprecated.

**What it does.**

| Cause | Default effect | Fix | Notes |
|---|---|---|---|
| Row flex item with `min-width: auto` | Content-based minimum prevents shrinking below min-content | `min-width: 0` on the item | Column flex needs `min-height: 0` instead. |
| Grid item automatic minimum in relevant axis | Content-based minimum contributes to track sizing | `min-width: 0` / `min-height: 0` on the item | Axis depends on writing mode/grid axis. |
| Flexible grid track `1fr` | Equivalent to `minmax(auto, 1fr)`; content can force it wider | `minmax(0, 1fr)` on the track | Pair with item minimum resets and wrapping. |
| Long unbreakable token | Min-content width equals token width | `overflow-wrap: anywhere` on wrapping text | Does not override `white-space: nowrap` or shrink replaced content. |
| Legacy `overflow-wrap: break-word` | Breaks overflowing line but wrap points are not counted in min-content | Prefer `overflow-wrap: anywhere` | `word-wrap` is a legacy alias; `word-break: break-word` is deprecated and maps to `word-break: normal` plus `overflow-wrap: anywhere`. |
| Scrollable `overflow` on a flex/grid item | Creates a scroll container; automatic minimum can become zero | Explicit `min-width`/`min-height: 0` is usually cleaner | `overflow: clip` is non-scrollable and does not zero the automatic minimum. |

**How it works.** CSS Sizing 3 defines automatic minimum sizes; Flexbox 1 §4.5 and Grid 1 §6.6 make them content-based in the relevant axis under non-scrollable overflow. Setting the relevant minimum to `0` allows the item to shrink, but the content still needs a way to fit: wrapping (`overflow-wrap: anywhere`), `minmax(0, 1fr)` tracks, and size limits for replaced elements. `overflow-wrap: anywhere` allows breaking an otherwise unbreakable string only when needed, and its soft wrap opportunities are considered when calculating min-content intrinsic sizes — unlike `break-word`.

```css
.grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 20rem;
  gap: 1rem;
}

.grid > * {
  min-width: 0; /* allow grid items to shrink in the inline axis */
}

.row {
  display: flex;
}

.row > .grow {
  flex: 1;
  min-width: 0; /* horizontal main axis */
}

.column {
  display: flex;
  flex-direction: column;
}

.column > .grow {
  flex: 1;
  min-height: 0; /* vertical main axis */
}

.message {
  overflow-wrap: anywhere; /* long URLs/tokens wrap and count in min-content */
}

.media {
  max-width: 100%; /* replaced content still needs explicit sizing */
  height: auto;
}
```

**How it helps.** It diagnoses grid blowouts and "flex item won't shrink" bugs by pointing to the exact controlling minimum and axis. It avoids hiding the problem with `overflow: hidden` clipping and shows why `overflow-wrap: anywhere` is more effective than `break-word` in flex/grid min-content calculations.

**Common pitfalls.**
- Using only `min-width: 0` on column flex items; the vertical main axis needs `min-height: 0`.
- Leaving a grid track as bare `1fr` and expecting it to shrink below content.
- Using `overflow-wrap: break-word` and expecting min-content sizing to account for the break opportunities.
- Expecting `overflow-wrap` to override `white-space: nowrap` or to resize replaced elements automatically.
- Setting `min-width: 0` without allowing wrapping/overflow handling, causing content to overlap or overflow the shrunken item.

#### LAY.01.10

**What it is.** The sizing rules for `height: auto`, percentage heights/min-heights, definite versus indefinite containing blocks, viewport units (`vh`, `svh`, `lvh`, `dvh`), `aspect-ratio`, and free-space distribution in flex/grid layouts.

**Why it matters.** Full-height panels often collapse because a percentage-height child cannot resolve against an auto-height parent. In 2027, viewport-unit variants `dvh`/`svh`/`lvh` are Baseline widely available since 2025-06-05; `100svh` gives a stable small-viewport height, `100dvh` tracks the dynamic viewport, and `100lvh` matches the large viewport. Keep `100vh` as a fallback, but do not rely on `height: 100%` chains when a flex/grid layout with free-space distribution achieves the same result.

**What it does.**

| Declaration | Resolves against | If containing block height is indefinite |
|---|---|---|
| `height: 100%` (in-flow, non-abspos) | Containing block height | Treated as `auto` (CSS 2.2 §10.5). |
| `min-height: 100%` | Containing block height | Treated as `0` (CSS 2.2 §10.7). |
| `max-height: 100%` | Containing block height | Treated as `none` (CSS 2.2 §10.7). |
| `height: 100vh` / `100svh` / `100dvh` / `100lvh` | Viewport | Definite viewport-relative size. |
| `aspect-ratio` | A definite axis or layout-provided definite size | Needs at least one definite axis; content constraints can enlarge the box. |
| `grid-template-rows: 1fr` | Available grid free space | Only fills available height when the container has height/min-height leaving free space; bare `1fr` is `minmax(auto, 1fr)`. |

**How it works.** `min-height` on an auto-height block does not make the block's height definite for ordinary percentage-height descendants. Likewise, `min-height: 100%` on a child of an auto-height parent resolves to `0`. For full-height panels, give the container a viewport-relative minimum height and let flex/grid distribute the remaining space; this avoids fragile `height: 100%` ancestor chains. For grid rows that must shrink as well as grow, use `minmax(0, 1fr)` where needed.

```css
/* Flex column: fills viewport; main grows into leftover space */
.page {
  min-height: 100vh;   /* fallback */
  min-height: 100svh;  /* stable small viewport; use 100dvh for dynamic viewport */
  display: flex;
  flex-direction: column;
}

.page > main {
  flex: 1;
}

/* Grid alternative */
.page-grid {
  min-height: 100svh;
  display: grid;
  grid-template-rows: auto 1fr auto;
}

/* Preferred ratio needs a definite axis in practice */
.thumb {
  width: 100%;
  aspect-ratio: 16 / 9;
  object-fit: cover;
}
```

On mobile, `100vh` has historically matched the large viewport, which can extend behind collapsible browser UI. `svh` uses the small viewport (browser UI expanded), `lvh` the large viewport, and `dvh` the current dynamic viewport; `dvh` can change layout as browser UI shows/hides, while `svh` avoids that shift.

**How it helps.** It explains why a full-height panel collapses to content and how to fix it without fragile percentage chains. It gives a modern, widely supported viewport-unit approach and clarifies when `aspect-ratio` or grid `1fr` works versus when they need a definite axis or free space.

**Common pitfalls.**
- Treating `min-height` on the parent as enough to make child `height: 100%` resolve.
- Using `min-height: 100%` on a child of an auto-height parent, where it resolves to `0`.
- Expecting `grid-template-rows: 1fr` to fill viewport height in a content-sized grid container.
- Relying on `100vh` alone for mobile full-height layouts.
- Using `aspect-ratio` with no definite axis, or expecting it to prevent tall content from enlarging the box.

#### LAY.01.11

**What it is.** A systematic method for diagnosing layout bugs by isolating one property or constraint at a time: visualize boxes without changing layout, inspect computed values, and check parent constraints rather than rewriting the whole layout.

**Why it matters.** Most layout bugs are interactions between a property and its context — an ancestor scroll container, an automatic minimum size, an indefinite height, or a blockified `display`. Checking those constraints is faster and safer than rewriting a grid or flex layout that is basically correct.

**What it does.** A practical checklist:

| Step | Check | Why |
|---|---|---|
| 1 | Toggle an `outline` on elements | Outlines do not affect layout, unlike borders. |
| 2 | Inspect computed `display`, `position`, `overflow`, `min-width`/`min-height`, `writing-mode`, `direction` | Computed values reveal blockification and inherited/resolved state. |
| 3 | Check parent constraints | `overflow: hidden` creates a scroll container and clips; `overflow: clip` clips without creating a scroll container; fixed heights/min-heights and grid/flex tracks can control child sizing. |
| 4 | Check automatic minimum sizes and definite-height availability | Flex/grid items may refuse to shrink or percentage heights may fail to resolve. |
| 5 | Reduce and toggle one property at a time | Confirms the single controlling rule; avoids accidental redesigns. |

```css
/* Debug outline: does not affect layout */
* {
  outline: 1px solid rgb(255 0 0 / 0.35);
}
```

**How it works.** Computed `display` can differ from authored `display`: flex/grid items, floated boxes, absolutely positioned boxes, and the root element can be blockified. `display: contents` elements generate no box, while `hidden="until-found"` elements still generate a box via `content-visibility: hidden`. An ancestor with `overflow: hidden` becomes the nearest scroll container for descendants, so `position: sticky` descendants may appear not to stick to the viewport, and focus rings/tooltips/shadows can be clipped. `overflow: clip` clips without creating that scroll container. Inspecting the parent constraint often reveals the real bug without changing child layout rules.

**How it helps.** It turns a vague "layout is broken" problem into a specific property/constraint diagnosis: a parent `overflow: hidden`, a missing `min-width: 0`, an indefinite height, or a blockified `display`. It prevents unnecessary grid rewrites and documents why a one-line fix (such as `display: flow-root` or `overflow: clip`) solves the actual cause.

**Common pitfalls.**
- Rewriting a child grid/flex layout when the controlling constraint is on an ancestor.
- Trusting authored CSS over computed/used values; blockification and inheritance may surprise you.
- Using a border as a debug outline when layout must not change; use `outline`.
- Using `overflow: hidden` as a quick fix without accounting for clipping, scroll-container behavior, or sticky positioning.
- Overlooking min-content/automatic minimum sizes and definite-height requirements.

#### Authoritative sources for this subsection

- CSS 2.2 — Visual formatting model: https://www.w3.org/TR/CSS22/visuren.html
- CSS 2.2 — Visual formatting model details: https://www.w3.org/TR/CSS22/visudet.html
- CSS Display Module Level 3: https://www.w3.org/TR/css-display-3/
- CSS Display Module Level 3 (Editor's Draft): https://drafts.csswg.org/css-display/
- CSS Flexible Box Layout Module Level 1: https://www.w3.org/TR/css-flexbox-1/
- CSS Grid Layout Module Level 1: https://www.w3.org/TR/css-grid-1/
- CSS Overflow Module Level 3: https://www.w3.org/TR/css-overflow-3/
- CSS Overflow Module Level 3 (Editor's Draft): https://drafts.csswg.org/css-overflow-3/
- CSS Box Sizing Module Level 3: https://www.w3.org/TR/css-sizing-3/
- CSS Box Sizing Module Level 3 (Editor's Draft): https://drafts.csswg.org/css-sizing-3/
- CSS Text Module Level 4: https://www.w3.org/TR/css-text-4/
- CSS Text Module Level 4 (Editor's Draft): https://drafts.csswg.org/css-text-4/
- CSS Writing Modes Module Level 4: https://www.w3.org/TR/css-writing-modes-4/
- CSS Logical Properties and Values Level 1: https://www.w3.org/TR/css-logical-1/
- CSS Inline Layout Module Level 3: https://www.w3.org/TR/css-inline-3/
- WHATWG HTML — `hidden` attribute: https://html.spec.whatwg.org/multipage/interaction.html#the-hidden-attribute
- MDN — `display`: https://developer.mozilla.org/en-US/docs/Web/CSS/display
- MDN — `overflow-wrap`: https://developer.mozilla.org/en-US/docs/Web/CSS/overflow-wrap
- MDN — `writing-mode`: https://developer.mozilla.org/en-US/docs/Web/CSS/writing-mode
- MDN — `direction`: https://developer.mozilla.org/en-US/docs/Web/CSS/direction
- MDN — HTML `hidden` global attribute: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Global_attributes/hidden
- Baseline — `hidden-until-found`: https://webstatus.dev/features/hidden-until-found
- Baseline — `display-contents`: https://webstatus.dev/features/display-contents
- Baseline — `overflow-clip`: https://webstatus.dev/features/overflow-clip
- Baseline — `logical-properties`: https://webstatus.dev/features/logical-properties
- Baseline — `viewport-unit-variants`: https://webstatus.dev/features/viewport-unit-variants
- Can I use — viewport unit variants: https://caniuse.com/viewport-unit-variants
- web.dev — Web Platform 12 2025 Baseline update: https://web.dev/blog/web-platform-12-2025
