# D03 · CSS core — §1 expanded explanations

> Companion to `03-css-core.md` §1 (Syntax, selectors, combinators — 12 concepts).
> IDs and priorities match the compact ledger; IDs are stable.
> Compatibility notes verified December 2026 (Chromium 152, MDN BCD, W3C drafts) — re-verify before citing as current.
> Scope: §1 only.

## Contents

- `CSS.01.01` · Rule anatomy [P1]
- `CSS.01.02` · Type, class, ID selectors [P1]
- `CSS.01.03` · Descendant vs child [P1]
- `CSS.01.04` · Sibling combinators [P1]
- `CSS.01.05` · Attribute selectors [P2]
- `CSS.01.06` · Pseudo-classes [P0]
- `CSS.01.07` · Pseudo-elements [P1]
- `CSS.01.08` · `:is()` and `:where()` [P1]
- `CSS.01.09` · `:not()` [P1]
- `CSS.01.10` · Selector performance [P2]
- `CSS.01.11` · Nesting [P1]
- `CSS.01.12` · Invalid selectors [P2]

---

### CSS.01.01 · Rule anatomy [P1]

**What it is:** Every style rule is a selector list (the prelude) followed by a `{ }` declaration block holding `property: value;` pairs. At-rules begin with `@` in two shapes: statement form ending in `;` (`@import "tokens.css";`) and block form ending in `{ }` (`@media (width >= 48rem) { … }`). The CSSOM exposes style rules as `CSSStyleRule` (`selectorText`, `style`, and `cssRules` for nested rules).

**Why it matters:** CSS reports no runtime errors and recovers silently, so syntax mistakes surface only as styles that "don't work". Most errors stay local, but three take neighbouring code down with them: a missing `;`, an unclosed `{`, and a stray `}`.

**What it does:**
- Unknown property or bad value → only that declaration is dropped; the rest of the block still applies.
- Missing `;` → two declarations merge into one invalid value; both are lost.
- Unclosed `{` → following rules are absorbed (with native nesting, as nested rules matching only descendants) until EOF; a stray `}` joins the next rule's prelude and kills that rule.
- Unclosed rules, strings, or comments auto-close at EOF; an unclosed `/*` comments out everything to the next `*/` or EOF.

**How it works:** A prelude runs to the first `{}` block, whose contents are parsed as a declaration list; at top level, `@` starts an at-rule and anything else a qualified rule. Each item is checked against its grammar: invalid declarations never invalidate the style rule, and unknown at-rules are ignored. Declarations written after a nested rule are wrapped in a `CSSNestedDeclarations` rule so source order survives. Error recovery resumes at the next `;` or `}` — not at the next line. (Chromium 152 live tests confirmed each bullet.)

**Syntax & example:**
```css
.card {
  padding: 1rem 1.5rem;
  border: 1px solid var(--color-border);
  border-radius: 12px;
}
```

**Common mistakes:**
- Missing `;` between declarations — both merged declarations disappear.
- Unbalanced braces — a missing `}` absorbs following rules; an extra `}` kills the next rule.
- Unclosed comment — every rule after it is commented out.
- Fix: one declaration per line, always write `;`, inspect DevTools → Styles; dropped declarations are struck through or absent from the CSSOM.

**Related concepts:** `CSS.01.11` nesting · `CSS.01.12` invalid selectors · `CSS.02.01` cascade order.

**Sources:** CSS Syntax Level 3 §2.2, §5.5.6, §8.1; MDN Error handling; live tests in Chromium 152 (Dec 2026).

---

### CSS.01.02 · Type, class, ID selectors [P1]

**What it is:** The three basic simple selectors: type (`button`), class (`.btn`), and ID (`#submit`), plus the universal selector `*` (specificity `0-0-0`). A type selector matches an element name, a class selector matches one token in the whitespace-separated `class` list, and an ID selector matches the `id` value.

**Why it matters:** They set the reuse-versus-specificity trade-off. Classes are reusable and weigh `0-1-0`; an ID weighs `1-0-0` and beats any number of classes; type selectors weigh little (`0-0-1`). Use classes for styling, and reserve IDs for fragment anchors, `label[for]`, ARIA references (`aria-labelledby`, `aria-describedby`), and `getElementById` hooks.

**What it does:** Specificity is compared column by column — IDs first, then classes/attributes/pseudo-classes, then types/pseudo-elements. `#x` (1-0-0) beats `.a.b.c.d` (0-4-0); `.a` beats any number of type selectors. Repeated simple selectors add weight (`.t.t` is 0-2-0; `#id#id` is 2-0-0). Normal inline styles (`1-0-0-0`) outrank all selectors. A selector list uses the most specific selector in the list that matches the element.

**How it works:** Type matching is ASCII case-insensitive in HTML (`DIV` matches `<div>` and serializes as `div`). Class and ID matching is case-sensitive in standards mode, so `.BTN` does not match `class="btn"`. Without a doctype, quirks mode made both case-insensitive in a live test — always ship `<!doctype html>`. Overriding an ID from a class rule is not possible by adding classes; it needs inline style, `!important`, another ID of equal or higher specificity later, or a hack such as doubling the ID.

**Syntax & example:**
```css
button { font: inherit; }          /* 0-0-1 */
.btn { padding: .5rem 1rem; }      /* 0-1-0 */
#submit { background: navy; }      /* 1-0-0 */
```

**Common mistakes:**
- Styling components with IDs, then fighting their weight with hacks.
- Expecting `.BTN` to match `class="btn"` — or relying on quirks mode.
- Counting classes as if five classes could beat one ID.
- Fix: class-based components, IDs for document structure and JS/ARIA hooks.

**Related concepts:** `CSS.01.08` `:is()`/`:where()` · `CSS.01.10` selector performance · `CSS.02.02` specificity calculation.

**Sources:** Selectors 4 §5.1–5.2, §6.6–6.7, §15; live tests in Chromium 152 (Dec 2026).

---

### CSS.01.03 · Descendant vs child [P1]

**What it is:** Two combinators. Whitespace is the descendant combinator (`A B`): B matched at any depth inside A. `>` is the child combinator (`A > B`): B matched only when its immediate parent is A. A newline between selector parts is still descendant whitespace; `.a.b` is one compound selector, while `.a .b` is two.

**Why it matters:** It controls blast radius and documents coupling. Descendant rules keep working when wrappers are added but leak across nesting depth; child rules pin the exact DOM shape and break as soon as a wrapper is inserted. This is the core predictability trade-off when styling components that can nest.

**What it does:** Neither combinator adds specificity. Both are verified right-to-left: the engine finds candidates with the rightmost compound (the key selector), then checks ancestors. For ` ` it walks all ancestors; for `>` it checks only the immediate parent. In `list.querySelectorAll(':scope > li')`, `:scope` restricts the match to direct children of `list`; in a stylesheet, `:scope` matches the root element.

**How it works — the nested-card caveat:** With nested `.card` elements, `.card a` matches both the outer and inner links — the classic leak. But `.card > a` also matches both when the inner `.card` is itself a `.card` and its link is its direct child. `>` prevents matching grandchildren of one card, not nested components that share the class. Real isolation needs distinct classes or structure; `@scope` offers scoping and proximity tools, but an inner `.card` can act as its own scope root, so test it rather than assuming `>` or `@scope` alone isolates nested same-class cards.

**Syntax & example:**
```css
.card a { color: inherit; }     /* every link at any depth */
.card > a { font-weight: 600; } /* only direct-child links */
```

**Common mistakes:**
- `.prose a` catches nav/footer links when they sit inside `.prose`.
- `.nav > li > a` breaks when a `<ul>` wrapper is added.
- Forgetting that a line break between selector parts is a descendant combinator.

**Related concepts:** `CSS.01.04` sibling combinators · `CSS.01.11` nesting · `CSS.02.02` specificity calculation.

**Sources:** Selectors 4 §14.1–14.2; live tests in Chromium 152 (Dec 2026).

---

### CSS.01.04 · Sibling combinators [P1]

**What it is:** The spec names are next-sibling combinator `+` (immediately preceding element sibling) and subsequent-sibling combinator `~` (any preceding element sibling). Both require the same parent and look forward only in document order. Non-element nodes — text, whitespace, comments — are ignored.

**Why it matters:** They enable state-based styling without JavaScript when the state lives on a preceding sibling: `input:checked + label`, `[aria-expanded="true"] + .panel`. They also express "every child except the first" as `.stack > * + *`. The price is fragility: reordering elements or inserting a wrapper silently breaks the match.

**What it does:** Matching runs right-to-left. The right element matches the key selector, then the engine checks the previous element sibling for `+` (or walks earlier siblings for `~`) and tests the left compound, including pseudo-class state. Neither matches the first element child, which is why `* + *` skips it. A preceding sibling cannot be selected directly; `:has()` inverts the relationship, e.g. `p:has(+ p)` or `label:has(+ input:required)`.

**How it works (live checks):** `p + span` still matched with whitespace and an HTML comment between the elements. For `p1, span, p2, p3`: `span + p` matched only `p2`, `span ~ p` matched `p2` and `p3`, `p + p` matched `p3`, and `p ~ p` matched `p2` and `p3`. `.card > * + *` matched every child except the first. `:has(+ p)` matched the element whose next sibling was `p`, and not the `p` itself.

**Syntax & example:**
```css
input:checked + label { font-weight: 700; }
.stack > * + * { margin-block-start: 1rem; }
```

**Common mistakes:**
- Using `+` and then reordering or wrapping the DOM — the rule silently stops matching.
- Expecting `~` to hit only the adjacent sibling; it hits every following sibling.
- Stacking `.item + .item` margins in flex/grid layouts and duplicating `gap`.
- Putting the state on the wrong side of the combinator.

**Related concepts:** `CSS.01.03` descendant vs child · `CSS.01.06` pseudo-classes (`:has()`) · `CSS.01.11` nesting.

**Sources:** Selectors 4 §14.3–14.4; live tests in Chromium 152 (Dec 2026).

---

### CSS.01.05 · Attribute selectors [P2]

**What it is:** Attribute selectors match attributes and values:

| Form | Matches |
|---|---|
| `[attr]` | attribute exists |
| `[attr=value]` | exact value |
| `[attr~=value]` | whitespace-separated word equals value |
| `[attr\|=value]` | value, or value followed immediately by `-` |
| `[attr^=value]` | prefix |
| `[attr$=value]` | suffix |
| `[attr*=value]` | substring containing value |
| `[attr op value i]` | ASCII case-insensitive compare |
| `[attr op value s]` | case-sensitive compare (not in Chromium) |

**Why it matters:** Styles can respond directly to state and data: `[aria-expanded="true"]`, `[data-state="open"]`, `[type="checkbox"]`, `[lang|="zh"]`, `[href^="https://"]` — cheap alternatives to extra classes when the attribute already exists.

**What it does:** It compares the named attribute's value using the chosen operator; with `i`, ASCII letters are folded before comparison. Its specificity is class-level (`0-1-0`).

**How it works:** Values are `<ident>` unquoted or `<string>` quoted; quote anything containing spaces or special characters (`[type=checkbox]` is valid, `[title="a b"]` is valid, `[title=a b]` is invalid). Matching follows the document language. In HTML, attribute names are ASCII case-insensitive (`[TYPE=checkbox]` works), and spec-defined enumerated values such as `type` are ASCII case-insensitive in both directions (`[type="CHECKBOX"]` matches `type="checkbox"`). `class`, `id`, `data-*`, `role`, and `aria-*` values are case-sensitive. The `i` flag folds ASCII only: `[data-x="GRÜN" i]` does not match `"grün"`.

**Compatibility note:** As of December 2026, Chromium 152 does not support the `s` flag: `CSS.supports` returns false, `matches()` throws `SyntaxError`, and a rule containing it is dropped. Firefox 66+ and Safari 27+ support it. An unknown modifier also invalidates the selector. Prefer `i` when case-insensitivity is needed and do not rely on `s` in cross-browser CSS.

**Syntax & example:**
```css
.btn[aria-expanded="true"] { /* … */ }
a[href^="https://"] { /* … */ }
[data-state="open" i] { /* matches "Open", "OPEN" */ }
[lang|="en"] { /* en, en-US, en-GB */ }
```

**Common mistakes:**
- `[class="btn"]` misses `class="btn btn-primary"`; use `.btn` or `[class~="btn"]`.
- `[aria-expanded]` also matches `"false"`; test for the value.
- Forgetting `i` on values with inconsistent casing, or assuming `i` folds non-ASCII letters.
- Using `s`, which kills the whole rule in Chromium.

**Related concepts:** `CSS.01.02` type, class, ID selectors · `CSS.01.12` invalid selectors · `CSS.01.06` pseudo-classes.

**Sources:** Selectors 4 §3.7, §6.1–6.3; MDN Attribute selectors and BCD; live tests in Chromium 152 (Dec 2026).

---

### CSS.01.06 · Pseudo-classes [P0]

**What it is:** Single-colon keywords that select elements by state or context, not attributes or tree position. Ordinary (`:hover`, `:checked`, `:first-child`, `:root`, `:empty`) and functional pseudo-classes (`:nth-child()`, `:lang()`, `:dir()`, `:is()`, `:not()`, `:where()`, `:has()`) attach to an anchor element — `button` in `button:hover`. Families cover user action (`:hover`, `:active`, `:focus`, `:focus-visible`, `:focus-within`), forms (`:disabled`, `:required`, `:read-only`, `:checked`, `:indeterminate`, `:placeholder-shown`, `:valid`/`:invalid`, `:user-valid`/`:user-invalid`, `:in-range`/`:out-of-range`), structure (`:root`, `:empty`, `:first-child`, `:nth-child()`, `:first-of-type`), language/location (`:lang()`, `:dir()`, `:any-link`, `:link`, `:visited`, `:target`, `:scope`), display (`:open`, `:popover-open`, `:modal`, `:defined`), and shadow (`:host`, `:host()`, `:host-context()`, `:has-slotted`).

**Why it matters:** Pseudo-classes power interactive, accessible UI without JavaScript. Wrong choices cause bugs: hover-only affordances vanish on touch, `:invalid` fires before input, and `:visited` is privacy-restricted to a few properties.

**What it does:** Browsers re-evaluate state during style recalculation on pointer, input, selection, or DOM changes. Specificity: ordinary pseudo-classes `0-1-0`; `:where()` `0`; `:is()`, `:not()`, and `:has()` take their most specific argument; `:nth-child(An+B of S)` adds one pseudo-class plus the most specific selector in `S`. `:has()` takes relative selectors (`>`, `+`, `~` forms), cannot be nested, and is unforgiving. Top-layer elements (popovers, pickers) stop `:hover`, `:active`, and `:focus-within` leaking to ancestors. `:focus-visible` is UA-heuristic; text inputs usually show a ring.

**How it works (live):** `:empty` ignores comments but whitespace-only text still fails: `<p> </p>` is not `:empty` (Selectors 4 would relax this; unshipped per MDN). `:nth-child(An+B of S)` filters siblings by `S` before indexing: with `.v` on items 2, 3, 5, `li:nth-child(-n+3 of .v)` matches those three, while `li.v:nth-child(-n+3)` matches only the 2nd and 3rd. `:user-invalid` stays false on a pristine empty required input where `:invalid` is already true. Disabled/readonly inputs and `<div>` are `:read-only`; checked checkboxes match `:checked` and `:default`; `indeterminate = true` gives `:indeterminate`, not `:checked`; `<details open>` matches `:open`; shown popovers `:popover-open`; `lang="en-US"` matches `:lang(en)`; upgraded custom elements match `:defined`.

**Syntax & example:**
```css
.btn:focus-visible { outline: 2px solid var(--focus); }
input:user-invalid { border-color: var(--danger); }
li:nth-child(-n+3 of .featured) { font-weight: 700; }
```

**Common mistakes:**
- Gate hover with `@media (hover: hover)` and keep `:focus-visible`.
- Removing outlines without an equivalent focus style.
- Using `:invalid` for error messages; prefer `:user-invalid` or `:not(:placeholder-shown):invalid`.
- Assuming `:empty` ignores whitespace, or that `:has()` forgives a bad argument.

**Related concepts:** `CSS.01.07` pseudo-elements · `CSS.01.08` `:is()`/`:where()` · `CSS.01.09` `:not()` · `CSS.01.12` invalid selectors.

**Sources:** Selectors 4 §3.5, §4, §7–13; MDN Pseudo-classes and `:empty`; BCD; live tests in Chromium 152 (Dec 2026).

---

### CSS.01.07 · Pseudo-elements [P1]

**What it is:** Double-colon keywords that style a generated or abstract part of an element, called the originating element. They must come after all other selector components; the last element is the originating element (`p::first-line` is valid; `p::first-line > *` is not). `::before` alone means `*::before`; bare `::first-line` and `::first-letter` do too. Legacy single-colon syntax is accepted only for `::before`, `::after`, `::first-line`, and `::first-letter` (`:before` serializes as `::before`; `li:marker` and `input:placeholder` are invalid). Categories include typographic (`::first-line`, `::first-letter`), highlight (`::selection`, `::target-text`, `::spelling-error`, `::grammar-error`), tree-abiding (`::before`, `::after`, `::marker`), element-backed (`::part()`, `::slotted()`, `::file-selector-button`), form (`::placeholder`), and `::backdrop`.

**Why it matters:** They add decoration and style native controls without extra DOM nodes, keeping markup semantic. Generated content is not reliably exposed to assistive technology, so `::before`/`::after` must stay decorative; meaningful text belongs in real HTML.

**What it does:** `::before` and `::after` generate a box only when `content` is something other than `normal` or `none`; default display is inline. The alt-text form `content: "★" / ""` marks a glyph as decorative (supported in Chromium 152), and `attr()` works inside `content`. State pseudo-classes belong on the originating element: `p:hover::first-line` is valid. Chrome 152 rejects pseudo-classes placed after pseudo-elements (`p::before:hover` and `p::first-line:hover` fail `CSS.supports`), although Selectors 4 allows logical and user-action pseudo-classes there; element-backed pseudo-elements such as `::part(btn):hover` and `::file-selector-button:hover` work. Pseudo-elements are not allowed inside `:is()`, `:not()`, or `:has()`, and nesting is limited (`::before::marker` / `::after::marker` when the pseudo-element is `display: list-item`).

**How it works:** Each pseudo-element adds `0-0-1` specificity (`p.x::before` is `0-1-2`). `getComputedStyle(el, '::before')` works for `::marker`, `::placeholder`, `::selection`, and others; Chrome also exposes `el.pseudo('::before')`, returning a `CSSPseudoElement`. Shadow DOM: `::part()` is set from the outer document, while `::slotted()` works from inside the shadow root's stylesheet. Highlight pseudo-elements (`::selection` and friends) follow highlight inheritance: a child's highlight inherits from both its parent element and the parent's highlight pseudo-element.

**Syntax & example:**
```css
.card::before { content: "★" / ""; color: gold; }
input::placeholder { color: var(--muted); }
li::marker { color: var(--accent); }
```

**Common mistakes:** Forgetting `content` (no box renders); expecting `::before` on replaced elements (`<img>`, `<input>`); using pseudo-elements inside `:is()`/`:not()`; using `::placeholder` as the only label; relying on generated glyphs being announced or ignored by screen readers.

**Related concepts:** `CSS.01.06` pseudo-classes · `CSS.01.08` `:is()`/`:where()` · `CSS.01.12` invalid selectors.

**Sources:** Selectors 4 §3.6, §15; CSS Pseudo-Elements Level 4; MDN Pseudo-elements; live tests in Chromium 152 (Dec 2026).

---

### CSS.01.08 · `:is()` and `:where()` [P1]

**What it is:** Functional pseudo-classes matching an element if it matches any argument selector. `:is()` and `:where()` both accept a forgiving selector list, allow complex selectors (`:is(.a .b)` matched the `.b` inside `.a` live), and can be nested. Pseudo-elements are not allowed inside either.

**Why it matters:** They do two jobs: compress repetitive selector lists, and control specificity. `:where()` always contributes zero specificity, making it the tool for resets and base styles; `:is()` takes the specificity of its most specific argument, which is handy for shorthand and dangerous in resets. A reset written with `:is()` or bare selectors can outrank component styles regardless of source order.

**What it does:** Forgiving parsing parses each argument independently: invalid or unsupported arguments are discarded while valid ones survive. If every argument fails, the pseudo-class remains valid and matches nothing. Discarded arguments count as zero specificity. `:is()` takes the specificity of its most specific argument whether or not that argument matched; `:where()` is always zero, and neither adds its own pseudo-class weight. Wrapping an invalid-prone list in `:is()` (including inside `:not()`) is the standard forgiving workaround.

**How it works (live checks):** `:is(.t, :bogus-pseudo)` serialized to `:is(.t)` and matched; `.t, :bogus-pseudo` dropped the whole rule. `:is(:bogus)` stayed valid as `:is()` and matched nothing. `:is(#nope, .t)` beat a later `.t` because the argument weight is `1-0-0` even though only `.t` matched; `:where(#x, .t)` lost to a later `.t` and to a later `div`; an earlier `.t` beat a later `:where(.t)`. `:is(p::before)` and `:is(::before)` dropped the pseudo-element argument and matched nothing.

**Syntax & example:**
```css
/* Zero-specificity reset: any later rule wins */
:where(h1, h2, h3) { margin-block: 0; }

/* Shorthand, weighted by the strongest argument */
:is(.card, .panel) > :is(h2, h3) { line-height: 1.2; }
```

**Common mistakes:**
- Using `:is()` in a reset, importing ID or class weight into it.
- Forgiving parsing hides typos: a misspelled argument is silently removed (inspect `selectorText` in DevTools/CSSOM).
- Expecting `:where()` rules to win over later rules — they lose to any non-zero specificity.
- Putting pseudo-elements in the argument list.

**Related concepts:** `CSS.01.02` type, class, ID selectors · `CSS.01.09` `:not()` · `CSS.01.12` invalid selectors.

**Sources:** Selectors 4 §4.2, §4.4, §15, §16.1; MDN `:is()`; BCD (Chrome 88 / Firefox 78 / Safari 14); live tests in Chromium 152 (Dec 2026).

---

### CSS.01.09 · `:not()` [P1]

**What it is:** The negation pseudo-class matches elements not represented by its argument. Selectors 4 gives it a `<complex-real-selector-list>`: complex selectors are allowed, pseudo-elements are not. (Selectors Level 3 allowed only one simple selector; the selector-list form has broad support: Chrome 88, Firefox 84, Safari 9.)

**Why it matters:** It styles the exception without overriding a base rule or adding utility classes. It is also full of traps: unforgiving parsing, argument-derived specificity, and matches that are far broader than intended.

**What it does:** `:not(.foo, .bar)` excludes either (equivalent to `:not(.foo):not(.bar)`). Its specificity equals the most specific selector in the argument list — the spec describes this as the same behavior as `:not(:is(argument))`. It is not forgiving: one invalid or unsupported argument invalidates the whole rule, and pseudo-elements are invalid. Nested negation is valid in modern browsers: `:not(:not(.t))` matched `.t` in Chromium 152. `:not(.foo)` matches `<html>` and `<body>`; `:not(*)` matches nothing.

**How it works (live checks):** `p:not(#nope)` (1-0-1) beat a later `p.t` (0-1-1); `#foo:not(#bar)` weighs 2-0-0. `.t:not(.z, :bogus)` dropped the whole rule, while `.t:not(:is(.z, :bogus))` survived as `.t:not(:is(.z))` and matched. A trap from MDN: `body :not(table) a` still styles links inside tables because `td`, `tr`, and other ancestors match `:not(table)`; put the complex selector in the argument on the key element instead: `body a:not(table a)`.

**Syntax & example:**
```css
.field:not(.is-valid) { /* matches untouched and disabled fields too */ }

.field:is(.is-touched, [aria-invalid="true"]):not(.is-valid) {
  border-color: var(--danger);
}

a:not(table a) { text-decoration-thickness: .08em; }
```

**Common mistakes:**
- `.field:not(.is-valid)` also matches pristine untouched fields; narrow the selector or use `:user-invalid`.
- Expecting `:not()` to forgive a typo or an unsupported vendor selector — wrap the arguments in `:is()` instead.
- Chaining `:not(#id)` and inflating specificity unexpectedly.
- Repeating outdated advice that `:not()` cannot be nested; nesting works in current browsers.

**Related concepts:** `CSS.01.06` pseudo-classes · `CSS.01.08` `:is()`/`:where()` · `CSS.01.12` invalid selectors.

**Sources:** Selectors 4 §4.3, §15, §16.1; MDN `:not()`; BCD; live tests in Chromium 152 (Dec 2026).

---

### CSS.01.10 · Selector performance [P2]

**What it is:** The cost of selector matching and style invalidation. Matching runs right-to-left from the key selector — the rightmost compound. It finds candidates from the key, then checks ancestors leftward. `.wrapper .section .title .link` starts at `.link`, then checks for `.title`, `.section`, and `.wrapper` ancestors.

**Why it matters:** In ordinary pages it is mostly a non-issue; long chains cost readability and brittleness. In large, frequently mutated DOMs, breadth and deep ancestor checks matter: Edge's 2023 photo-gallery case (~5,000 elements, 4× CPU throttling) cut a "Recalculate Style" event from over 900 ms to roughly 300 ms after selector fixes.

**What it does:** Cost tracks key-selector breadth × DOM size × invalidation frequency. Matching runs during style recalculation when the DOM, classes, attributes, or state change — not every compositor animation frame. Toggling classes every frame forces recalculation; animating `transform` or `opacity` does not. Broad `:has()` arguments can widen invalidation scope; deep chains, attribute substring selectors, and accidental universal key selectors add work.

**How it works — what the Edge case study found:** `.gallery .photo .meta ::selection` had an accidental space, becoming `.gallery .photo .meta *::selection`; the universal key selector forced every element to be checked before ancestors. Fixing it to `.meta::selection` was a large win. `[class*=" gallery-icon--"]::before` substring-matched every class value; replacing it with two classes helped. `.gallery .photo .meta li` became one `.photo-meta` class. A global `* { box-sizing: border-box }` matched every element; removing it helped that demo, and duplicated RTL rules became logical properties. Edge recommends Performance → Selector Stats (Edge 109+, with advanced rendering instrumentation) over rule-of-thumb optimization; measure on realistic devices.

**Syntax & example:**
```css
/* Broad key: every element is checked, then ancestors */
.gallery .photo .meta ::selection { /* … */ }

/* Narrow key: only elements matching .meta */
.meta::selection { /* … */ }
```

**Common mistakes:**
- Measure first.
- Warping DOM structure to dodge `*` — universal matching is cheap per candidate; breadth at scale is the issue.
- Missing accidental universal key selectors (a space before a pseudo-element) or `[class*=…]` class systems on huge, frequently updated DOMs.
- Believing selectors are re-matched every animation frame.

**Related concepts:** `CSS.01.02` type, class, ID selectors · `CSS.01.03` descendant vs child · `CSS.01.05` attribute selectors.

**Sources:** Selectors 4 §3.1, §14; Edge Blog "The truth about CSS selector performance" (Jan 2023); Microsoft Learn Selector Stats; live reasoning.

---

### CSS.01.11 · Nesting [P1]

**What it is:** CSS Nesting Level 1 lets style rules contain nested rules and at-rules (`@media`, `@supports`, `@container`, `@layer`, nested `@scope`). Nested style rules take a relative selector list resolved against `&`, the nesting selector for the parent rule's matched elements. Baseline 2023: Chrome 120, Firefox 117, Safari 17.2.

**Why it matters:** It co-locates component states and children with base styles without a preprocessor and cuts repetition. Over-nesting recreates the readability problem it solves. Native nesting is not string concatenation: it matches actual elements with real selector semantics.

**What it does:** `.a { .b {} &.c {} > .d {} }` serializes as `& .b`, `&.c`, and `& > .d`. Relaxed nesting allows `.prose { p {} }` (serialized `& p`) and `.prose { > div {} }`; `&` is required for compound selectors, pseudo-classes, attributes, and pseudo-elements (`&.b`, `&:hover`, `&[data-state="open"]`, `&::before`). `&` desugars to `:is(parent-list)`, so its specificity is the highest in the parent selector list: `#a, b { & i }` beat `.foo i` even on `b.foo` in a live test. `:where(&)` reduces that weight to zero. `&` cannot represent pseudo-elements, so `.foo, .foo::before { &:hover }` only targets `.foo:hover`. Inside a compound, order is flexible (`&.foo` equals `.foo&`), but type selectors must come first (`div&`, not `&div`). No Sass-style concatenation exists: `&--modifier`, `&__element`, and `&Bar` are invalid; the nested rule is dropped, the parent survives.

**How it works — order and failure isolation:** Nested rules follow the parent in cascade order. Declarations after or between nested rules become `CSSNestedDeclarations` rules, preserving source order and matching the parent's elements and pseudo-elements. CSSOM's `rule.style` omits declarations after the first nested rule; those live on child `CSSNestedDeclarations` rules. An invalid nested rule drops only itself. Outside nesting, `&` behaves like `:scope` (top-level `&` matched `<html>` in Chrome 152).

**Syntax & example:**
```css
.card {
  padding: 1rem;
  &:hover { border-color: var(--accent); }
  &.is-selected { outline: 2px solid; }
  &[data-state="open"] > .panel { display: block; }
  .featured & { box-shadow: var(--shadow); }
}
```

**Common mistakes:** Sass-style `&--modifier` / `&__element`; expecting parent-list specificity to match manual expansion; six levels of nesting; assuming `&` covers pseudo-elements.

**Related concepts:** `CSS.01.01` rule anatomy · `CSS.01.02` type, class, ID selectors · `CSS.01.08` `:is()`/`:where()` · `CSS.01.12` invalid selectors.

**Sources:** CSS Nesting Level 1 §3.1, §3.4, §4, §5; MDN Using CSS nesting; BCD; live tests in Chromium 152 (Dec 2026).

---

### CSS.01.12 · Invalid selectors [P2]

**What it is:** The failure rules for selectors. Selectors Level 4 §3.9: a parse error, unknown pseudo-class/pseudo-element/combinator, or unsupported syntax makes that selector invalid — and a selector list containing an invalid selector is itself invalid. An invalid selector matches nothing.

**Why it matters:** One unsupported or misspelled selector in a comma list silently disables the whole declaration block. This is the classic "works in Chrome, dead in Firefox" bug; because CSS reports nothing, it is easy to miss in review.

**What it does:** When a style rule's prelude fails to parse as a selector list, the entire rule is dropped (CSS Syntax 3 §8.1); parsing resumes after its closing `}`. Only `:is()` and `:where()` use forgiving lists: each argument is parsed separately and bad ones are discarded. If every argument fails, `:is()` stays valid and matches nothing. `:not()` and `:has()` are unforgiving; a bad argument kills the rule. A selector for a nonexistent class or element is valid, matching nothing.

**How it works (Chromium 152 tests):** `.a, :bogus`, `.a, ::-moz-selection`, `.a, ::bogus`, `.a, :future-pseudo`, `.a,` (trailing comma), `> .a` at top level, `:has(span, :bogus)`, `:not(::before)`, and `[data-state="Open" s]` each drop the whole rule. The same items inside `:is()` keep the valid selectors: `.t:not(:is(.z, :bogus))` survives as `.t:not(:is(.z))`. Legacy quirk: an unknown non-functional `-webkit-` pseudo-element (`::-webkit-asdf`) is parse-valid and matches nothing (so `.a, ::-webkit-asdf` still styles `.a`), while functional `::-webkit-jkl()` is invalid. Test support with `@supports selector(...)` or `CSS.supports('selector(…)')`; `querySelector` throws `SyntaxError`, and an invalid nested rule drops only itself.

**Syntax & example:**
```css
/* One bad selector kills the whole rule */
.a, .b, button:future-pseudo { color: red; }

/* Forgiving: valid arguments still match */
:is(.a, .b, button:future-pseudo) { color: red; }

/* Feature-gate new selectors */
@supports selector(:has(*)) {
  .card:has(> .badge) { border-color: var(--accent); }
}
```

**Common mistakes:**
- Putting a vendor pseudo-class/element in a shared comma list with critical selectors.
- Expecting `:not()` or `:has()` to forgive bad arguments — wrap them in `:is()`.
- Typos inside `:is()` vanish silently; inspect `selectorText` in DevTools/CSSOM.
- Fix: split risky selectors into their own rule; feature-gate with `@supports selector(...)`.

**Related concepts:** `CSS.01.08` `:is()`/`:where()` · `CSS.01.09` `:not()` · `CSS.01.06` pseudo-classes · `CSS.01.11` nesting (an invalid nested rule drops only itself).

**Sources:** Selectors 4 §3.9, §16.1, Appendix B; CSS Syntax 3 §8.1; MDN Selector list, Error handling; live tests in Chromium 152 (Dec 2026).

---

## Deep-research verification notes (December 2026)

> Browser-observed evidence and spec cross-checks behind the 12 entries above. Live results are from Chromium 152 tests in December 2026; compatibility claims are date-stamped and can change.

- **CSS.01.01 · Rule anatomy.** Live checks: an unknown property or invalid value drops only that declaration; a missing `;` merges two declarations into one invalid value, losing both; an unclosed `{` absorbs following rules as nested rules matching only descendants until EOF; a stray `}` joins the next rule's prelude and kills that rule; unclosed rules, strings, and comments auto-close at EOF, while an unclosed `/*` comments out everything to the next `*/` or EOF. At top level, `@` starts an at-rule and anything else a qualified rule; each item is checked against its grammar, so invalid declarations never invalidate the style rule and unknown at-rules are ignored. Declarations written after a nested rule live on a child `CSSNestedDeclarations` rule; recovery resumes at the next `;` or `}`, not the next line. (CSS Syntax 3 §2.2, §5.5.6, §8.1)
- **CSS.01.02 · Type, class, ID selectors.** `*` contributes `0-0-0` specificity; normal inline styles are `1-0-0-0`; repeated simple selectors add weight (`.t.t` is `0-2-0`, `#id#id` is `2-0-0`). Type matching is ASCII case-insensitive in HTML (`DIV` matches `<div>` and serializes as `div`); class and ID matching is case-sensitive in standards mode. Without a doctype, quirks mode made both case-insensitive in a Chromium 152 live test. A selector list uses the most specific selector in the list that matches the element.
- **CSS.01.03 · Descendant vs child.** Matching is right-to-left from the key selector. `:scope > li` in `querySelectorAll(':scope > li')` restricts to direct children of `list`; in a stylesheet `:scope` matches the root element. With nested `.card` elements, both `.card a` and `.card > a` match the inner card's direct link; `@scope` gives proximity and scoping tools, but an inner `.card` can act as its own scope root, so test isolation rather than assuming `>` or `@scope` alone suffices.
- **CSS.01.04 · Sibling combinators.** Live test on `p1, span, p2, p3`: `span + p` matched only `p2`; `span ~ p` matched `p2` and `p3`; `p + p` matched `p3`; `p ~ p` matched `p2` and `p3`; `.card > * + *` matched every child except the first. Whitespace and an HTML comment between elements did not break `p + span`. `:has(+ p)` matched the element whose next sibling was `p`, not the `p` itself.
- **CSS.01.05 · Attribute selectors.** Chromium 152 does not support the `s` flag: `CSS.supports` returns false, `matches()` throws `SyntaxError`, and a rule containing it is dropped; Firefox 66+ and Safari 27+ support it, and an unknown modifier also invalidates the selector. The `i` flag folds ASCII only: `[data-x="GRÜN" i]` does not match `"grün"`. HTML attribute names are ASCII case-insensitive, and spec-defined enumerated values such as `type` are ASCII case-insensitive both ways (`[type="CHECKBOX"]` matches `type="checkbox"`); `class`, `id`, `data-*`, `role`, and `aria-*` values are case-sensitive.
- **CSS.01.06 · Pseudo-classes.** Live nuance checks: `:empty` ignores comments but `<p> </p>` is not `:empty` (Selectors 4 would relax this; no browser ships it yet per MDN). `:nth-child(An+B of S)` filters siblings by `S` before indexing: with `.v` on items 2, 3, and 5, `li:nth-child(-n+3 of .v)` matches those three, while `li.v:nth-child(-n+3)` matches only the 2nd and 3rd. `:user-invalid` stays false on a pristine empty required input where `:invalid` is already true. Disabled/readonly inputs and `<div>` are `:read-only`; checked checkboxes match `:checked` and `:default`; `indeterminate = true` gives `:indeterminate`, not `:checked`; `<details open>` matches `:open`; shown popovers match `:popover-open`; `lang="en-US"` matches `:lang(en)`; upgraded custom elements match `:defined`.
- **CSS.01.07 · Pseudo-elements.** Chromium 152 rejects pseudo-classes placed after pseudo-elements (`p::before:hover` and `p::first-line:hover` fail `CSS.supports`), although Selectors 4 allows logical and user-action pseudo-classes there; element-backed pseudo-elements such as `::part(btn):hover` and `::file-selector-button:hover` work. Standalone pseudo-elements attach to the universal selector (`::before` = `*::before`; bare `::first-line` and `::first-letter` do too). Legacy single-colon syntax is accepted only for `::before`, `::after`, `::first-line`, and `::first-letter` (`:before` serializes as `::before`; `li:marker` and `input:placeholder` are invalid). `content: "★" / ""` (decorative alt text) is supported in Chromium 152; `getComputedStyle(el, '::before')` works, and Chrome exposes `el.pseudo('::before')`; `::part()` is set from the outer document while `::slotted()` works inside the shadow root's stylesheet.
- **CSS.01.08 · `:is()` and `:where()`.** Live checks: `:is(.t, :bogus-pseudo)` serialized to `:is(.t)` and matched, while `.t, :bogus-pseudo` dropped the whole rule; `:is(:bogus)` stayed valid as `:is()` and matched nothing; `:is(.a .b)` matched the `.b` inside `.a`. `:is(#nope, .t)` beat a later `.t` because the unmatched argument still carries `1-0-0` weight though only `.t` matched; `:where(#x, .t)` lost to a later `.t` and to a later `div`, and an earlier `.t` beat a later `:where(.t)`. Discarded arguments count as zero specificity; `:is(p::before)` and `:is(::before)` dropped the pseudo-element argument and matched nothing.
- **CSS.01.09 · `:not()`.** Live checks: `p:not(#nope)` (`1-0-1`) beat a later `p.t` (`0-1-1`); `#foo:not(#bar)` weighs `2-0-0`. `.t:not(.z, :bogus)` dropped the whole rule (unforgiving), while `.t:not(:is(.z, :bogus))` survived as `.t:not(:is(.z))` and matched. Nested negation works in current browsers: `:not(:not(.t))` matched `.t` in Chromium 152. MDN trap: `body :not(table) a` still styles links inside tables because `td`, `tr`, and other ancestors match `:not(table)`; put the complex selector on the key element instead (`body a:not(table a)`). `:not(.foo)` matches `<html>` and `<body>`; `:not(*)` matches nothing.
- **CSS.01.10 · Selector performance.** Edge's 2023 case study (~5,000 elements, 4× CPU throttling) cut a "Recalculate Style" event from over 900 ms to roughly 300 ms after selector fixes. `.gallery .photo .meta ::selection` had an accidental space, becoming `.gallery .photo .meta *::selection`; the universal key selector forced every element to be checked before ancestors, and fixing it to `.meta::selection` was a large win. `[class*=" gallery-icon--"]::before` substring-matched every class value; replacing it with two classes helped. `.gallery .photo .meta li` became one `.photo-meta` class; removing a global `* { box-sizing: border-box }` helped that demo, and duplicated RTL rules became logical properties. Selector Stats (Edge 109+) requires advanced rendering instrumentation and realistic devices.
- **CSS.01.11 · Nesting.** `&` desugars to `:is(parent-list)`, so its specificity is the highest in the parent selector list: `#a, b { & i }` beat `.foo i` even on `b.foo` in a live test; `:where(&)` reduces that weight to zero. `&` cannot represent pseudo-elements, so `.foo, .foo::before { &:hover }` only targets `.foo:hover`. Inside a compound, order is flexible (`&.foo` equals `.foo&`), but type selectors must come first (`div&`, not `&div`). No Sass-style concatenation exists: `&--modifier`, `&__element`, and `&Bar` are invalid; the nested rule is dropped and the parent survives. CSSOM's `rule.style` omits declarations after the first nested rule (`.a { color: red; & { color: blue; } color: green; }` keeps `red` on `rule.style`; `green` lives on a child `CSSNestedDeclarations` rule). Outside nesting, top-level `&` matched `<html>` in Chrome 152; an invalid nested rule drops only itself.
- **CSS.01.12 · Invalid selectors.** Chromium 152 tests: `.a, :bogus`, `.a, ::-moz-selection`, `.a, ::bogus`, `.a, :future-pseudo`, `.a,` (trailing comma), `> .a` at top level, `:has(span, :bogus)`, `:not(::before)`, and `[data-state="Open" s]` each drop the whole rule. The same items inside `:is()` keep the valid selectors: `.t:not(:is(.z, :bogus))` survives as `.t:not(:is(.z))`. Unknown non-functional `-webkit-` pseudo-elements (`::-webkit-asdf`) are parse-valid and match nothing — `CSS.supports('selector(::-webkit-asdf)')` is false, yet `.a, ::-webkit-asdf` still styles `.a` — while functional `::-webkit-jkl()` is invalid. `querySelector` throws `SyntaxError`; `@supports selector(...)` gates new syntax.
