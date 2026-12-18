# D04 · CSS layout & responsive — 8 sections · 90 concepts

> Owner of responsive mechanics. Other domains reference these sections.
> IDs are stable; never renumber.

## §1 Normal flow, display, formatting contexts — 11

### Concepts

1. `LAY.01.01` — **Normal flow** `[P0]`
2. `LAY.01.02` — **display values** `[P0]`
3. `LAY.01.03` — **Block formatting context** `[P1]`
4. `LAY.01.04` — **Inline formatting context** `[P1]`
5. `LAY.01.05` — **display: contents** `[P2]`
6. `LAY.01.06` — **Anonymous boxes** `[P2]`
7. `LAY.01.07` — **Writing modes** `[P2]`
8. `LAY.01.08` — **Flow-relative spacing** `[P0]`
9. `LAY.01.09` — **Overflow interaction with flow** `[P1]`
10. `LAY.01.10` — **Height: auto and percentage** `[P1]`
11. `LAY.01.11` — **Layout debugging** `[P0]`

### Quick Reference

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

> **Scope.** Covers `LAY.01.01`–`LAY.01.11`: normal flow, `display` values, block and inline formatting contexts, `display: contents`, anonymous boxes, writing modes, flow-relative spacing, overflow interaction with flow, auto and percentage heights, and layout debugging. Each concept keeps its original ID and priority and connects the formatting model to practical layout decisions.

### How the Concepts Fit Together

1. **Normal flow** (`LAY.01.01`) is the default formatting model: in-flow boxes participate in block or inline formatting contexts, while floats and absolute or fixed positioning sit outside normal flow.
2. **`display`** (`LAY.01.02`) chooses the outer display type, which controls flow participation, and the inner display type, which controls how contents are laid out, or suppresses and replaces box generation.
3. **Block formatting contexts** (`LAY.01.03`) and **inline formatting contexts** (`LAY.01.04`) describe the two core flow patterns: block stacking with float containment and margin collapsing, and inline line layout with whitespace processing and vertical alignment.
4. **`display: contents`** (`LAY.01.05`) and **anonymous boxes** (`LAY.01.06`) explain why the box tree can differ from the DOM tree: an element can generate no box, and the browser can synthesize anonymous boxes for text runs, block-in-inline splitting, and table fixup.
5. **Writing modes** (`LAY.01.07`) and **flow-relative spacing** (`LAY.01.08`) make layout adapt to vertical writing modes and left-to-right or right-to-left direction by defining logical axes and logical properties.
6. **Overflow interaction with flow** (`LAY.01.09`) and **height: auto and percentage** (`LAY.01.10`) explain common sizing failures when min-content constraints, automatic minimum sizes, indefinite containing blocks, and missing free space collide.
7. **Layout debugging** (`LAY.01.11`) applies these models systematically: inspect computed values, check parent constraints, and fix the controlling property instead of rewriting the whole layout.

**Useful distinctions:**

- **Outer versus inner display type:** outer type controls participation in the parent's layout; inner type controls how the element's own contents are laid out.
- **Block formatting context versus independent formatting context:** a BFC is a block-layout formatting context; flex and grid items establish an independent formatting context for their contents, but they are not block-level boxes participating in a BFC.
- **BFC versus scroll container:** `display: flow-root` creates a BFC without clipping or scrolling; `overflow: hidden` creates both a scroll container and a BFC and clips overflow; `overflow: clip` clips without creating either.
- **`writing-mode` versus `direction`:** `writing-mode` controls horizontal or vertical flow and block progression; `direction` or HTML `dir` controls inline base direction. They are independent axes.
- **Flow-relative versus physical properties:** logical properties map to different physical sides depending on writing mode and direction; physical properties keep their physical side.
- **Automatic minimum versus zero minimum:** flex and grid items default to content-based automatic minimums on the relevant axis; `min-width: 0`, `min-height: 0`, and `minmax(0, 1fr)` allow shrinking where appropriate.
- **Element tree versus box tree:** `display: contents` removes the element's own box but not its DOM node; anonymous boxes exist only in the box tree and cannot be targeted with selectors.
- **`display: none` versus `hidden` versus `hidden="until-found"`:** `display: none` generates no boxes; the `hidden` attribute is a semantic HTML state normally styled as `display: none`; `hidden="until-found"` uses `content-visibility: hidden` and remains discoverable by find-in-page and fragment navigation.

---

### Concept 1 · LAY.01.01 — Normal flow [P0]

> **In one line:** Normal flow is the browser's default layout baseline, where in-flow block boxes stack along the block axis and inline boxes run into lines along the inline axis.

**What it is.** Normal flow is the default CSS layout mode in which in-flow boxes are laid out by the formatting context they belong to. Block-level boxes participate in a block formatting context and stack along the block axis; inline-level boxes participate in an inline formatting context and are arranged into line boxes along the inline axis. Relative positioning stays in normal flow, while floats and absolutely or fixed-positioned boxes are out of flow.

**Why it matters.** Normal flow is the baseline for document structure, reading order, and responsive layout. Most interfaces should be built from normal flow first and enhanced with flex, grid, or positioning only where needed. Reaching for absolute positioning to place everything discards the browser's intrinsic handling of content size, line wrapping, and source order.

**What it does.**

- Determines how boxes participate in layout and how they affect siblings; the table below summarizes common cases.
- Lets block boxes fill the available inline size unless constrained, while inline boxes wrap into lines at soft wrap opportunities.
- Keeps relative positioning in flow: an offset changes the visual position without removing the box's reserved space.

| Box or positioning | In normal flow? | Layout effect |
| --- | --- | --- |
| Static block-level box | Yes | Stacks in a block formatting context; margins can collapse with adjacent or child margins under normal rules. |
| Static inline-level box | Yes | Placed into line boxes in an inline formatting context; wraps with text. |
| Relatively positioned box | Yes | Remains in flow and preserves its space; offsets visually using `top`/`right`/`bottom`/`left` or logical insets. |
| Float | No | Removed from normal flow, but still influences line boxes and surrounding block layout. |
| Absolute or fixed positioned box | No | Removed from normal flow and positioned against its containing block; generates no flow space for siblings. |
| In-flow flex or grid item | Yes, as a child item | Participates in its container's flex or grid formatting context rather than the parent block or inline formatting context. |

**How it works.** A block container lays out block-level children in a block formatting context and inline-level content in an inline formatting context. Block boxes in normal flow generally fill the available inline size of their containing block unless constrained; inline boxes flow into line boxes and wrap at soft wrap opportunities. Vertical margins of adjacent block boxes in normal flow can collapse, which is why spacing sometimes appears smaller than the sum of two margins. Relative positioning computes an offset from the box's normal-flow position without changing the layout space reserved for it.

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

**How it helps (Real-world use).**

- Article and documentation pages use normal flow with a capped `max-width` and auto inline margins so paragraphs stay readable and wrap naturally on every screen.
- Forms and content stacks space sections with normal block flow and margin rules, avoiding absolute positioning for each field.
- Badges and small labels use relative positioning to nudge a few pixels without giving up the space they reserve in the layout.

**Common pitfalls.**

- **Wrong:** use absolute positioning to place every region → **Why it breaks:** boxes leave normal flow, so content-driven sizing, wrapping, and source order become fragile or overlap → **Right fix:** build the page in normal flow first and reserve positioning for small visual offsets or overlays that truly need it.
- **Wrong:** treat a relatively positioned box as out of flow → **Why it breaks:** its original space is still reserved, so siblings do not move and the offset can overlap nearby content → **Right fix:** remember that relative positioning only shifts the box visually; use margins, `gap`, or flow changes when siblings must move.
- **Wrong:** expect a normal-flow block box to shrink-wrap its content → **Why it breaks:** block-level boxes usually fill the available inline size unless sized or placed in another formatting context → **Right fix:** set an explicit inline size, use a flex or grid container, or use `width: fit-content` when shrink-wrapping is intended.

---

### Concept 2 · LAY.01.02 — display values [P0]

> **In one line:** The `display` property chooses whether an element gets a box, how that box participates in its parent's layout, and how its own contents are laid out.

**What it is.** In CSS Display 3, most `display` values have two parts: an **outer display type** (`block` or `inline`) describing how the principal box participates in its parent's layout, and an **inner display type** (`flow`, `flow-root`, `table`, `flex`, `grid`, or `ruby`) describing the formatting context used for its contents. `none` suppresses box generation, and `contents` omits the element's own box while retaining its children's boxes and pseudo-elements.

**Why it matters.** `display` controls whether a box stacks as a block, participates inline, establishes a block formatting context for its contents, or becomes a flex or grid container. Getting the value wrong leads to incorrect assumptions about shrinking, float containment, alignment, and accessibility. Two-value syntax such as `inline flow-root` makes the outer and inner roles explicit, while `inline-block` remains a valid legacy equivalent.

**What it does.**

| `display` value | Equivalent or role | Outer and inner behavior |
| --- | --- | --- |
| `block` | `block flow` | Block-level box; contents participate in normal flow. |
| `inline` | `inline flow` | Inline-level box; contents participate in inline layout. |
| `inline-block` | `inline flow-root` | Inline-level block container that establishes a BFC for its contents. |
| `flow-root` | `block flow-root` | Block-level block container that always establishes a BFC. |
| `flex` or `inline-flex` | `block flex` or `inline flex` | Flex container with a flex formatting context for children. |
| `grid` or `inline-grid` | `block grid` or `inline grid` | Grid container with a grid formatting context for children. |
| `none` | Not applicable | Element and descendants generate no boxes or text sequences. |
| `contents` | Not applicable | Element generates no principal box; children and pseudo-elements generate boxes as if replacing the element in the box tree. Special rules apply to replaced elements and form controls. |
| `table` and table-internal values | Table formatting roles | Table formatting structures and table fixup rules. |

**How it works.** The `display` property acts on the box tree generated from the DOM. Flex and grid items, floated boxes, and absolutely positioned boxes have their outer display type **blockified**, so the computed `display` value can differ from the authored value. Anonymous boxes may also be generated around text runs or mixed content. For hiding content, `display: none` removes the element and its descendants from rendering and the accessibility tree. The HTML `hidden` attribute carries semantic meaning, and user agents normally style `[hidden]` as `display: none`, but author CSS with higher specificity can override it. `hidden="until-found"` uses `content-visibility: hidden` rather than `display: none`, allows find-in-page and fragment navigation to reveal the content, and fires `beforematch` before revealing.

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

**How it helps (Real-world use).**

- A toolbar uses `display: flex` to align buttons and controls with `gap`, while a text badge uses `inline flow-root` or `inline-block` to accept padding without turning into a full-width block.
- A media card wrapper uses `display: flow-root` to contain floated images or labels without adding clipping or accidentally creating a scroll container.
- An expandable FAQ or details region can use the semantic `hidden` state and, where supported, `hidden="until-found"` so search and fragment links can reveal hidden content.

**Common pitfalls.**

- **Wrong:** treat `display` as only "which formatting context applies" → **Why it breaks:** it also controls outer flow participation and whether a box is generated at all → **Right fix:** reason about outer display type, inner display type, and box generation separately before choosing a value.
- **Wrong:** use `overflow: hidden` only to contain floats → **Why it breaks:** it also clips overflow and creates a scroll container, which can trap sticky positioning or hide focus rings → **Right fix:** use `display: flow-root` for containment without clipping or scrolling.
- **Wrong:** use `display: none` when the semantic HTML `hidden` state is wanted, or assume `[hidden]` always wins over author CSS → **Why it breaks:** semantics and styling can diverge, and a later `display: flex` or `display: grid` rule can override the user agent's `[hidden]` style → **Right fix:** use the `hidden` attribute for its semantic meaning and ensure any author display rules respect `[hidden]`, or use `display: none` when the element should truly be removed from rendering.
- **Wrong:** confuse the authored `display` with the computed `display` → **Why it breaks:** flex and grid items, floated boxes, and absolutely positioned boxes can be blockified, so computed values differ from what was written → **Right fix:** inspect computed styles when debugging layout and remember that the box's actual participation may differ from the authored keyword.

**2027 / Browser note.** `display: flow-root` has been Baseline Widely available since July 2022, and two-value `display` syntax such as `inline flow-root` is Baseline newly available since January 2026; `inline-block` remains valid as the legacy precomposed equivalent. `hidden="until-found"` uses `content-visibility: hidden` and had reached Chrome and Edge 102+, Firefox 148+, and Safari 26.2+ in late 2025, but the feature is not yet Baseline Widely available; older browsers fall back to `display: none`. Because the reveal behavior requires layout containment, combining it with `display: none`, `display: contents`, or `display: inline` can prevent proper reveal.

---

### Concept 3 · LAY.01.03 — Block formatting context [P1]

> **In one line:** A block formatting context is an independent block-layout environment that contains floats and stops margins from collapsing between its root and its in-flow children.

**What it is.** A block formatting context is a formatting context in which block-level boxes are laid out according to block layout rules, including rules for floats, clearance, and margin collapsing. A box that establishes a BFC creates an independent block-layout context for its contents. `display: flow-root` is the clean, explicit way to create one without clipping or adding scroll behavior.

**Why it matters.** BFCs solve common containment problems: a floated child no longer escapes its parent, and margins of the BFC root do not collapse with those of its in-flow children. `overflow: hidden`, `auto`, and `scroll` also create a BFC on block boxes, but they clip content or introduce scrolling and can cause side effects such as capturing sticky positioning or hiding shadows and focus rings. Knowing which triggers create a true BFC, and which create only an independent context for children, prevents overusing overflow as a layout cure.

**What it does.**

- Contains floats placed inside the BFC so they contribute to the root's height.
- Prevents margin collapsing between the BFC root and its in-flow children.
- Establishes an independent layout context for children without making the root a scroll container unless the trigger itself is scrollable overflow.
- Does not prevent all margin collapsing elsewhere: the root's own outer margins still follow normal margin-collapsing rules with adjacent boxes.

| Trigger | Creates a BFC or independent context? | Notes |
| --- | --- | --- |
| `display: flow-root` | Yes, always a BFC | Preferred clean containment; no clipping and no scroll container. |
| `inline-block` or `inline flow-root` | Yes, BFC for contents | Inline-level block container. |
| `overflow: hidden`, `auto`, or `scroll` on a block box | Yes, independent formatting context | The box also becomes a scroll container and clips overflow; `hidden` is still programmatically scrollable. |
| `overflow: visible` | No | Default overflow behavior. |
| `overflow: clip` | No | Clips without creating a BFC or scroll container; combine with `display: flow-root` if both effects are needed. If one axis is scrollable, `visible` on the other computes to `auto`. |
| Root element | Yes | Establishes the root formatting context. |
| Floats | Yes | Floats create BFCs for their contents. |
| Absolutely or fixed positioned boxes | Yes | Out-of-flow boxes establish BFCs or independent contexts. |
| Table cells and table captions | Yes | Table formatting contexts. |
| Flex and grid items | Independent formatting context for contents, not a BFC participant | Flex items are flex-level boxes and grid items are grid-level boxes; they participate in their container's flex or grid formatting context, not a BFC. |

**How it works.** A BFC establishes new rules for float containment and margin collapsing inside its boundary, while the box itself still participates in its parent's layout according to its own display and positioning. `display: flow-root` generates a block container that always creates a BFC, so floats are contained and child margins do not collapse through it. Scrollable overflow values create a scroll container and an independent formatting context, which is why they also contain floats; however, that extra scroll-container behavior is often unwanted. Flex and grid items contain their children and do not collapse margins with them, but they do so as flex-level or grid-level items, not as block-level boxes participating in a BFC.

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

**How it helps (Real-world use).**

- A media object or card with a floated thumbnail uses `display: flow-root` on its wrapper so the image is contained and the card's height includes it.
- A card with rounded corners uses `overflow: clip` to trim its inner background and image, while a separate `display: flow-root` keeps floated children contained without trapping sticky elements.
- A flex or grid item contains its children automatically, so spacing mistakes often come from margin collapsing expectations carried over from block layout rather than from missing `overflow: hidden`.

**Common pitfalls.**

- **Wrong:** claim any `overflow` value creates a BFC → **Why it breaks:** `overflow: visible` and `overflow: clip` do not create a BFC or a scroll container, so float containment and margin-collapsing behavior differ → **Right fix:** use `display: flow-root` when a BFC is needed, and use `overflow: clip` only for clipping.
- **Wrong:** use `overflow: hidden` as the default clearfix → **Why it breaks:** it clips overflow, creates a scroll container, and can break sticky positioning or hide focus rings and shadows → **Right fix:** use `display: flow-root` for float containment and reserve scrollable overflow values for intentional scroll panes.
- **Wrong:** describe flex and grid items as establishing BFCs → **Why it breaks:** they establish independent formatting contexts for their contents but are not block-level boxes participating in a BFC → **Right fix:** distinguish a true BFC from an independent formatting context when explaining layout behavior.
- **Wrong:** expect a BFC to stop every margin from collapsing everywhere → **Why it breaks:** margins outside the BFC root still collapse with adjacent boxes under normal rules → **Right fix:** use the BFC to isolate the root's descendants, and adjust outer spacing separately when adjacent margins must not collapse.

**2027 / Browser note.** `overflow: clip` has been Baseline Widely available since March 2025 and is the modern clipping tool when a scroll container is not wanted. `overflow-clip-margin` is less broadly available, so do not assume it in baseline layouts. Scrollable `overflow` values still create scroll containers as well as containing floats, which is why `display: flow-root` remains the safer default for pure BFC containment.

---

### Concept 4 · LAY.01.04 — Inline formatting context [P1]

> **In one line:** An inline formatting context lays inline-level boxes, such as text, links, icons, and images, into line boxes and controls their wrapping and vertical alignment.

**What it is.** An inline formatting context is the formatting context in which inline-level boxes, including text sequences, inline elements, inline-blocks, and inline replaced elements, are laid out into line boxes. It governs line breaking, whitespace processing, and vertical alignment of inline-level content. A line box is the horizontal or vertical strip of content created for each line of inline content along the block axis.

**Why it matters.** Much of a page's default layout is inline formatting: paragraphs, links, icons, badges, and images inside text. Understanding inline formatting explains mysterious whitespace gaps between inline-block elements, descender space under images, baseline alignment, and why `vertical-align` behaves differently from flex or grid alignment. Choosing between inline layout, block display, and flex or grid spacing becomes much easier once you know how line boxes are formed.

**What it does.**

- Places inline-level boxes into line boxes along the inline axis; line boxes stack along the block axis.
- Processes collapsible whitespace according to `white-space` rules and breaks lines at allowed wrap opportunities.
- Treats inline replaced elements and atomic inlines as indivisible units within a line.
- Applies `vertical-align` to inline-level boxes and table cells; the property aligns content relative to the parent's baseline or line box for inline-level boxes, and aligns cell contents for table cells.

| Layout context | Alignment controls |
| --- | --- |
| Inline text and inline boxes | `vertical-align` with values such as `baseline`, `middle`, `top`, `bottom`, `text-top`, `text-bottom`, or lengths |
| Table cells | `vertical-align` for vertical alignment of cell content |
| Flex items | `align-items`, `align-self`, `justify-content`, and baseline alignment |
| Grid items | `align-*`, `justify-*`, `place-*`, and baseline alignment |

**How it works.** CSS 2.2 specifies that `vertical-align` applies to inline-level and table-cell elements, not only to inline-level boxes. On flex and grid items, `vertical-align` has no effect because those items are not inline-level or table-cell boxes; use flex or grid alignment properties instead. An inline image sits on the text baseline by default, leaving room below for descenders in the line box. Making the image `display: block` removes that inline baseline gap, or `vertical-align` can shift it relative to the line box.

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

**How it helps (Real-world use).**

- Article images often use `display: block` to remove the small gap caused by baseline and descender space, while inline icons use `vertical-align: middle` to sit comfortably beside labels.
- Buttons or badges placed as inline-block siblings reveal unwanted gaps when HTML contains spaces or newlines; switching the parent to flex with `gap` makes spacing predictable.
- Table cells align their contents vertically with `vertical-align`, while flex and grid toolbars use alignment properties designed for their formatting contexts.

**Common pitfalls.**

- **Wrong:** assume `vertical-align` applies only to inline-level elements → **Why it breaks:** it also applies to table cells, so removing it from those elements removes valid cell alignment behavior → **Right fix:** use `vertical-align` for inline-level boxes and table cells, and use flex or grid alignment for flex and grid items.
- **Wrong:** try to vertically align flex or grid items with `vertical-align` → **Why it breaks:** the property has no effect on flex and grid items, so the alignment silently does nothing → **Right fix:** use `align-items`, `align-self`, or the appropriate grid alignment properties.
- **Wrong:** leave spaces or newlines between `inline-block` or inline elements and expect no gap → **Why it breaks:** whitespace in an inline formatting context is processed normally and can create a visible gap → **Right fix:** remove or control the source whitespace, set the parent to flex or grid with `gap`, or otherwise account for inline whitespace.
- **Wrong:** use `display: inline` on an element expecting block-level width and height behavior → **Why it breaks:** inline non-replaced boxes do not honor width and height like block containers → **Right fix:** use `inline-block`, `inline flow-root`, `flex`, or `grid` when the box needs block-like sizing while remaining inline-level.

---

### Concept 5 · LAY.01.05 — display: contents [P2]

> **In one line:** `display: contents` removes an element's own box so its children participate directly in the parent's layout, but it can also remove or inconsistently expose that element's accessibility semantics.

**What it is.** `display: contents` causes an element to generate no principal box while its children and pseudo-elements still generate boxes as normal, as though the element were replaced in the box tree by its contents. The element remains in the DOM tree, and selectors and inheritance still follow the DOM. On replaced elements and form controls, however, the computed value becomes `display: none`.

**Why it matters.** It can remove an otherwise unnecessary wrapper from layout so that its children participate directly in the parent's layout, for example when wrapper children need to become grid or flex items. However, accessibility support remains a caveat: CSS Display 3 warns that major browsers do not implement its semantics correctly and that it can prevent accessibility tools from accessing the element's semantics, and MDN notes that some browsers remove `display: contents` elements from the accessibility tree. The visual property is widely available, but the broader feature still has gaps for unusual elements, semantic structures, and focusable elements.

**What it does.**

| Element or situation | Result |
| --- | --- |
| Regular wrapper in block, flex, or grid layout | The wrapper's principal box is omitted; children and pseudo-elements generate boxes directly in the parent's formatting context. |
| Replaced element or form control such as `img`, `input`, `button`, or `select` | Computes to `display: none`; the element and its contents are not rendered. |
| Element with background, border, padding, or margin | No principal box is generated, so those box decorations do not render on the element. |
| Semantic wrapper such as a list or table structure | DOM semantics remain, but accessibility-tree exposure may be dropped or inconsistent depending on browser and assistive technology. |
| `::before` and `::after` pseudo-elements | Still generate boxes as normal, placed before or after the element's children in the parent's formatting context. |

**How it works.** `display: contents` operates on the box tree, not the DOM tree. CSS Display 3 states that selectors, event handling, and property inheritance based on the document tree are unaffected; the element is simply treated as replaced by its contents for box generation and layout. That makes it useful for unwrapping a layout-only element without restructuring markup, but it also means the element cannot act as a box for backgrounds, borders, padding, or margins. Its children still inherit inheritable properties through the DOM tree.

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

**How it helps (Real-world use).**

- A responsive card grid with an extra grouping wrapper can let its children become direct grid items without changing the generated HTML structure.
- A layout-only wrapper around several controls or card sections can be removed from box layout while its children and pseudo-elements keep generating boxes.
- When a wrapper is needed only for a JavaScript hook or semantic grouping, keeping the wrapper in layout is usually safer for accessibility than removing its box with `display: contents`.

**Common pitfalls.**

- **Wrong:** assume DOM semantics guarantee accessibility semantics with `display: contents` → **Why it breaks:** some browser and assistive-technology combinations drop the element from the accessibility tree, so headings, lists, tables, or landmarks can lose their semantics → **Right fix:** avoid `display: contents` on semantic wrappers when accessibility matters, or test thoroughly with real assistive technology and prefer markup changes.
- **Wrong:** apply `display: contents` to form controls or replaced elements → **Why it breaks:** it computes to `display: none`, so the control or image disappears entirely → **Right fix:** never use `display: contents` on replaced elements or form controls; style or restructure the actual element instead.
- **Wrong:** expect background, border, padding, or margin on the `display: contents` element itself to render → **Why it breaks:** the element's own principal box is not generated, so box decorations have nothing to paint on → **Right fix:** move those visual styles to the element's children or retain a real box on the wrapper.
- **Wrong:** assume inheritance breaks because the box is gone → **Why it breaks:** inheritance follows the DOM tree, so children still inherit inheritable properties from the element → **Right fix:** set inherited values on the element or its ancestors as usual and remember only box generation is skipped.

**2027 / Browser note.** The CSS property `display: contents` has been Baseline Widely available since July 2022, but the broader `display-contents` feature remains non-Baseline because replaced-element, form-control, and focusable-element cases are incomplete. Support for exposing the element's semantics in the accessibility tree is still inconsistent, so treat `display: contents` as a carefully tested visual and layout tool rather than a safe way to simplify semantic markup.

---

### Concept 6 · LAY.01.06 — Anonymous boxes [P2]

> **In one line:** Anonymous boxes are boxes the browser generates to complete the box tree when the markup does not supply a box that fits the formatting model.

**What it is.** Anonymous boxes are boxes generated by the user agent to complete the box tree when the DOM does not provide a box that fits the formatting model. They have no corresponding DOM element, cannot be targeted directly by selectors, and exist to make layout rules applicable, for example by wrapping inline content inside a block container, wrapping non-whitespace text runs in flex or grid containers, or supplying missing table structure during table fixup.

**Why it matters.** Anonymous boxes explain why the rendered box tree can contain boxes you did not write and why text nodes sometimes behave like layout items. They also prevent a common misconception: whitespace-only text between flex or grid items does not generate anonymous items or gaps. Gaps from stray whitespace are an inline-formatting-context phenomenon, not a flex or grid one.

**What it does.**

| Situation | Anonymous box behavior | Layout consequence |
| --- | --- | --- |
| Block container with mixed block and inline children | Anonymous block boxes wrap contiguous inline runs | Inline content is laid out in anonymous block containers between block siblings. |
| Non-whitespace text sequence directly inside a flex container | Wrapped in an anonymous block container flex item | The text behaves as a flex item that can be flexed and aligned. |
| Whitespace-only text sequence directly inside a flex container | Not rendered, as if its text nodes were `display: none` | No anonymous flex item and no gap are created. |
| Non-whitespace text sequence directly inside a grid container | Wrapped in an anonymous grid item | The text occupies a grid item or grid area. |
| Whitespace-only text sequence directly inside a grid container | Not rendered, as if `display: none` | No anonymous grid item and no gap are created. |
| Table fixup | Missing anonymous table, row, or cell boxes are generated | Malformed table structures are completed according to table layout rules. |
| Whitespace between inline-block or inline siblings | Not an anonymous box; normal inline whitespace processing applies | A visible gap can appear depending on `white-space` and font size. |

**How it works.** Direct text in a flex or grid container is treated differently depending on whether the text sequence contains non-whitespace characters. In the first example below, the newline and spaces between the spans form a whitespace-only text sequence, so it is not rendered as an anonymous item and creates no gap. Spacing therefore comes from `gap` or margins. By contrast, non-whitespace text becomes an anonymous flex or grid item. In an inline formatting context, whitespace between inline-level boxes is processed normally and can create a visible gap. Anonymous boxes inherit inheritable properties from their enclosing non-anonymous box; non-inherited properties take initial values unless the formatting model says otherwise. Because they have no DOM node, they cannot be selected or styled directly.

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

```html
<div class="flex">Hello <span>A</span></div>
<!-- "Hello" becomes an anonymous flex item -->
```

```html
<p>
  <span class="inline-block">A</span>
  <span class="inline-block">B</span>
</p>
```

**How it helps (Real-world use).**

- Flex and grid layouts with markup indentation between items do not create extra gap items from whitespace, so developers can rely on `gap` without stripping newlines from every template.
- Mixed content such as text beside a block element gets anonymous block wrappers so the inline text still lays out in readable lines between block siblings.
- Malformed or scripted table markup is repaired with anonymous table, row, and cell boxes so the browser can apply table layout instead of dropping the structure entirely.

**Common pitfalls.**

- **Wrong:** expect all text nodes between flex items to become anonymous items → **Why it breaks:** whitespace-only text sequences are not rendered and do not create items or gaps in flex and grid containers → **Right fix:** use `gap` or intentional margins for spacing and reserve anonymous-item reasoning for non-whitespace text sequences.
- **Wrong:** blame a flex container for gaps caused by whitespace between inline-block or inline elements → **Why it breaks:** those gaps come from normal inline whitespace processing in an inline formatting context, not from flex layout → **Right fix:** switch the parent to flex or grid with `gap`, remove the whitespace, or control it with `white-space`.
- **Wrong:** try to target an anonymous box with a CSS selector → **Why it breaks:** anonymous boxes have no DOM element, so no selector can match them directly → **Right fix:** style the real parent or child elements, or adjust the markup and formatting context instead.
- **Wrong:** overlook anonymous boxes when debugging generated layout structure → **Why it breaks:** direct text runs, block-in-inline splitting, and table fixup can create boxes that do not correspond to any element, making spacing or sizing look unexplained → **Right fix:** inspect the rendered box tree and check whether direct text or malformed structure is generating anonymous boxes.

---

### Concept 7 · LAY.01.07 — Writing modes [P2]

> **In one line:** Writing modes define whether text lines flow horizontally or vertically and which direction blocks progress, while direction separately defines left-to-right or right-to-left inline order.

**What it is.** Writing modes are a pair of independent controls in CSS. `writing-mode` determines whether lines flow horizontally or vertically and which direction blocks progress: `horizontal-tb` is the default, while `vertical-rl`, `vertical-lr`, and the less broadly supported `sideways-rl` and `sideways-lr` are the other values. `direction`, or preferably the HTML `dir` attribute, determines inline base direction and bidirectional ordering, left-to-right or right-to-left, within the current writing mode.

**Why it matters.** Vertical typography and right-to-left interfaces solve different problems and use different controls. Using `writing-mode: vertical-rl` while expecting right-to-left text produces rotated or vertical text, not a right-to-left paragraph. Conversely, `direction: rtl` does not make text vertical. Logical properties depend on both writing mode and direction, so getting the model right is essential for internationalized layouts.

**What it does.**

| Property or attribute | Controls | Values and notes |
| --- | --- | --- |
| `writing-mode` | Block flow direction and line orientation | `horizontal-tb`, `vertical-rl`, `vertical-lr`, `sideways-rl`, `sideways-lr` |
| `direction` or HTML `dir` | Inline base direction and bidirectional ordering | `ltr`, `rtl`; the HTML `dir` attribute also supports `auto` |
| Logical axes | Mapping of inline and block start and end | Determined by the combination of writing mode and direction, not by writing mode alone |

| Writing mode | Line orientation | Default block progression | Notes |
| --- | --- | --- | --- |
| `horizontal-tb` | Horizontal | Top to bottom | Default for Latin and most web content. |
| `vertical-rl` | Vertical | Right to left | Columns and blocks progress right to left; the inline axis runs top to bottom. |
| `vertical-lr` | Vertical | Left to right | Columns and blocks progress left to right. |
| `sideways-rl` or `sideways-lr` | Sideways | Right to left or left to right | Useful for sideways text; weaker browser support. |

**How it works.** `writing-mode` swaps which physical axis is the inline axis and which is the block axis, and changes block progression. For example, with `writing-mode: vertical-rl`, the inline axis is vertical, blocks progress right to left, and a logical inline-start margin maps to the physical top side. `direction` sets the inline base direction and bidirectional ordering within that writing mode: horizontal left-to-right or right-to-left text runs across the page, while in vertical writing modes it determines whether the inline base direction is top-to-bottom or bottom-to-top. Logical properties resolve against both controls.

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

**How it helps (Real-world use).**

- Arabic and Hebrew interfaces use `dir="rtl"` or `direction: rtl` so paragraphs, navigation, and inline icons mirror correctly without rotating text.
- Vertical navigation, labels, or editorial layouts use `writing-mode: vertical-rl` or `vertical-lr` and pair it with logical spacing so the component follows the new axes.
- One logical-property component can serve horizontal left-to-right, horizontal right-to-left, and vertical writing modes without separate physical overrides for each case.

**Common pitfalls.**

- **Wrong:** treat right-to-left text as a writing mode or use `writing-mode: vertical-rl` to make text right-to-left → **Why it breaks:** `writing-mode` changes line orientation and block progression, not the left-to-right or right-to-left base direction, so the text becomes vertical instead of right-aligned in normal rows → **Right fix:** set the page or component direction with HTML `dir="rtl"` or `direction: rtl`.
- **Wrong:** use `writing-mode` instead of `direction` or `dir` for right-to-left alignment and bidirectional ordering → **Why it breaks:** inline ordering and logical inline sides depend on the base direction control, not on a vertical block flow axis → **Right fix:** keep `writing-mode` for horizontal or vertical flow and use `direction` or `dir` for left-to-right or right-to-left behavior.
- **Wrong:** rely on `sideways-rl` or `sideways-lr` without checking support → **Why it breaks:** these values have weaker browser support and can fail on otherwise healthy user agents → **Right fix:** prefer `vertical-rl` or `vertical-lr` when they meet the typographic need, and verify support before depending on sideways values.
- **Wrong:** hard-code physical `left`, `right`, `top`, and `bottom` values in a component that must support multiple writing modes → **Why it breaks:** physical sides do not follow writing mode or direction changes, so spacing and placement break when either axis changes → **Right fix:** use logical properties and keep DOM order meaningful for keyboard and screen-reader users.

**2027 / Browser note.** `writing-mode` has been Baseline Widely available since September 2019; `horizontal-tb`, `vertical-rl`, and `vertical-lr` are well supported, while `sideways-rl` and `sideways-lr` remain Baseline Low. HTML `dir` is the preferred way to set document text direction, and it supports `auto` for direction detection. Logical properties and layout axes still resolve against both writing mode and direction, so test right-to-left and vertical writing modes separately.

---

### Concept 8 · LAY.01.08 — Flow-relative spacing [P0]

> **In one line:** Flow-relative, or logical, properties express spacing, borders, positioning, and sizing in terms of inline and block axes so one layout adapts to writing mode and direction.

**What it is.** Flow-relative properties express spacing, borders, positioning, and sizing in terms of the inline and block axes and their start and end edges instead of the physical top, right, bottom, and left sides. They resolve against both the current `writing-mode` and `direction`. Logical sizing properties such as `inline-size` and `block-size` similarly map width and height according to writing mode.

**Why it matters.** One logical-property stylesheet adapts to left-to-right, right-to-left, and vertical writing modes without separate physical overrides. Logical properties have been Baseline Widely available since March 2024, and physical properties remain valid and are not deprecated. Logical `overflow-block` and `overflow-inline` properties are still limited, so full logical coverage should not be assumed.

**What it does.**

| Logical property | `horizontal-tb`, LTR | `horizontal-tb`, RTL | `vertical-rl` |
| --- | --- | --- | --- |
| `margin-inline-start` | `left` | `right` | `top` |
| `margin-inline-end` | `right` | `left` | `bottom` |
| `margin-block-start` | `top` | `top` | `right` |
| `margin-block-end` | `bottom` | `bottom` | `left` |
| `padding-inline-start` | `left` | `right` | `top` |
| `inset-inline-start` | `left` | `right` | `top` |

- Shorthand logical properties include `margin-inline`, `margin-block`, `padding-inline`, `padding-block`, `border-inline`, and `border-block`.
- Logical border-corner properties and `text-align: start` or `end` also follow the flow-relative model.
- `inset-inline-start` and `inset-block-start` apply only to positioned elements, not to `position: static` normal-flow boxes.

**How it works.** Logical-to-physical resolution is computed from the element's writing mode and direction, then inherited through layout. Physical properties keep their physical side regardless of writing mode. `inset-*` properties apply only to positioned elements, not to `position: static` normal-flow boxes, so ordinary spacing should use margins, padding, `gap`, or flex and grid alignment. For icons and labels in normal flow, a logical margin is usually the correct tool; `inset-inline-start` is only for positioned boxes.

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

**How it helps (Real-world use).**

- A card component with `padding-inline`, `margin-inline: auto`, and `border-inline-start` mirrors its spacing and accent border automatically in right-to-left pages.
- An icon placed before a label uses `margin-inline-end` or a flex `gap`, so the icon moves to the correct side when direction or writing mode changes.
- A positioned badge uses `inset-inline-start` and `inset-block-start`, keeping its offset tied to the flow axes instead of the physical left and top edges.

**Common pitfalls.**

- **Wrong:** use only inline-axis logical properties and forget the block axis → **Why it breaks:** vertical spacing, block borders, and block-axis offsets still depend on physical top and bottom values and fail in vertical writing modes → **Right fix:** apply logical properties on both axes, such as `padding-inline` with `padding-block` and `margin-inline-start` with `margin-block-start`.
- **Wrong:** apply `inset-inline-start` to a `position: static` element and expect spacing → **Why it breaks:** inset properties have no effect on normal-flow static boxes, so the expected spacing never appears → **Right fix:** use margins, padding, `gap`, or flex and grid alignment for normal-flow spacing, and reserve inset properties for positioned boxes.
- **Wrong:** hard-code physical `left`, `right`, `float`, or `text-align: left` when the layout must mirror → **Why it breaks:** physical declarations stay on the physical side when direction or writing mode changes, producing wrong-side icons, borders, and alignment → **Right fix:** use logical spacing, logical borders, flow-relative alignment values such as `start` and `end`, and let flex or grid axes follow the writing mode.
- **Wrong:** assume every property has a mature logical longhand → **Why it breaks:** `overflow-block` and `overflow-inline` are still limited, so relying on them broadly can produce inconsistent results → **Right fix:** verify support before using less mature logical longhands and keep a physically compatible fallback where necessary.

**2027 / Browser note.** Logical properties have been Baseline Widely available since March 2024, and physical properties remain valid rather than deprecated. `overflow-block` and `overflow-inline` are still Baseline Low, so avoid assuming full logical coverage for overflow. Logical properties also respond to vertical writing modes, not only to right-to-left text, so test both axes when a component is expected to adapt.

---

### Concept 9 · LAY.01.09 — Overflow interaction with flow [P1]

> **In one line:** Automatic minimum sizes, min-content width, flexible tracks, and wrapping rules decide whether content can shrink inside a flex or grid layout or instead forces overflow.

**What it is.** Overflow interaction with flow is the relationship between content's intrinsic or min-content size, automatic minimum sizes on flex and grid items, flexible grid tracks, overflow values, and line-breaking properties such as `overflow-wrap`. It explains why a long unbreakable token can prevent a flex or grid item from shrinking or force a whole grid column wider. The automatic minimum size is the default content-based minimum that flex and grid items use on the relevant axis when overflow is non-scrollable.

**Why it matters.** This is one of the most common responsive layout bugs. Flex and grid items default to automatic minimum sizes that can be content-based, so making an item shrink requires resetting the correct axis and allowing text to wrap. Using `overflow: hidden` to hide the result clips content instead of fixing the sizing rule, while changing the wrong axis leaves the item just as stuck.

**What it does.**

| Cause | Default effect | Fix | Notes |
| --- | --- | --- | --- |
| Row flex item with `min-width: auto` | Content-based minimum prevents shrinking below min-content | `min-width: 0` on the item | Column flex needs `min-height: 0` instead. |
| Grid item automatic minimum on the relevant axis | Content-based minimum contributes to track sizing | `min-width: 0` or `min-height: 0` on the item | Axis depends on writing mode and grid axis. |
| Flexible grid track `1fr` | Equivalent to `minmax(auto, 1fr)`; content can force it wider | `minmax(0, 1fr)` on the track | Pair with item minimum resets and wrapping. |
| Long unbreakable token | Min-content width equals token width | `overflow-wrap: anywhere` on wrapping text | Does not override `white-space: nowrap` or shrink replaced content. |
| Legacy `overflow-wrap: break-word` | Breaks an overflowing line, but wrap points are not counted in min-content | Prefer `overflow-wrap: anywhere` | `word-wrap` is a legacy alias; `word-break: break-word` is deprecated and maps to `word-break: normal` plus `overflow-wrap: anywhere`. |
| Scrollable `overflow` on a flex or grid item | Creates a scroll container; the automatic minimum can become zero | Explicit `min-width: 0` or `min-height: 0` is usually cleaner | `overflow: clip` is non-scrollable and does not zero the automatic minimum. |

**How it works.** CSS Sizing 3 defines automatic minimum sizes, and Flexbox and Grid make them content-based in the relevant axis under non-scrollable overflow. Setting the relevant minimum to `0` allows the item to shrink, but the content still needs a way to fit: wrapping with `overflow-wrap: anywhere`, `minmax(0, 1fr)` tracks, and size limits for replaced elements. `overflow-wrap: anywhere` allows breaking an otherwise unbreakable string only when needed, and its soft wrap opportunities are considered when calculating min-content intrinsic sizes, unlike `break-word`.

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
  overflow-wrap: anywhere; /* long URLs and tokens wrap and count in min-content */
}

.media {
  max-width: 100%; /* replaced content still needs explicit sizing */
  height: auto;
}
```

**How it helps (Real-world use).**

- A two-column dashboard with a flexible main column and a fixed sidebar uses `minmax(0, 1fr)` plus `min-width: 0` so a wide table or long heading cannot blow the grid past the viewport.
- Chat or notification layouts with row and column flex containers reset `min-width: 0` or `min-height: 0` on the correct axis so growing panes can actually shrink around long messages and URLs.
- Message bodies, comments, and code comments use `overflow-wrap: anywhere` so long links and tokens wrap and participate in min-content sizing instead of forcing horizontal scrolling.

**Common pitfalls.**

- **Wrong:** use only `min-width: 0` on column flex items → **Why it breaks:** the vertical main axis still has a content-based automatic minimum, so tall content prevents the item from shrinking in the block direction → **Right fix:** set `min-height: 0` on column flex items and reset the minimum for the axis that is actually constrained.
- **Wrong:** leave a grid track as bare `1fr` and expect it to shrink below its content → **Why it breaks:** `1fr` is equivalent to `minmax(auto, 1fr)`, so the track's automatic minimum can be forced wider by min-content → **Right fix:** use `minmax(0, 1fr)` on flexible tracks and pair it with `min-width: 0` on the items.
- **Wrong:** use `overflow-wrap: break-word` and expect break opportunities to count during min-content sizing → **Why it breaks:** `break-word` breaks an overflowing line but does not contribute those wrap opportunities to min-content calculations, so flex and grid tracks can still refuse to shrink → **Right fix:** use `overflow-wrap: anywhere` on wrapping text and avoid deprecated `word-break: break-word`.
- **Wrong:** set `min-width: 0` and assume all content will now fit → **Why it breaks:** the item may shrink, but text with `white-space: nowrap`, replaced content, or unbreakable content can still overflow or overlap when no wrapping or overflow handling exists → **Right fix:** allow wrapping, constrain replaced elements with `max-width: 100%`, and choose intentional scrolling or clipping only where the design requires it.

**2027 / Browser note.** `overflow-wrap: anywhere` has been Baseline Widely available since April 2021 and is the preferred value for wrapping long tokens in shrinkable flex and grid items; `break-word` does not contribute its wrap opportunities to min-content sizing, and `word-break: break-word` is deprecated. Scrollable `overflow` can zero an automatic minimum by creating a scroll container, but `overflow: clip` does not, so explicit `min-width: 0` and `min-height: 0` remain the clearest fixes.

---

### Concept 10 · LAY.01.10 — Height: auto and percentage [P1]

> **In one line:** Percentage heights need a definite containing-block height, while modern viewport units and flex or grid free-space distribution offer more reliable ways to build full-height panels.

**What it is.** This concept covers the sizing rules for `height: auto`, percentage heights and min-heights, definite versus indefinite containing blocks, viewport units (`vh`, `svh`, `lvh`, and `dvh`), `aspect-ratio`, and free-space distribution in flex and grid layouts. A percentage height resolves only when the containing block has a definite height. Viewport units resolve against the viewport instead of a parent, giving a panel a definite size without a fragile chain of `height: 100%` ancestors.

**Why it matters.** Full-height panels often collapse because a percentage-height child cannot resolve against an auto-height parent. An auto-height parent's `min-height` does not by itself make the parent's height definite for ordinary percentage-height children, and `min-height: 100%` on a child of an auto-height parent can resolve to zero. Using viewport-relative minimum heights with flex or grid free-space distribution avoids those chains and produces more predictable full-height layouts.

**What it does.**

| Declaration | Resolves against | If containing block height is indefinite |
| --- | --- | --- |
| `height: 100%` on an in-flow, non-absolutely-positioned box | Containing block height | Treated as `auto`. |
| `min-height: 100%` | Containing block height | Treated as `0`. |
| `max-height: 100%` | Containing block height | Treated as `none`. |
| `height: 100vh`, `100svh`, `100dvh`, or `100lvh` | Viewport | Definite viewport-relative size. |
| `aspect-ratio` | A definite axis or layout-provided definite size | Needs at least one definite axis; content constraints can enlarge the box. |
| `grid-template-rows: 1fr` | Available grid free space | Only fills available height when the container has a height or min-height that leaves free space; bare `1fr` is `minmax(auto, 1fr)`. |

**How it works.** `min-height` on an auto-height block does not make the block's height definite for ordinary percentage-height descendants. Likewise, `min-height: 100%` on a child of an auto-height parent resolves to `0`. For full-height panels, give the container a viewport-relative minimum height and let flex or grid distribute the remaining space; this avoids fragile `height: 100%` ancestor chains. For grid rows that must shrink as well as grow, use `minmax(0, 1fr)` where needed. On mobile, `100vh` has historically matched the large viewport, which can extend behind collapsible browser user interface; `svh` uses the small viewport, `lvh` the large viewport, and `dvh` the current dynamic viewport. `dvh` can change layout as browser controls show or hide, while `svh` avoids that shift.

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

**How it helps (Real-world use).**

- A full-height application or chat panel uses a viewport-relative minimum height on its outer container and `flex: 1` on the main region, so the panel fills the screen even when its parent has no explicit height.
- A page with header, main content, and footer uses grid rows `auto 1fr auto` alongside `min-height: 100svh`, letting the main region take leftover space without relying on percentage chains.
- A media thumbnail uses `width: 100%` with `aspect-ratio: 16 / 9` and `object-fit: cover`, giving it a definite inline axis and a predictable ratio without a fixed pixel height.

**Common pitfalls.**

- **Wrong:** treat `min-height` on an auto-height parent as enough to make a child's `height: 100%` resolve → **Why it breaks:** an auto-height parent does not provide a definite height for ordinary percentage-height children, so the child falls back to auto sizing → **Right fix:** give the container a definite or viewport-relative height or min-height and use flex or grid free-space distribution for children instead of `height: 100%` chains.
- **Wrong:** use `min-height: 100%` on a child of an auto-height parent → **Why it breaks:** the percentage minimum resolves against an indefinite containing block and is treated as zero → **Right fix:** use viewport units or a definite parent height, or let flex and grid distribute space.
- **Wrong:** expect `grid-template-rows: 1fr` or `aspect-ratio` to work without a definite axis or free space → **Why it breaks:** grid `1fr` only fills available height when the container has height or min-height leaving free space, and `aspect-ratio` needs at least one definite axis in practice while content can still enlarge the box → **Right fix:** provide a viewport-relative minimum height or a definite inline size, use `minmax(0, 1fr)` for shrinkable grid rows, and constrain media dimensions explicitly.
- **Wrong:** rely on `100vh` alone for mobile full-height layouts → **Why it breaks:** `100vh` can match the large viewport and extend behind collapsible browser controls as they appear on screen → **Right fix:** keep `100vh` as a fallback and choose `100svh`, `100dvh`, or `100lvh` according to whether the layout should stay stable or track the dynamic viewport.

**2027 / Browser note.** Viewport-unit variants `dvh`, `svh`, and `lvh` have been Baseline Widely available since June 2025. Use `100svh` for a stable small viewport, `100dvh` for the current dynamic viewport, and `100lvh` for the large viewport, while keeping `100vh` as a fallback for older browsers. `100dvh` can change layout as mobile browser controls show and hide, whereas `100svh` avoids that shift. For grid or flex children, combine viewport-relative container sizing with `minmax(0, 1fr)` and `min-height: 0` when rows or items must also shrink.

---

### Concept 11 · LAY.01.11 — Layout debugging [P0]

> **In one line:** Layout debugging means inspecting computed values and parent constraints one property at a time so you fix the controlling rule instead of rewriting the whole layout.

**What it is.** Layout debugging is a systematic method for diagnosing layout bugs by isolating one property or constraint at a time: visualizing boxes without changing layout, inspecting computed values, and checking parent constraints. It treats most layout bugs as interactions between a property and its context, such as an ancestor scroll container, an automatic minimum size, an indefinite height, or a blockified `display`.

**Why it matters.** Most layout bugs come from one property interacting with its context, not from a broken overall grid or flex layout. Checking those constraints is faster and safer than rewriting a layout that is basically correct. A small change such as `display: flow-root`, `min-width: 0`, or `overflow: clip` often solves the real cause once the controlling constraint is identified.

**What it does.**

| Step | Check | Why |
| --- | --- | --- |
| 1 | Toggle an `outline` on elements | Outlines do not affect layout, unlike borders. |
| 2 | Inspect computed `display`, `position`, `overflow`, `min-width`, `min-height`, `writing-mode`, and `direction` | Computed values reveal blockification and the inherited or resolved state. |
| 3 | Check parent constraints | `overflow: hidden` creates a scroll container and clips; `overflow: clip` clips without creating a scroll container; fixed heights, min-heights, and grid or flex tracks can control child sizing. |
| 4 | Check automatic minimum sizes and definite-height availability | Flex and grid items may refuse to shrink, or percentage heights may fail to resolve. |
| 5 | Reduce and toggle one property at a time | Confirms the single controlling rule and avoids accidental redesigns. |

```css
/* Debug outline: does not affect layout */
* {
  outline: 1px solid rgb(255 0 0 / 0.35);
}
```

**How it works.** Computed `display` can differ from authored `display`: flex and grid items, floated boxes, absolutely positioned boxes, and the root element can be blockified. `display: contents` elements generate no box, while `hidden="until-found"` elements still generate a box through `content-visibility: hidden`. An ancestor with `overflow: hidden` becomes the nearest scroll container for descendants, so `position: sticky` descendants may appear not to stick to the viewport, and focus rings, tooltips, and shadows can be clipped. `overflow: clip` clips without creating that scroll container. Inspecting the parent constraint often reveals the real bug without changing child layout rules.

**How it helps (Real-world use).**

- A sticky header that scrolls away often has an ancestor with `overflow: hidden` or `overflow: auto`; inspecting computed overflow reveals the scroll container and shows whether switching to `overflow: clip` fixes the decoration.
- A flex item that refuses to shrink is diagnosed by checking its computed `min-width` or `min-height` and resetting the minimum on the correct axis with `min-width: 0` or `min-height: 0`.
- A focus ring or tooltip clipped at the edge of a rounded card is traced to an ancestor's overflow and fixed by moving clipping to a wrapper that uses `overflow: clip` or by giving the overlay room outside the clipping box.

**Common pitfalls.**

- **Wrong:** rewrite a child grid or flex layout when the controlling constraint is on an ancestor → **Why it breaks:** the new child layout still sits inside the same clipping or scroll container, so the original symptom remains → **Right fix:** inspect computed `overflow`, `position`, and sizing on ancestors first and change the parent constraint that is actually causing the bug.
- **Wrong:** trust authored CSS over computed and used values → **Why it breaks:** blockification, inheritance, and formatting contexts can change how the browser resolves a declaration, so the authored keyword may not describe the actual box → **Right fix:** read computed styles and confirm the box's formatting context before changing layout rules.
- **Wrong:** add a `border` to visualize boxes while layout must stay stable → **Why it breaks:** borders add to the box's size and can change layout, creating a new bug while diagnosing the first one → **Right fix:** use `outline`, which does not affect layout, and remove the debug rule after diagnosis.
- **Wrong:** use `overflow: hidden` as a quick fix without accounting for its side effects → **Why it breaks:** it clips content, creates a scroll container, and can break sticky positioning while hiding the underlying overflow problem → **Right fix:** identify the source of overflow, choose `overflow: clip` when clipping alone is needed, and use scrollable overflow only on intentional scroll panes.

### Authoritative Sources for Section 1

- https://www.w3.org/TR/CSS22/visuren.html
- https://www.w3.org/TR/CSS22/visudet.html
- https://www.w3.org/TR/css-display-3/
- https://drafts.csswg.org/css-display/
- https://www.w3.org/TR/css-flexbox-1/
- https://www.w3.org/TR/css-grid-1/
- https://www.w3.org/TR/css-overflow-3/
- https://drafts.csswg.org/css-overflow-3/
- https://www.w3.org/TR/css-sizing-3/
- https://drafts.csswg.org/css-sizing-3/
- https://www.w3.org/TR/css-text-4/
- https://drafts.csswg.org/css-text-4/
- https://www.w3.org/TR/css-writing-modes-4/
- https://www.w3.org/TR/css-logical-1/
- https://www.w3.org/TR/css-inline-3/
- https://html.spec.whatwg.org/multipage/interaction.html#the-hidden-attribute
- https://developer.mozilla.org/en-US/docs/Web/CSS/display
- https://developer.mozilla.org/en-US/docs/Web/CSS/overflow-wrap
- https://developer.mozilla.org/en-US/docs/Web/CSS/writing-mode
- https://developer.mozilla.org/en-US/docs/Web/CSS/direction
- https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Global_attributes/hidden
- https://webstatus.dev/features/hidden-until-found
- https://webstatus.dev/features/display-contents
- https://webstatus.dev/features/overflow-clip
- https://webstatus.dev/features/logical-properties
- https://webstatus.dev/features/viewport-unit-variants
- https://caniuse.com/viewport-unit-variants
- https://web.dev/blog/web-platform-12-2025

## §2 Flexbox — 14

### Concepts

1. `LAY.02.01` — **Main axis vs cross axis** `[P0]`
2. `LAY.02.02` — **justify-content** `[P0]`
3. `LAY.02.03` — **align-items** `[P0]`
4. `LAY.02.04` — **align-self** `[P1]`
5. `LAY.02.05` — **flex-grow** `[P1]`
6. `LAY.02.06` — **flex-shrink** `[P1]`
7. `LAY.02.07` — **flex-basis** `[P1]`
8. `LAY.02.08` — **flex shorthand** `[P1]`
9. `LAY.02.09` — **gap** `[P0]`
10. `LAY.02.10` — **Wrapping** `[P1]`
11. `LAY.02.11` — **min-width: 0** `[P0]`
12. `LAY.02.12` — **Order** `[P2]`
13. `LAY.02.13` — **Nested flex pitfalls** `[P1]`
14. `LAY.02.14` — **Flex vs grid choice** `[P0]`

### Quick Reference

- `LAY.02.01` **Main axis vs cross axis** [P0] · Why: flex sizing and alignment are axis-relative. Apply: `flex-direction` sets the main axis (`row` is default and follows the inline axis; `column` follows the block axis), and `flex-wrap` controls cross-axis line flow; use `justify-content` on the main axis, `align-items`/`align-self` per line, and `align-content` across lines on the cross axis. Fails: expecting `align-items` to center horizontally in a row (it is vertical there); in a column, `align-items` is horizontal and `justify-content` is vertical.
- `LAY.02.02` **justify-content** [P0] · Why: distributes positive free space along the main axis after flexing and auto margins. Apply: `normal` initial (packs at the start in flex), `center`, `space-between/around/evenly`, `safe center`; `flex-start/flex-end` follow flex main-start/end and flip with `row-reverse`, while `start/end` follow writing mode/direction. Fails: `space-between` with one item (falls back to a start alignment), or expecting it to work when `flex-grow` or an auto margin has consumed all free space.
- `LAY.02.03` **align-items** [P0] · Why: aligns items on the cross axis within each line. Apply: `normal` initial (behaves as `stretch` for flex items), `center`, `flex-start/flex-end`, logical `start/end` and `self-start/self-end`, `baseline`/`first baseline`/`last baseline` for text rows, and `safe center` for overflow safety. Fails: expecting `stretch` with a fixed cross size or auto cross-axis margin, or expecting geometric `center` to optically center icon ink and text glyphs; use baseline, line-height, padding, or a small optical adjustment when needed.
- `LAY.02.04` **align-self** [P1] · Why: per-item cross-axis override. Apply: `auto` initial delegates to the parent’s `align-items`; set a concrete value on one child to override (for example `align-self: center`); use auto margins for per-item main-axis pushes because `justify-self` is ignored in flexbox. Fails: wrapper hacks for one item, expecting `align-self` to work with an auto cross-axis margin (it is ignored), or trying to use it on the main axis.
- `LAY.02.05` **flex-grow** [P1] · Why: shares positive free space proportionally to grow factors. Apply: `flex: 1 1 0` plus `min-width: 0` and consistent `box-sizing` for equal columns; use `flex: none` or `flex: 0 0 auto` for fixed rails because `flex-grow: 0` alone still allows shrinking. Fails: `flex-grow: 1` alone (basis stays `auto`, so content widths differ), or `flex: 1` with long-content auto-minimum floors; `flex: 1` itself normally equalizes when the main size is definite and minimum floors are cleared.
- `LAY.02.06` **flex-shrink** [P1] · Why: removes negative free space on the main axis when the container is constrained. Apply: `flex-shrink: 0` or preferably `flex: none` on fixed-size icons/avatars (zero shrink can overflow rather than shrink); default is `1` for all flex items; shrinking is weighted by flex base size × shrink factor and stops at the automatic minimum, so pair shrinking text with `min-width: 0` in rows or `min-height: 0` in columns. Fails: a shrinkable icon wrapper being squashed in a tight row; in a column, `flex-shrink` affects height, not width, so protect cross sizes separately.
- `LAY.02.07` **flex-basis** [P1] · Why: sets the flex base size on the main axis before grow/shrink. Apply: `auto` (initial) uses the main-size property (`width` in a row, `height` in a column), then content if that is `auto`; `content` ignores the main-size property; `0` (rather than `0%`) gives deterministic zero bases in indefinite containers; min/max still clamp, and `box-sizing` controls what the basis measures. Use `flex: 1 1 0` plus `min-width: 0` for equal columns. Fails: assuming `auto` ignores `width`, or assuming a non-`auto` `flex-basis` fights `width`—it overrides it for the flex base size; `auto` is what defers to it.
- `LAY.02.08` **flex shorthand** [P1] · Why: resets all three components and fills omitted values differently from the longhands, causing bugs. Apply: `initial`/no declaration = `0 1 auto`; `auto` = `1 1 auto`; `none` = `0 0 auto`; `flex: 1` = `1 1 0%`; use `flex: 1 1 0` when the `0%` versus indefinite-container difference matters. Fails: assuming `flex: 1` preserves content width (it resets basis to `0%`; `flex: auto` preserves content basis), assuming `flex-grow: 1` equals `flex: 1` (basis stays `auto`), or calling `flex: 1 1 auto` the default.
- `LAY.02.09` **gap** [P0] · Why: internal gutters without margin hacks. Apply: `gap` (one value for both axes; two values are `row-gap` then `column-gap`), `row-gap`, and `column-gap`; in horizontal writing mode, row flex uses `column-gap` between items and `row-gap` between wrapped lines, while column flex uses `row-gap` between items and `column-gap` between wrapped lines. Fails: doubled spacing from gap plus margins; expecting gap to add outer padding (it works only between items/lines and never collapses); or assuming the first gap value is always the main-axis gutter.
- `LAY.02.10` **Wrapping** [P1] · Why: reflow into multiple lines when space runs out. Apply: `flex-wrap: wrap` (initial is `nowrap`) with a non-zero preferred `flex-basis` such as `flex: 1 1 16rem` or `flex-basis: min(100%, 16rem)`; use `gap` and `align-content` for wrapped lines (`align-content: normal` behaves as `stretch` in flex); avoid fixed `min-width` floors larger than the viewport, using `min(100%, 16rem)` if a floor is required. Fails: `flex: 1` plus `wrap` with nothing forcing a line break, fixed `min-width` causing overflow on narrow screens, or items shrinking to slivers on one line instead of wrapping.
- `LAY.02.11` **min-width: 0** [P0] · Why: on the main axis, a flex item with `min-width`/`min-height: auto` gets a content-based automatic minimum unless it is a scroll container; this blocks shrinking. Apply: `min-width: 0` on horizontal flex items, `min-height: 0` on column flex items, or logical `min-inline-size: 0`/`min-block-size: 0`; add `overflow: hidden; text-overflow: ellipsis; white-space: nowrap` (or multi-line clamp) on the truncating element itself; `overflow: hidden/auto/scroll` on the flex item also zeros its auto minimum, but `overflow: clip` does not. Fails: ellipsis never appearing and the row overflowing; `min-width: 0` alone only lets the box shrink, and the content can still overflow visibly.
- `LAY.02.12` **Order** [P2] · Why: visual/paint reorder without changing the DOM. Apply: initial `0`, ascending order, ties stay in source order, negative values allowed; reorder the DOM for meaningful sequence and reserve `order` for purely visual changes that keep logical order intact, testing keyboard and screen-reader flow. Fails: assuming tab order follows `order`—sequential focus and reading order stay in DOM order while visuals move, causing focus to jump; `reading-flow`/`reading-order` are still limited-availability and not Baseline, so do not rely on them yet.
- `LAY.02.13` **Nested flex pitfalls** [P1] · Why: automatic minimum sizes, indefinite percentage bases, and per-container alignment stack across nested flex levels. Apply: remove the main-axis floor at every level that must shrink (`min-width: 0` for row chains, `min-height: 0` for column chains, or logical equivalents); set each nested container’s own `flex-direction` and alignment explicitly and handle overflow at the leaf. Fails: a nested row overflowing only with long text because an inner wrapper still has `min-width: auto`; placing `min-width: 0` on every wrapper blindly can collapse column or shrink-to-fit layouts where `min-height: 0` or a basis is needed.
- `LAY.02.14` **Flex vs grid choice** [P0] · Why: wrong tool creates fragile layout; flex is content-out and lays out one line at a time, while grid is layout-in with shared tracks in both axes. Apply: flex for toolbars, nav clusters, media objects, and one-axis content-driven distribution; grid for dashboards, card grids, shared row/column alignment, explicit placement, and `minmax()`/`fr` tracks; combine both and use subgrid for nested track alignment. Fails: a flex row imitating a dashboard grid with percentage widths (gaps add to 100% and wrapped lines do not align across rows); prefer grid tracks such as `repeat(auto-fit, minmax(min(100%, 16rem), 1fr))`, remembering `1fr` itself has an auto minimum floor unless `minmax(0, 1fr)` is used.

### §2 Reference Article — Flexbox

> **Scope.** Covers all 14 Flexbox concepts, `LAY.02.01`–`LAY.02.14`: axes, main-axis spacing, cross-axis alignment, per-item overrides, flex sizing, the `flex` shorthand, gaps, wrapping, minimum sizes, visual order, nested containers, and choosing between Flexbox and Grid. Each concept keeps its original ID and priority and connects the Flexbox formatting model to practical layout decisions.

### How the Concepts Fit Together

1. **Create the flex container and identify the axes.** `LAY.02.01` Main axis vs cross axis starts with `display: flex` or `display: inline-flex`, which turns direct children into flex items. `flex-direction` chooses the main axis, and the cross axis always runs perpendicular to it, so `row` follows the inline direction while `column` follows the block direction.
2. **Set the starting sizes before free space is shared.** `LAY.02.07` flex-basis gives each item a flex base size on the main axis, while `LAY.02.08` flex shorthand sets grow, shrink, and basis together and resets any longhands it replaces. Remember that the default is `0 1 auto`, not `1 1 auto`.
3. **Resolve growth and shrinking.** `LAY.02.05` flex-grow shares positive free space in proportion to grow factors, and `LAY.02.06` flex-shrink removes negative free space when the container is too tight. `LAY.02.11` min-width: 0 removes the content-based automatic minimum on the main axis so shrinking can actually continue in rows with `min-width: 0` or columns with `min-height: 0`.
4. **Let items wrap or stay on one line.** With the default `nowrap`, items shrink or overflow on one line. `LAY.02.10` Wrapping uses `flex-wrap: wrap` plus a preferred basis or width so items get a real break threshold, while `LAY.02.09` gap adds internal space between items and between wrapped lines without margin hacks.
5. **Distribute leftover space on the main axis.** `LAY.02.02` justify-content positions items along the main axis when positive free space remains after sizing, margins, and gaps. Auto margins absorb free space before `justify-content` runs.
6. **Align items and lines on the cross axis.** `LAY.02.03` align-items sets the default cross-axis alignment within each line, `LAY.02.04` align-self overrides one item, and `align-content` distributes wrapped lines across the container’s cross axis.
7. **Guard the tricky cases.** `LAY.02.12` Order changes visual and paint order without changing DOM, focus, or reading order. `LAY.02.13` Nested flex pitfalls repeats the minimum-size, percentage, and alignment checks at every nested level. `LAY.02.14` Flex vs grid choice switches to Grid when rows and columns need shared tracks.

**Useful distinctions:**

- **Main axis versus cross axis:** `justify-content` works on the main axis; `align-items` and `align-self` work on the cross axis inside each line, while `align-content` works on wrapped lines across the cross axis.
- **`flex: 1` versus `flex-grow: 1`:** `flex: 1` expands to `1 1 0%`, resetting shrink to `1` and basis to `0%`. `flex-grow: 1` alone changes only growth, leaving the basis at `auto` unless it was already changed.
- **`flex: auto` versus `flex: initial` versus `flex: none`:** They mean `1 1 auto`, `0 1 auto`, and `0 0 auto`. The default when no `flex` value is set is `flex: initial`.
- **`flex-start` versus `start`:** `flex-start` and `flex-end` follow the flex container’s main or cross start and end, so they can flip with flex direction or cross-axis reversal. `start` and `end` follow writing mode, while `self-start` and `self-end` follow the item’s own writing mode.
- **`flex-basis: auto` versus `content`:** `auto` uses the item’s main-size property first, such as `width` in a row, and falls back to content if that property is also `auto`. `content` ignores the main-size property and uses content size.
- **Shrinking versus removing the automatic minimum:** `flex-shrink` removes available negative space, but it stops at the item’s minimum size. Set `min-width: 0` for horizontal flex items or `min-height: 0` for column flex items when content must shrink below its automatic floor.
- **Wrapping versus shrinking:** `nowrap` keeps items on one line, so they may shrink or overflow. `wrap` needs a preferred size, basis, or floor to decide when a new line should start.
- **`gap` versus margins:** `gap` creates internal gutters only between items and lines, and it never collapses. Margins can add outer spacing or push items with `auto` values.

---

### Concept 1 · LAY.02.01 — Main axis vs cross axis [P0]

> **In one line:** Every Flexbox layout has a main direction for flow and a cross direction for alignment, and changing `flex-direction` swaps which direction each property controls.

**What it is.** A flex container has two perpendicular axes. The **main axis** is the direction items flow. The **cross axis** runs across it. `flex-direction` sets the main axis, and `flex-wrap` controls how flex lines stack along the cross axis. The default is `row`, which follows the inline direction of the writing mode, while `column` follows the block direction.

**Why it matters.** Flex sizing and alignment properties are defined relative to these axes, not relative to fixed horizontal and vertical directions. Main-axis sizing and spacing follow the main axis, and main-axis packing uses `justify-content`. Cross-axis item alignment uses `align-items` or `align-self`, and cross-axis line distribution uses `align-content`. Assuming “horizontal” or “vertical” breaks as soon as the layout switches between row and column or supports another writing mode.

**What it does.**

| `flex-direction` | Main axis in typical horizontal English layout | Cross axis in typical horizontal English layout | Alignment rule |
| --- | --- | --- | --- |
| `row` (default) | Inline direction, usually left to right | Block direction, usually top to bottom | `justify-content` on main; `align-items`, `align-self`, and `align-content` on cross |
| `row-reverse` | Inline direction reversed, usually right to left | Block direction, usually top to bottom | Same property roles; main-start and main-end swap |
| `column` | Block direction, usually top to bottom | Inline direction, usually left to right | `justify-content` becomes vertical; `align-items` becomes horizontal |
| `column-reverse` | Block direction reversed, usually bottom to top | Inline direction, usually left to right | Same property roles; main-start and main-end swap |

**How it works.** `display: flex` creates a block-level flex container, and `display: inline-flex` creates an inline-level one; direct children become flex items. `flex-direction` selects the main axis and its start and end, while the cross axis is always perpendicular to it. `flex-wrap` controls line flow on the cross axis: the default `nowrap` keeps one line, and `wrap-reverse` flips the cross-axis direction in which lines stack. Alignment properties attach to these axes: main-axis packing uses `justify-content`, per-line cross-axis item alignment uses `align-items`, and cross-axis line distribution uses `align-content`.

```css
.row {
  display: flex;
  flex-direction: row;
  justify-content: space-between; /* main axis: horizontal in English */
  align-items: center; /* cross axis: vertical in English */
}

.column {
  display: flex;
  flex-direction: column;
  justify-content: center; /* main axis: vertical in English */
  align-items: flex-start; /* cross axis: horizontal in English */
}
```

**How it helps (Real-world use).**

- A top navigation bar uses a row container with `justify-content: space-between` for the main-axis layout and `align-items: center` to vertically center logos, links, and buttons.
- A sidebar-and-content shell uses a row container with a fixed-width sidebar and a growing main area, while a stacked card footer uses a column container and aligns its buttons horizontally on the cross axis.
- Right-to-left and vertical writing-mode pages reuse the same component logic because `row` and `column` follow the writing mode rather than fixed screen directions.

**Common pitfalls.**

- **Wrong:** assume `align-items: center` always centers items horizontally → **Why it breaks:** in a row it centers items vertically on the cross axis, and in a column the roles reverse, so the alignment lands on the wrong direction → **Right fix:** use `justify-content: center` for main-axis centering and `align-items: center` for cross-axis centering, then verify which axis is which.
- **Wrong:** assume `row` always means left to right → **Why it breaks:** `row` follows the inline direction, so it runs right to left in right-to-left content and changes again in vertical writing modes → **Right fix:** use logical alignment values and test the actual writing mode instead of hard-coding physical sides.
- **Wrong:** expect nested flex containers to inherit their parent’s direction → **Why it breaks:** `flex-direction` is not inherited, so every nested flex container defaults to `row` → **Right fix:** set `flex-direction` explicitly on every nested container whose axis matters.

---

### Concept 2 · LAY.02.02 — justify-content [P0]

> **In one line:** `justify-content` decides where leftover space goes along the main axis after items have taken their sizes.

**What it is.** `justify-content` is a flex-container property that packs and spaces items along the main axis within each flex line. It works only with **positive free space** that remains after item sizes, margins, and gaps are accounted for. Its initial value is `normal`, which packs items at the start in Flexbox. Common values include `center`, `flex-start`, `flex-end`, `start`, `end`, `space-between`, `space-around`, and `space-evenly`.

**Why it matters.** Many layouts depend on placing a group of items at the start, center, end, or apart from each other, and `justify-content` does that cleanly when free space exists. It does not control sizing itself and cannot create space already consumed by `flex-grow` or an auto margin. Understanding that difference prevents the common “I set `space-between`, but nothing moved” bug.

**What it does.**

| Value group | What it does | Good use |
| --- | --- | --- |
| `normal` (initial) | Packs items at the start in a flex container | Default start-aligned row |
| `flex-start` or `flex-end` | Packs items at the flex container’s main-start or main-end | Start and end relative to flex direction; these flip with `row-reverse` |
| `start` or `end` | Packs items toward the writing mode’s start or end | Logical alignment that does not follow `row-reverse` |
| `center` | Centers the group in the remaining main-axis space | Centered buttons or a single centered item |
| `space-between` | Places the first item at the start, the last at the end, and splits equal space between items | Split header with two or more items |
| `space-around` or `space-evenly` | Distributes equal space around each item or evenly including outer edges | Evenly spaced navigation or tag groups |
| `safe center` or `unsafe center` | `safe` falls back to start when centering would overflow; `unsafe` keeps the requested alignment | Prevent content from becoming unreachable at the start edge |

**How it works.** The browser first resolves item base sizes, grow and shrink, gaps, and margins. Auto margins absorb free space before `justify-content` runs. If positive free space remains, `justify-content` positions the items or distributes that space along the main axis for each flex line. If `flex-grow` consumes all free space, or if content overflows, there is no positive free space to distribute, and `space-between` with one item falls back to a start alignment.

```css
.bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.bar-reversed-flex {
  display: flex;
  flex-direction: row-reverse;
  justify-content: flex-start; /* flex main-start; right side in English */
}

.bar-reversed-writing {
  display: flex;
  flex-direction: row-reverse;
  justify-content: start; /* writing-mode start; left side in English */
}
```

**How it helps (Real-world use).**

- A two-item header uses `space-between` to pin a brand on one side and an action on the other without spacer elements.
- A centered call-to-action or button group uses `center` so the items sit together in the remaining main-axis space.
- A navigation row in an internationalized product uses logical `start` and `end` values, while a reversed visual toolbar keeps `flex-start` tied to the flex direction.

**Common pitfalls.**

- **Wrong:** use `justify-content: space-between` and expect items to spread apart → **Why it breaks:** it only works when positive free space remains; if a child has `flex: 1` or an auto margin absorbs the space, there is nothing left to distribute → **Right fix:** remove the growth or auto margin on the items that consume space, or use an auto margin deliberately on the specific item you want to push.
- **Wrong:** expect `space-between` with one item to center it → **Why it breaks:** with no second item, it falls back to start alignment → **Right fix:** use `justify-content: center` for a lone item or add the intended companion item.
- **Wrong:** treat `flex-start` and `start` as interchangeable → **Why it breaks:** `flex-start` follows flex main-start and flips with `row-reverse`, while `start` follows the writing mode and direction → **Right fix:** use `start` and `end` for logical writing-mode behavior, and `flex-start` and `flex-end` for flex-direction behavior.

---

### Concept 3 · LAY.02.03 — align-items [P0]

> **In one line:** `align-items` lines up all items inside each flex line on the cross axis.

**What it is.** `align-items` is a flex-container property that sets the default cross-axis alignment for items within each flex line. Its initial value is `normal`, which behaves as `stretch` for flex items. The cross axis is usually vertical in a row and usually horizontal in a column. It aligns items inside a line; for wrapped lines across the container’s cross axis, use `align-content`, and for a single-item override, use `align-self`.

**Why it matters.** Cross-axis alignment covers everyday needs: centering icon and label boxes, making cards equal height, aligning text baselines, and respecting right-to-left or vertical writing modes. The default stretch makes cards share a line’s height when their height is auto, which is useful, but it does not stretch fixed-size items. Geometric centering also does not guarantee that icon ink and text glyphs look centered to the eye.

**What it does.**

| Value | Effect | Good use |
| --- | --- | --- |
| `normal` (initial) | Behaves as `stretch` for flex items | Default cross-axis fill for auto-sized items |
| `stretch` | Stretches items with an `auto` cross size, subject to min and max sizes | Equal-height cards with auto heights |
| `center` | Centers items within the line on the cross axis | Icon and label boxes, vertically centered toolbar |
| `flex-start` or `flex-end` | Aligns items to the flex container’s cross-start or cross-end | Start and end relative to flex cross-axis; cross-axis reversal can change the side |
| `start` or `end` | Aligns items to the writing mode’s start or end; `self-start` and `self-end` use the item’s own writing mode | Logical layouts, RTL, vertical writing modes, mixed directions |
| `baseline`, `first baseline`, `last baseline` | Aligns items by text baselines; `baseline` means `first baseline` | Labels with different font sizes and text rows |
| `safe center` or `unsafe center` | `safe` falls back to start when centering would overflow; `unsafe` keeps the requested alignment | Overflow-safe centering in a constrained container |

**How it works.** Each flex line occupies space on the cross axis, and `align-items` aligns every item within that line. With `stretch`, an item grows only when its cross size is `auto`; a fixed cross size or an auto cross-axis margin prevents stretching. Positional values pack items at a start, end, or center edge, while baseline values line up text baselines instead of box edges. In a wrapping flex container, `align-content` controls how flex lines are distributed on the cross axis, while `align-items` controls items inside each line and `align-self` overrides one item.

```css
.toolbar {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.card-row {
  display: flex;
  align-items: stretch; /* auto-height cards share the line height */
}

.text-row {
  display: flex;
  align-items: baseline; /* first lines of text share a baseline */
}
```

**How it helps (Real-world use).**

- A toolbar uses `align-items: center` to line up buttons, search inputs, and icons within a single row.
- A row of pricing or product cards uses `stretch` so auto-height cards share equal height without JavaScript.
- A row mixing large headings and small labels uses `baseline` so the text sits on a common baseline instead of relying on box edges.

**Common pitfalls.**

- **Wrong:** expect `align-items: center` to optically center icons and text → **Why it breaks:** it centers boxes geometrically, while font metrics and icon padding can make glyphs look high or low → **Right fix:** use `baseline`, adjust `line-height` or padding, or apply a small optical correction.
- **Wrong:** expect `stretch` to make every item fill the container → **Why it breaks:** it only stretches items with an `auto` cross size and no auto cross-axis margin; a fixed height or width, or an auto margin, prevents stretching → **Right fix:** remove the fixed cross size and auto cross-axis margin when equal-height stretching is wanted.
- **Wrong:** assume `flex-start` and `start` point to the same edge → **Why it breaks:** `flex-start` follows flex cross-start and can change with cross-axis reversal, while `start` follows writing mode and `self-start` follows the item’s own writing mode → **Right fix:** pick the value that matches the rule you mean and test both row and column layouts.

---

### Concept 4 · LAY.02.04 — align-self [P1]

> **In one line:** `align-self` lets one flex item choose its own cross-axis alignment instead of using the container’s `align-items`.

**What it is.** `align-self` is a property on an individual flex item, and it also works on grid items. Its initial value is `auto`, which resolves to the parent container’s `align-items` value. It accepts the same alignment values as `align-items`, plus `auto`. It affects only the cross axis, does not control position on the main axis, and is ignored when the item has an auto margin on the cross axis.

**Why it matters.** Real interfaces often have one exception: a badge centered while the rest of the row aligns to the top, or one card stretched to full height. `align-self` solves that on the item itself without adding wrapper elements or changing the container’s alignment for every child. It is also a common source of confusion when someone expects it to push an item left or right on the main axis.

**What it does.**

| Declaration | Result | Good use |
| --- | --- | --- |
| `align-self: auto` (initial) | Uses the parent container’s `align-items` value | Keep normal container alignment without repeating it |
| `align-self: center` | Centers this item on the cross axis within its line | One raised or centered badge |
| `align-self: flex-start` or `flex-end` | Aligns this item to the flex cross-start or cross-end | One item at the top or bottom of a row |
| `align-self: start` or `end` | Aligns this item using writing-mode start or end; `self-start` and `self-end` use the item’s own writing mode | Mixed writing modes or logical alignment |
| `align-self: stretch` | Stretches this item’s auto cross size to fill the line | One card taking full row height |
| `align-self: baseline`, `first baseline`, `last baseline` | Aligns this item by its baseline | One text item matching another line’s baseline |

**How it works.** The container sets a default cross-axis alignment with `align-items`. An item with `align-self: auto` follows that default, while a concrete value on the item overrides the default for that item only. Alignment happens within the item’s flex line on the cross axis and does not change order or main-axis sizing. An auto margin on the cross axis absorbs free space before alignment, so `align-self` has no effect when one is present; for a main-axis push, use an auto margin on the main axis instead of `justify-self`, which Flexbox ignores.

```css
.row {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
}

.row .badge {
  align-self: center;
}

.row .tall-card {
  align-self: stretch;
}

.row .push-end {
  margin-inline-start: auto; /* main-axis push; flexbox has no working justify-self */
}
```

**How it helps (Real-world use).**

- A status badge in a row of form fields centers itself with `align-self: center` while labels and helper text stay top-aligned.
- One featured pricing card uses `align-self: stretch` or a specific cross alignment to stand out without changing how every other card aligns.
- A trailing action in a toolbar uses `margin-inline-start: auto` on the main axis when it should be pushed to the end, instead of trying to use `align-self` or `justify-self`.

**Common pitfalls.**

- **Wrong:** use `align-self` to push one item to the right on the main axis → **Why it breaks:** `align-self` only works on the cross axis and cannot move an item along the main axis → **Right fix:** use an auto margin on the main axis, such as `margin-inline-start: auto`, to push that item and the items after it toward the end.
- **Wrong:** expect `align-self` to override alignment when the item has an auto cross-axis margin → **Why it breaks:** auto margins take precedence on the cross axis, and `align-self` is ignored when one is present → **Right fix:** remove the auto cross-axis margin or use it intentionally instead of also setting `align-self`.
- **Wrong:** set `align-self` on every child just to change one exception → **Why it breaks:** `auto` already follows the container’s `align-items`, so repeating values adds noise and makes future container changes harder → **Right fix:** set a concrete `align-self` only on the item that actually differs from the container default.

---

### Concept 5 · LAY.02.05 — flex-grow [P1]

> **In one line:** `flex-grow` decides how much of the remaining positive space each item receives along the main axis.

**What it is.** `flex-grow` is a flex-item property that accepts a non-negative number. Its initial value is `0`. It does not set an item’s width directly; it shares positive free space that remains after base sizes, gaps, margins, and constraints are considered. The share is proportional to the grow factors: items with `1` and `2` receive one third and two thirds of the extra space, not final widths in a 1-to-2 size ratio.

**Why it matters.** Equal columns and fill-the-rest layouts are common, and `flex-grow` is where many of them go wrong. The biggest trap is confusing `flex-grow: 1` with `flex: 1`: `flex: 1` resets the basis to `0%`, while `flex-grow: 1` alone keeps the content or width basis, so final widths can differ. Long content can also create an automatic minimum floor that makes `flex: 1` columns unequal until `min-width: 0` clears it.

**What it does.**

| Declaration | Grow | Shrink | Basis | Practical effect |
| --- | --- | --- | --- | --- |
| `flex-grow: 1` alone | `1` | Unchanged; default `1` | Unchanged; default `auto` | Starts from content or width basis, then shares extra space; widths can differ |
| `flex: 1` | `1` | `1` | `0%` | Starts from a zero-percentage basis; equal shares when the main size is definite and minimum floors are cleared |
| `flex: 1 1 0` | `1` | `1` | `0` | Deterministic zero basis even in an indefinite container; equal shares when grow factors match and minimum floors are cleared |
| `flex: none` | `0` | `0` | `auto` | Fixed rail or icon that neither grows nor shrinks |
| `flex-grow: 0` alone | `0` | Unchanged; default `1` | Unchanged; default `auto` | Cannot grow, but can still shrink |

**How it works.** Each item starts at its flex base size from `flex-basis`, or from `width`, `height`, or content when the basis is `auto`, with minimum and maximum constraints applied. The browser adds base sizes, gaps, and margins; any remaining positive space becomes free space for growth. Growable items receive a share proportional to their grow factors, and if a minimum or maximum constraint clamps an item, the browser can redistribute the remaining free space until the line resolves. If there is no positive free space, `flex-grow` has no effect.

```css
.row {
  display: flex;
  gap: 1rem;
}

.row > .equal {
  flex: 1 1 0;
  min-width: 0;
  box-sizing: border-box;
}

.row > .rail {
  flex: none;
  width: 12rem;
}
```

**How it helps (Real-world use).**

- A dashboard row makes equal-width KPI columns with `flex: 1 1 0`, `min-width: 0`, and consistent `box-sizing` so long labels do not make one column wider.
- A content area fills the remaining width beside a fixed sidebar using `flex: 1 1 0` on the main area and `flex: none` plus a width on the rail.
- A toolbar leaves action buttons at their natural width with `flex: none` while a search field grows to fill the available space.

**Common pitfalls.**

- **Wrong:** put `flex-grow: 1` on every child and expect equal columns → **Why it breaks:** `flex-grow` alone keeps the `auto` basis, so content widths remain different and only the extra space is shared → **Right fix:** use `flex: 1 1 0` with `min-width: 0` and consistent `box-sizing`.
- **Wrong:** assume `flex: 1` always makes columns equal → **Why it breaks:** a larger content-based automatic minimum, an indefinite main size where `0%` resolves like content, or different padding and borders can still produce unequal widths → **Right fix:** clear minimum floors with `min-width: 0`, use `flex: 1 1 0` when deterministic zero bases are needed, and keep the box model consistent.
- **Wrong:** think `flex-grow: 0` keeps a sidebar fixed → **Why it breaks:** it stops growth but still allows shrinking from the basis → **Right fix:** use `flex: none` or `flex: 0 0 auto`, or set an explicit width and prevent shrinking.

---

### Concept 6 · LAY.02.06 — flex-shrink [P1]

> **In one line:** `flex-shrink` decides how much an item gives up on the main axis when the flex items are too large for their container.

**What it is.** `flex-shrink` is a flex-item property that accepts a non-negative number. Its initial value is `1` for every flex item, not only for text. It takes effect only when there is negative free space: the items, gaps, and margins exceed the container’s main size along a constrained main axis. Shrinking is weighted by flex base size multiplied by the shrink factor, and it stops at the item’s minimum size.

**Why it matters.** Shrinking prevents overflow in narrow rows, but it can also squash icons, avatars, and buttons that should keep their size. It behaves differently by axis. In a row, `flex-shrink` reduces width and is limited by `min-width`. In a column, it reduces height and is limited by `min-height`, so a fixed-height container is needed for vertical shrinking. Protecting only the width of an avatar in a column does not stop `flex-shrink` from changing its height.

**What it does.**

| Situation | What shrinks | Automatic floor to watch | How to allow or prevent shrinking |
| --- | --- | --- | --- |
| Row (`flex-direction: row`) | Width on the main axis | `min-width: auto`, content-based for items with non-scrollable overflow | Set `min-width: 0` to allow shrinking below content |
| Column (`flex-direction: column`) | Height on the main axis | `min-height: auto`, content-based for items with non-scrollable overflow | Set `min-height: 0`; the container also needs a constrained height |
| Icon or avatar on the main axis | Its main-axis size | Specified width or content can already act as a floor for some elements | Use `flex: none` or `flex-shrink: 0`; zero shrink may overflow if space is too small |
| Icon or avatar in a column, cross size | Width is on the cross axis and is not controlled by `flex-shrink` | Cross-axis sizing rules apply | Set width and minimum width, or use cross-axis alignment |

**How it works.** The browser computes flex base sizes and available space; if the total exceeds the container’s main size, negative free space exists. Items with `flex-shrink` greater than `0` share that negative space using their flex base size multiplied by their shrink factor, so larger base sizes generally absorb more reduction. Each item stops shrinking at its minimum size, and an automatic `min-width: auto` or `min-height: auto` can stop shrinking before the item fits, leaving overflow. Set the main-axis minimum to `0` when the item must shrink further, and protect fixed elements with `flex-shrink: 0` or `flex: none`.

```css
.row {
  display: flex;
  gap: 0.75rem;
}

.icon {
  flex: none; /* grow 0, shrink 0, basis auto */
}

.label {
  flex: 1 1 auto;
  min-width: 0;
}
```

**How it helps (Real-world use).**

- A media row lets a long title shrink and truncate with `min-width: 0` while a leading icon and trailing button stay fixed with `flex: none`.
- An avatar or status icon keeps its dimensions inside a tight row instead of being squashed into an oval or small square.
- A column layout lets a panel body shrink and scroll by giving the shrinking item `min-height: 0` inside a height-constrained container.

**Common pitfalls.**

- **Wrong:** assume only text defaults to shrinking → **Why it breaks:** every flex item defaults to `flex-shrink: 1`, so icons, avatars, and buttons can all shrink unless protected → **Right fix:** set `flex: none` or `flex-shrink: 0` on fixed-size items.
- **Wrong:** put `flex-shrink: 0` on an avatar in a column to keep it from getting narrow → **Why it breaks:** in a column, shrinking happens on height, not width, so the avatar can still lose height while its cross-axis width follows separate rules → **Right fix:** set its width or minimum width for the cross axis, and use `flex: none` if its height must also stay fixed.
- **Wrong:** expect `flex-shrink: 1` to squeeze an item as small as needed → **Why it breaks:** shrinking stops at the item’s minimum size, often a content-based automatic minimum → **Right fix:** set `min-width: 0` in rows or `min-height: 0` in columns when the item must go smaller, and accept overflow when nothing can shrink.

---

### Concept 7 · LAY.02.07 — flex-basis [P1]

> **In one line:** `flex-basis` sets the starting size of a flex item along the main axis before `flex-grow` or `flex-shrink` changes it.

**What it is.** `flex-basis` is a flex-item property with an initial value of `auto`. It sets the flex base size on the main axis: width when the main axis is horizontal and height when it is vertical. Its value is not necessarily the final size because growing, shrinking, and min/max constraints can adjust it. It accepts width-like values plus `content`, including lengths, percentages, intrinsic keywords, and `auto`.

**Why it matters.** The base size determines how free space is calculated, and it explains many “my width is ignored” bugs: a non-`auto` `flex-basis` overrides the main-size property for the flex base size, while `auto` uses that property first. Choosing `auto`, `content`, or `0` changes whether items start from declared width, content width, or equal zero bases. Percentages also need care in containers with indefinite main sizes.

**What it does.**

| Value | Starting size it uses | Good to know |
| --- | --- | --- |
| `auto` (initial) | `width` in a row or `height` in a column; if that is `auto`, content size | Defers to the main-size property first |
| `content` | Content size, ignoring the main-size property | Use when width or height is set but content should set the basis |
| `0` | Zero length basis | Stays zero even in an indefinite container; pair with equal grow factors and `min-width: 0` or `min-height: 0` |
| `0%` | Percentage of the flex container’s inner main size | If the container main size is indefinite, the used value becomes content; `flex: 1` expands to `1 1 0%` |
| Length or percentage | That length, or a percentage of the container’s inner main size | Non-`auto` basis overrides the main-size property for flex base size |
| `min-content`, `max-content`, `fit-content` | Intrinsic content-based sizes | Useful for specialized content-sized bases |

**How it works.** For each item, the browser computes a flex base size. If `flex-basis` is a length or percentage, it uses that value; if it is `auto`, it checks `width` or `height` depending on the main axis; if that is also `auto`, it uses content size. Minimum and maximum constraints clamp the hypothetical main size, and percentages resolve against the container’s inner main size, with an indefinite container main size causing a percentage basis to use content instead. `flex-grow` or `flex-shrink` then adjusts from that base, while a non-`auto` basis overrides the main-size property for the flex base size. For equal columns, give equal grow factors a zero basis and remove automatic minimum floors that could force unequal content widths.

```css
.row {
  display: flex;
  gap: 1rem;
}

.from-width {
  flex-basis: auto; /* starts from width: 12rem */
  width: 12rem;
}

.from-content {
  flex-basis: content; /* ignores width and starts from content */
  width: 12rem;
}

.equal {
  flex: 1 1 0; /* grow 1, shrink 1, zero basis */
  min-width: 0;
}
```

**How it helps (Real-world use).**

- A button row preserves natural button widths with `flex-basis: auto` while letting one search field start from a zero base and grow.
- A card component starts from its content width with `flex-basis: content` even though a desktop `width` is declared for a non-flex context.
- Equal columns in an indefinite-width container use `flex: 1 1 0` so the basis stays zero instead of resolving a percentage against unknown space.

**Common pitfalls.**

- **Wrong:** assume `flex-basis: auto` always uses content size → **Why it breaks:** it uses `width` in a row or `height` in a column first, falling back to content only when that property is also `auto` → **Right fix:** use `flex-basis: content` to ignore the main-size property, or use `auto` when the declared size should define the base.
- **Wrong:** think setting `width` and `flex-basis` together is always a conflict → **Why it breaks:** the behavior is deterministic: a non-`auto` `flex-basis` overrides the main-size property for the flex base size, while `auto` defers to it → **Right fix:** choose the intended base deliberately, remember that min/max sizes still clamp the result, and keep `box-sizing` consistent with what the basis measures.
- **Wrong:** treat `flex-basis: 0%` as always identical to `0` → **Why it breaks:** in an indefinite main-size container, `0%` can resolve like `content`, while unitless `0` stays zero → **Right fix:** use `flex: 1 1 0` with a zero main-axis minimum when equal columns must be deterministic.

---

### Concept 8 · LAY.02.08 — flex shorthand [P1]

> **In one line:** The `flex` shorthand sets grow, shrink, and basis together, and its keyword and number forms fill in omitted values in ways that often surprise people.

**What it is.** `flex` is a shorthand for `flex-grow`, `flex-shrink`, and `flex-basis`. The initial value when no `flex` is declared is `0 1 auto`, which is also `flex: initial`. It resets all three components, so setting `flex` can overwrite longhands you set earlier or in another rule.

**Why it matters.** Most flex sizing bugs come from shorthand assumptions. People call `flex: 1 1 auto` the default, expect `flex: 1` to keep content width, or assume `flex-grow: 1` is the same as `flex: 1`. Those assumptions produce unequal columns, collapsed items, and layouts that change when content gets longer.

**What it does.**

| Shorthand | Grow | Shrink | Basis | What it means in practice |
| --- | --- | --- | --- | --- |
| `initial` or no declaration | `0` | `1` | `auto` | Default: start from content or main-size property, do not grow, can shrink |
| `auto` | `1` | `1` | `auto` | Preserves the content or width basis, then shares extra space |
| `none` | `0` | `0` | `auto` | Neither grows nor shrinks; useful for fixed icons, avatars, rails |
| `1` | `1` | `1` | `0%` | Zero-percentage basis; shares space evenly when the main size is definite and floors are cleared |
| `1 1 0` | `1` | `1` | `0` | Deterministic zero basis even in indefinite containers |
| `1 1 auto` | `1` | `1` | `auto` | Content-preserving flexible item; this is `flex: auto`, not the default |

**How it works.** The shorthand expands to the three longhands, and omitted values use shorthand rules rather than the longhands’ own initial values. For example, a plain number sets grow to that number, shrink to `1`, and basis to `0%`. The item’s basis is resolved first: `auto` checks the main-size property and then content, `0%` resolves as content in an indefinite main-size container, while `0` stays zero. Grow, shrink, and minimum constraints then determine the final size, and `flex: 1` can still be clamped by an item’s automatic content minimum, so `min-width: 0` is often needed for true equal columns.

```css
.equal {
  flex: 1; /* 1 1 0% */
  min-width: 0;
}

.content-sized {
  flex: auto; /* 1 1 auto */
}

.fixed {
  flex: none; /* 0 0 auto */
}
```

**How it helps (Real-world use).**

- A column grid uses `flex: 1` with `min-width: 0` for common equal shares, while a deterministic zero basis uses `flex: 1 1 0`.
- Fixed toolbars and icon buttons use `flex: none` so they keep their natural size while adjacent fields grow.
- Content-sized badges and chips use `flex: auto`, preserving their width before sharing any remaining space.

**Common pitfalls.**

- **Wrong:** call `flex: 1 1 auto` the default → **Why it breaks:** the default is `0 1 auto` (`flex: initial`), while `1 1 auto` is `flex: auto` and preserves content size before sharing free space → **Right fix:** start from the actual default and set `flex: auto`, `flex: 1`, or `flex: 1 1 0` intentionally.
- **Wrong:** expect `flex: 1` to preserve content width → **Why it breaks:** it resets the basis to `0%` and starts from zero, which can collapse content-sized items → **Right fix:** use `flex: auto` to preserve content width, or pair `flex: 1` with `min-width: 0` when equal shares are intended.
- **Wrong:** assume `flex-grow: 1` and `flex: 1` are the same → **Why it breaks:** `flex-grow: 1` leaves shrink and basis unchanged so the basis stays `auto`, while `flex: 1` sets shrink to `1` and basis to `0%` → **Right fix:** use the longhand only for the one component you mean to change, and use the shorthand when resetting all three is intended.

---

### Concept 9 · LAY.02.09 — gap [P0]

> **In one line:** `gap` adds space only between flex items and between wrapped flex lines, without margins or extra elements.

**What it is.** Flexbox supports `gap`, `row-gap`, and `column-gap`. `gap` takes one value for both axes or two values where the first is `row-gap` and the second is `column-gap`. In Flexbox, the names refer to the container’s physical row and column axes, not the flex main and cross axes, so which gap separates items depends on `flex-direction`.

**Why it matters.** Gaps replace many negative-margin and margin-reset hacks, and they work cleanly with wrapping. The main traps are expecting `gap` to add outer spacing, adding both gap and margins and getting doubled spacing, and assuming the first value always controls spacing between items.

**What it does.**

| Layout | Space between items | Space between wrapped lines |
| --- | --- | --- |
| Row flex, horizontal writing mode | `column-gap` in the normal case | `row-gap` |
| Column flex, horizontal writing mode | `row-gap` in the normal case | `column-gap` |
| Any flex container | Internal only, never outer edges | Internal only, never collapses with margins |

**How it works.** The container’s inner size is divided among items, gaps, and margins, and gaps consume free space before `flex-grow` or `justify-content` distributes the remainder. In a row flex container, items sit side by side, so `column-gap` separates neighbors while `row-gap` separates flex lines when wrapping is on. In a column flex container, items stack vertically, so `row-gap` separates neighbors while `column-gap` separates wrapped lines. Gaps never add space before the first item, after the last item, or outside the container; use container padding for outer spacing.

```css
.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem 1rem; /* row-gap 0.75rem, column-gap 1rem */
}
```

**How it helps (Real-world use).**

- A wrapping toolbar uses one `gap` declaration to space buttons across a row and separate the wrapped lines when the toolbar becomes narrow.
- A tag list uses `gap` for consistent chips without margin resets on the first and last child.
- A column of form actions uses `row-gap` for vertical spacing while `column-gap` handles wrapped button groups on wider screens.

**Common pitfalls.**

- **Wrong:** expect `gap` to replace all margins and negative-margin grids → **Why it breaks:** it replaces internal gutters only; outer spacing still needs container padding, and margins or auto margins may still be needed to push individual items → **Right fix:** use `gap` for internal spacing and container padding or deliberate margins for outer spacing and per-item pushes.
- **Wrong:** assume the first `gap` value always sets space between items → **Why it breaks:** the first value is `row-gap` and the second is `column-gap`; row flex usually uses `column-gap` between items, while column flex uses `row-gap` → **Right fix:** choose one-value or two-value `gap` syntax according to the physical axes, and remember to check the layout direction.
- **Wrong:** combine gap and margins expecting them to collapse → **Why it breaks:** gaps do not collapse, so a child margin plus a parent gap adds together and creates doubled spacing → **Right fix:** choose one spacing mechanism for an edge, using `gap` for internal gutters or margins for individual spacing rather than both.

---

### Concept 10 · LAY.02.10 — Wrapping [P1]

> **In one line:** `flex-wrap: wrap` lets items move onto new flex lines when they no longer fit, but only when something gives the browser a reason to break the line.

**What it is.** `flex-wrap` controls whether flex items stay on one line or wrap onto multiple flex lines. Its initial value is `nowrap`. The values are `nowrap`, `wrap`, and `wrap-reverse`. Wrapping happens on the cross axis, so in a normal row container, wrapped lines stack downward.

**Why it matters.** Wrapping is the main way a flex row reflows on narrow screens. But `flex-wrap: wrap` alone does not guarantee useful wrapping. Zero-basis items such as `flex: 1` have no preferred size to trigger a break, so they can remain on one line and shrink to narrow slivers or overflow instead of wrapping.

**What it does.**

| Piece | What it controls | Key detail |
| --- | --- | --- |
| `flex-wrap: nowrap` | Keeps all items on one line | Default; items shrink or overflow |
| `flex-wrap: wrap` | Moves items to new lines when they do not fit | Needs a preferred basis, width, or minimum floor to break |
| `flex-wrap: wrap-reverse` | Wraps lines in the opposite cross direction | Main axis is unchanged |
| `flex-basis` or preferred width | Gives the browser a break threshold | Non-zero bases make wrapping predictable |
| `align-content` | Distributes wrapped lines on the cross axis | Has no effect on a single-line flex container |
| `gap` | Spaces items and wrapped lines | Internal spacing only |

**How it works.** The browser places items on the current flex line using their hypothetical main sizes, which come from flex base sizes clamped by min and max constraints. If the next item does not fit and `flex-wrap` is `wrap` or `wrap-reverse`, the browser starts a new line. Each flex line is sized independently, so line one can have two items and line two can have three, and columns do not align across lines. Use `gap` for spacing and `align-content` when wrapped lines need distribution on the cross axis.

```css
.cards {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
}

.cards > .card {
  flex: 1 1 min(100%, 16rem);
  min-width: 0;
}
```

**How it helps (Real-world use).**

- A filter or tag bar wraps chips onto new lines as the viewport narrows, using a preferred basis so the browser knows when to break.
- A responsive card row uses `flex: 1 1 min(100%, 16rem)` so cards wrap on phones, fill the row on tablets, and grow into leftover space on wide screens.
- A button group wraps secondary actions onto a second line while `gap` keeps consistent spacing between both items and lines.

**Common pitfalls.**

- **Wrong:** add `flex-wrap: wrap` and expect items to wrap automatically → **Why it breaks:** items need a preferred size or basis that can exceed the available line width, and `flex: 1` alone has a `0%` basis so it may stay on one line and shrink instead → **Right fix:** give items a non-zero preferred basis such as `flex: 1 1 16rem` or `flex-basis: min(100%, 16rem)`.
- **Wrong:** rely on a fixed `min-width` as a wrapping tool → **Why it breaks:** a floor wider than the viewport causes horizontal overflow → **Right fix:** use a flexible preferred basis or `min(100%, 16rem)` so items never demand more than the container.
- **Wrong:** expect wrapped flex lines to line up like grid rows → **Why it breaks:** flex lines are independent, and items in different lines have no shared column tracks → **Right fix:** use CSS Grid when alignment across rows matters.

---

### Concept 11 · LAY.02.11 — min-width: 0 [P0]

> **In one line:** Flex items have an automatic content-based minimum on the main axis that can stop them from shrinking, and `min-width: 0` or `min-height: 0` removes that floor.

**What it is.** A flex item’s `min-width` and `min-height` default to `auto`. On the main axis, `auto` resolves to a content-based minimum when the item is not a scroll container. That is why long words, URLs, images, or wide child elements can prevent a flex item from shrinking. Setting `min-width: 0` on a row item, or `min-height: 0` on a column item, lets it shrink below that automatic minimum.

**Why it matters.** This is the most common cause of flex rows that overflow when they should truncate or shrink. It is also commonly misdiagnosed: people add `text-overflow: ellipsis` and wonder why no ellipsis appears. The flex item must first be allowed to become narrower than its content. Column layouts have the same issue on height and need `min-height: 0` plus a constrained container height.

**What it does.**

| Property or value | Effect on a flex item |
| --- | --- |
| `min-width: auto` in a row | Content-based automatic minimum unless the item is a scroll container |
| `min-height: auto` in a column | Content-based automatic minimum on height unless the item is a scroll container |
| `min-width: 0` or `min-height: 0` | Removes the automatic floor on that axis so the item can shrink |
| `overflow: hidden`, `auto`, or `scroll` | Makes the item a scroll container, which zeroes its automatic minimum |
| `overflow: clip` | Does not make a scroll container and does not zero the automatic minimum |
| `text-overflow: ellipsis` | Draws the ellipsis only when the text box is clipped and single-line or line-clamped |

**How it works.** The browser computes each flex item’s automatic minimum on the main axis, and for non-scrollable items that minimum is based on content size and can be quite large. During shrinking, the item stops at that minimum even if the flex container has less space, causing overflow or squeezing a neighbor more than expected. Set `min-width: 0` on each flex item in the shrink chain for rows, or `min-height: 0` for columns, with logical equivalents `min-inline-size: 0` and `min-block-size: 0` when writing modes vary. For visible truncation, also set `overflow: hidden`, `white-space: nowrap`, and `text-overflow: ellipsis` on the truncating element, or use a multi-line clamp; `min-width: 0` only permits shrinking and does not hide overflowing content.

```css
.row {
  display: flex;
  gap: 1rem;
}

.row > .label {
  flex: 1 1 auto;
  min-width: 0; /* allow the flex item to shrink below its content floor */
}

.row > .label > .text {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
```

**How it helps (Real-world use).**

- A file list truncates long filenames with an ellipsis instead of pushing action buttons off-screen.
- A chat or email header keeps an avatar and action button at fixed size while a long subject or email address shrinks and truncates.
- A scrollable column panel uses `min-height: 0` so its body can shrink inside a height-constrained app shell and scroll independently.

**Common pitfalls.**

- **Wrong:** add `text-overflow: ellipsis` and expect truncation → **Why it breaks:** ellipsis needs a constrained box, clipped overflow, and nowrap or a line clamp; in a flex row the flex item also needs `min-width: 0` before it can become narrower than its content → **Right fix:** clear the automatic minimum on the flex item, then apply `overflow: hidden`, `white-space: nowrap`, and `text-overflow: ellipsis` to the truncating element.
- **Wrong:** put `overflow: hidden` or `overflow: clip` on a child instead of the flex item to clear the minimum → **Why it breaks:** the overflow property must be on the flex item itself, and only `hidden`, `auto`, or `scroll` zero the automatic minimum; `clip` does not → **Right fix:** set `min-width: 0` or `min-height: 0` on the flex item directly, and use clipping on the inner text element only for visible truncation.
- **Wrong:** treat `min-width: 0` as the fix for every direction → **Why it breaks:** in a column flex container the main axis is height, so `min-width: 0` does not clear the height floor → **Right fix:** use `min-height: 0` or `min-block-size: 0` for columns and ensure the container has a constrained height that can become tight.

---

### Concept 12 · LAY.02.12 — Order [P2]

> **In one line:** `order` changes where flex items are painted and laid out, while DOM order, keyboard focus order, and screen-reader reading order stay in source order.

**What it is.** `order` is a flex-item property that accepts an integer. Its initial value is `0`. Items are laid out in ascending order value. Items with the same value stay in source order, and negative values are allowed. It changes visual and paint order only.

**Why it matters.** Visual order and logical order can diverge, and that creates accessibility problems. A keyboard user tabs through the DOM order and sees focus jump around the screen, while screen readers read the source order that may no longer match what sighted users see. `order` is useful for small purely visual changes, not for rebuilding content sequence.

**What it does.**

| Point | Behavior |
| --- | --- |
| Affected order | Visual layout and paint order only |
| Unaffected order | DOM order, sequential focus order, screen-reader reading order |
| Default and ties | Initial `0`; equal values keep source order |
| Negative values | Allowed; they sort before `0` |
| Modern alternatives | `reading-flow` and `reading-order` exist in Chromium but are not Baseline as of late 2026 |

**How it works.** Items are grouped by their `order` value and laid out from the lowest value to the highest, while the browser’s tab sequence and accessibility tree still follow DOM order. If the visual order matters to understanding or interaction, change the DOM; reserve `order` for decorative or non-sequential shifts that preserve comprehension. Test with a keyboard and a screen reader, and do not rely on `reading-flow` or `reading-order` for production while they remain limited-availability.

```css
.badge {
  order: -1; /* visually first, but still after its DOM siblings for focus and reading */
}
```

**How it helps (Real-world use).**

- A decorative badge or status dot moves visually before a label without duplicating markup, while focus and reading order remain tied to the label in the DOM.
- A purely visual secondary icon can move after a primary action on wide screens without changing how a keyboard user reaches the two controls.
- When a responsive design seems to need extensive `order` changes, moving the markup instead keeps focus and reading order aligned across breakpoints.

**Common pitfalls.**

- **Wrong:** expect `order` to change tab order so focus follows the new visual order → **Why it breaks:** focus stays in DOM order while visuals move, which is why focus appears to jump → **Right fix:** reorder the DOM when sequence matters, and use `order` only for changes that do not affect meaningful navigation sequence.
- **Wrong:** reorder major content blocks with `order` across responsive breakpoints → **Why it breaks:** visual reordering can create a serious mismatch between sighted and keyboard or screen-reader users → **Right fix:** move the markup or choose a layout that preserves reading order across all breakpoints.
- **Wrong:** assume `reading-flow` and `reading-order` make `order` safe now → **Why it breaks:** they are supported only in Chromium and are not Baseline, so other browsers keep DOM-order navigation → **Right fix:** keep DOM order as the source of truth and treat those properties as unavailable for production.

**2027 / Browser note.** `reading-flow` and `reading-order` exist in Chromium but are still limited-availability and not Baseline as of late 2026. Until support is broad, `order` remains a visual-only tool, and keyboard focus and screen-reader reading order continue to follow the DOM.

---

### Concept 13 · LAY.02.13 — Nested flex pitfalls [P1]

> **In one line:** When flex containers are nested, automatic minimums, percentage bases, and alignment settings compound at every level, so each level must be checked on its own.

**What it is.** A flex item can itself be a flex container. Each nested container gets its own axis, alignment, wrapping, and sizing rules. Common problems come from automatic minimums propagating through every level of a shrink chain, percentage bases or heights resolving against an indefinite container, and assuming alignment is inherited.

**Why it matters.** A row can look correct at one level and still overflow because an inner wrapper still has `min-width: auto`. Alignment is also per container: `align-items` is not inherited, and a child’s `align-self: auto` resolves against its own parent container’s `align-items`. Percentages add another layer because a percentage basis needs a definite container size, and indefinite heights can make content sizing kick in where a percentage was expected.

**What it does.**

| Issue | What happens | Fix |
| --- | --- | --- |
| Automatic minimum chain | Every non-scrollable flex item in the chain may refuse to shrink below content | Remove the floor at each level that must shrink: `min-width: 0` in rows, `min-height: 0` in columns |
| Indefinite percentage base | A percentage basis or height can resolve as content instead of the intended percentage | Give the container a definite size or use a non-percentage basis such as `0` or a length |
| Alignment assumption | Children do not inherit `align-items`; `align-self: auto` uses the immediate parent’s value | Set `align-items` explicitly on each nested container whose alignment matters |
| Overflow location | Overflow can appear at an outer edge even though the inner content is the cause | Handle truncation and overflow at the leaf element that actually contains the text |

**How it works.** Treat each nested flex container as its own layout: choose its `flex-direction`, decide wrapping, and set its alignment. Trace the shrink chain from the outermost constrained container down to the text or media element, and clear the automatic minimum on every flex item along a main-axis shrink path for that axis. Check percentage bases and percentage heights, which need a definite containing block size or else the browser may fall back to content-based sizing. Put truncation on the leaf: `min-width: 0` on the flex ancestors that must shrink, then overflow clipping, nowrap or line clamp, and ellipsis on the text element itself.

```css
.page-row {
  display: flex;
  gap: 1rem;
}

.page-row > .sidebar {
  flex: none;
  width: 14rem;
}

.page-row > .main {
  flex: 1 1 0;
  min-width: 0; /* this level must shrink below content */
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.main > .panel {
  display: flex;
  min-height: 0; /* column-axis shrink chain */
  flex: 1 1 auto;
}

.panel > .content {
  flex: 1 1 auto;
  min-width: 0;
  overflow: auto;
}
```

**How it helps (Real-world use).**

- An application shell combines a fixed sidebar, a flexible main column, stacked panels, and scrollable content while every shrink level clears the right main-axis minimum.
- A card grid item contains a flex header row with a fixed avatar, a shrinking title that truncates, and a trailing menu, so the inner row stays stable at narrow widths.
- A nested column panel inside a dashboard lets its body scroll by setting `min-height: 0` along the column chain rather than only on the outer wrapper.

**Common pitfalls.**

- **Wrong:** put `min-width: 0` on the outer flex item and assume the whole chain can shrink → **Why it breaks:** every flex item on the shrink path can impose its own automatic minimum, so an inner wrapper can still force overflow → **Right fix:** clear the main-axis floor at each level that must shrink, using `min-width: 0` for rows and `min-height: 0` for columns.
- **Wrong:** put `min-width: 0` on every nested container → **Why it breaks:** column chains need `min-height: 0`, and removing minimums blindly can collapse content that should keep its size → **Right fix:** match the property to the main axis and the intended shrinking goal at each level.
- **Wrong:** expect nested containers to inherit alignment and direction from the parent → **Why it breaks:** neither `flex-direction` nor `align-items` is inherited, and each flex container sets its own axis and default alignment → **Right fix:** set `flex-direction` and `align-items` explicitly on each nested container when they matter.

---

### Concept 14 · LAY.02.14 — Flex vs grid choice [P0]

> **In one line:** Flexbox is content-out and lays out one line at a time, while Grid is layout-in and creates shared tracks across rows and columns.

**What it is.** Flexbox and Grid are complementary layout models. Flexbox distributes items along one main axis, with optional wrapping into independent lines. Grid defines rows and columns as shared tracks and places items into them. The useful distinction is not simply “one-dimensional versus two-dimensional,” because flex can wrap and grid can be used for simple one-axis layouts; the real difference is content-driven distribution versus track-driven structure.

**Why it matters.** Choosing the wrong model creates fragile layouts. A flex row imitating a dashboard grid with percentage widths breaks when gaps are added, and wrapped flex lines do not align columns across rows. Grid solves shared alignment, explicit placement, and responsive track sizing directly, while Flex remains the better fit for toolbars, navigation clusters, media objects, and content-sized distribution.

**What it does.**

| Choice | Flexbox | Grid |
| --- | --- | --- |
| Layout mindset | Content-out: items determine line breaks and shares | Layout-in: the container defines tracks, then items place into them |
| Axes | One main axis controls flow; wrapping creates independent lines | Rows and columns are defined together as shared tracks |
| Cross-line alignment | Wrapped lines are independent; columns do not align across lines | Items and nested grids can align across shared tracks, including with subgrid |
| Typical uses | Toolbars, button groups, navigation, media objects, tag lists, fill-the-rest rows | Dashboards, card grids, page shells, form layouts, any layout needing aligned rows and columns |
| Responsive tools | `flex-wrap`, flexible bases, `gap` | `repeat()`, `auto-fit` and `auto-fill`, `minmax()`, `fr`, container queries |

**How it works.** Ask whether items should decide their own flow from content or whether the container needs shared columns and rows. Content-driven, single-axis distribution points to Flexbox, while shared tracks or cross-row alignment point to Grid. For a flex row that needs equal flexible columns, use a zero basis and clear automatic minimums, and wrap only when a preferred basis gives a break threshold. For a grid, define tracks explicitly and remember that `1fr` has an automatic minimum floor, so use `minmax(0, 1fr)` when tracks must be allowed to shrink below content. Combine the models: a grid can hold cards whose internal toolbars are flex rows, and a flex item can contain a grid.

```css
.dashboard {
  display: grid;
  gap: 1rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr));
}

.toolbar {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
```

**How it helps (Real-world use).**

- A dashboard uses Grid for shared card and chart tracks, while each card’s internal header uses Flexbox for a title and trailing action button.
- A navigation bar uses Flexbox because its items flow naturally along one axis and wrap into independent lines on smaller screens.
- A form or settings page uses Grid for aligned label and control columns, with flex rows inside each field for inputs and inline help text.

**Common pitfalls.**

- **Wrong:** claim Flexbox is one-dimensional and therefore can never wrap or line up rows → **Why it breaks:** Flexbox can wrap into multiple lines, but those lines are independent and have no shared column tracks → **Right fix:** use Flexbox for one-axis content-driven flow and switch to Grid when items in different rows must align.
- **Wrong:** use flex with percentage widths for a dashboard grid → **Why it breaks:** gaps add to percentage widths, and wrapped flex lines do not align across rows → **Right fix:** use Grid tracks with `minmax()` and `fr`, and account for `1fr`’s automatic minimum floor with `minmax(0, 1fr)` when needed.
- **Wrong:** assume a layout must be either all Flexbox or all Grid → **Why it breaks:** most real interfaces naturally mix content-driven rows inside track-based page structures, and forcing one model can make the other part harder → **Right fix:** use Grid for shared structure and Flexbox for content-driven rows inside grid areas.

### Authoritative Sources for Section 2

- https://www.w3.org/TR/css-flexbox-1/
- https://www.w3.org/TR/css-flexbox-1/#flex-direction-property
- https://www.w3.org/TR/css-flexbox-1/#flex-property
- https://www.w3.org/TR/css-flexbox-1/#min-size-auto
- https://www.w3.org/TR/css-flexbox-1/#flex-wrap-property
- https://www.w3.org/TR/css-flexbox-1/#order-property
- https://www.w3.org/TR/css-align-3/
- https://www.w3.org/TR/css-align-3/#distribution-flex
- https://www.w3.org/TR/css-align-3/#gaps
- https://www.w3.org/TR/css-align-3/#overflow-values
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Basic_concepts
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Aligning_items
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Controlling_flex_item_ratios
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Wrapping_items
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Ordering_items
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Relationship_with_other_layout_methods
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Box_alignment/In_flexbox
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Box_alignment/Overview
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/flex
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/flex-grow
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/flex-shrink
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/flex-basis
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/flex-wrap
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/justify-content
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/align-items
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/align-self
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/align-content
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/gap
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/min-width
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/order
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/reading-flow
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/reading-order
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Grid_layout/Subgrid
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Containment/Container_queries
- https://developer.mozilla.org/en-US/docs/Glossary/Baseline/Compatibility
- https://web-platform-dx.github.io/web-features-explorer/features/flexbox-gap
- https://web-platform-dx.github.io/web-features-explorer/features/container-queries/
- https://web-platform-dx.github.io/web-features-explorer/features/align-content-block
- https://caniuse.com/flexbox
- https://caniuse.com/flexbox-gap

## §3 Grid — 14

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

## §4 Positioning & containing blocks — 11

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

## §5 Responsive strategy & breakpoints — 12

### Concepts

1. `LAY.05.01` — **Mobile-first** `[P0]`
2. `LAY.05.02` — **Breakpoint selection** `[P0]`
3. `LAY.05.03` — **Content-driven breakpoints** `[P0]`
4. `LAY.05.04` — **Fluid vs stepped layout** `[P1]`
5. `LAY.05.05` — **Touch targets** `[P0]`
6. `LAY.05.06` — **Mobile navigation patterns** `[P0]`
7. `LAY.05.07` — **Table adaptation** `[P0]`
8. `LAY.05.08` — **Responsive media** `[P1]`
9. `LAY.05.09` — **Container vs viewport queries** `[P1]`
10. `LAY.05.10` — **Zoom and text scaling** `[P0]`
11. `LAY.05.11` — **Landscape and split view** `[P2]`
12. `LAY.05.12` — **Responsive testing matrix** `[P0]`

### Quick Reference

- `LAY.05.01` **Mobile-first** [P0] · Why: forces content priority and simpler defaults. Apply: base styles for small screens, then add complexity with mobile-first `min-width` or the Media Queries Level 4 range form such as `@media (width >= 48rem)`; use `em`/`rem` breakpoints when layout should follow the user's default text-size preference (media-query `em`/`rem` use the browser's initial font size, not page CSS); use container queries for component slots. Fails: desktop CSS with overlapping `max-width` patches; pixel-only breakpoints that ignore larger user font sizes; `max-width` and `min-width` pairs that leave a gap at fractional viewport widths.
- `LAY.05.02` **Breakpoint selection** [P0] · Why: device widths are test references, not design widths. Apply: use 320 (WCAG reflow), 360, 768, 1024, 1280, and 1920 as QA starting points and regression checks; add actual CSS breakpoints only where content breaks, and name them semantically. Fails: 15 breakpoints tuned to specific phones; treating the reference-width list as a mandatory breakpoint ladder; omitting 320.
- `LAY.05.03` **Content-driven breakpoints** [P0] · Why: text length, language, data shape, and user text scaling matter more than device names. Apply: for page layout, resize the viewport until text wraps badly, overflows, or becomes unreadable and add the breakpoint there; for a reusable component, resize its container and use `@container` with `container-type: inline-size` (LAY.05.09); test at the chosen widths plus 200% text and 400% zoom. Fails: perfect at 375 and 1440 but broken at 900; resizing the viewport to judge a component whose slot width is what actually changes.
- `LAY.05.04` **Fluid vs stepped layout** [P1] · Why: some regions should stretch, others snap. Apply: fluid type/space via `clamp()` with a `rem` component and `rem` bounds, such as `clamp(1.5rem, 1rem + 2vw, 3rem)`; stepped columns at breakpoints; cap prose measure around `65ch`. Fails: keeping a 12-column grid on a narrow screen so columns become unreadably narrow; letting prose stretch full-width on desktop; sizing text with `vw` alone so it ignores user font-size settings and 200% text scaling.
- `LAY.05.05` **Touch targets** [P0] · Why: thumb accuracy; WCAG 2.5.8 (AA) requires 24×24 CSS px with exceptions (spacing, equivalent, inline, user-agent control, essential), while 2.5.5 (AAA) requires 44×44. Apply: measure the clickable area, not just the icon; design to 44×44 for important controls, treat 24×24 as the AA floor, and add spacing or full-row click where sensible. Fails: targets under 24×24 whose 24px spacing circles overlap (for example, 16×16 icons with less than 8px gap) fail AA; 24×24 controls packed without separation fail 44×44 AAA and thumb ergonomics—not 2.5.8 AA by themselves.
- `LAY.05.06` **Mobile navigation patterns** [P0] · Why: desktop nav fails on small screens. Apply: bottom bar for 3–5 primary destinations with visible labels, current-state indication, and safe-area padding; drawer for secondary destinations with focus management and accessible names; sticky search where useful; keep essential destinations reachable even when secondary nav is hidden. Fails: a 9-item top nav collapsed into an unlabeled mystery icon; bottom bar sitting under the home indicator because `env(safe-area-inset-bottom, 0px)` was ignored; drawer that leaves focus behind.
- `LAY.05.07` **Table adaptation** [P0] · Why: tables are the hardest responsive element and semantic relationships are easy to lose. Apply: priority columns, horizontal scroll with a sticky key column inside a labeled, focusable region (`tabindex="0"`, `role="region"`, accessible name), or stacked cards with preserved headers; when changing table elements to `display: block/grid/flex`, keep `<thead>` in the accessibility tree, restore explicit `table`/`rowgroup`/`row`/`columnheader`/`rowheader`/`cell` roles, and test with screen readers; prefer scrolling when users must compare across columns. Fails: tiny text squeezed to fit; unfocusable or unlabeled scroll wrapper (Safari still requires `tabindex="0"`); stacked cards that drop row/column semantics; restoring roles without testing screen-reader table navigation.
- `LAY.05.08` **Responsive media** [P1] · Why: correct crop and bytes without layout shift. Apply: `object-fit` paired with `object-position` for focal cropping; `aspect-ratio` or intrinsic `width`/`height`; `<picture>`/`<source media>` for art direction and formats; `srcset` with `x` descriptors for density or `w` descriptors plus `sizes` for layout-based selection; on below-fold lazy images, `sizes="auto, 100vw"` with `loading="lazy"` and dimensions; do not lazy-load the LCP image. Fails: a portrait hero cropped at the eyes because `object-position` was not set; `w` srcset without `sizes` (browser defaults to `100vw`); `sizes="auto"` on an eager or hero image; missing dimensions causing layout shift.
- `LAY.05.09` **Container vs viewport queries** [P1] · Why: components live in slots, not pages. Apply: set `container-type: inline-size` (optionally named with `container-name`) on wrappers for reusable components and use `@container`; use media queries for page-level changes; style descendants, not the container itself; use container query units such as `cqi` for component-relative sizing. Fails: a card designed for full width dropped into a sidebar; querying the viewport when the component's container changed; expecting `@container` to style its own wrapper.
- `LAY.05.10` **Zoom and text scaling** [P0] · Why: users zoom to 200%–400% and raise their default text size. Apply: test WCAG 1.4.4 by resizing text to 200% without loss; test WCAG 1.4.10 at 320 CSS px width (equivalent to 1280 px at 400% zoom) with no two-dimensional scrolling except for content that requires 2D layout; use relative `rem`/`em` text, wrapping, and `min-height` instead of fixed heights/widths; do not disable zoom with `user-scalable=no` or `maximum-scale=1`. Fails: clipped buttons or clipped text at 200% text size; page-level horizontal scrolling or clipped controls at 320 CSS px/400% zoom; sticky headers or banners consuming the zoomed viewport.
- `LAY.05.11` **Landscape and split view** [P2] · Why: short viewports hide vertical content. Apply: test a short landscape viewport at `640×360` (width × height; `360×640` is portrait), 50/50 split view, and modal/sheet states; use `svh` with a preceding `vh` fallback for sections that must fit on initial load, `dvh` for app or fixed overlays that track toolbars, and `lvh` for backgrounds; allow internal modal scrolling; test on-screen keyboard states. Fails: a modal taller than the landscape viewport with no scroll; a `100vh` hero whose CTA hides behind mobile browser chrome; treating portrait dimensions as landscape.
- `LAY.05.12` **Responsive testing matrix** [P0] · Why: confidence requires evidence across sizes, inputs, and preferences. Apply: test 320 (WCAG 1.4.10 reflow), 360, 768, 1024, 1280, and 1920; add `640×360` landscape/short-height, 50/50 split view, 200% text, 400% zoom/320px reflow, keyboard focus, screen-reader semantics, touch targets, `pointer: coarse`/`hover: none` touch versus mouse, `prefers-reduced-motion`, and user default font-size scaling; check scroll, overflow, clipping, and hidden functionality. Fails: shipping after one desktop screenshot; testing only 360+ widths and omitting 320, landscape, keyboard, reduced motion, or input-type checks.

### §5 Reference Article — Responsive strategy and breakpoints

> **Scope.** This section covers responsive strategy and breakpoints for `LAY.05.01`–`LAY.05.12`: mobile-first authoring, choosing viewport test widths versus content-driven breakpoints, fluid and stepped scaling, accessible touch targets, mobile navigation, adaptive tables, responsive media, container queries, zoom and reflow, landscape and split view, and a repeatable testing matrix. It explains how to make layouts adapt to available space and user settings without hiding content, breaking input methods, or locking designs to specific device dimensions.

### How the Concepts Fit Together

1. **Start with a mobile-first baseline (`LAY.05.01`).** Write simple base styles for narrow screens first, then add layout complexity as the viewport grows. This makes the smallest layout the simplest one and reduces the need for defensive overrides later.
2. **Choose breakpoints from real content (`LAY.05.02`–`LAY.05.03`).** Treat widths such as 320, 360, 768, 1024, 1280, and 1920 CSS pixels as test landmarks, not a mandatory ladder. Add actual breakpoints where text wraps badly, content overflows, or a component runs out of room.
3. **Scale smoothly or snap deliberately (`LAY.05.04`).** Let type and spacing stretch within bounded fluid ranges, while structural changes such as two columns becoming one happen at deliberate steps.
4. **Make controls and navigation easy to use on touch screens (`LAY.05.05`–`LAY.05.06`).** Give interactive controls a large enough clickable area and spacing, then choose navigation patterns that keep primary destinations discoverable without crowding small screens.
5. **Adapt complex content and reusable components (`LAY.05.07`–`LAY.05.09`).** Tables need a strategy that preserves row and column meaning, media needs correct crops and image selection, and components need container queries when their layout depends on the slot they occupy.
6. **Prove the layout under real stress (`LAY.05.10`–`LAY.05.12`).** Test zoom and text scaling, landscape and split-view heights, touch and mouse input, reduced-motion preferences, keyboard access, and the full testing matrix before shipping.

**Useful distinctions:**
- **Reference width vs. breakpoint:** A reference width is a viewport size used for testing; a breakpoint is a width where CSS deliberately changes the layout.
- **Viewport vs. container:** The viewport is the visible browser area; a container is the box or slot a component sits inside, such as a sidebar or main column.
- **Fluid vs. stepped:** Fluid values stretch continuously with available space; stepped values switch between distinct layouts at chosen breakpoints.
- **CSS pixel vs. device pixel:** A CSS pixel is the layout unit used by CSS and WCAG measurements; a device pixel is a physical display pixel, so screen density and zoom affect how many device pixels make up one CSS pixel.
- **Icon size vs. target size:** An icon is the visible glyph; the target is the entire clickable or tappable area, including padding and other expanded hit space.

---

### Concept 1 · LAY.05.01 — Mobile-First Styling Strategy [P0]

> **In one line:** Start with the simplest small-screen layout, then add complexity only when the viewport has enough room.

**What it is.** Mobile-first is an authoring strategy that starts with base styles for narrow screens and layers on enhancements for wider viewports. The viewport is the visible area of a web page inside a browser window or on a device screen, measured in CSS pixels, which are layout units that can differ from physical device pixels because of zoom and screen density. A breakpoint is a width where layout rules change; media query range syntax is the modern comparison form such as `@media (width >= 48rem)`, which is equivalent to `@media (min-width: 48rem)`.

**Why it matters.** Desktop-first CSS often starts with complex columns and then uses `max-width` overrides to undo pieces on phones. Those overrides multiply, fight each other in the cascade, and make small-screen bugs harder to isolate. Mobile-first keeps the base stylesheet focused on readable, single-column content and adds complexity only where the design proves it can support it.

**What it does.**
- Base styles handle the narrowest screens with one column, normal document flow, readable type, and no layout media query required.
- Enhancements are added with `min-width` or range syntax such as `@media (width >= 48rem)`, so wider screens inherit the workable small-screen layout.
- When a layout needs more room as text grows, use `em` or `rem` breakpoints: in media queries these resolve against the browser's initial font size or user preference, not the page's `html { font-size }` rule.
- Use page-level media queries for overall layout changes and container queries for reusable components whose available slot width matters more than the viewport (`LAY.05.09`).

**How it works.** The browser applies the base rules first at every viewport. As the viewport widens, it evaluates the media queries in order and adds the matching rules on top of the base without removing content or structure. Pair a lower-bound range such as `(width >= 48rem)` with an upper-bound rule such as `(width < 48rem)` when you need two mutually exclusive states, because those comparisons meet cleanly even at fractional viewport widths caused by zoom or display scaling.

```css
/* Base styles: small screens get one readable column */
.card-list { display: grid; grid-template-columns: 1fr; gap: 1rem; }

/* Range syntax adds columns only when the viewport is wide enough */
@media (width >= 48rem) {
  .card-list { grid-template-columns: repeat(2, 1fr); }
}
```

**How it helps (Real-world use).** A marketing page can stack its hero image and text on phones, then place them side by side at tablet widths and above. A dashboard can show metric cards in one column on narrow screens and two or three columns as space becomes available. A product listing can keep filters beneath a simple list on mobile, then reveal a persistent filter rail on desktop.

**Common pitfalls.**
- **Wrong:** Write desktop CSS first and add `max-width` rules to undo it on phones → **Why it breaks:** mobile styles inherit desktop complexity and overrides start competing with each other → **Right fix:** write the narrow-screen layout as the base and add wider-screen changes inside `min-width` or range queries such as `(width >= 48rem)`.
- **Wrong:** Use bare pixel breakpoints for text-heavy layouts while expecting them to adapt to a user's larger default font → **Why it breaks:** the viewport width is unchanged even though the text needs more room → **Right fix:** use `em` or `rem` breakpoints where text size should influence the switch, and test with a larger browser font size.
- **Wrong:** Split layouts with `max-width: 767px` and `min-width: 768px` → **Why it breaks:** fractional CSS viewport widths at zoom or display scaling can fall between the two queries, leaving neither layout active → **Right fix:** use `(width < 48rem)` and `(width >= 48rem)` so exactly one condition covers every width.

**2027 / Browser note.** Media query range syntax is supported in Chrome and Edge 104+, Firefox 102+, and Safari 16.4+, and it is Baseline widely available. In 2027, `@media (width >= 48rem)` is a safe direct replacement for `(min-width: 48rem)` without a fallback; keep `em` and `rem` breakpoints when layout should respond to the user's default text-size preference.

---

### Concept 2 · LAY.05.02 — Breakpoint Selection and Reference Widths [P0]

> **In one line:** Use common device widths as test landmarks, then choose actual CSS breakpoints where the layout stops working.

**What it is.** A breakpoint is the viewport width at which a stylesheet changes from one layout to another. Reference widths are representative viewport widths used to check a design: 320 CSS pixels as the WCAG reflow check, and 360, 768, 1024, 1280, and 1920 CSS pixels as common phone, tablet, laptop, and desktop testing points. Reference widths are not automatically CSS breakpoints; they are places to look for problems.

**Why it matters.** Teams often treat device names as design rules, adding a breakpoint for every phone model and tablet size. That produces many brittle rules, inconsistent behavior between tested widths, and gaps at sizes nobody checked. Breakpoint selection keeps testing grounded in real viewport widths while letting content decide where the layout actually changes.

**What it does.**
- Use 320, 360, 768, 1024, 1280, and 1920 CSS pixels as reference widths for QA and regression checks, and include 320 as a required reflow check.
- Place actual layout breakpoints where content breaks, not where a device name suggests a change should happen; a page may need fewer breakpoints than its test list suggests.
- Name breakpoint tokens semantically, such as `sm`, `md`, `lg`, or `layout-wide`, and apply them consistently instead of naming rules after phone or tablet models.
- Test widths between the reference points too, because a layout can look fine at 360 and 768 while breaking near 600 or 900.

**How it works.** Begin with a small set of reference widths that covers the realistic range from small phones to large desktops. Resize the page slowly between those widths and note where the layout stops working: a line becomes too long, cards become too narrow, a sidebar crowds the main column, or navigation wraps. Put a breakpoint at the transition where the layout needs to change, then verify the result across the reference widths and the widths between them.

```css
/* QA landmarks: 320 / 360 / 768 / 1024 / 1280 / 1920 CSS px */
/* Treat them as test points; add breakpoints where content breaks. */
.page { display: grid; gap: 1.5rem; }

@media (width >= 48rem) { .page { grid-template-columns: 16rem 1fr; } }
@media (width >= 64rem) { .page { grid-template-columns: 16rem 1fr 14rem; } }
```

**How it helps (Real-world use).** A booking site can check its search form at 320 for reflow and at 768 and 1024 for tablet layout, then place breakpoints where the date fields stop fitting. A product grid can use a small number of column changes instead of adding rules for every phone size. A documentation page can keep a single rail until the content column gets too narrow, then move the rail into the layout when there is genuinely room.

**Common pitfalls.**
- **Wrong:** Add one breakpoint per popular phone model → **Why it breaks:** the stylesheet becomes a list of device patches and still breaks between those exact sizes → **Right fix:** use a few content-driven breakpoints and keep device widths as QA references.
- **Wrong:** Start testing at 360 and skip 320 → **Why it breaks:** narrow phones and 400% zoom users can encounter clipping or horizontal scrolling that fails WCAG 1.4.10 Reflow → **Right fix:** add 320 CSS pixels to the required test set and check that content remains present and usable.
- **Wrong:** Name breakpoints after devices, such as `iPhone` or `iPad` → **Why it breaks:** device names are unstable and do not describe the layout condition → **Right fix:** use semantic names based on layout role and keep the numeric values in one shared set of tokens.

---

### Concept 3 · LAY.05.03 — Content-Driven Breakpoints [P0]

> **In one line:** Place each breakpoint where the content actually wraps badly, overflows, or becomes hard to read in the space it has.

**What it is.** Content-driven breakpoints are layout changes chosen by observing real content rather than guessing from device names. They respond to text length, language, data shape, user text scaling, and the available width of the region. A container is the box or slot a component is placed inside, such as a sidebar, modal, or main column; when a reusable component should adapt to that slot instead of the whole viewport, a container query is the right tool.

**Why it matters.** A design that looks perfect at 375 and 1440 can still break at 900, where columns become too narrow or text wraps awkwardly. Real interfaces also contain longer translations, larger labels, empty states, and varying data lengths. Testing content extremes finds the actual breakpoint instead of encoding assumptions about a demo page.

**What it does.**
- For page-level layout, resize the viewport until content breaks; for a reusable component, place it in its real container, resize that container, and use `container-type: inline-size` with `@container` when its layout should respond to the slot.
- Test realistic extremes: the longest labels, translated copy, long product or user names, empty and full lists, and text enlarged to 200% or with a larger default browser font.
- Prefer intrinsic layouts such as grid `auto-fit`/`minmax()`, flex wrapping, and sensible `max-width` values when they can adapt continuously without a breakpoint.
- Add a breakpoint just before the first failure point, document the content condition that requires it, and check the layout again at the boundaries and between them.

**How it works.** Start with a layout that is already usable at the narrowest real slot. Increase available width gradually and watch for the first sign of trouble: a heading orphan, a cramped card, a table cell that cannot wrap, or text that overflows its container. Add a rule that changes the layout at that point, using a viewport media query for the page or a container query for the component. Keep testing with realistic long content so the breakpoint protects the real design, not just the demo text.

```css
.card-shell { container-type: inline-size; }

/* Base card works in the narrowest slot */
.card { display: grid; gap: 1rem; }

/* The card reacts to its container, not the viewport */
@container (width >= 32rem) {
  .card { grid-template-columns: 8rem 1fr; }
}
```

**How it helps (Real-world use).** A profile card placed in both a wide main column and a narrow sidebar can switch from stacked to horizontal based on the sidebar width rather than the screen width. A pricing comparison can collapse labels early when the plan names are long or translated. A dashboard widget can keep a compact header until its own panel is wide enough for title, status, and action button to sit on one line.

**Common pitfalls.**
- **Wrong:** Resize only the browser viewport and assume a reusable card will always have the same width → **Why it breaks:** the same card may sit in a narrow sidebar on a wide desktop and fail there → **Right fix:** test the component in its actual slots and use a container query when its layout depends on its container.
- **Wrong:** Check only 375 and 1440 with short English demo copy → **Why it breaks:** mid-sized viewports, longer translations, and large text expose wrapping and overflow problems the two sizes miss → **Right fix:** test continuous widths, the longest realistic content, and 200% text scaling.
- **Wrong:** Add a breakpoint for every small visual wobble → **Why it breaks:** the stylesheet becomes hard to reason about and layouts jump unnecessarily → **Right fix:** first let intrinsic sizing and wrapping absorb small changes; add steps only when the structure genuinely needs to change.

---

### Concept 4 · LAY.05.04 — Fluid vs. Stepped Layout [P1]

> **In one line:** Let some values stretch smoothly with available space while layout structure changes in deliberate steps.

**What it is.** Fluid layout scales continuously with the available width: font sizes, spacing, gutters, and images grow or shrink gradually using values such as `clamp()`, percentages, and `vw` units. A `vw` unit is 1% of the viewport width, and `clamp(min, preferred, max)` keeps a value between a minimum and a maximum. Stepped layout changes in discrete jumps at breakpoints, such as a product grid moving from one column to two and then three columns.

**Why it matters.** Making everything fluid can produce tiny text on phones or oversized text on ultrawide screens, and viewport-only font sizing ignores the user's text-size preferences. Making everything stepped creates jumps at every width and can require too many breakpoints to keep columns comfortable. A good responsive layout uses fluid scaling for values that benefit from smooth change and stepped changes for structure that needs a clear new arrangement.

**What it does.**
- Use fluid ranges for headings, section spacing, gutters, and media while bounding both ends; include a `rem` term so browser zoom and user text-size settings still increase the text.
- Use stepped layout for structural changes such as column count, sidebar placement, card orientation, and navigation arrangement.
- Keep prose comfortable with a maximum measure around `65ch`, where `ch` is approximately the width of the `0` character in the current font; this prevents very long lines on wide screens.
- Test fluid values at the minimum and maximum viewport sizes and at 200% text, and test stepped layouts on both sides of each breakpoint.

| Aspect | Fluid layout | Stepped layout |
| --- | --- | --- |
| Behavior | Stretches continuously as space changes | Switches to a different arrangement at a breakpoint |
| Best for | Type, spacing, gutters, images, bounded widths | Column counts, sidebars, navigation, layout structure |
| Typical tools | `clamp()`, `%`, `vw`, container units | Media queries and container queries that change grid tracks |
| Main risk | Unreadable extremes or text that ignores user settings | Jarring jumps or too many breakpoints |
| Rule of thumb | Bound both ends and keep a `rem` term | Change the structure only when the content needs it |

**How it works.** The browser resolves fluid expressions against the available width, so a `clamp()` declaration increases smoothly between its minimum and maximum. A `rem` term in the preferred value lets the text respond to the user's root font-size setting or browser zoom instead of depending on `vw` alone. Structural rules then change the grid or flex arrangement at the chosen breakpoint, giving the content a new layout rather than shrinking the old one indefinitely.

```css
.card-grid { display: grid; gap: 1rem; grid-template-columns: 1fr; }
.hero__title {
  /* Bounded fluid type: 1.5rem minimum to 3rem maximum */
  font-size: clamp(1.5rem, 1rem + 2.5vw, 3rem);
  line-height: 1.1;
}
.hero__body { max-width: 65ch; } /* readable line length */
@media (width >= 48rem) { .card-grid { grid-template-columns: repeat(2, 1fr); } }
```

**How it helps (Real-world use).** A marketing hero can scale its headline and section padding smoothly between phone and desktop sizes, then switch its content from stacked to side-by-side at a breakpoint. A product listing can keep flexible card spacing while stepping from one column to two and then three. An article layout can use fluid headings and gutters while capping body text at a readable measure.

**Common pitfalls.**
- **Wrong:** Set a heading with `font-size: 6vw` and no `rem` bounds or preferred `rem` term → **Why it breaks:** text can become tiny on small screens, huge on wide screens, and ignore the user's text-size setting → **Right fix:** use `clamp()` with `rem` minimum and maximum values and a preferred value that includes `rem`.
- **Wrong:** Keep prose full-width on desktop or keep 12 columns squeezed onto a narrow phone → **Why it breaks:** long lines are hard to track, while 12 narrow columns become unreadable → **Right fix:** cap prose with `max-width: 65ch` and step the column count at content-driven breakpoints.
- **Wrong:** Make every property fluid → **Why it breaks:** spacing and alignment drift unpredictably and the layout never settles into a clear structure → **Right fix:** reserve fluid scaling for bounded type and spacing, and use stepped rules for structural layout changes.

**2027 / Browser note.** `clamp()` and viewport units are widely supported, so the main concern in 2027 is accessibility rather than availability: a preferred value made only from `vw` can ignore the user's text-size preference and fail WCAG 1.4.4 Resize Text at 200%. Keep `rem` bounds and a `rem` term in the preferred value, then test text scaling and zoom.

---

### Concept 5 · LAY.05.05 — Touch Targets and WCAG Target Size [P0]

> **In one line:** Make the area people can actually click or tap large and well spaced enough for thumbs, tremors, and imprecise pointers.

**What it is.** A touch target or pointer target is the entire interactive area a person can click, tap, or press, not just the visible icon or text. WCAG target sizes are measured in CSS pixels, the layout unit that also underlies CSS and can represent multiple device pixels on a high-density screen. WCAG AA is the standard conformance level that includes Success Criterion 2.5.8 Target Size (Minimum), requiring 24×24 CSS pixels with exceptions; WCAG AAA is the stricter level that includes 2.5.5 Target Size (Enhanced), requiring 44×44 CSS pixels.

**Why it matters.** Small, tightly packed controls cause mis-taps, activate the wrong action, and are especially difficult for people with limited dexterity, tremors, or large fingers. A 24×24 CSS pixel target meets the WCAG AA minimum when its exceptions apply, but 44×44 CSS pixels is a practical design target that makes important controls easier to use on touch screens. The clickable area must match what the design claims, so visual padding cannot be mistaken for a real target.

**What it does.**
- Measure the clickable box, not the glyph: a 20px icon inside a 44×44 button has a 44×44 target, while a 20px icon with only a 20×20 hit area does not.
- Meet WCAG 2.5.8 AA with 24×24 CSS pixels or an allowed exception, including the spacing exception for undersized targets.
- Aim for WCAG 2.5.5 AAA at 44×44 CSS pixels for important controls and follow platform guidance where it is larger; AAA does not have the spacing exception.
- Add padding or an expanded hit area, keep controls separated, use full-row click areas for list items and checkboxes, and keep a visible focus indicator.

| Standard or guidance | Recommended size | Level and notes |
| --- | --- | --- |
| WCAG 2.5.8 Target Size (Minimum) | 24×24 CSS px | AA; spacing, equivalent, inline, user-agent, and essential exceptions |
| WCAG 2.5.5 Target Size (Enhanced) | 44×44 CSS px | AAA; no spacing exception |
| Apple Human Interface Guidelines | 44×44 pt | Platform guidance for touch controls; points map closely to CSS pixels at default scale |
| Android and Material guidance | 48×48 dp | Platform guidance; dp is a density-independent layout unit, roughly 9 mm |
| Practical design target | 44×44 CSS px | Comfortable default for primary controls; AA floor is 24×24 CSS px |

**How it works.** The browser treats the target's clickable bounding box as the interactive area. For WCAG 2.5.8, an undersized target can pass through the spacing exception if a 24 CSS pixel diameter circle centered on its bounding box does not intersect another target or another undersized target's circle. Spacing helps, but enlarging the actual interactive box is usually more reliable: padding, a larger button, or an expanded hit area gives the pointer more room without shrinking the visible icon.

```css
.icon-button {
  display: inline-grid;
  place-items: center;
  inline-size: 44px; /* clickable box, not the icon size */
  block-size: 44px;
  border: 0;
  background: transparent;
}
.icon-button svg { inline-size: 20px; block-size: 20px; }
```

**How it helps (Real-world use).** A toolbar of icon-only controls can keep compact 20px icons while giving each button a 44×44 hit area with clear gaps. A settings list can make the entire row clickable for its checkbox or toggle instead of requiring a precise tap on a small box. A mobile bottom navigation can size each destination to at least 44×44 with a visible label and enough separation from its neighbors.

**Common pitfalls.**
- **Wrong:** Leave a 16×16 icon as a 16×16 hit area with only a 4px gap to the next control → **Why it breaks:** the undersized targets are too close for the 24px spacing circles to stay clear, so the row fails WCAG 2.5.8 AA → **Right fix:** enlarge the clickable area, expand the hit area, or add enough spacing so undersized targets do not overlap other targets or circles.
- **Wrong:** Assume a 24×24 button fails WCAG 2.5.8 AA → **Why it breaks:** 24×24 CSS pixels is the AA size requirement; the spacing exception applies to targets smaller than that, while 44×44 is the AAA enhanced size → **Right fix:** treat 24×24 as the AA floor and design to 44×44 for comfortable touch use and AAA-level practice.
- **Wrong:** Add visual padding but leave neighboring targets overlapping or touching → **Why it breaks:** overlapping hit areas cause the wrong control to activate and do not provide reliable separation → **Right fix:** make the actual interactive boxes large enough and keep space between separate controls.

**2027 / Browser note.** WCAG 2.2 is the current conformance baseline (W3C Recommendation since October 2023) and includes 2.5.8 at Level AA and 2.5.5 at Level AAA. Because target sizes are defined in CSS pixels, they remain stable across device pixel ratios; test the real clickable area at mobile widths and with touch input rather than assuming a small icon is an acceptable target.

---

### Concept 6 · LAY.05.06 — Mobile Navigation Patterns [P0]

> **In one line:** Use navigation patterns that fit one-handed phone screens while keeping every destination discoverable and reachable.

**What it is.** Mobile navigation patterns are ways to organize destinations on small screens, where a wide desktop top bar does not fit. A bottom navigation bar is a persistent bar along the bottom of the screen for 3–5 primary destinations, while a drawer is a side panel opened from a menu button for secondary or overflow destinations. Safe-area insets are extra screen-edge spacing reported by the device, such as the space needed for a home indicator; CSS reads them with `env(safe-area-inset-bottom, 0px)` and similar variables.

**Why it matters.** A nine-link desktop navigation bar either wraps into a tall stack or gets hidden behind an icon with no explanation. Users then cannot find key pages, and screen-reader users may not know what the icon does. Good mobile navigation balances thumb reach, clear labels, safe-area spacing, and accessible drawer behavior so navigation remains usable for touch, keyboard, and assistive technology.

**What it does.**
- Use a bottom bar for 3–5 primary destinations, with visible text labels, an active-state indicator, and touch targets at least 44×44 CSS pixels.
- Add `viewport-fit=cover` to the viewport meta tag and pad the bar with `env(safe-area-inset-bottom, 0px)` so it clears the home indicator; also reserve matching page space so the bar does not cover the last row of content.
- Put secondary or overflow links in a drawer opened by a labeled button such as "Menu," with `aria-expanded` reflecting its state.
- Manage drawer focus: move focus into the drawer when it opens, keep keyboard focus inside while it is modal, let Escape close it, return focus to the trigger, and ensure closed off-screen links are not still tabbable or exposed to assistive technology.

**How it works.** On small screens the page keeps its main content in one column while navigation shifts to patterns that match thumb reach and limited width. Primary destinations stay visible in the bottom bar; less frequent destinations live behind a clearly named trigger. The browser applies safe-area padding at the bottom edge, and the drawer uses real hidden state rather than only moving visually off-screen, so keyboard focus and screen-reader navigation cannot land on invisible controls.

```css
.mobile-nav {
  position: fixed;
  inset-inline: 0;
  bottom: 0;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  padding-bottom: env(safe-area-inset-bottom, 0px); /* home indicator */
  background: #fff;
  border-top: 1px solid #d0d7de;
}
```

**How it helps (Real-world use).** A banking app can keep Home, Payments, Cards, and Profile in a bottom bar while placing Settings and Help in a labeled drawer. A content site can keep a compact sticky search in the header and move its full section list into a drawer on phones. An e-commerce store can keep Search, Categories, Cart, and Account visible on mobile while placing shipping and policy links in the menu.

**Common pitfalls.**
- **Wrong:** Collapse nine top-level links into an unlabeled hamburger icon with no accessible name or expanded state → **Why it breaks:** users cannot tell what the icon opens, and screen-reader users cannot identify or operate it confidently → **Right fix:** use a visible or accessible "Menu" label, set `aria-expanded`, and keep the most important destinations visible in the bottom bar or header.
- **Wrong:** Put six or more destinations in the bottom bar with icon-only labels and no safe-area padding → **Why it breaks:** targets become cramped, destinations are hard to distinguish, and the home indicator can overlap the bar → **Right fix:** limit the bar to 3–5 primary destinations, show text labels, size targets for touch, and add safe-area padding plus content spacing.
- **Wrong:** Hide a closed drawer only by moving it off-screen while leaving its links focusable → **Why it breaks:** keyboard and screen-reader users can land on controls that are invisible on screen → **Right fix:** remove the closed drawer from the tab order and accessibility tree, trap focus while open, and return focus to the trigger when it closes.

**2027 / Browser note.** `env(safe-area-inset-*)` with `viewport-fit=cover` is widely supported in mobile browsers. In 2027, the practical risk is dynamic mobile UI—browser toolbars, split view, rotation, and the on-screen keyboard—so test the bar and drawer in both orientations and do not assume a fixed viewport height.

---

### Concept 7 · LAY.05.07 — Table Adaptation [P0]

> **In one line:** Adapt wide data tables to narrow screens without losing the row-and-column meaning that makes them understandable.

**What it is.** Table adaptation is the set of responsive patterns that keep a data table readable when there is not enough width for every column at its ideal size. A data table is a grid of cells whose `<th>` headers explain how each value relates to its row and column, and native HTML table elements expose those relationships to browsers and assistive technology. Common adaptation patterns are priority columns, horizontal scrolling with a sticky key column, and stacked row cards with visible labels.

**Why it matters.** Tables are often the hardest responsive element because their value depends on shared alignment across rows and columns. If a table is allowed to overflow, the whole page gains horizontal scrolling; if its text is squeezed to fit, values become unreadable; if columns are simply removed, data disappears. Conversions that restyle table elements as blocks or grid items can also strip table roles in some browser and screen-reader combinations, leaving users with a flat list of values and no header context.

**What it does.**
- Start with real table markup: `<caption>`, `<thead>`, `<tbody>`, `<tr>`, `<th scope="col">`, `<th scope="row">`, and `<td>`. Keep that structure unless a different pattern is clearly better for the table.
- Choose the adaptation per table rather than applying one global rule: use priority columns when a few secondary fields can move into expandable row details, horizontal scrolling when users must compare values across columns, and stacked cards for narrow row-by-row reading.
- For horizontal scrolling, wrap the table in a keyboard-focusable, labeled scroll region and keep headers or the key column visible with `position: sticky` and an opaque background.
- For stacked cards, keep a visible or programmatically available label for every value, preserve header associations, restore explicit table roles when changing `display`, and test with a screen reader; avoid this pattern when comparing columns is essential.

| Pattern | Best fit | Key rule and watch-out |
| --- | --- | --- |
| Priority columns | Tables with useful but secondary columns that can move into row detail or a toggle | Do not hide data without an equivalent way to reach it; avoid squeezing text to fit |
| Horizontal scroll with sticky key column | Wide comparison tables and financial or data grids | Use a labeled, focusable scroll region; keep the sticky column readable over scrolled cells |
| Stacked row cards with labels | Narrow screens where each record reads better as its own card | Changing table `display` can remove implicit roles in some browsers; preserve or restore table semantics and test with assistive technology |

**How it works.** The browser lays out the native table as a grid and gives assistive technology the relationship between header cells and data cells. A wrapper with `overflow-x: auto` lets that table scroll independently instead of forcing the whole page sideways. The wrapper needs `role="region"`, an accessible name, and `tabindex="0"` so keyboard users can focus it and scroll with arrow keys, while Safari still requires that explicit tab stop. A sticky key column uses the wrapper as its scroll container and stays visible while the other columns move beneath it. Wrap a native `<table>` in a container such as `<div class="table-scroll" role="region" aria-label="Orders" tabindex="0">`, then use:

```css
/* Wrapper is a named, focusable scroll region */
.table-scroll { overflow-x: auto; }

/* Keep the key row-header column visible while scrolling */
.table-scroll th[scope="row"] {
  position: sticky;
  inset-inline-start: 0;
  background: #fff;
}
```

**How it helps (Real-world use).** An orders or invoices table on a phone can keep the order number and status visible while secondary columns scroll horizontally inside the table region. A pricing comparison table can keep every plan aligned for comparison on tablets and switch to stacked cards only if the table is narrow enough for row-by-row reading. An admin data grid can use priority columns with a details toggle so less important fields remain available without squeezing the whole table.

**Common pitfalls.**
- **Wrong:** Set `display: block` on `<table>`, `<tr>`, `<th>`, and `<td>` so rows stack like cards, without restoring table semantics → **Why it breaks:** some browsers and screen readers stop exposing the table role, rows, and header associations, so values lose their column context → **Right fix:** keep native table markup or restore explicit `table`, `rowgroup`, `row`, `columnheader`, `rowheader`, and `cell` roles, then test with a real screen reader; for some reader-and-browser combinations even restored ARIA does not bring back full table navigation.
- **Wrong:** Wrap a wide table in `<div style="overflow-x: auto">` with no label or keyboard focus → **Why it breaks:** keyboard users cannot reach or scroll the clipped columns, and assistive technology does not know what the scrollable region contains → **Right fix:** add `role="region"`, an accessible name such as `aria-label="Orders"`, `tabindex="0"`, and a visible focus style.
- **Wrong:** Hide secondary columns with `display: none` when space gets tight and offer no other way to see them → **Why it breaks:** users on narrow screens lose data and functionality → **Right fix:** use priority-column details, a show-columns control, stacked labels for narrow layouts, or internal scrolling so every value remains reachable.

**2027 / Browser note.** Chrome 132+ and Firefox can make scroll containers without focusable children keyboard-focusable automatically, but Safari still requires an explicit `tabindex="0"`, so the labeled, focusable region remains the reliable pattern in 2027. Semantic risk remains the larger issue: changing `display` on table parts and some ARIA repairs can lose table navigation behavior in assistive technology, so test tables with actual screen readers rather than relying only on visual layout.

---

### Concept 8 · LAY.05.08 — Responsive Media [P1]

> **In one line:** Deliver the right image size, crop, and format for each layout while avoiding wasted bytes and layout shift.

**What it is.** Responsive media is the practice of serving and sizing images or video so they fit the space they occupy without being blurry, oversized, or badly cropped. `srcset` lists candidate image files; width descriptors such as `480w` and `960w` state each file's real width and work with `sizes` to describe how wide the image will appear, while density descriptors such as `1x` and `2x` choose a file for a particular screen density. `<picture>` with `<source media>` handles art direction or format selection, and CSS `object-fit` plus `object-position` control how the chosen image fills its box and where the crop is anchored.

**Why it matters.** A single large image wastes bandwidth on phones, while a small fixed image becomes blurry on high-density screens. Cropping with only `object-fit: cover` uses a center crop by default, which can cut off faces or important objects when the image changes orientation. Missing dimensions cause layout shift as images load, and lazy-loading the hero image delays the largest visible element. Responsive media keeps quality, bandwidth, framing, and stability intentional.

**What it does.**
- For resolution switching, use `srcset` with width descriptors and a matching `sizes` value that reflects the image's rendered width; use `x` descriptors for fixed-size images that only need density switching.
- Use `<picture>` with `<source media>` or `<source type>` when the crop or image composition should change by layout or when a modern format needs a fallback, and keep a complete `<img>` with `src` and `alt`.
- Control framing with `object-fit: cover` or `contain` paired with `object-position`, and reserve space with `width`/`height` attributes or `aspect-ratio` so loading does not shift the layout.
- Use `loading="lazy"` only for below-the-fold images that are not the Largest Contentful Paint element; use explicit `sizes` or, on lazy images with dimensions, `sizes="auto, fallback"` where supported. Keep hero and first-screen images eager.

**How it works.** The browser first chooses a `<picture>` source when media or type conditions match, then evaluates the image candidate list. With width descriptors, it estimates the space the image will occupy from `sizes` and the viewport, multiplies by screen density, and downloads a suitable candidate; with density descriptors, it uses the screen density directly and does not need `sizes`. The selected file is then scaled and cropped inside its CSS box by `object-fit` and `object-position`. Providing intrinsic dimensions lets the browser reserve the right shape before download.

```html
<picture>
  <source media="(width >= 48rem)" srcset="hero-wide.avif 1600w" sizes="100vw">
  <img src="hero-narrow.jpg"
       srcset="hero-narrow-480w.jpg 480w, hero-narrow-960w.jpg 960w"
       sizes="(width < 48rem) 100vw, 50vw"
       alt="Team planning session">
</picture>
<style>
  img { width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; object-position: 50% 30%; }
</style>
```

**How it helps (Real-world use).** A hero image can switch from a tight portrait crop on phones to a wide landscape composition on desktop using `<picture>` art direction, rather than cropping one wide image into an awkward vertical slice. A product-card grid can use width descriptors with `sizes` so a two-column phone layout downloads a much smaller file than a desktop three-column grid. Avatar or thumbnail images with fixed dimensions can use `x` descriptors to serve sharp files on high-density screens without oversized downloads.

**Common pitfalls.**
- **Wrong:** Use `srcset` with `480w` and `960w` descriptors but omit `sizes` → **Why it breaks:** the browser assumes the image occupies `100vw` and may choose a much larger candidate than the narrow card needs → **Right fix:** add a `sizes` value that matches the image's rendered width at each layout, or use `x` descriptors for fixed-size images.
- **Wrong:** Apply `object-fit: cover` to a portrait-to-landscape hero without `object-position` → **Why it breaks:** the default center crop can cut off faces or the top of a subject as the box changes shape → **Right fix:** set a focal point with `object-position`, or use `<picture>` to serve a separately composed crop.
- **Wrong:** Put `loading="lazy"` on the hero image or use `sizes="auto"` without `loading="lazy"` and dimensions → **Why it breaks:** lazy loading delays the main image, while `sizes="auto"` is ignored on eager images and can cause layout shift when dimensions are missing → **Right fix:** load the hero eagerly with explicit `sizes` and dimensions; use `sizes="auto, fallback"` only on lazy below-the-fold images with dimensions declared.

**2027 / Browser note.** `srcset`, `sizes`, `<picture>`, `object-fit`, `object-position`, and `loading="lazy"` are widely available. However, `sizes="auto"` on lazy images (`loading="lazy"`) is still limited as of late 2026: Chrome and Edge support it from version 126, Firefox from 150, and Safari 27 supports it only partially because of a defect affecting SVG images combined with `object-fit`. Include a fallback list such as `sizes="auto, 100vw"` with explicit dimensions, never use `sizes="auto"` on an eager or hero image, and recheck Safari support in 2027.

---

### Concept 9 · LAY.05.09 — Container vs. Viewport Queries [P1]

> **In one line:** Use media queries for the page and viewport, and container queries for components that need to adapt to the space they are given.

**What it is.** A viewport query — usually written with `@media` — tests the browser viewport or device environment, such as width, height, orientation, pointer type, or reduced-motion preference. A container query — written with `@container` — tests the size or style of the nearest ancestor that has been established as a query container, usually with `container-type: inline-size` on a wrapper; the wrapper can be named with `container-name`. This lets a reusable component respond to its actual slot, such as a narrow sidebar or modal, instead of the whole screen.

**Why it matters.** A card, form, or widget is usually written once and then placed in several locations: main column, sidebar, modal, dashboard tile, or split pane. Media queries only know the viewport width, so a card can look perfectly spacious on a wide desktop inside the main column and then break when the same card is placed in a narrow sidebar on that same desktop. Container queries make component layout self-contained and keep viewport queries focused on page-level structure.

**What it does.**
- Use media queries for page-level layout and global conditions: page columns, navigation shell, orientation, print, `hover`, `pointer`, and `prefers-reduced-motion`.
- Use container queries for component layout. Set `container-type: inline-size` on a block wrapper that gets its width from the layout, optionally give it `container-name`, and write `@container (width >= 32rem)` rules for its descendants.
- Remember that a container query styles descendants, not the container itself; style the wrapper with a normal selector or with a query on an outer container. Use `container-type: size` only when both axes are defensible and the height is not content-driven.
- Keep a complete base style outside the query so the component still reads well when a browser does not support container queries, and use container units such as `cqi` carefully for component-relative sizing, pairing type with `rem` so user text scaling still works.

| Question | Viewport or media query | Container query |
| --- | --- | --- |
| What it measures | The viewport and device environment, such as width, height, orientation, hover, pointer, or reduced motion | The nearest eligible ancestor container's size or style |
| Typical scope | Page shells, global navigation, print, and input preferences | Reusable cards, panels, forms, widgets, and table wrappers |
| Setup | `@media (width >= 64rem)` with `.page { grid-template-columns: 16rem 1fr; }` | `container-type: inline-size` on a wrapper, then `@container (width >= 32rem)` with `.card { grid-template-columns: 8rem 1fr; }` |
| What it can style | Matching elements anywhere in the page | Descendants of the container, not the container itself |
| Main risk | Assuming every component gets the same width as the viewport | Forgetting containment sizing effects or nesting queries against the wrong container |
| Supporting pattern | Page-level layout and global conditions | A complete base component that is enhanced inside the query |

**How it works.** When the browser evaluates `@container`, it walks upward from the element being styled to the nearest ancestor that matches the query and has an eligible container. Setting `container-type: inline-size` applies inline-size containment to that wrapper, so its inline size is independent of its descendants and must come from the surrounding layout; this is why containers belong on block wrappers, not fit-content inline elements. `@media` always looks outward at the viewport or device environment, while `@container` looks at the component's local slot.

```css
/* Viewport query: page-level layout changes */
@media (width >= 64rem) {
  .page { grid-template-columns: 16rem 1fr; }
}

/* Container query: the card responds to its own slot */
.card-slot { container-type: inline-size; }
@container (width >= 32rem) {
  .card { grid-template-columns: 8rem 1fr; }
}
```

**How it helps (Real-world use).** A profile card can stack its avatar and text in a narrow sidebar, then switch to a horizontal layout in the main feed, with one component stylesheet and no page-specific overrides. A filter form can move from two columns to one when its modal container gets narrow, even on a wide desktop. A data-table shell can use the table wrapper as a container so stacked-card controls appear based on the space the table actually receives rather than the browser window.

**Common pitfalls.**
- **Wrong:** Use a viewport media query to decide a reusable card's layout, assuming wide screen means wide card → **Why it breaks:** the card may sit in a narrow sidebar or modal on a wide viewport and become cramped → **Right fix:** put `container-type: inline-size` on the card's wrapper and use `@container` for the component's internal layout.
- **Wrong:** Try to style the container itself inside its own `@container` rule → **Why it breaks:** container queries match descendants, so the container element is not styled by its own query → **Right fix:** style the container with a normal selector, move the query to a parent container if the container itself must change, or target an inner wrapper.
- **Wrong:** Add `container-type: inline-size` to every element, or to a `fit-content` inline box without a defined width → **Why it breaks:** containment changes sizing assumptions and unnecessary containers add complexity and style work → **Right fix:** establish containers at real component layout boundaries with a width supplied by the parent layout.

**2027 / Browser note.** Size container queries and container query units are Baseline widely available since August 14, 2025, supported from Chrome and Edge 105+, Firefox 110+, and Safari 16+, so they are safe as a primary component-layout tool in 2027. Container style queries for custom properties became newly available around May 2026 (Chrome and Edge 111+, Firefox 151+, Safari 18+), but ordinary-property style queries, range style queries, `scroll-state()`, and anchored queries remain uneven across engines; use a complete base style and treat those newer features as progressive enhancement.

---

### Concept 10 · LAY.05.10 — Zoom and Text Scaling [P0]

> **In one line:** Make content survive browser zoom, enlarged text, and narrow reflow without clipping, overlap, or two-dimensional scrolling.

**What it is.** Zoom and text scaling are two related ways users enlarge content: browser zoom scales CSS pixels and reduces how many CSS pixels fit in the viewport, while text scaling or a larger default font size increases text relative to the boxes around it. WCAG 1.4.4 Resize Text (AA) asks that text can be resized up to 200% without loss of content or functionality. WCAG 1.4.10 Reflow (AA) asks that vertical content reflow at a width equivalent to 320 CSS pixels — the equivalent of a 1280 CSS pixel viewport at 400% zoom — without two-dimensional scrolling, except for content that genuinely requires a two-dimensional layout; horizontally scrolling content is checked at 256 CSS pixels height.

**Why it matters.** Responsive design is not only about phone widths; many low-vision users zoom desktop browsers or set larger system and browser text sizes. Fixed-height buttons, fixed-width cards, `overflow: hidden`, and `white-space: nowrap` that look fine at normal size can clip labels, overlap controls, or hide content when text grows. At high zoom, a page that forces horizontal scrolling makes every line hard to track and can hide navigation and action buttons.

**What it does.**
- Use relative `rem` or `em` units for type and text-related spacing, unitless `line-height`, and wrapping-friendly layouts; replace fixed heights on text containers with `min-height` and allow `overflow-wrap: anywhere` for long words or URLs.
- Test WCAG 1.4.4 with text enlarged to 200%: labels, buttons, errors, and navigation must remain visible, readable, and operable without loss.
- Test WCAG 1.4.10 at a viewport 320 CSS pixels wide (equivalent to 400% zoom on a 1280px viewport) and at 256 CSS pixels height for horizontal content: normal content should scroll in one direction only, with wide tables, maps, code, or media scrolling inside their own containers when needed.
- Do not disable zoom with `user-scalable=no` or `maximum-scale=1`; keep sticky or fixed chrome compact, let dialogs scroll internally, and test text-only scaling and larger default browser font sizes separately from page zoom.

**How it works.** When the user zooms the page, the browser scales CSS pixels, so fewer CSS pixels fit in the viewport and responsive rules at narrower widths begin to apply. When the user changes text size or uses text-only scaling, the viewport width may stay the same while `rem` and `em` text grows, which is why text containers need to grow or wrap instead of relying on fixed dimensions. At the reflow width, the main layout should stack into a single readable column, while content that is inherently two-dimensional gets its own internal scroll region.

```css
/* Text can grow and wrap without being clipped by a fixed box */
.alert {
  min-height: 3rem;
  padding: 0.75rem 1rem;
  font-size: 1rem; /* rem follows user text settings */
  overflow-wrap: anywhere; /* long words and URLs wrap */
}
```

**How it helps (Real-world use).** A settings form with long validation errors should still show complete messages and usable fields when text is enlarged to 200%. A checkout modal should fit a narrow reflow viewport with its content scrolling internally rather than pushing the confirm button off-screen. A wide invoice table can scroll inside its table region at 400% zoom while the rest of the page stays in one vertical reading column.

**Common pitfalls.**
- **Wrong:** Give buttons and badges a fixed `height` with `overflow: hidden` → **Why it breaks:** enlarged or wrapped text is clipped or overlaps adjacent content → **Right fix:** use `min-height`, padding, and wrapping so the box grows with its content.
- **Wrong:** Add `user-scalable=no` or `maximum-scale=1` to the viewport meta tag to keep a mobile layout stable → **Why it breaks:** users who need magnification cannot pinch zoom, and the page becomes harder to read → **Right fix:** remove the zoom restriction and make the layout reflow cleanly at enlarged sizes.
- **Wrong:** Test only 200% page zoom and assume the page meets WCAG 1.4.10 → **Why it breaks:** the reflow criterion requires checking a 320 CSS pixel wide viewport equivalent to 400% zoom and confirming there is no two-dimensional page scrolling → **Right fix:** test 200% text for 1.4.4 and 400% zoom or 320 CSS pixels wide for 1.4.10, then fix horizontal overflow, fixed widths, and oversized chrome.

**2027 / Browser note.** WCAG 2.2 remains the current conformance baseline in 2027, including 1.4.4 Resize Text at 200% and 1.4.10 Reflow at 320 CSS pixels wide and 400% zoom (with 256 CSS pixels height for horizontal content). CSS pixels remain the stable measurement unit across device density; test real browser zoom, text-only zoom, and larger default font settings rather than relying on a single desktop viewport.

---

### Concept 11 · LAY.05.11 — Landscape and Split View [P2]

> **In one line:** Design for short heights and narrow split-screen windows, not only for portrait phone widths and desktop heights.

**What it is.** Landscape and split view describe constrained viewports where height is limited or the app receives only part of the screen. Landscape means width is greater than height, so a short portrait size such as 360×640 CSS pixels (width × height) is portrait, while 640×360 is the corresponding landscape size; split view is a multitasking arrangement where an app gets half or a fraction of the display width. Dynamic viewport units describe mobile browser chrome: `svh` is the small viewport height with toolbars showing, `lvh` is the large viewport height with toolbars hidden, and `dvh` is the current dynamic height, while `vh` traditionally behaves like the large viewport on mobile.

**Why it matters.** A layout that works in portrait can hide its call to action or modal buttons in landscape because there is little vertical space. On mobile, `100vh` heroes and overlays can be taller than the visible screen while the address bar is showing, leaving the bottom of the content behind browser chrome. Split view combines limited width with limited height, so fixed desktop assumptions fail, and on-screen keyboards can reduce usable height further. Landscape testing catches these problems before users encounter them while rotating a device or using multitasking.

**What it does.**
- Test a short landscape viewport such as 640×360 CSS pixels (width × height), plus 50/50 split view and rotated phone or tablet states; check heroes, sticky headers, drawers, and modals.
- Use `svh` with a preceding `vh` fallback for content that must fit on initial load, such as a hero or first-screen call to action; use `dvh` for app shells and overlays that should track the visible viewport as toolbars move; use `lvh` for decorative backgrounds that may extend under browser chrome.
- Avoid `100vh` for critical full-height content on mobile. Give modals and sheets `max-height` with `overflow-y: auto` so actions remain reachable even when height is short.
- Keep sticky navigation compact, respect safe-area insets, and use responsive reflow instead of fixed minimum widths; test on-screen keyboard states separately because viewport units do not automatically account for the keyboard.

**How it works.** Mobile browsers may show or hide the address bar and bottom toolbar as the user scrolls, changing the visual viewport height. `vh` on mobile historically matches the large viewport with those bars hidden, so a `100vh` section can be taller than what the user sees when the page first loads. `svh` assumes the toolbars are visible and stays stable, `dvh` changes with the current viewport as toolbars move, and `lvh` assumes the maximum viewport. For scrolling page sections, `svh` avoids layout movement while providing a reliable initial fit; for overlays, a `max-height` plus internal scrolling keeps the close and confirm actions reachable.

```css
.booking-modal {
  /* Fallback for legacy browsers, then dynamic viewport height */
  max-height: 90vh;
  max-height: 100dvh;
  overflow-y: auto;
  overscroll-behavior: contain;
}
```

**How it helps (Real-world use).** A mobile checkout modal can open in landscape and scroll its own contents while the confirm button stays reachable. A marketing hero can set `min-height: 100svh` with a `vh` fallback so its headline and CTA fit on first load while mobile browser bars are visible. A tablet app in 50/50 split view can reflow its sidebar and content into stacked panels rather than clipping controls or squeezing two panes into an unusable width.

**Common pitfalls.**
- **Wrong:** Label `360×640` as a landscape test size → **Why it breaks:** 360 wide by 640 tall is portrait, so the real short-height landscape case goes untested → **Right fix:** test `640×360` CSS pixels (width × height) and verify modals, heroes, and navigation in that short-height viewport.
- **Wrong:** Use `min-height: 100vh` for a hero with a bottom-aligned CTA → **Why it breaks:** mobile `vh` uses the large viewport, so the CTA can hide behind the address bar or bottom toolbar when the page loads → **Right fix:** keep a `vh` fallback declaration where legacy support matters, then use `100svh` for first-screen fit and reserve `dvh` for surfaces that should track the visible viewport.
- **Wrong:** Give a dialog a fixed `height: 100vh` or center it vertically with no maximum height → **Why it breaks:** content and buttons can extend off-screen in landscape or when a keyboard opens → **Right fix:** use `max-height` with `overflow-y: auto` and keep modal actions visible or reachable with internal scrolling.

**2027 / Browser note.** `svh`, `lvh`, and `dvh` are Baseline widely available since June 5, 2025, supported from Chrome and Edge 108+, Firefox 101+, and Safari 15.4+, so they are safe in 2027 with a `vh` fallback only for legacy browsers. Dynamic toolbars, split view, and on-screen keyboards still require real-device testing because viewport units do not capture the keyboard by default and emulation does not reproduce every mobile browser behavior.

---

### Concept 12 · LAY.05.12 — Responsive Testing Matrix [P0]

> **In one line:** Verify the layout across a planned set of sizes, zoom levels, inputs, and preferences instead of trusting a single screenshot.

**What it is.** A responsive testing matrix is a repeatable set of viewport sizes, zoom and text settings, input types, and user preferences used to verify a layout before release. It uses reference widths such as 320, 360, 768, 1024, 1280, and 1920 CSS pixels, plus short landscape sizes such as 640×360, split view, 200% text, and 400% zoom for the 320 CSS pixel reflow check. The matrix turns responsiveness and accessibility into observable pass conditions rather than subjective impressions.

**Why it matters.** Teams often test one desktop viewport and one phone width, then ship layouts that break at 320, in landscape, under 400% zoom, with touch input, or for keyboard and screen-reader users. Each untested state hides a different class of bug: clipped text, horizontal page scrolling, overlapping controls, inaccessible scroll regions, or motion that ignores user preferences. A matrix makes coverage visible, repeatable, and easier to review in a pull request or pre-release checklist.

**What it does.**
- Test the reference widths and the widths between them with real content, including long labels and translations; include 320 for reflow and 640×360 landscape as required checks, not optional extras.
- Test both text enlargement and page zoom: 200% text for WCAG 1.4.4 and 400% zoom or a 320 CSS pixel wide viewport for WCAG 1.4.10, checking for clipping, overlap, hidden controls, and unintended two-dimensional page scrolling.
- Test interactions and input modes at each key size: keyboard tab order, Escape and focus return, screen-reader names and table semantics, touch target size and spacing, `pointer: coarse` or `hover: none` touch behavior, and `prefers-reduced-motion`.
- Record the viewport or setting where a problem appears, fix the layout rather than only the screenshot, and repeat the matrix on real devices for safe areas, touch, rotation, and on-screen keyboard behavior.

| Check | Viewport or setting | What must pass |
| --- | --- | --- |
| Reflow (WCAG 1.4.10) | 320 CSS px wide, equivalent to a 1280 px viewport at 400% zoom | No two-dimensional scrolling for normal content and no loss of content or function |
| Small phone | 360 CSS px portrait | Readable text, reachable controls, and no horizontal page overflow |
| Tablet, laptop, desktop | 768, 1024, 1280, and 1920 CSS px | Layout steps cleanly between widths with no clipping or overlap |
| Short landscape | 640×360 CSS px (width × height) | Hero, navigation, and dialogs fit; dialogs scroll internally when needed |
| Split view | 50/50 split or resized narrow window | Both width and reduced height remain usable; content reflows |
| Text resize (WCAG 1.4.4) | 200% text size | No clipped or lost text; controls remain visible and operable |
| Input and motion | `pointer: coarse`, keyboard, `hover: none` touch, `prefers-reduced-motion: reduce` | Touch targets and spacing work; focus is visible; motion is reduced |
| Zoom and height | 400% browser zoom and 256 CSS px height for horizontal content | Content remains reachable with one-direction scrolling or allowed internal scrolling |

**How it works.** Start with the narrowest required width and move upward through the reference widths, watching for overflow, clipping, awkward wrapping, and unreadable line lengths. At each key width, exercise the interactive parts: open the drawer, open and close dialogs, tab through controls, check focus return, and inspect tables and navigation with a screen reader. Then repeat with 200% text, 400% zoom, landscape, and reduced-motion settings, logging each failure with its exact viewport or setting so it can be reproduced after the fix.

```css
/* Input-specific behavior verified by the testing matrix */
@media (pointer: coarse) {
  .icon-button { min-inline-size: 44px; min-block-size: 44px; }
}

/* Confirm motion is removed when the user asks for less */
@media (prefers-reduced-motion: reduce) {
  .drawer { transition: none; }
}
```

**How it helps (Real-world use).** A checkout release checklist can run the matrix on every form step, catching a landscape modal that hides its Pay button and a 320px error message that clips. A design-system pull request can test a reusable card in wide and narrow containers at 200% text before merging. A pre-launch accessibility pass can combine 400% zoom on a wide table with keyboard scrolling and screen-reader navigation to confirm the table remains usable.

**Common pitfalls.**
- **Wrong:** Ship after checking only a desktop screenshot and one phone width → **Why it breaks:** intermediate widths, short landscape, text scaling, zoom, touch, and keyboard states are never exercised → **Right fix:** run the full matrix on real content and record each viewport and setting tested.
- **Wrong:** Test 360 CSS pixels wide and 200% text, then skip 320 and 400% zoom → **Why it breaks:** the WCAG 1.4.10 reflow check at 320 CSS pixels (or 400% zoom equivalent) is missed, so page-level horizontal scrolling and clipping can reach production → **Right fix:** add 320 CSS pixels wide and 400% zoom to the release checklist, and specifically test 640×360 landscape.
- **Wrong:** Check only mouse interactions and ignore touch, keyboard, reduced motion, and assistive technology → **Why it breaks:** small touch targets, hover-only behavior, missing focus indicators, complex tables without preserved semantics, and unavoidable motion all pass unnoticed → **Right fix:** include `pointer: coarse` and `hover: none` behavior, keyboard navigation, screen-reader checks, and `prefers-reduced-motion` in the same test pass.

**2027 / Browser note.** WCAG 2.2 remains the current baseline in 2027: 1.4.4 Resize Text (200% text), 1.4.10 Reflow (320 CSS pixels wide or 400% zoom equivalent), and 2.5.8 Target Size (Minimum) should stay in the matrix alongside landscape, split view, dynamic viewport units, and reduced-motion checks. Media queries for `pointer`, `hover`, and `prefers-reduced-motion` are widely supported, but real devices are still needed to catch touch behavior, safe-area insets, on-screen keyboards, and mobile browser chrome differences.

### Authoritative Sources for Section 5

- https://www.w3.org/TR/WCAG22/
- https://www.w3.org/WAI/WCAG22/Understanding/reflow
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced
- https://www.w3.org/WAI/standards-guidelines/act/rules/0ssw9k
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Media_queries/Using
- https://webstatus.dev/features/media-query-range-syntax
- https://web-platform-dx.github.io/web-features-explorer/features/media-query-range-syntax
- https://html.spec.whatwg.org/multipage/images.html
- https://webstatus.dev/features/sizes-auto
- https://web-platform-dx.github.io/web-features-explorer/features/sizes-auto/
- https://webkit.org/blog/18325/webkit-features-for-safari-27-0/
- https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Containment/Container_queries
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@container
- https://web-platform-dx.github.io/web-features-explorer/features/container-queries/
- https://webstatus.dev/features/container-style-queries
- https://web.dev/blog/viewport-units
- https://web-platform-dx.github.io/web-features-explorer/features/viewport-unit-variants
- https://developer.chrome.com/blog/keyboard-focusable-scrollers
- https://bugs.webkit.org/show_bug.cgi?id=277290

## §6 Container queries, subgrid, :has() — 11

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

## §7 Fluid sizing and intrinsic layout — 9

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

## §8 Page shells: sidebar, holy grail, dashboard — 8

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
