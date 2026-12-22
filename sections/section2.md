# HTML §2 — Semantic elements and landmark structure — deep reference

**Scope.** Deep reference for the ten concepts in §2 of `02-html-semantics.md`:

- `HTML.02.01` header/nav/main/footer `[P0]`
- `HTML.02.02` section vs div `[P1]`
- `HTML.02.03` article `[P1]`
- `HTML.02.04` aside `[P2]`
- `HTML.02.05` Heading hierarchy `[P0]`
- `HTML.02.06` Landmark completeness `[P1]`
- `HTML.02.07` button vs link `[P0]`
- `HTML.02.08` Lists for lists `[P1]`
- `HTML.02.09` figure and figcaption `[P2]`
- `HTML.02.10` details/summary `[P1]`

**Source.** §2, lines 554–565, in `reference/02-html-semantics.md`.

**Relationship to other files.** This is a separate deep-reference companion to `HTML-02-semantic-elements-landmark-structure-detailed-reference.md`; the existing detailed reference remains unchanged.

**Last updated.** 2026-12-17.

**Status.** Study/reference file. Native HTML semantics, ARIA mappings, and browser/screen-reader behavior should be verified against current official documentation and assistive-technology testing.

---

## How to read this reference

Each concept covers:

1. **Precise definition** — standards-grounded wording.
2. **Plain-language model** — the mental model.
3. **Why / mechanism** — what the browser and assistive technology do.
4. **When / where** — scope and placement.
5. **If omitted** — what breaks or is lost.
6. **Failure modes** — common implementation errors and overstatements.
7. **Example** — minimal usable markup.
8. **Verification** — how to check it.
9. **Related** — cross-links to other concepts.

---

## At a glance

| ID | Priority | Core semantics | Main failure |
|---|---|---|---|
| `HTML.02.01` | P0 | Page landmarks and regions | Div soup; unnamed duplicate navs; misplaced `main` |
| `HTML.02.02` | P1 | Thematic grouping vs generic wrapper | Unnamed `section`; `section` used as a styling div |
| `HTML.02.03` | P1 | Self-contained, distributable content | Whole page or unrelated cards wrapped in `article` |
| `HTML.02.04` | P2 | Complementary/tangential content | Primary navigation hidden in `aside` |
| `HTML.02.05` | P0 | Structural heading hierarchy | `h4` chosen because it “looks right” |
| `HTML.02.06` | P1 | Complete, named landmarks + bypass | No skip link; unnamed duplicate landmarks |
| `HTML.02.07` | P0 | Native actions vs navigation | Clickable `div`; `a` used as button |
| `HTML.02.08` | P1 | List grouping, count, and sequence | Div/`<br>` lists; CSS stripping list semantics |
| `HTML.02.09` | P2 | Bound figure and caption | Caption orphaned from image; `figcaption` outside `figure` |
| `HTML.02.10` | P1 | Native disclosure widget | Custom accordion missing focus, keyboard, and state |

---

## Precision baseline

| Original / common wording | Precise correction |
|---|---|
| “`header`/`footer` scoped to section or page” create landmarks | Page-level `header`/`footer` expose `banner`/`contentinfo`; nested inside `article`/`aside`/`main`/`nav`/`section` they generally do not. |
| “`section` implies a named region in the outline” | The HTML outline algorithm is not used. `section` maps to `region` only when it has an accessible name; a heading inside does not name it automatically. |
| “`article` cards with their own heading” / “whole page wrapped for SEO” | `article` is for self-contained, distributable content. Headings are recommended, not mechanically required. Wrapping page chrome in `article` gives no SEO boost. |
| “`aside` for ads/pull quotes” | Only when genuinely complementary/tangential; multiple asides need names; primary navigation belongs in `nav`. |
| “Never skip heading levels” | Avoid skipping levels as a structural best practice; skipped levels can confuse navigation but are not automatically a standalone WCAG failure. Style with CSS, never choose levels by font size. |
| “`header, nav, main, footer, plus search and form`” | Use landmarks where meaningful; `form` is a landmark only when named; repeated landmarks need accessible names; landmarks supplement, not always replace, a skip link. |
| “`button` for actions, `a href` for navigation” | A link needs `href`; buttons activate with Enter/Space, links with Enter and browser affordances such as middle-click/new-tab/copy-link. Specify `button type`. |
| “Lists announce item count” | Lists expose grouping/count/sequence, but `list-style: none` can strip semantics in Safari/VoiceOver; add `role="list"` to restore. Use `ol` when order matters. |
| “`figure` binds media to description” | `figure` is self-contained content beyond media (charts, diagrams, code samples). `figcaption` must be first or last child, at most one; it does not replace image `alt`. |
| “Custom accordion missing `aria-expanded` and arrow keys” | Native `details`/`summary` provides keyboard and expanded state. Custom failure is primarily missing focusable control, Enter/Space toggle, and `aria-expanded`/state. Arrow keys are only required for composite patterns that define them. |

---

# `HTML.02.01` — header/nav/main/footer `[P0]`

## Precise definition

These native elements identify major page regions and map to landmarks in the accessibility tree:

- `<header>` — introductory content for its nearest ancestor sectioning content or page. At page level it maps to `banner`.
- `<nav>` — a block of navigation links; maps to `navigation`.
- `<main>` — the dominant content of the document; maps to `main`.
- `<footer>` — closing/related metadata for its nearest ancestor; at page level it maps to `contentinfo`.

Only one visible `<main>` is allowed. `main` must not be nested inside `article`, `aside`, `footer`, `header`, or `nav`. Multiple `<nav>` landmarks need accessible names (`aria-label` or `aria-labelledby`) to be distinguishable.

## Plain-language model

The page’s **structural rooms**: header and footer are the building entrance/exit, navigation is the directory, and main is the room the visitor came for. Assistive technology can jump directly between rooms.

## Why / mechanism

Accessibility APIs expose landmarks so screen-reader, voice-control, and keyboard-extension users can jump to regions instead of tabbing through repeated chrome. Nested `header`/`footer` inside `article`/`aside`/`main`/`nav`/`section` belong to that content and generally lose the page-level `banner`/`contentinfo` mapping. Native elements already carry their roles; redundant `role` attributes are unnecessary.

## When / where

Use on the page shell of every full page and framework layout: site `header` with primary `nav`, one `main`, site `footer` with secondary `nav`. Use section-scoped `header`/`footer` inside `article`/`section` for their internal content, knowing they are not page landmarks.

## If omitted

- Div soup with no jump targets.
- Repeated navigation and chrome must be traversed linearly.
- Unnamed duplicate `nav` landmarks are indistinguishable.
- Missing/duplicated `main` makes the dominant content unclear.

## Failure modes

- Multiple visible `main` elements.
- `main` nested inside page chrome or sectioning content.
- Multiple `nav`s without accessible names.
- Expecting a nested `header`/`footer` to expose `banner`/`contentinfo`.
- Wrapping empty or irrelevant boxes in landmarks.
- Adding redundant `role="banner"` / `role="main"` / `role="navigation"` attributes.

## Example

```html
<body>
  <a class="skip-link" href="#main">Skip to main content</a>

  <header>
    <a href="/" aria-label="Northwind home">Northwind</a>
    <nav aria-label="Primary">
      <ul>
        <li><a href="/pricing">Pricing</a></li>
        <li><a href="/docs">Docs</a></li>
      </ul>
    </nav>
  </header>

  <main id="main" tabindex="-1">
    <h1>Pricing</h1>
    <p>…</p>
  </main>

  <footer>
    <nav aria-label="Footer">
      <ul>
        <li><a href="/privacy">Privacy</a></li>
        <li><a href="/terms">Terms</a></li>
      </ul>
    </nav>
  </footer>
</body>
```

## Verification

- Accessibility tree/landmark list shows `banner`, named `navigation`, `main`, and `contentinfo`.
- Exactly one visible `main`.
- Repeated `nav` landmarks have distinct accessible names.
- Nested `header`/`footer` are not exposed as page-level landmarks.
- A skip link reaches `main` and is first in tab order where provided.

## Related

`HTML.02.06` landmark completeness, `HTML.02.02` section vs div, `HTML.02.04` aside, `HTML.02.08` lists, WCAG 2.4.1 Bypass Blocks.

---

# `HTML.02.02` — section vs div `[P1]`

## Precise definition

`<section>` represents a thematic grouping of content, typically with a heading. It maps to the `region` landmark only when it has an accessible name (`aria-label`, `aria-labelledby`, or another valid naming mechanism). An unnamed `section` is generic in the accessibility tree.

`<div>` is a generic container with no semantic meaning, used for styling, layout, and scripting.

## Plain-language model

A `section` is a **named chapter/section** of the page. A `div` is an **empty box** for arranging visuals.

## Why / mechanism

Naming a section exposes a `region` landmark that users can jump to in a landmark list. The heading inside does **not** automatically name the section; use `aria-labelledby` pointing at the heading or an `aria-label`. The old HTML5 outline algorithm was never implemented by browsers/screen readers; headings, not `section` nesting, define the semantic heading hierarchy. Too many named regions clutter landmark navigation.

## When / where

- Use `section` when content forms a named, thematic block users would want to navigate to: “Billing”, “Comments”, “Filters”, “Plans”.
- Use `div` for pure layout, grid/flex wrappers, visual cards, spacing, and generic grouping.
- Use `article` instead when the content is self-contained/distributable.

## If omitted / misused

- Div-only markup loses semantic grouping and landmark access.
- Overusing `section` creates noisy or unnamed regions.
- Relying on the outline algorithm produces expectations browsers do not fulfill.

## Failure modes

- `<section>` with no accessible name.
- `<section>` used purely as a styling wrapper.
- Assuming a heading inside automatically names the section.
- Relying on the HTML5 outline algorithm.
- Missing headings inside sections that need structure.
- Too many `region` landmarks.
- Using `div` for a clearly named major region.

## Example

```html
<section aria-labelledby="billing-title">
  <h2 id="billing-title">Billing</h2>
  <p>…</p>
</section>

<div class="card-layout">
  <div class="card">…</div>
</div>
```

## Verification

- Accessibility tree exposes a named `region` only for sections intended to be landmarks.
- Generic wrappers remain generic (`div`).
- The section’s accessible name comes from `aria-labelledby`/`aria-label`, not by assumption from the heading.
- Headings exist and heading order is logical.
- Landmark count remains manageable.

## Related

`HTML.02.05` headings, `HTML.02.01` landmarks, `HTML.02.03` article, `HTML.02.06` landmark completeness.

---

# `HTML.02.03` — article `[P1]`

## Precise definition

`<article>` represents a self-contained composition that is independently distributable or reusable: a blog post, news story, comment, forum post, product card with its own content, or widget. Articles may be nested; for example, comments nest inside a post.

`article` is a document-structure role, not a landmark. A heading/accessible name is strongly recommended so users can identify each article.

## Plain-language model

A **standalone item** that could be syndicated, reposted, or understood without the rest of the page. If you could move it to another page and it would still make sense, `article` may fit.

## Why / mechanism

Exposes the `article` role so assistive technology can navigate/list articles. Nested articles express relationships such as post → comment. A `header`/`footer` inside an article belongs to that article and is not a page-level `banner`/`contentinfo` landmark.

## When / where

- Blog/news posts, comments, forum replies, feed items, documentation entries.
- Cards only when the card itself is an independent content unit with its own heading/content.
- Do not use for page chrome, layout columns, or arbitrary visual cards that are not independently meaningful.

## If omitted / misused

- AT loses article grouping/navigation.
- `section` and `article` blur together.
- Wrapping the entire page (including nav/footer) in `article` confuses structure.
- Wrapping every visual card in `article` dilutes the semantic meaning.

## Failure modes

- Whole page/chrome wrapped in `article` “for SEO” — there is no ranking boost.
- Every visual card marked `article`.
- Article without a heading or accessible name.
- Comments not nested inside the parent article.
- Claiming `article` improves search rankings.
- Duplicate/conflicting article nesting.

## Example

```html
<main>
  <article>
    <h1>Invoice automation for freelancers</h1>
    <p>…</p>

    <section aria-labelledby="comments-title">
      <h2 id="comments-title">Comments</h2>

      <article>
        <h3>Comment by Alex</h3>
        <p>…</p>
      </article>
    </section>
  </article>
</main>
```

## Verification

- Accessibility tree exposes `article` structure.
- Each article has a recognizable heading or accessible name.
- Nested comments are inside the parent article.
- Page landmarks remain outside article content where appropriate.
- The independence test passes: the article would still make sense if distributed alone.

## Related

`HTML.02.01` header/footer scope, `HTML.02.02` section, `HTML.02.05` headings.

---

# `HTML.02.04` — aside `[P2]`

## Precise definition

`<aside>` represents content tangentially related to the surrounding content — complementary information that could be removed while the main content still makes sense. It exposes the `complementary` landmark. Multiple asides should be named to be distinguishable.

## Plain-language model

A **sidebar note** that adds context but is not the main story: related links, supplementary information, a pull quote, or an ad in a supporting role.

## Why / mechanism

Exposes the `complementary` landmark so users can jump to supplementary content. Naming multiple asides (e.g., “Related links”, “Advertisement”) prevents ambiguity. Nested asides relate to the containing section/article.

## When / where

- Related links, supplementary notes, glossary sideboxes, author bio when supplementary, pull quotes, ads when genuinely tangential.
- Do not use for the main content, primary navigation, filters, or generic layout columns.

## If omitted / misused

- Losing complementary grouping is minor; misusing it is worse.
- Critical navigation hidden in `aside` is not exposed as `navigation`.
- Overusing asides floods landmark lists.
- Layout columns marked as asides add noise without meaning.

## Failure modes

- Primary navigation or filters inside `aside`.
- Multiple unnamed asides.
- `aside` used for layout columns.
- Ads/pull quotes exposed noisily without need.
- Critical instructions placed in tangential content.
- Calling every sidebar an aside without checking whether it is complementary.

## Example

```html
<aside aria-labelledby="related-title">
  <h2 id="related-title">Related articles</h2>
  <ul>
    <li><a href="/blog/invoice-basics">Invoice basics</a></li>
    <li><a href="/blog/payment-terms">Payment terms</a></li>
  </ul>
</aside>
```

## Verification

- Accessibility tree shows named `complementary` region(s).
- Primary navigation remains a `navigation` landmark.
- Removing the aside leaves the main content complete.
- Multiple asides have distinct accessible names.
- Landmark count remains manageable.

## Related

`HTML.02.01` landmarks, `HTML.02.06` completeness, `HTML.02.08` lists.

---

# `HTML.02.05` — Heading hierarchy `[P0]`

## Precise definition

`<h1>`–`<h6>` represent headings for their sections, exposed with a `heading` role and a level. Heading levels express document structure and nesting; visual size is controlled with CSS.

Skipping levels is a heading-order best-practice concern; it can confuse structure and navigation, but not every skip is automatically a standalone WCAG failure.

## Plain-language model

The page’s **table of contents disguised as titles**: `h1` names the page, `h2` names major sections, `h3` names subsections, and so on. Never pick a level because its default font size looks right.

## Why / mechanism

Screen-reader users navigate by headings via heading lists/rotors. Clear levels let users understand nesting and jump to sections. Headings also help sighted users scan and help search engines understand page structure. Empty or decorative headings pollute the heading list.

## When / where

- Every view has a clear main heading; typical pattern is one page-level `h1`.
- Each major named section has an `h2`; subsections use `h3`, etc.
- Use CSS for visual size and spacing.
- Avoid competing top-level headings without a clear structural reason.

## If omitted / misused

- AT heading navigation disappears.
- Visual hierarchy and semantic hierarchy disagree.
- `h4` after `h1` produces an odd outline.
- Bold `<div>`/`<p>` used for styling creates fake headings that AT cannot navigate.

## Failure modes

- Skipped heading levels.
- Missing main heading.
- Empty headings.
- Heading level chosen for font size.
- `<div>`/`<span>` styled bold instead of a heading.
- Duplicate/competing top-level headings.
- Keyword-stuffed or unhelpful heading text.

## Example

```html
<h1>Reports</h1>

<section aria-labelledby="q3-title">
  <h2 id="q3-title">Q3 Results</h2>

  <h3>Revenue</h3>
  <p>…</p>

  <h3>Expenses</h3>
  <p>…</p>
</section>
```

## Verification

- Heading list in assistive technology shows logical order and descriptive names.
- CSS controls visual appearance without changing heading levels.
- No empty headings.
- Skip levels only with a documented structural reason.
- `<section>` names point to their headings via `aria-labelledby` where intended.

## Related

`HTML.02.02` named sections, `HTML.02.06` landmarks, `HTML.02.09` figure captions.

---

# `HTML.02.06` — Landmark completeness `[P1]`

## Precise definition

Landmarks are semantic regions exposed to assistive technology:

- `banner` — page-level `<header>`
- `navigation` — `<nav>`
- `main` — `<main>`
- `contentinfo` — page-level `<footer>`
- `complementary` — `<aside>`
- `region` — named `<section>`
- `form` — `<form>` with an accessible name
- `search` — `<search>` (or `role="search"`)

A skip link is the keyboard-first bypass mechanism; landmarks support AT landmark navigation. Both belong in a complete page structure.

## Plain-language model

A page should have **signposted rooms plus a fast-forward button**: landmarks provide jump targets, and the skip link gets keyboard users past repeated chrome immediately.

## Why / mechanism

Lets users bypass repeated navigation/header/footer and jump directly to main content, search, or forms. `<form>` is exposed as a `form` landmark only when named; repeated `nav`/`form`/`search` landmarks need distinct accessible names. Too many or empty landmarks add noise.

## When / where

- Page shell: skip link first in tab order, `header`, named `nav`s, `search` if site search exists, `main`, named `form`s where meaningful, `footer`.
- Name repeated landmarks.
- Avoid wrapping irrelevant boxes in landmarks.

## If omitted

- No bypass mechanism and many header/nav tab stops before content.
- No jump targets for landmark navigation.
- Unnamed duplicate `nav`/`form`/`search` landmarks are indistinguishable.

## Failure modes

- No skip link or other bypass mechanism.
- Unnamed duplicate `nav`/`form`/`search` landmarks.
- `<form>` with no accessible name not exposed as a landmark.
- Empty landmarks.
- Too many named `region` landmarks.
- Skip link not first in tab order or not visible on focus.
- Assuming landmarks alone replace a skip link for all keyboard users.

## Example

```html
<a class="skip-link" href="#main">Skip to main content</a>

<header>…</header>
<nav aria-label="Primary">…</nav>
<search aria-label="Site search">…</search>

<main id="main" tabindex="-1">…</main>

<form aria-labelledby="newsletter-title">
  <h2 id="newsletter-title">Newsletter</h2>
  …
</form>

<footer>…</footer>
```

```css
.skip-link {
  position: absolute;
  inset-inline-start: -9999px;
}
.skip-link:focus {
  inset-inline-start: 1rem;
  top: 1rem;
}
```

## Verification

- Landmark list shows correct roles and unique accessible names.
- First Tab reveals the skip link and leads to `main`.
- Exactly one `main` exists.
- `search` and `form` landmarks are named.
- No empty or redundant landmarks.

## Related

`HTML.02.01` landmarks, `HTML.02.02` regions, `HTML.02.07` controls, WCAG 2.4.1 Bypass Blocks.

---

# `HTML.02.07` — button vs link `[P0]`

## Precise definition

`<button>` is an interactive control for an action: submit, reset, toggle, open dialog, menu button. `<a href="...">` is a hyperlink to a URL/resource.

Native semantics determine role, keyboard behavior, state, and browser affordances. An `<a>` without `href` is a placeholder, not a navigation link. Buttons activate with Enter and Space; links activate with Enter and support middle-click/new-tab/copy-link.

## Plain-language model

- **Button = do something here.** It runs an action or changes state.
- **Link = go somewhere.** It has a destination URL.

## Why / mechanism

Links expose a destination URL: status bar, context menu, middle-click, copy address, open in new tab, and crawler discovery. Buttons trigger actions and expose pressed/disabled state; they work naturally in forms. A clickable `div` has no role, focus, keyboard activation, or state unless rebuilt manually — and still misses browser link affordances. Inside a form, a `<button>` defaults to submit, so specify `type`.

## When / where

- Navigation/page/route/section/download → `<a href="...">`.
- Form submit/reset, dialogs, menus, toggles, delete/save actions → `<button>`.
- SPAs use real `<a href>` and let the router enhance clicks while preserving modifier/middle-click behavior.

## If omitted

- Middle-click cannot open a “link”.
- Enter/Space behavior is wrong.
- Screen readers announce text/group instead of `button` or `link`.
- Crawlers cannot follow JS-only links.
- Copy-link/new-tab/context menu fail.

## Failure modes

- Clickable `div`/`span`.
- `<a>` without `href`.
- `<a href="#">` used as a button.
- `<button>` used for navigation.
- Missing `type` causing accidental submit.
- `role="button"` on a link.
- Disabled links without proper semantics.

## Example

```html
<a href="/invoices/123">View invoice</a>

<button type="button" onclick="openDeleteDialog()">Delete</button>

<form action="/save" method="post">
  <button type="submit">Save</button>
</form>
```

```html
<!-- Bad: clickable div with no semantics, focus, or keyboard support -->
<div onclick="openDeleteDialog()">Delete</div>

<!-- Bad: anchor used as an action -->
<a href="#" onclick="openDeleteDialog(); return false;">Delete</a>
```

## Verification

- Enter/Space activation matches role: links Enter; buttons Enter/Space.
- Middle-click/new-tab/copy-link work for links.
- Accessibility tree exposes `link` vs `button`.
- No clickable non-interactive element lacks keyboard handling.
- Buttons inside forms have explicit `type`.

## Related

`HTML.02.01` landmarks, `HTML.02.08` lists, `HTML.06.06` crawlability.

---

# `HTML.02.08` — Lists for lists `[P1]`

## Precise definition

- `<ul>` — unordered list.
- `<ol>` — ordered list; order/sequence matters.
- `<li>` — list item.

They expose `list` and `listitem` roles, grouping, and often item counts. Nested lists must be inside `<li>`. Use CSS for visual layout rather than replacing list elements. `list-style: none` can strip list semantics in Safari/VoiceOver; add `role="list"` to restore them.

## Plain-language model

A list says: **“Here is a group of related items; here is how many there are; here is the order.”** A pile of links separated by `<br>` says none of that.

## Why / mechanism

Assistive technology can navigate list-by-list and announce “list, N items”, then move item-by-item. Ordered lists communicate steps/rankings. CSS removes bullets or lays items out horizontally without changing semantics.

## When / where

- Navigation link groups, feature lists, requirements, comments, search results.
- `<ol>` for steps, rankings, sequences.
- `<dl>` for term–description pairs (different structure).
- Do not use lists purely for page layout grids/cards unless the content is genuinely a list.

## If omitted / misused

- Links/features read as an undifferentiated paragraph.
- No item count or grouping.
- Fake bullets and `<br>` separators.
- Screen-reader navigation loses list structure.

## Failure modes

- Div/`<br>` lists.
- Non-`li` children.
- Nested `ul` outside `li`.
- CSS stripping semantics (`list-style: none` in Safari).
- `display: contents` on list items in some engines.
- Lists used purely for layout.
- `role="list"` applied to layout containers.

## Example

```html
<nav aria-label="Primary">
  <ul>
    <li><a href="/pricing">Pricing</a></li>
    <li><a href="/docs">Docs</a></li>
  </ul>
</nav>

<ol>
  <li>Create an account</li>
  <li>Send an invoice</li>
</ol>
```

```css
nav ul {
  list-style: none;
  margin: 0;
  padding: 0;
}
```

```html
<!-- Safari/VoiceOver semantics fix when list-style: none is used -->
<ul role="list">
  <li>…</li>
</ul>
```

## Verification

- Assistive technology announces list and item count.
- Ordered sequence is announced.
- DOM has valid `li` children (plus script/template where allowed).
- Layout containers are not lists.
- Safari/VoiceOver still exposes list semantics after CSS reset.

## Related

`HTML.02.04` aside link lists, `HTML.02.05` headings, `HTML.05.08` lists and description lists.

---

# `HTML.02.09` — figure and figcaption `[P2]`

## Precise definition

`<figure>` wraps self-contained content referenced from the main flow — an image, diagram, chart, code sample, illustration, or quote. `<figcaption>` provides its caption/description and must be the first or last child of the figure; there can be at most one.

The caption does not replace image `alt` text. Meaningful images still need meaningful `alt`; decorative images use `alt=""`.

## Plain-language model

A **framed exhibit with its label attached**. The caption belongs to that specific figure and is announced as part of the figure unit.

## Why / mechanism

Ties the caption to the content semantically so assistive technology can expose them together. `figcaption` is announced as the figure’s caption/name where supported. Complex charts should also have a text/table alternative so the information is not locked in an image.

## When / where

- Charts/diagrams/images with captions.
- Code samples using `<pre><code>` inside `figure`.
- Pull quotes or illustrations referenced by the text.
- Do not use `figure` for decorative icons, layout wrappers, or every image without purpose.

## If omitted / misused

- Caption text sits next to an image with no programmatic association.
- AT users hear a figure without knowing which caption belongs to it.
- Complex visual information remains unavailable as text.

## Failure modes

- `figcaption` outside `figure`.
- Multiple `figcaption` elements.
- `figcaption` neither first nor last child.
- Missing meaningful `alt`.
- Figure used as a generic wrapper.
- Code sample without `<pre><code>`.
- Charts with no text/table alternative.

## Example

```html
<figure>
  <img src="revenue.png" alt="Quarterly revenue rising from Q1 to Q4">
  <figcaption>Quarterly revenue, 2026.</figcaption>
</figure>
```

```html
<figure>
  <pre><code>const total = 42;</code></pre>
  <figcaption>Minimal example.</figcaption>
</figure>
```

## Verification

- Assistive technology announces the figure with its caption.
- `figcaption` is first or last child; only one per figure.
- Image `alt` is meaningful.
- Complex charts have a text/table equivalent.
- The figure is referenced from surrounding explanatory text where useful.

## Related

`HTML.02.05` headings, `HTML.04.01` alt text, `HTML.02.08` lists.

---

# `HTML.02.10` — details/summary `[P1]`

## Precise definition

`<details>` is a native disclosure widget with expanded/collapsed state. `<summary>` is its trigger/caption and should be the first child; if omitted, browsers generate a default label. The `open` attribute sets the default open state; the `toggle` event fires when state changes. The `name` attribute groups exclusive accordions where supported.

Native keyboard behavior: Tab reaches the summary; Enter/Space toggles it. Assistive technology exposes the expanded/collapsed state. Arrow keys are not automatically required for a simple disclosure; they apply only if implementing a composite accordion pattern that defines them.

## Plain-language model

A **native expandable section**: the summary is the visible clickable label, and details opens/closes without custom ARIA or script.

## Why / mechanism

Browsers and screen readers provide focusability, activation, state, and semantics for free. Closed content is hidden from rendering/accessibility exposure. Style the default marker with `summary::marker` or CSS; do not rebuild the widget from divs unless you can reproduce all behavior and semantics.

## When / where

- FAQs, progressive disclosure, advanced settings, supplementary explanations.
- Keep critical content visible by default.
- Do not hide primary navigation or mandatory information behind collapsed details.

## If omitted / misused

- Custom div accordion lacks focusability, keyboard activation, and expanded state.
- Screen-reader users cannot tell what is open.
- Content is unreachable for keyboard users.

## Failure modes

- `summary` missing or not first.
- Interactive controls nested inside `summary`.
- Removing focus outline.
- Overriding native roles/state.
- Styling away the marker without a visible alternative.
- Hiding critical content.
- Relying on `name` in unsupported browsers.
- Expecting arrow-key navigation from native `details` by default.

## Example

```html
<details open>
  <summary>Billing FAQ</summary>
  <p>Invoices are sent on the first business day of each month.</p>
</details>
```

```html
<!-- Exclusive accordion where supported; fallback is independent details -->
<details name="faq">
  <summary>Can I change my plan?</summary>
  <p>Yes, from the billing settings page.</p>
</details>

<details name="faq">
  <summary>How do refunds work?</summary>
  <p>Refunds are issued to the original payment method.</p>
</details>
```

## Verification

- Tab reaches `summary`; Enter/Space toggles.
- Assistive technology announces disclosure/button and expanded/collapsed state.
- Closed content is not reachable.
- Focus is visible.
- Marker is identifiable.
- `open` state is correct.
- Exclusive behavior degrades gracefully when `name` is unsupported.
- No interactive controls inside `summary`.

## Related

`HTML.02.07` button semantics, `HTML.05.09` details/summary, `HTML.02.05` headings.

---

## Cross-concept checklist

1. Does the page have one visible `main`, named navigation landmarks, and a bypass link?
2. Are top-level `header`/`footer` separate from section-scoped headers/footers?
3. Does every intended landmark have an accessible name, without redundant landmarks?
4. Are sections used only for thematic grouping and named when they should be regions?
5. Are articles self-contained and independently meaningful?
6. Are asides genuinely complementary and not hiding primary navigation?
7. Is heading hierarchy structural, descriptive, and independent of CSS font size?
8. Are actions native buttons and navigation native links with `href`?
9. Are all lists real lists with valid structure and preserved semantics?
10. Are figures self-contained with valid captions and meaningful alt text?
11. Does native disclosure provide keyboard and state semantics without unnecessary ARIA rebuilds?

---

## Standards and official references

**HTML semantics**

- WHATWG HTML — sections (`header`, `nav`, `section`, `article`, `aside`, `footer`, headings): https://html.spec.whatwg.org/multipage/sections.html
- WHATWG HTML — grouping content (`main`, `search`, `figure`, `figcaption`, `ul`, `ol`, `li`): https://html.spec.whatwg.org/multipage/grouping-content.html
- WHATWG HTML — interactive elements (`details`, `summary`): https://html.spec.whatwg.org/multipage/interactive-elements.html
- WHATWG HTML — form elements (`button`): https://html.spec.whatwg.org/multipage/form-elements.html
- WHATWG HTML — text-level semantics (`a`): https://html.spec.whatwg.org/multipage/text-level-semantics.html
- MDN HTML element reference: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements

**Accessibility mappings and patterns**

- HTML-AAM: https://w3c.github.io/html-aam/
- ARIA in HTML: https://www.w3.org/TR/html-aria/
- WAI-ARIA Authoring Practices — Accordion pattern: https://www.w3.org/WAI/ARIA/apg/patterns/accordion/
- WAI-ARIA Authoring Practices — Disclosure pattern: https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/

**WCAG 2.2**

- WCAG 2.2: https://www.w3.org/TR/WCAG22/
- 1.3.1 Info and Relationships: https://www.w3.org/WAI/WCAG22/Understanding/info-and-relationships.html
- 2.4.1 Bypass Blocks: https://www.w3.org/WAI/WCAG22/Understanding/bypass-blocks.html
- 2.4.6 Headings and Labels: https://www.w3.org/WAI/WCAG22/Understanding/headings-and-labels.html
- 2.4.4 Link Purpose (In Context): https://www.w3.org/WAI/WCAG22/Understanding/link-purpose-in-context.html

> Browser and assistive-technology mappings change; re-check current official documentation and test with actual screen readers/browsers before making irreversible accessibility decisions.

---

## Bottom line

- Section 2 is directionally sound; the fixes are precision and omitted mechanics, not catastrophic errors.
- Durable core: native landmarks, named regions, self-contained articles, genuinely complementary asides, logical headings, named landmarks plus bypass, native buttons/links, real lists, semantic figures, and native disclosure.
- Most important corrections: `section` needs an accessible name to be a region; a heading does not automatically name it; `form` is a landmark only when named; page-level `header`/`footer` are landmarks only at top level; `a` needs `href`; `list-style: none` can strip list semantics in Safari/VoiceOver; `figcaption` does not replace `alt`; arrow keys are not automatically required for simple disclosures.
     