# D04 · §1 Normal flow, display, formatting contexts — 11 concepts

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
