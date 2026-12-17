# D03 · CSS core — §2 expanded explanations

> Companion to `03-css-core.md` §2 (Cascade, inheritance, cascade layers, theming — 14 concepts).
> IDs and priorities match the compact ledger; IDs are stable.
> Research verified December 2026 (Chromium 152, MDN BCD/webstatus, W3C drafts) — re-verify time-sensitive claims before reusing in 2027+.
> Scope: §2 only.

## Contents

- `CSS.02.01` · Cascade order [P0]
- `CSS.02.02` · Specificity calculation [P0]
- `CSS.02.03` · Specificity wars [P0]
- `CSS.02.04` · `!important` [P1]
- `CSS.02.05` · Inheritance [P0]
- `CSS.02.06` · `inherit`/`initial`/`unset`/`revert` [P1]
- `CSS.02.07` · `@layer` [P0]
- `CSS.02.08` · Layer ordering [P1]
- `CSS.02.09` · Scoping with layers and `:where` [P1]
- `CSS.02.10` · User-agent styles [P1]
- `CSS.02.11` · Presentational hints [P2]
- `CSS.02.12` · Cascade and theming [P1]
- `CSS.02.13` · Specificity of `:is()`/`:where()` [P2]
- `CSS.02.14` · Debugging the cascade [P0]

---

### CSS.02.01 · Cascade order [P0]

**What it is:** The ordered decision process that selects the declared value when multiple CSS declarations set the same property. The cascade is not "last rule wins": it compares declarations by a fixed sequence of criteria and uses source order only as the final tiebreaker.

**Why it matters:** Most "my CSS is not applying" bugs are cascade-order bugs, not specificity bugs. Knowing the order stops the `!important` escalation spiral, avoids fights with layered or inline styles, and explains why an apparently weak rule can beat a strong selector.

**What it does:** Sorts competing declarations by these criteria, in descending precedence:

1. Origin and importance
2. Encapsulation context
3. Element-attached styles (inline `style`)
4. Cascade layers
5. Specificity
6. Scope proximity (`@scope`)
7. Order of appearance

Within origin and importance, from highest to lowest:

- Running transition declarations
- User-agent `!important`
- User `!important`
- Author `!important`
- Running animation declarations
- Normal author declarations
- Normal user declarations
- Normal user-agent declarations

**How it works:** Origin and importance are compared before anything else, so an author `!important` beats inline normal styles and animations, while a UA `!important` beats every author declaration. In shadow DOM, normal declarations from the outer encapsulation context beat inner-context normal declarations, while inner-context `!important` declarations win the important side. Inline styles form their own element-attached step before layers; they are not part of any cascade layer. Layers then reverse their order for `!important`: earlier layers win important conflicts, while later layers and unlayered rules win normal conflicts. Specificity and `@scope` proximity break later ties, and source order is last. Presentational hints sit in a special author-presentational-hint origin below all author rules (see `CSS.02.11`).

Live Chromium 152 checks: document `#host` normal blue beat shadow `:host` normal red; making both important flipped the result to shadow red; an outer low-layer normal rule beat an inner unlayered normal rule; an inner `!important` rule beat an outer low-layer `!important` rule; a running animation beat inline normal green, while inline `!important` beat that animation. A `@scope` rule with lower specificity lost to `#outer a`, confirming specificity sorts before proximity.

**Syntax & example:**
```css
@layer reset, base, components, utilities;

@layer base {
  .button { color: navy; }
}
@layer components {
  .button { color: white; }   /* later normal layer beats base */
}

.button {
  background: black;          /* unlayered normal beats layered normal */
}
```
```html
<button class="button" style="color: orange">Text</button>
<!-- inline normal beats all normal author rules; author !important beats it -->
```

**Common mistakes:**
- Assuming the bottom rule wins without checking origin, layers, inline styles, or specificity.
- Adding `!important` to fix a problem caused by layer order or specificity.
- Expecting unlayered `!important` to beat layered `!important` — important layer order is reversed.
- Treating `@scope` as stronger than specificity or layer order.
- Fix: inspect origin, context, inline style, layer, specificity, and source order in DevTools before editing selectors.

**Related concepts:** `CSS.02.02` specificity calculation · `CSS.02.04` `!important` · `CSS.02.07` `@layer` · `CSS.02.09` scoping · `CSS.02.11` presentational hints · `CSS.02.12` theming · `CSS.02.14` debugging.

**Sources:** CSS Cascading and Inheritance Level 5 §6.1–6.5, §7.3; Level 6 §3.1, §3.5.1; CSS Scoping/Shadow DOM; MDN; live tests in Chromium 152 (Dec 2026).

---

### CSS.02.02 · Specificity calculation [P0]

**What it is:** The weight of a selector, written as a tuple `(A, B, C)`: A counts ID selectors, B counts class selectors, attribute selectors, and pseudo-classes, and C counts type selectors and pseudo-elements. The universal selector and combinators contribute zero. Inline styles act as `(1, 0, 0, 0)` and outrank any selector list.

**Why it matters:** Specificity predicts which rule wins when origin, importance, context, inline status, and layer are equal. Modern functional selectors (`:is()`, `:where()`, `:not()`, `:has()`), nesting `&`, and shadow selectors have non-obvious weights, so guessing produces brittle overrides.

**What it does:** Compares weight column by column — IDs before classes, classes before types. Repeated simple selectors add weight (`.t.t` is `(0,2,0)`, `#id#id` is `(2,0,0)`); five classes still lose to one ID. A selector list uses the weight of the most specific selector that matches the element. Important modern cases:

| Selector | Specificity |
|---|---|
| `*` | `(0,0,0)` |
| `div`, `::before` | `(0,0,1)` |
| `.c`, `[attr]`, `:hover`, `:scope`, `:host` | `(0,1,0)` |
| `#id` | `(1,0,0)` |
| `:is(...)`, `:not(...)`, `:has(...)` | weight of the most specific argument |
| `:where(...)` | `(0,0,0)` |
| `:nth-child(An+B of S)` | `(0,1,0)` + max weight of `S` |
| `:host(compound)` | `(0,1,0)` + argument weight |
| `::slotted(compound)` | `(0,0,1)` + argument weight |
| `&` in nesting | max weight of the parent style rule's selector list; zero in `@scope` |
| inline `style` | `(1,0,0,0)` |

**How it works:** Unmatched arguments still carry weight: `:is(#nope, .t)` and `:not(#nope)` weigh `(1,0,0)` even when the ID branch never matches, and `:nth-child(1 of #nope, .c)` weighs `(1,1,0)` and beat `#li` in a live test. `:is()` and `:where()` use forgiving selector lists; `:not()` and `:has()` are unforgiving. Live results: `.c, :bogus` dropped the whole rule; `:is(.c, :bogus)` survived serialized as `:is(.c)`; `:is(:bogus)` survived as `:is()` and matched nothing; `:not(.c, :bogus)` and `:has(.c, :bogus)` dropped the rule. `:has()` cannot be nested (`:has(:has(.c))` is invalid) and rejects pseudo-elements. `:is(::before)` drops that argument. Shadow tests: `:host(.foo)` beat `:host`; `::slotted(#s)` beat `::slotted(.item)`. A nested parent list `#nope, .parent { & .child { … } }` carried the parent's ID weight and beat `.parent .child`.

**Syntax & example:**
```css
/* (1,0,0) even when only .t matches: the ID argument still counts */
:is(#nope, .t) { color: red; }

/* zero weight: loses to any later same-layer rule with specificity */
:where(#nope, .t) { color: blue; }

/* (1,1,0): pseudo-class + max argument */
li:nth-child(1 of #nope, .c) { font-weight: 700; }
```

**Common mistakes:**
- Thinking only the matched argument counts in `:is()` / `:not()` / `:has()` / `:nth-child(… of S)`.
- Expecting `:where()` to beat a higher layer, inline style, or `!important` — it is only zero specificity.
- Treating five classes as stronger than one ID.
- Putting multiple selectors in `:not()` or `:has()` without checking that every argument is valid; one bad argument kills the rule.
- Forgetting that inline styles outrank all normal selectors; use `!important`, animations, or restructure rather than more IDs.

**Related concepts:** `CSS.02.03` specificity wars · `CSS.02.04` `!important` · `CSS.02.09` scoping · `CSS.02.13` specificity of `:is()`/`:where()` · `CSS.01.08` `:is()`/`:where()` · `CSS.01.09` `:not()` · `CSS.01.11` nesting.

**Sources:** Selectors Level 4 §4.2–4.5, §13.3.1, §15, §16; CSS Nesting Level 1 §4; CSS Scoping/Shadow DOM; live tests in Chromium 152 (Dec 2026).

---

### CSS.02.03 · Specificity wars [P0]

**What it is:** The maintenance anti-pattern where each override needs a heavier selector than the last: classes become IDs, IDs get doubled, and `!important` spreads. It is not a CSS feature — it is the result of choosing specificity as the main conflict-resolution tool.

**Why it matters:** High-specificity selectors are hard to override, leak across components, and make theme swaps, third-party overrides, and refactors fragile. The cost compounds: every future change requires another hack, and reviewers cannot tell which rule is supposed to win.

**What it does:** Prefer structural cascade tools:
- One flat class per component block, with predictable BEM-like names.
- IDs reserved for fragment anchors, `label[for]`, ARIA references, and JavaScript hooks — not styling.
- `:where()` for zero-weight resets, base element rules, and defaults that components should override.
- Cascade layers for priority tiers (`reset`, `base`, `components`, `utilities`).
- `@scope` for component boundaries and proximity — not as a weapon against specificity.
- Custom properties for variants and themes instead of selector escalation.
- Minimal nesting; avoid mirroring deep DOM structure in selectors.

**How it works:** Each strategy changes a different cascade criterion. Layers beat specificity, so moving a rule to a later layer wins without heavier selectors. `:where()` lowers selector weight to zero, so later same-layer component rules win naturally. `@scope` breaks ties by proximity only after specificity and layers; it cannot beat `#page a`. `!important` reverses layer order and blocks theme overrides, so it makes the war worse. Live tests confirmed scoped `a` lost to `#outer a`, and a later layer beat a closer scoped rule. The right move is to choose the cascade axis deliberately: layer for architecture, `:where()` for defensiveness, scope for boundaries, specificity as a last resort.

**Syntax & example:**
```css
@layer reset, base, components, utilities;

@layer reset {
  :where(h1, h2, p, ul, ol) { margin: 0; } /* zero specificity, still in reset */
}

@layer base {
  a { color: inherit; }                     /* component layer can override */
}

@layer components {
  .card a { color: var(--link, navy); }
}
```
```css
/* Anti-pattern: each override adds weight */
.card a.link { color: navy; }
.card .content a.link { color: blue; }
#page .card .content a.link { color: darkblue; }
```

**Common mistakes:**
- Adding another class, ID, or `!important` when the real issue is layer order or source order.
- Using `:where()` to try to beat a later layer — layer order comes before specificity.
- Creating utilities that lose to component selectors, then fixing it with `!important` instead of layer order.
- Wrapping components in ever-deeper descendant selectors until the DOM structure is frozen.
- Fix: inspect which cascade criterion differs before editing; change architecture, not selector weight.

**Related concepts:** `CSS.02.01` cascade order · `CSS.02.02` specificity calculation · `CSS.02.04` `!important` · `CSS.02.07` `@layer` · `CSS.02.09` scoping · `CSS.02.13` `:is()`/`:where()` specificity.

**Sources:** CSS Cascading and Inheritance Level 5 §6.4; Level 6 §3.1, §3.5; Selectors Level 4 §4.4, §15; MDN; live tests in Chromium 152 (Dec 2026).

---

### CSS.02.04 · `!important` [P1]

**What it is:** A declaration annotation that raises the declaration's importance within its origin. It does not add specificity and does not make a declaration unconditionally strongest: origin, UA/user importance, transitions, layers, and inline status still apply.

**Why it matters:** `!important` is sometimes necessary for utilities, legacy overrides, and third-party CSS, but it breaks theming and predictable overrides. Once a theme token or component property is `!important`, normal dark-mode or user-preference overrides cannot win without more `!important`, and layer priority reverses.

**What it does:** In the origin-and-importance order, the important levels are: UA `!important` > user `!important` > author `!important` > animations > normal author > normal user > normal UA. Running transitions outrank everything while active, including `!important`. Among author declarations, inline `!important` beats every layered/unlayered rule `!important`; important layers reverse their normal order (earlier declared layer > later layer > unlayered). A UA `!important` rule cannot be overridden by author `!important`; `input[type="hidden"]` is the live proof. Declarations marked `!important` inside `@keyframes` are ignored.

**How it works (live checks):** `input[type="hidden"]` stayed `display: none` under `input[type="hidden"] { display: block !important; }` because the UA rule is `display: none !important` and UA important is the highest origin. Inline `!important` beat layered `!important`; a vendor `!important` in a low layer beat app `!important` in a later/unlayered position; a running animation beat inline normal green, but inline `!important` beat the animation. An important `revert-layer` is layer-aware: spec §7.3.5 removes the current layer's span "or between its normal and important levels", so it can skip intervening layers and land on an earlier layer's important declaration, an earlier layer's normal declaration, or the previous origin. Live: `revert-layer` important in a later layer rolled to an earlier layer's important rule; in the first layer it rolled to the previous origin.

**Syntax & example:**
```css
/* Utility with documented important: intentionally wins normal rules */
.u-hidden { display: none !important; }

/* Important layers: earlier layer wins the important conflict */
@layer vendor, app;
@layer vendor {
  .widget { color: red !important; }  /* beats app important */
}
@layer app {
  .widget { color: blue !important; } /* loses to vendor !important */
}
```
```html
<!-- Important inline beats all author important rules -->
<p style="color: green !important">...</p>
```

**Common mistakes:**
- Using `!important` to fix normal-vs-layered order; move the rule to a better layer instead.
- Expecting author `!important` to override a UA `!important` rule such as `input[type="hidden"]`.
- Adding `!important` to component or theme-token declarations; the next theme override then needs another one.
- Forgetting that important layer order is reversed.
- Expecting `!important` inside `@keyframes` to work (it is ignored) or expecting it to beat a running transition.

**Related concepts:** `CSS.02.01` cascade order · `CSS.02.06` CSS-wide keywords · `CSS.02.07` `@layer` · `CSS.02.09` scoping · `CSS.02.12` theming.

**Sources:** CSS Cascading and Inheritance Level 5 §6.1, §6.3, §6.4.3, §7.3.5; CSS Animations Level 1; MDN; live tests in Chromium 152 (Dec 2026).

---

### CSS.02.05 · Inheritance [P0]

**What it is:** The mechanism where an inherited property takes its computed value from its parent element. It follows the flat tree, including shadow trees and slots. Non-inherited properties instead use their initial value when no declaration applies. Custom properties inherit by default.

**Why it matters:** Typography, color, line height, and design tokens flow naturally through inheritance; padding, borders, backgrounds, and layout properties do not. Knowing the split prevents global resets that destroy useful defaults, explains form controls that "ignore" page fonts, and explains why custom properties cross shadow boundaries.

**What it does:**
- **Inherited properties** include `color`, `font-family`, `font-size`, `font-weight`, `font-style`, `line-height`, `letter-spacing`, `text-align`, `visibility`, `cursor`, `direction`, and `list-style`.
- **Non-inherited properties** include `padding`, `margin`, `border`, `background`, `display`, `width`, `height`, and `position`.
- `inherit` forces any property, including a non-inherited one, to use the parent's computed value.
- `font: inherit` on form controls copies the whole font shorthand and is the usual way to align buttons/inputs with page text.
- `currentColor` acts as a live reference to the element's computed `color` for properties such as `border-color`, `outline-color`, `background-color`, `fill`, and `text-decoration-color`.
- `text-decoration` is not inherited, but its decoration propagates to in-flow descendants and cannot be removed by a descendant's `text-decoration: none`.
- Registered custom properties can opt out of inheritance with `@property { inherits: false; }`; initial values apply when not inherited.
- `all` resets ordinary properties but does not reset custom properties (see `CSS.02.06`).

**How it works (live checks):** `line-height: 1.5` on a 10px parent computed to 15px and inherited as a factor: a 20px child computed to **30px**. `line-height: 150%` computed to 15px on the parent and the child inherited the fixed **15px**. `font: inherit; color: inherit` on a button copied italic 20px/1.2 monospace, resolved line-height 24px, and color green. Border, outline, background, fill, and text-decoration-color set to `currentColor` all resolved green, and changing the element's color to blue updated `border-color` dynamically. `@property --reg { inherits: false; syntax: "<color>"; initial-value: red; }` gave the child its red initial value while `inherits: true` passed green; unregistered `--plain` inherited green even through `all: initial`. A slotted node inherited the slot's green rather than the host's blue, because inheritance follows the flat tree. Document selectors do not style inside shadow trees, but inherited values and custom properties cross the boundary.

**Syntax & example:**
```css
body {
  color: CanvasText;
  font-family: system-ui, sans-serif;
  line-height: 1.5;          /* unitless factor inherits as a ratio */
}

button, input, select, textarea {
  font: inherit;             /* align form controls with surrounding text */
  color: inherit;
}

.card {
  color: navy;
  border: 1px solid currentColor; /* updates whenever color changes */
}

@property --space {
  syntax: "<length>";
  inherits: false;
  initial-value: 1rem;
}
```

**Common mistakes:**
- Expecting `padding`, `border`, `background`, or `display` to inherit.
- Using a percentage `line-height` (or `em` sizing) where a unitless factor is intended; the computed length is inherited instead of recomputing for the child.
- Setting only `font-family: inherit` on inputs/buttons; set `font: inherit` to catch size, weight, style, and line height.
- Trying to remove an ancestor underline with `text-decoration: none` on a child.
- Assuming `currentColor` is fixed at parse time, or that `all` resets custom properties.
- Forgetting that shadow-tree inheritance follows the flat tree through slots.

**Related concepts:** `CSS.02.06` `inherit`/`initial`/`unset`/`revert` · `CSS.02.10` user-agent styles · `CSS.02.12` theming · `CSS.01.02` type, class, ID selectors.

**Sources:** CSS Cascading and Inheritance Level 5 §7.1–7.2; CSS Values and Units; CSS Color 4; CSS Text Decoration 4; CSS Custom Properties 1; CSS Properties and Values API 1; CSS Scoping 1 §4.1.1; live tests in Chromium 152 (Dec 2026).

---

### CSS.02.06 · `inherit`/`initial`/`unset`/`revert` [P1]

**What it is:** The CSS-wide keywords accepted by every property, plus the `all` shorthand that applies one of them to every property at once. Modern CSS has six values: `inherit`, `initial`, `unset`, `revert`, `revert-layer`, and `revert-rule`. They control defaulting, not ordinary value choice, and they interact with origin and layer order.

**Why it matters:** Explicit resets make component boundaries predictable, but the keywords are easy to confuse. `revert` rolls back an origin; `revert-layer` rolls back a layer; `revert-rule` ignores one style rule. Choosing the wrong one can expose the wrong layer, skip a presentational hint, or leave a theme property stuck. The `all` shorthand is powerful but does not reset custom properties or HTML semantics.

**What it does:**

| Keyword | Effect |
|---|---|
| `inherit` | Uses the parent's computed value; works on non-inherited properties too. On the root, uses the initial value. |
| `initial` | Uses the property's initial value from its definition table. |
| `unset` | Acts as `inherit` for inherited properties and `initial` for non-inherited properties. |
| `revert` | Rolls back to the previous origin. In the UA origin it is equivalent to `unset`; in the user origin it rolls back to UA; in the author origin it rolls back to user/UA. |
| `revert-layer` | Rolls back to the previous cascade layer; if none remains, rolls back to the previous origin. |
| `revert-rule` | Acts as if the current style rule had not existed for that property; other rules in the same layer still apply. In the animation origin it behaves like `revert-layer`. |

`all` accepts the same CSS-wide keywords and resets all properties **except** `direction`, `unicode-bidi`, and custom properties (`--*`). Live: `all: initial` reset `color-scheme` to `normal` and `color` to black, but left `direction: rtl`, `unicode-bidi: bidi-override`, a registered `--reg` value, and inherited `--tok` untouched. `all: revert-layer` and `all: revert-rule` also work.

**How it works:** `revert` and `revert-layer` differ on presentational hints (see `CSS.02.11`). Cascade 5 §6.5 treats the author presentational-hint origin as part of the author origin for `revert`, so author `revert` skips hints and reaches UA defaults; for `revert-layer` the hint origin is **not** part of the author origin, so an unlayered/layered rollback can land on the hint. Live `<img width="100">`: `width: revert` computed `0px`, while `width: revert-layer` computed `100px`. `revert-rule` live tests: `.a { color: red } .a { color: blue; color: revert-rule }` produced red, proving earlier declarations in the same rule are ignored too; chaining two `revert-rule` rules skipped both and found the first concrete earlier rule; `all: revert-rule` reverted both color and padding of the current rule; in `@scope (.card) { a { color: green } a { color: revert-rule } }` the rule fell to green; with no earlier scoped rule it fell through to an earlier layer; in a low layer, a current unlayered rule with `revert-rule` fell to that layer. `revert-layer` important declarations follow spec §7.3.5's "or between its normal and important levels" rule: they can skip intervening important layers and land on an earlier layer's important value, its normal value, or the previous origin. `all: initial` does **not** wipe button semantics: live `<button>` remained enabled, focusable, clickable, `tabIndex 0`, and `type="submit"`; only CSS was reset.

**Syntax & example:**
```css
@layer base, theme;

@layer base {
  .card { color: navy; padding: 1rem; }
}
@layer theme {
  .card { color: revert-layer; }        /* navy from base layer */
}

.icon { color: revert-rule; }           /* this rule is ignored for color */
.card { all: revert-rule; }             /* ignore this rule for every property */

img { width: revert-layer; }            /* falls back to width attribute hint */
button { all: unset; }                  /* removes styling; HTML semantics remain */
```

**Common mistakes:**
- Thinking `all: initial` wipes button semantics — it resets CSS, not HTML behavior.
- Expecting `all` to reset custom properties, `direction`, or `unicode-bidi`.
- Confusing `revert` (origin), `revert-layer` (layer), and `revert-rule` (rule).
- Expecting `revert-rule` to fall back to an earlier declaration in the same rule; the whole rule is ignored for that property.
- Expecting `revert-layer` to reach UA defaults when an earlier layer still has a value — it lands on that earlier layer.
- Using `revert-rule` without support check in older browsers; it is Baseline newly available in September 2026 (Chrome 148, Firefox 150, Safari 27). Gate with `@supports (color: revert-rule)`.

**Related concepts:** `CSS.02.04` `!important` · `CSS.02.05` inheritance · `CSS.02.07` `@layer` · `CSS.02.11` presentational hints · `CSS.02.12` theming · `CSS.01.01` rule anatomy.

**Sources:** CSS Cascading and Inheritance Level 5 §3.2, §6.5, §7.3.1–7.3.6; MDN `revert`, `revert-layer`, `revert-rule`, `all`; MDN BCD/webstatus; HTML Standard; live tests in Chromium 152 (Dec 2026).

---

### CSS.02.07 · `@layer` [P0]

**What it is:** The at-rule for declaring cascade layers: named groups of style rules whose priority is ordered separately from specificity. `@layer name { … }` is a block rule containing styles; `@layer a, b;` is a statement rule that establishes order without adding styles. Layers can be anonymous, nested (including dotted names such as `framework.base`), or assigned by `@import url(...) layer(name)`.

**Why it matters:** Layers let a codebase declare priority tiers (`reset`, `base`, `components`, `utilities`) without escalating selectors. They are also the reliable way to import third-party CSS at low priority. The tradeoff is that order is global within an origin and `!important` reverses it, so layer design must be deliberate.

**What it does:** Within the author origin:
- **Normal declarations:** unlayered > later declared layer > earlier declared layer.
- **Important declarations:** earlier declared layer > later declared layer > unlayered.
- Nested layers sit inside their parent layer. Direct declarations in the outer layer beat nested sublayers in normal order; important order reverses that.
- Anonymous `@layer { … }` blocks are always new, distinct layers; the second anonymous normal layer beats the first.
- `revert-layer` rolls back to the previous layer: later layer → earlier layer; unlayered → last explicit layer; first layer → previous origin.
- `@import url("vendor.css") layer(vendor)` places the imported sheet in layer `vendor`; `@import` also supports `supports(...)` and media conditions.

**How it works (live checks):** With `@layer A` red, `@layer B` blue, and an unlayered green rule, green won; removing the unlayered rule made blue beat red. With all three important, A red beat B blue, and B blue beat unlayered green. A `@import` with `layer(vendor) supports(display: grid) media="screen"` loaded successfully; CSSOM exposed `CSSImportRule.layerName = "vendor"`, `supportsText = "display: grid"`, and `media.mediaText = "screen"`. Revert-layer live: a rule in B rolled to A; unlayered rolled to the last explicit layer; the first layer rolled to the previous origin. For important declarations, `revert-layer` in a later layer rolled to an earlier layer's important declaration; in the first layer it rolled to the previous origin, skipping later important layers. CSSOM exposes `CSSLayerBlockRule.name` (empty string for anonymous) and `CSSLayerStatementRule.nameList`. For nested layer naming, spec §8.1 says `@layer outer { @layer foo.bar { } }` gives the inner rule the name `"foo.bar"`, not `"outer.foo.bar"`.

**Syntax & example:**
```css
@import url("vendor.css") layer(vendor);
@layer reset, base, components, utilities;

@layer base {
  .card { color: navy; }
}

@layer components {
  .card { color: white; }     /* wins over base in normal order */
  .card--muted { color: gray; }
}

@layer base {
  .card { padding: 1rem; }    /* stays in base; cannot jump ahead */
}

/* Unlayered normal styles beat all layered normal styles */
.card { background: black; }
```

**Common mistakes:**
- Expecting unlayered `!important` to win — unlayered is lowest on important conflicts.
- Wrapping vendor CSS in a low layer while vendor uses `!important`; vendor important then wins the important side.
- Putting theme overrides in a layer that comes before base tokens; later layers still win normal conflicts.
- Assuming a later `@layer` block or statement reorders layers already created (see `CSS.02.08`).
- Using `revert-layer` expecting UA defaults when an earlier layer still provides a value.
- Forgetting that `@layers` order is per origin and global across stylesheets; naming collisions merge into the same layer.

**Related concepts:** `CSS.02.04` `!important` · `CSS.02.06` `revert-layer` · `CSS.02.08` layer ordering · `CSS.02.09` scoping · `CSS.02.12` theming · `CSS.02.14` debugging.

**Sources:** CSS Cascading and Inheritance Level 5 §6.4, §7.3.5, §8; MDN `@layer`; MDN BCD/webstatus; live tests in Chromium 152 (Dec 2026).

---

### CSS.02.08 · Layer ordering [P1]

**What it is:** The rules that decide the priority order of cascade layers. Order is established by the first appearance of each layer name in final CSS order within an origin, not by which block contains the most recent rule.

**Why it matters:** Creating a layer late silently gives it different priority than intended. A later `@layer` statement does not reorder existing layers, and a layer declared inside a false conditional does not join the order. Declaring the full layer order up front is the reliable way to keep theme tokens, components, and utilities predictable.

**What it does:**
- `@layer reset, base, components, utilities;` establishes order without adding rules.
- First appearance creates a layer; a later new name is appended after existing layers.
- Repeating an existing layer name adds rules to that layer without moving it.
- `@layer B, A;` after A already exists only registers new B after A; it does not move A ahead of or behind prior layers.
- Layers inside `@media` / `@supports` join the order when the condition is true; when false, those blocks do not establish order (the CSSOM may still contain the nested block rule under the conditional rule).
- Anonymous layers are unique and ordered where they appear.
- Nested layers use dotted names; `@layer framework.base, framework.theme;` orders sublayers inside `framework`.
- Spec note: layer rules inside non-global conditions such as container queries are always applied to layer order by spec; this pass did not live-test container queries.

**How it works (live checks):** `@layer A { red } @layer B, A; @layer B { blue }` computed blue: A was created first, so the later statement appended B after A; the later B block won normally. `@media (width < 1px) { @layer X { red } } @layer Y { blue } @layer X { green }` computed green: false media did not register X before Y, so the later `@layer X` was a new layer appended after Y. With a true `@media (width > 1px)`, X registered first and Y's blue won. `@supports (display: bogus)` behaved like the false media case, computed green. In the false `@media` case, CSSOM still showed the `CSSMediaRule` containing a `CSSLayerBlockRule`, but that block did not contribute to layer order. `@layer A` then `@layer B, A` then B blue produced order `["A", "B"]` in `CSSLayerStatementRule.nameList`, and B's later blue won.

**Syntax & example:**
```css
/* Good: declare every layer up front */
@layer reset, base, theme, components, utilities;

@layer theme { :root { --accent: #0b5fff; } }
@layer components { .button { background: var(--accent); } }
```
```css
/* Fragile: components exists first, so utilities is appended after it */
@layer components { .button { background: navy; } }
@layer utilities { .button--ghost { background: transparent; } }
@layer reset, base, utilities, components; /* too late to reorder */
```
```css
/* Conditional declarations: only true conditions register names */
@media (min-width: 48rem) {
  @layer wide { .grid { gap: 2rem; } }
}
```

**Common mistakes:**
- Adding a new layer at the end of the file and expecting it to sit in the middle of the priority order.
- Trying to reorder already-created layers with a later `@layer` statement.
- Registering layers inside conditionals and assuming they count even when the condition is false.
- Assuming two anonymous `@layer { … }` blocks share priority.
- Fix: declare the complete order once at the top, then fill layers by name; use true media/supports blocks only when conditionally ordering layers is intended.

**Related concepts:** `CSS.02.07` `@layer` · `CSS.02.09` scoping · `CSS.02.12` theming · `CSS.02.14` debugging.

**Sources:** CSS Cascading and Inheritance Level 5 §6.4.1–6.4.4, §8; MDN `@layer`; CSS Cascading 6; live tests in Chromium 152 (Dec 2026).

---

### CSS.02.09 · Scoping with layers and `:where` [P1]

**What it is:** The combined use of cascade layers (priority tiers), `:where()` (zero specificity), and `@scope` (scoped rules with a scope root and optional limit) to keep third-party CSS from leaking and component defaults easy to override. Shadow DOM also scopes styles, but these three tools work in ordinary author CSS.

**Why it matters:** Third-party widgets and broad resets often win because of high specificity or because they sit unlayered. Layers place vendor CSS below app CSS; `:where()` makes resets harmless; `@scope` limits selectors to a component subtree. Used together, they keep overrides predictable without IDs or `!important` — provided you respect their limits.

**What it does:**
- **Layers:** put vendor/reset CSS in low layers and app components in later layers. Layer order beats specificity, so a `:where()` rule in a later layer still beats a strong selector in an earlier layer.
- **Important reversal:** layered protection only works for normal declarations. Vendor `!important` in a low layer jumps to highest important priority and beats app `!important`.
- **`:where()`:** zero specificity, no layer priority. It is ideal inside the intended layer for base element rules and defaults that components can override.
- **`@scope (<start>) [to (<limit>)] { … }`:** matches elements inside the scope root (`<start>`), optionally excluding the limit element and its descendants. The root itself is included (`:scope` matches it).
- `@scope` prelude and limit add no specificity; direct declarations inside `@scope` behave as `:where(:scope)`, zero specificity; `:scope` inside `@scope` is `(0,1,0)`; `&` inside `@scope` behaves as `:where(:scope)`.
- Scope proximity is compared after layers and specificity; a closer scope breaks ties, and a scoped rule beats an unscoped rule at equal specificity.
- Nested `@scope` works; inner scopes are constrained by outer scopes. `CSSScopeRule.start` / `.end` expose the prelude selectors without parentheses.

**How it works (live checks):** With `<div id="outer" class="outer"><div id="inner" class="inner"><a id="a">`, `#outer a` red beat `@scope (.inner) { a { blue } }` in both source orders — specificity is compared before proximity. A scoped `#a` beat an unscoped `#a` regardless of order (equal specificity, scoped wins), and a closer inner scope wins ties among scoped rules regardless of source order. A later layer's red beat an earlier layer's scoped blue. `#outer #a` beat `@scope (.inner) { #a { blue } }` on raw specificity. Direct declarations in `@scope (.card) { a { … } }` lost to `.card` regardless of order because they weigh zero. With `@scope (.card) to (.content)`, links inside `.card` outside `.content` matched, while `.content` links and deep descendants did not. Scoped selectors are relative to the scope root: inside `@scope (.card)`, `.page a` did not match when `.page` was outside the scope, and inside `@scope (.inner)` the selector `.inner #a` did not match because it required a nested `.inner`; write `a` or `:scope a` instead. CSSWG issue #14699 (open Oct 2026) flags §3.5.1's "regardless of specificity" wording against §3.1; Chromium follows specificity first.

**Syntax & example:**
```css
@layer vendor, reset, base, components, utilities;

@layer vendor {
  /* vendor.css placed here via @import ... layer(vendor) */
  .widget a { color: purple; }
}

@layer base {
  :where(.card) a { color: inherit; }     /* zero specificity, above vendor layer */
}

@layer components {
  @scope (.card) to (.card__content) {
    a { color: var(--link, navy); }        /* only inside .card, outside content */
    & > strong { color: inherit; }         /* & is zero-specificity :where(:scope) */
  }
}
```

```css
/* Don't expect @scope to beat specificity or layer order */
@scope (.inner) { a { color: blue; } }      /* loses to #outer a */
@layer early { @scope (.inner) { a { color: blue; } } } /* loses to later layer */
```

**Common mistakes:**
- Wrapping vendor CSS in a low layer but leaving vendor `!important` declarations in place — they win the important side.
- Using `:where()` in an earlier layer and expecting it to beat a later layer; layers come before specificity.
- Expecting `@scope` to override an ID or a later layer; proximity only breaks ties after specificity and layers.
- Writing selectors in `@scope` whose key ancestors live outside the scope root; use scope-relative selectors such as `a` or `:scope a`.
- Forgetting the `to (...)` limit excludes the limit element itself and its descendants.
- Assuming `&` or direct declarations in `@scope` have normal specificity; both are zero.

**Related concepts:** `CSS.02.01` cascade order · `CSS.02.02` specificity calculation · `CSS.02.07` `@layer` · `CSS.02.13` `:is()`/`:where()` specificity · `CSS.01.03` descendant vs child · `CSS.01.08` `:is()` and `:where()`.

**Sources:** CSS Cascading and Inheritance Level 6 §3.1, §3.5, §4.1; Selectors Level 4; CSS Nesting Level 1 §5; MDN `@scope`, `:where()`; webstatus.dev (`@scope` Baseline 2026-03-24); live tests in Chromium 152 (Dec 2026); CSSWG issue #14699.

---

### CSS.02.10 · User-agent styles [P1]

**What it is:** The browser's built-in UA stylesheet (plus presentational hints) that gives unstyled HTML its defaults: block elements, margins, list markers, link colors, table layout, form-control appearance, hidden states, and dialog/popover behavior. The HTML Standard §15 Rendering defines the expected defaults, but each engine's exact stylesheet differs.

**Why it matters:** UA defaults explain much of the "it looks different in Safari/Firefox" gap and why form controls ignore page fonts. They also interact with the cascade: most UA rules are normal and easily overridden, but a few are `!important` and cannot be overridden by author CSS without matching the right importance. A minimal reset preserves useful semantics while removing unwanted spacing and font mismatches.

**What it does (live Chromium 152 samples):**
- `html`, `body`: block; `body` margin `8px`.
- `h1`: block, bold, `2em` with block margins around `0.67em`.
- `ul`: block with `padding-inline-start: 40px`; `li` uses `list-item` with disc markers.
- Links: underlined; default link color `rgb(0, 0, 238)`.
- `button`, `input`, `select`: default font Arial `13.3333px`; controls do not inherit page font by default.
- `button`: `inline-block` with themed background/border and centered text; under `color-scheme: dark` the default button flipped to white text/border and a darker background. `input` and form controls generally use `box-sizing: border-box` / appearance-based sizing.
- `details`: block; `summary`: `list-item`; closed details hide its content.
- `select`, `textarea`: `inline-block`; textarea uses `white-space: pre-wrap`, monospace, ~`13.3333px`.
- `fieldset`: block, groove border with padding; `table`: `display: table`, `border-collapse: separate`.
- `[hidden]`: `display: none` (normal UA rule); author `display: block` or `display: flex` overrides it and makes the element visible.
- `[hidden="until-found"]`: `display: block` plus `content-visibility: hidden`.
- `input[type="hidden"]`: `display: none !important`; author `display: block !important` loses to the UA important rule.
- Closed `<dialog>` and `[popover]`: `display: none`. `dialog.showModal()` becomes `display: block` and `position: fixed` with centered auto margins; `::backdrop` computed to `rgba(0, 0, 0, 0.1)` in Chromium 152. Open popover: `display: block`, `position: fixed`, `inset: 0`, centered auto margins, transparent backdrop.

**How it works:** UA normal declarations sit at the bottom of the cascade, so author normal rules, layers, and inline styles beat them regardless of specificity. UA `!important` rules sit at the very top of the origin order, above author `!important`, which is why `input[type="hidden"]` cannot be forced visible by author CSS. Presentational hints are a separate origin below author rules (see `CSS.02.11`). `color-scheme` changes the system colors and themed appearance UA uses for controls and canvas; Chrome/Edge/Firefox/Safari differ in exact defaults, especially form controls, `dialog::backdrop`, focus rings, and search inputs. `all: initial` on a button strips its CSS defaults but not its HTML semantics.

**Syntax & example:**
```css
/* Minimal, semantic-friendly reset */
*, *::before, *::after { box-sizing: border-box; }

body { margin: 0; }

img, svg, video { display: block; max-width: 100%; }

button, input, select, textarea {
  font: inherit;
  color: inherit;
}

[hidden] { display: none !important; } /* guard against display overrides */
```
```html
<!-- Native dialog with browser backdrop -->
<dialog id="settings">…</dialog>
<script>
  document.getElementById('settings').showModal();
</script>
```

**Common mistakes:**
- Setting `[hidden] { display: flex }` or a generic `.panel { display: block }` and accidentally revealing hidden content; guard with `[hidden] { display: none !important }`.
- Expecting author CSS to override `input[type="hidden"]`; its UA rule is `!important`.
- Copying Chromium's exact default pixels into cross-browser expectations; Firefox and Safari defaults differ.
- Resetting `* { margin: 0; padding: 0 }` everywhere and then re-adding spacing one component at a time.
- Removing focus outlines without a visible `:focus-visible` replacement.
- Forgetting `font: inherit` on form controls and wondering why buttons/inputs use Arial 13.3333px.

**Related concepts:** `CSS.02.06` CSS-wide keywords · `CSS.02.11` presentational hints · `CSS.02.12` theming · `CSS.02.14` debugging · `CSS.01.02` type, class, ID selectors.

**Sources:** HTML Standard §15 Rendering; CSS Cascading and Inheritance Level 5 §6.2, §6.5; MDN; live tests in Chromium 152 (Dec 2026); Firefox/Safari behavior from BCD/spec, not live-tested.

---

### CSS.02.11 · Presentational hints [P2]

**What it is:** Legacy styling carried by HTML/SVG attributes rather than CSS rules: HTML `width`, `height`, `align`, `bgcolor`, the `<font>` element, and SVG presentation attributes such as `fill` and `stroke`. Cascade 5 §6.5 says document-language styling must be translated into CSS and enter either the UA origin or a special author-presentational-hint origin between the user and author origins. HTML attributes such as `width`/`height` enter that presentational-hint origin; SVG presentation attributes map into the author origin.

**Why it matters:** Presentational hints look like low-priority inline styles, but they are not ordinary specificity-0 author rules. A `:where()` rule in the lowest layer still beats an HTML `width` attribute. The hint origin also produces the sharp `revert` vs `revert-layer` difference, and SVG hints explain the classic "SVG icon ignores `currentColor`" bug.

**What it does:**
- Hints lose to **every** author-origin style rule, including zero-specificity `:where()` rules in the earliest layer. They are not compared by specificity against author rules because they sit in a lower-priority origin.
- Hints beat normal user and UA author styles (unless the document language maps a hint into the UA origin).
- For `revert`, the author presentational-hint origin counts as part of the author origin; author `revert` therefore skips hints and reaches user/UA values.
- For `revert-layer`, the hint origin is **not** part of the author origin; unlayered/layered rollback can fall back to the hint value.
- `!important` declarations are not produced by presentational attributes; they remain normal-level hints.

**How it works (live checks):** `<img width="100" height="50">` computed `100px × 50px`; an author rule `width: 40px; height: 30px` won; and `@layer low { :where(img) { width: 40px; height: 30px } }` also won even though `:where()` has zero specificity — confirming origin/layer precedence over specificity. `<div align="center">` mapped to computed `text-align: -webkit-center`; author `text-align: left` won. Inline SVG `<rect fill="red">` lost to CSS `fill: blue`; inline `style="fill: green"` beat external CSS; `fill="currentColor"` resolved from the SVG root's `color` (set green), so it rendered green. An SVG loaded as `<img src="icon.svg">` did **not** inherit the page's green `color`: its image document computed its own `currentColor` (black in the canvas pixel test), even though the page was green. `img { width: revert }` returned `0px` (skipped the width hint to UA default), while `img { width: revert-layer }` returned `100px` (fell back to the hint).

**Syntax & example:**
```html
<!-- Legacy width/height attributes: overridden by any author CSS -->
<img src="hero.jpg" width="800" height="450" alt="Hero">

<!-- Inline SVG: currentColor follows the page's color -->
<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">
  <path fill="currentColor" d="…"/>
</svg>

<!-- SVG as image: its own document does not inherit page color -->
<img class="icon" src="icon.svg" alt="">
```
```css
@layer low {
  :where(img) { width: 100%; height: auto; } /* still beats width/height attrs */
}

.icon { color: currentColor; } /* inline SVG inherits; <img src="icon.svg"> does not */
```

**Common mistakes:**
- Relying on HTML `width`/`height` attributes for final layout; use CSS or CSS `aspect-ratio` so responsive rules win cleanly.
- Expecting a presentational hint to beat a low-layer `:where()` rule; it cannot.
- Using `fill="currentColor"` inside an SVG referenced by `<img>` and expecting the surrounding page color to apply — use inline SVG or style the image asset independently (or use a CSS mask).
- Mixing presentation attributes and CSS for SVG fill/stroke without deciding which is the source of truth; CSS wins.
- Assuming `revert` and `revert-layer` treat presentational hints the same way.

**Related concepts:** `CSS.02.01` cascade order · `CSS.02.06` `revert`/`revert-layer` · `CSS.02.10` user-agent styles · `CSS.02.05` inheritance · `CSS.02.09` layers and `:where()`.

**Sources:** CSS Cascading and Inheritance Level 5 §6.5; HTML Standard §15 Rendering; SVG 2 presentation attributes; MDN; live tests in Chromium 152 (Dec 2026).

---

### CSS.02.12 · Cascade and theming [P1]

**What it is:** Using cascade features — custom-property tokens, layers, `color-scheme`, `light-dark()`, `prefers-color-scheme`, and theme selectors such as `[data-theme]` — to swap themes predictably. `color-scheme` tells the browser which color schemes the page supports; `light-dark(light, dark)` resolves a value from the element's used color scheme; `prefers-color-scheme` reflects the user/browser preference.

**Why it matters:** Theming fails when a hard-coded component color beats a theme token, when a dark override sits in an earlier layer than the base token, or when `light-dark()` is used without declaring `color-scheme` (so it always resolves light). `color-scheme` also affects UA form controls, canvas, and system colors, which is how dark mode can feel native without restyling every control.

**What it does:**
- `color-scheme` grammar: `normal | [ light | dark | <custom-ident> ]+ && only?`. `normal` is the default. `only` restricts the element to the listed schemes and asks the UA not to override them (for example, via UA forced darkening). Live serialization normalized `only light` → `light only`, `only dark` → `dark only`, `only light dark` → `light dark only`. Because arbitrary `<custom-ident>` values are accepted, `CSS.supports('color-scheme', 'bogus')` returned `true`; do not use `CSS.supports` to validate known scheme names. `normal light` was invalid.
- `color-scheme` inherits. A child can set `color-scheme: light` under a dark parent and flip `light-dark()` and system colors for its subtree.
- `light-dark(light, dark)` picks the first value when the used color scheme is light, the second when dark. Without any declared `color-scheme`, the used scheme is light even when the OS prefers dark; live `light-dark(red, blue)` returned red. With `color-scheme: dark` it returned blue; `light dark` and `dark light` also returned blue on the dark test host.
- System colors and UA controls follow the used scheme: live `CanvasText`, `Canvas`, `ButtonFace`, and `LinkText` flipped under dark; default button colors changed from light-themed to white text/border over a darker background. `all: initial` resets `color-scheme` to `normal`.
- `<meta name="color-scheme" content="dark">` (or `light dark`) informs the browser of supported schemes before CSS loads. Live: computed `color-scheme` on `<html>` remained `normal`, yet `light-dark()` resolved dark and `Canvas` background became dark; `meta content="light"` forced light under a dark host. This is the early-hint mechanism for avoiding flashes, though real first-paint timing was not measured.
- Layer order controls token overrides: live `@layer theme, tokens` made a dark token override in `theme` lose to base `tokens`; `@layer tokens, theme` let the dark override win. Declare base tokens before theme overrides.

**How it works:** Put `color-scheme` and base tokens in an early layer, put `[data-theme]` / `prefers-color-scheme` overrides in a later theme layer, and let components consume role tokens without hard-coded colors. Use `light-dark()` for values that should flip automatically with each element's used scheme, and `prefers-color-scheme` media queries when whole token sets or layouts need different values. For manual switching, `:root[data-theme="dark"] { color-scheme: dark; --accent: … }` in the theme layer overrides the base tokens and flips UA controls/system colors. A hard-coded color or an `!important` token defeats the theme; move it to a token and fix layer order instead. `[data-theme]` selectors at the root are usually higher specificity than component rules and live in a later layer, so they win normal conflicts without `!important`.

**Syntax & example:**
```html
<meta name="color-scheme" content="light dark">
```
```css
@layer tokens, theme, components;

@layer tokens {
  :root {
    color-scheme: light dark;
    --surface: light-dark(#ffffff, #121212);
    --text: light-dark(#111111, #f5f5f5);
    --accent: #0b5fff;
  }
}

@layer theme {
  :root[data-theme="dark"] {
    color-scheme: dark;
    --accent: #8ab4ff;
  }
  :root[data-theme="light"] {
    color-scheme: light;
  }
}

@layer components {
  .card {
    background: var(--surface);
    color: var(--text);
    border: 1px solid color-mix(in srgb, var(--text) 20%, transparent);
  }
  .button { background: var(--accent); color: var(--surface); }
}
```

**Common mistakes:**
- Using `light-dark()` without declaring `color-scheme`; it stays light even on a dark OS.
- Hard-coding colors in components so they survive dark mode.
- Putting theme overrides in an earlier layer than the base tokens.
- Relying only on `prefers-color-scheme` and providing no manual `[data-theme]` override.
- Using `!important` on token declarations; the theme layer can then no longer override them.
- Forgetting `<meta name="color-scheme">` and accepting a light flash before CSS applies; cross-browser meta behavior and real paint timing should be rechecked.
- Treating `color-scheme: bogus` as invalid — the grammar accepts custom identifiers, so validate scheme names yourself.

**Related concepts:** `CSS.02.01` cascade order · `CSS.02.04` `!important` · `CSS.02.05` inheritance · `CSS.02.07` `@layer` · `CSS.02.08` layer ordering · `CSS.02.10` user-agent styles.

**Sources:** CSS Color Adjustment Level 1 §2.1–2.2, §2.4; CSS Color Level 5 §7; HTML Standard (`meta name="color-scheme"`); web.dev `color-scheme`; MDN; MDN BCD/webstatus; live tests in Chromium 152 (Dec 2026).

---

### CSS.02.13 · Specificity of `:is()`/`:where()` [P2]

**What it is:** The weight rules for functional pseudo-classes that take selector lists, plus the closely related `:not()`, `:has()`, `:nth-child(… of S)`, nesting `&`, and `@scope` declaration behaviors. `:where()` always contributes zero specificity; `:is()`, `:not()`, and `:has()` contribute the specificity of their most specific argument.

**Why it matters:** A helper described as "low specificity" can silently outrank components if it uses `:is(.btn, #primary)` or a nesting `&`. Forgiving lists also hide errors: an invalid branch disappears inside `:is()`/`:where()` but can kill the entire rule inside `:not()`/`:has()`. These are the most common modern specificity surprises.

**What it does:**
- `:where(S)` → `(0,0,0)`, always.
- `:is(S)` → the most specific selector in `S`, even if that selector does not match the current element.
- `:not(S)`, `:is(S)`, `:has(S)` → the specificity of their most specific argument (the pseudo-class itself adds nothing); `:where()` is always zero.
- `:has(S)` → most specific argument; cannot be nested and rejects pseudo-elements.
- `:nth-child(An+B of S)` → `(0,1,0)` plus the most specific selector in `S`.
- Nesting `&` → max specificity of the parent style rule's selector list (or zero when no parent, and `:where(:scope)` inside `@scope`).
- Inline `style` → `(1,0,0,0)`; the universal selector and combinators add zero.

**How it works (live checks):** `:is(.c, :bogus)` was accepted and serialized to `:is(.c)`; `:where(.c, :bogus)` was accepted with zero weight; `:is(:bogus)` stayed valid as `:is()` and matched nothing; `:where(:bogus)` stayed valid as `:where()`. In contrast, `:not(.c, :bogus)` and `:has(.c, :bogus)` dropped the whole rule. `:has(:has(.c))` and `:has(::before)` were invalid (`CSS.supports` false); `:is(::before)` dropped that argument. `:is(#nope, .t)` beat later `.t`; `:is(:where(#x))` was zero and lost to `.c`; `:where(#x, .t)` lost to later `.t`; `:nth-child(1 of #nope, .c)` beat `#li`; nested `#nope, .parent { & .child { … } }` beat `.parent .child`; `:host(.foo)` beat `:host`; `::slotted(#s)` beat `::slotted(.item)`. Chromium 152 quirk: `CSS.supports('selector(:is(.c, :bogus))')` returned false even though the same selector in a stylesheet was accepted as `:is(.c)`; inspect CSSOM/`selectorText` rather than trusting `CSS.supports('selector(...)')` alone for forgiving lists.

In practice, `:where()` removes selector weight only. It does not beat source order within the same layer, a later layer, inline styles, or `!important`; use it inside the layer where you want a safe default and let components in a later layer override it.

**Syntax & example:**
```css
/* Zero-weight base: any later component rule can override */
:where(.button, button) { background: transparent; }

/* Dangerous: carries ID weight even when only .button matches */
:is(.button, #primary) { padding: 0.75rem 1rem; }

/* Forgiving: invalid argument is dropped, valid selectors still match */
.card :is(a, button, :future-pseudo) { color: inherit; }

/* Unforgiving: one invalid argument drops the whole rule */
.card :not(a, :bogus) { color: inherit; }
```

**Common mistakes:**
- Assuming `:is(.a, #b)` weighs like `.a`; it weighs like `#b` even on an element matching only `.a`.
- Assuming `:where()` can beat layer order, source order, inline styles, or `!important`.
- Putting invalid arguments in `:not()` or `:has()`; unlike `:is()`/`:where()`, those lists are unforgiving.
- Nesting `:has()` or putting pseudo-elements inside it.
- Forgetting that `&` in nesting carries the max parent specificity, while inside `@scope` it is zero.
- Trusting `CSS.supports('selector(:is(…bogus…))')` to predict whether a forgiving stylesheet rule survives.

**Related concepts:** `CSS.02.02` specificity calculation · `CSS.02.03` specificity wars · `CSS.02.09` scoping · `CSS.01.08` `:is()` and `:where()` · `CSS.01.09` `:not()` · `CSS.01.11` nesting · `CSS.01.12` invalid selectors.

**Sources:** Selectors Level 4 §4.2–4.5, §13.3.1, §15, §16; CSS Nesting Level 1 §4–5; CSS Scoping/Shadow DOM; CSS Cascading and Inheritance Level 6 §3.5; MDN; live tests in Chromium 152 (Dec 2026).

---

### CSS.02.14 · Debugging the cascade [P0]

**What it is:** The workflow for determining why a declaration lost: check parsing, selector matching, origin/importance, context, inline styles, layer order, specificity, scope proximity, source order, and inheritance — in that order of cascade criteria. CSS fails silently, so inspecting the computed result and the CSSOM is faster than rewriting rules by guesswork.

**Why it matters:** A dropped declaration (invalid value), a dropped selector list (invalid selector), a losing layer, and an inherited value look identical in the browser until you inspect. Guessing leads to `!important`, ID escalation, and rewrites that never address the actual cause. A short systematic check usually finds the issue in one pass.

**What it does (live Chromium 152 results):**
- `#x { color: red; color: bogus; padding: 1px; }` → `color: red` and `padding: 1px` survived; `bogus` was dropped only as an individual declaration, and `CSS.supports('color', 'bogus')` was false while `CSS.supports('color', 'red')` was true.
- `#x, :bogus { … }` → the whole rule was dropped and absent from CSSOM.
- `:not(.c, :bogus)` and `:has(.c, :bogus)` → whole rule dropped.
- `:is(.c, :bogus)` → rule survived, serialized as `:is(.c)`.
- `:is(:bogus)` → rule survived as `:is()` and matched nothing; `:where(:bogus)` likewise became `:where()`.
- `CSS.supports('selector(:is(.c, :bogus))')` returned false even though stylesheet parsing accepted the same selector; do not use `CSS.supports('selector(...)')` alone as proof for forgiving lists.
- CSSOM exposes `CSSStyleRule`, nested rules as `CSSNestedDeclarations`, `CSSLayerBlockRule.name`, `CSSLayerStatementRule.nameList`, `CSSImportRule.layerName` / `supportsText` / `media`, and `CSSScopeRule.start` / `.end`; `getMatchedCSSRules` is undefined; `getComputedStyle(el, '::before')` and `el.computedStyleMap()` work.

**How it works:** Start with the winning declaration in DevTools → Computed and trace backward:
1. **Declared?** View the CSSOM rule text; invalid declarations disappear individually. A missing semicolon can merge two declarations into one invalid value and drop both.
2. **Selector valid and matching?** `el.matches(selector)`; invalid selector lists drop the rule. Forgiving `:is()`/`:where()` may silently discard branches; inspect `selectorText`.
3. **Origin / importance / context?** UA `!important` beats author `!important`; authors beat UA normal; outer normal beats inner normal in shadow contexts; inner `!important` beats outer `!important`.
4. **Inline?** Normal inline beats normal author rules; important inline beats author `!important` rules.
5. **Layer order?** List layers and confirm where the rule sits; unlayered normal is highest, unlayered important is lowest; a late new layer is appended last.
6. **Specificity → scope proximity → source order?** Compare weights, then scope roots, then order. `@scope` only breaks ties after specificity and layers.
7. **Inherited or initial?** If no declaration applies, check whether the property inherits (DevTools Computed shows the inherited source) or falls to its initial value.

DevTools notes from Chrome documentation (not automated in this pass): the Styles pane strikes through overridden declarations and shows matched/unmatched selectors; hovering a selector shows its specificity; the Layers view lists cascade layer order. UI details change frequently, so re-verify in current DevTools.

**Syntax & example:**
```js
const el = document.querySelector('.button');
const cs = getComputedStyle(el);

cs.color;                                  // winning computed value
el.matches(':is(.button, #primary)');      // selector matches?
CSS.supports('color', 'revert-rule');      // declaration syntax supported?
getComputedStyle(el, '::before').content;  // pseudo-element computed style
[...document.styleSheets[0].cssRules].map(r => r.cssText); // parsed CSSOM
```
```css
/* Feature-gate newer cascade values before relying on them */
@supports (color: revert-rule) {
  .legacy { color: revert-rule; }
}
```

**Common mistakes:**
- Rewriting CSS before checking whether the declaration or selector was dropped during parsing.
- Treating an invalid declaration as if it killed the rule — only an invalid selector list does that at rule level.
- Trusting `CSS.supports('selector(:is(...))')` for forgiving lists; confirm with the stylesheet/CSSOM.
- Adding `!important` without checking layer order, inline styles, or UA important rules.
- Looking only at the element's rules and forgetting inheritance from an ancestor or the flat-tree slot parent.
- Forgetting `[hidden]` can be overridden by `display` rules, while `input[type="hidden"]` cannot be overridden by author `!important`.
- Ignoring the CSSWG #14699 `@scope` wording issue when comparing prose specs to browser behavior; Chromium follows specificity before proximity.

**Related concepts:** `CSS.02.01` cascade order · `CSS.02.02` specificity calculation · `CSS.02.04` `!important` · `CSS.02.06` CSS-wide keywords · `CSS.02.07` `@layer` · `CSS.02.09` scoping · `CSS.02.11` presentational hints · `CSS.02.12` theming · `CSS.01.12` invalid selectors.

**Sources:** CSS Syntax Level 3 §8.1; CSS Cascading and Inheritance Level 5 §6–7; Level 6 §3; CSSOM; Selectors Level 4 §16; MDN Error handling; Chrome DevTools CSS documentation; live tests in Chromium 152 (Dec 2026).

---

## Deep-research verification notes (December 2026)

> Browser-observed evidence and spec cross-checks behind the 14 entries above.
> Live results are from Chromium 152 tests in December 2026; compatibility claims are date-stamped and can change.

- **CSS.02.01 · Cascade order.** Live Chromium 152: document `#host` normal blue beat shadow `:host` normal red; both `!important` flipped to shadow red; outer low-layer normal beat inner unlayered normal; inner `!important` beat outer low-layer `!important`; running animation beat normal inline green, while inline `!important` beat that animation; `#outer a` beat `@scope (.inner) { a }`. Specificity sorts before scope proximity (CSSWG issue #14699 open as of Oct 2026).
- **CSS.02.02 · Specificity calculation.** Live: `[id="x"]` tied `.c`; later `:root` beat `html`; `:is(#nope, .t)` and `:not(#nope)` carried `(1,0,0)`; `:nth-child(1 of #nope, .c)` beat `#li`; parent-list max applied to nested `&`; `:host(.foo)` beat `:host`; `::slotted(#s)` beat `::slotted(.item)`; `.c, :bogus` dropped the rule while `:is(.c, :bogus)` survived.
- **CSS.02.03 · Specificity wars.** Architecture guidance cross-checked against live layer/proximity behavior; `@scope` does not beat higher specificity, later layers beat closer scopes, and `:where()` does not beat layer order.
- **CSS.02.04 · `!important`.** Live: UA `!important` kept `input[type="hidden"]` at `display: none` despite author `display: block !important`; inline important beat layered important; important layer order reversed; running transitions override important declarations; `!important` inside keyframes is ignored.
- **CSS.02.05 · Inheritance.** Live: `line-height: 1.5` on 10px parent → 15px, 20px child → 30px; `150%` computed 15px and inherited 15px; `font: inherit` transferred italic 20px/1.2 monospace (24px line height); `currentColor` updated border/outline/background/fill and changed dynamically; `@property inherits: false` reset the child to initial red; slotted nodes inherited from `<slot>`; `all: initial` did not clear custom properties.
- **CSS.02.06 · CSS-wide keywords.** Live: `all: initial` left button semantics intact (enabled, focusable, clickable, `type=submit`) and preserved `direction`/`unicode-bidi`/custom properties; `revert` vs `revert-layer` differed on presentational hints (`<img width="100">` → `0px` vs `100px`); `revert-rule` ignored the whole current rule for the property, chained correctly, and worked in layers and `@scope`; important `revert-layer` followed spec §7.3.5's normal/important span.
- **CSS.02.07 · `@layer`.** Live: normal order A < B < unlayered; important order A > B > unlayered; anonymous layers separate; nested direct declarations beat nested layers normally; `@import ... layer(vendor) supports(...) media` set `CSSImportRule.layerName`, `supportsText`, and `media`; layer CSSOM exposes block names and statement name lists.
- **CSS.02.08 · Layer ordering.** Live: `@layer A` then `@layer B, A` then `@layer B` appended B after A; false `@media`/`@supports` did not register a layer before a later layer; true conditions did; the false conditional's `CSSLayerBlockRule` still appeared in CSSOM inside its media rule.
- **CSS.02.09 · Scoping with layers and `:where()`.** Live: `#outer a` and `#outer #a` beat scoped lower-specificity rules; scoped `#a` beat unscoped `#a` at equal specificity regardless of order; closer inner scope won ties; layers beat proximity; direct `@scope` declarations and `&` were zero-specificity; scoped selectors are relative to the scope root (`.page a` inside `@scope (.card)` did not match an outside `.page`); `CSSScopeRule.start/end` exposed prelude text without parentheses.
- **CSS.02.10 · User-agent styles.** Chromium 152 snapshots: body margin 8px; h1 2em/0.67em margins; ul 40px inline-start padding; form controls Arial 13.3333px; dark `color-scheme` changed button colors; `[hidden]` was overridable, `input[type="hidden"]` was not; `hidden="until-found"` used `content-visibility: hidden`; closed dialog/popover were `display: none`; modal dialog was fixed/block with `::backdrop` `rgba(0,0,0,0.1)`.
- **CSS.02.11 · Presentational hints.** Live: `<img width="100" height="50">` overridden even by layered `:where(img)`; `align="center"` mapped to `-webkit-center`; SVG `fill` attribute lost to CSS and inline style; `currentColor` failed across SVG-as-`<img>` (canvas pixel black while page was green); `revert` skipped the hint while `revert-layer` landed on it. Cascade 5 §6.5 confirms the separate author-presentational-hint origin.
- **CSS.02.12 · Cascade and theming.** Live: `CSS.supports('color-scheme', 'bogus')` true because `<custom-ident>` is accepted; `only light` serialized `light only`; `light-dark()` returned light without a declared scheme and dark with `color-scheme: dark`; `@layer theme, tokens` made dark token overrides lose while `@layer tokens, theme` let them win; `<meta name="color-scheme">` influenced used scheme while computed `color-scheme` stayed `normal`.
- **CSS.02.13 · Specificity of `:is()`/`:where()`.** Live: forgiving `:is(.c, :bogus)` serialized as `:is(.c)`; `:is(:bogus)` serialized as `:is()` and matched nothing; `:not(.c, :bogus)` and `:has(.c, :bogus)` dropped whole rules; `:has(:has(.c))` invalid; `CSS.supports('selector(:is(.c, :bogus))')` returned false while stylesheet parsing accepted the same selector.
- **CSS.02.14 · Debugging the cascade.** Live: invalid declaration dropped individually and omitted from CSSOM; invalid selector list dropped the whole rule; `:is()` errors survived; CSSOM exposed `CSSNestedDeclarations`, layer rules, `CSSImportRule.layerName`, and `CSSScopeRule.start/end`; `getMatchedCSSRules` undefined. DevTools UI behavior taken from Chrome docs, not automated.

### Refresh checklist for 2027+

Before reusing or republishing these notes:

- **Recheck compatibility:** MDN BCD and webstatus.dev for `@scope`, `revert-rule`, `light-dark()`, `:has()`, nesting, layers, and `color-scheme` — Baseline statuses will move.
- **Recheck CSSWG issue #14699:** `@scope` §3.5.1 wording may be corrected; confirm whether browser behavior still matches weak proximity.
- **Re-run live tests:** current Chromium, Firefox, and Safari for UA defaults, `dialog`/popover/backdrop, `[hidden]`, `input[type="hidden"]`, form-control fonts, and `color-scheme` effects on controls.
- **Re-test `<meta name="color-scheme">`:** live testing here was Chromium only; cross-browser behavior and real first-paint/FOUC timing remain unverified.
- **Re-test `revert-rule` edges:** keyframe/animation origin, `style` attribute, and interaction with conditional-value syntax as support expands.
- **Recheck DevTools:** Styles pane, Layers view, specificity tooltip, and CSSOM APIs change more often than CSS specs do.
- **Check for new cascade/CSS features:** newly shipped features may add useful examples, but the core order, specificity, inheritance, layer, and CSS-wide-keyword explanations should remain stable.
- **Update only dated claims:** keep the conceptual explanations unless a spec change or browser behavior contradicts them.
