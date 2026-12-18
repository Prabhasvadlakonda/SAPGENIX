# D04 · §5 Responsive strategy & breakpoints — 12 concepts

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
