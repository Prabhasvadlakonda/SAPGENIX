# D03 · CSS core — §8 expanded explanations

> Companion to `03-css-core.md` §8 (Custom properties & theming — 11 concepts).
> IDs and priorities match the compact ledger; IDs are stable.
> Compatibility notes verified December 2026 (Chromium 158, MDN BCD, W3C drafts) — re-verify before citing as current.
> Scope: §8 only.

## Contents

- `CSS.08.01` · Custom property syntax [P0]
- `CSS.08.02` · Cascade and custom properties [P0]
- `CSS.08.03` · Fallbacks [P1]
- `CSS.08.04` · `@property` registration [P1]
- `CSS.08.05` · Token layering [P0]
- `CSS.08.06` · Scoped theming [P1]
- `CSS.08.07` · Theme switching [P0]
- `CSS.08.08` · System preference [P1]
- `CSS.08.09` · Custom properties and JS [P2]
- `CSS.08.10` · Token documentation [P1]
- `CSS.08.11` · Token anti-patterns [P0]

---

### CSS.08.01 · Custom property syntax [P0]

**What it is:** An author-defined property whose name starts with two hyphens (`--*`, a `<dashed-ident>` other than `--` itself). Per CSS Variables L1/L2, its value is `<declaration-value>?`, it is inherited, its initial value is the guaranteed-invalid value, and its computed value is the specified value with variables substituted (or guaranteed-invalid). It is consumed with `var(--name, fallback)`. Names are case-sensitive, and CSS gives custom properties no built-in meaning beyond this.

**Why it matters:** Custom properties are the foundation of every token system: one declaration feeds every `var()` use, so a theme or brand change is one edit. They also carry values across component boundaries and into shadow DOM, which ordinary properties cannot do. Because a bad custom property is never a parse error, silent failure is the default.

**What it does:**
- Stores a token stream, not a typed value; any tokens are allowed except unmatched brackets, a top-level `;`, and `!important` (parsed as priority, not value).
- Substitutes textually at computed-value time, then re-checks the consuming property's grammar; failure is *invalid at computed-value time* (property reverts to inherited or initial, no error).
- Can hold an empty value (`--x:;`), which is valid and is **not** guaranteed-invalid.
- Works only in property values — never in property names, selectors or at-rule preludes.

**How it works:** `--Case-Test` and `--case-test` are different properties (live: only the exact case matched; the other used its fallback). The value is resolved per element after the cascade: `var()` references are substituted, then the declaration is validated. `initial` on an unregistered property resets it to guaranteed-invalid, which serializes as the empty string; an actually empty value (`--x:;`) serializes as `""` too but behaves differently in `var()` (no fallback). Chromium trims surrounding whitespace when serializing a spaced value.

**Syntax & example:**
```css
:root {
  --color-accent: var(--accent-700);
  --button-bg: var(--color-accent);
}

.button {
  background: var(--button-bg, var(--color-accent));
}
```

**Common mistakes:**
- Typo or case mismatch (`--Accent` vs `--accent`) — silently reverts, no console error.
- Using `var()` in a selector or media query — ignored; the rule never matches.
- Treating `--x: ;` as "no value" — it is a valid empty value and suppresses the fallback.
- Long alias chains with no static check: renaming a primitive breaks consumers silently.

**Related concepts:** `CSS.02.01` cascade order · `CSS.08.02` cascade and custom properties · `CSS.08.03` fallbacks.

**Sources:** CSS Variables L2 §2–3; MDN Using CSS custom properties, `var()`; live tests in Chromium 158 (Dec 2026).

---

### CSS.08.02 · Cascade and custom properties [P0]

**What it is:** Custom properties are ordinary cascade participants: origin and importance, layers, specificity and source order decide which `--x` wins, exactly as for `color`. They inherit by default, so an ancestor's value applies to the whole subtree until something closer overrides it.

**Why it matters:** It explains the two most common token bugs: an override that "doesn't reach" a component (something closer re-declared the token) and a token that "disappears" (a cycle or an invalid substitution). Because the cascade does the work, theming can be declarative (attributes, classes) instead of JavaScript re-rendering.

**What it does:**
- Obeys normal cascade order: origin+importance → layer → specificity → order.
- Inherits down the tree, including across shadow boundaries, unless registered with `inherits: false`.
- Resolves CSS-wide keywords like any property: `initial`, `inherit`, `unset`, `revert`, `revert-layer`.
- Detects dependency cycles: mutually referencing properties become invalid at computed-value time.
- Is not reset by `all` (which excludes `direction`, `unicode-bidi` and custom properties).

**How it works:** Live checks in Chromium 158: an important stylesheet declaration (`--c: red !important`) beat an inline non-important one (`blue`). A child with `all: unset` still inherited `--x: red`. A token set on a host (`--shadow-token: 20px`) was readable inside its shadow root. With `@property ... inherits: false`, a child read the initial `0px` while its parent had `10px`; with `inherits: true`, the child inherited the parent's color. A cycle (`--ab: var(--ba); --ba: var(--ab)`) made both invalid, and `var(--ab, orange)` still resolved to the fallback.

**Syntax & example:**
```css
:root { --color-bg: var(--neutral-50); }
[data-theme="dark"] { --color-bg: var(--neutral-950); }
.card { background: var(--color-bg); }
```

**Common mistakes:**
- A component re-declares its own token locally, so the theme override never reaches it.
- `inherits: false` on a theming token: children never see the parent's value.
- A dependency cycle: both properties silently become invalid.
- Specificity wars between `:root`, `[data-theme]` and component selectors.

**Related concepts:** `CSS.02.01` cascade order · `CSS.02.07` `@layer` · `CSS.08.06` scoped theming.

**Sources:** CSS Variables L1/L2 §2–3; CSS Properties and Values API L1 §2; MDN Using CSS custom properties, Inheritance; live tests in Chromium 158 (Dec 2026).

---

### CSS.08.03 · Fallbacks [P1]

**What it is:** The optional second argument of `var()`. Everything after the first comma is the fallback: `var(--foo, red, blue)` has the fallback `red, blue`, and `var(--foo,)` is a valid empty fallback. A fallback may itself contain `var()`.

**Why it matters:** It is the only resilience mechanism a custom property has, but it is narrower than most people think: it protects against a *missing* token, not a *wrong* one. Misreading it produces "my fallback isn't working" bugs.

**What it does:**
- Substitutes only when the referenced property has the guaranteed-invalid value: undeclared and unregistered; `initial` on an unregistered property; or invalid at computed-value time (e.g. a cycle) while unregistered or registered with `syntax: "*"`.
- Is ignored when a registered property has a non-universal `syntax` and an `initial-value` (the initial value is used instead).
- Is **not** used when the token is defined but invalid for the consuming property.
- Supports nested `var()` and commas inside the fallback.

**How it works:** Live matrix in Chromium 158: missing token → fallback used (`blue`); defined-but-invalid (`--defined-invalid: 12px` in `color`) → fallback not used, inherited black; cycle → fallback used (`orange`); `--x:;` → fallback not used; `initial` → fallback used (`pink`); registered `--reg-len` with `initial-value: 0px` → `padding: var(--reg-len, 9px)` computed `0px`; nested fallback → `purple`; `var(--missing, a, b)` → `"a, b"`; `var(--missing,)` → `""`.

**Syntax & example:**
```css
.button {
  background: var(--color-accent, var(--accent-700));
  color: var(--color-on-accent, #ffffff);
}
```

**Common mistakes:**
- Assuming the fallback rescues a present-but-wrong value.
- Assuming a fallback beats a registered initial value.
- Treating an empty value as missing.
- Reading `var(--x, red, blue)` as two alternatives.

**Related concepts:** `CSS.08.01` custom property syntax · `CSS.08.04` `@property` registration · `CSS.04.08` `calc()` (same invalid-at-computed-value-time behavior).

**Sources:** CSS Variables L2 §3; CSS Properties and Values API L1 §2.7; MDN `var()`; live tests in Chromium 158 (Dec 2026).

---

### CSS.08.04 · `@property` registration [P1]

**What it is:** The `@property` at-rule (or `CSS.registerProperty()` in JS) registers a custom property with a type, an inheritance flag and an initial value. It turns a string token into a typed property.

**Why it matters:** Registration validates values, supplies a default, controls inheritance, and enables interpolation for animations and transitions. It is what lets a color token animate or a gradient angle sweep smoothly; unregistered custom properties animate discretely.

**What it does:**
- `syntax` describes the accepted grammar: data types (`<color>`, `<length>`, `<number>`, `<angle>`, …), `|` combinators, `+` (space-separated) and `#` (comma-separated) multipliers, custom idents, or the universal `*`.
- `inherits` decides whether descendants inherit; `initial-value` is the default.
- Missing required descriptors, or an `initial-value` that does not parse per `syntax`, invalidates the rule.

**How it works:** Per the Houdini spec, `syntax` and `inherits` are required, and `initial-value` is required unless `syntax: "*"`. `initial-value` must be computationally independent (`10px` is valid, `3em` is not). The last valid `@property` wins; `registerProperty()` beats `@property` for the same name. Live in Chromium 158: `initial-value: red` under `<length>` was ignored, so the property stayed unregistered and inherited `7px`; the shorthand form `@property --short-int <integer>: 3;` is **not implemented** (read `""`); the multiplier syntax `<color>#` parsed `red, blue` as `rgb(255, 0, 0), rgb(0, 0, 255)`; a registered `<color>` serialized as `rgb(0, 255, 0)`; an invalid value set from JS computed to the initial value.

**Syntax & example:**
```css
@property --progress {
  syntax: "<percentage>";
  inherits: false;
  initial-value: 0%;
}

.meter {
  --progress: 42%;
  width: var(--progress);
  transition: --progress 200ms ease-out;
}
```

**Common mistakes:**
- Missing descriptor → the whole rule is ignored; the property stays unregistered.
- `initial-value` with a relative unit → rule ignored.
- Expecting a gradient image to interpolate; only registered components do.
- Expecting `@supports` to detect registration; feature-test with `CSS.registerProperty` instead.
- Relying on the shorthand syntax in browsers that do not implement it.

**Related concepts:** `CSS.08.01` custom property syntax · `CSS.08.03` fallbacks · `CSS.09.04` transition syntax.

**Sources:** CSS Properties and Values API L1 §2–3; MDN `@property`; live tests in Chromium 158 (Dec 2026).

---

### CSS.08.05 · Token layering [P0]

**What it is:** A three-tier token architecture: primitives (raw values such as `--neutral-50`, `--accent-700`), semantic roles (`--color-bg`, `--color-text`, `--color-accent`) and component tokens (`--button-bg`, `--card-padding`). Each tier aliases the one below; components read only the top.

**Why it matters:** It lets a rebrand or a dark theme change one tier instead of every component, and keeps a single source of truth: the same gray exists once. The DTCG format describes the same idea with aliases/references, groups and `$type` inheritance.

**What it does:**
- Primitives are descriptive, not meaningful (`--neutral-900`, not `--dark-color`).
- Roles map primitives to purpose (`--color-text: var(--neutral-900)`).
- Component tokens map roles to a component (`--button-bg: var(--color-accent)`).
- References resolve transitively; circular references are invalid and must be caught by tooling.
- Themes remap roles (`[data-theme="dark"] { --color-bg: var(--neutral-950); }`); primitives stay fixed.

**How it works:** Each `var()` resolves through the chain at computed-value time. DTCG formalizes tokens as name+value pairs with types, groups with inherited `$type`, aliases/references such as `{color.palette.black}`, composite tokens and `$deprecated`. The tiers themselves are a design-system convention, not a CSS feature; the browser only sees custom properties.

**Syntax & example:**
```css
:root {
  --color-accent: var(--accent-700);   /* role */
  --button-bg: var(--color-accent);    /* component */
}

.button { background: var(--button-bg); }
```

**Common mistakes:**
- Components reading primitives: a rebrand requires component edits.
- Too many tiers or aliases: a value change is hard to trace.
- Duplicated gray ramps, or role aliases pointing at each other.
- Dead component tokens that nothing documents or consumes.

**Related concepts:** `CSS.08.06` scoped theming · `CSS.08.10` token documentation · `CSS.08.11` token anti-patterns · `CSS.06.03` semantic color roles.

**Sources:** DTCG Format Module (draft 2025.10) §3–7; DTCG glossary; MDN Using CSS custom properties.

---

### CSS.08.06 · Scoped theming [P1]

**What it is:** Applying a theme to a subtree instead of the whole document by overriding tokens there: `[data-theme="dark"]`, `.tenant-b`, a media query, or a component scope.

**Why it matters:** It enables per-region themes (a dark hero inside a light page), multi-tenant branding and embedded widgets without re-rendering components, because components only read tokens.

**What it does:**
- An override on an ancestor applies to all descendants until something closer overrides again.
- Competes by specificity: `[data-theme="dark"]` on `:root` versus `:root`; `:where()` keeps an override weak.
- Cannot scope registered tokens with `inherits: false` by inheritance.
- Crosses shadow boundaries, so a host-level theme reaches component internals; `::part` handles non-token styling.
- Can be driven by a media query: `@media (prefers-color-scheme: dark) { :root { … } }`.

**How it works:** Custom properties inherit per subtree (live: the host token reached a node inside a shadow root; the `inherits: false` exception was confirmed). The attribute only selects a rule; no JavaScript is required to apply the styles, though something must set the attribute once.

**Syntax & example:**
```css
:root { --color-bg: var(--neutral-50); }
[data-theme="dark"] { --color-bg: var(--neutral-950); }
.tenant-b { --color-accent: var(--accent-600); }
```

**Common mistakes:**
- A component pins a token locally, so the scope stops at it.
- Hard-coded values inside components bypass tokens entirely.
- `inherits: false` on theme tokens.
- The theme swap needs a re-render because JS read the values once.

**Related concepts:** `CSS.08.02` cascade and custom properties · `CSS.08.05` token layering · `CSS.08.07` theme switching.

**Sources:** CSS Variables L2 §2; MDN Using CSS custom properties, Using shadow DOM; live tests in Chromium 158 (Dec 2026).

---

### CSS.08.07 · Theme switching [P0]

**What it is:** Changing themes at runtime (light/dark/system, tenant) without a flash of the wrong theme: set the theme attribute and `color-scheme` before first paint, persist the choice, and let CSS tokens do the rest.

**Why it matters:** A white flash on every load in dark mode is a visible defect, and a late theme swap causes a repaint and layout shift. Avoiding it is cheap before paint and expensive afterwards.

**What it does:**
- `<meta name="color-scheme">` in `<head>` before any stylesheet lets the UA paint the canvas, scrollbars and controls in the right scheme immediately.
- A blocking inline script (no `defer`, no `type="module"`) reads storage and sets `data-theme` on `<html>` before first paint.
- CSS maps `[data-theme]` to token overrides; `color-scheme` on `:root` should match.
- Preference is persisted and `prefers-color-scheme` is respected when nothing is stored.
- CSS-only alternative: `light-dark()` plus `color-scheme` follows the system with no script.

**How it works:** `color-scheme` sets the element color scheme, which drives system colors, UA widgets and `light-dark()`; the meta tag communicates it before CSS arrives. `light-dark()` returns its first value under `light`/no preference and the second under `dark` (live: `lime` under `dark`, `red` under `light` and under no preference). The inline script must run synchronously in `<head>`; deferred or module scripts run after paint and reproduce the flash.

**Syntax & example:**
```html
<meta name="color-scheme" content="light dark">
<script>
  try {
    const saved = localStorage.getItem("theme");
    if (saved) document.documentElement.dataset.theme = saved;
  } catch (_) {}
</script>
```
```css
:root { color-scheme: light; --color-bg: var(--neutral-50); }
[data-theme="dark"] { color-scheme: dark; --color-bg: var(--neutral-950); }
```

**Common mistakes:**
- Deferred or module script: runs after paint, so the flash happens.
- Missing `color-scheme` meta or property: white canvas and light scrollbars even with dark tokens.
- Theme applied after hydration or framework mount.
- `localStorage` throwing in privacy modes without a try/catch.

**Related concepts:** `CSS.08.06` scoped theming · `CSS.08.08` system preference · `CSS.06.10` dark mode color strategy.

**Sources:** CSS Color Adjustment L1 §2; MDN `color-scheme`, `light-dark()`, `prefers-color-scheme`; web.dev light-dark; live checks in Chromium 158 (Dec 2026).

---

### CSS.08.08 · System preference [P1]

**What it is:** Respecting the user's OS/UA color preference with `@media (prefers-color-scheme: dark)`, the `color-scheme` property and `light-dark()`, while letting a manual choice win.

**Why it matters:** Users expect their OS choice to be respected by default; forcing a theme is a usability and accessibility defect.

**What it does:**
- `prefers-color-scheme` queries the *page* color scheme; values are `light` and `dark` (no active preference reports `light`).
- `color-scheme` on an element sets its *element* color scheme, which drives system colors, `light-dark()` and UA widgets; `only light` opts out of UA darkening.
- `light-dark(a, b)` returns `a` for light or no preference and `b` for dark; it requires `color-scheme: light dark`.
- A manual override wins only if the media block is gated (`:root:not([data-theme="light"])`) or the subtree changes `color-scheme` under `light-dark()`.

**How it works:** The user's preferred scheme is combined with the page's supported schemes to produce the page color scheme (queryable by `prefers-color-scheme`); each element can override it. Live: `light-dark(red, lime)` gave `lime` under `color-scheme: dark`, `red` under `light`, and `red` with no preference. `var()` is not substituted in media queries (`matchMedia('(min-width: var(--bp))')` never matches).

**Syntax & example:**
```css
:root {
  color-scheme: light dark;
  --color-bg: light-dark(var(--neutral-50), var(--neutral-950));
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) { --color-text: var(--neutral-100); }
}
```

**Common mistakes:**
- The media query comes later in the sheet and overrides the manual choice.
- `light-dark()` without `color-scheme`: always the light value.
- Dark mode forced regardless of preference.
- Assuming `no-preference` still exists as a value; it reports `light`.

**Related concepts:** `CSS.08.07` theme switching · `CSS.08.06` scoped theming · `CSS.06.10` dark mode color strategy.

**Sources:** CSS Color Adjustment L1 §2; CSS Color 5 §7; MDN `prefers-color-scheme`, `light-dark()`, `color-scheme`; live checks in Chromium 158 (Dec 2026).

---

### CSS.08.09 · Custom properties and JS [P2]

**What it is:** The CSSOM bridge: `element.style.setProperty("--x", value)`, `element.style.getPropertyValue("--x")`, and `getComputedStyle(element).getPropertyValue("--x")`.

**Why it matters:** It enables runtime theming, measurement (passing layout numbers back to CSS) and framework integration, but it is also an easy way to create stale values and layout thrashing.

**What it does:**
- Values are strings: units must be included (`"12px"`, not `12`).
- `setProperty(name, value, priority)`: `priority` is `"important"` or `""`; a value containing `!important` is rejected.
- Registered properties: an invalid value is still stored in the inline declaration but computes to the registered initial value; `setProperty` is not a validator.
- `getComputedStyle()` returns resolved values: registered `<color>` serializes as `rgb(…)`, unset tokens as `""`, and Chromium trims surrounding whitespace.
- Reads force style resolution; interleaving reads and writes causes forced synchronous layout.

**How it works:** Live in Chromium 158: `setProperty('--reg-len', 'notalength')` stored `"notalength"` but the computed value was `"0px"`; `"42px"` stored and computed as-is; an unregistered token accepted `"not a length at all"`; `setProperty('--imp', 'red !important')` stored `""` (declaration dropped); a registered `"<color>#"` set to `nonsense` computed to its initial `rgb(255, 0, 0)`. Batch reads (then writes) to avoid layout thrash.

**Syntax & example:**
```js
const root = document.documentElement;
root.style.setProperty("--scroll-y", window.scrollY + "px");
const bg = getComputedStyle(root).getPropertyValue("--color-bg").trim();
```

**Common mistakes:**
- Values read once and never updated on resize.
- Missing units → invalid at computed-value time.
- Read/write loops → layout thrash.
- Assuming JS-set invalid values are rejected.
- `!important` inside the value: the declaration is dropped.

**Related concepts:** `CSS.08.01` custom property syntax · `CSS.08.04` `@property` registration · `CSS.06.09` custom properties and theme runtime.

**Sources:** MDN CSSStyleDeclaration `setProperty()`, `getComputedStyle()`, Using CSS custom properties (Values in JavaScript); live tests in Chromium 158 (Dec 2026).

---

### CSS.08.10 · Token documentation [P1]

**What it is:** Keeping tokens documented and alive: one source of truth, generated docs, usage references and a deprecation path (`$description` and `$deprecated` in DTCG, comments in CSS).

**Why it matters:** A token nobody knows about is dead weight; three tokens for the same gray is drift. Documentation is what makes a token system maintainable across a team.

**What it does:**
- Source of truth: a token file (DTCG JSON or `tokens.css`), never hand-copied values.
- Generates CSS, docs and platform outputs from it with translation/documentation tools.
- Gives every token a description and a type; deprecated tokens carry a note and a removal date.
- Lets CI flag unused or duplicate tokens.

**How it works:** A token pipeline reads the source file, resolves aliases, and emits platform artifacts plus documentation. DTCG adds `$description`, `$extensions`, `$deprecated` and type metadata per token or group; documentation tools are a formal role in that ecosystem. Without regeneration and deprecation, docs rot and old tokens never leave.

**Syntax & example:**
```json
{
  "color": {
    "accent": {
      "$type": "color",
      "$value": "{accent.700}",
      "$description": "Primary action color; replaces --accent since 1.0"
    }
  }
}
```

**Common mistakes:**
- Duplicate values under different names.
- Tokens with no consumer.
- Docs generated once and never regenerated.
- No deprecation path, so old tokens live forever.

**Related concepts:** `CSS.08.05` token layering · `CSS.08.11` token anti-patterns · `CSS.19` design systems (see `19-design-systems.md`).

**Sources:** DTCG Format Module (draft 2025.10) §5.2; DTCG glossary; `assets/tokens.css`.

---

### CSS.08.11 · Token anti-patterns [P0]

**What it is:** Naming and structure smells that lock bad design into a token system: semantic names on raw values, numbered ramps with no roles, component tokens that mirror CSS properties, over-tokenizing one-offs, and dead or duplicate tokens.

**Why it matters:** Tokens are hard to rename once consumed; a bad token is a permanent public API. The cost compounds with every component.

**What it does:**
- Confuses the tiers: a primitive with a role name, or a role that is really a raw value.
- Creates property-mirroring component tokens (`--button-padding-left-2`) instead of decisions (`--button-padding`).
- Leaves scale sprawl: `--gray-1…20` with no semantic layer, so components consume raw ramps.
- Accumulates dead and duplicate tokens.

**How it works:** Consumed tokens become de facto API: renaming breaks every `var()` reference (silently, at computed-value time). Primitives should be descriptive, roles semantic, and component tokens decision-level; numbered primitive ramps are fine as long as roles sit on top and components never read them directly.

**Syntax & example:**
```css
/* Bad */
--button-padding-left-2: 8px;
--gray-1: #f8f9fa;

/* Good */
--space-2: 0.5rem;
--color-bg-subtle: var(--neutral-100);
```

**Common mistakes:**
- `--button-padding-left-2` sprawl.
- `--gray-1…20` as the only tokens, so components consume raw scales.
- Semantic names on raw values (`--primary: #3b7bf6` reused as a primitive).
- Tokens mirroring CSS properties (`--margin-top-4`).
- One-off tokens for a single component value.

**Related concepts:** `CSS.08.05` token layering · `CSS.08.10` token documentation · `CSS.06.03` semantic color roles.

**Sources:** DTCG glossary (Type, Alias, Group); `assets/tokens.css` conventions; design-system practice.

---

## Deep-research verification notes (December 2026)

> Browser-observed evidence and spec cross-checks behind the 11 entries above. Live results are from Chromium 158 tests in December 2026; compatibility claims are date-stamped and can change.

- **CSS.08.01 · Custom property syntax.** Live: `--Case-Test` did not match `var(--case-test)` (fallback used); a spaced value serialized trimmed (`"hello world"`); an unset token serialized as `""`. Spec: `--*` is inherited with a guaranteed-invalid initial value; `--x:;` is a valid empty value, distinct from guaranteed-invalid.
- **CSS.08.02 · Cascade and custom properties.** Live: `all: unset` did not reset custom properties (child kept `red`); a host token (`20px`) was inherited into a shadow root; `--c: red !important` beat inline `blue`; `inherits: false` gave the child `0px` while the parent had `10px`; `inherits: true` passed the parent color; a dependency cycle was rescued by the `var()` fallback (`orange`).
- **CSS.08.03 · Fallbacks.** Live matrix: missing → fallback `blue`; defined-but-invalid `12px` in `color` → fallback **not** used (inherited black); cycle → `orange`; `--x:;` → no fallback; `initial` → `pink`; registered with `initial-value` → `0px` (fallback `9px` ignored); nested → `purple`; comma fallback → `"a, b"`; empty fallback → `""`.
- **CSS.08.04 · `@property` registration.** Live: `initial-value: red` under `<length>` invalidated the rule (property inherited `7px`); shorthand `@property --short-int <integer>: 3;` was not registered (`""`); `<color>#` parsed `red, blue`; registered `<color>` serialized `rgb(0, 255, 0)`; invalid JS value computed to initial. Spec: `syntax` + `inherits` required; `initial-value` unless `*`; must be computationally independent; `registerProperty()` beats `@property`.
- **CSS.08.05 · Token layering.** No live checks (convention). Cross-check: DTCG defines aliases/references, groups, `$type` inheritance and composite tokens; the three tiers are a design-system convention on top.
- **CSS.08.06 · Scoped theming.** Evidence from 08.02: inheritance per subtree, shadow-boundary crossing, and the `inherits: false` exception. Attribute-driven theming needs no JS to apply the styles.
- **CSS.08.07 · Theme switching.** Live: `light-dark()` resolved `lime` under `color-scheme: dark`, `red` under `light` and under no preference. Spec: the meta `color-scheme` must precede CSS; the theme script must be inline and synchronous to run before paint.
- **CSS.08.08 · System preference.** Live: same `light-dark()` results; `matchMedia('(min-width: var(--bp))')` reported `media: "(min-width: var(--bp))"`, `matches: false` (no substitution in media queries). `prefers-color-scheme` queries the page scheme; `color-scheme` sets the element scheme.
- **CSS.08.09 · Custom properties and JS.** Live: invalid registered value stored (`"notalength"`) but computed `"0px"`; valid `"42px"` stored; unregistered accepted any string; `!important` inside the value → `""`; invalid registered list → initial `rgb(255, 0, 0)`; registered color serializes `rgb(...)`; Chromium trims whitespace.
- **CSS.08.10 · Token documentation.** No live checks (process). DTCG Format Module 2025.10 is a Draft Community Group Report (08 Sep 2026) and explicitly not for implementation.
- **CSS.08.11 · Token anti-patterns.** No live checks (convention). DTCG does not prescribe names; numbered primitive ramps are acceptable when a semantic layer exists.
- **Re-test before 2027:** BCD version numbers and Baseline badges; DTCG status; CSS Variables L2 variable units and `var()` short-circuiting; `contrast-color()` and the `light-dark()`-in-`color-mix()` divergence; Chromium's `@property` shorthand; token tooling.
