# D03 · CSS core — detail

> Expanded entries for `03-css-core.md`. IDs mirror the checklist exactly; never renumber.
> Coverage: §5 Typography (CSS.05.01–05.12), plus appendices A–F. Other sections pending.
> Appendices: A live verification · B WCAG 2.2 gates · C adjacent/emerging properties · D 2027 re-verify list · E checklist changes · F sources.
> Browser-support snapshot: December 2026. Mechanics and WCAG figures are stable; re-verify version numbers and Baseline badges before 2027 publication.

Each entry follows the same six fields: **What it is**, **Why it matters**, **How it works**, **How to apply**, **How it fails**, **Snapshot (Dec 2026)**. Values in examples map to `assets/tokens.css`; do not introduce off-scale sizes or weights.

---

## §5 Typography properties — 12

### CSS.05.01 · font-family stacks [P0]

**What it is.** `font-family` takes a prioritized list of family names and/or generic families. The UA walks the list per character until it finds a face containing that character. The last entry should be a generic (`serif`, `sans-serif`, `monospace`, `system-ui`, `math`) because generics are guaranteed to map to something; they must be unquoted. An `@font-face` rule creates a family name; if that family fails to load, the UA does **not** substitute an installed font with the same name — it moves to the next family in the stack.

**Why it matters.** The stack is what the reader sees for the first 100 ms–3 s and permanently if the webfont fails. It determines whether text flashes (FOUT), disappears (FOIT), or shifts when the real face arrives. A stack without a metric-matched fallback is the most common cause of font-driven CLS, and a stack without a generic is a single point of failure.

**How it works.**

- Per-character matching: if the brand face lacks a glyph (CJK, arrows, emoji), the UA continues down the stack for that character only.
- Loading: `@font-face` does not fetch until the family is used. During the block period the UA may render an invisible fallback — an anonymous face with the same metrics as the selected fallback but no ink. The fallback face is the first **already-loaded** face in the family list; the UA must not trigger fallback downloads.
- `font-display` periods: block (invisible, ~3 s max), swap (fallback visible, swap whenever it loads), failure (fallback permanently). `swap` = ≤100 ms block + infinite swap; `fallback` = ≤100 ms block + ~3 s swap; `optional` = no swap and may abort the download; `auto` is UA-defined and often block-like.
- Metric overrides: `size-adjust`, `ascent-override`, `descent-override`, `line-gap-override` are `@font-face` descriptors. Percentages resolve against the used `font-size` per element (50% at 20 px = 10 px; a nested 150% = 15 px). They change the line box, baseline, and `line-height: normal`, not `font-size`. `size-adjust` scales glyph outlines and all metrics; `font-size-adjust` is applied after `size-adjust`, so using both can cancel the size adjustment.
- Per-family display policy: `font-display` inside `@font-feature-values` sets the default for `@font-face` rules in that family, which prevents mixed faces when subsets arrive at different times.

**How to apply.** The token stack shape is right; add a metric-matched fallback between the brand face and the system faces:

```css
--font-sans: "Inter", "Inter Fallback", ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;

@font-face {
  font-family: "Inter Fallback";
  src: local("Arial");
  size-adjust: 107%;
  ascent-override: 90%;
  descent-override: 22%;
  line-gap-override: 0%;
}
```

Compute the overrides from the real font's metrics (fontkit, FontTools, or a fallback generator), then verify with a layout-shift trace. Keep generics last and unquoted. `system-ui` is for UI text only; `ui-*` generics are Safari-only. `monospace` alone can trigger the UA's size-pref hack; `monospace, monospace` avoids it when exact metrics matter.

**How it fails.**

- **Swap-period CLS:** fallback and webfont occupy different widths/heights. Fix with metric overrides, not by removing `swap`.
- **Invisible text:** that is the block period, not the swap — often mislabeled as a “font swap” problem. Caused by `font-display: block` or slow `auto`.
- **Ransom note:** different faces in one family while subsets load. Use per-family `font-display` or preload the critical face.
- **Broken `@font-face`:** a family that fails does not fall back to an installed font of the same name; it silently drops to the next family.
- **Generic omission:** a stack ending in a webfont name has no guaranteed final fallback.

**Snapshot (Dec 2026).** `font-display` 60 / 58 / 11.1 · `size-adjust` 92 / 92 / 17 · `ascent-override` / `descent-override` / `line-gap-override` 87 / 89 / 27.3 · `system-ui` 56 / 92 / 11 · `ui-*` Safari 13.1 only.

---

### CSS.05.02 · font-size [P0]

**What it is.** `font-size` sets the used size of the font for an element. Values: absolute keywords (`xx-small`…`xxx-large`), relative keywords (`larger`, `smaller`), `<length>`, `<percentage>`, `math`, and `calc()`. Initial value `medium` (16 px in typical UA settings). Inherited.

**Why it matters.** Every font-relative unit (`em`, `ex`, `ch`, `cap`, `ic`, `lh`) and `line-height: normal` resolve from it. It is the anchor of the type scale and the main lever for low-vision users: WCAG 1.4.4 requires text to resize to 200% without loss of content or functionality.

**How it works.**

- `em` and `%` resolve against the parent's computed `font-size`; `rem` against the root.
- Keywords map to a UA table; `medium` is the user's default, typically 16 px.
- `font-size` is inherited, so set it once on `body` and override by role, not by component.
- `text-size-adjust` is a mobile text-inflation control; unprefixed support is Chrome-only per BCD (54), so never depend on it.
- `font-size` drives the font-relative units: `em`, `ex`, `ch`, `cap`, `ic`, `lh`, and their `r*` variants. `cap` (Chrome 118 / FF 97 / Safari 17.2), `ic` (106 / 97 / 15.4), and `lh` (109 / 120 / 16.4) are useful for optical spacing but need fallbacks.
- `html { font-size: 100% }` preserves the user's default; a px value on the root overrides it and breaks text-only resize.

**How to apply.** Use the seven-step scale (`--text-xs` 12 → `--text-3xl` 48), 16 px body minimum, five or six sizes maximum. Keep line-height unitless and measure at `--measure` (68ch). For fluid type, use `clamp()` with a rem-based middle term and hard bounds, not raw `vw`:

```css
body { font-size: var(--text-base); }
h1 { font-size: clamp(2rem, 1.5rem + 2vw, 3rem); }
```

**How it fails.**

- 13 px body text on a large monitor: unreadable at normal viewing distance.
- px-locked root: user font-size settings and text-only zoom do nothing.
- Too many sizes: hierarchy becomes noise; five or six roles are enough.
- Unbounded `clamp()`: huge headings at 2560 px.
- Fixed-height containers: text clips at 200% zoom, failing 1.4.4.

**Snapshot (Dec 2026).** `rem` 31 / 31 / 7 · `xxx-large` 79 / 70 / 16.4 · `math` 109 / 117 / 26.4 · `text-size-adjust` Chrome 54 only · `cap` 118 / 97 / 17.2 · `ic` 106 / 97 / 15.4 · `lh` 109 / 120 / 16.4.

---

### CSS.05.03 · line-height [P0]

**What it is.** `line-height` sets the minimum height of line boxes for inline content. Values: `normal`, `<number>`, `<length>`, `<percentage>`. Applies to non-replaced inline boxes and SVG text; inherited.

**Why it matters.** It is the biggest lever on readability and vertical rhythm. It also contains the most common inheritance trap in CSS: unitless numbers inherit as factors, lengths and percentages inherit frozen.

**How it works.**

- Unitless: the number inherits and multiplies each descendant's own `font-size`. A 20 px parent with `1.5` and a 40 px child gives the child a 60 px line box.
- Length/percentage: computed to a fixed length at the element where declared and inherited as that length. The same child gets 30 px from `1.5em` on the parent.
- `normal` is font-dependent, typically around 1.2; it uses the font's ascent, descent, and line gap.
- Line box: content area = A + D; leading L = line-height − (A + D); half-leading L/2 above and below. L can be negative.
- With a non-normal `line-height`, layout bounds derive solely from the first available font's metrics; fallback glyphs do not expand the line box. With `normal`, bounds enclose all glyphs from highest ascent to deepest descent.
- Inline margins, borders, and padding do not increase line-box height under the default `line-fit-edge: leading`, but they still paint and can bleed into adjacent lines.
- `text-box-trim` / `text-box-edge` trim half-leading at the first and last formatted lines of a block container (and inline boxes). They do not inherit and, per spec, do not apply to or propagate through flex, grid, or table formatting contexts. Fragmentation behavior follows `box-decoration-break`.

**How to apply.** Set unitless values once on `body`, override by role: `--leading-tight` 1.15 headings, `--leading-normal` 1.5 body, `--leading-relaxed` 1.65 long-form, `--leading-none` 1 for single-line display only. Never use `line-height` for spacing between blocks; use margin or gap. For headings inside flex/grid wrappers, test `text-box-trim` or use padding rather than assuming it will trim.

**How it fails.**

- `line-height: 1.5em` on a parent: children inherit a fixed 30 px and large text overlaps.
- Headings at 1.5 leading look loose and detached; use 1.15–1.25.
- `line-height` below 1 clips ascenders/descenders and causes overlapping lines.
- `text-box-trim` appears to do nothing inside flex/grid because it does not propagate.
- Using `line-height` to vertically center multi-line text breaks when the text wraps.

**Snapshot (Dec 2026).** `text-box-trim` 133 / 154 / 18.2 · `line-fit-edge` is an early CSS Inline draft; do not ship.

---

### CSS.05.04 · font-weight [P1]

**What it is.** `font-weight` selects the weight axis: absolute keywords 100–900 (`thin`…`black`), numeric 1–1000, and relative `bolder`/`lighter`. Inherited.

**Why it matters.** It carries hierarchy (labels vs body vs headings) and is the axis most often faked. A missing weight triggers synthetic bold, whose metrics differ from the real face and can shift layout.

**How it works.**

- Font matching: exact weight first. For 400, 500 is checked before descending below 400, then ascending above 500; for 500, 400 is checked first. For <400, descend then ascend; for >500, ascend then descend.
- Relative weights: bolder maps 100–300 → 400, 400–500 → 700, 600–700 → 900, 800–900 → 900; lighter maps 100–500 → 100, 600–700 → 400, 800–900 → 700.
- Variable fonts: `@font-face { font-weight: 100 900; }` declares a range. Decreasing ranges are swapped; endpoints are inclusive. `auto` behaves as `normal` for matching and does not clamp the axis. Applied variation values are clamped to both the descriptor range and the font's supported range.
- Synthesis: faux bold/oblique is applied only when the descriptors imply it is needed. `font-synthesis` is a shorthand for `font-synthesis-weight`, `-style`, `-small-caps`, `-position`; initial `weight style small-caps position`. `none` disables all. `oblique-only` exists in the spec shorthand; `font-synthesis-position` is Firefox-only.

**How to apply.** Use the four tokens: `--weight-regular` 400, `--weight-medium` 500, `--weight-semibold` 600, `--weight-bold` 700. Load only the weights used; each extra weight is a download. For a variable font, ship one file with a `wght` range and map tokens to numeric values. Set `font-synthesis: none` on icon fonts so a missing glyph never becomes a fake bold icon. Don't use 100/200 for body text.

**How it fails.**

- Faux bold: a missing 600 snaps to 700 or synthesizes, with different widths and a smeared look.
- `font-synthesis: none` removes bold entirely when no bold face exists.
- 100/200 weights are hard for low-vision readers.
- A variable range declared incorrectly (for example, decreasing) is swapped silently, so the intended mapping is wrong.
- Loading five weights for a page that uses two.

**Snapshot (Dec 2026).** Numeric 1–1000: 62 / 61 / 11 · `font-synthesis` shorthand: 97 / 34 / 9 · `font-synthesis-position`: Firefox 118 only.

---

### CSS.05.05 · letter-spacing [P1]

**What it is.** `letter-spacing` adds space between typographic character units. Values: `normal` or a length/percentage. Inherited.

**Why it matters.** Large type needs optical tightening; all-caps labels need opening; body text needs none. It is also a WCAG 1.4.12 override users may apply, so layouts must tolerate 0.12em without clipping.

**How it works.**

- Spacing is applied after bidi reordering, in addition to kerning and `word-spacing`.
- CSS Text 4 applies half the value on each side of every typographic character unit and suppresses it at the beginning and end of a line, so interior gaps total one spacing value and edges get none. Chromium 152 still measures a full increment after the final glyph of an inline-block (the legacy “between letters” model; issue 1518), so do not derive exact widths from the spec formula.
- Between adjacent inline boxes with different values, the effective gap is the average of the two.
- Zero-width format characters (`Cf`, for example U+200B) are ignored; atomic inlines count as one unit.
- Percentages resolve against the used `font-size` per CSS Text 4. MDN's page says “space width”; the spec and the Chromium 152 test say `font-size`. Treat MDN as outdated and verify in target browsers. Percentages inherit as percentages and re-resolve per element; `em` computes to a length and inherits frozen. A computed zero becomes `normal`.
- Non-zero spacing disables optional ligatures (`liga`, `clig`) at a precedence step below explicit `font-variant-*` / `font-feature-settings`, so those can re-enable them.

**How to apply.** `--tracking-tight` -0.02em at 32 px and above, `--tracking-normal` 0 for body, `--tracking-wide` 0.02em for caps; push all-caps to 0.02–0.06em. Use `em` first and `%` only as progressive enhancement. Never track Arabic or other connected scripts.

```css
.display { font-size: var(--text-3xl); letter-spacing: var(--tracking-tight); }
.eyebrow { text-transform: uppercase; letter-spacing: var(--tracking-wide); }
```

**How it fails.**

- Display headings look loose and amateur without negative tracking.
- Tracking body copy slows reading and breaks word shapes.
- Ligatures disappear when spacing is non-zero.
- `%` values are unsupported in older engines (Chrome <145, Firefox <133); without an `em` fallback the declaration is dropped.
- Negative tracking at small sizes closes counters and hurts legibility.
- A fixed-width container clips when the user applies 1.4.12 spacing.

**Snapshot (Dec 2026).** Percentage values: 145 / 133 / 17.4.

---

### CSS.05.06 · text-transform [P2]

**What it is.** `text-transform` changes the visual case of text: `none`, `capitalize`, `uppercase`, `lowercase`, `full-width`, `full-size-kana`, `math-auto`. Inherited.

**Why it matters.** It lets labels look like labels without changing the source string. That is also its limit: the DOM, copy/paste, and screen readers keep the original text, so the source must already carry the correct casing and meaning.

**How it works.**

- Rendering-only. CSS Text 4: it has no effect on the underlying content and must not affect plain-text copy/paste. Authors must not rely on it for semantic purposes; correct casing belongs in the source.
- Casing is lossy: uppercase/lowercase can erase distinctions. Accessible interfaces may convey apparent rendered casing, but the transformed text cannot be relied on to represent the underlying meaning.
- `capitalize` uppercases the first typographic letter unit of each word. Word boundaries are UA-defined (UAX #29 suggested); it is not title case and does not skip articles. Out-of-flow boxes and inline box boundaries must not introduce word boundaries.
- Locale mappings use Unicode full case mappings plus `SpecialCasing.txt` conditional rules when the content language is known.
- Order of operations: `word-space-transform` → `capitalize`/`uppercase`/`lowercase` → `full-width` → `full-size-kana`.
- `full-size-kana` can change meaning: on `<ruby>十<rt>じゅう</rt></ruby>` it renders “じゆう” (liberty) instead of “じゅう” (ten).

**How to apply.** Use `uppercase` for short labels/eyebrows with `--tracking-wide`; use `capitalize` sparingly and never on names, addresses, or user-generated content; keep true casing in the source and markup. Set `lang` so locale rules can apply. Use `font-variant-caps` for small caps, not `text-transform`. Keep uppercase runs short and pair with generous line-height.

**How it fails.**

- `capitalize` mangles “McDonald”, “O'CONNOR”, “van der Berg”, and Dutch “ij”.
- Long uppercase slows dyslexic and low-vision readers; reserve it for labels.
- Locale support is uneven: Dutch `ij` is Chrome-false / FF 14 / Safari 27; Greek accented uppercase is Chrome 34 / FF 15 / Safari false; `full-width` and `full-size-kana` are not in Chromium.
- The old claim that `text-transform` makes screen readers spell “USA” letter by letter is not a spec behavior; the real risks are source/semantics mismatch and readability.

**Snapshot (Dec 2026).** Turkic i/İ 31 / 14 / 8 · Dutch `ij` false / 14 / 27 · Greek accents 34 / 15 / false · `full-width` false / 19 / 17 · `full-size-kana` false / 64 / 17 · `math-auto` 109 / 117 / false.

---

### CSS.05.07 · font-variant-numeric [P1]

**What it is.** `font-variant-numeric` selects numeric OpenType features: `normal`, lining/oldstyle figures, proportional/tabular figures, diagonal/stacked fractions, `ordinal`, `slashed-zero`. Inherited.

**Why it matters.** Tabular figures keep columns and timers from jittering; slashed zero disambiguates codes; oldstyle figures sit better in prose. These are real typographic controls, not decoration.

**How it works.**

- Values map to OpenType tags: `lnum`/`onum`, `pnum`/`tnum`, `frac`/`afrc`, `ordn`, `zero`.
- `normal` means “no change from previous steps”; it does not reset a value set by an `@font-face` descriptor.
- Precedence: defaults → style variations → language/descriptors → `font-variant-*`/`font-kerning` → other properties → `font-variation-settings` → `font-feature-settings`. The low-level properties win.
- If the font lacks the feature, text renders as if it were not enabled; there is no fallback and no synthesis.
- `@font-face { font-feature-settings: "tnum"; }` can set a family default; `font-variant-numeric` on an element overrides it. Descriptor support: 140 / 34 / 10.

**How to apply.** Use `tabular-nums` on table columns, timers, counters, and price columns; `slashed-zero` for codes and IDs; `oldstyle-nums` for prose figures; `diagonal-fractions` or `stacked-fractions` for recipes. Verify the font actually has the feature before relying on it.

```css
.metric { font-variant-numeric: tabular-nums slashed-zero; }
```

**How it fails.**

- Numbers jitter as they update without `tabular-nums`.
- Tabular figures look too wide in running prose; use proportional there.
- A missing feature silently does nothing; the table still jitters.
- Assuming `normal` resets a descriptor default; it does not.
- Oldstyle figures in tables misalign.

**Snapshot (Dec 2026).** 52 / 34 / 9.1.

---

### CSS.05.08 · font-feature-settings [P2]

**What it is.** `font-feature-settings` is the low-level switch for OpenType features: `normal` or a comma-separated list of `"tag"` with optional `0`/`1`/`on`/`off`. Inherited.

**Why it matters.** It reaches features the high-level properties do not expose — stylistic sets, character variants, case-sensitive forms, code ligatures — and it is the escape hatch when a brand font depends on a specific tag.

**How it works.**

- Tags are exactly four ASCII characters in the range U+20–U+7E; anything else makes the declaration invalid.
- `normal` means “no change from previous steps”; it does not reset descriptor defaults.
- Precedence, lowest to highest: defaults → `font-weight`/`font-width`/`font-style` variations → language/`@font-face` overrides → named instance → `@font-face` `font-variation-settings` → `@font-face` `font-feature-settings` → `font-language-override` → `font-optical-sizing` → `font-variant-*`/`font-kerning` → other properties (for example `letter-spacing`) → `font-variation-settings` property → `font-feature-settings` property. The low-level property overrides high-level `font-variant-*` regardless of cascade order.
- Duplicate tags: last value wins. Unsupported tags are ignored silently.
- Replacement table: `kern` → `font-kerning`; `liga`/`clig`/`dlig`/`hlig`/`calt` → `font-variant-ligatures`; `smcp`/`c2sc`/`pcap`/`c2pc`/`unic`/`titl` → `font-variant-caps`; `lnum`/`onum`/`pnum`/`tnum`/`frac`/`afrc`/`ordn`/`zero` → `font-variant-numeric`; `subs`/`sups` → `font-variant-position`; `salt`/`cv01–99`/`swsh`/`ornm`/`nalt` → `font-variant-alternates`; `jp78`/`jp83`/`jp90`/`jp04`/`smpl`/`trad`/`fwid`/`pwid`/`ruby` → `font-variant-east-asian`.

**How to apply.** Prefer high-level properties; use this only for what they cannot express:

```css
.brand { font-feature-settings: "ss01" 1, "case" 1; }
code { font-feature-settings: "liga" 0, "calt" 0; }
```

Do not use it for small caps; use `font-variant-caps`. Test at small sizes and in the actual font. If the tag is missing, nothing happens — no error.

**How it fails.**

- Ligatures turn `=>` and `!=` into glyphs in code samples.
- A low-level setting overrides a high-level `font-variant-*` you set elsewhere.
- Stylistic set numbering (`ss01`…) differs per font, so copying a recipe from another brand fails silently.
- A malformed tag invalidates the whole declaration.
- Assuming `normal` resets a descriptor default.

**Snapshot (Dec 2026).** Property 48 / 34 / 9.1 · `@font-face` descriptor 140 / 34 / 10 · `font-kerning` 33 / 32 / 9.

---

### CSS.05.09 · text-wrap: balance/pretty [P1]

**What it is.** `text-wrap` is a shorthand for `text-wrap-mode` and `text-wrap-style`. Styles: `auto`, `balance`, `stable`, `pretty`, `avoid-short-last-line`. Inherited.

**Why it matters.** It fixes the two most visible text-quality failures: a five-word last line in a hero (`balance`) and a lonely last word in a paragraph (`pretty`). It does so without changing the text or the wrap opportunities.

**How it works.**

- Applies to block containers that establish an inline formatting context. It selects among existing soft wrap opportunities; it never creates new ones.
- `balance`: minimizes the standard deviation of remaining line space. For five lines or fewer it must not change the number of line boxes; UAs may treat it as `auto` above ten lines. Forced line-break groups are processed separately; `line-clamp` is applied first. Chromium caps balancing at about six lines; Firefox around ten.
- `pretty`: biases layout quality over speed; may avoid short last lines, reduce line-length variation, avoid rivers and too many consecutive hyphenated lines. Chromium's implementation targets orphans, not widows. It has a performance cost.
- `stable`: keeps earlier lines stable while content is edited; later lines are not considered.
- `avoid-short-last-line`: avoids an excessively short last line without badly unbalancing earlier lines; not yet browser-supported per MDN.
- The shorthand resets omitted longhands to their initial values.
- Text must actually wrap; a `nowrap` or unbounded container makes these values no-ops.

**How to apply.** `balance` on headings and short hero copy (two to six lines); `pretty` on body paragraphs as progressive enhancement; `auto` as the fallback. Ensure a width constraint (`max-inline-size`, grid track, `--measure`) so wrapping occurs.

```css
h1, h2 { text-wrap: balance; }
p { text-wrap: pretty; }
```

Don't put `balance` on long article text; it is capped and wastes layout work.

**How it fails.**

- `balance` on a 12-line paragraph: the UA falls back to `auto`, so nothing changes.
- `pretty` in Firefox: no effect (Firefox false as of Dec 2026).
- A hero with `white-space: nowrap` never wraps, so balance cannot help.
- Balancing inside a container without a definite width has nothing to balance against.
- Assuming `pretty` fixes widows; it targets orphans in Chromium.

**Snapshot (Dec 2026).** Shorthand 114 / 121 / 17.4 · `balance` 114 / 121 / 17.5 · `stable` 130 / 121 / 17.5 · `pretty` 117 / false / 26 · `avoid-short-last-line` unsupported.

---

### CSS.05.10 · Hyphens and overflow-wrap [P1]

**What it is.** `hyphens` controls automatic hyphenation (`none`, `manual`, `auto`); `overflow-wrap` controls breaking an otherwise unbreakable string (`normal`, `break-word`, `anywhere`). `word-break` is the adjacent control (`normal`, `break-all`, `keep-all`, `manual`, `auto-phrase`, `break-word`).

**Why it matters.** Long URLs, German compounds, code identifiers, and user-generated strings overflow cards and grid tracks. These properties decide whether the layout survives, and `anywhere` changes intrinsic sizing, which matters for flex/grid.

**How it works.**

- Hyphenation is rendering-only: no effect on document content, selection, or searching.
- Hyphenation opportunities count toward min-content sizing, so a table can hyphenate a long word instead of overflowing.
- `manual` is the initial value; it breaks at U+00AD soft hyphens. `auto` needs a language (`lang`) and a dictionary. `none` does not suppress breaks at visible U+002D or U+2010.
- Dictionary coverage is per language and per engine; support varies widely.
- `overflow-wrap: normal` may relax `word-break: keep-all`/`auto-phrase` to prevent overflow, but those opportunities do not count in min-content.
- `anywhere`: soft wrap opportunities are considered in min-content, grapheme clusters stay together, shaping is preserved, no hyphen is inserted. `break-word`: same visible behavior, but opportunities do not count in min-content. `word-break: break-all` disables hyphenation; `keep-hangul` is Korean-specific.
- `hyphenate-limit-chars` tunes the minimum word/character counts.

**How to apply.** `overflow-wrap: anywhere` for user content and long URLs; `hyphens: auto` with a correct `lang` for justified or narrow prose; `overflow-wrap: break-word` as the legacy fallback. In flex/grid, add `min-width: 0` to the text item so it can shrink.

```css
.prose { hyphens: auto; overflow-wrap: break-word; }
.user-content { overflow-wrap: anywhere; }
.card { min-width: 0; }
```

Live check (Chromium 152): `Supercalifragilisticexpialidocious` at 20 px had min-content 268.8 px with `normal`/`break-word` and 11.1 px with `anywhere`.

**How it fails.**

- A URL or compound word overflows a card because no wrap property is set.
- `hyphens: auto` without `lang` does nothing, or hyphenates in the wrong language.
- Dictionary gaps: a language works in one browser and not another.
- `break-word` leaves min-content at full word width, so a grid track still overflows.
- `anywhere` breaks words at odd points in narrow columns; prefer it for user content, not prose.
- Hyphenation in headings looks bad; disable it there.

**Snapshot (Dec 2026).** `overflow-wrap: anywhere` 80 / 65 / 15.4 · `hyphens: auto` 88 / 6 / 5.1 (dictionary coverage varies) · `hyphenate-limit-chars` 109 / 137 / 27.3.

---

### CSS.05.11 · font-display and loading [P0]

**What it is.** `font-display` is an `@font-face` descriptor that chooses what to paint while a font loads: `auto`, `block`, `swap`, `fallback`, `optional`. Together with delivery (preload, preconnect, subsetting) it determines first paint and layout stability.

**Why it matters.** It is the difference between blank text for seconds (FOIT), a flash of fallback text (FOUT), and a layout jump when the real face arrives (CLS). It also decides whether a slow font ever appears.

**How it works.**

- Three periods: block (text invisible), swap (fallback visible, swap on load), failure (fallback permanent).
- `block`: ~3 s block + infinite swap. Use only when the font is required for usability and only for small pieces (icon fonts).
- `swap`: ≤100 ms block + infinite swap. Use for small pieces where any font still conveys the message; late swaps disturb reading.
- `fallback`: ≤100 ms block + ~3 s swap. The spec's recommendation for body/large text: text appears quickly and does not change after the reader starts.
- `optional`: no swap; the UA may abort or deprioritize the download and must never cause a layout jump. Use for decorative faces.
- `auto` is UA-defined; many browsers behave block-like.
- The fallback face is the first already-loaded face in the family list; the UA must not trigger fallback loads. `font-display` can be set per family via `@font-feature-values`.
- Loading: an `@font-face` rule does not fetch until the family is used. `unicode-range` gates downloads per character. `preload` ignores `unicode-range`, so preload only the one critical file/format. Fonts are CORS resources: `preconnect`/`preload` need `crossorigin`. WOFF2 (Brotli) is about 30% smaller than WOFF.
- `document.fonts` (FontFaceSet) exposes `ready`, `check()` (does not initiate a load), `load()`, `status`, and `loading`/`loadingdone`/`loadingerror` events.

**How to apply.** Pick by role. The checklist's `swap` for body is the common practical default when the font is delivered early; the spec's stated preference is `fallback` for body/large text because it limits late swaps.

```css
/* body: spec prefers fallback; swap is acceptable with early delivery */
@font-face {
  font-family: "Inter";
  src: url("inter.woff2") format("woff2");
  font-display: swap;
}

/* decorative */
@font-face {
  font-family: "Display";
  src: url("display.woff2") format("woff2");
  font-display: optional;
}
```

Inline critical `@font-face` CSS in `<head>`; `preconnect` the stylesheet origin and, separately with `crossorigin`, the font origin; preload one critical face with `crossorigin`; subset; self-host only with a CDN + HTTP/2. Add metric overrides (05.01) so a swap does not shift layout.

**How it fails.**

- FOIT: blank text for ~2 s on a slow connection (`block` or slow `auto`).
- CLS: fallback and webfont metrics differ; `font-display` alone does not fix it.
- Preloading every subset: `preload` ignores `unicode-range` and competes with critical resources.
- Missing `crossorigin`: the preload is fetched twice or rejected.
- Third-party font with no `preconnect`: extra DNS/TLS before the font even starts.
- `optional` on a brand-critical face: the font may never appear on first visit.

**Snapshot (Dec 2026).** `font-display` 60 / 58 / 11.1 · CLS good ≤0.1, poor >0.25 (75th percentile) · WOFF2 36 / 39 / 10 · `src.tech()` 108 / 107 / 17.

---

### CSS.05.12 · Variable fonts [P1]

**What it is.** A variable font is one file with continuous design axes. Registered axes: `wght` (weight), `wdth` (width), `ital` (italic), `slnt` (slant), `opsz` (optical size). Custom axes use four-character tags.

**Why it matters.** One file can replace four or five static weights, cutting download size and giving continuous control. It also enables optical sizing and grade tweaks that static fonts cannot express.

**How it works.**

- Axis tags are four ASCII characters, case-sensitive. Registered tags are lowercase; custom/foundry tags must start with an uppercase letter and use uppercase letters/digits only.
- High-level properties map to axes: `font-weight` → `wght`, `font-width` → `wdth`, `font-style` → `ital`/`slnt`, `font-optical-sizing` → `opsz`.
- `font-variation-settings` is the low-level control: `"wght" 650, "GRAD" 50`. It overrides the high-level properties regardless of cascade order. It does not affect font selection or fallback the way `font-weight`/`font-style` do.
- Unknown axes are ignored silently; out-of-range values are clamped; duplicate axes: last wins. `normal` resets to defaults.
- `slnt` positive is counter-clockwise, the opposite sign convention to `font-style: oblique <angle>`. `font-style: oblique 14deg` ≈ `font-variation-settings: "slnt" -14`.
- `font-optical-sizing: auto` (initial) applies `opsz` from the used font size; `none` disables it. The UA must not synthesize `opsz`, must clamp to the font's range, and may consider pixel density.
- `@font-face` descriptors accept ranges (`font-weight: 100 900`, `font-width: 75% 125%`, `font-style: oblique 0deg 20deg`); `auto` disables axis clamping. Decreasing ranges are swapped.
- `font-variation-settings` is all-or-nothing per declaration: changing one axis requires redeclaring the whole list. Use a custom property per axis to avoid that.

**How to apply.** Prefer high-level properties, then low-level only for custom axes:

```css
@font-face {
  font-family: "InterVar";
  src: url("inter-var.woff2") format("woff2");
  font-weight: 100 900;
  font-display: swap;
}

h1 { font-weight: 700; font-optical-sizing: auto; }
.brand { --grade: 40; font-variation-settings: "GRAD" var(--grade); }

@supports not (font-variation-settings: normal) {
  /* static fallback */
}
```

Subset the file to the axes and glyphs used. Keep `--weight-*` tokens mapping to numeric values. Don't ship a 400 KB variable font for two weights; a subset static pair may be smaller.

**How it fails.**

- A 400 KB variable font for two weights: worse than two subset statics.
- Changing one axis in `font-variation-settings` wipes the others; use custom properties.
- `slnt` sign flipped relative to `oblique`; the text leans the wrong way.
- `font-variation-settings` overrides `font-weight`, so a later `font-weight` rule appears to do nothing.
- `@font-face font-variation-settings` descriptor has no Safari support (Dec 2026).
- Assuming `font-variation-settings` affects font selection; it does not, so fallback can pick a different face.

**Snapshot (Dec 2026).** Property 62 / 62 / 11 · `@font-face` descriptor 140 / 62 / false · `font-optical-sizing` 79 / 62 / 13.1 · `font-width` false / 155 / 18.4.

---

## Support snapshot (Dec 2026)

First-supported version; `false` means no support per MDN Browser Compat Data at December 2026. Re-verify in 2027.

| Feature | Chrome | Firefox | Safari |
|---|---:|---:|---:|
| `font-display` descriptor | 60 | 58 | 11.1 |
| `@font-face` `size-adjust` | 92 | 92 | 17 |
| `ascent`/`descent`/`line-gap-override` | 87 | 89 | 27.3 |
| `font-size-adjust` | 127 | 3 | 16.4 |
| `font-size-adjust: from-font` | 127 | 118 | 17 |
| `font-size` `rem` values | 31 | 31 | 7 |
| `font-size: xxx-large` | 79 | 70 | 16.4 |
| `font-size: math` | 109 | 117 | 26.4 |
| `text-size-adjust` | 54 | false | false |
| `font-weight` numeric 1–1000 | 62 | 61 | 11 |
| `font-synthesis` shorthand | 97 | 34 | 9 |
| `font-synthesis-position` | false | 118 | false |
| `letter-spacing` percentages | 145 | 133 | 17.4 |
| `text-transform` Turkic i/İ | 31 | 14 | 8 |
| `text-transform` Dutch `ij` | false | 14 | 27 |
| `text-transform` Greek accents | 34 | 15 | false |
| `text-transform: full-width` | false | 19 | 17 |
| `text-transform: full-size-kana` | false | 64 | 17 |
| `font-variant-numeric` | 52 | 34 | 9.1 |
| `font-feature-settings` property | 48 | 34 | 9.1 |
| `@font-face` `font-feature-settings` | 140 | 34 | 10 |
| `text-wrap` shorthand | 114 | 121 | 17.4 |
| `text-wrap: balance` | 114 | 121 | 17.5 |
| `text-wrap: pretty` | 117 | false | 26 |
| `text-wrap: stable` | 130 | 121 | 17.5 |
| `text-box-trim` | 133 | 154 | 18.2 |
| `overflow-wrap: anywhere` | 80 | 65 | 15.4 |
| `hyphens: auto` | 88 | 6 | 5.1 |
| `hyphenate-limit-chars` | 109 | 137 | 27.3 |
| `font-variation-settings` property | 62 | 62 | 11 |
| `@font-face` `font-variation-settings` | 140 | 62 | false |
| `font-optical-sizing` | 79 | 62 | 13.1 |
| `font-width` | false | 155 | 18.4 |
| `system-ui` generic | 56 | 92 | 11 |
| `ui-*` generics | false | false | 13.1 |
| `text-autospace` | 140 | 145 | 18.4 |
| `text-spacing-trim` | 123 | false | false |
| `font-kerning` | 33 | 32 | 9 |

---

## Appendix A — Live browser verification (Chromium 152, Windows, Dec 2026)

Method: injected HTML/CSS into an `about:blank` tab in the in-app browser (`Chrome/152.0.7977.167` on Windows) and measured with `getBoundingClientRect()`, `getComputedStyle()`, `textContent`, and `innerText`. Re-run in 2027 target browsers before quoting these as current measurements.

| # | Test | Result | Conclusion |
|---|---|---|---|
| A1 | `letter-spacing: 10%` vs `0.1em` at `font-size: 100px`, text `abcdef` | base `266.46px`; `0.1em` = `326.46px`; `10%` = `326.46px` (computed still `"10%"`) | +60 px = 10 px × 6 characters. `%` resolves against used `font-size` (CSS Text 4), not the space character width (MDN's claim is outdated). |
| A2 | Trailing `letter-spacing`: 1, 2, 6 characters of `a` at 100 px with `letter-spacing: 10px` | 1 char: `44.39` → `54.39px` (+10); 2 chars: `108.78px`; 6 chars: `326.31px` | Chromium adds a full increment after the last glyph in an inline-block. Spec model: half before/after each unit, none at line edges. Exact width math is implementation-dependent. |
| A3 | `width: min-content` on `Supercalifragilisticexpialidocious`, 20 px | `normal` `268.81px`; `break-word` `268.81px` (scrollWidth `269`); `anywhere` `11.13px` (scrollWidth `11`) | `overflow-wrap: anywhere` shrinks min-content; `break-word` does not. |
| A4 | `line-height: 1.5` vs `1.5em` on a 20 px parent with a 40 px child | unitless: child used line-height `60px`; `1.5em`: child `30px` | Unitless inherits as a factor; `em` computes to a fixed length and inherits frozen. |
| A5 | `text-transform: uppercase` on `Hello World` | `textContent` = `Hello World`; `innerText` = `HELLO WORLD`; computed `uppercase` | CSS changes rendering, not DOM text, source, or plain-text copy. |

Distilled reproduction:

```html
<span style="font: 100px 'Times New Roman', serif; white-space: nowrap; display: inline-block">abcdef</span>
<span style="font: 100px 'Times New Roman', serif; white-space: nowrap; display: inline-block; letter-spacing: 10%">abcdef</span>
<!-- measure with getBoundingClientRect().width -->
```

```html
<!-- min-content (A3): compare normal / break-word / anywhere on the same 20px inline-block, width: min-content -->
<!-- inheritance (A4): parent 20px line-height 1.5 vs 1.5em; child 40px; read getComputedStyle(child).lineHeight -->
<!-- transform (A5): uppercase; read .textContent vs .innerText -->
```

Notes: A3–A5 match the spec model and are stable. A1's percentage basis is spec, but A1/A2's exact numbers depend on Chromium's letter-spacing model (issue 1518); re-test in 2027 browsers.

---

## Appendix B — WCAG 2.2 gates by concept

From W3C WCAG 2.2 Understanding documents (1.4.4, 1.4.12, 1.4.8).

| Criterion | Level | Requirement | Concepts and design consequence |
|---|---|---|---|
| 1.4.4 Resize Text | AA | Text (including controls and labels using text) resizable to 200% without assistive technology, without loss of content or functionality. Captions and images of text exempt. Truncated UI cells are tolerated if the full content is available on focus/activation and its availability is indicated. | 05.02. Do not block UA zoom, text-only resize, or user font-size settings. Use rem-based sizes and flexible heights; avoid fixed-height text boxes that clip. |
| 1.4.12 Text Spacing | AA | Users can override line-height ≥ 1.5×, paragraph spacing ≥ 2×, letter-spacing ≥ 0.12×, and word-spacing ≥ 0.16× with no loss of content or functionality. Exception: scripts/languages that do not use the property. | 05.03, 05.05; layouts in 05.04/05.08. These are tolerances to survive, not mandatory authored values. Use wrapping containers and flexible heights; never clip overridden spacing. |
| 1.4.8 Visual Presentation | AAA | Mechanism for user-selected colors; ≤ 80 characters (40 CJK) per line; not justified; line spacing ≥ space-and-a-half within paragraphs; paragraph spacing ≥ 1.5× line spacing; 200% resize without horizontal scrolling on full-screen. | 05.03, 05.02, 05.06, 05.09, 05.10. `--measure` 68ch sits inside 80; prefer left alignment; unitless leading; no fixed widths. |

Per-concept quick map:

- **05.01** — no direct SC; invisible text harms perception; CLS.
- **05.02** — 1.4.4 (AA), 1.4.8 (AAA).
- **05.03** — 1.4.12 (AA), 1.4.8 (AAA).
- **05.04** — no direct SC; weights 100/200 are hard for low vision; 1.4.12 tolerance; faux-bold metrics differ.
- **05.05** — 1.4.12 (AA, 0.12× tolerance).
- **05.06** — no direct SC; long uppercase harms dyslexic/cognitive readers; casing must be correct in source.
- **05.07** — no direct SC; tabular alignment aids data tables.
- **05.08** — no direct SC; code ligatures can hurt comprehension; small caps via `font-variant-caps`.
- **05.09** — no direct SC; orphans and short last lines hurt reading flow.
- **05.10** — reflow/zoom robustness; long URLs and compounds must wrap; correct `lang` for hyphenation.
- **05.11** — no direct SC; FOIT hides text; CLS shifts reading position.
- **05.12** — no direct SC; performance and consistent weight; `font-synthesis` controls fake styles.

---

## Appendix C — Adjacent and emerging typography properties

Researched but outside the 12 checklist concepts. Support = first-supported version (Chrome / Firefox / Safari), Dec 2026, unless noted.

### Names and aliases

- **`font-width`** — modern CSS Fonts 4 name replacing **`font-stretch`** (legacy alias); the `wdth` axis maps to `font-width`. Support: false / 155 / 18.4. Ship `font-stretch` first and `font-width` as progressive enhancement.
- **`word-wrap`** — legacy alias of `overflow-wrap`.
- **`font-synthesis` longhands** — `font-synthesis-weight`, `-style`, `-small-caps`, `-position`; `-position` is Firefox 118 only; the shorthand also accepts `oblique-only` in the spec.
- **`font-variant-*`** is the high-level layer; `font-feature-settings` is the low-level layer (see 05.08).

### Block/inline fit and trimming

- **`text-box-trim`**, **`text-box-edge`**, **`text-box`** shorthand — Baseline 2026; 133 / 154 / 18.2. Trim half-leading at block start/end to `text`, `cap`, `ex`, `alphabetic`, `ideographic`, or `ideographic-ink` metrics. Do not inherit; do not apply to or propagate through flex, grid, or table formatting contexts; fragmentation follows `box-decoration-break`; a UA may ignore trimming when printing would clip.
- **`line-fit-edge`** (`leading | cap | ex | alphabetic | text | ideographic | ideographic-ink`) — early CSS Inline draft; the spec says do not ship yet.
- **`line-padding`** (CSS Text 4 draft) — adds spacing only at line start/end (the inverse of `letter-spacing`); applied by the innermost inline box at the edge; not a justification opportunity. Emerging; check support.
- **`wrap-inside: avoid`** (CSS Text 4 emerging) — prevents wrapping inside an inline box. **`white-space-trim`** exists in drafts but is unimplemented.

### CJK and autospace

- **`text-autospace`** + **`text-autospace-size`** — Baseline 2025; 140 / 145 / 18.4. Adds automatic spacing between CJK and non-CJK. Chrome's initial value is `no-autospace`, not the spec's `normal` (CSSWG issue #12386). Additive with `word-spacing`/`letter-spacing`.
- **`text-spacing-trim`** — Chrome 123 / Firefox false / Safari false. Trims CJK punctuation spacing; requires OpenType `halt`/`chws` support, otherwise disabled. Values: `normal`, `space-all`, `space-first`, `trim-start`; `trim-both`/`trim-all`/`auto` are not implemented.
- **`word-space-transform`** — CSS Text 4, emerging: `none | [space | ideographic-space] && auto-phrase?`. Rendering-only expansion of word separators (for example Japanese children's books or dyslexia readability aids). Check support before use.

### Hyphenation and line-breaking extras

- **`hyphenate-limit-chars`** — 109 / 137 / 27.3; sets minimum word and character counts before hyphenation. **`hyphenate-character`** tunes the rendered hyphen glyph.
- **`text-wrap-style: avoid-short-last-line`** (formal syntax) — not yet browser-supported per MDN; MDN's `text-wrap-style` page also mentions `avoid-orphans` (unimplemented).
- **`overflow-wrap: normal` relaxation** — may relax `word-break: keep-all` / `auto-phrase` to prevent overflow, but those opportunities do not count in min-content.
- **`hyphens: auto` dictionaries** — per-language and per-engine; BCD shows many languages supported in Chrome 87/112, Firefox 8, and Safari false, and some languages the reverse. Always pair with `lang` and test target languages.

### Sizing and units

- **`text-size-adjust`** — Chrome 54 unprefixed; Firefox false / Safari false. Mobile text-inflation control; never depend on it.
- **Font-relative units (CSS Values 4)** — `cap` 118 / 97 / 17.2; `rcap` 118 / 147 / 17.2; `ic` 106 / 97 / 15.4; `lh` 109 / 120 / 16.4; `rlh` 111 / 120 / 16.4; `rex` / `rch` / `ric` 111 / 147 / 17.2. Use with fallbacks.
- **`font-size-adjust`** — property 127 / 3 / 16.4; two-value syntax 127 / 92 / 17; `from-font` 127 / 118 / 17. CSS Fonts 5 widens the metric choice to `ex-height | cap-height | ch-width | ic-width | ic-height`.
- **`font-size: math`** — 109 / 117 / 26.4; **`math` generic family** — 109 / 149 / 26.2.

### `@font-face` descriptors and loading

- **`font-style`, `font-weight`, `font-width`/`font-stretch` descriptors** accept ranges; `font-style` accepts `oblique <angle>{1,2}`; `auto` behaves as `normal` for matching and disables axis clamping; decreasing ranges are swapped. Variation values are clamped to both the descriptor range and the font's supported range.
- **`font-display` in `@font-feature-values`** sets a family-level default for `@font-face` rules; use it when third-party `@font-face` rules are outside your control. Spec-level; verify real browser support.
- **`src.tech()`** — 108 / 107 / 17; **`format("woff2")`** — 36 / 39 / 10; legacy **`format("woff2-variations")`** — 66 / 62 / 11.
- **`unicode-range`** — 1 / 36 / 3.1; gates per-character downloads. **`preload` ignores `unicode-range`**, so preload only one critical file/format and measure.
- **CSS Fonts 5 superscript/subscript metric overrides** — `superscript-position-override`, `subscript-position-override`, `superscript-size-override`, `subscript-size-override` (draft; no baseline). They tune synthesis metrics for `font-variant-position`.
- **`@font-face` `font-feature-settings` descriptor** — 140 / 34 / 10; **`@font-face` `font-variation-settings` descriptor** — 140 / 62 / false.
- **`@font-feature-values` named definitions** power `font-variant-alternates` for `salt`, `cv01–99`, `swsh`, `ornm`, `nalt`.

### Loading recipe (web.dev)

- Inline critical `@font-face` + font declarations in `<head>`; an `@font-face` rule does not fetch until the family is used.
- `preconnect` the stylesheet origin and, separately with `crossorigin`, the font origin; fonts are CORS resources, so preload also needs `crossorigin`.
- Preload only the single critical file/format; preload competes with other critical resources and ignores `unicode-range`.
- Self-host only with a CDN + HTTP/2 (web.dev notes Web Almanac once found third-party fonts rendering faster); use WOFF2 (Brotli, about 30% smaller than WOFF) and subset.
- Strategy triage: performance → `optional`; show text fast and still use the webfont → `swap` + early delivery; must use the webfont → `block` + early delivery.
- web.dev notes Chromium/Firefox block text rendering up to ~3 s by default; Safari blocks indefinitely by default. Re-verify in 2027.

### APIs

- **`FontFaceSet`** (`document.fonts`, or `self.fonts` in workers): `status`, `ready`, `size`; `add`, `check` (does not initiate a load), `clear`, `delete`, `entries`, `forEach`, `has`, `keys`, `load`, `values`; events `loading`, `loadingdone`, `loadingerror`.

### OpenType registry notes (Microsoft)

- Feature tags are four ASCII characters: `calt`, `liga`, `dlig`, `case`, `ss01`, `tnum`, `zero`, `frac`, `kern`, `smcp`, `salt`, `swsh`, and others.
- Registered axis tags: `wght` (1–1000), `wdth` (percent; typical range 75%–125%), `ital` (0–1), `slnt` (−90 to 90), `opsz`. Tags are case-sensitive; custom/foundry tags must start with an uppercase letter and use uppercase letters/digits only (for example `GRAD`).
- `font-style: oblique 14deg` ≈ `font-variation-settings: "slnt" -14` (opposite sign convention).
- `font-variation-settings`: changing one value requires redeclaring the whole list (use one custom property per axis); feature-detect with `@supports (font-variation-settings: normal)`; unsupported axes are ignored; out-of-range values are clamped; duplicate axes last wins; it does not affect font selection or fallback.

---

## Appendix D — 2027 durability stamp

**Evergreen — use as-is in 2027**

- Spec semantics: per-character font matching; missing `@font-face` family dropping to the next family; `font-display` block/swap/failure model; metric override mechanics; line-box half-leading, strut, and first-available-font rule; letter-spacing distribution, edge suppression, and averaging across inlines; `text-transform` rendering-only and copy/paste-safe; feature/variation precedence ladder; `font-variation-settings` axis semantics; `overflow-wrap: anywhere` vs `break-word` min-content distinction; hyphenation counting toward min-content; grapheme-cluster preservation.
- WCAG 2.2 figures: 1.4.4 200%; 1.4.12 (1.5×, 2×, 0.12×, 0.16×); 1.4.8 (space-and-a-half, 1.5× paragraph spacing, 80/40 characters, unjustified, 200% no horizontal scroll).
- Checklist corrections and precision edits (Appendix E).
- Engineering patterns: `crossorigin` for font preconnect/preload; preload ignores `unicode-range`; `@font-face` does not fetch until used; WOFF2/Brotli; inline critical font CSS.

**Snapshot — re-verify in 2027**

- Every Chrome/Firefox/Safari version and Baseline badge in this file.
- `text-wrap: pretty` (Firefox false; Safari 26), `balance` line caps (Chromium ~6, Firefox ~10), `avoid-short-last-line`.
- `letter-spacing` percentage support (Chrome 145 / Firefox 133 / Safari 17.4) and the MDN-vs-spec wording; re-test A1/A2.
- CSS Fonts 5 additions (super/subscript overrides, wider `font-size-adjust` metrics), `@font-face font-variation-settings` descriptor (Safari false), family-level `font-display` via `@font-feature-values`, `line-fit-edge`, `word-space-transform`, `text-spacing-trim`, `text-autospace` initial value (`no-autospace`), `text-size-adjust` Chrome-only status.
- CLS thresholds (≤ 0.1 good / > 0.25 poor, 75th percentile) and browser default font-display behavior (Safari blocking indefinitely per web.dev).
- Live results A1–A5, especially A1/A2 (Chromium's legacy letter-spacing model, issue 1518).
- Metric override support: Safari 27.3 for ascent/descent/line-gap overrides is new.

**Writing rule for 2027:** state mechanics and WCAG requirements as timeless; date every support claim; phrase CSS as progressive enhancement (`font-stretch` before `font-width`, `em` before `%`, `text-wrap: pretty` degrades to `auto`, `@supports` for variable-font features).

---

## Appendix E — Changes applied to `03-css-core.md` §5

| ID | Change | Reason |
|---|---|---|
| 05.01 | "invisible text during font swap" → "CLS when fallback metrics differ; invisible text is the `font-display` block period, not the swap"; apply adds ascent/descent/line-gap overrides | FOIT is the block period; swap renders fallback and risks CLS; metric matching needs both `size-adjust` and metric overrides. |
| 05.06 | "do not destroy meaning for SR / USA read letter by letter" → "`capitalize` mangles names and locales; long uppercase slows dyslexic readers"; apply adds "keep true casing in source and markup" | CSS Text 4: rendering-only and copy/paste-safe; authors must not rely on it for semantics; real failures are locale/name mangling and readability. |
| 05.03 | "headings with 1.5 line height looking detached" → "headings at 1.5 leading look loose and detached" | Precision. |
| 05.05 | added "`%` needs an `em` fallback" | Percentage values supported only since Chrome 145 / Firefox 133 / Safari 17.4. |
| 05.08 | added "prefer `font-variant-*`" | High-level properties first; low-level `font-feature-settings` overrides them regardless of cascade. |
| 05.12 | "`font-variation-settings` or registered axes" → "registered axes first, `font-variation-settings` for custom axes" | Prefer high-level properties; low-level settings do not affect font selection and override high-level properties. |
| §5 header | added the deep-dive pointer to this file | Mirrors the §1 header. |

Unchanged by design: 05.11 keeps "`swap` for body" in the checklist; the detail entry explains the spec's stated preference for `fallback` on body/large text and `swap` for small pieces.

---

## Appendix F — Sources and method

- **CSSWG drafts:** CSS Fonts Module Level 4 (`https://drafts.csswg.org/css-fonts-4/`), CSS Fonts Level 5 (`https://drafts.csswg.org/css-fonts-5/`), CSS Text Module Level 4 (`https://drafts.csswg.org/css-text-4/`), CSS Inline Layout Module Level 3 (`https://drafts.csswg.org/css-inline-3/`).
- **MDN:** property and descriptor pages; Variable fonts guide; `FontFaceSet` API; Browser Compat Data (`mdn/browser-compat-data` main branch, Dec 2026 snapshot).
- **W3C:** WCAG 2.2 Understanding documents for 1.4.4 Resize Text, 1.4.12 Text Spacing, 1.4.8 Visual Presentation.
- **web.dev / Chrome for Developers:** "Best practices for fonts", "Cumulative Layout Shift (CLS)", "CSS `text-wrap: balance`", "CSS `text-wrap: pretty`".
- **Microsoft:** OpenType feature tag registry and Design Variation Axis Tag Registry.
- **Live engine:** in-app Chromium 152 on Windows; tests A1–A5.
- **Method:** two read-only research passes; spec wording checked against MDN and BCD; ambiguous points tested in a real layout engine; support versions from BCD, Dec 2026.
- **Re-check rule:** version numbers and Baseline badges are dated Dec 2026 and must be re-verified in 2027; mechanics and WCAG figures are treated as evergreen.
